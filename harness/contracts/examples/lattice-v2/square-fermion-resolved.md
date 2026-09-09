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

## Resolved finite supports

Every retained occurrence and member is shown; omitted occurrences are listed separately.

| Domain | Occurrence key | Member | Raw cell | Representative factor | Winding |
|---|---|---|---|---|---|
| ` hops ` | ` ('x', (0, 0)) ` | ` from ` | ` (0, 0) ` | ` ((0, 0), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('x', (0, 0)) ` | ` to ` | ` (1, 0) ` | ` ((1, 0), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('y', (0, 0)) ` | ` from ` | ` (0, 0) ` | ` ((0, 0), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('y', (0, 0)) ` | ` to ` | ` (0, 1) ` | ` ((0, 1), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('x', (1, 0)) ` | ` from ` | ` (1, 0) ` | ` ((1, 0), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('x', (1, 0)) ` | ` to ` | ` (2, 0) ` | ` ((2, 0), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('y', (1, 0)) ` | ` from ` | ` (1, 0) ` | ` ((1, 0), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('y', (1, 0)) ` | ` to ` | ` (1, 1) ` | ` ((1, 1), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('x', (2, 0)) ` | ` from ` | ` (2, 0) ` | ` ((2, 0), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('x', (2, 0)) ` | ` to ` | ` (3, 0) ` | ` ((0, 0), 'A') ` | ` (1, 0) ` |
| ` hops ` | ` ('y', (2, 0)) ` | ` from ` | ` (2, 0) ` | ` ((2, 0), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('y', (2, 0)) ` | ` to ` | ` (2, 1) ` | ` ((2, 1), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('x', (0, 1)) ` | ` from ` | ` (0, 1) ` | ` ((0, 1), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('x', (0, 1)) ` | ` to ` | ` (1, 1) ` | ` ((1, 1), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('y', (0, 1)) ` | ` from ` | ` (0, 1) ` | ` ((0, 1), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('y', (0, 1)) ` | ` to ` | ` (0, 2) ` | ` ((0, 0), 'A') ` | ` (0, 1) ` |
| ` hops ` | ` ('x', (1, 1)) ` | ` from ` | ` (1, 1) ` | ` ((1, 1), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('x', (1, 1)) ` | ` to ` | ` (2, 1) ` | ` ((2, 1), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('y', (1, 1)) ` | ` from ` | ` (1, 1) ` | ` ((1, 1), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('y', (1, 1)) ` | ` to ` | ` (1, 2) ` | ` ((1, 0), 'A') ` | ` (0, 1) ` |
| ` hops ` | ` ('x', (2, 1)) ` | ` from ` | ` (2, 1) ` | ` ((2, 1), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('x', (2, 1)) ` | ` to ` | ` (3, 1) ` | ` ((0, 1), 'A') ` | ` (1, 0) ` |
| ` hops ` | ` ('y', (2, 1)) ` | ` from ` | ` (2, 1) ` | ` ((2, 1), 'A') ` | ` (0, 0) ` |
| ` hops ` | ` ('y', (2, 1)) ` | ` to ` | ` (2, 2) ` | ` ((2, 0), 'A') ` | ` (0, 1) ` |
| ` sites ` | ` ('r', (0, 0)) ` | ` site ` | ` (0, 0) ` | ` ((0, 0), 'A') ` | ` (0, 0) ` |
| ` sites ` | ` ('r', (1, 0)) ` | ` site ` | ` (1, 0) ` | ` ((1, 0), 'A') ` | ` (0, 0) ` |
| ` sites ` | ` ('r', (2, 0)) ` | ` site ` | ` (2, 0) ` | ` ((2, 0), 'A') ` | ` (0, 0) ` |
| ` sites ` | ` ('r', (0, 1)) ` | ` site ` | ` (0, 1) ` | ` ((0, 1), 'A') ` | ` (0, 0) ` |
| ` sites ` | ` ('r', (1, 1)) ` | ` site ` | ` (1, 1) ` | ` ((1, 1), 'A') ` | ` (0, 0) ` |
| ` sites ` | ` ('r', (2, 1)) ` | ` site ` | ` (2, 1) ` | ` ((2, 1), 'A') ` | ` (0, 0) ` |
| ` extra ` | ` p0 ` | ` from ` | ` (0, 0) ` | ` ((0, 0), 'A') ` | ` (0, 0) ` |
| ` extra ` | ` p0 ` | ` to ` | ` (2, 1) ` | ` ((2, 1), 'A') ` | ` (0, 0) ` |


