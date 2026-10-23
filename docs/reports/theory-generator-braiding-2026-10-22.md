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
