### Trace forensics

**You own the diagnosis from the artifact.**

Distinct from **Runtime forensics**, which instruments the live process. Here the capture already exists. The artifact is a fixed dataset, read it, don't re-run it. Keep tooling generic: PerfView or the TraceEvent library for `.nettrace` and `.etl` traces, `dotnet-dump analyze` or WinDbg for a memory dump (`.dmp`), a text editor for logs and stack dumps.

1. Identify the format and load it with the right tool. Parse large artifacts in a subagent (the **principle-guard-the-context-window** skill) and keep the reduced finding in the main thread. Pick each subagent's reasoning level for the job, per the Subagents section.
2. Transform the raw artifact into a form you can query. Dump the trace or the memory dump's heap into sqlite, one row per sample, frame, or object. Reach the queryable shape before you read.
3. Narrow to the cause. Query for the frames that hold the most time and walk the call tree to the hot path. For a leak, follow the reference chain that keeps the leaked object alive (`gcroot`). For a hang, find the thread stuck on-CPU or blocked and its wait reason (`clrstack`, `syncblk`, or the trace's wait events).
4. Attribute to source. Map the hot frame to file, symbol, and line via the artifact's own symbols (PDBs for .NET and native frames). A frame with no source mapping is not yet a diagnosis. Resolve the symbols, or say plainly the artifact does not carry them.
5. If you have a paired capture, diff the before and after artifacts to confirm. Otherwise, mark the finding as the strongest hypothesis the artifact supports, not a confirmed cause.
6. Hand back a cited diagnosis, no fix unless asked. Route to Bug fix or Perf issue once the cause is known. Throughput checkpoint stays one line: `throughput checkpoint: n/a, read-only forensics`.

**Reply:** the artifact and format, the reduced finding, the source location, the artifact paths, and whether a paired capture confirmed it.
