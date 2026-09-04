# {Physical Hamiltonian family title}

**Audience:** human and AI model authors and consumers
**Status:** fillable draft template; an unfilled copy is incomplete
**Purpose:** author one physical family under the [contract draft](lattice-model-contract-draft.md)

Replace every placeholder. Keep every content section; explicitly state
absent or unresolved items. A complete example is a physical definition, not
a numerical result. Target expectations, selected finite instances, and study
plans are separately bound companions.

## 1. Identity and definition status

| Item | Definition |
|---|---|
| Family label | `{stable label}` |
| Contract revision | `{draft revision or accepted version}` |
| Author-declared definition status | `{complete or incomplete; unfilled means incomplete}` |
| Physical description | `{degrees of freedom, dimensionality, and interactions}` |

## 2. Definition dependencies

List every imported physical definition and data asset, its selected content,
and its immutable reference when frozen. Alternatively state that all physical
definitions are inline. Bibliographic context does not replace the definitions.
Missing referenced bytes must be listed in Section 8.

## 3. Geometry and legal instances

- Physical coordinates, basis positions, object IDs, incidence, and orientation:
  `{complete definition, including non-vertex degrees of freedom}`.
- Finite representative domain and allowed sizes/shapes: `{exact rule}`.
- Interaction supports and pre-quotient anchor/channel domains: `{ordered tuples}`.
- Small-size collisions/multiplicity: `{rule or excluded sizes}`.
- Allowed boundary choices: `{names whose complete action is in Section 5}`.

Do not identify distinct anchored edges or winding channels solely because
their endpoints coincide. If an implementation order is physically relevant,
such as a fermion mode order, define it below; other encodings may use checked
maps.

## 4. Hilbert space and operators

| Physical factors | Local space and ordered basis | Statistics | Complete actions, normalization, and adjoints |
|---|---|---|---|
| `{total assignment}` | `{finite dimension or exact infinite space}` | `{declared}` | `{closed definitions of every operator used}` |

- Tensor-product/graded/constrained construction: `{exact definition}`.
- Hard constraints versus finite-energy penalties: `{definition or none}`.
- Fermion mode and creation-product order: `{definition or not applicable}`.
- Representation approximations: `{not part of the physical definition; any different finite model must be identified explicitly}`.

## 5. Parameters and boundary rules

| Symbol | Meaning | Domain/restrictions | Units | Spatial/orientation dependence |
|---|---|---|---|---|
| `{symbol}` | `{meaning}` | `{all assumptions}` | `{unit}` | `{exact rule}` |

State every coordinate identification or open-boundary omission. For each
independent cycle give its full action on all affected generators, adjoints,
and derived operators. State the corner compatibility and reduction rule for
arbitrary positive/negative winding. No unspecified defaults are allowed.

## 6. Hamiltonian terms and Hermiticity

Write the full H as the sum of the following named contributions.

| Term ID | Coefficient | Exact anchor/channel domain | Ordered support and operator product | Reverse, multiplicity, boundary, and adjoint rule |
|---|---|---|---|---|
| `{term}` | `{defined scalar}` | `{complete finite rule}` | `{left-to-right product}` | `{exact counting and any once-only h.c.}` |

Define every function, tensor index/gauge, and operator used by the table.
Show term by term why H is Hermitian on the stated Hilbert space under the
declared parameter restrictions. State the action outside any preferred
low-energy or constrained subspace if those states belong to that space.

## 7. Nominated symmetries

| Candidate and complete action | Availability | Author's status and condition | Derivation/check status |
|---|---|---|---|
| `{candidate, or explicitly none}` | `{size/boundary domain}` | `{preserved/broken/conditional/unavailable/unresolved}` | `{evidence or missing check}` |

The status tokens in the draft are uppercase. The universe is precisely this
table; no claim about unnamed symmetries is implied. Numerical commuting-label
selection and coverage belong to the separate representation/run request.

## 8. Missing definitions

- Hamiltonian-defining missing items: `{None, or full list with status incomplete}`.
- Unresolved optional symmetry knowledge: `{None, or scoped list}`.

The author declaration does not certify that a consumer supports the model or
that its compiled action is correct. Supply finite instances and observation
requests through the separate handoff described in the draft.
