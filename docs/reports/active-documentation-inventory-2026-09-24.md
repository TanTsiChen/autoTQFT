# Active-documentation inventory, 2026-09-24

## Scope and completion boundary

The theory session owns this repository-wide inventory and the ensuing
documentation reconciliation. Full-chain and numerical owners co-review their
consumer semantics; they are not being assigned the inventory on theory's
behalf. Work in other sessions' worktrees is unchanged.

The inspected baseline is `cef0267c` on
`refactor/theory-matrix-closeout-20260922`. The preceding correction changed
14 Markdown files; it did **not** complete a whole-repository documentation
review. This inventory covers the tracked prose at that baseline, including
hidden skill directories and nested guides. It is a dated work-unit record,
not another live document registry or release gate.

| Baseline scope | Files | Lines |
| --- | ---: | ---: |
| Project guides | 33 | 20,718 |
| Scientific designs | 28 | 13,671 |
| Runtime instructions | 23 | 2,804 |
| Host guides | 5 | 1,812 |
| Module guides | 10 | 1,002 |
| Maintained examples | 21 | 3,225 |
| All active/in-scope prose | 120 | 43,232 |

Of 728 tracked Markdown files, 120 are in scope and 608 are historical records
or retired documents excluded from current-state rewriting: 541 reports,
58 numbered ADRs, one DSH decision log and eight exceptions listed below.
Eleven of the 120 are generated operator examples. The six tracked `.txt`
files are dependency manifests, not prose; no other tracked prose format was
found in the document-extension inventory. Schemas, structured example inputs
and implementation are review evidence, not additional Markdown files.

Inventory/classification and the focused findings below are complete at this
baseline. Full semantic reconciliation of all 120 documents is **not** complete.
The per-file review focus is a disposition, not a claim that every instruction,
formula, API, external reference or command has been verified. The 1,261 local
inline Markdown links checked at the baseline have no detected missing target
or heading; that check does not validate code-span paths, commands, external
URLs, or scientific content.

## Findings and immediate corrections

1. **Obsolete method authority.** `docs/SYSTEM_OVERVIEW.md` described a
   method-qualification/availability proof gate that the actual
   [method program](../../prototype/autotqft/search/programs/method_development/program.json)
   and [verbs](../../prototype/autotqft/search/programs/method_development/verbs.py)
   no longer implement. The current rule is untrusted-source reuse, explicit
   withdrawal and ordinary complete verification of every new output.
   This unit corrects the overview and removes duplicated pilot chronology.

2. **An early calibration presented as the current theory ceiling.**
   `docs/design/agent-harness.md` described only parameter/ansatz proposal and
   the pointed-V4 direct trial, omitting complete matrix inputs and confined
   method research. This unit updates the role and execution boundary and
   links actual owners. It does not authorize trusted-code mutation or a new
   shared agent/memory architecture.

