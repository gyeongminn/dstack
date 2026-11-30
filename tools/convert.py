"""Mechanical Cursor/pstack -> Claude Code/dstack substitutions over plugins/dstack.

Usage: python tools/convert.py
Idempotent: every replacement's output no longer matches its pattern.
Context-dependent leftovers are left for hand edits; tools/lint.py lists them.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "plugins" / "dstack"

# Ordered: specific patterns before general ones.
# Slash-led names skip matches inside paths (../create-verification-skill/) so reruns keep links intact.
SUBSTITUTIONS = [
    # Adapter pointer lines: the adapter is gone, skills use Claude Code names directly.
    (r"In Claude Code, read \[the Claude Code adapter\]\([^)]*\) once per session before you follow this skill\. It maps the Cursor names in pstack skills to Claude Code\.\n\n?", ""),
    # Model slugs -> role values.
    (r"`?claude-opus-5-5-(xhigh|high|medium|low)-fast`?", r"`opus \1`"),
    (r"`?claude-fable-5-2-(xhigh|high|medium|low)`?", r"`fable \1`"),
    # Rule file.
    (r"`?~/\.cursor/rules/pstack-models\.mdc`?", "`~/.claude/rules/dstack-models.md`"),
    (r"pstack-models\.mdc", "dstack-models.md"),
    # Names.
    (r'subagent_type: "poteto-agent"', 'subagent_type: "dstack:delegate"'),
    (r"`poteto-agent`", "`dstack:delegate`"),
    (r"poteto-agent", "delegate"),
    (r"(?<![\w./:-])/poteto-mode", "/dstack:mode"),
    (r"poteto-mode", "mode"),
    (r"(?<![\w./:-])/poteto-help", "/dstack:help"),
    (r"poteto-help", "help"),
    (r"(?<![\w./:-])/setup-pstack", "/dstack:setup"),
    (r"setup-pstack", "setup"),
    (r"(?<![\w./:-])/create-verification-skill", "/dstack:create-verification-skill"),
    (r"(?<![\w./:-])/maintain-verification-skill", "/dstack:maintain-verification-skill"),
    # Subagent fields.
    (r"subagent_type: generalPurpose", 'subagent_type: "general-purpose"'),
    (r"\bgeneralPurpose\b", "general-purpose"),
    (r"\bAskQuestion\b", "AskUserQuestion"),
    (r"Spawn `Task`", "Spawn `Agent`"),
    (r"the Task tool", "the Agent tool"),
    (r"\bTask subagent", "subagent"),
    (r"every `Task` call", "every `Agent` call"),
    (r"\bTask call\b", "Agent call"),
    # Todo list.
    (r"the todolist tool", "TodoWrite"),
    (r"\ba todolist\b", "a TodoWrite list"),
    (r"\btodolist\b", "TodoWrite list"),
    # Paths.
    (r"~/\.cursor/skills/", "~/.claude/skills/"),
    (r"\.cursor/skills/", ".claude/skills/"),
    # Built-ins that exist in Claude Code under the same name.
    (r"Cursor's `/loop` command \(a built-in, not a [a-z]+ skill\)", "the `/loop` command"),
    (r"Cursor's `/loop` command", "the `/loop` command"),
]

COMPILED = [(re.compile(rx), repl) for rx, repl in SUBSTITUTIONS]


def convert(text: str) -> str:
    for rule, repl in COMPILED:
        text = rule.sub(repl, text)
    return text


def main() -> None:
    changed = 0
    for path in sorted(DEST.rglob("*")):
        if not path.is_file():
            continue
        try:
            before = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        after = convert(before)
        if after != before:
            path.write_text(after, encoding="utf-8", newline="")
            changed += 1
    print(f"converted {changed} file(s)")


if __name__ == "__main__":
    main()
