# Common reference-cell and support construction

**Audience:** human and AI contract authors and reviewers  
**Status:** candidate compact geometry/support interface; no registered schema or installed consumer  
**Purpose:** use the same construction rules across the existing lattice library and connect them to general coupling definitions  
**Data:** [six-geometry transcription](reference-cell-supports.json)  
**Owner:** [contract draft](../lattice-model-contract-draft.md#common-reference-cell-construction)

The data transcribe selected definitions from hu's lattice library at commit
`f76c64bd20ecd3c07d985f71fd58b497d2cf600e`. They are reusable geometry and
support inputs, not six model-specific coupling implementations. The common
construction below does not read lattice or support names as instructions.
It connects to the existing local-space, field and term responsibilities;
it does not independently specify a Hamiltonian.

**On this page**

- [Candidate data semantics](#candidate-data-semantics)
  - [Geometry and patterns](#geometry-and-patterns)
  - [Finite instance and anchor domain](#finite-instance-and-anchor-domain)
- [Connection to factors, coefficients and terms](#connection-to-factors-coefficients-and-terms)
- [Reuse and remaining decisions](#reuse-and-remaining-decisions)
- [Derived comparison view](#derived-comparison-view)

## Candidate data semantics

The format marker selects the following finite construction, with the same
translation rule as the stored function in the
[honeycomb candidate](honeycomb-fermion-conversion.md#finite-record-expression-grammar).
This is a compact presentation of a defined algorithm; its eventual placement
as a common language operation or reusable stored function remains open.
The support grammar is not extended with one primitive per lattice.

### Geometry and patterns

`geometries` maps opaque IDs to definitions. A definition has an origin,
linearly independent `translation_vectors` and a finite `basis` map from
opaque labels to position offsets. All vectors have the same Cartesian
dimension. If there are d translation vectors, an integer cell has d
coordinates. Position is exactly origin plus the sum of cell coordinates
times translation vectors plus the chosen basis offset. The declared length
unit applies to all these coordinate values. Reference cells need not be
primitive. Coincident positions do not merge different declared objects.

Coordinate scalars are integers, `{"rational":[p,q]}` for integer p and
positive integer q, `{"sqrt":n}` for the nonnegative square root of a
nonnegative integer n, `{"negate":expression}`, or
`{"product":[expressions...]}` for a nonempty product. No floating rounding,
formula strings or model-specific constants are inferred. The `length_unit`
record declares an opaque ID of dimension length. Source paths and hashes
identify the source bytes; they do not supply missing numerical definitions.

A support set references one geometry and declares distinct `member_slots`.
Each pattern has a unique ID within that set and exactly those members. Each
member supplies a declared `basis` reference and an integer `cell_offset`
of length d. At anchor n, the raw member is `(n + cell_offset, basis)`.
The same rule applies to one member, two members or any finite number.
Different patterns may have identical physical members and remain distinct.

`traversal`, when present, lists each member role once in a geometric cycle.
It fixes the displayed traversal used for the source comparison; it does not
generate cyclic permutations, attach an operator or set product order.
Pair patterns preserve the displayed source/destination roles even when the
source regards their endpoint set as unordered. A Hamiltonian's use of those
roles for a directed hopping term is an explicit operator binding.

`source_sections`, `source_relation` and `source_torus_minimum` describe the
selected source claim. The relation labels in this file are `directed_pairs`,
`unordered_pairs` and `ordered_cycle`: they identify the relation to compare,
not different expansion algorithms. The minima give sufficient period bounds
for the source interpretation in the full torus case, without asserting
minimality or restrictions on an open patch. A consumer adopting that source
profile must check its conditions. These annotations never filter, reverse or
deduplicate emitted records. Additional source conventions remain explicit
review dependencies; this transcription is not the entire lattice library.

### Finite instance and anchor domain

The comparison's `review_instances` supply arguments to the same constructor:

| Field | Meaning |
|---|---|
| `cell_box` | A nonempty list of integer half-open intervals `[lower,upper]`, one per cell axis, each of positive length; all basis sites at these representative cells are present |
| `periodic_axes` | One Boolean per axis; true identifies translations by that axis's interval length, false retains open coordinates |
| `anchors` | Either `{"box":[intervals...]}` or `{"cells":[integer_cells...]}`; enumerate each selected anchor once. A cell list may be empty but cannot repeat an anchor |
| `outside` | `omit` drops a whole occurrence with a member outside an open axis; `error` rejects that instance/application instead. Neither omits undeclared references |

A box is enumerated with the first coordinate varying fastest. An explicit
list keeps its supplied order. Each anchor then visits patterns in their
stored list order. These choices specify a deterministic view, not physical
factor/mode order; occurrence keys do not depend on list positions. This
subset uses boxes for site retention. Class-specific masks or open carrier
domains need explicit additional data under the owning contract.

For each support application, the complete procedure is:

1. Validate all declarations, vectors, dimensions, IDs, member roles and
   references before enumerating, including an empty anchor list.
2. Enumerate anchors and patterns and form each raw member by integer addition.
   Set the occurrence key to `(application_id, pattern_id, anchor)`.
3. For raw component q in interval `[l,u)`, let L=u-l. On a periodic axis,
   use `w=floor((q-l)/L)` and `representative=q-w*L`. On an open axis retain
   q with w=0 if it lies in the interval; otherwise apply `outside` to the
   complete occurrence.
4. Emit each retained record with its key, pattern ID, anchor and complete
   member map. Each member retains raw cell, representative cell, basis and
   winding. Preserve its identity even if another record has the same reduced
   endpoints or is its reverse. Return omitted-record accounting separately.
5. Evaluate the explicitly selected source/property checks. Failure of a
   required size or collision condition rejects that profile; it does not
   silently repair or filter the domain.

The record's `application_id` is the Hamiltonian domain ID when used by a
term. The comparison applies each support set once using its ID. Two separate
applications of the same set need separate IDs, or an explicit combined-domain
definition with occurrence keys that preserve both origins.

The raw and representative positions obey
`r_raw = r_representative + sum(w[a] * L[a] * vector[a])`.
This equality is a checkable lift invariant. No operator phase follows from
it alone. Cycle automorphisms, fermion grading and product order come from
the physical model, as in the
[connected finite example](square-lattice-coupling-definition.md#lifted-occurrences-and-boundary-actions).

## Connection to factors, coefficients and terms

The model first supplies a total assignment of its actual factors to local
spaces. A site label `(cell,basis)` can identify a single factor directly or
resolve through an explicitly selected orbital/slot. A retained term member
with no selected factor is an error. The repeated geometry does not require a
uniform local-space assignment, and geometric objects with no factor can
still appear as auxiliary geometry.

For one support occurrence rho, the following coefficient keys all use the
same domain and term interface:

| Coefficient dependence | Explicit key or expression |
|---|---|
| Uniform | A declared scalar parameter |
| Shared within a pattern | `F(pattern_id(rho))`, with F defined on the selected pattern IDs |
| Arbitrary bond dependence | `F(key(rho))`, with complete occurrence-keyed values |
| Site/orbital field | `F(factor(rho.member))`, using the selected physical factor |
| Position dependence | A defined function of named member, anchor or midpoint coordinates, with representatives/lifts chosen explicitly |
| Periodically compressed data | A declared key-to-table map with origin, axes and periods; no automatic tiling |

The field is evaluated on the domain where it is defined. For example, a
table declared on retained occurrence keys covers exactly those keys. A field
declared on all candidate anchors has a different coverage obligation. Neither
field table is silently indexed by record-list position. A single realization
supplies fixed values throughout construction and subsequent observations.

A block then supplies the ordered operator expression and its adjoint scope.
For hopping it might bind `c_dag` to role `m0` and `c` to `m1`; exchanging
those bindings changes the contribution unless the complete coefficient and
boundary action are transported too. A loop's traversal does not supply that
operator expression.

For example, one application of the existing square pair definition can use
the following instance arguments. The keys are defined by the constructor
above; `square_pairs` resolves the actual pattern table in the linked JSON.

```json
{
  "application_id": "bulk_hopping",
  "support_set": "square_pairs",
  "cell_box": [[0, 3], [0, 4]],
  "periodic_axes": [true, true],
  "anchors": {"box": [[0, 3], [0, 4]]},
  "outside": "error"
}
```

The application produces geometry records. A term's existing `domain.ref`
then resolves `bulk_hopping`. Replacing the anchor expression by
`{"cells":[[1,2]]}` produces only two occurrences of this two-row pattern set.
Changing its coefficient lookup from a pattern-keyed field to an
occurrence-keyed field changes spatial dependence without changing this
application. An exceptional pair can use another complete pattern and the
same singleton-anchor form; it need not be registered as a new lattice type.
Family versions bind size parameters to these interval endpoints through
declared expressions, not literal strings that a consumer must interpret.

For the existing six-factor square input, apply the two square patterns at
the six anchors of a 3 by 2 torus. The common constructor gives its 12 directed
hopping records. Map the occurrence `(pattern, x, y)` to the existing review
ID `b[2*(x+3*y)+pattern_index]` and `(x,y,A)` to `f[x+3*y]`. Transport the
nonuniform `tau` table through that explicit map. The field value and ordered
operands, including winding, then agree occurrence by occurrence. The `b` and
`f` formulas are comparison maps for those particular frozen IDs; the common
constructor never parses them.

That square instance explicitly retains circumference-two channels, as its
source declares. It does not satisfy the fork's collision-free square `NN`
profile. The comparison must record this finite-convention difference rather
than silently import the stricter profile. Unary patterns similarly reproduce
the six onsite bindings. A singleton anchor and a pair with offsets `(0,0)`
and `(2,1)` reproduce the exceptional density term without translating it
over every cell. All three blocks use the existing local-space definitions
and field/term semantics.

## Reuse and remaining decisions

The library owns actual vectors, basis positions, patterns, traversal and
incidence data, plus the conditions of the definition being imported. Common
contract operations own translation, reduction, field lookup, counting and
operator assembly. A model selects the domains, coefficients, boundary actions
and applicable checks. No consumer policy is selected by a lattice nickname.

The data cover point-basis supports from six existing geometries. They leave
general dependent-index expressions, carrier incidence, skew quotients,
size-dependent factor assignments and arbitrary scalar functions to the
owning contract. These extensions use the same responsibilities; they are
not a reason to write a separate coupling language for each geometry.
The exact compact expression encoding and the placement of reusable functions
remain review choices. Definition validation and source fidelity must be
qualified before a common consumer becomes authoritative.

## Derived comparison view

The following table is generated from the candidate data with the common
constructor. It is a complete count over the listed support sets and the
three declared 3 by 4 instances, not a claim about every size or source class.
Source size conditions are checked for the full torus; cylinder counts do
not establish the applicability of the source's symmetry or extraction rules.

<!-- BEGIN GENERATED CELL VIEW -->

Source JSON SHA-256: `34f030f0dd0d11df54fb677c80cbe44e5932a09d24a919f0ac6b89d778abb657`.

| Geometry | Basis sites per cell | Selected pair rows per cell | Source |
|---|---|---|---|
| square | 1 | 2 | [definition](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/lattices/square/lattice.md) |
| triangular | 1 | 3 | [definition](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/lattices/triangular/lattice.md) |
| honeycomb | 2 | 3 | [definition](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/lattices/honeycomb/lattice.md) |
| kagome | 3 | 6 | [definition](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/lattices/kagome/lattice.md) |
| lieb | 3 | 4 | [definition](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/lattices/lieb/lattice.md) |
| checkerboard | 2 | 4 | [definition](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/lattices/checkerboard/lattice.md) |

> [!NOTE]
> The source repository `liangdonghu/autoTQFT` requires access from its owner.

All coordinate definitions below use the same Cartesian length unit.

| Geometry | Origin | Translation vectors | Basis offsets |
|---|---|---|---|
| square | (0, 0) | (1, 0); (0, 1) | A: (0, 0) |
| triangular | (0, 0) | (1, 0); (1/2, sqrt(3)/2) | A: (0, 0) |
| honeycomb | (0, 0) | (3/2, sqrt(3)/2); (3/2, -sqrt(3)/2) | A: (0, 0); B: (1, 0) |
| kagome | (0, 0) | (2, 0); (1, sqrt(3)) | A: (0, 0); B: (1, 0); C: (1/2, sqrt(3)/2) |
| lieb | (0, 0) | (1, 0); (0, 1) | A: (0, 0); B: (1/2, 0); C: (0, 1/2) |
| checkerboard | (0, 0) | (1, 1); (1, -1) | A: (0, 0); B: (1, 0) |

Every selected pattern follows. `basis + offset` means the declared basis
object at anchor plus that integer-cell offset. Member roles bind operands;
the displayed role order is not an implicit Hamiltonian product.

| Support set / pattern | Member definitions | Explicit cycle traversal |
|---|---|---|
| square_pairs / r0 | m0: A + (0, 0); m1: A + (1, 0) | none |
| square_pairs / r1 | m0: A + (0, 0); m1: A + (0, 1) | none |
| triangular_pairs / r0 | m0: A + (0, 0); m1: A + (1, 0) | none |
| triangular_pairs / r1 | m0: A + (0, 0); m1: A + (0, 1) | none |
| triangular_pairs / r2 | m0: A + (0, 0); m1: A + (-1, 1) | none |
| honeycomb_pairs / r0 | m0: A + (0, 0); m1: B + (0, 0) | none |
| honeycomb_pairs / r1 | m0: A + (0, 0); m1: B + (-1, 0) | none |
| honeycomb_pairs / r2 | m0: A + (0, 0); m1: B + (0, -1) | none |
| kagome_pairs / r0 | m0: A + (0, 0); m1: B + (0, 0) | none |
| kagome_pairs / r1 | m0: A + (0, 0); m1: C + (0, 0) | none |
| kagome_pairs / r2 | m0: B + (0, 0); m1: C + (0, 0) | none |
| kagome_pairs / r3 | m0: A + (0, 0); m1: B + (-1, 0) | none |
| kagome_pairs / r4 | m0: A + (0, 0); m1: C + (0, -1) | none |
| kagome_pairs / r5 | m0: B + (0, 0); m1: C + (1, -1) | none |
| lieb_pairs / r0 | m0: A + (0, 0); m1: B + (0, 0) | none |
| lieb_pairs / r1 | m0: A + (0, 0); m1: B + (-1, 0) | none |
| lieb_pairs / r2 | m0: A + (0, 0); m1: C + (0, 0) | none |
| lieb_pairs / r3 | m0: A + (0, 0); m1: C + (0, -1) | none |
| checkerboard_pairs / r0 | m0: A + (0, 0); m1: B + (0, 0) | none |
| checkerboard_pairs / r1 | m0: A + (0, 0); m1: B + (-1, -1) | none |
| checkerboard_pairs / r2 | m0: A + (0, 0); m1: B + (0, -1) | none |
| checkerboard_pairs / r3 | m0: A + (0, 0); m1: B + (-1, 0) | none |
| square_loop / r0 | m0: A + (0, 0); m1: A + (1, 0); m2: A + (1, 1); m3: A + (0, 1) | m0 -> m1 -> m2 -> m3 -> m0 |
| triangular_faces / r0 | m0: A + (0, 0); m1: A + (1, 0); m2: A + (0, 1) | m0 -> m1 -> m2 -> m0 |
| triangular_faces / r1 | m0: A + (1, 0); m1: A + (1, 1); m2: A + (0, 1) | m0 -> m1 -> m2 -> m0 |
| honeycomb_loop / r0 | m0: A + (0, 0); m1: B + (0, 0); m2: A + (1, 0); m3: B + (1, -1); m4: A + (1, -1); m5: B + (0, -1) | m0 -> m1 -> m2 -> m3 -> m4 -> m5 -> m0 |
| kagome_triangles / r0 | m0: A + (0, 0); m1: B + (0, 0); m2: C + (0, 0) | m0 -> m1 -> m2 -> m0 |
| kagome_triangles / r1 | m0: A + (0, 0); m1: B + (-1, 0); m2: C + (0, -1) | m0 -> m1 -> m2 -> m0 |
| kagome_hexagon / r0 | m0: C + (0, 0); m1: B + (0, 0); m2: A + (1, 0); m3: C + (1, 0); m4: B + (0, 1); m5: A + (0, 1) | m0 -> m1 -> m2 -> m3 -> m4 -> m5 -> m0 |
| lieb_loop / r0 | m0: A + (0, 0); m1: B + (0, 0); m2: A + (1, 0); m3: C + (1, 0); m4: A + (1, 1); m5: B + (0, 1); m6: A + (0, 1); m7: C + (0, 0) | m0 -> m1 -> m2 -> m3 -> m4 -> m5 -> m6 -> m7 -> m0 |
| checkerboard_faces / r0 | m0: A + (0, 0); m1: B + (0, 0); m2: A + (1, 0); m3: B + (0, -1) | m0 -> m1 -> m2 -> m3 -> m0 |
| checkerboard_faces / r1 | m0: B + (0, 0); m1: A + (1, 1); m2: B + (1, 0); m3: A + (1, 0) | m0 -> m1 -> m2 -> m3 -> m0 |
| honeycomb_nnn_a / r0 | m0: A + (0, 0); m1: A + (1, 0) | none |
| honeycomb_nnn_a / r1 | m0: A + (0, 0); m1: A + (0, -1) | none |
| honeycomb_nnn_a / r2 | m0: A + (0, 0); m1: A + (-1, 1) | none |
| honeycomb_nnn_b / r0 | m0: B + (0, 0); m1: B + (1, -1) | none |
| honeycomb_nnn_b / r1 | m0: B + (0, 0); m1: B + (-1, 0) | none |
| honeycomb_nnn_b / r2 | m0: B + (0, 0); m1: B + (0, 1) | none |
| checkerboard_diagonal_b / r0 | m0: B + (0, 0); m1: B + (0, -1) | none |
| checkerboard_axis_b / r0 | m0: B + (0, 0); m1: B + (0, 1) | none |

Counts include only the selected definitions. Omitted records are shown in
parentheses. Each considered record is retained or omitted exactly once.

| Support set | Members per pattern | Patterns | Torus | Open | Cylinder |
|---|---|---|---|---|---|
| square_pairs | 2 | 2 | 24 (0) | 17 (7) | 21 (3) |
| triangular_pairs | 2 | 3 | 36 (0) | 23 (13) | 30 (6) |
| honeycomb_pairs | 2 | 3 | 36 (0) | 29 (7) | 33 (3) |
| kagome_pairs | 2 | 6 | 72 (0) | 59 (13) | 66 (6) |
| lieb_pairs | 2 | 4 | 48 (0) | 41 (7) | 45 (3) |
| checkerboard_pairs | 2 | 4 | 48 (0) | 35 (13) | 42 (6) |
| square_loop | 4 | 1 | 12 (0) | 6 (6) | 9 (3) |
| triangular_faces | 3 | 2 | 24 (0) | 12 (12) | 18 (6) |
| honeycomb_loop | 6 | 1 | 12 (0) | 6 (6) | 9 (3) |
| kagome_triangles | 3 | 2 | 24 (0) | 18 (6) | 21 (3) |
| kagome_hexagon | 6 | 1 | 12 (0) | 6 (6) | 9 (3) |
| lieb_loop | 8 | 1 | 12 (0) | 6 (6) | 9 (3) |
| checkerboard_faces | 4 | 2 | 24 (0) | 12 (12) | 18 (6) |
| honeycomb_nnn_a | 2 | 3 | 36 (0) | 23 (13) | 30 (6) |
| honeycomb_nnn_b | 2 | 3 | 36 (0) | 23 (13) | 30 (6) |
| checkerboard_diagonal_b | 2 | 1 | 12 (0) | 9 (3) | 9 (3) |
| checkerboard_axis_b | 2 | 1 | 12 (0) | 9 (3) | 9 (3) |

<!-- END GENERATED CELL VIEW -->
