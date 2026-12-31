# Contents

<a id="autotqft-documentation"></a>

[autoTQFT](../README.md)

[Getting started](#getting-started) · [Agentic framework](#agentic-framework) · [Category research](#category-research) · [Lattice research](#lattice-research)<br>
[Research highlights](#research-highlights) · [Roadmap](#roadmap) · [Reference](#reference) · [Development](#development)

## Getting started

[Installation and first calculations](INSTALL_AND_OPERATE.md) · [Semion example](../examples/semion/README.md) · [Diagnose a wrong sign](category/verifier.md#worked-example-with-one-wrong-sign) · [Six lattice models](../examples/testset-1/README.md) · [ED and DMRG on the same lattice](reference/numerics.md#build-the-operator)

<a id="illustrated-guides"></a>

<a id="running-research-agents"></a>

## Agentic framework

[Framework overview](SCIENCE_OVERVIEW.md) · [DeepSeek Harness](agents/harness.md) · [Running research agents](agents/running.md)

[Research workflow](agents/workflow.md) — [Rank-six category](agents/workflow.md#from-fusion-rules-to-a-category) · [Fibonacci bilayer](agents/workflow.md#from-a-target-to-a-lattice-model) · [Independent numerical study](agents/workflow.md#from-a-hamiltonian-to-observables)

<a id="research-tools"></a>

## Category research

<a href="category/interpreter.md#relate-the-data-to-observables"><img align="right" src="assets/hopf-link.svg" width="20%" alt="Two anyon world lines forming a Hopf link"></a>

[**Category research overview**](FUSION_CATEGORIES.md) · [Fusion and braiding of anyons](category/anyon-theory.md)

- [Category search and construction](category/construction.md)
- [Category verifier](category/verifier.md)
- [TQFT interpreter](category/interpreter.md)
- Further topics — [Category equivalence](FUSION_CATEGORIES.md#category-equivalence) and [Topological quantum computation](category/quantum-computation.md)

## Lattice research

<a href="numerics/modular-data.md"><img align="right" src="assets/torus-windings.svg" width="20%" alt="Two winding directions for entanglement cuts on a torus"></a>

[**Lattice research overview**](LATTICE_MODELS.md) · [Lattice model contract](lattice/contract.md)

- [Lattice model search](lattice/search.md)
  - [Model proposer](lattice/search.md#lattice-model-proposer) · [Comparison and feedback](lattice/search.md#comparison-and-feedback)
- [Numerical investigation](NUMERICAL_SIMULATIONS.md)
  - [Agent design](NUMERICAL_SIMULATIONS.md#agent-design)
  - Numerical methods — [Exact diagonalization](numerics/solvers.md) · [DMRG](numerics/dmrg.md)
  - [Topological signatures](NUMERICAL_SIMULATIONS.md#topological-signatures) — [Degeneracy and gap](numerics/measurements.md) · [Local indistinguishability](numerics/local-observables.md) · [Modular data](numerics/modular-data.md) · [Topological entanglement entropy](numerics/entropy.md)
  - [Numerical agent benchmarks](numerics/benchmarks.md) — [Models](numerics/benchmarks.md#model-catalogue) · [Previously reported calculations](numerics/benchmarks.md#previously-reported-calculations) · [Agent results](numerics/benchmark-results.md)

<a id="research-archive"></a>

## Research highlights

[Selected results](RESEARCH_HIGHLIGHTS.md) in [category research](RESEARCH_HIGHLIGHTS.md#category-research) and [lattice research](RESEARCH_HIGHLIGHTS.md#lattice-research) · [Research reports](reports/README.md)

## Roadmap

[Research milestones](RESEARCH_ROADMAP.md#from-known-examples-to-open-problems) · [Open questions](RESEARCH_ROADMAP.md#open-questions) · [Connections to experiment](RESEARCH_ROADMAP.md#connections-to-experiment)

## Reference

[Python API](REFERENCE.md#python-api) · [Command line](REFERENCE.md#command-line) · [Data formats](REFERENCE.md#data-formats)

## Development

[**Development overview**](DEVELOPMENT.md) · [Project status](../STATUS.md)

- [Architecture](ARCHITECTURE.md) · [System overview](SYSTEM_OVERVIEW.md)
- [Technical specifications](development/specifications.md) — [Category research](development/specifications.md#category-research) · [Lattice research](development/specifications.md#lattice-research) · [Shared infrastructure](development/specifications.md#shared-infrastructure)
- [Development plan](ROADMAP.md#development-priorities)
- [Development guidelines](../CONTRIBUTING.md) · [Environment and testing](development/guidelines.md) · [Documentation](DOCUMENTATION.md) · [Privacy](PRIVACY_AND_INFORMATION_POLICY.md)
- [Archive](development/archive.md) · [Design decisions](decisions/README.md) · [Research reports](reports/README.md)
