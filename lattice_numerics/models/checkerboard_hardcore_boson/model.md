# Checkerboard Hard-Core-Boson Model at Filling One Quarter

## Model metadata

- Model ID: `checkerboard_hardcore_boson`
- Statistics: hard-core bosons
- Spatial dimension: two
- Boundary topology: torus
- Filling convention: \(\nu=N_b/N_c=1/4\), with
  \(N_c=L_xL_y\) and \(N_s=2N_c\)

Thus \(N_b/N_s=1/8\). This document fixes one complete real-space
coefficient convention and its Bloch translation; a figure name alone is not
a model definition.

## Lattice and boundary conditions

Use a square Bravais lattice with the source-figure orientation

\[
\mathbf a_1=(0,1)=\mathbf w_1,\qquad
\mathbf a_2=(1,0)=\mathbf w_2.
\]

Coordinate `x` runs along \(\mathbf a_1\), and `y` along
\(\mathbf a_2\). Each cell has two sublattices at

\[
\boldsymbol\tau_A=(0,0),\qquad
\boldsymbol\tau_B=\frac{\mathbf a_1+\mathbf a_2}{2}.
\]

Positions are

\[
\mathbf r(x,y,s)=x\mathbf a_1+y\mathbf a_2+\boldsymbol\tau_s,
\]

with `(x,y)` in
\(\mathbb Z_{L_x}\times\mathbb Z_{L_y}\). Both primitive directions are
periodic.

## Local Hilbert space

Each site has hard-core boson states \(|0\rangle,|1\rangle\),

\[
b_i^2=(b_i^\dagger)^2=0,\qquad
n_i=b_i^\dagger b_i\in\{0,1\}.
\]

Operators on distinct sites commute. This is not the checkerboard
spinless-fermion model.

## Canonical labels and indexing

Use `A = 0` and `B = 1`. The zero-based site index is

```text
site(x,y,s) = 2 * ((x mod Lx) + Lx * (y mod Ly)) + s
```

with inverse

```text
s = site mod 2
cell = site div 2
x = cell mod Lx
y = cell div Lx
```

Primitive label translations are

```text
T1: (x,y,s) -> (x+1,y,s)
T2: (x,y,s) -> (x,y+1,s)
```

Implementation row order is not part of model physics.

## Hamiltonian

A canonical directed channel `source -> destination` with coefficient \(J\)
means \(Jb_{\rm destination}^\dagger b_{\rm source}\), followed by its
explicit Hermitian conjugate. Generate channels before periodic aggregation.

### Complex nearest-neighbor A-B channels

For each `A(x,y)`, generate `B(x+dx,y+dy)` using

```text
NN_AB_PHASE = [
  ( 0,  0, -1),
  (-1,  0, +1),
  ( 0, -1, +1),
  (-1, -1, -1),
]
```

The third entry is \(\nu\), and the directed coefficient is

\[
J_{\rm NN}(\Delta x,\Delta y)=-t e^{i\nu\phi}.
\]

For \(\nu=+1\), the positive-phase arrow points from A to B; for
\(\nu=-1\), it points from B to A. This table is the executable version of
the alternating arrows in Fig. 2(a) of arXiv:1012.5864v2 and Fig. 4 of the
supplement to arXiv:1305.2255v1.

### Staggered real next-nearest-neighbor channels

Define resolved amplitudes

\[
t'_1=+t',\qquad t'_2=-t'.
\]

Generate the following same-sublattice positive directions:

