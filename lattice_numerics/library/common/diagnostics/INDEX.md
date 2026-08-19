# Criterion-Based Diagnostic Framework

This directory defines the method-independent diagnostic layer. It evaluates
sealed or seal-candidate scientific artifacts without changing them and emits
one record for every registered criterion, including criteria that were not
evaluated or do not apply.

| Component | Path | Role |
| --- | --- | --- |
| Criterion contract | `lattice_numerics/library/common/diagnostics/criterion_contract.md` | Versioned record fields, states, thresholds, and evaluation semantics |
| Report contract | `lattice_numerics/library/common/diagnostics/report_contract.md` | Versioned JSON, Markdown, rendering, and export contract |
| v1 criterion registry | `lattice_numerics/library/common/diagnostics/criterion_registry.toml` | Immutable v1 criterion IDs and suite ownership |
| v1 claim registry | `lattice_numerics/library/common/diagnostics/claim_registry.toml` | Immutable v1 claim rules over flat criterion snapshots |
| v1 suite directory | `lattice_numerics/library/common/diagnostics/suites/` | Immutable v1 per-observable definitions |
| v2 criterion registry | `lattice_numerics/library/common/diagnostics/criterion_registry_v2.toml` | Criterion state, policy priority, replay operator, units, source adapter, and applicability metadata |
| v2 claim registry | `lattice_numerics/library/common/diagnostics/claim_registry_v2.toml` | Scoped selectors, filters, quantifiers, and aggregation rules |
| v2 suite directory | `lattice_numerics/library/common/diagnostics/suites/v2/` | Parallel v2 per-observable definitions |

The registered suites are `model_input`, `single_particle_band`,
`ed_execution`, `spectrum_per_size`, `spectrum_cross_size`,
`local_indistinguishability`, `boundary_twist_flow`,
`entanglement_entropy`, `mes`, `modular_s`, `modular_t`, `tee`,
`benchmark_comparison`, and `reproducibility`.

All suites except `benchmark_comparison` run in the blind phase. Benchmark
criteria run only after their raw parents have been transactionally sealed
and hashed. A benchmark result is never an input to a blind criterion or
claim.

Every emitted observable diagnostic must contain each criterion registered for
its suite exactly once. Missing evidence changes only the affected criterion;
it does not remove independent observations or turn missing data into a
failure.

## Versioned suite discovery

The v1 validator discovers only TOML files directly under `suites/`; it does
not descend into `suites/v2/`. V2 validation independently requires the exact
fourteen-file bijection below and checks every suite entry against the central
v2 registry.

| Suite | v2 contract |
| --- | --- |
| `model_input` | `lattice_numerics/library/common/diagnostics/suites/v2/model_input.toml` |
| `single_particle_band` | `lattice_numerics/library/common/diagnostics/suites/v2/single_particle_band.toml` |
| `ed_execution` | `lattice_numerics/library/common/diagnostics/suites/v2/ed_execution.toml` |
| `spectrum_per_size` | `lattice_numerics/library/common/diagnostics/suites/v2/spectrum_per_size.toml` |
| `spectrum_cross_size` | `lattice_numerics/library/common/diagnostics/suites/v2/spectrum_cross_size.toml` |
| `local_indistinguishability` | `lattice_numerics/library/common/diagnostics/suites/v2/local_indistinguishability.toml` |
| `boundary_twist_flow` | `lattice_numerics/library/common/diagnostics/suites/v2/boundary_twist_flow.toml` |
| `entanglement_entropy` | `lattice_numerics/library/common/diagnostics/suites/v2/entanglement_entropy.toml` |
| `mes` | `lattice_numerics/library/common/diagnostics/suites/v2/mes.toml` |
| `modular_s` | `lattice_numerics/library/common/diagnostics/suites/v2/modular_s.toml` |
| `modular_t` | `lattice_numerics/library/common/diagnostics/suites/v2/modular_t.toml` |
| `tee` | `lattice_numerics/library/common/diagnostics/suites/v2/tee.toml` |
| `benchmark_comparison` | `lattice_numerics/library/common/diagnostics/suites/v2/benchmark_comparison.toml` |
| `reproducibility` | `lattice_numerics/library/common/diagnostics/suites/v2/reproducibility.toml` |

For a v2 numerical criterion, `policy_value_path` has literal dotted-TOML
semantics. A generic policy path is exactly
`policies.<policy_id>.<field>` in
`lattice_numerics/library/common/conventions/numerical-policies.toml`; the
validator resolves the full path and requires a numerical leaf. An abstract
`POLICY_DEFINED` operator is accompanied by a concrete
`resolved_comparison_operator` and `threshold_units` so independent replay
does not infer direction or units from a name. Supported source adapters and
applicability rules are closed vocabularies checked by the knowledge-base
validator.

V2 claims never consume a flattened last-write-wins criterion map. Each claim
selects explicit scopes, applies a registered filter and quantifier, and names
the aggregation rule that determines how repeated criterion instances are
combined. Benchmark criteria remain post-seal and are excluded from every
blind v2 claim.
