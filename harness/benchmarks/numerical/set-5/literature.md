# Previously reported calculations for testset 5

These are evaluator references for selected SU(2)-DMRG capability studies.
They do not prescribe an algorithm, numerical parameters or a target phase
for a blind numerical agent. See the [set scope](README.md).

| Case and paper | Method, geometry and reported bond dimension | Reported topological evidence and scope |
| --- | --- | --- |
| 501: triangular J1-J2-Jchi; Gong et al., PRB 96, 075116 | Finite SU(2) DMRG on XC/YC cylinders, mainly Ly=6,8,10, up to 4000 multiplets; separate Ly=12 nematicity study up to 6000. Fig. 5 ES at Jchi=0.2 specifies Ly=8 but no Lx. Fig. 8's low-Jchi gap scan uses YC8-24 (nominally 192 sites before sector-dependent boundary changes), optimizing the middle 8 x 16 sites; its actual edge-modified site count is not stated. | Two sectors, chiral ES and width-dependent energies. Fig. 11(c) at Jchi=0.2 has a robust odd-sector gap but a decreasing even-sector gap as the optimized length grows. No S/T or TEE fit. [Sections II-III, Figs. 5-11](https://arxiv.org/pdf/1705.00510v2). |
| 502: kagome J1-J2-J3, J1=1, J2=J3=0.5; Gong, Zhu and Sheng, Scientific Reports 4, 6317 | Finite SU(2) DMRG: N=3LxLy, e.g. Lx=24 with Ly=4,6 (288,432 sites); generally 3000/4600 multiplets. Finite U(1) flux pump: 3 x 24 x 4, up to 5000 states. | ES, C=1/2 and TEE gamma=0.34+/-0.04 from Ly=4,5,6; widest entropy extrapolated. No S/T reported at this point. [Main Figs. 2-4 and supplemental Fig. 5](https://arxiv.org/pdf/1312.4519v2). The supplement's separate convergence control up to 6144 multiplets is at J'=0.2. |
| 503: square J1-J2-Jchi; Zhang et al., PRB 109, 125146 | Finite SU(2) DMRG: cylinders of width Ly<=12, up to 6000 SU(2) multiplets (paper estimates about 24000 U(1) states); TEE fit uses Ly=6,8,10. Separately, iDMRG on Ly<=8 uses up to 3000 U(1) states. | Clockwise triangles in Eq. (1) (PDF p. 2). Finite calculation: gap, ES, TEE near ln(2)/2 at J1=1, J2=0, Jchi=1 or 1.2; the input selects Jchi=1. iDMRG: flux-pump response C=1/2, with chi=1000/3000 in Fig. 4. No S/T extraction in this paper. [Sections II-III and Figs. 3-4](https://arxiv.org/pdf/2401.07461v2). |

The reference is Gong et al., *Global phase diagram and quantum spin liquids
in a spin-1/2 triangular antiferromagnet*, PRB 96, 075116 (2017),
[arXiv:1705.00510](https://arxiv.org/pdf/1705.00510).
Its Eq. (1) defines
`H = J1 sum_NN Si.Sj + J2 sum_NNN Si.Sj + Jchi sum_clockwise_triangles Si.(Sj x Sk)`.
The retained input uses J1=1, J2=0.1, Jchi=0.2, including both elementary
triangle orientations, with unrestricted physical magnetization. The initial
finite example is a 3 x 4 periodic triangular lattice with one spin per cell;
it is not the paper's large-cylinder calculation or a required size schedule.

The representative CSL study uses finite SU(2) DMRG, not iDMRG. The additional
Ly=12, 6000-multiplet nematicity study has its own scope; it is not the stated
CSL reference's default setting. The paper's separate 36-spin torus energy
curve in Fig. 8 does not explicitly identify its solver in the inspected
text or caption; its method remains unverified. It does not supply a modular
S/T benchmark. No independent TEE fit or S/T
extraction is reported in the inspected reference.
The [database records](../literature-assets/INDEX.md#case-501) keep the ES,
low-Jchi scan, Jchi=0.2 gap study and torus curve separate.

The current project route uses finite TeNPy DMRG with Abelian charges, including
U(1) total Sz, and has no non-Abelian SU(2)-multiplet backend. A retained
SU(2) multiplet count is not a U(1) bond dimension and has no fixed conversion
factor. This capability difference does not invalidate correctly computed
U(1) results or imply that finite ED/U(1) DMRG could never identify the phase.

## Kagome Heisenberg parameter correspondence

Case 502 follows Gong, Zhu and Sheng, *Emergent Chiral Spin Liquid:
Fractional Quantum Hall Effect in a Kagome Heisenberg Model*,
Scientific Reports 4, 6317 (2014), [arXiv:1312.4519v2](https://arxiv.org/pdf/1312.4519v2),
Eq. (1): `H = J1 sum_NN Si.Sj + J2 sum_NNN Si.Sj + J3 sum_opposite_hexagon Si.Sj`.
It retains J1=1, J2=J3=0.5 and unrestricted physical magnetization.
There is no explicit scalar-chirality term. The initial finite example is a
2 x 2 periodic kagome lattice with three spins per cell, not a prescribed
simulation size or the reference's large-cylinder calculation.

The selected finite-cylinder evidence uses SU(2) DMRG for ES/entropy and
U(1) DMRG for flux insertion; the table preserves both methods. The paper's
36-spin ED MES/S calculation is at J2=J3=0.6, retained separately as
[set-2/case-210](../set-2/README.md). Neither S at 0.6 nor TEE at 0.5 is
a measurement at the other point, even when they are expected in one phase.
No S/T extraction is reported at the selected 0.5 point.

## Square chiral-spin parameter correspondence

Case 503 follows Zhang et al., *Chiral spin liquid and quantum phase diagram
of spin-1/2 J1-J2-Jchi model on the square lattice*, PRB 109, 125146 (2024),
[arXiv:2401.07461v2](https://arxiv.org/pdf/2401.07461v2), Eq. (1) on PDF p. 2:
`H = J1 sum_NN Si.Sj + J2 sum_NNN Si.Sj + Jchi sum_CW_triangles Si.(Sj x Sk)`.
The unchanged input selects J1=1, J2=0, Jchi=1, four clockwise triangles per
square, and unrestricted physical magnetization. Its 3 x 4 periodic initial
instance has twelve spins, not the paper's large cylinder or a mandated
simulation size.

The finite SU(2)-DMRG gap examples use Ly=4,6,8, the entropy intercept uses
Ly=6,8,10, and the displayed ES uses Ly=8. The lengths of these Fig. 3
cylinders are not reported in its caption/discussion. The separate Fig. 4
iDMRG ES-flow and pump use Ly=8, with 1000 and 3000 U(1) states respectively.
Keep the paper's approximate multiplet/state comparison separate from any
measured project cost or fixed conversion rule.

The deferred reference contains no extracted S/T. The 32-spin finite-ED
MES/S in Yang et al. belongs to [set-2/208-A](../set-2/literature.md):
J2=Jchi=0.5, with counterclockwise triangles. It is not a measurement at 503.
The shared [directed-convention checks](../set-2/literature.md#directed-hamiltonian-conventions)
remain valid after relocation. Current ED/U(1) investigations can still supply
useful evidence for 503; deferral selects release scope, not a mandatory solver
or a conclusion that SU(2) is necessary.
