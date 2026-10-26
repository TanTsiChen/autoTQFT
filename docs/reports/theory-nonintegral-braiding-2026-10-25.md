# Two-channel braiding search and its receiving cost boundary

25 October 2026. This is a bounded experimental method study, **not a new
category, complete new N/F/R qualification, or maintained solver adoption**.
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

The owner ends this known-control cost probe after approximately 18.5 minutes;
the foreground Python and native child are reaped. **Neither fresh A2 N/F/R
acceptance nor its adverse-R consumer completed.** No negative category verdict,
new timeout rule, implicit proof reuse or complete-category promotion is made.
[Issue #574](https://github.com/TanTsiChen/autoTQFT/issues/574) owns the practical
joint-field preparation gap. The actual mathematical source used at
`9cf315fa391f` is unchanged through accepted main `c2772c0d8`.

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
repeats complete NF and dependent R verification. Its A2 path is known-long at
the recorded arithmetic boundary; do not silently relaunch it as a quick test.
An optional held-out comparison takes reference N/R JSON and candidate JSON as
the second and third arguments to the Julia control script, after generation.

Retain the experimental source, [compact result](evidence/generator-braiding-2026-10-22/two_channel_result.json), original NF proof and necessary
input/output evidence. Reuse the existing frozen checkout and environment;
no source/environment copy or model invocation was created. The temporary
36-candidate expanded exploratory output has no independent proof authority.
Its selected necessary-equation information is represented in the retained
reduced result; it is not another database.

The next unit is #574's bounded whole-caller arithmetic investigation, not a
larger known-category search. Check existing coordinate-witness routes and
contrasting workloads before proposing a core change. Preserve every equation,
embedding and typed nonresult; do not create another verifier or family router.
The agreed theory reconstruction remains closed. Broader #426/#555, original
#336 consumer receiving and other-session release decisions keep their own scope.
