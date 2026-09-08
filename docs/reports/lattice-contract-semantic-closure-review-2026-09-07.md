# Lattice contract action and handoff review

**Audience:** scientific reviewers, contract authors and numerical maintainers  
**Status:** dated design review with disposable exact checks  
**Date:** 2026-09-07  
**Scope:** conventional boson/fermion/qudit tensor products; local action, boundary transport, representation and conditional observation inputs  
**Working source:** `integration/category-lattice-ed`, base `1d981da247a8ed00876cfa0920d9d2fc7f56e026` plus the existing uncommitted contract design

The [contract draft](../design/lattice-model-contract-draft.md) now provides a
field/owner/check completion map, concrete basis-action and boundary semantics,
and a proposed first interpretation profile. The
[consumer inventory](../design/lattice-contract-consumer-requirements.md#binding-an-observation-to-a-physical-model)
specifies conditional measurement bindings. These reuse the existing
assembly, instantiation, compilation, conformance and numerical/extraction
contracts. The general scalar/domain/operator language is still a candidate;
no installed interpreter, ED solver or TQFT observation was qualified.

## Sources and preserved definitions

The reviewed fork is `liangdonghu/autoTQFT:hu/lattice-numerics-architecture`
at `f76c64bd20ecd3c07d985f71fd58b497d2cf600e`. The review reopened its
Hamiltonian standard, one-, two- and three-component ordinary-boson definitions,
and square Bose-Hubbard example. The new
[structured fragments](../design/examples/local-action-boundary-cases.json)
bind hashes for the four boson/model sources and the two earlier structured
examples. Their input SHA-256 is
`ba2d9aeca462dcf27b5c51152c53fb5b24594a2d30c4fe279d443d3d4a23ebef`.

The previous honeycomb, square and reference-cell examples were preserved.
The new fragment converts only the boson occupation basis and component
ladder/number actions, not the full multicomponent spin/symmetry vocabulary.
It maps the square and honeycomb spinless matrices by explicit basis/operator
references. Those sources both use identity boundary transport. The additional
twist, projective qudit corner and cutoff cases are declared controls, not
transcriptions of their complete Hamiltonians.

## Scientific findings

### Basis action, operator domain and low-energy scope differ

An infinite occupation basis and explicit ladder actions define the algebraic
action on finite-particle vectors. An arbitrary Hermitian polynomial on that
domain does not automatically identify a unique self-adjoint realization or
establish a lower-bounded low-energy problem. A cutoff matrix cannot supply
either missing proposition.

For the general distinction between symmetry on a domain and self-adjointness,
see [Bonneau, Faraut and Valent, Section 4](https://arxiv.org/abs/quant-ph/0103153v1).
The finite Bose-Hubbard block construction and bounds below are derived here
for the pinned source, not imported as a general boson theorem.

The fork's
[square Bose-Hubbard example](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/hamiltonian_specs/examples/square_bose_hubbard.md)
provides a useful concrete distinction. It specifies positive anisotropic
hoppings, real chemical potential, and nonzero U of either sign. It conserves
N. For M finite sites, each N block has dimension `binomial(N+M-1,N)` and is
a finite Hermitian matrix. The direct sum of those blocks defines a
self-adjoint realization, with domain
`sum_N ||H_N psi_N||^2 < infinity`. Finite-particle vectors form a core:
truncating the block sequence converges in both Hilbert and graph norms.

For its untwisted square torus and U > 0, each hopping bond satisfies
`-(b_x_dagger b_y + b_y_dagger b_x) >= -(n_x+n_y)` as a quadratic form.
Every site participates in two bonds in each direction. Combining this with
`sum_x n_x^2 >= N^2/M` gives

\[
H\geq \frac{U}{2M}N^2
 -\left[\frac U2+\mu+2(t_1+t_2)\right]N.
\]

Completing the square proves a lower bound at each finite M. For U < 0,
the normalized state with all N particles on one site has zero hopping
expectation and energy expectation `U*N*(N-1)/2 - mu*N`, tending to minus
infinity. That is an explicit witness against a lower bound in the
unrestricted number scope. Every fixed-N block remains well defined. This
does not invalidate the source's action definition, exclude attractive
models at fixed filling, or establish a thermodynamic phase for U > 0.

The contract therefore records definition completeness, self-adjoint
realization, stability scope and representation quality separately. It cannot
silently convert an unrestricted low-energy request into a fixed-N one.

### Boundary consistency belongs to the actual algebra action

For finite local spaces, a matrix U defines conjugation on every matrix unit
E_ab. Generator-image and matrix encodings can be compared in this common
space, with derived-operator consistency checked explicitly. For rectangular
quotients in the reviewed candidate, winding transports must commute as
automorphisms. Exact commutation of their unitary implementers is stronger:
ordinary-qudit X and Z anticommute, while their conjugations commute.

The phase-twist control uses U = diag(1,i). It sends the annihilator to -i
times itself and the creator to i times itself, preserving number. It exposes
phase/adjoint errors that identity gluing cannot detect. The review includes
negative and multiple winding. General coordinate-dependent transitions,
inter-factor actions, infinite-space boundary maps and state-bundle cocycles
remain outside these finite checks.

### Operator transport does not fix state-overlap phases

U and -U act identically by conjugation on every E_ab. Their action on any
nonzero state differs by a sign. The data needed to define boundary terms in
H can therefore be insufficient for an overlap-based observation. Its
implementer and phase convention, or the method's legitimate phase ambiguity,
must be bound separately. A selected convention cannot be fitted silently
to an expected S/T table.

Likewise, a geometric cycle map does not supply a microscopic transformation
or establish the applicability of a modular method. A quarter turn fails to
preserve the period lattice generated by (3,0) and (0,2): in that period basis
its matrix has entries -2/3 and 3/2. This blocks that geometric action on the
existing rectangular example. A square geometry would additionally require
checking the complete nonuniform H. No failure of this particular route
refutes the model or rules out a separately defined MES/deformation method.

### Compound restriction must preserve intermediate exact states

For the exact one-mode boson and retained states (0,1,2), projecting
`b b_dagger` gives diag(1,2,3). Multiplying individually projected ladders
gives diag(1,2,0), introducing a false lowest state at the upper cutoff.
Both answers are Hermitian. Source-action conformance is therefore required
in addition to Hermiticity and any later eigenvector residual checks.

## Executed checks

A disposable exact checker produced 46 named checks, including source-byte
bindings and negative controls. It interpreted the candidate action trees and
compared them with directly written source occupation formulas and matrix
algebra. Both paths used the same exact scalar package; this is a scoped
source/action comparison, not independent qualification of that package.

| Domain | Denominator and result |
|---|---|
| Source bindings | All four pinned boson/model source hashes and both earlier example hashes matched; all mapped local matrices, basis entries and identity boundary actions agreed |
| Local definitions | Five local spaces resolved: one finite fermion, one ordinary qudit, and one-, two- and three-component bosons |
| Exact CCR on the occupation span | All 14 zero/positive symbolic occupation partitions across the three boson spaces passed component creation/annihilation commutators; distinct annihilators commute |
| Source ladder/number action comparison | All 55 occupation kets of total occupation at most four across those three spaces, with every component action, agreed with direct occupation formulas |
| Finite boundary transports | All 12 matrix units across three two-dimensional cases passed conjugation/corner checks and windings (-3,2), (0,0), (5,-4); every supplied generator image agreed |
| Projection | Exact compound restriction and the deliberately wrong intermediate-projection result were distinguished; the projected CCR upper-boundary correction was retained |
| Definition controls | Missing component or operation in an inactive branch, missing operator behind a zero scalar, cyclic definitions and an unguarded negative occupation were rejected |
| Meaning changes | Wrong ladder normalization, wrong twist sign, inconsistent number image, nonunitarity and noncommuting operator transports were detected |
| Opaque names | Operator, component and input-binder renaming preserved the tested actions in every space; this does not claim exhaustive renaming coverage of the surrounding example metadata |
| Scope calculations | Repulsive square-completion identity, attractive localized-state divergence, rectangular-period obstruction and distinct state phases were checked |

The 14 symbolic partitions cover zero versus strictly positive occupation
for each component; the latter variables are arbitrary positive integers.
This establishes the displayed ladder commutators on their common algebraic
domain in this review. The 55 concrete kets are a separate finite source
comparison, not an inferred upper occupation limit. Neither result establishes
a general infinite-operator-domain verifier or boson numerical convergence.

The [human view](../design/examples/local-action-boundary-cases.md#generated-review-view)
was generated from the JSON and displays all fragment actions and boundary
matrices. Its agreement with the JSON is a rendering check, not independent
scientific evidence. Disposable checker code and diagnostic output stayed
outside the checkout. No eigensolve, package execution, performance benchmark,
automatic LLM conversion or physical phase inference was performed.

## Design consequences

The complete contract needs both physical definitions and explicit handoff
responsibilities; it does not need numerical knobs, cuts or an expected
category inside H. Observation-specific data live in the existing run and
extraction contracts. First-pass feasibility, affordable screening and later
discrimination retain separate costs, coverage and return conditions.

The first common consumer profile is now concrete enough to compare proposed
implementations: finite local spaces, typed exact scalars, common reference-cell
or explicit supports, general ordered H expressions, graded assembly and
complete supported boundary maps. Ordinary bosons retain exact definitions
and a stated extension obligation. None of those consumer limits narrows the
physical Hamiltonian contract.

The examples still use different candidate serializations. Combining them
requires an explicit common encoding and new source-to-action checks; their
existing passes cannot simply be relabeled as a unified interpreter pass.
The [roadmap](../ROADMAP.md#parallel-category-to-lattice-development) owns that
next step. Packaging and public interpreter ownership remain design choices,
and hu's numerical development remains a separate implementation line.
