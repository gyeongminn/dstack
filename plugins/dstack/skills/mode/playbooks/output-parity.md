### Output parity

**You own result equivalence between two implementations. The baseline is the spec. You do not touch it.** Equivalence is verified by a mechanical diff (image diff for a UI, value diff for algorithm outputs and measurements), not by eye.

1. Establish the baseline first, before any migration: a harness that captures the current implementation's results across its states and inputs (screenshots of a UI, outputs of an algorithm, measurements of a process), plus the target's when matching two implementations. No baseline, no parity claim. A blocking prerequisite, not a follow-up.
2. Declare the tolerance before the first comparison and write it down next to the baseline: zero for pixels and exact outputs, or a fixed absolute or relative bound per quantity for floating-point results and measurements. It does not move after that.
3. Anti-shortcut clauses, stated and held: no harness modifications, no baseline tampering, no tolerance changes, no restructuring of the unit under test to make a diff pass. If the baseline looks wrong, stop and ask, don't edit it.
4. Migrate one unit (a component, a function, a pipeline stage) at a time. Parallelize across worktrees, one owner per unit (the **principle-separate-before-serializing-shared-state** principle skill). Shared primitives migrate first as a blocking phase.
5. Verify each unit against its baseline by diff on the matching surface (per the Verification surface rule in the **mode** skill). A nonzero diff beyond the declared tolerance is a fail. Investigate the delta. `/loop` per unit until the diff is within tolerance.
6. Run **Drafting a PR** per unit or per safe batch.

**Reply:** units migrated, the tolerance and the diff result for each, the baseline harness location, what's left.
