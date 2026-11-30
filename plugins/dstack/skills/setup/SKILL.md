---
name: setup
description: Configure which models dstack uses per role and at what reasoning budget, and offer dstack's shared working rules. Detects your available models and writes always-loaded rules to ~/.claude/rules/. Use for /dstack:setup, "configure dstack models", "dstack budget", or changing dstack's model choices.
---

# Setup dstack

Write `~/.claude/rules/dstack-models.md`, which sets dstack's model per role, and offer `~/.claude/rules/dstack-rules.md`, which holds dstack's shared working rules. Claude Code loads every `.md` file in `~/.claude/rules/` into each new session, in every project, so both files act as always-applied rules.

Talk to the user in Korean, per the Reply language section of [`mode`](../mode/SKILL.md). Ask each question with `AskUserQuestion`. In `-p` mode it is absent, so ask in plain text.

## Steps

### 1. Detect available models

The detected models are the `model` values that the `Agent` tool schema lists, out of `opus`, `fable`, `sonnet`, and `haiku`, each with the `effort` values the schema lists. Write a real model as `<model> <effort>`, such as `opus xhigh`. The effort is the last token. If the schema lists no `model` values, ask the user which of the four their plan offers. Never write a model you have not confirmed. The aliases `inherit-parent` and `auto` are always valid even though they are not detected models.

### 2. Load current state

The default role-to-model mapping is the rule shape in step 5. If `~/.claude/rules/dstack-models.md` exists, read it and treat its `# budget` line and its role values as the current choices. Otherwise start from the defaults. A line whose role is not in step 5 is not a dstack role. Drop it and tell the user.

### 3. Budget, map, and confirm

**(a) Ask for a budget.** Offer three options with these labels and descriptions, and name the current budget when the rule records one. With no rule, say that `large` matches the skill defaults.

| Label | Description |
|---|---|
| `large` | xhigh reasoning |
| `medium` | high reasoning |
| `small` | medium reasoning |

**(b) Apply it.** Build the working table from the defaults. On a re-run, keep the model, list, or alias (`inherit-parent`, `auto`) the user chose for each role, and derive only its effort again. Each role has a target effort, which is its default's effort moved by the budget. `large` keeps it, `medium` lowers it one step, and `small` lowers it two steps, on the ladder `xhigh` > `high` > `medium` > `low`. No role runs above `xhigh`, and a target at the bottom of the ladder stays there. Set the effort of every real model in the role, panel entries included, to the role's target. If the schema does not offer that effort, use the highest offered effort below it. `inherit-parent` and `auto` do not change. So `medium` turns `opus xhigh` into `opus high` and `opus high` into `opus medium`, and `small` turns them into `opus medium` and `opus low`.

**(c) Show the roles and confirm.** Show every role with its value in a table, and mark any model not in the detected set as needing a choice. Also list each line step 2 dropped. Ask whether to accept the table as-is or change specific roles. Offer the detected models at `xhigh` or below, plus `inherit-parent` and `auto`, which both mean the role runs on the parent chat model.

- `arena runners` and `interrogate reviewers` are panel lists. One subagent runs per entry, alias entries included, so the list length sets the count.
- `arena cross-judge pool` is also a list, but Arena runs one judge. It takes the first entry whose family differs from the parent's (Fable judges an Opus parent, Opus judges a Fable parent), so order the list by preference. An `inherit-parent` or `auto` entry never judges.
- `swarm workers` is the model for every swarm worker, for trivial mechanical edits, and for verification, unless a race or comparison assigns another model per arm.

### 4. Validate

Every real model written is in the detected set, with an effort the schema offers at `xhigh` or below. `inherit-parent` and `auto` always pass. If a chosen model is not available, ask again.

### 5. Write the model rule

Create `~/.claude/rules/` if it is missing. Write `~/.claude/rules/dstack-models.md` with no frontmatter: the comment lines, a `# budget` line with the chosen label and the effort that label names, and one line per role, with the role labels the Models section of `mode` reads. Overwrite the whole file so re-runs stay idempotent. Never put the role lines in `CLAUDE.md`. Shape, at the `large` budget:

```
# dstack model configuration, written by /dstack:setup. One line per role. Delete a line to fall back to the skill default.
# `inherit-parent` or `auto` as a value: the role runs on the parent chat model (omit the Agent `model` and spawn `general-purpose`). Alias entries in a panel list still count toward its fan-out.
# budget: large (xhigh)
feature, refactoring: opus xhigh
bug-fix: opus xhigh
perf-issue: opus xhigh
hillclimb: opus xhigh
judgment and prose: opus xhigh
arena runners: fable high, opus high, sonnet high
arena cross-judge pool: fable high, opus high
swarm workers: opus high
interrogate reviewers: fable high, opus high, sonnet high
```

### 6. Offer the shared rules

Offer once to write `~/.claude/rules/dstack-rules.md`. Show the rules below, and say that they apply in every session in every project, not only in dstack runs.

- If the file already holds exactly these rules, say so and skip the offer.
- If it holds anything else, show the difference and ask before you overwrite it, because the user may have edited it.
- If `~/.claude/CLAUDE.md` already states the same rules, say so, because the file would repeat them in every session.

On yes, write the file exactly as below, overwriting the whole file. On no, move on without pushing.

```
# dstack shared rules, written by /dstack:setup. Loaded in every session, in every project. Edit or delete freely.
- Match the surrounding code's naming, idioms, and structure.
- Keep diffs minimal, one concern per commit.
- Comment only where code is hard to follow, and only the why.
- Never simplify away input validation at trust boundaries, data-loss-preventing error handling, security, or accessibility.
- Commit only when asked, through the `/dstack:commit` skill. Never push, merge, or open a PR.
- Never commit secrets or local settings such as `.claude/settings.local.json`.
- Don't commit agent-authored docs or reports unless asked.
- When a genuine fork is the user's call, give organized detail, a one-line summary, then the question.
- Keep the context window lean.
```

### 7. Confirm

Tell the user which files you wrote. Claude Code loads both into every new session, in every project, so the choices apply from the next session on, not in this one. Re-running this skill updates them. Deleting a file turns its rules off, and without `dstack-models.md` every role keeps its default model.

### 8. Offer a verification skill (optional)

Check whether the project has a `verify-*` skill in `.claude/skills/`. If not, offer once: "이 프로젝트에는 검증 스킬이 없습니다. 에이전트가 사용자처럼 앱을 직접 실행해서 변경이 동작하는지 증명할 수 있도록, `/dstack:create-verification-skill`로 프로젝트 전용 검증 스킬을 만들까요?" On yes, read [`create-verification-skill`](../create-verification-skill/SKILL.md) and follow it. On no, move on without pushing.
