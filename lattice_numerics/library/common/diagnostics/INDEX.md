# Criterion-Based Diagnostic Framework

This directory defines the method-independent diagnostic layer. It evaluates
sealed or seal-candidate scientific artifacts without changing them and emits
one record for every registered criterion, including criteria that were not
evaluated or do not apply.

| Component | Path | Role |
| --- | --- | --- |
| Criterion contract | `lattice_numerics/library/common/diagnostics/criterion_contract.md` | Record fields, types, statuses, thresholds, and evaluation semantics |
| Report contract | `lattice_numerics/library/common/diagnostics/report_contract.md` | JSON and Markdown topology-report structure and objective-language policy |
| Criterion registry | `lattice_numerics/library/common/diagnostics/criterion_registry.toml` | Stable criterion IDs, owning suites, types, phases, and versions |
| Claim registry | `lattice_numerics/library/common/diagnostics/claim_registry.toml` | Mechanical claim rules over criterion-status snapshots |
| Suite directory | `lattice_numerics/library/common/diagnostics/suites/` | Complete per-observable criterion definitions |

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
