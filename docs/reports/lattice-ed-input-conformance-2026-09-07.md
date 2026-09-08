# Lattice input conformance to hu's anonymous numerical worker

**Date:** 2026-09-07  
**Scope:** one existing worker's input, complete small Hamiltonians, and
representation changes; no general ED or TQFT qualification

## Result and contract consequence

The current lattice candidate can supply a concrete numerical input without
new physical-model fields. The
[binary-cell input](../design/examples/binary-cell-model.json) and its
[generated view](../design/examples/binary-cell-model.md) define the test
operator. A [claim-scoped probe](../../prototype/autotqft/lattice/hu_worker_conformance.py)
maps its interpreted action to hu's existing worker and executes both its
diagonal and dense representations. Three cases, each run with the original
worker and a diagnostic copy, give **12 passing executions**. Complete matrix
errors are at most `1.2899734190882772e-16 E0`; every reported eigenpair residual
is zero. The declared absolute tolerance is `1e-12 E0`.

This supplies a concrete handoff example for review. It is not a promoted
adapter for hu's general Hamiltonian standard. The model definition remains
general; the inspected worker only supports a uniform intracell density
formula. Unsupported consumer input is not an invalid Hamiltonian or physical
counterevidence.

## Exact source and executed boundary

The source is `liangdonghu/autoTQFT`, branch
`hu/lattice-numerics-architecture`, commit
`7c6329ed45817c318da4cd6b2d04760374198028`. The probe reads
[`ANONYMOUS_NUMERICAL_WORKER`](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/harness/test/integration/planned_execution_summary.jl)
from that exact Git object without checking out or editing the numerical
branch. The containing file's SHA-256 is
`56f48a7e399d73f44d821fab9ec2a6d3dba6d29c9f03415f37206e8964638677`;
the extracted worker's SHA-256 is
`dc0df63f8cc92d4b91355d0614be074e336ff8963389084b0d13289db54254db`.

This is an executable test worker, not the full planning/acceptance harness.
Its actual model input is one TOML block with `local_dimensions`,
`onsite_coefficients`, `interaction_coefficient`, and `clustering_window`.
The separate numerical request supplies shape, representation and residual
tolerance. It computes

\[
H=\sum_c\left(\alpha n_{c,0}+\beta n_{c,1}
                  +\gamma n_{c,0}n_{c,1}\right),\qquad n=\operatorname{diag}(0,1).
\]

The generated Markdown is this worker's input, not a document claimed to pass
hu's complete normalized-model standard. The probe invokes `phase = "smoke"`
to exercise the worker's independent Kronecker construction as well. It does
not run feasibility selection, evidence acceptance, DMRG, or a phase study.

## Concrete conversion

The candidate specifies two ungraded binary factors per reference cell,
their local matrices, a repeated two-member support, and three ordered
operator products. Geometry, periodic flags, units and selected coefficients
are explicit example choices; the worker does not determine physical positions.

| Definition/choice | Mapping to the inspected worker |
|---|---|
| Cell `(x,y)` | Choose cell index `c = x + Lx*y`; the worker itself only uses a linear cell index and `prod(shape)` |
| Two entries in the candidate's declared lattice basis list | Assign slots `s = 0,1`; IDs have no reserved meaning |
| Local reference states at each factor | Map local basis indices `q = 0,1` to worker occupation bits |
| Product ket in the candidate reference order | Worker row is `sum_factor(q_factor * 2**(2*c+s))`; save the entire row permutation and factor map |
| Resolved exact local actions and terms | Construct the complete tiny H, reorder it, derive the three coefficients, and check every entry against the worker formula |
| Exact real scalar | Convert explicitly to Float64; record coefficient error and measured full-matrix error |
| Candidate JSON and derived worker snapshot | Hash separately; the worker echoes the latter, not the original candidate identity |

For example, the default two-cell candidate's reference basis enumerates the
last factor fastest. Reference rows `0,1,2,3` therefore map to worker rows
`0,8,4,12`. Assuming identical row order would give an incorrect operator.

The coefficient derivation uses matrix entries for the vacuum and single-cell
occupations as candidate coefficients, then checks **every entry** of the
whole finite matrix. It does not infer global equality from a few samples.
This exhaustive reference calculation is deliberately small and is not a
production compilation algorithm. A numerical adapter should normally consume
resolved terms/actions directly and use small matrices to check that conversion.

