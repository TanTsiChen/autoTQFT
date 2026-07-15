# Documentation map

**Audience:** all readers
**Status:** active navigation page
**Purpose:** route each reader to the smallest relevant document set

The documentation is organized by question, not as one mandatory reading
sequence. High-level pages explain the project; precise contracts and tests own
the details; [Project Status](../STATUS.md) owns current coordination; dynamic
scientific state will come from structured records and generated views.

## Project map

| Question | Start here |
|---|---|
| What is autoTQFT trying to discover? | [Scientific overview](SCIENCE_OVERVIEW.md) |
| What principles constrain decisions? | [Project principles](PROJECT_CONSTITUTION.md) |
| How do proposals, verifiers and the database interact? | [System overview](SYSTEM_OVERVIEW.md) |
| How will candidate-search methods be compared? | [Candidate search design](CANDIDATE_SEARCH_DESIGN.md) |
| What has been completed, what is active and what comes next? | [Project status](../STATUS.md) |
| In what dependency order will project capabilities be built? | [Roadmap](ROADMAP.md) |
| What working experience should future contributors inherit? | [Project continuity](../PROJECT_CONTINUITY.md) |
| How are documents organized and written? | [Documentation guide](DOCUMENTATION.md) |
| How do I change, validate, commit or push the repository? | [Contributing](../CONTRIBUTING.md) |

## By role

- Theory and verifier work: scientific overview, then
  [theory and realization contracts](THEORY_AND_REALIZATION_CONTRACTS.md),
  [claims and evidence](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md), and the relevant
  executable contract or test-set manifest.
- Candidate-search work: [candidate search design](CANDIDATE_SEARCH_DESIGN.md),
  then the exact verifier contract and relevant benchmark snapshot.
- Lattice and numerical work: scientific overview, then the realization and
  numerical-evidence sections of those same domain notes and the relevant
  benchmark snapshot.
- Knowledge-base and API work: system overview, then the
  [core model](CORE_MODEL.md),
  [knowledge-base notes](KNOWLEDGE_BASE_AND_GOVERNANCE.md), and
  [write-integrity notes](WRITE_PROTOCOL_AND_INTEGRITY.md).
- Repository and release work: Contributing, then
  [repository governance](REPOSITORY_GOVERNANCE.md),
  [privacy policy](PRIVACY_AND_INFORMATION_POLICY.md), and the relevant
  executable runbook.
- Benchmark work: [benchmark strategy](BENCHMARK_STRATEGY.md) and the actual
  versioned dataset manifest.

No role is expected to read every design note before starting.

## Kinds of information

- **Principles** explain durable scientific and trust boundaries.
- **Project status** owns completed evidence, current coordination, ordered
  tasks and blockers.
- **The roadmap** owns capability dependencies and long-horizon order, not live
  task state.
- **Machine-readable contracts** will own schemas, profiles, predicates,
  manifests and released identities.
- **Design notes** record the current best hypothesis and may be replaced after
  implementation evidence.
- **Project continuity** carries accepted working experience and proof
  boundaries across people, agents and sessions.
- **Runbooks and scripts** own operational steps.
- **Decision, experiment, risk and incident records** preserve history without
  becoming default guidance.
- **Generated views** will present database, test, release and task state while
  pointing back to their exact source version.

One fact should have one authoritative representation. Other documents may
summarize it briefly and link to its owner, but should not redefine it.

Current prose authority is routed explicitly: the Constitution owns project
principles; Project Status owns current coordination; the Roadmap owns
capability order; the Documentation guide owns writing conventions; Repository
Governance owns commit and push policy; the Privacy policy owns the repository
scanner's claim; and Project Continuity owns accepted working experience.
Exploratory drafts own no released semantics.

## Document groups

### Dynamic coordination

- [project status](../STATUS.md)

### Active foundation and policy

- [design maturity baseline](DESIGN_BASELINE.md)
- [privacy and information policy](PRIVACY_AND_INFORMATION_POLICY.md)
- [repository governance](REPOSITORY_GOVERNANCE.md)

### Exploratory design drafts

- [core scientific vocabulary](CORE_MODEL.md)
- [theory and realization boundaries](THEORY_AND_REALIZATION_CONTRACTS.md)
- [scientific claims and evidence](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md)
- [knowledge-base governance](KNOWLEDGE_BASE_AND_GOVERNANCE.md)
- [write integrity](WRITE_PROTOCOL_AND_INTEGRITY.md)
- [architecture experiments](ARCHITECTURE.md)
- [benchmark strategy](BENCHMARK_STRATEGY.md)
- [candidate search design](CANDIDATE_SEARCH_DESIGN.md)
- [verifier trust and incidents](VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md)

### Supporting indexes

- [design lessons](DESIGN_LESSONS.md)
- [risk register](RISK_REGISTER.md)

The exploratory drafts are inputs to future contracts, not one monolithic
released specification. When an executable scientific capability is released,
its exact machine-readable contract and conformance evidence will identify what
is authoritative for that capability.
