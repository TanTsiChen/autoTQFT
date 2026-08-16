# Honeycomb Hard-Core-Boson Haldane Model at Filling One Half

## Model metadata

- Model ID: `honeycomb_hardcore_boson`
- Statistics: hard-core bosons
- Spatial dimension: two
- Boundary topology: torus
- Filling convention: \(\nu=N_b/N_c=1/2\), with
  \(N_c=L_xL_y\) and \(N_s=2N_c\)

Thus \(N_b/N_s=1/4\). Here \(\nu\) always means bosons per unit cell, not
bosons per site. This document defines the full two-sublattice real-space
model independently of numerical method and representation.

## Lattice and boundary conditions

The Bravais lattice is triangular, with primitive vectors

\[
\mathbf a_1=\left(\frac{\sqrt3}{2},\frac32\right),
\qquad
\mathbf a_2=\left(-\frac{\sqrt3}{2},\frac32\right).
\]

Each unit cell `(x,y)` contains sublattices `A` and `B`, at

\[
\mathbf r_A=(0,0),\qquad \mathbf r_B=(0,1).
\]

Cell coordinates satisfy

\[
(x,y)\in\mathbb Z_{L_x}\times\mathbb Z_{L_y},
\]

and positions are

\[
\mathbf r(x,y,A)=x\mathbf a_1+y\mathbf a_2,
\qquad
\mathbf r(x,y,B)=x\mathbf a_1+y\mathbf a_2+\mathbf r_B.
\]

Both primitive directions are periodic:

\[
(x+L_x,y,s)\equiv(x,y,s),
\qquad
(x,y+L_y,s)\equiv(x,y,s).
\]

## Local Hilbert space

Each site has the hard-core local space

\[
\{|0\rangle,|1\rangle\},
\qquad b_i^2=(b_i^\dagger)^2=0,
\qquad n_i=b_i^\dagger b_i\in\{0,1\}.
\]

The particles are bosons. This is neither a spinless-fermion model nor a
soft-core Bose-Hubbard model.

## Canonical labels and indexing

Use sublattice labels `A = 0` and `B = 1`. The canonical zero-based site index
is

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

The primitive label translations are

```text
T1: (x,y,s) -> (x+1,y,s)
T2: (x,y,s) -> (x,y+1,s)
```

They obey `T1^Lx = identity`, `T2^Ly = identity`, and
`T1*T2 = T2*T1`. Implementation row order and bit encoding are not part of
this physical indexing convention.

## Hamiltonian

A directed channel `source -> destination` with coefficient \(J\) denotes

\[
J b_{\mathrm{destination}}^\dagger b_{\mathrm{source}},
\]

followed by its explicitly added Hermitian conjugate. All cell arithmetic is
periodic.

### Nearest-neighbor A-B channels

For every `A(x,y)`, generate destinations `B(x+dx,y+dy)` for

```text
NN_AB = [(0, 0), (-1, 0), (0, -1)]
```

with coefficient \(J_{\mathrm{NN}}=-t\).

### Third-neighbor A-B channels

For every `A(x,y)`, generate destinations for

```text
NNNN_AB = [(-1, -1), (-1, +1), (+1, -1)]
```

with coefficient \(J_{\mathrm{NNNN}}=-t''\). The stable shell label `NNNN`
denotes physical third-neighbor A-B bonds.

### Oriented next-nearest-neighbor channels

The positive-arrow displacements are

```text
NNN_POS = [(+1, -1), (-1, 0), (0, +1)]
```

For every listed displacement, the directed coefficient is

\[
J_{\mathrm{NNN},A}=-t'e^{+i\phi}
\]

from `A(x,y)` to `A(x+dx,y+dy)`, and

\[
J_{\mathrm{NNN},B}=-t'e^{-i\phi}
\]

from `B(x,y)` to `B(x+dx,y+dy)`. Opposite sublattice circulation gives zero
net flux through a unit cell and breaks time reversal when
\(\sin\phi\ne0\).

Reversing every NNN arrow complex-conjugates the Hamiltonian. It preserves the
spectrum and spatial entropies but reverses chirality-sensitive signs,
including the lower-band Chern number. Every chirality claim therefore records
the arrow convention.

### Periodic-image multiplicity

Generate displacement channels before combining equal periodic site pairs. On
a small torus, distinct channels may fold to the same pair; sum their
amplitudes with multiplicity. Deduplicating the pair changes the Hamiltonian.

Using these channels,

