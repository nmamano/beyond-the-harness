# Appendix A: Fork-Aware Usage Accounting

_Based on [Isomux: Designing a Meta-Harness](https://nilmamano.com/blog/isomux)._

Isomux has an `/isomux-usage` command that renders a table with current-session and lifetime usage for each agent.

The SDK reports two flavors of accounting on each `result` event, and they don't behave the same way:

- **Tokens** (`input_tokens`, `output_tokens`, cache fields) are **per-turn deltas**. You have to sum them across turns to get a session running total.
- **Cost** (`total_cost_usd`) is cumulative-for-this-process. Overwriting it each turn is correct within a run, but **it resets to 0 on session resume** (resume spawns a fresh process).

So we persist two buckets per session: `usage` for the current run (tokens accumulated, cost overwritten) and `priorRunsUsage` for completed runs, rolled up when a resume happens. Session lifetime is their sum.

Forks add another wrinkle. When Session B forks Session A at turn 5, some of A's accounting leaks into B's first reported turn. To avoid double-counting when summing across sessions, we record the parent's usage at the fork point as `forkBaseUsage` on the child and subtract it. Getting "cumulative at the fork point" means looking up the snapshot right before the fork point, so we save a snapshot after every turn for exactly this.
