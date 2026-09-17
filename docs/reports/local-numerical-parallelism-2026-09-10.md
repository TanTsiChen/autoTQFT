# Local numerical execution and parallelism qualification

This work extends the existing C executor and its consumers. C0–C3 already
provide durable local tmux execution, frozen requests, shared reservations,
control and repeatable collection. They do not implement a cluster adapter,
an automatic ready-task queue or parallel scheduling inside a first-round
study. The receiving session continues to own shared-consumer integration.
Numerical development remains focused on actual solver capability, accuracy
and efficiency. C is exercised by selected real integration tests and is not
introduced as the default dependency of numerical development or testing.

## Design and repairs

The numerical policy decides what scientific work is useful and which
dependencies permit concurrency. C observes resources, admits a concrete
allocation, keeps the computation alive independently of an agent, records
resource use and applies supported controls. The operating system places
threads. Numerical libraries choose how to execute their kernels. These
responsibilities fit the existing design and require no new physical contract.

| Finding | Implemented change or remaining boundary |
| --- | --- |
| Host CPU headroom previously meant `os.cpu_count()`, ignoring competing work | The pinned `psutil` runtime samples actual per-CPU load over a nonzero interval, observes allowed logical CPUs where supported, and obtains available rather than total RAM. No performance/efficiency-core classifier or affinity policy is introduced. |
| An environment setting was treated as evidence of resource use | C records per-stage process CPU time, sampled active cores and process thread count beside wall time, RSS and the allocation. Actual use checks backend configuration; it does not rewrite explicit CPU reservations. |
| Preparation required a caller-supplied thread count, and qualification usually supplied one | An omitted ceiling uses currently available shared-pool capacity. Explicit ceilings remain available for concurrent jobs. Submission still checks the frozen request against fresh observations. |
| The first load-aware implementation treated momentary idleness as hard CPU capacity | An actual 8-thread request was refused when a 0.1-second observation estimated 6.789 busy cores on a 14-logical-CPU host. The repaired admission uses usable CPU capacity and the configured pool ceiling; sampled load guides planning and records contention without becoming a quiet-machine gate. |
| Some consumers discarded a caller's parallel allocation | The DSH worker relays the trusted numerical allocation through its explicit environment allowlist; isolated diagnostics use it; Python/Julia reference bridges no longer force one BLAS thread. |
| A diagnostic used wall seconds as an aggregate CPU-time ceiling | The CPU-time allowance now scales with the thread allocation; its original wall deadline and confinement remain. |
| The experimental standalone ED driver supplied a solver budget above its C grant | C now passes its memory allocation to compute stages. The standalone ED entry rejects a missing or excessive solver budget before solving, complementing the existing shared `numerical_jobs` budget check. Matched runs use equal solver/job budgets. |
| Telemetry or observation publication could abort useful work | CPU/RSS failures carry missing/partial diagnostics, and failed live-state writes are counted. They do not interrupt science. Process ownership is confirmed separately before release. CPU samples after a gap use the elapsed observation interval. |
| Memory and elapsed-time budgets killed live numerical tasks, including before the next declared stage | New requests mark estimates as planning-only. Overruns are recorded; all declared stages continue. Unknown wall time is accepted. No replacement implicit hard limit is added; explicit stop/cancel and genuine execution failures retain their separate meanings. |
| CPU previews silently shrank explicit grants and transient CPU use changed admission charges | Previews preserve explicit threads and memory, and report unavailable allocations. Admission uses fixed outstanding thread reservations; sampled load remains diagnostic. |
| Alive status and a short log tail were insufficient numerical review | Submission requests an early startup review. Periodic review has an explicit cadence, defaulting to 300 seconds independently of finish estimates. The numerical role can page complete numerical log lines and read quantitative residual/count/status fields, including earlier stages. Review acknowledgement requires observations and output/log references, and cannot change scientific parameters. |
| Memory admission charges existing reservations in full against available RAM | This remains conservative. Raw RSS cannot safely be credited as extra capacity; shared and reclaimable memory need platform-qualified accounting. |
| First-round sizes, independent starts and reference-block loops run serially | C can admit independent jobs concurrently. It does not yet partition one study into independently scheduled work. Dependence, memory and deterministic result assembly need qualification before changing those consumers. |

