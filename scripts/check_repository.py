#!/usr/bin/env python3
"""Validate repository bootstrap artifacts, not payment runtime behavior."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path


def bootstrap_git():
    """Keep hosted validation pinned and retain the local contributor contract."""
    system_git = Path("/usr/bin/git")
    if system_git.is_file() and os.access(system_git, os.X_OK):
        return str(system_git)
    if os.environ.get("GITHUB_ACTIONS") == "true":
        raise SystemExit("Hosted bootstrap requires executable /usr/bin/git")
    # Only local contributors on platforms without system Git use their own
    # installed Git. This bootstrap check is not the advisory scope classifier.
    local_git = shutil.which("git")
    if not local_git:
        raise SystemExit("Local bootstrap requires Git on PATH")
    return str(Path(local_git).absolute())


root = Path(__file__).resolve().parents[1]
tracked = subprocess.check_output([bootstrap_git(), "ls-files", "-z"], cwd=root,
                                  shell=False).decode().split("\0")
paths = {Path(name) for name in tracked if name}
required = {
    Path("README.md"), Path("LICENSE"), Path("AGENTS.md"),
    Path("GOVERNANCE.md"), Path("CONTRIBUTING.md"), Path("SECURITY.md"),
    Path("docs/engineering/execution.md"), Path("docs/engineering/dependencies.md"),
    Path(".github/dependabot.yml"), Path(".github/dependency-update-policy.json"),
    Path(".github/workflows/ci.yml"), Path("scripts/check_repository.py"),
}
errors = []
for path in sorted(required):
    if path not in paths or not (root / path).is_file() or not (root / path).read_text().strip():
        errors.append(f"missing or empty required artifact: {path}")

for path in sorted(p for p in paths if p.suffix == ".md"):
    for target in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", (root / path).read_text()):
        if target.startswith(("https://", "http://", "mailto:", "#")):
            continue
        resolved = (root / path.parent / target.split("#", 1)[0]).resolve()
        if not resolved.is_relative_to(root) or resolved.relative_to(root) not in paths:
            errors.append(f"untracked or invalid local link: {path} -> {target}")

inventory_path = root / ".github/dependency-update-policy.json"
if inventory_path.is_file():
    inventory = json.loads(inventory_path.read_text())
    if inventory.get("schema") != "engineering-governance/dependency-update-policy/v1":
        errors.append("unexpected dependency inventory schema")
    ids = set()
    covered = set()
    for entry in inventory.get("entries", []):
        if not entry.get("id") or entry["id"] in ids:
            errors.append("missing or duplicate dependency inventory id")
        ids.add(entry.get("id"))
        if entry.get("strategy") not in {"DEPENDABOT", "CHANNEL", "UPDATE_PR", "REVIEWED_FREEZE"}:
            errors.append(f"invalid update strategy: {entry.get('id')}")
        for path in entry.get("source_paths", []):
            if Path(path) not in paths:
                errors.append(f"untracked dependency inventory source: {path}")
            covered.add(Path(path))
    workflows = {p for p in paths if p.parent == Path(".github/workflows") and p.suffix in {".yml", ".yaml"}}
    for path in sorted(workflows - covered):
        errors.append(f"workflow missing dependency inventory: {path}")

if errors:
    raise SystemExit("\n".join(errors))
print("PASS: bootstrap required artifacts, tracked local Markdown links, and dependency inventory coverage")
