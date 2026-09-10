# Z14 source elimination and partition proof join

This increment follows `03192af7`. It changes source completion and the
read-only use of retained Z5 proofs, not generic R4 closure, completed databases,
braiding, external novelty, release, or remote integration.

## Exact source question

The previous necessary screen covered 36 labelled Z14 bases, 12 cyclic-group
automorphism orbits and both self-inverse-coordinate signs per representative.
It excluded 18 of those 24 sign strata. Besides the known/conjugate bases,
four representative systems remained: `p1-q27-c2/c3` and `p3-q25-c2/c3`.

Four bounded probes now derive a univariate quadratic for the surviving sign
of each of those systems. Each has positive exact real discriminant, and all
239 original source-equation residuals vanish modulo its quadratic. Their
individual observed times are 50.707, 51.462, 49.964 and 50.022 seconds. These
probe times exclude materializing the exact roots and the complete category.
No numerical fit, clipped equation set or general Groebner solve is used.

### Why the reduction preserves the solution set

`CyclicNearGroupInvariantTarget.complete_z14_branch` replaces the former
fixed-branch solver, rather than adding a parallel family solver.

1. Embed every base coefficient in the checked degree-24 or degree-48
   cyclotomic field, preserving the selected real embedding and actual
   conjugation. The smaller field is used only when all phases fit it.
2. Keep both signs of `b(7)`, all 28 real coordinates, and the complete
   60-row real Fourier/conjugation system. Replay the full affine solution.
3. Keep all thirteen norm polynomials. A constant-one row combination is an
   exact exclusion. Otherwise multiply every norm by `1` and each free
   coordinate. Derive linear consequences and replay their coefficients in
   that multiplied row space. No division by a variable removes zero strata.
4. These consequences leave one free real coordinate. Substitute into every
   norm, compute their univariate gcd, and replay its Bezout identity and all
   norm remainders. Thus both directions of norm reconstruction are checked.
5. Replay all 239 source equations modulo the resulting quadratic. Materialize
   every real root and check its equation, actual conjugates and distinctness.
   An unexpected rank or polynomial shape raises an unresolved error; it is
   not an empty solution list. Empty output requires a checked exclusion.

The old fixed branch's two exact solutions agree in all 28 coordinates and
in root order with the replacement. The matched observation was 6.669 seconds
for the old call and 6.241 seconds for the new call; this is not a general
performance or complete-category speedup claim.

The complete representative/root qualification passes:

| Pairing parameter | Quadratic exponent | Cubic root indices | Exact source vectors per representative |
| --- | --- | --- | --- |
| 1 | 13 | 1, 2, 3 | 0 |
| 1 | 27 | 1, 2, 3 | 2, both from sign 1 |
| 3 | 11 | 1, 2, 3 | 0 |
| 3 | 25 | 1, 2, 3 | 2, both from sign 1 |

Source solutions alone do not establish a category, distinct category classes,
braiding, a family census or novelty. Complete N/F construction, the qualified
verifier, exact identity and retained evidence remain separate downstream work.

## Historical partition proof boundary

A negative control starts from a genuine retained Z5 positive execution. It
remints internally consistent references around a receipt that says `PROVED`
and a kernel that says `DISPROVED`. The old typed closure and partition reader
both accept this inconsistent scientific join. Hash consistency is insufficient.

The partition's semantic reader now calls the existing shared
`closed_object.validate_proof` for each member's exact subject, receipt and
kernel. The same reader is used before a newly assembled partition can be
  archived. No new proof schema, runtime replay, implementation pin or historical
artifact rewrite is introduced. Raw archive inspection remains available even
for the contradictory control; scientific use rejects it.

Both the genuine archive and the contradictory control retain exactly the
same 27 files before and after the change. The genuine selected partition
still reopens. This protects recorded mathematics without applying attempt-
resume or current-code invalidation policy to completed data.

The handoff also stops reimplementing family/source validation already owned
by the full pair reader. Reference-bound rereads still supply the exact native
input files and retained closure. The duplicate reference collector is removed.
The fixed 17-profile historical registry is unchanged: a modern `spec@v3`
subject reference is not silently substituted for its historical subject type.
This contracts the handoff, not the whole fresh-pair/archive producer chain.

## Bounded R4 mathematical follow-up

Read-only inspection of the retained complete unit-coordinate presentation
finds small input coefficients: numerator and denominator each need at most
two bits. This does not bound coefficient growth inside a future basis call.
The dominant input degrees involve correlated powers of units `y2` and `y3`.

