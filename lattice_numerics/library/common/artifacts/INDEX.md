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
| `ground-space-v1` | `lattice_numerics/library/common/artifacts/schemas/ground-space-v1.schema.json` |
| `cut-spec-v1` | `lattice_numerics/library/common/artifacts/schemas/cut-spec-v1.schema.json` |
| `purity-evaluator-v1` | `lattice_numerics/library/common/artifacts/schemas/purity-evaluator-v1.schema.json` |
| `renyi-entropy-v1` | `lattice_numerics/library/common/artifacts/schemas/renyi-entropy-v1.schema.json` |
| `mes-basis-v1` | `lattice_numerics/library/common/artifacts/schemas/mes-basis-v1.schema.json` |
| `mapping-class-operator-v1` | `lattice_numerics/library/common/artifacts/schemas/mapping-class-operator-v1.schema.json` |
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
