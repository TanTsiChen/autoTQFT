# Lattice definitions and worked examples

[autoTQFT](../../README.md) · [Development](../DEVELOPMENT.md) · [Technical specifications](specifications.md#lattice-research)

The [lattice model contract](../design/lattice-model-contract-draft.md)
defines the executable `lattice-model@v2` format. Its [authoring worksheet](../design/lattice-model-authoring-template.md)
starts from a Hamiltonian. Specify [physical conditions](../design/lattice-physical-conditions.md)
such as particle number separately.

## Worked definitions

Each input has a generated description of the operator it defines. Compare
the local basis, boundary terms and coefficients with the intended model.

| Model | Input | Operator |
| --- | --- | --- |
| Square lattice fermions | [JSON](../../harness/contracts/examples/lattice-v2/square-fermion.json) | [Definition](../../harness/contracts/examples/lattice-v2/square-fermion.md) · [Resolved terms](../../harness/contracts/examples/lattice-v2/square-fermion-resolved.md) |
| Honeycomb lattice fermions | [JSON](../../harness/contracts/examples/lattice-v2/honeycomb-fermion.json) | [Definition](../../harness/contracts/examples/lattice-v2/honeycomb-fermion.md) |
| Edge qubits | [JSON](../../harness/contracts/examples/lattice-v2/edge-qubits.json) | [Definition](../../harness/contracts/examples/lattice-v2/edge-qubits.md) |
| Binary cell | [JSON](../../harness/contracts/examples/lattice-v2/binary-cell.json) | [Definition](../../harness/contracts/examples/lattice-v2/binary-cell.md) |

The [v2 contract requires finite local spaces](../design/lattice-model-v2-release.md#scope-and-compatibility).
It rejects the [unbounded boson input](../../harness/contracts/examples/lattice-v2/ordinary-boson.json)
even at fixed total particle number. The [earlier rendering](../../harness/contracts/examples/lattice-v2/ordinary-boson.md)
is retained with this test case.

## Model contracts and related studies

Follow the [square lattice example](../design/lattice-model-v2-release.md#concrete-authoring-acceptance-square-fermion)
from the formula through the [validation checks](../design/lattice-model-v2-release.md#validation).
When changing the conversion to numerical inputs, compare the action on
individual basis states and check the requested charge sector.

[Contract and numerical handoff](../design/lattice-model-v2-release.md) · [Earlier model formats and reviews](archive.md#lattice-definitions)