Pool and job budgets are local settings. The current experiment's 8-thread
and 28-GiB pool is one chosen allocation, not a portable default. A future
remote adapter must observe the granted compute host and use its scheduler;
the terminal/login host's idle resources cannot grant remote capacity. Local
tests do not qualify Slurm/PBS execution or reboot recovery.

## Actual kernel sizes

The original 3-by-3 physical Hilbert space has dimension 262,144, but its
reference inverse operates over 1,024 complete 256-dimensional blocks. Its
outer block loop is serial. Each small Hermitian diagonalization and each
block applied to a few vectors is a separate library call. Hamiltonian
matrix-free actions also contain serial group/chunk loops and array indexing.
The global Hilbert-space dimension is therefore not the dimension of a single
dense BLAS/LAPACK call.

The frozen shape experiment uses NumPy 2.5.1, SciPy 1.18.0 and Apple Accelerate,
with `float64` and `complex128` throughout. All products receive an independent
entry check; complete 256-dimensional Hermitian spectra receive residual and
orthogonality checks. Each matrix-product shape has two timed repeats at
thread allocations 1, 4 and 8. No acceptance condition requires a speedup.

| Operation | Measured mean active CPU cores with 4/8 allocated threads |
| --- | ---: |
| 256×256 block times 1, 8 or 32 vectors, real and complex | about 1 |
| Complete 256-dimensional Hermitian `evd`, real and complex | about 1 |
| 1024×1024 matrix times 32 vectors | about 1.9 |
| 1024×1024 matrix product | about 2.8 |
| 32×262,144 by 262,144×8 product | about 2 |

The small operations' throughput stays approximately unchanged from one
allocated thread. The larger operations use parallel execution. These are
measured behaviors of this backend and these shapes; they do not identify a
universal dimension cutoff or justify forcing every ED run to one thread.
In a separate allocation-2 control, Accelerate process CPU use reached about
three cores despite the supplied native environment limits. Treat those
settings as cooperative controls, and retain measured use rather than claiming
an OS-enforced ceiling.

The earlier complete four-thread 2-by-4/3-by-3 ED comparisons used only about
1.01–1.04 active cores on average. This is consistent with the many small
serial operations and does not demonstrate that every algorithm prefers one
thread. Standard-library selection requires matched complete-policy tests over
larger sizes and parallel configurations, including task throughput, CPU time,
peak/aggregate memory and independently assessed spectral coverage.

## Evidence and scope

The local evidence work key is `numerical-native-block-o3gf2vgh`. The numerical
source and original C monitoring experiment are frozen as `source-resource-v2`,
with manifest SHA-256
`f16f16b63392e483d17bb7e5922633002d86760570ec36cefaff3ce231a15946`.
Every prepared job separately binds its copied source, input and installed
runtime. Kernel records, complete physical archives, CPU observations and
control outcomes remain outside the checkout. The controller's first attempt
failed to JSON-encode a collected `Path`; the corrected controller recollected
the completed job and continued the existing prepared requests without an
eigensolve or duplicate dispatch. That operational failure is retained.

The matched physical experiment used `source-resource-v4`, manifest SHA-256
`f47fb76ea8b07d179657a7503678388b2d0339ee202f20773f01fb979539601a`.
Both physical solver and C job memory estimates were 8 GiB. The driver granted
eight threads for individual 2-by-4 jobs and four each for simultaneous jobs.

| 2-by-4 execution | C elapsed seconds | Sampled process CPU seconds | Peak RSS bytes |
| --- | ---: | ---: | ---: |
| PRIMME, eight threads | 80.28 | 79.89 | 911,572,992 |
| Baseline, eight threads | 175.73 | 181.11 | 1,846,509,568 |
| PRIMME, four threads, concurrent | 77.10 | 77.17 | 838,959,104 |
| Baseline, four threads, concurrent | 176.04 | 181.53 | 1,882,423,296 |

There are 75 retained observations with both jobs running, spanning about
75 seconds and averaging 2.01 active CPU cores in total. Their combined
per-job peaks observed during overlap reached 2,382,168,064 bytes; this is a
conservative sum of peaks, not a synchronized host-memory measurement. The
concurrent controller phase took 177.69 seconds, compared with 83.26 and 177.28
seconds for the separate phases. Competing local work changed across these
single observations, including an obsolete smoke process cleaned up during
the separate baseline run. They establish actual overlap and retained numerical
consistency, not a stable speedup estimate or an algorithm/default selection.

