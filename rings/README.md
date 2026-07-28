# rings/ — the self-produced theory canon, layer 0

**Layer-0 transition state.** Each current `rings_rank<n>.json` (`rings@v1`) was produced by
`prototype/jl/src/Enumerate.jl` from the integer rank alone, leaf-canonicalized, rung-0 checked,
and reconciled with the external corpus. The files are valuable exact run records, but their
historical `certificate` blocks are not independently replayable exhaustion certificates:
they lack durable subtree completion artifacts, budget/resume, a prefix-cover replayer, and
accepted-leaf digests. They must not yet support a released “complete list” claim.

A replacement path now exists in `prototype/jl/src/L0Exhaustion.jl`,
`prototype/category_l0_release.py`, and `prototype/category_l0_canon.py`, with
canonical plan/subtree/index/replay artifacts, lossless resume,
accepted-leaf digests, fresh full-cover replay,
independent Python based-ring/identity checks, and an explicit finite
ranks-1--7, multiplicity-free release manifest. Clean snapshot `703d0b8`
completed every rank and produced
`category_l0_multfree_ranks_1_7_release_v1.json`: 115 based rings with
`REPLAYED_FINITE_WINDOW_EXHAUSTION`. Three fresh-replay passes produced
byte-identical release artifacts. The new writer has mutation-tested
release-only derivation and embeds every exact rank replay in `rings@v2`, but
it has not yet promoted these seven historical files or switched product
consumers. No manual copy or edit may bridge that remaining boundary.

The clean-run ring order exactly matches every historical rank list, so the
existing `R<n>_<position>` addresses can be retained without using the old
files as writer inputs. This is a migration fact, not external-corpus
authority.

Validation annex: `prototype/fixtures/enumerator_reconciliation.json` — both our rings and the
AnyonWiki corpus rings pushed through independently-implemented canonical keys:

| rank | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| count | 1 | 2 | 4 | 10 | 16 | 39 | 43 |
| vs corpus | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | (all EXACT MATCH)

Ranks 8–9 (corpus: 96/142) are a proposal/successor enumeration frontier. The
durable ranks-1--7 release is now present; governed `rings@v2` promotion and
product-consumer migration remain first. Rank-8/9 work is not an automatic
Stage-I blocker unless a later reviewed manifest selects those coordinates.
