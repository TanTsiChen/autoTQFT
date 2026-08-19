# Diagnostics Harness Environment

This portable environment runs the source-blind lattice-numerics harness. It
contains JSON/TOML I/O and Julia standard-library linear algebra; it contains
no eigensolver and does not promote an ED or DMRG implementation.

Initialize an ignored working copy through the normal resource initializer,
then run focused harness tests with:

```bash
julia --project=<ignored-diagnostics-environment> lattice_numerics/harness/test/runtests.jl
```

The tracked project is a dependency declaration only. Package resolution,
caches, resource probes, scientific inputs, and generated outputs remain in
the ignored resource and work trees.
