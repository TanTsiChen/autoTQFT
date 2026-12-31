# Lattice model contract

[autoTQFT](../../README.md) · [Contents](../README.md) · [Lattice research](../LATTICE_MODELS.md)

A Hamiltonian and its physical constraints give a numerical investigator enough information to start a calculation without knowing which topological order motivated the model.

[Model inputs](#what-defines-a-model) · [Write an Ising model](#write-an-ising-model) · [Inspect a honeycomb model](#inspect-a-definition)

## What defines a model?

| Part | Contents |
| --- | --- |
| Geometry | Primitive translations, sites in a unit cell, finite shape and boundary conditions |
| Local Hilbert spaces | Basis states, local operators and their assignment to sites |
| Interactions | Coefficients and products of operators at specified site offsets |
| Physical conditions | Restrictions such as a fixed total particle number |

A model document specifies the geometry, local Hilbert spaces and interactions. Physical conditions travel alongside it so that a solver can identify the appropriate Hilbert space.

## Write an Ising model

Consider the transverse-field Ising model on a 3 × 3 square torus. In units of the nearest-neighbour exchange, its Hamiltonian is

<p align="center"><i>H</i> = −∑<sub>⟨ij⟩</sub> <i>Z<sub>i</sub>Z<sub>j</sub></i> − ½ ∑<sub>i</sub> <i>X<sub>i</sub></i>.</p>

The two bond patterns point along the positive coordinate directions, so the sum counts each bond once. The field acts at every site. The JSON below uses Pauli matrices for *X* and *Z* and an exact rational coefficient for the field.

<details>
<summary><strong>Complete model file · save as <code>$AUTOTQFT_WORK/ising.json</code></strong></summary>

```json
{
  "format": "lattice-model@v2",
  "units": {"energy": "J", "length": "a"},
  "lattice": {
    "vectors": [[1, 0], [0, 1]],
    "basis": [{"id": "site", "position": [0, 0]}]
  },
  "local_spaces": {
    "spin": {
      "basis": {"states": ["up", "down"]},
      "operators": {
        "X": {"matrix": [[0, 1], [1, 0]]},
        "Z": {"matrix": [[1, 0], [0, -1]]}
      }
    }
  },
  "assignment": {"site": "spin"},
  "domains": {
    "sites": {
      "members": ["i"],
      "patterns": [{"id": "all", "members": {"i": {"basis": "site", "offset": [0, 0]}}}]
    },
    "bonds": {
      "members": ["i", "j"],
      "patterns": [
        {"id": "x", "members": {"i": {"basis": "site", "offset": [0, 0]}, "j": {"basis": "site", "offset": [1, 0]}}},
        {"id": "y", "members": {"i": {"basis": "site", "offset": [0, 0]}, "j": {"basis": "site", "offset": [0, 1]}}}
      ]
    }
  },
  "terms": [
    {"id": "exchange", "domain": "bonds", "coefficient": -1,
     "operators": [["spin", "Z", "i"], ["spin", "Z", "j"]]},
    {"id": "field", "domain": "sites", "coefficient": {"rational": [-1, 2]},
     "operators": [["spin", "X", "i"]]}
  ],
  "instance": {"shape": [3, 3], "periodic": [true, true], "parameters": {}}
}
```

</details>

From the repository root with the [core environment](../INSTALL_AND_OPERATE.md#first-installation) active, check the definition and run dense ED.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice model "$AUTOTQFT_WORK/ising.json" --render
"$AUTOTQFT_PYTHON" - "$AUTOTQFT_WORK/ising.json" <<'PYTHON'
import sys
import numpy as np
from autotqft.lattice import interpret, load
from autotqft.numerical.hamiltonian import Hamiltonian

model = interpret(load(sys.argv[1]))
action = Hamiltonian(model).action()
matrix = action @ np.eye(action.shape[0], dtype=action.dtype)
energies = np.linalg.eigvalsh(matrix)
print(action.shape, np.round(energies[:4] - energies[0], 7))
PYTHON
```

The last line gives the matrix shape and four energies relative to the lowest one.

```text
(512, 512) [0.0000000e+00 1.1000000e-06 7.8069554e+00 7.8099606e+00]
```

The first two energies differ by about 10⁻⁶. A [local spin measurement](../numerics/local-observables.md) distinguishes superpositions of the two states, as expected for an Ising ferromagnet. The [Testset 1 script](../../examples/testset-1/README.md#local-spin-measurements) performs that measurement.

## Example — Hard-core bosons on a honeycomb lattice

The [case 102 Hamiltonian](../../harness/benchmarks/numerical/set-1/case-102/model.json) has two sites per cell. Each site admits occupation 0 or 1. This fragment gives the two site positions within one cell.

```json
[{"id": "b0", "position": [0, 0]},
 {"id": "b1", "position": [1, 0]}]
```

The [physical conditions](../../harness/benchmarks/numerical/set-1/case-102/physical_conditions.json) fix one particle per two unit cells. A 2 × 3 torus therefore has three particles on twelve sites, or 220 occupation configurations. This is the sector used for the larger case 102 calculation in [Testset 1](../../examples/testset-1/README.md#low-energy-spectra).

## Inspect a definition

From the repository root with the [Python environment](../INSTALL_AND_OPERATE.md#first-installation) active, render the model and resolve its terms.

```sh
model=harness/benchmarks/numerical/set-1/case-102/model.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice model "$model" --render --resolved
```

[Model format](../design/lattice-model-contract-draft.md) · [Physical conditions](../design/lattice-physical-conditions.md) · [Python example](../reference/lattice.md)
