# Typed Artifact Index

`lattice_numerics/library/common/artifacts/artifact-types.toml` is the
machine-readable artifact registry. All artifacts use the common provenance
envelope in `artifact-base-v1.schema.json`; type schemas refine the `data`
object without copying large state payloads into JSON.

| Artifact type | Schema |
| --- | --- |
| `run-manifest-v1` | `lattice_numerics/library/common/artifacts/schemas/run-manifest-v1.schema.json` |
| `model-snapshot-v1` | `lattice_numerics/library/common/artifacts/schemas/model-snapshot-v1.schema.json` |
| `lattice-mapping-v1` | `lattice_numerics/library/common/artifacts/schemas/lattice-mapping-v1.schema.json` |
| `single-particle-band-v1` | `lattice_numerics/library/common/artifacts/schemas/single-particle-band-v1.schema.json` |
| `low-energy-spectrum-v1` | `lattice_numerics/library/common/artifacts/schemas/low-energy-spectrum-v1.schema.json` |
| `low-energy-manifold-candidates-v1` | `lattice_numerics/library/common/artifacts/schemas/low-energy-manifold-candidates-v1.schema.json` |
| `ground-space-v1` | `lattice_numerics/library/common/artifacts/schemas/ground-space-v1.schema.json` |
| `ed-size-campaign-v1` | `lattice_numerics/library/common/artifacts/schemas/ed-size-campaign-v1.schema.json` |
| `symmetry-fingerprint-v1` | `lattice_numerics/library/common/artifacts/schemas/symmetry-fingerprint-v1.schema.json` |
| `ground-space-series-v1` | `lattice_numerics/library/common/artifacts/schemas/ground-space-series-v1.schema.json` |
| `finite-size-scaling-v1` | `lattice_numerics/library/common/artifacts/schemas/finite-size-scaling-v1.schema.json` |
| `local-indistinguishability-v1` | `lattice_numerics/library/common/artifacts/schemas/local-indistinguishability-v1.schema.json` |
| `boundary-twist-flow-v1` | `lattice_numerics/library/common/artifacts/schemas/boundary-twist-flow-v1.schema.json` |
| `modular-route-v1` | `lattice_numerics/library/common/artifacts/schemas/modular-route-v1.schema.json` |
| `topological-order-diagnosis-v1` | `lattice_numerics/library/common/artifacts/schemas/topological-order-diagnosis-v1.schema.json` |
| Reusable `criterion-record-v1` data schema | `lattice_numerics/library/common/artifacts/schemas/criterion-record-v1.schema.json` |
| `observable-diagnostic-v1` | `lattice_numerics/library/common/artifacts/schemas/observable-diagnostic-v1.schema.json` |
| `claim-ledger-v1` | `lattice_numerics/library/common/artifacts/schemas/claim-ledger-v1.schema.json` |
| `comprehensive-topology-report-v1` | `lattice_numerics/library/common/artifacts/schemas/comprehensive-topology-report-v1.schema.json` |
| `report-rendering-receipt-v1` | `lattice_numerics/library/common/artifacts/schemas/report-rendering-receipt-v1.schema.json` |
| Reusable `criterion-record-v2` data schema | `lattice_numerics/library/common/artifacts/schemas/criterion-record-v2.schema.json` |
| `observable-diagnostic-v2` | `lattice_numerics/library/common/artifacts/schemas/observable-diagnostic-v2.schema.json` |
| `claim-ledger-v2` | `lattice_numerics/library/common/artifacts/schemas/claim-ledger-v2.schema.json` |
| `comprehensive-topology-report-v2` | `lattice_numerics/library/common/artifacts/schemas/comprehensive-topology-report-v2.schema.json` |
| `report-rendering-receipt-v2` | `lattice_numerics/library/common/artifacts/schemas/report-rendering-receipt-v2.schema.json` |
| `ed-size-campaign-v2` | `lattice_numerics/library/common/artifacts/schemas/ed-size-campaign-v2.schema.json` |
| `boundary-twist-flow-v2` | `lattice_numerics/library/common/artifacts/schemas/boundary-twist-flow-v2.schema.json` |
| `mes-basis-v2` | `lattice_numerics/library/common/artifacts/schemas/mes-basis-v2.schema.json` |
| `modular-s-v2` | `lattice_numerics/library/common/artifacts/schemas/modular-s-v2.schema.json` |
| `benchmark-eligibility-receipt-v1` | `lattice_numerics/library/common/artifacts/schemas/benchmark-eligibility-receipt-v1.schema.json` |
| `diagnostic-export-manifest-v1` | `lattice_numerics/library/common/artifacts/schemas/diagnostic-export-manifest-v1.schema.json` |
| `cut-spec-v1` | `lattice_numerics/library/common/artifacts/schemas/cut-spec-v1.schema.json` |
| `purity-evaluator-v1` | `lattice_numerics/library/common/artifacts/schemas/purity-evaluator-v1.schema.json` |
| `renyi-entropy-v1` | `lattice_numerics/library/common/artifacts/schemas/renyi-entropy-v1.schema.json` |
| `mes-basis-v1` | `lattice_numerics/library/common/artifacts/schemas/mes-basis-v1.schema.json` |
| `mapping-class-operator-v1` | `lattice_numerics/library/common/artifacts/schemas/mapping-class-operator-v1.schema.json` |
| `fusion-rules-v1` | `lattice_numerics/library/common/artifacts/schemas/fusion-rules-v1.schema.json` |
| `modular-s-v1` | `lattice_numerics/library/common/artifacts/schemas/modular-s-v1.schema.json` |
| `modular-t-v1` | `lattice_numerics/library/common/artifacts/schemas/modular-t-v1.schema.json` |
| `entropy-scaling-series-v1` | `lattice_numerics/library/common/artifacts/schemas/entropy-scaling-series-v1.schema.json` |
| `tee-v1` | `lattice_numerics/library/common/artifacts/schemas/tee-v1.schema.json` |
| `validation-report-v1` | `lattice_numerics/library/common/artifacts/schemas/validation-report-v1.schema.json` |
| `benchmark-report-v1` | `lattice_numerics/library/common/artifacts/schemas/benchmark-report-v1.schema.json` |

