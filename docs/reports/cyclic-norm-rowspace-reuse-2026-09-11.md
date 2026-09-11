# Exact norm row-space reuse and the next source question

This increment reuses one exact row reduction inside the existing cyclic
near-group invariant-target owner. It neither adds a solver framework nor
changes the complete category, verifier, identity or retention boundary.
The main supported odd-order target domain remains Z13/Z15. Z17 is an
isolated source-target experiment, not a new supported completion constructor.

## Mathematical change

Let M contain every original norm polynomial multiplied by 1 and every free
real coordinate, with monomial columns ordered by descending degree.
The old implementation separately tests whether 1 belongs to the row space,
row-reduces M, and solves again for certificates of the linear consequences.

In reduced row-echelon form, the rows with no degree-two or degree-three
term span the entire intersection with degree-at-most-one polynomials:
different nonlinear pivot columns cannot cancel in a nontrivial combination.
This same intersection exposes a constant contradiction. The new code
therefore row-reduces M once, then replays an original-row coefficient
certificate for every nonempty selected subspace, including a constant.
If the subspace is empty there is no claimed consequence to certify.

All norms, multipliers and monomial columns are unchanged. Only nonzero field
constants are divided; no coordinate-zero stratum is removed. An empty
consequence space is not a source solution. Failure to find a contradiction
through these degree-three multiples is not a nonexistence decision for the
full ideal. The control ideal <x^2, xy-1> explicitly tests this distinction.

## Same-input stage comparison

The fixed `1440cf02` baseline and isolated replacement operate on the exact
same native matrices, including actual relative-field coefficients. Outputs
compare exactly, not numerically or by ranks alone. The unchanged input
matrices are also checked. Measurement order alternates across the five cases;
these are single-process stage measurements, not isolated cold-category
benchmarks.

| Exact input branch | Old seconds | New seconds | Same result |
| --- | ---: | ---: | --- |
| Z13 p1-q12-c1 | 1.698 | 0.758 | One linear consequence |
| Z13 p1-q12-c2 | 1.003 | 1.312 | Certified norm contradiction |
| Z15 p1-q14-c1 | 2.214 | 0.587 | Empty linear consequence space |
| Z15 p1-q14-c2 | 0.330 | 0.275 | Certified norm contradiction |
| Experimental Z17 p1-q16-c1 | 170.572 | 22.248 | Empty linear consequence space |

The full five-input diagnostic takes 224.07 seconds, peak RSS 1,327,579,136 B,
zero swaps. The short Z13 contradiction case is slower; this is not a
universal speedup. No complete F construction or category verification is
included in these timings.

The selected full Z17 source reduction also returns: 214.898 seconds before
versus 67.964 seconds after, on the same p1-q16-c1 input. This is the whole
reduction to 341 original residual polynomials, not merely its row-space call
and not the downstream category path. The new 18-check control compares every
original residual at two exact coordinate points, all conjugate values and
the complete QQBar zero-input transport. The owner also replays its original
polynomial autocorrelation/norm identities. A second reduction with a failing
observer returns the same exact field and all polynomial/coefficient outputs.
The complete control takes 148.28 seconds, peak RSS 3,378,970,624 B, zero swaps.
Its worker and passive watcher have ended. These are bounded observations,
not a timing forecast for a complete Z17 category.

The committed regression adds rational and genuinely cyclotomic-coefficient
controls for empty and zero matrices, permutations, nonzero row scaling,
duplicate rows, unchanged inputs, linear consequences, constant contradictions,
and malformed monomial dimensions. All 72 small controls pass. The full
existing Z13/Z14/Z15 source/quotient/root and adverse controls also pass:
815 checks in 1,345.92 seconds, peak RSS 10,504,716,288 B, zero swaps. All
four Z15 source quotients and all Z14 sign/orbit completions retain their
original denominators and exact negative/positive distinctions.

The final fixed main candidate, including the separately repaired retired-
launcher registry bindings, passes ordinary G0/G1 in 281.25 seconds, peak
RSS 2,894,446,592 B, zero swaps. All 693 executable source files, the registry
and both Julia dependency files match main. This qualifies the bounded change;
it does not establish any new category, coverage or release claim.

## Z17 scientific preflight, not category output

An isolated three-line domain extension exposes the existing exact reduction
to order 17 without changing its mathematics. All 48 labelled branches form
six eight-element cyclic automorphism orbits. All six representatives return
the complete 341 original residuals: 1 fixed coordinate, 17 Fourier,
17 conjugation, 17 autocorrelation and 289 cubic equations.

