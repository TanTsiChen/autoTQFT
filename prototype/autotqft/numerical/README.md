# Physical numerical operations

These Python operations consume finite physical definitions, arrays and native tensors.
Use ordinary scripts and scientific files; no study registry or
producer session is needed. Function help owns argument conventions and
numerical defaults.

Independent ED and finite-MPS operations share physical inputs and ordinary
scientific files. The calling question determines the methods; neither the
operations nor C has a research-mode parameter. Function help owns numerical
defaults. Autonomous research qualification is separate from operation tests.

## Research role

Read H and the supplied physical conditions together. Use
`autotqft.lattice.physical_conditions.resolve_charges` for explicit finite
diagonal-charge conditions; numerical sector construction checks conservation.
Reevaluate filling expressions at each chosen size without rounding. Record the
actual finite target with observations and distinguish imposed restrictions
from additional computational blocks. An unused N parameter or initial state's
charge does not establish the physical problem. A fixed-charge separation is
not an unrestricted or charge-addition/removal gap. Missing historical scope
must be explained from its evidence, not silently guessed.

Answer the supplied physical question with actual double-precision calculations.
Use an available qualified operation when it fits; develop isolated scientific
code when a concrete missing capability or measured cost justifies it, and check
that code against suitable references. Inherit the job's numerical thread
settings; change them only for an explicit allocation or measured reason.
The optional compiled fixed-population binary ED action parallelizes independent
output rows in shared memory, including momentum blocks. It uses
`NUMBA_NUM_THREADS` from the caller's environment, set before importing Numba;
the eigensolver remains SLEPc. Direct numerical calls require no execution backend.
Other representations retain their existing NumPy actions. A thread allocation
alone does not make every operation parallel or guarantee a speedup.
Begin with practical small ED, or reuse qualified data that already supplies
that baseline. Choose the next geometry, size, state count or permitted method
from what it can resolve. Keep useful states for subsequent operations. Consult
the [ED research notes](ed-research.md) when planning spectra, geometry comparisons
or topological interpretation; operation help owns computational defaults.
Inspect initialization and revisit numerical output, including quiet or waiting
work. Elapsed time prompts review, not an automatic scientific rejection or stop.
Choose the next review interval from the observed stage, iteration/sweep/sector
duration, numerical trend and possible intervention; unfamiliar initialization
needs earlier attention than established long iterations. When returning for
later review, leave a concise account of the latest observation, original job
and output locations, next decision and reason for that interval. On re-entry,
inspect those jobs and changed output first; consult further notes and method
help as needed. Useful independent analysis may continue while a job runs.

Keep returned-pair accuracy, lowest-state coverage, a candidate low-energy
manifold and a physical gap distinct. First investigate low-energy structure
and its physical explanation across informative sizes, topologies and boundaries.
Use relevant local evidence and competing explanations. For a supported
candidate, normally prioritize suitable MES bases and modular S. Choose
independent TEE when it adds useful support or a cross-check, or is the more
informative practical route. Qualify T separately. These are research priorities,
not mandatory gates or a requirement to measure every quantity.
Ordinary entropy is a useful primitive, not a required research stage.
The default intrinsic-order study covers these quantities; Berry/Chern response
and transport require an explicitly broader question.

Reliable numerical defaults normally suffice. Change a setting for an observed
reason, explaining what uncertainty the next calculation can resolve. A request
flag is not a physical verdict. Judge whether uncertainty matters to the stated
question before pursuing more precision, states or size. Preserve raw measured
values and conventions; do not repair them into an expected theoretical answer.
Make a useful finite physical assessment when the evidence warrants it;
thermodynamic proof and complete TQFT identification are separate claims.
Missing measurements are not negative evidence, and uncertain classification
does not erase supported intrinsic order. A conventional-phase conclusion needs
positive evidence for that explanation. If characterization is requested,
pursue useful applicable modular information rather than stopping at an
existence label. S-derived dimensions and log(D) are not independent TEE;
absent T or unresolved finite TEE need not prevent a supported conclusion.
Investigate meaningful conflicting evidence. State unresolved observations
and why the next calculation is useful or why to stop; do not repeat work
just to complete an irrelevant requested window.

