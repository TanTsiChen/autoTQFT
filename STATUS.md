# Project status

Last structural review: 2026-09-05.

autoTQFT is in rapid scientific development, not production. It has an
executable complete-category search loop but has not produced a new-category
claim. External-database exhaustion, public writer state, and product release
are not current completion claims. The [roadmap](docs/ROADMAP.md) owns work
order.

## Current code state

The live theory implementation is:

- 30 Python live-core sources (7,962 lines) under
  `prototype/autotqft/`;
- 16 Julia live-core sources (4,667 lines) in the selected exact-kernel
  closure;
- explicit stages for search, completion, verification, identity, and evidence;
- no flat `prototype/*.py` live owner;
- no predecessor/candidate/replay chain in the live dependency graph;
- no live cross-stage private call or live-package `sys.path` mutation; and
- no temporary-transition entry in ordinary G0/G1.

The current retained Z14 range-integration checkpoint is PRES11I at
`084a5eab`; the fixed odd-metaplectic member remains at `f18d8e4e`. P1-R124
at `76126648` is the latest protected refactor code checkpoint, with P1-R123
at `ceb0c73f` as its predecessor. The lifecycle inventory contains 647
executable sources and 268,826 physical source lines:
66 `live-core`, 581 `claim-scoped`, 0 `historical`, and 0 pending
`retire`. This remains above the P1-R ceilings of 300 executable sources and
120,000 lines.

The accepted Z14 PRES6 increment keeps one grouped Cuntz word-reduction owner
and makes only its private coefficient evaluator generic. On its six-pair
workload the degree-48 field is 828.56x faster than `QQBar`. PRES7 then
replayed the complete 406-value coefficient alphabet and all 784 rho inner
products exactly, with a 608.11x fixed off-diagonal sample speedup, but reached
17,117,741,056 bytes maximum RSS against its fixed 9,703,620,608-byte gate.
The complete-loop candidate was therefore withdrawn at `3355f3d5`, whose
source/test blobs exactly restore accepted PRES6. This is a positive arithmetic
result and negative integration result, not compiler field selection or a
complete Z14 category. PRES8 then tested direct FLINT coordinate recognition
inside the already known degree-48 home. By checkpoint 128/406 it had exceeded
the fixed complete-core time gate more than sixfold; the user-requested stop
came after coordinate 164 began. This rejects only that per-derived-value
performance route. PRES9 then showed that the raw source alphabet is degree
96 rather than degree 48: adjoining `sqrt(delta)` separately discards a
cancellation present in the derived rho coefficients, and its absolute-root
phase also exceeded the fixed memory gate. PRES10 kept the successful
degree-48 base and `sqrt(delta)` as a relative quadratic layer, without
degree-96 absolutization. It returned exact equality for all 28 rho images and
adjoints, all 406 derived coordinates, and all 784 Kronecker products in a
958.07-second core with 9,106,767,872 bytes maximum RSS and zero swaps,
passing every fixed gate. PRES11A has now completed the admitted minimal
integration: the repository's sole rho-formula and orthogonality owners
returned the same 28 images and adjoints, 38,416 occurrences, 406 exact
coordinates, and 784 products in a 1,053.92-second core with
8,587,624,448 bytes maximum RSS and zero swaps. It permits only a separately
preregistered complete Cuntz-context trial, without F compilation or an
artifact-bridge cutover. PRES11B ran that owner once: all 224 unitary and 784
rho-orthogonality relations returned, but the ordinary `QQBar` range sum did
not return before the conservative core lower bound reached 1,786.14 seconds
against the fixed 1,317.65-second gate. It was stopped with 1,008/1,793 context
relations complete and covariance unstarted. PRES11C evaluated that relation
in the coefficient image and exposed all 28 natural products: the range sum
returned exactly in 54.22 seconds and the 1,067.75-second core passed, but
17,599,676,416 bytes peak RSS failed the fixed 9,703,620,608-byte gate.
PRES11D reclaimed at every natural product boundary and reduced peak RSS to
15,221,751,808 bytes, but still failed by 56.87 percent; it was restored at
`da8b73ab`. PRES11E then aggregated all 28 exact coefficient-pair multisets
before field materialization. The exact range returned in 24.98 seconds and
its fixed core passed, but 14,015,692,800 bytes peak RSS still failed the
9,703,620,608-byte gate by 44.44 percent; it was restored at `e78abaac`.
PRES11F's external structural diagnostic then reproduced all 499,408 range
contributions and 247,156 words without a field-valued result dictionary. They
reduce to 31,052 unique coefficient pairs and 6,493 exact signatures; purely
formal sibling collapse is insufficient. PRES11G's exact value-aware compact
quotient reduced the range to scalar one in 23.27 seconds, and reduced peak RSS
to 9,754,804,224 bytes, but missed the unchanged memory gate by 51,183,616
bytes, or 0.53 percent; it was restored at `d395bf66`. PRES11H then fed each
unique exact pair product directly into 6,493 signature accumulators. It
preserved the same scalar-one quotient and passed the time gate, but peak RSS
rose to 9,796,435,968 bytes and missed the fixed gate by 0.96 percent; it was
restored at `33b6ffde`. PRES11I instead evaluates one signature at a time and
immediately interns its result, trading 31,052 cached pair products for the
already measured 75,409 signature-local entries. The unchanged scalar-one
quotient returned in a 1,098.74-second core with
8,373,862,400 bytes maximum RSS and zero swaps, passing the fixed gates with
13.70 percent memory headroom. Commit `084a5eab` is retained. This qualifies
the range integration only; the remaining 784 covariance relations require a
separate post-range/full-context proposition, while an artifact bridge and F
compile remain closed. PRES11J then returned that exact 1,009-relation prefix
and entered covariance, but its 11,866,849,280-byte maximum RSS exceeded the
fixed 9,703,620,608-byte gate by 22.29 percent. Its external callback also
failed at the first covariance coordinate because that exact callback had not
been exercised in the small preflight. The memory gate independently rejects
the monolithic full-context scheme. PRES11K then separated the natural
orthogonality/range and covariance lifetimes and passed its exact Z3 preflight,
but its Z14 run peaked at 10,980,802,560 bytes and returned only 663/784
covariance relations before the fixed 900-second tail gate closed. PRES11L
keeps relation-level progress while removing only the unnecessary inner
covariance callbacks. It passed complete Z3 relation/failure controls,
canonical paired-Z3 equality, and the frozen G0/G1 gate; one from-zero Z14
context-only trial is active under the unchanged scientific and resource
predicates. This is not yet a complete-context result. See the
[PRES6 report](docs/reports/p1-a-z14-shared-coefficient-evaluator-differential-2026-09-05.md),
[PRES7 report](docs/reports/p1-a-z14-complete-rho-orthogonality-differential-2026-09-05.md),
[PRES8 report](docs/reports/p1-a-z14-direct-coordinate-performance-rejection-2026-09-05.md),
[PRES9 report](docs/reports/p1-a-z14-raw-source-absolute-home-rejection-2026-09-05.md),
[PRES10 report](docs/reports/p1-a-z14-relative-tower-propagation-differential-2026-09-05.md),
[PRES11A report](docs/reports/p1-a-z14-minimal-cuntz-coefficient-image-integration-differential-2026-09-05.md),
[PRES11B report](docs/reports/p1-a-z14-full-cuntz-context-range-sum-rejection-2026-09-05.md),
[PRES11C report](docs/reports/p1-a-z14-coefficient-image-range-sum-memory-rejection-2026-09-05.md),
[PRES11D report](docs/reports/p1-a-z14-range-image-boundary-reclamation-rejection-2026-09-05.md),
[PRES11E report](docs/reports/p1-a-z14-global-range-coefficient-aggregation-memory-rejection-2026-09-05.md),
[PRES11F report](docs/reports/p1-a-z14-range-quotient-structure-diagnostic-2026-09-05.md),
[PRES11G report](docs/reports/p1-a-z14-compact-quotient-range-memory-rejection-2026-09-05.md),
[PRES11H report](docs/reports/p1-a-z14-pair-incidence-signature-accumulation-memory-rejection-2026-09-05.md),
[PRES11I report](docs/reports/p1-a-z14-signature-local-streaming-accumulation-differential-2026-09-05.md),
[PRES11J report](docs/reports/p1-a-z14-full-context-covariance-entry-memory-rejection-2026-09-05.md),
and [PRES11K report](docs/reports/p1-a-z14-relation-phase-liveness-rejection-2026-09-05.md).

