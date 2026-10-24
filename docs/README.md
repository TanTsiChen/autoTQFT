# Documentation map

This page routes readers to the document that owns each kind of information.
It is not a second status page.

## Current project owners

| Question | Owning document |
|---|---|
| What is true now? | [Project status](../STATUS.md) |
| What happens next, and in what order? | [Roadmap](ROADMAP.md) |
| What must the first theory research release actually deliver? | [Matrix research scope and acceptance](ROADMAP.md#first-matrix-research-release) |
| What must the first numerical release deliver, and which capabilities are deferred? | [Numerical development and acceptance scope](ROADMAP.md#first-release-benchmark-and-publication-boundary); [current scientific qualification](../STATUS.md#numerical-capability-and-qualification) |
| How does theory research serve framework development? | [P1-A capability allocation](ROADMAP.md#p1-a-allocation-framework-capability-and-research-validation) |
| What reconstruction does P1-R cover, and when is it complete? | [Scientific and architectural reconstruction](../PROJECT_CONTINUITY.md#p1-r-supports-scientific-research) and [P1-R scope and acceptance](ROADMAP.md#p1-r--physical-repository-focus-and-usability) |
| What closes the theory reconstruction, and what design rules remain? | [Published unit closeout](reports/theory-p1r-owner-handoff-2026-09-30.md#published-theory-reconstruction-unit-closeout--2026-10-08), [construction procedure](design/theory-development-execution-plan.md#construction-procedure-for-the-successor), [semantic obligations](design/theory-development-execution-plan.md#semantic-reconstruction-acceptance) and [check coverage](INSTALL_AND_OPERATE.md#theory-reconstruction-development-checks) |
| What is the theory package, and how does reconstruction converge on release? | [Responsibility/product boundaries](ARCHITECTURE.md#theory-package-boundary), [minimum mainline scope](design/theory-development-execution-plan.md#minimum-mainline-scope) and [finite cutovers with completion evidence](design/theory-development-execution-plan.md#finite-transition-to-the-first-release) |
| Where do theory findings and methods live, and when do they become tools? | [Research preservation, reuse and maintained-tool adoption](ARCHITECTURE.md#research-products-and-maintained-tools) |
| Which modular/TQFT outputs belong to the first release? | [Conditional interpretation and owner boundary](design/category-proposal-input.md#first-release-interpretation-boundary); [bounded literature study](design/theory-development-execution-plan.md#modular-data-and-r-symbol-literature-inquiry) is not another release stream |
| Which modules own the live scientific path? | [Architecture](ARCHITECTURE.md) |
| What scientific problem is the project solving? | [Science overview](SCIENCE_OVERVIEW.md) |
| How is the repository installed and operated? | [Install and operate](INSTALL_AND_OPERATE.md) |
| What should a new maintainer know first? | [Handover](HANDOVER.md) |
| How do the current full-chain sessions divide and hand off work? | [Parallel work handoff](FULLCHAIN_PARALLEL_WORK.md) |
| Which durable working lessons should survive a handover? | [Project continuity](../PROJECT_CONTINUITY.md) |

If two current-facing pages disagree, the owner in this table wins. Fix the
other page by linking to the owner; do not add another override block.

The [active-document inventory](reports/active-documentation-inventory-2026-09-24.md)
records the whole-repository review scope and update batches at its named
baseline. Inclusion is not semantic approval; current review policy remains in
[Documentation](DOCUMENTATION.md#whole-repository-review-scope).

For the current three-owner reconstruction discussion, the
[theory recommendation report](reports/theory-joint-reconstruction-recommendations-2026-10-03.md)
proposes a repository responsibility/dependency map and receiving order. It is
decision input to the existing joint plan, not an approved architecture.

## Scientific contracts

- [Core model](CORE_MODEL.md): proposed future shared vocabulary; not the
  current research API or a required registry.
- [Theory and realization contracts](THEORY_AND_REALIZATION_CONTRACTS.md):
  exact construction and verification boundaries.
- [Scientific claims and evidence](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md): what a
  retained result may claim.
- [Credibility grading](CREDIBILITY_GRADING.md): draft assurance-labelled
  product views; no universal Lean target or released `VERIFIED` view.
- [Verifier trust, release, and incidents](VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md):
  future trust/release design, applied only at selected claim boundaries.
- [Write protocol and integrity](WRITE_PROTOCOL_AND_INTEGRITY.md): current
  retained-evidence boundaries and a separate future product-writer design.
- [Scientific reference policy](SCIENTIFIC_REFERENCE_POLICY.md) and
  [reference index](SCIENTIFIC_REFERENCES.md): citation and convention control.

These documents define stable propositions and boundaries. They may be long
when the mathematics requires it, but they must not duplicate current status
or execution history.

## Search and system design

- [Category-to-lattice contract and numerical study design](design/realization-protocol.md):
  human and AI proposal-to-numerics handoff, useful theory information,
  progressively selected numerical studies, and concrete choices to confirm incrementally.
- [Category input for realization proposals](design/category-proposal-input.md):
  reusable public-reader export of complete N/F or N/F/R, parameters, origin and scoped
  evidence, with matching JSON/Markdown views and a separate physical interpretation.
- [Category-program handoff qualification](reports/category-program-proposal-handoff-2026-09-08.md):
  actual category-agent feedback, retained-source joins and a qualified pointed
  interpretation delivered to a separate lattice-proposer input.
- [LLM-driven lattice proposer](design/lattice-proposer.md): research inputs,
  model proposal, optional mechanisms, independent checks and feedback, with
  initial DSH authoring/feedback tools and capability gaps for incremental review.
- [Lattice proposer model inventory](reports/lattice-proposer-model-inventory-2026-09-20.md):
  submitted candidates, research-only physical trials, construction paradigms
  and the actual scope of retained mathematical and numerical evidence.
- [Consequential lattice method revision](reports/lattice-method-evolution-2026-09-21.md):
  actual independent checks, normalized-block research improvement, preserved
  numerical uncertainty and explicit operational pause after PR #58.
- [Construction and numerical continuation](reports/lattice-construction-and-numerical-continuation-2026-09-22.md):
  conditional method transfer, original-state numerical research, separate
  comparison and consequential lattice proposer feedback after PR #60.
- [Mathematical construction research](design/symbolic-study.md): optional general
  calculations, finite algebra, independent checks and retained-program reuse
  within the existing lattice research loop. The
  [scientific audit](reports/symbolic-scientific-design-audit-2026-09-14.md) and
  [consumer cut](reports/general-symbolic-research-contraction-2026-09-14.md)
  explain the fixed-field producer's retirement. The original
  [PRD](design/symbolic-study-prd.md), [Phase 2--4 plan](design/symbolic-study-phases-2-4.md)
  and [ADR 0056](decisions/0056-julia-backed-symbolic-research.md) are historical.
- [Symbolic-study qualification](reports/symbolic-study-phase1-qualification-2026-09-11.md):
  requirement audit, complete finite comparisons, actual research episodes,
  costs and the numerical baseline decision.
- [Symbolic continuation qualification](reports/symbolic-study-phases-2-4-qualification-2026-09-12.md):
  P2.1--P4.3 evidence, complete finite Ising and sector comparisons, actual
  cross-model tool transfer, retained controls and execution costs.
- [Symbolic continuation receiving](reports/symbolic-phases-2-4-receiving-2026-09-14.md):
  PR #39 scientific placement, precision/coverage corrections and qualification
  with the current and pending numerical consumers.
- [Symbolic receiving review](reports/symbolic-receiving-review-2026-09-12.md):
  corrected host-check provenance, exact scalar and growth controls, optional
  lattice feedback, preserved blind numerical consumers and source authorship.
- [Local Codex authentication and authoring pilot](reports/local-codex-auth-lattice-pilot-2026-09-08.md):
  reusable local-login interface, actual model submission and bounded evidence.
- [Honeycomb source review and independent numerical role](reports/honeycomb-proposal-and-numerical-role-2026-09-08.md):
  complete small-instance formula/action checks, scoped perturbative identities,
  actual numerical planning and frozen initial analysis, with access controls.
- [Independent proposal checks and revision](reports/proposal-check-feedback-and-revision-2026-09-09.md):
  scoped check feedback, an actual LLM transcription repair, fresh independent
  rechecking and preserved failures, without a phase or generality claim.
- [Open lattice research and a checked scoped stop](reports/open-lattice-research-and-scoped-stop-2026-09-09.md):
  actual literature retrieval, confined proposal calculations, a failed
  microscopic modification and independent source/spectral checks.
- [Frozen target comparison and proposer feedback](reports/target-comparison-and-proposer-feedback-2026-09-08.md):
  checked proposal/study correspondence, separate target-aware interpretation
  and continuation with the original blind analysis preserved.
- [Integrated research episode and blind continuation](reports/integrated-research-episode-2026-09-09.md):
  actual category/proposal reuse and two frozen numerical/comparison/feedback
  rounds, with executed continuation, blind history and explicit nonresults.
- [Physical input for numerical consumers](design/numerical-input.md): an
  executable v2 view with neutral identifiers and separated source metadata.
- [Persistent execution backend](reports/numerical-execution-backend-qualification-2026-09-09.md)
  and [live numerical-role integration](reports/numerical-execution-integration-2026-09-09.md):
  reviewed C ownership, independent computation, reconnection, complete result
  collection and separate blind analysis.
- [Partial-spectrum study integration](reports/partial-spectrum-study-integration-2026-09-09.md):
  complete-pilot planning, reviewed D window growth, original partial archives,
  blind history, persistent computation and qualified consumer controls.
- [Numerical research and evidence](design/first-round-numerical-protocol.md):
  scientific requirements, general topological-data goals and evidence boundaries;
  embedded Study interfaces apply only to original records/admitted jobs.
- [Independent numerical operations](../prototype/autotqft/numerical/README.md):
  current ordinary-file ED/finite-DMRG research and method help. The
  [release criterion](ROADMAP.md#first-release-benchmark-and-publication-boundary)
  and [benchmark catalog](../harness/benchmarks/numerical/README.md) are evaluator
  material, distinct from the numerical role's general goals.
- [Independent numerical ED/MPS closeout](reports/numerical-ed-mps-developer-closeout-2026-09-22.md):
  supported capabilities, unified consumer qualification, original research
  evidence and the boundary between numerical completion and later integration.
- [Finite modular evidence and feedback](reports/numerical-finite-modular-consumer-2026-09-21.md):
  retained checkerboard/honeycomb ED signatures, actual numerical/comparison/
  proposer roles, and corrections to evidence direction and hypothesis bindings.
- [Selected-coordinate MPS receiving](reports/fullchain-mps-coordinate-receiving-2026-09-22.md):
  conserved finite-measurement costs, original ED/MPS coordinate and phase
  comparisons, and independent reopening of the completed numerical studies.
- [MPS variance execution handoff](reports/numerical-energy-variance-execution-handoff-2026-09-22.md):
  reuse of persistent measurement execution after a real research contraction
  exposed the synchronous-only boundary.
- [Lattice contract consumer requirements](design/lattice-contract-consumer-requirements.md):
  physical and observation inputs, consumer checks, contract gaps, and a worked
  handoff that prepares physical-profile and structured-field decisions.
- [Lattice model contract v2](design/lattice-model-contract-draft.md) and
  [authoring worksheet](design/lattice-model-authoring-template.md): structured
  definitions of geometry, local spaces and general couplings, with independent
  components, a unified interpreter, generated views and a bounded grammar.
- [First executable contract release and handoff](design/lattice-model-v2-release.md):
  v2 grammar, compatibility, authoring acceptance, public commands and numerical
  consumer obligations. Current inputs and generated views include
  [square fermion](../harness/contracts/examples/lattice-v2/square-fermion.md),
  [honeycomb fermion](../harness/contracts/examples/lattice-v2/honeycomb-fermion.md), and
  [ordinary boson](../harness/contracts/examples/lattice-v2/ordinary-boson.md).
- [Honeycomb contract conversion](design/examples/honeycomb-fermion-conversion.md):
  hu's source formula, candidate physical data and a generated review view,
  with scoped action and compact-support checks of the earlier encoding.
- [Connected lattice and coupling example](design/examples/square-lattice-coupling-definition.md):
  a finite square input joining geometry, factor assignment, local operators,
  lifted occurrences and coefficient fields, with a derived binding view.
- [Common reference-cell construction](design/examples/reference-cell-supports.md):
  one pattern/anchor/boundary interpretation for six existing geometries,
  complete selected support tables, field bindings and source conditions.
- [Local actions and boundary maps](design/examples/local-action-boundary-cases.md):
  finite operator views, exact boson basis-action fragments, boundary
  conjugation, state phases and compound projection, with a generated view.
- [Candidate search design](CANDIDATE_SEARCH_DESIGN.md): method-labelled
  proposal, exact completion, validation, and yield comparison.
- [Theory execution boundaries](design/theory-development-execution-plan.md):
  implementation and qualification rules; the roadmap owns execution order.
- [Symmetry-native proposal lane](design/symmetry-native-proposal-lane.md):
  symmetry-coordinate construction.
- [Bounded-enumeration pipeline](design/ring-pipeline.md): finite based-ring
  windows, complete category outputs and separately certified coverage.
- [DeepSeek Harness integration](../integrations/dsh/README.md): the
  accepted (ADR 0054) external dsh harness as proposal host; operator,
  developer, and troubleshooting guides, requirements, decision log, and
  contracts; dated evidence in
  [reports/dsh-mvp-e2e-2026-09-06.md](reports/dsh-mvp-e2e-2026-09-06.md).
- [System overview](SYSTEM_OVERVIEW.md): relationship between the scientific
  core, evidence, knowledge base, and future product surfaces.
- [Repository architecture](ARCHITECTURE.md): current source ownership and
  language boundary.

The active code map is in [the prototype guide](../prototype/README.md). A
design page explains a proposition or interface; it must not become a running
lab notebook.

## Governance and operation

- [Project constitution](PROJECT_CONSTITUTION.md)
- [Repository governance](REPOSITORY_GOVERNANCE.md)
- [Documentation policy](DOCUMENTATION.md)
- [Privacy and information policy](PRIVACY_AND_INFORMATION_POLICY.md)
- [Knowledge-base governance](KNOWLEDGE_BASE_AND_GOVERNANCE.md)
- [Benchmark strategy](BENCHMARK_STRATEGY.md)
- [Risk register](RISK_REGISTER.md)

Task execution state belongs in `tasks/ledger.jsonl`; task usage is described
in [the task guide](../tasks/README.md). The ledger is operational history, not
a substitute for the roadmap or status page.

## Historical record

- `docs/decisions/` contains accepted and rejected architecture/science
  decisions. [Its index](decisions/README.md) records their status.
- `docs/reports/` contains dated audits, experiment reports, and checkpoints.
- [Lattice contract and ED review](reports/lattice-contract-ed-review-2026-09-04.md)
  records the upstream snapshot audit, evidence-function counterexamples, and
  a provisional first-calibration proposal.
- [Contributor-fork ED execution review](reports/lattice-ed-fork-execution-review-2026-09-04.md)
  examines the later fork's execution and reporting paths, qualifies the earlier
  findings' reachability, and records new summary counterexamples and integration
  boundaries.
- [Early realization-design preservation audit](reports/early-realization-design-preservation-audit-2026-09-04.md)
  compares the original architecture and detailed realization design with the
  integration rewrite, distinguishing omitted capabilities, existing contract
  obligations, and historical rules that require correction.
- [Scientific correctness and verified-target bootstrap audit](reports/realization-scientific-correctness-and-target-bootstrap-audit-2026-09-04.md)
  checks category/TQFT interpretation, construction and finite-size inference,
  corrects the FP-dimension Galois law, and reviews external verified inputs
  for full-chain design without novel-category production.
- [Lattice contract input and consumer probes](reports/lattice-contract-input-and-consumer-probes-2026-09-04.md)
  records two public category reopens, exact predictions sharing S but not
  twists, and structural checks that leave Hamiltonian semantics unresolved.
- [Lattice contract draft walkthrough](reports/lattice-contract-draft-walkthrough-2026-09-04.md)
  records complete physical examples, manually resolved finite actions,
  independent algebraic comparisons, and the limits of a twist-specific control.
- [TeNPy and ALPS lattice/coupling design review](reports/lattice-coupling-package-design-review-2026-09-05.md)
  compares official definitions and pinned source, identifies conventions that
  need explicit bindings, and records bounded checks of the joint candidate.
- [Lattice contract action and handoff review](reports/lattice-contract-semantic-closure-review-2026-09-07.md):
  scoped exact checks and a distinction between physical definitions,
  low-energy scope, numerical representations and observation requirements.
- [Lattice interpreter and consumer review](reports/lattice-interpreter-consumer-review-2026-09-07.md):
  the executable contract candidate, independent action checks, hu/xiao and
  TeNPy/QuSpin comparison, and removal of scientific-proof obligations from
  the model definition.
- [Lattice ED input conformance](reports/lattice-ed-input-conformance-2026-09-07.md):
  a concrete binary-cell mapping to hu's original numerical worker, complete
  small-matrix comparisons, scalar/basis conversion controls and consumer limits.
- [Category target and lattice handoff](reports/category-target-lattice-handoff-2026-09-07.md):
  actual complete category inputs, checked pointed interpretation, the quantum-double
  input/output relation, a physical candidate and an unrun staged numerical request.
- [Complete matrix and method receiving](reports/theory-matrix-fullchain-receiving-2026-09-21.md):
  independently checked public category/task/worker inputs, original group and
  fusion bases, optional proofs/reports and unchanged historical research.
- [Complete category consumer boundary](reports/theory-category-consumer-boundary-2026-09-22.md):
  explicit unit coordinates, optional diagnostics/metadata, historical proposal
  integrity and one-read task assembly, with public-path counterexamples and controls.
- [Category method campaign receiving review](reports/theory-search-campaign-review-2026-09-22.md):
  the Agentic Theory Research Campaign (2026-09), scoped findings, unresolved
  evidence, mathematical adoption and attribution; review is not blanket
  method acceptance or a novelty claim.
- [Target, model and observable boundaries](reports/lattice-target-observable-boundaries-2026-09-07.md):
  target-derived TEE, a separate conditional entropy request, and the next-stage
  ED/DMRG/dynamics method review; the physical model contract remains unchanged.
- [Numerical observable capability audit](reports/numerical-observable-capability-audit-2026-09-07.md):
  actual hu/xiao outputs, TeNPy/QuSpin primitives, isolated convention controls,
  and the state/measurement inputs required beyond a complete physical model.
- Git history preserves earlier versions of current-facing documents.
- [Early lattice-verifiable data inventory](design/lattice-verifiables.md)
  preserves superseded numerical design proposals for historical review.

ADRs and dated reports are immutable historical context unless a factual
integrity correction is required. Their old paths and then-current conclusions
must not be silently rewritten to look current.

## Reading paths

For scientific development, read:

1. [Science overview](SCIENCE_OVERVIEW.md)
2. [Status](../STATUS.md)
3. [Roadmap](ROADMAP.md)
4. [Architecture](ARCHITECTURE.md)
5. the relevant scientific contract or design document

For operation, read:

1. [Install and operate](INSTALL_AND_OPERATE.md)
2. [Prototype guide](../prototype/README.md)
3. [Handover](HANDOVER.md)

For review of a past decision or result, start from the linked ADR or dated
report and then inspect its exact commit and retained artifacts.
