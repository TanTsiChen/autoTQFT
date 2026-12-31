# Lattice model authoring worksheet

**Audience:** human and AI proposal authors and reviewers
**Status:** authoring guide for the executable [v2 contract](lattice-model-contract-draft.md)
**Purpose:** convert a formula and its definitions into a small, inspectable input

Start from a complete example rather than filling a second mandatory contract:
[square fermion](../../harness/contracts/examples/lattice-v2/square-fermion.json),
[honeycomb fermion](../../harness/contracts/examples/lattice-v2/honeycomb-fermion.json), or
[edge qubits](../../harness/contracts/examples/lattice-v2/edge-qubits.json). Their adjacent Markdown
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
| `local_spaces` | Explicitly finite physical orthonormal states and complete matrices; derived operators when useful |
| `assignment` | One space per physical factor, compactly by basis ID when possible |
| `reference_order` | Use the documented default or give the intended cell/basis order |
| `boundary` | Only needed for nonidentity cycle actions |

For fermions, define onsite basis phases/internal operator signs and local
parity. Global JW signs follow from the reference order and parity, not an
operator nickname. Distinguish physical order from the consumer's bit/MPS
order. Multiple co-located factors are legal; coordinates do not identify them.
General canonical bosons with unbounded occupation are currently unsupported.
Do not substitute a numerical occupation cutoff or drop a particle-number
condition to make such a proposal pass. Hard-core and physically constrained
finite-occupation models retain their explicit physical meaning. Numerical
representation and cutoff qualification must be established before extending
this contract.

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

Run the [component and unified commands](../guides/lattice-models.md#lattice-definition-interpretation).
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

## 5. Declare the physical question separately from numerical choices

Declare physical filling, number, component populations, magnetization or parity
alongside H using the [physical-condition definition](lattice-physical-conditions.md).
The `propose` tool accepts its JSON draft/resource through `physical_conditions`.
Reference the actual local operators and exact expressions; no identifier or
initial state supplies implicit physics. The declaration follows the candidate
through retained reads and recovery. Numerical research resolves it at each
chosen size and checks conservation before selecting a block. `charges: []`
means no imposed restriction; omission means unspecified scope.

A numerical consumer selects a full basis or verified invariant sector, backend
order, resources and measurements. Exact sector invariance, coverage, Hermiticity
and stability retain their scientific checks. An explicit finite physical
space is not evidence for an unbounded parent; the latter requires a separately
qualified numerical treatment before contract support can be enabled.

Only an observation that uses regions, cycles, state transformations or paths
needs their definitions. Reuse the existing
[observation bindings](lattice-contract-consumer-requirements.md#binding-an-observation-to-a-physical-model).
The expected category never supplies missing Hamiltonian terms, a ground-state
count, a vacuum choice, or a favorable observation branch.