P1-R124 retires five unconsumed historical positive-strata campaign launch and
test sources while preserving the frozen manifest, result fixture, shared
exact kernels, boundary semantics, and producing revision. P1-R123 remains its
protected predecessor. The complete symmetry vertical, theory boundary,
identity domain, and direct complete R4 path remain positive. See the
[P1-R124 report](docs/reports/p1-r124-historical-positive-strata-launcher-contraction-2026-09-05.md).

Python owns the active control and evidence path. Julia remains only where the
selected exact scalar construction, solver, verifier, identity, or independent
replay currently justifies it. Language migration is proposition-scoped and
requires a fixed exact workload; repository size alone is not migration
authority. Detailed current capabilities and open gaps follow by lane.

## Scientific state by lane

### Rapid LLM-compatible symmetry lane

The common vertical accepts a method-labelled finite-symmetry parameter,
materializes complete exact `N/F/R`, runs the qualified exact verifier,
computes SP2 identity, retains the result atomically, and reopens it through
the public evidence path. Proposal origin never changes the scientific
acceptance boundary.

The completed matched calibrations establish the following bounded facts:

- on pointed V4, the four local-Codex slots yielded two distinct terminal
  identities and the four deterministic slots yielded one, with one shared;
- on held-out `Z/2 x Z/4`, both four-slot arms yielded four distinct terminal
  identities, with two shared and two arm-only per arm;
- complete `Z/3 x Z/3`, braided-TY `E3=(Z/2)^3`, and fixed
  odd-metaplectic `so(5)_2` routes qualify non-pointed/odd-root construction
  and stress controls but have deterministic orbit or invariant floors strong
  enough to keep them out of an LLM campaign; and
- on the source-blind `Z3+3` near-group seed surface, mechanical and
  local-Codex arms each exactified 8/24 slots, produced four complete
  verifier-positive presentations, and reached the same two exact
  Corollary-5 classes at comparable residual cost.

These observations neither establish general model advantage nor assign a
permanent proposal share. The model-visible coordinate must be able to change
completion success, cost, or distinct complete identity yield beyond a strong
deterministic floor before another arm is admitted.