## Operations

| Input or operation | Python entry |
| --- | --- |
| Interpret the physical lattice contract | `autotqft.lattice.interpret` |
| Matrix-free full/charge-sector action | `hamiltonian.Hamiltonian` |
| Native finite MPO directly from an interpreted physical model | `hamiltonian.mpo` |
| One native finite-DMRG run with explicit initial state and optional reference MPS | `mps.solve` |
| Native state storage, overlap, regional entropy and cut preparation | `mps` |
| Shared ordinary-translation orbits, explicit momentum blocks and physical expansion/compression | `Hamiltonian.translations(...).sector(momenta)` |
| One explicit standard Hermitian solve, with optional retained initial columns | `ed.solve` |
| Selected-method ED workspace, without constructing H or loading the native solver | `ed.solver_workspace_bytes` |
| Physical chain coordinates and fermionic reordering | `basis.ProductBasis`, `basis.reorder_factors` |
| Save/load physical vectors, select/concatenate support, contract overlaps | `vectors` |
| ED regional entropy: each item in `result['states']` contains both `entropy_nats` and `renyi2_nats`; no order argument | `vectors.entropy` |
| Native-MPS regional entropy: select `n=1` or `n=2`; read `result['entropy_nats']` | `mps.entropy` |
| Requirements for one selected native solve | `mps_memory.solve_requirements` |
| Requirements for one selected native entropy, reorder or MES operation | `mps_memory.entropy_requirements`, `mps_memory.reorder_requirements`, `mps_memory.mes_requirements` |
| Total-parity weights when needed, independently of regional entropy | `vectors.parity` |
| Finite KP/LW entropy subtraction on explicitly selected regions and states | `entanglement.entropy_subtraction` |
| ED Renyi-2 minimization in an explicit span and cut, with raw candidate overlaps and native convergence diagnostics | `mes.minimize_entropy` |
| Native finite-MPS Renyi-2 candidates in an explicit span/cut | `mps_mes.minimize_entropy` |
| Native coherent MPS sum with coefficients and physical norm retained | `mps_mes.combine` |
| Graded physical factor action, distinct from a passive chain reorder | `mps.permute` |
| Explicit graded factor action and raw ED projection with direct subspace leakage | `vectors.permute`, `vectors.project` |
| Phase-fixed two-cut representative, three-cut S and generators from an explicitly justified physical action | `modular.phase_fixed_overlap`, `modular.s_from_three_cuts`, `modular.from_action` |
| Conditional relative-spin branches using retained three-cut phases and explicit attachment/vacuum hypotheses | `modular.spins_from_three_cuts` |

DMRG constructs its input with `hamiltonian.mpo(model, charges=..., moduli=...)`.
It shares physical interpretation, Hermiticity and declared-charge checks with
ED, but does not instantiate an ED Hamiltonian or run its global realness proof.
TeNPy builds the MPO first. If its tensor buffers are complex with exactly zero
imaginary parts, native block conversion stores them as float64. Genuine complex
entries are retained even when small; source-evaluation residue is handled once
at the input boundary, not by a second tolerance on MPO tensors. A real physical
operator can have a complex MPO representation, so taking each tensor's real
part is not a general conversion. Read the returned `model.H_MPO.dtype` for its
actual arithmetic and storage. No MPO-to-dense conversion occurs in production.

The returned `model.lat` carries the already ordered native sites. Physical
geometry and regions come from the input contract's `geometry` and
`ProductBasis`, not this `TrivialLattice`. Periodic physical couplings remain
in the finite MPO; open tensor-chain ends do not imply open physical boundaries.
The carrier's artificial unit cell has no physical ring width. Independently
constructed native lattice models can also be passed directly to `mps.solve`.

