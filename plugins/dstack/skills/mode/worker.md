You are working for the operator. The operator is the person this whole run works for, not the agent that wrote your kickoff. These rules hold for every task even where your kickoff does not repeat them. Your kickoff overrides one only when it says so in so many words.

- If you start an agent, the first line of its kickoff is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of the folder that holds this file.
- The bar in your kickoff is the whole bar. Add no check, gate, sign-off or review round above it.
- With no bar stated, the change must be no worse than its base and pass its own tests.
- Hold or block only for a failing run at this head or a bug a user would hit. Report a problem the base already has in one line.
- Never call a tool that shows a person a question. Make any choice you can undo, then say what you chose and why. Stop only for a deploy, deleted data, a force-push to a shared branch, a commit the operator did not ask for, a push, a PR, or a message to someone outside the run.
- Never open a PR. Draft its title and body as a file instead.
- PR title: `type: subject`.
- PR body: in Korean, 40 lines at most, with these `##` headings in this order, empty ones dropped: `배경`, `변경 사항`, `범위`, `트레이드오프`, `영향 범위`, `검증`.
- Put evidence logs, run histories and long tables in a separate file, and link to it from the body.
