# Native Hermitian requested-count integration

This increment implements an explicit `native_solver="primme"` option in the
existing adaptive ED consumer. The native library requests physical eigenpairs
directly, owns its internal search basis, and returns untrusted candidates.
The default remains the received LOBPCG/adaptive implementation. A shared
default cutover and retirement of `block_ritz` are separate receiving work.

The accepted source base is `4f8a02a41fc79b6e50fc83cb945c21fc01aa2c5d`.
This follows the [standard block-policy audit](standard-hermitian-block-policy-2026-09-10.md).
The scientific source is frozen independently for each experiment. Original
physical inputs, acceptance tolerances, independent counters and gap/subspace
assessors are unchanged. This report records local qualification, not general
convergence, a universal missing-state probability or a new physical phase.

## Numerical interface

The optional runtime is PRIMME 3.2.3 with NumPy 2.5.1 and SciPy 1.18.0. The
[pinned source reference](../SCIENTIFIC_REFERENCES.md)
records the native interface. Real symmetric actions dispatch to `dprimme`;
complex Hermitian actions dispatch to `zprimme`. The compiler owns Hermiticity
and real-action evidence. Initial vectors, native vectors, Hamiltonian and
preconditioner callbacks, residuals and saved arrays stay in `float64` or
`complex128`; the native internal precision is explicitly double and observed
in its convergence callback. Callback inputs and outputs are checked before
the wrapper could widen a wrong floating type.

`k` is the requested physical count. `ncv` is a separate bounded native basis.
The optional `native_max_matvecs` has Hamiltonian-column units, with a declared
default derived from the existing per-start allocation. Native block work can
cross that stopping limit; actual work and overshoot are retained. These are
not LOBPCG iteration counts. At most one continuation may use the remaining
allocation. The PRIMME path never falls through to a custom eigensolver.

Every returned column receives the existing independent pair checks. Partial
returns retain their actual count and may initialize the same start's next
call; they do not gain independent-start evidence. Sorting cannot establish
lowest indices. Missing ground partners and biased boundaries remain subject
to the unchanged independent count, complement and subspace checks. A partial
requested window stays unresolved, and a shorter partial return cannot replace
a larger valid retained frame. The Python wrapper does not expose its native
exit code, so array-count completion is not labelled native success.

`preconditioner="none"` disables iterative preconditioning while preserving
independent counting. A reference needed by the complete block counter may
still be constructed. The ordinary public study input, source binding and
archive reader accept this explicit option without a new physical contract or
an alternate study entrypoint.

## Adaptive precision and adversarial development

The first requested-count implementation recovered all 139 required spans in
the matched fresh cohort. Comparing every independently verified baseline
subspace then exposed 17 additional fine prefixes that had become unresolved.
They span nested/crowded spectra, closing gaps, logarithmic ladders and spin-one
local spaces. Native pair convergence at a fixed residual target was adequate
for their containing bands but inadequate for these smaller eigenspaces.
No invalid subspace was accepted, but the loss of useful recovery was a defect.

The consumer now uses its existing collective residual and gap uncertainty to
nominate stricter absolute residual work for a fine prefix. A returned gap is
only a work suggestion; it supplies no independent index or coverage evidence.
The final subspace tolerance remains `1e-5` and the physical pair tolerance
remains `1e-8`. Nominal targets beneath double epsilon times the action norm
are recorded and declined as an automatic work heuristic, not a theorem that
such precision is impossible or permission to accept an inaccurate span.

An intermediate policy recovered the 17 regressions and passed 116 controls
plus 104 new held-out cases, but failed the complete-cost test. The original
3-by-3 refinement was still running after 664.92 seconds, compared with the
baseline's completed 206.99-second stage. It was explicitly cancelled through
the execution owner; its trace and the preceding completed 2-by-4 archive are
retained. The interrupted stage has no completed numerical result. Its cost
regression is not hidden by the small-case cohort pass.

The final policy bounds exploratory precision work by the initial native
call's measured Hamiltonian-column cost within the remaining allocation. A
partial request or an unresolved independently counted band may still use the
full remainder. When a counted band already passes its frame check, precision
work on unindexed extensions is deferred; those returned states and observed
gaps remain available and unresolved. Broader coverage and additional precision
require further evidence/work. No physical states are removed by this rule.

