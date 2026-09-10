# Adaptive low-energy manifold qualification

This D increment separates convergence of the requested state window,
stability of each candidate subspace, observation of exterior levels, and
independent finite spectral counts. It also connects these distinctions to
the numerical study, retained arrays, blind history and frozen analysis.
The scientific contract is the
[first-round numerical protocol](../design/first-round-numerical-protocol.md#adaptive-solver-and-candidate-evidence).

The implementation is in the independent `research/low-energy-manifolds`
worktree, based on integrated `4575bb44`. A separate combined checkout includes
the ED study changes through `bd494b4a` and C's execution-provenance correction
`5ead051a`. The original D worktree, completed experiments and concurrent
study/theory worktrees are preserved.

## Solver and evidence decisions

The shared optional low-energy policy selects `solver: adaptive`. The direct
solver's historical `lobpcg` default remains available. Adaptive working width
is `max(requested + block_padding, 2 * requested)`; every working column enters
the memory and method preflight. Auxiliary columns are iterative workspace.
Only the prescribed first requested columns can be returned, and all must
pass residual and whole-frame orthogonality checks. A failed column is never
removed or replaced by another column to make an attempt pass.

Each independent start receives a bounded sequence:

1. LOBPCG receives `max_iterations` iterations.
2. A finite complete working output that fails requested-pair checks may seed
   a continuation of at most `min(40, max_iterations // 5)` iterations. The
   complete working block is reused only in memory. All requested pairs are
   checked again; this continuation provides no independent-start credit.
3. Continued failure may use block residual Rayleigh--Ritz search with a
   declared basis cap, default 128. It receives the remaining part of a second
   `max_iterations` allocation. The total per start is therefore at most twice
   that allocation, across two kernel kinds and at most three calls.

This bounds requested iteration allocations. Initialization, native
postprocessing and pair verification are additional operator actions whose
costs remain recorded.

The residual search uses full physical vectors, orthogonal residual expansion
and thick restart. It has no physical-sector restriction or approximate-state
locking. Fixed tall buffers avoid the large conjugate-array temporaries found
in the first experiment. Its numerical linear-algebra ingredients are scoped
to the [registered SLEPc references](../SCIENTIFIC_REFERENCES.md); this is a
small local implementation, not an execution of SLEPc or a claim of universal
convergence.

Each window round has its own deterministic random streams. Skipping an
unneeded comparison or adding a retry cannot change a later round's seed.
Independent starts are delayed until a candidate has the requested exterior
levels and observation floor. A complete pilot, explicit minimum window or
applicable independent interval count can raise that floor. A qualified
candidate can stop the search even when a nested candidate remains unresolved;
every observed competing prefix remains in the result.

For each q, comparisons use the whole q-dimensional subspace and its nearby
exterior energies. Rotation of individual vectors within a degenerate
subspace is allowed. An unrelated higher excitation cannot invalidate an
otherwise stable lower subspace. Residual margins use the selected prefix and
first exterior level, rather than every distant returned excitation.

A checked boundary subspace without an exterior state remains unisolated.
A failed larger solve can compare previously accepted prefixes, but cannot
contribute a newly accepted state or failed exterior column. Empirical probe
allocation remains an explicit policy choice. Default stopping does not
claim to enumerate every low-energy manifold at every scale; pilot selection
and the minimum observation window remain substantive study decisions.

## Independent finite interval counts

For rational Pauli tensor Hamiltonians on a complete qubit product space,
the new counter constructs a deterministic commuting reference. It accounts
for dependent-product signs and every reference character with its full
physical multiplicity. If the complete character set exceeds its cap or
workspace, it returns unavailable with zero counted characters. It never
turns a sampled histogram or selected symmetry sector into a physical count.

An exact rational norm bound on the remaining terms can separate reference
bands. The resulting statement is an exact finite count below a named
rational energy threshold. A nonseparating bound is inconclusive. The count
does not consume Ritz vectors, a target label or an expected ground-state
multiplicity. It shares the qualified physical tensor compiler; the separate
geometry/Pauli qualification audit is independently implemented.

Returned energies and residuals are compared with the counted intervals.
Consistently missing a member of a counted low band is a conflict even if
independent starts and larger blocks reproduce the same omission. Such a
conflict prevents candidate allocation. A q-state frame inside a counted
q-state interval can additionally receive a floating residual/separation
subspace estimate. The metadata reader rechecks that scalar estimate and its
status from the retained energies, residuals and exact endpoints.

The exact count, floating subspace estimate and empirical start/block checks
remain separate evidence. Generic `coverage` stays `unresolved`; no exact
ground-state degeneracy, thermodynamic gap, phase or universal lowest-index
certificate is inferred. Unsupported Hamiltonians retain that limitation
explicitly. The count method's exponential character denominator is bounded
and visible, not a general polynomial-time spectral counter.

## Experiments that determined the policy

The preceding
[padded-window qualification](low-energy-excited-window-qualification-2026-09-09.md)
resolved six of seven prescribed windows. The tiny-field excitation window
still failed. Increasing its working width to 32, 48 or 51 columns, or growing
through those widths, did not resolve it within the declared native budget.

Small complete-spectrum controls supported the residual search: all ten
tiny/weak combinations of working width and basis cap agreed on the requested
ordered energies and four-state subspace with the complete reference.
The first large implementation exceeded its 4 GiB C
allocation. Fixed buffers reduced the later large probe's measured peak to
1,971,191,808 bytes, but its two 200-iteration attempts still failed after
135.25 and 368.44 seconds. The residual kernel therefore remains a fallback.
Lower memory alone did not establish a useful large-system solver.

A first adaptive cohort exposed another failure: using the number of actual
attempts to select seeds changed later initial blocks when comparisons were
skipped. Its weak 18-qubit window failed at seed 2; an additional residual
search also failed. Later growth exhausted the job's 1,800-second allocation.
C retained `TIMEOUT`, the original request and logs, and no complete numerical
archive. This outcome remains evidence against that source/policy combination.
The peak was 3,546,791,936 bytes. A native phase also exceeded the earlier
32-working-column memory proxy, motivating the separate 40-column native
estimate and fixed-buffer residual estimate.

A predeclared same-seed control tested a short continuation before another
kernel. The weak 18-qubit seed-2 attempt failed after 200 iterations and passed
all eight requested pairs after 40 more iterations, taking 164.48 plus 33.26
seconds. Its complete solve/reopen/independent-audit stages passed. The
tiny-field control still failed after the same 200+40 allocation. These two
outcomes support a bounded continuation followed, when needed, by the
residual fallback. They do not justify changing seeds until a favorable
answer appears, accepting failed pairs, or raising the total budget silently.

## Final qualification

The final combined compute snapshot has manifest SHA-256
`da0a74a0d79de5d849028422c91781327c387e0e2659223c384abbe4e616a4ec`.
The self-progressing C protocol retains the original seven physical inputs,
the original tolerances, two independent starts, an initial count of 2,
maximum count of 12 and minimum observation count of 8. It additionally
declares an iteration-exhaustion control, an automatic-width/physical-count
control and the difficult fixed-window seed. All ten controls and their
solve/reopen/audit stages share a serial 1-thread, 4 GiB allocation.

All 30 stages complete in 1,583.97 seconds, with a sampled process-group peak
of 2,341,830,656 bytes, about 2.18 GiB. The request binding is
`0e38c91c0e7723123c5624df3a5a19bd2077e89731e6fc0eae7a99ed22aba846`;
the collected result binding is
`ba6535e17416314fcc66443622f7bc175f869e2c1dbc1f10f4a818ff7eeb8759`.
All seven original physical input files are byte-identical to the preceding
padded controls. Every declared outcome, including failures, is retained.

| Physical control | Returned states / window | Empirical candidates | Solver seconds |
| --- | --- | --- | ---: |
| 2 by 2, tiny fields | 8 / stable | 1, 4 | 0.790 |
| 2 by 2, weak fields | 8 / stable | 1, 4 | 0.596 |
| 2 by 2, moderate fields | 8 / stable | 1, 4 | 0.514 |
| 2 by 2, strong fields | 8 / stable | 1 | 0.447 |
| 3 by 2, weak fields | 8 / stable | 1, 4 | 5.629 |
| 3 by 3, weak fields | 8 / stable | 1, 4 | 471.808 |
| 3 by 3, moderate fields | 8 / stable | 1, 4 | 410.647 |
| 3 by 3, weak fields, default working width | 8 / stable | 1, 4 | 352.432 |
| 3 by 3, fixed eight-state request, difficult seed | 8 / unresolved expansion | None | 306.461 |
| One-iteration exhaustion | 0 / failed | None | 0.021 |

Here stable means the declared empirical comparisons, not complete spectrum
coverage. All seven original windows now return eight checked states,
including the previously unresolved tiny-field excitation window. The five
complete small/medium references agree on ordered energies within `1.16e-13`
and on the four-state subspace within `4.14e-11`. Subspaces that cut an exact
degeneracy may rotate and do not receive a basis-by-basis agreement claim.

The two matched 18-qubit solver paths decrease from 666.73 to 471.81 seconds
and from 607.28 to 410.65 seconds, about 29% and 32%. They remove two premature
independent starts while retaining the same logical seeds for the remaining
four solves. These are measured runs, not a universal speedup or statistical
performance estimate. Their maximum admitted planning estimate is
2,911,201,024 bytes; actual C measurements remain the resource evidence.

With no explicit padding and minimum count 2, the independent physical count
raises the observation floor to 6. The solver then reaches an eight-state
window without a supplied target q. The separate physical audit counts
exactly four states below -16 and bounds their exterior separation; its
four-state floating leakage estimate is `1.58e-10`. The moderate-field norm
bound remains inconclusive. Its empirical q=4 candidate is not upgraded.

The difficult fixed-window control retains its original failed 200-iteration
attempt, a successful 40-iteration continuation and a separate successful
start. The continuation takes 29.94 seconds in the production implementation.
Because the control deliberately allocates no larger window, it correctly
retains unresolved expanded-block evidence despite its eight checked pairs.
The one-iteration control retains no accepted states. The final report
aggregator initially expected a subspace-check field on every outcome; it
was corrected to preserve its absence on inapplicable/failed outcomes before
writing the report. No source experiment or result was changed.

The independent D checkout passes 156 affected tests in 40.959 seconds; the
combined ED/C/D checkout passes 168 in 44.468 seconds. These include rotated
complex multiplets, complete independent Pauli matrix products, dependent
signs, consistent missing partners, count-budget refusal, continuation
allocation, failed requested frames, per-prefix stopping, resource preflight,
execution provenance and history corruption controls.

Ordinary G0/G1 passes in 284.17 seconds, maximum reported RSS 3,108,618,240
bytes and zero process swaps. Its repository-only source manifest is
`6cc0e6f67648b2540487443830b580967eaca181a35bca79b75fcde885834bef`;
all repository bytes match the compute snapshot. Two earlier gate launches
stopped during preparation: experimental drivers were included inside the
repository lifecycle scan, and the launcher then sourced the local Julia
environment from a directory without Git context, selecting no usable Nemo
environment. The successful launch uses the configured dependency depot and
the frozen Julia project. All original failure logs remain retained; no
production source or scientific assertion was changed to pass the gate.

A persistent combined C/D/E control computes a complete 256-dimensional pilot
and an eight-state partial frame at dimension 4,096. The latter retains
candidates 1 and 4, interval-count evidence and unresolved generic coverage.
A fresh context collects the original job, verifies its original request,
freezes deterministic analysis and validates the blind history. All 22
original producer files remain unchanged. Collection and history checking
forbid SciPy, array loading, solving, submission and runtime qualification.
This is consumer qualification, not another blind LLM interpretation or a
scientifically adequate size series.

All 19 selected earlier D archives reopen unchanged under the new reader in
3.201 seconds, with no new eigensolve or count. The retained F study and its
original blind history also reopen; a fresh collection verifies the original
request without rerunning its computation. All 91 checked original files
remain unchanged, including its failed larger numerical attempt. Completed
archives are not rewritten or retroactively assigned stronger evidence.
The subsequently completed F iteration study also reopens without SciPy,
arrays or solving: its 25 original files and four-study blind history remain
unchanged. It retains eight checked pairs and unresolved window evidence.
These are historical-reader checks, not a claim that the adaptive solver has
resolved that distinct physical input. A selected comparison on that input
follows the integration owner's handoff review.

Work key `low-energy-manifolds-d-20260909-jkx6ero8` retains protocols, immutable
sources, C requests/results, all experiments, independent audits, compatibility
checks and gate logs. The ignored worktree locator identifies that external
evidence. Remaining F work is a justified size/geometry series and assessment
of splitting, exterior gaps, competing interpretations and coverage limits.
Broader solvers, preconditioners and count methods require their own selected
inputs and qualification; useful scaling, TEE, modular/chiral extraction and
DMRG remain separate capabilities.

The D method implementation and qualification are complete for this initial
bounded consumer contract. Shared-source acceptance follows the independent
C review and integration owner's accepting commit. Its code and contract
patch applies to the current full-chain checkout at `5bca4e67`, preserving
that branch's C request provenance and E resource and
geometry behavior. The separately qualified combined source is the integration
reference; the concurrent full-chain worktree is not modified here. Task
events are handed off for replay through the ledger writer. No commit, push,
release, universal spectral certificate or phase result is produced.