The held-out question audit identifies cyclic Z14 seed selection as the only
implemented coordinate with genuine non-exhaustive proposal headroom. Its
complete exact-category cost is the blocker. Cross-pair `QQBar` caching and
signed cancellation failed their fixed gates; the exact relative
coefficient-home diagnostic and minimal shared-evaluator differential passed.
The complete 28-by-28 differential is mathematically positive but exceeds its
resource gate. Direct recognition of every derived coordinate then failed its
fixed time gate in PRES8. PRES9's raw-source constructor reached degree 48
before `sqrt(delta)` but degree 96 after adjoining it, and exceeded the memory
gate during the unnecessary absolute-root phase. PRES10 kept that last
quadratic extension relative and returned the same paired exact values through
the same Cuntz formulas across the complete fixed workload, within its time,
memory, and swap gates. PRES11A then moved only the optional coefficient-image
seam into the existing Cuntz owner and repeated the complete denominator
through repository-owned rho construction and orthogonality within every
resource gate. PRES11B then isolated the next boundary: unitary and complete
rho orthogonality returned, while the ordinary `QQBar` range sum exceeded the
fixed full-context time gate before returning. PRES11C made all 28 products
visible and returned the exact range relation inside the time gate, but its
239,330-term intermediate field sum raised peak RSS to 17.60 GB and failed the
fixed memory gate. PRES11D proved boundary collection recovers 2.38 GB but
still peaked at 15.22 GB and was withdrawn. PRES11E's global exact
coefficient-pair aggregation cut the isolated range time by 57.86 percent and
peak RSS by 7.92 percent versus PRES11D, but its 14.02 GB peak still failed the
fixed gate and was withdrawn. PRES11F found only 6,493 unique coefficient
signatures behind 247,156 output words, but also proved that coefficient-blind
formal collapse is insufficient. PRES11G then reduced compact exact-value
labels to scalar one and passed its time gate, but its 9.75 GB peak missed the
fixed memory gate by 0.53 percent and was withdrawn. PRES11H removed the exact
pair-product tables but retained one field accumulator per signature; its
9.80 GB peak also failed and the candidate was withdrawn. PRES11I's
signature-local evaluation with immediate exact interning preserves the same
scalar-one result and passes the fixed gate at 8.37 GB maximum RSS. The
PRES11J monolithic continuation reached covariance but failed at 11.87 GB
maximum RSS. PRES11K separated relation lifetimes and made the tail observable,
but failed at 10.98 GB peak RSS and at covariance relation 663/784 when its
900-second gate closed. PRES11L removes only inner-batch covariance telemetry
while keeping relation-level progress; its exact small controls passed and one
frozen Z14 context trial is active. The retained range result and active trial
still do not open an artifact bridge, F compile, model arm, campaign, category
claim, or novelty claim.

Development proposal execution uses an ephemeral local Codex process in a
fresh empty workspace. A local ignored command list orders the configured
Codex commands and advances only on explicit quota failure; the repository
never reads or copies local authentication. Release API transport and
credentials remain a later product/release qualification.

Detailed denominators, exact identities, runtimes, and nonclaims remain in the
[V4 calibration report](docs/reports/pointed-v4-terminal-calibration-and-next-stratum-selection-2026-08-27.md),
[S2 control report](docs/reports/pointed-z2-z4-pre-s2-control-2026-09-02.md),
[Z3 matched report](docs/reports/z3-near-group-matched-s3-calibration-2026-09-04.md),
[Z14 PRES6 report](docs/reports/p1-a-z14-shared-coefficient-evaluator-differential-2026-09-05.md),
and
[Z14 PRES7 report](docs/reports/p1-a-z14-complete-rho-orthogonality-differential-2026-09-05.md).

### Z5 near-group lane

Ten selected complete F presentations have current positive general-matrix
verification evidence. They are presentations, not yet ten distinct
categories.

The source-level Evans--Gannon exact equivalence kernel is available. The
current refactor adds one minimal bridge that revalidates an exact invariant,
reconstructs every Cuntz N/F coordinate, and requires canonical byte equality
with the complete presentation. A Z3 safe-copy positive/negative control passes
24/24. A clean frozen survivor-10-versus-7 run has reconstructed both complete
presentations and built an exact relative coefficient home. The first of four
exact relabellings has returned its initial standard-basis call with
`unit_ideal=true` and entered the separately tracked-basis replay; this is one
nonterminal relabelling observation, not a pair disposition. Positive-
verifier-parent joins and the terminal selected partition remain open.
Provisional dirty-worktree source/F and pair documents are not current
evidence. The current read-only watcher recognizes the observed Singular
`{n}[...]` prefix on an unterminated native line and treats `{n}` and `<n>` as
opaque counters rather than leading-degree values. It can therefore expose
native byte growth and parenthesized queue movement without inferring process
liveness, a completion fraction, an ETA, or a scientific verdict.

### Rank-four category lane

The scoped `R4_005` category-existence question has a complete verified
positive answer through the A1-level-7 even fusion subcategory. This removes
existence as the reason to wait for generic Gröbner enumeration.

The generic search remains important for enumeration, algorithm choice,
performance, and handover. The inherited batch8-mstd, toric-v8fix, and v9
fallback observations are all stopped and nonterminal; their partial Singular
state is not a resume unit and will not be reused. Their specialized current-
code campaign implementations were retired at P1-R122 while exact producing
revisions and external work bytes were preserved. A later matched bounded pair
on frozen commit `dd353f38` held the R4_005 input, 5,490 original pentagon
generators, presolve, term ordering, normalization, runtime, and projection
fixed while changing only exact-GB batch size. Batch 4 completed selected-4
and selected-8, then reached selected-12 with queue 280,728. Batch 8 completed
its first increment, then reached selected-16 with queue 512,100. Both were
still expanding when the common 30-CPU-minute boundary sent signal 24, and
neither produced a proposal, complete accounting, verifier output, or terminal
calibration. Therefore the pair selects no winner and supports no speedup
claim. It does show that batch-size tuning by itself is not a credible route
out of the observed Gröbner bottleneck; no further batch sweep is planned.

