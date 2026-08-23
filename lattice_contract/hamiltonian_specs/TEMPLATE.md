# {Hamiltonian Title}

**Audience:** authors filling and reviewers checking this reusable template

**Status:** active

**Purpose:** provide the complete fillable structure for one Hamiltonian
Markdown specification

The three fields above describe `TEMPLATE.md` itself. In a generated
Hamiltonian, replace them with that document's own `Audience`, `Status`, and
`Purpose` header; keep those document fields separate from the Hamiltonian
metadata table below.

> Replace every `{...}` placeholder, remove all drafting instructions, and
> retain every section. A document with any unresolved Hamiltonian-defining
> placeholder must have status `incomplete`.

## Hamiltonian Metadata

| Field | Value |
|---|---|
| Hamiltonian ID | `{stable-id}` |
| Title | `{title}` |
| Description | `{short physical description without a phase claim}` |
| Specification status | `{complete or incomplete}` |
| Revision | `{date or revision identifier}` |

## Lattice Reference

- Lattice definition:
  `lattice_contract/lattices/{lattice-id}/lattice.md`
- Geometric candidate symmetries:
  `lattice_contract/lattices/{lattice-id}/symmetries.md`
- Selected named support classes: `{complete list}`

State how each selected support class is used. Do not redefine a cited class.

## Finite Geometry and Site Labels

Use canonical labels

\[
s=(i,j,\alpha),\qquad
\mathbf r(i,j,\alpha)
=i\mathbf a_1+j\mathbf a_2+\boldsymbol\tau_\alpha.
\]

- `Lx = {positive integer or declared parameter and restriction}`
- `Ly = {positive integer or declared parameter and restriction}`
- Representative cells:
  \(0\le i<L_x\), \(0\le j<L_y\)
- Basis-label set: `{labels in canonical order}`
- Finite-size restrictions: `{restrictions, including support degeneracies}`
- Adopted site or mode order: `{exact order, or not applicable with reason}`

List every coordinate identification in the Boundary Conditions section. If
the geometry is open, state exactly which out-of-domain supports are omitted.

## Local Hilbert Space

For each distinct local space, complete one row.

| Repository-relative definition | Assigned sites | Exact dimension | Ordered basis | Statistics |
|---|---|---:|---|---|
| `lattice_contract/local_hilbert_spaces/{path}.md` | `{all sites or exact subset}` | `{dimension}` | `{ordered basis}` | `{type}` |

List every operator used by `H`, its normalization, and its adjoint:

| Symbol | Meaning/action | Normalization | Adjoint |
|---|---|---|---|
| `{operator}` | `{definition inherited from the cited file}` | `{normalization}` | `{adjoint}` |

If the exact local space is an ordinary bosonic Fock space, state explicitly:

> The exact local Hilbert space is infinite-dimensional. `{No finite
> representation is declared / An optional representation cutoff is declared
> below}`. Any cutoff is not part of the exact Hamiltonian.

## Parameters

Define every symbol used by the Hamiltonian and boundary rules.

| Symbol | Meaning | Domain | Units | Uniformity and constraints |
|---|---|---|---|---|
| `{parameter}` | `{meaning}` | `{real or complex and range}` | `{units}` | `{uniform/support/orientation/position rule}` |

State the chosen energy unit, if any: `{energy-unit convention}`.

## Boundary Conditions

### Coordinate identifications

For each identified cycle, write the exact relation. For example, replace or
remove the following only when the geometry requires another rule:

\[
(i,j,\alpha)\sim(i+L_x,j,\alpha),
\qquad
(i,j,\alpha)\sim(i,j+L_y,\alpha).
\]

### Operator transformations

Give the action of each independent boundary identification on every affected
local-operator generator and adjoint. Do not list only one component of a spin
twist.

| Cycle | Generator | Transformation |
|---|---|---|
| `{x or first cycle}` | `{operator}` | `{complete equation}` |
| `{y or second cycle}` | `{operator}` | `{complete equation}` |

