# Scientific overview

autoTQFT studies exact discovery, verification, and classification of fusion
and braided fusion categories, followed by typed TQFT and realization questions
only when the categorical input supports them.

This page explains the scientific hierarchy. [Status](../STATUS.md) owns
current results and the [roadmap](ROADMAP.md) owns execution order.

## The objects are not interchangeable

A based ring records fusion multiplicities

\[
X_a X_b = \sum_c N_{ab}^{c} X_c.
\]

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

## Discovery proposition

The active scientific loop is:

```text
method-labelled untrusted proposal
  -> cheap exact necessary rejection
  -> deterministic complete exact N/F or N/F/R
  -> qualified canonical exact verification
  -> exact identity/equivalence at a declared scope
  -> content-bound retained evidence
```

For the first braided pilots, a positive terminal requires complete exact
`N/F/R`. A family name, symmetry parameter, based ring, ansatz, partial table,
model response, or numerical seed remains a proposal until deterministic code
completes the asserted profile and the exact verifier accepts it.

This strict terminal boundary is compatible with fast iteration. The first
rapid path selects symmetry families in which a compact parameter can be
completed cheaply to a whole category presentation. Invalid proposals should
fail early; valid proposals still cross the full exact boundary.

## Two search coordinates

The project uses two complementary coordinates.

### Category coordinate

Enumerate based rings inside a declared finite rank/multiplicity window, solve
their categorical equations, verify every complete output, and quotient the
verified presentations. This coordinate can support a genuine finite-window
exhaustiveness claim, but generic pentagon solving and gauge quotienting become
expensive quickly.

### Symmetry coordinate

Choose a frozen family and parameter manifest, construct its exact categorical
data from representation-theoretic or other structural input, and verify every
selected member. This reaches structured high-rank examples directly and can
preserve construction lineage, but its completeness is only family-relative.

Neither coordinate is subordinate to the other. They meet at exact category
identity/equivalence. The symmetry coordinate is implemented first in the
rapid loop because it currently reaches complete data more cheaply; the
category coordinate remains essential for unbiased finite-window search and
algorithmic discovery.

## Proposal methods

Deterministic enumeration, an LLM, GAP, literature-informed heuristics, and a
human are replaceable proposal methods inside either coordinate. Proposal
origin is retained for evaluation but is not consumed as validity evidence.

An LLM is expected to be most useful for compact parameters, structured
ansätze, decompositions, or heuristics. It does not remove the need to compute
complete `F/R`. Its allocation is learned from terminal verified and distinct
identity yield, cost, and failure classes; no permanent percentage is assumed.
Before assigning model slots, measure the deterministic orbit and cheap-
invariant floor. A finite family whose deterministic arm already saturates the
slot-level identity-yield ceiling is a control, not an informative LLM
proposal question.

GAP is useful for finite groups, characters, cohomology, orbits, and
representations. It is not assumed to replace a generic symbolic pentagon
solver or the canonical exact verifier.

See [Candidate search design](CANDIDATE_SEARCH_DESIGN.md).

## Exact verification

Exact verification evaluates the declared equations on a frozen complete
presentation using exact rational/algebraic arithmetic. A verifier result is
scoped by:

- exact subject bytes;
- profile and proposition version;
- coordinate conventions and field/root encoding;
- source/runtime implementation binding required by the claim; and
- complete predicate/coordinate accounting.

One qualified canonical verifier checks every ordinary candidate. Independent
implementations qualify the verifier or supply additional evidence for a
claim-selected assurance profile. A fresh same-implementation replay checks
persistence and causality but is not algorithmic independence.

A positive verifier result is not a novelty or census result. Identity and
equivalence must still account for presentation relabelling and gauge at the
declared scope. External comparison is separate again.

## Symbolic computation and performance

Generic associator solving is symbolic polynomial computation, not ordinary
numerical linear algebra. Gröbner-basis cost may grow sharply with variables,
degrees, coefficient fields, localization, and monomial order. CPU liveness
alone does not reveal how close a symbolic call is to completion.

Performance work therefore freezes an exact workload and its expected
scientific projection, exposes meaningful internal phases or basis/queue/degree
movement, and requires byte/accounting equality after the optimization. A
backend failure or resource limit is an algorithmic observation, not a category
nonexistence proof.

## Identity, classification, and novelty

Keep these questions distinct:

1. Are these exact presentation bytes identical?
2. Are two presentations related by the declared relabelling/gauge action?
3. Do they represent the same category under the selected identity contract?
4. Is a finite selected set completely partitioned?
5. Is the family completely covered?
6. Is the category unmatched in a named external snapshot?
7. Is a broader scientific novelty claim justified?

Evidence for an earlier item does not imply a later one. In particular, one
positive or negative pair is not a quotient, and a database mismatch is not
global novelty.

## Reference examples and discovery

Known categories are used to validate constructors, complete-coordinate
accounting, exact verification, identity, mutation resistance, and retained
evidence. Passing known controls is necessary instrument qualification; it is
not discovery.

A source-blind candidate becomes scientifically interesting only after the
same terminal chain succeeds. External-source reproduction can then measure
coverage and scoped novelty without providing answers to the proposer. The
external benchmark is valuable but does not block trial search development.

## From category to realization

Once a category has the required exact profile, a registered construction may
produce a typed TQFT presentation. A realization target then states which
topological data, symmetry action, anomaly, boundary/defect content, and
observable conventions a Hamiltonian is intended to reproduce.

Numerical studies retain raw data, finite-size assumptions, analysis choices,
uncertainty, and competing interpretations. They may support, disfavor, or
leave a realization proposition inconclusive; they do not inherit the
epistemic status of exact category verification.

## Scientific nonclaims

The repository being executable does not imply:

- a new category has been discovered;
- a selected family or finite rank is completely classified;
- all external databases have been reproduced;
- a category is novel;
- a public database is released; or
- a microscopic realization has been established.

Every such claim requires its own frozen scope, terminal evidence, and review.
