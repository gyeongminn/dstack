---
name: csharp
description: Enforce C# formatting and naming conventions with a CLI-first cascade (dotnet format, ReSharper cleanupcode, a regex audit, then a Haiku fix pass). Use when editing or reviewing C# code for style normalization, cleanup consistency, safe async usage checks, and controlled renaming decisions, and on C# files before a commit.
---

# C#

CLI-first cascade. Mechanical work runs as commands with **zero LLM tokens**. Only semantic decisions (rule priority enforcement, name candidate selection, async-void classification) are delegated to a Haiku subagent, never analyzed in the main context.

The target repo's own `.editorconfig` and `*.sln.DotSettings` drive Layers 1 and 2. The Hard Rules below are dstack's default preset. Where the target repo's config differs, the repo wins.

`${CLAUDE_SKILL_DIR}` is this skill's folder. If you read this file directly, use the folder that holds it.

## Prerequisites

- PowerShell 7 (`pwsh`).
- .NET SDK 6 or later, which ships `dotnet format`.
- Optional, for Layer 2: JetBrains ReSharper command-line tools as a local tool, installed once per repo from the solution's folder:
  ```powershell
  dotnet new tool-manifest
  dotnet tool install JetBrains.ReSharper.GlobalTools
  ```
  This writes `dotnet-tools.json` (under `.config/` on SDKs before .NET 10) next to the solution, and `format-cascade.ps1` runs `dotnet tool restore` itself.

## Scope Resolution

Determines which `*.cs` files the cascade touches.

- **User-provided scope** (arg list / `-Files a.cs,b.cs`): use exactly that set. A comma-joined string from a bash caller is split automatically. If **none** of the provided paths resolve, the cascade **aborts**. It never falls back to a solution-wide format.
- **No scope provided (default)**: target every uncommitted-change `*.cs` file from
  `git status --porcelain`: modified (`M`), staged/added (`A`), renamed (`R`), and
  **untracked new files (`??`)**. Deleted entries and non-`.cs` files are excluded.
- **Empty result**: stop and report "no targets".

Implemented by `Resolve-Files` in `scripts/format-cascade.ps1`, so no manual file list is needed.

## Apply Process (Required)

1. **Resolve scope**: target files = arg-provided list, else all uncommitted-change `*.cs` (see *Scope Resolution*). If empty, stop and report "no targets".
2. **Run cascade** (Layer 1 → 3 in one command, from the target repo root):
   ```powershell
   pwsh -NoProfile -File "${CLAUDE_SKILL_DIR}/scripts/format-cascade.ps1"
   ```
   Optional args: `-Solution <path>`, `-Files <a.cs,b.cs>`, `-CleanupProfile <name>`, `-SkipLayer2`.
3. **Parse the JSON envelope** printed at the end. If `layer3.error` is set, the files were not audited: stop and report that line. If `layer3.count == 0`, jump to verification.
4. **If `layer3.count > 0`**: drop findings whose rule the repo's config contradicts (for example `underscore-field` when `.editorconfig` requires a `_` prefix), then delegate the rest to Haiku (see *Layer 4*).
5. **Apply Haiku's edits verbatim** with the `Edit` tool. Do not re-analyze.
6. **Verify** (see *Mandatory Verification*).
7. **Report**: changed files + unresolved warnings in ≤ 2 lines.

## Layer 1: `dotnet format` (mandatory, 0 tokens)

Consumes the target repo's `.editorconfig`. Fixes whitespace, indent, brace-position, using sort/remove, naming-convention violations registered in `.editorconfig`, redundant `this.` qualification, expression preferences (var → explicit, target-typed `new()` → explicit), line endings, trailing blank lines.

## Layer 2: `jb cleanupcode` (mandatory if manifest present, 0 tokens)

Applies a code cleanup profile from the target repo's `<solution>.DotSettings`: the profile set as its silent cleanup profile, else ReSharper's `Built-in: Full Cleanup`. Pass `-CleanupProfile <name>` to pick another. The envelope reports the profile in `layer2.profile`. Adds: type-member reordering (`CSReorderTypeMembers`), redundancy cleanup, XAML/XML reformat, attribute arrangement, namespace match-folder.

If the manifest is missing and the user has not opted in, the cascade emits `layer2.ran=false, reason=manifest-missing` and continues.

## Layer 3: Regex audit (mandatory, 0 tokens)

`scripts/audit.ps1` emits findings as JSON. Rules covered (the CLI tools cannot fix these):

| rule | meaning |
|---|---|
| `guard-clause-no-unwrap` | `if (cond) { return\|continue\|break\|throw ...; }` block-form should be one-liner without braces |
| `async-void-non-handler` | `async void` whose params do not match `(object sender, *EventArgs e)` |
| `underscore-field` | non-public field starting with `_` |
| `acronym-3plus-allcaps` | identifier with an all-caps acronym of 3+ letters (`ROIWidth`, `XMLText`); 2-letter acronyms (`UIElement`, `userID`) and ALL_UPPER constants pass |

