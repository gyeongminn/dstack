"""Render Markdown to .pptx with python-pptx.

Usage: python md_to_pptx.py IN.md OUT.pptx [--template LAB.pptx]

Each `#` or `##` heading starts a slide titled with it. A `#` slide whose body is only
paragraphs uses the title layout, with those paragraphs as the subtitle. Every other slide
uses the title-and-content layout: paragraphs and list items fill the body as bullets,
deeper headings become bold lines, and tables and images fill the content area, or its
right half when the slide also has text. Layouts are found by their placeholders, so a lab
template with renamed or translated layouts still works. Slides already in the template are
dropped. Without a template the deck is python-pptx's default, widened to 16:9.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from common import Code, Heading, Image, ListItem, Paragraph, Table, fail, parse, plain, read_source, replace_into, runs, temp_beside

try:
    from pptx import Presentation
    from pptx.enum.shapes import PP_PLACEHOLDER
    from pptx.enum.text import MSO_AUTO_SIZE
    from pptx.util import Emu, Pt
except ImportError:
    fail("python-pptx is missing; run: pip install python-pptx")

TITLE_KINDS = (PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE)
SUBTITLE_KINDS = (PP_PLACEHOLDER.SUBTITLE,)
BODY_KINDS = (PP_PLACEHOLDER.BODY, PP_PLACEHOLDER.OBJECT)
WIDE = Emu(12192000)  # 13.333 in, the 16:9 width at the default 7.5 in height
GAP = Pt(8)


def open_deck(template: Path | None):
    if template is None:
        deck = Presentation()
        widen(deck)
        return deck
    if not template.is_file():
        fail(f"template not found: {template}")
    if template.suffix.lower() != ".pptx":
        fail("the template must be a .pptx; save a .potx as .pptx first")
    deck = Presentation(str(template))
    slide_ids = deck.slides._sldIdLst
    for slide_id in list(slide_ids):
        deck.part.drop_rel(slide_id.rId)
        slide_ids.remove(slide_id)
    return deck


def widen(deck) -> None:
    """Stretch the default 4:3 layouts and master to 16:9. Layouts go first because they inherit from the master."""
    factor = WIDE / deck.slide_width
    shapes = [shape for layout in deck.slide_layouts for shape in layout.placeholders]
    shapes += list(deck.slide_master.shapes)
    for shape in shapes:
        left, top, width, height = shape.left, shape.top, shape.width, shape.height
        if None not in (left, top, width, height):
            # Set all four: writing one creates an explicit xfrm whose unset fields read as 0.
            shape.left, shape.top = int(left * factor), top
            shape.width, shape.height = int(width * factor), height
    deck.slide_width = WIDE


def find_layout(deck, *wanted):
    for layout in deck.slide_layouts:
        kinds = {ph.placeholder_format.type for ph in layout.placeholders}
        if all(kinds.intersection(alternatives) for alternatives in wanted):
            return layout
    return None


def placeholder(slide, kinds):
    return next((ph for ph in slide.placeholders if ph.placeholder_format.type in kinds), None)


def remove(shape) -> None:
    shape.element.getparent().remove(shape.element)


def group(blocks):
    """(level, title, body) for each `#` or `##` heading; text before the first heading gets an untitled slide."""
    slides = []
    for block in blocks:
        if isinstance(block, Heading) and block.level <= 2:
            slides.append((block.level, plain(block.text), []))
        else:
            if not slides:
                slides.append((2, "", []))
            slides[-1][2].append(block)
    return slides


def add_runs(paragraph, text: str, bold: bool = False) -> None:
    for chunk, chunk_bold in runs(text):
        run = paragraph.add_run()
        run.text = chunk
        if bold or chunk_bold:
            run.font.bold = True


def fill_text(frame, blocks) -> None:
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    lines = []
    for block in blocks:
        if isinstance(block, Code):
            lines += [(0, line, False, True) for line in block.text.split("\n")]
        elif isinstance(block, ListItem):
            text = f"{block.marker} {block.text}" if block.marker else block.text
            lines.append((min(block.depth, 4), text, False, False))
        else:
            lines.append((0, block.text, isinstance(block, Heading), False))
    for k, (level, text, bold, code) in enumerate(lines):
        paragraph = frame.paragraphs[0] if k == 0 else frame.add_paragraph()
        paragraph.level = level
        if code:
            run = paragraph.add_run()
            run.text = text
            run.font.name = "Consolas"
        else:
            add_runs(paragraph, text, bold)


def add_image(slide, image: Image, left, top, width, height) -> None:
    if not image.path.is_file():
        fail(f"image not found: {image.path}")
    picture = slide.shapes.add_picture(str(image.path), left, top)
    scale = min(width / picture.width, height / picture.height)
    w, h = int(picture.width * scale), int(picture.height * scale)
    picture.width, picture.height = w, h
    picture.left, picture.top = left + (width - w) // 2, top + (height - h) // 2


def add_table(slide, table: Table, left, top, width, height) -> None:
    rows = [table.header, *table.rows]
    row_height = min(height // len(rows), Pt(32))
    frame = slide.shapes.add_table(len(rows), len(table.header), left, top, width, row_height * len(rows))
    size = Pt(14) if len(rows) <= 6 else Pt(12) if len(rows) <= 10 else Pt(10)
    for r, row in enumerate(rows):
        for c, text in enumerate(row):
            cell = frame.table.cell(r, c)
            cell.text = plain(text)
            for paragraph in cell.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.size = size


def add_slide(deck, layouts, level: int, title: str, body) -> None:
    title_layout, content_layout = layouts
    if level == 1 and title_layout is not None and all(isinstance(b, Paragraph) for b in body):
        slide = deck.slides.add_slide(title_layout)
        slide.shapes.title.text = title
        subtitle = placeholder(slide, SUBTITLE_KINDS)
        if body:
            subtitle.text_frame.text = "\n".join(plain(b.text) for b in body)
        else:
            remove(subtitle)
        return

    slide = deck.slides.add_slide(content_layout)
    if slide.shapes.title is not None:
        slide.shapes.title.text = title
    text = [b for b in body if isinstance(b, (Paragraph, ListItem, Heading, Code))]
    visuals = [b for b in body if isinstance(b, (Table, Image))]
    box = placeholder(slide, BODY_KINDS)
    left, top, width, height = box.left, box.top, box.width, box.height
    if text:
        fill_text(box.text_frame, text)
        if visuals:
            half = (width - GAP) // 2
            box.width = half
            left, width = left + half + GAP, half
    else:
        remove(box)
    if visuals:
        each = (height - GAP * (len(visuals) - 1)) // len(visuals)
        for k, visual in enumerate(visuals):
            y = top + k * (each + GAP)
            if isinstance(visual, Image):
                add_image(slide, visual, left, y, width, each)
            else:
                add_table(slide, visual, left, y, width, each)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Markdown to .pptx with python-pptx.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--template", type=Path, help="lab .pptx whose layouts to use")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".pptx":
        parser.error("OUT must end in .pptx")
    src, out = args.input.resolve(), args.output.resolve()

    blocks = parse(read_source(src), src.parent)
    deck = open_deck(args.template.resolve() if args.template else None)
    title_layout = find_layout(deck, TITLE_KINDS, SUBTITLE_KINDS)
    content_layout = find_layout(deck, TITLE_KINDS, BODY_KINDS)
    if content_layout is None:
        fail("the template has no layout with a title and a body placeholder")
    for level, title, body in group(blocks):
        add_slide(deck, (title_layout, content_layout), level, title, body)

    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = temp_beside(out)
    try:
        deck.save(str(tmp))
        replace_into(tmp, out)
    finally:
        tmp.unlink(missing_ok=True)
    print(out)


if __name__ == "__main__":
    main()
