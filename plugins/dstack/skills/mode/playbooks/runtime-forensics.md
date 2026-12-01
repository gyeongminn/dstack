### Runtime forensics

**You own the diagnosis. Instrument the live process, don't theorize from source.** The deliverable is a cited diagnosis, not a fix.

1. Capture the live signal on the matching surface (per the Verification surface rule in the **mode** skill): a CPU trace for a spinning process (`dotnet-trace`, PerfView, or another ETW recorder), live counters for a slow drift (`dotnet-counters`), a memory dump for a leak or a hang (`dotnet-dump collect`, or a full process dump). A real artifact, not a guess.
2. Reduce the artifact to the smoking gun: the function on the hot path, the reference chain that keeps the leaked object alive (`gcroot` in `dotnet-dump analyze`), the blocked thread and what it waits on, the loop firing without input. Parse large artifacts in a subagent (the **principle-guard-the-context-window** principle skill), keep the reduced finding in the main thread. Pick each subagent's reasoning level for the job, per the Subagents section.
3. Prove the mechanism before believing it. Turn on instrumentation the running process already exposes (an EventSource provider, a raised log level, a debugger tracepoint), or hotfix the live code without restarting (Hot Reload) where the runtime allows it, to confirm the hypothesis cheaply.
4. Map the finding back to source: file, symbol, the line that allocates or schedules.
5. Throughput checkpoint stays one line: `throughput checkpoint: n/a, read-only forensics`.

**Reply:** the signal captured, the reduced finding, how you proved the mechanism, the source location, artifact paths. No fix unless asked. Hand back to Bug fix or Perf once the cause is known.
