"""Fail when a plugin changed since the last release tag but its version did not.

Usage: python tools/check_version.py

Claude Code caches installed plugins by version, so a change shipped under the
same version never reaches users who already installed it. Run before tagging.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, encoding="utf-8").stdout.strip()


def version_at(ref: str, manifest: str) -> str | None:
    text = git("show", f"{ref}:{manifest}")
    return json.loads(text)["version"] if text else None


def main() -> None:
    tag = git("describe", "--tags", "--abbrev=0", "--match", "v*")
    if not tag:
        print("no release tag yet: nothing to compare")
        return
    failures = 0
    for manifest in sorted(ROOT.glob("plugins/*/.claude-plugin/plugin.json")):
        rel = manifest.relative_to(ROOT).as_posix()
        plugin_dir = manifest.parent.parent.relative_to(ROOT).as_posix()
        now = json.loads(manifest.read_text(encoding="utf-8"))["version"]
        changed = git("diff", "--name-only", tag, "--", plugin_dir)
        then = version_at(tag, rel)
        if changed and now == then:
            failures += 1
            print(f"{plugin_dir}: changed since {tag} but version is still {now}; bump .claude-plugin/plugin.json")
        else:
            print(f"{plugin_dir}: ok ({then} -> {now}, {'changed' if changed else 'unchanged'})")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    dstack_version = json.loads((ROOT / "plugins/dstack/.claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
    if f"## {dstack_version}" not in changelog:
        failures += 1
        print(f"CHANGELOG.md has no '## {dstack_version}' section")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
