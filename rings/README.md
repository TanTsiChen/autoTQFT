# rings/ — the self-produced theory canon, layer 0

**Layer-0 pre-release run artifacts.** Each `rings_rank<n>.json` (`rings@v1`) was produced by
`prototype/jl/src/Enumerate.jl` from the integer rank alone, leaf-canonicalized, rung-0 checked,
and reconciled with the external corpus. The files are valuable exact run records, but their
historical `certificate` blocks are not independently replayable exhaustion certificates:
they lack durable subtree completion artifacts, budget/resume, a prefix-cover replayer, and
accepted-leaf digests. They must not yet support a released “complete list” claim.

A replacement path now exists in `prototype/jl/src/L0Exhaustion.jl` and
`prototype/category_l0_release.py`, with canonical plan/subtree/index/replay
artifacts, lossless resume, accepted-leaf digests, fresh full-cover replay,
independent Python based-ring/identity checks, and an explicit finite
ranks-1--7, multiplicity-free release manifest. It does not retroactively
upgrade these files. A clean frozen-snapshot run plus fresh replay and the
cross-rank release artifact are still required before any canonical `rings/`
replacement.

Validation annex: `prototype/fixtures/enumerator_reconciliation.json` — both our rings and the
AnyonWiki corpus rings pushed through independently-implemented canonical keys:

| rank | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| count | 1 | 2 | 4 | 10 | 16 | 39 | 43 |
| vs corpus | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | (all EXACT MATCH)

Ranks 8–9 (corpus: 96/142) are a proposal/successor enumeration frontier. The
durable contract in [the enumerator design](../docs/design/ring-enumerator.md)
must first release the ranks-1--7 evidence. Rank-8/9 work is not an automatic
Stage-I blocker unless a later reviewed manifest selects those coordinates.
