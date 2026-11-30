"""One-time import of upstream humanize-korean (epoko77-ai/im-not-ai, MIT) as plugins/korean-prose.

Usage: python tools/import_korean_prose.py <im-not-ai-checkout> [--force]

Copies only what the Claude Code plugin loads or its skills call (skills, agents, scripts, tests).
Other harnesses (Codex, Gemini, Copilot) and repo tooling stay behind.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "plugins" / "korean-prose"
KEEP_DIRS = ["skills", "agents", "scripts", "tests"]
KEEP_FILES = ["LICENSE", "CONTRIBUTORS.md", "README.md"]


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    src = Path(sys.argv[1]).resolve()
    if DEST.exists():
        if "--force" not in sys.argv:
            raise SystemExit(f"refusing to overwrite {DEST} (use --force)")
        shutil.rmtree(DEST)

    for name in KEEP_DIRS:
        shutil.copytree(src / name, DEST / name, ignore=shutil.ignore_patterns("__pycache__"))
    for name in KEEP_FILES:
        shutil.copy2(src / name, DEST / name)

    manifest = json.loads((src / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    commit = subprocess.run(["git", "-C", str(src), "rev-parse", "HEAD"],
                            capture_output=True, text=True, check=True).stdout.strip()
    upstream_version = manifest["version"]
    manifest["name"] = "korean-prose"
    manifest["version"] = f"{upstream_version}-dstack.1"
    manifest["description"] = (
        "dstack fork of humanize-korean (epoko77-ai/im-not-ai): "
        "rewrites AI-sounding Korean prose without changing its content."
    )
    (DEST / ".claude-plugin").mkdir(parents=True)
    (DEST / ".claude-plugin" / "plugin.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (DEST / "UPSTREAM").write_text(
        f"repo: https://github.com/epoko77-ai/im-not-ai\nversion: {upstream_version}\ncommit: {commit}\n",
        encoding="utf-8")
    print(f"imported korean-prose from {upstream_version} ({commit[:12]})")


if __name__ == "__main__":
    main()
