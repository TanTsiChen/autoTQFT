# Two-channel braiding search and complete receiving

25 October 2026; receiving completed 26 October. This is a bounded experimental
method study with two complete verified N/F/R presentations, **not a new
category or maintained solver adoption**.
The original method study changes no maintained verifier, constructor, host,
scheduler or downstream contract. The later bounded verifier follow-through
is reported separately below.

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

At this earlier checkpoint the full A2 default-discovery problem remained open
under #574. The conjugation repair
removes a demonstrated unnecessary requirement; it does not promise general
field-discovery efficiency, close #426 or reopen theory reconstruction.

## Default joint-field receiving — 26 October

The next bounded #574 unit targets the actual no-coordinate caller, not another
classification of this known category. On base `0aeae8bae`, the first candidate
still has no verdict after a 300-second diagnostic window: only 86/749 merges
have returned, at degree 64, before either hexagon. The bounded observation is
`UNRESOLVED`, not a mathematical negative or a new runtime deadline policy.
The earlier 18.5-minute incomplete run used the pre-#590 alphabet, so its timing
is historical context, not an identical-source before/after ratio.

The single existing `CoefficientFields` owner now tries its qualified exact
coordinate recognizer before an **uncached** factorization. It maintains the
short extension-product basis: if B is a Q-basis of K and beta has degree d
over K, the products B*beta^j for 0<=j<d form a Q-basis of K(beta). Every hit
requires exact embedded equality; a miss keeps the original factorization and
extension. Existing same-polynomial reuse still takes precedence. The numeric
basis, LLL proposal and precision ladder never prove nonmembership.

The existing `keep_relative` selection also retains the last general relative
extension when its absolute presentation would require reduction. Already
suitable absolute presentations stay unchanged, including their read-only
parallel arithmetic; Hecke relative arithmetic retains its existing serial
safety boundary. Transport uses the same exact field isomorphism. Its primitive-power
images are computed once, then rational-linear combinations transport each
coefficient. Faithfulness and every original input image remain checked.
No new public selector, family route, equation shortcut, persistent cache,
source lock, record format or shared-runtime responsibility is introduced.

This combination is necessary for the measured result. A primitive-power
recognizer missed expensively and was rejected. Short-basis recognition alone
reached all merges but then stalled in absolute-field simplification; repeated
per-coefficient homomorphism evaluation was also too costly. Those unfinished
diagnostics produced no category verdict and are not presented as speedups.

The unchanged [complete receiving driver](evidence/generator-braiding-2026-10-22/two_channel_consumer.py),
using the original NF proof **without supplied coordinates**, now completes:

| Call | Outcome | Elapsed through retention |
| --- | --- | --- |
| Original generated braiding | PROVED; all 18,720 hexagon predicates | 271.546 s |
| Opposite generated braiding | PROVED; all 18,720 hexagon predicates | 269.560 s |
| Correctly shaped nonzero wrong R | DISPROVED by a hexagon | 205.076 s |

The [complete receipt](evidence/generator-braiding-2026-10-22/two_channel_default_receiving.json)
covers all four retained records, original-parent binding, unchanged complete
input and cold export with subprocess creation forbidden. Total elapsed time is
746.434 seconds, excluding the previously proved NF and candidate generation.
The first preparation completes 749 merges in about 115 seconds: 745 exact
recognition hits and four genuine extensions. Final linear transport takes
21.715 seconds; its 756 actual coefficient images replay in 0.419 seconds.
Field inverses remain expensive. The already-qualified supplied-coordinate
route is still substantially faster; this is not a claim that discovery now
matches an explicit arithmetic proposal or is uniformly efficient.

A contrasting complete Rep(Aff1(F7)) call has rank 7, multiplicity 5, 1,776 F
and 66 nonunit R entries. On the same input and environment, original-source
and trial verification/retention/cold export take 22.323 and 22.842 seconds.
Both check all 75,511 pentagon and 3,986 hexagon predicates and retain their
actual executed source. This establishes no speedup for that input. These are
single local caller observations under concurrent development load, not an
isolated benchmark or a universal performance claim.

Further adverse qualification found a precision-boundary defect before
publication: a legal coefficient `10^300 + sqrt(2)` could make a low-precision
LLL proposal throw instead of falling back. Basis/target rounding uncertainty
now returns a recognition miss; higher feasible precisions and exact
factorization remain available. The original LLL fallback uses the same
rounding precondition, so impossible precisions are skipped there too. Actual
implementation errors still propagate. Exact controls include both `10^300`
and `10^3000`, true extensions, nonreal cubic conjugates, wrong embeddings,
coordinate round trips, observer failures and unchanged source inputs.

