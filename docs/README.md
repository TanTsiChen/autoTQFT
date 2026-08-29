# Documentation map

**Audience:** all readers
**Status:** active navigation page
**Purpose:** route each reader to the smallest relevant document set

The documentation is organized by question, not as one mandatory reading
sequence. High-level pages explain the project; precise contracts and tests own
the details; the [Roadmap](ROADMAP.md) owns the stage map and current
coordination ([Project Status](../STATUS.md) retains finer phase history);
dynamic scientific state will come from structured records and generated views.

## Project map

| Question | Start here |
|---|---|
| How do I install, configure, migrate, or run autoTQFT? | [Install and operate](INSTALL_AND_OPERATE.md) |
| What is autoTQFT trying to discover? | [Scientific overview](SCIENCE_OVERVIEW.md) |
| What principles constrain decisions? | [Project principles](PROJECT_CONSTITUTION.md) |
| How are paper-derived theorems, formulae and conventions cited and reviewed? | [Scientific reference policy](SCIENTIFIC_REFERENCE_POLICY.md) and [reference index](SCIENTIFIC_REFERENCES.md) |
| How do proposals, verifiers and the database interact? | [System overview](SYSTEM_OVERVIEW.md) |
| What is the current rapid complete-category search loop, and how do replaceable proposal methods relate to the category/symmetry coordinates? | [ADR 0051](decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md), [Candidate search design](CANDIDATE_SEARCH_DESIGN.md), and [theory execution plan](design/theory-development-execution-plan.md) |
| Which code is Python or Julia, where are the real native backends, and what accepted migration order preserves scientific authority? | [Python/Julia/native-backend architecture audit](reports/python-julia-native-backend-architecture-audit-2026-08-28.md) and [ADR 0052](decisions/0052-python-first-control-plane-and-native-exact-backend-boundaries.md) |
| Where is the active finite-symmetry search vertical and its first shared Julia command boundary? | `prototype/search/`, `prototype/backends/`, and the current checkpoint in the [architecture audit](reports/python-julia-native-backend-architecture-audit-2026-08-28.md) |
| When does a second verifier implementation run, and how does a qualified canonical verifier change the discovery hot path? | [ADR 0046](decisions/0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md) and its [science-first execution audit](reports/verifier-qualification-and-production-execution-audit-2026-08-20.md) |
| What does "verified" mean, and how is credibility graded? | [Credibility grading](CREDIBILITY_GRADING.md) |
| What exact six-member category/symmetry package crossed the common writer, how do P0/P1/P2 and run-local P3 compare across clean products, and what still blocks release? | [Lane-neutral six-member current-view readiness checkpoint and 2026-08-27 successor](reports/lane-neutral-six-member-current-view-readiness-2026-08-26.md), [ADR 0050](decisions/0050-lane-neutral-product-comparison-scope-and-trust-selection.md), and the [activation preflight](reports/lane-neutral-product-immutable-activation-preflight-2026-08-26.md) |
| Why were the core design decisions made? | [Decision records](decisions/) |
| How are the two production discovery coordinates built? | [Category-coordinate L0](design/ring-enumerator.md) and [symmetry-coordinate construction](design/symmetry-native-proposal-lane.md) |
| How will replaceable candidate-search methods be compared, and how is the source-blind hot path made fast without weakening verification? | [Candidate search design](CANDIDATE_SEARCH_DESIGN.md) and [source-blind discover hot-path performance audit](reports/source-blind-discover-hot-path-performance-audit-2026-08-20.md) |
| Which staged and whole-chain executable reviews define discovery completeness, and what does the compact known-match sentinel prove or not prove? | [Source-blind discover E2E scientific review](reports/source-blind-discover-e2e-scientific-review-2026-08-20.md) |
| How does the main agent control theory work, and should proposal be delegated? | [Agentic theory control and proposal experiments](design/agentic-theory-control-and-proposal-experiments.md) |
| What are the whole-repository science/code baseline and current architecture successor? | [Repository audit — 2026-08-27](reports/repository-science-code-and-documentation-audit-2026-08-27.md), [architecture audit — 2026-08-28/29](reports/python-julia-native-backend-architecture-audit-2026-08-28.md), and the [current roadmap](ROADMAP.md) |
| Where do characterization, derived facts, construction lineage, and category relations belong, and how do legacy records become public successor views? | [Characterization and construction lineage](design/characterization-and-construction-lineage.md), [claim storage ADR 0028](decisions/0028-normalized-immutable-claim-ledger-and-assembled-view.md), [edge ontology ADR 0029](decisions/0029-stage-i-construction-and-relation-ontology-v1.md), [migration/query ADR 0030](decisions/0030-legacy-migration-public-query-and-genesis-validation-sandwich.md), and [external-union ADR 0031](decisions/0031-native-profile-external-record-reproduction-and-union-closure.md) |
| How can every external record be validated without pretending that partial source data uniquely identify a category? | [Native-profile external-record reproduction ADR 0031](decisions/0031-native-profile-external-record-reproduction-and-union-closure.md) |
| What modular-category classification semantics are scientifically admissible, and which current fields must be kept, renamed, demoted, or replaced? | [Modular-category classification semantics and authority audit (2026-07-28)](reports/modular-category-classification-semantics-authority-audit-2026-07-28.md) |
| Do MC-1 through MC-6 satisfy the final scientific objective and the science-first decision order before implementation? | [MC-1 through MC-6 science-first goal-alignment audit (2026-07-28)](reports/mc1-mc6-science-first-goal-alignment-audit-2026-07-28.md) |
| Does accepted prospective ADR 0034 preserve complete exact category data, validator authority, solver evidence, and external-source separation without prematurely releasing a rule? | [ADR-0034 science-first boundary audit (2026-07-29)](reports/adr-0034-science-first-boundary-audit-2026-07-29.md) |
| Which repeated F/pivotal executions are duplicate work in a one-parent/many-child transaction, and what exact reuse boundary preserves every proof obligation? | [Pivotal transaction-local validation-reuse audit (2026-07-29)](reports/pivotal-transaction-validation-reuse-audit-2026-07-29.md) |
| What does the balanced local-validity slice prove, how is its induced pivotal child derived, and which semantic/global obligations remain open? | [Balanced local-validity and registry-loading audit (2026-07-29)](reports/balanced-local-validity-and-registry-loading-audit-2026-07-29.md) |
| How does one proved scalar balanced presentation acquire exact balanced/pivotal child identities and Drinfeld lineage without claiming a complete child census? | [Balanced scalar subject and Drinfeld-lineage audit (2026-07-29)](reports/balanced-scalar-subject-and-lineage-audit-2026-07-29.md) |
| What does the exact compatible-unitarity primitive already prove, and what content-bound same-child slice remains without solving metric existence? | [Compatible-unitarity content boundary audit (2026-07-29)](reports/compatible-unitarity-content-boundary-audit-2026-07-29.md) |
| How are external snapshots copied and checked without rebasing hashes? | [External validation source pins](../sources/README.md) |
| How must an external adapter authenticate pinned bytes and keep validation-derived mappings out of source identity? | [External-source snapshot authentication and provenance firewall](design/external-source-snapshot-authentication-and-provenance-firewall.md) |
| Which finite bounds or truncation-like controls exist, and how may they affect a claim? | [Theory boundary and truncation audit](reports/theory-boundary-and-truncation-audit-2026-07-27.md) and its [machine registry](../prototype/theory_boundary_registry.json) |
| What blocks the one-category discovery gate and the separate repeated clean-genesis/full-union gate, and how are stronger implementations retained without forcing an absolute census? | [Roadmap](ROADMAP.md) section 5; [Stage-1 theory capability-boundary audit](reports/stage1-theory-capability-boundary-audit-2026-07-27.md); [genesis validation sandwich ADR 0030](decisions/0030-legacy-migration-public-query-and-genesis-validation-sandwich.md); [native-profile union closure ADR 0031](decisions/0031-native-profile-external-record-reproduction-and-union-closure.md) |
| Why is complete three-database scientific validation an independent Stage-I gate rather than a prerequisite for bounded exact search, and which source-local passes must not be mistaken for benchmark closure? | [External scientific benchmark completeness correction (2026-08-17)](reports/external-scientific-benchmark-completeness-correction-2026-08-17.md), as reordered by [ADR 0051](decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md) |
| What exactly do “cover the external union,” “refute an external assertion,” and “benchmark completeness” mean at each scientific layer? | [External-database scientific benchmark coverage and completeness design](design/external-database-scientific-benchmark-completeness.md) |
| Which AnyonWiki Frobenius--Perron equalities were accepted as assertion-level conflicts, and which broader source/error/disposition claims remain open? | [AnyonWiki Frobenius--Perron symbolic-assertion human review (2026-08-18)](reports/anyonwiki-fp-symbolic-assertion-human-review-2026-08-18.md) |
| What exact proposition do the 46 AnyonWiki `S+h` occurrences express, which dual-index convention was accepted, and which implementation/release gates remain? | [Accepted AnyonWiki normalized `S` and twist-exponent semantics decision (2026-08-18)](reports/anyonwiki-sl2-source-semantics-decision-2026-08-18.md) |
| Which fourteen exact equations define one AnyonWiki `N,S,h` source-datum validity proposition, and why are the shape, simultaneous-diagonalization, dual-first balancing, and positive-Gauss conventions mandatory? | [AnyonWiki exact `S`--`h` source-datum validity equation audit (2026-08-18)](reports/anyonwiki-sl2-source-datum-validity-equation-audit-2026-08-18.md) |
| How must the two exact AnyonWiki `S+h` source parsers treat roots, branches, aliases, residuals, independent replay, and authority? | [AnyonWiki exact `S+h` source parser and independent replay design](design/anyonwiki-sl2-exact-source-parser-and-replay.md) |
| How does one qualified source-blind category yield exact `s_EGNO`, translated `S_AW`, and `theta/h`, and how is the complete source/product relabelling fibre compared without granting record authority? | [Source-blind modular projection and AnyonWiki `S+h` comparison](design/anyonwiki-sl2-source-blind-product-projection-and-comparison.md) |
| Which canonical-root implementation defect did the independent AnyonWiki `S+h` replay expose, how was it repaired exactly, and what does the complete 46-record join still not prove? | [AnyonWiki `S+h` canonical-root correction and independent replay (2026-08-18)](reports/anyonwiki-sl2-canonical-root-order-correction-and-independent-replay-2026-08-18.md) |
| What did the current repository-wide documentation audit verify before this checkpoint? | [Repository documentation audit (2026-07-28)](reports/repository-documentation-audit-2026-07-28.md) |
| Which scientific reference dependencies have been audited, and which legacy paths remain? | [Scientific-reference audit (2026-07-28)](reports/scientific-reference-audit-2026-07-28.md) |
| Why did the successor A1 vertical spend hours after category algebra, which reference contract preserves exact closure, what old oracle was frozen, what did the actual-old/current differential prove, and did a distinct implementation replay the complete old stream? | [Successor reference and replay-complexity audit (2026-08-01)](reports/successor-reference-and-replay-complexity-pre-audit-2026-08-01.md), [closed-artifact decision ADR 0040](decisions/0040-closed-artifact-reference-and-exact-byte-closure.md), [expanded-envelope A1 oracle freeze (2026-08-02)](reports/expanded-envelope-a1-oracle-freeze-2026-08-02.md), [complete-envelope A1 CR-1 differential execution (2026-08-03)](reports/complete-envelope-a1-cr1-differential-execution-2026-08-03.md), and [independent replay execution (2026-08-03)](reports/complete-envelope-a1-independent-replay-execution-2026-08-03.md) |
| What fixed 85-profile scalar/A1 terminal was captured and independently replayed, what did that prerequisite not prove, and how did the later fresh package supersede its G5 blocker? | [Current scalar/A1 terminal independent replay (2026-08-15)](reports/current-scalar-a1-terminal-independent-replay-2026-08-15.md) |
| How was the fresh scalar/A1 run checkpointed without rerunning the solver, how was its finite rank-two equivalence partition independently closed, what snapshot assumptions did the real package expose, and what exact finite G5 scope passed? | [Fresh scalar/A1 resumable milestone-package design (2026-08-15)](reports/fresh-scalar-a1-resumable-milestone-package-design-2026-08-15.md) |
| Which observed direct-downstream cost comes from recursively validating unreleased predecessor registries, what does the measurement not prove, and how should the current interface be consolidated after G5? | [Current registry predecessor-replay runtime audit (2026-08-15)](reports/current-registry-predecessor-replay-runtime-audit-2026-08-15.md) |
| How large is the identity-registry part of the current migration surface, why is replacing only v19 insufficient, what does this count not close, and which equalities must block activation? | [Current identity-interface migration impact audit (2026-08-15)](reports/current-semantic-interface-migration-impact-audit-2026-08-15.md) |
| Which of the 28 identity-edge importers are current consumers versus frozen reconstruction layers, and which complete subject/component semantics must the flat interface retain? | [Current semantic-interface retained-scope classification (2026-08-15)](reports/current-semantic-interface-retained-scope-classification-2026-08-15.md) |
| Which causal full-atlas stages already exist, where does batch verification still repeat archive work, and what durable quotient-to-identity/admission bridge is missing before unique database rows? | [Causal full-atlas to database bridge audit (2026-08-15)](reports/causal-full-atlas-to-database-bridge-audit-2026-08-15.md) |
| Which repeated verifier/gate work is mathematically required, which current bookkeeping is safely consolidatable, and why must new production search use the causal archive-qualified batch route without waiting for predecessor migration? | [Solver--verifier duplication, performance, and development-gate audit (2026-08-20)](reports/solver-verifier-duplication-performance-and-gate-audit-2026-08-20.md) |
| What is the exact quotient for multiplicity-bearing F-symbols, and which computational decisions remain open? | [Multiplicity D3.4 quotient-route audit](reports/multiplicity-d3.4-quotient-route-audit-2026-07-27.md) |
| What was accepted for ADR 0020–0023, and what implementation and release evidence remain before product activation? | [Theory rule-evolution gate audit](reports/theory-rule-evolution-gate-0020-0023-2026-07-27.md) |
| Do ADR 0020–0023 and their implementations still satisfy the science-first decision order? | [Science-first ADR re-audit](reports/science-first-adr-0020-0023-reaudit-2026-07-27.md) |
| What has been completed, what is active and what comes next? | [Roadmap](ROADMAP.md) (stage map); [Project status](../STATUS.md) (finer phase history) |
| In what dependency order will project capabilities be built? | [Roadmap](ROADMAP.md) |
| What working experience should future contributors inherit? | [Project continuity](../PROJECT_CONTINUITY.md) |
| How do I take over this project — science, design arc, working style? | [Handover](HANDOVER.md) |
| How are documents organized and written? | [Documentation guide](DOCUMENTATION.md) |
| How do I change, validate, commit or push the repository? | [Contributing](../CONTRIBUTING.md) |
| What exactly runs on an ordinary push, and why is this inventory not a semantic selector? | [Repository governance](REPOSITORY_GOVERNANCE.md), [ADR 0044](decisions/0044-claim-scoped-validation-gates-and-artifact-lifecycle.md), and the executable `scripts/development_gate_entry_inventory.json` |

