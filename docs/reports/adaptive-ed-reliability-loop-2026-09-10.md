# Adaptive ED reliability and measured convergence cost

**Audience:** numerical-methods and receiving full-chain developers
**Status:** qualified numerical-methods increment, ready for receiving integration
**Scope:** finite generated ED controls, per-prefix accuracy, useful recovery,
counterexample retention and fixed-input convergence cost
**Evidence work key:** `numerical-ed-reliability-1iwaw3ff`

Adaptive reliability now has an executable development cycle across structural
families, dimensions and seeds. Complete-spectrum oracles check accepted
energies, gap estimates and subspaces, as well as declared useful recovery.
The first campaigns exposed defects that the preceding fixed-model controls
had not found. Completed failures remain available, and a counterexample used
to guide a fix is followed by a fresh validation cohort. The final frozen
campaign passes all 1,548 checks across 948 distinct matrix hashes. It includes
819 cases with explicit useful-recovery requirements, 1,080 regression checks
and 468 checks on previously unused seeds 300--307. Fault and precision variants
can share a matrix; these are finite checks, not independent statistical trials.

This continues the [ED foundation qualification](ed-foundation-qualification-2026-09-10.md).
The previous foundation increment is now integrated in the receiving full-chain
branch through `4b1e4d44`, with receiving closure at `2b8fc20f`. The present
increment belongs to numerical methods and leaves physical study selection,
finite-size comparability and shared consumer design with that owner.

## Generated denominator and oracle boundary

The claim-scoped `ed_qualification` driver initially has twelve generators:
eight synthetic spectral families and four independently assembled local
Pauli families. Dimensions range from 64 to 1,024. The spectral families cover
large degeneracies, nested bands, misleading first gaps, closing gaps, crowded
exteriors, irregular ladders, energy scales and scalar origins. The physical
families cover local fields, disordered Ising, Heisenberg and random multibody
Pauli terms. Real and complex controls exercise the actual iterative kernels;
local controls additionally check the entire compiled action against an
independent Kronecker assembly.

Ordinary solvers receive no oracle states, multiplicities or gap. Synthetic
operators expose a row-sum norm bound obtainable from their matrix. Complete
diagonalization supplies the assessment oracle and its measured residuals.
Named negative controls deliberately replace only native solver outputs with
frames that omit the lowest direction or rotate a boundary consistently across
all starts. The rest of the adaptive solver, fallback and complementary probe
still executes.

Campaigns retain every case, including exceptions. Failure arrays contain the
complete matrix and oracle states, alongside the physical input, settings,
outcomes and cost. One failure does not truncate the case denominator. A failed
complete campaign returns a nonzero status, stopping dependent C stages.
The comparison command rejects changed matrices, numerical allocations,
recovery requirements or fault controls. Suppressing all previously correct
usable subspaces cannot qualify as repair. A successful comparison permits
fresh validation; it does not promote code automatically.

