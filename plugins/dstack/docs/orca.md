# dstack in Orca

Applies when the session runs inside Orca (`ORCA_AGENT_SESSION_ID` is set). `mode` loads this file. Where the two differ, this file wins.

## Worker or coordinator
- A live injected Orca Task/Dispatch preamble means this session is a worker: apply `mode`'s principles and the matching playbook steps to the assigned task only, report through Orca, and do not dispatch Orca workers or take over coordination. Native read-only `Agent` delegates are still fine.
- Otherwise this session coordinates. Keep at most 4 live Orca sessions including this one, and at most 2 parallel code-editing workers.

## Where delegates run
| dstack spawn | In Orca |
| --- | --- |
| Read-only or short delegates: `dstack:delegate` investigation, `dstack:comment-sicko`, `interrogate` reviewers, arena cross-judge, `blast-radius` probes, `how`/`why` lookups | Native `Agent` tool. Cheap, result returns in context. |
| Code-editing workers that need their own checkout: `isolation: "worktree"` delegates, `swarm` slices, arena runners that write code, multi-phase plan phases | Orca child worktree plus Orca task dispatch. Load the `orchestration` skill (`orca skills get orchestration`) and use it instead of `isolation: "worktree"`. Launch Claude workers only, with the model and effort from the Models section of `mode`. |
| Session pickup, pause safely, handing work to another agent | `orca-cli` handoff and worktree commands. |
