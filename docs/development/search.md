# Search methods and integration

[autoTQFT](../../README.md) · [Development](../DEVELOPMENT.md) · [Technical specifications](specifications.md#category-research)

Use this guide to follow a candidate from a choice of fusion rules to a
verified presentation. The [search design](../CANDIDATE_SEARCH_DESIGN.md#search-contract)
defines what each step establishes.

## Choose a construction

- [Symmetry and structured constructions](../design/symmetry-native-proposal-lane.md)
  use additional structure to constrain the search.
- [Bounded enumeration](../design/ring-pipeline.md) starts from an explicit
  finite range of based rings. A claim of exhaustive coverage requires a
  separate argument for that range.
- [Agentic category research](../guides/category-search.md#generated-category-method-research)
  describes how to explore a new question or develop a method in
  [DeepSeek Harness](../../integrations/dsh/README.md).

## Check the result

1. [Verify a complete presentation](../guides/categories.md#verify-a-complete-presentation).
   Include braiding data when the claim concerns the supplied braiding.
2. To compare candidates, use the procedure for [matrix](../guides/equivalence.md#compare-matrix-presentations)
   or [scalar presentations](../guides/equivalence.md#compare-scalar-presentations).
   Two valid presentations may describe the same category.
3. To compare modular data with an external source, check the
   [AnyonWiki comparison conventions](../design/anyonwiki-sl2-source-blind-product-projection-and-comparison.md).
   Agreement of modular data alone leaves category equivalence open.

The [semion example](../../examples/semion/README.md) follows a small
braided input through verification and interpretation. For implementation
changes, see the [theory package](../../prototype/README.md),
[Julia kernels](../../prototype/jl/README.md) and
[validation requirements](../design/theory-development-execution-plan.md).
