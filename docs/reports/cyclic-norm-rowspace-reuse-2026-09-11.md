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