An exact variable-order diagnostic at commit `a351a63e` now also rejects the
obvious primal-graph route before another long solve. After exact presolve,
the raw 119-variable presentation has 6,765 of 7,021 possible primal-graph
edges. Minimum-degree and minimum-fill orders both retain induced width 109;
their first 16 variables already touch 5,492 of 5,542 generators and 24,799
of 25,405 nonconstant terms while closing only four generators. The actual
M1-normalized 5,455-generator, 25,206-term base gives the same boundary:
6,764 graph edges, induced width 109, and 5,396 generators plus 24,406 of
25,198 nonconstant terms touched by the first 16 heuristic variables, again
with only four generators closed. The frozen full C4 regression passed in
71.50 seconds with 2,111,258,624 bytes peak RSS and zero swaps; the following
R4 stats-only run returned the intended nonverdict `UNRESOLVED` in 23.68
seconds with 2,129,756,160 bytes peak RSS and zero swaps. The combined
transcript SHA-256 is
`c302410786cc982a8bf223d7b1226431a3f89d57cdf0b1278c8f011aa8bda6a6`.
These graph measurements perform no polynomial elimination and predict no
Gröbner runtime. They rule out only primal-graph sparsity and simple
minimum-degree/minimum-fill ordering as standalone breakthroughs. The next
bounded R4 method must instead test an exact symmetry/gauge quotient or an
alternate exact engine on the same normalized presentation; no new full R4
worker is admitted by this observation.

The first gauge-chart precursor at exact commit `ef0e7b25` further narrows
that choice without running Gröbner. `R4_005` has trivial based-ring
automorphism group, while its 335 F coordinates have gauge-character rank 20:
14 M1-backed directions and six non-M1 chart directions. A direct exact-
identity scan found 40 hits among 228 rank-extending candidates and selected
all six directions with zero bounded probes. That proof-friendly chart is a
structural tradeoff rather than a performance winner: its normalized
presentation has 163 variables, 5,530 generators, 18,046 terms, maximum
degree 65, total monomial degree 258,574, and minimum-fill width 145, versus
119, 5,455, 25,206, 81, 594,614, and 109 for the default chart. No single
complexity measure orders the two presentations, so neither a full run nor a
speed claim follows. The next R4 precursor must select a chart objective on a
terminal bounded exact differential, or make an alternate engine consume the
identical normalized presentation; the current msolve branch does not yet
satisfy that same-presentation condition.

The existing statistics-only ring path now has an opt-in terminal exact-prefix
diagnostic for that comparison. It applies the same deterministic term-count
ordering to named prefixes of the scalar-deduplicated reduced degree-order
presentation and runs the existing exact `std` or `slimgb` selection in the
same killable Singular child. A row returns `proper_subideal`,
`unit_ideal_candidate`, or operational `timeout`; it is never a complete
basis, category verdict, or resume unit.
The focused exact controls and an `R3_001` ring-runner closure pass. The frozen
`7f01a298` `R4_005` differential then returned terminal `UNRESOLVED` evidence
for both charts. Default prefixes 4 and 8 were proper subideals in 0.216 and
52.795 seconds; prefix 12 timed out after 306.432 seconds. Direct-identity
prefixes 4 and 8 were proper subideals in 0.221 and 0.172 seconds; prefix 12
timed out after 306.450 seconds. Both workers exited zero, and the killed
prefix children were absent afterward. The approximately 307-fold prefix-8
difference is a strong local chart-method signal, but the two chart-specific
prefixes select different generators after the common first four and both
reach the same timeout frontier. It prioritizes the direct chart for the next
bounded same-presentation method experiment; it is not a full-ideal speedup,
chart victory, category result, or full-run admission.

At exact commit `0600b2d1`, a same-presentation engine differential then ran
the direct-identity chart under one thread and identical prefix-8/prefix-12
generator indices and 300-second stage budgets. `std` returned
`proper_subideal` at prefix 8 in 0.305 seconds and timed out at prefix 12 in
306.537 seconds; `slimgb` returned the same outcomes in 0.769 and 306.650
seconds. Both ring runners exited zero with terminal `UNRESOLVED` results and
no compute child remaining. The structured results are equal after removing
only engine and timing fields. This rejects a simple `std`/`slimgb` switch as
the next R4 strategy; it does not compare complete bases or establish a
category or nonexistence result. The next bounded unit must test a replayable,
equivalence-preserving algebraic reduction on this fixed direct presentation,
or make another CAS consume exactly that presentation and first pass the same
low-rank output boundary. No complete R4 worker is admitted by this result.

The first such reduction at exact commit `e72f4f7b` projects each selected
prefix exactly into the polynomial subring on the variables it actually uses.
Faithful polynomial-ring extension preserves the unit-ideal question, and the
complete C4 regression checks noncontiguous-variable remapping. On the same
direct prefix indices, prefix 8 used 35 rather than 163 declared variables and
returned `proper_subideal` in 0.313 seconds; prefix 12 used 39 variables but
still timed out in 306.596 seconds. The terminal ring result remained
`UNRESOLVED`. The transformation is retained as an exact input contraction
and exposes the true active dimension, but it did not cross the fixed runtime
frontier. The following units therefore audit the twelve binomials against the
exact M1-unit/nonunit split and compare the same prefix after complete M1
localization; they do not extend the budget or start a full R4 worker.

That structural audit is now terminal. At exact commit `1b7667e0`, the fixed
direct prefix has twelve binomial generators on 39 active coordinates: 13 are
independently known M1 units, 26 are not known invertible, and none of the
twelve generators is supported only on known units. The existing pure
Laurent-character/Smith path therefore does not apply directly. At exact
commit `9788d554`, the same fixed prefix further has eight generators with a
nontrivial common monomial factor, six opposite-coefficient binomials, and only
four coprime toric-form binomials. Exact support incidence puts all twelve
generators and all 39 active variables in one highly coupled component. The
one-second killable `std` observation timed out after 7.889 seconds; its ring
runner nevertheless closed normally in 33.19 seconds with 2,073,952,256 bytes
peak RSS and zero swaps. This rules out direct component splitting and any
scientifically invalid promotion of all 26 nonunits to units. It also clarifies
that the prefix probe measures the affine basis phase: M1 nonvanishing is
metadata there and enters the complete route only through saturation or the
exact Rabinowitsch presentation. This selected exact per-term support
accounting and a matched complete-M1 Rabinowitsch differential as the final
bounded checks below. No toric saturation, partial component, prefix result,
or support pattern may be treated as a category or enumeration verdict.

