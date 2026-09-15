# Fermion parameter-path qualification, 2026-09-12

Four finite interacting/free fermion paths and a physical gap-closing control
pass independent complete-spectrum and measurement checks. All 304 numerical
requests, containing 45,552 returned columns, pass their unchanged ordered
energy and eigenspace criteria. This extends the earlier known-rotation
controls to varying Hamiltonians with complex hopping and fermionic grading.
It does not resolve the earlier fine-qutrit failures or qualify general
topological or autonomous-research conclusions.

## Physical inputs and independent construction

The control uses the ordinary finite-space lattice contract and the existing
spinless-fermion operators. Each periodic chain has three or four cells with
two physical sites per cell. Intra-cell hopping is -(1+delta), inter-cell
hopping is -(1-delta) exp(i theta/cells), and staggered densities have
coefficients +mu/-mu. Each nearest-neighbor interaction is
U (n_i-1/2)(n_j-1/2). The physical loop is delta=0.6 cos(phi),
mu=0.8 sin(phi), theta=0.37 pi, with U=0 or 0.4. This is a finite control
within the interacting Rice-Mele setting discussed by
[Lin et al., Physical Review B 102, 085122](https://arxiv.org/abs/2004.06325).
No literature phase assignment enters the numerical solver or proposer.

Each of the four loops uses 64 points. Production computes the complete,
unrestricted 64- or 256-dimensional spectrum at every point. At four points
per loop it also runs the existing adaptive LOBPCG-based method with both CSR
and matrix-free action, producing 32 additional partial requests. No fixed
particle-number sector or reference states enter these production solves.
The four-cell interacting case reverses the two basis factors within every
cell; Hamiltonians and all observations use that same geometry-owned order.
The complex paths use complex128, while the real closing control uses float64.

After production freezes, native QuSpin constructs every Hamiltonian
independently and standard Hermitian `eigh(evd)` computes its complete
spectrum. The basis adapter applies ordered native creation operators to
the vacuum. It derives permutations and fermionic signs without inspecting
the Hamiltonian, our JW action or any eigenvector. The free cases also use
independent one-body eigensystems: explicit Slater determinants check the
many-body ground states, and determinant overlaps check their transport.

The fixed comparisons require energy error at most 2e-10 and subspace error
at most 1e-7, using a 2e-10 reference cluster threshold. Every returned column
is checked. Complete included eigenspaces require equal spans; a partial
request cutting a cluster requires containment in the complete reference
cluster. All 304 comparisons pass. Maximum Hamiltonian-entry disagreement is
1.12e-15, ordered energy error 2.89e-14 and subspace error 2.53e-10. Maximum
returned relative residual is 2.43e-12. Free ground-state energy and Slater
state errors are below 7.11e-15 and 4.14e-15 respectively.

## Measurements and physical mesh control

At four points on every loop, the public tools measure ground-state entropy
for contiguous and alternating-site cuts, local density products, complex
end-to-end fermion correlations, a parity-string correlation and total parity.
QuSpin evaluates those observations on the actual retained state columns.
Maximum entropy disagreement is 4.14e-14 and operator-word disagreement
4.45e-16. Restricted free correlation matrices also reproduce entropy within
1.45e-14. These are graded physical subsystem and ordered-word comparisons,
not comparisons of ungraded tensor reshapes.

Public transport uses the nested 16-, 32- and 64-point paths. All twelve
scalar holonomies agree with independent native-state overlap products within
1.70e-15, and the six free holonomies with Slater determinant overlaps within
2.76e-15. Mesh changes remain visible: finite-grid transport is not promoted
to an exact continuous Berry phase.

| Cells | U | Phase at 16 points | Phase at 32 points | Phase at 64 points | Gap lower estimate between 64-point samples |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 0 | -0.916990 | -0.922437 | -0.923778 | 0.604643 |
| 3 | 0.4 | -0.957518 | -0.962727 | -0.964007 | 0.842908 |
| 4 | 0 | 1.860195 | 1.863881 | 1.864780 | 0.284438 |
| 4 | 0.4 | 1.892339 | 1.895490 | 1.896257 | 0.524053 |

The adjacent refinement differences decrease by approximately a factor of
four. This is observed finite-mesh convergence, not a fitted thermodynamic
limit or a demonstrated 1e-7 continuous-phase error.

For this explicitly given smooth path, elementary fermion hopping and
staggered-density operator norms give
L = cells sqrt([0.6(1+|exp(i theta/cells)|)]^2+0.8^2)
as an upper bound on the Hamiltonian derivative norm. Weyl's inequality
bounds the change in the finite ground/exterior gap by 2L times parameter
distance. A uniform m-point grid has nearest-point distance at most pi/m,
giving the estimate min(sampled gap lower estimates)-2 pi L/m above.
The mathematical inequality and its floating-point evaluation are distinct;
the retained numerical estimates are not outward-rounded certificates.

All four 16-point lower estimates are negative. The two four-cell estimates
are still negative at 32 points. All become positive at 64 points. Thus
positive gaps at sampled points alone would have missed a material
qualification step. This developer assessment uses the explicit path
derivative; the public measurement correctly retains its original
`intervening_gap_status` as unassessed. No model-specific gap rule is added.

The separate sixteen-point four-cell control sets mu=theta=U=0 and follows
delta=0.6 cos(phi), including exact delta=0 at two points. Both native
constructions reproduce the ground degeneracy there. Its scalar transport
can return a zero phase, but both sampled gap and source-subspace support
remain unresolved. A seemingly harmless transport value does not establish
a gapped physical loop. Across all five studies, the 45 actual observations
retain their original sources; measurement and reopening run with production
solvers and Hamiltonian compilation disabled.

## Cost, persistence and scope

Frozen numerical source `ae4ad02e` completes the whole public batch in
54.71 seconds, with peak RSS 221 MB. The independent assessment takes
5.72 seconds and peaks at 314 MB. Both processes receive four-thread
settings; these small matrices do not establish sustained four-core use or
a backend performance ranking. The declared four-GiB study ceiling is an
allocation upper bound, not measured consumption or a kill threshold.
The complete 1,958-file research corpus reopens unchanged.

Work key `numerical-ed-release-_jba1xca` retains all production and reference
arrays, scalar path comparisons, resource records, the initial malformed
probe request, corrected probe, injected native-failure controls and exact
frozen sources. The production and reference launch manifests bind the
external drivers by SHA-256. No benchmark-only owner or model dispatch is
added to the repository's live numerical chain.

The next adversarial research control supplies only a shifted coarse mesh
and its open continuous-gap question to the ordinary numerical agent.
Its unsampled answers and independent references stay outside that context.
That autonomous outcome, broader physical modular measurements, difficult
fine-direction accuracy and general numerical release remain separate work.