## By role

- Theory and verifier work: scientific overview, then
  [theory and realization contracts](THEORY_AND_REALIZATION_CONTRACTS.md),
  [claims and evidence](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md), and the relevant
  executable contract or test-set manifest.
- Candidate-search work: [category-coordinate L0](design/ring-enumerator.md)
  and [symmetry-coordinate construction](design/symmetry-native-proposal-lane.md),
  then [candidate search design](CANDIDATE_SEARCH_DESIGN.md),
  [agentic control and proposal experiments](design/agentic-theory-control-and-proposal-experiments.md),
  the exact verifier contract, and the relevant benchmark snapshot.
- Lattice and numerical work: scientific overview, then the realization and
  numerical-evidence sections of those same domain notes and the relevant
  benchmark snapshot.
- Knowledge-base and API work: system overview, then the
  [core model](CORE_MODEL.md),
  [knowledge-base notes](KNOWLEDGE_BASE_AND_GOVERNANCE.md), and
  [write-integrity notes](WRITE_PROTOCOL_AND_INTEGRITY.md). Characterization
  and construction-lineage migration additionally reads the
  [focused split design](design/characterization-and-construction-lineage.md).
- Repository and release work:
  [installation and operation](INSTALL_AND_OPERATE.md), Contributing, then
  [repository governance](REPOSITORY_GOVERNANCE.md),
  [privacy policy](PRIVACY_AND_INFORMATION_POLICY.md), and the relevant
  executable runbook.
