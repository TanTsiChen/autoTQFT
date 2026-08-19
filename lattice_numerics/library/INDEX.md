# Numerical Method Library

Reusable numerical knowledge is layered by responsibility rather than by a
model-to-method pairing.

| Layer | Entry point | Owns |
| --- | --- | --- |
| Common | `lattice_numerics/library/common/INDEX.md` | Conventions, execution, typed artifacts, geometries, observables, and benchmark comparison |
| ED | `lattice_numerics/library/ed/INDEX.md` | Matrix-free finite-Hilbert-space stages, adapters, composite workflows, and implementation status |
| DMRG | `lattice_numerics/library/dmrg/INDEX.md` | MPS/MPO stages, mappings, composite workflows, and implementation status |

Read the common conventions first, then only the selected method and workflow
manifests. Models supply physics; adapters translate representation; workflows
compose capabilities; implementations supply callable code. Generated code and
all run artifacts belong below the ignored `lattice_numerics/work/` tree.
