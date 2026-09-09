# edge_qubit_reference_family

Generated from the interpreted structured input. This is an operator definition, not a phase assessment.

Units: coefficients in E0; positions in a; local matrices dimensionless.

Shape: `(2, 2)`; periodic axes: `(True, True)`; factors: 8.

Reference vectors: `((1, 0), (0, 1))`; origin: `(0, 0)`.

| Basis factor | Position within cell | Assigned space |
|---|---|---|
| `h` | `(1/2, 0)` | `['Q']` |
| `v` | `(0, 1/2)` | `['Q']` |

Reference factor order: `(((0, 0), 'h'), ((0, 0), 'v'), ((1, 0), 'h'), ((1, 0), 'v'), ((0, 1), 'h'), ((0, 1), 'v'), ((1, 1), 'h'), ((1, 1), 'v'))`.

| Space/operator | Definition in the declared local basis |
|---|---|
| `Q` basis | `(0, 1)`; fermion parity `(1, 1)` |
| `Q/X` | `[[0, 1], [1, 0]]` |
| `Q/Z` | `[[1, 0], [0, -1]]` |

| Domain/entry | Complete lifted members | Record values |
|---|---|---|
| `stars/r` | `east: h [0, 0]; west: h [-1, 0]; north: v [0, 0]; south: v [0, -1]` | `none` |
| `stars` enumeration | `all reference cells`; outside `omit` | 4 retained; 0 omitted |
| `faces/r` | `bottom: h [0, 0]; right: v [1, 0]; top: h [0, 1]; left: v [0, 0]` | `none` |
| `faces` enumeration | `all reference cells`; outside `omit` | 4 retained; 0 omitted |
| `edges/h` | `site: h [0, 0]` | `none` |
| `edges/v` | `site: v [0, 0]` | `none` |
| `edges` enumeration | `all reference cells`; outside `omit` | 8 retained; 0 omitted |

| Contribution | Domain | Coefficient | Ordered local operators | Add full adjoint |
|---|---|---|---|---|
| `star` | `stars` | `(-1 * Jv)` | `Q/X@east * Q/X@west * Q/X@north * Q/X@south` | False |
| `face` | `faces` | `(-1 * Jp)` | `Q/Z@bottom * Q/Z@right * Q/Z@top * Q/Z@left` | False |
| `field_x` | `edges` | `(-1 * hx)` | `Q/X@site` | False |
| `field_z` | `edges` | `(-1 * hz)` | `Q/Z@site` | False |

| Parameter | Bound value |
|---|---|
| `Jv` | `1` |
| `Jp` | `1` |
| `hx` | `0` |
| `hz` | `0` |

| Field | Key definition |
|---|---|

Boundary definitions: `{}`; omitted cycles act identically.

Declared family conditions: `none`.

Resolved contributions before combining equal actions: 24.
