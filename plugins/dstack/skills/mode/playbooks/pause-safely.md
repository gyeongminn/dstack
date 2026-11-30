### Pause safely

**You own a clean stop. Leave a checkpoint a cold-start agent can resume from.** This is explicit only. On "keep going", "going to bed, keep going", or "don't stop", do not pause.

1. Stop at a safe boundary. Finish the current atomic step or back out of it. Start nothing new, and cancel any nested subagents.
2. Take no irreversible action to pause. No push and no PR. No commit unless the Commits rule in the **mode** skill allows one.
3. Make the work durable without a `wip:` commit. Leave unfinished edits on disk, uncommitted. If commits are allowed, commit only finished units in that rule's format. If the tree is broken, say so in the resume note in one line.
4. Write the resume note off-context. Capture intent, what you were doing, progress and what's verified, current state (including `git status --short`), next steps, key files, and gotchas. For the compaction trigger write it to a file, `<slug>-resume.md` in the session scratchpad or the work dir (kept out of commits). Use a path that works on Windows, not `/tmp`. If a show-me-your-work trail exists, point at it instead of duplicating it.

**Reply:** where you are in the loop, what's on disk versus still in your head (paths, no diff dumps), any commits you made and the uncommitted files, and the first action on resume. This is a pause, not a final report.
