# Generator-first pentagon research: a bounded conditional reduction

19 October 2026. Author-side research on `c0bf94db1`, following the finite
method-calculation qualification under [issue 344](https://github.com/TanTsiChen/autoTQFT/issues/344).
This is a research finding and experimental evidence, not a new verifier route,
completed rank-11 category, live-agent comparison or first-release requirement.

## Question, choice and conclusion

The stopped UMTC campaign left a complete-coherence bottleneck: its rank-11
fusion tensor implies 7,582,623,950 pentagon entry predicates. The prior
generator-isometry argument assumes full coherence and therefore does not
reduce that work. Instead of another known-category method control or storage
benchmark, this unit asks whether a **generator-first pentagon family itself**
can imply the other pentagons.

There is a conditional affirmative argument below. Its key finite,
noncommutative diagram implication has an executable certificate and a separate
replay. The extension to semisimple objects and direct summands is an explicit
mathematical argument, not a fully formalized categorical proof. Independent
review of that bridge and its implementation conventions remains required
before trusted adoption. No production code, acceptance rule or original
scientific record was changed.

## Precise conditional statement

Start with a finite semisimple linear category, an additive bilinear tensor
bifunctor, normalized unit data, and a natural **invertible** associativity
transformation. Do not assume its pentagon. In skeletal coordinates this means
complete F blocks on an associative fusion tensor, with the specified
fusion-path conventions and all block inverses available. Rigidity is a
separate complete-category requirement, not a consequence of this lemma.

Let `G` be a set of simple objects. From the unit, repeatedly taking a simple
constituent of `g tensor x`, for `g` in `G`, must reach every simple object.
Suppose the **entire** pentagon `P(g,b,c,d)` holds for every `g` in `G` and
all simple `b,c,d`, every final output and every multiplicity coordinate.
Together with normalized unit pentagons, these premises imply every pentagon.
This is not permission to check a few selected blocks or only F blocks whose
first label is a generator. Other first-label F blocks occur in these equations
and still have to be completely supplied and invertible.

### Argument without assuming the desired coherence

For five objects `A,B,C,D,E`, the associativity graph has 14 bracketings,
21 elementary reassociations, six pentagonal faces and three square faces.
The squares commute by naturality/bifunctoriality, without a pentagon axiom.
The following five faces imply the sixth, `P(A tensor B,C,D,E)`:

- `P(A,B,C,D) tensor id_E`;
- `P(A,B,C,D tensor E)`;
- `P(A,B,C tensor D,E)`;
- `P(A,B tensor C,D,E)`;
- `id_A tensor P(B,C,D,E)`.

The retained certificate rewrites the target boundary word to the empty word
using precisely these five faces and the three squares. It uses ordered edge
products and inverse cancellation, **not** an abelian incidence sum. No target
face is used as a premise. Every replacement has matching endpoints.

Let `S` contain the objects `x` for which all `P(x,b,c,d)` hold. Naturality and
additivity extend equality on simple `b,c,d` to their direct sums and tensor
products. For `x` in `S`, substitute `A=g, B=x` in the diagram implication:
the first four faces use the generator premise; the fifth uses `x` in `S`.
Thus `g tensor x` is in `S`. Naturality in the first argument allows restriction
along each simple summand's inclusion and projection, so every constituent of
`g tensor x` is in `S`, including all multiplicity copies. The checked finite
generation tree and the unit base case then reach every simple object.

This does not use positivity, commutativity of the fusion ring, multiplicity
one or a pre-existing coherent category. It does require the stated natural
extension of the actual F blocks, inverse maps and generation property.

## Executed checks and limitations

The [evidence directory](evidence/generator-pentagon-2026-10-19/) retains
claim-scoped experimental scripts and compact results, outside live ownership.

1. `associahedron.py` enumerates the graph/faces, produces the eight-step
   ordered-word derivation and replays it. All eight missing-premise controls
   and one altered-word control fail as expected. This establishes the selected
   finite implication, not a general category on its own.
2. `check_certificate.py` independently checks bracketings, actual elementary
   rotations, face membership and the derivation using vertex paths. It imports
   no producer and performs no proof search. This is a second implementation
   of the finite replay, not an independent review of the categorical bridge.
3. `premises_and_counts.py` constructs normalized sign-valued cyclic cochains
   and exact GF(2) pentagon matrices. For C2 through C8, first-label-1 equations
   span the full equation space. This is an exhaustive linear-space result for
   those sign-valued cochains, not qualification of arbitrary matrix F data.
4. The same calculation constructs a C4 counterexample for the **nongenerating**
   choice `g=2`. All 64 first-label-2 pentagons pass, yet `P(1,1,1,1)` fails.
   Unit normalization, nonzero scalar F and the scalar dual-snake equality
   are retained. `caller_controls.py` sends this complete supplied NF and an
   unchanged known C4 control through the current public verifier in scalar and
   native matrix indexing. Both positive controls are PROVED; both counterexample
   controls are DISPROVED at the pentagon. The four calls took 24.504 s;
   final-source replay also passed in 26.844 s.
   Matrix indexing here still has multiplicity one; it is not genuine-
   multiplicity qualification of a reduced route.

An initial caller probe wrongly required the word `pentagon` in the scalar
diagnostic; that owner reports the actual coordinate and exact residue instead.
Correcting the probe expectation required no product change. No finding is
being inferred from a missing runtime, permissive mock, skipped check or a
recorded success Boolean.

## Genuine-multiplicity bridge qualification

Followthrough on `da19e35b9`, also on 19 October. This is an author-side
mathematical/implementation review and a second implementation of the selected
equations, **not independent reviewer approval**. The maintained verifier remains
unchanged. The finite task ends here with the decision below.

### Why skeletal F supplies the required naturality

For the implemented ordinary semisimple linear category, take objects to be
finite tuples of vector spaces `X_a`, with componentwise linear morphisms. With
`V_ab^c = k^(N_ab^c)`, define

```text
(X tensor Y)_c = direct_sum_(a,b) X_a tensor Y_b tensor V_ab^c.
```

On morphisms, use the corresponding tensor products and identities on each
`V_ab^c`. Associative N makes the two triple-path multiplicity spaces have equal
dimensions. Extend each supplied F block by identities on `X_a,Y_b,Z_c` and
direct sums over these labels. Such an extension is natural for **arbitrary**
F matrices: morphisms act on the external vector-space factors, F acts on the
path factors. Invertibility is an additional condition on all blocks. Neither
construction assumes any pentagon or chooses a representation-theoretic source.

The current `multiplicity@v2` convention indexes rows by the left path
`(e,al,be)` and columns by the right path `(f,ga,de)`. Ordered forward rotations
therefore compose as row-basis change matrices; a column-vector linear-map
description uses their transposes. The independent experiment uses the former,
and reproduces the native two-rotation versus three-rotation equation. It does
not interchange transpose, adjoint or inverse, or assume orthonormality.

For `g tensor x`, the first slot is a direct sum of simples with **all**
`N_gx^s` copies. A natural equality restricts via the inclusion and projection
of each copy. Conversely, equality on all simple inputs extends to their sums
by the identity factors above. Thus the semisimple propagation argument uses
neither a multiplicity-one assumption nor commutativity of N. Normalized unit
blocks supply the base case. The live domain/invertibility owners already check
the necessary complete coordinates, redundant unit entries and block
invertibility; a future reduction must not bypass them. Rigidity remains
separate. This argument concerns the currently implemented ordinary linear
F convention, not an unimplemented supercategory convention.

### Exact executed comparison

`evidence/generator-pentagon-2026-10-19/matrix_controls.py` builds binary fusion
tree bases and elementary rotation matrices in `Q[z]/(z^4-z^2+1)` using SymPy
exact domain matrices. It does not import the native pentagon implementation.
The known Rep(A4) fixture has genuine `N_33^3=2`, 123 nonunit F coordinates,
94 nonempty associator blocks and a 7-dimensional largest triple-path block.

- The original complete NF and the non-diagonal gauge
  `U_33^3 = [[1,1],[0,1]]` both pass all 1,846 full entry equations and all
  1,312 generator-first equations. The gauge changes 29 exact F values, not
  merely their encoding. The generator is `3`; `1p` alone does not
  generate the category and is explicitly not a sufficient generator choice.
- A sign change in `F(1p,1p,1p;1)` leaves every block invertible but fails two
  generator-first blocks and ten full blocks. The changed stored F does **not**
  start with the generator. A non-gauge row addition within the mixed-basis
  `F(3,3,3;3)` also stays invertible and fails ten selected/twelve full blocks.
- For both the valid mixed gauge and the deliberately incoherent row-corrupted
  input, all three naturality squares in the selected five-object diagram
  commute. Each of its five target-face edges equals the direct sum of its
  four-object restrictions: 25 simple-summand/copy checks per input, including
  both copies of `3` in `3 tensor 3`. These checks use 20-dimensional five-leaf
  path spaces. The incoherent control prevents assuming pentagon to justify
  naturality or the direct-summand extension.
- Adding exactly one to **each of the 123 F coordinates in turn** preserves
  every block's invertibility in this fixture; each changed input fails both
  the selected and full tree-matrix checks. All 123 are independently rejected
  at pentagon by the unchanged native public caller.
- That caller also checks the four main controls and missing-F, singular-F and
  contradictory-unit controls: **130 inputs**, with two PROVED, 126 DISPROVED,
  one INPUT_INCOMPLETE and one INPUT_INVALID. All records retain/reopen their
  original input; both positives export unchanged complete data. Subprocess
  launch is forbidden during cold reads. Disposable regression records are
  removed on completion, not accumulated as duplicate category DBs.

The initial experiment had a wrong cold-view field name, `category_data`; the
actual public field is `complete_presentation`. This was an experimental-caller
mistake, corrected before the successful complete-path runs, not a production
defect. The final-source run took 15.789 s for the native batch and 16.226 s
including retention/cold reads; a preceding strengthened run took 16.045/16.447 s.
These are qualification timings, **not reduced-versus-full
native performance measurements**. This finite corpus does not prove the
unrestricted categorical theorem by testing.

### Adoption decision and stopping point

**Keep the reduction as a review-ready mathematical candidate; do not enable it
in trusted verification yet.** The convention and genuine-multiplicity checks
above support the stated bridge and reveal no contradiction, but independent
mathematical review remains open. The bounded complete-caller experiment below
does not establish an end-to-end benefit; it closes this small-control cost
question without supporting adoption or extrapolation to the rank-11 workload.
There is no new source witness, public route, scheduler or mandatory research
path in this unit, and no new release gate.

In particular Rep(A4) is a correctness control, not a compelling acceleration
example. The existing native kernel already handles unit-slot equations by
Kronecker identities. Excluding those, the relevant counts are 1,251 full versus
1,005 generator-first entries, only about a 20% reduction in that denominator.
The rank-11 count remains a different, unexecuted estimate. Additional cyclic
examples or a full rank-11 launch would not settle the missing adoption question.

If independent review supports adoption, the next implementation belongs inside
the existing generic matrix equation owner: derive/check a generating set from
the already checked N, retain complete input/unit/invertibility/rigidity checks,
and distinguish the full implied denominator from actually evaluated equations
in existing progress/evidence. Existing tensor/source-proof paths remain
separate and unchanged. Qualify against the full route and compare complete
caller time/RSS on a representative bounded input before selecting the shortcut.
No experiment in this unit authorizes a stopped campaign restart or a claim
that its rank-11 F/R has been verified.

## Bounded complete-caller cost decision

Followthrough on `360ab888522c5f4c8195cbe21b4ad06a84882bc8`, 19 October.
The retained [driver](evidence/generator-pentagon-2026-10-19/caller_cost.py),
[experimental patch](evidence/generator-pentagon-2026-10-19/generator-first.patch)
and [results](evidence/generator-pentagon-2026-10-19/caller-cost.json) compare
complete known **Rep(A4) × Vec(C3)** NF: rank 12, maximum multiplicity 2,
4,247 F coordinates in the same degree-four exact coefficient field.
Timed product/input/source preparation takes 5.060 s and is excluded from every
arm. This is not the
separately published rank-12 research category and not a new-category claim.

The full and experimental arms use identical complete bytes with plain labels,
avoiding the existing optional tensor-factorization hint. A separate control
retains the product labels and qualifies that existing factorized route;
it is not silently removed from the comparison. Only a frozen native source
copy receives the generator-first patch. The selected generator reaches all
simples; the patch counts and evaluates the entire selected pentagon family.
Complete intake, unit, rigidity and every F-block invertibility check remain.
No production source, public method or trusted acceptance rule is changed.

Each arm starts in a fresh process, declares one Julia/BLAS thread and measures
`verify_record → retain → cold reopen → complete-data export` (export for
positives). Subprocess launch is forbidden during cold reads, and every input
reopens byte-identically. Julia 1.12.6, Nemo 0.56.1 and Hecke 0.39.21 were
inventoried after the trials in the unchanged environment; this is not per-arm
runtime attestation. The explicit 180 s experiment allowance is not a scientific
rejection threshold; no trial reached it.

| Arm, in execution order | Evaluated pentagon entries | Pentagon phase (s) | Complete caller (s) |
| --- | ---: | ---: | ---: |
| Full A | 149,526 | 0.803 | 14.361 |
| Experimental A | 35,424 | 0.683 | 15.139 |
| Experimental B | 35,424 | 0.623 | 14.588 |
| Full B | 149,526 | 0.808 | 14.646 |
| Existing tensor proof | 1,846 + 81 in factors | 0.431 + 0.0004 | 14.486 |

All five complete controls return positive results; the experimental positives
remain **conditional research outputs**, not ordinary trusted proof records.
The tensor route checks all 171 N and 4,247 supplied F coordinates against its
two completely verified factors. Selected strict-unit predicates remain included
in the reported denominators. An invertible row addition in a nongenerator-first
7-dimensional F block is rejected at a pentagon by **both** full and reduced
arms (14.578/14.822 s). A nongenerating selection returns **UNRESOLVED** in
13.523 s, not a proof or a refutation of the category.

**Decision: no demonstrated complete-path acceleration on this input.** The
predicate count falls by about 76%, but the measured pentagon phase accounts
for less than a second of each roughly 14–15 s cold caller. Non-pentagon costs
dominate this control, so its equation ratio cannot predict end-to-end savings.
One ABBA sequence with two observations per arm does not establish a statistically
conclusive slowdown or predict the much larger rank-11 case. Process-tree RSS
sampled every 0.2 s is retained as a diagnostic, not an exact peak, uniquely
resident memory or general memory advantage. This is not a live-agent or
workflow-effectiveness trial.

Stop this bounded experiment without enabling the shortcut, optimizing the
benchmark or automatically launching a larger one. Future adoption needs
independent mathematical review and evidence for an actual affected workload,
not another small-control sequence. All eight temporary CATEGORY records were
disposed after their complete caller checks. Only scripts, the source patch
and compact results are retained; frozen source/input staging is disposable
and recoverable from Git and the driver. Original scientific archives and DBs
remain unchanged.

## Actual rank-11 work estimate

Only the small original fusion-tensor archive member was streamed and checked
against its retained manifest; no expanded campaign was restored. The program
rechecks nonnegative integer N, units and all 14,641 associativity coordinates,
then counts left/right path multiplicities for every four-input tuple. It reads
no F table and does not import the historical whole-chart constructor.

| Quantity | Exact count |
| --- | ---: |
| Rank / maximum fusion multiplicity | 11 / 4 |
| All pentagon entry predicates | 7,582,623,950 |
| First-label-1 pentagon entry predicates | 299,404,700 |
| All nonunit-input pentagon predicates | 7,567,187,717 |
| First-label-1 nonunit-input predicates | 298,946,659 |
| Maximum generation depth for label 1 | 3 |

The full-to-selected predicate ratio is about 25.3. This is **not measured
wall-time or memory acceleration**: predicate costs vary, and complete intake,
all F-block invertibility, full evidence binding and other category/UMTC
requirements remain. The existing rank-11 F/R references and metric checks do
not establish the new generator-pentagon premise. Even the selected family is
large; no rank-11 coherence computation was launched here.

The diagram/replay checks take milliseconds; the finite cochain controls and
N-only inventory together took about 0.48 s. These timings are diagnostic, not
a comparison with full category verification.

## Prior art, attribution and disposition

The noncommuting five-of-six relation is already described by
[Yanofsky, *Obstructions to Coherence*, arXiv v1, section 9, p. 35](https://arxiv.org/pdf/math/9804106v1#page=35):
the five-object Catalan groupoid has five free generators despite six pentagons.
The paper explicitly starts with a natural associative isomorphism **without**
assuming the pentagon. This is the relevant stronger background; invoking
ordinary coherence after assuming all pentagons would be circular here.
The [standard associahedron description](https://www.math.uni-bielefeld.de/~rost/associahedron-loday-projections/)
also identifies its six pentagons and three squares. These sources support
the diagram, not qualification of an autoTQFT optimization; both were consulted
on 19 October 2026. The generator/
direct-summand argument above is our explicit application; no novelty claim
is made for it, the finite sign witness or the underlying mathematics.

The original campaign's generator-isometry proposal and peer review motivated
this distinct question. Their conditional statements and authorship remain
unchanged. In particular, this result does not retroactively certify their F
data, convert their selected isometries into coherence, or resume their goals.

The finding, finite matrix qualification and bounded complete-caller comparison
end at the explicit decision above. Before production use, independently review
the categorical bridge/F orientation and establish a useful integrated caller
on an actual affected workload. The completed control provides no end-to-end
speedup and cannot qualify the rank-11 estimate. These are bounded author-side
results, not independent mathematical review. Any implementation belongs at the
existing mathematical verifier owner, not a scheduler, new protocol or required research
route. If these checks fail, retain the research evidence and do not reduce
acceptance. Hexagons, rigidity, unitary/ribbon/modular claims and novelty retain
their separate existing requirements.

This is primary-agent-led research using direct tools. It does **not** satisfy
issue 344's prospective hosted-versus-external model comparison; no model
advantage or workflow-wide acceptance follows. It does demonstrate that this
bounded investigation needed no new maintained framework API, method registry,
mandatory Lean proof or complete carrier category just to retain a finding.

## Reproduction and storage

Use the configured theory environment, `PYTHONPATH=prototype` and fresh output
directories outside the checkout. The scripts in the evidence directory take
these arguments:

```text
associahedron.py OUTPUT_DIRECTORY
check_certificate.py OUTPUT_DIRECTORY/associahedron-result.json
premises_and_counts.py ORIGINAL_ARCHIVE_DIRECTORY OUTPUT_DIRECTORY
caller_controls.py OUTPUT_DIRECTORY
matrix_controls.py OUTPUT_DIRECTORY
caller_cost.py prepare FRESH_COST_DIRECTORY
caller_cost.py run FRESH_COST_DIRECTORY --route full --label full-a
caller_cost.py run FRESH_COST_DIRECTORY --route reduced --label reduced-a
caller_cost.py run FRESH_COST_DIRECTORY --route reduced --label reduced-b
caller_cost.py run FRESH_COST_DIRECTORY --route full --label full-b
caller_cost.py run FRESH_COST_DIRECTORY --route tensor --label tensor-control
caller_cost.py run FRESH_COST_DIRECTORY --route full-adverse --label full-adverse
caller_cost.py run FRESH_COST_DIRECTORY --route reduced-adverse --label reduced-adverse
caller_cost.py run FRESH_COST_DIRECTORY --route reduced-nongenerator --label reduced-nongenerator
```

`ORIGINAL_ARCHIVE_DIRECTORY` supplies the stopped-campaign member-19 archive
and manifest. The precise original member and digest are in the retained
count record. The scripts take no credential or cluster configuration and
make no submissions. Local/private archive locations are not publication
configuration. Source is retained in Git; only the small results need remain.
No historical proof, DB, archive, job or original method was deleted or changed.

## Isolated review qualification, 20 October 2026

This research-only delivery is selected onto merged main `8d8462c14`.
Production Python/Julia, host adapters and dependency declarations are
unchanged. The six executable evidence sources are classified as claim-scoped;
the experimental patch is not applied to the live verifier.

The selected source freshly replayed the ordered diagram, its independent
vertex certificate (both the new and retained records), all finite cochain
controls and the original rank-11 N-only inventory. The complete matrix caller
again handled 130 inputs: 2 `PROVED`, 126 `DISPROVED`, 1 `INPUT_INCOMPLETE`
and 1 `INPUT_INVALID`. This includes all 123 single-coordinate perturbations,
the genuine-multiplicity control and its non-diagonal gauge. Native execution
took 18.110 s; the complete caller, retention and cold export took 18.541 s.
Cold reads prohibit subprocess creation. Temporary category records are
removed by the test; the original inputs remain read-only.

The unchanged eight-arm cost comparison is retained, not rerun: it establishes
no complete-path speedup. No rank-11 coherence run, new campaign, trusted
optimization or release acceptance follows. These are author-side
qualification results supplied for independent mathematical and implementation
review, not independent approval.
