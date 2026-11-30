"""Render Markdown to .docx with pandoc.

Usage:
    python md_to_docx.py IN.md OUT.docx [--reference-doc LAB.docx]
    python md_to_docx.py --emit-reference OUT.docx

pandoc takes styles, page size, and margins from the reference doc. Without
--reference-doc the script builds a default one with python-docx (A4, 25 mm margins,
Malgun Gothic for Korean text) beside the output and deletes it afterwards.
--emit-reference writes that default so a lab can restyle it in Word and pass it back.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from common import fail, replace_into, temp_beside

EAST_ASIA_FONT = "맑은 고딕"
PANDOC_STYLES = (
    ("Body Text", "Normal"),
    ("First Paragraph", "Body Text"),
    ("Compact", "Body Text"),
    ("Captioned Figure", "Normal"),
    ("Image Caption", "Normal"),
    ("Table Caption", "Normal"),
)


def build_reference(path: Path) -> None:
    try:
        from docx import Document
        from docx.enum.style import WD_STYLE_TYPE
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml.ns import qn
        from docx.shared import Mm, Pt
    except ImportError:
        fail("python-docx is missing; run: pip install python-docx")

    doc = Document()
    for section in doc.sections:
        section.page_width, section.page_height = Mm(210), Mm(297)
        section.left_margin = section.right_margin = Mm(25)
        section.top_margin = section.bottom_margin = Mm(25)

    # pandoc writes these paragraph styles; defining them lets a lab restyle them in Word.
    for name, base in PANDOC_STYLES:
        if name not in doc.styles:
            doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH).base_style = doc.styles[base]
    doc.styles["Compact"].paragraph_format.space_before = Pt(2)
    doc.styles["Compact"].paragraph_format.space_after = Pt(2)
    for name in ("Captioned Figure", "Image Caption", "Table Caption"):
        doc.styles[name].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.styles["Image Caption"].font.italic = True

    styles = doc.styles.element
    # A theme attribute outranks an explicit font name, so drop it where it is set.
    for fonts in styles.xpath(".//w:rFonts"):
        fonts.attrib.pop(qn("w:eastAsiaTheme"), None)
        fonts.set(qn("w:eastAsia"), EAST_ASIA_FONT)
    for lang in styles.xpath("./w:docDefaults/w:rPrDefault/w:rPr/w:lang"):
        lang.set(qn("w:eastAsia"), "ko-KR")
    doc.save(str(path))


def render(src: Path, out: Path, reference: Path | None) -> None:
    pandoc = shutil.which("pandoc")
    if not pandoc:
        fail("pandoc is not on PATH; install it from https://pandoc.org/installing.html")
    if not src.is_file():
        fail(f"input not found: {src}")
    if reference is not None and not reference.is_file():
        fail(f"reference doc not found: {reference}")

    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = temp_beside(out)
    default_ref = out.with_name(f"{out.stem}.reference.tmp.docx")
    try:
        if reference is None:
            build_reference(default_ref)
            reference = default_ref
        result = subprocess.run(
            # -smart keeps "--" and quotes as typed, matching the pptx and hwp output.
            [pandoc, str(src), "--from", "markdown-smart", "--output", str(tmp),
             f"--resource-path={src.parent}", f"--reference-doc={reference}"],
            capture_output=True, text=True, encoding="utf-8",
        )
        if result.stderr:
            print(result.stderr, end="", file=sys.stderr)
        if result.returncode != 0:
            fail(f"pandoc exited with {result.returncode}")
        replace_into(tmp, out)
    finally:
        tmp.unlink(missing_ok=True)
        default_ref.unlink(missing_ok=True)
    print(out)


def emit_reference(out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = temp_beside(out)
    try:
        build_reference(tmp)
        replace_into(tmp, out)
    finally:
        tmp.unlink(missing_ok=True)
    print(out)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Markdown to .docx with pandoc.")
    parser.add_argument("input", type=Path, nargs="?")
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--reference-doc", type=Path, help="lab .docx whose styles and page setup to use")
    parser.add_argument("--emit-reference", type=Path, metavar="OUT.docx", help="write the default reference doc and exit")
    args = parser.parse_args()

    if args.emit_reference:
        emit_reference(args.emit_reference.resolve())
        return
    if not args.input or not args.output:
        parser.error("IN.md and OUT.docx are required")
    if args.output.suffix.lower() != ".docx":
        parser.error("OUT must end in .docx")
    render(args.input.resolve(), args.output.resolve(),
           args.reference_doc.resolve() if args.reference_doc else None)


if __name__ == "__main__":
    main()
