# Agentic framework

<a id="about-autotqft"></a>

[autoTQFT](../README.md) · [Contents](README.md)

In autoTQFT, large language model agents propose constructions and develop methods to investigate them. Two questions illustrate how independent feedback guides their next steps. Can a set of fusion rules define a consistent theory? Which microscopic interactions could realize a target topological order?

<p align="center">
  <a href="assets/research-workflow.png"><img src="assets/research-workflow.png" width="763" alt="Category search receives exact verification results. Lattice proposals receive an independent numerical assessment and a comparison with theory. Researchers guide both studies."></a>
</p>

## How feedback guides the search

**Exact verification.** In [category research](FUSION_CATEGORIES.md), an agent can use symmetry, symbolic algebra or numerical fitting to find a candidate. The [verifier](category/verifier.md) checks the complete data in exact arithmetic. A violated pentagon equation identifies the fusion channels involved. The agent can trace the violation back to a [sign error](category/verifier.md#worked-example-with-one-wrong-sign) or revisit an assumption in the construction. Passing the check establishes the axioms in the requested scope. Whether the solution is new is a [separate question](FUSION_CATEGORIES.md#category-equivalence).

**Numerical assessment.** In [lattice research](LATTICE_MODELS.md), a proposer can suggest a Hamiltonian expected to have two ground states. An independent [numerical agent](NUMERICAL_SIMULATIONS.md) receives the physical model and constraints without the target or its predictions. If it finds two low-lying states, it can ask whether a local measurement distinguishes them. This helps distinguish symmetry breaking from topological degeneracy. The result depends on the system size, geometry and observables studied.

**Comparison with theory.** Once the numerical agent has reported its findings, the [comparison agent](lattice/search.md#comparison-and-feedback) examines them alongside the target and competing explanations. Both reports go back to the proposer. The next step might be to change an interaction, request a different measurement or leave a question open.

## Research roles

| Participant | Responsibility |
| --- | --- |
| Researchers | Set goals, review findings and redirect the investigation |
| [Category agent](category/construction.md) | Select fusion rules and construct candidate data |
| [Model proposer](lattice/search.md#lattice-model-proposer) | Turn a physical mechanism into a Hamiltonian and select the next investigation |
| [Numerical agent](NUMERICAL_SIMULATIONS.md#agent-design) | Choose sizes, geometries and numerical methods, then interpret the observations |
| [Comparison agent](lattice/search.md#comparison-and-feedback) | Assess which theoretical predictions the available observations support, contradict or leave unresolved |

The category verifier and [TQFT interpreter](category/interpreter.md) are deterministic tools. The interpreter takes verified data with a specified braiding and tests whether they describe a unitary bulk anyon theory. A lattice search can also start from a target supplied directly by the researcher or taken from the literature.

## Follow a study

- [How a group of four invertible simple objects helped solve a rank-six problem](agents/workflow.md#from-fusion-rules-to-a-category)
- [How numerical feedback guided the search for a Fibonacci spin model](agents/workflow.md#from-a-target-to-a-lattice-model)
- [How to study a Hamiltonian without specifying a target](agents/workflow.md#from-a-hamiltonian-to-observables)

[DeepSeek Harness](agents/harness.md) provides each agent with the tools and inputs for its role. [Run a research agent](agents/running.md) or [try the calculations directly](INSTALL_AND_OPERATE.md#first-calculations).

<a id="the-initial-scientific-problem"></a>
<a id="anyons-in-two-spatial-dimensions"></a>
<a id="three-ways-to-start-a-study"></a>
<a id="what-the-evidence-can-establish"></a>
<a id="research-beyond-individual-examples"></a>
<a id="the-objects-are-not-interchangeable"></a>
<a id="category-discovery-proposition"></a>
<a id="two-search-coordinates"></a>
<a id="bounded-enumerationcoverage-coordinate"></a>
<a id="symmetry-coordinate"></a>
<a id="proposal-methods"></a>
<a id="exact-verification"></a>
<a id="symbolic-computation-and-performance"></a>
<a id="identity-classification-and-novelty"></a>
<a id="reference-examples-and-discovery"></a>
<a id="from-category-to-realization"></a>
<a id="scientific-nonclaims"></a>

[Workflow and feedback](agents/workflow.md) · [Mathematical foundations](SCIENTIFIC_METHODS.md)