The p1-q16-c3 and p3-q14-c1 representatives have checked necessary norm
contradictions. The other four retain five real coordinates and unresolved
nonlinear equations. No b solution, full F table, category, family census or
novelty has been produced. The four surviving source orbits are not four
categories and are not yet an allocation of LLM trials.

The original six-reduction driver completes its mathematical stages but fails
while saving diagnostic JSON because Julia does not support open mode x.
Its failure and logs remain unchanged. A separate read-only collector records
the six already-emitted rows; it does not rerun algebra, preserve partial solver
state, create a proof receipt or relabel that driver as successful.

Work key `theory-post-m3-KgHUyVEW` retains the fixed sources, native comparison
and original diagnostic failures. The native-regression copy retains the old
registry, so its subsequent automatic gate is not the corrected final-gate
candidate; the two outcomes remain separate.
The next decision is whether the surviving
complete source targets provide a tractable, unsaturated proposal/completion
question. Exact source acceptance, complete N/F construction and the
independent category verifier remain required before any positive category
terminal. Do not restart closed Z13/Z15 or solved R4_005 work to populate
another experiment.

## Selected Z17 full-source quotient audit

The follow-up starts from `fa6966e0`, with only the experimental odd-target
guard extended in the fixed copies. The selected branch is p1-q16-c1. All
341 original residuals, their coefficient conjugates and all 16 norms with
their five coordinate multiples give 778 inputs; exact zero removal and
nonzero constant normalization give a 363-by-56 coefficient matrix. No source
equation or coordinate-zero stratum is dropped.

The first dense RREF call is substantially more expensive than target
generation. A one-second read-only stack sample observes active FLINT
number-field multiplication, integer-polynomial reduction and gcd work;
it is not a full runtime profile or proof of a hang. The actual dependency
dispatch uses AbstractAlgebra's dense LU-based RREF. The public Hecke sparse
RREF provides a separate row-ordering/elimination experiment using the same
field and matrix, not a new repository solver. Eighteen small controls over
QQ, a nonrational cyclotomic field and the quadratic extension defined by
`x^2-17*x-17` over the conductor-68 cyclotomic field agree exactly with dense RREF and
preserve their input matrices. The last is a shaped control, not the selected
branch's actual field: p1-q16-c1 requires conductor 204, cyclotomic degree 64
and quadratic-base absolute degree 128. The earlier same-field description
was incorrect; the branch phase, not order alone, determines this conductor.

The dense first RREF eventually returns in 1,153.629 seconds with rank 54,
19 degree-at-most-two rows and four linear rows. That elapsed-time diagnostic
is stopped during the subsequent original-row certificate stage: 1,311.85
seconds total, peak RSS 4,700,176,384 B, zero swaps. Its logs remain; neither
the complete quotient nor a source/category solution returned. The sparse
first RREF takes 32.333 seconds with the same rank/degree counts. Its original-
row certificate is stopped after a 1,823.29-second process, peak RSS
6,661,062,656 B, zero swaps. Its exit stack is in the second, augmented-system
RREF that forms the original-row coefficients; the independent-row selection
had already returned. Neither full certificate returned. Both stopped workers
and their watchers have ended. The full exact reduced matrices have not
been separately compared, so this is not a qualified whole-path speedup.

A second fixed sparse probe separates positive source proposal from exhaustive
source coverage. It proposes a real affine five-to-one-coordinate reduction
and one quadratic, then replays all 778 inputs and checks exact real roots.
It does not wait for the other probe's forward-containment certificate: a
positive source must satisfy every original predicate, but need not classify
every possible source solution first. Without that certificate, a failed or
rootless proposed system cannot prove nonexistence of the original branch.
The positive-source probe completes all 13 controls in a 213.82-second process,
peak RSS 2,364,211,200 B, zero swaps. All 778 remainders vanish, and the exact
discriminant is positive: the proposed quadratic has two distinct real roots.
This proves positive source solutions through the fully replayed real affine
map, not source-ideal equality or a branch census. Its worker and watcher have
ended. That probe itself does not materialize canonical source inputs or F.

Work key `theory-source-and-cut-mua1x9mJ` retains the fixed sources and logs.
The follow-up reuses the finished proposal probe's unchanged fixed source to
materialize both complete exact inputs and exercise the existing strict
artifact writer/reopen boundary with proposed field coordinates. Its small
nested-field preflight passes. Actual coordinate progress and a one-second
stack sample expose costly QQBar binary composed-polynomial work during image materialization.
That sample is not a full profile. A small known-field image experiment instead
uses an exact rational annihilator, checks its remainder in the original field,
enumerates its complete exact roots and selects the unique rigorous embedding
image. All 52 before/after controls pass over the small conductor-4 and
conductor-68 towers, not the selected conductor-204 tower,
in a 5.48-second process, peak RSS 849,690,624 B, zero swaps.

