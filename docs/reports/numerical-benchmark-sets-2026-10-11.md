# Numerical benchmark catalog publication

The [catalog](../../harness/benchmarks/numerical/README.md) separates four
evaluation purposes without adding a research controller or solver mode:

| Set | Entries / prepared | Purpose |
| --- | ---: | --- |
| 1 | 6 / 6 | Original four topological candidates and two gapped Ising controls. |
| 2 | 14 / 10 | Unprojected literature models with finite-system reference evidence. |
| 3 | 2 / 0 | Kagome and honeycomb fermion interactions projected into a flat band. |
| 4 | 1 / 1 | Kagome exchange/chirality; the cited modular extraction starts from iDMRG. |

The 23 entries represent 20 distinct candidates. Three references reuse set-1
inputs, so 17 prepared entries contain 14 distinct physical-input pairs.
Unprepared entries have null paths, not guessed Hamiltonians. The unidentified
honeycomb Z2 entry is excluded. Original case numbers remain stable.

Each literature table distinguishes sites, cells and projected orbitals;
finite ED, finite DMRG and iDMRG; U(1) states and SU(2) multiplets; and the
specific measured quantities. Missing or unverified settings are explicit.
A finite torus assembled from infinite MPS belongs to the iDMRG reference
route. Mixed-method papers retain their independently established finite
results. Set 4 is a statement about the verified reference route, not a claim
that finite methods cannot work or an implementation of iDMRG.

Only ordinary Hamiltonians and physical conditions cross
`prepare_numerical_study`. Catalog labels, literature targets and successful
reference parameters are evaluator information, excluded from blind numerical
input. Prepared inputs and scientifically qualified studies are separate facts.
The ongoing broader studies do not constitute a whole-set pass.

Publication is assembled on main `aae848e5a`. All 13 public numerical-input
tests pass, including selected exact Hamiltonian columns and extent-dependent
physical conditions for every distinct prepared input. The original six pairs
retain their bytes. Catalog paths and links are checked; no runtime, state
archive, private cluster profile or account configuration is included.

This is input transport and catalog qualification. It neither reruns the
original six scientific studies nor turns literature results into project
results. Original evidence, qualified runtimes and temporary-test cleanup
retain their existing owners.
