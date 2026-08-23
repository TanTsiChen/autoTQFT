# Hamiltonian Markdown Specification Standard

**Audience:** authors and reviewers of lattice Hamiltonian definitions

**Status:** active

**Purpose:** serve as the normative prose reference for complete, unambiguous
Hamiltonian Markdown specifications

Under the repository normativity regime, `MUST`, `MUST NOT`, `REQUIRED`,
`SHOULD`, and `MAY` in this document express specification design intent. This
standalone documentation module deliberately has no mechanical validator, so
these words do not claim repository-level mechanical binding.

## 1. Purpose and boundary

This standard defines the information required for one self-contained,
human-readable Hamiltonian specification. It uses geometry from
`lattice_contract/lattices/` and local operator vocabularies from
`lattice_contract/local_hilbert_spaces/`. A compliant document determines the
Hamiltonian without a drawing, a model nickname, or an unstated convention.

This standard does not define a solver, numerical method, execution format,
resource setting, benchmark, expected phase, or topological-order conclusion.
A Hamiltonian specification is a definition, not evidence for a physical
claim.

## 2. Definition hierarchy and references

All paths in a Hamiltonian document MUST be POSIX-style paths relative to the
Git repository root.

1. The document MUST cite exactly one primary lattice definition at
   `lattice_contract/lattices/<lattice-id>/lattice.md` and its companion
   `symmetries.md`.
2. It MUST cite every local Hilbert-space definition it uses under
   `lattice_contract/local_hilbert_spaces/`.
3. It MUST use the cited basis labels, coordinate map, support-class names,
   basis order, operator symbols, algebra, adjoints, and normalizations.
4. It MAY specialize a library definition by choosing a finite size, boundary
   identification, parameter value, or subset of named supports. It MUST NOT
   silently redefine a library object or reuse its name for a different
   object.
5. If the required lattice, support class, local space, or operator is absent,
   its complete definition and index entry MUST be added to the appropriate
   library before the Hamiltonian uses it. A private convention in the
   Hamiltonian is not a substitute for a missing shared definition.

A citation alone is insufficient: the Hamiltonian document MUST state which
parts of the cited vocabulary it selects and how they are assigned.

## 3. Canonical notation

A site is

\[
s=(i,j,\alpha),\qquad i,j\in\mathbb Z,
\]

with real-space position inherited from the cited lattice:

\[
\mathbf r(i,j,\alpha)
=i\mathbf a_1+j\mathbf a_2+\boldsymbol\tau_\alpha.
\]

The standard finite cell representative domain is

\[
D_{\rm cell}=\{(i,j):0\le i<L_x,\ 0\le j<L_y\}.
\]

The Hamiltonian MUST list `Lx`, `Ly`, every basis label, and every restriction
on these integers. If a global site order matters, especially for fermions,
the document MUST give an explicit order or cite and adopt the lattice's
canonical order. Different implementations MAY use another order only with an
explicit bijection; that implementation detail does not alter the specified
operator product order.

## 4. Mandatory Markdown sections

A complete Hamiltonian document MUST contain all of the following sections.
Section names MAY be refined, but none of their required content may be
omitted.

### 4.1 Hamiltonian Metadata

State:

- a stable Hamiltonian ID;
- a title;
- a short physical description;
- specification status (`complete` or `incomplete`);
- a revision identifier or date when the document is revised.

`complete` is permitted only when no lattice, support, local-space, operator,
coefficient, coordinate, boundary, summation, or other Hamiltonian-defining
definition is missing and every applicable requirement in this standard is
satisfied. A precisely scoped `UNRESOLVED` symmetry classification may remain
in an otherwise complete Hamiltonian because it does not make `H` ambiguous;
it MUST be identified in the final section.

### 4.2 Lattice Reference

Cite the selected `lattice.md` and `symmetries.md`. State the canonical site
label and name every bond, plaquette, loop, or other support class used by any
term. Do not replace a support-class name with an informal phrase such as
"nearest neighbour."

### 4.3 Finite Geometry and Site Labels

State `Lx`, `Ly`, the representative cell domain, the basis-label set, and the
complete coordinate identifications or open-boundary rule. State any
size-dependent degeneracy or multigraph convention. A quotient on which two
nominally different support records become the same physical support MUST
either be excluded by a size restriction or treated explicitly with its
multiplicity.

### 4.4 Local Hilbert Space

Cite every selected local-space file and give a total assignment from sites to
local spaces. State whether an entry applies to all sites, selected basis
labels, orbitals, edges, or another explicitly defined set. Restate the
ordered basis and the normalization of every operator appearing in the
Hamiltonian.

