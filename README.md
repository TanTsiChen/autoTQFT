<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/autotqft-dark.svg">
    <img src="docs/assets/autotqft-light.svg" width="340" alt="autoTQFT">
  </picture>
</p>

<p align="center"><strong>Automated research on topological&nbsp;quantum&nbsp;matter</strong></p>

<p align="center">
  <a href="LICENSE"><img alt="Code licensed under Apache 2.0" src="https://img.shields.io/badge/code-Apache%202.0-2769a7"></a>
  <a href="LICENSES/CC-BY-4.0.txt"><img alt="Documentation and data licensed under CC BY 4.0" src="https://img.shields.io/badge/docs%20%26%20data-CC%20BY%204.0-067c79"></a>
  <a href="https://github.com/TanTsiChen/autoTQFT/actions/workflows/ci.yml?query=branch%3Amain"><img alt="Repository checks on main" src="https://github.com/TanTsiChen/autoTQFT/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://arxiv.org/abs/2612.49146"><img alt="arXiv:2612.49146" src="https://img.shields.io/badge/arXiv-2612.49146-b31b1b"></a>
</p>

<p align="center">
  <a href="docs/INSTALL_AND_OPERATE.md">Getting&nbsp;started</a> ·
  <a href="docs/SCIENCE_OVERVIEW.md">Agentic&nbsp;framework</a> ·
  <a href="docs/RESEARCH_HIGHLIGHTS.md">Research&nbsp;highlights</a> ·
  <a href="docs/RESEARCH_ROADMAP.md">Roadmap</a>
</p>

**autoTQFT** is a system of AI agents for exploring topological quantum field theories (TQFTs) and their microscopic realizations in two spatial dimensions. Researchers set the scientific goals, review the findings and guide further investigations.

<a id="research-workflow"></a>

## How autoTQFT works

autoTQFT couples agentic exploration with **exact verification** in category research and **numerical assessment** in lattice research. Agents propose constructions, choose how to investigate them and use the feedback to refine both their proposals and their methods.

| | [Category research](docs/FUSION_CATEGORIES.md) | [Lattice research](docs/LATTICE_MODELS.md) |
| --- | --- | --- |
| **Agentic exploration** | Fusion rules and category constructions | Physical mechanisms and microscopic Hamiltonians |
| **Independent evaluation** | [Exact verification](docs/category/verifier.md) of the category data | [Numerical assessment](docs/NUMERICAL_SIMULATIONS.md) using ED or DMRG, with the target withheld |
| **Feedback** | Missing entries or violated equations | Observables, physical interpretation and uncertainties |

When a lattice search has a target theory, a comparison agent relates the numerical findings to its predictions. [See how feedback shaped two searches](docs/agents/workflow.md).

## Research highlights

- **[From a rank-six fusion category to universal quantum computation](docs/RESEARCH_HIGHLIGHTS.md#category-research)** —
  The agent resolved an open categorification problem and identified a qutrit
  encoding for universal quantum computation by braiding in the associated
  bosonic and fermionic topological orders.
- **[A candidate for chiral Fibonacci order](docs/RESEARCH_HIGHLIGHTS.md#chiral-fibonacci-order-in-a-spin-bilayer)** —
  A search over interlayer couplings led to a bilayer spin model with plaquette
  exchange. Its finite-size spectrum and modular *S* matrix are consistent with
  Fibonacci order.

## Getting started

[Install autoTQFT](docs/INSTALL_AND_OPERATE.md) with Python 3.12. The scientific tools can run independently of the agents.

- [**Verify a category**](examples/semion/README.md) with [Julia](docs/INSTALL_AND_OPERATE.md#exact-category-calculations) and calculate the predictions of the semion theory.
- [**Diagonalize six small lattice models**](examples/testset-1/README.md) with the core packages. For larger systems, [iterative exact diagonalization (ED)](docs/numerics/solvers.md) uses [SLEPc](https://doi.org/10.1145/1089014.1089019) with LOBPCG by default or generalized Davidson.
- [**Run density matrix renormalization group (DMRG) calculations**](docs/numerics/dmrg.md) with two-site updates in [TeNPy](https://doi.org/10.21468/SciPostPhysCodeb.41).

[Run a research agent](docs/INSTALL_AND_OPERATE.md#running-agents) · [Full contents](docs/README.md) · [Python and command-line reference](docs/REFERENCE.md) · [Development](docs/DEVELOPMENT.md)

<a id="repository-structure"></a>

<details>
<summary><strong>Repository layout</strong></summary>

| Directory | Contents |
| --- | --- |
| [`prototype/autotqft/`](prototype/autotqft/) | Python packages for category research, lattice models and numerical calculations |
| [`prototype/jl/`](prototype/jl/) | Exact mathematical methods in Julia |
| [`integrations/dsh/`](integrations/dsh/) | Agent integration with DeepSeek Harness |
| [`harness/`](harness/) | Model specifications, examples and numerical agent benchmarks |
| [`rings/`](rings/) and [`symmetry/`](symmetry/) | Fusion rules and category constructions |
| [`sources/`](sources/) | References to external validation data |
| [`examples/`](examples/) and [`docs/reports/`](docs/reports/) | Examples, research results and supporting calculations |
| [`docs/`](docs/) and [`scripts/`](scripts/) | Documentation, setup and development tools |

</details>

## Licenses

The following licenses apply to original autoTQFT materials in this repository and the [supporting archives](#paper).

- **Software**, including code examples, analysis scripts and plotting code, is licensed under the [Apache License 2.0](LICENSE).
- **Documentation, research reports, data and figures** are licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSES/CC-BY-4.0.txt).

Third-party software and data, including the [original AnyonWiki downloads](sources/README.md#anyonwiki-data-and-attribution), retain their own terms.

## Paper

[*Agentic exploration of topological quantum matter*](https://arxiv.org/abs/2612.49146)<br>
Qicheng Tang, Liangdong Hu, Naixu Guo, Wei Zhu and Jiaqi Cai (2026)

[Supporting data and scripts](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-materials-v1/data/manuscript-materials/README.md) · [CITATION.cff](CITATION.cff)

To credit autoTQFT, cite the [paper](https://arxiv.org/abs/2612.49146).

```bibtex
@misc{tang2026agenticexplorationtopologicalquantum,
  title         = {Agentic exploration of topological quantum matter},
  author        = {Qicheng Tang and Liangdong Hu and Naixu Guo and
                   Wei Zhu and Jiaqi Cai},
  year          = {2026},
  eprint        = {2612.49146},
  archivePrefix = {arXiv},
  primaryClass  = {cond-mat.str-el},
  url           = {https://arxiv.org/abs/2612.49146},
}
```
