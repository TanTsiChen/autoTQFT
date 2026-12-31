# Research roadmap

[autoTQFT](../README.md) · [Contents](README.md)

autoTQFT aims to discover **new topological orders** and **new ways to realize
them in microscopic systems**. Its first applications concern anyons in two
spatial dimensions, where exact algebraic predictions and numerical
observations can address the same physical questions.

## From known examples to open problems

**[Category research](FUSION_CATEGORIES.md).** The first category calculations treated fusion rules with at most one
independent channel per outcome. Extending exact verification to several
channels made it possible to study more general fusion rules.
The [AnyonWiki verification results](../STATUS.md#anyonwiki-validation) show how the verifier performs on data from an independent public catalogue.

**[Lattice research](LATTICE_MODELS.md).** A [common model format](guides/lattice-models.md#lattice-definition-interpretation) connects the search for
microscopic interactions with numerical simulations. In the [benchmarks](numerics/benchmarks.md), the numerical agent investigates established models without knowing the target phase. In a new search the same procedure lets an unexpected
numerical result guide the next proposal.

<p align="center">
  <a href="assets/milestones.png"><img src="assets/milestones.png" width="790" alt="Development timeline for the category verifier, model proposals and numerical tools, with the research results that informed them."></a>
</p>

The bars show daily commits on a square-root scale. The numbered milestones connect changes in the tools with the investigations that motivated them. The [research highlights](RESEARCH_HIGHLIGHTS.md) describe the scientific results.

## Open questions

- **Which calculation should the agent try next?** In the [bilayer study](agents/workflow.md#from-a-target-to-a-lattice-model), inspecting the spectrum led researchers to request modular data. An open problem is how an agent can recognize when a new observable would resolve an ambiguity more effectively than a larger system, and when the available evidence calls for human review.

- **Which anyon theories are possible?** The [rank-six construction](RESEARCH_HIGHLIGHTS.md#finding-and-verifying-a-rank-six-fusion-category)
  involved four channels for a single fusion outcome. Extending the search
  to larger families requires methods to construct consistent data,
  distinguish inequivalent solutions and determine which braidings support
  universal quantum computation.
- **Which interactions realize them?** Model searches explore how a
  mechanism proposed for an anyon theory might be implemented on a lattice.
  The [Fibonacci bilayer](RESEARCH_HIGHLIGHTS.md#chiral-fibonacci-order-in-a-spin-bilayer)
  illustrates how a proposed condensation mechanism guided the choice of
  short-range interactions. A central challenge is to find observables and
  geometries that distinguish competing explanations at accessible sizes.
- **How far can the physical interpretation extend?** A category can have well-defined nonunitary mathematical data even when the direct unitary interpretation fails. An open direction is to study what physical questions those data can address.
- **How can agents reuse methods?** A method developed to resolve one research question may apply to a new category or a different lattice geometry. The challenge is to identify which assumptions carry over.

## Learning across models

**A model proposed for one phase can show evidence for another.** For example,
a search for non-Abelian order led to [semion signatures on the honeycomb
lattice](RESEARCH_HIGHLIGHTS.md#semion-signatures-on-the-honeycomb-lattice).
A difficulty encountered in a single calculation can also lead to a new
method, such as [checking the winding of entanglement cuts](../prototype/autotqft/numerical/entanglement.md#check-winding).

The [research archive](reports/README.md) contains reports on individual studies.
Extending it into a searchable collection would connect
theories, models and evidence across studies. For example, a researcher could ask which interactions
have produced the same anyon statistics on different lattices, which
alternatives have been tested and where finite systems leave the answer
open.

## Connections to experiment

Two related questions extend beyond the present calculations. Can the
mechanisms suggested by model searches be realized in **quantum materials**?
Can measurements on **quantum simulators** provide feedback for subsequent
searches when classical simulations become too costly? Both require a
physical correspondence between the model, the experimental system and
the observables being compared.

[Research highlights](RESEARCH_HIGHLIGHTS.md) · [Project status](../STATUS.md) · [Development plan](ROADMAP.md)
