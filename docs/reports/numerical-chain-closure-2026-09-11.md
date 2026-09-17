# Numerical workspace, context and review closure

## Result and scope

The [necessity review](numerical-chain-necessity-review-2026-09-11.md) led to
repairs in existing numerical owners. The earlier
[consumption change](numerical-result-consumption-2026-09-11.md) removed binary
archive retention and repeated physical revalidation during measurements.
This increment accounts for complete-path workspace, restores unfinished
research, and connects due reviews in the existing DSH surface. It introduces
no scheduler, agent dispatcher, workflow module or replacement `first_round`.

Scientific choices remain with the numerical agent: which instance to study,
what to measure, which sizes to compare and which conditional scaling
assumptions to assess. C owns accepted jobs and operational observations.
Its execution implementation is unchanged in this increment. An elapsed-time
or RSS estimate overrun does not terminate a calculation.

## Memory is a conservative upper estimate

Observation estimates count the states and energies actually loaded, not an
unused archived dense Hamiltonian. Separate allowances cover live double
precision contraction arrays, local operator bases, projected matrices,
Schmidt/SVD work, Python/JSON output and runtime headroom. Physical observables
can require complex128 even when the original diagonalization is real.
The text catalogue retains no NPZ payload. Explicit physical revalidation
keeps its larger workspace preflight; ordinary bound-frame loading does not
rebuild H or recheck all eigenpairs.

A real complete-path experiment exposed an omitted cost: complex PRIMME
adaptive windows retained native/allocator memory across different block
widths. The initial measured peak was 1,756,102,656 bytes against an estimate
of 1,599,254,016 bytes. Independent fixed-width repetition stabilized; Python
allocation tracing and explicit garbage collection did not explain or release
the retained RSS. The inspection used the pinned PRIMME 3.2.3 source. This is
not evidence of an upstream memory leak.

The solver now allows for earlier distinct PRIMME allocation widths once each.
Same-width repeats do not repeatedly increase that allowance. The research
worker retains only an allocation estimate per solver/dimension/dtype shape,
not states or native handles, when budgeting subsequent observations. A fresh
analysis worker has no prior solver allocation history.

The next larger run exposed two excessive estimates. An unexecuted probe's
allocation had been charged as already executed work; a polynomial complement
probe reused an eigensolver basis estimate. Executed and attempted maxima are
now separate. The complement estimator counts the actual retained-frame and
polynomial recurrence buffers. Its arithmetic, probabilistic acceptance rule
and spectral meaning are unchanged. These fixes permit the bounded large
case's probe and later observations within the declared allocation.

The final memory source is `190c992254a3352372188ab680ac6b05aa40ff33`, retained
under work key `numerical-memory-qualified-he6ju1vz`. Seven cases run in fresh
processes, sequentially with explicit 4/8-thread settings and 6 GiB per-case
allocation. Sampling every 50 ms covers solving, saving, measurements and
freezing/reopening. Each dense case runs twice in one research worker.

| Case | Dimension | Threads | Seconds | Peak RSS GiB | Upper estimate GiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Real dense | 1,024 | 4 | 0.593 | 0.182 | 0.334 |
| Complex dense | 1,024 | 8 | 1.731 | 0.262 | 0.350 |
| Real LOBPCG | 65,536 | 4 | 6.000 | 0.781 | 0.892 |
| Complex PRIMME | 65,536 | 4 | 16.243 | 1.634 | 2.855 |
| Real PRIMME | 262,144 | 8 | 27.011 | 1.311 | 5.900 |
| Complex LOBPCG | 65,536 | 8 | 17.868 | 1.450 | 1.539 |
| Real qutrit LOBPCG | 6,561 | 4 | 0.900 | 0.172 | 0.203 |

All seven measured peaks fall below their estimates; total driver time is
78.956 seconds. Sampled CPU use reaches 1.04--3.27 cores across these cases.
Thread allocations are ceilings, not a claim that every phase saturates them.
All analytic ground energies pass; the dense spectra match the complete
product-spectrum oracle, selected entropy is zero within 1e-7, and each
original study reopens. All physical arithmetic and saved arrays remain
float64/complex128. No binary payload remains in the catalogue.

