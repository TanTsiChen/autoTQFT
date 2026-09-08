# binary_cell_conformance

Generated from the interpreted structured input. This is an operator definition, not a phase assessment.

Units: coefficients in E0; positions in a; local matrices dimensionless.

Shape: `(2, 1)`; periodic axes: `(True, True)`; factors: 4.

Reference vectors: `((1, 0), (0, 1))`; origin: `(0, 0)`.

| Basis factor | Position within cell | Assigned space |
|---|---|---|
| `A` | `(0, 0)` | `['Q']` |
| `B` | `(1/2, 0)` | `['Q']` |

Reference factor order: `(((0, 0), 'A'), ((0, 0), 'B'), ((1, 0), 'A'), ((1, 0), 'B'))`.

| Space/operator | Definition in the declared local basis |
|---|---|
| `Q` basis | `(0, 1)`; fermion parity `(1, 1)` |
| `Q/n` | `[[0, 0], [0, 1]]` |

| Domain/entry | Complete lifted members | Record values |
|---|---|---|
| `cells/r` | `a: A [0, 0]; b: B [0, 0]` | `none` |
| `cells` enumeration | `all reference cells`; outside `omit` | 2 retained; 0 omitted |

| Contribution | Domain | Coefficient | Ordered local operators | Add full adjoint |
|---|---|---|---|---|
| `onsite_a` | `cells` | `alpha` | `Q/n@a` | False |
| `onsite_b` | `cells` | `beta` | `Q/n@b` | False |
| `density` | `cells` | `gamma` | `Q/n@a * Q/n@b` | False |

| Parameter | Bound value |
|---|---|
| `alpha` | `2` |
| `beta` | `5` |
| `gamma` | `3` |

| Field | Key definition |
|---|---|

Boundary definitions: `{}`; omitted cycles act identically.

Declared family conditions: `none`.

Resolved contributions before combining equal actions: 6.
