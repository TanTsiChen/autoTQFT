# Local actions, boundary maps and projection

**Audience:** contract authors, numerical consumers and reviewers  
**Status:** candidate definition fragments with a bounded mathematical review  
**Purpose:** connect existing local-space definitions and boundary encodings, and expose projection and state-phase requirements  
**Data:** [structured fragments](local-action-boundary-cases.json)  
**Owner:** [lattice contract draft](../lattice-model-contract-draft.md)

These fragments are not a new Hamiltonian, an accepted schema or an ED input.
They complement the common reference-cell/support example. The existing
square and honeycomb files retain their original bytes and checked scopes.
The [review report](../../reports/lattice-contract-semantic-closure-review-2026-09-07.md)
records actual checks and limitations; the following rules define this small
candidate vocabulary.

**On this page**

- [Source correspondence](#source-correspondence)
- [Candidate semantics](#candidate-semantics)
  - [Bases and scalar values](#bases-and-scalar-values)
  - [Basis actions and ordered operators](#basis-actions-and-ordered-operators)
  - [Boundary action and equivalent views](#boundary-action-and-equivalent-views)
  - [Representation and compound projection](#representation-and-compound-projection)
- [Generated review view](#generated-review-view)

## Source correspondence

The pinned fork is `liangdonghu/autoTQFT:hu/lattice-numerics-architecture` at
`f76c64bd20ecd3c07d985f71fd58b497d2cf600e`. The JSON binds exact source bytes
for its ordinary-boson definitions and square Bose-Hubbard example. The
one-, two- and three-component fragments preserve the normalized occupation
bases and ladder/number actions. Their complete spin and candidate-symmetry
libraries are outside this conversion. Source component labels are mapped
explicitly; their spellings do not choose an action.

> [!NOTE]
> The source repository `liangdonghu/autoTQFT` requires access from its owner.

The finite spinless space is a common view of the existing square and
honeycomb local matrices, with explicit operator/basis mappings in the JSON.
The square case defines its boundary through unitary matrices, while the
honeycomb case gives generator images. Both select identity operator
transport. Additional phase and qudit cases below are deliberate controls,
not changes to those source Hamiltonians.

## Candidate semantics

`example_format` selects exactly the vocabulary below. `scope`, `sources`,
`source_mapping` and `existing_example_bindings` carry review/source metadata;
they do not define operator actions. IDs of spaces, basis states, components,
operators, cycles and cases are opaque references. Missing declarations,
duplicate keys, unknown operations and cyclic operator definitions are errors.

### Bases and scalar values

All local bases here are orthonormal and all amplitudes dimensionless.
General units belong to the full model grammar; none are inferred from names.

| Input | Meaning |
|---|---|
| `basis.states` | A finite ordered list of distinct ket labels |
| `basis.occupation_tuples` | A nonempty ordered list of distinct component IDs; its exact states are all tuples of nonnegative integers of that length |
| `order: total_then_descending_lexicographic` | Order tuples by increasing total occupation, then descending lexicographic order in the declared component order; every tuple occurs exactly once |
| Integer | Exact real scalar; booleans are not integers in the type system |
| `rational: [p,q]` | Exact p/q with integer p and positive integer q |
| `complex: [a,b]` | a + i b, with real scalar operands |
| `add: [...]`, `multiply: [...]` | Finite scalar sum/product, with empty identities 0/1 |
| `sqrt: a` | The nonnegative real square root; a must be real and nonnegative on the evaluated branch |

The finite occupation span is the algebraic linear span of all occupation
kets, not a finite prefix of them. The example's `action_domain` identifies
that dense invariant domain for its ladder polynomials. It does not assert
essential self-adjointness of an arbitrary polynomial built from them.

### Basis actions and ordered operators

`basis_action` binds its `argument` to an exact input ket. Its `result` is a
finite list of `{state, amplitude}` transitions, or a conditional yielding
such a list. Equal output kets add their amplitudes; the empty list is zero.
Transitions with zero amplitude do not license invalid state expressions.

| Expression | Typed meaning |
|---|---|
| `variable: id` | Lexical reference to the action's bound state; no free variables |
| `occupation: [state, component_id]` | The integer at the declared component position of an occupation state |
| `shift: {state, component, by}` | Copy the state and add the signed integer `by` to that component; the evaluated result must remain in the exact basis |
| `equal: [a,b]` | Equality of two integers in the conditions used here |
| `if: [condition, yes, no]` | Boolean condition and two transition-list branches; evaluate only the selected branch, but type-check and resolve both |
| `operator: id` | Reference within the selected local space |
| `product: [A,...,B]` | Ordered operator composition A ... B; the rightmost operand acts first; an empty product is identity |
| `scale: [a,A]` | Scalar times operator |
| `adjoint: A` | Conjugate transpose in the finite-space portion of this fragment; infinite adjoints require a separately established domain/action relation |

An operator definition contains exactly one of `matrix`, `basis_action` or
`expression`. A matrix uses row-output/column-input order. The infinite
fragments use basis actions and derived products; they never generate a
finite matrix and call it the exact space. `fermion_parity` is an explicit
matrix for the finite fermion, or the identity action when `identity: true`.
Thus boson/qudit factors have trivial fermionic grading even when a separate
internal number parity could be defined.

For each component, the annihilator has zero output at occupation zero and
otherwise shifts down with amplitude sqrt(n). Its creation partner shifts up
with amplitude sqrt(n+1). The derived number operator is creation times
annihilation. Component labels and operator names are not consulted to infer
these rules; the expression contents supply them.

### Boundary action and equivalent views

A `boundary_case` selects a finite local space and a list of cycles with
explicit unitary matrices. A cycle defines `alpha(O) = U O U_dagger` on the
entire local matrix algebra. Check unitarity and the declared fermion parity;
this finite candidate uses parity-fixing implementers. Broader graded or
inter-factor actions require a separate complete definition.

For integer winding w, compose `alpha_k^w_k` in the declared cycle order,
using inverses for negative exponents. For the rectangular quotient assumed
by these fragments, require that the cycle automorphisms commute. Test this
on all matrix units E_ab. The matrices U themselves may commute up to scalar
phase: the qudit case with X and Z is an explicit example.

`comparison_generator_images`, when present, supplies a checked view for each
listed operator and cycle. It must agree with conjugation of that operator's
defining matrix/expression. This table is not an override of U. In particular,
a stored number-operator image must agree with the product of the transformed
creation and annihilation operators. An imported generator-map definition
needs its own checked extension before it can be promoted to this view.

The charge-twist control uses U = diag(1,i), hence alpha(a) = -i a and
alpha(d) = i d. The trivial controls connect the old example encodings. The
qudit control has XZ = -ZX but commuting conjugations. Finally, U and -U
give exactly the same conjugation for every operator, while their state
overlaps differ by a sign. This lost phase must be supplied or explicitly
treated as an ambiguity by an observation method that uses state overlaps.

### Representation and compound projection

A `representation_case` supplies distinct retained exact basis states in the
declared row order. If J includes these states in the exact space, its
represented compound action is `J_dagger O J`. The list selects a
representation and does not modify the local-space definition. Evaluate O
on the exact domain, including intermediate states outside the retained
list, before projecting the final result. Projection errors or convergence
are separate questions from constructing this matrix correctly.

For the supplied one-mode list (0,1,2), the compound `b0 d0` must yield
diag(1,2,3). Multiplying the two individually projected ladders yields
diag(1,2,0). Both finite matrices are Hermitian, so a Hermiticity check alone
does not catch that change to the defined action.

## Generated review view

The following view is generated from the JSON definitions. It displays all
local action formulas and boundary matrices in this fragment. It is a
derived inspection aid, not an independent source for checking the conversion.
In scalar matrix entries, `i` is the imaginary unit.

<!-- BEGIN GENERATED ACTION VIEW -->
Input SHA-256: `ba2d9aeca462dcf27b5c51152c53fb5b24594a2d30c4fe279d443d3d4a23ebef`.

| Space | Ordered basis | Fermion parity |
|---|---|---|
| `F` | `['v', 'f']` | `[[1, 0], [0, -1]]` |
| `Q` | `['u', 'v']` | `identity` |
| `B1` | `N_0^1 on ['p']; total then descending lexicographic` | `identity` |
| `B2` | `N_0^2 on ['p', 'm']; total then descending lexicographic` | `identity` |
| `B3` | `N_0^3 on ['p', 'z', 'm']; total then descending lexicographic` | `identity` |

| Space/operator | Complete definition |
|---|---|
| `F/a` | `[[0, 1], [0, 0]]` |
| `F/d` | `[[0, 0], [1, 0]]` |
| `F/n` | `(d * a)` |
| `F/I` | `[[1, 0], [0, 1]]` |
| `F/P` | `[[1, 0], [0, -1]]` |
| `Q/X` | `[[0, 1], [1, 0]]` |
| `Q/Z` | `[[1, 0], [0, -1]]` |
| `Q/I` | `[[1, 0], [0, 1]]` |
| `B1/b0` | `q -> if q[p] = 0: []; else [(q + (-1) e[p], sqrt(q[p]))]` |
| `B1/d0` | `q -> [(q + (1) e[p], sqrt((q[p] + 1)))]` |
| `B1/n0` | `(d0 * b0)` |
| `B2/b0` | `q -> if q[p] = 0: []; else [(q + (-1) e[p], sqrt(q[p]))]` |
| `B2/d0` | `q -> [(q + (1) e[p], sqrt((q[p] + 1)))]` |
| `B2/n0` | `(d0 * b0)` |
| `B2/b1` | `q -> if q[m] = 0: []; else [(q + (-1) e[m], sqrt(q[m]))]` |
| `B2/d1` | `q -> [(q + (1) e[m], sqrt((q[m] + 1)))]` |
| `B2/n1` | `(d1 * b1)` |
| `B3/b0` | `q -> if q[p] = 0: []; else [(q + (-1) e[p], sqrt(q[p]))]` |
| `B3/d0` | `q -> [(q + (1) e[p], sqrt((q[p] + 1)))]` |
| `B3/n0` | `(d0 * b0)` |
| `B3/b1` | `q -> if q[z] = 0: []; else [(q + (-1) e[z], sqrt(q[z]))]` |
| `B3/d1` | `q -> [(q + (1) e[z], sqrt((q[z] + 1)))]` |
| `B3/n1` | `(d1 * b1)` |
| `B3/b2` | `q -> if q[m] = 0: []; else [(q + (-1) e[m], sqrt(q[m]))]` |
| `B3/d2` | `q -> [(q + (1) e[m], sqrt((q[m] + 1)))]` |
| `B3/n2` | `(d2 * b2)` |

| Case | Space | Cycle | Unitary matrix |
|---|---|---|---|
| `trivial` | `F` | `c0` | `[[1, 0], [0, 1]]` |
| `trivial` | `F` | `c1` | `[[1, 0], [0, 1]]` |
| `charge_twist` | `F` | `c0` | `[[1, 0], [0, i]]` |
| `charge_twist` | `F` | `c1` | `[[1, 0], [0, 1]]` |
| `central_corner` | `Q` | `c0` | `[[0, 1], [1, 0]]` |
| `central_corner` | `Q` | `c1` | `[[1, 0], [0, -1]]` |

| Case | Retained basis | Compound expression |
|---|---|---|
| `occupation_cap_two` | `[[0], [1], [2]]` | `(b0 * d0)` |
<!-- END GENERATED ACTION VIEW -->
