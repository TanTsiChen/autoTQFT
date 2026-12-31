# Category research

<a id="fusion-categories"></a>

[autoTQFT](../README.md) · [Contents](README.md)

Given a set of fusion rules, can one construct a fusion category? If so, does it admit a braiding? The category agent searches for a construction. An independent program verifies the proposed data in exact arithmetic and reports any missing entries or violated equations.

[Construct a category](category/construction.md) · [Verify a candidate](category/verifier.md) · [Interpret a braiding](category/interpreter.md)

## Starting from fusion rules

<p align="center">
  <a href="assets/fusion-braiding.png"><img src="assets/fusion-braiding.png" width="649" alt="A fusion vertex with a channel label, two fusion trees related by a change of basis, and a braided vertex."></a>
</p>

- **Fusion multiplicities *N*** count the independent channels for a fixed pair of inputs and a fixed output. The index μ labels one such channel.
- **Associativity matrices *F*** relate bases in which different pairs fuse first. Each basis includes an intermediate simple object and the channel labels at its two vertices.
- **Braiding matrices *R*** exchange two particles with a specified fusion outcome.

[**Fusion and braiding of anyons**](category/anyon-theory.md) develops the notation in the diagrams from fusion spaces through the pentagon and hexagon equations to mutual braiding and local excitations.

A solution for *N* and *F* alone establishes a fusion category. A solution for *R* gives a braiding compatible with those data. The [rank-six study](agents/workflow.md#from-fusion-rules-to-a-category) illustrates why these questions can have different answers.

## Research tools

| Topic | Scientific question |
| --- | --- |
| [Category search and construction](category/construction.md) | How can a candidate solution be found? |
| [Category verifier](category/verifier.md) | Do the supplied data satisfy the axioms and consistency equations? |
| [TQFT interpreter](category/interpreter.md) | Does the given braiding describe a bulk anyon theory, and what does it predict? |

<a id="from-braiding-to-physics"></a>
<a id="the-semion-theory"></a>

[**Verify the semion category and interpret its braiding**](../examples/semion/README.md) · [**Find a sign error in the Fibonacci data**](category/verifier.md#worked-example-with-one-wrong-sign)

## Further topics

<a id="quantum-computation-by-braiding"></a>

- [Topological quantum computation](category/quantum-computation.md) — Study how braiding acts on encoded states.

### Category equivalence

Relabelling the simple objects or changing fusion bases can give different matrices for the same category. A fusion equivalence must preserve the fusion rules and relate the *F*-matrices under these changes. A braided equivalence must also relate the *R*-matrices under the same changes.

The [semion and anti-semion](reference/equivalence.md#scalar-presentations) are equivalent as fusion categories. Their exchange phases *i* and −*i* make them inequivalent as braided categories.

[Compare scalar presentations](guides/equivalence.md#compare-scalar-presentations) · [Compare matrix presentations](guides/equivalence.md#compare-matrix-presentations) · [Equivalence API](reference/equivalence.md)

[Category research highlights](RESEARCH_HIGHLIGHTS.md#category-research) · [Python API](REFERENCE.md#python-api)
