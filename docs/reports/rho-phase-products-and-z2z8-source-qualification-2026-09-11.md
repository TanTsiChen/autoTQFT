# Rho product reuse and exact equality in coefficient towers

This increment follows the shared [finite-abelian complete N/F constructor](finite-abelian-cuntz-completion-2026-09-11.md)
at `e62fb7d9`. It improves a measured exact-arithmetic hotspot and tests the
existing compiler on another finite abelian group. It does not introduce
a solver, family executor, persistent cache, resume format or model trial.
Work key `theory-rho-phase-products-79qziGvW` retains the immutable comparisons,
complete outputs and native logs.

## One formula owner, fewer repeated high-degree products

The three T-image coefficient families already implemented are regrouped as
low-degree phases times fixed factors: the inverse dimension radical,
the inverse square root of the group order, and each b value. A process-local
table inside the one rho-construction call reuses an exact product for a
fixed-factor index and exact phase. This is associativity and commutativity
in the same coefficient field, not a change of category equations.

Every original loop coordinate, term occurrence, cancellation, Cuntz image
and adjoint remains. On paired-coordinate cache hits, the stored field image,
conjugate source and conjugate image must all agree. Full source matching,
derived exact-image replay, support and occurrence checks remain mandatory.
The implementation assumes neither a particular phase order nor that every
input phase is a root of unity. Nothing is persisted or accepted as saved
verifier state; completed data has no new code/version lock.

The new permanent test uses the literal former product order for all three
T families, every group index and every resulting term. It covers trivial,
Z3 primary/conjugate and V4 inputs, ordinary QQBar and paired representations,
all conjugates, bad coordinate/conjugate collisions and an inert broken
observer. A unit-modulus non-root-of-unity arithmetic control is explicitly
not represented as a valid category source.

## Complete qualification and adverse observations

The following table qualifies the phase-product change before the subsequent
nested-tower equality repairs described below.

| Check on fixed copies | Result | Wall seconds | Peak RSS, bytes |
| --- | --- | ---: | ---: |
| 605 selected native controls, including the 39 new checks | PASS | 92.76 | 2,289,745,920 |
| Complete trivial/Z3 primary/conjugate, baseline | PASS | 50.09 | 2,065,694,720 |
| Same complete cyclic inputs, candidate | Identical source and N/F bytes | 55.16 | 2,202,075,136 |
| Entire Cuntz construction test | PASS | 76.70 | 2,243,543,040 |
| Complete selected Z4 x Z4 construction | Four output files byte-identical | 160.95 | 3,348,611,072 |
| Whole public cyclic/noncyclic consumer | PASS | 583.62 | 2,338,947,072 |
| Ordinary G0/G1 | PASS | 261.48 | 2,892,218,368 |

The cyclic controls preserve all 5/5, 19/263 and 19/263 N/F coordinates.
Both complete Z3 controls retain all 5,346 pentagon checks. The larger
Z4 x Z4 comparison preserves source, source-coordinate, generation and
complete spec bytes, including all 305 N and 94,370 F coordinates. Its earlier
145.14-second versus current 160.95-second observations demonstrate no
low-degree speedup. These concurrent process timings are not isolated
performance estimates; the optimization targets the actual high-degree Z17
products.

The first native attempt fails three new error-message assertions: malformed
V4 coordinates are correctly rejected by an earlier collision check rather
than the new local-product check. The assertion now accepts both precise
coordinate-collision errors; no mathematical acceptance was relaxed.
The corrected 605-check run and full public/gate processes pass. Git-dependent
checks use a real fixed worktree, not a Git-less archive snapshot.

Actual retained V4, Z4 x Z4 and historical Z15 reads preserve respectively
30, 31 and 31 original files and their whole read-summary bytes. All process
launches are forbidden during this check. The local product table neither
changes historical identities nor causes reconstruction on read.

## Actual Z17 operator comparison

The bounded experiment uses the original strict source and checked
source-coordinate input, including the faithful degree-128 source embedding
and degree-256 Cuntz extension. It constructs all 34 rho images and adjoints,
replays every derived coefficient, and independently compares all 14,739
literal original-order T-term occurrences in the checked field.
It does not construct F or issue a category verdict. The original frozen
complete-N/F worker is unchanged.

