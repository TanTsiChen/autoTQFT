# Scientific overview

autoTQFT aims to automate propose-and-verify research for topological phases.
Category proposal/search and exact verification supply fixed targets for
model proposal, with general lattice models as the development mainline.
Verifiable numerical characterization then supports, excludes within a stated
scope, or leaves unresolved the proposed low-energy realization. Evidence feeds
subsequent proposals and tests.

The central physical question is whether a candidate Hamiltonian realizes the
TQFT associated with a given category and its required additional structures.
Strong finite-size evidence, informative counterevidence, and explicit
remaining ambiguity are scientific outputs. The knowledge base preserves
these outputs and their histories for continued research.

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

## Category discovery proposition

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

General lattice models are the primary realization and framework design
route. Coupled-wire constructions, continuum many-body models including
fractional quantum Hall candidates, and topological action presentations
remain complementary scientific outputs. They may yield independently useful
results and inform lattice proposals; producing a lattice counterpart is not
a prerequisite for retaining their own scoped claims.

Distinguish a continuum many-body Hamiltonian whose IR is under investigation
from a topological action that presents the proposed IR theory. A wire or
continuum model needs evidence appropriate to its physical realization claim;
an action presentation needs a checked relation to its typed TQFT. Neither
inherits evidence for an associated lattice model without a justified bridge.
The early designs retained these construction and presentation streams in
[ADR 0004, Sections 3--5](decisions/0004-tqft-boundary-and-realizations.md)
and [ADR 0005, Sections 1 and 4](decisions/0005-realization-production-topology.md).
Their historical staging does not set the current execution order.

One realization study binds that fixed target, an explicit Hamiltonian or
family, microscopic constraints, parameter and finite-system scope, testable
predictions, and competing explanations. It can start from a suitable target
without waiting for category classification or external comparison to finish.
A parameter point is a valid initial question; stability over a region is a
separate stronger proposition.

Model specification, implementation conformance, numerical solution,
observable extraction, and physical interpretation have distinct verification
obligations. Numerical studies retain raw data, finite-size assumptions,
analysis choices, uncertainty, and competing interpretations. Their
conclusions do not inherit the epistemic status of exact category verification.
Finite-size deviations are interpreted under the predictions' applicability
conditions, rather than requiring an arbitrary cluster to equal a TQFT.

Target information and theoretical mechanisms can guide proposal and study
design. They must not substitute expected features for measured ones or
repair unfavorable observations. Preserve adaptive selection history and
separate exploratory feedback from confirmation. A model can be characterized
without a target, and a mechanism can fail while the model remains viable.

Evidence distinguishes support direction, identification within the tested
hypotheses, robustness to analysis choices, and data adequacy. Compatibility
with a target does not guarantee unique identification. Missing data,
unresolved alternatives, and operational failures remain explicit.

Known constructions and generic-model search are complementary methods.
Experimental platforms and construction families are declared restrictions
of a study, not the definition of realization success. Calibration,
reproduction, new microscopic realizations, and new topological phases have
different scientific meanings.

The [realization design](design/realization-protocol.md) develops these
requirements while leaving concrete protocols and interfaces for incremental
confirmation. Current sequencing, including ED before DMRG, belongs in the
[roadmap](ROADMAP.md).

## Scientific nonclaims

The repository being executable does not imply:

- a new category has been discovered;
- a selected family or finite rank is completely classified;
- all external databases have been reproduced;
- a category is novel;
- a public database is released; or
- a microscopic realization has been established.

Every such claim requires its own frozen scope, terminal evidence, and review.