- Benchmark work: [benchmark strategy](BENCHMARK_STRATEGY.md) and the actual
  versioned dataset manifest.

No role is expected to read every design note before starting.

## Kinds of information

- **Principles** explain durable scientific and trust boundaries.
- **The roadmap** owns the canonical stage map: scope, stages, per-stage design
  anchors, status and todo.
- **Project status** retains finer phase history: completed evidence, ordered
  tasks and blockers.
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
principles; the Roadmap owns the stage map and current coordination; Project
Status retains finer phase history; the Documentation guide owns writing
conventions; the Install-and-operate runbook owns local environment and
run-mode configuration; Repository
Governance owns commit and push policy; the Privacy policy owns the repository
scanner's claim; and Project Continuity owns accepted working experience. The
Credibility grading
draft holds the current *design* of the `VERIFIED`-label mechanism, not released
authority. Decision records own the rationale for a choice, not its normative
content. Exploratory drafts own no released semantics.

## Document groups

### Dynamic coordination

- [roadmap](ROADMAP.md) — canonical stage map and status
- [project status](../STATUS.md) — finer phase history

### Active foundation and policy

- [design maturity baseline](DESIGN_BASELINE.md)
- [installation and operation](INSTALL_AND_OPERATE.md)
- [privacy and information policy](PRIVACY_AND_INFORMATION_POLICY.md)
- [repository governance](REPOSITORY_GOVERNANCE.md)