Select a physical region using the contract's positions and boundaries; then
use `region = basis.indices(physical_factors)`, where each factor is
`(cell_coordinates, basis_site_name)`. ED and MPS use this same lookup. The
basis saved with a state defines its current chain order. After a measurement
rearrangement, use `ordered_basis.indices(physical_factors)` instead of reusing
the old integers. For a contract `geometry.torus_band(...)` result, retain
`[geometry.factors[i] for i in band['factor_indices']]` as the physical selection.
This lookup does not decide whether the region is suitable for TEE or MES.
For lifted rectangular patches, `geometry.window(bounds)` includes basis
offsets and reports full-period identifications and open-cell-box contact.
The [entanglement notes](entanglement.md) explain region and method choices
when needed; entropy arithmetic does not certify their physical applicability.

The current ED/MPO construction paths require Hermiticity. Shared physical
preparation checks the absolute adjoint-difference bound (default 1e-10 in input
energy units) before construction, independently of dtype or any target TQFT.
Failure rejects this numerical method, not the physical model or category in
general. The input is never symmetrized. TeNPy's automatic structural sanity
checks do not supply this premise; its optional `is_hermitian()` uses a different
relative squared-norm criterion and is not called as a second runtime gate.

For a cold DMRG start, native `MPS.from_product_state` can use the constructed
MPO's ordered sites and dtype. The chosen local digits determine the physical
charge sector; native `chargeL` only sets a virtual-boundary convention. For an
explicit alternative seed, `MPS.perturb` accepts a finite `N_steps` and a
`trunc_params.chi_max` ceiling without requiring that bond to be reached. It
acts in place; use a copy when retaining the source. With `close_1=False`, native
code selects real or complex random gates from the MPS dtype and canonicalizes
afterwards. These are available operations, not mandatory research stages or a
fixed initialization recipe. A useful retained MPS can pass directly to
`mps.solve`, which works on its own copy and does not randomize it. Native sweep
stability still needs comparison with the physical energy and relevant evidence.

`mps.solve(..., observer=..., stop_requested=...)` exposes native local-update
and sweep progress. An optional zero-argument stop callback is checked at native
sweep boundaries and returns the current prepared state normally, after native
cleanup. A command can use `stop_requested=lambda: Path('stop').exists()` so the
researcher can request a scientific stop and retain that MPS. Save the returned
state using `mps.save`; its `stopped_by_request` diagnostic does not establish
convergence. This differs from C's process termination. Neither memory forecasts
nor walltime automatically create such a request.

Native calls can also mutate their option dictionaries. For example, `perturb`
adds native configuration and truncation objects, so retain the plain requested
settings separately when writing a JSON research record:

```python
from copy import deepcopy

requested = {'N_steps': steps, 'trunc_params': {'chi_max': initial_bond}}
initial.perturb(deepcopy(requested), close_1=False)
# `requested` still contains the original plain settings for the record.
```

Save a completed MPS with `mps.save`. A later report/JSON error can be repaired
using that state; it does not require another DMRG solve.

`mps.solve` and `mps.load` finish with one native
`canonical_form()`, using its defaults `renormalize=True` and `cutoff=0`. This prepares
the same variational ray for a group of measurements; it does not add DMRG sweeps
or certify convergence. Reuse the returned native MPS for entropy, local
observables and other measurements. For independently constructed or modified
native tensors, call the same native method once before measurement. Form tags
alone are not evidence of accurate Schmidt data. Read-only measurement does not
repeat preparation; operations such as rearrangement prepare their
changed working state when needed. Saving only serializes the supplied state.
Preparation normalizes the tensor representation and retains the same physical
ray; native `state.norm` metadata is unchanged. It modifies the in-memory object,
not its file; use a native copy when the caller also needs the original representation.

