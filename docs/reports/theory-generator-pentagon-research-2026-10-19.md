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

## Constructive propagation from generator data — 20 October 2026

This separate experimental question, based on `f1f5c7bb7`, asks whether the
pentagon can **compute the entire missing associator** from complete
generator-first data, rather than solve another isolated F block. It is a
candidate-construction method, not adoption of the reduced verifier above.
The alternative was another rank-11 local RREF or an additional known-family
demonstration. The chosen value is a whole-path reduction of what must be
searched for; the known controls qualify that method, not a discovery claim.

### Conditional determination, not automatic existence

Fix associative N, strict units, fusion bases and an exact coefficient field.
Supply all F blocks with first label in a left-generating set G. Suppose all
simple labels are reachable by repeatedly taking summands of `a tensor b`,
with `a` in G and `b` already reached. For a summand f, the pentagon
`P(a,b,c,d)` has two paths. Its long path involves only first-a and first-b
F matrices, so those entries are already known. On its short path, the last
rotation is the known invertible `B = F(a,b,l;e)` for each intermediate l.
Right multiplication of the long path by `B^-1` therefore forces the preceding
rotation. Restrict its first-factor label to f and one spectator multiplicity
copy; the remaining entries are precisely `F(f,c,d;e)`.

In the repository's row-basis convention, for a target entry
`(f,c,d,e,g,l,m2,m3,n1,n2)` and spectator copy t of `a*b -> f`, the formula is

```text
sum_(k,r1,r2,h,s1,s2,t1)
  F(a,b,c,g,f,h,t,m2,s1,s2)
  F(a,h,d,e,g,k,s2,m3,t1,r2)
  F(b,c,d,k,h,l,s1,t1,n1,r1)
  inverse(F(a,b,l;e))[(k,r1,r2),(f,t,n2)].
```

The sum includes every admissible simple and multiplicity index. The inverse
is of a whole matrix, not entry reciprocals or adjoints. Induction on the
generation tree gives **at most one coherent extension in these fixed bases**.
This argument assumes the pentagon only as a necessary property of an extension,
not as a property of the supplied seed. Missing seeds, a nongenerating set or a
singular required divisor prevent this construction. Different copies/paths
may give inconsistent answers on invalid seeds. The candidate must still pass
the unchanged complete verifier; neither invertibility nor generation proves
existence, rigidity, R, unitarity or modularity. The uniqueness argument is an
explicit author-side mathematical derivation, not a proof-assistant certificate
or an independently reviewed unrestricted theorem.

The [experimental program](evidence/generator-pentagon-2026-10-19/propagation.py)
uses standard exact matrix inversion and field operations. It constructs no
large joint polynomial system for the missing F values. This does not eliminate
the difficulty of finding compatible generator data or the cost of expanding
and checking a large complete result. Intermediate degree/height and path
dimensions can still make the computation expensive.

### Complete controls and actual research input

The [driver](evidence/generator-pentagon-2026-10-19/propagation_controls.py)
reads the existing original Rep(H27) proof without executing its producer.
Only 676 first-X1 coefficients reach the reconstruction. It derives all 2,408
nonunit F values, including the other nine first-label sectors, exactly equal
to the original. A different spectator copy in the multiplicity-three step
and the alternative generator X2 reproduce every value as well. Arithmetic
propagation takes 0.082–0.084 s per control; decoding, encoding and comparison
bring each complete control to 0.62–0.64 s. These are measured costs, not a
comparative speedup or a prediction for the research candidate.

Rep(A4), including its non-diagonal multiplicity-two gauge, reconstructs all
123 values from 93 seeds. A two-generator Vec(S3) control exercises
noncommutative N. Missing explicit-zero entries, extra seeds, nongeneration,
invalid units and singular required divisors are rejected. Rescaling a whole
generator block in Rep(A4) leaves all 94 completed blocks invertible but fails
36 full pentagon blocks in the independently indexed tree calculation.

There are **13 passing focused tests**. The actual native verifier separately
returns PROVED for complete reconstructed H27 N/F and DISPROVED at pentagon for
that adverse A4 result. Those two complete checks take 32.519 s; no source
theorem or reduced-pentagon route is selected. Full release gates, live-model
behavior and novelty were not tested.

For the original rank-11/max-multiplicity-4 research input, the three retained
generator selections contain **152,586 distinct nonunit first-label-1 values**,
exactly matching the required coordinate set: no missing/extra coordinates or
conflicting copies. Their N and declared field agree. The generation tree
reaches every label. N implies **3,855,922 nonunit F coordinates** altogether;
the earlier 3,862,205 census includes unit coordinates. Thus the conditional
method separates 152,586 supplied generator coordinates from 3,703,336
determined coordinates, rather than treating all of them as independent search
variables. This is not a measured 25-fold speedup. Source-block invertibility,
value validity and coherent extendibility were not established by this census,
and **no full rank-11 propagation or verification was run**.

