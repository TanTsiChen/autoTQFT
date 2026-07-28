# rings/ — the self-produced theory canon, layer 0

**Layer-0 pre-release run artifacts.** Each `rings_rank<n>.json` (`rings@v1`) was produced by
`prototype/jl/src/Enumerate.jl` from the integer rank alone, leaf-canonicalized, rung-0 checked,
and reconciled with the external corpus. The files are valuable exact run records, but their
historical `certificate` blocks are not independently replayable exhaustion certificates:
they lack durable subtree completion artifacts, budget/resume, a prefix-cover replayer, and
accepted-leaf digests. They must not yet support a released “complete list” claim.

A proposal replacement now exists in `prototype/jl/src/L0Exhaustion.jl` with canonical
plan/subtree/index/replay artifacts, lossless resume, accepted-leaf digests, and a fresh
full-cover replayer. It does not retroactively upgrade these files. The contract still requires
review and a clean frozen-snapshot run plus fresh replay through rank 7 before any canonical
`rings/` replacement.

Validation annex: `prototype/fixtures/enumerator_reconciliation.json` — both our rings and the
AnyonWiki corpus rings pushed through independently-implemented canonical keys:

| rank | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| count | 1 | 2 | 4 | 10 | 16 | 39 | 43 |
| vs corpus | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | (all EXACT MATCH)

Ranks 8–9 (corpus: 96/142) are the enumeration frontier. The proposed durable subtree contract in
[the enumerator design](../docs/design/ring-enumerator.md) must be reviewed, released, and used
to rerun and freshly replay ranks 1--7 before that campaign begins.
