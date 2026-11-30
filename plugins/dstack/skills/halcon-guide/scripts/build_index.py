"""Build a local, searchable text cache of the HALCON PDF manuals installed on this machine.

dstack ships no manual text. This script reads the user's own installed copy under
`$HALCONROOT/doc/pdf` and writes, outside any repo:

  <cache>/<manual>.md   one text file per manual, with `[page N]` markers and the
                        PDF outline inserted as Markdown headings
  <cache>/INDEX.md      one line per heading: `<manual>.md:<line> <## title> (p. N)`

The default cache is `%LOCALAPPDATA%/dstack/halcon/<version>/` on Windows, else
`$XDG_CACHE_HOME` or `~/.cache`. INDEX.md is written last, so its presence means a
complete build. An existing build is kept unless `--force` is given.

Requires one pip package: `pip install pypdf`.

Usage: python build_index.py [--root DIR] [--out DIR] [--force]
The last line printed is the cache directory.
"""

import argparse
import os
import re
import sys
import time
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:
    sys.exit("pypdf is missing. Run: python -m pip install pypdf")


def halcon_root(arg: str | None) -> Path:
    root = arg or os.environ.get("HALCONROOT")
    if not root:
        sys.exit("HALCONROOT is not set. Pass --root <HALCON install folder>.")
    path = Path(root)
    if not (path / "doc" / "pdf").is_dir():
        sys.exit(f"No doc/pdf folder under {path}. Install the HALCON documentation or pass --root.")
    return path


def halcon_version(root: Path) -> str | None:
    version_file = root / "version.txt"
    if version_file.is_file():
        tokens = version_file.read_text(encoding="utf-8", errors="replace").split()
        if tokens and re.fullmatch(r"\d+(\.\d+)+", tokens[0]):
            return tokens[0]
    match = re.search(r"\d+\.\d+", root.name)
    return match.group(0) if match else None


def default_cache(version: str) -> Path:
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return Path(base) / "dstack" / "halcon" / version


def outline(reader: PdfReader) -> list[tuple[int, int, str]]:
    """Flatten the PDF bookmarks into (page index, level, title), skipping entries with no resolvable page."""
    entries = []

    def walk(items, level):
        for item in items:
            if isinstance(item, list):
                walk(item, level + 1)
                continue
            page = reader.get_destination_page_number(item)
            if page is not None and page >= 0:
                entries.append((page, level, " ".join(str(item.title).split())))

    walk(reader.outline, 1)
    return entries


def squash(text: str) -> str:
    return re.sub(r"[^0-9a-z]+", "", text.lower())


def heading_line(lines: list[str], start: int, title: str) -> int:
    """Index of the page line where the heading text appears, searching from start; start if not found."""
    bare = squash(re.sub(r"^[\d.]+\s+", "", title))
    if not bare:
        return start
    for i in range(start, len(lines)):
        line = squash(lines[i])
        # A line ending in the title catches "2.1 Title"; a long prefix catches a title wrapped over two lines.
        if line and (line.endswith(bare) or (len(line) >= 12 and bare.startswith(line))):
            return i
    return start


def convert(pdf: Path, rel: str, version: str) -> tuple[list[str], list[tuple[int, str, int]]]:
    """Return the manual's text lines and its headings as (line number, heading line, page number)."""
    reader = PdfReader(pdf)
    by_page: dict[int, list[tuple[int, str]]] = {}
    for page, level, title in outline(reader):
        by_page.setdefault(page, []).append((level, title))

    out = [
        f"# {pdf.stem}",
        "",
        f"Source: {rel}, {len(reader.pages)} pages, HALCON {version}. Local cache built by dstack; do not commit or share.",
        "",
    ]
    headings = []
    for index, page in enumerate(reader.pages):
        out.append(f"[page {index + 1}]")
        lines = [line.rstrip() for line in (page.extract_text() or "").splitlines()]
        pos = 0
        for level, title in by_page.get(index, []):
            at = heading_line(lines, pos, title)
            out.extend(lines[pos:at])
            out.append("")
            out.append(f"{'#' * min(level + 1, 6)} {title}")
            headings.append((len(out), out[-1], index + 1))
            out.append("")
            pos = at
        out.extend(lines[pos:])
        out.append("")
    return out, headings


def write_atomic(path: Path, lines: list[str]) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", help="HALCON install folder (default: $HALCONROOT)")
    parser.add_argument("--out", help="cache folder (default: per-user cache, by version)")
    parser.add_argument("--force", action="store_true", help="rebuild even if INDEX.md exists")
    args = parser.parse_args()

    root = halcon_root(args.root)
    version = halcon_version(root)
    if not version and not args.out:
        sys.exit(f"Cannot detect the HALCON version of {root}. Pass --out to name the cache folder yourself.")
    version = version or "unknown"
    cache = Path(args.out) if args.out else default_cache(version)
    index_path = cache / "INDEX.md"
    if index_path.is_file() and not args.force:
        print(f"Index already built for HALCON {version}. Pass --force to rebuild.")
        print(cache)
        return

    pdf_root = root / "doc" / "pdf"
    pdfs = sorted(pdf_root.rglob("*.pdf"))
    if not pdfs:
        sys.exit(f"No PDF manuals under {pdf_root}.")
    stems = [p.stem for p in pdfs]
    if len(set(stems)) != len(stems):
        sys.exit("Two manuals share a file name; the cache keys files by name. Rename one or pass --root to a narrower folder.")

    cache.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    summary = []
    index = []
    for pdf in pdfs:
        rel = pdf.relative_to(root).as_posix()
        name = f"{pdf.stem}.md"
        t0 = time.perf_counter()
        lines, headings = convert(pdf, rel, version)
        write_atomic(cache / name, lines)
        summary.append(f"| `{name}` | `{rel}` | {len(lines)} | {len(headings)} |")
        index.extend(f"{name}:{line} {heading} (p. {page})" for line, heading, page in headings)
        print(f"{name}: {len(headings)} headings, {len(lines)} lines, {time.perf_counter() - t0:.1f}s", file=sys.stderr)

    header = [
        f"# HALCON {version} manual index",
        "",
        f"Built from `{pdf_root.as_posix()}` by dstack's halcon-guide `build_index.py`. Local cache; do not commit or share.",
        "",
        "Each heading line reads `<file>:<line> <heading as written in the file> (p. <page>)`. Grep this file for a topic,",
        "then Read `<file>` from about `<line>` for 100 to 200 lines.",
        "",
        "## Manuals",
        "",
        "| file | source | lines | headings |",
        "|---|---|---|---|",
        *summary,
        "",
        "## Headings",
        "",
    ]
    write_atomic(index_path, header + index)

    size = sum(p.stat().st_size for p in cache.glob("*.md"))
    elapsed = time.perf_counter() - started
    print(f"Built {len(pdfs)} manuals, {len(index)} headings, {size / 1_048_576:.1f} MiB in {elapsed:.0f}s.")
    print(cache)


if __name__ == "__main__":
    main()
