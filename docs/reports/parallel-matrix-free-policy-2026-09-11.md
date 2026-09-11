# Parallel matrix-free ED and the standard-solver decision

Row-contiguous Hamiltonian actions substantially reduce the complete cost of
the qualified large-block ED path. The default remains SciPy LOBPCG with its
bounded residual-search fallback. PRIMME remains an explicit standard Hermitian
option: a complete case-by-case comparison rejects replacing the default with
it. Accuracy, retained useful subspaces, memory and full cost are separate
criteria; aggregate pass counts cannot establish a replacement.

Evidence is retained under work key `numerical-local-control-xa0bkrwz`.
Compute comparisons use frozen `source-action-v3`; `source-numerical-v2`
adds paced row-progress publication without changing action arithmetic.

## Action and parallel allocation

The action converts a column-contiguous input block to row-contiguous storage
once, before repeated row gathers. Scalar Pauli and general monomial products
use disjoint row tasks. Each row keeps its original term-addition order and
the aggregate chunk scratch stays within the previous allowance. General
nonmonomial local products retain their existing tensor-action path.

The worker budget comes from the explicit execution grant, then the OpenMP
setting, then OS-visible CPU capacity. Work size determines how many workers
are useful; a small block can use fewer than its grant. The operator records
the grant and maximum actual workers. No core-type classification, idle-host
requirement, single-core performance prerequisite or reduced precision is used.
Real symmetric actions retain `float64`, complex Hermitian actions retain
`complex128`, and worker failure waits for outstanding writers before raising.

An actual 3-by-3 run generated 4.84 MB of mostly repeated action progress,
delaying complete-log review. Final code retains every action-return record
with its worker count. Intermediate row messages demonstrate startup and then
report long actions at a one-second cadence. Solver transitions, native
residual progress and failure records are unchanged. Frozen running jobs keep
their original logging behavior.

## Recovery and counterexamples

The fixed 522-case inventory spans eighteen families, with 362 ordinary cases,
80 deliberately omitted-lowest-state cases and 80 biased-boundary cases.
It includes nested and exact degeneracies, closing gaps, crowded exteriors,
energy scales/offsets, disordered spins, spin-1, qutrit clocks, mixed qudits,
fermion hopping/pairing and mixed fermion-qutrit spaces. Full independent
reference spectra and physical action checks assess accepted results.

Before/after row-action comparisons retain all 1,747 supported LOBPCG prefixes
and all 1,774 supported PRIMME prefixes, with unchanged physical bytes and
oracle matrix hashes. Each backend passes all 522 declared controls. Another
104 PRIMME cases at disjoint seeds 2302 and 2303 pass; the next unused seed is
2304. These are matched backend trials plus fresh controls, not 1,148 unrelated
physical models. Eight earlier physical comparisons reopen with eigensolves
disabled and all 32 original files unchanged.

The cross-backend join changes only `native_solver` and compares every verified
baseline prefix. PRIMME retains 1,627, loses 120 in 26 cases and gains 147
others. Twenty-four loss cases deliberately corrupt the native boundary;
LOBPCG's separate bounded fallback recovers useful states there. The two
ordinary losses are `energy_scale-qubits6-s2301-none` at q=4 and
`qutrit_clock-sites6-s1901-none` at q=15. The former retains a spectral gap
estimate but lacks the requested state precision; the latter stops with an
insufficiently supported exterior. Both remain unresolved, without false
acceptance. Their full inputs, arrays, summaries and record bindings remain
in `cross-native-supported-counts.json` and the original campaigns.

This is why an individual campaign pass, or the larger total 1,774, does not
qualify PRIMME as a replacement. The bounded custom fallback has demonstrated
recovery value. No custom eigensolver is added or expanded in this increment.

## Larger physical costs

The unreduced periodic 2-by-5 input has twenty qubits and dimension 1,048,576.
The 3-by-3 input has eighteen qubits and dimension 262,144. Both retain the
same couplings 1/4, 1/4, 1 and field 1/262144, with every microscopic state and
physical term. The adaptive policy declares initial/minimum/maximum counts
8/16/32, two starts, padding 8, nominal iterations 160, basis allocation 384,
quality tolerance 1e-8 and subspace tolerance 1e-5. Exact reference counting
has a 262,144-character allocation; this never selects a physical sector.

The original 2-by-5 LOBPCG path takes 2,555.30 s; its row-action counterpart
takes 798.03 s at the same eight-thread grant. Both perform 17,328 Hamiltonian
columns in 327 calls. Action time falls from 1,967.03 s to 153.17 s. Sampled
peak RSS rises from 16,696,508,416 to 18,728,386,560 bytes, within the 21-GiB
allocation. All 32 energies are identical, and the accepted q=32 subspace is
retained with comparison leakage 2.26e-13. The finer candidate prefixes remain
insufficiently precise; the whole adaptive window remains unresolved.

The original eight-thread PRIMME comparison takes 1,508.77 s and peaks at
10,304,700,416 bytes. It retains q=32 and additionally supports q=10,15,16,17,
with a stricter native residual target. This is a different accuracy/cost
outcome from coarse-band-only recovery. Complete reference counts account for
all 2-by-5 states in 2,048 sectors, independently of native convergence.

