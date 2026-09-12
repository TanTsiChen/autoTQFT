# Real Hermitian action and adaptive precision qualification

The numerical source `568ab488` preserves the previous version's verified
low-energy subspaces across 416 unchanged case comparisons. Sixteen larger
finite-qudit experiments also pass complete independent QuSpin comparisons.
The change fixes unnecessary complex diagonalization and two demonstrated
precision-retention defects. It does not close general numerical release:
original difficult forward-precision cases and an observed native-continuation
cost regression remain open.

## Real action and precision behavior

The compiler previously treated complex local diagonal descriptors as evidence
that the whole Hamiltonian required complex arithmetic. A generic sufficient
proof now recognizes real off-diagonal products together with an exactly
Hermitian diagonal sum. Each complex product is evaluated completely before
its proved real contribution is accumulated. This does not discard imaginary
parts of individual factors. Matrix-free action, CSR, centering and initial
memory planning use the resulting real symmetric Hamiltonian. Complex
operators and complex input vectors retain their actual action.

All approximate physical arrays remain `float64` or `complex128`. There is no
reduced-precision kernel, model-specific solver or proposer construction rule.

The initial dtype-only comparison exposed a separate convergence defect:
ordinary returned-gap precision nomination was available to PRIMME but not
the adaptive LOBPCG path. Sharing that nomination recovered previously
verified q=6 and q=12 cuts in the original 729-dimensional fine-spectrum case.
The broader comparison then exposed two additional defects:

- A nomination could be released after only its lowest columns improved,
  leaving other requested columns inaccurate inside a cut degenerate cluster.
- Ranking complete frames solely by total residual could replace a previously
  resolved low-energy prefix with a less precise one.

A nominated target now remains active for the requested frame during that
start. Equal-size frame retention protects already passed conditional
residual/separation checks. It retains one whole frame and never combines
columns from separate solves. Residual recovery reserves part of the existing
allocation for standard native polishing when precision work is already
nominated. Initial native work, short continuation, completed residual
iterations and final native allocation remain within `2 * max_iterations`.
These choices allocate work; independent coverage and final subspace checks
still determine supported claims.

## Complete regression comparisons

The comparison retains the original Hamiltonians, options, native-fault
angles, cluster boundaries and forward-error tolerances. The matched, earlier
held-out and fresh cohorts each contain 104 cases. A further 104 cases use
previously unexamined seeds 97124 and 97125. Each source executes all 416 cases
with four configured threads, sequentially to avoid competing solver runs.

| Complete requested-frame comparison | Baseline `ae4ad02e` | Candidate `568ab488` |
| --- | ---: | ---: |
| Ordinary Hamiltonians | 270 / 288 | 270 / 288 |
| Deliberate native boundary rotations | 25 / 64 | 60 / 64 |
| Deliberate native lowest-state omissions | 5 / 64 | 5 / 64 |
| Total | 300 / 416 | 335 / 416 |

All 416 supported-claim and declared-minimum-recovery assessments pass for
each source. All twenty group comparisons preserve every previously correct
supported prefix and every previously correct complete requested frame.
The 35 repaired native-rotation cases pass against their original complete
references; the original faults are not removed or weakened. Separate
consistently biased native-plus-recovery controls remain unresolved.

The eighteen ordinary complete-frame failures remain failures. Fifteen have
unresolved reference-precision estimates; three have adequate reference
estimates but do not meet the complete requested-return criterion. These
categories are not interchangeable, and none is converted to a successful
whole-request comparison. The original small clock splittings, scalar-origin
controls and large energy-scale controls remain retained.

The dtype-only `d1d17e43` comparison retains its lost q=6/q=12 evidence.
The intermediate `e7b9dca9` comparison retains the crowded-cluster and q=2
regressions. In the final source the unchanged crowded example passes its
complete-cluster/containment check, and the log-spaced example again supports
q=1 through q=8. No aggregate pass count hides these earlier regressions.

Observed campaign time is 105.60 seconds for the baseline and 122.14 seconds
for the candidate; process peaks are approximately 218 MB and 223 MB.
Per-family median solver-time ratios range from 0.881 for the clock controls
to 1.674 for the crowded-exterior controls. These are observed costs on the
declared cases, not normalized hardware or universal performance claims.

## Larger finite-qudit Hamiltonians

