# Structure-aware reductions for four truncated lattice SOS tests

Historical audit and bounded experiment, 2026-09-05. Implementation sources
are `b2f7c255`, `9911f9d6`, and `2a20102d`; the maintained mathematical and
certificate boundary is the
[SDP ground-energy contract](../design/sdp-ground-energy-evidence-candidate.md).
This report distinguishes lossless reductions from stronger relaxations and
from numerical conditioning. It does not establish a total-energy error of
`1e-4`, scalable accuracy at that tolerance, a thermodynamic result, or a
certified two-sided energy bracket.

## Scope and comparison with QMBCertify

The four remaining difficult tests are Heisenberg 3x3, honeycomb hard-core
boson 3x2, checkerboard hard-core boson 4x2, and honeycomb spinless fermion
3x2. This experiment keeps their Hamiltonians, particle sectors, Gram bases,
and complete coefficient equations unchanged. It does not use full-sector
RDMs, full-system clusters, complete global weight-three bases, or the
complete quadratic D/Q/G extension. No ED state or energy is supplied to SOS.

The source audit used QMBCertify commit
`0b152dfcd9bcde3403aa4d967642ce5261c80712`. Its
[basis and symmetry implementation](https://github.com/wangjie212/QMBCertify/blob/0b152dfcd9bcde3403aa4d967642ce5261c80712/src/basic_function.jl)
selects structured monomials, identifies symmetry-related moments, and
Fourier-decomposes circulant blocks. Its
[ground-state implementation](https://github.com/wangjie212/QMBCertify/blob/0b152dfcd9bcde3403aa4d967642ce5261c80712/src/bound_gsp.jl)
also has optional SU(2), local stationarity, ground-state positivity, and
finite-cluster RDM constraints. Thus it is not simply a full-system solve,
but neither is its improvement due to symmetry alone. These components and
their assumptions must be separated before transfer to other models.
No source code was copied.

The associated [paper](https://arxiv.org/html/2310.05844v5) provides the
structured-moment and optimality framework. The present implementation
adopts lossless symmetry reduction, not that package's full constraint set.
Its square-lattice spatial symmetries, even-size assumptions, and real-spin
reductions cannot be transferred automatically to odd, spatially anisotropic,
or complex-hopping models.

## Exact model properties and forbidden shortcuts

All translations and the particular additional actions below were checked
coefficient by coefficient on the actual finite Hamiltonians in
[the model tests](../../prototype/sos_dmrg_comparison_models_test.py).
This is not a complete classification of point-group, gauge-dressed, or
antiunitary symmetries.

| Model and sector | Properties established by the audit | Consequence for SOS |
|---|---|---|
| Heisenberg 3x3, nine spins, N=4, Sz=1/2 | Jx=1, Jy=2/3; spin SU(2); real H; nine translations; independent x/y reflections | Use U(1), real Gram, translations; SU(2)-scalar exchange operators are a further basis-design opportunity. Axis interchange is **not** a symmetry. |
| Honeycomb boson 3x2, 12 sites, N=3 | Hard-core algebra; V1=0; flux phi=0.4 pi; six translations; inversion with A/B interchange | Retain complex moments and both sublattices. V1=0 does **not** make hard-core bosons free. |
| Checkerboard boson 4x2, 16 sites, N=2 | V1=8, V2=0; flux phi=pi/4; staggered next-neighbor hoppings; eight translations | Preserve finite interaction energy and local hopping coherences. Finite V1 does **not** imply nearest-neighbor occupation exclusion. |
| Honeycomb fermion 3x2, 12 modes, N=2 | CAR, V1=1, complex flux; six signed mode translations; inversion with A/B interchange | Preserve JW permutation signs. Select locality on the physical hopping graph, not the length of a JW Pauli string. This interacting model is not a free band problem. |

The filling labels in the model profiles are per unit cell, not per site.
They must not be interpreted as on-site half filling. Pure complex
conjugation and the tested x reflection fail for all three particle models.
The tested inversion with sublattice interchange also fails for checkerboard.
At circumference two, y -> -y is the identity, not an extra reflection.

The odd Heisenberg torus has triangles along periodic rows and columns. It
is not a bipartite unfrustrated square sample. No Marshall-sign or
frustration-free assumption is made. SU(2) proves the minimal-|Sz| sector
contains a member of every global multiplet; it does not prove the ground
spin is 1/2. It also does not permit imposing SU(2)-averaged expectation
identities on an arbitrary state in the fixed-Sz sector. In particular,
changing to a global SU(2)-averaged relaxation is not a lossless reduction
of this declared finite SDP.

## Implemented reductions and their proof boundary

The numerical backend now checks the full finite translation action on H,
the counted site set, the signed constraint list, and the family of Gram
spans before constructing a reduction. The checks are not sampled.

For translation-stable blocks, signed orbit stabilizers select all compatible
Fourier characters. Complex models retain every momentum independently;
opposite momenta are not equated. A real problem can use paired real
momentum subspaces. Translated local blocks share a representative small PSD
cone, transported by a signed coset representative. They are not combined
into a larger cone. Every invariant Gram family is representable, and each
reconstructed block is PSD; group averaging therefore proves equality of
the original and reduced optima. Full coefficient matching remains required
even when a local representative is not further stabilizer-averaged.

Fermion translation is a physical CAR mode permutation. The implementation
uses `b_i = (prod_{j<i} Z_j) c_i` to transport local ladder/Pauli words and
retain all signs. It does not enumerate sector occupation states in
production. Independent Fock-sign tests at four modes check every Pauli and
ladder word under all 24 permutations, including signed pair stabilizers.

U(1) grading means Gram blocks have definite operator charge; it does not
discard every charged operator. A charged Q still produces a neutral
`Q^dagger Q`. The algebra remains exact Pauli or CAR under JW, while the
energy scope is fixed N. Number conservation, number-sector multipliers,
and charge-block reduction are separate uses of U(1).

| Original truncated level | Words, unchanged | Original cones / largest / sum d^2 | Reduced cones / largest / sum d^2 |
|---|---:|---:|---:|
| Heisenberg triangle weight 3 | 514 | 7 / 160 / 58,882 | 31 / 36 / 12,298 |
| Honeycomb boson charge weight 1 | 37 | 3 / 26 / 1,828 | 18 / 6 / 308 |
| Checkerboard occupation pairs | 529 | 123 / 34 / 10,884 | 42 / 8 / 1,556 |
| Honeycomb fermion CAR occupation pairs | 301 | 69 / 26 / 6,052 | 30 / 8 / 1,076 |

Dimensions refer to real PSD cones; a complex Hermitian m-by-m cone is
counted through its 2m-by-2m real embedding. The 79--86 percent reduction in
sum d^2 is a structural count, not measured memory or a wall-time guarantee.
In particular, the exact compiler and certificate replayer still process
the original declared matrices and every coefficient equation.

### Exact cancellation and numerical conditioning

An initial floating Fourier assembly produced eight spurious tiny rows in
the 12-mode fermion problem. For translation-group exponent dividing 12,
the compiler now assembles unnormalized Fourier coordinates in
QQ(sqrt(3)), with checked integer accumulation, before converting to floats.
Exact zero rows cancel without a coefficient threshold; true small nonzero
coefficients remain. Other exponents and unsupported arithmetic ranges
fall back explicitly to untrusted floating assembly, retaining the full
basis. The exact certificate remains decisive in every case.

Direct Hermitian variables remove redundant equalities in the numerical
complex-cone parameterization. These changes did not eliminate the
fermion Clarabel failure. SCS is a separately declared solver choice, not a
hidden automatic replacement or a stronger relaxation.

Leaving Fourier columns unnormalized worsened SCS conditioning on the
Heisenberg test. Source `2a20102d` restores unit column norms only **after**
exact coefficient cancellation, and uses the identical positive diagonal
scaling in reconstruction. This is an invertible PSD congruence and does
not change the relaxation. The preceding `9911f9d6` Heisenberg attempt ended
without a terminal certificate under its bounded CPU envelope; it is not a
scientific result and has not been resumed from partial solver state.

## Bounded experiments and results

The matched initial experiment at `b2f7c255` used each original level with
and without translation reduction. Particle rows used Clarabel, tolerance
1e-8, denominator limit 1e7. Heisenberg used real Gram, SCS, tolerance 1e-6,
denominator limit 1e8. Both arms had 50,000 iterations available. Compilation,
repair, and replay are included in level time, but not in solver time.

| Model | Solver seconds, original -> translation | Level seconds, original -> translation |
|---|---:|---:|
| Honeycomb boson | 0.083 -> 0.027 | 7.299 -> 7.203 |
| Checkerboard | 0.471 -> 0.059 | 8.465 -> 8.266 |
| Honeycomb fermion | 0.215 -> numerical failure | 12.019 -> no certificate |
| Heisenberg | 49.259 -> 59.588 | 189.426 -> 200.850 |

These measurements do **not** establish an overall speedup. The initial
Heisenberg solve became slower even though its cones shrank; for the small
particle examples, exact processing dominates level time.

The final source is `2a20102dbb04a2b08d059eeaee948090f772f594` in a
persistent frozen checkout named `sos-structure-2a20102d`. The fresh run root
is `sos-structure-2a20102d-20260905`. A single tmux compute process runs the
four models sequentially with one-thread BLAS; a separate read-only progress
window observes `run.log`. Each particle process has a 180 CPU-second limit,
and Heisenberg has 360 CPU seconds. These are operational stops, not
scientific verdicts. No partial solver state is resumed. The expected unit
is a reopened comparison JSON and its exact problem/certificate/receipt set.

The command uses the table's original levels and `--sos-only`.
`--translation-shape` is `3x3` for Heisenberg, `3x2x2` for either honeycomb
model, and `4x2x2` for checkerboard;
`--translation-algebra fermion` only for fermions; `--real-gram` only for
Heisenberg. All retain `--solver-max-iterations 50000 --solver-progress`.
Tolerances and denominator limits match the initial experiment. Fermions
explicitly use SCS instead of Clarabel. ED and DMRG are reference data, not
rerun in this batch.

All four final runs completed and passed exact certificate replay. These are
results for the **original truncated levels**, not new best-in-hierarchy
records. Times below are solver time / full SOS level time.

| Model | Certified lower | Untrusted objective | Gap to numerical ED | Seconds |
|---|---:|---:|---:|---:|
| Heisenberg 3x3 | -3.417453486470 | -3.412812591139 | 0.091220344252 | 62.314 / 202.851 |
| Honeycomb boson 3x2 | -7.193258515000 | -7.193246880823 | 0.029453151577 | 0.048 / 7.240 |
| Checkerboard 4x2 | -4.168162342000 | -4.168042324689 | 0.077984465620 | 0.102 / 8.343 |
| Honeycomb fermion 3x2 | -4.795785888500 | -4.795497892042 | 0.015207424786 | 0.140 / 12.097 |

The numerical ED references are respectively -3.3262331422178963,
-7.163805363423418, -4.090177876380009, and -4.780578463714238. Previously
retained largest-chi DMRG estimates agree with these references to better
than 1e-12; they were not rerun here. The three particle models have identical
H and fixed-N bindings in the legacy reference rows. The legacy Heisenberg
row has **global** scope: its energy comparison with N=4 is justified by the
SU(2) minimal-|Sz| argument above, not by claiming identical scope labels.
No cross-scope artifact bracket is emitted. The checkerboard reference also
has an independent 120-dimensional two-particle reconstruction control.

The largest repair loss here is 0.004640895331 for Heisenberg, while its
untrusted numerical objective is still about 0.08658 below ED. Thus merely
improving rounding will not close the observed gap. The particle repair
losses are about 1.16e-5, 1.20e-4, and 2.88e-4, respectively. All three
objectives also remain far from ED. These differences diagnose the remaining
relaxation/conditioning work; numerical solver status does not certify the
finite-SDP optimum.

Higher previously certified bounds are not replaced just because a new
certificate is more recent. The matched `b2f7c255` baseline gives
-4.1680914246 for checkerboard and -4.7955149978 for fermions; its Heisenberg
translation arm gives -3.41745260128. The older completed honeycomb quadratic
experiment gives -7.182115370621 with a **different, richer basis**. That
artifact is preserved but the expensive quadratic route was not restarted.
It must not be used as the original 37-word level's result or counted as a
translation-only improvement.

All 12 final problem/certificate/receipt files were reopened and their
retained SHA-256 hashes checked. Each problem's bytes, H identity, and scope
match its original-basis `b2f7c255` baseline. Reopening is a persistence
check, not independent algorithmic verification. Each model directory has
`sos_dmrg_comparison_results.json` with these SHA-256 hashes:

| Model directory | Comparison JSON SHA-256 |
|---|---|
| heisenberg_square | `a40345efcc6973dc5da921fbfcb8fad61af0f83f8043458ae01d0a8cde03459b` |
| honeycomb_hardcore_boson | `b66033f501fa9031bbcd02b96f3859710528a5a7d530bf73b0bf3846962a2f7d` |
| checkerboard_hardcore_boson | `89f81411c7c148f862ccc6a831bc2b8531e060841dac9e4ee04ddc9b61911d76` |
| honeycomb_spinless_fermion | `3202b0e19f9d239203453ff294dc6909271520f9dd9786876ecb90ebe52d9a07` |

## What can actually strengthen the relaxation

Symmetry averaging preserves the existing optimum. Its principal value is
to make a deliberately richer **local** operator selection affordable.
The following are model-directed design conclusions, not implemented or
certified improvements in this experiment:

1. For Heisenberg, organize fixed-size overlapping bond/triangle/plaquette
   operators through SU(2)-scalar exchanges and local spin multiplets,
   without selecting an unproved global spin. For three spin-one-half
   sites, `I-P12-P23-P13+P12 P23+P23 P12=0` is exact. The model test verifies
   this identity. It is already contained in Pauli multiplication and is
   useful for basis organization, not a new independent constraint by
   itself. Additional positivity must involve genuinely missing local
   operator spans and preserve the original certified cone by inclusion.
2. For hard-core honeycomb, add selected density-assisted hops and short
   path/loop coherences with their full translation orbits. Complex flux
   must be retained. Stationarity constrains the divergence of currents;
   it does not say every bond current vanishes.
3. For checkerboard, the occupation-pair blocks constrain diagonal joint
   probabilities but not all two-site density-matrix coherences. Bounded
   local hopping/density blocks are a targeted direction. Keep finite-V1
   adjacent-occupation probabilities rather than imposing an exclusion
   model different from H.
4. For fermions, select bounded physical CAR clusters and density/current
   operators, transporting their signs exactly. The N=2 toy sector must
   not motivate a complete two-particle representation as the algorithm.

A concrete first local-coherence constraint for either particle algebra is

```text
|<a_i^dagger a_j>|^2 <= <n_i (1-n_j)> <(1-n_i) n_j>.
```

Its proof is positivity of the two-operator moment block for
`q_i = a_i(1-n_j)` and `q_j = a_j(1-n_i)`: the diagonal products are the
two displayed probabilities, and `q_i^dagger q_j = a_i^dagger a_j` exactly.
These q's are in the four-word physical span
`{a_i, Z_j a_i, a_j, Z_i a_j}`. All selected bond images can therefore use
independent **four-word**, fixed-charge cones, with the already implemented
translation sharing. They need not form one global quadratic cone. Exact
integer matrix controls verify these identities for both bosons and CAR.

Checking the two occupation probabilities and one-body positivity separately
does not imply this inequality: a two-mode trace-10 functional with diagonal
entries (4,1,1,4) and coherence 2 has PSD particle and hole one-body matrices,
but violates 2^2 <= 1*1. This control is not claimed to extend to a feasible
point of the full old fixed-N SDP. It identifies a nontrivial local coupling
to test, not an observed energy improvement. The new local cones have **not**
yet been added to the comparison levels.

Cluster size and motif sets would be explicit hierarchy parameters held
fixed as lattice size grows, not secretly increased until they cover the
whole test. All symmetry images and declared coefficient relations must be
retained. This is a scalable design direction, not a theorem guaranteeing
1e-4 accuracy at a fixed motif size.

Local ground-state optimality is another distinct strengthening. An
eigenstate satisfies `<i[H,A]>=0` for Hermitian A. For a sector-ground state,
`<A^dagger[H,A]>=0` holds when A preserves that sector. It fails for arbitrary
charged probes: H=N on one fermion in the N=1 sector gives
`<c^dagger[H,c]>=-1`. This counterexample is tested. Real-spin stationarity
constraints already implied by conjugation must not be counted as new
information; useful probes need a checked independence/closure analysis.

The existing contract permits multiplier operators that vanish on **every**
state of the declared sector. A commutator generally has zero **expectation**
only in stationary states and does not satisfy that role. Introducing
optimality constraints therefore requires a separately typed proof role
and replay rule. None has been smuggled into the existing subspace-zero
constraint list. This boundary is why the audit does not claim that the
remaining gaps are resolved merely by borrowing a package option.

## Validation and nonclaims

Focused controls cover exact Hamiltonian/model reconstruction, all named
finite symmetry actions, CAR signs, Gram-span closure, real and complex
momentum sectors, shared local cones, small exact-energy controls, unchanged
finite-SDP optima, exact coefficient cancellation, nonzero preservation,
integer-overflow fallback, and post-cancellation normalization. Exact PSD
and full operator-identity replay remain mandatory. Disconnected observers
and injected failures are tested without changing scientific document bytes.

The full numerical-backend regression passes at `2a20102d`, using both
Clarabel and SCS. The full model-reconstruction suite also passes with the
additional local-coherence algebra controls. Core SDP tests passed for the
earlier structural change; the final normalization does not change that
module. Focused
structural inventory and privacy checks pass. None of these tests proves
that every lattice reaches 1e-4, that the SDP optimum has been certified, or
that the reference ED/DMRG floats are exact upper certificates.
