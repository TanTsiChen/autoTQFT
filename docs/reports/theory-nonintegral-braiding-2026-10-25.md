# Two-channel braiding search and complete receiving

25 October 2026; receiving completed 26 October. This is a bounded experimental
method study with two complete verified N/F/R presentations, **not a new
category or maintained solver adoption**.
It changes no verifier, constructor, host, scheduler or downstream contract.

## Question and method

The preceding [generator study](theory-generator-braiding-2026-10-22.md)
completed no-supplied-R searches on integral representation examples. This
unit asks whether projective braid relations make the same question usable on
a nonintegral genuine-multiplicity input. The selected known A2 level-5 neutral
parent has rank 7, maximum multiplicity 2 and 9,360 exact F coordinates.

The [experiment](evidence/generator-braiding-2026-10-22/two_channel_search.jl)
receives only complete N/F with empty R. Its chosen generator `g=(1,4)` has
`g*g=(3,0)+(4,1)`, two scalar channels. With nonzero eigenvalues x,y, the braid
relation on every total summand of `g*g*g` constrains t=y/x. This is a necessary
consequence of braiding, not a new theorem; see
[EGNO, Proposition 8.1.10](https://math.mit.edu/~etingof/egnobookfinal.pdf).

N alone gives a tensor-generation sequence. Both hexagons force all R from
the generator pair, using fixed F inverses and one diagonal spectator copy.
There are no inverses of unknown R matrices. For each projective root, exact
univariate GCD intersects necessary hexagon equations in the remaining scale.
Only powers of the nonzero scale can be removed. Once at most one point remains,
the method returns it to the ordinary complete verifier; it does **not** claim
that unexamined spectator blocks, invertibility or either hexagon already hold.
All projective roots and all surviving scale roots are retained and exact
squarefree factor reconstruction checks that root extraction is complete.

This proposal uses the existing exact algebraic-number backend. A preliminary
small common-field attempt could not contain all F values: the field of a local
generator relation need not contain the full associator. That was a method
limitation, not invalid NF or absence of braiding. No external package or
maintained arithmetic owner was patched to hide it.

## Results and actual limits

The projective constraint is `(t-1)*(t^2+sqrt(2)*t+1)`. Its three branches reduce
to zero, one and one nonzero scale respectively. Thus two complete unverified
R tables are produced, each containing all 135 nonunit coordinates; the 13 unit
coordinates are fixed identities. A source replay reproduces exactly the same
tables and reduction witnesses. It takes 11.479 s from after Julia imports;
this is **not** a whole-process or whole-consumer speedup measurement.
The output stores R tables and necessary-equation witnesses, not repeated NF.

Only after generation, all 135 entries per candidate are compared exactly with
the retained original. One is its original braiding; the other is its opposite,
using whole inverse swapped R blocks, not entrywise reciprocals. These are known
objects. This identification does not replace fresh complete verification.

The public retained-proof consumer verifies all 820,288 NF pentagon coordinates
and retains a `PROVED` NF record in 515.145 s. The original 9,360 F values survive
a separate cold category read with subprocess creation forbidden. The first
dependent R check then spends 582.654 s completing only 127 of 759 coefficient
merges before hexagon evaluation: the reduced arithmetic proposal misses and
the general joint-field route reaches degree 64. Many already-contained values
take about 8.5 s each. Its same-polynomial cache is active; this is not a claim
that identical factorizations are all repeated.

The owner ended this initial known-control cost probe after approximately 18.5 minutes;
the foreground Python and native child are reaped. **Neither fresh A2 N/F/R
acceptance nor its adverse-R consumer completed.** No negative category verdict,
new timeout rule, implicit proof reuse or complete-category promotion was made
by that unfinished attempt. The completed follow-through below is separate.
[Issue #574](https://github.com/TanTsiChen/autoTQFT/issues/574) owns the practical
joint-field preparation gap. The actual mathematical source used at
`9cf315fa391f` is unchanged through accepted main `c2772c0d8`.

## Receiving with existing arithmetic coordinates — 26 October

The whole-path audit found an already qualified route in the retained
[Galois study](theory-search-campaign-review-2026-09-22.md#galois-transport-versus-unitarizability--2026-09-29):
explicit exact field coordinates can be supplied to the existing public
`verify_record` operation. The initial experiment had not forwarded them.
No new verifier, batch-witness protocol or automatic arithmetic selector is
needed to receive these candidates.

The [finite proposal replay](evidence/generator-braiding-2026-10-22/two_channel_coordinates.jl)
reuses the recorded four-level field tower under its original embedding.
Paired retained coefficients propose the coordinate mapping; the existing
coefficient owner checks faithful embeddings and every image. Galois transport
does not generally commute with complex conjugation. An initial proposal that
assumed this was refused by its consistency check before writing an output;
the corrected replay derives conjugation in the original embedded tower and
checks those images exactly. It covers all 766 distinct candidate values and
conjugates, with 873 stored coordinates, in 17.272 s after imports. This is a
research arithmetic proposal, not authority to accept a category. The retained
reference R is used only **after** no-supplied-R candidate generation.

The public consumer reopens the original complete NF record without rerunning
pentagons, binds every N/F coordinate of each candidate, and supplies the checked
coordinate proposal to ordinary fresh R verification. Both candidates are
`PROVED`: each checks both hexagons, all 18,720 predicates on 1,635 path-space
blocks. Replacing one admissible, nonzero self-braiding scalar with 2 is
`DISPROVED` by a right-hexagon equation, not by an input or arithmetic failure.
Both complete NFR records contain the original NF proof and supplied witness.
All records reopen unchanged; complete category export preserves every input
coordinate with subprocess creation forbidden.

The three actual R calls, retention and cold reads take **91.764 s**, after
coordinate generation and reusing the previously completed NF proof. This is
not a from-scratch NF/NFR time. Reported maximum resident set size is
2,119,958,528 bytes; it is not an aggregate simultaneous-process memory measure.
The [completed receiving result](evidence/generator-braiding-2026-10-22/two_channel_receiving.json)
is separate from the initial incomplete-attempt record.

A diagnostic direct-QQBar evaluation of the identical hexagon kernel also
checks all 18,720 predicates for both candidates, in 88.146 and 89.499 s after
loading. This diagnostic supplies no retained complete product by itself and
does not justify changing the default for other inputs. Prior qualification
in the Galois/campaign report establishes the contrasting case: common-field
arithmetic made a rank-15 matrix-encoded path practical where direct
QQBar contraction was still unfinished. Neither one rank, one block dimension
nor this example provides a universal routing threshold.

Thus #574 is an **unresolved default discovery-cost limitation**, not lack of
a usable exact-verification path for this input. The selected case is complete
using existing tools. The maintained verifier, execution and record owners
are unchanged; no core performance fix or universal speedup is claimed.

## Controls, replay and disposition

The [small controls](evidence/generator-braiding-2026-10-22/two_channel_test.jl)
pass 27 assertions plus two original/opposite comparison assertions. Fibonacci
and a non-orthogonal vertex rescaling each leave three necessary-equation
candidates: the native complete verifier accepts the two genuine braidings
and rejects the equal-eigenvalue R=1 candidate. Supplied answers, an unavailable
generator and singular F are refused by the method, not reported as no-category
theorems. The explicit negative shows why propagation and a singleton scale
must not bypass full verification.

The [receiving driver](evidence/generator-braiding-2026-10-22/two_channel_consumer.py)
separately passes its whole native/retention/cold-read path on matrix-encoded C2:
positive NF, positive dependent NFR and adverse NFR rejection, in 18.694 s.
Its corrected retained-directory packaging uses the existing category reader.
That small control does not substitute for the unfinished A2 receiving.

With a configured runtime, complete NF input and a fresh output path:

```sh
"$JULIA_BIN" --startup-file=no --project="$JULIA_VERIFY_PROJECT" \
  docs/reports/evidence/generator-braiding-2026-10-22/two_channel_search.jl \
  "$PWD" "$NF_INPUT" '1,4' "$CANDIDATES_OUTPUT"
"$JULIA_BIN" --startup-file=no --project="$JULIA_VERIFY_PROJECT" \
  docs/reports/evidence/generator-braiding-2026-10-22/two_channel_test.jl "$PWD"
```

The separate `two_channel_consumer.py NF_INPUT CANDIDATES_OUTPUT NEW_RECORD_ROOT`
checks complete NF and dependent R verification. Its optional
`--coefficient-coordinates COORDINATE_PROPOSAL` uses the existing public
mathematical input; `--fusion-parent ORIGINAL_NF_RECORD` reopens an already
complete, matching NF proof instead of repeating it. Without coordinates the
A2 path is still known-long; do not silently relaunch it as a quick test.
The finite coordinate helper takes `SOURCE_ROOT RETAINED_GALOIS_ROOT
ORIGINAL_SPEC CANDIDATES_OUTPUT NEW_COORDINATE_OUTPUT`; it does not launch a
new Galois or search study. The retained root contains the original paired
presentation, embedding report and coordinate proposal.
An optional held-out comparison takes reference N/R JSON and candidate JSON as
the second and third arguments to the Julia control script, after generation.

Retain the experimental source, [initial-attempt result](evidence/generator-braiding-2026-10-22/two_channel_result.json), original NF proof and necessary
input/output evidence. Reuse the existing frozen checkout and environment;
no source/environment copy or model invocation was created. The temporary
36-candidate expanded exploratory output has no independent proof authority.
Its selected necessary-equation information is represented in the retained
reduced result; it is not another database.

The actual consumer's small C2 positive/adverse/cold-read check and wrong-parent
admission control pass. Its one-shot calls take 49.839 s, versus the earlier
18.694 s batched small control; the one-shot public interface accepts the needed
optional witnesses, and this change makes no small-control performance claim.
The [consumer regression](evidence/generator-braiding-2026-10-22/two_channel_consumer_test.py)
retains this scope. Existing native witness controls check complete and partial
coordinates, false images, wrong embeddings, repeated values, conditional R,
genuine multiplicity and original-evidence reopening.

Conclude this bounded method/receiving unit for independent review. Further
#574 work needs a selected input lacking an adequate arithmetic proposal or a
measured whole-path improvement; do not repeatedly complete this known case or
add a family router. Preserve every equation, embedding and typed nonresult.
The agreed theory reconstruction remains closed. Broader #426/#555, original
#336 consumer receiving and other-session release decisions keep their own scope.

## Unused conjugation in field-equation consumers — 26 October

A subsequent finite #574 investigation on accepted main `c2d243cc7` reproduces
an unnecessary arithmetic extension. The hexagon caller and the complete
splitting-basis/triple-tree caller both use `_matrix_coefficient_image`, but
neither consumes its complex-conjugation map. The helper nevertheless adjoins
all conjugates, and the hexagon coverage test discards an otherwise sufficient
coordinate proposal if it omits them. In contrast, row-isometry and explicit
metric consumers genuinely need conjugation.

The complete control is a non-orthogonal vertex gauge of known Vec(C3):
`u(1,2)=theta`, all other vertex scalars one, where theta is the nonreal root
of `t^3-2` with positive imaginary part. In the existing convention,

```text
F(a,b,c) = u(a,b) u(a+b,c) / (u(b,c) u(a,b+c))
R(a,b) = u(a,b) / u(b,a).
```

Every coefficient lies in Q(theta), degree three. Adjoining its complex
conjugates enlarges the field to degree six. The original complete verifier
accepts the category but rebuilds that larger field even with sufficient
degree-three coordinates. The new public-consumer regression first fails on
that unwanted rediscovery, after successful mathematical verification.

The correction leaves one private coefficient-image owner. Its hexagon and
splitting-basis consumers select only their actual coefficients; the existing
row-isometry/metric behavior still includes conjugates. Every required image,
matrix determinant/inverse, complete basis identity and both hexagons remains
checked. A missing actual braiding value still selects joint-field construction;
a covered false image is not accepted. No public option, category format,
proof shortcut, persistent cache or family dispatch is added.

### Affected-path qualification

- `matrix_hexagon_test.jl`: 6,867 assertions pass, including the new cubic-field
  case, exact QQBar comparison, all 54 hexagon predicates, sufficient/false
  coordinate proposals, unchanged input maps and complete splitting bases.
  Existing genuine-multiplicity, non-orthogonal-gauge and wrong-R controls pass.
- `verify_scalar_progress_test.jl`: 43,059 assertions pass. Conjugate-dependent
  row-isometry, explicit image failures, complete counts and observer-failure
  behavior remain checked.
- The two affected Python native classes pass all 12 tests without skips in
  563.039 seconds, including complete D(A4) generic/splitting routes, partial
  coordinates, false witnesses, original NF binding and typed failures.
  Three further native property controls pass without skips in 87.444 seconds:
  a non-orthonormal compatible metric, genuine-multiplicity unitarity and
  symmetric classification, and a nonunitary Yang-Lee parent that remains a
  complete fusion category.
- The actual public dependent-R, retain and cold-export path preserves the
  original complete NF parent, all input/witness bytes and 54 predicates, with
  native subprocess creation forbidden during cold reading.

For that cubic control, a single before/after caller measurement is
21.341/18.424 seconds without supplied coordinates and 20.992/16.318 seconds
with them. The reduced field degree and removal of unnecessary rediscovery are
structural observations; these timings include launch/receiving costs and are
not a general speedup estimate or model-inference result.
The before/after order and concurrent development load were not controlled;
the measurements should not be read as an isolated performance benchmark.

The original A2 consumer is also rerun using its retained complete NF proof and
coordinate witness, without repeating NF solving or candidate generation.
Both original NFR candidates again prove all 18,720 hexagon predicates on
1,635 blocks; the same adverse R is disproved. Original-parent binding,
retention and complete cold exports pass. The three calls take 94.440 seconds
in this run versus the previously retained 91.764 seconds; no improvement for
that already-qualified supplied-coordinate path is established. Temporary
regression products are disposed after receiving; original research evidence
is unchanged.

The full A2 default-discovery problem remains open under #574. This repair
removes a demonstrated unnecessary requirement; it does not promise general
field-discovery efficiency, close #426 or reopen theory reconstruction.
