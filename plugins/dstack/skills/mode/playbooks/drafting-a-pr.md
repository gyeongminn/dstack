### Drafting a PR

Invoked at the end of every other playbook. The draft stays local, per the PR drafts rule in the **mode** skill.

Work from a git worktree off trunk, and keep unrelated work out of it. Shape the change into small, landable commit units, one concern each. Commit them only per the Commits rule in the **mode** skill, which also sets the message format. Otherwise list the units in the reply.

Write the title and body to a file outside the tree (the session scratchpad, or the work dir kept out of commits). Title: `type: subject`, naming a real symbol when one carries the change. Body in Korean: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## 배경`, `## 변경 사항`, `## 범위`, `## 트레이드오프` (only rejected alternatives a reviewer would otherwise ask about), `## 영향 범위`, `## 검증`.

Stack follow-ups as separate drafts, each naming the draft it builds on. Never push and never call `gh pr create`. The user opens the PR.
