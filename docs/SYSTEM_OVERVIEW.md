# System overview

**Audience:** developers, scientific contributors and reviewers
**Status:** active logical overview; implementation mechanisms remain revisable
**Purpose:** explain components, data flow and authority boundaries

autoTQFT is organized around an artifact and claim graph rather than a single
script. Search, exact verification, numerical work and human curation all feed
one scientific memory while retaining different standards of evidence.

## Logical components

```text
proposers/searchers
        |
        v
candidate and witness artifacts
        |
        v
exact verification authority ----> exact claims / refutations / data
        |                                      |
        |                                      v
        |                              scientific knowledge base
        |                                      ^
        v                                      |
typed TQFT construction ----> lattice proposals ----> numerical evidence
```

### Proposal layer

Mechanical enumerators, symbolic solvers, constructive routines, humans, and
AI systems may create untrusted candidates and possible witnesses. The target
system has one main agent choosing eligible actions through a constrained
control kernel; whether a dedicated AI topological-data worker is useful is an
experimental method choice
(`docs/design/agentic-theory-control-and-proposal-experiments.md`). Track T has
two mandatory production coordinates whose completeness mechanisms are
mechanical: category-coordinate L0 earns global completeness over a declared
finite `(rank, max N)` window, while symmetry-coordinate construction earns
coverage only over a declared family/operation manifest and may retain a typed
realization seed
(`docs/design/symmetry-native-proposal-lane.md`). Neither replaces the other;
their candidates meet only at exact equivalence. This layer is intentionally
flexible and may be nondeterministic. It has no authority to accept its own
output.

A deterministic search scorer or ranker still belongs to this proposal layer;
only the released exact-verifier path can establish an exact scientific claim.
Operational search populations are replaceable views over retained proposal
records, not the scientific archive itself. See
[Candidate search design](CANDIDATE_SEARCH_DESIGN.md).

### Exact verification layer

Versioned exact checkers consume canonical inputs and produce replayable proof,
refutation or diagnostic artifacts. Lean 4 is the highest planned authority.
Faster symbolic or compiled checkers may sit below it and must state what was
independently checked.

### Construction and realization layer

Registered constructions turn qualified categorical data into typed TQFT
claims. Lattice backends then propose Hamiltonians for a stated target. A
canonical Hamiltonian specification is separate from the code that implements
it, allowing implementation-conformance tests before numerical interpretation.

### Numerical evidence layer

Solvers produce raw finite-system data. Versioned analyses transform those
data into scoped evidence assessments. Neither a solver nor an analysis agent
silently upgrades numerical support to exact proof.

### Knowledge layer

The durable product stores candidates, claims, counterclaims, evidence,
citations, dependencies, versions and human actions. Records are append-only in
the scientific sense; current status pages are derived views rather than
mutable truth fields.

The same entity may have multiple presentations, verification attempts,
constructions, lattice proposals and conflicting analyses. Equivalence and
novelty are explicit claims relative to catalog and policy snapshots.

## Trust boundary

The system distinguishes three roles:

- a proposer suggests what might be true;
- a verifier establishes a precisely scoped machine claim;
- a view or explainer helps people understand recorded evidence.

LLMs may participate in all untrusted roles: main-agent planning, proposal,
views/explanation, and engineering. The currently committed theory task kinds
include claim-gated first-positive, replay, and local admission-check mechanical
verbs, but that implementation fact is not a permanent theory-proposal ban. A
heuristic theory proposal can establish no negative or coverage claim, while
the two production completeness coordinates remain deterministic and
replayed. Candidate novelty is a separate exact-evidence lane: pairwise
equivalence, record-to-presentation authenticity, and complete reference-
universe enumeration are distinct propositions. LLMs are never part of the
trusted kernel.
Generated code is treated like any other proposed implementation and must pass
independent conformance and release gates before its results become
authoritative.

Repository CI checks engineering integrity only. It does not verify TQFT
consistency. Scientific authority begins only when released scientific
contracts, checkers and evidence records exist.

## Machine sources and human views

As the implementation grows, schemas, verification profiles, test membership,
release manifests and scientific records will have machine-readable canonical
forms. [These now exist: `harness/contracts/`, `prototype/db_schema.py`,
`prototype/schemas/`.] Markdown and user interfaces will present generated views tied to exact
versions and snapshots.

Human-written documents remain appropriate for principles, scientific
explanation, design rationale and task guides. They should not duplicate
dynamic database state or manually reproduce definitions that a checker
consumes.

## Development strategy

The architecture will be learned through end-to-end vertical slices:

1. ingest a small set of literature-backed examples;
2. represent their claims and provenance;
3. run an exact checker that can both accept and refute;
4. store the resulting evidence;
5. query and render a human-readable dossier.

(This build path completed/evolved — `docs/ROADMAP.md` is the stage map.)

Later slices add search, richer categorical profiles, typed TQFT constructions
and lattice evidence. Long-term invariants such as identity, provenance,
versioning and migration are considered from the start, while replaceable
implementation mechanisms remain open to experiment.