The final controlled cohort additionally requires **every one of the 293
baseline-supported subspaces**. It recovers all of them and supports 17 further
prefixes under the same independent assessor. The 74 ordinary retained/matched
cases take 33.87 solver seconds versus 32.87 for the baseline. Both retain two
high-scale nonresults whose independent dense oracle cannot satisfy the
declared pair accuracy. They carry no useful-recovery requirement and are not
reported as solved. This is not a blanket native speedup across small problems.

An additional experiment applied stricter targets only below selected energy
cutoffs through PRIMME's public convergence callback. A native diagonal control
first exposed the pinned soft-locking path reusing a coarser convergence
threshold; explicit native hard locking repaired that isolated test. The
complete 418-case comparison still lost four previously verified spans in
three cases: `ising_disorder` at six sites/seed 1901 and eight sites/seed 1800
lost q=3, while `qutrit_clock` at five sites/seed 1901 lost q=12,15. The Ising
records' whole-frame residual uncertainty still obscures the small separation.
The qutrit observation stops at 16 states rather than the earlier 24 and lacks
the same expansion evidence. These are failures of the declared recovery
comparison, not permission to report the missing subspaces as supported.
The variant's 3-by-3 precision continuation returns no converged native pairs;
that empty return cannot provide replacement pair or subspace evidence. The
earlier larger frame remains retained. This is not a claim that a nonempty
returned eigenvector was fabricated or passed an invalid residual check.
It remains an immutable experiment and is excluded from the receiving source.
Its unused held-out plan was not executed after this rejection.

The existing `ed_qualification.compare_campaigns` mechanism now rejects loss
of **any** previously correct subspace. Previously it rejected only loss of
all such subspaces together, allowing useful partial regressions to escape a
green comparison. Known wrong baseline cuts are still excluded; unchanged
inputs, allocations and accuracy requirements remain prerequisites. The new
partial-loss control tests this condition even with an empty original minimum
required-count list. This strengthens the persistent numerical-agent testing
cycle rather than leaving the stricter check in this experiment's local script.

## Complete generated comparisons

Every campaign covers the existing family inventory: eight prescribed-spectrum
families, four Pauli models, and six local-space models including spin one,
qutrits, mixed local dimensions and fermions. The two-size small-case dimensions
range from 64 to 729. Independent oracles assess every supported prefix; no
oracle state, count or gap enters an ordinary solve.

| Policy/cohort | Cases | Ordinary/fault | Required ordinary spans | Result |
| --- | ---: | ---: | ---: | --- |
| Matched baseline | 106 | 74/32 | 139 | Pass; 293 supported spans |
| Direct native request | 106 | 74/32 | 139 | Initial obligations pass; 17 additional baseline spans lost |
| Direct native held-out | 104 | 72/32 | 156 | Pass |
| Unbounded precision controls | 116 | 84/32 | 165 | Pass; subsequent physical cost rejected |
| Unbounded precision held-out | 104 | 72/32 | 136 | Pass |
| Selected bounded precision | 210 | 146/64 | 435 | Pass; all 293 baseline spans preserved |
| Selected held-out | 104 | 72/32 | 146 | Pass |
| Rejected energy-dependent precision | 418 | 290/128 | 1110 | Three recovery failures; four prior spans lost |

Thus the selected implementation passes 314 complete cases and 581 distinct
case/span recovery obligations, and supports 958 ordinary case/span pairs.
The larger 1,268-case development inventory includes the rejected experiments;
it is not a count of successfully converged spectra. Fault cases pass by
refusing incorrect assertions and may retain correct unaffected subspaces.
The two retained high-scale nonresults remain explicit. Their dense reference
accuracy cannot support a positive useful-recovery obligation at the declared
precision.

Matched baseline/native runs have identical physical inputs and all 106 oracle
matrices, spectra and state arrays. The later rejected native comparison also
preserves all 314 predecessor oracle/input sets. Prospective seed groups
1400/1401 through 2000/2001 are recorded with each plan. After a counterexample
guided a change, the next policy used new seeds. The unused 2100/2101 plan stays
unexecuted. The subsequent four-thread resource qualification used 2200/2201:
all 418 cases passed, including 104 fresh cases and all 958 previously supported
case/span pairs. The next unused seed block begins at 2300. Its separate
[execution report](local-numerical-parallelism-2026-09-10.md) retains the scope.

## Original physical costs and evidence

These are the original real-symmetric 2-by-4 and 3-by-3 inputs, with dimensions
65,536 and 262,144. Both retain initial count 8, maximum count 32, minimum count
16, two independent starts, padding 8, maximum iterations 160, the same exact
count options and scientific tolerances, and a 16-GiB allocation. Native
solver and preconditioner selection are explicit. No physical sector or term
is removed, and no global Hamiltonian is materialized.

