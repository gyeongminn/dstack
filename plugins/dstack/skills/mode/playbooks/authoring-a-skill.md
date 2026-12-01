### Authoring or modifying a skill

**You own the skill's voice.**

1. Write the `SKILL.md` directly. Frontmatter has `name` and `description`. The description is the trigger, so say when to use it. Add `disable-model-invocation: true` unless the skill must trigger on its own.
2. Write the instructions in English. Write a document a human reads (a guide, a template a person fills in) in Korean.
3. Validate the skill: referenced files exist, cross-skill links resolve. For a dstack skill, run `python tools/lint.py <skill dir>` and fix every hit.
4. Prove the change on a real run, before and after. Before editing, run the task the skill is for in a fresh `claude -p` session on the current skill (no skill, for a new one) and watch it fail the way the change targets. No failure: stop, the edit has nothing to fix. After the edit, rerun the same prompt and compare. For a dstack skill, add or update a case under `evals/dstack/` that catches the failure, and run it with `python tools/run_evals.py --case <name>`. Run each side at least 3 times; one sample proves nothing.
5. Run **Drafting a PR**.

When in doubt, delete. Keep only prose that changes a decision. Tell it to do the thing and skip the reason. Explain only when the rule is confusing without one. Match tone to scope. Point at structural sources (types, READMEs, config) per the **principle-encode-lessons-in-structure** principle skill. Delegate to other skills by path. Don't restate. A workflow you keep hitting but isn't captured → propose a new skill.

**Reply:** summary of the skill, key design decisions, validation notes.