Exact per-term supports added at `30609fac` make that last denominator
auditable without another algebra call. Treating each nonunit coordinate only
as zero or nonzero, the twelve support equalities admit exactly 7,438,284 of
the 67,108,864 assignments on the 26 nonunits (about 11.08%). One exact
disjoint cube cover has 543 leaves, so support logic gives a useful roughly
nine-fold combinatorial rejection but not a practical branch-by-branch
Gröbner plan, especially because this is only twelve of 5,542 selected
reduced equations. The assignment count is exact support accounting; it says
nothing about solutions inside a surviving stratum.

The matched complete-M1 localization differential is also terminal at
`976f0160`. It uses the same twelve original indices and the production
`m1_unit_content_scalar_dedup@v1` normalization. The affine projection has 12
generators, 24 terms, and 39 active variables; the exact Rabinowitsch
presentation has the same 12 normalized selected generators plus three
localization equations, 34 terms, and 56 active variables. Under the same
one-second killable-child request both returned operational `timeout` after
7.825 and 7.600 seconds, and the parent returned terminal `UNRESOLVED` in
42.04 seconds with 2,006,056,960 bytes peak RSS and zero swaps. This rejects
only the hypothesis that direct complete-M1 Rabinowitsch localization makes
this prefix immediately easy.

A local Singular 4.4.1 library audit found no ready-made exact replacement.
`resbinomial.lib` resolves singularities rather than decomposing this solution
set; generic saturation and primary decomposition still begin from standard-
basis work; and `normaliz.lib` is only a file-based interface to an absent
Normaliz executable whose lattice-ideal input also requires coefficient-one
binomials. The repository's existing replayed Smith/character reduction
already handles the applicable rational-character case more generally. No new
CAS adapter is justified by the fixed workload. Generic R4 completion remains
open and high priority, but the current bounded prefix has reached a documented
capability boundary. It should reopen only for a theory-motivated exact
cellular/decomposition method with reverse replay and low-rank controls, not
for a longer timeout, another batch/engine toggle, or a new wrapper.

The progress analyzer now reports the latest worker stage separately from the
stage attached to the latest native Singular sample. This prevents an old
native line from making a later worker transition appear current. It remains
read-only and does not infer process liveness, completion fraction, ETA,
strategy choice, or scientific verdict.

An earlier contract audit of batch8-mstd versus its toric descendant confirmed
that they shared the R4_005 proposition but were not a controlled performance
pair: presolve closure, localization, and several bound sources differed. Their
observations remain route diagnoses, not a speedup comparison. Source-bound
terminal fusion verifiers pass fixed positive and negative controls with
byte-identical outputs. Every nonterminal plan retains zero scientific
authority, and an empty internal candidate still projects only to zero
proposals, never a noncategorifiability verdict.

### Generic scalar category completion

A bounded architecture experiment showed that Python-owned exact request and
origin accounting can drive the existing Julia `N -> F` / `N/F -> R` kernel.
Fixed source-blind `R2_001` predecessor/candidate outputs were byte-identical
and verifier-positive; an explicitly closed local batch also returned 16
distinct `R3_001` N/F/R presentations with 16/16 positive complete-object
verdicts. These are retained experimental findings, not a current completion
owner or a rank-wide census.

The consumer audit found no bounded cluster that the Python-control experiment
could replace. Publishing its approximately 860-line module/test pair would
therefore have created a second framework without retiring a predecessor; the
unconsumed source was removed before promotion. The earlier standalone
`first_positive` owner, Julia runner/replay, private schemas, and sole test are
now also retired as one self-consuming wrapper cluster. Its historical
candidate proposition remains in Git and the ledger, while the retained causal
category attempt owns complete normal-return proposal archiving and batch
verification and the exact solver/ring runner remain available. The smaller
shared completion contract remains live through the finite-symmetry path. A
future generic cutover starts only after naming one whole replaceable consumer
cluster and reruns the exact differential. Parent-F proof reuse and global
`R3_003`/`R3_004` coverage remain open.

### A1 symmetry verification

The exact-`769664a` levels 5--13 campaign and path differential finished with
process exit 0. All nine candidates were exact-equal to their dense
full-verifier results and full-positive; levels 5--12 were independently
reopened complete units and level 13 ran in the resumed differential. The
P1-R97 candidate removes that completed experiment's current executable
manifest/run/resume wrapper and level-specific replay adapter after their three
focused controls pass. Git and the immutable external result roots retain the
historical computation. The general A1 constructor and independent formula
replay remain, as does the complete verified R4_005 level-7 even-subcategory
path. No release, product, admission, identity, or census authority follows
from the historical levels-5-through-13 result.

### Z14 and external sources

