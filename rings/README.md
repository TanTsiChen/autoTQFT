# rings/ — the self-produced theory canon, layer 0

**Layer-0 pre-release run artifacts.** Each `rings_rank<n>.json` (`rings@v1`) was produced by
`prototype/jl/src/Enumerate.jl` from the integer rank alone, leaf-canonicalized, rung-0 checked,
and reconciled with the external corpus. The files are valuable exact run records, but their
historical `certificate` blocks are not independently replayable exhaustion certificates:
they lack durable subtree completion artifacts, budget/resume, a prefix-cover replayer, and
accepted-leaf digests. They must not yet support a released “complete list” claim.

Validation annex: `prototype/fixtures/enumerator_reconciliation.json` — both our rings and the
AnyonWiki corpus rings pushed through independently-implemented canonical keys:

| rank | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| count | 1 | 2 | 4 | 10 | 16 | 39 | 43 |
| vs corpus | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | (all EXACT MATCH)

Ranks 8–9 (corpus: 96/142) are the enumeration frontier. The durable subtree certificate and
resume machinery in
[the enumerator design](../docs/design/ring-enumerator.md) must land and replay ranks 1--7
before that campaign begins.
