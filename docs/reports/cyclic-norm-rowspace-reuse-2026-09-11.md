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
QQ, a nonrational cyclotomic field and the actual Z17 relative field agree
exactly with dense RREF and preserve their input matrices.

The dense first RREF eventually returns in 1,153.629 seconds with rank 54,
19 degree-at-most-two rows and four linear rows. That elapsed-time diagnostic
is stopped during the subsequent original-row certificate stage: 1,311.85
seconds total, peak RSS 4,700,176,384 B, zero swaps. Its logs remain; neither
the complete quotient nor a source/category solution returned. The sparse
first RREF takes 32.333 seconds with the same rank/degree counts; its original-
row certificate is still running. The full exact reduced matrices have not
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
ended. It has not yet materialized canonical source inputs or complete F.

Work key `theory-source-and-cut-mua1x9mJ` retains the fixed sources and logs.
The certificate probe remains active. A follow-up reuses the finished proposal
probe's unchanged fixed source to materialize both complete exact inputs and
exercise the existing strict artifact writer/reopen boundary with proposed
field coordinates. Its small nested-field preflight passes; its full result
is pending. Each actual worker has one passive watcher. Complete F construction,
public category verification and scoped identity remain later obligations.
No new main-domain support, model allocation or category result is implied.

The literature check is scoped: [Evans--Gannon, Proposition 6 and Table 2](https://arxiv.org/pdf/1208.1500v1)
give the explicit cyclic classification through n=13, not Z17. [Izumi's
classification framework](https://arxiv.org/abs/1512.04288) reduces the
irrational-dimension case to explicit polynomial equations; that statement
does not solve every such system. This is not an exhaustive literature/DB
novelty audit, and absence from those tables is not novelty evidence.