All 34 images return in 1,356.97 seconds, including the S images. The first
T image takes 57.79 seconds versus 866.81 seconds in the original worker;
the second fills more products in 779.98 seconds. The remaining T blocks
return in about 16--17 seconds each. These are stage observations on the
same source, not a whole-category speedup or a completed operator check.

Derived replay is still running over 391 unique coefficients. Its first
coefficient takes 82.44 seconds. A one-second native sample in this stage
lands in QQBar polynomial-value reconstruction and matrix minimal-polynomial
work, distinct from the repeated T products removed above. Keep this exact
replay: an expensive check is not dispensable. The independent all-literal-T
comparison follows it and has not yet run. Final exact comparison and
resource observations remain necessary before closing the actual Z17
operator qualification.

## Z2 x Z8 source admission

An independent integer audit and native exact replay examine 32 labelled
nondegenerate symmetric pairings/even refinements over Z2 x Z8. All 16
automorphisms give four base orbits of size eight. The audit tests all three
Gauss phases for each representative: twelve source systems, each retaining
all 305 original equations.

Ten proposed reductions produce constant rows; without retained forward
containment certificates these are not source nonexistence proofs. Two
systems reduce to one quadratic each, with two distinct real roots and zero
remainders for all 700 original, conjugate and norm/multiplier inputs per
system. The full preflight passes 521 checks in 34.35 seconds, peak RSS
2,176,876,544 B, zero swaps. An initial external driver has a missing `end`
and stops before mathematical execution; the fixed fresh run supplies these
results without changing the scientific source owner.

Both positive systems then materialize both exact roots through the existing
quotient-image and coefficient-home owners. Four 18,695-byte canonical
source artifacts pass the strict ordinary writer and rereader, all 305
original equations, actual conjugates and unchanged-byte checks. Their
proposed ambient source coordinates have degree 64. The 171 checks pass
in 70.56 seconds, peak RSS 3,078,881,280 B, zero swaps.

Whole exact source tuples, not only digests, divide these four inputs into
two supplied source-orbit groups, each with 16 distinct orbit members under
all 16 automorphisms. The two roots of each quadratic belong to the same
source orbit. This is not yet a count of complete categories or a global
GL/monoidal classification. Source artifacts honestly declare the developer's
literature exposure; there is no blind-proposer or novelty claim.

One representative, `2x8-1-0-1-0-0-c36-root1`, is selected for the existing
complete N/F, full-F arithmetic, general verification and retained-result
path. An initial generic source-field reconstruction reaches degree 32 and
requests 46,538-bit native factor lifting after 12 of 39 values. This
unnecessary rediscovery is stopped after 155.67 seconds, peak RSS
2,989,244,416 B; it returns no category verdict. Its logs and incomplete
output remain local, and its worker/watcher have ended.

The fresh run instead supplies the just-generated explicit source coordinates
through the existing public completion input. Field/embedding checks, all
original source equations, all 32 rho images and all 232 derived-image
checks pass. All rho orthogonality pairs also pass, but the complete range
sum rejects: its compact reduction retains nonzero degrees -1 and +1.
The process ends in 164.37 seconds, peak RSS 3,586,048,000 B, zero swaps.
No complete N/F, verification or retained category is generated.