3. **Competing and stale task status.** `docs/RISK_REGISTER.md` called the
   selected Z5 partition open, whereas [Status](../../STATUS.md#z5-near-group-lane)
   records its scoped closure. It also retained old scalar-only, numerical
   future-lane and undifferentiated R4 status. This unit removes that duplicate
   state column, not the risks or outstanding obligations. Current qualification
   and remaining algebra stay with Status/Roadmap. Selected Z5 closure is not
   unrestricted classification; the ten-ring R4 join is not arbitrary-ring
   completion.

4. **Stale runnable instructions outside `docs/`.**
   `.claude/skills/refutation-dossier/SKILL.md` names
   `prototype/run_manifest.py`, `prototype/external_error_dossier.py`,
   and `prototype/schemas/external_error_dossier_v2.schema.json` as current
   executable/contract guidance;
   those files are absent from this baseline. Repair this skill before use,
   retaining the precise external-error proposition and independent-evidence
   requirements. Do not restore deleted implementations merely to satisfy prose.
   Its explicitly historical emitter references are not themselves this defect.
   The later documentation-only follow-through below repairs that instruction.

5. **Role, directory and filename are not equivalent.**
   `single-construction-retention-review.md` is a current receiving design;
   `cyclic-double-proposal-review.md` is a maintained calibration. Both remain
   in scope. The decisions README is a current index, not an ADR.
   The classifier and KB-schema designs mix old architecture with retained
   requirements: reconcile the requirements before retiring anything.
   The documentation policy now makes this scope explicit.

6. **Current prose still needs contraction.** The five status/priority/
   architecture/operation/continuity owners alone contain 10,052 lines at the
   baseline. Length is not evidence that mathematics is redundant, but repeated
   run chronology and competing implementation status should route to existing
   records. The documentation map's obsolete directory reference is removed;
   its NF/NFR and campaign descriptions are corrected. Do not replace these
   duplicates with another narrative stack.

7. **Generated views require their real recipes.** All eleven structured inputs
   interpret. The six views under `harness/contracts/examples/lattice-v2/`
   exactly match the current renderer; the square resolved view uses
   `square-fermion.json` with `resolved=True`, not a same-stem input. The five
   older views under `docs/design/examples/` differ from current rendering,
   including explicit input-format and operator-order/convention explanations.
   Review their intended current/example role and regenerate through the
   existing renderer where maintained. No input, view or scientific result
   was rewritten by this check; render differences alone are not a physical
   or numerical defect. The [subsequent role review](#historical-generated-view-disposition)
   resolves the five differences without regenerating historical views.

Future product documents remain in scope as designs, not as implemented
research requirements. Hashes at genuine retained-evidence boundaries are
different from unnecessary current-code locks. Original databases, proofs,
negative results, uncertainty and source attribution are not removed by this
documentation correction.

## Update order and receiving

1. **Scientific direction and actual authority first.** Finish reconciling the
   root guides, scientific/system overviews, roadmap/execution plan and affected
   runtime instructions with candidate-directed high-rank/multiplicity research,
   complete NF/NFR, scoped identity, optional useful source/history reuse and
   whole-responsibility P1-R contraction. The explicit fixes above start this
   batch; they do not finish it.
2. **Contracts and instructions along the actual chain.** Read proposal,
   completion, verification, identity, evidence, category/task/worker and
   physical/numerical interfaces together with their real consumers. Include
   all skills, host guides and module READMEs. Correct stale entrypoints and
   unsupported-capability promises; consolidate competing contract prose
   without silently dropping open scientific work.
3. **Remaining designs and examples.** Reconcile mixed historical/future
   designs, governance and scientific references. Preserve bounded enumeration,
   external validation, mathematical/performance and Python/native obligations.
   Review maintained examples and the eleven generated views through their
   structured inputs and existing renderer. Mark a document unchanged only
   after its actual review; retire a document only after useful requirements
   have a current owner.
4. **Whole-result refinement on the receiving source.** Review the updated
   active set again for contradictions, duplicate authority and unmet scope.
   Recheck links/commands and relevant consumers on the actual combined source.
   Record residuals and delivery/integration/publication separately; no
   blanket statement that every active file was updated or that P1-A/P1-R
   closed merely because this inventory exists.

Full-chain can review the already qualified minimality/method correction
**now**, through the existing
[incremental receiving packet](theory-incremental-receiving-2026-09-24.md).
Neither this inventory nor unfinished unrelated documentation work blocks that
bounded receiving. Deliver the coherent shared-document correction alongside
that packet, keeping code/interface qualification distinct from documentation
review. Numerical co-review is needed for changed physical/numerical meanings,
not every prose or theory refactor. Preserve owner work and reconcile the
actual receiving baseline; do not overwrite another session's dirty documents.

The named Agentic Theory Research Campaign (2026-09) remains an attributed
research-system contribution: original search, later review, adopted methods
and scientific novelty claims stay distinct. No merged history is rewritten.
A new common memory service, extra hash lock, all-history compatibility layer
or dedicated continuation milestone is not a deliverable of these batches.

## Per-file active inventory

Paths and line counts below are fixed at `cef0267c`; this report and its
accompanying edits are not recursively added to that denominator. Unless a row
says corrected here, it names the next semantic review focus, not a completed
pass or a requirement to change the file.

### Project guides

| Document | Baseline lines | Disposition / review focus |
| --- | ---: | --- |
| [AGENTS.md](../../AGENTS.md) | 472 | Reconcile shared invariants with current minimality rule; do not add common memory architecture. |
| [CLAUDE.md](../../CLAUDE.md) | 6 | Keep as a router; verify it does not duplicate or override AGENTS. |
| [CONTRIBUTING.md](../../CONTRIBUTING.md) | 159 | Check contributor workflow, claim-selected validation and scoped publication. |
| [PROJECT_CONTINUITY.md](../../PROJECT_CONTINUITY.md) | 965 | Keep durable lessons; remove repeated incident chronology and obsolete standing obligations. |
| [README.md](../../README.md) | 202 | Align first-release scope, high-rank/multiplicity focus and current entrypoints. |
| [STATUS.md](../../STATUS.md) | 1615 | Keep qualified scope and actual receiving status; contract repeated experiment chronology into evidence links. |
| [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md) | 2164 | Check actual module/language ownership and contractions; do not prescribe matching agent stacks. |
| [docs/BENCHMARK_STRATEGY.md](../../docs/BENCHMARK_STRATEGY.md) | 542 | Keep source validation distinct from complete reproduction and from release prerequisites. |
| [docs/CANDIDATE_SEARCH_DESIGN.md](../../docs/CANDIDATE_SEARCH_DESIGN.md) | 269 | Align structured research, full-data proposal and candidate-specific mathematical improvement. |
| [docs/CORE_MODEL.md](../../docs/CORE_MODEL.md) | 1006 | Separate required mathematical representations from future product entities. |
| [docs/CREDIBILITY_GRADING.md](../../docs/CREDIBILITY_GRADING.md) | 319 | Preserve claim-specific assurance; avoid routine duplicate verification. |
| [docs/DESIGN_BASELINE.md](../../docs/DESIGN_BASELINE.md) | 112 | Reconcile scientific premise and minimal implementation with current release scope. |
| [docs/DESIGN_LESSONS.md](../../docs/DESIGN_LESSONS.md) | 75 | Keep genuinely reusable design lessons; route current status elsewhere. |
| [docs/DOCUMENTATION.md](../../docs/DOCUMENTATION.md) | 125 | Corrected here: scope all maintained prose by function, not filename or directory. |
| [docs/FULLCHAIN_PARALLEL_WORK.md](../../docs/FULLCHAIN_PARALLEL_WORK.md) | 370 | Reconcile independent session work and incremental receiving; owner co-review, not symmetric software. |
| [docs/HANDOVER.md](../../docs/HANDOVER.md) | 233 | Keep concise current entrypoints and actual acceptance boundaries. |
| [docs/INSTALL_AND_OPERATE.md](../../docs/INSTALL_AND_OPERATE.md) | 3183 | Verify live commands and grants; remove retired operational recipes without changing evidence. |
| [docs/KNOWLEDGE_BASE_AND_GOVERNANCE.md](../../docs/KNOWLEDGE_BASE_AND_GOVERNANCE.md) | 918 | Keep future product policy distinct from the ordinary research path. |
| [docs/PRIVACY_AND_INFORMATION_POLICY.md](../../docs/PRIVACY_AND_INFORMATION_POLICY.md) | 127 | Check current portable-publication rules; preserve necessary scientific provenance. |
| [docs/PROJECT_CONSTITUTION.md](../../docs/PROJECT_CONSTITUTION.md) | 407 | Align overarching science, three distinct research responsibilities and minimal implementation. |
| [docs/README.md](../../docs/README.md) | 272 | Corrected here: inventory routing, NF/NFR scope, campaign attribution and retired directory reference. |
| [docs/REPOSITORY_GOVERNANCE.md](../../docs/REPOSITORY_GOVERNANCE.md) | 247 | Check real gate applicability; no historical compatibility or product gate by default. |
| [docs/RISK_REGISTER.md](../../docs/RISK_REGISTER.md) | 81 | Corrected here: remove competing task-status column; retain risks and scoped controls. |
| [docs/ROADMAP.md](../../docs/ROADMAP.md) | 2125 | Keep release obligations and order explicit; preserve P1-A/P1-R and bounded external/enumeration work. |
| [docs/SCIENCE_OVERVIEW.md](../../docs/SCIENCE_OVERVIEW.md) | 347 | State discoveries and method improvement as goals, not guaranteed novelty or classification. |
| [docs/SCIENTIFIC_CLAIMS_AND_EVIDENCE.md](../../docs/SCIENTIFIC_CLAIMS_AND_EVIDENCE.md) | 1143 | Check claim boundaries and evidence requirements without redundant runtime envelopes. |
| [docs/SCIENTIFIC_REFERENCES.md](../../docs/SCIENTIFIC_REFERENCES.md) | 581 | Maintain research citations and scope; do not replace source inspection with model inference. |
| [docs/SCIENTIFIC_REFERENCE_POLICY.md](../../docs/SCIENTIFIC_REFERENCE_POLICY.md) | 161 | Check reference/evidence duties against current scientific work, not universal process overhead. |
| [docs/SYSTEM_OVERVIEW.md](../../docs/SYSTEM_OVERVIEW.md) | 240 | Corrected here: actual untrusted method reuse; remove duplicated pilot chronology. |
| [docs/THEORY_AND_REALIZATION_CONTRACTS.md](../../docs/THEORY_AND_REALIZATION_CONTRACTS.md) | 880 | Reconcile category, typed TQFT, lattice and numerical claim boundaries. |
| [docs/VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md](../../docs/VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md) | 722 | Separate domain qualification, per-output verification and deferred product activation. |
| [docs/WRITE_PROTOCOL_AND_INTEGRITY.md](../../docs/WRITE_PROTOCOL_AND_INTEGRITY.md) | 544 | Keep actual immutable evidence boundary; future shared-writer controls are not research gates. |
| [docs/decisions/README.md](../../docs/decisions/README.md) | 106 | Keep navigation/supersession; do not maintain another current implementation-status table. |

### Scientific designs

| Document | Baseline lines | Disposition / review focus |
| --- | ---: | --- |
| [docs/design/agent-harness.md](../../docs/design/agent-harness.md) | 84 | Corrected here: current matrix/method research and distinct role boundaries. |
| [docs/design/agentic-theory-control-and-proposal-experiments.md](../../docs/design/agentic-theory-control-and-proposal-experiments.md) | 500 | Check complete-data and method-research roles, baseline/yield tests, grants and no compulsory memory trial. |
| [docs/design/anyonwiki-sl2-source-blind-product-projection-and-comparison.md](../../docs/design/anyonwiki-sl2-source-blind-product-projection-and-comparison.md) | 212 | Retain source-blind and external-comparison scopes; reconcile actual producer/consumer paths. |
| [docs/design/categorical-refinement-profiles.md](../../docs/design/categorical-refinement-profiles.md) | 524 | [Current-owner reconciliation](#classification-refinement-and-storage-boundaries) separates retained predicates/scalar completeness from retired adapters and open matrix/product scope; no new theorem audit. |
| [docs/design/category-proposal-input.md](../../docs/design/category-proposal-input.md) | 676 | Check complete NF/NFR, multiplicities, bases, construction information and physical nonpredictions. |
| [docs/design/characterization-and-construction-lineage.md](../../docs/design/characterization-and-construction-lineage.md) | 189 | Keep intrinsic claims, construction provenance, source match and novelty distinct. |
| [docs/design/classifier-and-registry.md](../../docs/design/classifier-and-registry.md) | 110 | [Reconciled](#classification-refinement-and-storage-boundaries) against complete matrix validity, narrower scalar classification and current exact owners; no compulsory registry or generic-classification claim. |
| [docs/design/equivalence-v2-candidate-pair-decision.md](../../docs/design/equivalence-v2-candidate-pair-decision.md) | 456 | Check exact selected equivalence scope, unresolved outcomes and actual retained kernel responsibilities. |
| [docs/design/external-database-scientific-benchmark-completeness.md](../../docs/design/external-database-scientific-benchmark-completeness.md) | 245 | Preserve bounded validation and distinct complete-reproduction obligations without universal blocking. |
| [docs/design/external-source-snapshot-authentication-and-provenance-firewall.md](../../docs/design/external-source-snapshot-authentication-and-provenance-firewall.md) | 169 | Check source authority/access boundaries; no unnecessary current-code locks. |
| [docs/design/first-round-numerical-protocol.md](../../docs/design/first-round-numerical-protocol.md) | 2467 | Co-review actual numerical release data, accuracy, coverage and decision scope with numerical owner. |
| [docs/design/kb-schema-and-implementation.md](../../docs/design/kb-schema-and-implementation.md) | 313 | [Reconciled](#classification-refinement-and-storage-boundaries): current research retention is separate from historical encoding and future product requirements; retired DAG/assembly protocols are not pending cuts. |
| [docs/design/lattice-contract-consumer-requirements.md](../../docs/design/lattice-contract-consumer-requirements.md) | 657 | Check category-to-lattice and physical-to-numerics requirements against actual consumers. |
| [docs/design/lattice-model-authoring-template.md](../../docs/design/lattice-model-authoring-template.md) | 102 | Verify authoring fields and examples against the current physical model contract. |
| [docs/design/lattice-model-contract-draft.md](../../docs/design/lattice-model-contract-draft.md) | 493 | Keep physical semantics distinct from target rationale, requests and evidence. |
| [docs/design/lattice-model-v2-release.md](../../docs/design/lattice-model-v2-release.md) | 191 | Verify current authoring/consumer entrypoints and the stated qualification scope. |
| [docs/design/lattice-proposer.md](../../docs/design/lattice-proposer.md) | 1035 | Preserve its useful experience/feedback needs without projecting them onto other research systems. |
| [docs/design/majorana-reference-counts.md](../../docs/design/majorana-reference-counts.md) | 132 | Check maintained mathematical convention/reference controls with physical consumers. |
| [docs/design/multiplicity.md](../../docs/design/multiplicity.md) | 558 | Keep genuine matrix support and missing capability explicit; no multiplicity-free scope masquerading as general. |
| [docs/design/numerical-input.md](../../docs/design/numerical-input.md) | 1123 | Co-review blind physical inputs, resources, lifetime and result meaning; do not copy other owner's uncommitted policy. |
| [docs/design/realization-protocol.md](../../docs/design/realization-protocol.md) | 1228 | Check physical handoffs and separate exact category evidence from finite-size realization assessment. |
| [docs/design/replayable-witnesses.md](../../docs/design/replayable-witnesses.md) | 399 | Retain required mathematical witnesses and qualified independence; verify current replay instructions. |
| [docs/design/ring-enumerator.md](../../docs/design/ring-enumerator.md) | 143 | Keep finite denominators, mathematical reductions and current entrypoints; no global high-rank enumeration goal. |
| [docs/design/ring-pipeline.md](../../docs/design/ring-pipeline.md) | 286 | Distinguish R4 completed scopes, generic remaining algebra and retired pipeline commands. |
| [docs/design/single-construction-retention-review.md](../../docs/design/single-construction-retention-review.md) | 137 | Maintained receiving design, despite its name; align latest implementation and actual acceptance. |
| [docs/design/symbolic-study.md](../../docs/design/symbolic-study.md) | 226 | Check the existing lattice research calculation/tool path; do not reintroduce retired producer stacks. |
| [docs/design/symmetry-native-proposal-lane.md](../../docs/design/symmetry-native-proposal-lane.md) | 326 | Check structured construction, supported operations and complete independent verification. |
| [docs/design/theory-development-execution-plan.md](../../docs/design/theory-development-execution-plan.md) | 690 | Keep concrete scientific questions and whole-responsibility contractions aligned with roadmap, without duplicate chronology. |

### Runtime instructions

| Document | Baseline lines | Disposition / review focus |
| --- | ---: | --- |
| [.agents/skills/deepseek-harness/SKILL.md](../../.agents/skills/deepseek-harness/SKILL.md) | 205 | Verify current external-host routing and actual local integration; no vendor-based scientific authority. |
| [.agents/skills/deepseek-harness/references/architecture.md](../../.agents/skills/deepseek-harness/references/architecture.md) | 125 | Check supported host boundaries against the selected external harness and local integration. |
| [.agents/skills/deepseek-harness/references/cli-profiles-config.md](../../.agents/skills/deepseek-harness/references/cli-profiles-config.md) | 116 | Verify portable CLI/config examples without machine-local authentication details. |
| [.agents/skills/deepseek-harness/references/extension-points.md](../../.agents/skills/deepseek-harness/references/extension-points.md) | 142 | Check real extension surfaces; no new framework from hypothetical extensibility. |
| [.agents/skills/deepseek-harness/references/plugin-authoring.md](../../.agents/skills/deepseek-harness/references/plugin-authoring.md) | 125 | Check actual plugin schema and local program entrypoints. |
| [.agents/skills/deepseek-harness/references/python-sdk.md](../../.agents/skills/deepseek-harness/references/python-sdk.md) | 100 | Verify selected SDK examples against the configured dependency. |
| [.agents/skills/program-extension/SKILL.md](../../.agents/skills/program-extension/SKILL.md) | 53 | Keep its declared finite construction scope separate from arbitrary extension capability. |
| [.agents/skills/program-finite-symmetry/SKILL.md](../../.agents/skills/program-finite-symmetry/SKILL.md) | 132 | Check advertised families and complete-data contracts against the manifest and verbs. |
| [.agents/skills/program-free-exploration/SKILL.md](../../.agents/skills/program-free-exploration/SKILL.md) | 25 | Keep existing supported tool union and budgets; no parallel proposal store. |
| [.agents/skills/program-gauging/SKILL.md](../../.agents/skills/program-gauging/SKILL.md) | 26 | Keep unsupported operations explicit; no manufactured G-crossed/gauging completion. |
| [.agents/skills/program-lattice-proposal/SKILL.md](../../.agents/skills/program-lattice-proposal/SKILL.md) | 294 | Check actual category resources, independent checks and useful feedback; preserve role information limits. |
| [.agents/skills/program-method-development/SKILL.md](../../.agents/skills/program-method-development/SKILL.md) | 194 | Recheck current index/read/reuse/grant semantics; no extra qualification, quotas or note-dependent execution. |
| [.agents/skills/program-numerical-study/SKILL.md](../../.agents/skills/program-numerical-study/SKILL.md) | 686 | Co-review current blind numerical research, study controls and permitted inputs. |
| [.agents/skills/program-operator/SKILL.md](../../.agents/skills/program-operator/SKILL.md) | 65 | Keep human operations separate from research authority and compute lifetime. |
| [.agents/skills/program-orbifold/SKILL.md](../../.agents/skills/program-orbifold/SKILL.md) | 23 | Keep current unsupported composition explicit and distinct from implemented constructors. |
| [.agents/skills/program-proposal-check/SKILL.md](../../.agents/skills/program-proposal-check/SKILL.md) | 96 | Check independent physical proposal checks and their nonclaims. |
| [.agents/skills/program-rings/SKILL.md](../../.agents/skills/program-rings/SKILL.md) | 23 | Do not advertise retired public execution as a live bounded-enumeration worker. |
| [.agents/skills/program-stacking/SKILL.md](../../.agents/skills/program-stacking/SKILL.md) | 104 | Check complete retained parents, products/subcategories and exact lineage without inherited validity. |
| [.agents/skills/program-symmetry/SKILL.md](../../.agents/skills/program-symmetry/SKILL.md) | 27 | Check actual symmetry family bindings; no generic group/root-data promise. |
| [.agents/skills/program-target-comparison/SKILL.md](../../.agents/skills/program-target-comparison/SKILL.md) | 93 | Preserve target-aware comparison after blind evidence and unresolved alternatives. |
| [.claude/skills/refutation-dossier/SKILL.md](../../.claude/skills/refutation-dossier/SKILL.md) | 79 | Confirmed stale executable/schema references; repair before use while retaining external-error proof requirements. |
| [.claude/skills/ring-campaign/SKILL.md](../../.claude/skills/ring-campaign/SKILL.md) | 37 | Keep bounded science, 32-GB/time-first policy and actual conservative resume. |
| [.claude/skills/witness-replay/SKILL.md](../../.claude/skills/witness-replay/SKILL.md) | 34 | Verify actual replay command and trust scope; do not infer independent generators from a process replay. |

### Host guides

| Document | Baseline lines | Disposition / review focus |
| --- | ---: | --- |
| [integrations/dsh/README.md](../../integrations/dsh/README.md) | 326 | Check current plugin/program use, role boundaries and method research without mandatory memory layers. |
| [integrations/dsh/docs/DEVELOPER_GUIDE.md](../../integrations/dsh/docs/DEVELOPER_GUIDE.md) | 470 | Verify actual integration points, new-run grants and affected-consumer checks. |
| [integrations/dsh/docs/OPERATOR_GUIDE.md](../../integrations/dsh/docs/OPERATOR_GUIDE.md) | 385 | Verify portable commands, local credentials and separate operational authority. |
| [integrations/dsh/docs/PRD.md](../../integrations/dsh/docs/PRD.md) | 417 | Reconcile intended capabilities with current science-first scope; do not promote future features to release gates. |
| [integrations/dsh/docs/TROUBLESHOOTING.md](../../integrations/dsh/docs/TROUBLESHOOTING.md) | 214 | Check failure paths and remedies against current launch/config interfaces. |

### Module guides

| Document | Baseline lines | Disposition / review focus |
| --- | ---: | --- |
| [kb/README.md](../../kb/README.md) | 83 | Keep historical debug DB and current product nonactivation distinct; no in-place evidence conversion. |
| [proposals/README.md](../../proposals/README.md) | 46 | Keep frozen proposal provenance and current authority/reading guidance distinct. |
| [prototype/README.md](../../prototype/README.md) | 202 | Verify live packages versus claim-scoped mathematics; retain needed code without duplicate stacks. |
| [prototype/jl/README.md](../../prototype/jl/README.md) | 172 | Check measured selected native ownership and historical kernel boundaries. |
| [prototype/lean/README.md](../../prototype/lean/README.md) | 80 | Keep GENERATED/NOT_CHECKED distinct from checked proof and verify selected commands. |
| [rings/README.md](../../rings/README.md) | 50 | Check finite ring inventory semantics and its actual downstream consumers. |
| [schema/README.md](../../schema/README.md) | 78 | Check current schemas versus historical data; no broad permanent compatibility promise. |
| [sources/README.md](../../sources/README.md) | 192 | Check source-local evidence, acquisition and external-claim scopes. |
| [symmetry/README.md](../../symmetry/README.md) | 26 | Check structured-search input/output ownership and scope. |
| [tasks/README.md](../../tasks/README.md) | 73 | Keep task events/checkpoint operational, not scientific evidence or a competing roadmap. |

### Maintained examples

| Document | Baseline lines | Disposition / review focus |
| --- | ---: | --- |
| [docs/design/examples/binary-cell-model.md](../../docs/design/examples/binary-cell-model.md) | 47 | Historical candidate-format view retained; see the subsequent generated-view disposition below. |
| [docs/design/examples/cyclic-double-proposal-review.md](../../docs/design/examples/cyclic-double-proposal-review.md) | 211 | Maintained calibration, despite review in name; preserve mathematical scope and actual consumer checks. |
| [docs/design/examples/edge-qubit-family.md](../../docs/design/examples/edge-qubit-family.md) | 122 | Check physical family/convention example against the authoring and numerical consumers. |
| [docs/design/examples/first-open-lattice-proposal-task.md](../../docs/design/examples/first-open-lattice-proposal-task.md) | 219 | Separate reusable task guidance from original pilot bindings; do not turn pilot history into current priority. |
| [docs/design/examples/honeycomb-fermion-conversion.md](../../docs/design/examples/honeycomb-fermion-conversion.md) | 719 | Preserve exact physical conversion assumptions and evidence scope. |
| [docs/design/examples/honeycomb-lattice-model.md](../../docs/design/examples/honeycomb-lattice-model.md) | 65 | Historical candidate-format view retained; see the subsequent generated-view disposition below. |
| [docs/design/examples/local-action-boundary-cases.md](../../docs/design/examples/local-action-boundary-cases.md) | 197 | Check maintained physical/action boundary controls against current interpreter. |
| [docs/design/examples/operator-algebra-research-guide.md](../../docs/design/examples/operator-algebra-research-guide.md) | 113 | Check practical research-tool guidance without a parallel symbolic framework. |
| [docs/design/examples/pointed-target-study.md](../../docs/design/examples/pointed-target-study.md) | 113 | Keep a calibration/example, not the ceiling of category-conditioned research. |
| [docs/design/examples/reference-cell-supports.md](../../docs/design/examples/reference-cell-supports.md) | 311 | Check finite support/index conventions and maintained examples. |
| [docs/design/examples/spinless-fermion-family.md](../../docs/design/examples/spinless-fermion-family.md) | 135 | Check physical/fermionic conventions and current authoring consumers. |
| [docs/design/examples/square-boson-model.md](../../docs/design/examples/square-boson-model.md) | 54 | Historical candidate-format view retained; see the subsequent generated-view disposition below. |
| [docs/design/examples/square-lattice-coupling-definition.md](../../docs/design/examples/square-lattice-coupling-definition.md) | 289 | Check explicit couplings and physical interpretation; keep original evidence separate. |
| [docs/design/examples/square-lattice-model.md](../../docs/design/examples/square-lattice-model.md) | 76 | Historical candidate-format view retained; see the subsequent generated-view disposition below. |
| [docs/design/examples/toric-code-lattice-model.md](../../docs/design/examples/toric-code-lattice-model.md) | 55 | Historical candidate-format view retained; see the subsequent generated-view disposition below. |
| [harness/contracts/examples/lattice-v2/binary-cell.md](../../harness/contracts/examples/lattice-v2/binary-cell.md) | 55 | Generated: checked here against the actual input/recipe; current rendering matches. No edit needed at this scope. |
| [harness/contracts/examples/lattice-v2/edge-qubits.md](../../harness/contracts/examples/lattice-v2/edge-qubits.md) | 63 | Generated: checked here against the actual input/recipe; current rendering matches. No edit needed at this scope. |
| [harness/contracts/examples/lattice-v2/honeycomb-fermion.md](../../harness/contracts/examples/lattice-v2/honeycomb-fermion.md) | 73 | Generated: checked here against the actual input/recipe; current rendering matches. No edit needed at this scope. |
| [harness/contracts/examples/lattice-v2/ordinary-boson.md](../../harness/contracts/examples/lattice-v2/ordinary-boson.md) | 62 | Generated: checked here against the actual input/recipe; current rendering matches. No edit needed at this scope. |
| [harness/contracts/examples/lattice-v2/square-fermion-resolved.md](../../harness/contracts/examples/lattice-v2/square-fermion-resolved.md) | 162 | Generated: checked here against the actual input/recipe; current rendering matches. No edit needed at this scope. |
| [harness/contracts/examples/lattice-v2/square-fermion.md](../../harness/contracts/examples/lattice-v2/square-fermion.md) | 84 | Generated: checked here against the actual input/recipe; current rendering matches. No edit needed at this scope. |

## Historical exclusions

The 541 files under `docs/reports/`, 58 numbered files under
`docs/decisions/`, and `integrations/dsh/docs/DECISIONS.md` remain historical
evidence/decision records. Their links may support current prose without making
their then-current instructions authoritative. These are preservation
classifications, not deletion approval. The eight other exclusions are:

| Document | Reason |
| --- | --- |
| [.agents/skills/deepseek-harness/references/ecosystem.md](../../.agents/skills/deepseek-harness/references/ecosystem.md) | Dated external ecosystem survey; retain the observed pin/date, not current implementation authority. |
| [docs/design/agent-causal-category-discovery-adapter.md](../../docs/design/agent-causal-category-discovery-adapter.md) | Explicitly superseded live architecture; historical automation boundary, not a new adapter requirement. |
| [docs/design/anyonwiki-sl2-exact-source-parser-and-replay.md](../../docs/design/anyonwiki-sl2-exact-source-parser-and-replay.md) | Retired source-parser/replay interfaces; remaining scientific obligations stay in the external-validation owners. |
| [docs/design/kb-entry-v2-bundle.md](../../docs/design/kb-entry-v2-bundle.md) | Historical ruled debug-KB migration design. |
| [docs/design/lattice-verifiables.md](../../docs/design/lattice-verifiables.md) | Explicitly superseded historical numerical-data note. |
| [docs/design/symbolic-study-prd.md](../../docs/design/symbolic-study-prd.md) | Historical Phase 1 PRD, superseded by symbolic-study.md. |
| [docs/design/symbolic-study-phases-2-4.md](../../docs/design/symbolic-study-phases-2-4.md) | Historical execution PRD, superseded by symbolic-study.md. |
| [prototype/fixtures/rank_one_braided_replay/README.md](../../prototype/fixtures/rank_one_braided_replay/README.md) | Provenance record of immutable original fixture bytes and its producing/replaying revisions. |

## Checks and remaining work

The per-file table contains exactly the 120 selected paths once each and its
baseline line counts sum to 43,232. A final active-set/report link check covers
1,406 local inline references without a detected missing path or heading.
The privacy scanner's 20 self-tests and executable lifecycle check pass
(174 live-core, 283 claim-scoped, one historical source). The eleven in-memory
render checks have the six matches and five differences recorded above.
An initial inventory check incorrectly assumed that every generated view had
a same-stem JSON input; the documented resolved-view recipe corrects that
audit assumption, not repository code.

No source, scientific database, proof, historical record or other session's
worktree is changed by this unit. The immediate edits are prose only; there is
no new model run, full qualification claim, remote publication or receiver
acceptance. The full semantic review remains explicit work, not a pass inferred
from the link check. The subsequent disposition below closes the five-view question.

### Stale runtime instruction repaired

The existing `refutation-dossier` skill now routes to the current source-universe,
source-native interpretation/replay and exact scientific proof owners. It no
longer prescribes missing executables, a retired v2 dossier schema, automatic
historical migration or exhaustive audits before recording an unresolved
finding. Precise source applicability, our-side controls, independent exact
contradiction and separate authorized release review remain necessary. No new
admission consumer, framework or mathematical verdict is introduced.

The skill validator, current local links and named API/CLI existence checks pass.
The validator uses an isolated tool dependency because the scientific environment
does not contain PyYAML; that environment and repository dependencies are
unchanged. This closes finding 4 only, not the broader semantic pass.

### Historical generated-view disposition

The later review on `cc36b223` resolves finding 7. The operating guide already
distinguishes the maintained `harness/contracts/examples/lattice-v2/` views
from the original `lattice-model-candidate-1` views in `docs/design/examples/`,
which it explicitly says not to regenerate. These five references are not
stale v2 rendering targets. Preserve their original inputs and views, and use
the current v2 examples for present authoring instructions.

All five original inputs still interpret through the current public reader.
An in-memory comparison accounts for all 150 table rows: differences are
Markdown quoting, explicit offset/cell and field-key descriptions, additional
contribution counts, operator-convention explanations and parentheses around
the boson coefficient product. The interpreted contribution counts are
6, 180, 54, 31 and 24 for binary-cell, honeycomb, boson, square-fermion and
edge-qubit inputs respectively. No input, historical view, implementation,
Hamiltonian or numerical result was changed. This is a documentation-role
decision, not new physical qualification or a requirement to preserve a
runtime compatibility layer. Broader active-document semantic review remains
open; do not carry these five display differences as an unresolved release gate.

### Candidate-local completion dependency corrected

The follow-through also reviews the implemented capability and dependency
paragraphs in `multiplicity.md` and `ring-pipeline.md`. The former still made
a global quotient certificate and exhaustive fallback precede matrix-solver
research, despite the current roadmap explicitly allowing a complete positive
witness without surrounding classification. Its dependency diagram also put
equivalence before completion. Those requirements are now confined to their
actual negative/coverage claims. The ordinary complete exact checker remains
mandatory for positive candidates; unresolved identity does not imply novelty.

The ring guide now distinguishes the scalar-only generic completion worker
from the complete matrix polynomial builder and the matrix proposal/verifier
path. The retired `spec_to_v2` regression is explicitly historical, with the
current all-indices-one control named instead. These corrections follow the
actual `completion.scalar`, `MatrixFusionScheme`, `verification.matrix_polynomials`
and `independent_scalar_c6.matrix_transport` boundaries; they do not implement
a general matrix solver, retire a retained coverage obligation, or change a
verification predicate. Unreviewed sections and the wider active-document pass
are not claimed complete.

### Current theory execution boundaries reconciled

A complete-file read of `CANDIDATE_SEARCH_DESIGN.md`,
`design/theory-development-execution-plan.md` and
`design/symmetry-native-proposal-lane.md` against `84b02f80` found execution
instructions lagging behind the already qualified source-proof and partition
consumers. They still prescribed fresh F/metric replay for recorded parents,
described public source proof as pending, or made a known scalar reference
path appear to be the current matrix capability ceiling. Those statements
now route to the actual complete canonical proof and explicitly scoped
identity consumers. Literal Cuntz expansion is not restored as a requirement.

The search guide also separates complete positive N/F from N/F/R and unknown
identity. Authenticated external data may support a narrower N/field/modular
comparison without first solving general category equivalence; source-blind
proposal boundaries and stronger equivalence/novelty evidence remain intact.
Closed selected R4/Z14 controls no longer read as automatic new assignments.
Finite manifests constrain coverage, not every exploratory construction.
No new mathematical theorem, execution grant, receiving verdict or blanket
120-document pass follows. This review does not independently reprove every
historical measurement cited by those guides. Broader semantic reconciliation
and review on the actual receiving head remain open.

### Release-order reconciliation and removal of closed experiment queues

The theory work-order review over `3f8b0bfd` finds three stale instructions in
the roadmap: the later A–E cutoff was still pending at the opening, the
selected Z17 public proof/retention integration was still open in P2-A, and
the composition routing still requested already completed gauging/browser
receiving. The actual receiving sources are recorded in the
[high-multiplicity report](theory-high-multiplicity-receiving-2026-09-25.md#d-complete-near-group-proofs-and-public-research-consumers)
and [A–E acknowledgement](theory-incremental-receiving-2026-09-24.md#quotient-and-comparison-receiving-acknowledged-by-theory).
Read-only remote inspection still finds main at `254cad54`; publication of the
later receiving branches is not their merge or their integration into this
theory checkout. In particular, receiver `61eedbe2` already corrects the old
browser gauging fixture/operator entry; do not duplicate that implementation
as a new theory fix while its reviewed integration remains separate.

The roadmap replaces its repeated closed-experiment chronology with a compact
dependency table and exact report links. It keeps the active nonintegral
question, the no-circular-coherence boundary, campaign attribution and
unresolved results, the existing P1-A priority, all routed task obligations,
physical P1-R ceilings, actual owner/receiving boundaries and publication
authority. The seven first-release capabilities remain unchanged. The
generated affine study already addresses the required substantive method
question at its declared scope; a fresh exposed model trial is not a missing
release condition. New hard cases do not silently become release gates.

`T-DSH-P3` remains open. Its original task includes an orbifold composition,
but the present rank-eight pointed `extension` output cannot feed the scoped
original-gauge D(A4) input of `gauging`; the latter already contains its own
checked relative-center/equivariantization construction. Renaming or wrapping
these entries supplies no additional mathematics. A first-release scope
choice has been requested; no decision, deferral or task closure is assumed.

This is a current-order correction and prose contraction, not a mathematical
requalification, new consumer integration or executable contraction. The
physical census remains **455 files /213,860 lines**, with no qualified plan
yet covering the full **155-file /93,860-line** gap. The sampled large theory
owners retain distinct completion, zero-stratum, independent polynomial,
proof-replay and external-source responsibilities; file size or matching
outputs do not establish redundancy. The whole active-document semantic pass
and whole P1-A/P1-R closeout remain open.

### Classification, refinement and storage boundaries

The current-owner review over `09f9d0e1` corrects three active designs against
the actual complete-object, receipt, identity/evidence and native refinement
owners. This is an implementation/scope reconciliation, not a new mathematical
qualification of every cited theorem or an all-120-document pass.

- The classifier sketch had presented the old scalar/multiplicity-free region
  and an abstract profile registry as the current system, with an ambiguous
  finite-classification claim. The current chain supports complete matrix
  validity; the scalar modular classifier, refinement predicates and exact
  identity remain separately scoped. Future frameworks do not require empty
  registries or a common memory layer.
- The refinement design still called removed Atlas primary/single-child
  adapters current. Source and retirement history (`57eb58ef3`, `a491286d2`)
  show their replacement by direct exact owners, not a reason to restore an
  old protocol. Full equations, scalar character/count/orbit/lineage work and
  the outstanding matrix/metric/atomic-child obligations remain. Both
  hexagons qualify the braided rung; an advertised Müger-center classification
  requires its separate computation, not an extra universal admission gate.
- The KB design still said the physical DAG and successor assembly/session
  cluster remained to be retired, although `983573062` already removed it.
  Its historical schemas/DDL and separately authorized product/genesis rules
  are now clearly distinguished from current complete-result retention.
  The historical `f_r_origin=solver` spelling does not require generic solving
  instead of constructive mathematics or erase actual method provenance.

The selected existing native function names and consumers were inspected;
their retained mathematical tests were not rerun for these prose edits. Local
links, reference bindings, ledger, privacy and diff checks are the applicable
controls: **566 selected local links** and **73 registered reference bindings**
pass, with unchanged source lifecycle coverage. The first link probe rejected
a valid directory link because it required every target to be a file; the
corrected probe accepts directory targets without a heading. That was a probe
error, not a repository defect. No implementation, original scientific data, lifecycle labels,
release quantifiers or receiving status change, and no executable reduction
is claimed. Broader active-document review and the sufficient whole-owner
P1-R replacement plan remain open.
