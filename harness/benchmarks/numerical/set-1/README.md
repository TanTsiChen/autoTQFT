# Numerical testset 1: original six-model controls

All six entries in [cases.json](cases.json) have prepared `lattice-model@v2`
Hamiltonians and separate physical conditions. Input paths are relative to
this directory. The original physical bytes are preserved; moving the inputs
under `set-1/` does not change their Hamiltonians, study scope or evidence.

| Case | Developer identity | Physical scope | Input preparation |
| --- | --- | --- | --- |
| case-001 | Toric code | Unrestricted | Prepared |
| case-002 | Honeycomb hard-core boson | Particle number = unit-cell count / 2 | Prepared |
| case-003 | Checkerboard hard-core boson | Particle number = unit-cell count / 4 | Prepared |
| case-004 | Honeycomb spinless fermion | Particle number = unit-cell count / 3 | Prepared |
| case-005 | Ordered gapped square Ising | Unrestricted | Prepared |
| case-006 | Disordered gapped square Ising | Unrestricted | Prepared |

The model names and benchmark expectations are evaluator information. New
autonomous studies use the [shared physical-input boundary](../README.md#physical-inputs)
without providing these names or expected topological data to the agent.

All six studies have completed independent receiving in both the unconstrained
campaign, which selected ED, and the requested small-ED/native-DMRG campaign.
The latter has 3,782 retained-data comparisons. These qualify the recorded
finite scientific conclusions and matched methods; they do not establish
complete universal TEE/S/T for every positive case or a new integrated release.
See the [receiving scope](../../../../docs/reports/numerical-contract-benchmarks-publication-2026-10-10.md#physical-input-and-qualification).

The three formerly duplicated literature models now belong only to this set;
the [shared catalog](../README.md) maps their historical set-2 identifiers.
The finite kagome exchange/chirality candidate previously called
the seventh model is [set-4/case-004](../set-4/README.md#kagome-input-and-existing-study)
and remains outside this six-model set.

The [published-calculation table](literature.md) separates ED evidence from
analytic controls and identifies which observables were actually extracted.