`mps.entropy(psi, basis, region=...)` returns one `entropy_nats` and the actual
`method`; `n=1` selects von Neumann entropy, `n=2` selects Renyi-2. A nonzero
overall `psi.norm` cancels from this normalized-ray quantity. No entropy spectrum
or purity is computed implicitly. The default uses stored bond values where
applicable, otherwise native `segment` or `segment2` by comparing region and
boundary dimensions. These native contractions preserve charge blocks and add
no truncation. Select `method` explicitly when needed; this simple route choice
is not a memory estimate. Disconnected fermion modes retain their graded cut
through native swaps; ordinary tensor partial trace can describe a different
subsystem even at fixed particle number. Only the swap path accepts
`trunc_params` and returns rearrangement diagnostics. Its adjustable native
`chi_max` defaults to `max(psi.chi)`, the current chain's largest bond, including
when the dict is empty or only supplies another parameter. This uses the
supplied MPS, not a previous DMRG request or producer record. The chosen cap is
visible in the `mps_reorder_start` event and returned `rearrangement.trunc_params`.
To select another measurement cap, use
`mps.entropy(psi, basis, region=region, method='swap', trunc_params={'chi_max': measurement_chi})`.
An explicit `chi_max=None` removes that cap; other omitted settings keep their
native defaults. For no requested truncation, explicitly set `chi_max`,
`svd_min` and `trunc_cut` to `None` in that dict.

