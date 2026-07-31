# Lattice Numerics

`lattice_numerics` is a model-driven workspace for generating, running, and
validating lattice calculations. The canonical agent entry point is
`lattice_numerics/agents_numerics.md`.

## Current status

- The toric-code model specification is registered in
  `lattice_numerics/models/toric_code/model.md`; its model-owned numerical
  bindings are indexed separately under
  `lattice_numerics/models/toric_code/methods/INDEX.md`.
- The full-real-space honeycomb hard-core-boson Haldane model at
  `nu = 1/2` per unit cell is registered in
  `lattice_numerics/models/honeycomb_hardcore_boson/model.md`. Its model-owned
  ED representation, two-cut Renyi-2 MES, and modular-diagnostic conventions
  are indexed under
  `lattice_numerics/models/honeycomb_hardcore_boson/methods/INDEX.md`, with
  blind finite-size benchmarks kept separately under its benchmark index.
- DMRG method guidance, examples, configuration guidance, and output contracts
  are indexed from `lattice_numerics/library/dmrg/INDEX.md`.
- ED method guidance is indexed from
  `lattice_numerics/library/ed/INDEX.md`. ED is currently a specification-only
  method: it has no promoted implementation or tracked execution environment,
  so the entry workflow cannot route an ED request to production yet.
- Model-specific programs are generated on demand under
  `lattice_numerics/work/`; no generated production program or result is
  committed.
- Local execution is the default. Remote schedulers and accelerators are
  optional capabilities selected explicitly for a run.

## Minimum requirements

The numerical core of the current DMRG path requires:

- Julia;
- `ITensors.jl`;
- `ITensorMPS.jl`.

The reproducible DMRG environment is declared in
`lattice_numerics/environments/dmrg/Project.toml`. The current production
artifact contract also uses `HDF5.jl` and `JSON3.jl`. They are workflow I/O
dependencies, not machine-wide requirements, and belong in the selected
environment rather than in machine setup notes.

The following capabilities are optional and must be requested by the selected
workflow:

- `CUDA.jl` for a GPU implementation;
- `MAT.jl` for MATLAB-compatible ED output;
- `MKL.jl` for an explicitly selected CPU optimization;
- SSH and a scheduler client for remote execution.

No cluster, node, accelerator, or local package snapshot is a baseline
requirement.

## Layout

| Path | Purpose | Git policy |
|---|---|---|
| `lattice_numerics/agents_numerics.md` | Agent entry point and orchestration contract | Tracked |
| `lattice_numerics/models/` | Physical model specifications and model-owned method bindings | Tracked |
| `lattice_numerics/library/` | ED/DMRG workflows, examples, templates, configs, and schemas | Tracked |
| `lattice_numerics/environments/` | Reproducible Julia project declarations | Tracked |
| `lattice_numerics/resources/examples/` | Generic resource-profile examples | Tracked |
| `lattice_numerics/resources/local/` | Machine-specific resource profiles | Ignored |
| `lattice_numerics/tools/` | Portable initialization and maintenance tools | Tracked |
| `lattice_numerics/work/` | Generated code, inputs, checkpoints, logs, and outputs | Ignored |

Generated runs use:

```text
lattice_numerics/work/<model>/<method>/<run_id>/
├── run.toml
├── generated/
├── inputs/
├── checkpoints/
├── outputs/
├── logs/
└── scratch/
```

The `work` tree is created only when a calculation starts. It has no tracked
placeholder.

## First use

The normal path is agent-driven. Give the agent a request such as:

```text
Read lattice_numerics/agents_numerics.md and run a local DMRG calculation for
toric_code with Lx=4, Ly=4, J_e=1, J_m=1, Dmax=128, and E_cut=4. Continue
through code generation, smoke, production, monitoring, and output validation.
```

When Julia is callable, the agent automatically creates the ignored local
resource profile and local Julia Project copy when they are missing, resolves
the model and method indexes, prepares `lattice_numerics/work/`, and continues
through the complete lifecycle. If Julia or a package is missing, or remote
authentication is required, it explains the external action, obtains the
necessary authorization, and then resumes the same workflow.

The following commands are manual equivalents for setup diagnostics. Run them
from the Git repository root; they are not prerequisites that must be performed
before asking the agent.

Create or inspect the default local profile:

```bash
julia lattice_numerics/tools/init_resources.jl
```

Instantiate the selected DMRG environment when explicitly authorized:

```bash
julia --project=lattice_numerics/resources/local/default/environments/dmrg \
  -e 'using Pkg; Pkg.instantiate()'
```

Refresh package-visibility hints in the selected DMRG environment:

```bash
julia --project=lattice_numerics/resources/local/default/environments/dmrg \
  lattice_numerics/tools/init_resources.jl --force
```

The profile's package flags describe only the active Julia load path at probe
time. Every production run still loads and checks its selected project
directly. Dependency installation and remote authentication are never
performed silently.

## Resource profiles

The resource knowledge base starts at
`lattice_numerics/resources/INDEX.md`. On first use, the initializer records
the local machine as the default execution resource. A remote resource is used
only when the task selects it explicitly.

Keep credentials, tokens, private keys, user identity, computer identity,
machine snapshots, real connection details, and machine-specific paths out of
tracked files. Concrete local and remote profiles remain under
`lattice_numerics/resources/local/` and are never committed. Remote
availability is probed for each run; a saved profile is configuration, not
proof that a resource is currently reachable.

## Path and privacy contract

- Every stored project filesystem path is a POSIX path relative to the Git
  repository root and begins with `lattice_numerics/`.
- Runtime code discovers the repository root instead of assuming the current
  working directory.
- Absolute home, repository, cluster, and executable paths are not stored in
  project files.
- User and computer information is excluded from all project files, including
  names, email addresses, usernames, hostnames, personal aliases, operating
  system snapshots, hardware or node models, total capacity, connection
  details, and installed-package snapshots. Such information is allowed only
  in ignored files under `lattice_numerics/resources/local/`.
- Generated run metadata refers to a resource-profile identifier; it does not
  copy machine identity into `lattice_numerics/work/`. Profile identifiers are
  opaque role labels and never encode a collaborator, host, cluster,
  institution, or device name.

## Promotion policy

Calculations never commit their generated code or results. A generally useful
model, method rule, example, template, schema, or generic resource-profile
example may be promoted from a completed run only as a separate, reviewed
project change. Concrete local and remote resource profiles always remain
under `lattice_numerics/resources/local/`. Every promoted item must be indexed
and must satisfy the path and privacy contract above.
