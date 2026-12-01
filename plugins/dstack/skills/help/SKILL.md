---
name: help
description: Guides users through dstack setup, /dstack:mode, and picking the skill, playbook, or principle for a task. Type /dstack:help with a question.
disable-model-invocation: true
---

# dstack help

Answer the user's question about dstack, hand them a prompt they can send, and name the file the answer came from. For a help question, don't start the work. The user asked how, and a dstack run spends real tokens, so let them send the prompt.

A message that asks for work, such as "use dstack to fix this bug", is not a help question. Read [`mode`](../mode/SKILL.md) and do the work under it.

This file maps questions to the skills that hold the answers. Those files own the details. Read the file you route to before you quote it, and trust it when it disagrees with this map. The repo has no public copy yet, so name each file by its path inside the plugin, such as `skills/mode/SKILL.md`, and tell the user they can read it in the installed plugin under `~/.claude/plugins/cache/dstack/dstack/<version>/`.

## Find out what they need

Infer the need from the message and the conversation. A named situation, such as "which skill reviews a diff?", goes straight to its section. If the need is still unclear, ask one multiple-choice question with `AskUserQuestion`, with these options, then answer only the section they pick:

- Get set up
- Start a task with `/dstack:mode`
- Pick a skill for a situation
- Fix a run that went wrong
- Make dstack my own

Check the state that changes the answer, and mention it only when it does:

- No `~/.claude/rules/dstack-models.md` means `/dstack:setup` hasn't run for this user, so every role uses its default model.
- No `verify-*` skill in the project's `.claude/skills/` means agents have no scripted way to drive the app. Mention `/dstack:create-verification-skill` when the question is about proving a change works.
- No `korean-prose` or `easy-hwp` skills in this session's skill list means a dependency is missing. Report needs `korean-prose`. Form fill needs both, and so does a Report whose output is a mandated `.hwp` form. Mention the install steps under Get set up when the question is about a report, a deck, or a form.

When the model rule is missing and it matters, ask whether the user wants to pick a model for each role and a reasoning budget now. It matters when the user is new, the question is about setup or cost, or the answer depends on which models run. Ask at most once per chat. If the need is also unclear, ask both questions together. Offer two choices:

- Now: give them `/dstack:setup` to type, and answer their question too.
- Later: answer their question, and add one line saying every role keeps its default model until they run `/dstack:setup`.

## Get set up

1. Install from two marketplaces. `easy-hwp` lives in its own, so add it first.

   ```text
   /plugin marketplace add nathankim0/easy-hwp
   /plugin marketplace add gyeongminn/dstack
   /plugin install dstack@dstack
   ```

   Installing `dstack` also installs `korean-prose` and `easy-hwp` as dependencies.
2. Run [`/dstack:setup`](../setup/SKILL.md). It asks for a reasoning budget, maps a model to each role, and writes `~/.claude/rules/dstack-models.md`. It then offers once to write `~/.claude/rules/dstack-rules.md`, dstack's shared working rules. Claude Code loads both files into every new session, in every project. Last, it offers once to generate a verification skill, unless the project already has one.
3. Start a real task with `/dstack:mode`, a goal, and a check that can pass or fail.

After install, Claude loads `mode` on its own for code work and lab documents, and the domain skills `halcon-operator`, `halcon-guide`, `csharp`, `commit`, and `trend` when a task needs them. `/dstack:setup` loads only from the user's words. Every other skill loads when the user types it or when `/dstack:mode` reads it. The domain skills need local tools: HALCON with `HALCONROOT` set for the HALCON skills, PowerShell 7 and the .NET SDK for `csharp`, Python 3 for `docgen`, and Python 3 with internet access for `trend`. A new `.hwp` file also needs Windows and Hancom Office. Offer to word their first prompt with them, per [`references/prompting.md`](references/prompting.md).

If cost is the worry, say where the tokens go and how to spend fewer. dstack spends extra tokens on subagents and review panels. Rerun `/dstack:setup` and pick a smaller budget or cheaper models, such as `sonnet` or `haiku`. A role set to `auto` or `inherit-parent` runs on the chat's model. A shorter panel list runs fewer subagents, one for each entry. Save `/dstack:mode` for work that needs rigor, and on a quick question say the turn doesn't need the mode.

dstack runs in Claude Code only, and every role runs on a Claude model. Inside Orca, `mode` also follows `docs/orca.md`, which decides where workers run.

