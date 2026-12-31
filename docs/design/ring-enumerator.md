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

The single current kernel `prototype/jl/src/PrunedRingSearch.jl` works as follows:

1. Select one dual involution per cycle type. Unit-preserving relabeling
   transports every table to such a layout without changing any axiom or
   the coefficient bound.
2. Fix unit and dual-pairing cells. Partition the remaining triples into
   Frobenius orbits and assign one binary variable per orbit in fixed order.
3. Check the associativity equations affected by each newly assigned orbit;
   unaffected equations retain the accepted parent's values. Reject when a
   fully determined equation fails. A
   consistent assignment to a fixed number of initial orbit cells names one
   subtree; the full prefix set partitions the search independently of the
   number of workers.
4. Prune a noncanonical partial table only at a fixed first unequal cell
   following a completely fixed equal prefix. An earlier unknown cell leaves
   the comparison undecided. At every leaf, check full associativity and the
   full dual-layout stabilizer; retain its lexicographic minimum and compute
   its automorphism order.

The old reference recursion and separate incremental-candidate protocol are
retired; revision `9fdcc73c` preserves both. Current qualification uses an
independent literal binary-tensor oracle at ranks 1--3, the complete original
rank-1--7 tables, affected-equation/pruning controls and the recorded full
cross-implementation comparisons. The earlier SAT experiment is independent
qualification evidence, not a third production engine. Kernel adoption does
not activate a broader finite release claim.

## Ownership and execution

`autotqft.search.rings` owns complete plans, filesystem behavior, whole-subtree
recovery, replay assembly, finite-release construction and completed canon
reading. `RingSearch.jl` exposes only native partition/subtree operations over
the incremental kernel. It owns no persisted files,
release state or admission.
The old `L0Exhaustion` control owner, Julia campaign CLI and fixture CLI are
retired; historical attempts use their producing Git revision.

One Python operation owns one native process. Multi-rank release verification
shares that process across its ranks; there is no daemon or persistent cache.
Disjoint subtrees can use native Julia threads because this integer kernel
does not invoke Singular or share mutable algebraic state. Run and replay use
the same recorded thread count; scheduling does not change the
mathematical cover. Thread count is part of the attempt runtime, not a rank cap.

The Python owner independently verifies each complete accepted ring and its
canonical identity. This independent check establishes validity/identity, not
independent search completeness. See the
[operating commands](../guides/finite-search.md#finite-based-ring-enumeration-and-canon)
for `run`, `replay`, `compare-replay`, `status`, `build`, `validate` and `canon-*`.

Progress is verdict-inert. Search reports subtree entry/return and internal
node, associativity/canonical-prune and leaf/acceptance movement through the
existing dynamically paced observer. Persisted `prunes` counts associativity
pruning, not canonical pruning or a total-work denominator. No percentage or
ETA is inferred from those counters. Apply the existing heavy-run rules.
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
subtree. Source revision/components, runtime and their enclosing plan identity
may differ; these are execution metadata, not mathematical premises. Old v1
records without a runtime field remain comparable; retired candidate-protocol
attempts use their producing revision. The report distinguishes complete accepted-leaf equality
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
A partial or merely complete index is not exhaustion evidence. A current
replay rebuilds the full plan and freshly reruns every subtree, then compares
all counters and leaf bytes and checks disjoint union. Only that complete
comparison yields `REPLAYED_EXHAUSTION`. A cross-rank finite release additionally checks every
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
