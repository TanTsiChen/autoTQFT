# Published calculations for testset 2

These are evaluator reference calculations, with method and observable kept
together. They do not prescribe sizes, bonds or expected answers to an agent.
See the shared [notation](../README.md#published-methods-and-topological-evidence)
and [input status](README.md#entries-and-input-preparation).

## Finite ED references

Bond dimension is not applicable to every ED row below.

| Case | Geometry and size in the paper | Reported topological evidence and source |
| --- | --- | --- |
| 002: checkerboard HCB, filling 1/2 | 2 x 4 x 4 = 32 sites, 8 bosons; 2 x 3 x 6 = 36 sites, 9 bosons. | Two-state manifold/MES; Table I entropy contrasts 0.774 and 0.693 versus ln(2). Separate numerical S/T matrices are not tabulated for this case. [Zhu et al., Table I and main-text checkerboard comparison](https://arxiv.org/pdf/1305.2255). |
| 003: square Kapit-Mueller candidate | Interacting ED: 4 bosons on a 4 x 4 torus, flux 1/2 per plaquette. The 12 x 12 illustration is single-particle. | Exact Laughlin parent construction, two ground states and gap 0.566 in nearest-neighbor hopping units for the small ED example. No TEE/MES/S/T extraction. [Kapit and Mueller, Fig. 2 and accompanying text](https://arxiv.org/pdf/1005.3282). The prepared input follows this reference, correcting the slide's Harper shorthand; our precise finite gap is recorded separately in the input qualification. |
| 010: checkerboard fermion, filling 1/3 | Spectrum/gap example: 2 x 4 x 6 = 48 sites, 8 fermions. Chern example: 30 sites at U=1, V=0. | Threefold manifold, gap, flux spectral flow and total manifold Chern number 1. No TEE/MES/S/T in this paper. [Sheng et al., Figs. 2(a), 3(a)](https://www.nature.com/articles/ncomms1380). A separate 48-site entropy contrast 1.128 is in [Zhu et al., Table I](https://arxiv.org/pdf/1305.2255). |
| 011: honeycomb Moore-Read, filling 1 | 3 x 4 cells = 24 sites, 12 bosons. | Three-state manifold, MES and S; inferred quantum dimensions/fusion. MES entropy difference 0.576 versus ln(2); not an independent disk-TEE fit. No T. [Zhu et al., Figs. 1-2, Table I, Eq. (3)](https://arxiv.org/pdf/1308.3878). |
| 014: constrained kagome ring exchange, Z2 | ED on 3 x 3 x 4, 3 x 4 x 4 and 3 x 5 x 4 sites (36, 48, 60). Every hexagon has total Sz=0. Largest winding sector about 36 million states; momentum reduction about 2 million. | Eq. (3), without the extra RK interaction: four sectors/MES; torus entropy fit S(L)=2 alpha L-2 gamma at L=3,4,5 gives gamma about 0.637 versus ln(2), with fitted intercept -1.274 +/- 0.162. On the 48-site rotation-symmetric torus, Eqs. (7)-(8) give S and diagonal U with spins (1,1,1,-1), from the 2pi/3-rotation MES overlap US. U is the paper's topological-spin convention. [Sections 2-3, Fig. 3 and Eqs. (3), (6)-(8)](https://doi.org/10.1088/1742-5468/2014/08/P08012). The local-constraint input and finite ED consumer are now received; the cited larger-size phase evidence remains literature evidence, not this project's qualification. |
| 015: square Read-Rezayi, filling 3/2 | 4 x 4 sites, flux 1/2: 8 lowest-band states and 12 bosons. | Four-state manifold, gap, PES, four MES and S; Fibonacci-type quantum dimensions/fusion. Entropy contrast 0.837 versus 0.961. No T. [Zhu et al., Figs. 3-4, Table I, Eq. (5)](https://arxiv.org/pdf/1308.3878). |
| 016: checkerboard fermion, filling 1/5 | Spectrum/gap: 2 x 6 x 5 = 60 sites, 6 fermions, U=1 and varied V. Chern example: 40 sites at U=1, V=0.5. | Fivefold manifold, gap, flux spectral flow and total manifold Chern number 1; no TEE/MES/S/T. [Sheng et al., Figs. 2(b), 3(b)](https://www.nature.com/articles/ncomms1380). Do not relabel the V=0.5 example as our V=1 input. |
| 018: square Moore-Read, filling 1 | Spectra: 4 x 4, 4 x 5, 4 x 6 sites at flux 1/2, respectively 8, 10, 12 bosons. | Three-state manifold, gap/flux response; MES/S explicitly on 4 x 4. Table I entropy contrasts 0.622 (4 x 4) and 0.694 (4 x 6). No T. [Zhu et al., Table I, supplemental Figs. 5-6 and Eq. (6)](https://arxiv.org/pdf/1308.3878). |

The checkerboard band-construction reference [PRL 106, 236803](https://doi.org/10.1103/PhysRevLett.106.236803)
alone does not establish many-body fractional order; the interacting results
above come from the separate Sheng et al. paper. Likewise PES is not spatial
TEE, and a MES entropy difference is not automatically a disk subtraction.

## Spin models with finite DMRG

| Case and paper | Method, geometry and reported bond dimension | Reported topological evidence and scope |
| --- | --- | --- |
| 005: square J1-J2-Jchi; Yang, Liu and Wang, PRB 110, 224404 | ED: 32-site tilted torus. Finite SU(2) DMRG: 2L x L cylinders with L=4,6,8 (32,72,128 sites before boundary-spin removal). Kept bond count not reported in the inspected text. | ED MES/S at J2=Jchi=0.5; finite-DMRG even/odd sector ES, including L=8. No T or independent TEE fit reported. [Sections IV-V, Figs. 4-5, Eq. (7)](https://arxiv.org/pdf/2401.03434). |
| 005: supplementary same-family reference; Zhang et al., PRB 109, 125146 | Finite SU(2) DMRG: cylinders of width Ly<=12, up to 6000 SU(2) multiplets (paper estimates about 24000 U(1) states); TEE fit uses Ly=6,8,10. Separately, iDMRG on Ly<=8 uses up to 3000 U(1) states. | Finite calculation: gap, ES, TEE near ln(2)/2 at J2=0, Jchi=1 or 1.2. iDMRG: flux-pump response C=1/2, with chi=1000/3000 in Fig. 4. No S/T extraction in this paper. [Sections II-III and Figs. 3-4](https://arxiv.org/pdf/2401.07461). |
| 006: triangular J1-J2-Jchi; Gong et al., PRB 96, 075116 | Finite SU(2) DMRG on XC/YC cylinders, mainly Ly=6,8,10, up to 4000 SU(2) states. Additional Ly=12 nematicity study keeps 6000. Representative CSL ES/gap system YC8-24: 192 sites; gap optimization sweeps its middle 8 x 16 sites. | Two sectors, chiral edge ES counting, width dependence and triplet gaps at/around J2=0.1, Jchi=0.2. No extracted S/T or TEE fit. [Section II, Figs. 5-10](https://arxiv.org/pdf/1705.00510). |
| 014 reference, separate Hamiltonian Eq. (13); Zhu, Gong and Sheng, J. Stat. Mech. P08012 | Finite cylinder, open along L1 and periodic along L2; Ly=4, up to 3000 U(1) states, discarded weight below about 1e-6. Longitudinal size is not specified in the inspected section. | At Jz=Jperp=1, chiral entanglement spectrum and sector evolution under flux insertion. Sz exchange includes first/second/third neighbors; XY includes nearest neighbors only. This is not the constrained Eq. (3) Z2 TEE/S/U benchmark. [Section 4, Eq. (13) and Fig. 5](https://doi.org/10.1088/1742-5468/2014/08/P08012). |
| 017: kagome J1-J2-J3; Gong, Zhu and Sheng, Scientific Reports 4, 6317 | Finite SU(2) DMRG: N=3LxLy, e.g. Lx=24 with Ly=4,6 (288,432 sites); generally 3000/4600 multiplets, supplementary convergence up to 6144 at J'=0.2. Finite U(1) flux pump: 3 x 24 x 4, up to 5000 states. Separate ED: 36-site torus. | ED at J'=0.6: four low states (two chiralities x two topological sectors), MES/S. Finite DMRG at J'=0.5: ES, C=1/2 and TEE gamma=0.34+/-0.04 from Ly=4,5,6; widest entropy extrapolated. No T. [Main Figs. 2-4; supplemental Fig. 5 and Figs. 11-12/Eq. (10)](https://arxiv.org/pdf/1312.4519). |

The two square-spin articles are distinct references, not two names for one
calculation. The catalog DOI identifies Yang et al.; Zhang et al. supplies
additional evidence near the prepared J2=0, Jchi=1 point. Their opposite
triangle orientations are reconciled below. Finite ED
S and finite-DMRG TEE/ES are documented for this Hamiltonian family, so case
005 remains here; the supplementary iDMRG pump is labeled separately and is
not a finite-DMRG qualification claim.

For case 017, the catalog's J'=0.6 matches the ED modular example. The quoted
TEE and pump at J'=0.5 are nearby same-family evidence, not measurements at
the exact catalog point. None of these literature results upgrades this
project's pending scientific qualification.

## Directed Hamiltonian conventions

For case 005, write the chirality as `chi(i,j,k) = S_i dot (S_j cross S_k)`
with physical axes fixed. Cyclically permuting the three distinct sites
preserves chi; reversing their orientation changes its sign.

| Definition | Triangle order | Parameter mapping to the prepared clockwise template |
| --- | --- | --- |
| Prepared case 005 | Clockwise, four triangles per square | J1=1, J2=0, K=1. |
| [Zhang et al., Eq. (1) and Fig. 1](https://arxiv.org/pdf/2401.07461) | Clockwise | K=Jchi; its J2=0, Jchi=1 point has the prepared coupling convention. |
| [Yang et al., Eq. (1)](https://arxiv.org/pdf/2401.03434) | Counterclockwise | K=-Jchi at fixed coordinates. Its Eq. (7) S example uses J1=1, J2=0.5, so K=-0.5. |

A spatial reflection can instead relate the orientations, but the evaluator
must record that map and transform physical cycles and observables with it.
Neither a same-parameter comparison nor an unrecorded reflection reproduces
Yang's directed Hamiltonian. In the spin-z basis, H(-K)=H(K)*: these matrices
have identical spectra. Energy agreement and a real semion S cannot determine
handedness. Compare sign-sensitive matrix elements or appropriately mapped
observables before making a chirality claim. The prepared physical input and
completed studies keep their original definitions.

For cases 003/015/018, the Gaussian coefficient in the
[input definition](README.md#square-magnetic-input-qualification) is
`H[r,r+delta]`, multiplying `b_dagger(r) b(r+delta)`. This follows the directed
creation/annihilation convention of [Kapit and Mueller, Eqs. (1)-(2)](https://arxiv.org/pdf/1005.3282),
with the stated gauge transformation. The reverse operator takes its complex
conjugate, even at half flux: diagonal hops on an open sample can be imaginary.
Equal spectra or a real hopping matrix on a thin periodic sample do not
qualify the directed phase convention.

`autotqft.lattice.square_benchmark_test` retains independent permutation
controls for both spin-reference signs and magnetic-image controls for all
three Gaussian inputs, including reversed-direction adverse controls. These
small evaluator checks establish Hamiltonian conventions, not literature-size
topological reproduction or an autonomous research result. They and the
reference mappings stay outside the scientific agent's input. The separate
case-011 signed-reference mapping and case-003 printed-gap discrepancy remain
unresolved ([#442](https://github.com/TanTsiChen/autoTQFT/issues/442),
[#443](https://github.com/TanTsiChen/autoTQFT/issues/443)); these controls do not
settle either question.
