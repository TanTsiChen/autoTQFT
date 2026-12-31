# Physical numerical operations

Use `autotqft.numerical` from a script or an independent research session.
Exact diagonalization (ED) and the density matrix renormalization group
(DMRG) use the same model and physical conditions. A calculation can start
from a model definition or from retained states.

- [`ed.solve`](ed.py) uses SLEPc for matrix-free ED. The default is
  `method="lobpcg"`. Select `method="gd"` for block generalized Davidson.
- [`mps.solve`](mps.py) runs finite-system two-site DMRG with
  [TeNPy](https://doi.org/10.21468/SciPostPhysCodeb.41). Specify the maximum
  bond dimension and number of sweeps in the solver options.

1. Choose a lattice geometry, boundary conditions and observables suited to
   the physical question.
2. For a study at fixed filling or magnetization, [prepare the model and
   conditions together](../../../docs/design/numerical-input.md). Determine
   which sectors are relevant to the physical question.
3. Choose [ED](ed-operations.md) or [finite MPS](mps-operations.md)
   using [resource estimates](resource-requirements.md). Keep the solver
   diagnostics and the basis of the retained states.
4. Use the [measurement operations](#operations) to study those states.
   Read the [entanglement guide](entanglement.md) before interpreting
   entropies and overlaps.

Function help gives argument conventions and defaults. The
[research protocol](../../../docs/design/first-round-numerical-protocol.md)
explains how to assess finite evidence. An optional [agent session](../../../docs/guides/numerical-research.md#ordinary-file-numerical-research)
uses the same operations and ordinary files.

<details>
<summary><strong>Planning an independent numerical study</strong></summary>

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
An explicit size/geometry, growth question or retained-state refinement objective
is part of that task. Choose compatible methods, solver settings and allocations;
suggested tactics do not bind those choices. Select sizes and parameter points
where the question leaves them open. Explain what the requested work established,
what remains unresolved and why any part was deferred, changed or stopped;
do not silently substitute an easier physical problem. Reuse compatible retained
states at their original scope. These requests do not supply a target answer
or require computation until a desired phase is obtained.
Use an available qualified operation when it fits; develop isolated scientific
code when a concrete missing capability or measured cost justifies it, and check
that code against suitable references. Inherit the job's numerical thread
settings; change them only for an explicit allocation or measured reason.
Optional compiled ED actions parallelize independent output rows in shared
memory, including momentum blocks. Binary fixed-population supports use direct
ranking; nonbinary charge supports use the existing local products and selected
physical indices, without an ambient-space lookup. They use
`NUMBA_NUM_THREADS` from the caller's environment, set before importing Numba;
the eigensolver remains SLEPc. Direct numerical calls require no execution backend.
Unsupported representations and absent Numba retain their existing NumPy
actions. A thread allocation alone does not make every operation parallel or
guarantee a speedup.
Choose the initial and subsequent methods from the physical question, compatible
retained evidence, applicable representations and actual solve-plus-measurement
cost. Small ED is useful for spectral references and informative finite problems;
qualified finite DMRG does not require a fresh ED baseline for every inquiry.
Choose geometry, size and state count for the uncertainty they can resolve, and
keep useful states. Consult the [ED research notes](ed-research.md) or
[native finite-MPS notes](mps-operations.md) for the selected method; operation
help owns computational defaults.
When a finite study leaves a consequential question unresolved, compare useful
geometry, state-preparation and measurement alternatives, then execute a selected
feasible continuation or explain why to stop. An ED scale limit, a method's name,
an allocation estimate or a generic claim of expense does not decide this.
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
The general extraction targets are topology-dependent GSD, TEE/total quantum
dimension, individual quantum dimensions, modular S and topological spins/
relative T. Choose useful applicable routes progressively; the priorities above
do not remove any of these targets. Physically justified Berry holonomy,
including Dehn-twist paths for modular extraction, is within this scope.
A separate response, Chern-number or charge/heat-transport investigation requires
a broader question.

Entanglement spectra (including particle or symmetry-resolved spectra) and
their level counting are optional auxiliary evidence, not generic target
topological data. Select them for a concrete
scientific question; an unresolved MES/S result does not itself require ES.
Retain their physical interpretation and limitations; an ES counting pattern
alone is not a phase verdict or a substitute for the requested topological data.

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

</details>

<details>
<summary><strong>Python operations by input and observable</strong></summary>

## Operations

For small result summaries, use `records.json_values` before
`json.dumps(..., allow_nan=False)`; the [ED output example](ed-operations.md#retaining-states-and-small-result-records)
includes physical-coordinate tuples and complex projected matrices. Save
native states separately before report formatting. An export exception does
not invalidate a completed solve: inspect and reuse its retained states, keep
the failed output receipt, and write recovered observations under a new name.
Do not reconstruct an absent full spectrum from a smaller saved state window.

| Input or operation | Python entry |
| --- | --- |
| Interpret the physical lattice contract | `autotqft.lattice.interpret` |
| Exact local operator in the contract's reference basis | `model.spaces[space_name].matrix(operator_id)`; see [local observable arithmetic](ed-operations.md#local-observable-arithmetic) and [native MPS operator inputs](mps-operations.md#local-operators-and-correlations) |
| Matrix-free full/charge-sector action | `hamiltonian.Hamiltonian` |
| Native finite MPO directly from an interpreted physical model | `hamiltonian.mpo` |
| One native finite-DMRG run with explicit initial state and optional reference MPS | `mps.solve` |
| Native state storage, overlap, regional entropy and cut preparation | `mps` |
| Optional lower-workspace centered MPS energy variance, using complete native Hamiltonian terms | `mps_moments.variance` |
| Raw centered second-moment matrix element between original native MPS, without constructing their coherent sum | `mps_moments.second_moment` |
| Selected local-product matrix elements, sharing the complete shifted-H environment | `mps_moments.product_matrix_elements` |
| Shared ordinary-translation orbits, explicit momentum blocks and physical expansion/compression | `Hamiltonian.translations(...).sector(momenta)` |
| One explicit standard Hermitian solve, optional retained initial columns and caller-requested native checkpoint return | `ed.solve` |
| Selected-method ED workspace, without constructing H or loading the native solver | `ed.solver_workspace_bytes` |
| Physical chain coordinates and fermionic reordering | `basis.ProductBasis`, `basis.reorder_factors` |
| Save/load physical vectors, select/concatenate support, contract overlaps | `vectors` |
| Explicit strict-JSON values for selected small observations and native diagnostics | `records.json_values` |
| ED regional entropy: each item in `result['states']` contains both `entropy_nats` and `renyi2_nats`; no order argument | `vectors.entropy` |
| Native-MPS regional entropy: select `n=1` or `n=2`; read `result['entropy_nats']` | `mps.entropy` |
| Finite-MPS Schmidt probabilities/energies and physical prefix charges, without a new contraction | `mps.schmidt_spectrum` |
| Schmidt-weighted partial physical permutations at explicit contiguous-block boundaries, using native charge blocks | `mps_symmetry.permuted_prefixes` |
| Requirements for one selected native solve | `mps_memory.solve_requirements` |
| Requirements for one selected native entropy, reorder or MES operation | `mps_memory.entropy_requirements`, `mps_memory.reorder_requirements`, `mps_memory.mes_requirements` |
| Requirements for the explicitly selected local-product variance route | `mps_memory.local_variance_requirements` |
| Requirements for one selected two-MPS local-product second moment | `mps_memory.local_second_moment_requirements` |
| Requirements for selected local-product matrix elements in one shared H environment | `mps_memory.product_matrix_elements_requirements` |
| Total-parity weights when needed, independently of regional entropy | `vectors.parity` |
| Finite KP/LW entropy subtraction on explicitly selected regions and states | `entanglement.entropy_subtraction` |
| ED entropy minimization in an explicit span/cut: default `n=2`, optional von Neumann `n=1`, raw overlaps and convergence diagnostics | `mes.minimize_entropy` |
| Native finite-MPS entropy candidates in an explicit span/cut: default `n=2`, optional `n=1` | `mps_mes.minimize_entropy` |
| Native coherent MPS sum with coefficients and physical norm retained | `mps_mes.combine` |
| Graded physical factor action, distinct from a passive chain reorder | `mps.permute` |
| Explicit graded factor action and raw ED projection with direct subspace leakage | `vectors.permute`, `vectors.project` |
| Phase-fixed two-cut representative, three-cut S and generators from an explicitly justified physical action | `modular.phase_fixed_overlap`, `modular.s_from_three_cuts`, `modular.from_action` |
| Conditional relative-spin branches using retained three-cut phases and explicit attachment/vacuum hypotheses | `modular.spins_from_three_cuts` |
| Open subspace parallel transport from chronological orthonormal-frame overlaps; a closed operation additionally needs an explicit raw endpoint overlap | `modular.subspace_parallel_transport` |

</details>

## Operation details on demand

The short module names above are under `autotqft.numerical`. Read the selected
operation's function help and the relevant notes when needed:

- [ED operations](ed-operations.md): physical conditions, saved vectors, entropy
  and MES coordinates.
- [Native MPS operations](mps-operations.md): MPO and initial state, DMRG,
  retained tensors, entropy, swaps and cross-cut measurements.
- [Physical regions and entanglement interpretation](entanglement.md):
  coordinates, applicable entropy/modular routes and comparison of cuts.
- [Resource requirements](resource-requirements.md): one selected command
  and the existing ED/MPS requirement helpers.

These notes explain callable operations; they are not an additional research
checklist. Function defaults remain with the functions.

The current ED/MPO construction paths require Hermiticity. Shared physical
preparation checks the absolute adjoint-difference bound (default 1e-10 in input
energy units) before construction, independently of dtype or any target TQFT.
Failure rejects this numerical method, not the physical model or category in
general. The input is never symmetrized. TeNPy's automatic structural sanity
checks do not supply this premise; its optional `is_hermitian()` uses a different
relative squared-norm criterion and is not called as a second runtime gate.

Receive physical charges/filling with the Hamiltonian, independently of solver
choices. `autotqft.lattice.physical_conditions.resolve_charges(model, conditions)`
returns ordinary `charges`, `target`, `moduli` data for the finite instance, or
`None` when unrestricted. ED passes these to `Hamiltonian.sector`; DMRG passes
charges/moduli to `hamiltonian.mpo` and checks the initial MPS's
`get_total_charge(only_physical_legs=True)` against target. This does not require
an ED report or a lattice-proposer session in either solver. The native sector
is a physical restriction only when the research input says so. See the
[physical-input contract](../../../docs/design/numerical-input.md#physical-research-conditions).
