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
