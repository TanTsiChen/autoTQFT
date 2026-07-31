# Julia Environment Index

Environment declarations are method- or workflow-specific. They contain
package identities and compatibility ranges, not machine snapshots, node
inventories, personal paths, or credentials.

| Environment | Project | Purpose |
|---|---|---|
| DMRG | `lattice_numerics/environments/dmrg/Project.toml` | ITensor-based DMRG with the current HDF5 and JSON artifact contract |

Read `lattice_numerics/environments/dmrg/README.md` before instantiating the
DMRG environment. Instantiation is an explicit setup action and may require
network access.

Tracked Project files are declarations and are never instantiated in place.
`lattice_numerics/tools/init_resources.jl` copies the selected declaration
under `lattice_numerics/resources/local/`; concrete resolution state,
including `Manifest.toml`, remains there and is never promoted into the shared
environment library or a run result.
