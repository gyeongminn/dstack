### Form fill

**You own the filled form.** An agency-mandated `.hwp` or `.hwpx` form, such as an application, a plan, or a report template, filled from lab sources. The `easy-hwp` plugin's `hwp` skill (easy-hwp 2.x) does the file work; read its `SKILL.md` and the reference it names for each operation. This playbook owns the mapping and the proof. Never write into the original form.

1. Analyze the form with `easy-hwp:hwp`: extract its text and inspect the cells (`--inspect --with-cell-text`). List every field with its length limit (characters, lines, or the cell's size) and whether it is required. When the form has no 누름틀 fields, say so. The fill then writes table cells directly, so name each target cell by its label cell.
2. Build a mapping table with one row per field: field, source (file path, log, commit, or the user's message), and value.
3. List the facts you lack for the user instead of inventing them: budget figures, names, dates, and registration or project ids. Leave those fields empty and fill the rest.
4. Draft each field in Korean within its limit. When the source already holds the field's text, copy it verbatim instead. Polish only the text you drafted with the `korean-prose` plugin's `humanize-korean` skill, because polishing verbatim source text can change its facts. Check each length again after the polish, and keep numbers and proper nouns exactly as the mapping table has them.
5. Fill a copy with `easy-hwp:hwp` (fields per its forms-and-templates reference, table cells per its edit operations). Copy the form first, to `<name>_filled.hwpx` beside it or to the user's path, and point the fill at the copy. The original stays byte-identical.
6. Prove it. Reopen the filled copy, read every field back, and compare each with the mapping table. A field that reads back empty, cut off, or different is a fail. For `.hwpx`, docgen's `read_back.py` prints the text without Hancom Office. When the fill edited the XML directly, also confirm it removed `<hp:linesegarray>` from every edited section, or 한/글 draws the new text overlapping.
7. Optional: when the lab will fill this form again, store it as a project template per the `easy-hwp:hwp` forms-and-templates reference.

**Reply:** the output path, the filled count (`filled/total`), and each empty field with its reason.
