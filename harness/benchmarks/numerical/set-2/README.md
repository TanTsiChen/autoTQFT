# Numerical testset 2: unprojected literature models

This evaluator catalog contains 14 entries: 12 retained from the supplied
16-entry slides, plus the subsequently selected kagome J1-J2-J3 Heisenberg
model as case-017 and square Moore-Read model as case-018.
The unidentified honeycomb Z2 spin-liquid entry (case-013) is excluded.
The flat-band-projected fermion cases 008/009 belong to
[testset 3](../set-3/README.md).
The cited paper corrects case-015's lattice from honeycomb to square;
the original case IDs remain stable. The original six-model testset stays separate.
The formerly called seventh model is now [set-4/case-004](../set-4/README.md):
its cited modular extraction depends on iDMRG. The three overlaps
reference [set 1's physical inputs](../set-1/README.md); there is no second
Hamiltonian copy. See [all four sets](../README.md) for the shared input and
qualification boundary.

The model and phase names below describe literature candidates, not conclusions
of our numerical studies. This file and the manifests stay outside blind agent
workspaces. Prepare each available input through the ordinary
[`lattice-model@v2` numerical handoff](../README.md), together with its explicit
physical conditions. Use general research guidance without disclosing the
catalog name, expected phase, literature answers or successful parameter recipes.

## Entries and input preparation

[cases.json](cases.json) uses paths relative to this directory. Null paths identify pending
inputs, not failed physics or skipped passing tests. Eleven entries have prepared
physical inputs; the other three require input construction/validation or
Hamiltonian, coupling or physical-scope clarification. This is not a claim
that all 14 have been implemented or tested.

[Published calculations](literature.md) records the methods, sizes, retained
bond dimensions and actual topological observables, with source locations.

| Case | Candidate | Local space | Reference | Input preparation |
| --- | --- | --- | --- | --- |
| case-001 | Laughlin-1/2, honeycomb | Hard-core boson | [PRB 88, 035122 (2013)](https://doi.org/10.1103/PhysRevB.88.035122) | Prepared: references set-1/case-002. |
| case-002 | Laughlin-1/2, checkerboard | Hard-core boson | [PRB 88, 035122 (2013)](https://doi.org/10.1103/PhysRevB.88.035122) | Prepared: lower-band hopping, hard-core constraint, filling 1/2, no added density repulsion. |
| case-003 | Laughlin-1/2, square (listed as Harper) | Hard-core boson | [PRL 105, 215303 (2010)](https://doi.org/10.1103/PhysRevLett.105.215303) | Pending: resolve the Hamiltonian intended by the label and reference. |
| case-005 | Chiral spin liquid, square | Spin-1/2 | [PRB 110, 224404 (2024)](https://doi.org/10.1103/PhysRevB.110.224404) | Prepared: J1=1, J2=0, Jchi=1; four clockwise triangles per square. |
| case-006 | Chiral spin liquid, triangular | Spin-1/2 | [PRB 96, 075116 (2017)](https://doi.org/10.1103/PhysRevB.96.075116) | Prepared: J1=1, J2=0.1, Jchi=0.2; clockwise up/down triangles. |
| case-007 | Laughlin-1/3, honeycomb | Fermion | [PRB 88, 035122 (2013)](https://doi.org/10.1103/PhysRevB.88.035122) | Prepared: references set-1/case-004. |
| case-010 | Laughlin-1/3, checkerboard | Fermion | [PRL 106, 236803 (2011)](https://doi.org/10.1103/PhysRevLett.106.236803); interacting definition [Nature Communications 2, 389 (2011)](https://doi.org/10.1038/ncomms1380) | Prepared: lower-band hopping, NN U=1, NNN V=0, filling 1/3. |
| case-011 | Moore-Read / Pfaffian, honeycomb | Soft-core boson | [PRL 112, 096803 (2014)](https://doi.org/10.1103/PhysRevLett.112.096803) | Prepared: exact occupations 0,1,2 (infinite three-body repulsion); filling 1, U2=V=0. |
| case-012 | Laughlin-1/4, checkerboard | Hard-core boson | [PRB 88, 035122 (2013)](https://doi.org/10.1103/PhysRevB.88.035122) | Prepared: references set-1/case-003. |
| case-014 | Z2 spin liquid, kagome | Spin-1/2 | [J. Stat. Mech. (2014) P08012](https://doi.org/10.1088/1742-5468/2014/08/P08012) | Prepared: Eq. (3) bow-tie ring exchange, with Sz=0 on each hexagon; 12/18-site ED and physical-coordinate measurements independently checked. No phase claim. |
| case-015 | Read-Rezayi, square | Soft-core boson | [PRL 112, 096803 (2014)](https://doi.org/10.1103/PhysRevLett.112.096803) | Pending physical input and validation: filling 3/2, occupations 0,1,2,3; lattice corrected from the supplied list. |
| case-016 | Laughlin-1/5, checkerboard | Fermion | [Nature Communications 2, 389 (2011)](https://doi.org/10.1038/ncomms1380) | Prepared: lower-band hopping, NN U=1, NNN V=1, filling 1/5. |
| case-017 | J1-J2-J3 kagome Heisenberg, J1 = 1 and J2 = J3 = 0.6 | Spin-1/2 | [Scientific Reports 4, 6317 (2014)](https://doi.org/10.1038/srep06317), Shou-Shu Gong, Wei Zhu and D. N. Sheng | Prepared: two-body exchange with the same-hexagon J3 convention below. |
| case-018 | Moore-Read / Pfaffian, square | Soft-core boson | [PRL 112, 096803 (2014), supplemental material](https://arxiv.org/pdf/1308.3878) | Pending physical input and validation: filling 1, occupations 0,1,2. |

The square-lattice citation in case-003 describes Kapit and Mueller's
longer-range parent Hamiltonian. It should not be silently replaced by a
nearest-neighbor Harper model based on the slide's shorthand.
See the [original article](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.105.215303).
The correspondence for cases 011/015/018 is established below. Other pending
rows retain the supplied bibliographic descriptions; their model-to-reference
correspondence is not yet qualified.

The excluded case-013 had no supplied reference or definite Hamiltonian.
The related [Gong et al. honeycomb J1-J2 study](https://arxiv.org/abs/1306.6067)
discusses a possible spin liquid or deconfined quantum critical point; it does
not identify the intended slide entry or establish it as a gapped Z2 benchmark.
It is therefore absent from the manifest. Remaining case IDs are unchanged.

Soft-core entries do not authorize an infinite local Hilbert space. Establish
whether the selected Hamiltonian has a finite occupancy constraint or needs a
controlled finite cutoff, and retain that choice in the physical input and
accuracy study. Neither a phase label nor an assumed filling supplies this
missing definition. Reference size, bond dimension and anticipated degeneracy
are not imposed numerical instructions.

## Three non-Abelian boson cases from one reference

[Zhu et al., arXiv:1308.3878](https://arxiv.org/pdf/1308.3878), main-text
model definitions and Table I plus the supplement, supplies three distinct
model/filling pairs. All three are included: honeycomb Moore-Read (011),
square Read-Rezayi (015), and square Moore-Read (018). Different reference
sizes are studies of these cases, not additional catalog entries.

The square models use half a flux quantum per plaquette and Gaussian
long-range hopping. Filling is particle number divided by the number of
lowest-band one-particle states, not by the number of physical sites.
Infinite three-body repulsion in 018 permits exactly occupations 0,1,2;
infinite four-body repulsion in 015 permits 0,1,2,3. Use bosonic ladder
amplitudes sqrt(n), not same-dimension spin ladder operators.

The two square inputs remain unprepared. Their next preparation step is to
encode the magnetic periodic hopping and explicit remaining onsite couplings,
check small-system operator action and filling, and qualify changes of size
and boundary. Publish ordinary model/physical-condition files through the
existing handoff. Reference results remain evaluator information; registration
does not establish a successful calculation.

## Added kagome J1-J2-J3 candidate

Case-017 uses isotropic two-body Heisenberg exchange with J1 = 1 and
J2 = J3 = 0.6. J3 connects opposite vertices of the same elementary hexagon;
it does not include all pairs at that third-neighbor distance. No explicit
scalar-chirality term is present. It is a separate Hamiltonian from [set-4/case-004](../set-4/README.md).

The reference reports spontaneous time-reversal breaking and semion order.
Its 36-site torus ED at this parameter point distinguishes two topological
sectors and two opposite chiralities, rather than four distinct anyon types.
These are evaluator expectations, not supplied state counts or agent answers.
See the [model definition and ED supplement](https://arxiv.org/pdf/1312.4519).
The contract input is prepared and its small-system operator action checked.
A fresh autonomous study has started; no completed phase qualification is
claimed from input preparation alone.

## Newly prepared physical inputs

Cases 002/010/016 reuse the checked checkerboard hopping geometry and change
statistics, filling and interaction terms explicitly. The one-body convention
puts the nearly flat band below the dispersive band. The fermionic interacting
reference defines `H = -H0 + U sum_NN n_i n_j + V sum_NNN n_i n_j`;
its minus sign matters. The ordinary Fock basis is used, with no lowest-band
projection. See [the bosonic model definition](https://arxiv.org/pdf/1103.1686)
and [the interacting fermion paper](https://www.nature.com/articles/ncomms1380).

Case 011 has local annihilation amplitudes 1 and sqrt(2), not spin-1 ladder
amplitudes. Its three-state local space enforces the reference's exact
three-body hard constraint. It does not approximate an unconstrained boson.
The honeycomb hoppings are t=1, t'=0.6, t''=-0.58 with phase 0.4*pi,
using the same real-space signs as case 001. See
[the microscopic model](https://arxiv.org/pdf/1110.4980) and
[the MES reference](https://arxiv.org/pdf/1308.3878).

Cases 005/006/017 have unrestricted physical charge lists; a computational
symmetry sector is an agent choice requiring evidence, not an injected
assumption about the ground state. Initial instances contain 12 sites for
these three spin models. The particle cases start with 8, 12, 8 and 20 sites
for cases 002, 010, 011 and 016 respectively. These are ordinary starting
instances, not a compulsory size schedule. Particle counts scale with the
number of cells through `physical_conditions.json`.

Preparation checks cover public contract round trips and charge scaling,
selected exact columns against matrix-free action, independent spin exchange
and scalar-chirality action, clockwise orientations, bond lengths, and the
finite boson ladder. These establish input semantics, not topological order.
The fresh autonomous studies receive only normalized contracts, conditions,
ordinary operation help and general research guidance. Evaluator names,
references, target phases and these parameter explanations remain outside
research workspaces.

Case 003 awaits resolution of the supplied lattice label versus the
reference. Cases 015/018 have identified models and await physical-input
construction and validation. For case 014, available abstract-level
information is insufficient to select the Hamiltonian parameters. These four
remain null in the manifest.

## Use and qualification

Set 1 supplies the original positive examples and conventional ordered and
disordered controls. Set 2 supplies the broader unprojected literature model
list; set 3 records the flat-band-projected fermions and set 4 the
iDMRG-dependent reference extraction. The
overlap enables comparisons without changing physical inputs; reusing a
retained result is identified as reuse, not a new autonomous run.

Prepare pending cases individually, checking their physical action and study
conditions before autonomous use. Evaluate the actual trajectory and retained
numerical evidence against each study's stated scope. Membership does not
require every run to obtain every topological observable, prescribe ED versus
DMRG, or make all 14 studies a mandatory development gate. Applicable observables,
unresolved results and stopping decisions still need scientific explanations.

The constrained case-014 input is generated by `kagome_ring_input.py`. Its
[numerical receiving](../../../../docs/reports/numerical-local-constraint-receiving-2026-10-12.md)
separates the checked finite action and physical measurements from larger-scale
basis construction, constrained MPS and autonomous phase research.