## Resolved operator contributions

Coefficients below precede local boundary transport and JW action; those actions are not absorbed into the scalar.

| Source (term, domain, occurrence) | Coefficient | Ordered placements | Generated adjoint |
|---|---|---|---|
| ` ('hop', 'hops', ('x', (0, 0))) ` | ` -1 - I/13 ` | ` F/c_dag@((0, 0), 'A'), winding=(0, 0) * F/c@((1, 0), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('hop', 'hops', ('x', (0, 0))) ` | ` -1 + I/13 ` | ` adjoint(F/c)@((1, 0), 'A'), winding=(0, 0) * adjoint(F/c_dag)@((0, 0), 'A'), winding=(0, 0) ` | ` True ` |
| ` ('hop', 'hops', ('y', (0, 0))) ` | ` -2 - 2*I/19 ` | ` F/c_dag@((0, 0), 'A'), winding=(0, 0) * F/c@((0, 1), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('hop', 'hops', ('y', (0, 0))) ` | ` -2 + 2*I/19 ` | ` adjoint(F/c)@((0, 1), 'A'), winding=(0, 0) * adjoint(F/c_dag)@((0, 0), 'A'), winding=(0, 0) ` | ` True ` |
| ` ('hop', 'hops', ('x', (1, 0))) ` | ` -6/5 - 2*I/13 ` | ` F/c_dag@((1, 0), 'A'), winding=(0, 0) * F/c@((2, 0), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('hop', 'hops', ('x', (1, 0))) ` | ` -6/5 + 2*I/13 ` | ` adjoint(F/c)@((2, 0), 'A'), winding=(0, 0) * adjoint(F/c_dag)@((1, 0), 'A'), winding=(0, 0) ` | ` True ` |
| ` ('hop', 'hops', ('y', (1, 0))) ` | ` -23/11 - 4*I/19 ` | ` F/c_dag@((1, 0), 'A'), winding=(0, 0) * F/c@((1, 1), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('hop', 'hops', ('y', (1, 0))) ` | ` -23/11 + 4*I/19 ` | ` adjoint(F/c)@((1, 1), 'A'), winding=(0, 0) * adjoint(F/c_dag)@((1, 0), 'A'), winding=(0, 0) ` | ` True ` |
| ` ('hop', 'hops', ('x', (2, 0))) ` | ` -7/5 - 3*I/13 ` | ` F/c_dag@((2, 0), 'A'), winding=(0, 0) * F/c@((0, 0), 'A'), winding=(1, 0) ` | ` False ` |
| ` ('hop', 'hops', ('x', (2, 0))) ` | ` -7/5 + 3*I/13 ` | ` adjoint(F/c)@((0, 0), 'A'), winding=(1, 0) * adjoint(F/c_dag)@((2, 0), 'A'), winding=(0, 0) ` | ` True ` |
| ` ('hop', 'hops', ('y', (2, 0))) ` | ` -24/11 - 6*I/19 ` | ` F/c_dag@((2, 0), 'A'), winding=(0, 0) * F/c@((2, 1), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('hop', 'hops', ('y', (2, 0))) ` | ` -24/11 + 6*I/19 ` | ` adjoint(F/c)@((2, 1), 'A'), winding=(0, 0) * adjoint(F/c_dag)@((2, 0), 'A'), winding=(0, 0) ` | ` True ` |
| ` ('hop', 'hops', ('x', (0, 1))) ` | ` -8/7 - 3*I/13 ` | ` F/c_dag@((0, 1), 'A'), winding=(0, 0) * F/c@((1, 1), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('hop', 'hops', ('x', (0, 1))) ` | ` -8/7 + 3*I/13 ` | ` adjoint(F/c)@((1, 1), 'A'), winding=(0, 0) * adjoint(F/c_dag)@((0, 1), 'A'), winding=(0, 0) ` | ` True ` |
| ` ('hop', 'hops', ('y', (0, 1))) ` | ` -35/17 - 3*I/19 ` | ` F/c_dag@((0, 1), 'A'), winding=(0, 0) * F/c@((0, 0), 'A'), winding=(0, 1) ` | ` False ` |
| ` ('hop', 'hops', ('y', (0, 1))) ` | ` -35/17 + 3*I/19 ` | ` adjoint(F/c)@((0, 0), 'A'), winding=(0, 1) * adjoint(F/c_dag)@((0, 1), 'A'), winding=(0, 0) ` | ` True ` |
| ` ('hop', 'hops', ('x', (1, 1))) ` | ` -47/35 - 4*I/13 ` | ` F/c_dag@((1, 1), 'A'), winding=(0, 0) * F/c@((2, 1), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('hop', 'hops', ('x', (1, 1))) ` | ` -47/35 + 4*I/13 ` | ` adjoint(F/c)@((2, 1), 'A'), winding=(0, 0) * adjoint(F/c_dag)@((1, 1), 'A'), winding=(0, 0) ` | ` True ` |
| ` ('hop', 'hops', ('y', (1, 1))) ` | ` -402/187 - 5*I/19 ` | ` F/c_dag@((1, 1), 'A'), winding=(0, 0) * F/c@((1, 0), 'A'), winding=(0, 1) ` | ` False ` |
| ` ('hop', 'hops', ('y', (1, 1))) ` | ` -402/187 + 5*I/19 ` | ` adjoint(F/c)@((1, 0), 'A'), winding=(0, 1) * adjoint(F/c_dag)@((1, 1), 'A'), winding=(0, 0) ` | ` True ` |
| ` ('hop', 'hops', ('x', (2, 1))) ` | ` -54/35 - 5*I/13 ` | ` F/c_dag@((2, 1), 'A'), winding=(0, 0) * F/c@((0, 1), 'A'), winding=(1, 0) ` | ` False ` |
| ` ('hop', 'hops', ('x', (2, 1))) ` | ` -54/35 + 5*I/13 ` | ` adjoint(F/c)@((0, 1), 'A'), winding=(1, 0) * adjoint(F/c_dag)@((2, 1), 'A'), winding=(0, 0) ` | ` True ` |
| ` ('hop', 'hops', ('y', (2, 1))) ` | ` -419/187 - 7*I/19 ` | ` F/c_dag@((2, 1), 'A'), winding=(0, 0) * F/c@((2, 0), 'A'), winding=(0, 1) ` | ` False ` |
| ` ('hop', 'hops', ('y', (2, 1))) ` | ` -419/187 + 7*I/19 ` | ` adjoint(F/c)@((2, 0), 'A'), winding=(0, 1) * adjoint(F/c_dag)@((2, 1), 'A'), winding=(0, 0) ` | ` True ` |
| ` ('onsite', 'sites', ('r', (0, 0))) ` | ` -2/15 ` | ` F/n@((0, 0), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('onsite', 'sites', ('r', (1, 0))) ` | ` 19/45 ` | ` F/n@((1, 0), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('onsite', 'sites', ('r', (2, 0))) ` | ` 1/15 ` | ` F/n@((2, 0), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('onsite', 'sites', ('r', (0, 1))) ` | ` 7/15 ` | ` F/n@((0, 1), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('onsite', 'sites', ('r', (1, 1))) ` | ` 11/105 ` | ` F/n@((1, 1), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('onsite', 'sites', ('r', (2, 1))) ` | ` 43/165 ` | ` F/n@((2, 1), 'A'), winding=(0, 0) ` | ` False ` |
| ` ('exception', 'extra', 'p0') ` | ` 3/7 ` | ` F/n@((0, 0), 'A'), winding=(0, 0) * F/n@((2, 1), 'A'), winding=(0, 0) ` | ` False ` |