Every artifact binds direct parent hashes and the model snapshot hash. A JSON
artifact references large HDF5 payloads by role, path, hash, and dataset
locator. Each declared dataset includes its path, shape, element type, and
ordering. A compact field duplicated in JSON also declares `json_pointer`;
`lattice_numerics/tools/validate_artifact.jl` verifies payload hashes, reads
HDF5 declarations back, and compares every bound element before sealing.

`criterion-record-v1` and `criterion-record-v2` are embedded data rather than
artifact envelopes and are therefore not registered as artifact types. The
v1 diagnostic family remains byte-stable for replay. The parallel v2 family
adds explicit state projections, policy/source/scope receipts, bounded report
rendering, and deterministic export without changing any v1 schema.

The immutable diagnostic schema authority is
`lattice_numerics/library/common/artifacts/schema-locks.toml`. It locks every
v1 and v2 diagnostic schema by repository path and SHA-256 and separately
locks the legacy v1 renderer source used by old rendering receipts. A schema
change to an immutable diagnostic family requires a new versioned schema and
lock entry. Current experimental candidate, Modular-series, and concise-summary
schemas may receive compatible optional provenance extensions with updated
locks; historical diagnostic schemas and the legacy renderer remain frozen.

`low-energy-manifold-candidates-v1` separates exact finite-matrix lowest-level
multiplicity from all enumerated quasi-degenerate low-energy prefixes. Each
eligible prefix materializes an existing `ground-space-v1`, binding the same
spectrum, model snapshot, stored state indices, and candidate-set entry.
Candidate identity follows this ground-space parent through MES, Modular data,
fusion, and same-dimension size series. Competing dimensions never share a
primary Modular result or a size comparison.