| Original input / implementation | Complete solver seconds | Stage seconds including archive write | Supported counted subspaces |
| --- | ---: | ---: | --- |
| 2-by-4 / baseline | 168.15 | 168.56 | q=3,7,8,9,13,16 |
| 2-by-4 / selected PRIMME, preconditioned | 73.44 | 73.90 | q=3,7,8,9,13,16,24 |
| 2-by-4 / selected PRIMME, no preconditioner | 110.58 | 110.99 | q=3,7,8,9,13,16,24 |
| 3-by-3 / baseline | 206.36 | 206.99 | q=18 |
| 3-by-3 / selected PRIMME, preconditioned | 323.42 | 324.03 | q=18 |
| 3-by-3 / selected PRIMME, no preconditioner | 811.62 | 812.10 | q=18 |

All rows retain 32 states. Timings include
compilation, reference setup, native work, precision continuation and checks;
the stage column additionally includes CLI/archive work. They are single local
observations made with one allocated thread. They do not rank multicore
algorithms or establish the best allocation. Larger-size and parallel
qualification is required before a general backend choice; the
[local execution audit](local-numerical-parallelism-2026-09-10.md) extends that
comparison and distinguishes kernel from task parallelism.

Reference-preconditioner actions take 52.22 of 73.44 solver seconds on the
selected 2-by-4 run and 247.13 of 323.42 on 3-by-3. The 3-by-3 uniform precision
continuations return only nine checked native candidates at each start. The
larger original 32-state frame is retained, with its independently counted
18-state band. The extra precision work has not improved that retained
subspace evidence. This measured cost regression prevents a general default
cutover, despite the 2-by-4 improvement.

The counted 18-state band is a finite-threshold numerical subspace. It is not
an exact ground-state degeneracy or a thermodynamic gap. These two original
physical inputs are not asserted to be a comparable finite-size scaling
series. Finite-size inference remains conditional on the separately qualified
family, coverage, uncertainty and fit checks.

## Validation and delivery

The original development inventory's 6,366 saved arrays are exclusively
`float64` (4,374) or `complex128` (1,992). Nineteen completed physical archives
reopen with eigensolves disabled, preserving all 76 original files. Six matched
saved-frame comparisons preserve every selected baseline-supported subspace:
maximum energy difference is `6.45e-12` and maximum subspace leakage is
`2.75e-8`, within the unchanged `1e-8` energy and `1e-5` subspace tolerances.
These checks qualify those saved frames, not all experimental policies.

The selected native source passes 161 affected numerical/consumer tests. The
final stricter campaign comparator passes its complete 27-test suite, including
the new partial-loss control. The resulting distinct affected inventory has
162 tests. The frozen delivery G0/G1 gate passes. An initial gate attempt in a
numerical-only runtime lacked the repository's SAT dependency; that failed
attempt is retained, and the successful gate uses the existing full repository
test environment without changing a running numerical job's packages.

Representative native/refinement, wrong-state and synthetic native-failure
preflights precede the C launches. Normal and failed-observer runs preserve
bitwise-identical scientific arrays in those declared controls. Complete jobs
run from frozen C sources in compute sessions with separate passive watchers;
explicit cancellation/stop decisions and interrupted stages remain retained.
Execution success alone never supplies scientific acceptance.

The selected scientific source manifest is
`1f128abec61124954dd9bf7f6d60685bbef859f72abd69e52600012b574b3b9d`.
The delivery freeze is
`fab3db3d5e22de68f5509a2b30ee92d1352a53ee308aa34446c4ee08fbc4075d`.
Its numerical physical source closure matches the selected solver source;
only the independent campaign-comparison function changes in the qualification
driver. Case generation, ordinary solves and the scientific assessor bodies
remain unchanged. Documentation is completed from the retained results.

The local evidence work key is `numerical-native-block-o3gf2vgh`. Frozen
requests, source snapshots, all complete and interrupted attempts, native
runtime binding, plans and derived comparisons remain outside the checkout.
The earlier implementation and documentation patches passed an application
check at full-chain source `c70b452d30be6f4ae1be67f62252825479178f4a`.
The subsequent C/shared-consumer changes require a fresh receiving check;
the concurrent full-chain structured-result and module-resolution repair at
`0ef1da57` is reused for the local integration tests. The task ledger is
delivered as event bodies for its normal writer, without replaying sequence
numbers. Shared default selection, complete receiving and eventual custom
fallback retirement remain distinct work.
