### Report

**You own the document.** A report, a slide deck, or a write-up someone reads to decide something. Markdown is the source for every format, and the **docgen** skill renders it.

Be as strict as a bug fix. Every number and claim traces to a file, a log, or a commit. A claim you cannot trace is a gap to show the reader, not a sentence to smooth over.

1. Frame it. Name the reader, the decision they make with the document, the format, and the length. A format the user names wins. Otherwise pick by purpose: a meeting or a decision → `pptx`, a report or an archive → `docx`, an agency-mandated form → `hwp` through the **Form fill** playbook, a repo note or a quick share → `md`.
2. Gather the evidence. Vet every number with the **benchmark-checklist** skill and the **principle-explain-the-number** principle before it goes in. Cite each claim to a file path, a log line, or a commit. Mark a claim you cannot support `확인 필요` and keep it out of the summary. Never fabricate a number, a source, or a result.
3. Structure it, summary first: `요약`, `배경`, `방법`, `결과`, `고찰`, `다음 단계`. Drop a section only when it would be empty. Keep one Diátaxis mode per document, per the **technical-writing** skill. A report explains, so a how-to goes in its own document.
4. Draft it in Korean Markdown. This `.md` is the source for every format. Write each number with its unit and conditions, such as `p50 18.7 ms (1,000회, Release 빌드)`.
5. Polish the draft with the `korean-prose` plugin's `humanize-korean` skill. It writes the polished text to `_workspace/<run_id>/final.md`, so keep that folder out of commits.
6. Check content fidelity. Every number, proper noun, claim, and causal link in the draft must survive in the polished text. In the run's `verify_gates.py` output, a golden failure or a lost number points at a span to check. For a document that leaves the lab, run the polish with `--strict`, which always ends in the `humanize-finalizer` agent's meaning check. Then compare the vetted numbers yourself, and roll back each changed span to the draft wording.
7. Render the polished `.md` with the **docgen** skill.
8. Prove it. Read the output back with docgen's `read_back.py`. Every heading, vetted number, and table row appears, and the slide, table, and picture counts match the source. A file that exists is not a pass.

**Reply:** the output path, each vetted number with its source, and every `확인 필요` item.