| Source sublattice | Destination displacement | Coefficient |
| --- | --- | --- |
| A | `(+1, 0)` | \(t'_1\) |
| A | `(0, +1)` | \(t'_2\) |
| B | `(+1, 0)` | \(t'_2\) |
| B | `(0, +1)` | \(t'_1\) |

The two amplitudes are the solid/dotted staggered NNN hoppings of the primary
checkerboard model. The uniform NNN density shell used by \(V_2\) contains
the same four undirected geometric channels per cell but ignores the hopping
sign.

### Real next-next-nearest-neighbor channels

For every A and B site, generate same-sublattice destinations at

```text
NNNN_SAME = [(+1, +1), (+1, -1)]
```

with coefficient

\[
J_{\rm NNNN}=-t''.
\]

These two positive directions and their Hermitian conjugates are the dashed
curves in the source figures.

### Interactions

Use the four NN A-B channels for a uniform \(V_1n_in_j\) interaction and the
four same-sublattice axis NNN channels for a uniform \(V_2n_in_j\)
interaction. Count each generated undirected channel once before periodic
aggregation. No \(V_3\) term belongs to this model.

The full Hamiltonian is

\[
\begin{aligned}
H={}&-t\sum_{\langle i,j\rangle}
\left(e^{i\phi_{ij}}b_i^\dagger b_j+\mathrm{h.c.}\right)\\
&+\sum_{\langle\!\langle i,j\rangle\!\rangle}
t'_{ij}\left(b_i^\dagger b_j+\mathrm{h.c.}\right)\\
&-t''\sum_{\langle\!\langle\!\langle i,j\rangle\!\rangle\!\rangle}
\left(b_i^\dagger b_j+\mathrm{h.c.}\right)\\
&+V_1\sum_{\langle i,j\rangle}n_i n_j
+V_2\sum_{\langle\!\langle i,j\rangle\!\rangle}n_i n_j,
\end{aligned}
\]

where \(\phi_{ij}\) and \(t'_{ij}\) are exactly the tables above.

### Periodic-image multiplicity

The unfolded undirected counts are `4 * Nc` NN, `4 * Nc` NNN, and
`4 * Nc` NNNN channels. On small tori, different displacement channels can
fold onto the same site pair. Sum their coefficients with multiplicity; do
not deduplicate by endpoints.

### Independent Bloch identity

Use the physical-position Fourier convention

\[
b_{\mathbf k,s}=\frac1{\sqrt{N_c}}\sum_{x,y}
e^{-i\mathbf k\cdot\mathbf r(x,y,s)}b_{x,y,s}
\]

and basis `(A,B)`. Across either \(2\pi\) Brillouin-zone boundary the orbital
sewing matrix is \(G_1=G_2=\operatorname{diag}(1,-1)\). Define

\[
g=-t,\qquad u_1=+t',\qquad u_2=-t',\qquad q=-t''.
\]

The real-space tables must reproduce

\[
\begin{aligned}
H(\mathbf k)={}&
\left[(u_1+u_2)(\cos k_1+\cos k_2)
+4q\cos k_1\cos k_2\right]I\\
&+4g\cos\phi\cos(k_1/2)\cos(k_2/2)\sigma_x\\
&+4g\sin\phi\sin(k_1/2)\sin(k_2/2)\sigma_y\\
&+(u_1-u_2)(\cos k_1-\cos k_2)\sigma_z.
\end{aligned}
\]

This is Eq. (2) of arXiv:1012.5864v2 after the explicit global-sign mapping
used by the boson Hamiltonian in Eq. (2) of arXiv:1103.1686v1. For the
reference parameters, `g = 1`, `q > 0`, and the target lower band has Chern
number `-1` in this arrow and sewing convention. Reversing all NN arrows gives
`+1`; complex conjugation is not a silent equivalence.

## Physical parameters and constraints

| Name | Type | Constraint | Meaning |
| --- | --- | --- | --- |
| `Lx` | Integer | `Lx >= 2` | Cells along `w1` |
| `Ly` | Integer | `Ly >= 2` | Cells along `w2` |
| `Nb` | Integer | `4 * Nb = Lx * Ly` | Conserved boson number at one quarter per cell |
| `t` | Real | finite | Paper NN parameter; directed coefficient is `-t*phase` |
| `t_prime` | Real | finite | Magnitude with resolved `t1'=+t_prime`, `t2'=-t_prime` |
| `t_double_prime` | Real | finite | Paper NNNN parameter; coefficient is `-t_double_prime` |
| `phi` | Real | finite modulo `2*pi` | Canonical NN arrow phase |
| `V1` | Real | finite | Uniform NN density interaction |
| `V2` | Real | finite | Uniform NNN density interaction |

The filling requires `Lx * Ly` divisible by four. The fixed-particle dimension
is

\[
\dim\mathcal H_{N_b}=\binom{2L_xL_y}{N_b}.
\]

## Symmetries and conserved quantities

| Symmetry or conserved quantity | Boundary condition | Parameter condition | Generator or action | Model status |
| --- | --- | --- | --- | --- |
| Particle number | Any supported boundary | No number-nonconserving terms | \(N_b=\sum_i n_i\) | Exact conserved quantity |
| Translation `T1` | Periodic first direction | Resolved coefficient pattern invariant | Canonical site permutation | Candidate runtime symmetry; verify the resolved Hamiltonian |
| Translation `T2` | Periodic second direction | Resolved coefficient pattern invariant | Canonical site permutation | Candidate runtime symmetry; verify the resolved Hamiltonian |
| Time reversal | Any | `sin(phi) = 0` in the recorded arrow convention | Complex conjugation | Conditional candidate; verify resolved coefficients |
| Microscopic point action | Geometry-specific | Size, boundary, arrow, hopping, and interaction pattern invariant | Explicit reviewed site permutation | Never inferred from the lattice name; verify at runtime |

## Geometry-dependent identities

The `4x5` reference uses the two cuts in
`lattice_numerics/library/common/geometries/checkerboard_torus/INDEX.md`.
The odd `Ly = 5` direction is a `2|3` split, not an even half-cell formula.
Canonical translations preserve the unfolded channel tables but become
usable numerical symmetries only after resolved-map validation.

## Optional candidate topological orders

Candidate interpretation is isolated in
`lattice_numerics/models/checkerboard_hardcore_boson/topology_candidates.md`.
It is forbidden during raw calculation.

## Optional benchmark entry points

The `4x5` input profile and post-seal spectrum, MES, and Modular-S oracles are
indexed by
`lattice_numerics/models/checkerboard_hardcore_boson/benchmarks/INDEX.md`.

## Model-level validation invariants

A normalized instance must establish:

- site encode/decode bijection over exactly `2 * Lx * Ly` sites;
- legal filling and independently computed binomial dimension;
- every canonical NN, NNN, and NNNN channel exactly once before periodic
  folding, with expected multiplicity afterward;
- Hermiticity and translation invariance of the resolved coefficient map;
- agreement of direct real-space Fourier sums with the displayed Bloch matrix
  at independent momenta, including orbital sewing;
- target lower-band gap and Chern sign `-1` for the reference arrow branch;
- no band swap or post-hoc conjugation in the Chern check;
- dense-versus-matrix-free agreement on legal small tori; and
- complete, disjoint, oriented `4x5` cut site sets with cardinalities 16 and
  20 for cut-I and cut-II subsystem A.

Scientific source roles are: arXiv:1012.5864v2 Eq. (1), Eq. (2), and Fig. 2
for the one-body checkerboard convention; arXiv:1103.1686v1 Eq. (2) and
Fig. 1(b) for the hard-core-boson sign mapping and `V1,V2`; and the supplement
to arXiv:1305.2255v1 Eqs. (6)-(9) and Fig. 4 for the `nu = 1/4` benchmark.
