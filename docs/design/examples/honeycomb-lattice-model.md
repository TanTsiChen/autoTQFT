# honeycomb_source_conversion

Generated from the interpreted structured input. This is an operator definition, not a phase assessment.

Units: coefficients in E_ref; positions in nearest_neighbor_distance; local matrices dimensionless.

Shape: `(3, 3)`; periodic axes: `(True, True)`; factors: 18.

Reference vectors: `((3/2, sqrt(3)/2), (3/2, -sqrt(3)/2))`; origin: `(0, 0)`.

| Basis factor | Position within cell | Assigned space |
|---|---|---|
| `A` | `(0, 0)` | `['F']` |
| `B` | `(1, 0)` | `['F']` |

Reference factor order: `(((0, 0), 'A'), ((0, 0), 'B'), ((1, 0), 'A'), ((1, 0), 'B'), ((2, 0), 'A'), ((2, 0), 'B'), ((0, 1), 'A'), ((0, 1), 'B'), ((1, 1), 'A'), ((1, 1), 'B'), ((2, 1), 'A'), ((2, 1), 'B'), ((0, 2), 'A'), ((0, 2), 'B'), ((1, 2), 'A'), ((1, 2), 'B'), ((2, 2), 'A'), ((2, 2), 'B'))`.

| Space/operator | Definition in the declared local basis |
|---|---|
| `F` basis | `(0, 1)`; fermion parity `(1, -1)` |
| `F/c` | `[[0, 1], [0, 0]]` |
| `F/c_dag` | `[[0, 0], [1, 0]]` |
| `F/n` | `[[0, 0], [0, 1]]` |

| Domain/entry | Complete lifted members | Record values |
|---|---|---|
| `NN_AB/delta_0` | `source: A [0, 0]; destination: B [0, 0]` | `amplitude=t` |
| `NN_AB/delta_1` | `source: A [0, 0]; destination: B [-1, 0]` | `amplitude=(2 * t)` |
| `NN_AB/delta_2` | `source: A [0, 0]; destination: B [0, -1]` | `amplitude=(3 * t)` |
| `NN_AB` enumeration | `all reference cells`; outside `omit` | 27 retained; 0 omitted |
| `NNN_A_CCW/p_A_0` | `source: A [0, 0]; destination: A [1, 0]` | `amplitude=(t2 * phase_pi(1/5))` |
| `NNN_A_CCW/p_A_1` | `source: A [0, 0]; destination: A [0, -1]` | `amplitude=(2 * t2 * phase_pi(1/7))` |
| `NNN_A_CCW/p_A_2` | `source: A [0, 0]; destination: A [-1, 1]` | `amplitude=(3 * t2 * phase_pi(1/11))` |
| `NNN_A_CCW` enumeration | `all reference cells`; outside `omit` | 27 retained; 0 omitted |
| `NNN_B_CCW/p_B_0` | `source: B [0, 0]; destination: B [1, -1]` | `amplitude=(5 * t2 * phase_pi(1/13))` |
| `NNN_B_CCW/p_B_1` | `source: B [0, 0]; destination: B [-1, 0]` | `amplitude=(7 * t2 * phase_pi(1/17))` |
| `NNN_B_CCW/p_B_2` | `source: B [0, 0]; destination: B [0, 1]` | `amplitude=(11 * t2 * phase_pi(1/19))` |
| `NNN_B_CCW` enumeration | `all reference cells`; outside `omit` | 27 retained; 0 omitted |
| `site_A/r` | `site: A [0, 0]` | `none` |
| `site_A` enumeration | `all reference cells`; outside `omit` | 9 retained; 0 omitted |
| `site_B/r` | `site: B [0, 0]` | `none` |
| `site_B` enumeration | `all reference cells`; outside `omit` | 9 retained; 0 omitted |

| Contribution | Domain | Coefficient | Ordered local operators | Add full adjoint |
|---|---|---|---|---|
| `NN_AB` | `NN_AB` | `(-1 * value[amplitude])` | `F/c_dag@destination * F/c@source` | True |
| `NNN_A_CCW` | `NNN_A_CCW` | `value[amplitude]` | `F/c_dag@destination * F/c@source` | True |
| `NNN_B_CCW` | `NNN_B_CCW` | `value[amplitude]` | `F/c_dag@destination * F/c@source` | True |
| `mass_A` | `site_A` | `(1 * m)` | `F/n@site` | False |
| `mass_B` | `site_B` | `(-1 * m)` | `F/n@site` | False |

| Parameter | Bound value |
|---|---|
| `t` | `1` |
| `t2` | `1/5` |
| `m` | `2/7` |

| Field | Key definition |
|---|---|

Boundary definitions: `{}`; omitted cycles act identically.

Declared family conditions: `extent[0] >= 3; extent[0] == extent[1]; t > 0; t2 > 0; m > 0`.

Resolved contributions before combining equal actions: 180.
