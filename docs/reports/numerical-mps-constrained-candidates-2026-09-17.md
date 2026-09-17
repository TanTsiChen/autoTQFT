# Constrained MPS candidates and noncommuting topological measurements

This increment supplies explicit retained-state orthogonality constraints to
the existing finite DMRG method. Independent ground-state starts can return
the same state after finite-size splitting lifts an exact degeneracy; a
useful MES candidate span may therefore require additional variational
states. The interface provides that numerical operation without selecting
the physical manifold or certifying eigenvalue indices.

## Implementation

`plan.orthogonal_plans` selects completed same-Hamiltonian, same-geometry,
same-native-sector MPS from the current study or supplied history. An
optional distinct `initial_plan` supplies a refinement start. All source
records and binary arrays become immutable inputs to the ordinary C job.
The numerical method, job preparation, computation, collection and completed
history reader share the same input enumeration. No new scheduler, solver,
scientific role or target-data input is introduced.

The installed TeNPy 1.1.1 implementations were inspected, including
`Sweep._wrap_ortho_eff_H`, `DMRGEngine.diag`, `full_diag_effH` and
`OrthogonalNpcLinearOperator`. The existing
[two-site engine](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.algorithms.dmrg.TwoSiteDMRGEngine.html)
accepts the reference states; its native
[orthogonal operator](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.linalg.sparse.OrthogonalNpcLinearOperator.html)
implements projection on both sides of the effective Hamiltonian. The
excluded directions have zero eigenvalues. Consequently, leaving a positive
allowed spectrum unchanged could select those directions again.

The adapter adds `s I` to the compiled native MPO before projection, where
`s = -2 B` and B is a sum of local-product operator-norm upper
estimates (the identically zero Hamiltonian uses -1). There is no unit-sized
floor for a nonzero small Hamiltonian. Each local factor uses the smaller of its Frobenius norm and
`sqrt(norm_1 * norm_infinity)`. Pauli/JW parity strings therefore retain
norm one instead of an exponentially inflated Frobenius bound. The negative
shift applies to native dense and Lanczos local solves. Physical definitions
remain unchanged. Final physical energies and live sweep energies undo the
shift; raw native sweep statistics retain their explicitly stated shifted
convention. The norm estimate and shift are recorded.

The method returns final normalized overlaps with every reference, native
sweep and truncation diagnostics, and a variational-state result. Costs include
reference copies and histories, overlap environments, local reference tensors,
projection vectors and dense projection workspace. Reference bonds can exceed
the new trial's bond allocation. No full physical ket is constructed by the
production constrained solve. All approximate physical arithmetic remains
float64/complex128.

## Qualification and receiving

Persistent evidence is under `WORK/numerical-mps-constrained-ikmr9sie`, based
on `b67e7961`. Frozen sources and original inputs are retained. Compute and
passive progress windows run in tmux; standard per-job library thread limits
are four. Tests qualify the changed representation and input lifecycle, not
every new production size.

Focused controls cover:

- The lowest three states against complete ED for spinless/spinful fermions,
  hard-core and finite-cutoff bosons, spin-1/2, spin-1 and spin-3/2, including
  complex actions, energies, residuals, degenerate eigenspaces and Gram matrices.
- Native default, Lanczos and dense local solves; positive energy offsets;
  explicit conserved charge; 1e-12 physical energy units; scaled reference norms; unchanged source tensors
  and archives; native cost accounting and combined pre-load allocation.
- A dimension-2^24 unitary-string norm control without a full matrix or solve.
- An inaccurate-reference counterexample: near-zero excluded-state overlap
  does not make the result a correct next eigenstate. Observation failures
  preserve scientific results; contraction failures remain failures.
- Public history constraints, warm starts, frozen compute inputs, tampering,
  actual C submission/collection and completed-result reopening without solves.

The first actual receiving exposed an omitted constraint-file join in the
completed-job reader. It was fixed and given an actual C regression. The
original five completed computations were reopened, not recomputed; all
80 original study files remain unchanged. A developer geometry probe also
had to use the canonical public basis identifiers rather than the source
example's names. The first 2x3 dense allocation was unavailable under a
3 GB request; its 3.355 GB forecast was retained and a fresh 4 GB task used.
These are retained setup/receiving failures, not failed physics or lost states.