The full known-field candidate materializes both roots and all 34 b/conjugate
coordinates in 44.506 seconds, with 67 actual coefficient-image checks in the
conductor-204 field. This retains exact annihilator/remainder, complete-root
and unique-embedding checks; the ambient quadratic source quotient has rational
dimension 256. The original image path remains unfinished, so this is not a
completed before/after timing ratio. The candidate reaches the next expensive
stage: constructing the explicit relative coefficient home and replaying its
53 distinct inputs (632 occurrences), without returning strict acceptance.

The image-only candidate is stopped during its subsequent explicit-coordinate
replay, after 1,142.21 seconds total, peak RSS 13,960,380,416 B, zero swaps.
It has returned only four of 53 coordinate checks; several successive mixed
checks take about 230 seconds. Its full source writer never returned. The
worker and watcher are closed, with all logs retained. This is neither source
rejection nor completed artifact performance qualification.

The complete primitive-basis probe reuses the existing rational quotient-
coordinate solver and proposes `sqrt(17)*b(1)*c+c` as a source-field generator,
where `b(1)` is the coordinate at group element one. For each exact root,
the generator has minimal-polynomial degree 128. Its powers are independent,
span all 632 source/conjugate input occurrences and satisfy an exact recurrence
equal to that minimal polynomial. The solver checks the full rational matrix
identity and every quotient-coordinate reconstruction in ambient dimension
256. This proves a degree-128 source subfield, not a claim that it is the
smallest or fastest possible representation. A span miss would only reject
the field proposal.

Both complete inputs pass the unchanged native strict writer and subsequent
load using this proposed field. Each use independently checks a faithful
embedding, all 53 distinct source/conjugate values and all 341 original source
equations. Both 127,972-byte canonical files equal their original complete
proposal bytes. The field proposal is untrusted input, not a shortcut around
any predicate. A negative control changes one b value and its supplied field
coordinates together: image checks pass, but the original Fourier equation
rejects it at equation two; no invalid output is created and the first accepted
file remains unchanged. Four complete equation replays return, two per source.

| Complete probe stage | First source | Second source |
| --- | ---: | ---: |
| Exact rational source-basis construction | 5.382 s | 4.756 s |
| Strict source write | 120.962 s | 121.490 s |
| Strict source reopen | 121.831 s | 121.451 s |

The complete driver passes all 299 checks in 818.04 seconds, peak RSS
5,117,100,032 B, zero swaps, and ends normally. Its common exact-image stage
takes 44.046 seconds for both roots and all 34 b/conjugate coordinates. These
are stage measurements within a complete source-artifact test, not complete
category-construction or search timing. The small rational-basis preflight
passes after correcting a diagnostic top-level scope error; no selected source
mathematics was rerun for that harness correction.

After that complete positive result, the original artifact baseline is stopped
during coordinate 25 of 34: 2,772.08 seconds total, peak RSS 16,539,107,328 B,
zero swaps. It was actively computing, not proved hung. It never returned
complete images or a strict artifact; its stopped state defines no whole-path
before/after ratio. All workers and their passive watchers for this experiment
are closed. Native polynomial dumps remain in raw logs; the final candidate's
watcher filtered them to bounded structured progress without altering the raw
record or mathematical computation.

Work key `theory-source-and-cut-mua1x9mJ` retains `artifact_basis_probe.jl`,
`artifact_basis.zsh`, `artifact-basis.log` and `artifact-basis-result/source-1.json`
and `source-2.json`, alongside the unchanged fixed `proposal-source` and the
earlier stopped logs. Complete untrusted proposals were written before field
qualification; they are input artifacts, never partial solver resume or
standalone scientific authority. The accepted source bytes contain no cached
field-acceptance result. Efficient reopening in this experiment uses a freshly
checked, explicitly supplied coefficient home; the existing public Python/CLI
path has not yet integrated its construction. No diagnostic driver or Z17
odd-target guard is adopted on main. Complete F, public category verification,
scoped identity and any novelty assessment remain outstanding. Exhaustive
source coverage remains parked and cannot be inferred from these two positives.

The literature check is scoped: [Evans--Gannon, Proposition 6 and Table 2](https://arxiv.org/pdf/1208.1500v1)
give the explicit cyclic classification through n=13, not Z17. [Izumi's
classification framework](https://arxiv.org/abs/1512.04288) reduces the
irrational-dimension case to explicit polynomial equations; that statement
does not solve every such system. This is not an exhaustive literature/DB
novelty audit, and absence from those tables is not novelty evidence.
