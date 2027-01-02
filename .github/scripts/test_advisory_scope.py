"""Exercise the hosted advisory classifier and workflow scope steps using fixed Git and Bash."""

import contextlib
import io
import json
import os
import runpy
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).with_name("advisory_scope.py")
WORKFLOWS = SCRIPT.parent.parent / "workflows"


def scope_step(name):
    lines = (WORKFLOWS / name).read_text().splitlines()
    start = lines.index("          scope=scan")
    body = []
    for line in lines[start:]:
        if line and not line.startswith("          "):
            break
        body.append(line)
    return textwrap.dedent("\n".join(body))


class ScopeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        missing = [
            tool for tool in ("/usr/bin/git", "/bin/bash")
            if not Path(tool).is_file() or not os.access(tool, os.X_OK)
        ]
        if missing:
            required = ", ".join(missing)
            if os.environ.get("GITHUB_ACTIONS") == "true":
                raise RuntimeError(f"Hosted advisory scope fixtures require executable {required}")
            raise unittest.SkipTest(
                f"Advisory scope fixtures require executable {required}; standalone local bootstrap remains supported"
            )

    def setUp(self):
        # Git hooks and rebase --exec may inherit repository or index overrides.
        # All fixture subprocesses must use only the temporary checkout.
        environment = patch.dict(
            os.environ, {key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
            clear=True,
        )
        environment.start()
        self.addCleanup(environment.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "user.name", "Fixture")
        self.write("README.md")
        self.write("docs/article.md")
        self.write("src/example.py", "print('synthetic')\n")
        self.write(".github/scripts/advisory_scope.py", SCRIPT.read_text())
        self.base = self.commit()

    def git(self, *args):
        return subprocess.check_output(["/usr/bin/git", *args], cwd=self.repo,
                                       text=True, shell=False).strip()

    def write(self, path, content="synthetic Markdown\n"):
        target = self.repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def environment(self, name, event, sha):
        event_path = self.root / "event.json"
        event_path.write_text(json.dumps(event))
        return dict(os.environ, GITHUB_EVENT_NAME=name, GITHUB_EVENT_PATH=str(event_path),
                    GITHUB_SHA=sha, BASE_SHA=event.get("pull_request", {}).get("base", {}).get("sha") or event.get("before", ""),
                    RUNNER_TEMP=str(self.root))

    def run_python(self, script, env):
        # Run the same already-selected interpreter, never a PATH lookup.
        return subprocess.run([sys.executable, str(script)], cwd=self.repo,
                              env=env, check=True, capture_output=True, text=True,
                              shell=False)

    def classified(self, name, event, sha):
        return self.run_python(SCRIPT, self.environment(name, event, sha)).stdout.strip()

    def run_scope_step(self, name, env, *, check):
        return subprocess.run(["/bin/bash", "-e", "-o", "pipefail", "-c", scope_step(name)],
                              cwd=self.repo, env=env, check=check,
                              capture_output=True, text=True, shell=False)

    def push(self, head, **kwargs):
        return self.classified("push", {"before": self.base, "after": head, **kwargs}, head)

    def merge_event(self, head, base=None, tree=None):
        base = base or self.base
        tree = tree or self.git("rev-parse", head + "^{tree}")
        merge = self.git("commit-tree", tree, "-p", base, "-p", head, "-m", "synthetic merge")
        self.git("checkout", "-q", "--detach", merge)
        return {"pull_request": {"base": {"sha": base}, "head": {"sha": head}}}, merge

    def assert_workflow_scopes(self, event, revision, *, docs_only, event_name="pull_request"):
        expected = "docs_only=true" if docs_only else "docs_only=false"
        for name in ("codeql.yml", "osv-scanner.yml"):
            with self.subTest(workflow=name, event=event_name):
                output = self.root / "output"
                output.unlink(missing_ok=True)
                env = self.environment(event_name, event, revision)
                env["GITHUB_OUTPUT"] = str(output)
                self.run_scope_step(name, env, check=True)
                self.assertEqual(output.read_text().strip(), expected)

    def assert_push_and_pr_scopes(self, head, *, docs_only):
        self.assert_workflow_scopes({"before": self.base, "after": head}, head,
                                    docs_only=docs_only, event_name="push")
        event, merge = self.merge_event(head)
        self.assert_workflow_scopes(event, merge, docs_only=docs_only)

    def shadow_executable(self, name):
        shadow = self.root / "shadow"
        shadow.mkdir()
        marker = self.root / "shadow-ran"
        executable = shadow / name
        executable.write_text('#!/bin/sh\nprintf shadow > "$EXECUTABLE_PROBE"\nexit 97\n')
        executable.chmod(0o700)
        return {"PATH": str(shadow) + os.pathsep + os.environ["PATH"],
                "EXECUTABLE_PROBE": str(marker)}, marker

    def test_fixture_isolates_inherited_git_repository_environment(self):
        self.git("config", "user.name", "Outer fixture")
        self.git("config", "user.email", "outer@example.invalid")
        self.write("README.md", "synthetic staged work")
        self.git("add", "README.md")
        git_dir = self.repo / ".git"
        before = (self.git("rev-parse", "HEAD"),
                  (git_dir / "index").read_bytes(),
                  (git_dir / "config").read_bytes())
        overrides = {
            "GIT_DIR": str(git_dir),
            "GIT_WORK_TREE": str(self.repo),
            "GIT_INDEX_FILE": str(git_dir / "index"),
            "GIT_COMMON_DIR": str(git_dir),
            "GIT_OBJECT_DIRECTORY": str(git_dir / "objects"),
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "commit.gpgsign",
            "GIT_CONFIG_VALUE_0": "false",
            "GIT_FIXTURE_SENTINEL": "synthetic",
        }
        nested = ScopeTest("test_regular_docs_only_push")
        with patch.dict(os.environ, overrides):
            try:
                nested.setUp()
                self.assertFalse(any(key.startswith("GIT_") for key in os.environ))
                self.assertNotEqual(nested.repo, self.repo)
                nested.test_regular_docs_only_push()
                checker = SCRIPT.parents[2] / "scripts/check_repository.py"
                result = nested.run_python(checker, dict(os.environ))
                self.assertIn("PASS: bootstrap", result.stdout)
            finally:
                nested.doCleanups()
            self.assertEqual({key: os.environ.get(key) for key in overrides}, overrides)
        after = (self.git("rev-parse", "HEAD"),
                 (git_dir / "index").read_bytes(),
                 (git_dir / "config").read_bytes())
        self.assertEqual(after, before)

    def test_classifier_does_not_execute_path_shadow(self):
        self.write("docs/article.md", "changed")
        head = self.commit()
        shadow, marker = self.shadow_executable("git")
        with patch.dict(os.environ, shadow):
            self.assertEqual(self.push(head), "docs-only")
        self.assertFalse(marker.exists())

    def test_fixture_git_does_not_execute_path_shadow(self):
        shadow, marker = self.shadow_executable("git")
        with patch.dict(os.environ, shadow):
            self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertFalse(marker.exists())

    def test_workflow_shell_does_not_execute_path_shadow(self):
        self.write("docs/article.md", "changed")
        event, merge = self.merge_event(self.commit())
        shadow, marker = self.shadow_executable("bash")
        with patch.dict(os.environ, shadow):
            self.assert_workflow_scopes(event, merge, docs_only=True)
        self.assertFalse(marker.exists())

    def test_repository_checker_does_not_execute_path_shadow(self):
        checker = SCRIPT.parents[2] / "scripts/check_repository.py"
        shadow, marker = self.shadow_executable("git")
        result = self.run_python(checker, dict(os.environ, **shadow))
        self.assertEqual(result.returncode, 0)
        self.assertIn("PASS: bootstrap", result.stdout)
        self.assertFalse(marker.exists())

    def run_bootstrap_without_system_git(self, environment):
        checker = SCRIPT.parents[2] / "scripts/check_repository.py"
        is_file = Path.is_file

        def without_system_git(path):
            return path != Path("/usr/bin/git") and is_file(path)

        output = io.StringIO()
        with (
            patch.object(Path, "is_file", without_system_git),
            patch.dict(os.environ, environment),
            contextlib.redirect_stdout(output),
        ):
            runpy.run_path(str(checker), run_name="__main__")
        return output.getvalue()

    def test_local_bootstrap_uses_installed_git_if_system_git_absent(self):
        shadow, marker = self.shadow_executable("git")
        fixture_git = Path(shadow["PATH"].split(os.pathsep, 1)[0]) / "git"
        fixture_git.write_text('#!/bin/sh\nprintf local > "$EXECUTABLE_PROBE"\nexec /usr/bin/git "$@"\n')
        result = self.run_bootstrap_without_system_git(dict(shadow, GITHUB_ACTIONS="false"))
        self.assertIn("PASS: bootstrap", result)
        self.assertEqual(marker.read_text(), "local")

    def test_hosted_bootstrap_requires_system_git(self):
        shadow, marker = self.shadow_executable("git")
        with self.assertRaisesRegex(SystemExit, "Hosted bootstrap requires executable /usr/bin/git"):
            self.run_bootstrap_without_system_git(dict(shadow, GITHUB_ACTIONS="true"))
        self.assertFalse(marker.exists())

    def test_local_bootstrap_reports_missing_git(self):
        empty_path = self.root / "empty-path"
        empty_path.mkdir()
        with self.assertRaisesRegex(SystemExit, "Local bootstrap requires Git on PATH"):
            self.run_bootstrap_without_system_git({"PATH": str(empty_path), "GITHUB_ACTIONS": "false"})

    def test_regular_docs_only_push(self):
        self.write("README.md", "changed")
        self.write("docs/new page.md")
        self.git("rm", "-q", "docs/article.md")
        head = self.commit()
        self.assertEqual(self.push(head), "docs-only")
        self.assert_workflow_scopes({"before": self.base, "after": head}, head,
                                    docs_only=True, event_name="push")

    def test_regular_docs_only_pr_and_both_workflows(self):
        self.write("docs/article.md", "changed")
        event, merge = self.merge_event(self.commit())
        self.assertEqual(self.classified("pull_request", event, merge), "docs-only")
        self.assert_workflow_scopes(event, merge, docs_only=True)

    def test_first_adoption_has_no_trusted_base_copy(self):
        (self.repo / ".github/scripts/advisory_scope.py").unlink()
        self.base = self.commit()
        self.write(".github/scripts/advisory_scope.py", SCRIPT.read_text())
        head = self.commit()
        self.assert_push_and_pr_scopes(head, docs_only=False)

    def test_pr_cannot_replace_its_classifier(self):
        self.write(".github/scripts/advisory_scope.py", "print('docs-only')\n")
        event, merge = self.merge_event(self.commit())
        self.assert_workflow_scopes(event, merge, docs_only=False)

    def test_push_cannot_replace_its_classifier(self):
        self.write(".github/scripts/advisory_scope.py", "print('docs-only')\n")
        head = self.commit()
        self.assert_workflow_scopes({"before": self.base, "after": head}, head,
                                    docs_only=False, event_name="push")

    def test_classifier_failure_after_docs_only_output(self):
        self.write(".github/scripts/advisory_scope.py", "print('docs-only')\nraise SystemExit(1)\n")
        self.base = self.commit()
        self.write("docs/article.md", "changed")
        head = self.commit()
        self.assert_push_and_pr_scopes(head, docs_only=False)

    def test_large_docs_diff(self):
        for i in range(305):
            self.write(f"docs/{i:04d}.md")
        self.assertEqual(self.push(self.commit()), "docs-only")

    def test_large_diff_source_after_documentation(self):
        for i in range(305):
            self.write(f"docs/{i:04d}.md")
        self.write("z-new-source.kt", "class Fixture")
        self.assertEqual(self.push(self.commit()), "scan")

    def test_non_markdown_paths(self):
        for path in ("pom.xml", "requirements.txt", ".github/workflows/fixture.yml",
                     "docs/example.py", "docs/package-lock.json", "other-root.md"):
            with self.subTest(path=path):
                self.git("reset", "-q", "--hard", self.base)
                self.write(path)
                self.assertEqual(self.push(self.commit()), "scan")

    def test_rename_source_to_docs(self):
        self.git("mv", "src/example.py", "docs/example.md")
        self.assertEqual(self.push(self.commit()), "scan")

    def test_rename_docs_to_source(self):
        self.git("mv", "docs/article.md", "src/article.py")
        self.assertEqual(self.push(self.commit()), "scan")

    def test_regular_markdown_mode_change(self):
        (self.repo / "docs/article.md").chmod(0o755)
        self.assertEqual(self.push(self.commit()), "scan")

    def test_markdown_symlink(self):
        (self.repo / "docs/link.md").symlink_to("../src/example.py")
        self.assertEqual(self.push(self.commit()), "scan")

    def test_markdown_gitlink(self):
        self.git("update-index", "--add", "--cacheinfo", "160000", self.base, "docs/link.md")
        self.git("commit", "-qm", "gitlink")
        self.assertEqual(self.push(self.git("rev-parse", "HEAD")), "scan")

    def test_missing_malformed_stale_or_empty_comparison(self):
        self.write("docs/article.md", "changed")
        head = self.commit()
        cases = [
            ("push", {"before": "0" * 40, "after": head}, head),
            ("push", {"before": "1" * 40, "after": head}, head),
            ("push", {"before": self.base, "after": self.base}, head),
            ("push", {"before": self.base, "after": head}, self.base),
            ("push", {"before": head, "after": head}, head),
            ("push", {"before": self.base, "after": head, "forced": True}, head),
            ("pull_request", {}, head),
        ]
        for event_name, event, checkout in cases:
            with self.subTest(event=event_name, payload=event):
                self.assertEqual(self.classified(event_name, event, checkout), "scan")

    def test_pr_merge_resolution_cannot_hide_source(self):
        self.write("src/example.py", "changed source")
        self.write("docs/article.md", "changed docs")
        head = self.commit()
        # The merged tree hides the source change; head comparison still detects it.
        self.git("checkout", "-q", "--detach", self.base)
        self.write("docs/article.md", "changed docs")
        docs = self.commit()
        event, merge = self.merge_event(head, tree=self.git("rev-parse", docs + "^{tree}"))
        self.assertEqual(self.classified("pull_request", event, merge), "scan")

    def test_pr_parent_drift(self):
        self.write("docs/article.md", "changed")
        head = self.commit()
        event, merge = self.merge_event(head)
        event["pull_request"]["base"]["sha"] = head
        self.assertEqual(self.classified("pull_request", event, merge), "scan")

    def test_scheduled_and_manual_always_scan(self):
        for event in ("schedule", "workflow_dispatch"):
            self.assertEqual(self.classified(event, {}, self.base), "scan")
            self.assert_workflow_scopes({}, self.base, docs_only=False, event_name=event)

    def test_scheduled_and_manual_ignore_tampered_classifier(self):
        self.write(".github/scripts/advisory_scope.py",
                   "from pathlib import Path\nPath('classifier-ran').touch()\nprint('docs-only')\n")
        current = self.commit()
        for event in ("schedule", "workflow_dispatch"):
            # Even a classifier that always returns the skip token is never run.
            self.assert_workflow_scopes({}, current, docs_only=False, event_name=event)
            self.assertFalse((self.repo / "classifier-ran").exists())

    def test_scope_output_write_failure_preserves_scan_route(self):
        self.write("docs/article.md", "changed")
        event, merge = self.merge_event(self.commit())
        guard = "steps.scope.outcome != 'success' || steps.scope.outputs.docs_only != 'true'"
        for name in ("codeql.yml", "osv-scanner.yml"):
            env = self.environment("pull_request", event, merge)
            env["GITHUB_OUTPUT"] = str(self.root)  # writing to a directory fails
            result = self.run_scope_step(name, env, check=False)
            self.assertNotEqual(result.returncode, 0)
            workflow = (WORKFLOWS / name).read_text()
            scope = workflow.split("      - id: scope\n", 1)[1].split("      - ", 1)[0]
            self.assertIn("continue-on-error: true", scope)
            # Scope failure has outcome=failure but conclusion=success; the
            # exact guard runs the next step without bypassing checkout failure.
            self.assertEqual(workflow.count("if: " + guard + "\n"), 1)
            self.assertNotIn("if: ${{ always() && " + guard, workflow)
            if name == "osv-scanner.yml":
                self.assertIn("if: ${{ always() && (" + guard + ") }}", workflow)

    def test_scope_steps_identical(self):
        self.assertEqual(scope_step("codeql.yml"), scope_step("osv-scanner.yml"))


class ScopePrerequisiteTest(unittest.TestCase):
    def result_without_tool(self, tool, *, hosted, missing_file):
        def is_file(path):
            return not missing_file or path != Path(tool)

        def can_execute(path, mode):
            return missing_file or Path(path) != Path(tool)

        with (
            patch.object(Path, "is_file", is_file),
            patch("os.access", side_effect=can_execute),
            patch.dict(os.environ, GITHUB_ACTIONS="true" if hosted else "false"),
            patch("subprocess.check_output", side_effect=AssertionError("unexpected Git execution")) as git,
            patch("subprocess.run", side_effect=AssertionError("unexpected shell execution")) as command,
        ):
            result = unittest.TestResult()
            unittest.TestSuite([ScopeTest("test_regular_docs_only_push")]).run(result)
        git.assert_not_called()
        command.assert_not_called()
        self.assertEqual(result.testsRun, 0)
        return result

    def test_unsupported_local_fixture_class_is_explicitly_skipped(self):
        for tool in ("/usr/bin/git", "/bin/bash"):
            for missing_file in (True, False):
                with self.subTest(tool=tool, missing_file=missing_file):
                    result = self.result_without_tool(tool, hosted=False, missing_file=missing_file)
                    self.assertEqual(len(result.skipped), 1)
                    self.assertIn(tool, result.skipped[0][1])
                    self.assertIn("standalone local bootstrap", result.skipped[0][1])
                    self.assertTrue(result.wasSuccessful())

    def test_hosted_fixture_class_fails_if_required_tool_unavailable(self):
        for tool in ("/usr/bin/git", "/bin/bash"):
            for missing_file in (True, False):
                with self.subTest(tool=tool, missing_file=missing_file):
                    result = self.result_without_tool(tool, hosted=True, missing_file=missing_file)
                    self.assertEqual(len(result.skipped), 0)
                    self.assertEqual(len(result.errors), 1)
                    self.assertIn(tool, result.errors[0][1])
                    self.assertIn("Hosted advisory scope fixtures require", result.errors[0][1])
                    self.assertFalse(result.wasSuccessful())


if __name__ == "__main__":
    unittest.main()
