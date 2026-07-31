# Honeycomb Hard-Core-Boson Haldane Model at Filling One Half

## Model identifier

The stable model identifier is `honeycomb_hardcore_boson`. This document
defines the full real-space two-sublattice model independently of a solver,
basis implementation, eigensolver, output format, or compute resource.

The filling convention is

\[
\nu=\frac{N_b}{N_c}=\frac12,
\qquad N_c=L_xL_y,
\qquad N_s=2N_c.
\]

Thus the site occupation is \(N_b/N_s=1/4\). The symbol \(\nu\) always means
bosons per unit cell here, not bosons per site.

## Lattice and local degrees of freedom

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

The cell coordinate satisfies

\[
(x,y)\in\mathbb Z_{L_x}\times\mathbb Z_{L_y},
\]

and the real-space positions are

\[
\mathbf r(x,y,A)=x\mathbf a_1+y\mathbf a_2,
\qquad
\mathbf r(x,y,B)=x\mathbf a_1+y\mathbf a_2+\mathbf r_B.
\]

Each site has the hard-core local Hilbert space

\[
\{|0\rangle,|1\rangle\},
\qquad b_i^2=(b_i^\dagger)^2=0,
\qquad n_i=b_i^\dagger b_i\in\{0,1\}.
\]

The particles are bosons. This is not a spinless-fermion model and not a
soft-core Bose-Hubbard model.

## Canonical bond channels

All cell arithmetic below is periodic. A directed channel `source ->
destination` with coefficient \(J\) means

\[
J b_{\mathrm{destination}}^\dagger b_{\mathrm{source}},
\]

followed by its explicitly added Hermitian conjugate.

### Nearest-neighbor A-B channels

For every `A(x,y)`, generate the three destinations

```text
NN_AB = [(0, 0), (-1, 0), (0, -1)]
```

so that `A(x,y)` is connected to `B(x+dx,y+dy)` for each listed
displacement. Each channel has coefficient

\[
J_{\mathrm{NN}}=-t.
\]

### Third-neighbor A-B channels

For every `A(x,y)`, generate

```text
NNNN_AB = [(-1, -1), (-1, +1), (+1, -1)]
```

with destinations `B(x+dx,y+dy)`. Each channel has coefficient

\[
J_{\mathrm{NNNN}}=-t''.
\]

The name `NNNN` is retained as the stable shell label for compatibility with
the model's numerical conventions; physically these are third-neighbor A-B
bonds.

### Oriented next-nearest-neighbor channels

Next-nearest-neighbor hopping connects equal sublattices. The positive-arrow
displacements are

```text
NNN_POS = [(+1, -1), (-1, 0), (0, +1)]
```

For every displacement in this list, the directed coefficient is

\[
J_{\mathrm{NNN},A}=-t'e^{+i\phi}
\]

from `A(x,y)` to `A(x+dx,y+dy)`, and

\[
J_{\mathrm{NNN},B}=-t'e^{-i\phi}
\]

from `B(x,y)` to `B(x+dx,y+dy)`. The opposite circulation on the two
sublattices gives zero net flux through a unit cell and breaks time-reversal
symmetry when \(\sin\phi\ne0\).

Reversing every NNN arrow complex-conjugates the Hamiltonian. It preserves
the spectrum and spatial entropies but reverses chirality-sensitive signs,
including the lower-band Chern number. The canonical arrow convention above
must therefore be recorded whenever a chirality sign is reported.

### Periodic-image multiplicity

Bond channels are generated from the displacement tables before equal
periodic site pairs are combined. On a small torus, distinct displacement
channels may fold onto the same ordered or unordered site pair. Their
amplitudes must be summed with multiplicity; deduplicating the site pair would
change the Hamiltonian.

For an unfolded torus with \(N_c=L_xL_y\), the undirected channel counts are
`3*Nc` NN bonds, `6*Nc` NNN bonds, and `3*Nc` NNNN bonds. For the canonical
`4x4` profile these counts are 48, 96, and 48.

## Hamiltonian

