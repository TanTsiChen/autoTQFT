# Connected square lattice and coupling definition

**Audience:** human and AI authors, numerical consumers, and reviewers  
**Status:** candidate finite table form; no accepted schema or installed consumer  
**Purpose:** inspect lattice, physical factors, local operators and coefficients in one connected input  
**Data:** [structured example](square-lattice-coupling-definition.json)  
**Owner:** [joint interface candidate](../lattice-model-contract-draft.md#joint-lattice-factor-and-coupling-interface-candidate)

**On this page**

- [Source definition and changes](#source-definition-and-changes)
- [Literal subset](#literal-subset)
  - [Scalars and references](#scalars-and-references)
  - [Geometry and physical factors](#geometry-and-physical-factors)
  - [Lifted occurrences and boundary actions](#lifted-occurrences-and-boundary-actions)
  - [Terms and validation](#terms-and-validation)
- [What this example resolves and leaves open](#what-this-example-resolves-and-leaves-open)
- [Derived binding view](#derived-binding-view)

This example exercises data bindings before choosing a compact family
language. It does not require AI proposals to list all finite-size terms,
and it is not an ED implementation or a TQFT candidate. The source is a stated
variation of the existing [square spinless family](spinless-fermion-family.md)
and the contract's three-block example. It is not a transcription of hu's
honeycomb Hamiltonian. The
[package review](../../reports/lattice-coupling-package-design-review-2026-09-05.md)
explains the external design comparisons.

## Source definition and changes

Take the six sites `(x,y)` with `0 <= x < 3`, `0 <= y < 2`, at those positions
in lattice-spacing units. Identify translations `(3,0)` and `(0,2)`. Assign
one spinless fermion factor per site. All local bases are ordered
`(|0>, |1>)`, orthonormal, with `|1> = c_dag |0>` and matrices

```text
c = [[0,1],[0,0]], c_dag = [[0,0],[1,0]], n = [[0,0],[0,1]],
P = [[1,0],[0,-1]].
```

The full Fock basis uses increasing `ell = x + 3*y`; an odd operator on factor
ell has a prefix product of parities on all earlier factors. Both boundary
cycle actions are the identity on the local operator algebra. Physical site
IDs, factor IDs and their reference ordering are explicit separate data.

Let D contain one directed step from each representative site for each
displacement `(1,0)` and `(0,1)`. Retain the raw endpoint or equivalent winding;
both vertical channels on a circumference-two pair contribute. Let E contain
just the pair `((0,0),(2,1))`, with both endpoints in their displayed lifts.
The complete Hamiltonian is

```math
H=-\sum_{b\in D}\left(\tau_b c^\dagger_{u_b}c_{v_b}
   +\overline{\tau_b}c^\dagger_{v_b}c_{u_b}\right)
 +\sum_r(\mu+W\xi_r)n_r
 +\sum_{p\in E}g_p n_{u_p}n_{v_p}.
```

Here `tau` is an arbitrary complex field on D, `xi` a real field on the
physical factors, and `g` a real field on E. `mu`, `W`, `tau` and `g` have
energy unit E0; `xi` is dimensionless. The JSON fixes geometry and supports
but allows these coefficients to vary. The selected instance uses

```math
\begin{aligned}
\tau_{(x,y),(1,0)}/E_0&=1+x/5+y/7+i(1+x+2y)/13,\\
\tau_{(x,y),(0,1)}/E_0&=2+x/11+y/17+i(2+2x+y)/19,\\
\mu/E_0&=1/5,\quad W/E_0=2/3,\quad g/E_0=3/7,\\
(\xi_{(0,0)},\xi_{(1,0)},\xi_{(2,0)},\xi_{(0,1)},\xi_{(1,1)},\xi_{(2,1)})
 &=(-1/2,1/3,-1/5,2/5,-1/7,1/11).
\end{aligned}
```

These expressions are an independent source for checking the literal tables.
The interpreter does not obtain coefficients from this prose or from the
spelling of a bond ID. The fixed field is an example of a retained realization;
no stochastic law is asserted. Compared with the earlier square family, the
hopping varies, the onsite sign/form is explicitly changed, and its uniform
nearest-step density term is replaced by E. These changes appear in the JSON
source map. No translation symmetry is assumed from the geometry.

## Literal subset

The candidate format marker selects the following finite mathematical
operations and record meanings. It is not a model-name dispatch rule. All
model-defined identifiers, including `F`, `c`, `hopping`, member names and
field names, are references to declarations. Consistent renaming preserves
the operator. The versioned consumer for this subset remains to be selected;
the bounded disposable review does not register it as an accepted format.

### Scalars and references

An integer denotes an exact dimensionless scalar. `{"rational":[p,q]}` is
the exact number p/q for integer p and positive integer q.
`{"complex":[a,b]}` denotes a + i*b, with real exact scalar literals a,b.
Floating literals and free-text mathematical expressions are outside this
subset. Matrix entries use these literals. Parameter and field definitions
attach units to their numerical values.

`unit_definitions` declares one reference energy unit and one reference length
unit for this subset, each through its `dimension` field. `E0` and `a` are
opaque IDs for those declarations; their spelling supplies no dimension.
Scalar inputs here use the declared energy unit or the reserved dimensionless
unit `1`. Coordinate inputs use the declared length unit. Multiple unit scales
and conversions need further definitions and are outside this small subset.

The parameter map declares each value type and unit. Its instance supplies
exactly those values. A field's `key_domain` is either an explicit list
`{"factors":[...]}` of distinct declared factor IDs or
`{"occurrences":domain_id}`, meaning all record keys of that domain, with
the domain ID part of their type. Its instance table must have exactly that
key set and values of the declared type. There is no implicit zero, tiling,
resampling or ordering-based lookup.

The scalar-expression constructors used here are:

| Constructor | Exact interpretation |
|---|---|
| `{"parameter":id}` | The selected value of the declared parameter |
| `{"field":id,"key":key_expression}` | Look up the declared field at the resulting typed physical key |
| `{"occurrence_key":binder}` | The key of the record in the binder's specified domain |
| `{"member_factor":[binder,slot]}` | The physical factor ID in that declared member of the bound record |
| `{"negate":expression}` | Arithmetic negation |
| `{"sum":[expressions...]}` | Arithmetic sum of compatible scalar quantities |
| `{"product":[expressions...]}` | Scalar multiplication, multiplying units as well as values |

The two key constructors occur only in field-key positions. Parameter, field,
domain, member and binder namespaces are checked; a matching string in the
wrong namespace is not sufficient. This subset uses nonempty scalar lists;
each term coefficient must have energy units. Unknown constructors, malformed
records and extra defining fields are errors for an interpreter claiming this
subset, rather than instructions to an LLM to fill in a meaning.

### Geometry and physical factors

`lattice.sites` is the complete finite geometric site map. Each key identifies
one site; `position` gives its coordinates relative to the declared origin and
axes, in `length_unit`. The axes are a linearly independent frame in the
declared spatial dimension. No quantum factor or neighbor relation is implied
by a site. `period_vectors` lists the independent translation identifications
in the same coordinates. An empty list describes no such identification.
All coordinate components are real. In Cartesian length-unit components the
position is `origin + sum(position[a] * axes[a])`; apply the same linear frame
map to a winding displacement, without adding the origin again.

`hilbert.factors` is the complete physical factor map. Each factor references
a declared site and one local space; several distinct factors may share a
site. This example uses site placement directly, while the general contract
also permits the reviewed carrier/slot form. Geometry IDs and factor IDs
cannot be substituted for each other without the explicit map.

Each local space has an ordered finite basis, the identity inner-product
matrix in this subset, a Hermitian parity involution P, and complete operator
matrices in row-output/column-input convention. Operator degree p is 0 or 1
and must satisfy `P O P = (-1)^p O`. Ordinary boson/qudit factors use P=I and
degree zero for fermionic grading. Ordinary infinite-dimensional bosons need
the broader contract's action/domain definitions; they are not represented
by silently truncating this finite example.

`hilbert.assembly.operation = graded_tensor_product` takes exactly the
declared factors in `factor_order`, each once, with the full product basis.
For a homogeneous local operator O of degree p on factor j, its fixed
mathematical operation is

```math
\iota_j(O)=\left(\bigotimes_{k<j}P_k^p\right)\otimes O
              \otimes\left(\bigotimes_{k>j}I_k\right).
```

This is a formal operation for any compatible local matrices, not a rule
selected by the identifier `F` or `c`. Internal local signs are already in
those matrices. No implementation basis order is specified here.

### Lifted occurrences and boundary actions

Each domain declares `member_slots` and its complete list of records. A record
has a unique key within that domain and exactly the declared members. Each
member is `{factor, winding}`, with an existing factor and one integer winding
per period vector. Its representative placement comes from that factor; its
lifted position is the representative coordinate plus the sum of winding
times period vectors. Zero, negative and repeated windings have that same
meaning. Different occurrence keys are never merged by endpoint equality.

For period generator a and local space S, `boundary.cycle_actions[a][S]`
supplies a parity-preserving unitary U. Every local space and cycle is covered;
cycle unitaries commute in this subset. The local operator at winding w is
transported to its representative by `O -> U(w) O U(w)^dagger`, where
`U(w) = product_a U_a^w_a`. This defines negative winding, adjoints and corner
composition. The JSON gives explicit identity matrices for both cycles.
More general factor permutations, gauge data or boundary identifications
require their own defined actions under the owning contract.

Domain membership supplies factor roles and lifts, not implicit interactions
or an operator order. The coefficient expression supplies its own field-key
map. In this instance `tau` uses a domain occurrence key, whereas `xi` uses
the onsite member's factor ID. Neither uses the record's array position.

### Terms and validation

Each block binds one record of its declared domain at a time. A local operator
expression has `local`, `space` and `at: {member: [binder,slot]}` fields. Resolve
the named matrix in the named local space, check that the member's factor is
assigned that space, apply its boundary transport, and then apply the graded
embedding. The `product` constructor composes a nonempty list in written
left-to-right order; action on a ket is rightmost first. Members can recur.
This small subset encodes products of local operators; it is not a restriction
of the general contract to two-site products or to this representation.

Let A be the coefficient times this operator expression for one record.
`adjoint: none` contributes A; `adjoint: add_once` contributes A + A^dagger,
conjugating the whole coefficient and reversing/adjointing the product with
the same fixed field values. Sum all records and all blocks arithmetically.
No implicit half factors, deduplication, replacement or coefficient defaults
are allowed. The complete H must be Hermitian and fermion-even; those are
checks on the resulting definition, not meanings supplied by a block name.

Validate the declaration graph and expression bodies before evaluating or
discarding any terms. This includes undefined operators at zero strength and
undefined members in an empty domain. Then validate the finite references,
field coverage/types/units, total assignment, local parity, lift dimensions,
boundary unitaries and compatibility of every actual operand. An empty domain
does not supply positive evidence about operand compatibility at other sizes.

## What this example resolves and leaves open

The input provides all six placements and factor assignments, local matrices,
the reference embedding, 12 hopping occurrences, six onsite occurrences and
one exceptional pair. These produce 31 contributions before algebraic
combination. No neighbor nickname, coordinate-construction shorthand or
support-row-based coefficient convention is needed to reconstruct this H.

The general contract still needs a selected compact family syntax and an owned,
qualified interpreter. In particular, this literal input does not qualify
regular/irregular family generators, general coefficient functions, arbitrary
boundary automorphisms, infinite-boson representations or multi-factor action
encodings. The [honeycomb example](honeycomb-fermion-conversion.md) remains a
complementary compact-support review. A future compact expression must supply
the same binding information without relying on the formula's display names.

## Derived binding view

The following view is generated from the JSON by the disposable review
walker. It is a derived inspection aid, not a second physical definition.

<!-- BEGIN GENERATED BINDINGS -->

Source JSON SHA-256: `325e4d26669b8f4248b73e5f9781f5c235a2c77e2c519295051f49ebbc4d78e5`.

| Factor | Geometry site | Position | Local space | Reference index |
|---|---|---|---|---|
| f0 | s0 | [0, 0] | F | 0 |
| f1 | s1 | [1, 0] | F | 1 |
| f2 | s2 | [2, 0] | F | 2 |
| f3 | s3 | [0, 1] | F | 3 |
| f4 | s4 | [1, 1] | F | 4 |
| f5 | s5 | [2, 1] | F | 5 |

| Local space | Operator | Matrix | Fermion degree |
|---|---|---|---|
| F | c | [[0, 1], [0, 0]] | 1 |
| F | c_dag | [[0, 0], [1, 0]] | 1 |
| F | n | [[0, 0], [0, 1]] | 0 |

| Term | Bound domain | Coefficient expression | Ordered operator | Adjoint |
|---|---|---|---|---|
| hop | b in hopping | `-(tau[key(b)])` | `F.c_dag(b.from) * F.c(b.to)` | add_once |
| onsite_energy | r in onsite | `(mu + (W * xi[factor(r.site)]))` | `F.n(r.site)` | none |
| extra_density | p in exceptional | `g[key(p)]` | `F.n(p.from) * F.n(p.to)` | none |

`key(b)` denotes the bound record key; `factor(r.site)` follows the declared
member to its physical factor. These are rendered forms of the typed key
constructors above. In scalar values, i is the imaginary unit.

All domain records follow. Positions after the arrow are lifted positions;
windings and factor IDs are retained even when endpoint sets coincide.
Coefficients are evaluated before the block's adjoint addition, in E0.

| Domain / record | Members: factor, winding, lifted position | Coefficient |
|---|---|---|
| hopping / b0 | from: f0, w=[0, 0] -> [0, 0]; to: f1, w=[0, 0] -> [1, 0] | -1 - i/13 |
| hopping / b1 | from: f0, w=[0, 0] -> [0, 0]; to: f3, w=[0, 0] -> [0, 1] | -2 - 2*i/19 |
| hopping / b2 | from: f1, w=[0, 0] -> [1, 0]; to: f2, w=[0, 0] -> [2, 0] | -6/5 - 2*i/13 |
| hopping / b3 | from: f1, w=[0, 0] -> [1, 0]; to: f4, w=[0, 0] -> [1, 1] | -23/11 - 4*i/19 |
| hopping / b4 | from: f2, w=[0, 0] -> [2, 0]; to: f0, w=[1, 0] -> [3, 0] | -7/5 - 3*i/13 |
| hopping / b5 | from: f2, w=[0, 0] -> [2, 0]; to: f5, w=[0, 0] -> [2, 1] | -24/11 - 6*i/19 |
| hopping / b6 | from: f3, w=[0, 0] -> [0, 1]; to: f4, w=[0, 0] -> [1, 1] | -8/7 - 3*i/13 |
| hopping / b7 | from: f3, w=[0, 0] -> [0, 1]; to: f0, w=[0, 1] -> [0, 2] | -35/17 - 3*i/19 |
| hopping / b8 | from: f4, w=[0, 0] -> [1, 1]; to: f5, w=[0, 0] -> [2, 1] | -47/35 - 4*i/13 |
| hopping / b9 | from: f4, w=[0, 0] -> [1, 1]; to: f1, w=[0, 1] -> [1, 2] | -402/187 - 5*i/19 |
| hopping / b10 | from: f5, w=[0, 0] -> [2, 1]; to: f3, w=[1, 0] -> [3, 1] | -54/35 - 5*i/13 |
| hopping / b11 | from: f5, w=[0, 0] -> [2, 1]; to: f2, w=[0, 1] -> [2, 2] | -419/187 - 7*i/19 |
| onsite / o0 | site: f0, w=[0, 0] -> [0, 0] | -2/15 |
| onsite / o1 | site: f1, w=[0, 0] -> [1, 0] | 19/45 |
| onsite / o2 | site: f2, w=[0, 0] -> [2, 0] | 1/15 |
| onsite / o3 | site: f3, w=[0, 0] -> [0, 1] | 7/15 |
| onsite / o4 | site: f4, w=[0, 0] -> [1, 1] | 11/105 |
| onsite / o5 | site: f5, w=[0, 0] -> [2, 1] | 43/165 |
| exceptional / p0 | from: f0, w=[0, 0] -> [0, 0]; to: f5, w=[0, 0] -> [2, 1] | 3/7 |

<!-- END GENERATED BINDINGS -->