## Start a task with `/dstack:mode`

`/dstack:mode` matches the task to a playbook, copies the playbook's steps into a todo list, and runs the other skills as the steps need them. A good prompt states the goal and how to tell it's done. It doesn't list skills, because a hand-written sequence tends to drop or reorder steps the playbook would keep. Read [`references/prompting.md`](references/prompting.md) before you help word one.

Typing `/dstack:mode` loads the skill into the chat. In a long chat it can fade after a compaction, and `/clear` drops it, so start each new task with `/dstack:mode`. Mid-chat, "new task" makes the mode match a fresh playbook. `/dstack:mode` already uses `dstack:delegate` for the subagents its playbook steps spawn. To get the same style from a subagent of your own, spawn it with `subagent_type: "dstack:delegate"`.

Two rules surprise new users. Read the Commits and PR drafts sections of [`mode`](../mode/SKILL.md) before you answer about them:

- dstack commits only when the user asked for commits in this run, such as "commit as you go" or "don't ask me before committing". Otherwise it leaves the changes uncommitted and lists the planned commits.
- dstack never pushes, merges, or opens a PR. It writes the PR title and a Korean body to a file, and the user opens the PR.

## Pick a skill

The default answer is `/dstack:mode`, which runs most of the others when its steps need them. Name a skill directly when the user wants more or less of something than the playbook gives. Read the skill before you recommend it, and give one example prompt.

| The user wants to | Skill |
|---|---|
| Do any non-trivial task with rigor | [`/dstack:mode`](../mode/SKILL.md) |
| Check that the agent understood their goal and the problem before it starts | [`/dstack:in-your-own-words`](../in-your-own-words/SKILL.md) |
| Get a prompt rewritten deeper, not bigger, before sending it: what a top professional would add, their raw material and methods, and an outside check. It returns the prompt and doesn't do the task | [`/dstack:sharpen`](../sharpen/SKILL.md) |
| Know how code works now, or where new code should live | [`/dstack:how`](../how/SKILL.md) |
| Know why code is shaped this way, or where a number came from | [`/dstack:why`](../why/SKILL.md) |
| Understand a change or subsystem, explained plainly | [`/dstack:teach`](../teach/SKILL.md) |
| Catch up on their own recent work on a topic | [`/dstack:recall`](../recall/SKILL.md) |
| Catch up on what changed in this chat since their last message, in plain words and small visuals, with every item waiting on them listed and decidable from the reply alone | [`/dstack:ketchup`](../ketchup/SKILL.md) |
| Know what a small diff could break outside itself | [`/dstack:blast-radius`](../blast-radius/SKILL.md) |
| Settle types and module shape before code that crosses a function boundary | [`/dstack:architect`](../architect/SKILL.md) |
| Get several attempts at one brief, merged into the best one | [`/dstack:arena`](../arena/SKILL.md) |
| Run parallel checks over slices, or race workers, each in its own worktree | [`/dstack:swarm`](../swarm/SKILL.md) |
| Have different Claude models review a diff and try to break it | [`/dstack:interrogate`](../interrogate/SKILL.md) |
| Fix a bug test-first when a cheap local test exists | [`/dstack:tdd`](../tdd/SKILL.md) |
| Look up one HALCON operator's signature, parameters, and allowed values, summarized in Korean | [`/dstack:halcon-operator`](../halcon-operator/SKILL.md) |
| Pick a HALCON method or understand a HALCON concept, such as matching, calibration, or the .NET interface | [`/dstack:halcon-guide`](../halcon-guide/SKILL.md) |
| Apply C# formatting and naming rules to `.cs` work, or before a commit | [`/dstack:csharp`](../csharp/SKILL.md) |
| Commit the current changes with a `type: subject` message, C# files formatted first | [`/dstack:commit`](../commit/SKILL.md) |
| Strip comments before review, using a reviewer that didn't write them | [`/dstack:no-comments`](../no-comments/SKILL.md) |
| Clean AI tells out of English prose | [`/dstack:unslop`](../unslop/SKILL.md) |
| Clean AI tells out of Korean prose without changing a fact, number, or name | `/korean-prose:humanize` |
| Write docs, an RFC, a README, a PR description, or a commit message to a standard | [`/dstack:technical-writing`](../technical-writing/SKILL.md) |
| Map recent papers on a deep learning or vision topic into threads, with links, venues, and citation counts, in Korean | [`/dstack:trend`](../trend/SKILL.md) |
| Write a report, deck, or write-up from lab evidence | `/dstack:mode`, which runs the Report playbook |
| Fill an agency `.hwp` or `.hwpx` form from lab sources | `/dstack:mode`, which runs the Form fill playbook |
| Render a finished Markdown draft to `.docx`, `.pptx`, or `.hwpx` and read the file back | [`/dstack:docgen`](../docgen/SKILL.md) |
| Hear the last reply again in plain words | [`/dstack:bro`](../bro/SKILL.md) |
| Give agents a scripted way to drive the app and prove behavior | [`/dstack:create-verification-skill`](../create-verification-skill/SKILL.md) |
| Bring a verification skill and its feature map back in line with the app | [`/dstack:maintain-verification-skill`](../maintain-verification-skill/SKILL.md) |
| Formally verify a race, an invariant, or another property that tests rarely reach | [`/dstack:create-formal-verification-skill`](../create-formal-verification-skill/SKILL.md) |
| Bring a formal verification back in line after the code it covers changed | [`/dstack:maintain-formal-verification-skill`](../maintain-formal-verification-skill/SKILL.md) |
| Vet a performance number before reporting or acting on it | [`/dstack:benchmark-checklist`](../benchmark-checklist/SKILL.md) |
| Run a large or cross-cutting change, or one to review after stepping away | [`/dstack:figure-it-out`](../figure-it-out/SKILL.md) |
| Keep a decision log during a run, and review it afterward | [`/dstack:show-me-your-work`](../show-me-your-work/SKILL.md) |
| Pick a model for each role and a reasoning budget, or install the shared rules | [`/dstack:setup`](../setup/SKILL.md) |
| Turn their own working habits into a personal mode skill | [`/dstack:automate-me`](../automate-me/SKILL.md) |
| Turn what a finished task taught into skill edits | [`/dstack:reflect`](../reflect/SKILL.md) |
| Stop agents from repeating the same mistakes in this repo | [`/dstack:correct`](../correct/SKILL.md) |
| Find their way around dstack | `/dstack:help` |

