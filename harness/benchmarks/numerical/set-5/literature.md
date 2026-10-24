# Published calculations for testset 5

These are evaluator references for selected SU(2)-DMRG capability studies.
They do not prescribe an algorithm, numerical parameters or a target phase
for a blind numerical agent. See the [set scope](README.md).

| Case and paper | Method, geometry and reported bond dimension | Reported topological evidence and scope |
| --- | --- | --- |
| 501: triangular J1-J2-Jchi; Gong et al., PRB 96, 075116 | Finite SU(2) DMRG on XC/YC cylinders, mainly Ly=6,8,10, up to 4000 SU(2) states. Additional Ly=12 nematicity study keeps 6000. Representative CSL ES/gap system YC8-24: 192 sites; gap optimization sweeps its middle 8 x 16 sites. | Two sectors, chiral edge ES counting, width dependence and triplet gaps at/around J2=0.1, Jchi=0.2. No extracted S/T or TEE fit. [Section II, Figs. 5-10](https://arxiv.org/pdf/1705.00510). |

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
CSL reference's default setting. The paper's separate 36-spin torus ED energy
study does not supply a modular S/T benchmark. No independent TEE fit or S/T
extraction is reported in the inspected reference.

The current project route uses finite TeNPy DMRG with Abelian charges, including
U(1) total Sz, and has no non-Abelian SU(2)-multiplet backend. A retained
SU(2) multiplet count is not a U(1) bond dimension and has no fixed conversion
factor. This capability difference does not invalidate correctly computed
U(1) results or imply that finite ED/U(1) DMRG could never identify the phase.
