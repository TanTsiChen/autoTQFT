# Diagnostics Harness Environment

This portable environment runs the source-blind lattice-numerics harness. It
contains JSON/TOML I/O and Julia standard-library linear algebra; it contains
no eigensolver and does not promote an ED or DMRG implementation.

This is the single environment for the complete harness test suite. Its direct
dependencies are JSON3, LinearAlgebra, Statistics, SHA, TOML, and Test. The
harness suite does not import HDF5, KrylovKit, or LinearMaps; the separate
artifact-tool suite has optional HDF5 readback coverage. An ED environment is
not required for harness tests.

From the repository root, create an isolated ignored runtime copy. After the
user authorizes local dependency installation, instantiate and test it:

```bash
lattice_test_env=lattice_numerics/resources/local/default/runtime_envs/diagnostics
mkdir -p "$lattice_test_env"
cp lattice_numerics/environments/diagnostics/Project.toml "$lattice_test_env/Project.toml"
JULIA_DEPOT_PATH="$lattice_test_env/depot" julia --project="$lattice_test_env" \
  --startup-file=no -e 'using Pkg; Pkg.instantiate()'
JULIA_DEPOT_PATH="$lattice_test_env/depot" julia --project="$lattice_test_env" \
  --startup-file=no lattice_numerics/harness/test/runtests.jl
```

The tracked project is a dependency declaration only. Package resolution,
caches, and the resolved Manifest.toml remain in this ignored runtime. Keep the
manifest to reproduce the actual package versions. The initialization command
`init_resources.jl` only copies declarations and never authorizes installation.
Deleting `work/` does not remove this test environment. The same runtime can
also run `lattice_numerics/tools/tests/runtests.jl`.
