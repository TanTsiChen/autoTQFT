# Category data and physical predictions

[Contents](README.md) · [Category research](FUSION_CATEGORIES.md) · [Reference](REFERENCE.md)

This reference describes the mathematical data used in category searches,
the conclusions available from exact verification and the additional
structure needed to make predictions for a lattice study.

| Mathematical reference | Topics |
| --- | --- |
| **[Fusion data and discovery](#fusion-rules-categories-and-topological-orders)** | Fusion rules, fusion categories, topological order and novelty |
| <a id="two-search-coordinates"></a><a id="bounded-enumerationcoverage-coordinate"></a><a id="symmetry-coordinate"></a><a id="proposal-methods"></a><a id="exact-verification"></a><a id="symbolic-computation-and-performance"></a><a id="identity-classification-and-novelty"></a><a id="reference-examples-and-discovery"></a>**[Search and verification](methods/verification.md)** | Enumeration, symmetry, verification, equivalence and examples |
| <a id="from-category-to-realization"></a><a id="limits-of-the-conclusions"></a><a id="scientific-nonclaims"></a>**[Physical predictions](methods/predictions.md)** | Additional physical structure, measurements and limits of the conclusions |

<a id="the-objects-are-not-interchangeable"></a>

## Fusion rules, categories and topological orders

A based ring records fusion multiplicities

```math
X_a X_b = \sum_c N_{ab}^{c} X_c.
```

It is necessary categorical data, but it is not a fusion category. A fusion
category additionally needs associators `F` satisfying all pentagon and unit
constraints. A braided fusion category needs complete braiding data `R`
satisfying both hexagons. Pivotal, spherical, ribbon, modular, and compatible
unitary structures add further data and predicates.

A TQFT claim is a later typed construction. It includes dimension,
tangential/framing structure, anomaly and invertible-sector information, and a
construction or axiomatic definition. A modular category does not become an
unqualified TQFT record through an implicit cast.

Likewise, a microscopic Hamiltonian proposal and finite numerical evidence are
different scientific objects. Exact categorical consistency does not prove a
lattice realization, and numerical compatibility does not prove category
coherence.

The maintained type boundaries are specified in
[Theory and realization contracts](THEORY_AND_REALIZATION_CONTRACTS.md).

<a id="category-discovery-proposition"></a>

## What constitutes a discovery

Exact mathematical requirements do not determine an affordable construction or
completion strategy. Category research includes inventing and revising ansatze,
bases, decompositions and algorithms, using the package's qualified tools to test
them. LLM reasoning is a research method, not evidence of correctness or an assumed
advantage. The [theory package boundary](ARCHITECTURE.md#theory-package-boundary)
supports that open research and independent mathematical calls.

The complete-category acceptance path within that research loop is:

```text
method-labelled untrusted proposal
  -> cheap exact necessary rejection
  -> construction or necessary completion to complete exact N/F or N/F/R
  -> qualified canonical exact verification
  -> scoped identity/equivalence where computed
  -> content-bound retained evidence
```

For the first braided pilots, a positive terminal requires complete exact
`N/F/R`. A family name, symmetry parameter, based ring, ansatz, partial table,
model response, or numerical seed remains a proposal until deterministic code
materializes any missing data and the exact verifier accepts the complete
asserted profile. Already complete supplied data need no missing-data solve.
Complete verified N/F or N/F/R can be retained with identity unresolved; this
does not establish distinctness, novelty or a physical TQFT.

This strict terminal boundary is compatible with nonexhaustive discovery.
The scientific focus is symmetry/structured construction with an LLM category
proposer, including high rank and fusion multiplicity greater than one.
Low-rank known examples calibrate the mathematics; they are not the final
discovery objective. A compact exact construction or a useful restricted
ansatz can reach a complete witness without enumerating all rings or solutions.
Rank and multiplicity alone imply neither difficulty nor novelty.