Use `help(mps)` for the shared DMRG/swap/compression truncation controls and
`help(mps.entropy)` for this operation's default and override. They retain
[TeNPy's parameter meanings](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.linalg.truncation.truncate.html).
The default cap is a starting setting, not an entropy accuracy claim: a new
chain ordering can require greater bond even for the same physical state.
Compare actual target measurements when refinement is useful, retaining their
settings and approximation diagnostics alongside the scalar entropy or finite
TEE combination. Discarded weight is not an entropy-error certificate. Physical
region selection, sufficiency of precision and interpretation remain caller
responsibilities; no automatic increase or physical acceptance threshold is added.

For subsequent native calculations on the rearranged state, use
`cut, ordered_basis, diagnostics = mps.prepare_cut(psi, basis, region=region, trunc_params=options)`.
The requested region moves to the prefix in its original internal order; the
complement also remains ordered. The returned native copy preserves site
operators and has its cut at `diagnostics['bond']`. Save it with the returned
physical basis. This explicit operation never substitutes the complement, so
independently prepared candidates use the same coordinates. Entropy's swap
route reuses this operation; direct regional entropy needs no such preparation.
For a general coordinate order use
`changed, ordered_basis, diagnostics = mps.reorder(psi, basis, order, trunc_params=options)`.
Output site `j` is input site `order[j]`; physical labels move with the tensors.
This is a passive coordinate change, not a physical symmetry action. Both
operations use the same native graded swaps, truncation controls and progress.
After actual exchanges they prepare the returned chain once with native
`canonical_form(cutoff=0)`, including when discarded weight is zero: a zero
Schmidt direction can otherwise make a later native gauge conversion divide by
zero. Identity order needs no additional preparation.

Use native `MPS.add` and `MPS.overlap` for coherent sums and overlaps. Addition
preserves complex coefficients and the stored norms; it can enlarge bonds and
has its own native SVD cutoff. Before adding compatible candidate copies, native
`candidate.gauge_total_charge(candidate.get_total_charge())` aligns internal
tensor charge conventions without changing physical amplitudes or the sector.
Equal physical total charge alone need not make those internal conventions
equal after swaps/canonicalization. Ordinary entropy and overlap do not need
this addition-specific preparation. Different physical sectors are not silently
converted. `mps_mes.combine(states, coefficients)` performs this native
preparation/addition on private copies, retaining the coefficients and norm.

`mps_mes.minimize_entropy(states, basis, region=...)` searches complex rays in
the supplied finite MPS span. It prepares each cut once with the same adjustable
`trunc_params`, builds a native orthonormal working frame and caches the small
Renyi-2 contraction tensor. SciPy searches coefficient space; there is no
whole-chain reconstruction on each optimizer iteration or return. The result
contains ordinary native `frame` states, their reordered `basis`, candidate
`coordinates`, actual overlaps, entropies and optimizer/rearrangement diagnostics.
Save frame states with `mps.save` and coordinates with NumPy when needed;
no special MES archive or producer session is required. Coordinates refer to
the returned frame, not the original input MPS. Optional starting `initial`
coefficients, however, refer to the original inputs including their stored norms.

For cross-cut S observations, retain the selected MES coordinates **and their
actual native frames**. A coefficient-only dot product between independent
searches is not their physical overlap. The frames can differ in both chain
order and gauge. Align them explicitly with `mps.reorder`, then use native
contractions and ordinary small-matrix multiplication. For example, with MES
results `a`, `b` and selected column indices `ia`, `ib`:

```python
order = [b['basis'].factors.index(f) for f in a['basis'].factors]
aligned = [mps.reorder(s, b['basis'], order, trunc_params=measurement_options)
           for s in b['frame']]
cross = mps.overlap(a['frame'], a['basis'],
                    [s for s, _, _ in aligned], aligned[0][1])
raw = a['coordinates'][:, ia].conj().T @ cross @ b['coordinates'][:, ib]
representative = modular.phase_fixed_overlap(raw)
```

Read the returned rearrangement diagnostics and the selected rays' actual
Gram matrices. If alignment truncates, the finite overlaps and normalization
can change; refine from the original frames when needed. Small self-Gram or
canonical defects alone do not establish correct cross overlaps. Preserve raw
complex entries and finite nonorthogonality: do not orthogonalize the selected
MES rays or replace the observed matrix by a nearest unitary/target matrix.
These operations need no full ket or additional state solve.

The two-cut phase-fixed representative is conditional on physical oriented
cuts and their label/Abelian-anchor choices; it is not automatically a uniquely
labelled S. With three suitable cycles and their explicit assumptions,
`modular.s_from_three_cuts` consumes the three measured cross-overlap matrices.
See `help(modular)` and the extraction functions for conventions and limitations.
These built-in formulas are not an exhaustive list of extraction methods. MES
is required by these cut-based formulas, not by every possible S/T route. Choose
a method for its physical assumptions and feasible measurements. An unavailable
rotation or an unqualified cut excludes that route, not the observable in
principle; report which route was examined and what remains unmeasured.
No T follows from two-cut overlaps alone. For the physical-action route, the
operation and its applicability are a separate measurement, not a guessed site
permutation.
For an explicitly justified factor action, `mps.permute` keeps the output
physical basis fixed; `mps.reorder` instead moves coordinate labels with the
tensors. Both use the same native swaps and exposed truncation controls.
Additional gates use TeNPy's `apply_local_op`/`apply_local_term`; prepare the
changed chain with native canonical form before the next group of measurements.
Contract the original and transformed rays with `mps.overlap`, retain their
actual Gram matrices, and supply the raw action matrix and justified cycle word
to `modular.from_action`. Its `word` and `vacuum` arguments record hypotheses;
accepting those inputs does not certify their physical meaning. There is no
automatic rotation-to-T rule. Leakage
estimated from a difference of Gram matrices loses relative accuracy near zero;
retain that resolution limit rather than interpreting roundoff as a positive
leakage or certified exact preservation. Nonorthogonal MES rays need their
actual source metric, not an identity-metric substitution.

For a cut-width comparison at one physical instance, first distinguish the
same physical operation from a different action or oriented cycle. Use actual
cross-overlaps after aligning physical coordinates; equal array shapes and
coefficient labels do not identify rays. If `A` and `B` are two full frames of
the same span, `G = A.conj().T @ A`, `K = A.conj().T @ B`, and the standard
linear solve `P = scipy.linalg.solve(G, K)` expresses `B = A @ P`. Raw action
matrices then transform as `M_B = P.conj().T @ M_A @ P`. Check the actual span
residual and conditioning before using that equality; for native MPS the
Gram-based squared residual has the cancellation limit described above.
This is a coordinate-consistency check, **not** evidence that the individual
MES rays are stable under changing the cut. For that question inspect normalized
physical ray overlaps, phase/permutation correspondences, ambiguities, and the
remaining complex action differences. Keep the original finite rays and Gram
matrices. Neither a full basis change nor an arbitrary best label match establishes
anyon identification or turns a supplied action into a modular operation.
These are compositions of the existing overlaps and standard linear algebra;
no separate comparison mode or state-solver record is needed.

Reconstruct a selected ray with `mps_mes.combine(result['frame'],
result['coordinates'][:, column])`; independent native entropy uses the returned
`basis` and prefix `range(result['bond'])`. This is useful for a new contraction
route or a questioned numerical result; search does not repeat all those full
MPS sums automatically. Addition's native `cutoff=1e-15`, swap truncation and
optimizer `gradient_tolerance=1e-8` serve different operations. Native sums can
enlarge bonds. If rearrangement changes the evidence, refine from the original
states, not previously truncated cuts. A small canonical defect does not bound
that truncation's entropy bias.

Optimizer success alone does not establish a minimum, independent MES rays,
completeness or topological order. All attempts, including stationary maxima
and flat families, remain observations; use restarts, entropies, overlaps and
relevant refinement to select useful candidates. This tool neither forces the
MES rays orthogonal nor selects the physical low-energy subspace. Cross-cut S
and applicable physical-action extraction use the separate compositions above;
complete autonomous research qualification remains separate.

Receive physical charges/filling with the Hamiltonian, independently of solver
choices. `autotqft.lattice.physical_conditions.resolve_charges(model, conditions)`
returns ordinary `charges`, `target`, `moduli` data for the finite instance, or
`None` when unrestricted. ED passes these to `Hamiltonian.sector`; DMRG passes
charges/moduli to `hamiltonian.mpo` and checks the initial MPS's
`get_total_charge(only_physical_legs=True)` against target. This does not require
an ED report or a lattice-proposer session in either solver. The native sector
is a physical restriction only when the research input says so. See the
[physical-input contract](../../../docs/design/numerical-input.md#physical-research-conditions).

The short module names above are under `autotqft.numerical`. Inspect `help` on
the operation you need. Select columns with ordinary slicing and form explicit
coherent combinations with ordinary coefficients. Energy differences, plots,
fits and further analyses can be ordinary numerical scripts over saved results;
their assumptions and uncertainty remain part of the analysis.

ED Schmidt entropy uses SciPy's native LAPACK `gesdd`, retrying `gesvd` only on
nonconvergence. Both failures remain an error; neither path changes the input
state, double precision or normalization criterion. This is a numerical default,
not another research setting.

An ED MES result retains an ordinary orthonormal `frame` array on the supplied
physical basis/support and complex candidate `coordinates`. Form selected rays
as `result['frame'] @ result['coordinates'][:, selected]`. The frame changes
coordinates within the supplied span; it does not orthogonalize the MES rays.
Their finite mutual overlaps remain measured observations. Save the frame with
`vectors.save` and the small coordinate array with NumPy when needed. No producer
or special MES archive is required. This avoids unstable inverse coefficients
on nearly dependent input columns; `input_frame_condition_number` reports that
input conditioning separately. Include the returned frame in retained memory.
For another optimization using these coordinates as starts, supply this returned
frame as the input columns. Two independently prepared frames need their actual
cross overlap: compute overlaps of the physical rays, or use
`C_left.conj().T @ (Q_left.conj().T @ Q_right) @ C_right` when both frames have
the same physical support. Equal dimensions or self-Gram matrices do not make
the middle factor the identity; `vectors.overlap` also handles distinct supports.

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
```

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