All six row-action trials complete. Public numerical readers reopen them
through the minimal C implementation, with eigensolves disabled. The final
eight-thread PRIMME 2-by-5 path takes 1,377.48 s, peaks at 10,159,620,096 bytes,
and retains every previously supported prefix. All 32 energies match the
original PRIMME run exactly; maximum frame-comparison leakage is 2.39e-12.
Hamiltonian columns remain 19,189. Sampled CPU time rises from 1,530.83 to
3,804.70 seconds despite the modest wall-time improvement, so this is not a
uniform improvement in every resource metric.

| 3-by-3 policy | Threads | Wall seconds | Peak RSS GiB | H action seconds | Reference action seconds | Supported q |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| LOBPCG, reference preconditioner | 4 | 213.91 | 4.93 | 5.40 | 177.25 | 18 |
| PRIMME, reference preconditioner | 4 | 300.75 | 3.34 | 16.96 | 256.23 | 18 |
| PRIMME, no iterative preconditioner | 4 | 418.48 | 2.56 | 321.09 | 0 | 18 |
| PRIMME, no iterative preconditioner | 8 | 495.50 | 2.59 | 417.52 | 0 | 18 |

The two preconditioned runs start concurrently, under independent four-thread,
8-GiB allocations. Reference setup takes another 13.62 s each. Native
Hamiltonian columns are 1,986 for LOBPCG, 2,982 for preconditioned PRIMME and
41,522 for each unpreconditioned run. The two unpreconditioned frames have
identical energies. Across all four frames every q=18 comparison passes;
maximum compared indexed-energy difference is 7.68e-12 and maximum subspace
comparison leakage is 1.35e-8. Every complete count includes all 262,144
physical states in 1,024 sectors. Support for this finite low band is not an
eighteen-fold exact ground-state claim.

LOBPCG passes both native 3-by-3 starts without the custom fallback. PRIMME's
two bounded precision continuations also remain in the cost: their partial
returns do not replace the complete checked frame. The reference's full
Clifford transforms and small block operations dominate the preconditioned
cost and achieve about 1.1 average CPU cores despite the four-thread grant.
Removing them increases total work and wall time. Optimizing that complete
action is a specific remaining performance opportunity, not justification
for removing the preconditioner or weakening accuracy.

These are actual same-input trials with observed concurrent workloads, not
repeated randomized throughput estimates. The four-thread unpreconditioned
run overlaps a larger study; the eight-thread trial has different surrounding
load and more row-log traffic. Their identical arithmetic work and measured
costs give no basis for a universal eight-thread recommendation or a fixed
four-thread cap. Keep dynamic explicit grants, inspect actual work/parallelism,
and compare complete cost. Native Hamiltonian columns alone omit reference
work, failed attempts, repeated starts, coverage and state checks.

## C integration and qualification

The actual pool grants twelve threads and 32 GiB across jobs. During the
million-dimensional LOBPCG run it admits an independent four-thread, 8-GiB
3-by-3 study. A live private-memory observation credits 12,362,612,736 bytes
already resident in the first job. On the same dispatch observation the old
double-counting formula would leave only 4,519,084,032 bytes and incorrectly
defer the 8-GiB request. Future reserved growth remains charged. The second
study finishes in 418.48 s; this is actual admission and computation, not just
a scheduler unit test. Time estimates and overdue reviews never kill work.

The live numerical interface remains independent of C for ordinary development.
Full-chain receiving has completed the [minimal C boundary](minimal-numerical-execution-review-2026-09-11.md)
and the numerical branch now receives that exact implementation. C owns
allocation, durable execution, observations, explicit controls and collection.
It launches no inference and maintains no cross-job queue. Scientific drivers
or existing batch backends own dependencies; agents/harnesses own reviews.

The historical review service completes six reviews for the row LOBPCG 2-by-5
job and three for the mixed-size job. Provider usage exhaustion prevents the
last PRIMME 2-by-5 reviews and all model reviews of the later three jobs. A
fixed 30-second retry repeats the same permanent failure hundreds of times;
it does not constitute successful monitoring. This is an observed design
failure of the retired service. All numerical jobs nevertheless finish with
complete CPU/memory samples and no observation-write failure. The finished
jobs' services are explicitly stopped, with all attempts and unread cursors
preserved. No compute job is stopped or replaced.

The numerical session subsequently reads every retained log byte through the
minimal C pagination API, checks all solver/window/failure transitions and
records six explicit terminal reviews. Those reviews do not retroactively
supply the missing startup or periodic model reviews. Final archive and
subspace checks supply the numerical evidence independently of the provider.
The minimal implementation exposes due reviews but has no qualified harness
timer that wakes an exited numerical agent. That unattended-review connection
remains open; successful computation and final readback do not close it.

The final action/precision/archive checks pass 53 tests in 16.48 s. Frozen
`source-numerical-v2` passes G0/G1 in 303.84 s. Exact ququart reduction and
actual physical size/observable checks have their own reports:
[invariant ququart band](numerical-invariant-ququart-band-2026-09-11.md) and
[open-chain scaling](numerical-open-chain-scaling-controls-2026-09-11.md).
Numerical commit `4f6a4cfd` is received into the full-chain worktree as
`cea285bf`. The full-chain combined source `ae104718` passes 160 affected tests,
both actual DSH reconnection controls, unchanged historical reads and G0/G1
in 301.64 s. The numerical session's separate receiving run passes 62 shared
consumer tests in 26.77 s of command time. Current executable C/D bytes match
the qualified combined source; no new solver or execution backend is added
during this final synchronization.
No generic miss-probability certificate, universal backend winner, exact GSD,
thermodynamic phase or original-space observable transport follows from these
finite qualifications.
