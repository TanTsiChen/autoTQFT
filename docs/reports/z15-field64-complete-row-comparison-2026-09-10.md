# Z15 exact subfield transport and complete-row comparison

## Scope and decision

Work key `z15-field64-0VLbhKLy`, immutable baseline `322fb438`, compares two
arithmetic representations of the same complete 271 N / 74,387 F / no R
input. The spec SHA-256 is
`ea28d04f782d576b7afd31c9cae13617db9d87cc6c102c7a1a597c22b4374a44`.
This is an exact coefficient and selected-contraction comparison, not a
positive category result, full verification, category census or TQFT claim.

The complete 325-value coefficient/conjugate alphabet admits degree-64
arithmetic. However, the tested absolute presentation does not reduce cost on
any of the four selected complete input rows. **Keep the existing degree-128
tower for the first full public verifier.** Do not add a new live rebasing
API, change the verifier, or infer speed from field degree alone. Another
presentation could behave differently; this result does not reject all
degree-64 arithmetic.

## Exact transport without field rediscovery

The previous complete coordinate input has SHA-256
`fb87c27c43f75eb458bd7673a1df2bc5c2357775d90de38f6a7830bf92490844`.
Its value at ordinal 42 has algebraic degree 64. Let that exact value be q,
with monic rational minimal polynomial f. Set theta = 15 q and
g(t) = 15^64 f(t/15). The polynomial g is monic integral, with maximum
coefficient height 135 bits; its selected root defines a faithful degree-64
field. This presentation does not trigger the ordinary consumer's optional
number-field simplification.

Express theta's powers 0 through 63 in the original tower's full rational
coordinates. Solve the resulting 128-by-64 rational system against all 325
original coordinate columns at once. The exact rank is 64 and V X = W is
checked without numerical tolerances or integer-relation recognition. The
solve takes 0.40 seconds; complete local transport takes 1.95 seconds.
The existing coordinate codec roundtrips the whole result and the ordinary
matrix consumer checks the field, embedding and every actual F value and
conjugate. The coefficient alphabet contains a degree-64 value and lies in
the new degree-64 field, so its generated field has exactly degree 64. This
does not by itself predict the cost of its chosen power basis.

The new coordinate file is 8,533,963 bytes, versus 8,392,760 originally;
maximum numerator/denominator bit size increases from 676 to 759. Complete
matrix coefficient consumption takes 3.03 seconds in the original field and
2.27 seconds in the candidate. The whole transport process takes 61.50
seconds, maximum RSS 2,037,825,536 bytes and zero swaps. Original input bytes
are unchanged. The coordinate file is completed untrusted mathematical input,
not saved verifier state.

## Complete contraction controls and observations

The local experiment projects the actual current pentagon kernel. It selects
explicit complete input rows and visits every output column in those rows;
no scientific kernel or equation expression is changed. Both exact sides
and their full coordinates are retained, including zero and failed predicates.
An independent integer fusion-path calculation fixes each denominator. Exact
substitution theta into the original tower compares both sides across fields.

Small controls cover all 25,072 predicates of twelve arbitrary complete
tables: orders 1/2/3 with zero, sparse, dense and complex entries, over degree-8
and degree-4 fields. Whole-row projections equal the corresponding rows of
the unfiltered complete evaluation. Wrong images, a value outside a proposed
subfield, exact first-failure accounting and throwing observers are checked.
Transport controls take 7.21 seconds / 975,028,224 bytes peak RSS; the final
contraction controls take 8.64 seconds / 986,955,776 bytes. Both have zero swaps.
These tables are controls, not category witnesses or an independent verifier.

For the actual input, a strict-unit predicate warms both typed kernels.
All external a,b,c,d labels are rho; the table fixes output e and intermediate
f,g. Each selected input has (m1,m2,m3) = (1,1,1), and includes every allowed
k,l,n1,r1,r2. Results are serial paired measurements, alternating field order
between cases; they are not repeated isolated benchmarks. The ordinary
development gate overlaps part of this process. Timed regions include
contractions, result recording and inert observation; field preparation and
final cross-field comparison are outside those regions.

| e | f,g | Predicates | Degree 128 seconds | Degree 64 seconds |
| --- | --- | ---: | ---: | ---: |
| g0 | rho,rho | 240 | 1.0106 | 1.0158 |
| rho | g0,rho | 3,825 | 11.5310 | 11.9631 |
| rho | rho,g0 | 3,825 | 11.5265 | 12.3036 |
| rho | rho,rho | 3,825 | 0.8400 | 0.8947 |

All **11,715** coordinate pairs and both exact sides agree; every selected
equation holds. The aggregate measured times are 24.91 versus 26.18 seconds.
Cumulative Julia allocations are 24,786,938,480 versus 25,918,871,256 bytes;
these are not resident memory. Whole process time is 103.11 seconds, maximum
RSS 2,146,041,856 bytes, zero swaps. Source, spec and both coefficient inputs
remain unchanged. The worker and passive watcher have ended.

The first local launcher fails on a Julia parsing error before algebra.
The next attempt's independent counter rejects a handwritten rho-row total
of 3,405: the actual count is 15^3 + 2*15^2 = 3,825. After correcting only the
experiment, all controls and cases rerun successfully in `blocks-03.log`.
No equation was clipped to fit the mistaken count; no partial computation or
failed measurement is used as a successful comparison.

## Full public verification boundary

Work key `z15-public-verify-s6JWN4CR` fixes the current retained implementation
at `bf3a1025`, after the qualified diagnostic cut. It runs the existing public
matrix receipt/adverse controls before the full supplied-input verification.
Those controls pass in 126.79 seconds, peak RSS 1,849,032,704 bytes and zero
swaps, including complete Rep(A4), coordinate transport, retained positives
and operational nonresults. After decoding and checking all original F values,
the real run passes all 4,786 associators in 24.61 seconds: 4,725 scalar
nonzero checks and 61 exact row-isometry certificates, with no determinant
fallback. The complete pentagon phase starts normally and remains nonterminal.
Separate complete integer path accounting gives **4,786 associator blocks**,
maximum block dimension **240**, and **19,541,250 pentagon predicates**.

The single compute worker runs in `theory-z15-public-verify`, with one passive
visible watcher of `public.log`. It uses the original completed construction
and checked degree-128 coordinate input, one native thread and the existing
approximately 32-GB development budget. Every embedding/image, associator
and pentagon check is fresh; no partial verifier state is resumed. Meaningful
internal counters use the existing exact progress path, not watcher liveness.

Only a positive complete receipt permits the existing cyclic evidence owner
to compute scoped source identity and retain the endpoint. The subsequent
reopen check forbids new processes and compares all retained/original bytes.
The launched pipeline is not a positive result. Full verification,
identity/retention completion, braiding, unrestricted GL equivalence, family
coverage and novelty remain distinct claims; current run status belongs in
[status](../../STATUS.md).
