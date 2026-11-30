"""Render Markdown to .hwpx or .hwp with pyhwpx, which drives Hancom Office (한/글).

Usage: python md_to_hwp.py IN.md OUT.hwpx   (or OUT.hwp)

Needs Windows, Hancom Office, and pyhwpx. Headings become bold lines (16, 14, 12 pt by
level), list items keep a bullet or their number, tables become 한/글 tables with a bold
header row, and images are embedded at most 150 mm wide. 한/글 runs hidden in its own
instance, so documents the user has open are never touched, and it quits at the end.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from common import Code, Heading, Image, ListItem, Paragraph, Table, fail, parse, read_source, replace_into, runs, temp_beside

FORMATS = {".hwpx": "HWPX", ".hwp": "HWP"}
HEADING_PT = {1: 16.0, 2: 14.0}
SUBHEADING_PT = 12.0
BULLETS = ("•", "◦", "▪")
MAX_IMAGE_MM = 150


def require_hancom():
    """Return pyhwpx's Hwp class, or exit naming the missing prerequisite."""
    if sys.platform != "win32":
        fail("md_to_hwp needs Windows with Hancom Office (Hwp); render a .docx instead")
    import winreg

    try:
        winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, "HWPFrame.HwpObject").Close()
    except OSError:
        fail("Hancom Office (Hwp) is not installed: HWPFrame.HwpObject is not registered")
    try:
        from pyhwpx import Hwp
    except ImportError:
        fail("pyhwpx is missing; run: pip install pyhwpx")
    return Hwp


class Writer:
    def __init__(self, hwp) -> None:
        self.hwp = hwp
        self.body_pt = hwp.HwpUnitToPoint(hwp.CharShape.Item("Height"))

    def runs(self, text: str, bold: bool = False, size: float | None = None) -> None:
        for chunk, chunk_bold in runs(text):
            self.hwp.set_font(Bold=bold or chunk_bold, Height=size or self.body_pt)
            self.hwp.insert_text(chunk)
        self.hwp.set_font(Bold=False, Height=self.body_pt)

    def line(self, text: str, bold: bool = False, size: float | None = None) -> None:
        self.runs(text, bold, size)
        self.newline()

    def newline(self) -> None:
        # BreakPara runs 한/글's quick correction, which turns "--" into "—"; a typed CRLF does not.
        self.hwp.insert_text("\r\n")

    def block(self, block) -> None:
        if isinstance(block, Heading):
            self.line(block.text, bold=True, size=HEADING_PT.get(block.level, SUBHEADING_PT))
        elif isinstance(block, ListItem):
            marker = block.marker or BULLETS[min(block.depth, len(BULLETS) - 1)]
            self.line(f"{'  ' * block.depth}{marker} {block.text}")
        elif isinstance(block, Table):
            self.table(block)
        elif isinstance(block, Image):
            self.image(block)
        elif isinstance(block, Code):
            for text in block.text.split("\n"):
                self.hwp.insert_text(text)
                self.newline()
        elif isinstance(block, Paragraph):
            self.line(block.text)

    def table(self, table: Table) -> None:
        cells = [*table.header, *(cell for row in table.rows for cell in row)]
        self.hwp.create_table(rows=1 + len(table.rows), cols=len(table.header), treat_as_char=True, header=True)
        for k, cell in enumerate(cells):
            self.runs(cell, bold=k < len(table.header))
            if k < len(cells) - 1:
                self.hwp.TableRightCell()
        self.hwp.MoveDocEnd()  # leaves the table and lands after it
        self.newline()

    def image(self, image: Image) -> None:
        from PIL import Image as Pil

        with Pil.open(image.path) as pil:
            dpi = pil.info.get("dpi", (96, 96))[0] or 96
            width_mm = pil.width / dpi * 25.4
            height_mm = pil.height / dpi * 25.4
        scale = min(1.0, MAX_IMAGE_MM / width_mm)
        self.hwp.insert_picture(str(image.path), treat_as_char=True, embedded=True, sizeoption=1,
                                width=round(width_mm * scale), height=round(height_mm * scale))
        self.newline()


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Markdown to .hwpx or .hwp with pyhwpx.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    src, out = args.input.resolve(), args.output.resolve()
    if out.suffix.lower() not in FORMATS:
        parser.error("OUT must end in .hwpx or .hwp")
    blocks = parse(read_source(src), src.parent)
    for block in blocks:
        if isinstance(block, Image) and not block.path.is_file():
            fail(f"image not found: {block.path}")
    Hwp = require_hancom()

    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = temp_beside(out)
    hwp = Hwp(new=True, visible=False)
    try:
        writer = Writer(hwp)
        for block in blocks:
            writer.block(block)
        saved = hwp.save_as(str(tmp), format=FORMATS[out.suffix.lower()], arg="lock:false")
    finally:
        hwp.quit()
    try:
        if not saved:
            fail(f"Hancom Office could not save {tmp}")
        replace_into(tmp, out)
    finally:
        tmp.unlink(missing_ok=True)
    print(out)


if __name__ == "__main__":
    main()