All 418 adaptive controls passed with four allocated threads: 314 earlier
controls plus 104 cases using fresh seeds 2200/2201. Every one of the 958
previously supported case/span pairs was required. The complete declared
cohort retained zero failures, including fault controls; C success alone was
not its acceptance predicate. The stage took 180.40 seconds, sampled 179.31
CPU seconds and peaked at 265,977,856 RSS bytes. The next unused seed block is
2300; rejected earlier experiments remain separate evidence.

Eight physical archive comparisons cover four/eight-thread runs and the
concurrent pair against their original one-thread counterparts. All retained
supported counts survive, including q=18 on the original 3-by-3 input. With
all eigensolver entrypoints disabled, public readers reopened the original
double-precision states; all 32 files remained byte-identical. The maximum
energy difference was 3.06e-12 and maximum supported-subspace leakage was
3.71e-9. These remain finite-subspace comparisons, not a GSD or thermodynamic
gap assertion. See `resource-frame-proof.json` and `resource-v4/` under the
evidence work key.

The subsequent resource/review correction has 86 passing focused tests,
including real tmux execution past deliberately underestimated memory/time,
dependent stage completion, preserved scientific bytes after observer failure,
periodic review without a heartbeat, and full pagination of 1,000 numerical
log events plus an incomplete live line. Follow-up controls keep invalid
numeric-field markers through both projections and preserve explicit producer
failure messages in paginated logs.

Ordinary G0/G1 passes on frozen `source-resource-review` in 263.68 seconds,
manifest SHA-256
`28df1678174bb25a40df31d657642f524c8d1e9b3942f382ff862fdf570d9610`.
The preceding gate invocation failed because its Julia verification-project
variable was missing; its record remains retained. A subsequent log-message
projection correction has its own passing focused check and structural checks.
Four actual DSH controls pass on the numerical source in 19.68 seconds.

A private receiving copy based on full-chain `ed0dffcb` preserves its newer
scientific protocol and model defaults. Its 107-test run found one stale
preflight expectation, failing both solver subcases: it expected C to shrink
an explicit 512-MiB request to the smaller numerical-policy budget. The corrected
test keeps the full C request and verifies both unchanged solver budgets;
the focused recheck passes. The other 106 tests passed in the original run.
The receiving TypeScript build and five actual DSH controls pass, including
model-default preservation, disconnect/reconnection, partial ED, module
isolation and thread-grant propagation. This is a proposed local delivery;
the active full-chain worktree is unchanged and has not accepted it.

## Remaining boundaries

The numerical session owns this local C review so that the full-chain session
can focus on lattice proposal and scientific workflows. Ordinary numerical
development does not acquire C as a default dependency. Selected real
integration controls qualify the shared boundaries.

An actual numerical agent must read logs/outputs, interpret progress and record
its review. C's independent periodic process sampling and durable due flags
cannot supply that interpretation. The current adapter does not automatically
wake an LLM or guarantee a reviewing agent is available: connecting scheduled
reviews to an authorized numerical-agent dispatcher remains open. Full-chain
consumes the resulting numerical assessment rather than duplicating every
solver-log review. Missing observations and overdue review never kill a solve.

Memory admission still conservatively charges complete outstanding reservations
against available RAM; measured overruns add a charge for new work while the
current job continues. Crediting already occupied memory requires qualified
platform accounting and remains open. There is also no ready-task queue,
parallel partition of one first-round study, cluster adapter or DMRG backend.
The next numerical method comparisons still need larger actual diagonalizations
and matched parallel workloads before choosing a general default.

The design uses standard telemetry and numerical-library interfaces. See the
[psutil API](https://psutil.io/api/),
[SciPy parallel execution documentation](https://docs.scipy.org/doc/scipy/tutorial/parallel_execution.html)
and [Apple BLAS threading API](https://developer.apple.com/documentation/accelerate/blassetthreading%28_%3A%29).
Library threading choices and observations do not establish eigensolver
convergence, complete low-energy coverage, an exact GSD or a thermodynamic gap.
