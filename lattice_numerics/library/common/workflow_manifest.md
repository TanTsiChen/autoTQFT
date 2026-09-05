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
unconditional output table. A method-independent observable may declare
optional evidence inputs without making them execution prerequisites:

```toml
[optional_requires_artifacts]
types = ["mapping-class-operator-v1"]
```

Inputs needed only by one optional composite stage use:

```toml
[[optional_inputs]]
stage_id = "direct_tee_optional"
types = ["entropy-scaling-series-v1"]
```

## Conditional routing in v2

`workflow-manifest-v2` is a backward-compatible extension reserved for
composites whose branch is selected from a validated artifact. Static stages
remain an ordinary DAG. A route group records the selector stage and artifact,
the exact selector field, unresolved values that execute no branch, and every
mutually exclusive branch:

```toml
[[route_groups]]
route_group_id = "modular_calculation"
selector_stage_id = "modular_route"
selector_artifact_type = "modular-route-v1"
selector_field = "route"
exactly_one_when_selected = true
unresolved_values = ["UNRESOLVED"]

[[route_groups.branches]]
route_value = "THREE_CUT_MODULAR_S"
component = "modular_s_three_basis"
depends_on = ["modular_route"]
expected_artifacts = ["modular-s-v1", "validation-report-v1"]
```

Every branch value is unique, every component and artifact type resolves, and
branch outputs are declared under `[optional_produces_artifacts]`. For a
workflow component, the branch's expected artifacts must include at least one
artifact that the component declares as an output. A static stage that must
wait for the selected branch uses
`depends_on_route_groups = ["modular_calculation"]`. The validator treats
route groups as DAG nodes, requires the selector stage to precede every
branch, and rejects cycles. The selector artifact is authoritative: angle,
lattice family, model name, or a benchmark cannot override its route value.
A concrete route is executable only with `SELECTED` outcome. An ambiguous or
unresolved selector uses the unresolved route value, executes no branch, and
records its missing requirements explicitly.

Every `workflow.md` contains Purpose, Applicability, Required artifacts,
Produced artifacts, Algorithm stages, Numerical controls, Validation gates,
Ambiguity and failure semantics, Resource model, Benchmark hook, Composition
examples, and Implementation status.


## Candidate scope in current experimental workflows

A stage or route group may declare `iteration_key`. Per-size candidate
inventory uses `["size_id"]`; expensive follow-up uses
`["size_id", "candidate_ground_space_artifact_id"]`. Exactly one selected
route means one route per candidate, and never one candidate per size.
`entry_function` names a function of the registered component; the route
execution helper is named by `branch_execution_component` and
`branch_execution_function`. These declarations reuse callable components
and do not define a second workflow engine.

For candidate route dispatch, `execute_candidate_branches` consumes the selected
`route_group` and `selected_routes` keyed by candidate ground ID. Its
`validated_route_resolver` authenticates referenced file bytes and runs the
existing schema and scientific semantic validators before returning documents.
The selected route binds the same candidate ground directly or through its
same-dimension ground-space series. Each manifest branch declares
`requires_spatial_cut`: the MES/S routes require a valid cut; the two
mapping-class T routes do not. Common-basis states and available resources
remain required. The callback receives the selected manifest branch, and its
mapping-class/T outputs retain all existing action, homology, lineage,
dimension, leakage, and quality validation gates. An unresolved route invokes
no branch. Calls without route inputs retain the conservative MES requirements.

The ED candidate stage declares both `size_campaign` and
`per_size_spectrum_metrics` as dependencies. Its `input_bindings` select one
campaign spectrum per physical size, the metrics validation report's
`low_energy_coverage_v1` check, and `execution_method` from the same spectrum's
sealed numerical controls. Its `executor_function` names
`execute_candidate_workflow_stages`, which authenticates those bindings and
dispatches the declared enumeration and ground-space materialization
functions through the existing artifact writer. Coverage or method metadata
cannot be supplied as unsealed substitutes for these inputs.

Candidate-series `group_by` is
`["candidate_manifold_dimension", "shape_family_id"]`, additionally requiring
validated sector correspondence where applicable. It never forms a Cartesian
product across sizes. A summary stage declares
`completion_policy = "always_after_dependencies_terminal"`: dependencies
must finish or record why they did not run, but scientific success is not an
execution prerequisite for the summary. No-candidate and failed-quality
outcomes therefore still produce the default JSON and Markdown.
