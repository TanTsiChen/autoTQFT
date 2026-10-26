# ` square_bose_hubbard_source_conversion `

Historical rendered definition, retained with the original JSON as an
unsupported-input control. The active lattice contract rejects this unbounded
onsite space pending a qualified general-boson numerical scheme (#554). This
is not a current authoring template or a phase assessment.

Input format: ` lattice-model@v2 `.

Units: coefficients in ` E_ref `; positions in ` a `; local matrices dimensionless.

Shape: ` (3, 3) `; periodic axes: ` (True, True) `; factors: 9.

Reference vectors: ` ((1, 0), (0, 1)) `; origin: ` (0, 0) `.

| Basis factor | Position within cell | Assigned spaces |
|---|---|---|
| ` A ` | ` (0, 0) ` | ` ['B'] ` |

Reference factor order: ` (((0, 0), 'A'), ((1, 0), 'A'), ((2, 0), 'A'), ((0, 1), 'A'), ((1, 1), 'A'), ((2, 1), 'A'), ((0, 2), 'A'), ((1, 2), 'A'), ((2, 2), 'A')) `.

Products are written left to right and act rightmost first. An odd local transition uses the parity prefix of earlier factors in the current ket.

| Space/operator | Definition in the declared local basis |
|---|---|
| ` B basis ` | ` ('occupations', ('p',)); fermion parity identity ` |
| ` B/b0 ` | ` q -> if q[p] == 0: []; else [(q + (-1) e[p], sqrt(q[p]))] ` |
| ` B/d0 ` | ` q -> [(q + (1) e[p], sqrt((q[p] + 1)))] ` |
| ` B/n0 ` | ` (d0 * b0) ` |
| ` B/I ` | ` 1 ` |
| ` B/pair_number ` | ` (n0 * (n0 + (-1 * I))) ` |

Patterns use raw cell = anchor + offset; explicit records give raw cells directly. Periodic reduction retains winding and occurrence multiplicity, including coincident endpoint pairs.

| Domain/entry | Support definition | Record values |
|---|---|---|
| ` hops/x ` | ` from: A offset [0, 0]; to: A offset [1, 0] ` | ` amplitude=t1 ` |
| ` hops/y ` | ` from: A offset [0, 0]; to: A offset [0, 1] ` | ` amplitude=t2 ` |
| ` hops enumeration ` | ` all reference cells; outside omit ` | ` 18 retained; 0 omitted ` |
| ` sites/r ` | ` site: A offset [0, 0] ` | ` none ` |
| ` sites enumeration ` | ` all reference cells; outside omit ` | ` 9 retained; 0 omitted ` |

hc adds the conjugated coefficient and the full reversed/adjointed product once. It does not deduplicate bonds or insert a separate reverse pattern. Member names do not define hopping direction.

| Contribution | Domain | Coefficient | Ordered local operators | hc | Contributions |
|---|---|---|---|---|---|
| ` hop ` | ` hops ` | ` (-1 * value[amplitude]) ` | ` B/d0@to * B/b0@from ` | ` True ` | ` 18 + 18 adjoints ` |
| ` interaction ` | ` sites ` | ` (1/2 * U) ` | ` B/pair_number@site ` | ` False ` | ` 9 ` |
| ` chemical_potential ` | ` sites ` | ` (-1 * mu) ` | ` B/n0@site ` | ` False ` | ` 9 ` |

| Parameter | Bound value |
|---|---|
| ` t1 ` | ` 1 ` |
| ` t2 ` | ` 2 ` |
| ` U ` | ` 1 ` |
| ` mu ` | ` 1/4 ` |

| Field | Key definition |
|---|---|

Boundary definitions: ` {} `; omitted cycles act identically.

Declared family conditions: ` extent[0] >= 3; extent[0] == extent[1]; t1 > 0; t2 > 0; not (t1 == t2); not (U == 0); U == conjugate(U); mu == conjugate(mu) `.

Resolved contributions before combining equal actions: 54.