The source-blind Z14 target has completed exactly one formal mechanical slot.
Its bounded [trial record](docs/reports/z14-seed-trial-readiness-2026-09-01.md)
binds one 144-slot plan over 36 exact branches with four source-blind polar
directions each. At exact implementation commit `0b0e0753`, the clean
frozen-safe-copy full gate passed and global ordinal 1 ran in visible `tmux`.
The coarse solver returned `ITERATION_LIMIT` after 80 accepted iterations, 80
Jacobian builds, 4,241 residual evaluations, and 19.039 seconds of numerical
work, so the complete slot outcome is `COARSE_NUMERICAL_MISS`. Fine
refinement, exactification, complete-F compilation, and the general verifier
did not run. An identical subsequent invocation deeply reopened the complete
checkpoint with the current Julia checker and performed no new numerical slot
evaluation. This closes the one-slot execution and conservative whole-slot
resume preflight only. A subsequent science review selected the four
mechanical directions of that same first exact branch as the minimum useful
next denominator. The existing Python owner now has a minimal serial consumer
for that fixed sample: a fresh invocation still evaluates only ordinal 1,
while an identically bound resume may deeply reopen the complete prefix and
evaluate the missing suffix through ordinal 4 under the frozen four-new-slot
ceiling. Focused success, failure, noncontiguous-prefix, and zero-new-work
reopen controls pass. Exact commit `88a08b57` then passed the frozen-safe-copy
full gate and ran the fixed sample. `sample-start` evaluated ordinal 1;
`sample-resume` deeply reopened it and evaluated ordinals 2--4. All four slots
ended `COARSE_NUMERICAL_MISS` after 80 iterations and 4,241 residual
evaluations each, with maximum residuals between about `0.3671` and `0.3795`;
fine refinement, exactification, complete-F compilation, and verification did
not run. Their numerical phases totaled 75.623 seconds. A final identical
resume deeply reopened all four complete checkpoints and evaluated zero new
slots. This is evidence that these four deterministic directions did not make
the current coarse route reach its target on this branch within the frozen
budget; it is not evidence that the branch or Z14 target has no solution. The
other 140 mechanical slots and every LLM slot remain unopened. No category,
category-nonexistence, proposal-method comparison, novelty, or other
scientific result follows.

The subsequent [constrained-route audit](docs/reports/z14-constrained-seed-route-audit-2026-09-02.md)
uses exact cyclic automorphisms to partition the 36 labelled base branches
into twelve three-member solver orbits, without changing the completed
144-slot denominator. On one matched representative sample, a constrained
phase route produced five of twelve numerical survivors; a direct
equation-(3.3) linear-first route produced three of twelve with fewer residual
evaluations but lost two phase survivors. The selected hypothesis is therefore
phase basin finding followed by linear-space precision refinement, not direct
replacement of the phase route. Both routes remain untrusted proposal methods
and reuse the complete residual target.

One adaptively selected survivor on branch `z14-plus-14-p1-q27-c1` was refined
at high precision, all thirteen unknown coordinates were recognized in
`QQBar`, and the unchanged exact checker returned all 239 source residuals as
zero after about 3,780.5 seconds. This was an interactive dirty-worktree
diagnostic, not an atomic retained run. The reviewed implementation at exact
commit `c631226e` removes the redundant second residual replay, forwards inner
exact progress through the Cuntz compiler, and passes the focused target,
seed, compiler, equivalence, proposal/evaluation, and progress controls; its
clean frozen-safe-copy complete G0/G1 development gate also passes. Exact
commit `68c22497` adds only the fixed survivor build/deep-reopen seam. Its
clean isolated formal build has now returned with command status zero:
constrained refinement converged in 36 iterations and 469 residual
evaluations, and the independent persistence replay returned all 239 exact
residuals as literal zero in about 3,835.9 seconds. The atomically written,
deeply reopened 7,032-byte compiler input has artifact ID
`cyclic-near-group-exact-invariants-sha256-393e14524d42427706511516bbeae6da4a69f3cb7a896da653dfce7becbf2721`
and file SHA-256
`6bf811bc00b201314a331b328d8f6081974ce66dbd6963e8cd97f5b721d300f0`.
This remains an exact invariant rather than a complete F presentation,
matrix-pentagon result, category identity, retained category root, category
claim, novelty, or census. The continuation does not block the rapid symmetry
lane.

The current implementation owns that continuation without adding a Z14
framework. The existing Cuntz generator accepts either its two named Z3
controls or one strict persisted cyclic exact-invariant artifact. That artifact
crosses all source equations exactly once in the fresh compiler process before
a private post-validation worker constructs complete N/F; serialization also
has a counted coordinate denominator. A persisted `Z1+1` control passed this
route and both the general replay kernel and qualified typed object executor.
The generalized `Z3+3` control preserved its prior 20,520-byte canonical spec
and digest, and the safe-copy full Cuntz regression remained positive. The
original order-fourteen compilation ran from frozen commit `6e008955` as
an unchanged algorithmic control until the 2026-09-03 host interruption. It
returned from its fresh
239/239 exact-invariant replay and invariant wrapper before entering the
1,793-check Cuntz endomorphism replay. In the rho-orthogonality block, pair
`1 x 16` alone took about 2,243 seconds; a frozen fixed-workload probe makes
pairs `1 x 5` through `1 x 14` only about 34 seconds in total, isolating the
adjacent 5,880-product pair `1 x 15` at about 2,309 seconds. Process sampling
places the long interval in FLINT `QQBar` binary operations and polynomial
factorization, not in an idle outer loop.

The current compiler keeps the same exact Cuntz reduction but, only inside
rho orthogonality, groups identical exact operand pairs and coefficient
signatures before evaluating them. A frozen `1 x 15` differential reduced the
same 5,880 matched contributions to 28 unique exact products and returned the
same literal zero in about 61 seconds rather than about 2,428 seconds. A
six-pair matrix, including exact-zero and exact-one diagonal/off-diagonal
cases, agreed with the ordinary implementation where both were evaluated and
exposed dynamically backed-off progress within its largest grouped product
and signature sets. The complete Z3 regression retained its prior canonical
20,520/20,530-byte outputs, 5,346 pentagons per orientation, and mutation
negatives. Frozen commit `4bd09738` reached 499/1,793 checks while replaying
the exact Z14 artifact before the host interruption. These controls establish
a promising exact optimization and an observable full candidate, not full
784-pair equivalence or a returned complete F presentation. The continuation
remains known-heavy—57,738 emitted F coordinates followed, if compilation
returns, by 13,371,512 pentagon predicates—and no category is yet claimed.

