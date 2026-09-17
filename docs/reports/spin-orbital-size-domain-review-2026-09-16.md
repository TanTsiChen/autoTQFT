# Scientific review of the spin-orbital finite-size domain

The original lattice proposer restricts its rectangular periodic family to
`L1,L2 >= 3`. This review finds a concrete scientific reason to retain that
domain: it preserves six distinct next-nearest-neighbor displacements and
avoids short-torus cancellation of the chiral hopping in the untwisted flat
gauge sector. A 2x2 extension is still a well-defined Hermitian physical
Hamiltonian, but is a substantially different finite diagnostic for that
mechanism. Numerical convenience alone does not justify changing the domain.

## Recorded rationale and independent reconstruction

The original source, generated model, construction note and subsequent checks
all retain the size restriction. They do not give an explicit argument for
excluding length two. The preserved narrative does not establish the lattice
proposer's original reason. The scientific explanation below is this review's
reconstruction; it is not attributed retrospectively to the agent.

[Yao and Lee, equation (7)](https://arxiv.org/html/1010.3724v2)
defines oriented three-site interactions, whose gauge representation supplies
next-nearest-neighbor hopping and a Dirac mass. The inspected source does not
supply this particular rectangular minimum-size rule. Our proposition concerns
the exact geometry, orientation and conventions of the retained trial, not a
universal minimum lattice size for topological order.

## What changes at length two

The original bond displacements are `s_x=-e1`, `s_y=-e2`, `s_z=0`.
Each site still has three distinct neighbors at L1,L2>=2, and every written
triad still acts on three distinct sites. The elementary hexagonal walks also
have six distinct vertices. Thus Hermiticity or the existence of those local
terms alone does not require both lengths to be at least three.

The induced same-sublattice displacements are
`+/-e1`, `+/-e2`, `+/-(e1-e2)`. At length two, `+e_i=-e_i` modulo the period.
On 2x2, the six displacements identify only three endpoints. At 2x3 or 3x2
there are five. Both lengths at least three are necessary and sufficient for
these six endpoints to remain distinct on the specified rectangular quotient:
the difference of any two listed displacement components has magnitude at
most two, so it cannot be a nonzero multiple of a period at least three.

This has an algebraic effect. In the original uniform flat gauge with
untwisted matter boundary conditions, the recorded symbol is

```text
Delta(q)/kappa = 4 [sin(q1) - sin(q2) + sin(q2-q1)].
```

For the 2x2 momentum grid, both components are 0 or pi. Every sine vanishes.
Direct real-space assembly independently gives an identically zero chiral
matrix in that sector: opposite oriented hopping contributions cancel after
periodic identification. On 3x3 they do not cancel. Its untwisted grid also
contains the two Dirac momenta of the isotropic `kappa=0` parent,
`(2pi/3,-2pi/3)` and its negative. At the retained `kappa=-0.1` they acquire
nonzero masses; these momenta are no longer gapless nodes. The grid can resolve
the masses directly within this fixed-flux representation. This commensurability
requires both lengths divisible by three; it is not guaranteed by the weaker
>=3 rule.

The cancellation is **sector-specific**. The full 2x2 physical chiral
Hamiltonian remains nonzero: its exact Pauli expansion has 72 distinct terms.
The other three flat holonomies have nonzero chiral matrices. No claim that
the entire 2x2 model loses its chiral coupling or cannot carry useful evidence
follows from the untwisted-sector cancellation.

## Exact bounded checks

Work `lattice-size-domain-audit-yme4q2c_` retains the inspection script, logs and
complete small matrices. Seven shapes are checked: 2x2, 2x3, 3x2, 2x4, 3x3,
3x4 and 4x4. Calculations use exact integer Pauli coefficients, graph incidence,
GF(2) face-boundary ranks and rational momentum coordinates. No many-body
matrix, state vector or eigensolver is constructed.

| Property | 2x2 | 3x3 |
| --- | --- | --- |
| Physical sites | 8 | 18 |
| Neighbors per vertex / sites per triad | 3 / 3 | 3 / 3 |
| Distinct vertices of each declared hexagonal face | 6 | 6 |
| Graph girth | 4 | 6 |
| Distinct next-nearest-neighbor endpoints | 3 | 6 |
| Nonzero physical chiral Pauli words | 72 | 162 |
| Nonzero entries of untwisted `dA/dkappa` | 0 | 108 |

All seven full real-space untwisted chiral matrices agree with an independently
folded version of the recorded Bloch stencil. All physical chiral expansions
are Hermitian. Face-boundary rank is `L1*L2-1` in each case, preserving the
expected number of independent plaquette boundaries. These checks assess
geometry and represented operators, not ground-state energies, flux ordering,
gap, braiding, or TQFT identification. The original source and model bytes are
unchanged; the original domain was not relaxed or submitted to numerics.

## Consequence for the research chain

Retain >=3 for the original candidate's declared research scope. It has a
defensible scientific function, while the absent explicit original rationale
remains a documentation limitation. A smaller extension may be useful for
independent implementation checks or a separately scoped finite study, but
needs its geometry, folding and inference scope made explicit. Such a result
does not automatically qualify or refute the original finite regime.

The next numerical plan should start from that scientific scope, then choose
qualified reductions, ED or DMRG and their resources. A large Hilbert space is
a method-planning question, not evidence that the model's minimum size was
mistaken. This review introduces no size rule for other models, new contract
field, mandatory derivation stage or special-case production solver.