One ordinary three-state local model is evaluated on 2-by-3 and 2-by-4 tori,
with complete dimensions 729 and 6,561. Its Hamiltonian contains anisotropic
nearest-neighbor clock interactions, a real cyclic kinetic term and a diagonal
field. Explicit oriented-bond multiplicities on the thin torus are preserved.
The geometry owns an axis-reversed physical chain order.

Both source versions run LOBPCG and PRIMME with CSR and matrix-free action,
using the same physical input, initial/minimum/maximum counts 4/16/32,
400-iteration setting, basis limit 256, tolerance `1e-10`, subspace tolerance
`1e-7`, seed 98300 and 4 GiB planning allocation. Every experiment returns
32 states. No physical sector or model-specific acceleration is supplied.

QuSpin independently constructs the Hamiltonian through spin-1 operators.
The local coordinate q=1-m and every native local magnetic-coordinate operator
verify the geometry permutation before any eigenspace comparison. Full
Hermitian LAPACK EVD then supplies all energies and all reference states.
The 2-by-2 complete-action precheck has maximum matrix/action discrepancy
below `4.5e-16`. Larger comparisons use energy tolerance `2e-9`, subspace
tolerance `1e-7`, and cluster tolerance four times the declared reference
resolution; complete clusters require their full span and cut clusters require
containment in the complete reference cluster.

All 512 returned columns pass. Maximum energy discrepancy is `6.19e-13` and
maximum subspace discrepancy is `1.25e-10`. All 496 available gap intervals
contain their reference gaps within the retained reference allowance, and no
unresolved degenerate cut acquires subspace support. Ninety-six independent
checks of actual-state entropy, local/connected words and a transverse string
pass, with maximum discrepancy `3.23e-13`. These finite observations establish
neither TEE nor a thermodynamic/topological phase.

The complete 6,561-state reference and its full residual/orthogonality audit
take 16.90 seconds; maximum residual is `5.61e-13` and orthogonality defect
`7.98e-13`. The entire independent assessment takes 19.48 seconds and peaks
at 2.10 GB. All 128 production files remain unchanged.

| 2-by-4 solve path | Baseline seconds / peak MB | Candidate seconds / peak MB |
| --- | ---: | ---: |
| LOBPCG, CSR | 7.54 / 365 | 7.59 / 294 |
| LOBPCG, matrix-free | 11.81 / 334 | 20.35 / 237 |
| PRIMME, CSR | 7.84 / 468 | 4.88 / 197 |
| PRIMME, matrix-free | 17.18 / 429 | 13.36 / 155 |

These times include numerical preparation and solving; peaks include the
producer's archive and observation work. All processes are configured for
four threads. Measured mean solve CPU use is approximately 0.99–1.23 cores,
so configuration does not establish four-core utilization. The earlier
[larger spin calculation](larger-2d-ed-and-real-workspace-2026-09-12.md)
retains its separate higher-dimensional and actual-C evidence.

The slower real LOBPCG matrix-free result includes an 11.42-second standard
native precision continuation that fails its physical pair checks. The prior
valid frame is retained. An exact-input capture reproduces this behavior and
finds the complete 64-column starting block orthogonal to `2.69e-14`.
This motivates a standard-library restart/preconditioning experiment, not an
assumption that real arithmetic or more iterations always improve cost.
SciPy exposes a residual-growth restart control for this purpose;
[its documented default](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.lobpcg.html)
makes restarts rare. No new restart policy is qualified by this report.

## Validation and retained evidence

The numerical source passes 210 affected tests and ordinary G0/G1. A
subsequent current-consumer check exposes a timing race in the C review test:
reminder deadlines and driver sample times are independent. Waiting for due
attention and an actually advanced sample fixes that test while retaining
unattended-progress and completion requirements. Four repeated backend
controls pass; no C runtime behavior changes.

Evidence roots are `real-diagonal-cohorts-v1`,
`returned-precision-cohorts-v1`, `precision-retention-cohorts-v1`,
`clock-torus-v2`, `clock-torus-assessment-v4` and
`clock-torus-native-capture-v1` in the external numerical-release work root.
Launch manifests bind frozen commits, drivers and inputs. Original failures,
raw state arrays, reference arrays, native diagnostics and unsuccessful
prechecks remain separate retained evidence. Shared-consumer receiving and
subsequent restart-policy experiments have their own qualification scope.