The recovery from exact `4bd09738` returned its complete 239-check invariant
replay and reached `270/1,793` Cuntz checks before the 2026-09-04 host crash.
Its progress proves that the grouped implementation was moving, but the run
produced no complete spec or whole validated resume unit. It remains stopped;
any replacement must begin at an allowed whole-unit boundary and be justified
against current priorities. Only a terminal complete spec followed by the
existing qualified verifier and identity path can become category evidence.

The held-out proposal audit identifies Z14 seed selection as the only
implemented coordinate with real non-exhaustive LLM headroom; the current
finite symmetry/family choices are deterministic-floor-saturated controls.
Cross-pair product caching and signed cancellation failed their fixed gates,
while the relative coefficient-home feasibility and PRES6 shared evaluator
passed. PRES7 then proved all 406 complete-block coefficients lie in one
degree-48 home and returned all 784 exact rho-orthogonality checks, but its
17.12 GB high-water mark failed the fixed 9.70 GB integration gate. The helper
candidate is withdrawn. PRES8's direct expression of 406 separately derived
coordinates was also rejected after irreversibly failing its time gate.
PRES10 qualified constructive propagation in a degree-48-by-2 relative tower
across the complete denominator. PRES11A then qualified the minimal private
coefficient-image seam through the repository's existing Cuntz rho and
orthogonality owners under the same exact/resource denominator. PRES11B then
attempted the separately preregistered full context and was performance-
rejected inside its ordinary `QQBar` range sum, after unitary and rho
orthogonality returned but before covariance. PRES11C returned that exact range
relation in the coefficient image and under the time gate, but failed the
memory gate and was withdrawn. PRES11D reduced that peak by 13.51 percent with
natural-boundary collection but still failed the gate. PRES11E's global
pre-materialization grouping returned the exact relation and materially
improved range time, but 14.02 GB peak RSS still failed the gate and the
candidate was withdrawn. PRES11F was limited to a structural diagnostic before
any quotient-aware implementation. PRES11G then proved that exact value
interning plus bottom-up compact quotient reduction reaches scalar one, but its
9.75 GB peak failed the fixed memory gate by 0.53 percent and the candidate was
withdrawn. PRES11H removed the complete exact pair-product tables and preserved
the same quotient, but retaining all signature accumulators raised peak RSS to
9.80 GB and also failed. PRES11I now streams the fixed 75,409 signature entries
through one live signature accumulator with immediate exact interning. It
retains the same quotient, passes the unchanged gate at 8.37 GB maximum RSS,
and opens only a separate covariance/full-context proposition. PRES11J
returned the complete prefix but its monolithic continuation failed the
unchanged memory gate at 11.87 GB. PRES11K isolated the existing range and
covariance relation lifetimes, then failed the 9.70 GB memory gate at 10.98 GB
and the 900-second covariance gate after 663/784 returned relations. PRES11L
removes only the unnecessary inner covariance callbacks while retaining
relation-level observability. It passed the exact small and development gates
and now has one frozen context-only Z14 trial active; bridge cutover and F
compilation remain closed.
See the
[PRES7 report](docs/reports/p1-a-z14-complete-rho-orthogonality-differential-2026-09-05.md),
[PRES9 report](docs/reports/p1-a-z14-raw-source-absolute-home-rejection-2026-09-05.md),
[PRES10 report](docs/reports/p1-a-z14-relative-tower-propagation-differential-2026-09-05.md),
[PRES11A report](docs/reports/p1-a-z14-minimal-cuntz-coefficient-image-integration-differential-2026-09-05.md),
[PRES11B report](docs/reports/p1-a-z14-full-cuntz-context-range-sum-rejection-2026-09-05.md),
[PRES11C report](docs/reports/p1-a-z14-coefficient-image-range-sum-memory-rejection-2026-09-05.md),
[PRES11D report](docs/reports/p1-a-z14-range-image-boundary-reclamation-rejection-2026-09-05.md),
[PRES11E report](docs/reports/p1-a-z14-global-range-coefficient-aggregation-memory-rejection-2026-09-05.md),
[PRES11F report](docs/reports/p1-a-z14-range-quotient-structure-diagnostic-2026-09-05.md),
[PRES11G report](docs/reports/p1-a-z14-compact-quotient-range-memory-rejection-2026-09-05.md),
[PRES11H report](docs/reports/p1-a-z14-pair-incidence-signature-accumulation-memory-rejection-2026-09-05.md),
[PRES11I report](docs/reports/p1-a-z14-signature-local-streaming-accumulation-differential-2026-09-05.md),
[PRES11J report](docs/reports/p1-a-z14-full-context-covariance-entry-memory-rejection-2026-09-05.md),
and [PRES11K report](docs/reports/p1-a-z14-relation-phase-liveness-rejection-2026-09-05.md).

External-source reproduction remains a parallel benchmark/evidence program.
It is not a prerequisite for trial search or for improving the live
LLM/symmetry chain.

## Active-mainline extraction and repository-contraction status

M0 established the stage-shaped live vertical, narrowed the selected Julia
closure, classified every executable source, contracted the ordinary gate, and
reconciled current documentation. It was an extraction and qualification
boundary, not completion of physical repository contraction.

