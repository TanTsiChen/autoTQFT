# Numerical command resource requirements

Use these notes to estimate the operations actually selected for one command.
The [common research role](README.md#research-role) chooses the computation;
these functions neither select a method nor decide its scientific usefulness.

## ED and common command accounting

An ED workspace estimate uses the actual selected sector dimension, arithmetic,
method and requested count. It excludes the command's resident inputs, operator
and preconditioner callbacks, and runtime; include these when estimating the
whole command. It neither widens the window nor reserves another method.
Measurements estimate their own retained data and workspace, not a completed
solver. The experimental [ordinary-command runner](https://github.com/TanTsiChen/autoTQFT/blob/6783e1b0788e18cb386ad93d5b871a3fdbbd88ee/prototype/autotqft/execution/README.md)
consumes resource requirements without interpreting these calculations.

For a complete command, use the maximum simultaneously resident arrays and
workspace of its selected operations, plus a runtime/allocator allowance.
Charge and momentum solves use their actual block dimension; also account for
physical support/orbit coordinates and their construction temporaries. Full
product action can temporarily contract several columns together, and compact
complex local factors can need complex work even for a real final operator.
Coordinate expansion for saving or measurement is a separate phase from native
iteration. Do not add another solver merely because a later recovery or window
expansion is possible.

## Native MPS storage and operations

For native MPS, `storage_bytes(state)` counts stored charge blocks, Schmidt data
and site operators, counting shared objects once. `stored_tensor_bytes(path)`
reads native HDF5 dataset shapes under `state`, without loading or hashing the
arrays; small floating metadata is included. Neither is a process-peak forecast,
file-integrity check or automatic measurement step. Solving also needs native
environments and local solver/decomposition workspaces; rearrangement and MES
can enlarge working bonds. TeNPy's `estimate_RAM()` is an approximate diagnostic:
its default symmetry factor is empirical and its local estimate does not cover
the full requested Lanczos cache. Do not use either a stored file's size or that
unadjusted diagnostic as the complete command's requirement.

`mps_memory` estimates those selected native operations from MPS charge/shape
metadata and actual native allocation lifetimes. Supply the native state, or
its native HDF5 path when estimating a command that will load it. A path query
reads small charge/shape metadata, not tensor amplitudes, and includes the load
preparation. No solver, contraction or job is started to obtain the estimate.
The returned plain dictionary separates common retained inputs, stage-specific
cached data, workspace, runtime and allocator allowances. It makes no admission decision.
The fixed `runtime_bytes` allowance is added once, without applying the
size-dependent allocator factor to it. Ordinary calls use the
defaults; a reviewed execution-runtime adjustment changes only this allowance,
not scientific parameters or native array counts. Current defaults are 512 MiB
for a solve and 320 MiB for retained-state measurements. These are empirical
process allowances, not LAPACK workspace requirements or universal OS bounds.
Pass the resulting complete requirement to C unchanged. C neither recomputes
it nor adds another margin. The estimate covers the named operation; other
large inputs or operations inside a custom command remain its caller's scope.
SVD/QR/local Hermitian-EVD workspace queries the actual native drivers and
counts wrapper arrays separately, respecting serial charge blocks and retained
outputs. No trial decomposition runs in the estimator. Density-matrix
mixing retains its larger bounds. A prepared-state `method='bond'` entropy
estimate already covers all prefixes/suffixes: query it once for a batch of
native bond entropies. Repeating the forecast for every bond is unnecessary.

Solve workspaces distinguish local eigensolving/decomposition, environment
update, post-update truncation energy and final preparation. Consecutive contraction buffers and stages are
maximized at their actual lifetimes, not summed. Uncombined matvec estimates
omit intermediate copies when native C-order block shapes prove their axis
permutations preserve contiguity; other layouts and the Python worker retain
packing allowances. This reads metadata, without trial contractions. The
cache count includes short-term owners as well as long-term entries: deleting
an entry does not necessarily release its tensor. Local solves retain one cut
chain, while updates can retain both old and new central-cut tensors. The
previous local theta/U/VH can also survive into the next update. Workspace and
cache peaks are matched at the same sweep position.
`stage_resident_bytes` records these static cache bounds; it does not control
or monitor a running command. The
[native allocation derivation](../../../docs/reports/numerical-mps-memory-publication-2026-10-10.md)
records the formulas, larger-state controls and remaining future-charge bounds.

```python
from autotqft.numerical import mps_memory

requirement = mps_memory.solve_requirements(model, initial, options=options,
                                          orthogonal_to=references)
# Only the selected solve and final preparation, with its supplied references.
measurement = mps_memory.entropy_requirements(state_path, basis, region=region,
                                             method='swap', trunc_params=swap_options)
# Use the same method/options for the actual entropy command.

variance = mps_memory.local_variance_requirements(state_path, native.H_MPO, terms)
# Only mps_moments.variance with the matching complete native terms/MPO.
```

The local-product variance query reads the retained state's charge blocks and
each product's support and charge changes. Its environment cache and local
contractions have one MPO bond. Execution and estimation use the same product
prefix plan. Only branch inputs still in use contribute to simultaneous
workspace; all prefixes are not retained as a tensor cache. The energy
contraction, centering and optional
load preparation are separate stage peaks; no preceding DMRG workspace or
double-MPO variance is included. Repeated metadata shapes are reused within
the query. This explicit route can trade time for memory, without truncation
or changed physical precision; it is not a method-selection rule.

### Measurement planning calls

Planning and execution take different inputs where their responsibilities differ.
`source` below is a native MPS or its saved path; `sources` is a sequence of them.
Execution uses loaded native states. Use the same selected order/region and
numerical options in both calls; read each function's help for optional settings.
Regional-entropy planning requires `method` and does not perform the automatic
route selection available in `mps.entropy`. Select `bond`, `segment`, `segment2`
or `swap` and use it for both planning and execution.

| Selected operation | Memory estimate | Actual operation |
| --- | --- | --- |
| Rearrangement | `mps_memory.reorder_requirements(source, order, trunc_params=options)` | `mps.reorder(state, basis, order, trunc_params=options)` |
| Regional entropy | `mps_memory.entropy_requirements(source, basis, region=region, method=method, trunc_params=options)` | `mps.entropy(state, basis, region=region, method=method, trunc_params=options)` |
| MES search | `mps_memory.mes_requirements(sources, region=region, n=n, trunc_params=options)` | `mps_mes.minimize_entropy(states, basis, region=region, n=n, trunc_params=options)` |

Rearrangement and MES estimates need native shapes/charges and chain positions,
not the physical `basis`. Entropy planning also uses the basis's grading to
choose the same region/complement as the requested native measurement. Do not
copy a measurement's positional arguments into its estimator indiscriminately.

Charge-aware forecasts cover ordinary finite two-site DMRG with native
default/Lanczos/dense local solvers. Density-matrix mixing uses conservative
future bounds because mixing can exceed pure-state Schmidt populations.
Truncating rearrangements can also leave unknown future charge populations;
their estimates can remain substantially above actual usage. The
[qualified larger controls](../../../docs/reports/numerical-mps-memory-publication-2026-10-10.md)
record both gaps and planning time. Unsupported estimation is not a refusal of
the underlying native computation. These helpers do not reserve later sweeps,
window expansions, measurements or sizes, and do not install a machine ceiling.

For measurements, count the selected retained columns and the actual Schmidt
coefficient blocks or projection buffers. Charge-supported columns do not
require an ambient product-space ket. Sequential regions reuse workspace; their
peaks are not added as if all were live together. Large outputs still occupy
memory. Estimate from dimensions and representation, without running the solve
or enumerating its support solely to obtain a cost forecast. Comparable measured
costs help choose reasonable spare capacity; they do not replace accounting for
a changed dimension, method, representation or requested count.

`mps_memory.mes_requirements(states, region=region, n=2)` covers the default MES
purity cache. It takes native states or paths, without a physical `basis`
argument; see the [paired planning and measurement example](mps-operations.md#plan-and-run-a-selected-mes-search).
Use matching `n=1` for von Neumann searches: the query instead counts native
Schmidt cross environments, their charge-resolved Gram factorizations, retained
coefficient blocks and repeated complex SVD/gradient workspace. A single ray
uses its native Schmidt spectrum without a coefficient cache. Input/frame preparation and subsequent
evaluation are separate stage peaks. Optimizer iterations reuse the same
workspace; their number does not multiply memory. Neither path includes the
other entropy objective or a future solve. Planning reads shapes and charges,
without constructing the candidate sums or computing entropy.
