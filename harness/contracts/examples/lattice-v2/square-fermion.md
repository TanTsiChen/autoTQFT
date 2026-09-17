# ` square_nonuniform `

Generated from the interpreted structured input. This is an operator definition, not a phase assessment.

Input format: ` lattice-model@v2 `.

Units: coefficients in ` E0 `; positions in ` a `; local matrices dimensionless.

Shape: ` (3, 2) `; periodic axes: ` (True, True) `; factors: 6.

Reference vectors: ` ((1, 0), (0, 1)) `; origin: ` (0, 0) `.

| Basis factor | Position within cell | Assigned spaces |
|---|---|---|
| ` A ` | ` (0, 0) ` | ` ['F'] ` |

Reference factor order: ` (((0, 0), 'A'), ((1, 0), 'A'), ((2, 0), 'A'), ((0, 1), 'A'), ((1, 1), 'A'), ((2, 1), 'A')) `.

Products are written left to right and act rightmost first. An odd local transition uses the parity prefix of earlier factors in the current ket.

| Space/operator | Definition in the declared local basis |
|---|---|
| ` F basis ` | ` (0, 1); fermion parity (1, -1) ` |
| ` F/c ` | ` [[0, 1], [0, 0]] ` |
| ` F/c_dag ` | ` [[0, 0], [1, 0]] ` |
| ` F/n ` | ` [[0, 0], [0, 1]] ` |

Patterns use raw cell = anchor + offset; explicit records give raw cells directly. Periodic reduction retains winding and occurrence multiplicity, including coincident endpoint pairs.

| Domain/entry | Support definition | Record values |
|---|---|---|
| ` hops/x ` | ` from: A offset [0, 0]; to: A offset [1, 0] ` | ` none ` |
| ` hops/y ` | ` from: A offset [0, 0]; to: A offset [0, 1] ` | ` none ` |
| ` hops enumeration ` | ` all reference cells; outside omit ` | ` 12 retained; 0 omitted ` |
| ` sites/r ` | ` site: A offset [0, 0] ` | ` none ` |
| ` sites enumeration ` | ` all reference cells; outside omit ` | ` 6 retained; 0 omitted ` |
| ` extra/p0 ` | ` from: A cell [0, 0]; to: A cell [2, 1] ` | ` none ` |
| ` extra enumeration ` | ` explicit records; outside omit ` | ` 1 retained; 0 omitted ` |

hc adds the conjugated coefficient and the full reversed/adjointed product once. It does not deduplicate bonds or insert a separate reverse pattern. Member names do not define hopping direction.

| Contribution | Domain | Coefficient | Ordered local operators | hc | Contributions |
|---|---|---|---|---|---|
| ` hop ` | ` hops ` | ` (-1 * tau[hops: (pattern ID, anchor)]) ` | ` F/c_dag@from * F/c@to ` | ` True ` | ` 12 + 12 adjoints ` |
| ` onsite ` | ` sites ` | ` (mu + (W * xi[representative_factor(site)])) ` | ` F/n@site ` | ` False ` | ` 6 ` |
| ` exception ` | ` extra ` | ` g ` | ` F/n@from * F/n@to ` | ` False ` | ` 1 ` |

| Parameter | Bound value |
|---|---|
| ` mu ` | ` 1/5 ` |
| ` W ` | ` 2/3 ` |
| ` g ` | ` 3/7 ` |

| Field | Key definition |
|---|---|
| ` tau ` | ` hops: (pattern ID, anchor) ` |
| ` xi ` | ` representative factor (cell, basis ID) ` |

| Field | Physical key | Selected value |
|---|---|---|
| ` tau ` | ` ['x', [0, 0]] ` | ` (1 + i*1/13) ` |
| ` tau ` | ` ['y', [0, 0]] ` | ` (2 + i*2/19) ` |
| ` tau ` | ` ['x', [1, 0]] ` | ` (6/5 + i*2/13) ` |
| ` tau ` | ` ['y', [1, 0]] ` | ` (23/11 + i*4/19) ` |
| ` tau ` | ` ['x', [2, 0]] ` | ` (7/5 + i*3/13) ` |
| ` tau ` | ` ['y', [2, 0]] ` | ` (24/11 + i*6/19) ` |
| ` tau ` | ` ['x', [0, 1]] ` | ` (8/7 + i*3/13) ` |
| ` tau ` | ` ['y', [0, 1]] ` | ` (35/17 + i*3/19) ` |
| ` tau ` | ` ['x', [1, 1]] ` | ` (47/35 + i*4/13) ` |
| ` tau ` | ` ['y', [1, 1]] ` | ` (402/187 + i*5/19) ` |
| ` tau ` | ` ['x', [2, 1]] ` | ` (54/35 + i*5/13) ` |
| ` tau ` | ` ['y', [2, 1]] ` | ` (419/187 + i*7/19) ` |
| ` xi ` | ` [[0, 0], 'A'] ` | ` -1/2 ` |
| ` xi ` | ` [[1, 0], 'A'] ` | ` 1/3 ` |
| ` xi ` | ` [[2, 0], 'A'] ` | ` -1/5 ` |
| ` xi ` | ` [[0, 1], 'A'] ` | ` 2/5 ` |
| ` xi ` | ` [[1, 1], 'A'] ` | ` -1/7 ` |
| ` xi ` | ` [[2, 1], 'A'] ` | ` 1/11 ` |

Boundary definitions: ` {} `; omitted cycles act identically.

Declared family conditions: ` none `.

Resolved contributions before combining equal actions: 31.