## Executed cases and controls

| Case | Shape; dimension | Variation | Result in both representations |
|---|---|---|---|
| One cell | `1 x 1`; 4 | `alpha,beta,gamma = 2,5,3` | All 16 matrix entries agree exactly |
| Two cells, changed reference order | `2 x 1`; 16 | Reference basis order `B,A`; coefficients `1/3,-2/5,3/7` | All 256 entries agree within `1.29e-16 E0` |
| Two cells, changed local normalization | `1 x 2`; 16 | Candidate local `n = diag(0,2)` with parameters `2,5,3` | Derived worker coefficients are `4,10,12`; all 256 entries agree exactly |

The rational case's individual coefficient conversion errors are
`1.85e-17`, `2.22e-17` and `2.38e-17`. The full-matrix check also includes
the worker's subsequent arithmetic rounding. All complete spectra agree
within the same matrix-error bound. Original and diagnostic spectra are
identical in every pair of runs.

Eleven controls pass without an eigensolve:

- Nine valid candidate inputs are refused by this worker/probe: offdiagonal
  action, nonuniform onsite coupling, cross-cell density coupling, a constant
  energy shift, an unqualified graded basis, nonbinary factors, the probe's
  explicit reference-enumeration budget, Float64 overflow, and nonzero-to-zero
  underflow. The budget control stops before basis enumeration or matrix
  allocation. None of these returns a scientific rejection.
- Swapping two different-energy basis entries leaves the spectrum unchanged
  but fails the complete matrix comparison.
- Reusing the original coefficient values after replacing `n` by `2n` fails
  the matrix comparison. Operator names and parameter labels cannot determine
  package normalization.

The executed systems have dimension 4 or 16 because those sizes distinguish
these conversion errors. This probe's fixed reference-enumeration guard is not
a lattice-contract or ED limit. Subsequent test sizes should follow the
specific validation objective and estimated or measured construction and
solving costs. Illustrative dimensions establish neither defaults nor limits.

## What the matrix observation establishes

The original worker returns sorted energies and residuals, not H or
eigenvectors. Its independent smoke check also compares spectra. A separate
diagnostic copy inserts only a TOML write of `diagonal` immediately before
representation selection. Its distinct SHA-256 is
`d96cf7f4844ccdc2ae9fd511049b168f3f502a961ef4081e64decdae0ff854b6`.
Both copies run independently on the same derived input. The pinned source
constructs `Diagonal(diagonal)` or acts by that diagonal vector; the observation
therefore specifies all matrix entries, including the zero offdiagonal ones.
The comparison checks that entire matrix against the exact contract action.

This establishes the listed operators under the explicit basis map. A diagonal
Hamiltonian cannot determine phases of basis vectors or distinguish arbitrary
rotations within degenerate eigenspaces. Uniform independent cells also cannot
qualify their geometric placement through H alone. No fermionic state-phase
transport, twisted-boundary response, spatial observable, or S/T extraction is
qualified by this probe.

## Reproduction and remaining boundary

The [operation guide](../INSTALL_AND_OPERATE.md#lattice-definition-interpretation)
gives the executable command. The run uses Julia 1.12.6 and stdlibs in an
existing project, with one thread and no package installation. The output
retains input JSON, worker-specific TOML/Markdown, basis maps, copied Python
sources, both Julia workers, raw results/observations/logs, and `summary.json`.
Source, input and runtime-lock hashes are recorded separately. The observed
summary SHA-256 is
`43d6f0356e9fdfab550d0421b23e51308f0e2447f5b9108379352d92006a0ece`;
this is a local conformance result, not a released scientific artifact.

The existing 19 interpreter tests and the three repository structural checks
also pass. The live interpreter and hu's source remain unchanged by this
handoff increment.

The remaining consumer review should use this concrete input/map/result and
select an existing worker capable of offdiagonal and intercell terms when
available. That extension belongs with numerical development. The integration
line can meanwhile bind a useful verified-category target view and a staged
numerical request using the existing design contracts. This test does not
justify new mandatory model fields or a general adapter framework.
