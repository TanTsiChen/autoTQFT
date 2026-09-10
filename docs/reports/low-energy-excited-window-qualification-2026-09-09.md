# Excited-window solver qualification

Status: bounded method comparison, adaptive qualification and G0/G1 pass.
Six of seven final windows are empirically stable; the tiny-field excitation
window and generic lowest-index coverage remain unresolved. This unit addresses the failed
excited-state windows retained by the [perturbation qualification](low-energy-perturbation-qualification-2026-09-09.md).
It does not change the physical contract, numerical quality tolerances or
generic lowest-index coverage. D remains responsible for solver and study
decisions. E has independently completed its partial-spectrum live-study
connection; this unit does not replace those shared entrypoints.

## Frozen comparison

The baseline is the complete D worktree snapshot with manifest
`51abb63ceef1959af4f31d6f0eef9447b2d7c483812e2d54a78f7e5f41fd7180`,
including the prior perturbation/window increment. The separate method probe
has manifest `647e8c591708ad277409b270f5ca900130c7deb77a56d391e43e10f8bf09e195`.
The qualified C executor owns each solve, archive reopen and independent
physical audit. Each job has one native thread, a 4 GiB allocation and a
1,800-second wall budget. Actual host headroom is checked before admission.
This is a local experimental allocation, not a new system-wide limit.

The same square-edge physical formula, weak fields and seed 4 compare four
prescribed requests: eight columns with 200 iterations; eight columns with
800 iterations; sixteen working columns with 200 iterations while returning
the prescribed first eight; and eight columns with 200 iterations and
`restartControl=4`. The ordinary setting is `restartControl=20`. No failed
column is removed selectively. Every prescribed returned column must pass the
unchanged residual and full-frame orthogonality checks. The matrix-free
operator and complete physical space remain the same in every arm.

These controls use the [SciPy 1.18.0 LOBPCG contract](https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.sparse.linalg.lobpcg.html):
initial block width, eigenvalue separation and preconditioning affect
convergence; the native routine returns its best residual block and exposes a
residual-jump restart control. The experiment measures which choice helps
these inputs. It does not establish a universally preferred solver policy.

The 2 by 2 cases first exercise the exact execution/progress path against a
complete independent spectrum, including a deliberately unconverged attempt.
The 3 by 3 case then has dimension 262,144; its independent audit checks the
physical action and the existing weak-field counting argument without forming
a complete Hamiltonian or providing a reference count to the solver.

The collected fixed eight-state weak 18-qubit results are:

| Working columns | Iteration allocation | Restart control | Returned-frame result | Solve seconds |
| ---: | ---: | ---: | --- | ---: |
| 8 | 200 | 20 | Failed | 81.71 |
| 8 | 800 | 20 | Eight checked states | 206.85 |
| 16 | 200 | 20 | Eight checked states | 137.10 |
| 8 | 200 | 4 | Failed | 80.93 |

The larger working block is about 34% faster than the successful longer
iteration arm on this input/seed, while using more memory. Its prescribed
eight states have maximum residual `7.82e-9`; several auxiliary columns remain
unconverged. The four arms and their reopens/audits take 520.48 seconds in C,
with a sampled group peak of 1,458,388,992 bytes. The four small successful
arms agree with the complete independent spectrum within `1.25e-14`; the
one-iteration control retains a failed empty frame. A successful fixed frame
does not itself supply independent-start/expanded-window stability.

## Implemented allocation

[`solve_matrix_free`](../../prototype/autotqft/realization/low_energy.py)
now accepts optional `block_padding=0`. At every round,
the native working block has `requested_count + block_padding` columns. All
working dimensions enter the memory estimate and `5 * working_count <= N`
method boundary before allocation. Padding is never silently clipped to fit.
If the remaining method/memory allocation cannot reach the requested study
window, the result remains unresolved with the preceding checked frame.

