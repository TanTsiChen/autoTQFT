# Exact Diagonalization Workflow Contract

## Purpose

This contract governs generated finite-system ED code. The default algorithm
represents a spin Hamiltonian as weighted Pauli strings and applies it
matrix-free inside a Lanczos eigensolver.

An ED request must explicitly select this method. GPU acceleration, CUDA, and
MATLAB-compatible output are optional capabilities, not baseline project
requirements.

## Current availability gate

This document defines the target execution and result contract. The current
library has neither a promoted ED implementation nor a tracked ED Julia
environment declaration. Until both are present and the implementation passes
the required smoke validation, the entry agent must stop before run creation
and report `UNRESOLVED` with the missing capabilities. It must not substitute
the DMRG environment, invent dependency versions, or present generated
untested code as a completed calculation.

The remaining sections become executable requirements after that promotion
gate is satisfied.

## Inputs and authority

Resolve conflicts in this order:

1. the current user request;
2. the selected model specification under `lattice_numerics/models/`;
3. the run configuration and this method contract;
4. the explicitly selected compute-resource profile;
5. portable method defaults.

The run configuration declares:

- model identifier, parameters, lattice sizes, and boundary conditions;
- requested global state count `E_cut`;
- Lanczos subspace size, residual tolerance, and iteration or restart bounds;
- per-sector initial target count;
- execution backend (`cpu` or `cuda`);
- output format;
- selected resource profile; and
- output schema version.

Once ED is promoted, the selected resource profile must supply the ignored
local Julia Project reference corresponding to the tracked ED environment
declaration. Result metadata records only that tracked declaration, never a
local Manifest or installed-package snapshot.

Every finite bound must have an explicit semantic role. An operational
iteration bound cannot be interpreted as a mathematical truncation or a
scientific negative result.

After TOML parsing, the configuration must validate against
`lattice_numerics/library/ed/schemas/ed-run-config-v1.schema.json`.

## Run paths

Find the repository root dynamically and persist only repository-root-relative
POSIX paths. A generated run uses:

```text
lattice_numerics/work/<model>/ed/<run_id>/
├── run.toml
├── generated/
│   ├── main.jl
│   └── submit.slurm
├── inputs/
├── checkpoints/
├── outputs/
├── logs/
└── scratch/
```

Generate `submit.slurm` only for a selected scheduler resource. Code must not
depend on the launch directory. Generated metadata must not contain user or
host identity, credentials, personal paths, or absolute filesystem paths.
Generated programs must not emit environment dumps or machine identity. If an
external scheduler or runtime produces raw diagnostics containing such data,
keep those diagnostics under
`lattice_numerics/resources/local/<profile-id>/diagnostics/<run_id>/` and
write only a sanitized structured event and repository-relative diagnostic
reference into the run log.

## Hamiltonian representation

Construct a coefficient map of Pauli strings from the selected model and
physical-site mapping. Pauli strings represent operators; they are not a
state-space basis.

The Hamiltonian-vector product must apply the term map directly. Do not
construct, save, or diagonalize the full Hamiltonian matrix merely for
convenience.

Do not pre-impose a gauge sector, stabilizer sector, topological sector,
analytic eigenvalue, or known degeneracy unless the user explicitly requests a
separately documented model-specific reduction. A known answer must not be
used to assemble or filter the numerical spectrum.

Before execution, independently verify:

- the number and supports of terms;
- Hermiticity under the declared coefficient convention;
- the qubit/site index map;
- boundary wrapping; and
- agreement between runtime parameters and the model specification.

## Translation-symmetry detection

Determine translation symmetry from the resolved Hamiltonian term map, not
from the model name or the appearance of uniform couplings.

For each periodic direction:

1. translate every resolved Pauli term and its coefficient by one unit cell;
2. compare the complete translated coefficient map with the original;
3. if unit translation fails, test larger steps that could generate a
   nontrivial subgroup; and
4. record the verified period or absence of symmetry.

If a direction's symmetry depends on runtime parameters, evaluate the actual
parameters and record the result.

For every verified translation direction, construct momentum-adapted bases
using orbit representatives, momentum phases, short-orbit stabilizer
compatibility, and correct normalization. Only the zero-momentum basis is
translation-invariant; nonzero-momentum bases carry nontrivial phase
representations.

Enumerate all allowed sectors:

- all two-dimensional sectors when both directions are symmetric;
- all one-dimensional sectors when exactly one direction is symmetric; or
- one explicitly labelled unreduced sector when neither direction is
  symmetric.

Never drop a valid sector to reduce memory. A direction without translation
symmetry has a null momentum label, not a fabricated zero momentum.

## Matrix-free Lanczos