For an ordinary boson, the exact local space is infinite-dimensional. A finite
occupation representation, if declared, MUST be labeled as an optional
representation choice and MUST NOT be presented as part of the exact
Hamiltonian. A hard-core model requires the separate hard-core local-space
definition.

### 4.5 Parameters

Every scalar, function, phase, sign, and tensor entry in the Hamiltonian or
boundary rule MUST be defined. For each parameter state:

- its symbol and meaning;
- whether it is real or complex;
- its units, or the chosen energy unit;
- its allowed range and algebraic constraints;
- whether it is uniform, support-dependent, orientation-dependent, or
  position-dependent.

A fixed number is still a defined coefficient. A complex coefficient MUST
state whether its conjugate occurs in a separately written term or through an
explicit Hermitian-conjugate rule.

### 4.6 Boundary Conditions

The coordinate quotient MUST be written explicitly. For a rectangular torus,

\[
(i,j,\alpha)\sim(i+L_x,j,\alpha),\qquad
(i,j,\alpha)\sim(i,j+L_y,\alpha).
\]

For each independent cycle, give the complete automorphism of every affected
local-operator generator and its adjoint. For an annihilation operator `a`
with a `U(1)` twist,

\[
a_{i+L_x,j,\alpha}=e^{i\theta_x}a_{i,j,\alpha},\qquad
a^\dagger_{i+L_x,j,\alpha}=e^{-i\theta_x}a^\dagger_{i,j,\alpha},
\]

\[
a_{i,j+L_y,\alpha}=e^{i\theta_y}a_{i,j,\alpha},\qquad
a^\dagger_{i,j+L_y,\alpha}=e^{-i\theta_y}a^\dagger_{i,j,\alpha}.
\]

Consequently, `n=a^\dagger a` is invariant. Periodic particle boundaries have
`theta_x=theta_y=0`; antiperiodic boundaries use the relevant phase `pi`.

A spin twist MUST define an algebra-preserving action on the full generating
set. For example, a rotation by `pi` about the `x` axis is

\[
S^x\mapsto S^x,\qquad S^y\mapsto-S^y,\qquad S^z\mapsto-S^z,
\]

with the induced actions on `S^+` and `S^-` also stated. An isolated rule for
only one component is incomplete.

Boundary automorphisms MUST preserve adjoints and the local operator algebra.
Their actions at a corner MUST be path-consistent; if the two cycles have a
nontrivial compatibility or cocycle, define it explicitly. For open
boundaries, state that no coordinate identification is made and state exactly
which support records crossing the finite domain are omitted.

When a term endpoint leaves the representative cell, the term definition MUST
say whether the endpoint is first evaluated on the infinite coordinate
lattice and then reduced by these identifications. The induced operator phase
or twist MUST not be left implicit.

### 4.7 Hamiltonian

Write the complete expression, preferably as

\[
H=\sum_a H_a,\qquad
H_a=g_a\sum_{x\in D_a}\mathcal O_a(x).
\]

For every term `H_a`, state all of the following:

1. a stable term name;
2. every coefficient and its relation to the parameter table;
3. the cited support class;
4. the exact summation domain, including anchors, displacements, basis labels,
   and boundary reduction;
5. the left-to-right operator product order;
6. whether each support tuple is directed or undirected;
7. whether reverse tuples exist independently;
8. how every physical support is counted, including quotient multiplicity;
9. whether a Hermitian conjugate is absent, written explicitly, or generated
   once from a displayed directed monomial;
10. every arrow, loop, phase, or orientation convention.

For an undirected exact-once support, a hopping term normally writes both
directions inside one summand. For a directed support, `+ h.c.` is permitted
only after the directed monomial, its domain, its order, and the fact that the
adjoint is added exactly once have all been stated.

Fermionic monomials MUST have an explicit product order. If a sign depends on
a global mode order, define that order. No implicit factor of `1/2`, bond
deduplication, periodic wrapping, or adjoint completion is allowed.

### 4.8 Hermiticity

Demonstrate term by term why `H^\dagger=H`. Cite real-coefficient assumptions,
operator Hermiticity, paired directions, and explicit adjoint completion as
applicable. Merely calling the Hamiltonian "standard" or "Hermitian" is not a
demonstration.

### 4.9 Candidate Symmetries

Construct the candidate universe before claiming preservation:

1. list every geometric candidate from the cited lattice `symmetries.md`;
2. list every internal candidate from each cited local-space definition;
3. add any antiunitary, composite, or boundary symmetry only after defining
   its complete action;
4. record the finite-size and boundary applicability of every candidate.

A lattice candidate is not automatically a Hamiltonian symmetry. A local
candidate is not automatically a symmetry of a coupling between sites.

