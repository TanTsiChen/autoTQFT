# Numerical testset 3: flat-band-projected models

This evaluator catalog contains the two fermionic filling-1/3 cases moved
from set 2. Their current identities are set-3/case-301 and set-3/case-302;
the shared catalog maps the original 008/009 identifiers. See [all testsets](../README.md)
for the shared input and qualification boundary.

Projected-Hamiltonian input preparation and computation are future capability
development, excluded from both the first-release development plan and
acceptance. This set retains references for that later work; see the
[release scope](../../../../docs/ROADMAP.md#first-release-benchmark-and-publication-boundary).

These are **lowest-flat-band-projected interacting models**, with the
reference taking an infinite band-gap limit. The many-body Hilbert space
contains only the retained band orbitals. Ordinary unprojected real-space
hopping with density interactions defines a different calculation.

| Case | Candidate | Scientific input | Reference | Input preparation |
| --- | --- | --- | --- | --- |
| case-301 | Kagome fermion, filling 1/3 | Interaction projected into the lowest flattened band. | [PRB 85, 075116 (2012)](https://doi.org/10.1103/PhysRevB.85.075116) | Pending projected Hamiltonian and physical conditions. |
| case-302 | Honeycomb fermion, filling 1/3 | Interaction projected into the lowest flattened band; distinct from unprojected set-1/case-103. | [PRB 85, 075116 (2012)](https://doi.org/10.1103/PhysRevB.85.075116) | Pending projected Hamiltonian and physical conditions. |

The reference is [Zoology of fractional Chern insulators](https://arxiv.org/abs/1111.1172).
Filling is particle number divided by the number of retained one-particle
band states, not by the number of real-space lattice sites. Preparing an
input requires the band basis and projected interaction matrix elements.
Real-space regional measurements also require the embedding into physical
lattice sites; a partition of band orbitals is not the same subsystem.

Both input pairs remain null in [cases.json](cases.json). Neither case is currently
executable or scientifically qualified by catalog registration. Future
autonomous studies use the standard physical-contract handoff, with the
projection explicit in the scientific input. No model-specific launch or
solver policy is introduced here.

This catalog, model names, references and expected Laughlin-type order are
evaluator information and stay outside blind agent workspaces. The agent
must receive the actual Hamiltonian, projection and physical conditions;
anonymization must not hide the physical Hilbert space being studied.

The [published-calculation table](literature.md) records finite projected-ED
sizes and observables. An infinite band-gap approximation is not iDMRG.