Each finding has `{file, line, rule, snippet}`.

## Layer 4: Haiku delegate (only if findings ≥ 1)

Spawn one subagent. **Always `model: "haiku"`**. Pass the audit JSON + the *Hard Rules* section below + file paths. Request output as a JSON array of `{file_path, old_string, new_string}` so the main context applies them mechanically:

```
Agent(
  subagent_type="general-purpose",
  model="haiku",
  description="Format audit fix proposals",
  prompt="""
You receive: (1) audit findings JSON, (2) the Hard Rules text below, (3) file paths.

For each finding produce a concrete edit. Output ONLY a JSON array of objects:
{"file_path": "...", "old_string": "...", "new_string": "..."}

Constraints:
- guard-clause-no-unwrap → collapse to one-liner: `if (cond) return ...;` (no braces).
- async-void-non-handler → DO NOT auto-edit. Output a {"warning": "...", "file_path": "...", "line": N} entry instead.
- underscore-field → propose 3 candidate names; ask the main agent to pick by emitting {"rename_choices": [...], "file_path": "...", "field": "..."}.
- acronym-3plus-allcaps → propose 3 PascalCase candidates with first letter only capitalised (ROI→Roi). Same {"rename_choices": ...} envelope.

Hard Rules:
<paste from this SKILL.md "Hard Rules" section verbatim>

Findings JSON:
<paste audit output>
""")
```

After Haiku replies:
- Apply every direct `{file_path, old_string, new_string}` edit immediately.
- For `warning` items: surface to user, do not edit.
- For `rename_choices`: present 2-3 options to user via `AskUserQuestion`; only after selection, emit the rename via `Edit` (or coordinate a project-wide rename if needed).

## Hard Rules

dstack's default preset. Where the target repo's `.editorconfig` or `*.sln.DotSettings` says otherwise, follow the repo. Single source of truth for humans. Tools enforce most of these; this list exists so reviewers and the Haiku subagent share the same wording.

**Layout**
- Indent: 4 spaces. Line ending: CRLF. No trailing blank line at EOF. At most 1 consecutive blank line.
- Namespace: block-scoped. Empty block: `{}` on the same line.
- No wrap-limit enforcement (DotSettings WRAP_LIMIT=10000 ⇒ effectively off).

**Control flow**
- Guard clause priority: `if (cond) return;` / `continue;` / `break;` / `throw ...;` as a single statement on one line, **no braces**.
- All other control statements (`if/else`, `for`, `foreach`, `while`): braces **required**.

**Types & initialization**
- `var` forbidden for built-in, simple, and other types. Use the explicit type.
- Object creation: `new Foo()` (target-typed `new()` forbidden).
- Collections (`List<T>`, `Dictionary<,>`, `ObservableCollection<T>`): initialize as `= [];`.

**Naming**
- Public method: PascalCase. Private method: camelCase.
- Field access: `this.field` (DotSettings `qualification_for_field=true`). No `_` prefix.
- 2-letter acronyms: all caps (`UI`, `QR`, `IO`, `OK`, `ID`, `DB`).
- 3+ letter acronyms: first letter only (`ROI` → `Roi`, `XML` → `Xml`, `JSON` → `Json`).
- Interfaces: `I` prefix. Enums: `E` prefix. Types: PascalCase. Const fields: ALL_UPPER.

**Async safety**
- `async void` allowed only for event handlers `(object sender, *EventArgs e)`.
- Otherwise return Task or `Task<T>`. **Never auto-convert.** Warn and let the user decide.

## Mandatory Verification

Run after edits, in order. Stop and report on first failure that cannot be auto-resolved.

1. `dotnet format <sln> --verify-no-changes --include <edited files>` → must exit 0. Give the files as separate arguments, relative to the working directory; `dotnet format` matches nothing for absolute or comma-joined paths.
2. Re-run `audit.ps1` on edited files → output must be `[]`, apart from findings dropped in step 4 of the Apply Process.
3. CRLF check on edited files when the repo uses CRLF (PowerShell):
   ```powershell
   (Get-Content -Raw $file) -match "[^\r]\n" -and (throw "LF found in $file")
   ```
4. No `async void` was newly introduced (compare with audit baseline).
5. If `jb cleanupcode` was skipped, state that explicitly in the final report.

## Cleanup Expectations (delegated to Layer 2)

- Reorder type members.
- Optimize usings, shorten references.
- XAML/XML reformat, redundant binding/grid attributes removed.

## Notes

- Plan-mode safety: this skill never edits files in plan mode.
- The cascade is idempotent: running twice should produce no diff.
- For UI/XAML-only changes, Layer 1 may no-op; Layer 2 still fires.