The native output must have the complete declared working shape and finite
entries. It is sorted, and the prescribed first requested columns all undergo
the unchanged eigenpair and whole-frame checks. Failed requested columns are
never removed or replaced by later columns. Auxiliary energies/residuals,
native warnings, working count and solve history remain attempt diagnostics;
auxiliary columns supply neither accepted states nor exterior-level or index
evidence. Saved arrays contain only accepted returned columns.

Independent starts and successive larger blocks retain their previous
comparison rules. No preconditioner, new eigensolver, partial-state resume,
symmetry restriction, target multiplicity or relaxed tolerance is introduced.
The standalone options path exposes padding; E's completed shared policy
continues to use its existing default and requires a scoped optional-policy
extension before live callers can request padding.

The implementation snapshot is
`52d788d8715749a195fac8e6f83cbfb3025beee756270ff85dee9ba2221e48f1`.
It passes 113 affected tests, including 48 D tests. New controls cover actual
real/complex reference agreement, unqualified auxiliary columns, failed
requested columns, malformed/nonfinite working outputs, memory and fallback
limits, and archive reopening without an eigensolve. Existing stable-omission
controls still demonstrate why empirical agreement is not index coverage.

## Adaptive qualification

The successor uses the same seven physical inputs, initial count 2, maximum
count 12, minimum observation count 8, 200 iterations per solve, two independent
starts, relative pair tolerance `1e-8`, subspace tolerance `1e-5`, ratio limit 0.1
and two exterior levels as the preceding perturbation qualification. The only
method addition is padding 8, with the corresponding 4 GiB execution allocation.
All seven outcomes, including unfavorable ones, remain required evidence.
Native LOBPCG retains its absolute stopping tolerance `5e-10`; the separate
returned-frame check also requires Frobenius orthogonality error at most `1e-8`.

All seven physical inputs are byte-identical to their preceding counterparts.
The final four C jobs complete all 21 solve/reopen/audit stages. Together with
the nine method probes, this unit retains six C jobs and 48 completed stages.
Operational success includes the deliberately retained numerical failures.

| Physical control | Previous returned count / window | Padded returned count / window | Solver seconds |
| --- | --- | --- | ---: |
| 2 by 2, tiny fields | 4 / unresolved | 4 / unresolved | 0.922 |
| 2 by 2, weak fields | 8 / empirical candidates 1 and 4 | 8 / empirical candidates 1 and 4 | 0.766 |
| 2 by 2, moderate fields | 8 / empirical candidates 1 and 4 | 8 / empirical candidates 1 and 4 | 0.628 |
| 2 by 2, strong fields | 8 / empirical candidate 1 | 8 / empirical candidate 1 | 0.547 |
| 3 by 2, weak fields | 4 / unresolved | 8 / empirical candidates 1 and 4 | 6.060 |
| 3 by 3, weak fields | 4 / unresolved | 8 / empirical candidates 1 and 4 | 666.730 |
| 3 by 3, moderate fields | 8 / unresolved | 8 / empirical candidates 1 and 4 | 607.281 |

The five complete small/medium references agree on returned ordered energies
within `8.89e-14`; four-state subspace leakage is below `3.81e-11`. The tiny
case's final four-state boundary is compared separately against its retained
complete reference without another eigensolve. Its requested excited columns
still fail quality. Larger auxiliary blocks do not solve that near-degenerate
excitation problem within the declared allocation; the earlier checked frame
and every failed attempt remain available.

Both 18-qubit cases pass six prescribed solves: two starts each at returned
counts 2, 4 and 8, with working widths 10, 12 and 16. The final comparisons
retain both one-state and four-state candidates. Their maximum returned
residuals are `7.82e-9` and `2.87e-10`. Complete C chains take 670.73 and
610.95 seconds, with sampled process-group peaks 2,271,346,688 and
1,954,430,976 bytes (about 2.12 and 1.82 GiB). The maximum working-block
planning estimate is 2,374,330,112 bytes in both cases; it covers these
observations without becoming a portable memory bound.