The generated solver may define only helpers directly needed for Pauli-string
application, symmetry-orbit construction, and Lanczos.

Within each sector:

- keep basis vectors, Hamiltonian applications, orthogonalization, projected
  eigenproblems, and residual checks on the selected backend;
- lock states only according to the declared residual criterion;
- record Ritz values, residual norms, iteration/restart state, and convergence
  status;
- preserve deterministic sector-local ordering by
  `(energy, solver_discovery_index)`; and
- transfer only compact final scalars and explicitly requested eigenvectors.

For a CUDA-selected run, verify CUDA availability before allocation and forbid
implicit CPU scalar indexing or silent CPU fallback. For a CPU-selected run,
CUDA is not required.

## Adaptive sector coverage

Let `initial_sector_target` be the declared first-pass target. In each sector,
solve that many lowest states or the entire sector when its dimension is
smaller.

Merge converged candidates globally. If fewer than `E_cut` candidates exist,
continue unsaturated sectors. Once at least `E_cut` candidates are available,
let the current global `E_cut`-th energy define the coverage threshold.
Continue every sector that can still contribute a missing lower state until
each sector is:

- exhausted;
- represented by at least `E_cut` states; or
- certified by its next-state lower-bound logic to lie above the current
  threshold.

Recompute the global threshold after every extension. If the chosen Lanczos
implementation cannot provide a sound next-state coverage condition, it must
use a conservative completion rule or report unresolved coverage. It must not
declare a global lowest spectrum from an unchecked fixed candidate pool.

Sort the final global candidates by:

```text
(energy, momentum_indices_with_nulls_last, sector_state_index)
```

Document the exact null and tie conventions in the run schema.

## Smoke, production, and monitoring

Before production, run a legal small configuration with the same generated
source, environment, backend semantics, and result validators. It must cover:

- matrix-free term application against an independently computed small-system
  reference;
- translation-symmetry detection;
- sector enumeration and basis normalization;
- Lanczos residual checks;
- global sector merge; and
- artifact write/readback.

After smoke passes, launch production on the selected resource and monitor it
to a terminal local-process or scheduler state. Review stdout, stderr,
workflow events, sector progress, locked-state residuals, and elapsed time.
Resource-capacity and machine-identity details remain only in the selected
ignored local profile.

A zero exit code is not sufficient. Failure, timeout, missing accelerator, or
resource exhaustion is operational evidence and cannot be reported as a
scientific absence of low-energy states.

## Logging

Append and flush one structured event whenever a state is locked or confirmed.
Record:

- sector label;
- sector-local state index;
- energy and residual norm;
- iteration or shared batch timing;
- cumulative sector timing;
- convergence status.

If several states share one Ritz extraction, label timing as shared rather
than inventing per-state measurements.

The final log includes all enumerated sectors, their dimensions and completion
conditions, the global ordering, total timing, and artifact-validation
outcome. It does not copy machine capacity, installed-package snapshots, or
identity from the selected resource profile.

## Output contract

Write output below
`lattice_numerics/work/<model>/ed/<run_id>/outputs/` through temporary files
and validate readback before canonical replacement.

Every run writes a compact JSON sidecar containing:

- model and actual inputs;
- resolved per-direction translation-symmetry decisions;
- all enumerated sectors;
- sector dimensions, energies, residuals, and `sector_state_index` mappings;
- the global lowest `E_cut` mapping;
- solver and backend settings;
- timing;
- coverage status and limitations; and
- artifact-validation results.

The sidecar must validate against
`lattice_numerics/library/ed/schemas/ed-result-v1.schema.json`.

Do not store Krylov bases, full basis-state lists, residual histories with
unbounded size, or duplicated Hamiltonian matrices in JSON.

The numerical-array artifact format must be explicit:

- use HDF5 when the run requests the portable default;
- use a genuine MAT-file v7.3 only when MATLAB compatibility is explicitly
  requested and the required package is available; and
- never disguise HDF5, NPZ, or another container by changing its suffix.

Unless eigenvectors are explicitly requested, store only the requested global
energies and their sector mapping. If eigenvectors are requested, document the
space, basis ordering, normalization, phase convention, and storage cost.

## Completion gate

Report completion only when:

- the Hamiltonian term and Hermiticity checks pass;
- symmetry decisions are derived from actual resolved terms;
- every allowed sector is included;
- Lanczos residual criteria pass for reported states;
- global `E_cut` coverage is established under the declared rule;
- deterministic sector and global mappings are reconstructible;
- temporary artifacts pass schema and numerical readback;
- the JSON sidecar and numerical-array artifact agree; and
- terminal execution evidence has no unresolved error.

The final report must distinguish numerical error, iteration bounds, resource
bounds, and any unresolved global-coverage obligation.
