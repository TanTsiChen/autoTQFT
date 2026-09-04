# Vendored lattice_numerics artifact envelope schema

`artifact-base-v1.schema.json` is a byte-exact copy of
`lattice_numerics/library/common/artifacts/schemas/artifact-base-v1.schema.json`
from the `hu/lattice-numerics-architecture` branch at commit `8cda9f42`
(sha256 `efcf3740aa7757979b68cb69ccf9ce3592041446fcf59d931f87dba4b7fa04bf`).

It is vendored so the SOS energy-bound bridge test can validate the envelope it
emits without checking out that branch. It grants no authority and is not a
release of the `lattice_numerics` contract; the branch remains the owner.
