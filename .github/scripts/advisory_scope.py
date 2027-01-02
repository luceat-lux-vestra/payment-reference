"""Prove an advisory scan is unnecessary using the complete checked-out Git diff."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

SHA = re.compile(r"[0-9a-f]{40}\Z")
# Only the repository's documentation locations qualify. Revisit this scope
# before introducing a build or scanner that consumes Markdown as source/input.
ROOT_MARKDOWN = {b"AGENTS.md", b"CONTRIBUTING.md", b"GOVERNANCE.md", b"README.md", b"SECURITY.md"}


def git(*args):
    # The hosted Linux and supported macOS paths supply system Git here.
    # This executable must not be selected from the caller's PATH.
    return subprocess.check_output(["/usr/bin/git", *args], shell=False)


def exact_sha(value):
    if not isinstance(value, str) or not SHA.fullmatch(value) or value == "0" * 40:
        raise ValueError("missing or invalid revision")
    return value


def regular_markdown(path):
    path.decode("utf-8")  # Invalid names cannot establish a documentation-only scope.
    return (
        not any(byte < 32 or byte == 127 for byte in path)
        and b"\\" not in path
        and (path in ROOT_MARKDOWN or (path.startswith(b"docs/") and path.endswith(b".md")))
    )


def markdown_diff(before, after):
    # --no-renames exposes both sides of a rename; --raw also exposes mode changes
    # and submodules. NUL framing has no filename or GitHub API 300-file limit.
    raw = git("diff", "--raw", "--no-abbrev", "-z", "--no-renames", "--no-ext-diff",
              "--ignore-submodules=none", before, after, "--")
    if not raw or not raw.endswith(b"\0"):
        return False
    records = raw[:-1].split(b"\0")
    if len(records) % 2:
        return False
    for header, path in zip(records[::2], records[1::2]):
        fields = header.split()
        if len(fields) != 5:
            return False
        old_mode, new_mode, _, _, status = fields
        if (old_mode, new_mode, status) not in {
            (b":000000", b"100644", b"A"),
            (b":100644", b"100644", b"M"),
            (b":100644", b"000000", b"D"),
        } or not regular_markdown(path):
            return False
    return True


def push_docs_only(event, current):
    before, after = exact_sha(event["before"]), exact_sha(event["after"])
    if current != after or event.get("forced") is True:
        return False
    git("merge-base", "--is-ancestor", before, after)
    return markdown_diff(before, after)


def pull_request_docs_only(event, current):
    pull = event["pull_request"]
    base, head = exact_sha(pull["base"]["sha"]), exact_sha(pull["head"]["sha"])
    # Bind the diff to the actual PR merge checkout, not a moving branch ref.
    # Also inspect the full PR-head diff so a merge resolution cannot hide a
    # non-documentation change that disappears in the merge tree.
    parents = git("rev-list", "--parents", "-n", "1", current).decode().split()
    if parents != [current, base, head]:
        return False
    common = git("merge-base", "--all", base, head).decode().split()
    return (
        len(common) == 1
        and markdown_diff(exact_sha(common[0]), head)
        and markdown_diff(base, current)
    )


def docs_only(event_name, event, checkout):
    if event_name not in {"pull_request", "push"}:
        return False  # weekly/manual scans must discover new advisories
    current = exact_sha(checkout)
    if git("rev-parse", "HEAD").decode().strip() != current:
        return False
    if event_name == "push":
        return push_docs_only(event, current)
    return pull_request_docs_only(event, current)


def main():
    try:
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
        skip = docs_only(os.environ["GITHUB_EVENT_NAME"], event, os.environ["GITHUB_SHA"])
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as error:
        print(f"Advisory scope could not be proven; scanning: {type(error).__name__}", file=sys.stderr)
        skip = False
    print("docs-only" if skip else "scan")


if __name__ == "__main__":
    main()
