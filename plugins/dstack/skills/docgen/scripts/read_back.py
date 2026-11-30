"""Print what a rendered document contains, so a render is proved by its output, not its exit code.

Usage: python read_back.py FILE.(docx|pptx|hwpx|hwp|md)

docx  page size, then every paragraph with its style and every table row, in document order.
pptx  slide size and count, then each slide's layout, title, text, and table and picture counts.
hwpx  every paragraph and table row, read from the package XML; no Hancom Office needed.
hwp   the document text through pyhwpx; needs Hancom Office.
"""

from __future__ import annotations

import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

from common import fail

HP = "{http://www.hancom.co.kr/hwpml/2011/paragraph}"


def docx(path: Path) -> None:
    from docx import Document
    from docx.table import Table

    doc = Document(str(path))
    section = doc.sections[0]
    print(f"page {section.page_width.mm:.0f} x {section.page_height.mm:.0f} mm, {len(doc.inline_shapes)} inline picture(s)")
    for item in doc.iter_inner_content():
        if isinstance(item, Table):
            for row in item.rows:
                print("  | " + " | ".join(cell.text for cell in row.cells) + " |")
        elif item.text.strip():
            print(f"[{item.style.name}] {item.text}")


def pptx(path: Path) -> None:
    from pptx import Presentation

    deck = Presentation(str(path))
    print(f"slide {deck.slide_width / 914400:.2f} x {deck.slide_height / 914400:.2f} in, {len(deck.slides)} slide(s)")
    for number, slide in enumerate(deck.slides, 1):
        title = slide.shapes.title
        tables = sum(1 for shape in slide.shapes if shape.has_table)
        pictures = sum(1 for shape in slide.shapes if shape.shape_type == 13)
        print(f"{number}. [{slide.slide_layout.name}] {title.text if title is not None else ''}"
              f" (tables {tables}, pictures {pictures})")
        for shape in slide.shapes:
            if shape.has_text_frame and shape != title:
                for paragraph in shape.text_frame.paragraphs:
                    if paragraph.text.strip():
                        print(f"   {'  ' * paragraph.level}- {paragraph.text}")
            elif shape.has_table:
                for row in shape.table.rows:
                    print("     | " + " | ".join(cell.text.strip() for cell in row.cells) + " |")


def hwpx(path: Path) -> None:
    with zipfile.ZipFile(path) as package:
        sections = sorted(
            (name for name in package.namelist() if name.startswith("Contents/section") and name.endswith(".xml")),
            key=lambda name: int(name.removeprefix("Contents/section").removesuffix(".xml") or 0),
        )
        for name in sections:
            for child in ET.fromstring(package.read(name)):
                # Hancom nests tables in a run; hand-built forms may put them straight under the section.
                if child.tag == f"{HP}p":
                    hwpx_paragraph(child)
                elif child.tag == f"{HP}tbl":
                    hwpx_table(child)


def hwpx_table(table) -> None:
    for row in table.iter(f"{HP}tr"):
        cells = (" / ".join(t for t in ("".join(p.itertext()).strip() for p in cell.iter(f"{HP}p")) if t)
                 for cell in row.findall(f"{HP}tc"))
        print("  | " + " | ".join(cells) + " |")


def hwpx_paragraph(paragraph) -> None:
    text = []
    for run in paragraph.findall(f"{HP}run"):
        for child in run:
            if child.tag == f"{HP}t":
                text.append("".join(child.itertext()))
            elif child.tag == f"{HP}tbl":
                hwpx_table(child)
            elif child.tag == f"{HP}pic":
                text.append("[picture]")
    if "".join(text).strip():
        print("".join(text))


def hwp(path: Path) -> None:
    from md_to_hwp import require_hancom

    instance = require_hancom()(new=True, visible=False)
    try:
        if not instance.open(str(path)):
            fail(f"Hancom Office could not open {path}")
        print(instance.get_text_file("UNICODE", ""))  # the default option reads only a selection
    finally:
        instance.quit()


READERS = {".docx": docx, ".pptx": pptx, ".hwpx": hwpx, ".hwp": hwp}


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: python read_back.py FILE.(docx|pptx|hwpx|hwp|md)")
    path = Path(sys.argv[1]).resolve()
    if not path.is_file():
        fail(f"not found: {path}")
    if path.suffix.lower() == ".md":
        print(path.read_text(encoding="utf-8-sig"))
        return
    reader = READERS.get(path.suffix.lower())
    if reader is None:
        fail(f"cannot read {path.suffix} files")
    reader(path)


if __name__ == "__main__":
    main()