If a skill directory next to this one is missing from the table, read its frontmatter and route by its description. The `principle-*` directories are covered under principles below.

Close calls:

- `/dstack:how` explains what the code does. `/dstack:why` explains the reasons. `/dstack:teach` runs one or both and explains the result plainly.
- `/dstack:arena` gives every worker the same brief and merges the best parts. `/dstack:swarm` splits work into slices or a race and returns one report.
- `/dstack:interrogate` reviews the diff. `/dstack:blast-radius` looks for breakage outside the diff and proves the one fact that makes the change safe.
- `/dstack:recall` rebuilds context across recent chats. `/dstack:ketchup` covers only this chat since the user's last message. Resuming one specific chat or branch is the Session pickup playbook.
- `/dstack:figure-it-out` designs one rigorous run. The Autonomous run playbook drives one task to a finish condition.
- `/dstack:halcon-operator` reads one operator's reference page. `/dstack:halcon-guide` answers a question that spans the manuals.
- `/dstack:unslop` is for English. `/korean-prose:humanize` is for Korean, and `/korean-prose:humanize-scan` only measures how AI-like a text reads before a full polish.
- The Report playbook gathers evidence, drafts, polishes, renders, and proves the document. `/dstack:docgen` only renders a finished draft. The Form fill playbook maps sources to fields and proves the fill. `/easy-hwp:hwp` only edits the file.

Not in dstack:

- `korean-prose` and `easy-hwp` are separate plugins that dstack installs as dependencies. Their commands take their own prefixes, `/korean-prose:` and `/easy-hwp:`.
- `/loop` and plan mode are Claude Code built-ins.
- dstack has no `/orchestrate` skill. If the slash menu shows one, another plugin provides it.

## Playbooks and principles

Playbooks are step lists inside `/dstack:mode`, not skills, so they have no slash command. Inside `/dstack:mode`, describing the task picks one. The Playbooks section of [`mode`](../mode/SKILL.md) lists all 19, and each lives at `skills/mode/playbooks/<name>.md`.