### Exploratory design drafts

These are inputs to future contracts, tiered by how central they are to the
current milestone (T0 and the first based-ring slice) (milestone framing
historical; the live map is `docs/ROADMAP.md`). The tiering routes
attention; it is not a claim that a lower-tier draft is wrong. See ADR
[0001](decisions/0001-design-review.md) D7.
The tier headers below are part of the same historical T0 framing; current
attention routing is `docs/ROADMAP.md`.

Central to the current slice:

- [core scientific vocabulary](CORE_MODEL.md)
- [theory and realization boundaries](THEORY_AND_REALIZATION_CONTRACTS.md)
- [credibility grading](CREDIBILITY_GRADING.md)
- [scientific claims and evidence](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md)
- [knowledge-base governance](KNOWLEDGE_BASE_AND_GOVERNANCE.md) — the dependency
  and revalidation machinery is the auto-climbing engine
- [candidate search design](CANDIDATE_SEARCH_DESIGN.md)
- [architecture experiments](ARCHITECTURE.md)

Deferred (drafted ahead of need; retained as sketches, see the
[risk register](RISK_REGISTER.md) threat model):

- [write integrity](WRITE_PROTOCOL_AND_INTEGRITY.md) — the atomic-write and
  claim–run closure are central; the Byzantine tamper-evidence and
  privacy-receipt acyclicity are deferred
