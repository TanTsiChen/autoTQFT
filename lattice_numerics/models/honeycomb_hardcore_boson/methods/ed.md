# Honeycomb Hard-Core-Boson ED Binding

## Authority and availability

This file binds the solver-independent model at
`lattice_numerics/models/honeycomb_hardcore_boson/model.md` to the ED contract
at `lattice_numerics/library/ed/WORKFLOW.md`. It owns model-specific basis,
symmetry, cut, and topology-observable conventions without duplicating the
physical Hamiltonian parameters.

This binding does not promote an ED implementation or execution environment.
The availability gate in `lattice_numerics/library/ed/INDEX.md` therefore
remains in force: the model may be resolved and validated, but no production
ED run may be generated or reported complete until a generic implementation
and tracked environment pass promotion review.

The current `ed-result-v1` sidecar covers the low-energy spectrum contract;
it does not yet define the fixed-particle projection, MES, or modular artifact
schemas described here. Those reusable schemas and their validators require a
separate method-library promotion before this topology pipeline is executable
inside `lattice_numerics`.

## Hard-core occupation representation

Use the local ordering `|0>`, `|1>`, where `|0>` is empty and `|1>` contains
one boson. If a Pauli-string backend represents these states as the `+1` and
`-1` eigenstates of `Z`, respectively, use

\[
n=\frac{1-Z}{2},\qquad
b^\dagger=\frac{X-iY}{2},\qquad
b=\frac{X+iY}{2}.
\]

This operator map is a representation of the hard-core-boson algebra; it does
not change the particle statistics to fermionic statistics. No Jordan-Wigner
string is introduced.

Construct hopping operators from the canonical directed bond channels in the
model specification. Preserve all displacement-channel multiplicities before
aggregating equal operator keys. The final coefficient map must be Hermitian
and must retain the complex Haldane amplitudes.

## Fixed-particle basis and bit convention

Restrict the calculation to configurations satisfying

\[
\sum_{j=0}^{N_s-1}n_j=N_b.
\]

For a bit-encoded occupation state, physical site `j` maps to integer bit
`Ns - 1 - j`:

\[
z=\sum_{j=0}^{N_s-1}n_j\,2^{N_s-1-j}.
\]

The bit value is a canonical state key. A backend may use any deterministic
row order, but it must archive or content-hash the exact ordered state list.
Every symmetry projection, full-basis reconstruction, spatial cut map, and
microscopic permutation must refer to that same ordered list.

The unsymmetrized fixed-particle dimension must equal

\[
D_{\mathrm{full}}=\binom{N_s}{N_b}.
\]

For the canonical `4x4` profile, require `Ns = 32`, `Nb = 8`, and
`D_full = 10518300` before interpreting a spectrum or entanglement result.

## Translation sectors and momentum convention

Build the two primitive site permutations from the model's canonical index:

```text
T1(site(x,y,s)) = site(x+1,y,s)
T2(site(x,y,s)) = site(x,y+1,s)
```

Translation reduction is allowed only after the resolved Hamiltonian
coefficient map is shown invariant under each permutation. The canonical
reference profile has both symmetries and therefore has all
`Lx * Ly` sectors.

Use integer sector labels

```text
0 <= q1 < Lx
0 <= q2 < Ly
```

with translation eigenvalues

\[
T_1\mapsto e^{-2\pi i q_1/L_x},
\qquad
T_2\mapsto e^{-2\pi i q_2/L_y}.
\]

When comparing with the positive-exponent momentum convention, record

\[
k_1=(-q_1)\bmod L_x,
\qquad
k_2=(-q_2)\bmod L_y.
\]

Output must retain both the raw sector labels and the mapped physical
momenta. Sum the dimensions of every enumerated sector and require equality
with `D_full`; a missing sector is not a resource optimization.

## Low-energy ground-space construction

Determine the global low-energy ordering from all allowed sectors. Do not
assume the ground sector or a two-state manifold while selecting states. A
benchmark may check those properties only after the raw spectrum and coverage
certificate have been sealed.

When two low-energy states are selected for entanglement analysis:

1. retain each source sector, sector-local eigenvector index, energy,
   residual, and reduced-basis hash;
2. project each vector to the common unsymmetrized fixed-particle basis;
3. use the particle-conserving projection, never a full unconstrained
   `2^Ns` embedding;
4. verify norms and mutual orthogonality after projection; and
5. hash the projected vectors and the common basis ordering.

The resulting orthonormal vectors are denoted `xi_1` and `xi_2`. Their
individual phases and their `U(2)` basis within a nearly degenerate subspace
are not physical observables.

## Canonical spatial cuts

The Renyi calculation uses a site partition in real space, not a particle
partition and not an orbital or band-projected partition. The two half-torus
cuts are defined only when the corresponding extent is even:

```text
cut_I  = all site(x,y,s) with 0 <= x < Lx/2
cut_II = all site(x,y,s) with 0 <= y < Ly/2
```

Both sublattices are included. Always store the actual sorted site list; a cut
name alone is insufficient.

For the canonical `4x4` profile the lists are

```text
cut_I  = [0, 1, 2, 3, 8, 9, 10, 11,
          16, 17, 18, 19, 24, 25, 26, 27]
cut_II = [0, 1, 2, 3, 4, 5, 6, 7,
          8, 9, 10, 11, 12, 13, 14, 15]
```

Each cut contains 16 sites and has two entanglement boundaries on the torus.

## Fixed-particle Renyi-2 evaluation

For a normalized vector in the common fixed-particle basis, group amplitudes
by the subsystem particle number `q`. Within each block form the coefficient
matrix `M_q`, whose rows label subsystem-A configurations and whose columns
label subsystem-B configurations in explicit deterministic orders. Then