The affected suite passes **297 tests** in 111.668 seconds. After adding the
small-energy-unit control, the final MPS/measurement suite passes **48 tests**
in 34.865 seconds. Subsequent formatting/comment-only changes have identical
Python AST. The final source also reopens
all eleven completed benchmark results without new solves and refines one
retained constrained state in each geometry under the tighter norm bound.
Their original-state overlaps equal one within rounding, energy errors are
7.11e-15 and 5.86e-14, and distances from the original four-state ED spans are
1.02e-14 and 5.60e-14. The refined states and original evidence are both kept.
Final frozen-source G0/G1 passes in **294.276 seconds**, with a 2,614,165,504-byte
peak child RSS. Scoped privacy, inventory, ledger and document-link checks pass.
All 38,326 retained source entries are unchanged. Workers and passive watchers
are closed after completion; original data and snapshots remain available.

## Finite scientific evidence

The developer benchmark uses the shared edge-qubit Hamiltonian with
`Jv = Jp = 1`, `hx = 1/10`, `hz = 1/7`, periodic boundaries and no theoretical
answer supplied to production tools. These noncommuting fields split the
four lowest finite levels. Complete ED and four sequentially constrained MPS
are submitted through ordinary C jobs. The developer uses full kets only as
small-system reference oracles for native contractions.

| Quantity | 2x2, dimension 256 | 2x3, dimension 4096 |
| --- | ---: | ---: |
| Lowest-four splitting | 0.09306984 | 0.09365675 |
| Gap from fourth to fifth level | 3.20458235 | 3.00541874 |
| MPS-frame distance from ED's lowest-four span | 4.99e-14 | 1.49e-11 |
| Candidate Gram defect | 5.43e-16 | 5.73e-16 |
| Largest candidate energy error | 1.51e-13 | 2.50e-13 |
| Physical-region entropy contraction error | 4.44e-16 | 6.66e-16 |

The two geometries hold one circumference at two. They do not establish a
two-dimensional finite-size limit. No thermodynamic gap fit or GSD follows
from this table.

On 2x2, all seven terms of a finite KP subtraction agree with the direct
state calculation; the subtraction error is 3.33e-16. These tiny supports
do not establish region/length-scale separation, and `thermodynamic_gamma`
remains unset. Sixteen MES attempts retain both successful and unresolved
searches. Four isolated minima form one independent candidate basis, but
its Gram defect is 0.02747: it is correctly labelled finite overlap, without
orthogonalizing the minima. Every attempted Renyi-2 entropy matches the
direct reduced-state purity within 4.22e-15.

The explicit quarter-turn preserves the four-state span: direct leakage is
6.83e-14, and native/direct projected matrices differ by 2.19e-15. This is a
conditional physical-action result, not automatic anyon/vacuum identification.
The bare T circuit qualified at the commuting point instead leaks by
**0.2173166** with these perturbations. The implementation returns
`failed_subspace_checks`; its matrix still agrees with the direct physical
action within 3.13e-15. Correct contraction alone does not justify calling
that operation a modular T on this low-energy span.

A deliberately insufficient bond-two constrained trial is natively sweep
stable but has energy -4.22110 instead of the reference -8.06107, overlap
2.34e-4 with its excluded reference and distance 0.9226 from the low band.
Both inaccurate references and insufficient output bonds therefore have
concrete negative controls.

For 2x3 the complete ED job takes 9.52 seconds and peaks at a sampled
1.159 GB, below its 3.355 GB forecast. Four MPS jobs take 2.38–2.62 seconds
each and peak at 0.236–0.251 GB, with forecasts 0.374–0.388 GB. Whole
developer case time is 29.82 seconds. Estimates are planning upper margins;
sampled peaks are measurements, not universal memory bounds. All original
jobs are collected. No walltime estimate terminates a numerical task.

## Scope and next work

This closes the constrained-candidate method and its noncommuting measurement
qualification. It is developer evidence, not a new autonomous-agent research
episode. Numerical development can continue independently of full-chain
receiving; shared-consumer acceptance and publication remain separate.

Next use these operations in a selected research question: assess reference
and candidate quality, finite-bond effects and useful physical regions or
widths. A physically justified dressed/adiabatic modular action requires its
own method work if such a question needs it. Finite-overlap MES and tiny-region
subtractions remain finite evidence. No mandatory TEE/MES/S/T bundle, every-size
requalification, generic microscopic F/R extraction or new eigensolver is added.