The [numerical protocol](../design/first-round-numerical-protocol.md#generated-qualification-and-numerical-agent-improvement)
owns the continuing development cycle, and [operation instructions](../INSTALL_AND_OPERATE.md#bounded-low-energy-numerical-producer)
describe the driver and C boundary. No finite campaign supplies a universal
missed-state probability or removes the need to extend the tested domain.

## Counterexamples and resulting changes

**Consistently biased generic subspaces.** A 24-case negative-control campaign
found 16 inaccurate accepted subspaces. Their actual leakage was about `4e-5`,
above the declared `1e-5`, despite agreement across starts and widths. Pair
residuals could remain small when the adjacent gap was small. The previous
counted-subspace precision check did not protect this generic branch.

Every current adaptive state candidate now also needs a covered-separation
residual estimate below the declared subspace tolerance. Spectral-prefix
support remains separate: a rotated small subspace can have usable energies
while only a larger containing subspace has adequate state accuracy. The
24-case same-input comparison repairs all sixteen errors without losing all
previously correct usable subspaces. The reader reconstructs the new decisions
from bound metadata; old archives keep their original policy.

**Frame normalization.** Counted-subspace joins now include the
`1/sqrt(1-d)` span-normalization factor, where `d` is the complete frame's
Frobenius Gram defect. Rank-deficient frames cannot pass pair checks even when
a caller requests a loose tolerance. This prevents shrunken or dependent
vectors from understating span leakage. The protocol derives the residual
identity and separates its numerical assumptions from independent coverage.

**Premature counted stopping.** Three generated Ising cases had a valid small
exact interval that stopped the search before it could recover the requested
broader low-energy window. Count-based early stopping now requires a count
at least as large as the declared minimum observation. Smaller counted
intervals remain useful evidence, with the broader search still required.

**No expansion reference at the method ceiling.** The first fresh 240-case
cohort found four recovery failures, all first-gap controls of dimension 64.
Repeatedly skipping recovery at coarse widths left the first checked frame at
the six-state method ceiling, without a checked expansion reference. The
solver now attempts recovery at the last coarse width before that ceiling.
It uses the existing iteration budget and unchanged acceptance requirements.
The recovered prefix can remain partially checked; it does not claim that the
whole observation window closed. Seeds 100--103 became regression inputs after
this diagnosis. The next validation exposed one counted Ising case with the
same missing-reference problem through a different path: the small exact
count advanced the initial allocation directly to the method ceiling, while
the requested broader observation still needed comparison evidence. The
initial count policy now reserves the preceding growth width in that case.
A count that already covers the declared minimum, including F 3×3, keeps its
count-guided initial width. Seeds 200--207 also became regressions; the next
validation uses previously unused seeds 300--307.

**Oracle-resolution expectations.** The first ordinary 144-case exploration
had two positive-recovery expectations that exceeded the complete oracle's
own requested residual accuracy at very large energy scales. Those failed
records remain qualification-design evidence. The driver now records when
the oracle cannot support a positive recovery expectation; false-acceptance
checks remain mandatory and the requested tolerance does not change. Explicit
arithmetic-resolution allocation is tested separately and cannot count as a
same-requirement solver repair.

Two older archive tests also attached replacement exact counts after the
producer had already finalized its dependent evidence. They now inject the
independently computed count before ordinary producer assessment. Production
readers continue rejecting inconsistent evidence.

## Native allocation and the retained F 3×3 input

The previous strict 3×3 run spent most of its time in native calls whose full
auxiliary block had stalled, even though earlier iterates already supplied
useful requested pairs. The adaptive policy now checks the first native block
after at most 40 iterations, followed by at most 8 continuation iterations
when needed. Unused iterations transfer to the existing block Rayleigh--Ritz
kernel. The original total ceiling of `2 * max_iterations` per start remains;
working columns, physical rows, independent starts and accuracy requirements
are preserved. The single-kernel `lobpcg` option retains its original budget.

A separate shortened-allocation control completed the strict physical input
in 636.174 numerical seconds. This changed the options and remains a diagnostic
control. The subsequent main/strict measurement instead copies the original
physical and options files byte for byte, including the original 160/200
iteration settings. It measures the new allocation policy on the full
262,144-dimensional Hamiltonian with the complete 18-state interval count.

Both original-option measurements pass:

| Numerical path | Previous seconds | Current seconds | Observed ratio | Counted 18-state leakage estimate |
|---|---:|---:|---:|---:|
| Main, tolerance `1e-8`, seeds 0/1 | 429.860 | 239.154 | 1.80 | `2.7041e-6` |
| Strict, tolerance `1e-9`, seeds 17/18 | 2327.296 | 646.094 | 3.60 | `8.9944e-6` |

Both return 32 checked pairs and satisfy the declared `1e-5` subspace
tolerance. These are measured solver-path ratios on the retained input, not
hardware-normalized population benchmarks. The complete four-stage
solve/assessment job takes 888.878 seconds and peaks at 7,988,461,568 bytes.
The separate solve stages take 239.837 and 646.637 seconds; their overhead is
not mixed into the numerical-path comparison above.

The physical producer was frozen before the two later recovery adjustments
at a state/method ceiling. Its identity is preserved. All its attempts request
32 states above its observation floor, and its exact count 18 exceeds the
declared minimum 16; neither changed branch is entered. The source delta and
these retained-path facts are audited separately. The final reader checks the
original archives without relabeling their producer or rerunning ED.

The exact count concerns a finite low-energy band, not ground-state or
topological degeneracy. The retained 2×2, 2×4 and 3×3 inputs do not constitute
a comparable thermodynamic series. Physical scaling and competing manifold
interpretations retain their separate requirements.

## Retained executions and completion checks

All jobs use the existing local C executor, frozen source and input bytes,
one compute thread and one passive progress watcher. The generated campaigns
declare a 2 GiB allocation; the physical measurement declares 16 GiB. The
numerical runtime is Python 3.12.13, NumPy 2.5.1 and SciPy 1.18.0.

| Execution | Declared/completed scope and outcome |
|---|---|
| `nexec-94c6e4d867074217ab67f78691402f5e` | 144 ordinary cases; two unsupported oracle-recovery expectations retained |
| `nexec-814da866df1840f4befcae38d655cde8` | 24 consistent-bias cases; 16 inaccurate accepted subspaces retained |
| `nexec-d9f40b442d6d4fb4810b64f9f081d9cd` | 24 biased, 96 omission, 144 ordinary cases pass; 96 counted cases expose three recovery failures; dependent stages remain uncomputed |
| `nexec-d8360ba4fc3140ab94aeb18c6cf75d69` | 372 regression cases pass; 240 fresh ordinary cases expose four ceiling-recovery failures; 228 dependent cases remain uncomputed |
| `nexec-cdfc075275e1414a95a9d954cf3a0cd4` | 612 regressions and 408 fresh ordinary/fault cases pass; 48 counted cases expose one initial-allocation recovery failure; 12 resolution cases remain uncomputed |
| `nexec-1187f0593d024305b4cc4a60af31ec00` | All 1,080 regression and 468 fresh validation checks pass; 669.359 seconds, peak RSS 571,621,376 bytes |
| `nexec-082c9ff9577a46aa9191153adfe8b15e` | Shortened native-allocation strict 3×3 control passes |
| `nexec-50092ff4e47741ffa1959d5f5f45db2c` | Original-option main and strict 3×3 measurements and both bound assessments pass |
| `nexec-2a08ca137fbc4a4f9ddeb7e685a01abc` | All 41 archives reopen unchanged; 28 pairwise comparisons across eight 3×3 frames pass |

The archive audit disables every solve, count, reference-preparation and probe
entry point. It takes 12.422 seconds and peaks at 1,706,213,376 bytes. Original
files and summaries are unchanged, including the earlier unresolved strict
result. Across the 28 pairs, maximum observed 18-state subspace leakage is
`4.912e-8` and maximum energy difference is `3.411e-13`. A separate metadata
audit validates all 41 records with NumPy and SciPy imports forbidden.

Final qualification also passes 229 affected tests, 101 tests in an isolated
receiving copy, and the boundary-registry check. The current-source ordinary
G0/G1 gate passes in 289.82 seconds, peak RSS 2,872,295,424 bytes, zero swaps.
Its earlier missing classification for the new precision option remains a
retained gate failure; the option now has an explicit diagnostic-scope entry.
The privacy self-test and changed-document scans pass. All nine numerical
execution jobs, including the five failed exploratory campaigns, are collected
and released. Their source, cases and original outcomes remain retained.

The work key's `handoff/` contains a ten-file incremental source patch,
source bindings, evidence bindings and separate documentation changes for
receiving review. It applies to receiving `9dc4d73b`. The isolated numerical
consumer tests use base `2b8fc20f`; the intervening commit changes category
interpretation and documentation, with no changed numerical consumer or
delivered source. Additional receiving tests in `partial_study_test.py` are
preserved. The existing receiving worktree was never modified.

Continued domain growth, including operators outside these Pauli and synthetic
controls, remains numerical work. Extend non-Pauli local spaces and fermionic
sign structures, then larger qualified dimensions, through the same retained
counterexample and fresh-validation cycle. Keep F 3×3 as a physical cost and
coverage regression. A passing cohort supplies a new regression baseline;
general floating-point coverage certification and physical thermodynamic
inference remain separate open propositions.
