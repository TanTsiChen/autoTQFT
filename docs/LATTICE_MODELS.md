# Lattice research

<a id="lattice-models"></a>

[autoTQFT](../README.md) · [Contents](README.md)

Which microscopic interactions could realize a proposed topological order? The model proposer develops a physical mechanism and turns it into a Hamiltonian. Independent numerical assessment and comparison with theory help the proposer decide what to investigate next.

**[Start with a target](lattice/search.md)** to explore candidate models. The target can come from the literature, a researcher or a [verified category](category/interpreter.md). **[Start with a Hamiltonian](NUMERICAL_SIMULATIONS.md)** to investigate a model without specifying any target.

<p align="center">
  <a href="assets/model-search.svg"><img src="assets/model-search.svg" width="729" alt="The target theory informs the proposer and comparison agent. The numerical agent receives the physical model independently."></a>
</p>

## Lattice model search

<a id="from-a-mechanism-to-a-hamiltonian"></a>

The [**lattice model proposer**](lattice/search.md#lattice-model-proposer) compares a proposal with known models. It can refine the mechanism analytically, seek an independent review or submit a Hamiltonian for numerical study.

After the numerical agent reports its findings, a [**comparison agent**](lattice/search.md#comparison-and-feedback) examines the evidence for the target and competing explanations. The proposer receives both reports. A disagreement can motivate a different interaction. An ambiguous spectrum can motivate another measurement, as in the [Fibonacci bilayer search](agents/workflow.md#from-a-target-to-a-lattice-model).

[Prepare a proposal](lattice/search.md#prepare-a-proposal) · [Comparison and feedback](lattice/search.md#comparison-and-feedback)

## Numerical investigation

<a id="what-can-a-finite-system-tell-us"></a>

The [**numerical agent**](NUMERICAL_SIMULATIONS.md) chooses the system sizes and geometries, solves for low-energy states by ED or DMRG and investigates topological signatures. It receives the physical problem without the proposed phase or its predicted observables. Its assessment describes the observations, their physical interpretation and uncertainties.

[Start a numerical study](guides/numerical-research.md#ordinary-file-numerical-research) · [Calculate directly in Python](reference/numerics.md) · [Numerical agent benchmarks](numerics/benchmarks.md)

## Lattice model contract

The [**lattice model contract**](lattice/contract.md) specifies geometry, local degrees of freedom, interactions and physical constraints. See how to [write an Ising Hamiltonian](lattice/contract.md#write-an-ising-model) or [select the particle-number sector](reference/lattice.md) of a hard-core boson model.

<a id="the-fibonacci-bilayer"></a>
<a id="comparison-with-theory"></a>

[Example of a model search](lattice/search.md#the-fibonacci-bilayer) · [Lattice research highlights](RESEARCH_HIGHLIGHTS.md#lattice-research)