After the rounding correction and suitable-absolute-presentation control,
43,097 progress/arithmetic assertions and all 6,867 matrix assertions pass,
including a four-thread matrix-suite run. Three public native
parent/witness/genuine-multiplicity tests pass on the final implementation in
220.591 seconds without skips. The measured three-call receipt above precedes
the rounding-miss correction and suitable-absolute-presentation refinement;
its successful A2 arithmetic path is unchanged. A separate actual receiving after
the rounding correction proves the same complete candidate and cold exports
in 264.732 seconds. The final presentation-selection implementation repeats
that complete public caller in 270.618 seconds: all 18,720 hexagon predicates,
the original NF/input, empty supplied-witness set and native-forbidden cold
exports pass. No new category, identity, novelty, model-cost
improvement or release-wide acceptance follows from these checks. Independent
review/publication remain separate; this does not reopen theory reconstruction
or extend the concluded known-category search.

Shared main `b79221b842895ea486832ab97d0d06d890774ec8` is received before
publication. Its #577 numerical-follow-up delivery changes no theory
mathematics, verification, evidence or native backend source. The accepted
main ledger prefix and all four local theory events are preserved; this
theory increment neither modifies nor qualifies the numerical delivery.

## Qualification repair — 27 October

The two independent [PR #602](https://github.com/TanTsiChen/autoTQFT/pull/602)
reviews identify the same real [#603](https://github.com/TanTsiChen/autoTQFT/issues/603)
regression: the existing exact-core gate assumed that contained seventh roots
always pass through factorization. Exact recognition changes its
factorization/reuse/selection counts from 3/3/6 to 1/0/1. Its injected mismatched
minimal polynomial also stops reaching factor selection. The original gate
fails as reported; the earlier focused suites and common publication gate did
not qualify this affected test. Omitting that check was a qualification gap.

The public value routes compute aligned minimal polynomials themselves. The
private ordered helper reuses that work; its polynomial list is not an external
arithmetic witness. Recognition still checks the exact original algebraic
value. Supplied polynomial, embedding and coordinate proposals have a separate
public checking boundary. No incorrect category verdict was demonstrated by
the old private-helper negative case. Restoring an artificial factorization or
adding repeated polynomial validation would confuse these responsibilities.

The existing gate now tests them separately:

- **Recognition:** the public seventh-root/extension call checks exact images,
  altered-coordinate rejection, descriptor replay and observer independence.
- **Fallback and cache lifetime:** four conjugates of one shifted quartic occur
  on both sides of a genuine degree-4 to degree-8 extension. Their exact
  translation by `2^2200` exceeds the bounded recognition precision, exercising
  actual factorization, reuse and invalidation without mocks, route switches,
  duplicate inputs or false minimal polynomials. Every image is checked.
- **Untrusted witnesses:** the public explicit-field constructor rejects wrong
  polynomials, roots, base embeddings and coordinates; the factor-selection
  owner separately rejects a factor set without the requested embedded value.

These three groups pass 28, 22 and 6 assertions. The fallback group takes about
four seconds. A separate in-memory fault injection removes only cache clearing:
the unchanged new fallback test detects stale-field reuse (three failures and
four errors); the actual source passes. Committed implementation bytes are not
mutated by that probe. The unmodified `prototype/jl/gate_test.jl` invocation and
`scripts/check_environment.py theory` both pass after the repair. Production
mathematical behavior is unchanged; the only production-source edit is a
comment clarifying the internal-work versus supplied-witness boundary.

The broader `--theory` run also found a distinct, pre-existing qualification
defect, [#604](https://github.com/TanTsiChen/autoTQFT/issues/604). The constructed
witness consumer compared a resolved proof path with its unresolved temporary
alias. On macOS this fails all six NF/NFR and omitted/null/supplied-witness cases
despite successful proof and input reading. A separate actual-native run with
the original `b79221b84` batch sources reproduces the same assertion; the Python
consumer and receiving owners are unchanged. The fixture now compares the
expected resolved path, consistent with the adjacent receiving tests. No
receiver, temporary-directory policy or category behavior changes.

The presented-consumer rerun passes 39 tests, including all six repaired witness
cases, with one explicitly optional native control skipped. All 91 core, batch,
CLI and property tests pass without skips. The next selection exposes another pre-existing
fixture defect, [#605](https://github.com/TanTsiChen/autoTQFT/issues/605): the method
revision test injects a wrong proof into an obsolete `capture_process` call.
Its scalar example now returns through `CategoryVerificationSession`, so the
injection never happens and ordinary verification correctly returns positive.
The original base test reproduces this failure against unchanged Python owners.

The test now injects the original wrong-input record at `_LineWorker.request`,
following the existing core request-binding control, and asserts that the
injection actually occurs. The existing owner rejects the mismatched request;
Worker still reports `unresolved` without a retained verdict. The whole method
revision and direct core binding controls pass in 2.890 seconds. Neither the
production transport nor Worker acquires another validation layer.

After that fixture repair, all 41 selected Worker/method tests pass in 97.432
seconds without skips. All 101 parallel-verifier assertions and the combined
`development_push_scientific_kernel.jl` selection (matrix equivalence, the
repaired gate and complete C4 controls) pass. This completes every component
selected by `--theory`: the unchanged passing prefix from the preceding run is
reused, and the affected Worker/method block plus remaining native commands are
taken directly from the existing shell selection. It is not reported as a new
uninterrupted full-suite invocation; both earlier failed runs remain recorded.

Prior A2 scientific evidence remains at its actual producing source; no completed
record is reminted and no new A2 research or live-agent trial is started for these
qualification changes. The common publication gate runs on the final outbound
commit. Independent review, authorized merge and full release qualification
remain separate from this repair and its affected-domain testing.

## Reviewed integration — 27 October

Both independent re-reviews accept `9c95b12308b7544932c62c9be0793528133d730c`
within their declared scopes:
[first re-review](https://github.com/TanTsiChen/autoTQFT/pull/602#issuecomment-6434379533)
and [second re-review](https://github.com/TanTsiChen/autoTQFT/pull/602#issuecomment-6434430270).
A subsequent owner boundary review passes 85 additional arithmetic controls,
the three affected receiving/request-binding tests and the original exact-core
gate. Misleading recognition hints, missing or changed input coordinates,
reversed input order and relative/absolute arithmetic retain their respective
checking and serial-safety boundaries. No new actionable defect is found.

For the user-authorized merge, accepted main
`35588fb7c9c59cda1b31b37f1dda01be23102bca` is integrated without changing the
reviewed theory mathematical/test/evidence bytes or incoming full-chain code.
Only the task ledger conflicts. Its 4,886-event main prefix remains byte-exact;
the 12 theory events are replayed in their original order through the existing
writer, and every incoming owner checkpoint object is preserved.

On the combined source, all 91 selected tests pass in 179.955 seconds without
skips: the three affected theory controls and the complete public category-input
and category-handoff modules. Original-proof reading, optional interpretation,
actual task preparation, Worker consumption and typed nonresults remain intact.
Unchanged native arithmetic qualification is reused; neither the large A2
measurement nor a full-release or live-agent campaign is repeated. The final-tip
common publication gate and actual remote merge are checked separately.

## Bounded #574 closeout — 27 October

PR #602 is merged at `03db91c23d98e4d6fa45696a0e6566c38e4f241e`.
Its tree is identical to tested integration head `a8681e8a5`; the final-tip
common gate and both remote checks passed. The local theory worktree received
the merged main. The independently repaired #603, #604 and #605 are closed.

The original #574 acceptance is now reconciled against the retained evidence:

- **Actual original caller:** the no-coordinate A2 positive/opposite/adverse
  receiving and final positive repeat above complete without skipping any
  required coefficient, inverse or hexagon. The original incomplete base
  observations are retained, not converted into a precise speedup ratio.
- **Contrasting genuine multiplicity:** complete Rep(Aff1(F7)), multiplicity
  five, preserves all predicates and cold exports. Its measured timing does
  not improve; no uniform acceleration is claimed.
- **Gauges and adverse inputs:** the matrix suite includes the non-orthogonal
  nonreal cubic gauge, non-diagonal multiplicity bases, wrong R and false
  coefficient witnesses. Both independent re-reviews reran the complete matrix
  suite. Recognition misses, exact fallback, cache invalidation and supplied
  witness rejection have separate passing controls.
- **Whole receiving path:** the retained receipt binds the original NF, both
  complete NFR children and the adverse result; cold export runs with native
  execution forbidden. Preparation timings and complete-call timings remain
  distinct. The combined-source 91-test consumer qualification also passes.

This closes the observed limitation and its original bounded acceptance.
Earlier comments leaving a broader #574 open were conservative merge-time
dispositions, not an additional universal-performance obligation. A future
field-cost defect needs a reproduced caller and a new scoped decision; it is
not a reason to repeat this concluded known-category study. #426's
inference-inclusive efficiency and #555's longer-horizon research decisions
remain open, and neither full release nor category novelty is implied.

This receiving update changes no mathematical, runtime or test implementation
and does not rerun or remint the original scientific records. No new research
invocation is required to close this issue.
