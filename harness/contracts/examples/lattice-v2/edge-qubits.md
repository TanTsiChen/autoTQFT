# ` edge_qubit_reference_family `

Generated from the interpreted structured input. This is an operator definition, not a phase assessment.

Input format: ` lattice-model@v2 `.

Units: coefficients in ` E0 `; positions in ` a `; local matrices dimensionless.

Shape: ` (2, 2) `; periodic axes: ` (True, True) `; factors: 8.

Reference vectors: ` ((1, 0), (0, 1)) `; origin: ` (0, 0) `.

| Basis factor | Position within cell | Assigned spaces |
|---|---|---|
| ` h ` | ` (1/2, 0) ` | ` ['Q'] ` |
| ` v ` | ` (0, 1/2) ` | ` ['Q'] ` |

Reference factor order: ` (((0, 0), 'h'), ((0, 0), 'v'), ((1, 0), 'h'), ((1, 0), 'v'), ((0, 1), 'h'), ((0, 1), 'v'), ((1, 1), 'h'), ((1, 1), 'v')) `.

Products are written left to right and act rightmost first. An odd local transition uses the parity prefix of earlier factors in the current ket.

| Space/operator | Definition in the declared local basis |
|---|---|
| ` Q basis ` | ` (0, 1); fermion parity (1, 1) ` |
| ` Q/X ` | ` [[0, 1], [1, 0]] ` |
| ` Q/Z ` | ` [[1, 0], [0, -1]] ` |

Patterns use raw cell = anchor + offset; explicit records give raw cells directly. Periodic reduction retains winding and occurrence multiplicity, including coincident endpoint pairs.

| Domain/entry | Support definition | Record values |
|---|---|---|
| ` stars/r ` | ` east: h offset [0, 0]; west: h offset [-1, 0]; north: v offset [0, 0]; south: v offset [0, -1] ` | ` none ` |
| ` stars enumeration ` | ` all reference cells; outside omit ` | ` 4 retained; 0 omitted ` |
| ` faces/r ` | ` bottom: h offset [0, 0]; right: v offset [1, 0]; top: h offset [0, 1]; left: v offset [0, 0] ` | ` none ` |
| ` faces enumeration ` | ` all reference cells; outside omit ` | ` 4 retained; 0 omitted ` |
| ` edges/h ` | ` site: h offset [0, 0] ` | ` none ` |
| ` edges/v ` | ` site: v offset [0, 0] ` | ` none ` |
| ` edges enumeration ` | ` all reference cells; outside omit ` | ` 8 retained; 0 omitted ` |

hc adds the conjugated coefficient and the full reversed/adjointed product once. It does not deduplicate bonds or insert a separate reverse pattern. Member names do not define hopping direction.

| Contribution | Domain | Coefficient | Ordered local operators | hc | Contributions |
|---|---|---|---|---|---|
| ` star ` | ` stars ` | ` (-1 * Jv) ` | ` Q/X@east * Q/X@west * Q/X@north * Q/X@south ` | ` False ` | ` 4 ` |
| ` face ` | ` faces ` | ` (-1 * Jp) ` | ` Q/Z@bottom * Q/Z@right * Q/Z@top * Q/Z@left ` | ` False ` | ` 4 ` |
| ` field_x ` | ` edges ` | ` (-1 * hx) ` | ` Q/X@site ` | ` False ` | ` 8 ` |
| ` field_z ` | ` edges ` | ` (-1 * hz) ` | ` Q/Z@site ` | ` False ` | ` 8 ` |

| Parameter | Bound value |
|---|---|
| ` Jv ` | ` 1 ` |
| ` Jp ` | ` 1 ` |
| ` hx ` | ` 0 ` |
| ` hz ` | ` 0 ` |

| Field | Key definition |
|---|---|

Boundary definitions: ` {} `; omitted cycles act identically.

Declared family conditions: ` none `.

Resolved contributions before combining equal actions: 24.
