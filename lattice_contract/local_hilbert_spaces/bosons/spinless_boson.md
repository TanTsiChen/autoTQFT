# Spinless Ordinary Boson

**Audience:** authors and consumers of Hamiltonian specifications
**Status:** active
**Purpose:** define the exact infinite one-mode Fock space and distinguish it
from every finite representation cutoff

## Identity

- Canonical local-space ID: `spinless_boson`.
- Physical interpretation: one ordinary bosonic mode.
- Exact local Hilbert space: the Fock space
  \(\mathcal F(\mathbb C)\).
- Exact local dimension: \(\aleph_0\), countably infinite.
- Statistics: ordinary boson, not hard-core boson.

An index \(x\) distinguishes abstract copies of the mode and has no geometric
meaning in this definition.

## Ordered basis

The complete ordered orthonormal basis is

\[
\bigl(|0\rangle,|1\rangle,|2\rangle,\ldots\bigr),
\qquad
|n\rangle=\frac{(b^\dagger)^n}{\sqrt{n!}}|0\rangle,
\quad n\in\mathbb N_0.
\]

There is no largest occupation state.

## Local operators

On the finite-particle basis,

\[
b|q\rangle=\sqrt q\,|q-1\rangle,\qquad
b^\dagger|q\rangle=\sqrt{q+1}\,|q+1\rangle,\qquad
n|q\rangle=q|q\rangle,
\]

where \(b|0\rangle=0\) and the number operator is
\(n=b^\dagger b\). Equivalently,

\[
b=\sum_{q=1}^{\infty}\sqrt q\,|q-1\rangle\langle q|,
\qquad
b^\dagger=\sum_{q=0}^{\infty}\sqrt{q+1}\,|q+1\rangle\langle q|.
\]

The symbol \(n\) denotes the operator; \(q\) is the occupation eigenvalue.

## Algebra across factors

For any abstract factors \(x,y\),

\[
[b_x,b_y^\dagger]=\delta_{xy}\mathbf1,\qquad
[b_x,b_y]=[b_x^\dagger,b_y^\dagger]=0.
\]

Thus all bosonic generators commute on distinct factors. On each factor,

\[
[n,b]=-b,\qquad[n,b^\dagger]=b^\dagger.
\]

The many-factor space is the ordinary tensor product of the one-mode Fock
spaces; no ordering sign is introduced.

## Adjoints and Hermiticity

The finite linear span of number states is a common dense invariant core for
the displayed unbounded operators. On their Hilbert-space domains,
\(b^\dagger\) is the adjoint of \(b\), and the number operator \(n\) is
self-adjoint. Neither \(b\) nor \(b^\dagger\) is Hermitian. The normalized
creation formula and positive square roots fix all relative Fock-state phases.

## Charges and candidate internal symmetries

- `particle_number_u1`: \(U(\theta)=e^{i\theta N}\), where
  \(N=\sum_x n_x\) on a collection of factors. It acts as
  \(b_x\mapsto e^{-i\theta}b_x\) and
  \(b_x^\dagger\mapsto e^{i\theta}b_x^\dagger\).
- `boson_parity_z2`: the \(\theta=\pi\) subgroup,
  \(P=(-1)^N\), which negates \(b_x,b_x^\dagger\) and fixes number
  operators.

These are candidate transformations only; a Hamiltonian may break them.

## Exact space versus a representation cutoff

This definition is exactly infinite-dimensional. A finite occupation bound is
a downstream representation choice, not a different reading of this model.
If a representation retains \(0\le n\le n_{\max}\), it must state
\(n_{\max}\) explicitly and use projected operators
\(b_{\mathrm{rep}}=P bP\) and
\(b_{\mathrm{rep}}^\dagger=P b^\dagger P\). They obey

\[
[b_{\mathrm{rep}},b_{\mathrm{rep}}^\dagger]
=\mathbf1-(n_{\max}+1)|n_{\max}\rangle\langle n_{\max}|,
\]

not the exact canonical commutator at the upper boundary. The finite matrix is
therefore not the exact local Hilbert space. The separate
[`hardcore_boson`](hardcore_boson.md) definition has its own exact algebra
and is not this cutoff.
