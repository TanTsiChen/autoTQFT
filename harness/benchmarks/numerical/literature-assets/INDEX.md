# Testset literature assets

Generated from [catalogue.json](catalogue.json). See [database usage](README.md).

5 sets; 22 parameter entries in 20 model families. 20 initial asset entries in 18 families; 18 prepared and 2 pending. 15 inspected sources, 85 scoped study records.

Order groups are literature labels, not verified category equivalence. Source claims do not certify this project's reproductions. ES/counting remains outside first-release standard measurements and acceptance.

<details>
<summary><strong>Compare literature labels, inputs and release scope</strong></summary>

| Entry | Literature order group | Initial asset | Input | Release scope |
| --- | --- | --- | --- | --- |
| [case-101: Toric code](#case-101) | Toric-code-type Z2 topological order | Yes | prepared | first_release |
| [case-102: Honeycomb hard-core boson, filling 1/2](#case-102) | Bosonic Laughlin nu=1/2 / chiral-semion order | Yes | prepared | first_release |
| [case-103: Honeycomb fermion, filling 1/3](#case-103) | Fermionic Laughlin nu=1/3 candidate | Yes | prepared | first_release |
| [case-104: Checkerboard hard-core boson, filling 1/4](#case-104) | Bosonic Laughlin nu=1/4 | Yes | prepared | first_release |
| [case-105: Ordered gapped square Ising control](#case-105) | None: Ising control | No | prepared | first_release |
| [case-106: Disordered gapped square Ising control](#case-106) | None: Ising control | No | prepared | first_release |
| [case-201: Checkerboard hard-core boson, filling 1/2](#case-201) | Bosonic Laughlin nu=1/2 / chiral-semion order | Yes | prepared | first_release |
| [case-202: Checkerboard fermion, filling 1/3](#case-202) | Fermionic Laughlin nu=1/3 candidate | Yes | prepared | first_release |
| [case-203: Checkerboard fermion, filling 1/5](#case-203) | Fermionic Laughlin nu=1/5 | Yes | prepared | first_release |
| [case-204: Square Kapit-Mueller hard-core boson, filling 1/2](#case-204) | Bosonic Laughlin nu=1/2 / chiral-semion order | Yes | prepared | first_release |
| [case-205: Honeycomb Moore-Read boson, filling 1](#case-205) | Bosonic Moore-Read nu=1 / SU(2)_2 | Yes | prepared | first_release |
| [case-206: Square Moore-Read boson, filling 1](#case-206) | Bosonic Moore-Read nu=1 / SU(2)_2 | Yes | prepared | first_release |
| [case-207: Square Read-Rezayi boson, filling 3/2](#case-207) | Bosonic Read-Rezayi nu=3/2 / SU(2)_3 | Yes | prepared | first_release |
| [case-208-A: Square chiral spin, J2=Jchi=0.5, counterclockwise](#case-208-a) | Bosonic Laughlin nu=1/2 / chiral-semion order | Yes | prepared | first_release |
| [case-209: Constrained kagome ring exchange](#case-209) | Toric-code-type Z2 topological order | Yes | prepared | first_release |
| [case-210: Kagome Heisenberg, J2=J3=0.6](#case-210) | Bosonic Laughlin nu=1/2 / chiral-semion order | Yes | prepared | first_release |
| [case-301: Projected kagome fermion, filling 1/3](#case-301) | Fermionic Laughlin nu=1/3 candidate | Yes | pending | post_first_release |
| [case-302: Projected honeycomb fermion, filling 1/3](#case-302) | Fermionic Laughlin nu=1/3 candidate | Yes | pending | post_first_release |
| [case-401: Kagome exchange and scalar chirality](#case-401) | Bosonic Laughlin nu=1/2 / chiral-semion order | Yes | prepared | post_first_release |
| [case-501: Triangular chiral spin, J2=0.1, Jchi=0.2](#case-501) | Bosonic Laughlin nu=1/2 / chiral-semion order | Yes | prepared | post_first_release |
| [case-502: Kagome Heisenberg, J2=J3=0.5](#case-502) | Bosonic Laughlin nu=1/2 / chiral-semion order | Yes | prepared | post_first_release |
| [case-503: Square chiral spin, J2=0, Jchi=1, clockwise](#case-503) | Bosonic Laughlin nu=1/2 / chiral-semion order | Yes | prepared | post_first_release |

</details>

<details>
<summary><strong>case-101 · Toric code</strong></summary>

## case-101

Toric code.

Commuting star-X and plaquette-Z stabilizers enforce a Z2 gauge constraint; noncontractible Wilson strings protect the ground-state space.

Input: **prepared**; mapping: `reference_defined`. Literature support: `analytic_control`. Project reproduction: not assessed here.

Source label: Toric-code / untwisted Z2 gauge topological order.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Analytic stabilizer/string-operator derivation; `selected_reference` | Square cellulation on a closed torus, generalized in the paper to compact orientable surfaces of genus g. {"cell_grid": "k×k", "qubits_on_edges": "2*k^2", "scope": "Arbitrary valid lattice, not one numerical size."} | ground_state_degeneracy: Exact 4-fold torus ground space; 4^g on genus g.; gap: Finite excitation gap at the unperturbed commuting point.; braiding: Analytic electric/magnetic braiding relation. | [K97](https://arxiv.org/pdf/quant-ph/9707021v1) — pp.2–8, Sections 1–2; Exact control |

Not reported in the inspected references: `numerical_size`, `DMRG_bond_dimension`.

Limits:

- No paper-specific ED lattice or DMRG bond dimension. A source formula for arbitrary k is not a largest simulated system.
- The p.5 bound Delta E>=2 is not a claim that the finite closed-torus excitation gap equals 2; stabilizer parity constraints still apply.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-102 · Honeycomb hard-core boson, filling 1/2</strong></summary>

## case-102

Honeycomb hard-core boson, filling 1/2.

Hard-core repulsion acts in a nearly flat Chern band of the extended Haldane honeycomb model; complex NNN hopping breaks time reversal while the cell has zero net flux.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Bosonic Laughlin nu=1/2 / semion order (source convention).

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 4], "physical_sites": 32, "lowest_band_orbitals": 16, "particles": 8} | low_energy_manifold: Two low states, both in momentum (0,0); two nearly orthogonal Renyi-2 MES.; MES: Pi/3 physical rotation maps cut I to cut II; overlap represents U S^-1.; S: S approximately 0.722*[[1,0.957],[0.957,-1]]. U approximately exp[-i*(2*pi/24)*0.921]*diag(1,0.999*i).; T: S approximately 0.722*[[1,0.957],[0.957,-1]]. U approximately exp[-i*(2*pi/24)*0.921]*diag(1,0.999*i).; entropy_contrast_Renyi2: Table I torus entropy contrast 0.849; density-matrix spectra in Fig.2(a). | [Z13](https://arxiv.org/pdf/1305.2255v1) — p.2 Fig.1(b), Eq.(2); p.3 modular paragraph and Table I; 32-site MES, S and U |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [3, 6], "physical_sites": 36, "lowest_band_orbitals": 18, "particles": 9} | entropy_contrast_Renyi2: Renyi-2 S_max-S_min=0.693 in Table I; entanglement-spectrum comparison in Fig.2(b).; ES: Renyi-2 S_max-S_min=0.693 in Table I; entanglement-spectrum comparison in Fig.2(b). | [Z13](https://arxiv.org/pdf/1305.2255v1) — p.3 Fig.2(b) and Table I; p.4 entropy discussion; 36-site entropy comparison |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 3], "physical_sites": 24, "lowest_band_orbitals": 12, "particles": 6}; {"unit_cells": [4, 4], "physical_sites": 32, "lowest_band_orbitals": 16, "particles": 8}; {"unit_cells": [6, 3], "physical_sites": 36, "lowest_band_orbitals": 18, "particles": 9}; {"unit_cells": [4, 5], "physical_sites": 40, "lowest_band_orbitals": 20, "particles": 10} | low_energy_manifold: Two-state GSM and gap scaling over 24/32/36/40 sites; source extrapolates a finite gap.; gap: Two-state GSM and gap scaling over 24/32/36/40 sites; source extrapolates a finite gap. | [W11](https://arxiv.org/pdf/1103.1686v1) — p.2 Fig.2(a); p.3 Fig.3(c) and Berry-curvature discussion; Zero-extra-repulsion gap and Chern study |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 4], "physical_sites": 32, "lowest_band_orbitals": 16, "particles": 8} | Chern_number: 32-site Berry curvature at V1=V2=0, with total GSM Chern C=1. | [W11](https://arxiv.org/pdf/1103.1686v1) — p.2 Fig.2(a); p.3 Fig.3(c) and Berry-curvature discussion; Zero-extra-repulsion gap and Chern study |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `related_parameter_scan` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 4], "physical_sites": 32, "lowest_band_orbitals": 16, "particles": 8} | gap: Energy gap and two low states versus W; PES retaining 3 of 8 bosons has 352 levels below gap for W<0.6.; PES: Energy gap and two low states versus W; PES retaining 3 of 8 bosons has 352 levels below gap for W<0.6.; S: MES and S/U examples at W=0.4; entropy valleys change at stronger disorder.; T: MES and S/U examples at W=0.4; entropy valleys change at stronger disorder. | [Z13](https://arxiv.org/pdf/1305.2255v1) — pp.4–5, Fig.3(a)–(f); Perturbation evidence and explicitly stated particle cut |

Not reported in the inspected references: `disk_TEE`.

Limits:

- Renyi-2 S_max-S_min on a two-boundary torus cut is compared with ln(2), not the disk TEE ln(sqrt(2)).
- The quoted S/U use the rotation-compatible 32-site torus. The 36-site entropy value does not establish a 36-site U extraction.
- Finite ED data do not constitute a theorem of thermodynamic stability.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-103 · Honeycomb fermion, filling 1/3</strong></summary>

## case-103

Honeycomb fermion, filling 1/3.

Nearest-neighbor density repulsion at one-third band filling of the extended Haldane nearly flat Chern band.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Fermionic Laughlin-type nu=1/3 state on honeycomb.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 6], "physical_sites": 48, "lowest_band_orbitals": 24, "particles": 8} | low_energy_manifold: Three low states at momenta (0,0),(0,2),(0,4); Renyi-2 MES for both noncontractible cuts.; MES: Three low states at momenta (0,0),(0,2),(0,4); Renyi-2 MES for both noncontractible cuts.; S: Numerical S close to 3-point Fourier matrix; Eq.(5) gives phases 2*pi*(0.337,0.683,0.667,0.344).; entropy_contrast_Renyi2: Table I S_max-S_min=1.125 versus ln(3). | [Z13](https://arxiv.org/pdf/1305.2255v1) — pp.2–3, Fig.1(c), Eqs.(3)–(5), Table I; 48-site modular/entropy evidence |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `related_parameter_scan` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 6], "physical_sites": 48, "lowest_band_orbitals": 24, "particles": 8} | gap: Energy and PES versus V1^a; PES retains 2 of 8 fermions and has 228 low levels for V1^a>=0.; PES: Energy and PES versus V1^a; PES retains 2 of 8 fermions and has 228 low levels for V1^a>=0.; S: S example at V1^a=0; MES valleys disappear after attraction-driven transition around V1^a between 0 and -0.5. | [Z13](https://arxiv.org/pdf/1305.2255v1) — p.4 anisotropy paragraph; p.5 Fig.3(g)–(l); Perturbation study |

Not reported in the inspected references: `T`, `disk_TEE`.

Limits:

- Do not conflate this unprojected extended-hopping model with case-302’s flattened projected Haldane model.
- Entropy contrast is torus Renyi-2, not a disk subtraction.
- No separate T reported; finite S and degeneracy do not supply a full chirality-resolved TQFT.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-104 · Checkerboard hard-core boson, filling 1/4</strong></summary>

## case-104

Checkerboard hard-core boson, filling 1/4.

Hard-core bosons plus a substantial NN density repulsion stabilize a quarter-filled fractional phase in a short-range checkerboard Chern band.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Bosonic Laughlin-type nu=1/4 state; Abelian Z4 sector fusion.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 5], "physical_sites": 40, "lowest_band_orbitals": 20, "particles": 5} | low_energy_manifold: Four low states separated by a gap; momenta (0,0),(1,0),(2,0),(3,0).; MES: Four Renyi-2 MES; cut-I states are momentum states; cut-II MES have equal-amplitude coefficients 1/2 as normalized in Eq.(8).; S: Numerical S close to S_ab=exp(-2*pi*i*a*b/4)/2; source derives d_a≈1, D=2 and Z4 fusion. | [Z13](https://arxiv.org/pdf/1305.2255v1) — p.7 Eq.(6), Fig.4, Eqs.(7)–(8); p.8 S and interpretation; 40-site quarter-filled modular study |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameter_scan_including_reference` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 5], "physical_sites": 40, "lowest_band_orbitals": 20, "particles": 5} | low_energy_manifold: Four-state manifold and gap in Fig.6(a), including V1=8,V2=0.; gap: Four-state manifold and gap in Fig.6(a), including V1=8,V2=0. | [W11](https://arxiv.org/pdf/1103.1686v1) — p.4 Fig.6(a)–(b), quarter-filling discussion; Earlier 40-site examples |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameter_and_size_not_fully_reported` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. Paper-level quarter-filled C=1 claim; a matching fixed-size integration is not specified here. | Chern_number: Paper states total four-state Chern C=1 for quarter-filled FQHE, but the plotted flow is a separate V1=1,V2=4 example. | [W11](https://arxiv.org/pdf/1103.1686v1) — p.4 Fig.6(a)–(b), quarter-filling discussion; Earlier 40-site examples |

Not reported in the inspected references: `T`, `TEE`.

Limits:

- Only one size supplies the displayed numerical S. No separate T or quarter-filled entropy-contrast number in Z13 Table I.
- W11 explicitly says quarter-filled phase regions vary more sensitively with size than half-filled ones; its conjecture about added V3 is not part of this model.
- The W11 Fig.6(b) spectral-flow point V1=1,V2=4 differs from the present V1=8,V2=0 point.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-105 · Ordered gapped square Ising control</strong></summary>

## case-105

Ordered gapped square Ising control.

Project-defined transverse-field Ising control; excluded from initial topological-model assets.

Input: **prepared**; mapping: `project_control`. Literature support: `not_applicable`. Project reproduction: not assessed here.

Limits:

- No intrinsic topological-order asset claim; retained only in complete testset statistics.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-106 · Disordered gapped square Ising control</strong></summary>

## case-106

Disordered gapped square Ising control.

Project-defined transverse-field Ising control; excluded from initial topological-model assets.

Input: **prepared**; mapping: `project_control`. Literature support: `not_applicable`. Project reproduction: not assessed here.

Limits:

- No intrinsic topological-order asset claim; retained only in complete testset statistics.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-201 · Checkerboard hard-core boson, filling 1/2</strong></summary>

## case-201

Checkerboard hard-core boson, filling 1/2.

Hard-core on-site exclusion supplies the interaction in a short-range, nearly flat checkerboard Chern band; no additional V1 or V2 is needed at this selected point.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Bosonic Laughlin-type nu=1/2 state on checkerboard.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 3], "physical_sites": 24, "lowest_band_orbitals": 12, "particles": 6}; {"unit_cells": [4, 4], "physical_sites": 32, "lowest_band_orbitals": 16, "particles": 8}; {"unit_cells": [6, 3], "physical_sites": 36, "lowest_band_orbitals": 18, "particles": 9}; {"unit_cells": [4, 5], "physical_sites": 40, "lowest_band_orbitals": 20, "particles": 10} | low_energy_manifold: Two quasi-degenerate low states; gap grows or stays finite in the reported scaling, supporting the source’s nonzero-gap extrapolation.; gap: Two quasi-degenerate low states; gap grows or stays finite in the reported scaling, supporting the source’s nonzero-gap extrapolation. | [W11](https://arxiv.org/pdf/1103.1686v1) — p.2 size paragraph and Fig.2(c); p.3 Fig.5(a), Berry-curvature discussion; Gap, correlations and scoped Chern claim |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 4], "physical_sites": 32, "lowest_band_orbitals": 16, "particles": 8} | density_structure_factor: 32-site featureless density structure factor at zero extra interactions. | [W11](https://arxiv.org/pdf/1103.1686v1) — p.2 size paragraph and Fig.2(c); p.3 Fig.5(a), Berry-curvature discussion; Gap, correlations and scoped Chern claim |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `size_not_reported` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. Paper-level half-filled checkerboard C=1 claim; no fixed-size Berry plot attributed. | Chern_number: Paper reports total GSM Chern C=1 for its half-filled FQHE; no checkerboard-specific fixed-size Berry plot is given. | [W11](https://arxiv.org/pdf/1103.1686v1) — p.2 size paragraph and Fig.2(c); p.3 Fig.5(a), Berry-curvature discussion; Gap, correlations and scoped Chern claim |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameters_not_fully_reported` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 4], "physical_sites": 32, "lowest_band_orbitals": 16, "particles": 8} | entropy_contrast_Renyi2: Torus Renyi-2 S_max-S_min=0.774, compared with ln(2). | [Z13](https://arxiv.org/pdf/1305.2255v1) — p.3 Table I; p.4 entropy definition; Supplementary half-filled checkerboard observable |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameters_not_fully_reported` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [3, 6], "physical_sites": 36, "lowest_band_orbitals": 18, "particles": 9} | entropy_contrast_Renyi2: Torus Renyi-2 S_max-S_min=0.693, compared with ln(2). | [Z13](https://arxiv.org/pdf/1305.2255v1) — p.3 Table I; p.4 entropy definition; Supplementary half-filled checkerboard observable |

Not reported in the inspected references: `S`, `T`, `disk_TEE`.

Limits:

- Single-particle band construction SGKS11 is not many-body fractional evidence.
- W11 Fig.3 Berry-curvature/flow figures are explicitly honeycomb; the checkerboard C=1 result is a paper-level claim and should not be assigned those figure sizes as if pictured for checkerboard.
- Torus Renyi-2 entropy differences do not provide an independent disk TEE or a separate S/T extraction.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-202 · Checkerboard fermion, filling 1/3</strong></summary>

## case-202

Checkerboard fermion, filling 1/3.

Nearest-neighbor repulsion reorganizes fermions in an unprojected nearly flat Chern band into a three-state fractional Hall manifold.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Fermionic Laughlin-type nu=1/3 state on checkerboard.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameter_scan_including_reference` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 6], "physical_sites": 48, "lowest_band_orbitals": 24, "particles": 8} | low_energy_manifold: Formation of a three-state low manifold at momenta (0,0),(0,2),(0,4) and separated spectrum at U=1.; gap: Formation of a three-state low manifold at momenta (0,0),(0,2),(0,4) and separated spectrum at U=1. | [S11](https://arxiv.org/pdf/1102.2658v1) — pp.2–3, Fig.2(a); 48-site spectrum |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"physical_sites": 30, "lowest_band_orbitals": 15, "particles": 5, "count_note": "Cell product and particle count follow two sites/cell and nu=1/3; Fig.3(a) does not state a cell factorization."} | spectral_flow: Flux insertion permutes the three states; accumulated Berry phase over three periods gives total manifold C=1.; Chern_number: Total three-state manifold C=1. Methods give one-state integral 0.325*2*pi as a finite-size value, not an exactly quantized individual 1/3 Chern number. | [S11](https://arxiv.org/pdf/1102.2658v1) — p.3 Fig.3(a); pp.4–5 Methods; 30-site Chern example |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameters_not_fully_reported` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [4, 6], "physical_sites": 48, "lowest_band_orbitals": 24, "particles": 8} | entropy_contrast_Renyi2: Renyi-2 S_max-S_min=1.128 versus ln(3). | [Z13](https://arxiv.org/pdf/1305.2255v1) — p.3 Table I; Additional entropy-contrast reference |

Not reported in the inspected references: `S`, `T`, `disk_TEE`.

Limits:

- The manifold total Chern is quantized; one finite-system state’s Berry integral need not be exactly 1/3.
- No TEE/MES/S/T extraction in S11; Z13 entropy contrast is distinct evidence.
- No lowest-band projection is used in this S11 ordinary Fock-space calculation.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-203 · Checkerboard fermion, filling 1/5</strong></summary>

## case-203

Checkerboard fermion, filling 1/5.

NN and NNN repulsion stabilize the lower-density fractional Hall state of an unprojected checkerboard Chern band; at U=1 a finite NNN interaction is needed.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Fermionic Laughlin-type nu=1/5 state on checkerboard.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameter_scan_including_reference` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [6, 5], "physical_sites": 60, "lowest_band_orbitals": 30, "particles": 6} | low_energy_manifold: Five low states at momenta (2,ky), ky=0,...,4; finite separation from excitations at V=1.; gap: Five low states at momenta (2,ky), ky=0,...,4; finite separation from excitations at V=1. | [S11](https://arxiv.org/pdf/1102.2658v1) — p.3 Fig.2(b) and accompanying text; 60-site spectrum at and near input point |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `related_parameter_point` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"physical_sites": 40, "lowest_band_orbitals": 20, "particles": 4, "count_note": "Cell product and particle count derived from two sites/cell and nu=1/5; Fig.3(b) does not state a factorization."} | spectral_flow: Five-period spectral/Berry continuation; total manifold C=1 and approximately 2*pi/5 accumulated phase per period.; Chern_number: Five-period spectral/Berry continuation; total manifold C=1 and approximately 2*pi/5 accumulated phase per period. | [S11](https://arxiv.org/pdf/1102.2658v1) — p.3 Fig.3(b); pp.4–5 Methods; 40-site Chern example |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `related_parameter_scan` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"physical_sites": 30, "lowest_band_orbitals": 15, "particles": 3}; {"physical_sites": 40, "lowest_band_orbitals": 20, "particles": 4}; {"unit_cells": [5, 5], "physical_sites": 50, "lowest_band_orbitals": 25, "particles": 5}; {"unit_cells": [6, 5], "physical_sites": 60, "lowest_band_orbitals": 30, "particles": 6} | phase_boundaries: Finite-size phase boundaries shown in Fig.1(b) over 30,40,50,60 sites. | [S11](https://arxiv.org/pdf/1102.2658v1) — p.2 Fig.1(b); p.3 equal-momentum example; p.4 Fig.4; Broader parameter study |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `related_parameter_scan` | Checkerboard torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [5, 5], "physical_sites": 50, "lowest_band_orbitals": 25, "particles": 5} | low_energy_spectrum: 50-site equal-momentum spectrum along the U=V scan in Fig.4, extending into strong coupling; the individual sampled coupling list is not assigned here. | [S11](https://arxiv.org/pdf/1102.2658v1) — p.2 Fig.1(b); p.3 equal-momentum example; p.4 Fig.4; Broader parameter study |

Not reported in the inspected references: `S`, `T`, `TEE`.

Limits:

- 40-site Chern example is U=1,V=0.5; do not relabel it as the prepared V=1 point.
- No TEE/MES/S/T in this primary interacting study.
- Source robustness claims and finite-size phase diagrams are not exact thermodynamic proofs.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-204 · Square Kapit-Mueller hard-core boson, filling 1/2</strong></summary>

## case-204

Square Kapit-Mueller hard-core boson, filling 1/2.

Gaussian magnetic hopping produces an exactly flat lattice lowest-Landau-level subspace; repulsive on-site interactions annihilate the sampled Laughlin state at nu=1/2. Magnetic periodization retains torus degeneracy.

Input: **prepared**; mapping: `reference_defined`. Literature support: `analytic_parent_and_finite_numerical_evidence`. Project reproduction: not assessed here.

Source label: Bosonic Laughlin nu=1/2, exact Kapit–Mueller parent construction.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Analytic sampled-LLL parent-Hamiltonian construction; `analytical_family` | Infinite square lattice and finite magneto-periodic torus. {"scope": "General compatible lattice and flux, not a single ED size."} | one_particle_band: LLL-like single-particle states are exact degenerate eigenfunctions.; exact_parent_state: Bosonic Laughlin wavefunction Eq.(8) is an exact highest-density zero-interaction-energy ground state; torus form Eq.(11) has two independent sectors for p=2.; ground_state_degeneracy: Bosonic Laughlin wavefunction Eq.(8) is an exact highest-density zero-interaction-energy ground state; torus form Eq.(11) has two independent sectors for p=2. | [KM10](https://arxiv.org/pdf/1005.3282v2) — pp.2–3 Eqs.(3)–(11); Analytical result |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Square magnetic torus at flux phi=1/2 per plaquette; Lx×Ly denotes the physical-site grid; N_phi=Lx*Ly/2 lowest-band states; nu=N_bosons/N_phi. {"physical_sites": 16, "lowest_band_orbitals": 8, "particles": 4, "grid": [4, 4], "count_note": "N_phi=8 from phi*16; boson count 4 explicitly stated in Fig.2."} | low_energy_manifold: First 100 eigenvalues; two Laughlin ground states at energy -4 in source t units.; gap: Printed excitation gap 0.566*t_nn. | [KM10](https://arxiv.org/pdf/1005.3282v2) — p.3 Fig.2 and following text; p.3–4 gap discussion; 4-boson interacting example |
| Single-particle diagonalization; `one_particle_construction_control` | 12×12 periodic square lattice, phi=1/3. {"physical_sites": 144, "lowest_band_orbitals": 48, "particles": 1, "grid": [12, 12], "count_note": "48 LLL states = phi*N_sites; this is a one-particle calculation."} | one_particle_band: Lowest 1/3 of the full-Gaussian one-particle eigenvalues are degenerate; bandwidth comparison of hopping truncations. | [KM10](https://arxiv.org/pdf/1005.3282v2) — p.2 Fig.1; Single-particle band illustration |

Not reported in the inspected references: `S`, `T`, `TEE`.

Limits:

- The 12×12 illustration is single-particle at phi=1/3; it is not a 144-site interacting ED run.
- Exact ground-state wavefunction and degeneracy do not prove a thermodynamic many-body gap.
- Keep the long-range Kapit–Mueller model distinct from nearest-neighbor Harper/Hofstadter hopping.
- Prepared Gaussian hopping uses |dx|,|dy|<=6 and decimal coefficients, with an omitted one-particle absolute row-sum bound 2e-16 in the input documentation; the paper parent has infinite range. This catalogue does not turn that approximation into an exact parent theorem.
- The paper reports gap 0.566 in nearest-neighbor hopping units. The separately retained project value differs by about 0.366%; issue #443 was closed as not planned, with no demonstrated implementation defect. Exact printed-value agreement is not an active development requirement.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-205 · Honeycomb Moore-Read boson, filling 1</strong></summary>

## case-205

Honeycomb Moore-Read boson, filling 1.

A nearly flat honeycomb Chern band plus an exact on-site three-body exclusion favors the bosonic Pfaffian state; ordinary boson Fock amplitudes retained.

Input: **prepared**; mapping: `convention_review_required`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Bosonic Moore–Read/Pfaffian nu=1 on honeycomb (source SU(2)_2 comparison).

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `convention_and_parameters_not_fully_resolved` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"unit_cells": [3, 4], "physical_sites": 24, "lowest_band_orbitals": 12, "particles": 12} | MES: Three MES from von Neumann entropy minimization, with orthogonality to the first MES used to find others.; S: Numerical S in Eq.(3), D≈2.033 and d_sigma≈1.463; Verlinde-derived sigma×sigma≈1.005*1+1.056*psi+0.096*sigma.; fusion_from_S: Numerical S in Eq.(3), D≈2.033 and d_sigma≈1.463; Verlinde-derived sigma×sigma≈1.005*1+1.056*psi+0.096*sigma.; entropy_contrast_von_Neumann: MES entropy delta=S3-(S1+S2)/2=0.576, compared with ln(2). | [Z14](https://arxiv.org/pdf/1308.3878v1) — p.2 Fig.2; p.3 Table I, Eqs.(3)–(4a); Honeycomb S/fusion and entropy |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"physical_sites": 20, "lowest_band_orbitals": 10, "particles": 10}; {"physical_sites": 24, "lowest_band_orbitals": 12, "particles": 12}; {"physical_sites": 28, "lowest_band_orbitals": 14, "particles": 14} | low_energy_manifold: Three-state manifold and spectrum-gap finite-size scaling over 20/24/28 sites; source argues survival in the thermodynamic limit.; gap: Three-state manifold and spectrum-gap finite-size scaling over 20/24/28 sites; source argues survival in the thermodynamic limit. | [W12](https://arxiv.org/pdf/1110.4980v3) — p.2 Fig.2(a)–(b) and Low energy spectrum text; Earlier gap support |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"physical_sites": 24, "lowest_band_orbitals": 12, "particles": 12} | spectral_flow: Three-state manifold remains separated through the plotted boundary twist. | [W12](https://arxiv.org/pdf/1110.4980v3) — p.3 Fig.3(a); 24-site boundary-flux spectrum |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `selected_reference` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"physical_sites": 20, "lowest_band_orbitals": 10, "particles": 10} | Chern_number: Two same-momentum states contribute combined Berry phase 4*pi; other state contributes 2*pi; total GSM C=3. | [W12](https://arxiv.org/pdf/1110.4980v3) — p.3 Fig.4(a)–(b) and Chern text; 20-site Chern example |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `doped_related_parameter_point` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"physical_sites": 24, "lowest_band_orbitals": 12, "particles": 11} | quasihole_counting: 72 low two-quasihole states on 24 sites, matching the source Moore-Read counting. V=0.2. | [W12](https://arxiv.org/pdf/1110.4980v3) — pp.3–4 Figs.5–6 and quasihole discussion; Doped sectors, not the nu=1 particle count |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `doped_related_parameter_point` | Honeycomb torus with two physical sites per unit cell; band filling nu=N_particles/N_cells. {"physical_sites": 20, "lowest_band_orbitals": 10, "particles": 9} | quasihole_counting: 50 low two-quasihole states on 20 sites, matching the source Moore-Read counting. V is not separately specified. | [W12](https://arxiv.org/pdf/1110.4980v3) — pp.3–4 Figs.5–6 and quasihole discussion; Doped sectors, not the nu=1 particle count |

Not reported in the inspected references: `T`, `disk_TEE`.

Limits:

- Three-body exclusion is exact, not an arbitrary soft-boson cutoff; an unconstrained spin-1 ladder would change the Hamiltonian.
- Z14 entropy delta is a difference between MES entropies for a torus cut, not an independent disk-TEE fit.
- No measured T; S/fusion alone does not select a complete chirality-resolved category.
- W12 and Z14 signed Hamiltonian relation is not resolved by matching the phase label, spectrum or |S|.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-206 · Square Moore-Read boson, filling 1</strong></summary>

## case-206

Square Moore-Read boson, filling 1.

Kapit–Mueller Gaussian half-flux hopping realizes a flat Landau-level-like band; exact three-body exclusion stabilizes a three-sector bosonic MR phase.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Bosonic Moore–Read/Pfaffian nu=1 on square Kapit–Mueller lattice (source SU(2)_2 comparison).

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameter_scan_including_reference` | Square magnetic torus at flux phi=1/2 per plaquette; Lx×Ly denotes the physical-site grid; N_phi=Lx*Ly/2 lowest-band states; nu=N_bosons/N_phi. {"physical_sites": 16, "lowest_band_orbitals": 8, "particles": 8, "grid": [4, 4]} | low_energy_manifold: On 4×4, exact threefold lowest-state degeneracy at U2=0 and a gap; low-space structure changes near U2≈0.3–0.4.; gap: On 4×4, exact threefold lowest-state degeneracy at U2=0 and a gap; low-space structure changes near U2≈0.3–0.4. | [Z14](https://arxiv.org/pdf/1308.3878v1) — p.6 low-energy-spectrum paragraph and Fig.5(a); Square MR size scope |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameters_not_fully_reported` | Square magnetic torus at flux phi=1/2 per plaquette; Lx×Ly denotes the physical-site grid; N_phi=Lx*Ly/2 lowest-band states; nu=N_bosons/N_phi. {"physical_sites": 20, "lowest_band_orbitals": 10, "particles": 10, "grid": [4, 5]}; {"physical_sites": 24, "lowest_band_orbitals": 12, "particles": 12, "grid": [4, 6]} | low_energy_manifold: Supplement states larger 4×5 and 4×6 spectra confirm the qualitative picture. | [Z14](https://arxiv.org/pdf/1308.3878v1) — p.6 low-energy-spectrum paragraph and Fig.5(a); Square MR size scope |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `related_parameter_point` | Square magnetic torus at flux phi=1/2 per plaquette; Lx×Ly denotes the physical-site grid; N_phi=Lx*Ly/2 lowest-band states; nu=N_bosons/N_phi. {"physical_sites": 16, "lowest_band_orbitals": 8, "particles": 8, "grid": [4, 4]} | spectral_flow: Three-state low manifold stays separated along Fig.5(b) boundary twist. | [Z14](https://arxiv.org/pdf/1308.3878v1) — p.6 Fig.5(a)–(c) and immediately preceding text; Measurement-specific square-MR flux, Chern and PES evidence |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameters_not_fully_reported` | Square magnetic torus at flux phi=1/2 per plaquette; Lx×Ly denotes the physical-site grid; N_phi=Lx*Ly/2 lowest-band states; nu=N_bosons/N_phi. {"physical_sites": 16, "lowest_band_orbitals": 8, "particles": 8, "grid": [4, 4]} | Chern_number: Text reports total GSM Chern C=3. | [Z14](https://arxiv.org/pdf/1308.3878v1) — p.6 Fig.5(a)–(c) and immediately preceding text; Measurement-specific square-MR flux, Chern and PES evidence |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameter_scan_including_reference` | Square magnetic torus at flux phi=1/2 per plaquette; Lx×Ly denotes the physical-site grid; N_phi=Lx*Ly/2 lowest-band states; nu=N_bosons/N_phi. {"physical_sites": 16, "lowest_band_orbitals": 8, "particles": 8, "grid": [4, 4]} | PES: PES after tracing 4 of 8 bosons has 170 states below the gap for U2<0.4, matching MR quasihole counting. | [Z14](https://arxiv.org/pdf/1308.3878v1) — p.6 Fig.5(a)–(c) and immediately preceding text; Measurement-specific square-MR flux, Chern and PES evidence |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameters_not_fully_reported` | Square magnetic torus at flux phi=1/2 per plaquette; Lx×Ly denotes the physical-site grid; N_phi=Lx*Ly/2 lowest-band states; nu=N_bosons/N_phi. {"physical_sites": 16, "lowest_band_orbitals": 8, "particles": 8, "grid": [4, 4]} | MES: Von Neumann MES; numerical S in Eq.(6), D≈1.961 and d_sigma≈1.392.; S: Von Neumann MES; numerical S in Eq.(6), D≈1.961 and d_sigma≈1.392.; fusion_from_S: Approximate Verlinde fusion sigma×sigma≈0.951*1+0.959*psi+0.004*sigma.; entropy_contrast_von_Neumann: Table I MES entropy contrast 0.622 versus ln(2). | [Z14](https://arxiv.org/pdf/1308.3878v1) — p.3 Table I, Eq.(4b); p.6 Fig.6 and Eq.(6); p.7 dimension statement; 4×4 S and entropy |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameters_not_fully_reported` | Square magnetic torus at flux phi=1/2 per plaquette; Lx×Ly denotes the physical-site grid; N_phi=Lx*Ly/2 lowest-band states; nu=N_bosons/N_phi. {"physical_sites": 24, "lowest_band_orbitals": 12, "particles": 12, "grid": [4, 6]} | entropy_contrast_von_Neumann: Table I MES entropy contrast 0.694 versus ln(2). | [Z14](https://arxiv.org/pdf/1308.3878v1) — p.3 Table I; Larger entropy comparison |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `related_parameter_scan` | Square magnetic torus at flux phi=1/2 per plaquette; Lx×Ly denotes the physical-site grid; N_phi=Lx*Ly/2 lowest-band states; nu=N_bosons/N_phi. {"physical_sites": 16, "lowest_band_orbitals": 8, "particles": 8, "grid": [4, 4]} | MES: MES entropy landscapes and numerical S remain MR-like inside the reported finite phase; 0.5 gives a matrix far from the MR reference.; S: MES entropy landscapes and numerical S remain MR-like inside the reported finite phase; 0.5 gives a matrix far from the MR reference. | [Z14](https://arxiv.org/pdf/1308.3878v1) — p.4 Fig.4 and Quantum Phase Transition paragraph; Related parameter scan |

Not reported in the inspected references: `T`, `disk_TEE`.

Limits:

- S/fusion and threefold degeneracy do not fix the topological spins or ordinary c=1/2 Ising identity.
- No T extracted. MES entropy contrast is not an independent disk-TEE fit.
- Displayed flux curve uses U2=0.1. The prepared model is U2=0.
- Table I’s 4×6 entropy value does not imply a 4×6 S matrix was printed.
- Prepared Gaussian hopping uses |dx|,|dy|<=6 and decimal coefficients, with an omitted one-particle absolute row-sum bound 2e-16 in the input documentation; the paper parent has infinite range. This catalogue does not turn that approximation into an exact parent theorem.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-207 · Square Read-Rezayi boson, filling 3/2</strong></summary>

## case-207

Square Read-Rezayi boson, filling 3/2.

Gaussian half-flux Kapit–Mueller hopping with exact four-body exclusion and weak lower-body repulsion targets the k=3 bosonic clustered Read–Rezayi state.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Bosonic k=3 Read–Rezayi nu=3/2; four-sector source SU(2)_3 comparison.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameter_scan_including_reference` | Square magnetic torus at flux phi=1/2 per plaquette; Lx×Ly denotes the physical-site grid; N_phi=Lx*Ly/2 lowest-band states; nu=N_bosons/N_phi. {"physical_sites": 16, "lowest_band_orbitals": 8, "particles": 12, "grid": [4, 4], "count_note": "8 lowest-band states and 12 bosons follow phi=1/2 and nu=3/2."} | low_energy_manifold: Four low states and gap on the small-U3 side.; PES: PES caption reports tracing out 4 bosons and 298 states below its gap for U3<0.3, matching source RR quasihole counting. | [Z14](https://arxiv.org/pdf/1308.3878v1) — p.2 Fig.1(c)–(d) and size-limit paragraph; 4×4 RR spectrum/PES |
| Exact diagonalization in the ordinary real-space occupation Hilbert space; no lowest-band projection; `parameters_not_fully_reported` | Square magnetic torus at flux phi=1/2 per plaquette; Lx×Ly denotes the physical-site grid; N_phi=Lx*Ly/2 lowest-band states; nu=N_bosons/N_phi. {"physical_sites": 16, "lowest_band_orbitals": 8, "particles": 12, "grid": [4, 4]} | MES: Four von Neumann MES; entropy differences have visible finite-size splitting.; S: Numerical 4×4 S agrees to about 10^-2 with S_parafermion tensor S_Abelian; source compares to SU(2)_3.; entropy_contrast_von_Neumann: Table I delta=[(S3+S4)-(S1+S2)]/2=0.837 versus 0.961=2*ln(phi). | [Z14](https://arxiv.org/pdf/1308.3878v1) — p.3 Table I, Fig.3 and SU(2)_3 paragraph; p.4 Eq.(5); Four-sector modular comparison |

Not reported in the inspected references: `T`, `disk_TEE`.

Limits:

- Largest RR system stated by this ED paper is 4×4 physical sites; no thermodynamic gap extrapolation.
- No T extraction; four MES, S and inferred fusion do not prove a full braided-category identity.
- Fig.3, Table I and Eq.(5) do not independently state the exact U3 used for the modular example. Keep prepared U3=0 separate from that source omission.
- The PES caption says tracing out 4 bosons; record that literal cut statement rather than silently changing it.
- Prepared Gaussian hopping uses |dx|,|dy|<=6 and decimal coefficients, with an omitted one-particle absolute row-sum bound 2e-16 in the input documentation; the paper parent has infinite range. This catalogue does not turn that approximation into an exact parent theorem.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-208-A · Square chiral spin, J2=Jchi=0.5, counterclockwise</strong></summary>

## case-208-A

Square chiral spin, J2=Jchi=0.5, counterclockwise.

Frustrated square-lattice Heisenberg exchange plus an explicit SU(2)-invariant three-spin interaction that breaks time reversal. Four smallest triangles occur per plaquette; this is numerical phase realization, not an exact parent-Hamiltonian proof.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Kalmeyer-Laughlin chiral spin liquid; bosonic nu=1/2 Laughlin / chiral-semion interpretation.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization with lattice symmetries; MES optimization; `selected_reference` | Tilted square-lattice torus with C4 rotation 32-spin C4-compatible tilted square torus. | low_energy_manifold: Two low singlets; second-Renyi entropy minima for superpositions; perpendicular-cut MES overlap using pi/2 rotation.; MES: Two low singlets; second-Renyi entropy minima for superpositions; perpendicular-cut MES overlap using pi/2 rotation.; S: Eq.(7): S = 0.750 * [[0.968,0.890],[0.890,-1.038]], compared by the authors with [[1,1],[1,-1]]/sqrt(2). | [Y24](https://arxiv.org/pdf/2401.03434v2) — PDF pp. 5,6; Fig.4; Eqs.(6)-(7), Sec.IV; https://arxiv.org/pdf/2401.03434v2#page=5 |
| Finite DMRG with SU(2) symmetry; `selected_reference` | Open x, periodic y; even and boundary-spin-removed odd cylinders Fig.5 L=8 even cylinder: 2L x L=128 spins, derived from the stated construction.; Fig.5 L=8 odd cylinder: remove one boundary spin at each end, 128-2=126 spins. | sectors: Vacuum and semion sectors; the odd sector is obtained by removing one boundary spin on each end.; ES: Fig.5 resolves total-spin and transverse-momentum ES; paper reports the low-level sequence 1,1,2,3,5,8,... and interprets it via SU(2)_1. | [Y24](https://arxiv.org/pdf/2401.03434v2) — PDF pp. 6,7; Fig.5; Sec.IV cylinder construction and edge-spectrum discussion; https://arxiv.org/pdf/2401.03434v2#page=6 |

Not reported in the inspected references: `T`, `TEE`.

Limits:

- Do not substitute the clockwise J2=0, Jchi=1 point of 503 (historical 208-B). Reversing triangle orientation reverses the scalar-chirality coefficient at fixed spatial coordinates.
- No independently fitted TEE or T is reported in the inspected source. The displayed S is approximate finite-size data, not exact category data.
- The finite-DMRG kept-multiplet count is source-not-reported.
- Reported ES/counting is source context only, excluded from first-release standard measurements and acceptance.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-209 · Constrained kagome ring exchange</strong></summary>

## case-209

Constrained kagome ring exchange.

Second-order low-energy reduction of the easy-axis extended kagome XXZ model with Jz much greater than Jperp; the source gives J_ring=4 Jperp^2/Jz. The numerical study omits the additional RK interaction used to make a related point exactly solvable.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Time-reversal-invariant Z2 spin liquid with toric-code-type quasiparticle statistics (paper report).

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Constrained exact diagonalization; winding-sector and momentum reduction; `selected_reference` | Kagome torus, noncontractible cuts along primitive vectors a1 and a2 3 x 3 x 4 kagome torus; hexagon Sz=0.; 3 x 4 x 4 kagome torus; hexagon Sz=0.; 3 x 5 x 4 kagome torus; hexagon Sz=0. | low_energy_manifold: Four winding-sector ground states and MES combinations.; MES: Four winding-sector ground states and MES combinations. | [ZGS14](https://doi.org/10.1088/1742-5468/2014/08/P08012) — PDF pp. 5,6,7,8; Secs.2.2,3.1-3.2; Figs.1-3 and Eq.(6); https://doi.org/10.1088/1742-5468/2014/08/P08012#page=5 |
| Constrained exact diagonalization; winding-sector and momentum reduction; `selected_reference` | Kagome torus, noncontractible cuts along primitive vectors a1 and a2 Joint two-boundary entropy fit of 36,48,60-site tori over cut lengths 3,4,5 unit cells. | TEE: MES entropy scaling over L=3,4,5 unit cells: S(L)=2 alpha L-2 gamma, fitted intercept -1.274 +/- 0.162 and gamma approximately 0.637, compared with ln(2). | [ZGS14](https://doi.org/10.1088/1742-5468/2014/08/P08012) — PDF pp. 5,6,7,8; Secs.2.2,3.1-3.2; Figs.1-3 and Eq.(6); https://doi.org/10.1088/1742-5468/2014/08/P08012#page=5 |
| Constrained ED-derived MES rotation overlaps; `selected_reference` | 2pi/3-rotation-compatible kagome torus 3 x 4 x 4 kagome torus. | MES: Rotation-compatible MES overlap yields US; symmetry of S and diagonal U separate the matrices.; S: Eqs.(7)-(8) give the toric-code-type S and U=diag(1,1,1,-1); Sec.3.3 reports d_a=1, D=2, and Z2 fusion/statistics.; T: Eqs.(7)-(8) give the toric-code-type S and U=diag(1,1,1,-1); Sec.3.3 reports d_a=1, D=2, and Z2 fusion/statistics.; fusion_from_S: Eqs.(7)-(8) give the toric-code-type S and U=diag(1,1,1,-1); Sec.3.3 reports d_a=1, D=2, and Z2 fusion/statistics. | [ZGS14](https://doi.org/10.1088/1742-5468/2014/08/P08012) — PDF pp. 7,9,10; 2pi/3 relation after Eq.(5); Sec.3.3, Eqs.(7)-(8); https://doi.org/10.1088/1742-5468/2014/08/P08012#page=7 |
| Constrained ED with twisted boundary flux; `selected_reference` | Kagome torus; flux along a1; MESs for a2 cut 3 x 3 x 4 kagome torus. | flux_sector_exchange: Overlaps show 1<->s and v<->sv sector exchange after 2pi; distinguishes spinon and vison labels. | [ZGS14](https://doi.org/10.1088/1742-5468/2014/08/P08012) — PDF pp. 10,11; Sec.3.4, Eqs.(9)-(12), Fig.4; https://doi.org/10.1088/1742-5468/2014/08/P08012#page=10 |

Not reported in the inspected references: `disk_TEE`.

Limits:

- The local hexagon constraint is part of the model, not only a total-magnetization sector choice.
- The displayed U is the source's diagonal topological-spin convention; it must not silently be treated as a central-charge-normalized T.
- Publisher fresh-byte retrieval was unavailable; the retained publisher PDF was inspected and hashed.
- Reported ES/counting is source context only, excluded from first-release standard measurements and acceptance.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-210 · Kagome Heisenberg, J2=J3=0.6</strong></summary>

## case-210

Kagome Heisenberg, J2=J3=0.6.

Time-reversal-invariant isotropic kagome antiferromagnet with equal further-neighbor exchanges inside each hexagon. Chiral order emerges spontaneously; there is no explicit scalar-chirality term.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Spontaneously chiral Kalmeyer-Laughlin spin liquid; semion order in a selected chirality.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization in momentum subspaces; chirality selection and MES overlaps; `selected_reference` | 36-site kagome torus with two noncontractible cuts 3 x 4 x 3 kagome torus; four states = two chiralities x two topological sectors. | low_energy_manifold: Two low states in each momentum sector, separated from higher excitations by a reported gap about 0.15.; MES: Complex combinations of real states select one chirality; two same-chirality states generate the MESs.; S: Supplement Eq.(10): S=[[1,1],[1,-1]]/sqrt(2); source identifies d_1=d_s=1 and s x s=1. | [G14](https://arxiv.org/pdf/1312.4519v2) — PDF pp. 9; Supplement Sec.F A: solver and spectrum; https://arxiv.org/pdf/1312.4519v2#page=9; PDF pp. 11; Supplement Fig.11, Eqs.(3)-(5): four states and chirality selection; https://arxiv.org/pdf/1312.4519v2#page=11; PDF pp. 12; Supplement Fig.12, Eqs.(6)-(10): MESs and S; https://arxiv.org/pdf/1312.4519v2#page=12 |

Not reported in the inspected references: `T`, `TEE_at_Jprime_0.6`.

Limits:

- No T or signed chiral central charge is extracted for the 0.6 ED example. A real semion S does not distinguish the two chiralities.
- The paper prints an ideal-form S after defining MES combinations; this audit does not assign an unreported raw numerical matrix precision.
- Finite-DMRG ES/TEE and the displayed pump at 0.5 are not measurements at 0.6.
- Reported ES/counting is source context only, excluded from first-release standard measurements and acceptance.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-301 · Projected kagome fermion, filling 1/3</strong></summary>

## case-301

Projected kagome fermion, filling 1/3.

Spectrally flatten the single-particle Chern model, take an infinite band gap, and project NN density repulsion into its lowest band; quenching kinetic dispersion leaves an interacting one-band problem.

Input: **pending**; mapping: `pending_physical_input`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Fermionic Laughlin-type nu=1/3 FCI on projected kagome.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization after projection of the interaction into a spectrally flattened lowest Chern band (infinite band-gap limit); `selected_reference` | kagome torus, 3 physical sites per cell before projection; one retained band orbital per cell. nu=N_particles/N_projected_orbitals=1/3. {"unit_cells": [6, 4], "physical_sites": 72, "lowest_band_orbitals": 24, "particles": 8}; {"unit_cells": [6, 5], "physical_sites": 90, "lowest_band_orbitals": 30, "particles": 10}; {"unit_cells": [6, 6], "physical_sites": 108, "lowest_band_orbitals": 36, "particles": 12} | low_energy_manifold: Three low states with (1,3)-admissible momentum counting. | [WBR12](https://arxiv.org/pdf/1111.1172v1) — Section IV A, Fig.22 (p.9); Three explicitly illustrated sizes |
| Exact diagonalization after projection of the interaction into a spectrally flattened lowest Chern band (infinite band-gap limit); `finite_size_extrapolation` | kagome torus, 3 physical sites per cell before projection; one retained band orbital per cell. nu=N_particles/N_projected_orbitals=1/3. {"Ny_values": [3, 4, 5, 6], "relation": "Nx=3*N_particles/Ny", "sizes_note": "Additional finite samples appear in the plotted aspect-ratio families. Do not equate this data set with only the 6×4/6×5/6×6 spectrum examples; individual plot points were not digitized in this audit."} | gap_scaling: Source reports extrapolation to finite gap for kagome at finite aspect ratio. | [WBR12](https://arxiv.org/pdf/1111.1172v1) — p.10 Fig.23 and p.9 discussion; Aspect-ratio-dependent gap scaling |
| Exact diagonalization after projection of the interaction into a spectrally flattened lowest Chern band (infinite band-gap limit); `selected_reference` | kagome torus, 3 physical sites per cell before projection; one retained band orbital per cell. nu=N_particles/N_projected_orbitals=1/3. {"unit_cells": [6, 5], "physical_sites": 90, "lowest_band_orbitals": 30, "particles": 10} | spectral_flow: Three-state spectral flow under x-direction flux; states return after three flux quanta without mixing with higher states in the plotted example. Source infers Hall conductance 1/3 with unit-Chern band. | [WBR12](https://arxiv.org/pdf/1111.1172v1) — p.10 Fig.24; 30-orbital, 10-particle flux study |
| Exact diagonalization after projection of the interaction into a spectrally flattened lowest Chern band (infinite band-gap limit); `selected_reference` | kagome torus, 3 physical sites per cell before projection; one retained band orbital per cell. nu=N_particles/N_projected_orbitals=1/3. {"unit_cells": [6, 6], "physical_sites": 108, "lowest_band_orbitals": 36, "particles": 12} | PES: PES matches (1,3)-admissible quasihole counting: 2530 levels per momentum sector; entanglement gap 4.64. | [WBR12](https://arxiv.org/pdf/1111.1172v1) — p.10 Fig.25; 36-orbital particle entanglement measurement |
| Exact diagonalization after projection of the interaction into a spectrally flattened lowest Chern band (infinite band-gap limit); `related_parameter_point` | kagome torus, 3 physical sites per cell before projection; one retained band orbital per cell. nu=N_particles/N_projected_orbitals=1/3. {"unit_cells": [6, 6], "physical_sites": 108, "lowest_band_orbitals": 36, "particles": 12} | low_energy_manifold: Alternative NNN-hopping spectrum in Fig.22 and PES in Fig.27; PES gap 1.95, smaller than 4.64 for the default NN model.; PES: Alternative NNN-hopping spectrum in Fig.22 and PES in Fig.27; PES gap 1.95, smaller than 4.64 for the default NN model. | [WBR12](https://arxiv.org/pdf/1111.1172v1) — p.9 Fig.22; p.11 Fig.27 and discussion; Distinct kagome parameter comparison |

Not reported in the inspected references: `MES`, `S`, `T`, `TEE`.

Limits:

- Infinite band gap is a band-projection approximation, not iDMRG. No MPS bond dimension.
- Physical-site counts are embedding counts before projection; they are not the active single-particle Hilbert-space size.
- No TEE/MES/S/T extracted in this study; PES is a particle partition, not a spatial entanglement cut.
- Frozen catalog has pending null inputs for this case. Literature registration does not make it executable.
- Finite-gap extrapolation is a reported numerical inference, not an analytic theorem.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-302 · Projected honeycomb fermion, filling 1/3</strong></summary>

## case-302

Projected honeycomb fermion, filling 1/3.

Spectrally flatten the single-particle Chern model, take an infinite band gap, and project NN density repulsion into its lowest band; quenching kinetic dispersion leaves an interacting one-band problem.

Input: **pending**; mapping: `pending_physical_input`. Literature support: `finite_signatures_with_adverse_thermodynamic_gap_caveat`. Project reproduction: not assessed here.

Source label: Fermionic Laughlin-type nu=1/3 FCI on projected honeycomb Haldane (thermodynamic gap unresolved/adverse).

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization after projection of the interaction into a spectrally flattened lowest Chern band (infinite band-gap limit); `selected_reference` | honeycomb Haldane torus, 2 physical sites per cell before projection; one retained band orbital per cell. nu=N_particles/N_projected_orbitals=1/3. {"unit_cells": [6, 4], "physical_sites": 48, "lowest_band_orbitals": 24, "particles": 8}; {"unit_cells": [6, 5], "physical_sites": 60, "lowest_band_orbitals": 30, "particles": 10}; {"unit_cells": [6, 6], "physical_sites": 72, "lowest_band_orbitals": 36, "particles": 12} | low_energy_manifold: Three low states with (1,3)-admissible momentum counting. | [WBR12](https://arxiv.org/pdf/1111.1172v1) — Section II A, p.3 Fig.2; Three explicitly illustrated sizes |
| Exact diagonalization after projection of the interaction into a spectrally flattened lowest Chern band (infinite band-gap limit); `finite_size_extrapolation` | honeycomb Haldane torus, 2 physical sites per cell before projection; one retained band orbital per cell. nu=N_particles/N_projected_orbitals=1/3. {"Ny_values": [3, 4, 5, 6], "relation": "Nx=3*N_particles/Ny", "sizes_note": "Additional finite samples appear in the plotted aspect-ratio families. Do not equate this data set with only the 6×4/6×5/6×6 spectrum examples; individual plot points were not digitized in this audit."} | gap_scaling: Source explicitly cautions that honeycomb gap does not appear to remain open in the thermodynamic limit. | [WBR12](https://arxiv.org/pdf/1111.1172v1) — p.3 Fig.3 and accompanying paragraph; Aspect-ratio-dependent gap scaling |
| Exact diagonalization after projection of the interaction into a spectrally flattened lowest Chern band (infinite band-gap limit); `selected_reference` | honeycomb Haldane torus, 2 physical sites per cell before projection; one retained band orbital per cell. nu=N_particles/N_projected_orbitals=1/3. {"unit_cells": [6, 5], "physical_sites": 60, "lowest_band_orbitals": 30, "particles": 10} | spectral_flow: Three-state spectral flow under x-direction flux; states return after three flux quanta without mixing with higher states in the plotted example. Source infers Hall conductance 1/3 with unit-Chern band. | [WBR12](https://arxiv.org/pdf/1111.1172v1) — p.3 Fig.4; 30-orbital, 10-particle flux study |
| Exact diagonalization after projection of the interaction into a spectrally flattened lowest Chern band (infinite band-gap limit); `selected_reference` | honeycomb Haldane torus, 2 physical sites per cell before projection; one retained band orbital per cell. nu=N_particles/N_projected_orbitals=1/3. {"unit_cells": [6, 6], "physical_sites": 72, "lowest_band_orbitals": 36, "particles": 12} | PES: PES matches (1,3)-admissible counting: 741 levels in even-even momentum sectors, 728 elsewhere. | [WBR12](https://arxiv.org/pdf/1111.1172v1) — p.4 Fig.7; 36-orbital particle entanglement measurement |
| Exact diagonalization after projection of the interaction into a spectrally flattened lowest Chern band (infinite band-gap limit); `doped_sector` | honeycomb Haldane torus, 2 physical sites per cell before projection; one retained band orbital per cell. nu=N_particles/N_projected_orbitals=7/24; doped relative to the 1/3 reference. {"unit_cells": [6, 4], "physical_sites": 48, "lowest_band_orbitals": 24, "particles": 7} | quasihole_counting: 7-fermion doped sector: 12 per momentum sector, consistent with (1,3)-admissible counting. | [WBR12](https://arxiv.org/pdf/1111.1172v1) — p.3 Section II B; p.4 Figs.5–6; Doped particle sectors |
| Exact diagonalization after projection of the interaction into a spectrally flattened lowest Chern band (infinite band-gap limit); `doped_sector` | honeycomb Haldane torus, 2 physical sites per cell before projection; one retained band orbital per cell. nu=N_particles/N_projected_orbitals=9/30; doped relative to the 1/3 reference. {"unit_cells": [6, 5], "physical_sites": 60, "lowest_band_orbitals": 30, "particles": 9} | quasihole_counting: 9-fermion doped sector: 19 for kx=0,3; 18 otherwise, consistent with (1,3)-admissible counting. | [WBR12](https://arxiv.org/pdf/1111.1172v1) — p.3 Section II B; p.4 Figs.5–6; Doped particle sectors |

Not reported in the inspected references: `MES`, `S`, `T`, `TEE`.

Limits:

- MANDATORY: at the studied honeycomb parameters, the paper states that the energy gap does not seem to remain open in the thermodynamic limit even at finite aspect ratio (p.3). Retain as finite Laughlin-like evidence, not an established stable gapped thermodynamic model.
- Infinite band gap is a band-projection approximation, not iDMRG. No MPS bond dimension.
- Physical-site counts are embedding counts before projection; they are not the active single-particle Hilbert-space size.
- No TEE/MES/S/T extracted in this study; PES is a particle partition, not a spatial entanglement cut.
- Frozen catalog has pending null inputs for this case. Literature registration does not make it executable.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-401 · Kagome exchange and scalar chirality</strong></summary>

## case-401

Kagome exchange and scalar chirality.

Strong-coupling half-filled Hubbard expansion with flux induces Heisenberg and scalar-chirality terms. The paper also gives a network-of-chiral-edge-puddles argument for the CSL; this is a physical mechanism, not an exact category-construction certificate.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Kalmeyer-Laughlin chiral spin liquid; bosonic nu=1/2 Laughlin semion order.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Exact diagonalization; `related_parameter_point` | Finite kagome tori Direct ED tori up to 36 spins; source gives several geometries, not a complete point list. | low_energy_manifold: Low-lying twofold structure and excitation gap about 0.05 in the direct spectral discussion. | [B14](https://arxiv.org/pdf/1401.3017v1) — PDF pp. 3; Sec.III and Fig.3(a); https://arxiv.org/pdf/1401.3017v1#page=3; PDF pp. 5; Appendix A: ED size limit; https://arxiv.org/pdf/1401.3017v1#page=5 |
| Finite DMRG; `related_parameter_point` | Finite XC4-0 cylinders XC4-0 cylinders up to 100 sites. | gap_scaling: Finite-cylinder triplet gap has weak length dependence. | [B14](https://arxiv.org/pdf/1401.3017v1) — B14 PDF p.3 Sec.III cylinder paragraph; p.5 Appendix A finite-DMRG settings. |
| Finite DMRG; `related_parameter_point` | Finite open strips Open strips of width four sites; varying length, no full size list tabulated. | edge_central_charge: Central charge near 1 from open-strip entropy versus length using Eq.(B1).; edge_gap_scaling: Open-strip gap tends toward zero as the strip length increases, Fig.3(b). | [B14](https://arxiv.org/pdf/1401.3017v1) — PDF pp. 3; Sec.III, Fig.3(b,c); https://arxiv.org/pdf/1401.3017v1#page=3; PDF pp. 5,6; Appendices A-B: finite DMRG and Eq.(B1); https://arxiv.org/pdf/1401.3017v1#page=5 |
| Infinite DMRG with U(1) symmetry; `related_parameter_point` | Infinite XC12-6 cylinder Fig.4: infinite XC12-6 cylinder. | sectors: Vacuum/semion-flux ground states and chiral SU(2)_1 ES.; ES: Vacuum/semion-flux ground states and chiral SU(2)_1 ES. | [B14](https://arxiv.org/pdf/1401.3017v1) — PDF pp. 3,4; Fig.4 ES and Fig.5 stability scan; https://arxiv.org/pdf/1401.3017v1#page=3; PDF pp. 5,6,7; Appendices A-B: iDMRG, U(1), fidelity and approximate gap method; https://arxiv.org/pdf/1401.3017v1#page=5 |
| Infinite DMRG with U(1) symmetry; `parameter_scan_including_reference` | Infinite XC8-4 cylinder Fig.5: infinite XC8-4 cylinder. | phase_stability: Fig.5 uses XC8-4 fidelity and effective-local-Hamiltonian gaps to study phase stability. | [B14](https://arxiv.org/pdf/1401.3017v1) — PDF pp. 3,4; Fig.4 ES and Fig.5 stability scan; https://arxiv.org/pdf/1401.3017v1#page=3; PDF pp. 5,6,7; Appendices A-B: iDMRG, U(1), fidelity and approximate gap method; https://arxiv.org/pdf/1401.3017v1#page=5 |
| iDMRG-derived overlap; `selected_reference` | Finite torus formed from infinite-cylinder MPS; pi/3 spatial rotation XT8-4 torus, 48 spins, assembled from infinite-cylinder MPS. | modular_overlap: Eq.(A1): rotated torus overlaps encode D T S^-1 D^dagger, with D a basis-phase matrix.; S: Eq.(5): S=[[0.996,0.995],[0.996,-0.994 exp(-i 0.0019 pi)]]/sqrt(2).; T: Eq.(5): T=exp[-i(2pi/24)0.988] diag(1,i exp[-i 0.0021pi]); reported sampling convergence within 1e-3. | [B14](https://arxiv.org/pdf/1401.3017v1) — PDF pp. 4; Eq.(5): 48-site point and numerical matrices; https://arxiv.org/pdf/1401.3017v1#page=4; PDF pp. 5,6; Appendix A Eq.(A1), Appendix B modular-matrix sampling; https://arxiv.org/pdf/1401.3017v1#page=5 |
| Finite DMRG torus energies, with ED checks at selected theta values; `parameter_scan_including_reference` | XT4-2 and XT6-3 finite tori used to compare with infinite-cylinder gap estimates XT4-2 torus.; XT6-3 torus. | energy_comparison: Torus energies are mainly finite DMRG; selected ED ground energies agree within 1%, per Appendix B.; gap_comparison: Comparison supports the paper's approximate iDMRG gap method. | [B14](https://arxiv.org/pdf/1401.3017v1) — PDF pp. 7; Appendix B, Bulk gaps; Fig.7; https://arxiv.org/pdf/1401.3017v1#page=7 |

Not reported in the inspected references: `independent_TEE`, `finite_ED_or_finite_DMRG_modular_extraction`.

Limits:

- The 48-site torus used for modular overlaps is constructed from infinite-cylinder MPS; the extraction is iDMRG-derived, not a finite-DMRG modular result.
- D=sqrt(2)/0.996 is inferred from S; no independent TEE subtraction is supplied by this number.
- Finite-DMRG bond counts are stated as states in the source; explicit U(1) symmetry is documented for iDMRG.
- Set-4 capability deferral does not remove this literature asset or weaken the distinction between paper evidence and project results.
- Reported ES/counting is source context only, excluded from first-release standard measurements and acceptance.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-501 · Triangular chiral spin, J2=0.1, Jchi=0.2</strong></summary>

## case-501

Triangular chiral spin, J2=0.1, Jchi=0.2.

Triangular antiferromagnet with frustration and explicit time-reversal breaking. The source motivates scalar chirality through a flux-threaded Hubbard strong-coupling expansion and discusses possible nematic order as proximity to stripe order.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Chiral spin liquid identified with bosonic nu=1/2 Laughlin edge theory; possible nematic CSL.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Finite SU(2) DMRG; `selected_reference` | Finite cylinder, Ly=8, with even/odd boundary preparation Fig.5 Ly=8 cylinder; Lx unreported. Even/odd preparation differs by boundary spins. | ES: Fig.5 even/odd-sector ES: reported near-degenerate pattern 1,1,2,3,5,7,..., interpreted as chiral SU(2)_1; sector centers differ by spin 1/2.; sectors: Fig.5 even/odd-sector ES: reported near-degenerate pattern 1,1,2,3,5,7,..., interpreted as chiral SU(2)_1; sector centers differ by spin 1/2. | [G17](https://arxiv.org/pdf/1705.00510v2) — PDF pp. 2; General DMRG geometry and multiplet count; https://arxiv.org/pdf/1705.00510v2#page=2; PDF pp. 3,4; Sec.III A; Figs.4-6; https://arxiv.org/pdf/1705.00510v2#page=3 |
| Finite SU(2) DMRG; `parameter_scan_including_reference` | Finite YC cylinders Fig.6 YC width series Ly=6,8,10; Lx unreported. | sector_energy_scaling: Sector bulk-energy splitting decreases with width. | [G17](https://arxiv.org/pdf/1705.00510v2) — PDF pp. 2; General DMRG geometry and multiplet count; https://arxiv.org/pdf/1705.00510v2#page=2; PDF pp. 3,4; Sec.III A; Figs.4-6; https://arxiv.org/pdf/1705.00510v2#page=3 |
| Finite SU(2) DMRG, separate nematicity extension; `parameter_scan_including_reference` | YC cylinders Fig.7 YC widths 6,8,10,12; the Ly=12 extension uses up to 6000 multiplets; Lx unspecified. | nematic_correlations: Bond anisotropy and its width dependence; the even-sector pattern at Ly=12 changes toward the odd-sector pattern, suggesting possible nematic CSL. | [G17](https://arxiv.org/pdf/1705.00510v2) — PDF pp. 5; Fig.7 and nearby Ly=12 discussion; https://arxiv.org/pdf/1705.00510v2#page=5 |
| Finite SU(2) DMRG with spin-1 bulk reoptimization; `related_parameter_scan` | Long YC8 cylinder; optimize a middle segment for gap YC8-24 nominal rectangle: 192 sites before sector-dependent edge changes; actual odd-sector count unreported. Middle 8 x 16 optimized region. | gap_scan: Fig.8 triplet-gap evolution in the odd sector supports a transition near Jchi=0.02. | [G17](https://arxiv.org/pdf/1705.00510v2) — PDF pp. 5,6; Fig.8 caption and Sec.III B; Figs.9-10; https://arxiv.org/pdf/1705.00510v2#page=5 |
| Finite SU(2) DMRG of ground-state sectors; `related_parameter_scan` | Finite YC8-24 cylinders with even/odd boundary preparation Figs.9-10 YC8-24 nominal rectangle; sector-dependent edge preparation, actual site count unreported. | ES_parameter_evolution: Ground-state ES changes in the odd sector at Jchi=0.01,0.02,0.05,0.1 (Fig.9) and the even sector at 0.02,0.05 (Fig.10); these are not spectra of the reoptimized spin-1 excitation. | [G17](https://arxiv.org/pdf/1705.00510v2) — PDF pp. 5,6; Fig.8 caption and Sec.III B; Figs.9-10; https://arxiv.org/pdf/1705.00510v2#page=5 |
| Finite SU(2) DMRG with variable-length spin-1 bulk reoptimization; `selected_reference` | YC8 cylinder; vary optimized bulk length lx YC8; optimized bulk length varied; full length of each point unreported. | gap_scaling: Odd-sector triplet gap stays robust while the even-sector gap decreases with optimized length; the paper cautions that even-sector topology is not fully developed at these sizes. | [G17](https://arxiv.org/pdf/1705.00510v2) — PDF pp. 6,7; Fig.11(c), Sec.III B gap interpretation; https://arxiv.org/pdf/1705.00510v2#page=6 |
| unverified: solver not explicitly attributed for this curve in inspected primary text; `related_parameter_scan` | Finite torus 6 x 6 triangular torus. | energy: Ground-state energy comparison only. | [G17](https://arxiv.org/pdf/1705.00510v2) — PDF pp. 5; Fig.8(a) and accompanying paragraph; https://arxiv.org/pdf/1705.00510v2#page=5 |

Not reported in the inspected references: `S`, `T`, `TEE`.

Limits:

- No reported modular S/T, independent TEE fit, or quantified flux-pump/Chern extraction.
- SU(2)-multiplet counts are not U(1) bond dimensions and do not imply non-Abelian topological order.
- Fig.5 fixes Ly=8 but does not explicitly state its Lx; YC8-24 is stated for other figures and must not be silently transferred.
- The solver for the 36-site torus energy curve is unverified in the inspected paper; the current catalog's ED attribution is stronger than the located source.
- Set-5 capability deferral is separate from asset inclusion.
- Reported ES/counting is source context only, excluded from first-release standard measurements and acceptance.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-502 · Kagome Heisenberg, J2=J3=0.5</strong></summary>

## case-502

Kagome Heisenberg, J2=J3=0.5.

Time-reversal-invariant isotropic kagome antiferromagnet with equal further-neighbor exchanges inside each hexagon. Chiral order emerges spontaneously; there is no explicit scalar-chirality term.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Spontaneously chiral Kalmeyer-Laughlin spin liquid; semion order in a selected chirality.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Finite SU(2) DMRG; real-state pairs and complex MES selection; `selected_reference` | Kagome cylinder, open x and periodic y; N=3 Lx Ly 3 x 24 x 4 kagome cylinder.; 3 x 24 x 6 kagome cylinder. | sectors: Vacuum/spinon sectors, each with a real pair reflecting two chiralities; complex MESs select conjugate handedness.; chirality: Main Fig.4 compares long-range chiral correlations across widths/sectors. | [G14](https://arxiv.org/pdf/1312.4519v2) — PDF pp. 2,3,4; Main Figs.1,3,4 and corresponding text; https://arxiv.org/pdf/1312.4519v2#page=2; PDF pp. 5; Methods: SU(2) finite-DMRG settings; https://arxiv.org/pdf/1312.4519v2#page=5 |
| Finite SU(2) DMRG; real-state pairs and complex MES selection; `selected_reference` | Kagome cylinder, open x and periodic y; N=3 Lx Ly Main Fig.3: 3 x 24 x 6 kagome cylinder. | ES: ES doubling for real superpositions and removal of doubling in chiral MES; spontaneous uniform chirality.; MES: ES doubling for real superpositions and removal of doubling in chiral MES; spontaneous uniform chirality. | [G14](https://arxiv.org/pdf/1312.4519v2) — PDF pp. 2,3,4; Main Figs.1,3,4 and corresponding text; https://arxiv.org/pdf/1312.4519v2#page=2; PDF pp. 5; Methods: SU(2) finite-DMRG settings; https://arxiv.org/pdf/1312.4519v2#page=5 |
| Finite SU(2) DMRG convergence comparison of bulk sector energies; `selected_reference` | Cylinder; bulk energy from differences of long-cylinder energies Ly=4; differences of long-cylinder energies, two Lx values unreported. | sector_energy_convergence: Bulk sector-energy difference decreases from about 0.00008 to 0.00001 per site with increased retained multiplets. | [G14](https://arxiv.org/pdf/1312.4519v2) — PDF pp. 7; Supplement Sec.A and Table I; https://arxiv.org/pdf/1312.4519v2#page=7 |
| Finite complex-valued SU(2) DMRG; cylinder entropy scaling; `selected_reference` | Kagome cylinders, one-boundary bipartition Joint entropy fit Ly=4,5,6; Ly=6 bond-extrapolated. Lx and total sites unreported. | TEE: Linear width fit S=alpha L-gamma yields gamma=0.34 +/- 0.04, consistent with ln(2)/2; error reflects uncertainty in Ly=6 extrapolation. | [G14](https://arxiv.org/pdf/1312.4519v2) — PDF pp. 7,8; Supplement Sec.B and Fig.5; https://arxiv.org/pdf/1312.4519v2#page=7 |
| Finite U(1) DMRG; adiabatic spin-flux insertion; `selected_reference` | Kagome cylinder, open x and periodic y 3 x 24 x 4 kagome cylinder. | spin_pump: Displayed pump gives spin transfer 1/2 after 2pi, reported C=1/2; at 4pi the state returns to the vacuum sector with one unit pumped.; chirality: Methods report opposite Chern signs +/-1/2 in different spontaneously selected chirality runs.; edge_excitation_gap: Methods report excitation gap about 0.24 after creating edge spinons at 2pi. | [G14](https://arxiv.org/pdf/1312.4519v2) — PDF pp. 2,3; Main Fig.2 and flux discussion; https://arxiv.org/pdf/1312.4519v2#page=2; PDF pp. 5; Methods: adiabatic DMRG and chirality selection; https://arxiv.org/pdf/1312.4519v2#page=5 |
| Finite SU(2) DMRG; separate 2017 comparison of spin-triplet gaps; `selected_reference` | YC8 kagome cylinder with variable-length optimized bulk 2017 Fig.11(d): YC8 kagome cylinder; optimized bulk length varied, full length unreported. | gap_scaling: Gong et al. 2017 report robust triplet gaps in both kagome CSL sectors, contrasting the triangular case's decreasing even-sector gap. | [G17](https://arxiv.org/pdf/1705.00510v2) — PDF pp. 6,7; Fig.11(d) and Sec.III B interpretation; https://arxiv.org/pdf/1705.00510v2#page=6 |

Not reported in the inspected references: `S_at_Jprime_0.5`, `T`.

Limits:

- No S/T extraction is reported at the selected 0.5 point in the inspected sources.
- The widest entropy is extrapolated in bond dimension, not a directly converged Ly=6 entropy.
- The supplement's 6144-SU(2)-multiplet chiral-correlation convergence example is at Jprime=0.2, not 0.5.
- The separate 5000-multiplet convergence result at 0.5 is SU(2), whereas the 5000-state flux pump is U(1); these are distinct studies.
- Set-5 capability deferral does not exclude this asset or invalidate the paper's finite U(1) pump evidence.
- Reported ES/counting is source context only, excluded from first-release standard measurements and acceptance.

[Back to catalogue](#testset-literature-assets)

</details>

<details>
<summary><strong>case-503 · Square chiral spin, J2=0, Jchi=1, clockwise</strong></summary>

## case-503

Square chiral spin, J2=0, Jchi=1, clockwise.

Square-lattice frustrated antiferromagnet with four oriented scalar-chirality triangles per plaquette; explicit time-reversal breaking suppresses magnetic order in the reported CSL region.

Input: **prepared**; mapping: `reference_defined`. Literature support: `source_reported_numerical_support`. Project reproduction: not assessed here.

Source label: Kalmeyer-Laughlin chiral spin liquid; bosonic nu=1/2 Laughlin interpretation.

| Method and applicability | Geometry / size | Reported evidence | Source location |
| --- | --- | --- | --- |
| Finite SU(2) DMRG; `parameter_scan_including_reference` | Long finite cylinder, open x and periodic y Fig.3(a): Ly=4,6,8 jointly extrapolated; Lx unreported, middle Ly x Ly region optimized. | gap_scaling: Finite-size triplet-gap extrapolation at Jchi=1 and 1.2 remains nonzero; the 0.8 control extrapolates toward zero. | [Z24](https://arxiv.org/pdf/2401.07461v2) — PDF pp. 3; Sec.II: general finite-DMRG settings; https://arxiv.org/pdf/2401.07461v2#page=3; PDF pp. 4,5; Sec.III B, Eq.(3), Fig.3; https://arxiv.org/pdf/2401.07461v2#page=4 |
| Finite SU(2) DMRG; `parameter_scan_including_reference` | Long finite cylinder, open x and periodic y Fig.3(b): joint cylinder-intercept fit over Ly=6,8,10; Lx unreported. | TEE: Entropy fit S(Ly)=a Ly-gamma gives gamma near ln(2)/2; the paper does not tabulate a numerical intercept/error pair. | [Z24](https://arxiv.org/pdf/2401.07461v2) — PDF pp. 3; Sec.II: general finite-DMRG settings; https://arxiv.org/pdf/2401.07461v2#page=3; PDF pp. 4,5; Sec.III B, Eq.(3), Fig.3; https://arxiv.org/pdf/2401.07461v2#page=4 |
| Finite SU(2) DMRG; `selected_reference` | Long finite cylinder, open x and periodic y Fig.3(c): Ly=8 cylinder; Lx and total sites unreported. | ES: At Jchi=1, Ly=8, ES counting 1,1,2,3,5,... agrees with chiral SU(2)_1. | [Z24](https://arxiv.org/pdf/2401.07461v2) — PDF pp. 3; Sec.II: general finite-DMRG settings; https://arxiv.org/pdf/2401.07461v2#page=3; PDF pp. 4,5; Sec.III B, Eq.(3), Fig.3; https://arxiv.org/pdf/2401.07461v2#page=4 |
| Infinite DMRG (TeNPy), U(1)-symmetric adiabatic flux insertion; `selected_reference` | Infinite cylinder Infinite cylinder, Ly=8; no finite total site count. | ES_flow: ES center shifts from Sz=0 to Sz=1/2 after 2pi; vacuum-to-spinon-sector evolution. | [Z24](https://arxiv.org/pdf/2401.07461v2) — PDF pp. 3; Sec.II: infinite-DMRG implementation; https://arxiv.org/pdf/2401.07461v2#page=3; PDF pp. 4,5; Flux insertion text and Fig.4 caption; https://arxiv.org/pdf/2401.07461v2#page=4 |
| Infinite DMRG (TeNPy), U(1)-symmetric adiabatic flux insertion; `selected_reference` | Infinite cylinder Infinite cylinder, Ly=8; no finite total site count. | spin_pump: Half-unit spin pump per 2pi, reported as C=1/2. | [Z24](https://arxiv.org/pdf/2401.07461v2) — PDF pp. 3; Sec.II: infinite-DMRG implementation; https://arxiv.org/pdf/2401.07461v2#page=3; PDF pp. 4,5; Flux insertion text and Fig.4 caption; https://arxiv.org/pdf/2401.07461v2#page=4 |

Not reported in the inspected references: `S`, `T`.

Limits:

- No numerical modular S/T extraction is reported.
- The finite calculation uses SU(2) multiplets, while iDMRG uses U(1) states. The paper's approximate 6000-to-24000 comparison is not a universal conversion factor.
- Specific finite-cylinder lengths for Fig.3 are source-not-reported in its caption/discussion; lengths given for later magnetic/dimer figures are not assigned here.
- Reported ES/counting is source context only, excluded from first-release standard measurements and acceptance.
- Explicitly deferred to set 5 on 2026-10-26 because the selected finite reference uses SU(2) DMRG; existing ED/U(1) studies retain their evidence and are not first-release obligations. This does not assert that those methods cannot identify the phase.

[Back to catalogue](#testset-literature-assets)

</details>
