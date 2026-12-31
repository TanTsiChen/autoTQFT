# Numerical testset 2: finite-system literature models

This evaluator catalog contains 10 parameter entries in 10 model families.
The order groups checkerboard models, magnetic boson models, and spin models
by primary reference and physical family. Square-spin 208-A retains the
J2=Jchi=0.5 ED/MES/S reference; the J2=0, Jchi=1 SU(2)-DMRG reference formerly
numbered 208-B is now [set-5/503](../set-5/README.md).
Kagome Heisenberg retains the J2=J3=0.6 ED reference as 210;
the J2=J3=0.5 SU(2)-DMRG reference is now set-5/502. Both historical parameter pairs have
separate completed autonomous inquiries in the nineteen-input campaign at
`50ae45a97`; completion is distinct from positive scientific
qualification. See [release receiving #136](https://github.com/TanTsiChen/autoTQFT/issues/136#issuecomment-6384006385).
The physical inputs remain unchanged.

The original six models remain in [testset 1](../set-1/README.md). Projected
fermions remain in [testset 3](../set-3/README.md), and the formerly called
seventh model is [set-4/case-401](../set-4/README.md). The unidentified
honeycomb Z2 slide entry remains excluded. See the
[identifier mapping](../README.md#current-and-historical-identifiers) for
original case labels and unchanged historical studies.

The triangular chiral-spin model, previously case-209, is now
[set-5/case-501](../set-5/README.md), a deferred SU(2)-DMRG reference capability
study. Ring exchange moves from 210 to 209; kagome Heisenberg 211-A moves to
set-5/502 and 211-B becomes 210. Completed reports retain their original
identifiers and scientific conclusions. These moves change neither Hamiltonians nor physical conditions.

The model and phase names below describe literature candidates, not conclusions
of our numerical studies. This file and the manifests stay outside blind agent
workspaces. Prepare each available input through the ordinary
[`lattice-model@v2` numerical handoff](../README.md), together with its explicit
physical conditions. Use general research guidance without disclosing the
catalog name, expected phase, literature answers or successful parameter recipes.

## Entries and input preparation

[cases.json](cases.json) uses paths relative to this directory. Null paths identify pending
inputs, not failed physics or skipped passing tests. Ten entries have prepared
physical inputs, including case-209's repeated local hexagon constraints.
Input preparation is not a claim that all 10 have completed autonomous
scientific qualification.

[Previously reported calculations](literature.md) records the methods, sizes, retained
bond dimensions and actual topological observables, with source locations.

| Case | Candidate | Local space | Primary reference | Input preparation |
| --- | --- | --- | --- | --- |
| case-201 | Laughlin-1/2, checkerboard | Hard-core boson | [Wang et al., PRL 107, 146803 (2011), Eq. (2)](https://arxiv.org/pdf/1103.1686v1) | Prepared: lower-band hopping, hard-core constraint, filling 1/2, V1=V2=0. Zhu et al. (2013) supplies a supplementary entropy contrast, not the primary model definition. |
| case-202 | Laughlin-1/3, checkerboard | Fermion | [Sheng et al., Nature Communications 2, 389 (2011)](https://doi.org/10.1038/ncomms1380) | Prepared: lower-band hopping, NN U=1, NNN V=0, filling 1/3. |
| case-203 | Laughlin-1/5, checkerboard | Fermion | [Sheng et al., Nature Communications 2, 389 (2011)](https://doi.org/10.1038/ncomms1380) | Prepared: lower-band hopping, NN U=1, NNN V=1, filling 1/5. |
| case-204 | Laughlin-1/2, square Kapit-Mueller | Hard-core boson | [PRL 105, 215303 (2010)](https://doi.org/10.1103/PhysRevLett.105.215303) | Prepared: half flux, Gaussian hopping, exact hard-core constraint, band filling 1/2. The reference resolves the slide's Harper shorthand. |
| case-205 | Moore-Read / Pfaffian, honeycomb | Soft-core boson | [PRL 112, 096803 (2014)](https://doi.org/10.1103/PhysRevLett.112.096803) | Prepared: exact occupations 0,1,2 (infinite three-body repulsion); filling 1, U2=V=0. |
| case-206 | Moore-Read / Pfaffian, square | Soft-core boson | [PRL 112, 096803 (2014), supplement](https://arxiv.org/pdf/1308.3878v1) | Prepared: half flux, Gaussian hopping, occupations 0,1,2, U2=0, band filling 1. |
| case-207 | Read-Rezayi, square | Soft-core boson | [PRL 112, 096803 (2014)](https://doi.org/10.1103/PhysRevLett.112.096803) | Prepared: half flux, Gaussian hopping, occupations 0,1,2,3, U2=U3=0, band filling 3/2. |
| case-208-A | Chiral spin liquid, square | Spin-1/2 | [Yang, Liu and Wang, PRB 110, 224404, Eq. (1)](https://arxiv.org/pdf/2401.03434v2) | Newly prepared: J1=1, J2=Jchi=0.5; four counterclockwise triangles per square. |
| case-209 | Z2 spin liquid, kagome | Constrained spin-1/2 | [J. Stat. Mech. (2014) P08012](https://doi.org/10.1088/1742-5468/2014/08/P08012) | Prepared: Eq. (3) bow-tie ring exchange, with Sz=0 on each hexagon; 12/18-site ED and physical-coordinate measurements independently checked. No phase claim. |
| case-210 | Kagome J1-J2-J3 Heisenberg | Spin-1/2 | [Gong, Zhu and Sheng, Scientific Reports 4, 6317, Eq. (1)](https://arxiv.org/pdf/1312.4519v2) | Existing input: J1=1, J2=J3=0.6; same-hexagon J3. |

<details>
<summary><strong>Reference scope, exclusions and local constraints</strong></summary>

The square-lattice citation in case-204 describes Kapit and Mueller's
longer-range parent Hamiltonian. It should not be silently replaced by a
nearest-neighbor Harper model based on the slide's shorthand.
See the [original article](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.105.215303).
The correspondence for cases 205/206/207 is established below. Case-209's
local-condition input is separately qualified at the stated finite scope.

The excluded case-013 had no supplied reference or definite Hamiltonian.
The related [Gong et al. honeycomb J1-J2 study](https://arxiv.org/abs/1306.6067)
discusses a possible spin liquid or deconfined quantum critical point; it does
not identify the intended slide entry or establish it as a gapped Z2 benchmark.
It is therefore absent from the manifest. Historical identifiers remain in
the shared mapping.

The soft-core entries 205/206/207 have exact finite occupation limits from
their three-body or four-body hard constraints. They do not approximate an
unbounded canonical boson by a numerical cutoff. General-boson inputs remain
unsupported until their ED and finite-DMRG treatment is designed and qualified
under [issue #554](https://github.com/TanTsiChen/autoTQFT/issues/554); a filling
condition alone does not enable that capability. Reference size, bond dimension
and anticipated degeneracy are not imposed numerical instructions.

</details>

<details>
<summary><strong>Compare the three non-Abelian boson cases</strong></summary>

## Three non-Abelian boson cases from one reference

[Zhu et al., arXiv:1308.3878](https://arxiv.org/pdf/1308.3878), main-text
model definitions and Table I plus the supplement, supplies three distinct
model/filling pairs. All three are included: honeycomb Moore-Read (205),
square Moore-Read (206), and square Read-Rezayi (207). Different reference
sizes are studies of these cases, not additional catalog entries.

The square models use half a flux quantum per plaquette and Gaussian
long-range hopping. Filling is particle number divided by the number of
lowest-band one-particle states, not by the number of physical sites.
Infinite three-body repulsion in 206 permits exactly occupations 0,1,2;
infinite four-body repulsion in 207 permits 0,1,2,3. Use bosonic ladder
amplitudes sqrt(n), not same-dimension spin ladder operators.

The square inputs select U2=0 in 206 and U2=U3=0 in 207, with the higher-body
hard constraints enforced by their finite local spaces. Case-204 uses the
same hopping with occupations 0,1. Reference results remain evaluator
information; prepared inputs do not establish a successful autonomous study.

</details>

<details>
<summary><strong>Check the magnetic lattice input</strong></summary>

## Square magnetic input qualification

[square_inputs.py](square_inputs.py) reproducibly builds these three ordinary
contracts, using the existing finite-boson local-space constructor. The lattice
vectors are (2,0), (0,1), with sites at (0,0), (1,0): each magnetic cell contains
two physical sites and one flux quantum. The coefficient H[r,r+delta]
multiplies b_dagger(r) b(r+delta). Reversing these operator endpoints requires
the complex-conjugate coefficient. For this directed matrix element, Landau gauge gives
the phase exp[-i*pi*(2*x+dx)*dy/2], multiplying
(-1)^(dx+dy+dx*dy) exp[-pi*(dx^2+dy^2)/4]. Both orientations are included once
through the contract's Hermitian-conjugate operation. Ordinary periodicity in
this gauge implements the magnetic boundary condition. All periodic images
within the retained displacement square contribute, including self images;
there is no minimum-image replacement. Open boundaries omit outside endpoints.
This is a real-space Hamiltonian, without lowest-band projection.

The explicit displacement range is |dx|,|dy| <= 6 physical lattice spacings.
The Gaussian tail bounds the omitted one-particle absolute row sum by 2e-16;
radius 8 and independent symmetric-gauge image sums are numerical controls.
Amplitudes are written double-precision decimal approximations. This range
belongs to the physical input, not an agent execution limit. The initial
2 x 3 magnetic cells mean 4 x 3 physical sites: particle numbers are 3, 9 and 6
for 204, 207 and 206. Charge-block dimensions are 220, 116336 and 8074. Further
instances are agent choices and retain the same hopping definition and filling.

`autotqft.lattice.square_benchmark_test` checks the public handoff, filling,
bosonic occupation amplitudes, matrix-free action against independent second
quantization, half-flux plaquettes, open/cylindrical/torus boundaries, and the
exact single-particle flat band at E=-1. The smaller two-row control has extra
zero modes and is not a topological-degeneracy reference. The 4 x 4 hard-core,
four-particle example has two E=-4 ground states and a measured gap
0.5639285163 times the infinite-lattice nearest-neighbor hopping amplitude.
The paper quotes 0.566; that small difference is recorded, not described as
last-digit reproduction or used to tune the Hamiltonian. Exact parent energies,
magnetic image sums and independent matrix action are the input checks.

</details>

<details>
<summary><strong>Trace parameters and input preparation</strong></summary>

## Parameter variants and their reference evidence

The square-spin entries in sets 2 and 5 use
`H = J1 sum_NN Si.Sj + J2 sum_NNN Si.Sj + Jchi sum_triangles Si.(Sj x Sk)`.
The stored coefficient `K` is Jchi. Case 208-A follows Yang et al., Eq. (1)
(PDF p. 2), with J1=1, J2=Jchi=0.5 and counterclockwise ordered triangles.
Case 503 (historical 208-B) follows Zhang et al., Eq. (1) (PDF p. 2), with J1=1, J2=0,
Jchi=1 and clockwise triangles. Reversing the triangle order reverses the
scalar chirality: changing only the coefficient magnitudes does not produce A.
The A reference reports finite-ED S; the B reference reports finite-DMRG
TEE/ES and a separate iDMRG pump, without S/T. The literature table keeps
those calculations separate. Only 208-A remains in the first-release set;
503 is a selected deferred SU(2)-DMRG capability reference. This does not
assert that ED or U(1) DMRG could never identify its phase.

The kagome entries in sets 2 and 5 use
`H = J1 sum_NN Si.Sj + J2 sum_NNN Si.Sj + J3 sum_hexagon_opposites Si.Sj`
with J1=1, following Gong et al., Eq. (1) (PDF p. 1). J3 connects opposite
vertices of the same elementary hexagon; it does not include every pair at
that distance. There is no explicit scalar-chirality term. This is a separate
Hamiltonian from [set-4/case-401](../set-4/README.md).
The deferred [set-5/case-502](../set-5/README.md) has J2=J3=0.5, matching
the finite-DMRG ES, entropy and flux-pump examples. Case 210 retains
J2=J3=0.6, matching the 36-site ED modular example.
That ED calculation has two topological sectors and two opposite chiralities,
not four distinct anyon types. The TEE at J2=J3=0.5 is not a measurement at J2=J3=0.6.

These distinctions identify physical inputs and evaluator comparisons, not
agent instructions. The A inputs have independent spin-action and native-MPO
checks. Autonomous outcomes remain recorded at their producing scopes in
[release receiving #136](https://github.com/TanTsiChen/autoTQFT/issues/136).
Previously retained B results keep their original labels and scope.

## Newly prepared physical inputs

Cases 201/202/203 reuse the checked checkerboard hopping geometry and change
statistics, filling and interaction terms explicitly. The one-body convention
puts the nearly flat band below the dispersive band. The fermionic interacting
reference defines `H = -H0 + U sum_NN n_i n_j + V sum_NNN n_i n_j`;
its minus sign matters. The ordinary Fock basis is used, with no lowest-band
projection. See [the bosonic model definition](https://arxiv.org/pdf/1103.1686)
and [the interacting fermion paper](https://www.nature.com/articles/ncomms1380).

Case 205 has local annihilation amplitudes 1 and sqrt(2), not spin-1 ladder
amplitudes. Its three-state local space enforces the reference's exact
three-body hard constraint. It does not approximate an unconstrained boson.
The honeycomb hoppings are t=1, t'=0.6, t''=-0.58 with phase 0.4*pi,
using the same real-space signs as [set-1/case-102](../set-1/README.md). See
[the microscopic model](https://arxiv.org/pdf/1110.4980) and
[the MES reference](https://arxiv.org/pdf/1308.3878).

Cases 208-A and 210 have unrestricted physical charge lists; a
computational symmetry sector is an agent choice requiring evidence, not an injected
assumption about the ground state. Initial instances contain 12 sites for
these spin-model families. The particle cases start with 8, 12, 8 and 20 sites
for cases 201, 202, 205 and 203 respectively. These are ordinary starting
instances, not a compulsory size schedule. Particle counts scale with the
number of cells through `physical_conditions.json`.

The [directed-convention controls](literature.md#directed-hamiltonian-conventions)
check square-spin handedness and Gaussian hopping phases; matching energies
alone cannot establish either map.

Preparation checks cover public contract round trips and charge scaling,
selected exact columns against matrix-free action, independent spin exchange
and scalar-chirality action, the stated triangle orientations, bond lengths,
and the finite boson ladder. These establish input semantics, not topological order.
The fresh autonomous studies receive only normalized contracts, conditions,
ordinary operation help and general research guidance. Evaluator names,
references, target phases and these parameter explanations remain outside
research workspaces.

</details>

<details>
<summary><strong>Check the constraints in case 209</strong></summary>

## Case 209: local constraints are part of the physical problem

Full-text review of [Zhu, Gong and Sheng, J. Stat. Mech. P08012](https://doi.org/10.1088/1742-5468/2014/08/P08012),
Sections 2-3, identifies the Z2 benchmark as
`H_ring = -J_ring sum_bowties (S1+ S2- S3+ S4- + h.c.)`, restricted to
`sum_hexagon Sz = 0` for **every** elementary hexagon. The paper uses the
easy-axis effective Hamiltonian, Eq. (3), without the additional RK
interaction. Global total Sz=0 alone is insufficient. Choosing a finite
penalty or finite exchange anisotropy instead changes the scientific input.

The received `physical_conditions` profile expresses these equations through
repeated lattice domains. Case 209 supplies ordinary model and condition files,
with independent finite constrained-ED and measurement checks. Keep each local
equation in the physical handoff; a global sum, finite penalty or different
Hamiltonian would change the problem. This real-space constraint is distinct
from set 3's flat-band projection. Larger constrained calculations and general
constrained MPS remain separate qualification questions.

Section 4 studies a **different** Hamiltonian, Eq. (13): equal first-, second-
and same-hexagon third-neighbor Sz couplings, with XY exchange only on nearest
neighbors. Its finite-DMRG example at Jz=Jperp=1 studies chiral order through
entanglement spectra and flux insertion. That calculation does not supply
Z2 TEE or modular data for an unprojected replacement of case 209. The verified
ED sizes, TEE fit, modular extraction and separate DMRG settings are recorded
in [literature.md](literature.md).

</details>

<details>
<summary><strong>Use the benchmark inputs</strong></summary>

## Use and qualification

Set 1 supplies the original positive examples and conventional ordered and
disordered controls. Set 2 supplies the broader finite-system literature model
list; set 3 records the flat-band-projected fermions and set 4 the
iDMRG-dependent reference extraction. Models retained in set 1 are not
additional set-2 entries. Historical studies keep their original identities;
reusing a retained result is identified as reuse, not a new autonomous run.

Prepare pending cases individually, checking their physical action and study
conditions before autonomous use. Evaluate the actual trajectory and retained
numerical evidence against each study's stated scope. Membership does not
require every run to obtain every topological observable, prescribe ED versus
DMRG, or make all 11 parameter entries a mandatory development gate. Applicable observables,
unresolved results and stopping decisions still need scientific explanations.

The constrained case-209 input is generated by `kagome_ring_input.py`. Its
[numerical receiving](../../../../docs/reports/numerical-local-constraint-receiving-2026-10-12.md)
separates the checked finite action and physical measurements from larger-scale
basis construction, constrained MPS and autonomous phase research.

</details>
