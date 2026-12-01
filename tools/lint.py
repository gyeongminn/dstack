"""Fail on leftover upstream, Cursor-only, removed-skill, or private terms in shipped files, and on
broken links, unknown **skill** references, SKILL.md frontmatter and size limits, and unslop words.

Usage: python tools/lint.py [path ...]   (default: plugins/dstack)

Private terms (company names, internal paths) are read from `.dstack-private-terms`
at the repo root, one regex per line. That file is gitignored so the terms never ship.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (regex, fix hint). Matching is case-insensitive.
BANNED = [
    (r"\bcursor\b|\.cursor\b", "Cursor-only; use the Claude Code equivalent"),
    (r"poteto|pstack", "upstream name; use dstack names (mode, delegate, help, setup)"),
    (r"gemini|grok|codex", "non-Claude model; dstack is Claude-only"),
    (r"claude-(opus|fable|sonnet|haiku)-\d", "Cursor model slug; use `<model> <effort>`"),
    (r"\bgeneralPurpose\b", 'use subagent_type: "general-purpose"'),
    (r"\bAskQuestion\b", "use AskUserQuestion"),
    (r"\btodolist\b", "use TodoWrite"),
    (r"`Task`|\bTask (tool|subagent|call)", "use the Agent tool"),
    (r"readonly:\s*(true|false)", 'use subagent_type: "Explore" or "general-purpose"'),
    (r'environment:\s*"(cloud|local)"|cloud_base_branch', 'use isolation: "worktree"'),
    (r"agent-transcripts|\.mdc\b", "Cursor path; use ~/.claude/projects or ~/.claude/rules"),
    (r"cursor-team-kit|deslop|bugbot|control-ui|control-cli", "Cursor-only tool"),
    (r"babysit|autopilot|shipping playbook|worktree-cleanup", "removed playbook"),
    (r"visual-parity|opening-a-pr", "renamed playbook (output-parity, drafting-a-pr)"),
    (r"typescript-best-practices", "removed; use the csharp skill"),
    (r"ketchup-video|make-bot-ui|statechart", "removed skill"),
    (r"docs/harness|Claude Code adapter", "adapter removed; write Claude Code names directly"),
    (r"C:\\Users\\|~/Documents/GitHub", "personal path"),
]


# Attribution to the upstream project must survive the bans above.
ALLOWED = re.compile(r"homage to pstack|github\.com/cursor/plugins", re.IGNORECASE)


def private_terms() -> list[tuple[str, str]]:
    path = ROOT / ".dstack-private-terms"
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    return [(line.strip(), "private term") for line in lines if line.strip() and not line.startswith("#")]


LINK = re.compile(r"\]\(([^)\s]+)\)")


def broken_links(file: Path, line: str) -> list[str]:
    """Relative Markdown link targets that do not exist on disk."""
    out = []
    for target in LINK.findall(re.sub(r"`[^`]*`", "", line)):
        if re.match(r"[a-z]+:|#|<", target) or "<" in target:
            continue
        if not (file.parent / target.split("#")[0]).exists():
            out.append(target)
    return out


# unslop rule 7 and rule 31 words, checked in the English instruction files the plugin ships.
SLOP = re.compile(
    r"\b(additionally|crucial|delve|enhance|foster|landscape|pivotal|showcase|testament|underscore|vibrant"
    r"|utilize|leverage)\b(?!-)",
    re.IGNORECASE,
)
SKILL_REF = re.compile(r"\*\*([a-z][a-z0-9-]+)\*\* (?:skill|principle)")
NAME = re.compile(r"^[a-z0-9-]{1,64}$")


def slop_hits(file: Path, line: str) -> list[str]:
    """unslop's mechanical word rules, outside code spans and quoted examples."""
    parts = file.relative_to(ROOT).parts
    if file.suffix != ".md" or "docs" in parts or "unslop" in parts:
        return []
    prose = re.sub(r"`[^`]*`|\"[^\"]*\"", "", line)
    return [m.group(0) for m in SLOP.finditer(prose)]


def skill_ref_hits(file: Path, line: str) -> list[str]:
    """`the **x** skill` must name a skill folder; `the **x** principle` a principle-x folder."""
    skills = ROOT / "plugins" / "dstack" / "skills"
    return [
        n for n in SKILL_REF.findall(re.sub(r"\"[^\"]*\"", "", line))
        if not (skills / n).is_dir() and not (skills / f"principle-{n}").is_dir()
    ]


def frontmatter_hits(file: Path) -> list[str]:
    """Agent Skills limits: name pattern and folder match, description length, body length."""
    text = file.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        return ["no YAML frontmatter"]
    meta, body = m.groups()
    out = []
    name = re.search(r"^name:\s*(.+)$", meta, re.M)
    desc = re.search(r"^description:\s*(.+)$", meta, re.M)
    if not name or not NAME.match(name.group(1).strip()):
        out.append("name missing or not [a-z0-9-]{1,64}")
    elif name.group(1).strip() != file.parent.name:
        out.append(f"name '{name.group(1).strip()}' differs from folder '{file.parent.name}'")
    if not desc:
        out.append("description missing")
    elif len(desc.group(1).strip().strip('"')) > 1024:
        out.append(f"description is {len(desc.group(1).strip())} characters (limit 1024)")
    if len(body.splitlines()) > 500:
        out.append(f"body is {len(body.splitlines())} lines (limit 500)")
    return out


def scan(paths: list[Path]) -> int:
    rules = [(re.compile(rx, re.IGNORECASE), hint) for rx, hint in BANNED + private_terms()]
    hits = 0
    for base in paths:
        files = [base] if base.is_file() else sorted(p for p in base.rglob("*") if p.is_file())
        for file in files:
            try:
                text = file.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            rel = file.relative_to(ROOT).as_posix()
            if file.name == "SKILL.md":
                for problem in frontmatter_hits(file):
                    hits += 1
                    print(f"{rel}:1: {problem}")
            for number, line in enumerate(text.splitlines(), 1):
                if file.suffix == ".md":
                    for target in broken_links(file, line):
                        hits += 1
                        print(f"{rel}:{number}: '{target}' (broken relative link)")
                    for name in skill_ref_hits(file, line):
                        hits += 1
                        print(f"{rel}:{number}: '**{name}**' (no such skill or principle folder)")
                    for word in slop_hits(file, line):
                        hits += 1
                        print(f"{rel}:{number}: '{word}' (unslop word list; use the plain word)")
                line = ALLOWED.sub("", line)
                for rule, hint in rules:
                    match = rule.search(line)
                    if match:
                        hits += 1
                        rel = file.relative_to(ROOT).as_posix()
                        print(f"{rel}:{number}: '{match.group(0)}' ({hint})")
    return hits


def main() -> None:
    args = [ROOT / a for a in sys.argv[1:]] or [ROOT / "plugins" / "dstack"]
    hits = scan(args)
    print(f"{hits} hit(s)")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
