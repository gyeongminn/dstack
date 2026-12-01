---
name: commit
description: Stage and commit changes with an auto-generated conventional commit message. Use only when the user asked for a commit in this run, directly or through the mode skill's Commits rule. Runs C# files through csharp first, stages files by name, proposes a split when changes mix concerns, and never pushes.
argument-hint: [optional commit message]
allowed-tools: Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git add:*), Bash(git commit:*)
---

Follow the protocol below.

## Hard limits

- When the user or the caller names the files for this commit, commit only those files.
- Never stage secrets or local settings: `.env` files, keys and certificates (`*.pem`, `*.key`, `*.pfx`), credential files, `.claude/settings.local.json`, or any file whose diff adds an API key, token, password, or connection string. If one is already staged, stop and tell the user. Do not commit.
- Never push, merge, or open a PR.
- Never set the author or committer. Pass no `--author`, set no `GIT_AUTHOR_*` or `GIT_COMMITTER_*` variables, and never write `user.name` or `user.email` to any git config. Each commit takes the identity of the person running it from their own git config. If `git config user.name` or `user.email` is empty, stop and ask that person to set it.

## Step 1. Analyze changes

Run in parallel:
- `git status` (no -uall flag)
- `git diff HEAD --stat` (staged + unstaged combined)
- `git log --oneline -5`

Then read `git diff HEAD -- <files>` for the files this commit will include: the named files, or every changed file when none are named. Skip lockfiles and generated files beyond their stat line.

Scan the same files for secrets with a command, not by eye:

```
git diff HEAD -- <files> | grep -nEi '^\+.*(api[_-]?key|secret|token|passw(or)?d|BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}|connection ?string)'
```

Any hit: look at the line. A real credential stops the commit, per the Hard limits.

## Step 2. Decide: single commit or split?

Examine the diff and judge whether the changes represent **one coherent unit of work** or **multiple independent concerns**.

**Single commit** if:
- All changes share a single intent (e.g. one feature, one bug fix, one refactor)
- Files changed are tightly related to each other

**Split needed** if any of the following:
- Changes span unrelated features or concerns (e.g. a bug fix mixed with a new feature)
- Different conventional commit types would apply to different files (feat vs fix vs refactor vs chore)
- A subset of changes could be reverted independently without breaking the rest

## Step 3a. If single commit

If `$ARGUMENTS` is provided, use it as the commit message.
Otherwise auto-generate a commit message. The message MUST start with one of these prefixes:

| Prefix | When to use |
|--------|-------------|
| `feat:` | New feature or capability added (including new utility classes, configs used at runtime) |
| `fix:` | Bug fix |
| `refactor:` | Code restructuring with no behavior change |
| `chore:` | Build tooling, CI/CD, package dependencies: changes that do NOT touch production runtime code |
| `style:` | Formatting, whitespace, indentation, no logic change |
| `test:` | Adding or modifying test code |

Do NOT use any other prefix (e.g. `docs:`, `perf:`, `ci:` are not allowed).

1. Run the C# files of this commit through the **csharp** skill (see *C# files first*)
2. Stage relevant files by name (avoid `git add -A` or `git add .`)
3. Commit with a single-line message only: no body, no footer, no `Co-Authored-By`
4. Run `git status` to verify and report the result

## Step 3b. If split needed

Do NOT commit yet.

Present the proposed split strategy to the user in this format:

```
변경사항을 분석한 결과, 다음과 같이 커밋을 나누는 것을 권장합니다:

커밋 1: <type>: <message>
  - <file or change description>
  - <file or change description>

커밋 2: <type>: <message>
  - <file or change description>

이렇게 나눠서 커밋할까요? (단일 커밋을 원하시면 말씀해 주세요)
```

Wait for the user's confirmation before proceeding.
- If confirmed → execute commits in the proposed order, one by one, each with the steps of Step 3a
- If declined → fall back to a single commit with an auto-generated message

## C# files first

Before staging, run the **csharp** skill on every `*.cs` file the commit will include, already-staged ones among them, by passing them as `-Files a.cs,b.cs`. Then stage those files again by name so the commit carries the formatted version.

- A C# file that is only partly staged (listed by both `git diff --cached --name-only` and `git diff --name-only`) would be staged whole by that step. Stop and tell the user instead.
- If csharp's verification fails, stop and report. Do not commit.
- Carry csharp's unresolved warnings, such as `async void` outside an event handler, into the final report.
