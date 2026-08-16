# Workflow Manifest Contract

Every observable or composite workflow has one `workflow.md` and one
`manifest.toml`. The document owns scientific and numerical semantics; the
manifest owns routing metadata and artifact dependencies. Algorithm prose is
not duplicated in TOML.

Required manifest fields are:

```toml
schema_version = "workflow-manifest-v1"
workflow_id = "stable_id"
workflow_version = "1"
kind = "observable" # observable | composite
status = "specification_only"
methods = ["ed", "dmrg"]
observables = ["observable_id"]

[applies_when]
boundary_topologies = ["torus"]
lattice_families = ["*"]
local_dof = ["*"]
required_capabilities = []

[requires_artifacts]
types = ["low-energy-spectrum-v1"]

[produces_artifacts]
types = ["ground-space-v1"]
```

Allowed status values are `production`, `experimental`,
`specification_only`, and `educational`. Every referenced artifact type must
exist in `artifact-types.toml`. Composite manifests additionally use ordered
`[[stages]]` entries with unique `stage_id`, `component`, and `depends_on`.
Dependencies must form a DAG. A component is selected by applicability, not
solely by a model identifier.

An optional branch declares `optional = true` on its stage. Artifacts possible
only on optional branches belong under `[optional_produces_artifacts]`, not the
unconditional output table. Inputs needed only by one optional stage use:

```toml
[[optional_inputs]]
stage_id = "direct_tee_optional"
types = ["entropy-scaling-series-v1"]
```

Every `workflow.md` contains Purpose, Applicability, Required artifacts,
Produced artifacts, Algorithm stages, Numerical controls, Validation gates,
Ambiguity and failure semantics, Resource model, Benchmark hook, Composition
examples, and Implementation status.
