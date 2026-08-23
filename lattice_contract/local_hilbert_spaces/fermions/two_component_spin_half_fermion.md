# Two-Component Spin-One-Half Fermion

**Audience:** authors and consumers of Hamiltonian specifications
**Status:** active
**Purpose:** fix the two-component fermionic Fock basis, mode signs, spin
charges, and internal-symmetry candidates

## Identity

- Canonical local-space ID: `two_component_spin_half_fermion`.
- Physical interpretation: two complex fermion modes transforming as a
  spin-\(\tfrac12\) or pseudospin doublet.
- Component labels and order: \(\uparrow\prec\downarrow\).
- Exact local Hilbert space: the Fock space
  \(\mathcal F(\mathbb C^2)\).
- Exact local dimension: \(2^2=4\).
- Statistics: fermion.

An index \(x\) labels an abstract copy of this local space only.

## Ordered basis and complete sign convention

The canonical occupation ket is

\[
|n_\uparrow,n_\downarrow\rangle
=(c_\uparrow^\dagger)^{n_\uparrow}
 (c_\downarrow^\dagger)^{n_\downarrow}|\mathrm{vac}\rangle,
\qquad n_\alpha\in\{0,1\}.
\]

The complete ordered basis is

\[
\bigl(
|0,0\rangle,
|1,0\rangle,
|0,1\rangle,
|1,1\rangle
\bigr).
\]

This is increasing total occupation and then descending lexicographic
occupation in the printed component order. In this basis,

\[
c_\uparrow=
\begin{pmatrix}
0&1&0&0\\0&0&0&0\\0&0&0&1\\0&0&0&0
\end{pmatrix},\qquad
c_\downarrow=
\begin{pmatrix}
0&0&1&0\\0&0&0&-1\\0&0&0&0\\0&0&0&0
\end{pmatrix}.
\]

The minus sign in \(c_\downarrow|1,1\rangle=-|1,0\rangle\) is fixed, not
optional. The creation matrices are their Hermitian adjoints.

More generally, for the ordered component list
\((\alpha_1,\alpha_2)=(\uparrow,\downarrow)\),

\[
c_{\alpha_k}|n_1,n_2\rangle
=(-1)^{\sum_{j<k}n_j}n_k
 |n_1,\ldots,n_k-1,\ldots,n_2\rangle,
\]

\[
c_{\alpha_k}^\dagger|n_1,n_2\rangle
=(-1)^{\sum_{j<k}n_j}(1-n_k)
 |n_1,\ldots,n_k+1,\ldots,n_2\rangle.
\]

These two formulas define every local matrix element.

## Local operators and charges

For each component,

\[
n_\alpha=c_\alpha^\dagger c_\alpha,
\qquad N=n_\uparrow+n_\downarrow.
\]

The spin-\(\tfrac12\) bilinears use Pauli matrices with the explicit
\((\uparrow,\downarrow)\) order:

\[
S^a=\frac12\sum_{\alpha,\beta}
c_\alpha^\dagger\sigma^a_{\alpha\beta}c_\beta,
\]

so that

\[
S^z=\frac12(n_\uparrow-n_\downarrow),\qquad
S^+=c_\uparrow^\dagger c_\downarrow,\qquad
S^-=c_\downarrow^\dagger c_\uparrow.
\]

The charges available for later symmetry tests are \(N\), the component
numbers \(n_\uparrow,n_\downarrow\), and the spin generators \(S^a\).

## Algebra across factors and components

Choose a total order of factor labels \(x\), then order global modes
lexicographically as

\[
(x,\uparrow)\prec(x,\downarrow)\prec(y,\uparrow)
\quad\text{whenever }x\prec y.
\]

For \(p=(x,\alpha)\), the global occupation basis and both odd-operator
actions are

\[
|\{n_p\}\rangle
=\prod_p^{\mathord\prec}(c_p^\dagger)^{n_p}|\mathrm{vac}\rangle,
\]

\[
c_p|\{n\}\rangle
=(-1)^{\sum_{q\prec p}n_q}n_p|\mathbf n-\mathbf e_p\rangle,
\qquad
c_p^\dagger|\{n\}\rangle
=(-1)^{\sum_{q\prec p}n_q}(1-n_p)
 |\mathbf n+\mathbf e_p\rangle.
\]

The product is increasing in the declared total order, and
\(\mathbf e_p\) changes only occupation \(p\). This gives the complete
cross-factor convention and the CAR

\[
\{c_{x,\alpha},c_{y,\beta}^\dagger\}
=\delta_{xy}\delta_{\alpha\beta}\mathbf1,
\qquad
\{c_{x,\alpha},c_{y,\beta}\}=0,
\qquad
\{c_{x,\alpha}^\dagger,c_{y,\beta}^\dagger\}=0.
\]

Consequently, even bilinears on disjoint factors commute. On each factor,
\([S^a,S^b]=i\epsilon_{abc}S^c\), and every \(S^a\) commutes with \(N\).

## Adjoints and Hermiticity

\[
(c_\alpha)^\dagger=c_\alpha^\dagger,\quad
n_\alpha^\dagger=n_\alpha,\quad
N^\dagger=N,\quad
(S^a)^\dagger=S^a,\quad
(S^+)^\dagger=S^-.
\]

The annihilation and creation operators are not Hermitian.
The chosen vacuum phase, component order, and ordered creation product fix all
relative occupation-basis phases and every fermionic sign.

## Candidate internal symmetries

- `particle_number_u1`: \(U_N(\theta)=e^{i\theta N}\) sends
  \(c_\alpha^\dagger\mapsto e^{i\theta}c_\alpha^\dagger\) and
  \(c_\alpha\mapsto e^{-i\theta}c_\alpha\).
- `fermion_parity_z2f`: \((-1)^N\) negates every \(c_\alpha\) and
  \(c_\alpha^\dagger\) and fixes all even bilinears.
- `component_spin_su2`: for \(U\in SU(2)\), its second-quantized action is
  \(c_\alpha^\dagger\mapsto
  \sum_\beta U_{\beta\alpha}c_\beta^\dagger\) and
  \(c_\alpha\mapsto\sum_\beta U^*_{\beta\alpha}c_\beta\). Its generators are
  \(S^a\).
- `spin_u1_z`: \(U_z(\phi)=e^{-i\phi S^z}\) sends
  \(c_\uparrow^\dagger\mapsto e^{-i\phi/2}c_\uparrow^\dagger\) and
  \(c_\downarrow^\dagger\mapsto e^{i\phi/2}c_\downarrow^\dagger\), with
  annihilator phases complex-conjugated.
- `component_exchange_z2`: the unitary map
  \(c_\uparrow^\dagger\leftrightarrow c_\downarrow^\dagger\), with the vacuum
  fixed. It maps \(|1,1\rangle\mapsto-|1,1\rangle\); this sign follows from
  restoring canonical creation order.
- `time_reversal`: the antiunitary action
  \(c_\uparrow^\dagger\mapsto c_\downarrow^\dagger\),
  \(c_\downarrow^\dagger\mapsto-c_\uparrow^\dagger\), and \(i\mapsto-i\),
  with the vacuum fixed. It squares to fermion parity on the local Fock space.

No listed candidate is automatically a symmetry of a Hamiltonian.
