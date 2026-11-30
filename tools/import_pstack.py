"""One-time import of the reviewed pstack subset into plugins/dstack.

Usage: python tools/import_pstack.py <pstack-root> [--force]

The IMPORT table is the reviewed verdict list. Files not listed are not imported.
Refuses to overwrite existing files unless --force, because later edits live in the copies.
"""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "plugins" / "dstack"

KEEP_SKILLS = [
    "architect", "arena", "automate-me", "benchmark-checklist", "blast-radius", "bro",
    "correct", "create-verification-skill", "figure-it-out", "how", "in-your-own-words",
    "interrogate", "ketchup", "maintain-verification-skill", "no-comments", "recall",
    "reflect", "sharpen", "show-me-your-work", "swarm", "tdd", "teach",
    "technical-writing", "unslop", "why",
]

RENAMED_SKILLS = {"poteto-mode": "mode", "poteto-help": "help", "setup-pstack": "setup"}

PLAYBOOKS = {
    "investigation": "investigation", "bug-fix": "bug-fix", "perf-issue": "perf-issue",
    "hillclimb": "hillclimb", "runtime-forensics": "runtime-forensics",
    "trace-forensics": "trace-forensics", "feature": "feature", "refactoring": "refactoring",
    "prototype": "prototype", "visual-parity": "output-parity",
    "authoring-a-skill": "authoring-a-skill", "eval": "eval",
    "autonomous-run": "autonomous-run", "session-pickup": "session-pickup",
    "pause-safely": "pause-safely", "multi-phase-plan": "multi-phase-plan",
    "opening-a-pr": "drafting-a-pr",
}

# Paths inside poteto-mode that belong to dropped playbooks (babysit, worktree-cleanup).
MODE_SKIP = {"playbooks", "scripts", "references"}


def copy(src: Path, dst: Path, force: bool) -> None:
    if dst.exists() and not force:
        raise SystemExit(f"refusing to overwrite {dst} (use --force)")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_tree(src: Path, dst: Path, force: bool, skip: set[str] = frozenset()) -> None:
    for path in src.rglob("*"):
        rel = path.relative_to(src)
        if rel.parts[0] in skip or not path.is_file():
            continue
        copy(path, dst / rel, force)


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    pstack = Path(sys.argv[1]).expanduser().resolve()
    force = "--force" in sys.argv
    skills = pstack / "skills"

    for name in KEEP_SKILLS:
        copy_tree(skills / name, DEST / "skills" / name, force)
    for name in sorted(p.name for p in skills.glob("principle-*")):
        copy_tree(skills / name, DEST / "skills" / name, force)
    for old, new in RENAMED_SKILLS.items():
        skip = MODE_SKIP if old == "poteto-mode" else frozenset()
        copy_tree(skills / old, DEST / "skills" / new, force, skip)
    for old, new in PLAYBOOKS.items():
        copy(skills / "poteto-mode" / "playbooks" / f"{old}.md",
             DEST / "skills" / "mode" / "playbooks" / f"{new}.md", force)

    copy(pstack / "agents" / "poteto-agent.md", DEST / "agents" / "delegate.md", force)
    copy(pstack / "agents" / "comment-sicko.md", DEST / "agents" / "comment-sicko.md", force)
    copy(pstack / "docs" / "harness" / "orca.md", DEST / "docs" / "orca.md", force)
    print(f"imported into {DEST}")


if __name__ == "__main__":
    main()