The unchanged `e62fb7d9` baseline reproduces the same rejection on the same
source and coordinate bytes in 264.89 seconds, peak RSS 3,685,089,280 B.
This is not a new phase-product regression, and the faster refusal is not
a successful category-speedup claim. No relation may be omitted to make this
input pass.
The [published source equations and construction](https://arxiv.org/html/1208.1500v1#S3.SS5)
were compared with their implementation; a computational rejection does
not refute that theorem or prove source nonexistence. The established,
independently verified V4 and Z4 x Z4 outputs retain their existing evidence.
No other source from these two orbit groups is automatically queued, and
the original Z17 worker is unchanged.

## Exact equality is not an interned identifier

The independent literal multiplication accounts for all 851,968 range-product
contributions and 10,544 coefficient products. Its 406,288 nonzero raw terms
equal the grouped implementation term for term. Complete quotient expansion
then proves that their sum is exactly one. Only compact reduction fails,
retaining 380,960 terms with degrees -1, 0 and +1. The diagnostic takes
194.13 seconds, peak RSS 4,603,166,720 B; its deliberate final assertion fails
on the old compact checker, not on literal multiplication or the category.

The installed relative-field backend supplies mathematical hashing for a
single relative extension over an absolute field, but not the deeper type
encountered here. A small degree-eight tower reproduces exact equality with
different hashes and two dictionary keys. Thus different interned identifiers
do not prove that coefficients are unequal. Compact sibling reduction now
keeps the identifier fast path and otherwise compares the exact values.
There is no dependency monkeypatch, new hash contract or extra equation path.
Regression controls deliberately supply duplicate IDs on one- and two-level
towers, including exact parent cancellation and unequal-value refusals; they
remain meaningful if a future dependency improves hashing.

The same audit reproduces a verifier `KeyError` on an independently complete
V4 input transported into a degree-32 tower: implicit unit blocks construct
fresh exact zero/one objects. Their conjugates are now evaluated directly as
zero/one; all other inputs retain their checked conjugate mapping. The full
V4 verifier returns `PROVED` after this local repair. A bad transported
coordinate for one still rejects at the full input-image boundary. This does
not replace general conjugation with a real-value assumption.

The Cuntz repair passes the entire native construction test in 72.23 seconds,
peak RSS 2,382,315,520 B, and the 605 selected controls in 79.72 seconds,
peak RSS 2,303,623,168 B. Its superseded public-consumer run is intentionally
stopped when the verifier repair is added; it is not a whole-suite PASS.
The combined fixed-copy qualification then passes:

| Combined repairs | Result | Wall seconds | Peak RSS, bytes |
| --- | --- | ---: | ---: |
| Entire Cuntz construction test | PASS | 71.12 | 2,405,793,792 |
| 607 selected native controls | PASS | 78.86 | 2,454,749,184 |
| Whole public cyclic/noncyclic consumer | PASS | 567.61 | 2,235,990,016 |
| Ordinary G0/G1 | PASS | 278.34 | 2,886,533,120 |

The four changed executable files equal the qualified snapshot byte for byte.
Current-main V4, Z4 x Z4 and historical Z15 reads again preserve all 30/31/31
files and their previous read-summary digests, with process launches forbidden.
The combined qualification worker and its passive watcher have ended.

The fixed Z2 x Z8 constructor now completes all 305 N and 94,370 F coordinates,
with no R, in 204.41 seconds, peak RSS 4,412,243,968 B. All Cuntz relations,
group-generator rho-unitary checks and fusion paths remain. The complete
6,546,809-byte spec has SHA-256
`9f3aa2991550051c72ace5a07ee5cadafc43f04f824e8607295836ad7c1d86e3`.
This is a complete presentation, not yet the subsequent general category
proof or retained endpoint.

Full-F arithmetic now passes for all 245 actual values and conjugates, including
zero and one. One primitive proposal, four times an actual degree-32 source b
value, gives an integral degree-32 field presentation. The existing exact
coordinate-recovery and codec owners check every embedded image and replay the
serialized coordinates, preserving the complete spec bytes. This takes
86.23 seconds, peak RSS 1,114,095,616 B, zero swaps; the coordinate input is
665,849 bytes. Source-only coordinates are not substituted for these full-F
checks. The ordinary general verifier has passed all 5,697 associator blocks
and is checking all 27,914,240 pentagon entries. Retention still requires its
positive terminal and the declared source-orbit join.

## Development boundary

Current symmetry status is contracted from 582 lines of repeated chronology
to a concise scope/endpoint/source/performance view; dated evidence remains
unchanged. The roadmap similarly removes duplicated execution history, and
the architecture names the local arithmetic reuse without adding a new
owner. This is documentation contraction, not closure of P1-R's executable
size target. The increment adds 147 executable lines in four existing files;
current inventory is 691 sources / 272,284 lines, with 143 live-core sources
and 548 claim-scoped sources. Whole-repository contraction remains open.

The finite-symmetry construction-cost claim is also corrected: fresh V4 has
one complete construction and one independent supplied-document check;
current v3 reads rerun neither. The second formula evaluation is not shown
to be an unnecessary dominant cost. Removing it without preserving input
validation would weaken the existing public contract.

Bounded 1B remains complete. The new matched model question for 1A remains
open: deterministically derived quadratic roots are not relabelled as LLM
search value. Local provider choices stay ignored and machine-local; no
authentication data is read, copied or included in these changes.