These are onsite product controls, including an 18-qubit 9-by-1 instance and
eight qutrits. They qualify selected complete-path memory estimates, not new
interacting two-dimensional convergence, manifold coverage or FSS. The upper
estimate is deliberately loose on some allocation shapes; it is not an exact
RSS forecast or a proof over every native implementation. Earlier failed
qualification roots and native-allocation probes remain retained under
`numerical-memory-9c5ydv6a` and `numerical-memory-final-g_s41hyc`.

## Continue the existing research context

The trusted launcher accepts `--numerical-context` only for the numerical role.
`study_handoff` reopens the original unfinished checkpoint with the identical
physical task, policy and history bindings. Plans, completed attempts,
measurements, size analyses and original arrays are copied into a fresh root;
the previous run is unchanged. No solve or solver checkpoint is restored.
Frozen analyses continue through existing immutable blind-history inputs.

Uncollected C jobs require the original connection and request identities.
Already collected frames can be measured without a live connection. Changed
inputs, policy, missing job identities, linked files and uncheckpointed output
files are refused rather than silently omitted or rerun. Ordinary context
restoration and C reconnection have distinct purposes and retain one owner each.

## Review through the existing harness

After a numerical agent turn becomes idle, the existing DSH run surface
follows C's next review time. It polls at most 30 seconds apart to notice an
uncollected terminal result. The same agent receives a prompt to inspect
allocation, initialization and all new numerical log pages, record its review,
and choose subsequent science. The timer itself only reads operational state.
It never submits, acknowledges, collects, cancels or freezes scientific work.

Shortened review intervals take effect immediately. An ignored unchanged
reminder waits for the declared cadence. Provider failure stops further
inference in that session while accepted jobs continue. This is not a service
that restarts exited agents; trusted relaunch uses the retained context.

Four focused DSH controls pass in 25.94 seconds. Two hold real dense/partial
solver process groups during an operator-only fault injection. The scripted
agent receives startup and periodic prompts, reads progress pages and records
two reviews. Missing output leaves initialization explicitly unconfirmed.
Injected provider failure disposes the agent worker while C remains running;
after releasing the hold, a fresh host restores the context, reviews terminal
output, collects the unchanged producer and continues measurement and size
analysis. This establishes the connection and failure semantics, not the
quality of an autonomous physical interpretation.

## Delivery qualification

The final receiving source is `ecc9eeb2dc9d890dabb53facd2f6129db39d37b3`,
joining numerical `5958c7dd` with full-chain `24430a65` on the isolated local
branch `integration/numerical-chain-closure-20260911`. Work key:
`numerical-chain-receiving-lwwjp23e`.

| Check | Result |
| --- | --- |
| Affected Python scientific, archive, context and C tests | 306 passed, 95.246 seconds |
| TypeScript build and DSH suite | Build and 48 tests passed, 62.272 seconds including build |
| Ordinary G0/G1 | Passed, 267.298 seconds |
| Seven original collections, with eigensolvers disabled | Reopened; all 824 files unchanged, 0.446 seconds |
| Numerical/receiving source comparison | 1,231 paths checked; only three preserved lattice-owner files differ |
| Final versus memory-qualified implementation | Nine memory-path owners exactly equal |

The first ordinary gate stopped at a local dependency-scaffolding privacy
finding: an absolute `node_modules` symlink was an untracked file rather than
an ignored directory. Replacing it with an ignored directory of relative
third-party links fixed the finding without changing source. The gate then
passed. No scientific test failure was suppressed. Privacy self-test, source
lifecycle, task-ledger and documentation-link checks also pass.

The receiving merge preserves current lattice authoring code and the latest
microscopic, physical-parent and excitation-construction research. Its task
ledger retains the receiving parent's full history and appends missing
numerical events through the canonical writer. Final report/task updates do
not alter qualified executable source. The active full-chain worktree remains
independently owned at `24430a65`; it has not been switched or overwritten.
No push or remote merge is part of this increment.

The next scientific task is a useful interacting size/geometry study that
tests adaptive coverage, cost and conditional scaling together. Broad adaptive
adversarial tests and earlier large ED results retain their original scopes;
these operational controls do not replace them.
