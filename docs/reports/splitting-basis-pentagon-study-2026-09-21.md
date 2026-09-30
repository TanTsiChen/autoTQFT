# Complete splitting-basis pentagon study

Date: 2026-09-21. Theory baseline: `b21b4516`, containing published main
`909131bb`. Scope: a candidate-specific mathematical/performance experiment,
not trusted verifier adoption, category discovery, a new DB or whole P1-A/P1-R
closure. The later integration section below supersedes the initial experimental
status only at its stated scope. The preceding C7 receipt-responsibility contraction is a separate
qualified implementation unit.

## Question and mathematical boundary

Can complete exact binary splitting maps prove every pentagon more cheaply
than the current exhaustive F-contraction route? The
[sufficient conditions and local proof](../design/multiplicity.md#complete-splitting-basis-certificates)
require positive integer dimensions, complete invertible binary splittings,
strict units and every exact triple-tree F equality. No family label,
representation claim, numerical residual or sampled coordinate is accepted
as a premise. This proves the pentagon by invertible tree changes, not by
assuming coherence and invoking it backwards.

The Python experiment uses the existing exact-value codec and SymPy sparse
domain matrices. It checks every F value and every injection coordinate in
the supplied exact field. Finite support avoids multiplying structural zeroes,
but every entry of each full triple equality is compared. Binary invertibility
uses exact determinants. No group/module or positive-metric claim is inferred.
For projection-gauge F, ordinary transposes supply splittings on vector-space
duals; inverse or conjugate-transpose maps are not substituted.

The paired complete matrix experiments also execute the original native C1,
input, rigidity, associator-invertibility and both-hexagon obligations. The
isolated cost driver replaces only its process-local matrix-equation method:
it reuses the exact original prefix and stops before explicit pentagons,
conditional on the Python certificate. It never edits the reused source,
creates a trusted receipt or changes main's acceptance predicates. Its output
explicitly has no category-acceptance authority. Full original native
verification is the comparison, not a collection of matching field values.

## Complete denominators and controls

| Supplied case | Rank /maximum multiplicity | Positive N channels | Explicit F coordinates | All triple blocks | Full scalar triple equalities |
|---|---:|---:|---:|---:|---:|
| Rep(D3) | 3 /1 | 11 | 24 | 41 | 216 |
| D(S3) | 8 /1 | 116 | 2,623 | 1,344 | 46,656 |
| Rep(A4), each of two gauges | 4 /2 | 19 | 123 | 94 | 1,728 |
| D(A4), each of two gauges | 14 /2 | 497 | 62,317 | 10,100 | 2,985,984 |
| Retained CG Rep(Aff1(F11)) | 11 /9 | 131 | 12,520 | 1,641 | 1,331,000 |

The binary dimension equalities also give an independent arithmetic check on
the last column: summing `d_a d_b d_c d_d` over all left paths yields
`(sum_a d_a^2)^3`. This is a count of full vector-space scalar equalities,
not a universal runtime estimate or the native pentagon count.

All **24** small Rep(D3) F coordinates and **123** Rep(A4) coordinates in
each raw/complex gauge are individually altered and rejected: **270**
coordinate adverses. The small suite has eight additional missing, extra,
dimension, singular, unit and incompatible-injection controls. Matrix controls
reject duplicate multiplicity maps, a non-pivot map alteration, and a coherent
F presentation paired with another gauge's coherent but incompatible bases.
Both coherent Rep(A4) presentations pass the full native verifier separately.
This explicitly distinguishes a rejected certificate from an invalid category.

A deliberately wrong R still passes the pentagon-only certificate but fails
the retained native hexagon stage. The observation callback is deliberately
broken; the mathematical result and original input bytes remain unchanged.
No timeout, field failure or infrastructure exception is reclassified as a
mathematical negative.

## Complete affected cost

The initial normal public verifier invocation on original D(A4) takes
**50.45 s**, including **34.00 s** for all **8,982,806** pentagon predicates
and **4.70 s** for all **127,948** hexagon predicates. This is the current
optimized arithmetic route, not the older 425-second worker baseline.

The paired isolated runs below use the same native driver and environment,
including serialization and process startup. The combined column includes
certificate preparation, the entire Python check and remaining native checks.
The baseline column starts from already supplied complete F/R; preparation is
shown separately so construction is not silently assumed free.

| Complete supplied case | Certificate preparation (s) | Entire certificate (s) | Remaining native process (s) | Combined including preparation (s) | Full native process (s) |
|---|---:|---:|---:|---:|---:|
| D(A4), retained original gauge | 0.067 | 8.049 | 16.194 | 24.348 | 51.894 |
| D(A4), reconstructed complex gauge | 12.007 | 8.309 | 16.488 | 36.842 | 55.379 |
| Retained CG Rep(Aff1(F11)), reconstructed certificate | 0.976 | 2.462 | 10.098 | 13.538 | 15.566 |

Both D(A4) paths cover all 127,948 hexagons. The affine baseline covers all
**1,341,331** pentagons and **26,242** hexagons; the combined path retains
all 26,242 hexagons. Affine certificate cost is dominated by complete binary
determinants (**1.98 s**), not its triple equalities (**0.228 s**).

These are bounded paired observations, not a statistical performance claim,
universal verifier speedup or LLM superiority. Public receipt assembly,
persistence, original-result reopening and downstream consumption are **not**
measured for the experimental route. Main's current public verifier remains
unchanged. The smaller affine improvement particularly requires complete
consumer measurements before adoption.

## Failure, recovery and storage

The extended run completes both D(A4) gauges, then stops when current affine
F differs from the chosen old reference. Read-only investigation identifies
two already recorded gauges: `p11-original.json` is the explicit ratio-formula
reference; `p11-charge.json` is the shared constructor's CG gauge. The existing
transport and checked records distinguish them. Captured CG projections cannot
be attached to the formula reference without actual transport.

Only the affine case resumes, using its matching retained CG record. Every
current N/F/R coordinate agrees with that original record; its entire
certificate and full native comparison pass. All four original affine records
remain byte-identical. The original D(A4) spec and construction data also remain
unchanged. The failed run, its source and the correction are retained; neither
table is relabelled or rewritten and successful cases are not rerun during
this recovery.

Initial, extended and affine-only processes take **59.55 /206.06 /29.38 s**,
with peak RSS **3,568,467,968 /3,403,776,000 /1,777,385,472 bytes**, respectively,
and zero swaps. The extended process exits nonzero at the gauge mismatch;
the other two exit zero. Each has one actual tmux computation and one passive
observer; all owned sessions are closed after completion.

`WORK/theory-splitting-certificate.TsP8yCsU` holds the small experimental
sources, logs and summaries. It reuses
`WORK/theory-presented-matrix.bUN6fXpc/source` and the previously qualified
environment. Temporary native input staging is removed after each call.
No source checkout, environment or DB copy is added. Experimental source is
retained here because it is necessary to reproduce the study and is not yet
a trusted main implementation.

## Decision and next integration boundary

The next bounded integration candidate implements sparse tree contractions in
the existing native arithmetic domain, reusing `Verify`'s exact field/image
checks rather than adding another number-field implementation. On the original
D(A4), all 497 binary channels, 10,100 nonempty triple blocks and 2,985,984
scalar equalities pass. The entire cold process takes **16.52 s**, peak RSS
2,118,303,744 bytes, zero swaps; the certificate call is 9.780 s. This is not
the complete category/public-path cost and is not a paired Python/native
speedup claim.

Its small matrix controls reject each of 123 separately changed F coordinates
and six channel/dimension/map/convention adverses. A rejected proposed basis
does not invalidate the unchanged presentation under the full generic verifier;
a wrong R passes the pentagon-only certificate but fails the retained native
hexagons. The final controls take **17.36 s**, peak RSS 1,849,245,696 bytes, zero
swaps. Original inputs remain unchanged. The same work root retains
`native.jl`, the complete/adverse drivers and their logs; no additional source
checkout, environment or category DB is created, and both observers are closed.

This is still an isolated integration candidate, not trusted adoption. The
routine assumes the original full matrix input prefix; that owner must still
check redundant unit entries, completeness, C1 and rigidity. A further
**13.56 s** control passes a coherent complex non-diagonal gauge under both
this certificate and full original N/F/R verification, rejects another coherent
gauge's bases, and preserves results when observation fails. Canonical redundant
unit entries pass; contradictory unit entries and missing F remain rejected by
the original prefix. Peak RSS is 1,489,518,592 bytes, zero swaps; private input
staging is removed. Complete proof binding, fallback semantics and actual public
cost remain required. No production predicate or receipt is changed by this
candidate.

Continue toward a scoped trusted implementation; do not claim that it has
landed. The mathematical and measured results justify that next unit, not a
larger census, new model pilot or open-ended gauge-tuning campaign.

Use the existing closed-object input/evidence owner and qualified native
predicate owners. The experimental process-local replacement must not become
production code. Qualify complete input semantics, including canonical
redundant unit entries that the initial compact experiment rejects; bind the
actual certificate to the same complete subject; preserve remaining native
predicates, operational outcomes and original-result reading. Add actual
public/consumer measurements and acceptance before claiming an integrated
improvement. Avoid a separate family verifier, native receipt producer or
new orchestration layer.

Self-review: this advances mathematical support for complete matrix inputs,
including multiplicity nine, but is not a repository contraction or a new
category. The qualified census remains **471 executable files /218,940 lines**.
The 300-file/120,000-line whole-repository target, all retained pre-release
tasks and formal receiving of `f2d684f9` remain open. Continue material
whole-responsibility contraction alongside the selected scientific integration.

## Existing-verifier integration and complete public cost

Implementation baseline: `f69c8d59`. The existing closed-object Python API now
accepts optional `splitting_basis_raw`, and its ordinary CLI exposes
`--splitting-basis`. The same worker stages the bytes, binds its actual input
digest and retains them in the ordinary proof. No new category-spec field,
process owner, saved proof state or family-specific verifier is introduced.
The native `Verify` owner checks the sufficient premises and reuses its exact
field image for F invertibility. Missing/malformed/false optional premises
select the full generic pentagon route. Unexpected backend failures remain
nonresults, not mathematical negatives or permission to continue contaminated
state. Both complete hexagons remain unchanged.

Complete Rep(A4) controls use a genuine complex non-diagonal multiplicity
gauge. They reject all 123 separately changed F coordinates and malformed,
missing, duplicate, wrongly shaped, all-zero, singular and wrong-convention
binary maps. In particular, all-zero maps would make triple equations
vacuous; binary invertibility must reject them. Wrong coherent bases fall back
to the positive generic proof of the unchanged category. Correct redundant
unit coordinates pass; contradictory unit coordinates and incomplete F retain
their original input outcomes. A wrong R still fails complete braiding.
Observation failure does not change the result. Complete N/F, N/F/R and
operational nonresults retain their auxiliary bytes and reopen without a
process or current-source comparison; the actual category-input consumer
preserves the full presentation. The extended focused run passes in **86.83 s**,
peak RSS **1,632,206,848 bytes**, zero swaps, after the earlier combined matrix
suite passed in 154.98 s. The CLI call and two block-start observations are
included in the following full gate, which is still running.

| Supplied complete N/F/R | Generic public path, s | Certificate preparation, s | Certificate public path, s | Total including preparation, s |
| --- | ---: | ---: | ---: | ---: |
| Original D(A4), rank 14 /multiplicity 2 | 54.565 | 0.030 | 22.075 | 22.105 |
| Retained CG Rep(Aff1(F11)), rank 11 /multiplicity 9 | 16.953 | 0.979 | 13.603 | 14.582 |

Each public path includes fresh verification, persistence, complete reopening
and actual category-input export. Both methods bind exactly the same complete
subject and cover the same category proposition and stage outcomes. The
certificate proof reports 10,100 /1,641 triple blocks and 2,985,984 /1,331,000
scalar equalities, respectively; all **127,948 /26,242** hexagons still run.
The affine preparation reconstructs matching CG projection maps and transposes
them on dual spaces; it checks every current N/F/R coordinate against the
retained input. It does not relabel the separate formula gauge or export those
dual-space maps as original module data. Construction of the already supplied
category is excluded equally from both verification baselines; certificate
preparation is not treated as free.

All original inputs remain byte-identical. Temporary complete proofs are
removed after reading; no DB is added or overwritten. The paired-cost process
takes 108.51 s, peak RSS **3,433,725,952 bytes**, zero swaps. These single cold
paired observations qualify useful methods on the two cases, not a universal
or statistically established speedup, new category or LLM advantage.

The existing `WORK/theory-primary-owner.4lMDO0` snapshot and environment are
reused. `splitting-qualification.log`, `splitting-completion03.log` and
`splitting-public-cost.json` retain the complete results. Earlier driver
failures (an artifact-label character, an added test's tuple syntax and the
retention helper's assumption that every result reached a second predicate)
are preserved and corrected; none is a category refutation. The last correction
extends the shared adversarial reader control to contract-stage nonresults.
Full G0/G1 on `a4705a18`'s executable source passes in **1,053.10 s**, peak RSS
**2,748,563,456 B**, zero swaps (`splitting-gate.log`). The ended compute and
its observer were closed before reusing the same source for consumer work.

Self-review: this delivers a measured mathematical method through the existing
proof/public consumer. Automatic inference and formal receiving are not
qualified. The implementation and necessary controls add 359
executable lines and no files, leaving **471 /219,264**. This is scientific
capability, not P1-R contraction. Keep the physical gap and other-owner
acceptance open; continue whole-consumer replacement rather than describing
this addition or another helper edit as whole-repository refactoring.

### Generated-method consumer

The existing method output may now contain exactly `spec` and
`splitting_basis`, instead of the spec alone. The complete scalar/matrix
profiles do not change, and the optional input requires matrix indexing.
There is still one confined output collector, one combined byte grant and
one candidate/verification path. Privacy checks precede retention of either
field; auxiliary exact literals obey the existing integer/degree bounds.
The candidate parameter holds the auxiliary values, the shared verifier
receives their frozen bytes and the result reader binds the proof to that
same proposal. This is not a current-code lock or a second category schema.

Six scripted complete matrix cases exercise the actual worker: NF, NFR,
zero associator, zero braiding, coherent electric Rep(A4) splittings and
an empty certificate. Correct splittings select the proof method; the empty
certificate proves the same valid category by full pentagons. A later wrong R
remains DISPROVED even with correct splittings. The same executions cover
feedback, experimental qualification/revocation, original proof reopening,
exact auxiliary binding, full category export and actual lattice task/worker
reads without recomputation. No model call, novelty or general method theorem
is inferred from these known fixtures.

The combined consumer run takes **151.47 s**, peak RSS **1,632,485,376 B**,
zero swaps. Its matrix and presented-data controls pass; the newly added
intake control initially consumes a ninth method in an eight-method test run.
Moving only that control to its own temporary run preserves the limit; all
six affected intake/advertisement tests then pass in **2.98 s**. The earlier
finite-symmetry evidence suite and lifecycle check also pass. This is full
base regression plus affected final qualification, not a single final-head
G0/G1 claim. Logs are `splitting-consumer.log` and
`splitting-consumer-correction.log` in the reused work unit. Temporary outputs
self-clean, the owned compute/observer are closed, and original DBs are
unchanged. Source/environment stay only for the next active dependent unit.

This consumer adds **95 executable lines /0 files**, now **471 /219,359**.
It closes explicit method-to-proof use of the certificate, not automatic
certificate discovery, formal full-chain receiving or physical P1-R. The next
allocation must address a complete responsibility and the selected research
result gap; another helper cut does not resolve the 171-file /99,359-line gap.

### Same-call coefficient-image reuse: not adopted

The 2026-09-24 experiment against `a298ffb9` passed a checked coefficient image
from the complete F check into R when it covered every F/R value and conjugate.
A larger R field retained the original joint-image check. A simultaneous
explicit coordinate proposal retained its separate exact-image obligation;
the splitting certificate could not silently replace that input. No equations,
field embeddings, category input, persisted proof or public contract changed.

For the retained D(A4) presentation (rank 14, multiplicity 2, 497 N rows,
62,317 F entries and 539 R entries), four fresh public executions compared the
actual baseline source with the candidate. Each included verification,
persistence, complete reopening and category-input export. Complete native
kernels and exported presentations/construction information agreed exactly;
the two original input files remained unchanged.

| Complete public path | Baseline, seconds | Candidate, seconds |
| --- | ---: | ---: |
| Generic matrix proof | 64.373 | 64.248 |
| Complete splitting-basis proof | 32.254 | 32.639 |

The same 0.031-second splitting preparation preceded both certificate cases.
These single cold pairs show no meaningful full-path benefit. They are not a
statistical regression finding, universal cost statement or independent
mathematical qualification. The extra mutable holder and fallback branches
are therefore **not adopted**; all four edited source/test files were restored
exactly to the baseline. No 86-line addition or P1-R saving is claimed.

The first candidate passed 6,809 native assertions (37.31 s), the full public
matrix controls (427.03 s), and the persistent/dependent batch controls,
including 43,008 outcome/index/route combinations (51.55 s). The final
simultaneous-input guard passed its affected native/public splitting controls
(185.75 s) and the four complete cost paths. A new test first raised KeyError
by assuming rational coordinates were always explicitly stored; correcting
the test to supply a deliberately wrong image preserved the production
semantics. The failed run and its exact patch are retained. The largest cost
process RSS was 3,843,702,784 bytes, with zero swaps. No full gate, downstream
acceptance, category novelty or release closure is claimed.

Evidence is in `WORK/theory-matrix-image.8NjyTyAC`: `cost.json`, `cost.log`,
the matrix/public/batch logs, `splitting-final.log`, `splitting-final02.log`,
and phase-specific implementation patches. `qualified-implementation.patch`
applies cleanly to `a298ffb9` and recovers the final tested candidate. The
compute completed with exit 0 and its read-only observer was closed. This
negative study closes the candidate, not the still-missing whole-gap P1-R
replacement plan; do not repeat it without a new measured bottleneck.

## Complete splitting proof without duplicate associator work

2026-09-25, over received main/theory merge `f620214b`. Unlike the rejected
image-holder experiment above, this change removes work already implied by
the certificate rather than carrying mutable arithmetic state across stages.
Complete binary splittings realize both triple trees as invertible matrices.
The full triple equalities identify their change of basis with the direct sum
of transposed F blocks tensored with positive-dimensional identities. Thus
each F block is invertible. In the graded case the intervening ambient
associator is also checked invertible. The
[local proof and premises](../design/multiplicity.md#complete-splitting-basis-certificates)
give the precise scope; no unitarity or constructor verdict is assumed.

`Verify` now returns after that sufficient proof. It removes the downstream
certificate argument, duplicate F transport and invertibility traversal, and
unused generic pentagon count. Missing/rejected certificates keep the full
generic path. Original input completeness, C1, rigidity, supplied-field
validation and both hexagons remain mandatory at their existing boundaries.
No spec, receipt, executor, cache, DB reader or public API is added or changed.

The whole matrix-object suite passes in **557.13 s**, peak RSS
**2,258,468,864 B**, zero swaps. It includes complete public NF/NFR and retained
consumers, all 123 single-coordinate F adverses in a complex non-diagonal
gauge, zero/duplicate/singular/wrong-gauge bases, operational failures, wrong R,
69 graded-ambient controls and 83 tensor/generic-fallback controls. A newly
singular two-dimensional F block rejects the supplied certificate and is
refuted by the unchanged generic invertibility predicate. Valid certificates
do not emit the retired duplicate phases; broken observers do not change results.

The complete paired measurement reopens the **original** power-one rank-21,
maximum-multiplicity-2 proof in place: N=1,731, F=705,920, R=1,810. Both paths
check all 64,741 triple blocks /191,102,976 scalar tree equalities and
**1,422,822** hexagon predicates. Their complete scientific kernel bytes equal
the original kernel, not only its positive Boolean.

| Measurement | Before | After |
| --- | ---: | ---: |
| Complete public verification call, s | 163.938 | 146.813 |
| Whole process including original reopening/output, s | 165.03 | 147.97 |
| Peak RSS, bytes | 7,032,864,768 | 5,807,357,952 |
| Swaps | 0 | 0 |

The former path spends 9.649 s counting unused pentagons and 2.698 s on
64,741 redundant invertibility blocks, including 36,787 determinants.
The new path omits those phases; the complete basis and hexagon work remain.
This single cold pair measures about 10.4% lower call time, not a statistical
or universal speedup. Neither path reconstructs the category or persists a
second category DB. This is not independent verification, discovery,
downstream receiving or whole P1-A/P1-R closure.

`WORK/theory-splitting-sufficiency.jujLGgxb` retains the small driver/patch,
compressed complete qualification and paired logs, and two cost summaries. The before
run reuses the receiving source/environment; the after run uses one slim
snapshot with exactly the tested executable changes. The original proof stays
at `WORK/theory-nonzero-gauging.tAow6fs5/run/verification/0001`. The qualified
implementation is committed at `43ebae84`; its 15-MB temporary source was
retired after both workers finished. The retained study is 672 KB, with source
recoverable from Git and the patch. No new permanent source/environment or
category copy remains.

## Next non-group candidate: bounded Haagerup-center intake

The next scientific lead is the authors' complete
[Haagerup-center data](https://github.com/FabianMaeurer/F-Symbols-Double-Haagerup/tree/80dcdbed43194f3641099fdd6d732ee4b950cbba),
not a further repeat of the closed S4 construction. The
[2026 paper](https://arxiv.org/html/2601.20012v1#S3) supplies explicit symbols and
describes a center construction after reducing the parent's coefficient field.
This is literature-informed, supplied-candidate method research, not a blind
proposal or our discovery. Do not launch a full center reconstruction or adopt
an external verifier's verdict merely because the data are published.

The 6,264-byte fusion table at source `80dcdbed` passes the current complete
integer based-ring checker. A 0.177-second sizing calculation gives rank 12,
maximum multiplicity 2, 1,281 positive N coefficients, 1,630,329 F and 1,401 R
coordinates including units. The counts match the authors' reported totals;
our implicit-unit convention instead requires 1,626,161 F and 1,378 R entries.
The largest F block is 18-dimensional. The full generic pentagon denominator
is **2,078,909,772** scalar predicates. This is a workload diagnosis, not a
runtime estimate or a category proof: no supplied F/R has yet been checked.
An additional exact positive-dimension calculation checks every one of the
144 fusion products and gives global FP dimension `(1287+351 sqrt(13))/2`.
The strictly positive total fusion matrix has characteristic polynomial
`(t-1)^10 (t^2-119t+1)`. Its unique positive normalized eigenvector is
nonintegral, excluding a positive-integer dimension character. The combined
bounded diagnostic takes 0.324 s; it uses exact arithmetic, not numerical
diagonalization or a comparison tolerance.

First settle coefficient-field/complex-embedding and path-basis conventions,
complete input decoding and actual cost. Then select a candidate-specific
mathematical reduction or qualified existing backend before a full run. The
current positive-integer vector-space splitting certificate is inapplicable
to this nonintegral case; this is a mathematical boundary, not a rank cap.
No new framework, compulsory external-DB target or language migration follows
from this lead. `WORK/theory-haagerup-intake.2hGrqhmC` retains the small source
tables, bounded diagnostics and results.

A successful complete recursive-tree read supersedes the first capped listing
and failed request: the algebraic F directory has **19,696 files /1,668,455,789
bytes**, versus 2,267,090,869 bytes for its numerical duplicate. Neither F tree
was downloaded. The 868,072-byte exact R table is enough for a bounded next
check: all **1,401** declared coordinates are present exactly once, all **1,281**
blocks are invertible in the declared degree-48 field (1,241 scalar and 40
two-dimensional), and all 23 unit blocks are identity. Exact polynomial
factorization checks irreducibility; the complete small check takes 0.075 s.
It neither selects a complex embedding nor verifies F or the hexagons, and is
not a complete braided-category proof. The first local parser attempt failed
on the README's LaTeX exponents before any algebra; the corrected parser uses
only explicitly checked polynomial/rational syntax, not arbitrary evaluation.

### Bounded CSV embedding and multiplicity conventions

The subsequent intake checks the coefficient embedding and historical packing
before any full import. The primary references are the source CSVs above and
TensorCategories.jl at `5e55c0cf938e8902d36033dc670b0365d34e0e42`:
[symbol packing](https://github.com/FabianMaeurer/TensorCategories.jl/blob/5e55c0cf938e8902d36033dc670b0365d34e0e42/src/TensorCategoryFramework/SixJCategory/FusionCategory.jl#L1831)
and [the constructor's embedding hint](https://github.com/FabianMaeurer/TensorCategories.jl/blob/5e55c0cf938e8902d36033dc670b0365d34e0e42/src/Examples/Haagerup/HaagerupH3.jl#L41).
The old dictionary consumes the structural F matrix columnwise while walking
its differently ordered keys. A fixed key permutation is therefore inadequate:
reconstruct each entire block, then select the current ordered fusion-path
coordinates. The old R dictionary requires transposing its two multiplicity
indices, not inverting the braiding or conjugating coefficients.

`convention_intake.py` retains the actual source blocks and checks all the
entries of two selected hexagon blocks over `Q[x]/(p48)` using both braiding
orientations in the existing row-expansion convention:

| Selected coordinate | Path dimension | Exact scalar equalities |
| --- | --- | --- |
| `(3,3,3)->3` | 18 | 648, all pass |
| `(3,4,5)->3` | 16 | 512, all pass |

The asymmetric second input tests distinct object-order permutations. All 12
entries of three multiplicity-two unit blocks are identity. On the first
nonunit control, naive direct F-key mapping fails the first equality, and
untransposed R fails the second. These are wrong-decoder controls, not source
category counterexamples. The bounded executable finishes in 1.492 s including
field/R intake, root isolation, numeric-source comparisons and adverse checks;
this is not a full-category performance estimate.

Isolating all 48 roots at 512-bit working precision and comparing source
intervals first leaves two embeddings from 324 F entries. Including all 1,401
R entries selects the unique root in
`3/4 < Re(x) < 77/100`, `3/100 < Im(x) < 1/20`, approximately
`0.7609762536 + 0.04008707331 i`. The interval overlap is a numerical-source
consistency check, not an exact coherence premise. Exact equations above are
checked in the abstract number field independently of that selection.
The current constructor hint near `1.29 + 0.25 i` does not select this root of
the CSV polynomial. Its separate artifact presentation has not been compared;
this does **not** establish a defective constructor or different category.

Only seven algebraic F blocks were acquired. The existing work directory now
retains 2.6 MiB of source tables, compressed numerical comparisons, executable
study and JSON results; there is no source checkout or running task. Original
DBs are unchanged. This local study is not a production importer or a complete
category proof: the other F blocks, full pentagons/hexagons, physical claims and
actual full-object consumer remain unchecked. It is not a new release gate.

The next mathematical question is whether the supplied construction exposes a
checked smaller ambient-category proof. The existing integer-vector-space
certificate cannot simply be relabelled for nonintegral dimensions. Any new
sufficient route needs complete premise and original-F binding checks before
it can replace generic pentagons; otherwise the full verifier stays the owner.

### Nonintegral ambient branching: necessary checks and full size

A bounded executable check now tests that lead at the ring level. The ambient
H3 multiplication is taken from [Table 1](https://arxiv.org/html/2601.20012v1)
and independently passes the existing based-ring checker, as does the complete
author center table. In ambient order
`1, alpha, alpha^2, rho, alpha*rho, alpha^2*rho`, the proposed images of the
CSV objects are:

| Center labels | Ambient multiplicities |
| --- | --- |
| 1 | (1,0,0,0,0,0) |
| 2 | (1,0,0,1,1,1) |
| 3 | (2,0,0,1,1,1) |
| 4--6 | (0,1,1,1,1,1) |
| 7--12 | (0,0,0,1,1,1) |

All 144 ordered products preserve this map, including unit/nonzero images.
A dimension-preserving wrong image for object 4 fails 121 product checks.
This establishes a necessary based-ring map, **not** a tensor functor,
splitting basis, category proof or source-gauge identification.

The script counts every coordinate, including units. If complete binary
splitting maps in this nonintegral ambient category can be supplied, their
component matrices have 45,684 entries in 809 nonempty blocks, largest
dimension 13. All triple-tree comparison matrices contain **58,192,425**
scalar equalities, versus **2,078,909,772** generic target pentagon equalities.
The ambient category itself has 1,431 F entries and 46,494 generic pentagon
equalities. The target still has all 1,630,329 F entries; none may be dropped
from the final complete presentation or its binding.

These are exact structural counts, not an operation-count or runtime speedup.
The triple count is checked both as complete target-channel columns and as
the sum of squared ambient-component sizes. A sufficient F proof would still
need a fully verified ambient associator, complete invertible binary maps,
unit/coherence checks and all original target-F bindings. A braided proof also
needs the corresponding R/half-braiding evidence; an unbraided ambient category
does not supply it merely through the ring map.

The author CSV repository at `80dcdbed` has no executable or extra serialized
construction objects beyond CSV data, README, citation and license; its full
tree is not truncated. TensorCategories at `5e55c0cf` has a center serializer
for objects/half-braidings, but that does not establish that the chosen
original-gauge maps were published. Its separately referenced center archive is
550,213,494 bytes according to the LFS pointer at database `82dfd401`; it was
not downloaded or mistaken for a proved source of the required maps.
No center/F reconstruction or massive generic verification is started.

`WORK/theory-haagerup-intake.2hGrqhmC/ambient_branching.py` and
`ambient-branching.json` reproduce this 0.272-second check using the existing
Python environment and original multiplication table. This is a candidate-local
research result, not new trusted runtime machinery or an added release gate.
The next decision is whether complete original-gauge maps are available or
cheaply reconstructible before implementing any new certificate.

### Complete supplied ambient N/F qualification

The smaller ambient premise now has an actual complete control, not only a
ring count. The 76,322-byte author file
`AnyonWiki/algebraic_F_symbols/cat_6_1_2_8_1_0_1.jl` at database `82dfd401`
contains all 1,431 F entries. Field metadata at TensorCategories `5e55c0cf`
specifies the irreducible polynomial `x^4-x^3-x^2-x+1` and its real root near
1.72208; exact root isolation selects the root in (17/10,18/10). This is that
supplied presentation, not a substitution of the center CSV's degree-48 field.

The bounded study parses only complete lists of integers/rationals; it never
executes the downloaded Julia. Exact original-field coordinates pass through
the existing canonical scalar encoder into one complete matrix-indexed
`spec@v3`: 63 positive N entries, all 1,431 F coordinates including units,
242 distinct supplied coefficients and no R. The complete source coordinate
domain is checked before verification.

At frozen `c0a1bab6`, the existing public closed-presentation verifier reports
**N/F PROVED**, including all 46,494 pentagon predicates, 594 associator
invertibility blocks and rigidity. Its internal progress accounts for 5,369
strict-unit identities within that complete denominator. Wrong nonunit F is
DISPROVED; a missing allowed coordinate is INPUT_INCOMPLETE. The ordinary
committed writer retains the positive proof, and reopening succeeds with
process creation disabled.

Canonical preparation takes 3.923 seconds, complete positive verification
46.331 seconds (pentagon stage 23.954 seconds), and the two adverse calls
22.107 and 21.943 seconds. Complete qualification/persistence/reopening takes
94.346 seconds internally /94.71 seconds process time, reported peak RSS
1,792,393,216 bytes and zero swaps. This is one qualification, not a timing
comparison or extrapolation to the degree-48 center.

`WORK/theory-haagerup-ambient.yVFyXV3n` retains the two original source files,
bounded decoder/driver, stage log, summary and `proved-ambient/` proof; no
new trusted implementation or package is installed. Retained evidence is
about 1.0 MiB. The completed worker/observer and 15-MiB temporary prototype
subtree are retired; source recovery uses Git. The supplied N/F control
is complete; **its identity with a named reference, unitarity and the original
rank-12 center's tensor functor/F/R are not established**. The remaining
mathematical question is the complete original-gauge binary maps and their
field binding. Do not repeat this parent proof or build a general ambient
certificate solely on the successful ring-level map.

### Candidate algebra: complete equations before solving

The necessary branching's unit column suggests the object
`A = 1 + object 2 + 2*object 3` in the original center CSV labels. It is only
an object proposal, not a supplied algebra or tensor functor. The mathematical
motivation is the right-adjoint/connected-etale-algebra correspondence in
[DMNO, Sections 3.2 and 4](https://arxiv.org/html/1009.2117). Its center
reconstruction theorem assumes an actual nondegenerate braided fusion category
and a connected etale algebra. Neither assumption may be inferred from this
partial intake or used circularly to validate the original center.

The complete multiplication domain has 63 coefficients over the original
degree-48 field. All 11 unit equations and 63 braided-commutativity equations,
using the already checked R packing, have rank 30 and leave 33 affine
parameters. The exact origin and every nullspace vector replay all original
equations. Wrong unit, wrong braiding and contradictory-unit controls fail.
This takes 0.34 s process time, peak RSS 78,282,752 bytes; it is not a solution
of associativity or separability.

Only 61 complete F blocks are needed to formulate this object's associativity:
3,213 original coordinates /3,043,204 source bytes, including zero/unit
coordinates. Four were already present, so 57 new blocks were downloaded;
the retained center intake now has 64 blocks overall, not the full F tree.
Using `alpha*left_i = sum_j right_j*F[i,j]`, the equations compare
`m*(m tensor id)` with `m*(id tensor m)*alpha` in every full source basis.
Intermediate channels are **not** restricted to summands of A. This gives
1,431 scalar equations, of which 1,246 are nonzero quadratics in the 33
parameters, using 380 monomials. Of those nonzero equations, 729 have a left
intermediate outside A; omitting them would change the scientific problem.

Three exact specializations independently replay every generated equation
through the original F contractions. The square-zero multiplication on the
nonunit summands satisfies all equations but has a singular multiplication-
to-unit pairing; it is not the desired separable algebra. A unital,
braided-commutative candidate with nonsingular pairing still fails 146
associativity equations, including 81 outside-A channels. The third candidate
fails 1,242 equations. These controls distinguish unit/commutativity,
associativity and the necessary pairing condition; no one substitutes for
the others. Full formation and replay initially take 2.33 s process time, peak
RSS 153,337,856 bytes. The final compressed-output rerun passes in 2.65 s /
137,297,920 bytes, zero swaps; it also reruns the selected F/R convention controls.

Exact field row operations further reduce the polynomial equation space to
223 independent rows, with no nonzero linear polynomial in their field-linear
row space; nonlinear elimination has not been attempted.
Every original equation reduces to zero against that basis; the inconsistent
constant does not. Since each basis row is constructed from the originals by
invertible field row operations, the polynomial ideals and solution sets
agree. This is a checked linear dependency removal, **not** a Groebner basis
or a solved nondegenerate algebra. The reduction and complete reverse replay
take 1.83 s process time /151,896,064 bytes peak RSS in the final rerun.
A 120-second diagnostic cap was
not reached and has no mathematical nonexistence meaning.

The existing `WORK/theory-haagerup-intake.2hGrqhmC` retains `algebra_linear.py`,
the bounded fetcher, `algebra_associativity.py`, `algebra_rowspace.py`, original
source blocks, compressed derived equations and readable logs/summaries.
The compressed intake is about 7 MiB; no package, checkout, full category DB,
trusted production owner or new worker/observer is added. Original ambient
and center input data are unchanged. This candidate-local study does not
change the executable-source census or qualify a runtime speedup.

The next useful question is a nondegenerate associative solution with a
checked separability witness, or an explicitly supplied original-gauge
construction. Even such a solution would be an untrusted proposal for the
missing binary maps: complete ambient/field premises, invertibility and every
target F/R binding remain necessary. Do not launch a larger opaque solve,
call the center verified, or turn this optional lead into a new release gate
on the strength of these smaller equation counts.

### Explicit multiplication without a large algebra solve

The separate author archive was inspected completely before attempting to
reconstruct missing data. At database `82dfd401`, a streaming pass reads all
550,213,494 compressed bytes /1,697,164,583 declared uncompressed bytes. Its
19,700 entries are 19,696 F blocks, one directory and three P/R/metadata files:
there are no half-braidings or binary splitting maps. The transfer takes
12.25 s /59,146,240 bytes peak RSS, retaining only a compressed inventory and
the small non-F files, not another full archive or extracted DB. The canonical
repository owner is now `TensorCategories`; an initial old media URL returned
404 and is not evidence that the source is absent.

Strict numeric parsing, without executing downloaded Julia, establishes that
the archive's defining polynomial and all 1,401 raw R coordinates equal the
CSV values. The F tables were not compared. In particular, equal field/R
coordinates do not settle the constructor embedding hint or full category
identity. This narrows the missing-material question; another full transfer
or blind package reconstruction is not the next step.

The complete 223-row equation system has 441 distinct coefficients. Exact
power-span arithmetic finds a degree-12 subfield of the original degree-48
field containing all of them. The defining polynomial is irreducible; its
generator image and every coefficient are checked back in the original field.
Wrong field-relation input fails. This does not establish that the new power
basis minimizes coefficient height, or promise a fourfold speedup. The complete
field conversion takes 1.32 s /94,912,512 bytes peak RSS. An initial 1.21-second
driver failure used a nonexistent optional irreducibility convenience method;
the final driver instead checks the actual factorization. It is an operational
failure, not a mathematical result.

A positive-witness ansatz fixes the four unit-pairing parameters to the scalar
1 and the two-copy identity matrix. It makes no exhaustive gauge claim over
the original field. Linear elimination initially leaves 15 variables. Exact
polynomial consequences reduce that further without invoking a Groebner engine:
for a row `f=z^2+c`, multiply an existing row `g` by z and reduce z-squared terms
by f, retaining a linear result h only with the checked identity
`h + q*f - z*g = 0`. Fifteen such identities, complete field row-space replay
and substitution into **all** original 223 rows leave six variables and ten
quadratics. The normalized reduction takes about 0.12 s /42 MB, without dropping
a zero branch or an intermediate channel. Its normalization remains an ansatz;
only the subsequent in-ansatz eliminations preserve that entire solution set.

Those ten equations admit an explicit radical formula. In the retained
parameter labels, let `u=x1`, `v=x7`, `w=x21`, with exact nonzero radicands
`u^2=A`, `v^2=B`, `w^2=C` determined by the equations. A fourth exact constant D
gives `x22=0`, `x23=D/w`, `x24=u*v/(2*w)`. All ten equations vanish identically
in the coefficient algebra
`K[u,v,w]/(u^2-A,v^2-B,w^2-C)`, where K is the original degree-48 field.
It has an eight-element basis; no claim of a minimal field or a selected
numerical root is made. Nonzero radicands make every complex specialization
legitimate. This coefficient algebra's etaleness is **not** a separability
proof for the proposed algebra object.

The formula lifts to all 63 original multiplication coefficients. A separate
direct contraction with the original source F/R, not only the reduced
polynomials, passes all **11 unit, 63 braided-commutativity and 1,431
associativity equations**. The unit-pairing coefficient blocks are 1 and I2.
A changed nonunit coefficient fails original associativity at `(2,2,2)->3`;
a missing coefficient fails domain checking before replay. A changed reduced
radical point also fails. The final complete witness/replay/adverse process
takes **1.84 s /93,208,576 bytes**, zero swaps, and retains a 2.4-KiB compressed
multiplication formula. No source category assertion was trusted by this check.

The existing intake retains the field map, exact polynomial identities,
formula, scripts and complete/failure logs in about 8 MiB overall. The archive
worker ended and its sole observer was closed; no runtime package, production
framework or new category DB was added. The source census is unchanged.

This resolves the search for a nonsingular-pairing multiplication satisfying
the supplied identities, **not** separability of that multiplication,
the module category, original-gauge splitting maps or complete center
coherence. Next check an explicit bimodule section and complete remaining
construction premises. A successful formula is useful proposal material;
neither it nor the center-reconstruction theorem may bypass the independent
ambient proof and full target-F/R binding. The case remains optional method
research within the existing finite release scope.

### Complete bimodule section identities

The explicit multiplication now has a complete section witness, beyond its
nonsingular unit-pairing coefficients. Write `s:A -> A tensor A`. The retained
formula first constructs a Frobenius-shaped delta from the multiplication and
original F coordinates. Exact contraction gives `m*delta=beta*id`, with beta
nonzero in the original degree-48 field; scaling by its exact inverse gives
all 63 coordinates of s. Every entry of `m*s=id` passes (six scalar entries).
This proposes a witness; its construction formula is not trusted as a proof.

The complete direct checks are
`s*m=(id tensor m)*alpha*(s tensor id)` and
`s*m=(m tensor id)*alpha^-1*(id tensor s)`. They compare every entry of
End(A tensor A), not only outputs that are summands of A. Each side has
**1,431 scalar identities, including 729 outside-A outputs**, and all pass
over the same eight-basis-element radical coefficient algebra. No radical
sign or complex specialization is omitted. The input consists of 241 complete
original F blocks /14,097 coordinates. Both products of each full F matrix
with its computed inverse are checked exactly; no orthogonal/unitary gauge
or transpose-as-inverse assumption is made.

The adverse unit-only section `eta tensor id` passes all six retraction entries
and the complete right-module identity, but fails **156** left-module entries.
Thus neither a right inverse to multiplication nor one module identity can
replace the complete requirement. A changed inverse fails its exact product,
a missing section coordinate is refused before replay, and the zero section
fails retraction. The same process also replays all original multiplication
identities and their earlier changed/missing-coordinate controls.

The complete measured process takes **10.40 s /128,827,392 bytes peak RSS**,
zero swaps. It reports inverse-block counts and complete per-output left/right
counts; no opaque CAS call or runtime framework is added. This is one complete
measurement, not a before/after performance claim. The existing intake now
retains 244 original F blocks, the compressed 63-coordinate section, scripts
and logs in about 20 MiB. It retains no full center archive or checkout. The
compute process ended and its sole passive observer was closed.

This qualifies **all separability tensor identities for the supplied data**.
It does not establish that those supplied F/R form a coherent braided category,
so it is not yet an unconditional connected-etale-algebra-in-a-category claim.
The original center still lacks complete proof, module construction and the
original-gauge binary maps. A next route must construct untrusted maps, qualify
the resulting ambient category independently and check every required target
F/R binding; invoking a center theorem that assumes the unproved center would
be circular. The already proved supplied ambient N/F is reusable evidence,
not proof that a newly constructed module category equals it.

At this whole-unit boundary, the bounded scientific question advanced without
changing production acceptance or adding a release gate. The production source
census remains 455 /213,928; no P1-R contraction is claimed. Continue mandatory
whole-responsibility replacements alongside the highest-priority science,
instead of letting this optional case indefinitely expand release acceptance.

### Finite module-endomorphism algebra and faithful original action

The next bounded construction uses the original objects 3 and 4 and the checked
formula for `A = 1 + object 2 + 2*object 3`. For each X,Y in {3,4}, use all
coordinates of `Hom(X,Y tensor A)`; the four dimensions are 7,3,3,5. Compose
`f:X -> Y tensor A` and `g:Y -> Z tensor A` by
`(id_Z tensor m) * alpha * (g tensor id_A) * f`. This defines a proposed
18-dimensional algebra directly from the original F and m, without assuming
source-category coherence or using a module-category theorem as acceptance.

All 792 composable output slots and the zero noncomposable products are
constructed from 34 complete F blocks /3,455 coordinates. Both unit identities
on all 18 basis elements and all **5,832 vector /104,976 scalar associativity
predicates** pass in the same eight-basis radical coefficient algebra over K.
The regular trace form `Tr(L_(b_i b_j))` has rank 18; the complete commutator
system has a six-dimensional center. Row reduction uses only checked units
of that coefficient algebra, not arbitrary nonzero elements. Every returned
central basis element is also checked against all 18 algebra basis elements.

After every complex specialization the algebra is semisimple: an element of
its Jacobson radical times any element is still radical, so its regular
operator is nilpotent and has trace zero; the nondegenerate trace form forces
that radical to vanish. Its six simple matrix blocks have total dimension 18.
Finite integer enumeration gives the unique unordered block sizes
**[1,1,2,2,2,2]**. This is not a computed set of primitive idempotents, splitting
over K, or a proof that those blocks are simple objects of a fusion category.
A changed multiplication entry fails 40 associativity triples. The square-zero
multiplication control still passes associativity but has trace rank 2,
discriminating this additional condition. The complete process takes 1.29 s,
peak RSS 39,190,528 bytes, zero swaps.

The second step constructs every original-coordinate action on
`M=(object 3 + object 4) tensor A` by the same extension formula. Its twelve
simple-label component dimensions are `[2,8,10,8,8,8,6,6,6,6,6,6]`. All
**10,368 action-matrix coordinates**, every unit matrix and all 324 basis
products in every component are checked: **186,624 scalar product equations**,
including the zero coordinates. Restriction along `id_X tensor eta` recovers
each of the 18 original basis maps, proving that the action is faithful.
A changed action matrix fails its required product identity. This uses 145
complete original F blocks /15,206 coordinates, with all intermediate channels
present, and takes 3.87 s /53,477,376 bytes peak RSS, zero swaps, including the
finite-algebra checks and adverse controls.

The first action attempt stopped at an incorrect preflight block-count
assertion, before product qualification: its 188-block plan included blocks
outside this action's source/target support. Matching the plan to the actual
complete support fixes the accounting, not a failed mathematical equality.
No matrix equation or intermediate channel is omitted. The initial fetch and
failed log remain explicit. Read-only reconstruction then reproduces every
retained algebra, center and action value in 3.47 s /75,972,608 bytes; both
compressed outputs remain byte-identical. This is same-method persistence
replay, not independent qualification of the whole center.

`WORK/theory-haagerup-intake.2hGrqhmC` retains `module_endomorphisms.py`,
`module_actions.py`, their bounded plans, full compressed values and successful/
failed logs. The two outputs occupy 49,149 and 302,199 bytes. The total intake
is about 29 MiB with 337 original F blocks, including earlier checks and the
conservative fetch; there is no full external archive, checkout or category DB.
The compute and sole observer have ended. No production code, source-census
reduction, downstream acceptance or release gate is claimed.

The exact finite algebra and its faithful original action are now available
for constructive splitting. The remaining question is explicit primitive
projectors/matrix units, complete module and tensor data, independent ambient
qualification and every original target F/R binding. A faithful finite-algebra
representation alone proves none of these category-level assertions. Reuse
this closed finite calculation; decide the next constructive route and full
cost before any large solve or new production certificate. Whole P1-A/P1-R,
the 31 retained obligations and the unchanged contraction ceilings remain open.

### Central projectors and the necessary cubic extension

The six-dimensional center now has a normalized basis with all structure
constants in the original degree-48 field K. Dividing its six earlier basis
elements by radical monomials with masks `[1,0,1,1,4,7]` gives this descent;
every product is checked by reconstruction in the full 18-dimensional algebra.
The six generators have exact minimal-polynomial degrees `[2,1,3,3,4,4]`.
Complete power-space elimination and all original algebra coordinates check
each relation. The normalization and first four-dimensional central ideal take
1.28 s /37,814,272 bytes peak RSS, including the earlier finite-algebra controls.

Native Nemo/Hecke factorization proposes roots for generators 2 and 4. The
first cubic splits into three linear factors over K; the second quartic is
`t * q(t)`, with q an irreducible cubic over K. Factor reconstruction and
root substitution pass. The native process takes 5.72 s /764,952,576 bytes
peak RSS, zero swaps, with factoring/norm/gcd progress. This is one small
selected native kernel, not a new backend or a generic center solver.

The cubic obstruction also has an independent finite-field certificate:
at the prime **157**, the original field generator has residue **3** and
the defining polynomial's derivative has residue **63**. All relevant
rational denominators are invertible there. The monic cubic reduces to
`t^3 + 132*t + 58`, and exhaustive evaluation at all 157 residues finds no
root. The simple field root gives a degree-one local embedding; a root of
the monic cubic over K would be integral there and reduce to a forbidden
residue root. Thus q is irreducible over K independently of the native
factorizer. Each field component of the current multiquadratic coefficient
algebra has power-of-two degree over K, so it cannot contain a cubic root.
An additional degree-three subextension is necessary for full splitting;
the complete splitting field has not yet been constructed.

Exact spectral formulas give **four orthogonal central projectors summing
to the unit**, with ideal dimensions **[1,1,4,12]** and center dimensions
**[1,1,1,3]**. All products, centrality against every algebra basis element
and complete ranks pass. The cubic controls the remaining 12-dimensional
summand; it is not a failed category equation. Altering a projector fails
idempotency, and altering the annihilating polynomial produces a nonzero
unit residual. The Python qualification takes 1.44 s /78,544,896 bytes,
zero swaps, including the base algebra checks. Read-only value replay also
passes, preserving the compressed projector output.

The same small intake retains `module_center.py`, the selected native factor
driver, `module_center_projectors.py`, exact roots/projectors, the modular
certificate and logs. No new F blocks, checkout or category DB are needed;
the worker and sole observer have ended. These are constructive finite-algebra
results, not simple fusion objects, matrix units, a module category or proof
of the supplied center. Next construct the necessary splitting field and
matrix units, then qualify the complete module/tensor/original-F/R chain. Do not
repeat factorization over an insufficient field, launch generic pentagons,
or add this optional case to the mandatory release conditions.

### Explicit cubic splitting and original-coordinate summands

The necessary cubic is now split explicitly. Write it as
`g(t)=t^3+A*t+B` over K, with discriminant `Delta=-4*A^3-27*B^2`.
The selected native factor driver tests eight quadratic inputs corresponding
to the existing radical monomials. A square root d of Delta already lies in
K; Python checks `d^2=Delta` exactly, so no additional quadratic extension is
needed. Only this positive witness is used in the construction. The native
process takes 4.47 s /849,461,248 bytes peak RSS, zero swaps. Factoring over a
degree-144 field is not run as a comparison or required by this route.

Adjoin r with `g(r)=0`. With `h=d/g'(r)`, the three roots are
`r, (-r+h)/2, (-r-h)/2`. Their product reconstructs every coefficient of g,
and each pairwise difference has a checked inverse. The original coefficient
algebra extended by r has **24 formal basis elements** over K; this is not a
claim of a minimal number field or a selected numerical embedding. Exact
quotient arithmetic checks all **13,824 coefficient-basis associativity
triples**. Inverses are solved using three-by-three systems over the existing
radical algebra, using only verified unit pivots and checking the full inverse
product. The earlier cubic irreducibility certificate remains the premise
that this degree-three extension is necessary.

Spectral formulas split the last central ideal. The six complete central
projectors now have ideal dimensions **[1,1,4,4,4,4]**. Original-coordinate
action on label 1 supplies the two-by-two block for the unit candidate; the
other two-by-two blocks use the original free-object corners and normalized
off-diagonal morphisms. No scalar-as-matrix, orthogonal-gauge or arbitrary
nonzero-as-unit assumption is made. All **18 matrix units** form a full basis
and obey all **324 vector /5,832 scalar matrix-unit product identities**,
including cross-block zeros; their diagonal sum is the algebra unit. A changed
diagonal unit fails idempotency. The complete process, including the base
finite-algebra controls, takes **3.81 s /49,348,608 bytes**, zero swaps.
Thus the finite algebra is explicitly split over these coefficients, not only
classified after complex specialization.

One primitive representative per block is then mapped through the previously
qualified faithful original action. For each of the twelve original simple
labels, full column reduction constructs an inclusion i and retraction p
with `i*p` equal to the original projector and `p*i=id`. All **72 components /
3,501 scalar equations** pass, including zero components. Their dimensions
agree with the earlier necessary branching matrix, after ordering the unit
candidate third, and multiplicities `[1,1,2,2,2,2]` reconstruct every component
of `(object 3 + object 4) tensor A`. The equality of these dimensions does not
establish a tensor functor or identify an ambient fusion category. A changed
inclusion fails retraction. The complete summand process, including finite
splitting, takes **4.45 s /52,264,960 bytes**, zero swaps.

Read-only reconstruction compares every retained splitting and summand value
and preserves original bytes: 3.88 s /51,167,232 bytes and 4.51 s /
57,917,440 bytes respectively. These are persistence checks, not independent
category qualification or a complete-path category speedup. The two compressed
outputs are 38,648 and 143,012 bytes. The same approximately 29-MiB intake
retains the formulas, `module_discriminant.py`, `module_split.py`,
`module_summands.py` and native factor inputs/results. No new F blocks,
checkout, production owner or category DB is added; owned workers/observers
have ended. The source census remains 455 /213,860.

This closes the finite splitting and original-coordinate retraction question.
The missing work is complete module actions and their laws, tensor products
and associators, independent ambient qualification and all original target
F/R binding. These finite algebra summands are not yet verified simple fusion
objects. A center reconstruction theorem may still not assume the source
coherence that this study is trying to prove. Keep that route explicit before
any larger contraction or new production certificate, while continuing the
separate mandatory P1-R and receiving work.

### Complete right-action identities on the six summands

The next bounded calculation constructs every right-action coordinate on the
six original-coordinate representatives. It uses the existing multiplication
and the supplied F blocks to form the free action on `(object 3 + object 4)
tensor A`, then applies the checked inclusions and retractions. This is an
explicit tensor calculation; it does not assume coherence of the source center
or invoke a module-category reconstruction theorem.

All **1,323 action coordinates**, including zeros and multiplicities, are
retained. The complete checks pass: **45 unit predicates**, **21,996 inclusion/
retraction A-linearity predicates**, and **45,846 associativity predicates**.
The per-representative associativity counts are 1,323, 1,323, 1,431, 13,923,
13,923 and 13,923. They include all **2,052 intermediate channels outside the
respective representative's support**; those terms are not discarded merely
because the left composite vanishes. Changing a nonzero, nonunit action
coordinate in each representative preserves the unit coordinates but fails
associativity. No equation sampling or scalar replacement of multiplicity
spaces is used.

The exact input plan requires 994 full F blocks /68,559 coordinates. It reuses
all available originals and adds only the 700 missing blocks /46,876 coordinates
from the same pinned author revision. Transfer takes 37.31 s, independently
of calculation cost. The complete calculation, including finite splitting and
all adverse controls, takes **43.86 s /108,953,600 bytes peak RSS**, zero swaps.
Read-only full-value reconstruction takes **43.81 s /137,625,600 bytes**, leaves
the original result unchanged, and confirms that exactly the planned 994
blocks were interpreted. This is persistence qualification using the same
implementation, not an independent category verifier or a full-category
speedup. The compressed action output is 906,724 bytes.

The existing intake now retains 1,037 original F files and approximately
78 MiB, including `module_laws.py`, its exact plan, full result and logs; no
full archive, category DB or new checkout is added. These six actions satisfy
the full stated tensor identities. Balanced tensor products, their induced
associators, independent ambient qualification and complete original target
F/R binding remain open. In particular, matching the rank-six branching
dimensions is not an identification with the separately verified ambient
category. This optional research closes no new release condition and changes
no production acceptance or P1-R census.

### Complete intertwiner spaces of the six supplied actions

Before using the primitive representatives in tensor reconstruction, a direct
linear calculation checks that their supplied actions have no extra or hidden
intertwiners. It uses the retained action matrices, not a theorem identifying
the free-module endomorphism algebra with all module morphisms. For each of
the 36 ordered pairs, every component of
`X r_M = r_N (X tensor id_A)` is included, with all original fusion channels,
unit channels, multiplicity indices and zero coefficients.

There are **171 total component variables /5,967 full equations**. Elimination
finds **165 pivots**, each with an explicitly checked multiplicative inverse
in the existing 24-dimensional coefficient algebra. Nonzero is not assumed
to imply invertible. The complete kernels are the six scalar identity spaces
on the diagonal and zero off the diagonal. Each proposed kernel vector also
passes every original equation: **1,323 direct residual checks**. The 32 pairs
with a nonempty candidate-map domain reject a changed one-coordinate map;
the other four pairs have no component variables, not a fabricated negative
test. Complete pivot coordinates/values and kernels are retained.

This proves the stated finite linear-algebra result over the coefficient
algebra, hence under its complex specializations; it does not prove ambient
semisimplicity, categorical simplicity, fusion rules or source coherence.
In particular, a Schur endomorphism condition alone does not replace the
missing tensor-category construction and independent qualification.

The complete process, including coefficient setup and its finite controls,
takes **4.45 s /73,531,392 bytes peak RSS**, zero swaps. Full-value read-only
reconstruction takes **4.38 s /74,956,800 bytes**, zero swaps, with both the
original actions and the 14,725-byte compressed new result unchanged. This
replay is a persistence check, not independent mathematical qualification.
The existing intake retains `module_intertwiners.py`, the complete output and
logs; no source download, category DB or checkout is added. The owned compute
and passive observer are closed after exit zero. Tensor products, induced
associators, ambient identification and original F/R binding remain open.
This optional scientific unit changes no production acceptance, M3 release
condition or executable P1-R census.

### One complete balanced quotient and its descended right action

The next calculation uses only representative 0 with itself, not all 36
pairs. It proposes the usual separability projector from the retained
section's `e = section(unit)` and `left_action = right_action * braiding`,
with every associator and inverse in the original qualified CSV convention.
The construction is treated as an untrusted formula: direct coordinate
equations, rather than an assumption that the ambient category is already
proved, establish the following finite linear-algebra result.

The raw tensor has component dimensions
`[3,12,15,12,12,12,9,9,9,9,9,9]`. All **1,296** projector entries are retained,
including zero entries. Every idempotency entry and all **45,684** balancing
entries pass. Unit-pivot elimination checks that the projector kills every
balancing relation and that every column of `identity - projector` lies in
their span. Thus the proposed projector's kernel is exactly the complete
relation image; agreement of numerical ranks alone is not used. Both inverse
identities of each full F block used for reassociation pass. On each of the
three nonzero quotient components, doubling the projector breaks idempotency
and the zero projector has the wrong kernel.

The quotient has one copy of each original simple 4, 5 and 6. This alone
cannot distinguish representatives 0 and 1. The subsequent calculation
constructs its inclusion/retraction, rebrackets the original right action,
and checks the entire descent:

| Complete check | Scalar entries |
| --- | ---: |
| Both splitting identities | 1,299 |
| Raw action commutes with the projector | 45,684 |
| Both splitting maps intertwine the actions | 2,538 |
| Descended unit identities | 3 |
| Descended associativity | 1,323, including 648 outside-support intermediate channels |
| Hom systems from the quotient to all six representatives | 468 |

All **45** descended action coordinates are retained. The six Hom dimensions
are `[0,1,0,0,0,0]`; the sole map to representative 1 has an explicitly checked
inverse on every component, and that inverse satisfies every original reverse
intertwiner equation. A changed nonunit action fails; five nonempty map domains
reject a one-coordinate wrong map, while the remaining target has no component
variable. This is an exact isomorphism of the selected balanced-coordinate
right-action tensors, not a fusion rule inferred from matching dimensions.

The projector process takes **6.42 s /86,474,752 bytes peak RSS**; its full-value
read-only replay takes **6.48 s /87,293,952 bytes**. Right-action descent and all
six comparisons take **5.65 s /102,400,000 bytes**; its read-only replay takes
**5.58 s /102,039,552 bytes**. All four processes report zero swaps. Source
intake is separate: the projector uses 327 F blocks /38,628 entries, adding
317 missing files in 17.69 s; descent/laws use 393 blocks /45,144 entries,
adding 318 files in 20.18 s. These timings are complete selected operations,
not a full category proof, asymptotic improvement or a general tensor-cost bound.

The existing action-law and Hom programs now guard their entrypoints so the
new calculation reuses the same equation functions without writing old
results on import. Complete original-value regressions pass after this
control-only refactoring: all six action laws in **40.45 s /138,100,736 bytes**,
and all 36 Hom spaces in **4.12 s /72,957,952 bytes**, with zero swaps. The
original retained values are unchanged; this replay is not an independent
mathematical proof. The two new compressed results occupy **32,484** and
**17,246 bytes**, with exact maps, scripts and logs in the existing intake.
Its 1,672 selected original F files now bring the whole study to about
150 MiB; no full archive, DB copy or source checkout is created. Both owned
compute/observer sessions are closed after successful completion.

The remaining tensor pairs, induced associators, independent ambient
qualification and complete original target F/R binding are still open.
The source center is not yet verified, and no new category or complete module
category is claimed. Review the larger noninvertible-pair workload and its
mathematical reductions before expansion. No production source, public
contract, receiving state, M3 gate or executable P1-R count changes here.

### Noninvertible balanced pair and complete kernel generators

After the bounded theory audit, the next named question is representative
pair `(3,3)`, not a generic source-center pentagon run or all remaining pairs.
Its raw component dimensions are
`[11,119,130,130,130,130,108,108,108,108,108,108]`, with **151,866** projector
positions and **5,425,407** balancing positions. Original F coordinates and
the previously checked action tensors remain the inputs. The actual ambient
coherence and induced associators are not assumed.

The same isolated Python/python-flint research programs now handle a selected
pair and quotient components of arbitrary finite dimension. This does not
replace the production native verifier or introduce a second production kernel.
The mathematical simplification
retains complete conditions, rather than sampling their coordinates:

- Construct every projector column. Find exact inclusion/retraction matrices
  `J,Q`, and check **every** entry of `P = JQ` and `QJ = I`. These identities
  imply `P^2 = P`, without another large raw-space multiplication.
- Generate **every** original relation column `L` and check `QL = 0`.
  Select unit-pivot generators from those actual columns, stopping at the
  proposed kernel dimension; then explicitly check that **every column of
  `I-P`** is in their span. Thus `im(L) = ker(P)`: the stopping rank alone
  proves nothing. No field assumption or nonunit division is introduced.
- For descent, check both complete equations `AJ = Jd` and `QA = dQ`, with
  the appropriate source/target components. Together with `P = JQ`, they
  imply full projector commutation. Complete descended action laws and both
  directions of the final direct-sum isomorphism are still checked.

The old `(0,0)` result passes complete original-value replay after these
changes. Its 4,257 original relation columns require only 1,245 columns to
obtain exactly the same bases; all original balancing conditions remain.
Removing one necessary generator fails full kernel coverage in all twelve
components. Independent finite controls compare the factorization criterion
with direct idempotency on all 81 two-by-two integer matrices with entries
in `{-1,0,1}`, and include a rank-two oblique projector. Nontrivial two- and
three-dimensional inverse controls, singular/wrong maps and changed action
controls pass. The original action values and bytes remain unchanged. This
does not establish a small-case wall-time speedup.

The first larger-pair run exposed repeated elimination as the main measured
cost, not memory pressure. It was stopped after **456.28 seconds** with no
complete output; its exact small source set and diagnostic log are retained.
It is not a completed baseline for an end-to-end speedup claim. The replacement
run consumes unchanged source and original input files, with fresh output and
component/inner-stage progress. The input fetcher also now reports failed
blocks while draining its finite queue, rather than falling silent after the
first failed future; a mixed success/failure control preserves completed
inputs, removes its partial download and returns an explicit nonresult.

The complete quotient process succeeds in **733.05 s /1,157,283,840 bytes
peak RSS**, zero swaps, including output serialization. All twelve quotient
dimensions are `[1,4,5,3,3,3,3,3,3,3,3,3]`. All **46,371** original relation
columns pass the **151,866** quotient-coordinate equations; together with the
complete splitting and kernel-span checks, these cover all **5,425,407** raw
balancing positions. Only **1,533** relation columns need elimination to find
the complete generators. In the same second component, old/new full checks
cost about **229.6 /66.5 seconds**; this component-level comparison is not a
completed old/new whole-pipeline benchmark.

After the shared elimination change, all six original action tensors and all
36 original Hom spaces replay unchanged in **43.74 s /138,592,256 bytes** and
**4.37 s /75,808,768 bytes**, respectively, with zero swaps. The final small-pair
descent, exact decomposition and inverse controls also pass. The source-intake
failure control includes both a failed subprocess and invalid UTF-8, without
turning either into a mathematical rejection.

The complete descended action has **4,275** retained coordinates and passes:

| Complete check | Scalar positions |
| --- | ---: |
| Both splitting identities | 151,989 |
| Both maps intertwine the raw/descended actions | 303,732 |
| Descended unit identities | 123 |
| Descended associativity | 152,010 |
| Hom systems from all six representatives | 5,031 |
| Both direct-sum intertwiner directions | 8,550 |

The two map equations and `P = JQ` cover all **5,425,407** raw commutation
positions. An independently counted associativity denominator agrees with
152,010; here every intermediate simple has nonzero quotient multiplicity.
The six complete Hom dimensions are `[0,0,1,1,1,1]`. Concatenating their four
basis embeddings gives a full isomorphism to representatives **2, 3, 4 and 5,
one copy each**, with explicit inverse matrices checked in both directions on
every component. This is an isomorphism of the supplied right-action tensors,
not a categorical fusion rule deduced from dimensions or assumed semisimplicity.
All six wrong-map controls and the changed nonunit-action control fail as
required. The whole descent/comparison process, including serialization, takes
**750.77 s /1,915,256,832 bytes peak RSS**, zero swaps.

A separate read-only consumer decodes the saved action and full forward/inverse
maps, reconstructs the direct sum from the original six actions, and checks all
8,550 Hom equations in both directions. Both inverse identities pass; changed
action and inverse controls fail. It takes **8.45 s /248,856,576 bytes**, zero
swaps, with original bytes unchanged. This uses the existing Hom-equation
consumer instead of repeating raw projection/descent, but is not an independent
proof of the source category. No second full large-pair construction is claimed.

The quotient and action results occupy **78,907,828 /8,114,025 bytes** under
`WORK/theory-balanced-pair.FpOFgOX3/pair33-reduced`. This work root retains the
controls, logs and the actual seven-file source bundle (18,446 bytes), not a
repository checkout. Original data remain in the existing intake: **7,848**
selected F files /644,096,364 bytes. The action intake adds 3,072 missing files
in 182.62 s and overlaps quotient computation; its final exact 4,456-block plan
has no missing input. Quotient intake had a transient failure/retry and is not
included in a claimed clean whole-pipeline timing. The five disposable small-pair
calibration outputs were removed after qualification; their original scientific
inputs/results, controls and logs remain, and the calibration is regenerable.
No old category DB or proof is rewritten. Both owned compute/observer sessions
are closed after successful completion; no partial downloads remain.

This closes the selected finite pair question, not the entire nonintegral
study. Remaining tensor products, induced associators, independently qualified
ambient identification and original target F/R binding remain open. Review
tensor-generation/recoupling reductions before expanding to every pair. The
case does not become a new mandatory M3 target, a novel category, a production
certificate framework or an executable P1-R saving. The physical repository
census and still-missing whole-gap replacement plan are unchanged; maintain
that supporting contraction responsibility alongside the scientific question.

### Selected induced associator through complete quotient descent

The next finite question is the associator on `(0,0,3)`, using the original
rank-12/multiplicity-two coordinates and the six checked action tensors. It
includes the noninvertible representative 3. Only the three missing pair
dependencies are constructed; the original `(0,0) -> 1` result is reused.

| Pair | Exact action isomorphism | Complete quotient process | Complete action/comparison process |
| --- | --- | ---: | ---: |
| `(0,3)` | representative 5 | 162.12 s /324 MB peak RSS | 159.36 s /491 MB |
| `(1,3)` | representative 4 | 159.51 s /322 MB | 160.67 s /494 MB |
| `(0,5)` | representative 4 | 158.87 s /323 MB | 161.64 s /495 MB |

Each quotient covers all **13,923** projector positions and **497,367**
balancing positions, with complete splitting and relation-kernel equality.
Each descended action has **390** coordinates, passes all **13,923** action
associativity equations and **1,521** Hom equations against the six original
representatives, and has explicit inverse maps. Changed actions and all six
wrong-map controls are rejected. Both bracketings therefore have completely
checked linear identifications with representative 4, not just equal ranks.
All processes report zero swaps; these costs exclude input fetching.

The recoupling calculation forms the nested inclusions/retractions
`J_L,Q_L,J_R,Q_R` from those actual product maps, checks both `QJ = I`, and
contracts `C = Q_R alpha_raw` before assembling the large raw associator.
It sets `a = C J_L` and checks **every coordinate of `C = a Q_L`**. This is
the quotient-descent condition; it does not assume the stronger and generally
unnecessary equality `alpha_raw J_L = J_R a`. Every original fusion
multiplicity index and zero target component remains in scope.

The selected original input contains **1,188 F blocks /180,960 F entries**.
Its full raw matrices would contain **17,768,322** positions; complete
contraction/descent instead checks **13,923** quotient-coordinate equations.
All pass, as do **390** action-intertwining equations and exact inverses.
The eleven nonzero component maps have the same exact scalar in the original
coefficient field; all eleven one-coordinate changes are rejected. A full
sparse raw matrix on original component 2 independently checks the contraction
order. Separate plain-integer controls check both eight-coordinate nested
splittings, a wrong splitting, and all 81 two-by-two matrices with entries
in `{-1,0,1}`: the descent criterion agrees with direct kernel annihilation
in every case (13 descending and 68 non-descending). These controls do not
independently prove the source category or the coefficient implementation.

The complete recoupling process takes **49.06 s /477,282,304 bytes peak RSS**,
zero swaps, including setup and serialization. This is not an old/new
end-to-end speedup measurement. Original pair/action result bytes are unchanged.
The exact induced map, three new pair results, actual experimental source and
controls/logs remain in `WORK/theory-induced-associator.vgdlKxVX`; the reused
source and original inputs remain in the existing intake. Fetching the 972
missing F blocks takes 55.68 s with no failure, bringing the single intake to
8,820 original F files /784,011,214 bytes. No full archive, category DB or
checkout is copied; no partial downloads or owned compute/watchers remain.

This closes **one complete induced associator**, not the full induced F table,
source-center coherence, ambient identification, original target F/R binding
or novelty. The use of checked intertwiner bases for recoupling is motivated
by [Barter, Bridgeman and Wolf, Section IV](https://arxiv.org/pdf/2110.03644);
their categorical premises are not asserted for this unproved source. The
next useful question is whether explicit tensor-generation/recoupling maps
can transport the already expensive noninvertible quotient without repeating
its large projector calculation, while retaining full relation-kernel and
action checks. No all-pair expansion, new mandatory release case, production
acceptance change or executable P1-R contraction is claimed by this unit.

### Exact cubic-root transport of a noninvertible quotient

Inspection of the actual splitting gives a simpler reuse opportunity before
constructing more large projectors. The three noninvertible representatives
come from the three roots of the same cubic. Substitution of the second root
for the first defines a proposed linear map on the existing 24-dimensional
coefficient algebra, fixing its eight-dimensional base algebra. The program
checks all **576** basis products, all **24** order-three identities, the unit,
and the nontrivial root cycle. It fixes every one of the **63** algebra and
**63** section coordinates. All **1,323** action coordinates agree exactly
with representative permutation `[0,1,2,4,5,3]`; no gauge fit or dimension-only
match is needed. Wrong-root and changed-action controls fail. The complete
qualification process takes **4.16 s /74,825,728 bytes peak RSS**.

This is a coefficient-algebra automorphism, not a categorical autoequivalence
or a proof that the source is coherent. Its finite consequence is sufficient:
apply the invertible map to a checked polynomial/matrix identity to obtain the
corresponding identity on the transformed tensors. Original F/R coefficients
are in the fixed base field; the multiplication and section are explicitly
fixed as well. Thus every balancing relation transforms to the correct new
relation. Both inclusions in the proved relation-image/kernel equality, all
action equations and inverse identities transfer, not merely their ranks.
There is no assumed field property for the larger coefficient algebra and
no omitted coordinate chosen by a numerical heuristic.

For calibration, two substitutions on the complete `(0,3)` quotient/action
agree with the separately and directly computed `(0,5)` result: **17,637**
coefficient positions, every projector, inclusion/retraction, image/kernel
basis, action, Hom solution and direct-sum map. This full-value comparison
takes **14.44 s /767,393,792 bytes**, without writing another result copy.
Complete splitting and both map directions also pass, with wrong-map controls.

The actual noninvertible consumer then transforms the original `(3,3)` result
to `(4,4)`, retaining all **190,408** coefficient positions and **4,275** action
coordinates. Fresh map checks cover **151,989** splitting positions and
**8,550** intertwiner equations, including both exact inverses and both wrong
maps. Reading the source, generating and checking the complete result, and
serializing it takes **56.99 s /2,740,322,304 bytes**, zero swaps. The target
has an explicit isomorphism to representatives 2, 3, 4 and 5, once each; its
stored direct-sum basis keeps the transported order `[2,4,5,3]` rather than
silently relabelling matrix columns.

A fresh process reopens that saved result, applies the inverse substitution,
and compares **every scientific value** with the original `(3,3)` output.
It passes in **47.57 s /3,731,472,384 bytes**, zero swaps; all source/result
bytes remain unchanged. This is persistence/transport qualification, not an
independent proof of the original category. All costs assume the already
checked source pair: its original construction is not eliminated, and these
measurements do not establish a from-scratch speedup on an identical input.

Actual source, qualification/control logs and the new complete pair are kept
in `WORK/theory-cubic-transport.fcdvVHkN`; the two compressed outputs occupy
78,906,512 and 8,132,970 bytes. Original inputs, earlier pairs and environments
are reused in place. No source checkout, full archive, DB copy, extra F intake
or new coefficient/verification framework is added. The compute and passive
observer are closed. This adds one usable finite pair and a qualified method
for its root orbit, not a complete induced category, novelty, a new release
gate or executable P1-R contraction. Mixed tensor pairs, complete induced
associators, independent ambient identification and original target F/R binding
remain open; do not expand every orbit without a scientific consumer.

### Mixed noninvertible quotient and action-law transport

The mixed pair `(3,4)` is outside the diagonal orbit of `(3,3)` under the
checked coefficient automorphism. Its complete calculation reuses the
unchanged seven-file source in the balanced-pair archive, the original
coefficient algebra and the existing F intake. No new source F files are needed.
All **151,866** projector positions and **5,425,407** balancing positions are
accounted for, including both directions of the relation-kernel equality.
The quotient dimensions in original simple-label order are
`[0,3,3,4,4,4,3,3,3,3,3,3]`.

The complete descended action has **4,257** coordinates. All **151,902**
associativity entries pass, including **81** with zero intermediate support;
all **120** unit entries and **303,732** splitting-map linearity entries pass.
The six full Hom systems contain **5,031** equations. Explicit forward/inverse
maps identify the action with representatives **0,3,4,5**, once each, rather
than the diagonal pair's **2,3,4,5**. Both direct-sum intertwining directions
cover **8,514** equations; all six wrong-map controls and the changed nonunit
action are rejected. This is finite action-tensor evidence, not a fusion rule
derived from dimensions or assumed source-category coherence.

| Complete process | Wall time | Peak RSS |
| --- | ---: | ---: |
| Mixed quotient, including serialization | 790.94 s | 1,169,522,688 bytes |
| Mixed action, direct laws and decomposition | 819.70 s | 1,945,681,920 bytes |
| Saved-result complete decomposition check | 8.49 s | 247,316,480 bytes |

All report zero swaps. The last process reconstructs the direct sum from the
original six actions, checks every map/inverse and rejects changed action and
inverse controls without modifying the saved bytes. The quotient uses all
4,167 selected F blocks /333,875 entries; the actual action plan uses
4,403 /334,150, with no missing input. Preliminary same-support admission used
the larger 4,456-block bound, not a clipped execution denominator.

**Mathematical reduction.** The already necessary full direct-sum isomorphism
can transport action laws. Write its grade-wise maps as `J,Q`, with both
inverse identities, and the direct-sum action as `D`. Every action channel
checks both intertwiner equations, so the descended action is `d = J D Q`.
In each composable pair, the intermediate `Q J` cancels. Original F and algebra
multiplication coefficients commute with the copy-space maps; hence the full
associativity residual is conjugated in the same way. Mixed-copy and
zero-intermediate entries remain covered. This argument needs actual complete
inverse/intertwiner maps, not Hom dimensions, a singular map or a saved
success token; it does not assume a field for the 24-dimensional coefficient
algebra or a globally coherent source category.

The experimental replacement freshly checks every unit and associativity
entry of each used original summand, once per distinct summand, after the
full decomposition has succeeded. On original `(3,3)`, **43,200** summand
associativity and **39** unit checks cover all **152,010** target associativity
entries. The result explicitly records direct versus transported predicates.
All complete action values, quotient splittings, Hom bases, direct-sum maps,
original denominators and adverse outcomes equal the original direct route;
only elapsed time and the new proof-method accounting differ. No second
action DB is written. This complete read/construct/check/compare process takes
**557.01 s /1,903,919,104 bytes**, versus the recorded direct process's
**750.77 s /1,915,256,832 bytes**. The latter also wrote its result, whereas the
new comparison reads it; these are complete but distinct terminal operations,
not a controlled universal speedup ratio. The new run overlapped the mixed-pair
worker, and its main raw-descent responsibility remains unchanged.

Independent rational Q[C2] controls cover all 81 two-by-two matrices over
`{-1,0,1}` under four invertible rational changes: **56** lawful and **268**
unlawful transported cases. Altered actions/inverses and a singular-intertwiner
counterexample check the required premises. A fresh current-format `(0,0)`
control also compares every original value: direct and transported action
paths take **6.08 /6.12 s**, with no small-case speedup. An initial attempt
using the historical `(0,0)` packaging lacked explicit quotient inclusion
data and was refused; the calibration was regenerated, not handled with a
new legacy reader. These controls do not independently qualify all ambient F
coefficients or establish a complete induced category.

New pair results, actual candidate source, controls and logs remain in
`WORK/theory-mixed-pair.OY9L3Q5y`; its compressed quotient/action occupy
81,925,948 /7,841,093 bytes. Original inputs and earlier complete results are
reused unchanged. Both theory workers and passive observers are closed.
The four regenerated small calibration outputs were removed after complete
comparison and dependency checks; their source, inputs and logs remain, so
they are reproducible. No original science or new mixed-pair output was removed.
The law-transport source is a qualified bounded method experiment, not a new
canonical verifier, parallel production framework or mandatory release gate.
Complete induced F data, independently qualified ambient identification and
original target F/R binding remain open. No novelty, broader model advantage
or executable P1-R reduction is claimed.

## Branched induced associator

The next selected tensor question is `(0,3,3)`, rather than another diagonal
pair benchmark. Its left inner product is `0*3 = 5`; its right inner product
is `3*3 = 2+3+4+5`. Thus the two bracketings need a genuine direct sum of
intermediate channels, not the single-intermediate assembly used for
`(0,0,3)`. This remains finite tensor research over the supplied source data;
no global coherence or reconstruction theorem is assumed.

The bounded program retains both inner and outer multiplicity indices in each
channel. It reconstructs all six Hom spaces for every needed pair, verifies
the full direct-sum inverse and both action-intertwiner maps, and composes the
original quotient inclusions/retractions with those maps. For each ambient
simple it checks the complete descent equation
`Q_R alpha = F_ind Q_L`, with `F_ind = Q_R alpha J_L`, and the exact inverse.
Contracting `Q_R alpha` directly avoids materializing every large raw matrix;
the first nonzero component also compares the full sparse raw-matrix product.
Every original F coordinate and every descent coordinate is accounted for.

Independent rational branching controls cover both bracketings, distinct and
repeated intermediate channels, repeated outer multiplicities and non-diagonal
bases: all **128 forward/inverse coordinates** agree, and each altered inverse
is rejected. Running the generalized program on the complete original
`(0,0,3)` case preserves every output coefficient, path and inverse. It checks
13,923 descent coordinates and **780** action-intertwiner equations (now both
directions), with all 11 nonzero-component corruption controls rejected.
This control takes **69.07 s /483,639,296 peak RSS bytes**, zero swaps; the
additional work is not presented as a speed improvement. Missing pair input
reports the entered closure phase, fails and produces no terminal result.

Only three additional pair dependencies are needed:

| Complete dependency | Full process seconds /peak RSS bytes | Checked result |
| --- | ---: | --- |
| Pair `(0,2)` quotient | 6.90 /92,143,616 | Complete projector, quotient and inverse maps |
| Pair `(0,2)` action | 5.42 /103,399,424 | Representative 0; all 1,323 action-associativity coordinates, including 648 zero-intermediate entries |
| Pair `(5,3)` | 58.28 /2,785,525,760 | Power-two coefficient transport of original mixed `(3,4)` with full maps and action checks |
| Pair `(0,4)` | 16.06 /592,396,288 | Power-one coefficient transport of original `(0,3)` with full maps and action checks |

The calculation reuses original pairs `(0,3)`, `(3,3)` and `(0,5)`. Its exact
input plan is **4,356 F blocks /542,289 entries**, with **193,822,551** full
raw-matrix positions before contraction. Only 1,944 missing original F files
were fetched from the already pinned source, without rewriting existing files.
The single intake now contains **10,764 F files /978,983,774 bytes**; it is not
a second source archive or a new category DB. Source, finite controls, necessary
pair results and component progress are retained in
`WORK/theory-branched-associator.qNOPF5D4`.

The complete `(0,3,3)` run passes **151,866 descent equations**, **8,514
forward/inverse action-intertwiner equations**, all exact inverse identities
and all **11** nonzero-component changed-associator controls. Both bracketings
decompose explicitly as `0+3+4+5`, each summand once. A read-only extraction
checks all **240** induced/inverse matrix positions and verifies that each
simple-channel coefficient is identical across every ambient copy: three
copies for target 0 and eleven each for targets 3, 4 and 5. The four individual
simple-target F blocks in this selected triple are one-dimensional; branching
here is not a claim to have computed a dense higher-dimensional induced F block.

The process takes **1,248.01 s /2,088,878,080 peak RSS bytes**, zero swaps.
After the pair-map phase, nonzero ambient components report completion at
roughly 75--143-second intervals; no hidden complete tensor stage is required
before seeing progress. Recorded module laws and pair quotient/action files
compare byte-equal after the run; original F files are read-only inputs.
The finished worker and its passive observer are closed. The disposable
56,748-byte regenerated `(0,0,3)` output was removed after complete comparison;
the actual original result, source, controls and logs remain recoverable.

This replaces the experiment's single-intermediate-only assembly with a
complete branching implementation and tests it on actual supplied data. It
does not extend trusted acceptance or create a second production constructor.
Other induced F blocks, global coherence, independently qualified ambient
identification and original target F/R binding remain open. No new complete
category, novelty, general asymptotic speedup, executable P1-R contraction or
new mandatory release requirement follows.

## Multichannel associator333 dependencies

The next selected triple `(3,3,3)` tests actual non-diagonal channel mixing,
which the complete but one-dimensional simple-target blocks of `(0,3,3)` do
not cover. Reuse the unchanged qualified branching/contraction program and
original pairs `(3,3)`, `(3,4)` and `(5,3)`. Only the following dependencies
are newly computed in `WORK/theory-matrix-associator.r4KR3TRp`:

| Complete dependency | Process seconds /peak RSS bytes | Finite result |
| --- | ---: | --- |
| `(4,3)` quotient and action | 790.62 /1,167,572,992; 547.59 /1,954,332,672 | `1+3+4+5`; 5,425,407 balancing positions, 151,986 splitting identities and 8,514 decomposition-intertwiner identities |
| `(2,3)` quotient and action | 128.43 /316,358,656; 159.55 /508,755,968 | Representative 3; 13,923 action-associativity coordinates, including nine zero-intermediate cases |
| `(3,2)` quotient and action | 64.98 /299,663,360; 44.18 /513,523,712 | Representative 3 with the full independent quotient/action maps |
| `(3,5)` coefficient transport | 56.75 /2,785,411,072 | Power two from complete `(4,3)`; all 190,438 coefficient positions, 151,986 splitting and 8,514 action-intertwiner identities |

The three direct pairs also pass saved-decomposition reads; changed maps and
actions are rejected. Action-law transfer uses fresh complete summand laws and
the full direct-sum isomorphism, not dimensions alone or an assumed categorical
autoequivalence. Original result bytes remain unchanged.

The subsequent exact input plan covers **15,888 F blocks /1,626,161 entries**.
It would require **2,114,279,739** positions to materialize all full raw matrices;
the qualified contraction instead has **1,656,603** full quotient-descent
coordinates. The planned simple-target block sizes are **1,1,1,4,3,3** and
ambient quotient dimensions are at most 12. These are work denominators, not
computed F values, completion percentages or a category proof. Fetch only
missing original source blocks into the existing single pinned intake.

The declared boundary is complete input/dependencies followed by a resource
and progress review before recoupling. That boundary is now satisfied: adding
7,702 missing F files takes 397.60 s; all 15,888 required blocks are available.
The single pinned intake contains 18,868 F files /1,668,300,227 bytes, with no
original overwritten or second DB. Dependency compute/observer are closed.
The single-threaded recoupling now completes on the unchanged `recouple.py`
from the preceding study against all seven complete pair inputs. It checks
all **1,656,603** quotient-descent coordinates, **92,742** both-direction
action-intertwiner equations and exact inverses; all **12** changed-associator
controls reject. The first nonempty component also agrees with the explicit
raw sparse-matrix reference. All **15,888 /1,626,161** original F blocks/entries
are consumed. Full output is `induced-associator333.json` (3,040,118 bytes),
with progress and cost in `recoupling333.log`: **6,083.28 s /7,420,592,128 peak
RSS bytes**, zero swaps. Each of the twelve ambient components reports its
start and completion; the longest observed interval is about seventeen minutes.
The finished worker and its passive observer are closed.

This optional finite tensor calculation does not prove source coherence,
complete the induced category, identify its ambient source or bind target F/R.
Its induced fusion channels have multiplicity one, despite genuine matrix
mixing and a rank-12/multiplicity-two original source. It introduces no trusted
verifier shortcut, new production owner or compulsory release case.

### Full matrix-channel readout

The old selected `(0,3,3)` reader asserted that every within-channel value
was nonzero. That was valid for its four one-dimensional blocks but is not
an admissible assumption for `(3,3,3)`: an invertible matrix can contain zero
entries. The new isolated `read_channels.py` consumes saved recoupling maps
and the original representative ranks. It checks every induced and inverse
position, including zeros, off-simple/off-copy blocks and the complete
ambient-copy domain. The complete expected channel domain is computed from
the already-qualified pair decomposition multiplicities, not inferred from
the recoupling output. Every simple-channel coefficient must agree across all
ambient copies. It emits the full matrices with their two ordered channel
bases, rather than only dimensions or nonzero-entry counts. It does not rerun
a constructor or infer source coherence, inverse validity or category validity
from this coordinate read; the finite recoupling's inverse/descent checks remain
separate premises.

`check_channels.py` in `WORK/theory-matrix-associator.r4KR3TRp` independently
checks rational 1-by-1 and 3-by-3 inverse pairs with nontrivial channel ordering
and a genuine multiplicity-two intermediate index, 112 full positions and
seven zero simple-channel coordinates. All 146 coordinate/copy/domain
corruptions reject. Reading all 240 original
`(0,3,3)` positions preserves its four complete one-dimensional blocks and
unchanged input bytes. The strengthened bounded control, including all six
original pair inputs, takes 0.24 s /190,906,368 peak RSS bytes;
`channel-domain-controls.log` retains its summary. The recoupling source is
unchanged. These controls qualify the matrix readout, not a new complete
category; the completed recoupling's finite checks are reported separately above.

The first reader's 140 mutations missed a systematic truncation: deleting an
entire target from both matrices and every ambient component left an internally
consistent submatrix, accepted because its channel domain was inferred from
that same output. The exact reproduction retained only target 3 and 90 rather
than 112 positions. Five whole-target/channel deletions, plus a missing pair
dependency, now reject against the external finite pair domain. No hash lock,
version wrapper, native recomputation or compatibility layer is added. This
was an isolated readout defect before the `(3,3,3)` consumer, not evidence of
a production verifier defect or an invalid original category.

Reading the completed `(3,3,3)` result against all seven original pair inputs
now checks **2,596** full ambient matrix positions and emits all **74** simple
induced/inverse coefficients with ordered bases. The six block sizes are
**1,1,1,4,3,3**; their values agree across **3,3,4,11,11,11** ambient copies,
respectively. No simple-channel coefficient happens to vanish in this result;
zeros remain allowed and qualified. `channels333.json` (282,025 bytes) and
`channel333-read.log` retain the complete readout and **0.47 s /196,919,296 peak
RSS bytes** cost. Original data remain unchanged.

### Base-linear contraction qualification

The complete contraction repeatedly multiplied an extension-algebra vector by
an original coefficient in the central base field `K`. Such a product only
needs coordinate-wise multiplication modulo the original `K` polynomial,
not the full 24-dimensional multiplication table. The isolated successor also
indexes nonzero quotient-projection entries by column, avoiding products
already known to have a zero factor. It retains every original F read, full
descent coordinate, raw sparse reference, exact inverse, both-direction action
check and adverse control. This is an exact algebra reduction, not equation
sampling or a field assumption for the full coefficient algebra.

`WORK/theory-recoupling-linear.xuWNrAE9/check_reduction.py` compares the actual
new scalar product with the unchanged full algebra product on all 24-by-48
basis combinations in both orders, zero, reduction-boundary and dense inputs:
**2,356** controls pass in **3.74 s /52,789,248 peak RSS bytes**. The complete
original `(0,3,3)` recoupling then agrees at every component, ordered basis,
coefficient, inverse, proof denominator and adverse outcome. It retains
151,866 descent and 8,514 action-intertwiner checks, while doing **1,651,476**
base-scalar products and avoiding **151,735** known-zero projection products.

The full new process takes **1,148.08 s /2,091,073,536 peak RSS bytes**, zero
swaps, versus the original recorded **1,248.01 s /2,088,878,080 bytes**.
This is about eight percent less recorded elapsed time, not a fresh paired
benchmark or a universal speedup; the new process overlapped the `(3,3,3)`
worker. `qualification.log`, actual source, driver and full-output comparison
remain. The finished worker/observer are closed, and the temporary 221,670-byte
replicate is removed after complete equality and dependency checks. The
original 221,582-byte result is unchanged. This qualifies a bounded successor
for subsequent selected contractions; no canonical verifier or production
framework is replaced, and no executable P1-R reduction is claimed.

### Shared binary gauge for the selected complete blocks

The `(3,3,3)` 4-by-4 block exposes an avoidable coordinate extension. Most
coefficients already lie in `K`; its first-row/first-column off-diagonal
entries use three nonzero extension-basis indices. Rather than treating these
coordinates as an intrinsic field obstruction, the finite study changes
actual binary fusion bases, consistently across the two computed triples.

Saved matrices have right-channel rows and left-channel columns. Let `g` be
the `(3,3,3)` target-3 entry with right intermediate 2 and left intermediate
3, and let `h` be the `(0,3,3)` target-0 scalar. Both have explicitly checked
inverses in the full coefficient algebra. The single assignment is
`u(3,3;2) = g`, `u(5,3;0) = u(3,4;0) = g/h`, with every other binary basis
factor one. All three channels have multiplicity one in the original checked
pair decompositions. Each tree factor is the product of its two binary factors;
the induced matrix transforms as `D_R^-1 F D_L`, with the corresponding inverse
transformation. Nonzero is not assumed to imply invertible in the coefficient
algebra.

`gauge333.py` applies this one assignment to every ambient map of both triples,
checks both inverse products, and uses the qualified complete-domain reader.
All **82** simple induced/inverse coefficients of `(0,3,3)` and `(3,3,3)` then
lie in `K`; unaffected complete channel blocks remain exactly equal. All **23**
changed ambient maps reject. The `(0,0,3)` left/right tree factors are both
one, and a read-only follow-up checks all **11** saved forward coefficients
unchanged. That older artifact records the inverse proof, not an inverse-value
table; no absent table is invented. A zero gauge is rejected. The producer and
follow-up take **5.00 s /219,971,584 bytes** and **4.30 s /283,623,424 bytes**,
respectively. Original inputs and results remain byte-equal.

Current source, `gauge333-qualified.json` (270,113 bytes),
`gauge333-qualified.log` and `gauge333-qualified-followup.log` remain in
`WORK/theory-matrix-associator.r4KR3TRp`. The superseded 542,509-byte exploratory
gauge output was removed after qualification; small exploratory/failure logs
remain. No worker remains active. The result is a compatible base-field gauge
for these selected complete blocks, not a minimum-field theorem, a complete
induced N/F category, a source-coherence proof, an ambient identification or
original target F/R binding. Those missing mathematical dependencies must be
resolved before any such stronger claim or public category delivery.

### Selected ambient comparison and complex root boundary

Before computing more heavy triples, compare the already complete selected
tensors with the separately qualified rank-6 N/F. In the 4-by-4 block,
`F_ij F_00 / (F_i0 F_0j)` removes row/column rescalings. Every pivot is an
explicit unit. A cross ratio generates the reference quartic field; solving
its four-dimensional rational power basis expresses the reference generator
inside `K`. Its original polynomial `x^4-x^3-x^2-x+1` vanishes exactly, and
all sixteen cross ratios match for each of the six candidate assignments of
noninvertible objects. Source `(a,b,c,d,e,f)` entries are compared as maps
with right `f` rows and left `e` columns, consistent with the saved recoupling.

This is strengthened to a shared binary basis change, not independent
per-block rescalings. Each of the six candidate object maps admits explicit
nonzero binary factors satisfying all **42** complete forward coordinates:
37 from `(3,3,3)`, four from `(0,3,3)` and one from `(0,0,3)`.
Unit-pivot integer elimination proposes these factors and replays every
original multiplicative equation. A rational inconsistent control rejects;
a residual square-root problem stays unresolved instead of being accepted.
The six object assignments are candidates at this finite scope, not a
classification or proof of all remaining products.

`compare_ambient333.py` takes **2.85 s /37,519,360 peak RSS bytes**. A separate
direct substitution, without calling that solver, checks all **252** forward
coordinates, **492** inverse-product entries and **96** exact field-basis
products across the six candidates. All six coordinate domains agree with
the complete original reference domains for the selected triples. Twelve
changed-gauge/value controls reject; row/column scaling invariance and zero
normalization-pivot refusal also pass. These are direct controls within the
same exact arithmetic engine, not an independent canonical-verifier qualification.

The complex embedding is decisive. At the previously retained source root
box `(3/4,77/100) + i(3/100,1/20)`, all six generator images are the quartic's
complex roots near **-0.651388 +/- 0.758745 i**, not the independently proved
ambient presentation's real root in `(17/10,18/10)`. At the separately retained
constructor box `(32/25,13/10) + i(6/25,13/50)`, three of the six maps do match
that real root. Certified enclosures separate each declared source box from
the other roots and each selected quartic image from its other roots. No root
or original input is substituted.

Thus the selected tensors have exact abstract-field matches, but this does
**not** identify the current numerical-source embedding with the already
proved complex ambient presentation. It makes the earlier numerical-source/
constructor embedding difference an explicit tensor-binding issue. It is not
an external-error claim, a refutation of the source, a complete induced
category or new-category evidence. Resolve the declared embedding and the
appropriate conjugate reference before using ambient identification as a
premise; all remaining tensor/coherence and original target F/R bindings stay
open. A verified reference category alone still cannot prove those bindings.

`check_ambient_gauge.py` completes the direct and root controls in
**6.11 s /39,223,296 peak RSS bytes**, zero swaps. Actual sources,
`ambient-selected-comparison.json` (438,945 bytes),
`ambient-selected-qualified.json` (5,554 bytes) and their logs remain in
`WORK/theory-matrix-associator.r4KR3TRp`. The superseded 13,397-byte cross-ratio
and 3,793-byte preliminary root summaries were removed after checking that
their scientific contents remain in the qualified successors and no consumer
uses them. Original category/tensor data are unchanged; no worker remains
active and no production implementation or executable census changes.

### Complete non-real algebraic conjugate reference

The selected root mismatch now has a qualified reference, without changing
the original numerical-source embedding. Decode all original rational
coefficient vectors from the supplied `H3-F-original.jl` at source revision
`82dfd4019fdc01ea9ed7235b82b47b6b4b6cb423`. Re-encoding the 242 distinct
quartic values at the earlier real root reproduces every one of its 1,431 F
coordinates exactly. Re-encode those same vectors at the root of
`x^4-x^3-x^2-x+1` in `(-33/50,-13/20) + i(3/4,77/100)`. Its certified
enclosure agrees with the first selected exact field map at the retained
numerical-source root. This is a **non-real algebraic conjugate** of the
reference; it is not ordinary complex conjugation of real coefficients.
All N, unit, dual, coordinate and multiplicity conventions remain unchanged.

Using implementation `883e83d6`, the ordinary public complete-presentation
verifier returns **PROVED** for **63 N /1,431 F /no R**, with no solver or
source-theorem input. It checks all **46,494** pentagon predicates, including
5,369 strict-unit identities, and all **594** invertibility blocks. The positive
call takes **47.70 s**, of which the pentagon phase takes **23.34 s**. Preparation
takes **6.07 s**. Changing the nonunit F coordinate
`2|2|2|1|3|3|1|1|1|1` from one to zero returns **DISPROVED** in **22.48 s**;
removing it returns **INPUT_INCOMPLETE** in **22.38 s**. Reopening both new and
original proofs with subprocess creation forbidden passes, and every retained
original input/proof byte remains unchanged.

The complete process takes **99.15 s /2,188,673,024 peak RSS bytes**, zero
swaps. `WORK/theory-ambient-conjugate.3mJXCODe` retains `qualify.py`, `run.log`,
`qualification.json` and the canonical `proved-ambient/` output. No source
checkout, DB replica, package installation or production implementation was
added. The finite worker has finished; no new watcher is needed. These costs
are qualification measurements, not a paired performance claim or a full gate.

This supplies an independently verified complete reference at the required
embedding. It does **not** establish a full induced category, the remaining
tensor/binary-map identification, original rank-12 F/R binding, unitarity or
novelty. The next question is which complete original-coordinate maps are
actually needed to bind the target to this reference; do not automatically
compute all intermediate triples or introduce a general certificate framework.

### Complete original-object free-action decompositions

The next necessary data are the images of all twelve original objects, not
an indiscriminate enumeration of the induced associators. Using the retained
algebra `A = 1 + object 2 + 2 object 3`, construct every action coordinate on
`X tensor A` directly from the original F and multiplication data. Solve all
six Hom spaces into each free action, then concatenate their complete bases
and check the resulting original-coordinate isomorphisms in both directions.
No source-coherence or module-category reconstruction theorem is assumed.

In representative order `0,1,2,3,4,5`, the verified decompositions are:

| Original object | Multiplicities of the six supplied representatives |
| --- | --- |
| 1 | `(0,0,1,0,0,0)` |
| 2 | `(0,0,1,1,1,1)` |
| 3 | `(0,0,2,1,1,1)` |
| 4--6 | `(1,1,0,1,1,1)` |
| 7--12 | `(0,0,0,1,1,1)` |

These reproduce the earlier necessary ring images, but now have actual maps
and inverses in the original coordinates. Object 3 retains two copies of the
same representative. All **45,846** free-action coordinates, **1,323** unit
equations, **54,873** Hom equations, **45,846** kernel residuals, **2,646**
inverse-product entries and **91,692** both-direction action equations pass.
The largest component matrix has dimension seven. Each object's changed
inclusion and changed nonunit action rejects. Object 1 additionally passes all
1,431 direct associativity predicates and its changed-action control.

Complete laws for the six summand actions are an existing checked premise;
the actual invertible action intertwiners transport those laws to each direct
sum by the previously qualified cancellation argument. This does not newly
check all 1,630,287 free-action associativity entries directly, assume source
coherence, or infer a tensor functor from dimension matching.

The complete construction takes **240.70 s /180,453,376 peak RSS bytes**, zero
swaps. A separate direct matrix substitution of every saved map, without Hom
elimination, rechecks all **91,692** action equations, **2,646** inverse entries,
and twelve changed-map controls in **75.28 s /152,829,952 bytes**. It uses the
same exact coefficient arithmetic, not an independent category verifier.
Original data and the 3,297,952-byte complete compressed result are unchanged.

`WORK/theory-free-module-images.C6JT0YJt` retains `images.py`, `read_images.py`,
`run.sh`, `images.json.gz`, `read-qualified.json` and measured logs. The 4.26 s
unit/adverse pilot qualified the new phase output before the full tmux run.
Its 1,691-byte temporary result was removed after exact comparison with object
1 in the complete result; source and log remain. The compute pane exited zero,
and its passive observer is closed. No F download, checkout copy or production
implementation was added. Binary tensor maps, full target-F/R binding and
complete category identification remain open.

### Paired-dimension obstruction at the recorded embeddings

The non-real reference's complete fusion proof does not establish unitarity.
This can be decided negatively here without solving for a metric. In the
current strict-unit convention, extract the duality bubble
`b_a = F[a,a*,a;a;1,1]`. The intrinsic paired dimension is
`1/(b_a b_a*)`, where `a*` labels the dual object, **not complex conjugation**
of the scalar. This is [Bartlett, Corollary 4.7](https://arxiv.org/pdf/1502.02882).
A unitary fusion category is pseudo-unitary and has paired dimensions equal
to squared FP dimensions; see [EGNO, Sections 9.4--9.5](https://math.mit.edu/~etingof/egnobookfinal.pdf).
Thus a mismatch is an obstruction independent of the supplied metric or
vertex gauge, unlike a failure of one proposed Hermitian form.

For the three noninvertible objects of the proved rank-6 reference, the
non-real embedding gives paired dimension `(11-3 sqrt(13))/2`, whereas the
squared FP dimension is `(11+3 sqrt(13))/2`. Its global dimension is
`(39-9 sqrt(13))/2`, not the FP value `(39+9 sqrt(13))/2`. This **proved fusion
category is not unitarizable**. The original real reference passes the necessary
dimension equality; that alone is not a positive unitary proof.

Independently of ambient identification, read all twelve duality bubbles from
the original rank-12 CSVs. Exact polynomial arithmetic verifies their paired
dimensions and both algebraic dimension characters against all 144 fusion
products. Certified root enclosures distinguish the two retained embeddings:

- At the numerical-source box `(3/4,77/100) + i(3/100,1/20)`, all **eleven
  nonunit objects** disagree with squared FP dimensions. Under the checked
  convention, these supplied coordinates cannot belong to a unitarizable
  fusion category. No complete rank-12 coherence is asserted.
- At the separate constructor box `(32/25,13/10) + i(6/25,13/50)`, all twelve
  paired dimensions agree with squared FP dimensions. Coherence, complete
  F/R binding, a positive metric and braided physical qualification remain
  unproved. No original root or file is changed.

`paired_dimensions.py` takes **0.47 s /103,563,264 bytes**. A separate SymPy
rational-polynomial replay, without the FLINT inverses/remainders, binds all
twelve original bubbles, checks all twelve exact inverse products and 144 FP
identities, and rejects twelve changed paired dimensions in **0.24 s /
73,940,992 bytes**. That replay does not independently recompute complex root
enclosures. Both scripts, exact witnesses and logs remain beside the new
reference proof. An initial decoder probe incorrectly expected dictionary N
instead of the actual row list; it produced no scientific result and was fixed
before the successful runs. Original source and proof bytes remain unchanged.

This is a useful mathematical early obstruction, not an external-error claim
or refutation of the underlying algebraic fusion data. It changes the next
execution decision: do not invest in presenting the numerical-source embedding
as a unitary TQFT. Continue abstract original-gauge map research where useful;
any unitary-target specialization must explicitly use and qualify its declared
embedding. Neither necessary-condition success nor the free-action maps above
replace complete category/physical verification. No production gate, owner,
release requirement or P1-R census changes.

### Complete Hom-space transport and full-path cost

The already qualified order-three coefficient automorphism fixes the complete
free actions and maps representative `3 -> 4 -> 5 -> 3` exactly. Apply it to
the complete Hom equation system and kernel, not merely to its dimension or
selected nonzero entries. The fixed free action, every transported equation
row, the identical variable order and all kernel residuals are checked. Because
the map is an algebra automorphism with an explicit inverse, it transports the
whole kernel and its basis. Unit-pivot elimination is needed for **48** of the
**72** systems; the other **24** are obtained this way. This is not a source
coherence or categorical autoequivalence assumption.

`images_transport.py` reuses the existing `cubic_transport.py` and its full
576-product/order-three/action qualification. Every original action coordinate,
inverse, two-direction intertwiner equation and adverse control remains. The
object-3 pilot, including its repeated summand, takes **18.35 s /103,792,640
bytes** and matches its complete original output. The whole twelve-object run
then takes **158.33 s /188,776,448 peak RSS bytes**, zero swaps, versus the
direct route's **240.70 s /180,453,376 bytes**. Both include construction,
qualification and serialization. This is one complete sequential comparison:
about **34% less elapsed time**, with about 8.3 MB more peak memory, not a
universal or repeated statistical benchmark.

Full output comparison takes **0.10 s /128,958,464 bytes**. Every coefficient,
coordinate, path, inverse, denominator and adverse result agrees; only the two
new method-accounting fields differ. The original complete saved-map replay
therefore still applies to the identical data. No F predicate, zero channel,
unit channel or multiplicity coordinate is removed. This qualifies the
transported program as the selected successor for this finite construction,
not a new canonical verifier or general research-method guarantee.

The actual direct/transport source stays in
`WORK/theory-free-module-images.C6JT0YJt`; the latter is frozen before launch
and adds no duplicate arithmetic owner. `WORK/theory-free-module-transport.QC0bAB5i`
retains the launcher, complete cost log, `compare.py`, `comparison.json` and
comparison log. Its 3,297,991-byte duplicate output and the 247,367-byte pilot
copy were removed after complete equality and dependency checks. The original
3,297,952-byte maps, producer sources and all needed scientific inputs remain.
The compute pane ended with exit zero and its sole passive observer is closed.
No production source, accepted category, executable P1-R count or remote
publication changes in this bounded performance study.

## Cyclic-twisted constructor bases reach research — 2026-09-28

The increment over `f802ef82` fixes a public mathematical-input gap: the
cyclic-inflation S3/A4 families discarded the graded splitting basis already
available in their shared constructor and used by the quotient operation.
`quantum_double(with_splitting_basis=True)` now exposes that existing output;
the public twisted families record `splitting_basis`, never ordinary
`representation_data`. Existing verification, evidence and confined-method
owners consume it; no schema, proof engine or research framework is added.

Both A4 powers preserve every original complete spec byte: rank 14, maximum
multiplicity 2, **497 N /62,317 F /539 R**. Fresh proofs check all 497 binary
channels, 10,100 triple blocks and 2,985,984 scalar tree equalities, with the
actual associator on all 12 group elements. C1, rigidity and both full hexagons
remain. This sufficient proof replaces generic pentagon expansion, not its
mathematical claim. S3 remains scalar; recorded basis data do not select a
matrix proof or certify ordinary group modules, a metric or physical structure.

| Complete selected run | Observed result |
| --- | --- |
| A4 power 1, baseline construction /verification | 7.238 /60.577 s; full generic proof; peak process RSS 3,321,970,688 bytes |
| A4 power 1, new construction /verification | 7.527 /30.744 s; whole worker validation 38.594 s; peak process RSS 2,727,526,400 bytes |
| A4 power 2, new whole worker validation | 38.738 s; same complete counts, graded-basis proof, identity uncomputed |
| S3 power 1, scalar boundary | 20.399 s; all 116 N /2,623 F /101 R unchanged; no matrix proof input |

These are sequential single observations on one reused source/environment,
not a universal speedup or warm-kernel benchmark. Two comparison-driver errors
occurred after successful proofs: using the current reader for retired storage,
and confusing the public unknown-identity projection with its internal value.
Corrected checks compare original complete spec bytes and new recorded proofs;
they restore no compatibility and do not recompute the successful cases. The
current-format generic baseline also reopens after the implementation change.

Full finite-symmetry evidence controls pass in 6.17 s. All 79 native graded-proof
assertions plus public retention pass in 57.42 s, including the public C3
constructor's nonreal inverse-cocycle convention and rejection of its opposite
ambient phase. Existing missing/false basis, group/cocycle/grade, complete
coordinate, observer and fallback controls remain. Actual confined-method and
task consumers pass in 84.08 s: the retained A4 spec/basis reaches Python
confinement and its unchanged output receives a fresh `PROVED` (34.971 s).
Changing F yields `DISPROVED` with a concrete pentagon witness (32.284 s), not
inherited validity. This uses the existing explicit execution grant, not a new
LLM experiment or host permission.

All three actual lattice task/worker reads preserve the recorded associator
with subprocesses and reconstruction forbidden; the 22 producer-result files
remain byte-identical during consumption. Physical interpretation remains
unsupported; A4 identity and novelty remain uncomputed. Sender-side actual
consumer checks are not independent receiving.

Production adds three net lines and controls nineteen: **447 /211,526**, still
147 files /91,526 lines above the unchanged P1-R limits. This closes the selected
P1-A consumer, not the missing whole-gap replacement plan. No further cocycle
sweep, model pilot or verifier rewrite follows automatically.

`WORK/theory-twisted-basis.NqYQpV` retains about 57 MiB of the two A4 results,
method positive/negative evidence, summaries, drivers, source patch and logs.
All workers/observers exit. The reused expanded source returns recoverably to
its prior local-trash location; duplicate baseline/S3 control outputs also
move to trash. Original DBs and other-owner source are unchanged. Actual source
is recoverable from `f802ef82` plus the patch and this increment's commit.
No full gate, remote publication or whole P1-A/P1-R closeout is claimed.

## Selected cyclic-twisted A4 braided distinction — 2026-09-28

The two complete cyclic-inflation A4 outputs above, at powers one and two,
are **braided inequivalent**. This is a pair-scoped result for the retained
rank-14/max-multiplicity-2 N/F/R presentations, not a classification of the
family, fusion inequivalence, literature novelty or physical qualification.
Their original category records and unknown global-identity fields stay
unchanged; the new evidence states the computed relation separately.

The existing exact matrix comparator on `84c6377e` consumes both original
complete verification receipts. It returns `DISTINCT` with
`EXACT_SELF_BRAIDING_TRACE_EXCLUSION`, followed by successful native persisted
replay. It does not repeat category verification, search ring maps or solve
gauge equations. Under a braided equivalence, every self-channel R block
changes by conjugation and channels are relabelled. The multiset of
`(multiplicity, trace)` over all self-channels is therefore invariant; unequal
counts rule out that equivalence, whereas equal counts would not establish it.

The witness is the root with exact `real_imag_lex_exact@v1` index one of
`x^6 + x^3 + 1`, on multiplicity-one self-channels. It occurs **zero times at
power one and four times at power two**. A separate Python/SymPy count checks
all thirty multiplicity-one self-channels in each original spec. It checks
primitive irreducible polynomials and exact root indices, without approximate
complex arithmetic or the producer's native algebraic-number/trace routines.
All eight encountered exact literals satisfy those premises; the witness
counts agree. The rational-one control has twelve occurrences in each. This
is an independent check of the selected obstruction, not an independent full
category verifier or a test of the multiplicity-two trace path.

The original process took **22.66 s /1,847,115,776 peak RSS bytes**, with zero
swaps. Those whole-process measurements include a subsequent diagnostic
failure: after proof, replay and evidence reading succeeded, the study driver
sent floating-point timings to the exact mathematical JSON encoder. The
saved proof artifacts were intact. The diagnostic writer was corrected, and
a separate process-free evidence read plus the independent count completed
in 0.88 s; no native mathematics was rerun. The original nonzero process exit
and its cause remain in the summary and log, rather than being relabelled a
successful process. All 26 original category/proof files remain byte-identical.

`WORK/theory-a4-pair.mcBj0kgJ` retains about 60 KiB: the five new pair/kernel/
runtime/result/replay artifacts, their execution/index records, diagnostic
summary, drivers and log. Original parents are reused from
`WORK/theory-twisted-basis.NqYQpV/candidate/{a4-1,a4-2}` without permanent
copies. Workers and the observer are closed. The 92 MiB expanded source was
removed after consumer checks; its exact revision remains recoverable from
Git. No production source, model allocation or release gate changes.

This ends the selected scientific question. Do not automatically sweep more
cocycles or escalate to algebraic gauge solving. Whole P1-R structural planning,
pending receiving and release qualification remain separate open work.