Using the channel sets above, the Hamiltonian is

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

where the directed NNN sign \(\nu_{ij}=+1\) for a canonical A-sublattice
positive arrow, \(\nu_{ij}=-1\) for a canonical B-sublattice positive arrow,
and the Hermitian-conjugate directions carry the conjugate coefficients.

The model is the complete two-sublattice real-space Hamiltonian. It must not
be replaced by a lowest-band-projected interaction model, and the \(t''\)
term must not be omitted.

## Boundary conditions and particle number

Both primitive directions are periodic:

\[
(x+L_x,y,s)\equiv(x,y,s),
\qquad
(x,y+L_y,s)\equiv(x,y,s).
\]

The Hamiltonian conserves

\[
N_b=\sum_i n_i.
\]

The target model is restricted to \(2N_b=L_xL_y\), so `Lx*Ly` must be even.
The fixed-particle Hilbert-space dimension is

\[
\dim\mathcal H_{N_b}=\binom{2L_xL_y}{N_b}.
\]

## Physical parameters

| Name | Type | Constraint | Meaning |
|---|---|---|---|
| `Lx` | Integer | `Lx >= 2` | Unit cells along the first periodic primitive direction |
| `Ly` | Integer | `Ly >= 2` | Unit cells along the second periodic primitive direction |
| `Nb` | Integer | `2 * Nb = Lx * Ly` | Conserved hard-core-boson number at filling `nu = 1/2` per unit cell |
| `t` | Real | finite | Nearest-neighbor hopping parameter; the channel coefficient is `-t` |
| `t_prime` | Real | finite | Oriented next-nearest-neighbor hopping magnitude; the channel coefficient is `-t_prime * exp(+-i*phi)` |
| `t_double_prime` | Real | finite | Third-neighbor hopping parameter; the channel coefficient is `-t_double_prime` |
| `phi` | Real | finite, modulo `2*pi` | Haldane phase in the canonical arrow convention |
| `V1` | Real | finite | Uniform nearest-neighbor density interaction |
| `epsilon` | Real array | one finite value per site | On-site potential in canonical site order |

The local state count is fixed to two and is not a tunable physical
parameter.

## Canonical reference profile

The reviewed finite-size topology profile fixes

| Quantity | Value |
|---|---:|
| `Lx` | 4 |
| `Ly` | 4 |
| `Nc` | 16 |
| `Ns` | 32 |
| `Nb` | 8 |
| `nu = Nb/Nc` | 1/2 |
| `t` | 1.0 |
| `t_prime` | 0.60 |
| `t_double_prime` | -0.58 |
| `phi` | `0.4*pi` |
| `V1` | 0.0 |
| every `epsilon[i]` | 0.0 |

The corresponding channel coefficients are `J_NN = -1.0`,
`J_NNN,A/B = -0.60 * exp(+-i*0.4*pi)`, and `J_NNNN = +0.58`. In
particular, the negative value of `t_double_prime` produces a positive
third-neighbor matrix element.

For this profile,

\[
\dim\mathcal H_{N_b}=\binom{32}{8}=10{,}518{,}300.
\]

The parameter values in this section are a named physical profile, not
generic eigensolver or resource defaults.

## Canonical site indexing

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

The primitive translations are

```text
T1: (x,y,s) -> (x+1,y,s)
T2: (x,y,s) -> (x,y+1,s)
```

They obey `T1^Lx = identity`, `T2^Ly = identity`, and `T1*T2 = T2*T1`.
When all on-site potentials are translation invariant, both translations are
symmetries of the resolved Hamiltonian.

## Compatible numerical methods

- Exact diagonalization may use the conserved particle number and both
  verified primitive translations. The reviewed representation and topology
  conventions are defined in
  `lattice_numerics/models/honeycomb_hardcore_boson/methods/ed.md`.
- DMRG is physically compatible after a separate model-owned ordering and
  torus-observable binding is reviewed. No such binding is supplied here.

Method-specific basis ordering, eigensolver controls, MES search resolution,
serialization, and execution resources are intentionally outside this model
specification.
