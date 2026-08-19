# DMRG Julia Environment

The numerical core of the current DMRG workflow requires:

- Julia 1.10 or a later compatible 1.x release;
- ITensors.jl for tensor and operator construction;
- ITensorMPS.jl for MPS and DMRG algorithms.

The current artifact contract additionally requires:

- HDF5.jl for wavefunctions and numerical arrays; and
- JSON3.jl for the compact structured sidecar.

These persistence packages are direct dependencies of the selected artifact
contract, not machine-wide baseline requirements.

The package UUIDs in `lattice_numerics/environments/dmrg/Project.toml` are
registry identifiers. Package versions are constrained by compatibility ranges,
not by a machine-specific installation snapshot.

## Instantiate

From the Git repository root, run:

```bash
julia lattice_numerics/tools/init_resources.jl --environment dmrg
julia --project=lattice_numerics/resources/local/default/environments/dmrg \
  -e 'using Pkg; Pkg.instantiate()'
```

The initializer first copies the tracked declaration into the ignored local
resource tree. Instantiation is an explicit setup action. Agents must not
install or update packages as an implicit side effect of reading a model or
preparing a run.

No `Manifest.toml` is committed. A generated manifest records one concrete
resolution and remains beside the copied Project file under
`lattice_numerics/resources/local/default/environments/dmrg/`.

## Optional capability layers

Optional packages must be added only by a workflow that directly needs them:

- a BLAS backend package may be selected for CPU performance testing;
- CUDA.jl may be selected for a workflow with an explicit GPU implementation;
- method-specific post-processing packages may be selected by the corresponding
  documented workflow.

SSH clients, scheduler commands, partitions, queues, modules, and node details
are compute-resource concerns, not Julia environment dependencies. They belong
in the selected resource profile and are optional for remote execution.