The complete bounded driver takes 38.545 s; peak Python-parent RSS is
1,184,923,648 B. Native child peak memory was not separately measured.
Its [9,275-byte result](evidence/generator-pentagon-2026-10-19/propagation-result.json)
retains counts, paths, timings and native outcomes. Original proof and four
selected archive entries remain read-only. No expanded research chart, new
DB, checkout, environment, agent or remote job is created. Use the configured
Python/native environment and existing source paths:

```sh
PYTHONPATH="prototype:docs/reports/evidence/generator-pentagon-2026-10-19:docs/reports/evidence/umtc-campaign-2026-10-18" \
  "$AUTOTQFT_PYTHON" -B docs/reports/evidence/generator-pentagon-2026-10-19/propagation_controls.py \
  --h27 "$ORIGINAL_H27_PROOF" --archives "$ORIGINAL_ARCHIVE_DIRECTORY" \
  --output "$FRESH_RESULT"
```

Related literature already uses structural constraints to compute associators:
[Osborne–Stiegemann–Wolf](https://arxiv.org/abs/1906.01322) combine pentagons
with trivalent-category properties, while
[Barter–Bridgeman–Wolf](https://arxiv.org/abs/2110.03644) give a module-category
construction for Morita-equivalent categories. These are contextual precedents,
not proofs of the formula above; this bounded search establishes no novelty or
priority claim for generator propagation.

This unit ends with a reusable experimental method and a precise existence
boundary. It does not add a maintained solver or release gate. Before any large
expansion, assess compatibility of the generator seed and the whole-path cost;
that research competes with other scientific questions, not an automatic
instruction to materialize millions of coefficients or revive the stopped pool.

The ordinary common development gate, lifecycle inventory (358 claim-scoped,
236 live-core, one historical), registered-reference check, ledger validation,
scoped privacy scan and diff checks pass. Maintained theory code is unchanged;
independent review/publication of this new research increment remains separate.

## Seed compatibility and selected propagation — 20 October 2026

This follow-through, based on `d94e5c3e0`, asks whether the fixed original rank-11/max-multiplicity-4
generator data already contradict necessary coherence, before allocating a
whole 3,855,922-coordinate expansion. The alternative was another isolated
completion or blindly expanding that table. This remains a finite research
question, not a new release requirement or a trusted-verifier optimization.

For `P(1,1,c,d)`, rows whose first intermediate object is 0 or 1 involve only
strict units and the supplied first-label-1 F. All **2,423** such rows for
`(c,d)=(1,1)` and **67,605** for `(10,10)` vanish exactly in
`Q(zeta_35)`, taking 3.536 s and 97.164 s including original-input reading.
No missing entry is set to zero. The complete corresponding nonunit-tail
family would contain 1,493,855 rows; it was **not** run or declared consistent.
These are necessary conditions, not existence or full seed qualification.
The small [first-pair](evidence/generator-pentagon-2026-10-19/seed-compatibility-result.json)
and [largest-pair](evidence/generator-pentagon-2026-10-19/seed-compatibility-large-result.json)
records preserve their exact denominators and limits.

### One propagation method, complete or selected queries

Instead of another flat sweep, the same
[experimental propagation function](evidence/generator-pentagon-2026-10-19/propagation.py)
now computes requested F coordinates recursively down its generation tree.
The pentagon right-division formula is unchanged. A selected query reads only
the generator entries needed for its dependencies, including the entire
required matrix divisors; it need not supply unrelated generator entries.
A missing required value raises, an explicitly supplied zero remains zero,
and a singular required divisor stops that method. No completion or validity
is inferred for unrequested coordinates. Complete mode still requires the
complete generator domain and returns every nonunit F.

There is one coefficient calculation and one operation-local computed-value
cache, not a second partial solver or persistent resume store. Complete mode
does not additionally materialize a whole coordinate list or duplicate its
value cache. This is an experimental mathematical function; the scientific
core, Worker/DSH interfaces and accepted proof routes are unchanged.

The [original-input driver](evidence/generator-pentagon-2026-10-19/seed_compatibility.py)
queries every admissible `F(a,1,1;e)` for nonunit a and all e: **6,104**
coordinates, of which **265** are supplied and **5,839** are forced.
It then checks **all 467,194** entries of `P(1,b,1,1)` for `b=1,...,10`,
all outputs and every multiplicity index. This includes alternative
generation paths and spectator copies, not just the diagonal entries used
to reconstruct a value. Selected input/output coordinates, not an estimate
or time cap, define this denominator.

The [final original-input replay](evidence/generator-pentagon-2026-10-19/seed-descent-final.json)
passes every one of those equations. All **106** selected F blocks are
invertible; the largest is 18-by-18. Propagation takes **19.346 s**. Repeating
the same query with only its **32,749** required generator values, rather than
all 152,586, reproduces every value in 17.915 s. The larger subsequent
pentagon check reads 82,554 distinct original generator coordinates overall;
32,749 is the construction dependency, not a claim about the checking input.

An independent fusion-tree calculation checks a genuine-multiplicity
boundary at `(1,8,1,1)->1`, using copy 2 of `1*8 -> 10`. Its residual is zero.
Adding one to `F(10,1,1;1)[(3,1,1),(5,1,1)]` gives the same nonzero
`Q(zeta_35)` residual in the contraction and independent tree calculations.
The exact coefficient vector is retained; this is an adverse check, not a
defect in the original input. The whole final driver, including partial-input
replay, all selected pentagons, independent controls and invertibility, takes
**180.553 s**, with Python-process peak RSS **1,382,301,696 B**. This scope has
no native child. Different tail choices have different contraction costs;
neither a predicate count nor these timings predict the entire table's cost.

The conditional reconstruction argument is still author-side research, not
an independently certified general theorem. A conflict in a propagated
partial table would need its actual forcing premises before it became a
fixed-seed exclusion; it would never exclude the ring. Likewise, passing
this family cannot establish the other pentagons, rigidity, R, unitarity,
modularity or novelty. No original campaign success flag is used as evidence.

The complete known-category controls are rerun with the recursive calculation:
all 2,408 H27 values still match the original in all three generator/copy
variants, and both A4 bases agree. The unchanged native verifier again proves
the complete H27 control and rejects the invertible adverse A4 table at a
pentagon. This driver takes 35.181 s, including 29.233 s for the two native
calls; these are qualification costs, not a measured whole-path speedup.
[Retained control result](evidence/generator-pentagon-2026-10-19/propagation-selected-controls.json).

There are **24 passing focused tests**, covering partial-seed intake and
missing dependencies, query-order invariance, whole known tables, non-diagonal
bases, noncommutative fusion, singular divisors and independent adverse paths.
The final scoped rerun preserves every preceding qualified scientific result;
two superseded temporary result files are discarded, not archived indefinitely.
The ordinary common development gate, lifecycle classification, registered
scientific references, ledger, scoped privacy and diff checks pass. The four
new result files total **14,165 B**; no calculated F table is duplicated there.
No trusted acceptance shortcut, new category, new mathematical theorem or
method-priority claim follows. Independent review and any maintained adoption
remain separate; a full release or live-agent study was not run.

Only compact results and recoverable method source are retained. The original
H27 proof and stopped campaign archives stay read-only; no full F copy, new DB,
source checkout, environment, model call, cluster job or old-pool restart is
created. Reuse the configured environment and the original archive location:

```sh
PYTHONPATH="prototype:docs/reports/evidence/generator-pentagon-2026-10-19:docs/reports/evidence/umtc-campaign-2026-10-18" \
  "$AUTOTQFT_PYTHON" -B docs/reports/evidence/generator-pentagon-2026-10-19/seed_compatibility.py \
  --archives "$ORIGINAL_ARCHIVE_DIRECTORY" --descent --output "$FRESH_RESULT"
```

Conclude this unit rather than automatically sweeping the other tails or
starting a full rank-11 completion. It establishes a usable experimental
selected-coordinate method and a finite positive compatibility result, not
an engineering blocker requiring another framework. Further allocation must
compare actual research value and whole-path cost with another scientific
route and the remaining #352 retention duties. The absence of an obstruction
here is neither existence nor permission to bypass complete verification.

## Isolated method publication — 22 October 2026

This delivery is based on merged main `2df901512`, independently of the
research-guidance correction and accumulated local experiments. The optional
`reconstruct` mathematics is unchanged. The case driver now owns its selected
input constants and block accounting instead of importing unpublished
local-completion and later-chart experiments. All five added executable
sources remain claim-scoped; no live-core dependency or trusted route is added.

The first isolated replay completed the whole-F and native positive/adverse
controls but failed while reading a nested compressed original archive member.
The existing selective reader lacked the locally available `.json.gz`
support. This publication includes that standard-library decompression at the
same reader, preserving duplicate-key and missing-member rejection, with
plain/compressed/adverse regression coverage. It does not import the other
local audit changes or extract a duplicate research archive.

On the corrected source, **19 focused controls** pass in 0.568 s. The full
known-category/control-and-input driver passes in **33.753 s**, with
**1,185,103,872 B** Python-parent peak RSS. The full selected original-input
descent replay passes in **183.391 s**, with **1,387,151,360 B** Python peak RSS.
Every retained scientific result field agrees with the earlier complete-control
and selected-descent records, after excluding timings and peak-memory readings.
This reuses original proof/archive inputs read-only; no new category DB or
complete rank-11 table is retained.

These are publication-source qualification results, not independent approval
or a measured speedup. The conditional uniqueness argument, complete-category
acceptance and partial compatibility retain the separate scopes above.
Independent mathematical/implementation review and any maintained adoption
remain separate. No model experiment, remote job, larger sweep or campaign
restart is authorized by this delivery.
