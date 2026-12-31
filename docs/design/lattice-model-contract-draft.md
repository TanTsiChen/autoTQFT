# Lattice model contract v2

**Audience:** human and AI model authors, reviewers, and numerical consumers
**Status:** first executable release specification; `lattice-model@v2`
**Purpose:** define a lattice operator mechanically and make its meaning inspectable

The filename is retained for existing links. The
[release and consumer guide](lattice-model-v2-release.md) gives supported
capabilities, examples, commands, compatibility and validation evidence.

<details>
<summary><strong>Contents</strong></summary>

- [1. Authority and scope](#1-authority-and-scope)
  - [Contract completion map](#contract-completion-map)
  - [Joint lattice, factor and coupling interface candidate](#joint-lattice-factor-and-coupling-interface-candidate)
  - [Mechanical definition and formula conversion](#mechanical-definition-and-formula-conversion)
- [2. Geometry and factor assignment](#2-geometry-and-factor-assignment)
  - [F1. Geometry, factors and supports](#f1-geometry-factors-and-supports)
  - [Common reference-cell construction](#common-reference-cell-construction)
- [3. Local spaces and operator action](#3-local-spaces-and-operator-action)
  - [Worked local-space and order example](#worked-local-space-and-order-example)
- [4. Supports and Hamiltonian terms](#4-supports-and-hamiltonian-terms)
  - [Concrete authoring example](#concrete-authoring-example)
- [5. Scalars, conditions, and frozen fields](#5-scalars-conditions-and-frozen-fields)
- [6. Boundary actions and numerical representations](#6-boundary-actions-and-numerical-representations)
- [7. Interpreter and numerical handoff](#7-interpreter-and-numerical-handoff)
  - [First common interpretation profile](#first-common-interpretation-profile)
- [8. Validation and compatibility](#8-validation-and-compatibility)
  - [Foundation review against existing definitions](#foundation-review-against-existing-definitions)

</details>

## 1. Authority and scope

The scientific chain is verified category data, candidate microscopic models,
and finite-size evidence for the intended or another legitimate low-energy
TQFT. This contract supplies the microscopic definition in that chain. It
is the standardized physical-model output of lattice proposal and the
microscopic input to numerical consumers. It also supports numerical use
without a category target. The
[realization design](realization-protocol.md) owns the whole chain and the
[consumer requirements](lattice-contract-consumer-requirements.md) own the
observation inventory and staged validation needs.

The physical scope is conventional boson/fermion/qudit local tensor products
with general Hamiltonians. Repeated geometric cells do not assert translation
symmetry of H. Nonuniform couplings, disorder, pairing, arbitrary finite
products, repeated factors, and long-range terms use the same definitions.
Any operator on a finite tensor product can be expanded in products of local
matrix units; efficient encodings of special operators are optional extensions.

Interpretation determines the declared operator action. Proposal review and
numerical validation assess Hermiticity, physical symmetry, stability, method
applicability, and low-energy behavior. No stability certificate, exhaustive
symmetry classification, expected degeneracy, or phase verdict is required in
the model input. Coefficient signs do not determine contract eligibility.
Physical local spaces are currently finite; general-boson treatment is deferred
as described in Section 3. Selecting a particle sector belongs to the numerical
request and must not silently alter the parent model.

### Contract completion map

| Needed to interpret a model | Concrete content |
|---|---|
| Lattice and finite instance | Reference vectors, basis factors/positions, shape and boundary identifications |
| Local Hilbert spaces | Explicitly finite ordered bases, local matrices, total assignment, fermion parity |
| Operator embedding | Reference factor order and the fixed graded tensor-product rule |
| Interactions | Complete support records or translated patterns; ordered local operators |
| Coefficients | Numbers or closed expressions, parameters, any frozen field tables, reference units |
| Nontrivial boundary transport | Defined local maps for the cycles actually selected |

Separate numerical requests carry sectors, backend ordering, solver
controls, observables, regions, transformations, and parameter paths **when
needed**. Evidence carries their achieved quality and scientific assessment.
These responsibilities reuse the existing assembly, instantiation, compilation,
conformance, and observation contracts in
[Theory and realization contracts](../THEORY_AND_REALIZATION_CONTRACTS.md).
They do not require a new schema or file for each responsibility.

Category inputs separately provide complete verified N/F or N/F/R. Applicable
physical interpretations additionally supply conditional predictions, including
total quantum dimension and TEE values; these do not follow from a completeness
label alone. Unresolved interpretation does not prevent exploratory proposal.
These inputs inform proposal and evidence comparison. A study document may
present target, model and numerical request together, as in the
[target walkthrough](examples/pointed-target-study.md), but that joint view
does not add category data, expected answers or measurement plans to this
physical-model contract.

The proposal record owns the proposed category-to-model correspondence:
constructor input/output, derivation or reference, assumptions, and the status
of the claimed relation. Embedding a target in a model would not establish
that correspondence.

When an observation exposes a missing input, place it by its meaning. Information
needed to determine the microscopic operator, Hilbert space or physical
embedding belongs here. A choice needed only for one computation or measurement
belongs to its request; an expected topological value belongs to the target and
comparison. For example, factor positions belong here, an entropy region is a
request, and `gamma=ln(D)` is a theory prediction. A physical boundary twist
used in H belongs to the model/instance; the sampled twist path and its
transport protocol belong to the request. Use concrete observable tasks to
audit this boundary without requiring an exhaustive observable catalogue to
finish a model definition.

### Joint lattice, factor and coupling interface candidate

New proposals use one JSON object with `format: "lattice-model@v2"`.
The [JSON Schema](../../harness/contracts/lattice-model.v2.schema.json) describes
its grammar; `autotqft.lattice.interpret` checks the actual mechanical meaning.
Section 8 describes predecessor handling.

| Field | Meaning |
|---|---|
| `units` | `energy` and `length` reference-unit labels; term coefficients and positions use these units; local matrices are dimensionless |
| `lattice` | `vectors`, ordered `basis` entries; optional `origin` |
| `local_spaces` | ID-to-definition map |
| `assignment` | Basis-ID-to-space map, or complete explicit factor assignments |
| `domains` | ID-to-support-definition map |
| `terms` | Ordered list of coefficient/operator-product contributions |
| `instance` | `shape`, `periodic`; optional `parameters` and `fields` |
| Optional `reference_order`, `boundary`, `fields`, `conditions` | Only definitions needed beyond the defaults below |
| Optional `id`, `source_map` | Human identification and conversion provenance; no action semantics |

There are no model-name handlers. An ID such as `NNN_A_CCW` only refers to its
supplied table; changing the name consistently cannot change H. The language's
fixed operations, such as `patterns` and `adjoint`, have the meanings below.
Unknown fields/operations and unresolved references are errors, including in
zero-coefficient terms and empty domains.

### Mechanical definition and formula conversion

A formula is a useful proposal input, not the only authoring route. Human,
LLM, programmatic, and library-based proposals can all produce this format.
Conversion must bind every formula symbol to a local operator, coefficient,
parameter, support, or explicit rule. Record source references, resolved
ambiguities, and changed conventions in `source_map`; that explanatory content
cannot repair an undefined mathematical symbol.

A generated view shows basis/order conventions, local actions, every pattern
row, coefficients with their actual key rules, field bindings, boundary maps,
and per-term counting. The optional resolved view additionally lists every
retained member's raw cell, representative factor and winding, plus every
operator contribution including generated adjoints. Inspect that
view against the source formula. Then compare small actions against an
independently constructed source oracle. A parser pass and a readable formula
do not alone establish faithful conversion. Automatic prose/formula conversion
is not implemented by this interpreter.

## 2. Geometry and factor assignment

### F1. Geometry, factors and supports

Each basis entry is a physical tensor factor, including an edge orbital or
one of several co-located factors. Physical identity is the key
`[[cell coordinates], basis ID]`, not its position. A qubit on each horizontal
and vertical square edge can use two basis entries at `(1/2,0)` and `(0,1/2)`;
no mandatory vertex-edge-face object framework is needed to construct H.
Incidence and geometric transformations can be supplied to a construction or
observation that uses them.

`assignment: {"A":"F","B":"F"}` assigns the indicated spaces in every
cell. An explicit alternative is a list of objects with `factor` and `space`,
covering every finite factor exactly once. It allows nonuniform local spaces.
Unknown or conflicting assignments are errors. Local components inside one
factor are different from distinct factors sharing a position.

### Common reference-cell construction

In dimension d, `vectors[k]` is the Cartesian vector a_k. For basis entry b,

```math
 r(n,b)=r_0+\sum_{k=0}^{d-1} n_k a_k+\tau_b.
```

The current profile uses d independent real vectors in d Cartesian dimensions.
The reference cell need not be primitive. Representatives satisfy
`0 <= n[k] < shape[k]`. `periodic[k]` is an explicit Boolean. On a periodic
axis, use Euclidean division `n[k] = q[k] * shape[k] + r[k]`, including negative
and multiple windings. On an open axis no quotient is taken. A support with an
outside member is omitted in full by default, or rejected with `outside:
"error"`. Retain raw cells/positions, representatives, and winding vectors.

Distinct records remain distinct when their quotient endpoints coincide.
Repeated factors within one record are legal. No endpoint deduplication,
minimum-image convention, nearest-neighbor inference, or automatic edge
completion changes the author's sum. A size restriction can exclude collisions
if that is the intended family; otherwise the declared multiplicities survive.

The [six-geometry data](examples/reference-cell-supports.md) provide actual
square, triangular, honeycomb, kagome, Lieb, and checkerboard patterns. Geometry
libraries supply data to this one construction, not one interpreter per lattice.

## 3. Local spaces and operator action

A finite space declares an ordered orthonormal `basis.states` JSON array. Matrices
use that row/column order. State labels are opaque. For example:

```json
{
  "basis": {"states": ["empty", "filled"]},
  "parity": [1, -1],
  "operators": {
    "c": {"matrix": [[0, 1], [0, 0]]},
    "cd": {"expression": {"adjoint": {"operator": "c"}}},
    "n": {"expression": {"product": [{"operator": "cd"}, {"operator": "c"}]}}
  }
}
```

The optional `parity` list is the diagonal fermion parity in that basis;
it defaults to all +1 for ordinary boson/qudit factors. For multicomponent
fermions, the local matrices already include the signs of the declared onsite
creation order. They are not added a second time by global assembly. An
operator may have both even and odd transitions.

The active contract accepts only explicitly finite physical local spaces.
General canonical bosons with unbounded onsite occupation are deferred until
ED and finite-DMRG truncation/representation choices and their scientific
qualification are agreed. A fixed finite total particle number can give an
exact finite sector, but does not itself qualify a practical numerical path.
The schema and authoritative interpreter reject `basis.occupations` in current
model inputs, with or without a particle-number condition. Do not omit that
condition or replace an unbounded parent by truncated ladders to bypass this
boundary. This is an unsupported capability, not a physical refutation.

Hard-core bosons and genuinely constrained finite-occupation physical models
remain expressible through `basis.states` and their complete local matrices.
State labels are opaque strings or integers. A string supplied in place of
the array is an error; it is never split into individual labels.

Each supported operator definition has exactly one of:

| Definition | Meaning |
|---|---|
| `matrix` | Complete finite local matrix |
| `expression` | Composition of defined local operators using the operations below |

Operator expressions use `operator`, `sum`, `product`, `scale: [scalar, op]`,
and `adjoint`. Products are written left to right and act rightmost first;
empty sum/product mean zero/identity. Adjoint reverses product order and
conjugates scalar factors. Cyclic and undefined definitions are rejected.
The lower-level occupation-action algebra and the historical
[ordinary-boson example](examples/square-boson-model.md) remain experimental
material and a rejection control, not a supported model submission path.

### Worked local-space and order example

The default reference factor order nests cell loops with coordinate 0 fastest,
then uses the **declared basis list order**. An explicit
`reference_order: {"axes":[1,0],"basis":["A","B"]}` gives outermost-to-innermost
cell axes followed by the basis order. Reordering an ID alphabetically is never
an implied convention.

For local transition `|q_i> -> |q_i'>`, if parity changes, multiply by the
product of parities on all earlier factors in the **current** ket. Even
transitions carry no prefix. This implements the graded tensor product and
JW signs without writing an extra string into every coupling. It includes
pairing and mixed qudit/fermion products; it does not assume number conservation.
For example, swapping two occupied fermionic modes changes the corresponding
basis vector's sign, whereas an ordinary tensor-index swap alone does not.

The model owns this reference convention; the finite instance resolves it.
A numerical backend owns its implementation ordering and the full basis
transformation, including fermion signs. The physical model need not adopt
an MPS snake order or a bit endianness. Additional state phases in symmetry or
mapping-class operators must be defined in the requesting observation.

## 4. Supports and Hamiltonian terms

A domain declares distinct nonempty `members` (operand roles), and exactly
one of `patterns` or `records`. For example:

```json
{
  "members": ["from", "to"],
  "patterns": [
    {"id": "x", "members": {
      "from": {"basis": "A", "offset": [0, 0]},
      "to": {"basis": "A", "offset": [1, 0]}
    }},
    {"id": "distant", "members": {
      "from": {"basis": "A", "offset": [0, 0]},
      "to": {"basis": "A", "offset": [7, -2]}
    }}
  ]
}
```

Patterns translate each integer `offset` over all reference cells by default.
Optional `anchors` gives an explicit ordered list instead. The occurrence key
is `[pattern ID, anchor]`. Explicit records replace offsets by absolute lifted
`cell` coordinates, have their own distinct record IDs, and use those IDs as
keys. They do not use anchors. Both forms use the same reduction and counting.
`patterns: []`, `records: []`, and `anchors: []` describe empty sums without
hiding invalid definitions elsewhere in the document.

Entries may have scalar `values`, for example a different coupling amplitude
for each orientation. That is data attached to the entry; its ID has no
intrinsic direction or sign. Directed member roles, written operator order,
and any geometric traversal are distinct concepts. Aliases and reanchoring
must transport nonuniform coefficients with their actual occurrence map.

A term binds one domain and a scalar coefficient to an ordered operator list:

```json
{
  "id": "hopping",
  "domain": "bonds",
  "coefficient": {"multiply": [-1, {"field": ["tau"]}]},
  "operators": [["F", "cd", "to"], ["F", "c", "from"]],
  "hc": true
}
```

Each operator triple means `[local-space ID, operator ID, member]`. The selected
factor must actually have that space. A term contributes once per retained
occurrence. `hc`, default false, adds the **whole** adjoint once: conjugate the
coefficient, reverse the written product, and adjoint each transported operator.
It does not add a reverse pattern separately. Applying `hc` to an already
self-adjoint term doubles it. The entire H is the sum of all contributions;
empty operators mean identity and an empty term list means zero. Additional
terms are additive. To replace a coupling, change its actual definition or
coefficient; there is no implicit override by matching endpoints or names.

### Concrete authoring example

The [square input](../../harness/contracts/examples/lattice-v2/square-fermion.json) and its
[generated view](../../harness/contracts/examples/lattice-v2/square-fermion.md) combine complex nonuniform
hopping, frozen onsite disorder, and an exceptional pair. The
[honeycomb input](../../harness/contracts/examples/lattice-v2/honeycomb-fermion.json) and
[view](../../harness/contracts/examples/lattice-v2/honeycomb-fermion.md) instead use pattern-level amplitudes.
Both use exactly the geometry, operator, and term rules above. These are
coverage cases, not preferred scientific models.

## 5. Scalars, conditions, and frozen fields

JSON integers and finite decimals denote the written exact values; a decimal
is not a measurement-uncertainty model. Scalar expressions are single-key
objects. The closed vocabulary is:

| Expression | Definition |
|---|---|
| `rational: [p,q]` | Integer p, positive integer q; p/q |
| `complex: [a,b]` | Real a + i b |
| `add: [...]`, `multiply: [...]` | Scalar sum/product; empty means 0/1 |
| `sqrt: a`, `conjugate: a` | Nonnegative-real square root; complex conjugation |
| `phase_pi: a` | exp(i pi a), with rational a |
| `parameter: id` | Selected scalar in `instance.parameters`; parameter bindings themselves are constant expressions |
| `extent: axis`, `anchor: axis` | Finite shape component; current translated occurrence's anchor component |
| `position: [member,axis,lift]` | Cartesian component of that member, with lift `raw` or `representative` |
| `value: id` | Scalar value attached to the current pattern/record |
| `field: [id]` or `[id,member]` | Field lookup with the key type below |
| `equal: [a,b]`, `ge: [a,b]`, `gt: [a,b]` | Exact equality or real comparison, producing a Boolean |
| `not: condition`, `if: [condition,yes,no]` | Boolean negation; evaluate only the selected branch, after checking both branches' references and types |

Members, anchors and record values exist only inside a term's domain.
Record values themselves may reference parameters, not other records.
No expression string, imported function name, or arbitrary code is executed.
The lower-level state/occupation expression algebra is retained for experiments;
it does not enable occupation actions in the current model contract.

Optional `conditions` is a list of author-declared Boolean restrictions on
parameters/extents for a chosen family. It is not a computed physical verdict.
There is no automatic positive-U, translation-invariance, or finite-range rule.
Unsupported arithmetic or undecided exact comparisons fail explicitly; the
profile does not approximate them silently.

A top-level field declaration defines its key type:

| Declaration | Required table keys | Use in a term |
|---|---|---|
| `{"kind":"factor"}` | All finite factor keys | `[id,member]` uses the member's representative factor |
| `{"kind":"occurrence","domain":"bonds"}` | All retained occurrence keys in that domain | `[id]` uses the current occurrence |
| `{"kind":"pattern","domain":"bonds"}` | All declared pattern IDs | `[id]` uses the current pattern |

`instance.fields[id]` is a list of `{key,value}` entries covering exactly that
key set. Duplicate, missing, extra, or wrongly bound keys are errors. This
profile has no implicit broadcasting, array tiling, random generator, or
missing-value fallback. Uniform values can simply be scalar coefficients;
fixed row values do not need a separate field. Campaigns own ensemble sampling
and averaging; an instance fixes one actual realized H.

## 6. Boundary actions and numerical representations

Omitted `boundary` means identity transport on all cycles. A supplied entry
maps a local-space ID to one map per geometric axis; an empty list also means
identity. For finite local spaces each cycle is `{"unitary": matrix}` and
transports every local operator as `U O U^dagger`. U must be unitary and fix
fermion parity. The cycle **automorphisms** must commute; implementers may
commute up to a scalar phase. A supplied winding w applies the corresponding
integer powers, including negative powers. Boundary action is applied to each
operand before its ordered product is assembled.

The finite reference basis is the ordinary ordered product of local basis
indices, with graded actions as above. An explicit retained basis supplied to
`matrix` defines `J^dagger H J`; it neither establishes an invariant block nor
claims coverage of the ground space. Complete products act before restriction:
`Q b b^dagger Q` is generally different from `(Q b Q)(Q b^dagger Q)`. A backend
may use the latter shortcut only where equality is justified. This is an
operator-conversion obligation, not a required stability proof field.

## 7. Interpreter and numerical handoff

### First common interpretation profile

[The package](../../prototype/autotqft/lattice/__init__.py) exposes independent
`Geometry`/`expand_domain`/`resolve_domains`, `LocalSpace`/`resolve_spaces`, and `resolve_terms`
functions. `interpret(document)` composes them into one resolved model.
`load(path)` preserves written decimal values and rejects duplicate JSON keys
and nonfinite numeric literals. Use it instead of a float-rounding loader.
`interpret` snapshots the caller's document; treat the returned model and its
components as read-only and interpret a new input when changing parameters or
geometry. It does not share mutable input definitions with the caller.
There is no eigenproblem, phase classifier, theory-private import, or model
selector. The [operation guide](../guides/lattice-models.md#lattice-definition-interpretation)
gives commands for independent component inspection and the complete view.

The result exposes physical factors/positions, local spaces and assignment,
retained/omitted occurrences, exact SymPy scalar coefficients, ordered operator
placements with windings/adjoints, and source term/occurrence keys. `column(ket)`
returns the full exact finite-support action. `matrix(basis)` constructs the
explicit restriction for small conformance checks. `full_basis()` enumerates
the whole finite product. Unbounded local spaces are outside the active contract.
No automatic cap or state selection is used. These reference operations do
not replace a scalable sparse ED or MPO implementation.

The first executable profile does not include arbitrary user functions,
general nonrectangular quotients, coordinate-dependent boundary gluing,
continuous-time driving, non-orthonormal local bases, inter-factor boundary
permutations, or unbounded local occupation spaces. Unrestricted finite
coefficient tables and explicit support records remain available. Extend the
language when a concrete proposal needs an unsupported definition; do not add
an empty abstraction for every possible future method.

For a numerical consumer, carry the model/instance identity and these resolved
facts into its existing input. The consumer supplies its basis/order map,
sector choice, numerical precision, and requested measurements. It
checks construction against the reference action and reports any unsupported
feature. Ordinary finite ED need not request cuts, a point-group action, or S/T.
A modular route separately requires its regions, oriented cycles, microscopic
state transformations or deformation path and applicability evidence; operator
conjugation alone does not specify all state phases.

The [binary-cell handoff](../reports/lattice-ed-input-conformance-2026-09-07.md)
executes one actual hu worker using this information, without new model fields.
Its [probe](../../prototype/autotqft/lattice/hu_worker_conformance.py) is
claim-scoped: complete tiny matrices qualify the selected conversion, while
unsupported terms remain valid model definitions. The consumer's input, basis
map and Float64 conversion are derived artifacts. Its diagnostic matrix
observation has a distinct implementation identity from the original worker;
an equal sorted spectrum alone would miss some basis-mapping errors.

## 8. Validation and compatibility

### Foundation review against existing definitions

This format reuses the physical definitions in hu's lattice/local-space library
and the semantics of the repository's earlier assembly and compilation
contracts. It replaces the accumulating alternative field sketches with one
shared executable definition. The [consumer comparison](../reports/lattice-interpreter-consumer-review-2026-09-07.md)
identifies the actual hu/xiao revisions and TeNPy/QuSpin interfaces, what was
executed, and what remains source review. Historical conversion inputs and
dated reports keep their original bytes and narrower conclusions.

The [focused tests](../../prototype/autotqft/lattice/interpretation_test.py)
compare finite models against independent bit/tensor-product source actions,
including pairing, mixed local dimensions, winding, and finite projection.
Unbounded boson inputs with either sign of U are rejection controls; separate
lower-level occupation-algebra tests do not qualify those contract inputs. The
controls also exercise undefined references under zero/empty sums, record multiplicity, field coverage, and consistent ID renaming.
These tests qualify the enumerated cases, not all Hamiltonians or future
numerical backends.

The [v2 schema](../../harness/contracts/lattice-model.v2.schema.json) checks
grammar only. A schema-valid document can still have undefined references,
incomplete field coverage, incompatible dimensions or an invalid boundary
action. The interpreter is the authoritative mechanical check. Infinite-basis
actions additionally check domains at each evaluated state; successful input
validation is not a proof of totality or self-adjointness.

The existing [v1 schema](../../harness/contracts/lattice-model.v1.schema.json)
and its [validator](../../prototype/lattice_contracts.py) retain their original
structural role. V2 never interprets opaque v1 operator/selector strings. A
conversion must supply the missing mathematical definitions and check their
relation to the source; changing a version label is insufficient.

The interpreter also reads the explicitly named `lattice-model-candidate-1`
predecessor through the same physical rules, retaining that input format in
its output. Valid candidate inputs can become v2 by an explicit marker change
with source provenance retained. The v2 examples are such successors; older
source-bound inputs, views and reports remain unchanged. Undocumented
malformed inputs such as a string instead of a basis array are rejected.

Breaking physical or encoding changes require a new format version. Fixes
preserve the meaning of valid inputs or state the affected scope and require
reanalysis. A version marker does not establish formula fidelity, backend
conformance, or a category/TQFT realization. Automatic formula conversion and
further numerical adapters remain separate work.
