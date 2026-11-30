---
name: docgen
description: "Render a finished Markdown document to .docx (pandoc), .pptx (python-pptx), or .hwpx/.hwp (pyhwpx with Hancom Office), then prove the file by reading it back. Use from the Report playbook, or when a polished Markdown draft needs a file format."
disable-model-invocation: true
---

# docgen

Markdown is the source for every format. Write and polish the `.md` first, then render it here. Never edit the rendered file by hand. Fix the `.md` and render again.

The scripts live in `scripts/` beside this file. Pass their absolute path. Every script overwrites only its target. It writes `<name>.tmp<ext>` beside the output, renames it into place, and deletes leftovers, so a rerun converges and a failed run leaves the previous output intact. A target open in Word, PowerPoint, or 한/글 fails with a message naming the file. Close it and rerun.

## Prerequisites

| Target | Needs | Install |
| --- | --- | --- |
| all | Python 3.10+ | |
| `docx` | pandoc on `PATH`, python-docx | https://pandoc.org/installing.html, `pip install python-docx` |
| `pptx` | python-pptx | `pip install python-pptx` |
| `hwpx`, `hwp` | Windows, Hancom Office (한/글), pyhwpx | `pip install pyhwpx` |
| `md` | nothing | |

On Windows, Python's default text encoding is often cp949. Any helper you write to read or write the draft must pass `encoding="utf-8"` and run with `PYTHONIOENCODING=utf-8`, or Korean text comes out empty or garbled.

A missing prerequisite exits with code 2 and a `docgen:` line naming it. Report that line to the user rather than switching formats yourself.

## Render

| Target | Command |
| --- | --- |
| `docx` | `python <scripts>/md_to_docx.py report.md report.docx [--reference-doc lab.docx]` |
| `pptx` | `python <scripts>/md_to_pptx.py report.md report.pptx [--template lab.pptx]` |
| `hwpx`, `hwp` | `python <scripts>/md_to_hwp.py report.md report.hwpx` (or `report.hwp`) |
| `md` | Keep the file as it is. |

Image paths resolve against the `.md` file's folder.

**docx.** pandoc converts the full pandoc Markdown, with `smart` off so `--` and quotes stay as typed. Page size, margins, and styles come from the reference doc. Without `--reference-doc`, the script builds a default one with python-docx (A4, 25 mm margins, 맑은 고딕 for Korean, pandoc's paragraph styles defined) and deletes it after the run. `md_to_docx.py --emit-reference lab.docx` writes that default so a lab can restyle it in Word and pass it back. A front-matter `title:` prints as a document title, so leave it out when the first `#` heading is the title.

**pptx.** Each `#` or `##` heading starts a slide. A `#` slide whose body is only paragraphs uses the title layout, with the paragraphs as its subtitle. Every other slide uses the title-and-content layout. Paragraphs and list items become bullets, and numbered items keep their number. Deeper headings become bold lines. Tables and images fill the content area, or its right half when the slide also has text. `--template` takes a `.pptx` (save a `.potx` as `.pptx` first). The script finds the layouts by their placeholders, so translated layout names still work, and it drops the template's own slides. Without a template the deck is python-pptx's default, widened to 16:9.

**hwpx, hwp.** The script starts its own hidden 한/글 instance, so documents the user has open stay untouched, and quits it at the end. Headings become bold lines at 16, 14, and 12 pt. List items keep a bullet or their number. Tables get a bold header row. Images are embedded at most 150 mm wide. The script never uses 한/글's paragraph-break action, because that action runs quick correction and turns `--` into `—`. For an agency-mandated form, use the **Form fill** playbook instead.

## Markdown subset (pptx, hwp)

These two renderers parse a subset with `scripts/common.py`: ATX headings (`#`), paragraphs, `-`/`*`/`+` and `1.`/`1)` lists with nesting, pipe tables, image-only lines (`![alt](path)`), fenced code, and `>` quotes. Inline `**bold**` stays bold. Links keep their text, and code spans and `*emphasis*` lose their markers. YAML front matter and `<!-- -->` comments are dropped, which also drops the summary block the humanize pass appends. Setext headings, footnotes, and math are not supported. Use docx when the document needs them.

## Prove it

Read the output back, and compare it with the `.md`.

```
python <scripts>/read_back.py report.docx   # page size, each paragraph with its style, table rows
python <scripts>/read_back.py report.pptx   # slide size and count, each slide's layout, title, text, tables, pictures
python <scripts>/read_back.py report.hwpx   # paragraphs and table rows from the package XML; no 한/글 needed
python <scripts>/read_back.py report.hwp    # document text through 한/글
```

The render passes when every heading, vetted number, and table row in the `.md` appears in the read-back, and the picture and table counts match. A file that exists is not a pass.

Tested on Windows 11 with pandoc 3.9, python-docx 1.2, python-pptx 1.0.2, pyhwpx 1.7.2, and Hancom Office 2022.

## Licenses

pandoc is GPL. The scripts run it as a separate program and ship no pandoc file, including its default reference doc. python-docx generates the default reference doc at run time. python-docx, python-pptx, and pyhwpx are MIT-licensed.
