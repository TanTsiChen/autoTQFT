# Standard native precision workspace qualification

Source `e4eec29f` removes a demonstrated LOBPCG precision-continuation cost
regression while preserving all previously correct claims in 520 unchanged
comparisons. Sixteen larger same-input runs pass complete independent
eigenspace, gap and observation checks. This is a qualified numerical-method
increment; general physical/modular and research qualification remains open.

## Measured cause and bounded change

The preceding [real-action comparison](real-hermitian-action-and-adaptive-precision-2026-09-12.md)
retains a 6,561-dimensional matrix-free solve whose final 64-column native
continuation costs 11.42 seconds and fails its physical pair checks. The
captured starting block is orthogonal to `2.69e-14`. Its 32 requested columns
have maximum residual `3.70e-10`, while distant auxiliary columns reach
`1.93e-3`. Thus loss of starting orthogonality is not the observed cause.

Eight same-block restart/preconditioner controls all fail the original pair
criterion; no new restart policy is adopted. Eight continuations retaining
the requested 32 columns with working widths 32, 34, 40 or 48 pass both the
original pair criterion and the complete-reference comparison. Both width-64
controls fail pair accuracy. All controls retain their native outputs.

After complete requested-pair recovery, the final standard LOBPCG precision
continuation now uses the requested columns plus `exterior_levels` auxiliary
columns, bounded by the original working width. The default exterior count
is two. Initial discovery and recovery still use their original broad blocks.
Every requested column and every physical Hilbert direction remains available;
no column is locked. The continuation receives no independent-start credit.
The original precision checks, coverage checks, conservative memory estimate
and total iteration allocation remain unchanged. PRIMME policy is unchanged.

## Complete fixed and new-seed comparison

Each source runs the original four 104-case cohorts plus a new disjoint
104-case cohort with seeds 97126 and 97127. Inputs, native-fault angles,
requested counts, complete-reference cluster membership and tolerances are
unchanged. Runs use four configured threads, one source at a time.

| Whole requested-frame comparison | Baseline `568ab488` | Candidate `e4eec29f` |
| --- | ---: | ---: |
| Ordinary Hamiltonians | 339 / 360 | 339 / 360 |
| Deliberate native boundary rotations | 74 / 80 | 74 / 80 |
| Deliberate native lowest-state omissions | 6 / 80 | 6 / 80 |
| Total | 419 / 520 | 419 / 520 |

Both sources pass all 520 supported-claim/minimum-recovery assessments. All
25 group comparisons preserve every previously correct supported prefix and
complete request. The twenty-one ordinary whole-frame failures stay visible:
seventeen have unresolved reference-precision estimates; four large-energy
scale cases return no accepted frame at the original pair tolerance. Ten
scalar-origin controls separately pass the existing conditioned-reference
comparison without replacing their original failed comparison. No failed
reference or empty return is counted as a correct complete request.

Campaign times are 142.06 and 143.53 seconds, with process peaks approximately
224 and 222 MB. The change does not claim a broad small-case speedup.

## Larger complete-path accuracy and costs

Both sources execute the same 729- and 6,561-dimensional three-state local
Hamiltonians, options and representations as the preceding comparison:
initial/minimum/maximum counts 4/16/32, 400-iteration setting, basis limit 256,
pair tolerance `1e-10`, subspace tolerance `1e-7`, seed 98300 and a 4 GiB
planning allocation. All actual state arrays are `float64`.

The independent assessment reuses the preceding fully audited complete
QuSpin spectra only after exact physical-input equality and original array
and record hash checks. It rebuilds the independent QuSpin Hamiltonian,
checks native coordinate mapping and physical residuals, and compares every
returned column. Reference states never enter a production solve.

All 512 columns, 496 gap intervals and 96 entropy/local/connected/string
observations pass their original criteria. Maximum energy discrepancy is
`6.19e-13`, eigenspace discrepancy `1.25e-10`, and observation discrepancy
`3.23e-13`. Complete clusters require their complete span; cut clusters require
containment. All 128 production files remain unchanged. The reused-reference
assessment takes 1.20 seconds and peaks at 1.33 GB; it does not include the
earlier complete diagonalization cost.

| 2-by-4 solve path | Baseline seconds / peak MB | Candidate seconds / peak MB |
| --- | ---: | ---: |
| LOBPCG, CSR | 7.58 / 284 | 5.29 / 250 |
| LOBPCG, matrix-free | 20.24 / 269 | 9.70 / 295 |
| PRIMME, CSR | 4.79 / 187 | 4.91 / 197 |
| PRIMME, matrix-free | 13.44 / 162 | 13.55 / 156 |

Times include preparation and solving; peaks also include archive and
observation work. Matrix-free peak memory does not improve in this comparison.
The smaller eight runs remain between 1.88 and 2.80 seconds. Four configured
threads give measured mean CPU use near one core on these inputs. These
measurements establish neither universal speedup nor full thread utilization.

## Validation and evidence

The source passes 211 affected tests and ordinary G0/G1. An explicit
adversary makes native polishing improve the tail while damaging an accurate
low prefix; the previous whole frame must survive. No tolerance is weakened.

Retained roots are `precision-working-width-cohorts-v1`,
`clock-torus-native-capture-v1`, `clock-torus-restart-probe-v1`,
`clock-torus-working-width-probe-v1`, `clock-torus-v3` and
`clock-torus-working-width-assessment-v1` in the external numerical-release
work root. Launch manifests bind frozen sources and drivers. Success and
injected-failure probes exercise production and reference-reopen observations
before the larger launch.

The final three-file delta is received on isolated source `6ef9e455`, following
the already qualified `e1538ce6` integration. All 146 shared-consumer Python
tests pass in 39.03 seconds. DSH bundle consumers pass 56 tests with the same
optional graphical-PDF check skipped; their 69.08-second run supplies no live
provider or image-transport claim. Ordinary G0/G1 passes. Twenty actual
archives, including the original complex fine-spectrum states and all sixteen
new larger runs, revalidate 584 columns with 80 unchanged files in 30.50
seconds. The current full-chain `50cfd5ac` differs from the prior checked
consumer baseline only in documentation and ledger; its worktree is untouched.
This closes the selected receiving check, not general numerical release.