The fixed-window probe supports the measured speed comparison above. The
complete adaptive chains cost more than the earlier unresolved runs, and
small successful cases also take longer with padding. Native LOBPCG continues
working on auxiliary columns even after some requested columns converge.
Padding therefore remains optional. No broad speedup or optimal allocation
policy is inferred from these controls.

The independent weak-field physical counting argument still isolates exactly
four states below its named finite threshold; the new four-state numerical
leakage estimate is at most `1.58e-10`. The stronger-field bound remains
inconclusive. Neither count evidence nor stable starts promotes the producer's
generic `coverage = unresolved`, supplies a measured bulk gap, or establishes
a phase.

## Qualified integration corrections

Three related E fixes are reviewed from its immutable source manifest
`f986e10ee7acac5b5dad8c0e625defe8ddc4d76012cc23e7f7f8b2365c3e54db`:
strict physical-number/key parsing, preservation of original producer versions
when reopening under a later runtime, and finite-or-null failed sparse-solver
diagnostics with no accepted failed states. The current D failed-block growth
and `minimum_count` behavior remain. E's later shared-role implementation is
not imported into this independent solver worktree.

The first local source audit expected a mapping where E's manifest uses a
list and stopped before edits. The selected test import initially omitted an
example-path binding; that test-only error was corrected. Both outcomes are
retained separately from numerical solver failures.

## Validation, compatibility and handoff

Ordinary **G0/G1 passes** in 290.06 seconds, maximum RSS 3,278,176,256 bytes,
with zero process swaps. Its source manifest is
`04dada768b098443732d8881dfc3e302c04975eadcb9b57085f8c50064604faf`.
Numerical implementation and tests match the focused/compute snapshot exactly;
later report and task-note changes do not alter those sources. The gate runs
in its own tmux compute window with one passive observer, alongside the weak
control after aggregate headroom review. All D compute jobs, observers and
reservations are terminal/released at closure.

The unchanged public readers from D and E each reopen all **19 selected
archives**: five earlier matrix-free controls, seven preceding perturbation
controls and seven new padded controls. Each check forbids an eigensolve,
preserves every original summary and verifies unchanged artifact bytes. The
checks take 2.83 and 2.89 seconds, with peaks below 334 MB. This validates
archive compatibility, not new spectral coverage.

E's completed partial-study source has manifest
`29c58b8ce5f17f8981cf7e3cf32732616ab7a29d0dab3b56a4041e707355edb7`.
A distinct copy with only the solver increment and five added controls passes
**49 affected tests**, including its existing actual C consumer. Its manifest
is `dd95b43cc57556a61fdbce630f80edb8c9e09b3e5f55fb23180ecb668ca8a07a`.
The three solver bodies and prefix helper agree with D after accounting for
E's existing public helper name/docstring; the matrix-free action is byte-identical.
The E-facing patch passes `git apply --check` on that frozen baseline. E's live
worktree and policy remain unchanged. A combined E gate or new live research
episode is not claimed by this separate compatibility check.

Work key `low-energy-excited-d-20260909-tw608wfs` retains the protocols, six
source snapshots, C collections, comparison tables, failures, reader checks,
gate and handoff. The ignored `.autotqft/d-excited.json` locates it. The handoff
contains the full D delta, this smaller increment, an E-compatible solver/test
patch, and task notes to reconcile through the owning CLI. Original source,
numerical archives and earlier qualification records are unchanged.

Remaining D work is the tiny-field excitation case, general scalable
lowest-index/count evidence, and justified window/working-block allocations
across broader physical controls. E can expose the new optional allocation
through its existing typed policy; F still owns useful size/geometry scaling
assessment. No automatic scheduler, checkpoint mechanism, symmetry-sector
restriction, larger-size campaign, phase result, commit or release is added.

Concurrent theory was reviewed through `5fbd29af` and ledger 1395. Its new
equation-pacing/owner cuts and ongoing equivalence edits do not change the
physical inputs or numerical interfaces used here. The full Z13 verifier and
its separate arithmetic experiment remain independent and supply no new
complete category terminal for this unit.
