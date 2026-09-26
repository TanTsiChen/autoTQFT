# Finite based-ring enumeration

This is the claim-scoped bounded-enumeration coordinate, not the rapid
symmetry/structured-construction search path. Both coordinates produce
proposals for categories. A complete based ring is only N, not a complete
N/F or N/F/R category. The [roadmap](../ROADMAP.md) owns priority; a hard
enumeration cannot block unrelated complete-category construction or search.

## Mathematical object and complete partition

For basis `{1 = x_1, ..., x_n}`, the native L0 domain consists of a unit-fixing
dual involution and coefficients `N[a,b,c]` in `{0,1}` satisfying unit,
simple-unit pairing, associativity, anti-multiplicativity and Frobenius
reciprocity. Commutativity is not assumed. The separate Python
`fusion_rings.py` route supports declared larger multiplicity bounds; its
finite comparisons do not extend the native L0 release's domain.

The reference kernel `prototype/jl/src/Enumerate.jl` works as follows:

1. Select one dual involution per cycle type. Unit-preserving relabeling
   transports every table to such a layout without changing any axiom or
   the coefficient bound.
2. Fix unit and dual-pairing cells. Partition the remaining triples into
   Frobenius orbits and assign one binary variable per orbit in fixed order.
3. Reject only when a fully determined associativity equation fails. A
   consistent assignment to a fixed number of initial orbit cells names one
   subtree; the full prefix set partitions the search independently of the
   number of workers.
4. At a leaf, retain only the lexicographic minimum under the full dual-layout
   stabilizer and compute its automorphism order. Every accepted table crosses
   the ordinary native based-ring checker.

`PrunedRingSearch.jl` adds separately qualified partial-canonical pruning and
orbit-affected associativity checks, with full leaf checks. The independent
reference recursion is retained. The superseded intermediate partial-canonical
strategy, which rescanned all determined equations at each assignment, is
retired; historical attempts use their producing Git revision. The incremental
profile and its counters remain distinct from the reference release profile.
Neither retirement nor equal small-window outputs activates a broader release
claim.

## Ownership and execution

`autotqft.search.rings` owns complete plans, filesystem behavior, whole-subtree
recovery, replay assembly, finite-release construction and completed canon
reading. `RingSearch.jl` exposes only native partition/subtree operations over
the reference kernel and incremental pruned search. It owns no persisted files,
release state or admission.
The old `L0Exhaustion` control owner, Julia campaign CLI and fixture CLI are
retired; historical attempts use their producing Git revision.

One Python operation owns one native process. Multi-rank release verification
shares that process across its ranks; there is no daemon or persistent cache.
Disjoint subtrees can use native Julia threads because this integer kernel
does not invoke Singular or share mutable algebraic state. Reference replay
retains its serial scheduling. Candidate runtime profiles retain their
declared threading bounds; scheduling does not change the mathematical cover.

The Python owner independently verifies each complete accepted ring and its
canonical identity. This independent check establishes validity/identity, not
independent search completeness. See the
[operating commands](../INSTALL_AND_OPERATE.md#finite-based-ring-enumeration-and-canon) for `run`, candidate-profile
actions, `replay`, `compare-replay`, `status`, `build`, `validate` and `canon-*`.

Progress is verdict-inert. Incremental search exposes its existing
inner counters; reference enumeration currently reports subtree start/return,
not internal recursive-node updates. Do not claim that a large reference
subtree already meets hour-scale internal observability. Before such a run,
qualify meaningful internal reports under the existing heavy-run rules.
Failure of the progress observer does not change scientific output. EOF ends
an idle native worker normally. A cleanup deadline applies only after the
owning operation has already refused or been cancelled; it is not a deadline
on successful mathematics.

## Recovery and exhaustion evidence

A plan binds the exact rank, multiplicity domain, rules, complete dual/prefix
cover and attempt source/runtime. Only a whole completed subtree is persisted:
its accepted leaves, counters and binding must reopen consistently. Recovery
can skip those whole units under the same attempt conditions. No partial
search stack, verifier state or algebraic computation is saved. A crash can
leave an immutable complete artifact ahead of its derived index; the index
can be reconstructed without replacing the artifact.

`plan_id`/`plan_sha256` identify the whole execution-bound document, not a
runtime-independent mathematical campaign. Stable subtree IDs already bind
rules, rank, duality and prefix. To compare a completed recorded campaign with
another runtime or source revision, `compare-replay` reconstructs its full
partition, checks every non-execution field, and freshly executes every
subtree. Source revision/components, runtime, historical performance/activation
annotations and their enclosing plan identity may differ; these are execution
metadata, not mathematical premises. New plans do not reopen or copy that old
activation review. The report distinguishes complete accepted-leaf equality
from counter equality and includes the new attempt's actual plan. No new
mathematical-ID service or schema is needed. A different denominator or
ruleset is refused rather than silently compared as the same workload.

The comparison reads the original attempt without changing any of its files;
it cannot resume it or replace its proof with the new runtime. Partial input
or interrupted execution yields no successful comparison. Its diagnostic
report grants no exhaustion, release, writer or resume authority, even on
agreement. Ordinary `replay`, conservative recovery and completed-canon reads
retain their distinct existing contracts.

An operational limit on new subtrees leaves every unvisited unit pending.
A partial or merely complete index is not exhaustion evidence. A reference
replay rebuilds the full plan and freshly reruns every subtree, then compares
all counters and leaf bytes and checks disjoint union. Only that complete
comparison yields `REPLAYED_EXHAUSTION`. Candidate profiles keep their own
non-release scope. A cross-rank reference release additionally checks every
manifest member, independent Python based-ring identities and the entire
canonical output before yielding `REPLAYED_FINITE_WINDOW_EXHAUSTION`.

Fresh replay establishes complete persistence/accounting under the audited
search algorithm; it is not an independent derivation of that algorithm.
Counters and hashes alone prove neither sound pruning nor exhaustiveness.
Correctness depends on the complete partition, valid pruning, full stabilizer
quotient and their scientific regressions. Any stronger independently
cross-checked or formal claim needs its own complete evidence.

Completed DB reads check their original recorded release and all member
bytes. They neither rerun enumeration nor compare against today's source.
Attempt-resume conditions do not apply retroactively to completed databases.
Existing canonical data is not rewritten during control/language migration.

## Qualified finite scope and nonclaims

Producing snapshot `703d0b8` generated and freshly replayed the complete
multiplicity-free rank-1--7 window: **1/2/4/10/16/39/43**, 115 based rings.
The release writer published all seven `rings@v2` members and their set
manifest root-last. Ordinary consumers read that whole recorded set; there is
no `rings@v1` fallback. The original release is immutable historical evidence.
Later control-owner qualification does not remint or enlarge it.

Unlisted ranks, larger multiplicities, categorifications, category-equivalence
classes and an absolute category census remain outside that claim. A later
window needs its own full manifest and completion evidence. External-record
reconciliation is a separate comparison; a mismatch requires convention,
entity and independent mathematical review before either side is called wrong.

An agent or heuristic may nominate a finite question or propose an exact
candidate. It may not change a frozen denominator or verifier, infer a
negative from a miss, or grant itself release authority. This module does not
implement a generic frontier controller. LLM method allocation and proposal
experiments belong to the shared scientific search loop, not a second L0
orchestration framework.
