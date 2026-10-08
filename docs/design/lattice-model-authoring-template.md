# Lattice model authoring worksheet

**Audience:** human and AI proposal authors and reviewers
**Status:** authoring guide for the executable [v2 contract](lattice-model-contract-draft.md)
**Purpose:** convert a formula and its definitions into a small, inspectable input

Start from a complete example rather than filling a second mandatory contract:
[square fermion](../../harness/contracts/examples/lattice-v2/square-fermion.json),
[honeycomb fermion](../../harness/contracts/examples/lattice-v2/honeycomb-fermion.json), or
[ordinary boson](../../harness/contracts/examples/lattice-v2/ordinary-boson.json). Their adjacent Markdown
files are generated views. This worksheet records conversion decisions; it is
not another executable source of H. Use `format: "lattice-model@v2"` and the
[machine-readable grammar](../../harness/contracts/lattice-model.v2.schema.json).
Do not translate opaque predecessor strings by guessing a model name.

## 1. Resolve the source

| Question | Record during conversion |
|---|---|
| Which formula is being encoded? | Source/revision and the selected term definitions |
| Which facts are missing? | Undefined operators, sums, coefficients, phases, or boundaries; resolve them before interpretation |
| Which conventions change? | Basis/coordinate maps, arrow directions, source normalizations, counting, and scalar approximations |
| What is only a scientific hypothesis? | Target category and construction rationale, retained outside the operator definition |

A model name or a support nickname cannot fill a missing definition. Review
[mechanical conversion](lattice-model-contract-draft.md#mechanical-definition-and-formula-conversion)
against the existing hu geometry/local-space sources and prior examples.

## 2. Define factors and local actions

| Input | Smallest sufficient content |
|---|---|
| `units` | One energy and one length reference unit |
| `lattice` | Reference vectors and ordered basis factors with positions |
| `instance` | Shape, explicit periodic/open axes, selected parameter values |
| `local_spaces` | Ordered orthonormal states and complete matrices, or exact occupation actions; derived operators when useful |
| `assignment` | One space per physical factor, compactly by basis ID when possible |
| `reference_order` | Use the documented default or give the intended cell/basis order |
| `boundary` | Only needed for nonidentity cycle actions |

For fermions, define onsite basis phases/internal operator signs and local
parity. Global JW signs follow from the reference order and parity, not an
operator nickname. Distinguish physical order from the consumer's bit/MPS
order. Multiple co-located factors are legal; coordinates do not identify them.
An ordinary boson occupation basis has no numerical cutoff. Stability and
self-adjointness evidence are not required fields in this worksheet.

## 3. Translate each sum

| Formula component | Structured binding |
|---|---|
| Summation domain | Member roles plus translated pattern rows, or explicit records |
| Translated domain | All reference cells by default, or an explicit anchor list |
| Finite boundary | Retained representatives and winding; omit full outside supports or require presence |
| Coefficient | Constant/parameter expression, entry `values`, or a field when spatial variation requires it |
| Operator product | Ordered `[space, operator, member]` triples |
| Hermitian conjugate | `hc: true` adds the entire conjugate once; otherwise write contributions explicitly |
| Additional interaction | Another term/domain using the same rules, regardless of distance or body order |

Patterns need no translation symmetry of H. A nonuniform coefficient and an
isolated distant bond do not require different coupling classes. Preserve
quotient multiplicities and repeated operands. A reordered/reanchored support
needs the corresponding coefficient transport. Additions do not replace
existing terms merely because they share endpoints.

Use a scalar or entry value before introducing a field. When a field is needed,
choose `factor`, `occurrence`, or `pattern` keys and provide the complete table
in `instance.fields`. Record one frozen disorder realization there; sampling
and averaging belong to a campaign. Do not infer array broadcasting or random
values from names.

## 4. Inspect the converted result

Run the [component and unified commands](../INSTALL_AND_OPERATE.md#lattice-definition-interpretation).
The generated view exposes the interpretation of the actual input. Check the
local basis, complete pattern table, operand order, coefficient/field binding,
boundary transport, and contribution counts against the source.
Use `model INPUT --render --resolved` when inspecting quotient collisions,
exceptional records, winding, or the expanded adjoints. For a complete example,
see the [square authoring acceptance](lattice-model-v2-release.md#concrete-authoring-acceptance-square-fermion).

Use a small independent action calculation where a sign, normalization,
boundary collision, fermion reordering, or projection could change H. Select
parameters that expose the issue; a zero coupling can hide a conversion error.
A physical Hermiticity check may be useful here without being a mandatory
proof envelope in the model language. Parser success alone does not establish
formula fidelity or a low-energy TQFT.

## 5. State the physical research conditions

Alongside H, explicitly state any fixed particle number, filling, component
population, magnetization or parity defining the problem. Use the small
[physical-condition input](numerical-input.md#physical-research-conditions),
referencing actual local operators and exact expressions. Supply `charges: []`
for no imposed restriction. An omitted declaration is unspecified; an N
parameter, model name or initial state cannot replace it. Hosted `propose`
accepts a `physical_conditions` JSON draft/resource; direct `prepare_proposal`
accepts its structured value. Conditions stay with the selected candidate.

For example, if `F.n` is the actual declared number operator,
`{"charges":[{"sum":{"F":"n"},"value":{"multiply":[{"rational":[1,3]},{"extent":0},{"extent":1}]}}]}`
fixes particles per cell, not per site, at one third on a rectangular instance.
The sum covers factors assigned F; unlisted spaces contribute zero. Several
entries impose simultaneous charges. A constant `value` fixes total number;
`modulus: 2` on an integer occupation sum selects parity. The current profile
supports finite rational diagonal local charges; arbitrary names carry no physics.

Numerical research selects compatible instances and computational blocks,
representation, methods and precision within that physical question. The
consumer checks conservation before sector restriction; it must not silently
replace H by P H P. Coverage, cutoff convergence, Hermiticity and stability are
scientific checks, not acceptance granted by an author's declaration. An
incompatible trial size is not a rejection of the proposed phase. A changed
physical restriction is an explicit research revision, even when H is unchanged.

Only an observation that uses regions, cycles, state transformations or paths
needs their definitions. Reuse the existing
[observation bindings](lattice-contract-consumer-requirements.md#binding-an-observation-to-a-physical-model).
The expected category never supplies missing Hamiltonian terms, a ground-state
count, a vacuum choice, or a favorable observation branch.
