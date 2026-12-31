# Reference

[autoTQFT](../README.md) · [Contents](README.md)

Use the [installation guide](INSTALL_AND_OPERATE.md) to set up the local environment. Python examples assume the repository root as the working directory. The same scientific operations are available to scripts and research agents.

## Python API

| Topic | Common operations |
| --- | --- |
| [Category construction and verification](reference/categories.md) | Construct a product, verify complete data, reopen a proof |
| [Category equivalence](reference/equivalence.md) | Compare two presentations at a specified scope |
| [TQFT interpretation](reference/interpretation.md) | Interpret a braiding or study a selected spin extension |
| [Braid actions and quantum computation](category/quantum-computation.md) | Derive generators, verify a local image and check a register encoding |
| [Lattice models](reference/lattice.md) | Read a model and resolve physical conditions |
| [Numerical calculations](reference/numerics.md) | Build a Hamiltonian, select a sector, run ED or DMRG |
| [Observables and measurements](reference/measurements.md) | Measure local spin, search for MES and combine overlaps |

## Command line

| Task | Guides |
| --- | --- |
| Category calculations | [Construction and verification](guides/categories.md) · [Equivalence](guides/equivalence.md) · [Interpretation](guides/interpretation.md) |
| Lattice calculations | [Inspect a Hamiltonian](guides/lattice-models.md) · [Physical inputs](guides/lattice-models/inputs.md) · [Numerical studies](guides/numerical-research.md) |
| Research agents | [DSH launch](agents/running.md) · [Category search](guides/category-search.md) · [Proposal](guides/model-search.md) · [Comparison](guides/numerical-research/proposals.md) |
| Compute environments | [Scientific dependencies](guides/environments.md) · [Execution](guides/execution.md) · [Continuation](guides/continuation.md) |

## Data formats

- **Category data** — [Complete semion input](../prototype/fixtures/braid_capability/a1-level-1.json) · [Verification records](guides/category-records.md)
- **Lattice data** — [Model definition](design/lattice-model-contract-draft.md) · [Physical conditions](design/lattice-physical-conditions.md) · [Worked example](lattice/contract.md)
- **Research records** — [Proofs and external checks](guides/proofs.md) · [Lattice model records](guides/model-records.md) · [Earlier comparison records](guides/comparison.md#research-episode-inspection-and-numerical-continuation)

[Mathematical conventions](SCIENTIFIC_METHODS.md) · [Operation index](INSTALL_AND_OPERATE.md#operation-index) · [Technical specifications](development/specifications.md)
