# ` binary_cell_conformance `

Generated from the interpreted structured input. This is an operator definition, not a phase assessment.

Input format: ` lattice-model@v2 `.

Units: coefficients in ` E0 `; positions in ` a `; local matrices dimensionless.

Shape: ` (2, 1) `; periodic axes: ` (True, True) `; factors: 4.

Reference vectors: ` ((1, 0), (0, 1)) `; origin: ` (0, 0) `.

| Basis factor | Position within cell | Assigned spaces |
|---|---|---|
| ` A ` | ` (0, 0) ` | ` ['Q'] ` |
| ` B ` | ` (1/2, 0) ` | ` ['Q'] ` |

Reference factor order: ` (((0, 0), 'A'), ((0, 0), 'B'), ((1, 0), 'A'), ((1, 0), 'B')) `.

Products are written left to right and act rightmost first. An odd local transition uses the parity prefix of earlier factors in the current ket.

| Space/operator | Definition in the declared local basis |
|---|---|
| ` Q basis ` | ` (0, 1); fermion parity (1, 1) ` |
| ` Q/n ` | ` [[0, 0], [0, 1]] ` |

Patterns use raw cell = anchor + offset; explicit records give raw cells directly. Periodic reduction retains winding and occurrence multiplicity, including coincident endpoint pairs.

| Domain/entry | Support definition | Record values |
|---|---|---|
| ` cells/r ` | ` a: A offset [0, 0]; b: B offset [0, 0] ` | ` none ` |
| ` cells enumeration ` | ` all reference cells; outside omit ` | ` 2 retained; 0 omitted ` |

hc adds the conjugated coefficient and the full reversed/adjointed product once. It does not deduplicate bonds or insert a separate reverse pattern. Member names do not define hopping direction.

| Contribution | Domain | Coefficient | Ordered local operators | hc | Contributions |
|---|---|---|---|---|---|
| ` onsite_a ` | ` cells ` | ` alpha ` | ` Q/n@a ` | ` False ` | ` 2 ` |
| ` onsite_b ` | ` cells ` | ` beta ` | ` Q/n@b ` | ` False ` | ` 2 ` |
| ` density ` | ` cells ` | ` gamma ` | ` Q/n@a * Q/n@b ` | ` False ` | ` 2 ` |

| Parameter | Bound value |
|---|---|
| ` alpha ` | ` 2 ` |
| ` beta ` | ` 5 ` |
| ` gamma ` | ` 3 ` |

| Field | Key definition |
|---|---|

Boundary definitions: ` {} `; omitted cycles act identically.

Declared family conditions: ` none `.

Resolved contributions before combining equal actions: 6.