| Playbook | Runs for |
|---|---|
| Investigation | A question about code, answered read-only with citations |
| Bug fix | A symptom to reproduce, fix at its root, and verify |
| Perf issue | A slow operation, fixed against a measured baseline |
| Hillclimb | One metric pushed toward a target, one change per measurement |
| Runtime forensics | A live process that spins, leaks, or hangs, diagnosed from a trace or dump |
| Trace forensics | A trace, dump, or log that already exists, diagnosed without a rerun |
| Feature | New behavior |
| Refactoring | New structure with the same behavior |
| Prototype | A design fork settled by throwaway builds |
| Output parity | Two implementations proven to give the same results within a declared tolerance |
| Authoring a skill | Writing or changing a skill |
| Eval | A blind test of a skill or prompt change |
| Autonomous run | One task driven to a checkable finish without stopping |
| Session pickup | Another chat's or branch's work, resumed |
| Pause safely | A clean stop that a fresh agent can resume |
| Multi-phase plan | A phased plan, written and not implemented |
| Drafting a PR | Commit units and a Korean PR body written to a file, at the end of the others |
| Report | A Korean report or deck from lab evidence, rendered and read back |
| Form fill | An agency `.hwp` or `.hwpx` form, filled on a copy and read back |

These phrases name one directly:

- "take over this branch" runs Session pickup.
- "pause safely" runs Pause safely.
- "draft the pr" runs Drafting a PR.
- "run the eval playbook" runs Eval.

dstack has no planning skill. Claude Code's plan mode works alongside it. For work that spans phases or several PRs, asking `/dstack:mode` for a plan runs the [Multi-phase plan playbook](../mode/playbooks/multi-phase-plan.md), which writes the plan and doesn't implement it. For a design question, the Prototype playbook or `/dstack:architect` settles it in code first.

Principles are one-rule skills that `/dstack:mode` reads and cites in its replies. The user rarely invokes one. They steer with the names instead, as in "apply prove it works. show me the real output." Typing `/dstack:principle-<name>` still loads one on demand. The Principles section of [`mode`](../mode/SKILL.md) lists all 24 with when each applies.

## Fix a run that went wrong

| Symptom | Fix |
|---|---|
| The mode stopped applying after a few turns | A long chat compacts and the skill fades. Start each task with `/dstack:mode`. |
| A question got treated as the next step of the last task | Say "new task", or say the turn doesn't need the mode. |
| A new model choice or shared rule had no effect | The rules from `/dstack:setup` load in new sessions. Start one. |
| Runs cost more than expected | See the cost paragraph under Get set up. |
| A skill didn't load on its own | Only `mode`, `setup`, and the domain skills load on their own, as Get set up says. The others load when the user types them or when `/dstack:mode` runs them, and it doesn't run every skill. |
| The changes were left uncommitted | That is the Commits rule. Ask for commits in the prompt, such as "commit as you go". |
| No PR was opened | That is the PR drafts rule. Open the PR from the drafted title and body file. |
| A report or form step failed on a missing skill | A dependency is missing. Install it per Get set up, then start a new session. |
| A HALCON lookup found no install | Set `HALCONROOT` to the HALCON install, or name the HALCON version the project uses. |
| Parallel agents overwrote each other | Give each agent its own worktree with `isolation: "worktree"`. |
| An overnight run moved but finished nothing | `/loop` needs a check that can pass or fail, not a duration. See the Autonomous run playbook. |
| The reply claims success from a green build | Ask for the real command, flow, stored value, or profile. That's the prove-it-works principle. |

For a run that drifts, [`references/prompting.md`](references/prompting.md) has one-line steers, and [`references/recipes.md`](references/recipes.md) has prompts worth copying.

## Make dstack my own

- [`/dstack:automate-me`](../automate-me/SKILL.md) drafts a personal mode skill from the user's own history, to use alongside `/dstack:mode`.
- [`/dstack:reflect`](../reflect/SKILL.md) after a session turns its lessons into skill edits the user approves.
- `/dstack:mode write a skill for <workflow>` runs the Authoring a skill playbook. The Eval playbook tests a skill change blind.
- `~/.claude/rules/dstack-rules.md` and `~/.claude/rules/dstack-models.md` are the user's to edit. Rerunning `/dstack:setup` shows the difference before it overwrites the shared rules.
- Fix a misbehaving skill in its own change, not inside the feature work where it went wrong.

## Reply

Reply in Korean, per the Reply language section of [`mode`](../mode/SKILL.md). Lead with the answer. Give at most one example prompt in a code block, adapted from [`references/recipes.md`](references/recipes.md) when one fits, then the path of that file. Keep it short unless the user asked for the whole map.
