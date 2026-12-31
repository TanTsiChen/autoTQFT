# Category search and construction

[autoTQFT](../../README.md) · [Contents](../README.md) · [Category research](../FUSION_CATEGORIES.md)

A search can begin with a known fusion ring or with a family of candidate rules. A categorification problem asks whether a particular set of rules admits associativity matrices satisfying the fusion category axioms.

[Fusion spaces and notation](anyon-theory.md) · [Start a category search](../guides/category-search.md) · [Construct a tensor product](../reference/categories.md#construct-a-product)

## Choose a search method

| Starting point | What the agent can do |
| --- | --- |
| A known family | Select parameters and run an existing [construction](../guides/constructions.md). |
| Explicit candidate matrices | Submit [complete data](../reference/categories.md#verify-a-presentation) and use the first failure to narrow the search. |
| An open problem | Write and run a [new construction program](../guides/category-search.md#generated-category-method-research), inspect its output and revise the method. |

## Select fusion rules

The unit, duals and associativity of fusion constrain the non-negative integers *N*. The search can use a rank or multiplicity bound to enumerate candidate rules, or exploit a symmetry to study a family of them. A bound specifies which candidates a search can cover.

## Construct associativity matrices

For three inputs and a fixed output, list the channels in the two fusion trees. The entries of *F* relate these two bases. Unit conventions fix some entries. Tensoring by invertible simple objects can relate others.

<p align="center">
  <a href="../assets/fusion-braiding.png"><img src="../assets/fusion-braiding.png" width="550" alt="The intermediate labels x and y identify the two ways to fuse three simple objects."></a>
</p>

In the [rank-six construction](../agents/workflow.md#from-fusion-rules-to-a-category), four invertible simple objects form a group under fusion. The agent first solved a closed subsystem of pentagon equations with at most one non-invertible input. Each step allowed one more non-invertible input and reused the previously determined entries.

## Test a proposal and refine the search

The [category verifier](verifier.md) requires the complete candidate data. A violated equation can guide a change of variables, a revised ansatz or a different construction method. Excluding a particular ansatz leaves other solutions possible. A claim that no categorification exists requires an obstruction covering all choices.

A verified fusion category supports additional questions. A search for a braiding adds *R* and the hexagon equations. Comparing two solutions requires an [equivalence check](../FUSION_CATEGORIES.md#category-equivalence).

[Construction commands](../guides/categories.md#mathematical-construction-research) · [Agent programs](../guides/category-search.md) · [Category API](../reference/categories.md)