State the induced action on number operators or other derived operators, the
corner/path-consistency rule, and how out-of-domain endpoints are reduced
before their operator transformation is applied.

## Hamiltonian

Write the full decomposition

\[
H=\sum_a H_a.
\]

### Term 1: {stable term name}

\[
H_1={complete mathematical expression}.
\]

| Required item | Definition |
|---|---|
| Coefficient | `{defined parameter or fixed value}` |
| Cited support class | `{exact name}` |
| Exact summation domain | `{anchors, basis labels, displacements, boundary reduction}` |
| Operator product order | `{left-to-right order}` |
| Direction | `{directed or undirected}` |
| Reverse support rule | `{included independently, excluded, or not applicable}` |
| Counting rule | `{why every intended support is counted the stated number of times}` |
| Hermitian-conjugate rule | `{absent, explicit, or generated exactly once}` |
| Orientation/phase rule | `{exact rule or not applicable}` |

### Term 2: {stable term name}

Repeat the complete term table for every additional term. Delete this heading
only when there is no second term.

## Hermiticity

For every term, calculate or explain its adjoint and show why

\[
H^\dagger=H.
\]

Name every coefficient restriction used in this conclusion.

## Candidate Symmetries

### Geometric candidates

List every candidate from the cited lattice symmetry file, including its
finite-size and boundary applicability.

### Internal candidates

List every candidate from every cited local-space file and give its action on
the operators used by `H`.

### Additional defined candidates

Define any antiunitary or composite candidate completely. Write `None.` if no
additional candidate is introduced.

## Preserved, Broken, and Conditional Symmetries

Use exactly one allowed status per candidate: `PRESERVED`, `BROKEN`,
`CONDITIONAL`, `NOT_AVAILABLE`, or `UNRESOLVED`.

| Candidate | Availability on this finite boundary | Term-by-term result | Status | Condition or breaking witness |
|---|---|---|---|---|
| `{stable name}` | `{available or exact obstruction}` | `{H_1: ...; H_2: ...}` | `{allowed status}` | `{proof condition, named breaking term, or reason}` |

Include one row for every geometric, internal, antiunitary, and composite
candidate named above. Do not replace the table with "all other symmetries are
broken."

## Full Exact Symmetry Set

At the declared parameter values, the exact symmetry set established by the
candidate analysis is `{generators and group/conserved-charge structure}`.

- Generator relations and semidirect actions: `{relations}`
- Conserved quantities: `{complete established list}`
- Antiunitary elements: `{list or none}`
- Conditional enhancements excluded from the guaranteed set:
  `{conditions and enhanced groups, or none}`
- Scope of fullness: `{explicit candidate universe checked}`

## Maximum Commuting Set for Numerical Sectorization

Selected mutually commuting independent labels:

\[
\{{Q_1,Q_2,\ldots}\}.
\]

Show pairwise commutation, identify redundant conserved quantities, and
explain why each remaining exact symmetry cannot be added. State one of:

- `maximum by cardinality among the checked independent candidates`;
- `maximal by inclusion among the checked independent candidates`; or
- `a justified commuting subset; maximality was not established`.

## Convention Summary

| Convention | Resolved definition |
|---|---|
| Site label and representative domain | `{definition}` |
| Basis/component order | `{definition}` |
| Local operator normalization | `{definition}` |
| Global fermion order | `{definition or not applicable}` |
| Support orientation | `{definition}` |
| Boundary phases/twists | `{definition}` |
| Hermitian-conjugate convention | `{definition}` |
| Counting convention | `{definition}` |
| Full preserved symmetry set | `{definition}` |
| Commuting sector labels | `{definition}` |

## Missing or Unresolved Definitions

Hamiltonian-defining missing or unresolved items:
`{None. / complete list with the specification marked incomplete}`

Explicitly scoped unresolved symmetry classifications:
`{None. / candidate names and exact reasons}`

Do not leave a missing lattice, support, local space, operator, coefficient,
boundary transformation, or summation rule in a document marked `complete`.
An `UNRESOLVED` symmetry row may remain when `H` itself is fully defined and
the limitation is stated exactly.
