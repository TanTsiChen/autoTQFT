# Generator-side matrix braiding reconstruction

22 October 2026. This finite method study follows the bounded research
publication in #457. The independent publication is based on main
`2819c2b06`; it carries only this study and its scoped status/inventory/task
records. Its controls supply
explicit summand witnesses, with no dependency on unpublished F-propagation
experiments.
It changes no maintained completion/verifier, host, scheduler or downstream
interface. It does not restart research agents or undertake #344 P&D.

## Question and selection

Given complete exact N/F, can a method search only R blocks against tensor
generators and compute the remaining R instead of introducing every R entry
into one nonlinear system? This is a reusable completion-method question,
selected over another C5+10 sign sweep, partial rank-11 F-tail calculation or
prompt-only efficiency comparison. It needs no claim of a new category.

The previous selected-hexagon tool solved a few masked entries by elimination.
This experiment reconstructs the **whole R table** from generator-side data
by matrix composition, including genuine multiplicities. Finding compatible
seeds and supplying complete F remain separate problems.

## Mathematics and scope

The standard premises are braiding naturality and both hexagons; see
[EGNO, Tensor Categories, Section 8.1](https://math.mit.edu/~etingof/egnobookfinal.pdf).
The following is their fixed-basis reconstruction consequence, not a new
classification or novelty claim.

Fix the simple labels, associative fusion N, strict units, fusion bases and
complete coherent F over an exact field. Select generators G and a finite
sequence of summand witnesses `f in a tensor b`, with a and b already reached,
that reaches every simple label. Supply every matrix `R(c,g;d)` for all c and
g in G, including its zero entries. In the source-row convention used by the
existing hexagon tool, write the forward hexagon as

```text
L = R(c,a) F(a,c,b) R(c,b) = A D B,
A = F(c,a,b), B = F(a,b,c).
```

The ambient path matrices A and B are invertible. Thus `D = A^-1 L B^-1` is
forced. For each summand f of `a tensor b`, its diagonal block on a fixed
spectator copy is exactly `R(c,f;d)`. Induction along the supplied sequence
therefore determines at most one compatible R table. All channel and
multiplicity sums are retained; no inverse of a matrix is replaced by entry
reciprocals, an adjoint or an assumed orthonormal basis.

This is **determination conditional on existence**, not an existence test.
For arbitrary seeds D can have incompatible off-diagonal spectator entries,
different diagonal copies, singular recovered R or other failed hexagons.
The method deliberately returns an unverified candidate. It neither drops
those obligations nor claims its chosen matrix block proves them: the ordinary
complete verifier still checks the resulting N/F/R. Missing seeds/F, invalid
generation and singular required F matrices fail the method, not the fusion
ring. It cannot complete F, discover the seed, prove unitarity or modularity,
or decide literature identity.

## Implementation and actual consumer

The [method](evidence/generator-braiding-2026-10-22/method.py) is ordinary
experimental source using exact SymPy matrices. Its existing confined-method
entry reads partial JSON, uses the already available exact arithmetic helper,
and returns complete data to the unchanged intake. No constructor registration,
trusted acceptance shortcut, alternate protocol or new execution owner is added.

The [controls](evidence/generator-braiding-2026-10-22/controls.py) reuse the
previous known Rep(H27) construction. Their held-out R is computed separately
by the concrete vector-space flip on its representation splitting maps, not
by hexagon propagation. The reference is the known symmetric braiding; full
vector coordinates and exact change-of-basis equations are used, not a scalar
identity in multiplicity spaces. For the actual consumer, multiply by the
Z3 grading bicharacter `omega^(degree(a)*degree(b))`, with degree(X1)=1,
degree(X2)=2 and the invertibles in degree zero. Exact fusion-grade and both
bicharacter identities are checked. This gives a **nonsymmetric** braided
control, followed by a non-diagonal basis change. It is not a UMTC: nontrivial
degree-zero invertibles remain transparent. No new-object claim is made.

Results:

- Rank 11, maximum multiplicity 3: **26** supplied nonunit R coefficients
  determine all **132**, with complete F fixed at **2,408** coordinates.
  These are coordinate counts, not 26 unconstrained independent variables.
- Either noninvertible generator X1 or X2, spectator copy 1 or 3, gives every
  held-out value exactly. A non-diagonal vertex-basis transformation also agrees;
  a separate multiplicity-two Rep(A4) control agrees in its changed basis.
- Arithmetic reconstruction takes 0.122--0.156 s on the recorded controls.
  Actual confined completion/intake takes 0.799 s; complete native verification,
  retention and cold reading take 19.462 s. The entire positive/adverse driver
  takes 38.041 s with 115,392,512 B peak parent RSS; native-child peak is not
  separately measured. These timings are not a comparison with a general R
  solver and establish no whole-path speedup.
- The actual confined method receives only complete F and the 26 R seeds;
  no held-out R, original proof, group representations or constructor reaches
  it. Its full output passes independent native pentagon and both hexagon
  checks. Cold category-to-lattice reading preserves complete N/F/R with
  subprocess creation forbidden. Recorded-source reuse produces identical
  output without another verification or an identity operation.

Eight focused tests also cover missing explicit-zero seeds, extra seeds, missing
F, invalid/non-generating steps, noncommutative fusion and singular F. A separate
two-generator pointed control has `R(a,b) != R(b,a)` and checks every hexagon
in both orientations. A seed
countercontrol scales every selected A4 R block by two, preserving their
invertibility. Propagation still produces a full candidate, but ordinary exact
checks find 89/178 and 93/178 nonzero hexagon coordinates in its two orientations;
the independent native verifier accepts NF and rejects a concrete hexagon.
Thus invertible seeds and successful propagation are not acceptance evidence.

The [compact result](evidence/generator-braiding-2026-10-22/result.json)
retains actual counts, timings and native outcomes. The mathematical derivation
and method still require independent review before any maintained adoption;
the native consumer supplies independent acceptance of these candidates, not
independent review of an unrestricted algorithmic theorem. No full release
suite or live-model study is claimed. The initial study passed the common
development gate; the independent publication source reruns all eight focused
tests (3.280 s), the full consumer above, lifecycle and 83 registered
scientific-reference checks. The ordinary pre-push gate checks its final
publication head. None is an independent review of the new method.

## Replay, retention and endpoint

Using the existing configured environment, run locally:

```sh
PYTHONPATH="prototype:docs/reports/evidence/generator-braiding-2026-10-22" \
  "$AUTOTQFT_PYTHON" -B -m unittest -v controls
PYTHONPATH="prototype:docs/reports/evidence/generator-braiding-2026-10-22" \
  "$AUTOTQFT_PYTHON" -B docs/reports/evidence/generator-braiding-2026-10-22/controls.py --consumer
```

Retain these two experimental sources, this report and the small result in Git.
The existing known-control constructor is reused, not copied; each generation
step is explicitly supplied as test data and checked by the reconstruction.
Temporary partial input, method/reuse histories and the duplicate complete
proof are removed in `finally`/temporary-directory cleanup, including errors.
The consumer creates or modifies no original DB, stopped campaign, expanded
research chart, frozen checkout, environment or model session. The separate
publication checkout is retained only while review/receiving needs it; its
source remains recoverable from Git after checkout cleanup.

This concludes the bounded method question. P1-A/P1-R and the distinct
obligations tracked in issues #426 and #352 remain open.
The method is usable as ordinary experimental source; it is not installed as
an automatic braiding route. The next choice must assess actual research value
and dependencies, not automatically enlarge this known control or promise that
generator seeds exist for a desired UMTC. A complete F input remains required.

## No-supplied-R feasibility study — 23 October

After receiving main `1e3790a83b8`, the next finite question is **finding**
compatible seeds, rather than propagating supplied answers. This addresses a
missing step in the previous method; it is selected over another known-category
tail expansion, interpreter extension or prompt-only #426 experiment. The
study does not install a route or impose an agent research plan.

The experimental [seed search](evidence/generator-braiding-2026-10-22/seed_search.py)
composes existing exact arithmetic, generator reconstruction and hexagon terms.
It receives only N/F (omitted or empty R), introduces all generator-side R
coordinates as unknowns, and substitutes their forced polynomial extensions
into every forward hexagon. Fixed F inverses introduce no seed-dependent poles.
Exact polynomial solving produces candidates, not acceptance. Singular roots,
the other hexagon and F validity are still the complete verifier's obligations.
A positive-dimensional or unfinished solve is not a nonexistence conclusion.

On the known rank-four, multiplicity-two Rep(A4) control, nine unknown seeds
determine fifteen R coordinates. The 178 forward rows reduce to 68 distinct
nonzero polynomials. Exact elimination gives four candidate presentations in
5.164 s. In the recorded seed order, the solution is
`r0=r1=1`, `r2=r3=r4=r6*r7`, `r5=r8=0`, `r6^2=r7^2=1`.
No pre-existing R values enter that solve. These are four fixed-basis solutions,
not four proved inequivalent categories, new UMTCs or a novelty result.

Four focused tests check both complete hexagon orientations, the entire
solution set after a non-diagonal basis change, missing F, refusal of supplied
R answers and exact extension of a rational input field to the semion roots
`+i/-i`. The independent [consumer](evidence/generator-braiding-2026-10-22/seed_search_test.py)
proves complete N/F once and binds each of the four complete R verifications
to that same positive parent. All four N/F/R products pass the native verifier
and cold export, with subprocess creation forbidden during reading. Altering
one still-invertible R channel is independently rejected at a matrix hexagon.
The complete consumer takes 92.072 s, with 114,081,792 B peak parent RSS; native
child peak is not separately measured. This is not a whole-path speedup comparison.
The final combined selection passes all twelve new/existing controls in 23.489 s.
The bounded common development suite, lifecycle/reference checks and diff
checks pass; a full release suite and live-model research were not rerun.
An initial consumer draft omitted the required empty `R` object from canonical
NF input and was refused at intake. The driver now supplies `R: {}`; no core
schema or scientific acceptance rule was weakened to accommodate it.

A separate rank-eleven, multiplicity-three Rep(H27) probe constructs all 132
R expressions from 26 unknown seeds in 16.603 s. It forms 2,835 forward rows,
805 distinct polynomials, by 32.515 s. Its one-off 45-second exploratory limit
expires during Gröbner elimination, at 228,147,200 B peak parent RSS. This does
not prove infeasibility, absence of braidings or a verifier defect. It identifies
the unsolved stage; the arbitrary exploratory limit is not a production policy.
No original research pool or remote job was restarted.

The [compact result](evidence/generator-braiding-2026-10-22/seed-search-result.json)
retains the actual checks, equation counts and limits. Replay with the existing
configured environment and the earlier directory on `PYTHONPATH`:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v seed_search_test controls
"$AUTOTQFT_PYTHON" -B docs/reports/evidence/generator-braiding-2026-10-22/seed_search_test.py --consumer
"$AUTOTQFT_PYTHON" -B docs/reports/evidence/generator-braiding-2026-10-22/seed_search_test.py --scale-probe
```

The finite study closes at this capability/limit, not at a high-rank completion
claim. Retain the small research sources/result; temporary duplicate records
are removed on success or failure. No permanent known-category DB copy is added.
Independent review/publication remains pending. Before any larger solve,
compare useful exact constraint reductions or a different input against the
known-family value and cost; do not automatically enlarge this benchmark or
promote the experimental solver into the core. #426/#352 and downstream
receiving keep their existing scopes.

## Exact reduction and sparse solving review — 23 October

The follow-up reviewed the complete seed-search chain, rather than increasing
the previous time limit. An interrupted diagnostic located a concrete cost in
the initial implementation: conversion of the sparse 26-variable equations
to SymPy's recursive dense `Poly` representation, before the actual basis
algorithm. The earlier phrase "during Gröbner elimination" names the caller
stage, not evidence that the basis algorithm itself consumed that probe.
This experimental representation cost is tracked in
[#505](https://github.com/TanTsiChen/autoTQFT/issues/505); its closure does not
claim that rank-eleven completion is solved.

The experimental method now retains sparse polynomials through the existing
SymPy Gröbner and FGLM algorithms. Before that solve, exact RREF eliminates
available affine equations and substitutes their expressions into **every**
remaining equation. It repeats only when substitution exposes more linear rows.
All original seeds have a retained reconstruction map. Division uses nonzero
coefficient-field constants, never unknown values; no root branch is discarded.
No parallel solver, core interface, validity owner or automatic research route
is added. Finite-root extraction still uses the existing strict SymPy solver;
unsupported roots or unfinished solving remain nonresults.

On the same Rep(A4) N/F input, this reduces nine seed variables to seven and
68 equations to 38. A sequential before/after replay of the original
`7597b8948` method and the revised method takes 5.083 s and 2.814 s respectively.
The four complete R solution sets agree exactly, including zero coordinates.
This is one measured search-stage comparison, not a whole research/verifier
speedup or evidence of novelty. The earlier raw result remains unchanged.

The rank-eleven case does **not** admit that affine reduction. Its 805 sparse
equations contain 5,809 monomials with maximum degree six; the maximum
degrees of individual equations are two through six. Ordering monomials by
decreasing total degree and row-reducing the full coefficient matrix gives
rank 692 and **zero** rows of degree at most one (diagnostic total 31.890 s).
Thus even constant linear combinations do not expose an affine constraint.
This does not rule out nonlinear ideal consequences or other mathematics.
The sparse Gröbner probe still stops at its original 45-second limit after
equation formation at 30.168 s and affine inspection at 30.565 s; peak parent
RSS is 240,828,416 B. No rank-eleven root or completion has been obtained.

Five added exact controls compare original and reduced ideals, test newly
linear constraints, inconsistency, full determination, free variables,
algebraic coefficients and both branches of a zero product. A 32-variable
control forbids dense polynomial conversion during affine elimination.
The first combined seventeen tests pass in 20.109 s. Additional caller controls
exercise finite, free, affine-inconsistent and nonlinear-inconsistent systems,
and preserve unsupported root extraction as an error, not a false refutation.
The final combined nineteen tests pass in 24.710 s.

The actual revised consumer verifies N/F once, then all four complete R results
against that exact parent. Each passes both native matrix hexagons on 94
path-space blocks; all four cold exports preserve complete N/F/R with subprocess
creation forbidden. An altered invertible R channel is rejected at
`matrix hexR (1p,3,3,1) entry (1,1)`. The whole consumer takes 86.203 s with
111,624,192 B peak parent RSS; this separate run is not a controlled speedup of
verification. Temporary duplicate proofs are removed. The common development
suite passes. No complete release suite, live-agent experiment or new remote
job ran, and `prototype`, `integrations` and `harness` remain identical to the
received main. This is the author's self-review, not independent approval.

The finite endpoint remains method review and measured limits, not resolving
the known rank-eleven family. Do not start a longer solve automatically or
install this experimental source into the maintained core. A next scientific
choice needs a substantive new input or a justified nonlinear reduction;
independent review/publication and the existing #426/#352 duties are separate.

## Isolated seed-study publication — 23 October

This follow-up is isolated from the accumulated theory branch on received main
`1e3790a83`. The first publication commit `7597b8948` retains the original
seed-search source for the before/after comparison; the second carries the
exact reduction and sparse-solving correction. The final mathematical source
and controls match the locally qualified correction. No maintained core,
adapter, runtime, scheduler, interpretation contract or existing DB changes.

On this publication checkout, the original twelve controls pass in 22.833 s
and the corrected nineteen controls pass in 22.245 s. The corrected actual
consumer passes again in 88.135 s (search 2.875 s, peak parent RSS 111,935,488 B):
one complete N/F proof, four complete R proofs bound to it, exact cold exports
with subprocess creation forbidden, and the adverse matrix-hexagon rejection.
Temporary duplicate proof records are removed. These are repeatability checks,
not independent review or a controlled whole-path performance comparison.
The common development gate, 83 registered reference checks, lifecycle, changed
documentation links/stale paths and outbound privacy review pass. The ordinary
push hook checks the final committed head separately. No longer rank-eleven
solve, full release suite, new model session or remote computation was run.
Review and merge remain separate; #505 closes only the representation defect,
not the unsolved rank-eleven case or the broader #426/#352 work.

## Number-field solving correction — 23 October

Independent review of PR #506 found [#509](https://github.com/TanTsiChen/autoTQFT/issues/509):
the existing gauged C3 input, represented with matrix coordinates over Q(i),
passes the complete verifier but the experimental seed search raises
`NotInvertible: zero divisor` during FGLM. The caller uses SymPy 1.14's
domain coefficients; its FGLM pivot test compares an algebraic-field element
with Python `0`, which does not recognize that domain's zero. A small
two-variable cubic control reproduces the rational/algebraic-field difference.
This is a seed-solving failure, not a false category rejection or a defect in
the unchanged complete verifier.

Tracing the whole path found an adjacent boundary: bypassing only FGLM reaches
root extraction, but opaque `AlgebraicNumber` coefficients can leave `re`/`im`
expressions that the subsequent exact common-field construction cannot accept.
The correction therefore uses existing sparse lexicographic solving directly
for algebraic coefficient fields, while retaining the tested rational
grevlex/FGLM path. One exact expression conversion exposes embedded coefficients
both in the root equations and in the original-variable reconstruction map.
It performs no numerical approximation and preserves the selected embedding.
Strict root extraction, all equations, the full original-variable lift and
the final complete verification remain required. Unsupported roots still raise
a nonresult; they are not converted to an empty solution set or nonexistence.
No external package is patched, no algorithm is privately copied, and no
version lock or second acceptance path is added. The algebraic-field lex route
is not claimed to be efficient for every larger system.

The prior nineteen tests included algebraic affine reduction and a rational
input extending to semion roots, but lacked this end-to-end gauged-field input.
Rep(A4) itself also uses an algebraic field: its earlier successful pivot
pattern did not qualify FGLM for all algebraic inputs. Five added controls
cover the actual C3 search, changed generators, a conjugate coefficient
embedding, unsupported field root extraction, and exact equation/lift
conversion for real and complex coefficients. All **24** focused tests pass
in 17.891 s. An inspection of the nearby maintained and experimental solving
paths found no other direct FGLM caller needing this correction.

The actual gauged C3 consumer starts from complete N/F with no supplied R.
It obtains nine forward candidates in 0.148 s; complete native verification
accepts exactly three and rejects the other six at the reverse hexagon.
All three positives bind to the same verified N/F parent, check both hexagons
on 27 path-space blocks and cold-export the identical complete N/F/R while
subprocess creation is forbidden. The original known braiding is retained.
Total consumer time is 164.354 s, with 94,453,760 B peak parent RSS. These are
known-category controls, not nine complete categories or a novelty claim.

The A4 consumer also passes after the correction: four full R proofs, each
with 94 hexagon path-space blocks, exact cold exports and the unchanged
corrupted-invertible-R rejection. Its total time is 89.263 s (search 2.907 s;
99,827,712 B peak parent RSS). A separate sequential comparison with reviewed
source `bbed21d4e` gives exactly the same complete four-candidate set; search
times are 3.011 s and 2.946 s. The lex basis now has seven elements instead of
the earlier grevlex basis's ten. The native consumers ran concurrently; these
observations do not establish a controlled whole-path speedup, and native
child peak memory was not separately measured.

Replay using the earlier `PYTHONPATH` and configured native environment:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v seed_search_test controls
"$AUTOTQFT_PYTHON" -B docs/reports/evidence/generator-braiding-2026-10-22/seed_search_test.py --field-consumer
"$AUTOTQFT_PYTHON" -B docs/reports/evidence/generator-braiding-2026-10-22/seed_search_test.py --consumer
```

Temporary proofs are removed on success or failure; the earlier recorded
result and original DBs are unchanged. This correction remains confined to
experimental source and its checks. It does not extend the rank-eleven solve,
adopt the method into the core, launch a new agent or remote job, or qualify a
release. Independent review of the corrected head and merge remain separate.

## Two-hexagon preparation and generator-pair reconstruction -- 24 October

This local follow-through starts from received main `5c94e0383`, where #506
and its #505/#509 corrections are merged. It investigates necessary structure
before nonlinear solving, rather than extending the unfinished rank-eleven
basis calculation. The source remains experimental; maintained acceptance,
execution, category records and downstream contracts are unchanged.

The isolated review branch is assembled on published main `51cd206f3`, which
also includes the separately owned numerical #504/#508 changes. Mathematical
source and tests match the qualified local unit `9222f6593`; unrelated local
history and the session checkpoint are not included. Focused and actual
consumer checks are repeated on the assembled source before review publication.

### Fixed-F polynomial second hexagon

With the preceding source-row conventions, put `C=F(a,c,b)`,
`S=R(a,c)` and `T=R(b,c)` on their full path spaces. The inverse-braiding
hexagon is `S^-1 C T^-1 = A D^-1 B`, where `D` is spectator-diagonal
`R(f,c)`. Inverting that equality and multiplying by the fixed associators
gives

```text
B T C^-1 S A - D = 0.
```

This is the ordinary second hexagon, not a new theorem; see
[EGNO, Section 8.1](https://math.mit.edu/~etingof/egnobookfinal.pdf).
The implementation inverts only supplied F. For invertible braiding the two
matrix equalities are equivalent. For arbitrary candidate R, the polynomial
equality is necessary but does not establish invertibility. Every spectator
copy and off-diagonal entry is included, with no determinant division,
entrywise inverse, transpose or unitarity assumption.

The seed search now imposes both hexagons before solving. Unknowns live in a
sparse polynomial ring, instead of repeatedly normalizing rational functions.
Fixed F inverses are computed in the coefficient field and embedded back;
nonconstant entries cannot be converted to that field. Affine elimination,
algebraic-field sparse lex, strict root extraction and complete independent
verification retain their existing duties. Incomplete/unsupported solving
remains a nonresult. The experimental statuses now name hexagon constraints,
not forward-only equations; this is not a production protocol migration.

### A smaller supplied seed, not a default smaller polynomial search

The same second hexagon propagates the *first* argument from `R(g,h)` for
generator pairs. The existing first-hexagon construction then propagates the
second argument. This determines at most one compatible complete R from
generator-pair data with complete F fixed; it neither finds those data nor
certifies compatibility. The existing confined method explicitly selects
`seed_scope="pairs"` for this input. Its ordinary side-seed operation remains
available. One exact coefficient/unit lookup and the same tensor composition
serve both methods and the search; there is no new framework tool or registry.

For the known rank-11/multiplicity-3 control, **9 supplied coordinates** now
reconstruct all **132 R coordinates**, rather than supplying 26 side entries.
Either generator, spectator copies 1/3 and a nonsymmetric, non-diagonal basis
agree exactly with the independently constructed held-out R. The actual
confined 9-entry input produces complete N/F/R, passes the unchanged native
verifier, cold-exports identical data, and reuses recorded method source and
inputs without another verification. The incompatible-seed control is rejected.
The final consumer takes 36.902 s in total: 0.860 s confined completion and
18.427 s verification/cold reading, with 113,704,960 B peak parent RSS. Native
child peak memory is not separately measured.

**This smaller supplied seed is not adopted as the default search
parameterization.** Substituting every side entry by its pair-seed polynomial
raises degrees. The exploratory rank-eleven preparation did not finish in its
40-second bound, and a non-diagonal A4 solve stalled in basis computation and
was stopped. These are unresolved cost observations, not nonexistence or a
universal complexity comparison. The attempted parameterization is obtained
by using generator-pair keys and `reconstruct_from_pairs` at both reconstruction
calls; it is not retained as another solver mode. Ordinary search keeps side
variables. No larger solve follows automatically.

### Actual consumers, limits and next decision

- Gauged C3 now yields **3 candidates instead of 9**, preserving exactly the
  earlier three complete braidings. All three pass original-NF binding,
  native verification and cold export, including the original known R. The
  complete consumer takes 58.998 s; it no longer submits six forward-only
  false candidates to native verification. This is not a controlled ratio
  against the earlier 164.354-second run.
- A4 retains all **4 complete braidings**, including its non-diagonal-basis
  control. Full native/cold/adverse receiving passes in 78.748 s. These four
  presentations are not claimed inequivalent, novel or modular.
- The final **30 focused tests** pass in 22.170 s. They compare the entire
  polynomial block identity with independent inverse-braiding contractions
  on arbitrary noncoherent but invertible matrices, not only positive zero
  residuals. They also cover singular R without inversion, unknown-dependent
  F refusal, exact embeddings, strict root failures and both supplied-seed
  modes. The final pair consumer was repeated after sharing unit lookups;
  unchanged search outputs retain the preceding native checks.
- Rank-eleven preparation retains 26 variables and adds the full reverse
  constraints. It supplies no new affine elimination or completed solve.
  The bounded preparation check deliberately stops before basis computation.
  A sequential comparison loads both mathematical sources from received main
  `5c94e0383` and compares them with this source on the same exact N/F input:
  preparation takes **31.472 s before and 9.613 s after**. All 805 original
  monic polynomials occur among the 1,723 combined constraints. The comparison
  intercepts the basis call in each arm; neither performs nonlinear solving.
  This shows reduced preparation overhead for this input, not a complete-solve
  speedup or a general complexity bound.

The bounded common development gate, source-lifecycle inventory, task-ledger
validation and whitespace checks pass. The full release/theory regression
battery and live-agent validation were not rerun for this experimental unit.

Reproduce the new actual method consumer with the existing qualified environment:

```sh
PYTHONPATH=prototype:docs/reports/evidence/generator-braiding-2026-10-22 \
  "$AUTOTQFT_PYTHON" -B -m unittest seed_search_test controls
PYTHONPATH=prototype \
  "$AUTOTQFT_PYTHON" -B docs/reports/evidence/generator-braiding-2026-10-22/controls.py --pair-consumer
```

The two seed-search consumer commands above remain valid. No live model,
remote job, new category, general completion algorithm or trusted shortcut is
claimed. One deterministic caller executed the decided reconstruction, field
search and A4 consumer stages; no model decision was inserted between them.
This is useful caller evidence, **not closure of #426** or proof of model-token
savings. Temporary inputs, method histories and test proofs are removed by
their existing owners; original DBs and historical receipts are unchanged.
#352's remaining historical disposition, author-side #430, independent review
and publication, and joint release acceptance remain separate. Reassess the
next substantive capability question instead of automatically extending the
known rank-eleven elimination or expanding this method into a core solver.

### Bounded continuation decision — 25 October

After receiving main `9cf315fa391f`, a preparation-only Rep(H27) probe tested
one possible next reduction. The 17 one-dimensional seed channels must be
nonzero in a braiding. Cancelling only their common monomial factors changes
24 equations; multiplying every reduced polynomial by its cancelled factor
recovers the original exactly. The unique equation count falls from 1,723 to
1,699, but all 26 variables remain and there are no affine-elimination rounds.
The recorded complete probe takes 11.543 s; no ideal solver or native verifier
is invoked. This is equivalence only on the stated nonzero-channel domain,
not unrestricted ideal equivalence or a completed braiding calculation.

Do not adopt this reduction or launch a longer solve on that evidence. It shows
no demonstrated useful whole-path benefit; no maintained implementation or
experimental solver mode is added. The known control does not become another
required research campaign. #426, selected #352 duties and the next justified
scientific capability question retain their separate completion criteria.

### Scalar relations before matrix solving — 25 October

The next selected question is not another factor cancellation or a longer
unstructured solve: use necessarily nonzero one-dimensional R blocks to remove
dependent unknowns. The new [experimental reduction](evidence/generator-braiding-2026-10-22/scalar_reduction.py)
uses ordinary exact arithmetic, existing equation preparation/reconstruction
and affine elimination. Equation preparation is now directly callable through
`seed_search.prepare`; it no longer needs an intercepted solver to expose its
mathematical output. The ordinary ideal-search method remains unchanged in
scope. No maintained constructor, solver registry or acceptance path is added.

For nonzero scalar variables, a binomial `a*x^u+b*x^v=0` gives
`x^(u-v)=-b/a`. An exponent +1 or -1 determines that coordinate uniquely as a
Laurent monomial in the others. Compose these substitutions and keep the exact
lift. Clear only monomial factors in coordinates known nonzero; never divide
by an individual entry of a higher-dimensional matrix. This is elementary
Laurent-binomial algebra, not a new theorem; see
[Eisenbud–Sturmfels, *Binomial Ideals*, Section 2](https://eisenbud.github.io/papers/pdfs/1996-002.pdf).
This implementation does not implement their general ideal classification.

The initial mixed-system implementation repeatedly expanded every matrix
polynomial at each scalar pivot. A changed-basis control exposed that cost and
was stopped before verification. The final implementation composes pivots on
the scalar subsystem, then substitutes into the **entire original system once**.
New scalar constraints obtained from mixed equations are still retained.
Normalization computes one exact reciprocal per polynomial, not one per term.
No external library is patched. The nonzero-domain lift and original scalar
equations are checked exactly; finite adverse controls also compare solutions
before and after substitution.

On the known rank-11, multiplicity-three Rep(H27) input, with complete N/F but
**no supplied R**, 26 seed coordinates include 17 nonzero scalar channels.
Fourteen scalar coordinates are eliminated. The three remaining scalar
coordinates satisfy equal-cube relations checked in the actual equations.
All nine primitive-cube-root ratio branches are substituted into every pure
scalar equation. Exact univariate GCDs, checked Bézout identities, divisibility
and complete linear factor reconstruction give 27 scalar points. Substituting
each point into every original equation leaves nine matrix variables; existing
affine elimination solves them with no unknown or residual left. No general
multivariate R-ideal solve is invoked. Missing ratio relations, a remaining
positive-dimensional branch, unsplit roots or nonlinear matrix work explicitly
decline this method; none becomes category nonexistence.

The [actual consumers](evidence/generator-braiding-2026-10-22/scalar_reduction_test.py)
cover both original coordinates with generator X1/copy 1 and a non-diagonal
vertex-basis change with generator X2/copy 3:

| Complete selected call | Original basis | Changed basis |
| --- | ---: | ---: |
| Original distinct necessary polynomials | 1,723 | 2,197 |
| Complete candidate presentations | 27 | 27 |
| Search/assembly elapsed | 42.708 s | 571.648 s |
| Whole consumer, including proofs and cold reads | 102.683 s | 639.017 s |
| Peak parent RSS | 267,255,808 B | 1,312,489,472 B |

These are qualification observations, not a controlled speedup ratio or
general cost bound. The focused regression suite ran alongside part of the
changed-basis call; native-child peak is not separately measured. This denser
consumer is now a known approximately eleven-minute workload, not a mandatory
per-edit test or a reason to launch a still larger known-category study.

For **each basis**, all 27 complete presentations, each with 2,408 F and 132 R
entries, pass the independent native verifier. The original NF is proved once;
each R proof is bound to that exact NF. Actual progress completes 64,881
pentagon predicates once and 5,670 two-orientation hexagon predicates for each
R. Each original record cold-exports identical complete N/F/R with subprocess
creation forbidden. Both independently constructed symmetric and nonsymmetric
references occur in the returned set. Doubling one nonzero scalar R produces
a hexagon `DISPROVED` in both bases. No identity, unitarity or modularity
conclusion is inferred from these checks.

All **44 focused controls** pass, including 14 new tests for nonzero lifts,
matrix zeros, all-scalar/zero-variable cases, mixed equations becoming scalar
constraints, algebraic coefficients, complete root branches and unresolved
cases. Earlier search/reconstruction controls retain their entire solution
sets. Local launch mistakes (a wrong runtime variable and, on a later check,
a relative project path) correctly returned `UNRESOLVED`. Reusing the qualified
absolute environment corrected them; they are not mathematical refutations.
The final foreground consumer explicitly uses the existing `new_session=False`
for single and batch verification. Its repeated original-basis consumer passes
all 27 positive/cold and adverse checks in 110.071 s; the unchanged changed-basis
mathematics is not rerun for that caller option. No verifier implementation is
changed by this experiment.
The bounded common development gate, lifecycle inventory, ledger and incremental
privacy checks pass. No full release battery or live-model trial is claimed.

Replay with the configured exact runtime:

```sh
PYTHONPATH=prototype:docs/reports/evidence/generator-braiding-2026-10-22 \
  "$AUTOTQFT_PYTHON" -B -m unittest scalar_reduction_test seed_search_test controls
PYTHONPATH=prototype:docs/reports/evidence/generator-braiding-2026-10-22 \
  "$AUTOTQFT_PYTHON" -B docs/reports/evidence/generator-braiding-2026-10-22/scalar_reduction_test.py --consumer
PYTHONPATH=prototype:docs/reports/evidence/generator-braiding-2026-10-22 \
  "$AUTOTQFT_PYTHON" -B docs/reports/evidence/generator-braiding-2026-10-22/scalar_reduction_test.py --changed-basis-consumer
```

The public sources/report and compact local qualification outputs are retained;
temporary proof copies are removed by the existing temporary-directory owner,
including exceptional exit. No original DB, stopped pool, shared host or other
session changes. The unit ends here: **27 fixed-basis
presentations are not 27 inequivalent or new categories, UMTCs, or a general
completion/classification algorithm.** The useful result is a completed
nonzero-scalar/affine-matrix method case where earlier work stopped at seed
constraints. Independent method review and any future trusted adoption are
separate; neither another known-case expansion nor a new core route follows
automatically. Remaining #426, #352 and joint-release duties keep their scope.

The final local review adds an independent small-system algebraic control:
adjoin `x_i*u_i=1` for every declared nonzero coordinate and compare the
original polynomial ideal with the reduced equations plus their full lift.
The ordinary Gröbner calculation does not reuse the experimental substitution
or monomial normalization. All eighteen selected systems over the rationals
and an exact quadratic field agree, including free coordinates, matrix zeros,
inconsistent constraints and fully eliminated scalar systems. Two further
controls preserve the surviving ratio branches when another branch is
inconsistent, and retain a repeated nonzero root without retaining the excluded
zero root. The complete focused selection now passes **47 tests in 23.841 s**.
These controls strengthen the stated nonzero-domain qualification; they are
not a general algorithm proof or an independent human review. No algorithm,
native verifier or scientific input changed, so the earlier complete-category
consumers remain applicable and were not rerun.

Separated publication replay on shared base `9cf315fa391f` preserves the exact
method/test source bytes from local `bd022a0c0`/`2eb98b4d6`, without the separate
foreground CLI repair or unrelated coordination/storage work. All 47 focused
tests pass again in 23.609 s. The original-basis complete consumer is also
rerun: 27 native `PROVED` presentations, all original-NF-bound cold exports,
both known references and the adverse `DISPROVED` control pass. Search takes
45.497 s and the whole consumer 111.165 s; observed parent RSS is 281,804,800 B.
Temporary duplicate proofs are removed. This is receiving qualification, not
a speedup measurement; the unchanged eleven-minute changed-basis evidence
retains its original source and is not repeated for the publication split.
