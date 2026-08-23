# Spinless Fermion

**Audience:** authors and consumers of Hamiltonian specifications
**Status:** active
**Purpose:** fix the one-mode fermionic basis, CAR, signs, charges, and
internal-symmetry candidates

## Identity

- Canonical local-space ID: `spinless_fermion`.
- Physical interpretation: one complex fermionic mode.
- Exact local Hilbert space: the Fock space of one mode.
- Exact local dimension: \(2\).
- Statistics: fermion.

An index \(x\) below distinguishes abstract local factors; it does not define
their geometry.

## Ordered basis

Let \(|0\rangle\) be the vacuum and define
\(|1\rangle=c^\dagger|0\rangle\). The complete ordered orthonormal basis is

\[
\bigl(|0\rangle,|1\rangle\bigr).
\]

## Local operators

In the stated basis,

\[
c=\begin{pmatrix}0&1\\0&0\end{pmatrix},\qquad
c^\dagger=\begin{pmatrix}0&0\\1&0\end{pmatrix},\qquad
n=c^\dagger c=\begin{pmatrix}0&0\\0&1\end{pmatrix}.
\]

Their complete action is

\[
c|0\rangle=0,\quad c|1\rangle=|0\rangle,\quad
c^\dagger|0\rangle=|1\rangle,\quad c^\dagger|1\rangle=0,
\quad n|q\rangle=q|q\rangle.
\]

## Fermionic ordering and algebra across factors

For any collection of factors, a specification must select a total order
\(\prec\) on the factor labels. The global occupation basis is then

\[
|\{n_x\}\rangle
=\prod_x^{\mathord\prec}(c_x^\dagger)^{n_x}|\mathrm{vac}\rangle,
\qquad n_x\in\{0,1\},
\]

where the product is written in increasing order. This convention fixes every
many-factor sign. In particular,

\[
c_x|\{n\}\rangle
=(-1)^{\sum_{y\prec x}n_y}
n_x|\ldots,n_x-1,\ldots\rangle,
\]

\[
c_x^\dagger|\{n\}\rangle
=(-1)^{\sum_{y\prec x}n_y}
(1-n_x)|\ldots,n_x+1,\ldots\rangle.
\]

Equivalently, the canonical anticommutation relations are

\[
\{c_x,c_y^\dagger\}=\delta_{xy}\mathbf1,
\qquad
\{c_x,c_y\}=\{c_x^\dagger,c_y^\dagger\}=0.
\]

Thus odd operators anticommute even when \(x\ne y\). Number and other even
operators on distinct factors commute. A Jordan--Wigner matrix realization,
if used downstream, must reproduce this order and does not replace the CAR.
On one factor,

\[
c^2=(c^\dagger)^2=0,\quad
cc^\dagger=\mathbf1-n,\quad
[n,c]=-c,\quad[n,c^\dagger]=c^\dagger.
\]

## Adjoints and Hermiticity

The symbols \(c\) and \(c^\dagger\) are an adjoint pair. The number operator
\(n=n^\dagger\) and parity operator
\((-1)^n=\mathbf1-2n\) are Hermitian. Neither \(c\) nor \(c^\dagger\) is
Hermitian. Choosing the vacuum phase and defining
\(|1\rangle=c^\dagger|0\rangle\) fixes the relative basis phase.

## Charges and candidate internal symmetries

- `particle_number_u1`: \(U(\theta)=e^{i\theta N}\), where
  \(N=\sum_x n_x\) for a collection of factors. Its action is
  \(c_x\mapsto e^{-i\theta}c_x\) and
  \(c_x^\dagger\mapsto e^{i\theta}c_x^\dagger\).
- `fermion_parity_z2f`: \(P_F=(-1)^N\). It fixes every even operator and
  sends \(c_x,c_x^\dagger\mapsto-c_x,-c_x^\dagger\). Fermion parity is also
  the intrinsic even/odd grading, even when particle-number \(U(1)\) is broken.

These transformations are local-space candidates. A Hamiltonian must check
its own terms and boundary identifications before claiming either symmetry.