- [verifier trust and incidents](VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md) — the
  assurance ladder is central; the one-time genesis bootstrap is deferred
- [benchmark strategy](BENCHMARK_STRATEGY.md) — the T0 reference-set design is
  central; the anti-cheating/protected-evaluator machinery is deferred

### Focused design docs

- [design/](design/) — focused design docs (ring-pipeline, ring-enumerator,
  kb-schema, classifier-and-registry, replayable-witnesses, kb-entry-v2-bundle,
  agent-harness, agent-system, agentic theory control, characterization and
  construction lineage, symmetry-native proposal, lattice-verifiables,
  realization-protocol, multiplicity, equivalence-v2-candidate-pair-decision,
  categorical-refinement-profiles) — the
  ROADMAP's design anchors; the status dashboard (scripts/dashboard.py) documents
  itself in the root README

### Supporting indexes

- [design lessons](DESIGN_LESSONS.md)
- [risk register](RISK_REGISTER.md)

### Decision records

- [decisions/](decisions/) — numbered ADRs recording why a choice was made, what
  was rejected, and what would reopen it. Rationale only; normative content stays
  with its owner.

The exploratory drafts are inputs to future contracts, not one monolithic
released specification. When an executable scientific capability is released,
its exact machine-readable contract and conformance evidence will identify what
is authoritative for that capability.
