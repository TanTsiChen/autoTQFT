# Honeycomb fermion contract conversion review

**Audience:** human and AI contract designers, model authors and reviewers
**Status:** candidate physical data; mechanical interpretation is incomplete
**Purpose:** compare a source formula, its structured candidate and review view, including unresolved interpretation dependencies

<details>
<summary><strong>Contents</strong></summary>

- [Source formula and conventions](#source-formula-and-conventions)
- [Mechanical term and source correspondence](#mechanical-term-and-source-correspondence)
  - [Domain used by this term](#domain-used-by-this-term)
  - [Referencing the domain in H](#referencing-the-domain-in-h)
- [Candidate encoding](#candidate-encoding)
- [Finite-record expression grammar](#finite-record-expression-grammar)
  - [Types, inputs and functions](#types-inputs-and-functions)
  - [Expressions and evaluation](#expressions-and-evaluation)
  - [The source construction and its consumer boundary](#the-source-construction-and-its-consumer-boundary)
- [Name-independence audit](#name-independence-audit)
- [Choices exposed for joint review](#choices-exposed-for-joint-review)
- [Generated review view](#generated-review-view)
  - [Geometry, local space and reference assembly](#geometry-local-space-and-reference-assembly)
  - [Constructive support definitions](#constructive-support-definitions)
  - [Parameters, support rows and coefficients](#parameters-support-rows-and-coefficients)
  - [Reconstructed Hamiltonian](#reconstructed-hamiltonian)
  - [Selected finite instance](#selected-finite-instance)
  - [Retained symmetry claims](#retained-symmetry-claims)
- [Checks performed](#checks-performed)

</details>

The [structured candidate](honeycomb-fermion-conversion.json) records the
physical family and a separate review instance. Its support domains now use
explicit typed constructions, with a [name-independence audit](#name-independence-audit).
The rest of the physical encoding is still incomplete for generic automatic
handoff. This document defines the candidate support language, identifies the
remaining interpretation gaps, records source correspondence and displays a
view generated from those bytes. It applies the
[contract's conversion criteria](../lattice-model-contract-draft.md#mechanical-definition-and-formula-conversion)
to an existing model; it does not introduce a new scientific framework or
register a successor to `lattice-model@v1`.

The model comes from hu's
[honeycomb spinless-fermion example](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/hamiltonian_specs/examples/honeycomb_spinless_fermion.md),
at the inspected commit `f76c64bd20ecd3c07d985f71fd58b497d2cf600e`.
The JSON records hashes for that file, the
[honeycomb geometry](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/lattices/honeycomb/lattice.md),
[local fermion space](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/local_hilbert_spaces/fermions/spinless_fermion.md)
and geometric symmetry source. All data defining H in this example are
inline; source links document origin rather than supply missing semantics.

> [!NOTE]
> The source repository `liangdonghu/autoTQFT` requires access from its owner.

Read the [source formula](#source-formula-and-conventions), the
[mechanical term](#mechanical-term-and-source-correspondence), then the
[generated view](#generated-review-view). The concrete choices to inspect are
named operand roles, coefficient lookup by support-row ID, and explicit
adjoint completion. The [encoding](#candidate-encoding) defines their meaning;
none of these spellings is a released interface.

## Source formula and conventions

Write $x=(i,j)$, $`A_x=(i,j,A)`$, $`B_x=(i,j,B)`$, with
$`0\le i,j<L`$ and integer $`L\ge3`$. The source's three contributions are

```math
\begin{aligned}
H_{\rm NN}
&=-\sum_{x,k}\left[
v_k c^\dagger_{B_{x+\delta_k}}c_{A_x}
+v_k c^\dagger_{A_x}c_{B_{x+\delta_k}}
\right],\\
H_{\rm NNN}
&=\sum_{\alpha,x,k}\left[
u_{\alpha,k}c^\dagger_{\alpha_{x+p_{\alpha,k}}}c_{\alpha_x}
+u_{\alpha,k}^{*}c^\dagger_{\alpha_x}c_{\alpha_{x+p_{\alpha,k}}}
\right],\\
H_m&=m\sum_x(n_{A_x}-n_{B_x}),\qquad
H=H_{\rm NN}+H_{\rm NNN}+H_m.
\end{aligned}
```

Here $k=0,1,2$, $`\alpha=A,B`$, and the ordered displacement lists are

```math
\begin{aligned}
\delta&=((0,0),(-1,0),(0,-1)),\\
p_A&=((1,0),(0,-1),(-1,1)),\\
p_B&=((1,-1),(-1,0),(0,1)).
\end{aligned}
```

The source requires positive real $`t,t_2,m`$, with

```math
\begin{aligned}
v&=t(1,2,3),\\
u_A&=t_2(e^{i\pi/5},2e^{i\pi/7},3e^{i\pi/11}),\\
u_B&=t_2(5e^{i\pi/13},7e^{i\pi/17},11e^{i\pi/19}).
\end{aligned}
```

Coefficient index and displacement index have the same order. Each directed
record occurs once; reverse support records are excluded. A directed arrow
`source -> destination` carries
$`c^\dagger_{\mathrm{destination}}c_{\mathrm{source}}`$. The reverse hopping
is the explicitly written adjoint, including coefficient conjugation.

Both cell directions are periodic and untwisted. Form each integer endpoint
before reducing its coordinates modulo L; no boundary phase is added.
Every site has one complete spinless local Fock space with ordered basis
$`(|0\rangle,|1\rangle)`$. The source fixes
$`\ell(i,j,\alpha)=2(i+Lj)+\mathrm{basis\_index}(\alpha)`$,
with A before B. H acts on the full Fock space. These are properties and
restrictions of this source family, not requirements for general Hamiltonians.

## Mechanical term and source correspondence

The complete JSON keeps the existing `HamiltonianSpec`,
`HamiltonianAssemblySpec` and `HamiltonianInstantiationSpec` responsibilities
in one review package. Before reading the block below, resolve its domain
reference using the actual definition at
`HamiltonianSpec.domains.NNN_A_CCW` in the
[structured candidate](honeycomb-fermion-conversion.json).

### Domain used by this term

`NNN_A_CCW` is the source's identifier for **A-sublattice
next-nearest-neighbor arrows, oriented counterclockwise according to its
fixed hexagon convention**. The identifier resolves to a domain expression;
it does not select a built-in neighbor rule. The complete call stored at that domain is:

```json
{
  "call": "translate_rows",
  "arguments": {
    "nx": {
      "parameter": "L"
    },
    "ny": {
      "parameter": "L"
    },
    "rows": {
      "input": "rows"
    }
  }
}
```

`translate_rows` resolves to the function body in
`HamiltonianSpec.support_program.definitions`; an interpreter cannot install
a hidden implementation under that name. Its [generated definition](#constructive-support-definitions)
shows every loop and endpoint expression. The `rows` input has an explicit
list-of-records type and the literal data displayed below. Both input names
and function names can be changed with their references.

For every anchor cell $`0\le i,j<L`$, its complete row definition is:

| Row ID | Source | Destination before boundary reduction |
|---|---|---|
| `p_A_0` | $(i,j,A)$ | $(i+1,j,A)$ |
| `p_A_1` | $(i,j,A)$ | $(i,j-1,A)$ |
| `p_A_2` | $(i,j,A)$ | $(i-1,j+1,A)$ |

Reduce both destination cell coordinates modulo L, retaining the original
endpoint and winding. The source family requires L>=3. There are exactly
$3L^2$ records, each keyed by (domain ID, row ID, i, j). Reverse records
are excluded. The operator placement and any adjoint contribution are then
specified by the Hamiltonian block, separately from this geometric domain.

This expansion is the readable result of the row data and function body.
There is no parallel `anchored_support` selector or implicit anchor rule.
It is not a second independently editable domain definition. A missing
domain reference must fail resolution; an interpreter cannot fill it in from
the abbreviation.

### Referencing the domain in H

The following block is extracted from the candidate's
`HamiltonianSpec.terms` array:

```json
{
  "id": "H_NNN_A",
  "domain": {
    "ref": "NNN_A_CCW",
    "bind": "b"
  },
  "coefficient": {
    "field": "u_A",
    "key": {
      "row_id": "b"
    }
  },
  "operator": {
    "product": [
      {
        "local": "c_dag",
        "at": {
          "member": [
            "b",
            "destination"
          ]
        }
      },
      {
        "local": "c",
        "at": {
          "member": [
            "b",
            "source"
          ]
        }
      }
    ]
  },
  "adjoint": "add_once"
}
```


The domain row supplies named operands. The coefficient field uses the same
row ID, so changing a displacement or coefficient ordering cannot silently
change their pairing. The operator expression explicitly places creation on
the destination and annihilation on the source. `add_once` applies to the
complete coefficient-times-operator expression.

| Source content | Structured location | Conversion |
|---|---|---|
| Geometry, representative cells and mode order | `lattice`, `parameters.L`, `hilbert.assembly` | Inline the cited coordinate rules; retain L>=3 and the reference order |
| Local space, CAR and adjoints | `hilbert.local_spaces` and `hilbert.assembly` | Inline exact matrices, basis phases and parity embedding |
| Ordered displacement/coefficient lists | `domains` and `fields` | Give each source row a stable ID and bind its coefficient to that ID |
| $`H_{\rm NN}`$ | `terms[H_NN]` | Represent each explicit pair by one ordered monomial plus its complete adjoint |
| $`H_{\rm NNN}`$ | `terms[H_NNN_A]`, `terms[H_NNN_B]` | Split the sublattice sum; retain its source group and both coefficient lists |
| $`H_m`$ | `terms[H_m_A]`, `terms[H_m_B]` | Split the two signed unary sums; do not add an adjoint |
| Source symmetry analysis | `source_symmetry_claims` | Retain as source claims; structured symmetry-action conversion remains separate |
| Selected finite values | `HamiltonianInstantiationSpec` | Choose L=3, t=1, t2=1/5 and m=2/7 in a declared energy unit for this review |

The ID notation `terms[H_NN]` above denotes lookup by block ID, not a JSON
array offset. The assembly record supplies actual JSON pointers for
definition references and explicit source-to-block groups. Enumeration uses
j, then i, then row, with the last varying fastest, because the function's
three generators are written in that order. This changes only the order of
addition relative to the displayed source sums. No operator product
is reordered, and no physical assumption or missing definition is added.

The source's physical definitions have been recorded, but generic mechanical
interpretation of the candidate is not established. The empty list of missing
Hamiltonian definitions refers to missing source content; the separate
unresolved-mechanical-semantics list and incomplete status record the current
consumer gaps. The original symmetry claims remain source claims. No
target-TQFT assertion or selected numerical sector is introduced.

## Candidate encoding

This section records the vocabulary of
`lattice-contract-conversion-candidate-1`. The support sublanguage has explicit
[types, binding and evaluation rules](#finite-record-expression-grammar).
The remaining physical shorthands below state intended meanings; a qualified
generic interpretation of those shorthands has not been established. The
required distinction is between opaque model identifiers and formally
specified language operations. Unknown nodes, undefined references and
duplicate keys must be errors; spelling a familiar model name cannot supply
a missing definition. Unsupported interpretation is distinct from physical
invalidity.

| Part | Mechanical meaning |
|---|---|
| JSON integer | Exact integer; approximate floating-point literals are not used in this example |
| `rational: [p,q]` | Exact p/q for integers p,q with q nonzero |
| `phase_pi: [p,q]` | Exact exp(i*pi*p/q), not a decimal approximation to the phase |
| `sqrt: x` | Nonnegative real square root; the argument here is exactly 3 |
| `parameter: id` | Bind a declared parameter to its instance value; enforce its type, bounds and units |
| Scalar `negate` / `product` | Negation / multiplication of scalar expressions; product lists are nonempty |
| `field` with `key.row_id` | Resolve the bound record, require the declared domain, and look up its exact row ID in the complete value table |
| `affine_primitive_cell` | r(i,j,alpha)=i*a1+j*a2+tau(alpha), using the stored vectors and basis positions in the declared length unit |
| `range: [start,stop,step]` | Integer half-open range; all cell ranges here are [0,L,1] |
| `cells_times_lattice_basis` | One physical factor for every declared cell and basis-label pair, with the stated local-space assignment |
| Ordered local matrices | Dimensionless matrices with output rows and input columns in the listed orthonormal basis; n, I and P are complete matrices, with their stated algebra checked against c and c_dag |
| `reference_order` and fermion embedding | Order factors by the given outer-to-inner axes. Define the occupation ket by increasing creation order; embed an odd local matrix with P on all preceding factors, and an even matrix with identities elsewhere |
| `cell_torus` and cycle actions | Decompose each integer coordinate into representative plus integer winding times its period. Apply the complete stored operator map for each winding; both maps here are identity maps |
| `support_program` and domain `expression` | Resolve typed inputs and evaluate the explicit function body. The source body constructs each member's raw endpoint, representative and winding using integer operations |
| Record key | The source body explicitly builds (row_id,i,j); pair it with the domain ID to identify an occurrence. Repeated physical supports with different occurrence keys are not silently merged |
| Domain `checks` | Evaluate the written Boolean expressions. The source calls an explicitly defined endpoint-distinctness predicate; this is a family-specific restriction, not a default for general H |
| `domain: {ref,bind}` in a term | Sum the body once for each domain record, binding that record to the named variable in the coefficient and operator expressions |
| `local` with `at.member: [binder,role]` | Select a defined local operator and the physical factor assigned to that named record member |
| Operator `product` | Preserve the nonempty list's mathematical order; act on a ket rightmost first, using the declared embedding |
| `adjoint: add_once` | For each record's complete contribution A, add A+A-dagger. Conjugate scalars, reverse product order and replace each operator by its declared adjoint |
| `adjoint: none` | Add only the written contribution; no automatic doubling of an already Hermitian operator |
| `composition: add_all_terms` | Add all blocks arithmetically. Repeated operands across blocks do not overwrite or deduplicate contributions |

The source's row-keyed fields are cell-independent by construction. A general
contract must also support other physical keys and coefficient dependencies;
this example does not choose uniform couplings as a default. Its collision
rejection preserves this particular source's L>=3 convention. Other models
may deliberately retain multiple labeled contributions on the same endpoints.

The five blocks exercise onsite and bilinear expressions. Multi-factor
actions, pairing, disorder and other general-H forms remain requirements of
the parent design, with their own examples needed before grammar acceptance.
Structured definitions may be reusable imports in the eventual contract;
they are inline here to make every physical dependency inspectable.

## Finite-record expression grammar

`finite-record-expression-candidate-1` is a bounded design candidate inside
this example. It is not registered as a released contract or runtime. The
fixed operation keys below have model-independent mathematical definitions.
Model-defined identifiers resolve only through declarations. In particular,
neither `translate_rows` nor `distinct_endpoints` is a primitive operation:
both must have the complete typed body stored in `support_program`.

### Types, inputs and functions

Primitive types are exact `integer`, `boolean`, and `label` (a nonempty Unicode
string compared exactly, without case folding or normalization). Container
types are `tuple: [T0,...]`, `list: T`, `map: T`, `record: {field: T,...}` and
`set: T`. A map has arbitrary label keys with values of one type; a record has
exactly its declared fields, which may have different types. Tuple length
and element types are fixed. `ref: id` resolves a type definition. Definitions
must be acyclic; unknown references are errors. Label spellings have no
geometric meaning. Type and function references use separate declaration
namespaces; a reference's value is never interpreted as an operation key.
The source's 2D tuples are declared data types, not a dimension limit in the
expression language.

Each domain declares typed literal `inputs`, one `expression`, a
`result_bind` and a list of Boolean `checks`. JSON arrays encode literal
lists or tuples according to the declared type; objects encode literal maps
or records. Booleans do not count as integers. Floating-point literals are
outside this support sublanguage. Sets are intermediate values constructed
by `set`, with no external literal encoding in this candidate.

Each function declares a parameter-name/type map, a return type, Boolean
`requires` expressions and a `body`. Calls provide exactly the named
arguments. A function has only its parameter bindings and lexical bindings;
it cannot capture a domain input or a global model parameter. Those values
must be passed as arguments. Types, declarations and function bodies are
checked before execution, including unused definitions and bodies of empty
loops. Function calls form an acyclic graph; there is no recursion, arbitrary
code execution, name-based plugin lookup or external lookup.

### Expressions and evaluation

In the table, `E` denotes an expression, `id` a declared identifier and `T` a
type expression. Only the listed node shapes are accepted; extra keys,
unknown operations and duplicate JSON keys are errors. Bare integers,
Booleans and labels are literals. No string interpolation or formula parsing
is implicit.

| Node shape | Type and evaluation rule |
|---|---|
| `{"var": id}` | Resolve a lexical binding; an unbound variable is an error |
| `{"input": id}` | Resolve a domain's declared typed literal input; forbidden inside a function body or precondition |
| `{"parameter": id}` | Resolve a declared integer model parameter at the chosen instance; pass it explicitly into functions |
| `{"call": id, "arguments": {name: E,...}}` | Resolve a stored function, require exact argument names/types, evaluate all arguments, check preconditions and evaluate its body in the new parameter scope |
| `{"range": [start,stop,step]}` | Three integers, step nonzero; ordered half-open progression start+k*step for k>=0 while below stop for positive step or above stop for negative step |
| `{"for": [{"bind": id, "in": E},...], "emit": E}` | A nonempty generator list. Each input is a finite list; generators nest left to right, the last varies fastest. Append one emitted value per binding combination without sorting, deduplication or reverse generation |
| `{"record": {field: E,...}}` | Construct a record with exactly those fields and their inferred types |
| `{"tuple": [E,...]}` | Construct an ordered tuple, with element types inferred in order |
| `{"list": [E,...], "element_type": T}` | Construct a homogeneous list; all elements must have type T. The explicit type also defines an empty list |
| `{"get": [E,field]}` | Project a declared field from a record; field is a literal label, and its existence is checked statically |
| `{"at": [E,index]}` | Project a tuple element; index is a literal nonnegative integer strictly below its declared length |
| `{"map_values": {"in": E, "bind": id, "emit": E}}` | For each value in a map, bind id and evaluate the body; preserve every input key. The output value type is inferred from the body |
| `{"values": E}` | Convert a map to a list of values in Unicode code-point order of its keys. This does not establish a physical factor order or operator product order |
| `{"add": [E,E]}` | Exact integer addition; exactly two operands |
| `{"mod": [E,E]}` / `{"floor_div": [E,E]}` | For integers a and n>0, return r or q in the unique decomposition a=q*n+r with 0<=r<n |
| `{"gt": [E,E]}` | Compare two integers, returning a Boolean |
| `{"all": E}` | Require a list of Booleans and return their conjunction; the empty list gives true |
| `{"all_distinct": E}` | Require a list and test pairwise structural inequality; the empty list gives true |
| `{"set": E}` | Convert a list to an unordered finite set under structural equality. Used here inside a check; it never changes the domain's output list |

Generators bind left to right: a later generator can use earlier bindings;
a generator cannot use its own new binding in its input. Loop and map
bindings cannot shadow an enclosing variable in this candidate. Bindings
are local to their body, and comprehension output types are checked even
when an input is empty. Records/maps compare by keys and recursively by
values, independently of object field order; tuples/lists compare in order,
and sets independently of order. Equality is between values of the same
static type. Map traversal order cannot change the endpoint set used in the
source's collision checks.

Evaluation is deterministic on validated finite inputs. The domain result
must be a list. Its result variable is visible only in that domain's checks;
all written checks must evaluate to true. Preconditions and runtime value
conditions, such as a positive divisor, are checked for the selected call.
A finite run does not prove those conditions for every allowed family size.
Resource exhaustion is an incomplete evaluation, never a negative physical
verdict. No implicit cap or truncation of a domain is allowed.

### The source construction and its consumer boundary

The [stored source function](#constructive-support-definitions) declares
`nx`, `ny` and a row list as arguments. It requires positive periods and
unique row IDs, then explicitly iterates j, i and row. For each arbitrary
member key it reads the declared basis label and integer offset, constructs
its raw endpoint by addition, and computes representative/winding by
remainder and quotient. It does not inspect whether the member is called
`source`, `destination` or anything else. All five domains pass their own row
tables and periods to this function.

For this example's adapter, each emitted record supplies `key`, `row_id`,
`anchor` and `members`; each member supplies `integer_endpoint`,
`representative` and `winding`, with types declared in the JSON. These are
interface fields with declared meanings. Member keys within the map are
user identifiers. The adapter checks occurrence-key uniqueness, resolves
each representative to a declared physical factor, and uses each term's
explicit member reference for operator placement. Renaming a member requires
updating those references; renaming an interface field would instead change
the interface and its consumer.

The separate `distinct_endpoints` function tests (1) no repeated endpoint
within a record and (2) distinct endpoint sets across records. Calling it
preserves this source family's collision convention. Removing the explicit
call retains all differently labeled records on coincident endpoints. No
interpreter branch infers this restriction from a domain name, arity or
neighbor class. Adjoint completion remains a separate term operation.

The domain interface also admits an explicit typed list, or a different
function body, without calling `translate_rows`. Thus sparse exceptions need
not replicate over cells, and a support record can have any finite member
count. This example's coefficient fields still use row IDs; general frozen
disorder and occurrence-dependent coefficients require the broader
[field design](../lattice-model-contract-draft.md#concrete-authoring-example).
The current sublanguage is not claimed as the final authoring grammar for
all Hamiltonians.

Coordinate construction alone does not specify boundary operator transport,
local algebra, graded tensor embedding or symmetry actions. Those remaining
physical encodings, scalar/field generality and full-H validation including
empty sums remain explicitly unresolved. The disposable support evaluator
and source-action adapter are design probes, not installed consumer owners.

## Name-independence audit

The scoped evaluator dispatches only the operations listed above. The source
comparison is a separate path bound to hu's frozen source. Tests on modified
copies of this candidate give:

| Change | Observed behavior |
|---|---|
| Rename domain IDs and row IDs, updating references | Identical resolved operator contributions |
| Rename function IDs, type IDs, inputs, arguments and lexical bindings | Identical resolved operator contributions |
| Rename local-space IDs, basis labels and the size parameter consistently | Identical resolved operator contributions under the corresponding site relabeling |
| Rename arbitrary member keys and the terms' member references | Identical resolved operator contributions |
| Rename declared input-record fields and all type/projection references | Identical resolved operator contributions |
| Keep the domain name and change one offset from (1,0) to (-1,0) | The resolved operator changes |
| Keep the constructor name and change the i-range step from 1 to 2 | The selected instance has 66 support records instead of 99 |
| Put an undefined variable or unknown operation inside an empty loop | Static rejection before enumeration |
| Undefined function/field, missing or mistyped argument, invalid tuple index, shadowed binding, recursive call or malformed input | Rejection |
| Zero period, duplicate row ID, self-collision or repeated unordered endpoints under the source checks | Rejection |
| Remove the explicit endpoint-collision check and add a separately labeled repeated row | All 36 records of that domain are retained; no implicit deduplication |
| Supply a typed empty row list | Empty domain; the sum has no contributions |
| Supply one explicit sparse record with three arbitrary member keys | Exactly one record; no translation copies are added |
| Supply three members with large positive/negative offsets | Nine records, with exact raw/representative/winding agreement against direct integer calculations |

The migration preserves all 99 ordered support records, including raw
endpoints and winding, and all 180 resolved additive contributions at the
selected instance. The source-formula one- and two-particle action checks
also pass. The tests establish these finite propositions; they do not qualify
the entire Hamiltonian encoding, a general renderer or an automatic
formula-to-contract converter.

## Choices exposed for joint review

| Choice illustrated here | Reason to consider it | Remaining question |
|---|---|---|
| Named support members such as `source` and `destination` | Makes geometric roles and operator placement directly inspectable | How should names and ordered members coexist for arbitrary-arity supports? |
| Coefficients keyed by stable row ID | Keeps the source's displacement/coefficient correspondence visible when rows are reordered | What common key syntax should also cover arbitrary physical sites, occurrences and frozen fields? |
| `add_once` with a displayed full adjoint | Keeps the mechanical form compact while making conjugation and counting visible | Should this be authoring shorthand over an explicit adjoint expression in the common grammar? |

These choices are review candidates. The source formula, mechanical
definition and generated view below make their effects concrete without
settling the wider interface. Name-independent interpretation is a required
condition before accepting an encoding, not an optional authoring choice.

## Generated review view

Generated from the linked JSON, whose SHA-256 is `af3f3dff88bc7d72c1dafed95428ceadb6ab6345874867514c72d9ae0b43c3ca`.
Interpretation status: `mechanical_interpretation_incomplete`.
The physical data can be inspected below; this status does not permit
automatic handoff. Open mechanical-interpretation requirements are:

- Formalize the remaining geometry-to-factor, local-algebra, graded tensor-assembly and boundary operator-action encodings; the support constructor does not define them.
- Generalize scalar, field, operator and symmetry-action grammar beyond the selected source example, with reference and type validation even for empty sums.
- Qualify and own an interpreter and derived renderer for the accepted grammar before automatic handoff; the current evaluators are disposable design probes.

This section is a derived view. Its formulas, matrices, tables and counts
were produced by a disposable expression walker for this review; no installed
renderer or general expression interpreter is claimed.

### Geometry, local space and reference assembly

```math
\mathbf a_1=(\frac{3}{2},\frac{1}{2}\,\sqrt{3}),\qquad
\mathbf a_2=(\frac{3}{2},-\frac{1}{2}\,\sqrt{3}).
```

- `A`: basis position `(0, 0)`.
- `B`: basis position `(1, 0)`.

The affine coordinate rule is `r(i,j,alpha) = i*a1 + j*a2 + tau(alpha)`.
Cells use half-open ranges `0 <= i,j < L`; the parameter declaration
requires `L >= 3`.
One `spinless_fermion` is assigned to every cell/basis-label pair.
The ordered orthonormal local basis is `(0, 1)`.

| Operator | Matrix (row output, column input) | Adjoint | Fermion degree |
|---|---|---|---|
| `c` | `[[0, 1], [0, 0]]` | `c_dag` | 1 |
| `c_dag` | `[[0, 0], [1, 0]]` | `c` | 1 |
| `n` | `[[0, 0], [0, 1]]` | `n` | 0 |
| `I` | `[[1, 0], [0, 1]]` | `I` | 0 |
| `P` | `[[1, 0], [0, -1]]` | `P` | 0 |

The reference order has outer-to-inner axes `['j', 'i', 'alpha']`, with basis order `['A', 'B']`.
Thus `ell(i,j,A)=2*(i+L*j)` and `ell(i,j,B)=2*(i+L*j)+1`.
The occupation ket uses creation operators in increasing reference order.
Odd local operators carry all preceding factor parities; products act
rightmost first. The physical space is the full local Fock space.

Both cell cycles identify operators without a phase. Form displaced integer
endpoints first, then retain their representative and winding.

### Constructive support definitions

The following display traverses the stored type declarations, function
bodies and domain calls. Names select those declarations only. The
expression notation is a readable view, not an additional input language.

```text
RowMember = {basis: label, cell_offset: (integer, integer)}
SupportRow = {id: label, members: map[RowMember]}
ResolvedMember = {integer_endpoint: (integer, integer, label), representative: (integer, integer, label), winding: (integer, integer)}
SupportRecord = {key: (label, integer, integer), row_id: label, anchor: (integer, integer), members: map[ResolvedMember]}
```

```text
translate_rows(nx: integer, ny: integer, rows: list[SupportRow]) -> list[SupportRecord]
require gt(nx, 0)
require gt(ny, 0)
require all_distinct(
  for row in rows
  emit row["id"]
)
for j in range(0, ny, 1)
for i in range(0, nx, 1)
for row in rows
emit {
  key: tuple(row["id"], i, j),
  row_id: row["id"],
  anchor: tuple(i, j),
  members: map_values(row["members"]; member => {
    integer_endpoint: tuple(add(i, member["cell_offset"][0]), add(j, member["cell_offset"][1]), member["basis"]),
    representative: tuple(mod(add(i, member["cell_offset"][0]), nx), mod(add(j, member["cell_offset"][1]), ny), member["basis"]),
    winding: tuple(floor_div(add(i, member["cell_offset"][0]), nx), floor_div(add(j, member["cell_offset"][1]), ny))
  })
}
```

```text
distinct_endpoints(records: list[SupportRecord]) -> boolean
all(
  list[boolean](
    all(
      for record in records
      emit all_distinct(
        for member in values(record["members"])
        emit member["representative"]
      )
    ),
    all_distinct(
      for record in records
      emit set(
        for member in values(record["members"])
        emit member["representative"]
      )
    )
  )
)
```

| Domain | Complete call | Bound result | Checks |
|---|---|---|---|
| `NN_AB` | `translate_rows(nx=parameter["L"], ny=parameter["L"], rows=input["rows"])` | `supports` | `distinct_endpoints(records=supports)` |
| `NNN_A_CCW` | `translate_rows(nx=parameter["L"], ny=parameter["L"], rows=input["rows"])` | `supports` | `distinct_endpoints(records=supports)` |
| `NNN_B_CCW` | `translate_rows(nx=parameter["L"], ny=parameter["L"], rows=input["rows"])` | `supports` | `distinct_endpoints(records=supports)` |
| `SITE_A` | `translate_rows(nx=parameter["L"], ny=parameter["L"], rows=input["rows"])` | `supports` | `distinct_endpoints(records=supports)` |
| `SITE_B` | `translate_rows(nx=parameter["L"], ny=parameter["L"], rows=input["rows"])` | `supports` | `distinct_endpoints(records=supports)` |

The source-row tables below are inputs to these calls. The call bodies
determine enumeration and endpoint construction; row labels alone do not.

### Parameters, support rows and coefficients

| Parameter | Declared domain | Unit | Review value |
|---|---|---|---|
| `L` | integer >= 3 | `cell_count` | $3$ |
| `t` | real > 0 | `energy` | $1$ |
| `t2` | real > 0 | `energy` | $`\frac{1}{5}`$ |
| `m` | real > 0 | `energy` | $`\frac{2}{7}`$ |

Energy values are expressed in the instance's `E_ref`; the source family fixes no energy unit.

| Domain | Row ID | Source | Destination offset and basis | Forward coefficient | Reverse coefficient |
|---|---|---|---|---|---|
| `NN_AB` | `delta_0` | `(0, 0, 'A')` | `(0, 0, 'B')` | $-t$ | $-t$ |
| `NN_AB` | `delta_1` | `(0, 0, 'A')` | `(-1, 0, 'B')` | $`-2\,t`$ | $`-2\,t`$ |
| `NN_AB` | `delta_2` | `(0, 0, 'A')` | `(0, -1, 'B')` | $`-3\,t`$ | $`-3\,t`$ |
| `NNN_A_CCW` | `p_A_0` | `(0, 0, 'A')` | `(1, 0, 'A')` | $`t_2\,e^{i\pi/5}`$ | $`t_2\,e^{-i\pi/5}`$ |
| `NNN_A_CCW` | `p_A_1` | `(0, 0, 'A')` | `(0, -1, 'A')` | $`2\,t_2\,e^{i\pi/7}`$ | $`2\,t_2\,e^{-i\pi/7}`$ |
| `NNN_A_CCW` | `p_A_2` | `(0, 0, 'A')` | `(-1, 1, 'A')` | $`3\,t_2\,e^{i\pi/11}`$ | $`3\,t_2\,e^{-i\pi/11}`$ |
| `NNN_B_CCW` | `p_B_0` | `(0, 0, 'B')` | `(1, -1, 'B')` | $`5\,t_2\,e^{i\pi/13}`$ | $`5\,t_2\,e^{-i\pi/13}`$ |
| `NNN_B_CCW` | `p_B_1` | `(0, 0, 'B')` | `(-1, 0, 'B')` | $`7\,t_2\,e^{i\pi/17}`$ | $`7\,t_2\,e^{-i\pi/17}`$ |
| `NNN_B_CCW` | `p_B_2` | `(0, 0, 'B')` | `(0, 1, 'B')` | $`11\,t_2\,e^{i\pi/19}`$ | $`11\,t_2\,e^{-i\pi/19}`$ |

Every row is translated over all representative cells exactly once.
No reverse support rows are generated. Named source/destination roles
identify geometric operands; the operator expression below fixes placement.
Each unary site class contains one row on its stated sublattice.

### Reconstructed Hamiltonian

For each bound record $b$, write $`s_b=\mathrm{source}(b)`$,
$`d_b=\mathrm{destination}(b)`$, $`x_b=\mathrm{site}(b)`$ and
$`r_b=\mathrm{row\_id}(b)`$ where the role exists.

Domain labels: $`D_{\mathrm{NN}}`$ = `NN_AB`, $`D_A`$ = `NNN_A_CCW`, $`D_B`$ = `NNN_B_CCW`, $`S_A`$ = `SITE_A`, $`S_B`$ = `SITE_B`.

Source contribution `H_NN` maps to `H_NN`.

```math
\begin{aligned}
H_{\mathrm{NN}} &= \sum_{b\in D_{\mathrm{NN}}}\left[(-v_{r_b})c^\dagger_{d_b}\,c_{s_b} + (-v_{r_b})c^\dagger_{s_b}\,c_{d_b}\right].
\end{aligned}
```

Source contribution `H_NNN` maps to `H_NNN_A`, `H_NNN_B`.

```math
\begin{aligned}
H_{\mathrm{NNN}} &= \sum_{b\in D_A}\left[(u_{A,r_b})c^\dagger_{d_b}\,c_{s_b} + (\overline{u_{A,r_b}})c^\dagger_{s_b}\,c_{d_b}\right] \\
&\quad + \sum_{b\in D_B}\left[(u_{B,r_b})c^\dagger_{d_b}\,c_{s_b} + (\overline{u_{B,r_b}})c^\dagger_{s_b}\,c_{d_b}\right].
\end{aligned}
```

Source contribution `H_m` maps to `H_m_A`, `H_m_B`.

```math
\begin{aligned}
H_m &= \sum_{b\in S_A}\left[(m)n_{x_b}\right] \\
&\quad + \sum_{b\in S_B}\left[(-m)n_{x_b}\right].
\end{aligned}
```

The field row index refers to the exact support-row ID in the table.
The three source groups add to H. All generated adjoints include the
complete scalar coefficient; unary number terms receive no extra adjoint.

### Selected finite instance

| Quantity | Value |
|---|---|
| Cells | 9 |
| Factors / fermion modes | 18 |
| Full Fock dimension | 262144 |
| Resolved additive contributions | 180 |

| Block | Domain records | Adjoint completion | Contributions |
|---|---|---|---|
| `H_NN` | 27 | `add_once` | 54 |
| `H_NNN_A` | 27 | `add_once` | 54 |
| `H_NNN_B` | 27 | `add_once` | 54 |
| `H_m_A` | 9 | `none` | 9 |
| `H_m_B` | 9 | `none` | 9 |

Two boundary examples selected by row and anchor are shown below; these
are samples, not the full domain. Full domains are fixed by the complete
row tables and anchor ranges above.

| Record | Integer destination | Representative destination | Winding | Operator pair |
|---|---|---|---|---|
| `('NN_AB', 'delta_1', 0, 0)` | `(-1, 0, 'B')` | `(2, 0, 'B')` | `(-1, 0)` | `c_dag[5] c[0]` |
| `('NNN_B_CCW', 'p_B_0', 0, 0)` | `(1, -1, 'B')` | `(1, 2, 'B')` | `(0, -1)` | `c_dag[15] c[1]` |

### Retained symmetry claims

The following statuses are copied from the bound source metadata.
Structured conversion of symmetry actions and revalidation of these claims
were not performed in this example. They do not authorize sector reduction
or a modular-matrix calculation.

| Candidate | Source status |
|---|---|
| `T1` | `PRESERVED` |
| `T2` | `PRESERVED` |
| `C6` | `BROKEN` |
| `C3` | `BROKEN` |
| `C2` | `BROKEN` |
| `I` | `BROKEN` |
| `Mh` | `BROKEN` |
| `Mv` | `BROKEN` |
| `particle_number_u1` | `PRESERVED` |
| `fermion_parity_z2f` | `PRESERVED` |
| `spinless_time_reversal` | `BROKEN` |

The source's group claim is `Z_L x Z_L x U(1)_number`, with proposed sector labels `['T1', 'T2', 'N']`.

## Checks performed

The bound source tables were parsed separately from the structured candidate.
The candidate's local matrices and ordered expressions were evaluated with
the stated parity strings. The independent source path used the written
quadratic Hamiltonian and its exterior-square action.

| Check | Result |
|---|---|
| Four source-file hashes and source/target references | PASS |
| Cartesian geometry and all listed NN/NNN lengths | PASS |
| Symbolic coefficient dependence versus source tables | PASS |
| Local CAR, adjoints, parity grading and parameter/field closure | PASS |
| Complete domain enumeration at L=3 | PASS: 99 records |
| One-particle action versus source formula | PASS: 18-dimensional space, all 324 entries |
| Two-particle action versus independent exterior-square formula | PASS: 153-dimensional space, all 23,409 entries |
| Vacuum and fully occupied actions | PASS: both zero for this source Hamiltonian |

| Deliberate mutation | Observed result |
|---|---|
| L=2 | definition rejected |
| missing coefficient row | definition rejected |
| duplicate support row | definition rejected |
| unknown operator | definition rejected |
| swapped NNN operator placements | Hermitian but differs from source |
| swapped coefficient-to-row binding | Hermitian but differs from source |
| t2 replaced by t/5 in one coefficient | selected instance agrees; symbolic source dependence differs |
| omitted NNN adjoint | Hermiticity and source comparison fail |
| omitted inter-factor parity signs | one-particle comparison passes; two-particle comparison fails |

A swap of operator roles or coefficient rows defines a different Hermitian H;
the failure is source fidelity, not physical illegality. The missing-parity
control shows why agreement in the one-particle sector cannot check fermion
embedding. Symbolic coefficient checks also detect a changed parameter
dependence that agrees at the selected instance. Action comparisons are
exact checks at the declared L=3 parameter point.
No eigensolve, full Fock matrix, phase inference, all-size conformance or
qualification of a general converter/renderer was performed.