\[
\operatorname{Tr}\rho_A^2
=\sum_q\operatorname{Tr}\left[(M_qM_q^\dagger)^2\right],
\qquad
S_2=-\ln\operatorname{Tr}\rho_A^2.
\]

Use the natural logarithm. The implementation may evaluate each block through
the smaller of `M_q M_q^dagger` and `M_q^dagger M_q`, but it must not form the
full reduced density matrix or diagonalize it merely for convenience.

Validate normalization of the Schmidt weights, nonnegative purity, and
`S2(A) = S2(B)` on legal small systems. The direct block calculation is the
reference for validating any accelerated purity-tensor contraction.

## Minimum-entangled-state search

Parameterize the normalized two-state ground subspace as

\[
|\Psi(c,\varphi)\rangle
=c|\xi_1\rangle
+\sqrt{1-c^2}e^{i\varphi}|\xi_2\rangle,
\]

with `0 <= c <= 1` and `0 <= varphi < 2*pi`. Search each cut independently.
The run configuration owns grid resolution, refinement controls, random seeds,
and optimizer bounds; this binding owns only the state parameterization and
validation semantics.

For each cut, retain the rank-four two-state purity tensor, the fixed-`q`
block-overlap matrices, the raw entropy grid, and all refined minima. A valid
two-state MES result requires:

- two independent normalized minima;
- positive local curvature and a passed neighborhood check;
- small mutual overlap;
- stable results under the declared search-resolution check; and
- agreement between tensor contraction and direct fixed-particle purity at
  independent points.

Compare entropy sets and mutual overlaps across cuts. Do not compare the raw
`(c,varphi)` coordinates as primary observables because those coordinates
change under ground-space phases and `U(2)` rotations.

## Modular-S extraction

Let each cut's two MES coefficient vectors be rows of `Z_I` and `Z_II` in the
same `xi` basis. The column coefficient matrices are

\[
C_I=Z_I^T,\qquad C_{II}=Z_{II}^T,
\]

and the raw bra-ket overlap is

\[
O_{II,I}=C_{II}^\dagger C_I.
\]

Retain the raw overlap and its singular values. If finite-size MES vectors are
not exactly orthogonal, retain separately:

- the raw branch;
- the overlap obtained after independent symmetric Lowdin
  orthogonalization of each cut basis; and
- the direct polar factor of the raw overlap.

These are diagnostics, not interchangeable replacements. A benchmark
comparison must record independent row and column permutations and phase
gauges rather than silently projecting the result to a target matrix.

The canonical oriented cut frames are

```text
cut_I:  winding (0, 1), dual (-1, 0)
cut_II: winding (1, 0), dual (0, 1)
```

in the orientation basis `(T1,T2)`. With bra `cut_II`, ket `cut_I`, and an
active transformation convention, their overlap represents the one-S word

```text
T^0 S^-1 T^0
```

with homology matrix `[[0, 1], [-1, 0]]`. This derivation must come from the
stored cut sites and oriented frames, not from the expected topological
answer.

The finite-size rank-two fusion analysis must enumerate every independently
allowed bra and ket vacuum label. For this model, a stable Modular-S gauge
class and an isomorphic `Z2` fusion ring do not by themselves distinguish the
semion from the anti-semion chirality.

## Square-torus microscopic rotation boundary

The reviewed `4x4` profile admits the canonical site permutation

```text
Q: (x,y,s) -> (x + y + delta(s,B), 1 - x, 1 - s)
```

with all coordinates reduced modulo four. It has exact order six, maps
`cut_I` to `cut_II`, and acts on homology as

```text
[[1, 1], [-1, 0]]
```

after the fixed translation compensation encoded by the site formula. A
microscopic rotation analysis must verify the site permutation, order-six
property, complete Hamiltonian coefficient-map invariance, fixed-particle row
permutation, low-energy-subspace leakage, and MES monomial alignment before
using this operator in a modular relation.

The reviewed finite-size evidence leaves two conjugate vacuum/chirality
candidates. Therefore:

- the Modular-S gauge class and fusion ring may be reported as identified;
- microscopic rotation compatibility may be reported as passed;
- the relative topological spin must remain `AMBIGUOUS`; and
- the common phase of Modular-U must remain `UNIDENTIFIED`.

Neither proximity to a semion target nor a paper value may select one of the
two surviving branches after the computation.

The explicit rotation map above is certified only for the `4x4` square torus.
Rectangular `2xL` systems may still support two-cut Modular-S diagnostics, but
they do not inherit this mapping-class operator or a claim for topological
spin or Modular-U.

## Required compatibility checks

Before interpreting topology, require independent evidence for:

- site-index encode/decode bijection and exact translation permutations;
- channel counts, periodic multiplicities, Hermiticity, and translation
  invariance of the resolved Hamiltonian;
- single-particle Bloch agreement with the same bond convention;
- equality between the sum of sector dimensions and `D_full`;
- eigenpair residuals, vector normalization, and projected ground-space
  orthogonality;
- fixed-particle cut-map coverage and Schmidt-weight normalization;
- direct-versus-tensor Renyi-2 agreement;
- two-cut MES stability and overlap diagnostics; and
- raw, Lowdin, and polar modular branches with explicit gauge records.

Model benchmarks under
`lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/` are opened only
after these raw artifacts are sealed and hashed.

## Run-specific controls

This binding does not supply an eigensolver tolerance, requested state count,
Krylov dimension, iteration bound, backend, MES grid, refinement strategy,
random seed, output path, checkpoint policy, dependency version, or resource
limit. Resolve those values through the ED workflow, run configuration, and
resource profile after the ED availability gate is satisfied.
