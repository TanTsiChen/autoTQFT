# Z14 constrained-seed and exact-invariant route audit

Date: 2026-09-02

## Outcome

The four frozen first-branch misses exposed a proposal/solver-route weakness,
not a Z14 obstruction.  Exact cyclic automorphisms partition the 36 labelled
base branches into 12 three-member orbits.  Two source-informed but
answer-blind numerical routes now reuse the unchanged full residual target:

- independent phases preserve `b(0)`, every nonzero modulus, conjugation, and
  the even-order self-inverse sign at every iterate; and
- a linear-first route solves the complete real-linear image of equation
  (3.3), projects the seed into that affine space, and optimizes every source
  residual there.

On one matched 12-representative diagnostic, the phase route found five
numerical survivors and the direct linear route found three.  The direct
linear route used less work but lost two phase-route survivors, so it is not a
scientifically adequate replacement.  The selected next solver hypothesis is
phase refinement for basin finding followed by linear-space refinement for
precision, subject to a frozen matched experiment.

One adaptively selected Z14 numerical survivor was subsequently recognized as
13 exact algebraic coordinates, and the unchanged exact checker returned all
239 source residuals as zero.  That run was an interactive dirty-worktree
diagnostic with no atomic artifact, frozen revision, complete F presentation,
matrix-pentagon receipt, identity result, or retained root.  It is therefore a
high-value route observation, not retained scientific evidence and not a
category claim.

The reviewed implementation is commit `c631226e`. Its clean frozen-safe-copy
complete G0/G1 development gate passed. It adds no campaign, schema,
scheduler, persistence layer, or category shortcut. The gate is development
qualification only and grants no scientific or release authority.

## Exact structural reduction

For a cyclic group, every automorphism is multiplication by a unit modulo the
order.  The implementation compares the exact `(pairing,a,c)` branch data and
records a multiplier only when the complete tuple is carried exactly to the
other branch.  On the full Z14 branch denominator this gives 12 disjoint
orbits of size three and covers all 36 labelled branches exactly once.

This quotient is a solver coverage map only.  It proves that a full `b`
solution can be transported bijectively among the labelled members of the
same exact base-branch orbit.  It does not prove that an orbit has a solution,
identify completed categories, shrink the already completed 144-slot trial,
or supply novelty or census authority.

The phase parameterization uses six real phase variables for Z14.  The
linear-first parameterization derives its affine space numerically from the
complete Fourier and conjugation equations with `b(0)` fixed.  At 256-bit
working precision, the 36 branches split into 12 observed three-dimensional
and 24 observed four-dimensional real affine spaces.  The numerical rank gap
was large in the diagnostic, but these dimensions remain fixed-precision route
observations rather than exact rank theorems.

Both routes remain untrusted proposers.  Their objective contains the same
`1 + 3n + n^2` residual denominator as the exact target, and convergence does
not bypass algebraic recognition or literal-zero replay.

## Matched numerical observations

The matched comparison used one exact representative of each Z14 base-branch
orbit, the same six phase turns `0/13,...,5/13`, self-inverse sign one,
256-bit arithmetic, a 72-bit target, and the same iteration/evaluation limits.
No external category or database answer selected a seed.

| Route | Converged representatives | Residual evaluations | Wall seconds |
| --- | ---: | ---: | ---: |
| constrained phase | 5/12 | 6,915 | 29.99 |
| direct linear-first | 3/12 | 4,770 | 19.47 |

On this sample, direct linear-first used about 31 percent fewer residual
evaluations and 35 percent less wall time, but its three survivors were a
strict subset of the five phase survivors.  Performance therefore does not
justify replacing the phase route.