\[
\begin{aligned}
H={}&-t\sum_{\langle i,j\rangle}
  \left(b_i^\dagger b_j+\mathrm{h.c.}\right)\\
&-t'\sum_{\langle\!\langle i,j\rangle\!\rangle}
  \left(e^{i\nu_{ij}\phi}b_i^\dagger b_j+\mathrm{h.c.}\right)\\
&-t''\sum_{\langle\!\langle\!\langle i,j\rangle\!\rangle\!\rangle}
  \left(b_i^\dagger b_j+\mathrm{h.c.}\right)\\
&+V_1\sum_{\langle i,j\rangle}n_i n_j
  +\sum_i\epsilon_i n_i,
\end{aligned}
\]

where \(\nu_{ij}=+1\) on a canonical A-sublattice positive arrow,
\(\nu_{ij}=-1\) on a canonical B-sublattice positive arrow, and reverse
directions carry conjugate coefficients. The model must not be replaced by a
lowest-band projection, and the \(t''\) channel must not be omitted.

## Physical parameters and constraints

| Name | Type | Constraint | Meaning |
| --- | --- | --- | --- |
| `Lx` | Integer | `Lx >= 2` | Unit cells along the first periodic primitive direction |
| `Ly` | Integer | `Ly >= 2` | Unit cells along the second periodic primitive direction |
| `Nb` | Integer | `2 * Nb = Lx * Ly` | Conserved boson number at `nu = 1/2` per unit cell |
| `t` | Real | finite | NN hopping parameter; channel coefficient is `-t` |
| `t_prime` | Real | finite | Oriented NNN hopping magnitude |
| `t_double_prime` | Real | finite | Third-neighbor hopping parameter |
| `phi` | Real | finite modulo `2*pi` | Haldane phase in the canonical arrow convention |
| `V1` | Real | finite | Uniform NN density interaction |
| `epsilon` | Real array | one finite value per canonical site | On-site potential |

The filling constraint requires `Lx * Ly` to be even. The fixed-particle
Hilbert-space dimension is

\[
\dim\mathcal H_{N_b}=\binom{2L_xL_y}{N_b}.
\]

## Symmetries and conserved quantities

| Symmetry or conserved quantity | Boundary condition | Parameter condition | Generator or action | Model status |
| --- | --- | --- | --- | --- |
| Particle number | Any supported boundary | No number-nonconserving terms | \(N_b=\sum_i n_i\) | Exact conserved quantity |
| Translation `T1` | Periodic first direction | Coupling pattern and `epsilon` invariant under `T1` | Canonical site permutation above | Candidate runtime symmetry; verify the resolved Hamiltonian |
| Translation `T2` | Periodic second direction | Coupling pattern and `epsilon` invariant under `T2` | Canonical site permutation above | Candidate runtime symmetry; verify the resolved Hamiltonian |
| Time reversal | Any | `sin(phi) = 0` after resolved arrow convention | Complex conjugation with the corresponding local action | Conditional candidate; verify resolved coefficients |
| Point-group or microscopic rotation | Geometry-specific | Size, boundary, coupling, arrow, and on-site pattern invariant | Explicit canonical site permutation supplied by a geometry adapter | Never assumed from the lattice family; verify each instance |

In particular, the reviewed `4x4` microscopic action is not a general
honeycomb-lattice symmetry and does not appear in the model definition.

## Geometry-dependent identities

For an unfolded torus, the undirected channel counts are `3 * Nc` NN bonds,
`6 * Nc` NNN bonds, and `3 * Nc` NNNN bonds. Small periodic systems retain the
same generated-channel count before equal pairs are aggregated. Canonical
translations are commuting label permutations, but their Hamiltonian
invariance is a runtime fact under the conditions above.

## Optional candidate topological orders

Interpretive candidates are listed in
`lattice_numerics/models/honeycomb_hardcore_boson/topology_candidates.md`.
They may not select low-energy states, a vacuum label, chirality, or any
numerical branch.

## Optional benchmark entry points

Named finite-size inputs and sealed oracles are indexed by
`lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/INDEX.md`. The
canonical `4x4` values live in a benchmark profile, not this model definition.

## Model-level validation invariants

A normalized instance must establish:

- canonical site encode/decode bijection over exactly `2 * Lx * Ly` sites;
- legal filling and fixed-particle dimension;
- displacement-channel generation before periodic aggregation;
- expected unfolded channel counts and retained folded multiplicities;
- Hermiticity of the complete resolved coefficient map;
- exact particle-number conservation;
- translation invariance or failure from the actual resolved map in each
  requested direction; and
- agreement between any chirality sign and the recorded canonical arrow
  convention.