The exact Laurent change `y2 = v2/v3`, `y3 = v3`, with all other coordinates
unchanged, has inverse `v2 = y2*y3`, `v3 = y3`. Both maps are replayed on all
60 coordinates. After multiplying each equation by a proved unit monomial,
all 5,125 equations return under the inverse map, up to their nonzero scalar
normalization. There are still 24,470 terms and no omitted or collapsed
generator. Maximum total degree falls from 73 to 50; maximum unit degree from
52 to 29; nonunit degree remains 29. Input coefficient size is unchanged.

This is an isomorphism of the same localized quotient algebras, not just their
point sets. A polynomial basis input still requires an inverse of the product
of **all five** new unit coordinates. The probe is not installed as a default
solver transformation, and no new R4 basis run has started. The earlier two
300-second timeouts were on the degree-110/73 presentations, not this degree-50
candidate. A complete matched basis comparison remains necessary before any
solver-performance claim.

## Qualification and limitations

Work key: `z14-residual-archive-lHoRDg`. Immutable baseline and candidate
copies, positive probes and failed attempts remain available locally.

- Fixed-source exact old/new comparison: PASS, 28 coordinates, same root order.
  After dedicated exact evaluation, the same differential passes again:
  7.237 seconds for the former fixed solver and 4.445 for the final candidate.
- Complete representative source suite: PASS, 180 base/orbit/residual controls,
  21 fixed/reduction controls and 137 whole-representative checks. Whole
  process 316.86 seconds, peak RSS 1,422,770,176 bytes, zero swaps.
- Pre/post-cut general C7, selected-partition and archive controls: PASS,
  163.31 and 162.31 seconds. The candidate also rejects the reminted
  contradictory-parent partition. Reader and complete partition-plan controls
  pass. These are correctness observations, not a measured archive speedup.
- Ordinary G0/G1: initial PASS at 249.90 seconds; final exact-evaluation
  candidate PASS at 247.37 seconds, peak RSS 3,263,021,056 bytes, zero swaps.
  All 672 executable files match that final frozen candidate. No G2--G6 or
  release claim is selected.
- All ten historical Z5 positive roots reopen with subprocess launch disabled;
  all 270 files remain byte-identical. Affected document links, source lifecycle,
  Python syntax and incremental privacy checks pass.
- A probe launcher first failed on a relative include path. The initial native
  candidate then exposed an incorrect extended-gcd API name. The next run
  caught an overstrong test expectation: a synthetic inconsistent system is
  outside the bounded elimination shape and must remain unresolved, not be
  presumed to have a returned contradiction. These failures are retained;
  none grants a mathematical negative or a passing qualification.

The first new branch also exposes a materialization cost hidden by the fast
symbolic probes. A one-second native sample locates most sampled work in
QQBar binary operations and integer-polynomial factorization. The first full
branch nevertheless returns two exact vectors. A bounded follow-up tests
dedicated exact polynomial evaluation and possible shared-field roots; it is
not a new search campaign. Its first attempt confirms that the discriminant
is not a square in the base field, then rejects an incompatible polynomial-
ring coercion. No field-root shortcut or numerical approximation is promoted.
The corrected diagnostic uses FLINT's dedicated exact rational-polynomial
evaluation, already used by the shared coefficient-field owner, instead of
repeated QQBar binary arithmetic. It returns both roots and all 28 coordinates
with actual-conjugate checks in 106.584 seconds, including the unchanged slow
base preparation. The integrated candidate uses that same primitive for the
base as well, and exposes root-equation and coordinate progress with the
existing dynamic observation mechanism. Its full qualification passes above.
The corresponding unoptimized whole-representative test remains running in
its original immutable copy, with one watcher. It has already returned the
two newly solved pairing-1 branches. Do not quote a completed whole-suite
speedup until that full comparison returns; this pending cost observation
does not invalidate the final candidate's complete source qualification.

Current physical change is five existing sources, no new executable file,
net 39 lines removed: 672 sources / 266,972 lines, including 107 live-core /
32,930 and 565 claim-scoped / 234,042. The 300-source / 120,000-line ceilings
remain unmet. This is a bounded kernel/consumer consolidation, not completed
whole-repository refactoring or a blanket Python/Julia migration.

## Next boundaries

Select one newly solved source for field/cost preflight and the full existing
N/F-verifier-identity consumer. Do not allocate
model work to an exhausted source coordinate. Continue actual pair/archive
consumer retirement, the scheduled full-ideal R4 coordinate/coefficient review,
and the selected Z5/external questions. R4 does not gate these increments.
The roadmap owns their order; protected downstream work and newer remote-main
commits are not integrated or qualified by this theory-only checkpoint.