For branch `z14-plus-14-p1-q27-c1`, both routes approached the same numerical
root in a 512-bit/120-target-bit control: phase used 209 residual evaluations,
linear-first used 57, and the maximum coordinate difference was about
`1.26e-42`.  A separate 2,048-bit/480-target-bit survivor control showed 743
residual evaluations for unconstrained fine refinement, 170 for phase fine
refinement, and 118 for linear-first fine refinement.  These are local route
measurements only; they do not establish denominator-wide yield or a permanent
solver policy.

The resolution-aware stop now uses the second-order scale of the central
difference.  Fixed misses return a bounded `STALLED` state instead of consuming
an uninformative silent tail, while the high-precision positive controls still
reach their targets.  Progress reports the optimizer dimension, finite-
difference scale, residual decrease, last step, iteration, and exact residual
evaluation counts without granting scientific authority.

## Unretained exact diagnostic

The selected branch was `z14-plus-14-p1-q27-c1`, with the same phase turns and
self-inverse sign one.  After 8,192-bit refinement, all 13 unknown coordinates
were recognized in `QQBar`: one at schedule bound `(8,64)` and twelve at
`(32,128)`.  The exact target then returned its complete 239/239 residual
denominator after about 3,780.5 seconds.  Returning from
`complete_invariants` means every residual was literal exact zero under the
unchanged checker.

The diagnostic wrapper then began a second call to the same residual builder
on the same exact values.  It was deliberately interrupted because this replay
would have repeated the same FLINT polynomial factorization for no independent
assurance.  The interrupt status belongs only to that redundant second call;
the first algebraic recognition and exact validation had already returned.
The reviewed implementation calls the exact validator only once.

This diagnostic was not launched from a clean immutable checkout and did not
publish through a committed writer.  Its values must not be copied into a
database or treated as a resume unit.  A formal run must independently rebuild
them from the committed route and publish a complete exact-invariant artifact
atomically.

## Correctness and observability boundary

The public residual API still materializes every row for consumers that need
the full vector.  The exact validator visits the same equations in the same
order but rejects on the first nonzero residual.  It reports the exact
239-row denominator and announces each bounded `x` block before entering
potentially long `QQBar` arithmetic.  The complete Cuntz compiler forwards
this inner progress rather than presenting invariant replay as one opaque
outer call.  Progress callback failure remains verdict-inert.

An exact invariant is still only compiler input.  For this fusion-only target,
the next positive boundary requires complete exact `N/F`, a positive qualified
matrix-pentagon verification of those same bytes, exact identity/equivalence
accounting, and retained evidence.  No braiding is supplied or claimed.

## Controlled sequence and execution update

The later clean execution of exact commit `68c22497` completed the first item
below. It atomically wrote and deeply reopened a 7,032-byte exact-invariant
artifact after an independent 239/239 persistence replay; the artifact ID is
`cyclic-near-group-exact-invariants-sha256-393e14524d42427706511516bbeae6da4a69f3cb7a896da653dfce7becbf2721`.
Frozen commit `6e008955` is now executing the fresh artifact replay and
complete-F portion of item two. Neither execution update changes the
diagnostic status of the earlier dirty-worktree run or supplies a category
verdict.

Commit `c631226e` has passed the complete frozen-safe-copy development gate.
The remaining controlled sequence is:

1. Add only the minimum existing-owner execution seam needed to rebuild the
   fixed constrained-phase survivor from that commit, atomically retain the
   exact invariant, and deeply reopen it.  Do not introduce a new campaign or
   partial numerical resume mechanism.
2. Feed the reopened exact invariant into the existing complete Cuntz compiler
   with internal progress, then into the general matrix pentagon verifier and
   identity/evidence path.
3. In parallel, freeze a matched phase-versus-hybrid route experiment before
   changing the old 144-slot plan or opening its remaining 140 slots.
4. Treat any resource exhaustion, compiler failure, or verifier interruption
   as typed nonterminal evidence, never as Z14 nonexistence.

This exact-candidate follow-through is a high-value category-coordinate task,
but it does not suspend the higher-priority LLM-compatible symmetry search or
the whole-cluster repository contraction axis.