### 4.10 Preserved, Broken, Conditional, Unavailable, and Unresolved Symmetries

Classify every candidate, one row per candidate. The only allowed statuses
are:

- `PRESERVED`: the candidate is available and every Hamiltonian term is
  invariant under the declared parameter assumptions;
- `BROKEN`: the candidate is available, and at least one named term has a
  displayed non-invariant image;
- `CONDITIONAL`: invariance holds exactly under a stated parameter, size, or
  boundary condition and is not guaranteed outside it;
- `NOT_AVAILABLE`: the candidate does not act on the selected finite quotient
  or boundary condition;
- `UNRESOLVED`: the available definitions do not determine invariance.

Each row MUST give the availability check, a term-by-term result, and either a
proof of invariance, a breaking witness, or the exact condition. Do not use
`UNRESOLVED` for a missing support or operator definition: add that definition
before use, or mark the entire Hamiltonian specification `incomplete`.

If two individually broken operations have a preserved product, define and
classify that product separately. Parameter-family documents MUST distinguish
symmetries guaranteed throughout the family from enhanced symmetries on
special parameter subspaces.

### 4.11 Full Exact Symmetry Set

State the full exact symmetry set established by the preceding checks. Give
its generators, relations or group structure when known, conserved charges,
antiunitary elements, and any semidirect action between spatial and internal
parts. Identify redundant subgroups and charges. The word "full" applies to
the explicitly declared candidate universe; do not imply that an unexamined
accidental symmetry has been excluded.

Conditional enhancements MUST be separated from the set guaranteed at the
declared parameters. `NOT_AVAILABLE`, `BROKEN`, and `UNRESOLVED` candidates
MUST NOT appear in the exact set.

### 4.12 Maximum Commuting Set for Numerical Sectorization

Select a pairwise commuting set of unitary symmetry operators or commuting
conserved observables. Demonstrate the commutators or cite the declared group
relations. State dependencies, for example that fermion parity is determined
by particle number, so that redundant labels are not counted as independent
sectors.

Point-group operations that conjugate translations to different translations
do not generally commute with fixed-momentum sectorization. Antiunitary
operations that map one eigenvalue sector to another are not ordinary
simultaneous eigenvalue labels. Such operations remain in the full exact set
but require a separate treatment.

State whether the selected set is maximum by cardinality, maximal by
inclusion, or only a justified commuting subset among the checked candidates.
If maximum or maximal status is claimed, explain why no remaining independent
checked candidate can be added.

### 4.13 Convention Summary

End with a compact table that records at least:

- site labels and representative domain;
- basis and component order;
- local operator normalization;
- global fermion order when applicable;
- support orientation and counting;
- boundary phases or twists;
- Hermitian-conjugate convention;
- preserved symmetries;
- selected commuting sector labels.

### 4.14 Missing or Unresolved Definitions

List every missing shared definition, unresolved Hamiltonian convention, and
explicitly scoped unresolved symmetry classification. For a complete
specification, the Hamiltonian-defining missing/unresolved list MUST say
`None.`; a separate unresolved-symmetry entry MAY remain with its exact reason.
An operator, support, coefficient, coordinate identification, boundary action,
or summation rule required to define `H` may not remain unresolved in a
document labeled `complete`.

## 5. Prohibited ambiguous language

The following phrases and practices are forbidden unless the document
immediately supplies an exact definition:

- "nearest-neighbor sum" without a cited named support class;
- "standard honeycomb convention" or "usual sign";
- `+ h.c.` without the directed monomial, domain, order, and once-only rule;
- an implicit Pauli-versus-spin normalization;
- an implicit factor of `1/2` or implicit bond deduplication;
- implicit periodic wrapping or an unnamed boundary phase;
- an incomplete transformation of the local operator algebra at a boundary;
- implicit fermion mode ordering or multicomponent basis ordering;
- an unnamed arrow, plaquette, flux, or loop orientation;
- a symmetry claim inferred only from a lattice or model name;
- a finite boson cutoff presented as the exact bosonic local space.

## 6. Extension rules

A new Hamiltonian MAY combine existing definitions without changing them. A
new lattice, support class, local space, or local operator MUST be defined in
the appropriate library file and added to the nearest index before a
Hamiltonian cites it. Extensions MUST remain documentation-centered and
standalone; they MUST NOT introduce a schema, parser, compiler, execution
engine, cross-module registry, solver setting, resource profile, benchmark,
expected phase, or topological-order conclusion.

Use [`TEMPLATE.md`](TEMPLATE.md) as the fillable structure and
[`prompts/write_hamiltonian.md`](prompts/write_hamiltonian.md) when requesting a
new specification at a caller-selected path.
