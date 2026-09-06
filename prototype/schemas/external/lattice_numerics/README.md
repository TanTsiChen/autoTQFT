# Vendored lattice_numerics contracts

These are byte-exact copies of `lattice_numerics/library/common/artifacts/schemas/`
on `hu/lattice-numerics-architecture` at commit `8cda9f42`.

| File | SHA-256 |
| --- | --- |
| `artifact-base-v1.schema.json` | `efcf3740aa7757979b68cb69ccf9ce3592041446fcf59d931f87dba4b7fa04bf` |
| `run-config-base-v2.schema.json` | `e1c86876f4b09fcaf5b96cd979762149e124d4f64348871d4a44c701f564ffb7` |
| `low-energy-spectrum-v1.schema.json` | `2a8869628c3fd6cc4a2255a982740176a54c8eb104534b8759aebb19fa05e249` |

They let the SOS consumer validate unchanged run configurations, spectrum
references and emitted envelopes without checking out that branch. No network
schema resolution is needed. They grant no authority or upstream release;
the reference branch remains the contract owner.
