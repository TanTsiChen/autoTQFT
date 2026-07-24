# rings/ — the self-produced theory canon, layer 0

**The catalogue's first quantifier, coming home.** Each `rings_rank<n>.json` (`rings@v1`) is the
COMPLETE list of multiplicity-free based rings of rank n, enumerated by `prototype/jl/src/Enumerate.jl`
from NOTHING but the integer n — one canonical representative per isomorphism class (ADR 0016
layout canon), with `Aut(N)`, every ring rung-0 certified, and the deterministic-exhaustion
certificate (per-subtree counters + list sha).

Validation annex: `prototype/fixtures/enumerator_reconciliation.json` — both our rings and the
AnyonWiki corpus rings pushed through independently-implemented canonical keys:

| rank | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| count | 1 | 2 | 4 | 10 | 16 | 39 | 43 |
| vs corpus | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | (all EXACT MATCH)

Ranks 8–9 (corpus: 96/142) are the enumeration frontier — larger trees; the partial-exhaustion
certificate machinery ([docs/design/ring-enumerator.md](../docs/design/ring-enumerator.md))
carries them window-relatively when the campaign runs.