P1-R124 is the latest protected refactor code checkpoint. The tree contains 66
live-core and 581 claim-scoped executables, 647 sources and 268,826 physical
source lines. The checkout therefore remains well above the 300-source and
120,000-line maintainability ceilings. Classification prevents dependency
drift but is not permission for deletion.

Each further cut must select a whole obsolete consumer or one fixed-workload
kernel cutover, establish that the retained current owner is not scientifically
weaker, run proposition-sized controls and the complete safe-copy gate, then
remove the predecessor without a compatibility wrapper. Released data,
historical evidence, dated reports, and exact producing revisions are outside
the deletion boundary. Python/Julia changes follow the same rule.

The [P1-R124 report](docs/reports/p1-r124-historical-positive-strata-launcher-contraction-2026-09-05.md)
records the latest cut. Earlier contraction evidence remains in the dated P1-R
reports and append-only task ledger rather than this current-state owner.

## Nonclaims and known gaps

- No current result establishes a new category.
- No selected family census, global equivalence quotient, or external novelty
  claim is complete.
- Development-local S1 and held-out S2 are terminal bounded calibrations, but
  neither establishes model advantage, a permanent LLM allocation, or a
  release-API transport qualification.
- The `Z/2 x Z/4` S2 trial sampled eight slots from 29 eligible held-out orbit
  representatives; it is not a full-domain SP2 partition or novelty result.
  Its rank/`N` external comparison leaves the sole nonempty compatible
  AnyonWiki fibre unresolved and grants no exact-positive equivalence.
- The completed finite G5 package and independent receipt remain named by
  exact IDs and reports, but a current project-storage audit did not locate
  their 4,666-byte and 2,614-byte canonical files. The package-specific
  Layer-37-through-85 executable replay is now retired; reopening that
  historical result requires its producing Git revision plus restored archive
  bytes. This is an explicit current-capability deferral and artifact-
  availability gap, not a refutation of the recorded finite computation or a
  template for future G5 claims.
- Identity implementation provenance is not yet packaged as a release artifact.
  Current identity kernels receive independent Python checks of the complete
  coordinate domain, canonical gauge lattice, and SP2 envelope binding, but
  not an independent exact reevaluation of every invariant value. Release
  review must select the final implementation/evaluator binding and any
  claim-required independent C7 replay.
- The stopped R4 toric-v8 and bounded-v9 observations have no terminal result,
  proposal, verifier output, or controlled performance claim. Their dormant
  specialized implementations are retired; reopening generic R4 requires a
  new theory-motivated exact decomposition rather than reviving those intents.
- The proposal-only Atlas MC1--MC4 profile/subject/claim/component registry
  cluster is retired. Its later 47-descriptor frozen artifact remains
  historical evidence at its producing revision, not a current component
  registry or writer path. Selected N callbacks are direct, E3 binds its exact
  current implementation closure locally, and a fresh composite E3 native
  result still requires configured LRAT producer/reference executables.
- The generic category experiment has passing R2 predecessor/candidate and
  R3_001 source-blind exact-output observations, but its unconsumed cutover
  source was rejected rather than retained as a parallel framework. There is
  no current verifier cutover or rank-wide braided census; global low-rank
  fusion coverage for `R3_003` and `R3_004` remains open.
- The exact Z14 source equations have one earlier unretained diagnostic
  survivor and now one clean formal exact-invariant artifact. The formal build
  and its independent 239/239 persistence replay returned positively, but the
  artifact is only compiler input and is neither resume state nor database
  input. Frozen commit `6e008955` was the ordinary-algorithm control, while
  frozen `4bd09738` was the grouped-exact full candidate; both were interrupted
  by the 2026-09-03 host reboot and neither
  has returned a complete presentation, positive matrix-pentagon receipt,
  identity result, or retained category root. The direct consumer and
  qualified verifier handoff are covered by low-order controls, but no Z14
  category verdict follows.
- Claim-scoped code volume remains large. Classification alone is not a
  maintenance or retention result: obsolete owner/backend/glue/test chains
  must be physically removed after proposition-scoped non-weakening and
  source-binding review, while selected independent implementations remain
  separate.
- Product L0/L1/L2, signatures, admission, writer, and database release remain
  inactive pending human review.

## Compact milestone history

- July 2026: exact based-ring, category, identity, evidence, and KB contracts
  were established; see ADRs 0001--0038 and dated reports.
- Early August 2026: lossless proposal accounting, closed artifact references,
  released-category identity layers, and claim-scoped gates were established;
  see ADRs 0039--0046.
- Mid-August 2026: external-source roles, search-mainline separation, and
  relative comparison scope were corrected; see ADRs 0047--0050.
- 27--29 August 2026: complete-category rapid search, Python-first control, and
  whole-repository contraction were accepted in ADRs 0051--0053.
- 30 August 2026: the active vertical and Julia kernels were contracted,
  lifecycle/gate boundaries strengthened, temporary worktrees reduced, all
  current documentation received a second canonical-owner review, and the
  coherent M0 tree passed clean Z5/Z14 controls plus the frozen safe-copy
  development gate.

Detailed exact-commit and artifact chronology remains in `docs/reports/`,
`tasks/ledger.jsonl`, and Git history. Those records are historical evidence;
they do not override this current status or [the roadmap](docs/ROADMAP.md).

## Maintenance rules

1. Update current execution order only in `docs/ROADMAP.md`.
2. Update live system ownership only in `docs/ARCHITECTURE.md`.
3. Add milestone outcomes here as compact facts, not repeated transcripts.
4. Put detailed one-off results in a dated report.
5. Never rewrite released database or historical artifact bytes to match new
   code.
6. Run known long tests from frozen safe copies and keep core development in
   the main worktree.
