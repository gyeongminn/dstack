"""Shared pieces of the docgen scripts: a small Markdown block parser and an atomic replace.

The parser covers the subset lab documents use: ATX headings, paragraphs, bullet and
numbered lists, pipe tables, image-only lines, fenced code, and block quotes. YAML front
matter and HTML comments are dropped, as pandoc drops them for docx.
"""

from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

# Windows pipes default to the ANSI code page; agent shells read them as UTF-8.
for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8")


@dataclass(frozen=True)
class Heading:
    level: int
    text: str


@dataclass(frozen=True)
class Paragraph:
    text: str


@dataclass(frozen=True)
class ListItem:
    depth: int
    marker: str  # "" for a bullet; the source marker, such as "1.", for a numbered item
    text: str


@dataclass(frozen=True)
class Table:
    header: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class Image:
    path: Path
    alt: str


@dataclass(frozen=True)
class Code:
    text: str


Block = Heading | Paragraph | ListItem | Table | Image | Code

HEADING = re.compile(r"^(#{1,6})\s+(.*?)(?:\s+#+)?\s*$")
LIST = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
IMAGE = re.compile(r'^!\[([^\]]*)\]\(\s*<?([^)>]+?)>?(?:\s+"[^"]*")?\s*\)$')
FENCE = re.compile(r"^\s*(```|~~~)")
TABLE_SEP = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")
RULE = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")
COMMENT = re.compile(r"<!--.*?-->", re.S)
FRONT_MATTER = re.compile(r"\A---[ \t]*\n.*?\n(?:---|\.\.\.)[ \t]*(?:\n|\Z)", re.S)

LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
CODE_SPAN = re.compile(r"`([^`]*)`")
BOLD = re.compile(r"\*\*(.+?)\*\*")
EM = re.compile(r"(?<![*\w])\*(?![\s*])(.+?)(?<![\s*])\*(?![*\w])")
ESCAPE = re.compile(r"\\([\\`*_{}\[\]()#+\-.!|~<>])")


def fail(message: str) -> None:
    print(f"docgen: {message}", file=sys.stderr)
    sys.exit(2)


def parse(text: str, base: Path) -> list[Block]:
    """Parse Markdown into blocks; relative image paths resolve against `base`."""
    text = COMMENT.sub("", FRONT_MATTER.sub("", text.replace("\r\n", "\n"), count=1))
    lines = [line.expandtabs(4) for line in text.split("\n")]
    blocks: list[Block] = []
    para: list[str] = []
    indents: list[int] = []
    prev_blank = True

    def flush() -> None:
        if para:
            blocks.append(Paragraph(" ".join(para)))
            para.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        blank = not stripped
        if blank:
            flush()
        elif fence := FENCE.match(line):
            flush()
            indents.clear()
            body = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith(fence.group(1)):
                body.append(lines[i])
                i += 1
            blocks.append(Code("\n".join(body)))
        elif heading := HEADING.match(line):
            flush()
            indents.clear()
            blocks.append(Heading(len(heading.group(1)), heading.group(2)))
        elif stripped.startswith("|") and i + 1 < len(lines) and TABLE_SEP.match(lines[i + 1]):
            flush()
            indents.clear()
            header = cells(line)
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                row = cells(lines[i])
                rows.append(tuple((row + [""] * len(header))[: len(header)]))
                i += 1
            blocks.append(Table(tuple(header), tuple(rows)))
            prev_blank = False
            continue
        elif image := IMAGE.match(stripped):
            flush()
            indents.clear()
            path = Path(unquote(image.group(2).strip()))
            blocks.append(Image(path if path.is_absolute() else base / path, image.group(1)))
        elif RULE.match(line):
            flush()
            indents.clear()
        elif item := LIST.match(line):
            flush()
            indent = len(item.group(1))
            while indents and indent < indents[-1]:
                indents.pop()
            if not indents or indent > indents[-1]:
                indents.append(indent)
            marker = "" if item.group(2) in ("-", "*", "+") else item.group(2)
            blocks.append(ListItem(len(indents) - 1, marker, item.group(3).strip()))
        elif blocks and isinstance(blocks[-1], ListItem) and not para and (not prev_blank or line.startswith(" ")):
            last = blocks[-1]
            blocks[-1] = ListItem(last.depth, last.marker, f"{last.text} {stripped}")
        else:
            indents.clear()
            para.append(stripped.lstrip(">").strip() if stripped.startswith(">") else stripped)
        prev_blank = blank
        i += 1
    flush()
    return blocks


def cells(line: str) -> list[str]:
    inner = line.strip().removeprefix("|").removesuffix("|")
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", inner)]


def runs(text: str) -> list[tuple[str, bool]]:
    """Split inline Markdown into (text, bold) runs, dropping link, code, and emphasis markup."""
    text = CODE_SPAN.sub(r"\1", LINK.sub(r"\1", text))
    out: list[tuple[str, bool]] = []
    pos = 0
    for match in BOLD.finditer(text):
        out.append((text[pos : match.start()], False))
        out.append((match.group(1), True))
        pos = match.end()
    out.append((text[pos:], False))
    return [(ESCAPE.sub(r"\1", EM.sub(r"\1", chunk)), bold) for chunk, bold in out if chunk]


def plain(text: str) -> str:
    return "".join(chunk for chunk, _ in runs(text))


def temp_beside(target: Path) -> Path:
    """The scratch file a script writes before renaming it onto `target`.

    The name is fixed, so a rerun after a crash overwrites the leftover instead of adding one.
    """
    return target.with_name(f"{target.stem}.tmp{target.suffix}")


def replace_into(tmp: Path, target: Path) -> None:
    try:
        os.replace(tmp, target)
    except PermissionError:
        tmp.unlink(missing_ok=True)
        fail(f"cannot overwrite {target}; close it in the app that has it open, then rerun")


def read_source(src: Path) -> str:
    if not src.is_file():
        fail(f"input not found: {src}")
    return src.read_text(encoding="utf-8-sig")
