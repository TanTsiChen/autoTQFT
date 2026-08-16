# DMRG Configuration Contract

The authoritative run configuration is
`lattice_numerics/work/<model>/<method>/<run_id>/run.toml`. It instantiates a
selected composite manifest without changing its scientific semantics.

Required information includes:

- run ID, stage, repository-relative run directory, and workflow ID/version;
- a `model-snapshot-v1` reference and content hash, including source origin;
- selected MPS mapping and operator adapters;
- bond-dimension and sweep schedules, truncation controls, multistart policy,
  eigensolver controls, orthogonality penalty, clustering tolerances, and seed;
- static resource-profile ID and dynamic-probe artifact ID;
- typed output artifact IDs and repository-relative payload paths.

Every finite bound is named by role. A convergence observer uses a positive
objective-energy change tolerance and at least two completed sweeps; normal
solver return or maximum-sweep termination alone is not convergence. Resource
capacity may constrain execution planning but may not silently alter scientific
inputs. Configuration fields never contain credentials, identity, or absolute
paths. Concrete-model facts come only from the sealed model snapshot; there are
no model-owned method bindings.

After parsing TOML, validate new configurations against
`lattice_numerics/library/dmrg/schemas/dmrg-run-config-v2.schema.json`. Legacy
`v1` configurations remain historical and are not silently upgraded in place.
