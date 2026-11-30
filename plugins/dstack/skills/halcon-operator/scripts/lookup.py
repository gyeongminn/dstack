"""Print the text of one HALCON operator reference page.

Reads `$HALCONROOT/doc/html/reference/operators/<operator>.html` from the local install.
When the install has no HTML reference, fetches the MVTec web reference for the same
version: `https://www.mvtec.com/doc/halcon/<MMmm>/en/<operator>.html` (24.11 -> 2411).

Usage: python lookup.py <operator> [--lang hdevelop,dotnet] [--root DIR] [--version 24.11]
  --lang     language variants to keep (hdevelop, c, cpp, dotnet, python), default hdevelop.
             Signature blocks show every listed language; names inside prose use the first one.
Exit codes: 0 found, 1 not found (close names printed), 2 bad input or no source.
Standard library only.
"""

import argparse
import difflib
import os
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

LANGS = {"hdevelop", "c", "cpp", "dotnet", "python"}
BLOCK = {"p", "div", "br", "li", "tr", "table", "pre", "dt", "dd", "ul", "ol", "dl", "h1", "h2", "h3", "h4", "h5", "h6"}
HIDDEN = {"style", "script", "svg"}
VOID = {"br", "img", "hr", "input", "meta", "link", "area", "base", "col", "source", "wbr"}


class PageText(HTMLParser):
    """Collect visible text, one block element per line, dropping other language variants."""

    def __init__(self, langs: list[str]):
        super().__init__(convert_charrefs=True)
        self.langs = set(langs)
        self.prose_lang = langs[0]
        self.parts: list[str] = []
        self.skip_tag: str | None = None
        self.skip_depth = 0
        self.pre = 0

    def handle_starttag(self, tag, attrs):
        if self.skip_tag:
            if tag == self.skip_tag:
                self.skip_depth += 1
            return
        variant = dict(attrs).get("data-if")
        # Inline spans repeat each name once per language; keep one so prose reads "threshold", not "thresholdThreshold".
        allowed = {self.prose_lang} if tag == "span" else self.langs
        if tag in HIDDEN or (variant and variant not in allowed and tag not in VOID):
            self.skip_tag, self.skip_depth = tag, 1
            return
        if tag == "pre":
            self.pre += 1
        if tag in BLOCK:
            self.parts.append("\n")
        if tag in {"h1", "h2", "h3"}:
            self.parts.append("#" * int(tag[1]) + " ")

    def handle_endtag(self, tag):
        if self.skip_tag:
            if tag == self.skip_tag:
                self.skip_depth -= 1
                if self.skip_depth == 0:
                    self.skip_tag = None
            return
        if tag == "pre":
            self.pre = max(0, self.pre - 1)
        if tag in BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.skip_tag:
            return
        self.parts.append(data if self.pre else re.sub(r"\s+", " ", data))

    def text(self) -> str:
        lines = [line.strip() for line in "".join(self.parts).splitlines()]
        return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def detect_version(root: Path | None) -> str | None:
    if root is None:
        return None
    version_file = root / "version.txt"
    if version_file.is_file():
        tokens = version_file.read_text(encoding="utf-8", errors="replace").split()
        if tokens and re.fullmatch(r"\d+(\.\d+)+", tokens[0]):
            return tokens[0]
    match = re.search(r"\d+\.\d+", root.name)
    return match.group(0) if match else None


def web_url(version: str, operator: str) -> str:
    major, minor = version.split(".")[:2]
    return f"https://www.mvtec.com/doc/halcon/{int(major):02d}{int(minor):02d}/en/{operator}.html"


def close_names(operators_dir: Path, operator: str) -> list[str]:
    names = sorted(p.stem for p in operators_dir.glob("*.html"))
    partial = [n for n in names if operator.lower() in n.lower()]
    return partial[:30] or difflib.get_close_matches(operator, names, n=10, cutoff=0.6)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("operator")
    parser.add_argument("--lang", default="hdevelop")
    parser.add_argument("--root", help="HALCON install folder (default: $HALCONROOT)")
    parser.add_argument("--version", help="HALCON version such as 24.11, when no install is found")
    args = parser.parse_args()

    # The name becomes a file path and a URL, so accept only operator-shaped names.
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", args.operator):
        print(f"Not an operator name: {args.operator!r}", file=sys.stderr)
        sys.exit(2)
    langs = [lang.strip().lower() for lang in args.lang.split(",") if lang.strip()]
    if not langs or not set(langs) <= LANGS:
        print(f"Bad --lang {args.lang!r}. Use a comma list of {sorted(LANGS)}.", file=sys.stderr)
        sys.exit(2)

    root_arg = args.root or os.environ.get("HALCONROOT")
    root = Path(root_arg) if root_arg else None
    version = args.version or detect_version(root)
    operators_dir = root / "doc" / "html" / "reference" / "operators" if root else None

    if operators_dir and operators_dir.is_dir():
        page = operators_dir / f"{args.operator}.html"
        if not page.is_file():
            print(f"No operator '{args.operator}' in the HALCON {version or ''} reference at {operators_dir}.")
            names = close_names(operators_dir, args.operator)
            if names:
                print("Close names: " + ", ".join(names))
            sys.exit(1)
        source, html = str(page), page.read_text(encoding="utf-8", errors="replace")
    elif version:
        source = web_url(version, args.operator)
        request = urllib.request.Request(source, headers={"User-Agent": "dstack-halcon-operator"})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                html = response.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as error:
            print(f"{source} returned HTTP {error.code}. The operator may not exist in HALCON {version}.")
            sys.exit(1)
        except urllib.error.URLError as error:
            print(f"Cannot reach {source}: {error.reason}", file=sys.stderr)
            sys.exit(2)
    else:
        print("No local HALCON reference and no version. Set HALCONROOT or pass --version 24.11.", file=sys.stderr)
        sys.exit(2)

    extractor = PageText(langs)
    extractor.feed(html)
    print(f"source: {source}")
    print(f"version: {version or 'unknown'}")
    print()
    print(extractor.text())


if __name__ == "__main__":
    main()
