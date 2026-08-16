# ED Julia Environment

The portable declaration provides LinearMaps and KrylovKit for a generic
matrix-free operator/eigensolver interface, TOML from the Julia standard
library for structured configuration, and HDF5/JSON3 for typed artifacts.
CUDA and MAT are optional target dependencies: a workflow may activate them
only when a compatible implementation and dynamic probe both pass.

Initialize an ignored local copy, then instantiate it explicitly:

```bash
julia lattice_numerics/tools/init_resources.jl --environment ed
julia --project=lattice_numerics/resources/local/default/environments/ed \
  -e 'using Pkg; Pkg.instantiate()'
```

The environment does not make ED executable by itself. All registered ED
capabilities remain `specification_only` until callable code and smoke gates
are promoted. Do not commit a generated Manifest or instantiate the tracked
declaration in place.
