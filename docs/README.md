# Design documents

This directory is the initial design baseline for autoTQFT. The documents are
intended to be operational: they define the meaning of scientific claims,
trusted boundaries, artifacts, database records, collections, and completion
criteria before implementation begins.

## Document order

1. [DESIGN_BASELINE.md](DESIGN_BASELINE.md) identifies this review candidate,
   its members, authority, release gate, and change classes.
2. [PROJECT_CONSTITUTION.md](PROJECT_CONSTITUTION.md) defines the durable design
   philosophy and priority order used to resolve future trade-offs.
3. [CORE_MODEL.md](CORE_MODEL.md) is the single canonical vocabulary for claim
   envelopes, status axes, core artifacts, collections, and initial profiles.
4. [THEORY_AND_REALIZATION_CONTRACTS.md](THEORY_AND_REALIZATION_CONTRACTS.md)
   separates categorical objects, typed TQFT constructions, topological data,
   and lattice targets and fixes the initial scientific contracts.
5. [SCIENTIFIC_CLAIMS_AND_EVIDENCE.md](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md) defines
   proof, refutation, partial verification, numerical evidence, and human review.
6. [WRITE_PROTOCOL_AND_INTEGRITY.md](WRITE_PROTOCOL_AND_INTEGRITY.md) defines
   atomic writes, concurrency, canonical bytes, snapshots, recovery, and
   retention.
7. [KNOWLEDGE_BASE_AND_GOVERNANCE.md](KNOWLEDGE_BASE_AND_GOVERNANCE.md) defines
   identity, storage semantics, labels, claims, collections, and history.
8. [ARCHITECTURE.md](ARCHITECTURE.md) defines system boundaries, modules,
   workflows, and the scientific dependency graph under those contracts.
9. [BENCHMARK_STRATEGY.md](BENCHMARK_STRATEGY.md) defines conformance, regression,
   evaluation, and numerical challenge sets.
10. [ROADMAP.md](ROADMAP.md) gives capability milestones and the first vertical
   slice.
11. [RISK_REGISTER.md](RISK_REGISTER.md) records known failure modes and the
   policies intended to contain them.

## Normative precedence

The precise authority and conflict protocol are defined in
[DESIGN_BASELINE.md](DESIGN_BASELINE.md). In short: the constitution owns project
purpose and trust, the core model owns canonical vocabulary, the theory contract
owns scientific type boundaries, the claims policy owns epistemic meaning, and
the write protocol owns integrity. Architecture and roadmap convenience cannot
weaken them. Implementations fail closed on an unresolved normative conflict.

## Change policy

These documents are living specifications, not immutable doctrine. A released
snapshot is immutable and replayable, while later versions may evolve through
reviewed changes. Material semantic changes must identify:

- the affected claims and artifacts;
- compatibility and migration behavior;
- required revalidation;
- benchmark or catalog impact;
- new risks and regression tests.

Architecture decisions that narrow or reinterpret a scientific claim should be
recorded explicitly rather than hidden in code.
