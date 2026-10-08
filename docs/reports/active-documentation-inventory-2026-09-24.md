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
| [CLAUDE.md](../../CLAUDE.md) | 6 | [Reviewed unchanged](#design-authority-and-validation-guidance--2026-09-26): router only, no duplicated policy. |
| [CONTRIBUTING.md](../../CONTRIBUTING.md) | 159 | [Reviewed unchanged](#design-authority-and-validation-guidance--2026-09-26): current scoped contribution/validation boundaries. |
| [PROJECT_CONTINUITY.md](../../PROJECT_CONTINUITY.md) | 965 | [Theory continuity reconciled](#theory-continuity-and-language-boundaries--2026-09-27): complete witness/reduction research, completed-proof versus attempt bindings, and workload-specific migration; repeated theory rules contracted. Full guide read; unchanged numerical/full-chain sections still require their owners' semantic acceptance. |
| [README.md](../../README.md) | 202 | [Reviewed unchanged](#source-only-theory-setup-and-formal-run-lifecycle--2026-09-27): first matrix research scope, qualified versus received work, current stage owners and scoped assurance agree with the maintained chain. |
| [STATUS.md](../../STATUS.md) | 1615 | [Theory current-state owner reconciled](#one-theory-current-state-owner--2026-09-27), including the qualified primary-N replacement and actual scale; distinguish local completion from receiving. The full-chain/numerical block is unchanged and still requires owner co-review. |
| [docs/ARCHITECTURE.md](../../docs/ARCHITECTURE.md) | 2164 | [Theory chain reconciled](#current-theory-architecture-and-retained-input-chain--2026-09-26), with [one primary N owner](p1r-release-target-review-2026-09-21.md#one-primary-n-owner-across-identity-and-refinement--2026-09-28) and retained native refinement/independent mathematics. The preserved full-chain/numerical block still needs owner co-review. |
| [docs/BENCHMARK_STRATEGY.md](../../docs/BENCHMARK_STRATEGY.md) | 542 | [Reconciled](#external-comparison-and-benchmark-scope--2026-09-26): actual research accounting versus proposed collection/promotion protocols; no automatic model contest or whole-union prerequisite. |
| [docs/CANDIDATE_SEARCH_DESIGN.md](../../docs/CANDIDATE_SEARCH_DESIGN.md) | 269 | [Proposal/composition reconciliation](#complete-composition-and-proposal-accounting): complete matrix NF/NFR support, narrower family interface, preserved subcategory profiles and closed-study contraction. |
| [docs/CORE_MODEL.md](../../docs/CORE_MODEL.md) | 1006 | [Core/write boundary review](#core-vocabulary-and-write-boundaries--2026-09-26): remove obsolete current-writer and LLM-role claims; preserve scoped mathematics and separate proposed product entities. |
| [docs/CREDIBILITY_GRADING.md](../../docs/CREDIBILITY_GRADING.md) | 319 | [Assurance reconciliation](#scientific-assurance-guidance--2026-09-26): component/proposition-specific independence, selected stronger claims and no automatic regrading. |
| [docs/DESIGN_BASELINE.md](../../docs/DESIGN_BASELINE.md) | 112 | [Reconciled](#design-authority-and-validation-guidance--2026-09-26): actual first matrix release, retired gate mirror and scoped future product mechanisms. |
| [docs/DESIGN_LESSONS.md](../../docs/DESIGN_LESSONS.md) | 75 | [Reconciled](#design-authority-and-validation-guidance--2026-09-26): scientific records do not imply a memory framework or all-history test obligation. |
| [docs/DOCUMENTATION.md](../../docs/DOCUMENTATION.md) | 125 | Corrected here: scope all maintained prose by function, not filename or directory. |
| [docs/FULLCHAIN_PARALLEL_WORK.md](../../docs/FULLCHAIN_PARALLEL_WORK.md) | 370 | [Theory handoff semantics reviewed](#theory-to-physical-research-boundary--2026-09-29): completeness, optional construction evidence, actual receiving and nonclaims. Other-owner execution/retention semantics still require co-review. |
| [docs/HANDOVER.md](../../docs/HANDOVER.md) | 233 | [Reconciled](#public-category-and-module-guidance--2026-09-26): current research/receiving boundaries, whole-chain repair and qualified-progress reuse; remove a competing episode/defect queue. |
| [docs/INSTALL_AND_OPERATE.md](../../docs/INSTALL_AND_OPERATE.md) | 3183 | [Theory research entrypoints reconciled](#matrix-research-operating-instructions--2026-09-26), including the public Python scalar-refinement call, plus [source-only setup/formal commands](#source-only-theory-setup-and-formal-run-lifecycle--2026-09-27). The [current-source research-entry recheck](theory-receiving-closeout-2026-09-29.md#theory-current-source-research-qualification--2026-10-01) corrects stale fixed-memory guidance while preserving launch-owned method grants. Full-chain/numerical command co-review remains. |
| [docs/KNOWLEDGE_BASE_AND_GOVERNANCE.md](../../docs/KNOWLEDGE_BASE_AND_GOVERNANCE.md) | 918 | [Governance scope contracted](#research-versus-product-governance--2026-09-26): current evidence/retention versus future product records; preserve experimental-connection section unchanged for owner review. |
| [docs/PRIVACY_AND_INFORMATION_POLICY.md](../../docs/PRIVACY_AND_INFORMATION_POLICY.md) | 127 | [Profile boundary reviewed unchanged](#research-versus-product-governance--2026-09-26): repository lint versus future surfaces; current self-controls/CI routing checked, not a fresh full-history leak audit. |
| [docs/PROJECT_CONSTITUTION.md](../../docs/PROJECT_CONSTITUTION.md) | 407 | [Reconciled](#scientific-and-release-doctrine--2026-09-26): preserve scientific responsibilities, not permanent historical implementations or speculative product prerequisites. |
| [docs/README.md](../../docs/README.md) | 272 | Corrected here: inventory routing, NF/NFR scope, campaign attribution and retired directory reference. |
| [docs/REPOSITORY_GOVERNANCE.md](../../docs/REPOSITORY_GOVERNANCE.md) | 247 | [Reviewed/corrected](#design-authority-and-validation-guidance--2026-09-26): actual hook and scoped-gate ownership; remove absent harvest workflow. |
| [docs/RISK_REGISTER.md](../../docs/RISK_REGISTER.md) | 81 | Corrected here: remove competing task-status column; retain risks and scoped controls. |
| [docs/ROADMAP.md](../../docs/ROADMAP.md) | 2125 | [Theory execution owner reconciled](#one-theory-execution-and-acceptance-owner--2026-09-27): consolidate repeated sequence/acceptance instructions, preserve every task route and release condition. The full-chain/numerical block is unchanged and still requires owner co-review. |
| [docs/SCIENCE_OVERVIEW.md](../../docs/SCIENCE_OVERVIEW.md) | 347 | [Reconciled](#scientific-and-release-doctrine--2026-09-26): complete validity is usable without identity; partial research is not positive category yield. |
| [docs/SCIENTIFIC_CLAIMS_AND_EVIDENCE.md](../../docs/SCIENTIFIC_CLAIMS_AND_EVIDENCE.md) | 1143 | [Reconciled](#scientific-and-release-doctrine--2026-09-26): current evidence owners, complete predicates and qualified reductions; no mandatory duplicate envelopes. |
| [docs/SCIENTIFIC_REFERENCES.md](../../docs/SCIENTIFIC_REFERENCES.md) | 581 | [Matrix stabilizer dependency corrected](theory-scientific-architecture-review-2026-09-25.md#fusion-stabilizer-dependency-correction--2026-09-28) and [positive-metric dependencies reviewed](theory-scientific-architecture-review-2026-09-25.md#positive-metric-theorem-dependencies--2026-09-29); [current proof/subcategory/pair roles reconciled](#current-theorem-consumers-and-historical-reads--2026-09-29). These bounded reviews do not approve all 75 entries. |
| [docs/SCIENTIFIC_REFERENCE_POLICY.md](../../docs/SCIENTIFIC_REFERENCE_POLICY.md) | 161 | [Reviewed unchanged](#research-versus-product-governance--2026-09-26): actual external theorem dependencies versus direct local proofs; structural checker is not semantic qualification of every reference. |
| [docs/SYSTEM_OVERVIEW.md](../../docs/SYSTEM_OVERVIEW.md) | 240 | Corrected here: actual untrusted method reuse; remove duplicated pilot chronology. |
| [docs/THEORY_AND_REALIZATION_CONTRACTS.md](../../docs/THEORY_AND_REALIZATION_CONTRACTS.md) | 880 | [Reconciled](#scientific-and-release-doctrine--2026-09-26): block invertibility, genuine-multiplicity gauge scope and current versus proposed contracts. |
| [docs/VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md](../../docs/VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md) | 722 | [Assurance reconciliation](#scientific-assurance-guidance--2026-09-26): preserve stricter profiles and separate certificate checking, differential qualification and stored-evidence reopening. |
| [docs/WRITE_PROTOCOL_AND_INTEGRITY.md](../../docs/WRITE_PROTOCOL_AND_INTEGRITY.md) | 544 | [Reconciled](#core-vocabulary-and-write-boundaries--2026-09-26): actual immutable research evidence and byte contracts are distinct from the unselected future writer protocol. |
| [docs/decisions/README.md](../../docs/decisions/README.md) | 106 | [Historical/current authority corrected](#historical-navigation-and-method-authority--2026-09-27): preserve all 58 ADR links and original records; remove the competing implementation/test/release queue. |

### Scientific designs

| Document | Baseline lines | Disposition / review focus |
| --- | ---: | --- |
| [docs/design/agent-harness.md](../../docs/design/agent-harness.md) | 84 | Corrected here: current matrix/method research and distinct role boundaries. |
| [docs/design/agentic-theory-control-and-proposal-experiments.md](../../docs/design/agentic-theory-control-and-proposal-experiments.md) | 500 | [Reconciled](#complete-composition-and-proposal-accounting): complete NF/NFR and unresolved identity accounting, external-comparison firewall, closed calibrations; no new model allocation or grant. |
| [docs/design/anyonwiki-sl2-source-blind-product-projection-and-comparison.md](../../docs/design/anyonwiki-sl2-source-blind-product-projection-and-comparison.md) | 212 | [Reconciled](#external-comparison-and-benchmark-scope--2026-09-26): direct complete scalar projection and actual two-path fibre/comparison replace retired causal-package prerequisites; independent assurance is proposition-specific. |
| [docs/design/categorical-refinement-profiles.md](../../docs/design/categorical-refinement-profiles.md) | 524 | [Current-owner reconciliation](#classification-refinement-and-storage-boundaries) separates retained predicates/scalar completeness from retired adapters and open matrix/product scope; Python prepares canonical N for the native refinement kernel. No new theorem claim. |
| [docs/design/category-proposal-input.md](../../docs/design/category-proposal-input.md) | 676 | [Reconciled](#public-category-and-module-guidance--2026-09-26): complete NF/NFR, matrix/basis data, explicit units and actual unified result versus proof-only receiving; physical predicates retain their previously qualified scope. |
| [docs/design/characterization-and-construction-lineage.md](../../docs/design/characterization-and-construction-lineage.md) | 189 | [Reconciled](#structured-research-and-lineage-instructions--2026-09-26): current result/consumer boundaries replace obsolete current-DAG and registry chronology; separately selected product-migration duties remain. |
| [docs/design/classifier-and-registry.md](../../docs/design/classifier-and-registry.md) | 110 | [Reconciled](#classification-refinement-and-storage-boundaries) against complete matrix validity, narrower scalar classification and current exact owners; no compulsory registry or generic-classification claim. |
| [docs/design/equivalence-v2-candidate-pair-decision.md](../../docs/design/equivalence-v2-candidate-pair-decision.md) | 456 | [Reconciled](#matrix-and-witness-contracts--2026-09-26): current scoped pair use, partial outcomes, deadline and shared/independent proof components; no global rule release. |
| [docs/design/external-database-scientific-benchmark-completeness.md](../../docs/design/external-database-scientific-benchmark-completeness.md) | 245 | [Reconciled](#external-comparison-and-benchmark-scope--2026-09-26): retain complete-union acceptance separately from M3; scoped exact proofs remain useful before product release. |
| [docs/design/external-source-snapshot-authentication-and-provenance-firewall.md](../../docs/design/external-source-snapshot-authentication-and-provenance-firewall.md) | 169 | [Reconciled](#external-comparison-and-benchmark-scope--2026-09-26): snapshot authentication protects source bytes, not today's implementation; source-informed research and blind comparison have distinct access. |
| [docs/design/first-round-numerical-protocol.md](../../docs/design/first-round-numerical-protocol.md) | 2467 | Co-review actual numerical release data, accuracy, coverage and decision scope with numerical owner. |
| [docs/design/kb-schema-and-implementation.md](../../docs/design/kb-schema-and-implementation.md) | 313 | [Reconciled](#classification-refinement-and-storage-boundaries): current research retention is separate from historical encoding and future product requirements; retired DAG/assembly protocols are not pending cuts. |
| [docs/design/lattice-contract-consumer-requirements.md](../../docs/design/lattice-contract-consumer-requirements.md) | 657 | [Theory-facing scope reconciled](#category-consumer-inventory--2026-09-27): complete matrix NF/NFR and physical-claim separation replace pointed-only starting-state guidance; retire the duplicated old fork-gap queue. Numerical method/physical semantics retain owner co-review. |
| [docs/design/lattice-model-authoring-template.md](../../docs/design/lattice-model-authoring-template.md) | 102 | [Category/physical-input separation reviewed unchanged](#theory-to-physical-research-boundary--2026-09-29); detailed operator/solver semantics still require owner review. |
| [docs/design/lattice-model-contract-draft.md](../../docs/design/lattice-model-contract-draft.md) | 493 | [Theory boundary clarified](#theory-to-physical-research-boundary--2026-09-29): complete category input is distinct from applicable physical predictions. Detailed model semantics remain with its owner. |
| [docs/design/lattice-model-v2-release.md](../../docs/design/lattice-model-v2-release.md) | 191 | [Theory boundary reviewed unchanged](#theory-to-physical-research-boundary--2026-09-29); broader entrypoint, numerical and qualification claims still require owner review. |
| [docs/design/lattice-proposer.md](../../docs/design/lattice-proposer.md) | 1035 | [Category-input and research-entry sections reviewed unchanged](#theory-to-physical-research-boundary--2026-09-29); full-chain workflow and numerical research co-review remain separate. |
| [docs/design/majorana-reference-counts.md](../../docs/design/majorana-reference-counts.md) | 132 | Check maintained mathematical convention/reference controls with physical consumers. |
| [docs/design/multiplicity.md](../../docs/design/multiplicity.md) | 558 | [Reconciled](#matrix-and-witness-contracts--2026-09-26): current complete matrix research versus future exhaustive windows, numerical recognition versus exact proof. |
| [docs/design/numerical-input.md](../../docs/design/numerical-input.md) | 1123 | [Theory/physical-input separation reviewed unchanged](#theory-to-physical-research-boundary--2026-09-29); numerical resources, lifetime and result meaning need owner co-review. No uncommitted policy is adopted. |
| [docs/design/realization-protocol.md](../../docs/design/realization-protocol.md) | 1228 | [Theory handoff requirements reconciled](#theory-to-physical-research-boundary--2026-09-29): optional interpretation, current retained/proof-only entry and actual resource readers. Broader physical propositions/workflow semantics remain open. |
| [docs/design/replayable-witnesses.md](../../docs/design/replayable-witnesses.md) | 399 | [Reconciled](#matrix-and-witness-contracts--2026-09-26): actual exact replay and shared proposition compiler, preserving all mathematical obligations. |
| [docs/design/ring-enumerator.md](../../docs/design/ring-enumerator.md) | 143 | [Reviewed](#bounded-enumeration-instructions--2026-09-26): finite denominator, current Python/native owners, whole-subtree recovery and completed-read boundary. |
| [docs/design/ring-pipeline.md](../../docs/design/ring-pipeline.md) | 286 | [Reviewed](#bounded-enumeration-instructions--2026-09-26): scalar completion/coverage stays distinct from matrix witness research; unresolved identity does not prevent positive retention. |
| [docs/design/single-construction-retention-review.md](../../docs/design/single-construction-retention-review.md) | 137 | [Reviewed](#structured-research-and-lineage-instructions--2026-09-26): current direct complete-result chain, recorded mathematical method inputs and actual receiving cutoff remain distinct. |
| [docs/design/symbolic-study.md](../../docs/design/symbolic-study.md) | 226 | [Reviewed unchanged](#operator-and-symbolic-tool-instructions--2026-10-01): existing confined calculations, finite algebra and original research reads retain their scopes; no second CAS or category verifier. This does not requalify historical methods or prove research utility. |
| [docs/design/symmetry-native-proposal-lane.md](../../docs/design/symmetry-native-proposal-lane.md) | 326 | [Reconciled](#structured-research-and-lineage-instructions--2026-09-26): complete validity, construction coverage, identity and discovery have claim-specific requirements; revisions can occur between executions in one research run. |
| [docs/design/theory-development-execution-plan.md](../../docs/design/theory-development-execution-plan.md) | 690 | The successor removes the competing queue and distinguishes locally completed responsibility replacements from connected receiving, remaining joint scale decisions and final release qualification. Primary N is implemented, not another pending scalar micro-optimization list. |

### Runtime instructions

| Document | Baseline lines | Disposition / review focus |
| --- | ---: | --- |
| [.agents/skills/deepseek-harness/SKILL.md](../../.agents/skills/deepseek-harness/SKILL.md) | 205 | [Independent complete-input route reconciled](#independent-category-product-instructions--2026-10-04); earlier method authority and actual host routing remain scoped. Broader numerical claims still need their owner review. |
| [.agents/skills/deepseek-harness/references/architecture.md](../../.agents/skills/deepseek-harness/references/architecture.md) | 125 | [Reconciled](#pinned-host-reference-contraction--2026-09-27): actual project chain versus optional upstream services; detailed APIs route to their pinned owner. |
| [.agents/skills/deepseek-harness/references/cli-profiles-config.md](../../.agents/skills/deepseek-harness/references/cli-profiles-config.md) | 116 | [Reconciled](#pinned-host-reference-contraction--2026-09-27): installed CLI version/help and project launch/configuration boundaries; no provider or permission change. |
| [.agents/skills/deepseek-harness/references/extension-points.md](../../.agents/skills/deepseek-harness/references/extension-points.md) | 142 | [Boundary corrected](#upstream-capabilities-versus-project-integration--2026-09-27): upstream options are not enabled project tools; remove nonexistent MCP command. |
| [.agents/skills/deepseek-harness/references/plugin-authoring.md](../../.agents/skills/deepseek-harness/references/plugin-authoring.md) | 125 | [Current-source routing](#upstream-capabilities-versus-project-integration--2026-09-27): replace hypothetical project bundle/policy with actual owners; generic upstream mechanisms are not newly runtime-qualified. |
| [.agents/skills/deepseek-harness/references/python-sdk.md](../../.agents/skills/deepseek-harness/references/python-sdk.md) | 100 | [Reconciled](#pinned-host-reference-contraction--2026-09-27): optional upstream client, not a second current project runner; pinned API/lifecycle checked. |
| [.agents/skills/program-extension/SKILL.md](../../.agents/skills/program-extension/SKILL.md) | 53 | [Reviewed unchanged](#theory-program-instructions--2026-09-26): finite Z2 x Z4 parameter scope, not arbitrary extensions. |
| [.agents/skills/program-finite-symmetry/SKILL.md](../../.agents/skills/program-finite-symmetry/SKILL.md) | 132 | [Complete validity and optional identity clarified](#independent-category-product-instructions--2026-10-04); advertised families and finite parameter denominator are unchanged. |
| [.agents/skills/program-free-exploration/SKILL.md](../../.agents/skills/program-free-exploration/SKILL.md) | 25 | [Research scope reconciled](#matrix-research-operating-instructions--2026-09-26): report qualified owner results, without self-approval or inferred novelty/release. |
| [.agents/skills/program-gauging/SKILL.md](../../.agents/skills/program-gauging/SKILL.md) | 26 | [Reviewed unchanged](#theory-program-instructions--2026-09-26): original-parent A4-in-S4 zero/power-one operation, not arbitrary gauging. |
| [.agents/skills/program-lattice-proposal/SKILL.md](../../.agents/skills/program-lattice-proposal/SKILL.md) | 294 | [Theory claim-boundary co-review complete, unchanged](#downstream-role-claim-boundaries--2026-10-01): complete NF/NFR, construction metadata, unqualified research and default blind-role separation agree with the public consumers. Detailed model operations and newer integration retain owner qualification. |
| [.agents/skills/program-method-development/SKILL.md](../../.agents/skills/program-method-development/SKILL.md) | 194 | [Reviewed](#theory-program-instructions--2026-09-26): complete matrix inputs, optional proof/arithmetic inputs, typed feedback and authorized untrusted reuse; [assembly follow-through](method-development-loop-2026-09-17.md#assembly-delegates-complete-admission--2026-09-27) assigns completeness to shared intake and preserves explicit unit entries for verification. |
| [.agents/skills/program-numerical-study/SKILL.md](../../.agents/skills/program-numerical-study/SKILL.md) | 686 | Co-review current blind numerical research, study controls and permitted inputs. |
| [.agents/skills/program-operator/SKILL.md](../../.agents/skills/program-operator/SKILL.md) | 65 | [Reviewed/corrected](#operator-and-symbolic-tool-instructions--2026-10-01): document the supplied matrix interpretation/witness/deadline options, confined file selection and unchanged approval/role boundaries. No live dispatch qualification is claimed. |
| [.agents/skills/program-orbifold/SKILL.md](../../.agents/skills/program-orbifold/SKILL.md) | 23 | [Reviewed unchanged](#theory-program-instructions--2026-09-26): explicitly unsupported entry, not a new release requirement. |
| [.agents/skills/program-proposal-check/SKILL.md](../../.agents/skills/program-proposal-check/SKILL.md) | 96 | [Theory claim-boundary co-review complete, unchanged](#downstream-role-claim-boundaries--2026-10-01): separate context, bound source and a passed control do not qualify a checker or refute its candidate. Physical-action algorithms remain separately qualified. |
| [.agents/skills/program-rings/SKILL.md](../../.agents/skills/program-rings/SKILL.md) | 23 | [Reviewed unchanged](#theory-program-instructions--2026-09-26): unsupported worker entry does not claim the separate bounded solver is absent. |
| [.agents/skills/program-stacking/SKILL.md](../../.agents/skills/program-stacking/SKILL.md) | 104 | [Reviewed unchanged](#theory-program-instructions--2026-09-26): explicit matrix/NF products and full subcategories preserve profile and original parent data. |
| [.agents/skills/program-symmetry/SKILL.md](../../.agents/skills/program-symmetry/SKILL.md) | 27 | [Reviewed unchanged](#theory-program-instructions--2026-09-26): shared A1/fixed SO(5)2 inputs, not a general root-data constructor. |
| [.agents/skills/program-target-comparison/SKILL.md](../../.agents/skills/program-target-comparison/SKILL.md) | 93 | [Theory claim-boundary co-review complete, unchanged](#downstream-role-claim-boundaries--2026-10-01): conditional predictions, unresolved correspondence, finite observations and alternative hypotheses retain distinct meanings. Numerical producer accuracy and later F-R2 integration remain separate. |
| [.claude/skills/refutation-dossier/SKILL.md](../../.claude/skills/refutation-dossier/SKILL.md) | 79 | [Repaired](#stale-runtime-instruction-repaired): current source-native and exact proof owners, no restored dossier protocol or inferred external-error authority. |
| [.claude/skills/ring-campaign/SKILL.md](../../.claude/skills/ring-campaign/SKILL.md) | 37 | [Reviewed unchanged](#bounded-enumeration-instructions--2026-09-26): existing 32-GB/time-first, denominator, typed-failure and conservative recovery instructions agree. |
| [.claude/skills/witness-replay/SKILL.md](../../.claude/skills/witness-replay/SKILL.md) | 34 | [Corrected with the old sweep's retirement](p1r-release-target-review-2026-09-21.md#standalone-witness-sweep-retirement--2026-09-27): current C8/native callers, implemented trace-form counting, complete denominators and no automatic independence upgrade. |

### Host guides

| Document | Baseline lines | Disposition / review focus |
| --- | ---: | --- |
| [integrations/dsh/README.md](../../integrations/dsh/README.md) | 326 | [Host/theory accounting reviewed unchanged](#host-accounting-and-theory-feedback-boundary--2026-09-29): absent accounting is not failure, and qualified proof authority remains separate. Other roles retain owner co-review. |
| [integrations/dsh/docs/DEVELOPER_GUIDE.md](../../integrations/dsh/docs/DEVELOPER_GUIDE.md) | 470 | [Independent execution/product instructions corrected](#independent-category-product-instructions--2026-10-04): mathematical operations versus structured dispatch, complete-data path, proof/identity separation and actual typed outcomes. Existing grant/accounting/deadline boundaries remain. |
| [integrations/dsh/docs/OPERATOR_GUIDE.md](../../integrations/dsh/docs/OPERATOR_GUIDE.md) | 385 | [Current proof roots, optional identity and original archives reconciled](#independent-category-product-instructions--2026-10-04); supplied-witness options retain their prior scope. Remaining other-role operations need owner co-review. |
| [integrations/dsh/docs/PRD.md](../../integrations/dsh/docs/PRD.md) | 417 | [Actual complete-input/product path reconciled](#independent-category-product-instructions--2026-10-04), with host-independent mathematical use and no mandatory tool per function. Preserve historical phases, actual host checks and prior retirement of source locks. Other-role semantics remain open. |
| [integrations/dsh/docs/TROUBLESHOOTING.md](../../integrations/dsh/docs/TROUBLESHOOTING.md) | 214 | [Nullable source observation corrected](#host-accounting-and-theory-feedback-boundary--2026-09-29): a missing Git observation is not a current startup refusal or permission to infer immutability. Actual profile/accounting checks remain. |

### Module guides

| Document | Baseline lines | Disposition / review focus |
| --- | ---: | --- |
| [kb/README.md](../../kb/README.md) | 83 | [Reconciled](#public-category-and-module-guidance--2026-09-26): preserve historical scientific evidence, use scoped one-time packaging conversion only for an actual consumer, not permanent old-format readers. |
| [proposals/README.md](../../proposals/README.md) | 46 | [Reconciled](#public-category-and-module-guidance--2026-09-26): frozen proposal provenance and earlier distinct-identity yield are not current complete NF/NFR validity or publication requirements. |
| [prototype/README.md](../../prototype/README.md) | 202 | [Reconciled](#public-category-and-module-guidance--2026-09-26): current research inputs, scoped complete-proof use and mathematical/consumer qualification; Python N ownership applies to native identity/refinement calls. |
| [prototype/jl/README.md](../../prototype/jl/README.md) | 172 | [Reconciled](#public-category-and-module-guidance--2026-09-26): selected native mathematics and independent checks remain; the internal identity/refinement driver consumes the Python N context through the public operation. |
| [prototype/lean/README.md](../../prototype/lean/README.md) | 80 | [Follow-through correction](#source-only-theory-setup-and-formal-run-lifecycle--2026-09-27): current based-ring owner, all three kernels, fresh-output commands and scoped check/cleanup semantics; no fresh Lean qualification. |
| [rings/README.md](../../rings/README.md) | 50 | [Corrected](#bounded-enumeration-instructions--2026-09-26): replace retired writer/CLI references and lossless-resume claim with the maintained read-only canon boundary. |
| [schema/README.md](../../schema/README.md) | 78 | [Reviewed/corrected](#core-vocabulary-and-write-boundaries--2026-09-26): current exact category owners replace retired flat/KB compatibility instructions; exploratory schemas stay nonauthoritative. |
| [sources/README.md](../../sources/README.md) | 192 | [Reviewed](#external-comparison-and-benchmark-scope--2026-09-26): current source-only claims, retained commands and targeted FP scope; five CLI help checks pass without capture or full-source replay. |
| [symmetry/README.md](../../symmetry/README.md) | 26 | [Corrected](#structured-research-and-lineage-instructions--2026-09-26): implementation changes alone do not require successor DBs or invalidate completed evidence. |
| [tasks/README.md](../../tasks/README.md) | 73 | [Reviewed, unchanged](#public-category-and-module-guidance--2026-09-26): operational ledger/checkpoint, current CLI and scoped task dispositions agree; no independent scientific authority. |

### Maintained examples

| Document | Baseline lines | Disposition / review focus |
| --- | ---: | --- |
| [docs/design/examples/binary-cell-model.md](../../docs/design/examples/binary-cell-model.md) | 47 | Historical candidate-format view retained; see the subsequent generated-view disposition below. |
| [docs/design/examples/cyclic-double-proposal-review.md](../../docs/design/examples/cyclic-double-proposal-review.md) | 211 | [Corrected](#category-to-research-example-guidance--2026-09-29): current pointed constructor and actual proposer tools; calibration does not prove a general mechanism or phase. |
| [docs/design/examples/edge-qubit-family.md](../../docs/design/examples/edge-qubit-family.md) | 122 | Check physical family/convention example against the authoring and numerical consumers. |
| [docs/design/examples/first-open-lattice-proposal-task.md](../../docs/design/examples/first-open-lattice-proposal-task.md) | 219 | [Corrected](#category-to-research-example-guidance--2026-09-29): historical pilot bindings remain explicit; current tools, retained interpretation owner and category-reference submission replace obsolete instructions. |
| [docs/design/examples/honeycomb-fermion-conversion.md](../../docs/design/examples/honeycomb-fermion-conversion.md) | 719 | Preserve exact physical conversion assumptions and evidence scope. |
| [docs/design/examples/honeycomb-lattice-model.md](../../docs/design/examples/honeycomb-lattice-model.md) | 65 | Historical candidate-format view retained; see the subsequent generated-view disposition below. |
| [docs/design/examples/local-action-boundary-cases.md](../../docs/design/examples/local-action-boundary-cases.md) | 197 | Check maintained physical/action boundary controls against current interpreter. |
| [docs/design/examples/operator-algebra-research-guide.md](../../docs/design/examples/operator-algebra-research-guide.md) | 113 | [Reviewed](#category-to-research-example-guidance--2026-09-29): finite exact scope, spans, parity and budgets agree with the kernel; link the existing adapters, no new symbolic framework. |
| [docs/design/examples/pointed-target-study.md](../../docs/design/examples/pointed-target-study.md) | 113 | [Reviewed, unchanged](#category-to-research-example-guidance--2026-09-29): bounded target/center relation and unexecuted numerical requests remain explicit; original generated view and inputs preserved. |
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

### Scientific and architecture review of the current chain

The 2026-09-25 pass reviews theory baseline `de0b46a2`, its public consumers
and the shared full-chain/numerical contracts. Read-only remote inspection
still finds main at `254cad54`. It does not include every unmerged peer head,
reprove every historical result, qualify numerical implementations, or finish
the semantic review of all 120 active documents. This is the first bounded
pass of the continuing `T-SCI-ARCH-REVIEW` responsibility, not a blanket
scientific approval.

**Findings and corrections.**

1. The contributed DSH catalogue was being treated as a disjoint scientific
   taxonomy and release checklist. Original design `5779e2215` called
   condensation/local modules “gauging” and described “orbifold” as crossed
   extension followed by equivariantization. Task `T-DSH-P3` was added in
   `44d7d42f4`; the orbifold manifest originated in `77845e45a`. Its existence
   is not evidence of a distinct missing operation after the current gauging
   correction. The historical [MVP E2E](dsh-mvp-e2e-2026-09-06.md) tested
   several entries returning `unsupported`; that is legitimate engineering
   evidence, not qualification of their proposed mathematics. This does not
   erase the contribution or imply that no review occurred.
2. Our later release-order review inherited that catalogue assumption and
   prematurely posed an independent-orbifold release choice. The preceding
   section records that then-current question; this review corrects its
   premise. First determine a distinct mathematical input/output and actual
   consumer need. Do not implement a wrapper to fill a menu slot. The current
   pointed `extension` and original-gauge D(A4) `gauging` do not compose as
   advertised. `T-DSH-P3` stays open for scope reconciliation and genuine
   unfinished work; neither general gauging nor task closure is asserted.
3. Several top-level diagrams could make completion and identity appear
   mandatory before retaining any positive result. Actual complete-data
   intake skips missing-data solving, and the evidence owner retains a
   complete positive proof even when identity fails or is outside scope.
   The router, README, architecture and search/roadmap diagrams now state
   those boundaries. Unknown identity permits no distinctness or novelty
   claim. No acceptance implementation needed changing for this finding.
4. Whole P1-R remains materially incomplete: the physical census is still
   **455 files /213,860 lines**, including tests, against the unchanged
   **300 /120,000** ceilings. A qualified whole-responsibility replacement
   plan does not yet cover the **155-file /93,860-line** gap. Catalogue or
   prose cleanup cannot close it; lifecycle labels, file moves and removing
   independent scientific controls are not substitutes for contraction.

**Catalogue versus actual execution.** The current manifests and bound verbs
were inspected, not treated as authority merely because they validate against
their registry schema.

| Entry | Actual bounded role | Unsupported inference |
| --- | --- | --- |
| `rings` | DSH proposal binding returns `unsupported` | Bounded enumeration is absent elsewhere in the repository |
| `symmetry` | A1 levels 1–4 and fixed SO(5)2 through existing finite-symmetry verbs | The full symmetry lane is only these five choices |
| `finite-symmetry` | Selected pointed, TY, dihedral, quantum-group, double and S4 constructions | Exhaustive family classification or a generic constructor |
| `gauging` | Original-parent D(A4), selected twists and explicit section give complete rank-21/multiplicity-two data | Arbitrary actions, cocycles or gauges are accepted |
| `extension` | The declared 64-point braided Z2 x Z4 parameter stratum | A general G-crossed extension constructor |
| `orbifold` | Unsupported placeholder carrying historical composition wording | A separate mathematics/release obligation is already established |
| `stacking` | Complete scalar/matrix NF/NFR products and full fusion subcategories | A physical symmetry action or SymTFT sandwich construction |
| `method-development` | Confined candidate-specific methods emit complete data or untrusted research reports | A fixed-family menu or permission to change trusted acceptance |
| `free-exploration` | Access to existing construction and method programs | A further mathematical construction of its own |

The orbifold manifest/skill still need consumer-coordinated wording and scope
resolution. This pass does not remove or rename public program identifiers.
Static output-profile summaries for stacking and method development also do
not describe every accepted NF/NFR input; no dispatch failure was reproduced.
Use actual parameter/proof types, not catalogue summaries, for acceptance.
The already-received browser correction at `61eedbe2` must not be duplicated
in this worktree while its integration remains separate.

**Implementation boundaries traced.**

| Responsibility | Inspected owner and scientific boundary |
| --- | --- |
| Proposal/intake | `search/candidate.py`, `search/presented.py`: complete coordinates and declared profile; descriptive legacy stratum IDs do not decide acceptance; complete matrix profiles have no global rank ceiling |
| Construction/completion | `completion/finite_symmetry.py`, `completion/contract.py`: selected constructors, distinct query quantifiers, input rejection separate from operational nonresults |
| Exact proof | `verification/closed_object.py`, native `Verify.jl`: full domain/unit/zero accounting and qualified proof routes; ordinary or graded splitting premises are not assumed for arbitrary nonintegral data |
| Identity | `identity/presentation_pair.py`: selected complete-parent comparison and replay; unresolved identity is not invalidity or a global quotient |
| Retention/feedback | `evidence/finite_symmetry.py`, `search/programs/validate.py`: complete positive evidence survives later identity failure; operational failures remain nonresults |
| Public receiving | `realization/category_input.py`: original complete NF/NFR and optional data are read without reconstruction; construction group, invertibles, grading and physical symmetry remain distinct |
| Physical/numerical claims | Shared category-input and session contracts: category coherence alone grants neither unitary/ribbon/modular qualification nor a lattice realization; implementation review belongs to the respective owner |

The native splitting route checks its algebraic premises, complete bases and
F-tree coordinates; unsuitable auxiliary evidence falls back to the generic
route rather than accepting a family label. R coherence is a separate
obligation. Source inspection here is not a fresh independent mathematical
qualification of those algorithms. Existing full and adverse evidence stays
with the corresponding scientific reports.

The code census also identifies the scale of the architecture task:

| Physical source region, including its controls | Files | Lines |
| --- | ---: | ---: |
| Theory stage packages | 107 | 49,214 |
| Flat scientific/reference sources | 80 | 31,195 |
| Native mathematics and controls | 102 | 59,165 |
| DSH integration | 22 | 4,661 |
| Full-chain/numerical realization | 96 | 57,202 |
| Other operations/shared source | 48 | 12,423 |
| Total | 455 | 213,860 |

These are ownership-review regions, not deletion quotas. Large completion,
witness, verification, equivalence and refinement owners retain distinct
mathematics. For example, scalar refinement loading the whole solver for its
character-system operation is a candidate dependency reduction, not an
already-qualified deletion. Review the complete consumer, independent
controls and cost before replacing it. `MatrixEquivalence` already shed its
solver dependency; do not count that previous cut again.

**Validation and next order.** Forty selected Python tests pass in 2.977 s:
complete-data intake, no global matrix-rank ceiling, actual program choices,
unsupported/operational outcomes, method coordinate/advertisement controls,
group/physical distinctions and positive-proof retention through identity
failure. The log is `WORK/theory-science-architecture-audit.d15eAofj/focused.log`;
actual source is recoverable at the baseline above. No source checkout or
scientific DB was copied. Lifecycle coverage passes for all 455 sources
(`281 claim-scoped /1 historical /173 live-core`), and all 73 registered
reference bindings pass. Binding checks do not prove the cited theorems.
No full G0/G1 gate, new native campaign, model run or peer implementation
qualification is claimed.

Continue in this order: resolve the concrete catalogue/consumer semantics;
advance high-rank/genuine-multiplicity mathematics through the existing
research path; replace demonstrated redundant whole responsibilities alongside
that science; measure complete predicates and cost in the same work unit;
obtain affected-owner receiving; review the combined release head. The
optional Haagerup lead remains optional, not a newly imposed release gate.
Full-chain should co-review actual catalogue exposure, retained proof types
and any later identifier change. Numerical co-review concerns the shared
physical-interpretation boundary, not a theory takeover of numerical code.

The continuing review rule lives in
[Project continuity](../../PROJECT_CONTINUITY.md#periodic-scientific-focus-review)
and the existing roadmap/ledger. Each substantial capability, external-design
receiving, whole-consumer replacement or release boundary selects a finite
review scope and records evidence, findings and next actions. A completed
review can close without exhausting future research; no audit daemon, new
registry, per-edit approval or repeated blanket test gate is introduced.

### Complete composition and proposal accounting

The follow-through over `8511304e` reads the complete search and agentic-control
designs against the actual Deligne, subcategory, presented-data and retained
evidence owners. Complete matrix N/F and N/F/R composition was underdescribed
as scalar braided only. The product constructor supports both profiles; its
older family-parameter interface is narrower, while other complete products
enter through presented data. Subcategory parameters require profile-matched
complete parents and preserve every matrix index, even for multiplicity-one
children. They do not silently discard R. These distinctions are now explicit.

Proposal accounting no longer requires braided data or resolved identity for
every complete positive result. An authenticated external comparison may
establish a narrower source-datum/invariant relation while category identity
remains unresolved; this does not relax the frozen source-blind proposal
firewall or establish category equivalence/novelty. Closed S1/S2 and structural
studies now route to their evidence instead of occupying a repeated current
execution plan. Producing-source observations and existing heading links remain.

Three existing complete product/restriction/adverse controls pass in **9.284 s**:
full Rep(A4) with unit factors in both orientations and profiles, every selected
matrix subcategory with a direct-index oracle, and malformed/incomplete-parent
rejection. Original inputs remain unchanged. These controls support the stated
construction/contract scope, not a new coherence proof or model observation.
All 369 selected local links, 73 registered reference bindings, source-lifecycle,
ledger and privacy checks pass; reference bindings are not theorem proofs.
The broader active-document pass, mathematical-reference qualification and
whole-gap executable replacement plan remain open; prose contraction is not
an executable P1-R reduction.

### Research instructions and complete matrix input

Source `6cabe329` corrects three active category-proposer skills and the existing
method-description strings against their actual consumers. Free exploration
uses the served-program catalogue instead of a second, incomplete constructor
list. The bounded symmetry program is not a global lane/rank ceiling. The
method skill routes format details to `describe` and distinguishes its kit's
implicit-unit convention from complete inputs, which may retain admissible
explicit unit coordinates. Such coordinates remain subject to exact verification;
they cannot replace missing nonunit coordinates or certify themselves.

Seventeen focused method/advertisement, worker and complete-input tests pass
(13 in 0.631 s; four in 0.244 s). A separate genuine-multiplicity Rep(A4)
intake control retains four explicit unit entries, including two zeros, and
rejects an equally sized table missing four nonunit entries. Existing native
unit-value controls were inspected, not rerun. All three skill validators and
source-lifecycle/privacy checks pass. No native coherence campaign or model
yield experiment ran. The skills contract by 62 lines in total; executable
size remains 454 files /213,662 lines. This closes the selected instruction
defects, not the 120-document semantic pass, P1-A or physical P1-R.

### Current lane state without repeated experiment chronology

The theory-lane section of `STATUS.md` contracts from 448 to 250 lines.
It preserves all seven lane headings, the complete selected construction and
enumeration denominators, model outcomes, proof/identity/physical distinctions
and open external obligations. Detailed timings, intermediate repairs and
historical receiving now remain in their existing reports. All 30 local links
and the unchanged headings pass a focused check; the diff and privacy check
pass. Full-chain/numerical status is untouched. No scientific datum, execution
path or executable census changes, and the all-active semantic review remains
open. The zero-tool proposal transport retains a distinct declared scientific
input boundary from tool-using DSH; absence of internal imports alone does not
justify retiring that capability.

### Development allocation consistency — 2026-09-26

This documentation/task-only correction is based on `9e8fae9d`. Review of
development history found useful earlier matrix, source-proof and public
consumer deliveries, followed by disproportionate work on optional-case
intermediates and small local optimizations. From Haagerup intake `090c1d89`
through that baseline, 34 of 45 nonmerge commits changed only Markdown/task
records. This is not a time estimate or evidence that externally retained
research programs did no work. The scientific findings remain valid at their
recorded scopes; the correction concerns which task should be done next.

The 120-path active inventory was searched for allocation, continuation,
performance and release instructions, with affected context reviewed. Shared
rules now have one owner in [Project continuity](../../PROJECT_CONTINUITY.md#periodic-scientific-focus-review);
developer entrypoints link to it. Roadmap, status and checkpoint no longer
automatically schedule another Haagerup dependency. Constitution wording now
distinguishes a selected claim's necessary proof from a duty to pursue every
optional question. Two old pipeline diagrams also incorrectly made completion
and resolved identity universal requirements; they now match the existing
complete-input and explicit unknown-identity contracts.

The next bounded unit reconciles existing first-release evidence with actual
missing capability and whole-responsibility outcomes. No new scientific agent,
quota, supervisor, registry or test gate was added. Mathematical acceptance,
runtime grants, source/data and other sessions' implementations are unchanged.
This targeted policy-consistency pass does not complete the broader active-
document semantic review, executable P1-R or P1-A. Independent owner review is
requested through the [existing receiving packet](theory-incremental-receiving-2026-09-24.md#development-allocation-correction--2026-09-26),
not assumed from local documentation checks.

Focused validation passes: 809 inline local links across the 18 changed
Markdown documents; unchanged prior checkpoint evidence and retained backlog;
ledger validation; lifecycle coverage for all 454 executable sources; and
privacy/diff checks across the final documentation/task changes.
No executable source, kernel, schema or mathematical datum changed, so no
native qualification, model campaign or whole scientific gate was rerun.

### Release-scope and entrypoint chain — 2026-09-26

The review on `ab5a9a7b` follows scope -> task selection -> research instructions
-> advertised entrypoints -> receiving, rather than repairing one stale link.
Current-facing P1-A/P1-R and release instructions were searched across the
repository, with relevant context and actual program/consumer sources checked.
Historical reports and decision logs retain their original statements.

The same planning defect appeared in Roadmap, continuity, the execution plan
and checkpoint: wording about preserving all old pre-release obligations could
carry superseded experiments into the new framework release. Those current
owners now distinguish applicable release work, continuing research, separate
product work and superseded duties. The [four-task review](theory-incremental-receiving-2026-09-24.md#first-release-task-scope-reconciliation--2026-09-26)
records the first actual dispositions; it does not close the entire ledger.
The minimal-implementation rule now explicitly requires checking analogous
causes along the affected chain before choosing its simplest whole repair.

The host PRD still treated the original MVP phases as outstanding, required a
retired S1 byte-equality control, listed implemented programs as unsupported,
and confused gauging with condensation. Current requirements now follow actual
program domains and the existing release owner; dated phase evidence stays
historical. The handover's stale pending quotient/comparison status now links
actual receiving instead of repeating a competing chronology. The existing
incremental packet separates the genuinely unreceived groups; no receiving
commit is invented or other-owner implementation changed.

Both prototype guides advertised the deleted `search.metaplectic_test`;
the Python guide also named the deleted constructor and an obsolete Z5 reader
as current. They now point to shared quantum-group and finite-abelian source
owners, distinguish normal-gauge formulas from retired literal Cuntz expansion,
and expose the existing complete scalar/matrix method entrypoint. The operator
guide no longer calls implemented source revision and launch-granted native
research merely planned permission. No predecessor module or compatibility
wrapper is restored.

All 19 selected method-advertisement, coordinate and worker-domain controls
pass in 0.952 s, including the small existing scalar complete path and typed
unavailable-backend control. Documented module resolution/public entrypoints
are checked without launching native construction. These are usability and
contract checks, not a rerun of the full quantum-group suite, a new model
study or an independent qualification of mathematical kernels.

This closes the selected release-guidance/entrypoint slice, not the full
120-document semantic review or executable P1-R. Shared host/development
guidance still needs owner co-review on the actual receiving source. No new
source snapshot, category copy, package, runtime schema or recurring gate is
introduced. Continue with actual engineering-task dispositions and substantive
responsibility contraction, not another generic documentation census.

### Current theory architecture and retained-input chain — 2026-09-26

On `6e9d399c`, the complete architecture document was read against actual
proposal, completion, proof, identity, retention and consumer owners. The
related execution, symmetry and category-input contracts were reviewed as
needed to preserve their mathematical conditions. This is an affected-chain
review, not a new qualification of every theorem or every other session's
implementation.

The same drift appeared at multiple boundaries:

- Architecture still described an `identity.domains` loader and bound global
  domain table. Those owners no longer exist. The actual Python/native
  identity implementations use their explicit mathematical domain constants;
  their independent lattice and orbit checks remain necessary.
- The source-partition description conflated an unimplemented generic
  category classifier with already implemented selected source/worker
  comparison. Current prose names the actual consumer and preserves its
  canonical-source theorem premises and restricted transformation scope.
- Architecture repeated family inventories, case chronology and stage
  ownership. It now maps one complete candidate to its actual entrypoints,
  including optional identity and read-only task delivery. Mathematical
  contracts own full conventions/premises; reports retain measured studies.
- A universal publication sequence did not match actual owners. Finite
  symmetry reopens staging before atomic rename; scalar batches validate their
  complete physical inventory around root-last publication. No additional
  runtime read or common storage framework was added to match the old prose.
- Both the retention and category-input designs still called the implemented
  replacement unreceived. They now cite actual PR #72 receiving/publication
  and the later scoped `95917577` return, without enlarging either acceptance.
  The optional S4 receiving and scalar/matrix construction-input wording are
  corrected by the same rule. The richer standalone cyclic archive remains
  distinct from its complete primary-proof consumer; it is not silently
  declared integrated.

Architecture contracts from **2,363 to 1,189 lines**. The 465-line contiguous
full-chain/numerical owner block retains its original content; top-level
section anchors and owner boundaries remain. Its separate MPS description
still says the method lacks a numerical-study route, despite an earlier
paragraph describing that route. This is a concrete owner co-review item,
not authority for theory to rewrite numerical implementation or infer the
current producer's entire scope. No all-owner architectural approval is claimed.

Six actual advertisement, manifest, unsupported-program, method-entry and
complete-input controls pass in **0.479 s**, including genuine multiplicity
and an uncapped rank-17 complete profile. This does not rerun coherence or
establish a new model-search result. Source lifecycle and affected local-link
checks pass; original scientific data and executable source are unchanged.
No native process, model campaign, source snapshot or category copy was needed.

Self-review: this closes the selected stale architecture/retention-description
unit and improves the usable research entrypoint map. It is **documentation
contraction, not executable savings**, whole P1-A/P1-R closure, or completion
of the 120-document semantic review. Current source remains 454 files /213,669
lines. Another generic census or optional Haagerup dependency has lower
immediate release value than an actual whole-responsibility replacement.
The remaining owner-coordinated implementation plan must establish real
successors and preserved scientific obligations; no savings are assigned to
large exact kernels merely because they are large or claim-scoped.

### Design authority and validation guidance — 2026-09-26

The bounded review on `1548b25d` reads the design baseline, lessons,
contributor/router and repository-governance guides against the actual shell
gate, native hook, harness delegate and current first-release scope. It removes
three obsolete instructions: the retired static gate inventory, an absent
machine-attested harvest-commit path, and indiscriminate milestone testing of
all historical checks. The baseline now distinguishes qualified mathematical
evidence, consumer acceptance, publication and product activation. It no longer
prescribes future canonical registries as a foundation requirement. Future
product designs and actual retained-evidence checks are not removed.

`CLAUDE.md` and `CONTRIBUTING.md` need no change at this scope. The three changed
guides route policy to its existing owners; no executable, new gate, registry,
runtime permission or numerical implementation changes. Native-hook/delegation
controls and shell syntax pass; all **25** local links in those three guides,
all **73** registered scientific-reference bindings, scoped privacy and diff
checks pass. This is not a full scientific gate or all-document approval.
The unit ends here. Further assurance-guide reconciliation and substantive
whole-owner contraction remain separate work, not reasons to expand this edit.

### Scientific assurance guidance — 2026-09-26

The bounded review on `bd9f89e2` compares the two assurance guides with
ADR 0046, the ordinary receipt/reopening owners, the four-fixture based-ring
differential and the independent witness replayer. The credibility table's
blanket SymPy and witness-replay E3 descriptions do not establish independence
of their shared input encoding or equation builders. The guides now require
the actual checked proposition and independent/shared components. The finite
differential's docstring is corrected; its executable checks are unchanged.

Existing stricter profiles retain their requirements. No historical result is
regraded, no exact predicate is removed, and same-implementation reopening is
not called independent mathematics. The proposed formal/product view remains
unreleased; a new checker enables selected reassessment, not automatic promotion
or an all-database campaign. No memory/blocker registry is introduced.

The solver/verifier contract controls, lifecycle check, all **33** local links
in the two guides, scoped privacy and diff checks pass. No native proof, full
gate or all-document semantic qualification ran. Source counts are unchanged
at **454 files /213,788 lines**; the sole executable-source edit is a docstring.
This closes the selected assurance inconsistency, not scientific qualification
of every checker or the whole P1-A/P1-R goal. Next work returns to a concrete
scientific-chain responsibility; another general documentation pass is not
selected ahead of it.

### Core vocabulary and write boundaries — 2026-09-26

After the retained-input consumer unit closed at `86ee4642`, this bounded
review reads `CORE_MODEL`, `WRITE_PROTOCOL_AND_INTEGRITY`, `schema/README`
and `kb/README` in full. The actual reference, receipt, complete-proof/category
retention and untrusted method owners supply the implementation comparison.
The schema registry/examples are inspected as exploratory inputs, not live
acceptance. Related current guides are searched for the same obsolete wording;
this is not a new full semantic review of all 120 documents or numerical code.

Three concrete instruction defects are corrected:

1. The write guide calls the old `kb-entry` transaction stack a running
   mechanism; the schema guide names deleted `db_schema.py` and whole
   ring-result/KB compatibility as current contracts. Actual retained results
   use stage-owned proof/category readers. Historical KB bytes, six
   invalidations, 18 under-review assertions and their future product duties
   remain unchanged; `kb/README` is reviewed unchanged.
2. The core model excludes LLM deliberation from data-path runs. Actual
   proposal and confined method revision are ordinary untrusted research,
   separate from changes to trusted acceptance. Their implementation does not
   depend on the draft's generic claim/run/task-registry vocabulary.
3. The proposed uniform hashing/writer rules lack an explicit mapping to the
   existing, different scientific byte contracts. The guides now preserve
   the current payload reference, receipt and category-result identities
   instead of inviting a new generic envelope or current-version lock.
   Completed reads and conservative attempt resume remain different operations.

The core graph also no longer presents its intended full classification scope
as implemented for every multiplicity. Exact NF/NFR validity, compatible
additional structure, selected identity and physical/product claims remain
distinct. Existing future writer guarantees and draft record definitions are
not activated, implemented or silently cancelled. The documentation map changes
only its write-guide description. No schema, executable or original result
changes in this unit; this is not physical P1-R contraction.

The solver/verifier contract and exact-JSON/identity controls pass. Two actual
method advertisement/static-refusal controls pass in **0.081 s**, showing the
existing complete matrix template and ordinary proposal boundary. The first
invocation selected the wrong test class and failed test discovery; using the
declared `MethodDevelopmentAdvertisementTest` runs both unchanged controls.
Both exploratory JSON schemas validate, and the Fibonacci example passes only
its shape check. All **130** local links/anchors in the four changed guides
resolve. These checks do not prove future writer conformance, rerun large
category mathematics or supply a full development gate.

Self-review: this closes a specific remaining current-instruction gap, not an
alternative implementation project. Whole-owner contraction budgets and actual
receiving of the later theory increments remain open. The source census is
unchanged at **454 /213,895**. Continue toward the approved whole-chain release;
do not infer that more proposed storage infrastructure or a fresh optional
model/category study is required. Shared-document receiving is routed through
the existing incremental packet.

### Theory program instructions — 2026-09-26

On `1de51f91`, the nine category-program skills in the inventory above were
read in full against their manifests, served worker union and actual shared
verbs. The method-policy and operator descriptions were also checked at the
affected input/grant/feedback boundaries. This is a public-interface and
instruction review, not a new theorem audit, model study or claim that every
other active document has been reviewed.

The inspected instructions already expose complete scalar/matrix NF/NFR,
all multiplicity indices and zeros, optional splitting/source/arithmetic
inputs with different premises, launch-owned intake/execution limits, and
readable typed failures. Method feedback reads original negative evidence;
unavailable diagnostics do not become refutations. Complete positive matrix
proofs remain usable with unresolved identity. Authorized method inspection
and reuse carry no validity or inherited permission. No new runtime layer,
method qualification, memory system or direct-data constructor is required
by this review.

Finite-family instructions agree with the shared family owner, rather than
promising arbitrary group/root-data construction. The symmetry and extension
entries select that same owner. Stacking retains explicit matrix/NF inputs
and profile-aware complete children/products; gauging remains the scoped
original-parent operation. Unsupported rings/orbifold worker entries neither
refute categories nor establish a separate constructor release requirement.
The free-exploration worker excludes those stubs and includes the existing
generated-method program.

All nine skills are **reviewed unchanged**. Eighteen existing controls pass
in **0.721 s**: the full `MethodDevelopmentAdvertisementTest` class plus
worker tests for family choices, extension parameters, the five quantum-group
inputs, unsupported programs, paged denominator, free-exploration and manifest
admission. They check real routing/intake and synthetic operational/feedback
boundaries, not large-category coherence. Previous fixed-source method,
matrix and complete-consumer qualification remains the scientific evidence;
no source snapshot, native proof or new model run was needed.

Decision: conclude this instruction unit without an artificial edit or another
entrypoint. No newly demonstrated high-multiplicity framework defect arises
at these inspected boundaries. The remaining complete scientific-contract
review, later actual receiving and sufficient whole-owner contraction plan
remain open. This is documentation-review progress, **not executable
contraction or whole P1-A/P1-R completion**.

## Matrix and witness contracts — 2026-09-26

The three scientific contracts above were read completely and compared with
the current complete-input, pair, replay and witness owners. The finite review
over `e966eba0` corrects three material instruction errors:

- Complete matrix validity and the public partial `compare_matrix` route are
  available for research; their scoped evidence is not waiting for a global
  catalogue rule. Exhaustive product windows keep their additional duties.
- The historical 60-digit Kac--Peterson/Verlinde controls use numerical
  residual/integer-recognition checks, not exact modular/category proofs.
- Witness replay excludes trust in the search engine but shares the equation
  compiler. Exact arithmetic alone is not the entire trust base. The matching
  `Witness.jl` header is corrected without changing executable statements.

The pair guide also records the existing total comparison budget and removes
a duplicated test-owner entry. No mathematical premise, complete denominator,
ruleset identifier, receipt grade or original artifact changes. Eleven method
advertisement/typed-feedback tests and four parent/pair/replay/transport control
groups pass in **0.356 s**; their native transport is controlled, not a new
mathematical qualification. All 73 reference bindings, source lifecycle,
privacy self-tests and diff checks pass. No heavy rerun is justified by prose.

Decision: conclude this document unit. A subsequent dispatch-only reproduction
finds that the shared matrix comparison refuses two candidates from different
programs before reading their proofs. This does not assert validity for the
synthetic dispatch inputs. It selects the next concrete P1-A investigation:
allow already proved same-run method/structured candidates to meet at the
existing pair owner if their original proof/profile joins hold, while retaining
producer-owned fresh validation. Inspect the analogous feedback/reader paths
and qualify a real multiplicity-bearing cross-program consumer. This takes
priority over another general document pass or optional case continuation.

## External comparison and benchmark scope — 2026-09-26

After closing cross-program matrix qualification at `ccd360ca`, read the five
documents named in the inventory above in full and trace the current scalar
projection, complete ring fibre, two-path comparator and source-native intake.
The later numerical documentation head `7afc78d1` records its own finite
qualification; local theory receiving still ends at `6fb80af8`. Neither adds
a whole-repository replacement budget or accepts subsequent theory increments.

The source comparison guide still required a retired causal-family package,
finite coverage, parent/child production history and C7 identity before any
projection, and described a proposed Julia driver as the current primary.
Current `project(specification)` instead consumes complete scalar N/F/R and
performs full coherence and profile checks. The correction names that owner,
its scalar boundary, complete-fibre comparison and the caller's evidence
joins. A shape/flag validator is not a proof or source authentication; the
historical `independent` filename is not independent assurance for the shared
Python predicates. No old package or second acceptance path is restored.

Adjacent guidance now distinguishes source-informed research from source-blind
evaluation, complete verified yield from proved distinct yield, and finite
external assertions from complete-union/product closure. Required source-byte
authentication remains at its existing boundary without current-code locks.
Proposed T0/acceptance envelopes, holdout promotion and whole-union genesis
are not extra M3 implementation tasks. Their selected scientific obligations,
complete denominators, exact conventions, independent assurance and original
evidence remain; a proved local result is not withheld until product release.

Current unchanged executable controls pass:

| Control | Result |
| --- | --- |
| `source_universe_anyonwiki_test.py` | PASS, 0.94 s; occurrence/accounting, source membership, replay and mutations |
| `external_record_native_claim_profile_anyonwiki_test.py` | PASS, 5.27 s; all-channel source semantics and 891 exact value mutations |
| `solver_verifier_exact_modular_datum_comparison_test.py` | PASS, 8.26 s; original positive/nonmatch consumers, complete fibres, 319 polynomials /976 ordered roots and operational failures |
| `completeness_semantics_test.py` | PASS, 5.29 s; complete input, profile and invalid/unavailable distinctions |

Five documented CLI help paths also pass: environment check, source-universe
check, GHY capture/replay, Kac source/derived actions and selected FP comparison.
This checks command availability, not a new source capture, whole-source
validation or native independent theorem rerun. Tests use their bounded
fixtures; no original data, executable source, contract ID or result grade is
changed. The executable census remains **454 /213,954**.

All 73 scientific-reference bindings, 273 inline links/anchors in the changed
documents, lifecycle, twenty privacy self-controls and scoped privacy/diff
checks pass. This is not a full ordinary gate or independent receiving.

Decision: conclude this five-document reconciliation and hand off the shared
guidance delta. Do not turn it into a new campaign or collection framework.
All-active-document completion, subsequent actual receiving and the sufficient
owner-coordinated P1-R plan/execution remain open. The next finite review is
the retained bounded-enumeration instructions and their actual current entry;
it must preserve those scientific duties without restarting closed R4 work.

## Bounded-enumeration instructions — 2026-09-26

Read both ring design contracts, `rings/README.md`, the ring-campaign skill and
the corresponding operator instructions against the current Python/native
entrypoints. The mathematical contracts already distinguish finite N coverage,
generic scalar completion, full matrix witness verification and claim-specific
quotients. They do not require high-rank enumeration before symmetry/method
research. The pipeline now explicitly preserves positive complete results when
identity is unresolved.

The module README still called the removed `category_l0_release.py` and named
the retired native control owner. It also promised lossless resume. Replace
those instructions with `autotqft.search.rings`, reuse the operator guide for
the exact command, and distinguish completed canon reads from conservative
whole-subtree recovery and separately authorized writers. Interrupted subtree
work is not recovered; original completed evidence is not regenerated.

On unchanged executable head `d66f4dc9`, the current `canon-validate` operation
reads all **115 rings /seven ranks** in **0.295 s**, with subprocess creation
and current-source lookup explicitly forbidden. All **nine original JSON files
/183,238 bytes** remain unchanged. Both public ring and bounded-cohort CLI
help paths pass. No native enumeration, R4 completion, writer, large comparison,
full gate or independent receiving was run; no new scientific result follows.

Conclude this bounded obligation. The active-document review, sufficient
whole-owner P1-R plan and later receiving remain unfinished. The next selected
instruction boundary is structured symmetry construction, construction lineage
and retained/public inputs, checked against actual high-multiplicity research
consumers. It is not another model study or a reason to repeat closed proofs.

## Structured research and lineage instructions — 2026-09-26

Read the four documents listed above in full against the current construction,
retention, selected-method-input and public category consumers. Correct three
active instruction defects: implementation changes were described as requiring
successor releases; partial identity was a blanket family-coverage veto; and
the lineage design still described the physical DAG/CR-1 cluster as retained,
although `983573062` removed it. Old prototype chronology is not an instruction
to rebuild that framework. Separately selected migration, exactly-once product
identity, source disposition and admitted-view duties remain explicit.

The revised chain distinguishes full N/F or N/F/R validity, attempted-parameter
accounting, complete construction coverage, selected equivalence and novelty.
Missing R in an N/F-only output and unknown identity are not category failures.
Method revision is allowed between fixed executions within one research run;
experimental code still cannot change trusted acceptance. Retained auxiliary
inputs are available research data, not individually certified by their mere
presence, and fresh outputs receive full checking.

The existing bounded retained-result controls pass in **3.47 s**, covering
construction/proof/identity joins, mutations, single construction and completed
reads. Their patched proof/identity dependencies do not constitute new native
mathematical qualification. Reuse the unchanged executable consumers and the
[prior actual five-root qualification](method-development-loop-2026-09-17.md#retained-mathematical-inputs-reach-method-research--2026-09-26),
including rank-18/multiplicity-17 and rank-17/multiplicity-16 inputs with unknown
identity. No category proof, model trial, DB conversion, full gate or numerical
implementation was repeated or changed for this prose correction.

Conclude this four-document boundary. It removes misleading research and
storage prerequisites, not executable source or outstanding whole-repository
P1-R debt. Later independent receiving and the remaining active-document
review are still open; no new scientific theorem or broader capability is claimed.

## Public category and module guidance — 2026-09-26

Whole-document review of the eight guides above follows the actual complete
result/proof, category exporter, run handoff, task/worker and selected-method
input owners. Correct stale instructions, not the already implemented chain:
explicit admissible unit coordinates are supported; matrix N/F and recorded
basis/metric data are present capabilities, not all future work; every complete
construction keeps its data when identity is unavailable. Their presence still
does not certify metrics, categorical actions or physical interpretation.

The old candidate-specific proof fallback was removed by `f2d684f94` when
unidentified categories gained the ordinary retained-result path. The guide
now describes that single path. After an unexpected post-proof failure, the
saved primary proof remains usable by explicit retained-root selection, without
inventing a missing construction join. No fallback or compatibility code is
restored. Module guidance also removes blanket implementation-to-byte-remint
obligations; actual byte contracts and independent mathematical controls remain.
The historical KB/proposal guides use the same one-current-format and
validity/identity boundaries, without rewriting historical evidence. The task
guide agrees with the committed ledger CLI and remains unchanged.

Validation on the unchanged executable head `b8b75578`: **14 focused tests
pass in 0.373 s**, covering complete scalar/matrix navigation, malformed ledger
input and actual task/worker/source-join consumers. Two additional bounded
identity-failure controls pass in **0.177 s**: unavailable identity preserves
the run's complete category input; an unexpected identity failure leaves the
run unresolved but its complete primary proof reaches an explicit task and
worker. All **23 original run files** remain unchanged, with subprocesses
forbidden during reads. These are fresh small complete-proof controls, not
new high-rank or native qualification. Reuse the preceding unchanged
[five-root high-multiplicity consumer evidence](method-development-loop-2026-09-17.md#retained-mathematical-inputs-reach-method-research--2026-09-26).
The 11 named Python modules and 13 Julia entrypoints/kernel files resolve.
Lean generator/checker source and commands were inspected; Lean was not rerun.
Lifecycle, 73 registered scientific-reference dependencies, 337 local links,
20 privacy self-controls, scoped privacy and diff checks pass.

This closes the selected public-output/module-guidance unit, not all 120 active
documents, independent receiving or whole P1-A/P1-R. No executable change,
new model experiment, DB conversion, numerical modification or full gate.

## Scientific and release doctrine — 2026-09-26

Review all four scientific/release guides against the current stage owners.
Complete N/F or N/F/R remains usable without a proved identity; useful partial
research is not an accepted category. Preserve full predicate coverage,
independent qualification and physical hypotheses, not a mandatory second
claim/registry framework or every historical implementation. A qualified
sufficient reduction checks its premises and full proposition without requiring
materialization and hashing of every unreduced equation. Ordinary source
refactors do not remint completed evidence or trigger automatic revalidation.
Shared physical/numerical distinctions are aligned with the existing contracts;
no numerical implementation or receiving authority changes.

The theory contract contained an actual matrix/scalar distinction error:
braiding isomorphisms require invertible R blocks, not nonzero entries. The
current `Verify.jl` already checks each complete block's exact determinant.
[EGNO, Definition 8.1.1](https://math.mit.edu/~etingof/egnobookfinal.pdf)
supplies the isomorphism requirement. A bounded public read of the original
rank-7/multiplicity-3 affine-local result checks all eight nonunit
genuine-multiplicity R blocks independently over the rationals: each has
determinant -1, while together they contain 24 zero entries. The check takes
0.029 s, forbids subprocesses and preserves all seven original files. This
demonstrates the documentation defect, not a new complete category proof.
The scalar rescaling formula is also explicitly restricted to multiplicity
one; it cannot establish general product-GL quotient coverage. The scalar
pseudo-unitary classification route does not qualify every matrix input.

Three typed-failure controls pass in 0.490 s: exception-chain classification,
stacking backend failure and unreadable retained input. The existing bounded
finite-symmetry evidence controls pass with mocked exact stage dependencies;
they are not a fresh native qualification. Lifecycle and 73 registered
scientific-reference dependencies pass. Reuse unchanged high-multiplicity proof
and actual-consumer qualification rather than launch another large proof or
model experiment for these prose changes.

Conclude this doctrine unit. It changes no executable source, category data,
trust boundary or physical claim, and does not close the whole-repository
refactor or replace independent receiving. Return to an actual scientific
capability or complete source responsibility; remaining other-owner prose
review remains a bounded release obligation, not the default next task.

## Matrix research operating instructions — 2026-09-26

This unit over `d52ece43` reconciles the existing generated-method launch guide,
the category parts of the five DSH guides, free-exploration skill and two source
comments. It changes no executable behavior, schema, exact acceptance or stored
result. INSTALL owns commands/grants; the existing method skill and `describe`
own the research workflow and actual formats. Repeated tool-level recipes are
replaced by those links, not a new guide, launcher or permission mechanism.

Corrected distinctions: missing final accounting is not necessarily a failed
run; web mode writes no such manifest; agent assertions do not inherit authority,
but the delegated exact owners' original complete proofs remain meaningful.
`INPUT_INVALID` or a parameter refusal is not a mathematical counterexample;
only a bound complete `DISPROVED` receipt supports that claim. Complete validity
can survive unknown identity. A heavy flag is not source immutability or a cost
model, and old rank-specific timings do not justify substituting a low-rank
question. The worker hello no longer advertises a removed module hash.

The launch template names the actual union/method entrypoints, optional selected
parent/method inputs, method/literal grants, complete NF/NFR and handoff. The
separate bridge deadline uses the existing startup overlay. An executable probe
caught that a timeout-only overlay replaces the whole config and loses the
interpreter binding; the corrected example retains all four launch bindings.
The real keyless launcher now resolves 7,200,000 ms, preserves a selected
degree-128/512-bit method grant, and disposes its worker. No method execution,
native proof, model call or credentials were needed for that probe.

TypeScript compilation and seven selected existing checks pass (1.65 s;
36 other tests deselected), including the real DSH/worker grant smoke. Four
Python controls pass in 0.076 s: exception typing, launch-owned grants, method
outcome classification and preterminal/invalid-manifest accounting. Existing
complete matrix and original high-multiplicity qualifications remain the
scientific evidence; these interface checks do not repeat or replace them.
Lifecycle, 73 scientific-reference bindings, 20 privacy controls and diff checks
pass. The disposable keyless run is removed; no scientific data or extra DB is
created. Source comments leave the executable census at 454 /213,992.

Conclude this finite operating unit. Remaining active-document semantic review
includes the competing theory execution-plan instructions and other-owner
full-chain/numerical contracts, skills, commands and maintained examples, followed
by combined refinement. The 120-document inventory is not blanket approval.
Actual receiving and the sufficient owner-coordinated whole P1-R replacement
plan remain open. Another optional model/case study or diagnostic optimization
is not justified merely to create activity after the qualified research loop.

## Research versus product governance — 2026-09-26

The next-source check over `56cee706` finds that the theory execution design
was already contracted to 246 lines by the preceding qualified changes,
including `d034c243`. It correctly routes order/acceptance to ROADMAP, preserves
whole-chain P1-R and high-multiplicity work, and treats closed/optional cases as
evidence rather than automatic restarts. No further rewrite is justified.
Only the navigation description calling it a concrete execution sequence changes.
The inventory's 690 lines was a historical baseline, not the current document.

The actual remaining conflict is the 918-line knowledge-governance draft:
although its header says future design, its body applies generic artifact,
claim/event, projection and permanent-archive requirements to all scientific
records and context. The successor separates current complete proof/result
owners and ordinary temporary-material lifecycle from a separately selected
authoritative product. Duplicate generic field/status/query lists now link
their existing Core/Write/Trust owners. It adds no ledger, memory service,
source/version hash lock, runtime adapter, migration or cleanup action.
Permanent registered-product archives and necessary scientific attempt
denominators remain distinct from disposable tests/staging. Original completed
data, exact failure meanings, affected dependencies, contribution attribution,
human rule authority and separate numerical/physical claims remain required.

The resulting document is 513 lines; its entire experimental-connection
section 16 is byte-for-byte unchanged. That section still requires its owning
scientific review; this unit neither implements numerical work nor qualifies
experimental predictions. This is a current design-responsibility contraction,
not executable-source savings, a product-policy release or whole P1-R completion.
Current exact/category consumers are unchanged; no repeat proof/model experiment
is needed for this prose boundary. Actual downstream co-review and the remaining
all-active combined review stay open.

The reference policy and its actual checker agree on 73 declared bindings and
the limits of mechanical enforcement; no new bibliography or claim gate is
introduced. The privacy policy retains a narrow repository profile and separate
future surfaces; the existing self-controls and CI incremental/weekly routing
support that distinction, not a new all-history privacy audit. Local link checks
cover 324 references in the three initial changed documents, and the physics
section preservation is checked directly against the baseline text. No current
scientific source or data is changed. Local receiving is still at `6fb80af8`;
read-only inspection finds no later theory-increment acceptance on that branch.

## Historical navigation and method authority — 2026-09-27

The active ADR index still duplicated implementation, test and release state
from historical decisions. Concrete conflicts on source `e07ab98a` include
the retired registry/DAG framework described as implemented, a Julia-only
exact-stack rule despite qualified Python domains, the retired fixed S1
runner described as retained, and the old presented-scalar/method-version
qualification path described as the current generated-method interface.
These are current-navigation defects, not new defects in those historical
decisions or evidence that the mathematical verifier accepts invalid data.

The index now owns navigation only. It preserves all 58 decision links,
disambiguates the two number-0054 records and keeps all three historical
audit links. Current state, order, architecture and method acceptance point
to their existing owners. Numbered ADRs and original scientific records are
unchanged; no accepted mathematical requirement or product authority is
silently cancelled. Removing this competing status/queue cuts the index from
48,955 to 9,329 characters; this is documentation contraction, not executable
P1-R savings or proof that all current documents are reconciled.

The same obsolete worker-qualified-version premise appears in the general
DSH skill. Its theory paragraph now uses the existing method program skill:
local execution/revision and authorized prior-run reuse operate on untrusted
source, not a certified method. Every new category requires complete exact
verification. The actual manifest, `conclude_method`, `list_methods`,
`read_method` and `apply_method` own those behaviors; no implementation,
permission, schema, method gate or extra skill is added. Other host/numerical
instructions are outside this correction and retain owner co-review.

The fixed active-file inventory is searched for the analogous authority,
retired single-engine and scalar-only claims. The other matches explicitly
describe retirement, deny method certification or concern distinct numerical
qualification; they are not mechanically rewritten. The missing old executor
path in the equivalence design is explicitly dated historical regression
evidence, not a broken current command. Upstream DSH documentation paths in
its reference guides are relative to the pinned external source, not missing
autoTQFT files. These distinctions keep the review from erasing useful history
or changing another owner's implementation.

Focused checks preserve all 58 ADR link titles/targets and every numbered
record, resolve all local file targets in the changed guidance, and preserve
the DSH skill's frontmatter. The skill quick validator passes using an isolated
tool environment; no repository or scientific-environment dependency changes.
The scientific-reference check passes all 73 bindings, lifecycle validation
still reports 454 executable files, and the privacy self-test passes 20 cases.
These checks do not replace semantic review or qualify new mathematics.

The same current-versus-historical distinction applies to the still-open
issues #55, #56 and #29, read on 2026-09-27. Current matrix method interfaces,
bounded readable reports and full cross-attempt L0 comparison already address
their original interface defects at recorded scopes. ROADMAP now links those
owners and qualifications instead of scheduling duplicate implementation.
This read-only disposition does not accept the issue's suggested framework,
guarantee its proposed A2 construction, rerun the historical campaign, close a
remote issue or supply receiving evidence.

## Category consumer inventory — 2026-09-27

The consumer-requirements guide still used its September 4–7 starting state
as current implementation guidance: two initial pointed targets, deferred
DMRG, and an old structural-v1/fork gap table. Current category readers and
the already recorded ED/MPS integration contradict that inventory role.
The guide now owns conditional information requirements and its worked
examples; STATUS and the existing architecture/roadmap retain current
capability, ownership and order. Original source reviews and their
contributors remain attributed through the historical reports, not erased.
The duplicated old gap queue is replaced by those existing owners, while
the actual complete-H, coverage and symmetry requirements remain.

The theory-facing input section now follows `read_category_input` and
`prepare_category_run_task`: full scalar/matrix NF/NFR, original gauge and
zeros, optional recorded group/module/basis information, usable complete
validity with unknown identity, and explicitly uninterpreted research where
allowed. None supplies missing unitary/pivotal/ribbon/physical structure or
an automatic center identification. Group metadata is not a physical action.
This is not a new numerical implementation, admission service or target profile.

Six existing focused controls pass in **0.581 s**: complete ordered matrix
navigation/zeros/unit blocks, actual representation-data/task/worker reading,
absent/malformed optional information, unavailable physical interpretation,
nonpositive inputs and original retained/task reads without a worker or
inference. These are bounded public-contract controls, not fresh high-rank
coherence, numerical-method or thermodynamic qualification. Scientific formulas
and code blocks in the worked guide remain unchanged. Broader numerical/physical
semantic review and combined all-active receiving remain open with their owners.

## Upstream capabilities versus project integration — 2026-09-27

The DSH references retained two runnable-looking examples for the nonexistent
`autotqft_dsh.mcp_server`, plus an MCP policy example. The actual project bundle
uses four native plugins and disables generic base tools; adding an MCP server
to satisfy those examples would recreate a superseded integration. The authoring
guide now points directly to the maintained manifest, patch, tools, worker and
policy, and routes generic packaging to the pinned upstream tutorial. The
extension reference separates upstream availability from project permission.
No plugin, program, permission or numerical implementation changes.

The optional external checkout is not assumed present. The declared upstream
revision's safety and relevant package documentation were read directly; no new
checkout was created. The main skill removes the stale present-tense publication
claim about a newer tag and retains the selected version and reviewed-upgrade
boundary. Historical pin observations remain historical.

The skill validator, 15 local file targets, unchanged frontmatter and the four
actual plugin exports pass focused checks. These establish navigation and the
documented project boundary, not fresh runtime qualification of every upstream
API or completion of other-owner semantic review. No executable-source saving,
new scientific capability or receiving acceptance is claimed.

## Pinned host reference contraction — 2026-09-27

Against `e21fdd25`, the three remaining DSH architecture/CLI/SDK references
and their skill routing now distinguish the actual project launcher, program
worker and scientific owners from available upstream services. The repeated
package/configuration/API manuals route to the pinned source instead of
prescribing another SDK runner, memory layer or permission mechanism. This
removes 195 net prose lines in four guides, not executable source.

The declared upstream revision's architecture, CLI, boot, SDK guide and API
were inspected directly without a new checkout. The configured CLI reports
`0.1.2-rc.1`; its help matches the retained inspection commands. The actual
project launcher, patch and plugin owners support the documented distinction.
Both the DSH and previously changed stacking skill validators pass using an
isolated tool dependency; no scientific-environment dependency changes.
All 24 local targets in the four changed guides exist, fences are balanced,
the skill frontmatter is unchanged, and the privacy self-test passes 20 cases.

This closes these three reference dispositions, not a live SDK qualification,
all-active semantic review, changed mathematical capability or downstream
acceptance. Other roles retain their owner co-review.

### Source-only theory setup and formal run lifecycle — 2026-09-27

The source-only installation review at `26b131c9` reproduces a real entry
failure: sourcing the supplied environment template in a shell without
`PYTHONPATH` leaves documented `python -m autotqft...` commands unable to
import the package. The common template now selects its own checkout's
`prototype` directory. The operating guide explains this setup for new and
existing local configurations; no machine-local configuration is rewritten.
An obsolete current-GAP-version instruction is also corrected to the already
recorded archived-trial/current-Python-constructor boundary.

The optional Lean guide still referenced the deleted flat based-ring checker,
omitted the third generic kernel and advertised a fixture runner that removed
an existing `certs/` directory. The guide now names the actual owner and
distinguishes generic-kernel build, source generation and theorem checking.
The same small runner uses configured Python, selects its own package source,
creates one fresh external temporary directory, removes only its successful
disposable output and retains failed inputs with their path. It refuses a
zero-theorem run. No kernel, generator theorem, original certificate or
completed database changes; no new proof framework or formal release gate.

Qualification is deliberately bounded:

- The actual construction, closed-object proof, retained-result, ring,
  bounded-scalar and worker CLI help entries launch after sourcing the template
  with no inherited package path. No scientific computation is requested.
- Installation controls also test a conflicting inherited package path.
  The selected package is the current checkout, not another worktree.
- All original generator controls retain **9 generated /2 skipped** results.
  Hermetic shell controls use the real generator and a fake Lean executable:
  positive/refutation inputs are forwarded, input failure is skipped,
  configured Python and paths with spaces work, failed exit status and inputs
  survive, later success preserves the failed run, original `certs/` stays
  unchanged, and an empty denominator cannot report success.
- Shell syntax, source lifecycle, ledger, privacy and diff checks pass. There
  is no Lean command on the configured PATH, so this unit **does not
  claim fresh theorem checking** or a full development gate.

The README's full current-state text was reviewed against the maintained stage
owners and release/receiving distinctions and needs no change. This completes
these bounded dispositions, not all-owner installation/command review or
P1-R. Executable controls and the runner add **97 lines**; the current census
is **453 /214,384**, not a contraction. Test-owned temporary files are cleaned
by their contexts; no long task, new frozen checkout, model run, dependency
installation or remote action is introduced.

## Theory continuity and language boundaries — 2026-09-27

The complete 985-line continuity guide at `d5ef401f` was read against the
current first-release scope, actual complete-category/evidence owners and
accepted ADR 0052. Seven theory sections change; all headings and the other
31 sections remain byte-identical, including numerical/full-chain guidance.
This is not independent acceptance of those other owners' semantics.

The corrected instructions no longer equate fast iteration with cheap families:
complete witnesses and candidate-specific mathematical reductions also serve
high-rank/multiplicity research. Bounded enumeration and structured construction
both produce categories. Original proof reopening is separated from fresh
execution and attempt-resume source/runtime bindings; current code must not
invalidate completed DBs. Retirement guidance preserves required mathematics,
trial denominators, original evidence and actual consumers without perpetual
protocol compatibility.

The accepted solver-first migration qualification remains. Its former rationale
that generic solving is *the current bottleneck* is not a universal allocation
rule or a requirement to complete generic solving before independent matrix
research. AGENTS, architecture and roadmap now route to the one fixed-workload
boundary; no verifier migration or weaker qualification is authorized here.

All **295 local links/anchors** in the four affected guides pass, along with
heading/unchanged-section comparison, diff and scoped privacy checks. No
executable, mathematical predicate, scientific artifact, model allocation or
other worktree changes. No runtime suite is rerun for these prose-only edits;
the executable census stays **452 /214,194**. Full active-document semantic
receiving and the sufficient whole-P1-R replacement plan remain open.

## Runtime category handoff guidance — 2026-09-27

Against `5d980c9e`, the complete lattice-proposal, proposal-check,
target-comparison and operator instructions were read for theory-facing
semantics. The first and third change; check-production and operator authority
already preserve their scope and remain unchanged. The lattice design's
NFR-only/scalar-only descriptions are corrected to the existing complete
scalar/matrix NF/NFR input and ordered data views.

Target comparison replaces an unqualified instruction to read the complete
target with scoped data/proof reads, without requesting another coherence
verification. Original complete evidence stays accessible;
claims select needed coordinates, proof scope and physical premises. All
attempted numerical outcomes and required measurement evidence remain in scope.
Proposal guidance distinguishes construction groups, N-derived structures and
physical actions, recorded bases/metrics and byte binding from mathematical
qualification. Missing optional diagnostics supply no structural conclusion.
These statements were checked against the public category reader/data view,
the actual worker and the category-input/realization contracts.

This is instruction alignment, not measured live-agent efficiency, new theory
or numerical capability, complete review of other-owner semantics or receiving.
All 372 local links/anchors in the five changed Markdown files, fences,
unchanged skill frontmatter/other two roles, lifecycle, ledger and 20 privacy
controls pass. No runtime suite is repeated for prose-only changes.
No executable, original result, dependency, runtime allocation or scientific
predicate changes; the executable census remains **450 /213,900**.

## One theory execution and acceptance owner — 2026-09-27

Against `de33a7e9`, review the entire theory-facing roadmap prefix and the
theory-checkpoint/release tail against the current goal, checkpoint, actual
owners and existing evidence. Replace the two overlapping execution tables
with one delivery sequence; capability acceptance stays in the M3 table and
structural acceptance in P1-R. Repeated receiving chronology routes to Status
and the existing packet. The stale task-row instruction for another P0 global
screening becomes affected-claim review, consistent with the closed audit and
existing self-review rule.

All 37 task identifiers and all 29 headings remain. The complete 1,354-line
full-chain/numerical block is byte-identical; it is neither rewritten nor
newly semantically approved. The theory-owned portion contracts from 840 to
577 lines (263 removed), leaving the full roadmap at 1,931 lines. Preserve
high-rank/genuine-multiplicity priority, all seven M3 capability rows, five
P1-R structural conditions, the binding test-inclusive ceilings, actual
receiving, scoped external/enumeration duties, deferred research, original
evidence and separate product authority. No unfinished obligation is closed.

The alternative native-polynomial/module inspection supplies no qualified
whole-responsibility replacement: sparse independent trace replay has a
different assurance and memory role, and the inspected primary consumers
already share required modules. No speculative arithmetic merge, scalar-wrapper
cleanup or expensive qualification follows from that inspection.

All 204 roadmap-local link/anchor targets pass, as do unchanged-section,
heading/task preservation, lifecycle, ledger, diff and 20 privacy controls.
This is current-guidance simplification, not executable contraction or runtime
qualification; executable census remains **450 /213,841**. No scientific
input, predicate, environment, model allocation, other worktree or receiving
state changes. The sufficient whole-P1-R replacement plan, remaining active
documentation and actual later receiving remain open.

## One theory current-state owner — 2026-09-27

Against `97862ccd`, reconcile the entire theory prefix and contraction/nonclaims
tail of `STATUS.md`. Keep current capability, scientific scope and actual
receiving together; remove repeated commit/test chronologies and duplicated
execution rules in favor of their existing reports, roadmap and architecture.
`4d964adc` and later sender deltas remain explicitly unreceived. The campaign's
original contribution, scalar-only delivered presentations, subsequent matrix
interface repair and unresolved identity/novelty remain distinct. The two old
cohort roots' current-format availability gap remains visible.

Rechecking the cited complete costs also corrects a boundary in the prior
summary: the rank-21 quotient takes 407.353 s from proposal through final reads
and 409.10 s for the whole process, not 407.35 s for the whole process. The
rank-11 CG verification/preparation comparison now points directly to the
splitting-basis study that measures it. No measurement or scientific result
is changed.

All 22 headings, seven scientific capability/result tables, the Z5 finite
partition and the nonclaims section remain unchanged. The complete 614-line
full-chain/numerical section is byte-identical; preserving it does not provide
new semantic approval of its current-state assertions. Theory-owned prose
contracts from 677 to 513 lines, and the full file from 1,291 to 1,127 lines.
Current executable counts remain 450 /213,898; this is not physical P1-R
contraction, a new high-rank capability or release acceptance.

The alternative bounded implementation inspection supplies no qualified
replacement: zero-tool proposal and DSH have different information-access
contracts, independent matrix equation generation is assurance rather than
duplicate orchestration, and the scalar-attempt region was already reviewed.
No new adapter, protocol, model run, native gate, source copy or experimental
output follows. Source/other-owner preservation, all 467 local links/anchors in
the three changed documents, lifecycle, ledger, diff and 20 privacy controls
pass; they qualify only this documentation unit. Whole-owner
replacement planning, the remaining active-document/other-owner review and
actual receiving continue as open duties.

## P1-R scope and first-release acceptance clarification — 2026-09-28

The documentation delta above theory `84c6377e` reconciles the existing
120-document active scope for P1-A/P1-R positioning and release instructions.
It is a task clarification, not a new research direction, responsibility
transfer or autonomous-agent deployment. Historical records and prior
scientific evidence remain unchanged.

The current owners now distinguish useful scientific structure from minimum
code: necessary interfaces and abstractions may be added on first use, and
retirement requires an obsolete, duplicate or fully covered responsibility.
An existing example passing without a research interface does not establish
that the interface is unnecessary. Mathematical/performance work may serve a
selected scientific question, concrete tool gap or structural need, not only
an existing production consumer or a predecessor replacement.

The roadmap retains the declared release capabilities, scientific guarantees,
P1-R structural conditions and approved scale constraints. Its existing work
plan must identify finite observed gaps and resolution evidence; it is not an
open-ended search for the smallest architecture. Release evidence must apply
to the candidate source and its actual consumers. Current research practice,
human scientific discussion and high-rank/genuine-multiplicity priority remain.

Affected current guides/designs and checkpoint are updated in place. Runtime
scientific instructions, mathematical domains and permissions are unchanged;
the witness skill only receives a corrected relative documentation link.
Generated examples, historical reports and ADRs are not rewritten to adopt
development task policy. The existing ledger records the final link, reference,
lifecycle, privacy and consistency checks for this documentation unit.

This closes the scoped policy/readiness documentation batch, not the wider
scientific/consumer-semantic review of every active document, independent
receiving, implementation of the remaining P1-R plan or M3 readiness. The
[receiving note](theory-incremental-receiving-2026-09-24.md#p1-r-documentation-clarification--2026-09-28)
identifies the shared-guidance review without requiring new category proofs,
model experiments or numerical studies.

## Research interface and retained-output alignment — 2026-09-28

The bounded review on `5b8ea1e2` follows actual method admission, confined
execution, complete output intake, retained-parent/report selection, feedback
and authorized reuse. It checks the owning method design, runtime method/free-
exploration skills, operating instructions, DSH developer/operator guides and
the actual program descriptions. It is not another whole-repository semantic
approval or a new scientific study.

The implementation already keeps complete candidates, exact proofs and
method accounting with their existing owners. No new execution or retention
defect was identified in this scope. Four presentation discrepancies are
corrected in place:

- The DSH developer guide no longer places all method artifacts in the
  experiment directory: source/helpers and experimental outputs live there,
  while candidate/proof data and ledger accounting use their ordinary owners.
- Missing-coordinate feedback is documented for both scalar and matrix
  inputs, not only scalar inputs.
- Method listing reads each authorized run's ledger once without opening each
  source or replaying verification. It does not promise that the ledger lacks
  historical validation rows.
- Method proposal arguments now describe complete N/F, N/F/R and untrusted
  report outputs, with `max_rank` required only for categories. Method and
  stacking manifests use the existing `complete-N/F-or-N/F/R` category-profile
  value instead of the narrower matrix-N/F/R label. The method's declared
  statement and advertised `limits.output_profiles` still select its exact
  category or report output; no new format, validator or execution path is added.

All **17** affected tests pass in **2.242 s**: fourteen method advertisement/
admission controls, the confined rank-11/max-multiplicity-9 workload report,
index-only inspection/reuse and ordinary algebraic stacking proposal. They
cover incomplete scalar/matrix NF/NFR, report nonauthority, malformed/private/
oversized reports, typed backend failures and no proof replay during reads.
The rank-11 report counts a supplied fusion tensor's workload; it is not
complete category verification or new mathematics. Existing full category
qualifications remain at their recorded sources. No fresh model study,
independent receiving, numerical implementation or completed DB change occurs.
An exact syntax-tree comparison finds no execution change after excluding the
three corrected argument descriptions; the two manifests differ only in their
existing category-profile field. No schema or mathematical predicate changes.

The only added executable lines are two regression assertions, not a claimed
contraction. Close this consistency unit without creating an extra method
archive, compatibility layer or gate. Broader all-owner semantic receiving
and the joint P1-R plan remain open.

## Category-to-research example guidance — 2026-09-29

The theory-side review on `0f76bf99` follows four maintained examples through
`search.pointed_quadratic`, `realization.reference_study`, the lattice research
program and the finite operator kernel. It distinguishes the original pilot's
bindings from reusable instructions. It is not a numerical implementation
review or acceptance by the full-chain owner.

The cyclic-double guide now uses the maintained `Z3_Z3` constructor and no
longer says that a general proposer is absent. The open-proposal brief links
the current pointed-interpretation owner, describes the existing research and
feedback tools, and identifies the prepared category reference instead of
an embedded payload in each current revision. The finite algebra guide
links its actual adapters. None of these tools establishes a microscopic
mechanism, phase or novelty merely by accepting an input. Complete N/F/R,
the additional positive ribbon interpretation, input-versus-center relation,
target-aware proposal and blind numerical input retain their distinct scopes.

All **36** selected controls pass in **8.496 s** (whole process **9.39 s**,
maximum RSS **131,399,680 bytes**, zero swaps): the sixteen operator-algebra
tests, four cyclic-double category-relation tests, twelve target-handoff tests
and four lattice-program controls for reference-only revisions, generated-file
submission, invalid-proposal correction/feedback and role restrictions. These
include wrong R, missing coordinates, nonmodular input, target-dependent solver
input, physical-action corruption and malformed/unsupported algebra controls.
They are not a fresh complete category proof, model trial or numerical study.

The generated pointed study and its original JSON inputs remain unchanged;
its requests still do not claim executed numerical observations. No executable
source, schema, category data, mathematical predicate or other session's
worktree is modified. The fixed implementation receiving candidate remains `2263c376`
with its existing ordinary G0/G1 qualification; prose correction does not
require repeating that gate. The four inventory rows above record this finite
coverage, not semantic approval of every maintained document. Remaining shared
physical/numerical guides require their own owner review. Reuse the closed A2
algebra/local-module/ribbon studies rather than launching the same research
again as a new work unit.

## Host accounting and theory feedback boundary — 2026-09-29

On `24ec344c`, the theory/host-accounting sections of all five maintained DSH
guides were compared with the actual worker, validation, method, policy,
run-surface and schema owners. Four guides need corrections; the README's
corresponding claims already agree. This is a finite semantic slice, not a
fresh qualification of all host or numerical behavior.

The PRD still required worker/program source digests that current code neither
emits nor checks. The installed host configuration-patch comparison **does**
remain in `profileDrift`, together with tool-roster/registry checks. An initial
review hypothesis conflated those two boundaries; reading the full function
and executing its controls resolved it before any implementation change.
The correction does not remove those host checks, reinstate theory-source
locks, or imply that configuration equality certifies immutable scientific
source. Missing Git observations are nullable metadata, not a startup refusal.

The developer's outcome table also still inferred domain refusal from message
text and mapped verifier `UNSUPPORTED` to `unresolved`. Current instructions
now follow `search.programs.validate`: explicit construction-domain and bound
receipt types, the evidence bridge's actual stage, operational-failure
precedence, and separate complete proof/identity claims. The operator view and
identity-budget description match that boundary. Completed method/slot ledger
publication and charged method nonresults are described without claiming
session resume. The documenting schema's obsolete absent-manifest failure and
future-validator wording is replaced; **only its description changes**.
All validation constraints and historical manifest examples are unchanged.

Nine Python controls pass in **0.324 s** (whole process **1.20 s**,
maximum RSS **107,626,496 bytes**, zero swaps). They cover checkout observation,
schema/manifest admission, typed receipt/wording distinctions, unsupported
programs, budget admission, method feedback and complete interrupted/reused
ledger prefixes. The existing host drift/policy selectors pass all **28**
tests in **0.253 s**, including configuration differences, stray/missing tools,
role-skill isolation and charged report experiments. A direct checked-schema
comparison proves annotation-only change; current `hello` lacks source-digest
fields and a manifest with null source observations conforms.

No scientific predicate, executable source, original data, permission, runtime
format or other owner's worktree changes. No fresh category proof, model run,
full host boot or ordinary G0/G1 was needed for this documentation-only unit.
Temporary test roots are scoped by their existing cleanup. Fixed implementation
receiving stays at `2263c376`; full-chain reviews this separate guidance delta
without another constructor/verifier run. Broader physical/numerical semantic
receiving, the joint structural/scale plan and whole M3 closeout remain open.

## Theory-to-physical research boundary — 2026-09-29

On `1ac27377`, the category-facing sections of the seven guides named in the
updated inventory rows were compared with `category_input`, `category_handoff`,
`lattice_task`, the lattice worker and the bounded interpretation consumer.
Three guides need clarification; the corresponding sections of the other
four agree. This is not whole-document mathematical, numerical or workflow
qualification, nor acceptance of another session's uncommitted work.

The realization design still presented explicit physical interpretation as a
research-entry requirement and the external-target adapter as pending. Current
public readers already support retained construction results and original
complete proof archives, without inventing source-blind history or identity.
Exploratory research can retain unresolved interpretation; a required physical
prediction still needs its actual premises. Guidance now names the implemented
category/task resources instead of suggesting another request/manifest layer.
The lattice contract preserves that distinction, and the session agreement no
longer restricts its optional double-braiding nonresult rule to scalar inputs.
No numerical predicate or microscopic interpretation is added.

The first consumer run exposed a stale message-based unsupported fixture.
Following its real execution path also exposed missing actual-stage metadata
for allocation/arithmetic failures. The [bounded repair and qualification](method-development-loop-2026-09-17.md#ordinary-failure-stage-preservation--2026-09-29)
records the failures, source change and passing 35 consumer/worker controls
plus the evidence suite. No scientific rejection was caused by the stage bug;
the affected ordinary failure already remained unresolved. This is a concrete
post-cutoff implementation increment, not documentation-only receiving or
blanket approval of the shared guides.

## Measured-constraint category hypotheses — theory co-review, 2026-09-29

The full-chain worktree based on `64e99a6e` contains an uncommitted
`realization-protocol.md` section, **Category hypotheses from measured
constraints**. This review covers that section together with its existing
physical-assessment/modular-data caveats. It neither receives the dirty
implementation nor approves the whole numerical workflow. No actionable
scientific defect is identified within this bounded design scope.

The proposed use of observations as candidate constraints is consistent with
the existing theory chain, subject to the premises already stated in the draft:

- Cylinder degeneracy depends on boundary conditions; it is not a universal
  bulk-rank measurement. [Wang and Wen](https://arxiv.org/abs/1212.4863v3)
  supply the relevant boundary-dependent construction and examples.
- Exact modular data constrain fusion through Verlinde with the stated
  normalization, vacuum and conjugation conventions. They do not make noisy
  estimates exact. See [Rowell, Stong and Wang, Section 2](https://arxiv.org/abs/0712.1377v4).
  Nor do exact S/T identify every category: the draft's existing
  [Mignard–Schauenburg reference, Lemma 3.1 and Corollary 4.2](https://arxiv.org/abs/1708.02796v2)
  explicitly leaves braided-inequivalent possibilities. This caveat is already
  present; it is not a newly found omission.
- Algebraic fusion/modular systems require their complete equations and
  invertibility conditions; their existence as finite algebraic problems does
  not promise an affordable completion algorithm. See
  [Davidovich, Hagge and Wang, Definitions 4.1–4.2](https://arxiv.org/abs/1305.2229).
  A new positive candidate still needs complete N/F or N/F/R proof and the
  additional structures required by its physical claim.

Five existing controls pass on theory `df0eb29d`: **4.038 s** test time,
**4.97 s** whole process, maximum RSS **147,095,552 bytes**, zero swaps.
They are the `tqft_interpretation_test` controls for all vacuum candidates,
non-self-dual complex Verlinde, operational failure, incompatible metric/near-unit
R, and closed-surface versus finite-lattice degeneracy. They preserve ambiguous
vacua, unknown measurement allowances and original inputs. This checks current
forward interpretation/comparison boundaries, not a new inverse algorithm or
physical realization. This co-review changes no executable source, mathematical
data or test.

**Handoff:** the full-chain owner can use this bounded theoretical assessment
when developing the optional input route. Its actual consumer qualification
must preserve observation uncertainties/branches and original targets, keep
candidate compatibility distinct from identification/realization, and retain
unsupported/unresolved outcomes. Reuse the current proposal, verification and
research records; this review does not justify a separate classifier, universal
F/R solver, new protocol or new M3 prerequisite. Continue to distinguish design
review, implementation delivery and an explicit receiving commit.

## Current theorem consumers and historical reads — 2026-09-29

On `212def7d`, the reference index retained three earlier implementation
descriptions: near-group source proof was called unintegrated, the centralizer
entry described only scalar child construction, and the matrix quotient entry
described only the earlier witness consumer. The maintained owners instead
provide unified closed-object source proof/retention, explicit scalar/matrix
full-subcategory profiles, and scoped matrix pair decisions with checked
positive or negative evidence. The index now names those responsibilities and
links their scientific contracts; a Cuntz source-validation docstring is also
corrected. No mathematical predicate, theorem domain or executable statement
changes. The geometric quotient remains distinct from an executable decision
algorithm; a structural query remains conditional on complete parent validity.

The pinned Evans--Gannon Proposition 1/Corollary 5, EGNO Definition 8.20.1 and
Corollary 8.20.10, and Hagge--Titsworth Theorem 1.5 were checked against these
limited uses. Adjacent active near-group instructions already describe the
complete source/N/F binding and separate R checks. Existing full native
qualification remains evidence; it is not rerun for a prose change.

Fourteen existing Python controls pass in **0.921 s**, covering complete source
orbits/binding, matrix subcategory coordinates/profiles, independent monodromy
and unavailable arithmetic. Three separate pair-parent/contract/replay-boundary
control groups also pass. Eight original near-group readers and three selected
partitions match the prior retained consumer; these include four rank-17/
maximum-multiplicity-16 inputs. The actual historical method reader preserves
three experiments, and the selected partition still has classes of sizes
one and two. All **153 original files /138,466,769 bytes** are unchanged:
**20.09 s**, maximum RSS **487,522,304 bytes**, zero swaps, no backend launch.
The originals and reusable comparison driver remain at the locations recorded
in the [earlier unified-proof qualification](p1r-release-target-review-2026-09-21.md#one-retained-near-group-proof--2026-09-27).

The strict read probe first refused the worker's harmless existing-directory
`mkdir`, then exposed an incorrect audit choice: active-run `feedback` checkpoints
its worker ledger, even though partition derivation itself is read-only. Both
attempts stopped before any write. The successful check uses `read_method` and
`read_matrix_partition`, with Python writes/new directories/mutations and backend
launches prohibited; this is not an OS-sandbox claim. The operator guide now
states that boundary. No production change or new reader is needed, and the
earlier byte-equality result is not upgraded to a no-write-call result.

Scientific-reference bindings, lifecycle, privacy self-controls and scoped
link/diff checks pass. No new evidence archive, frozen checkout or background
worker is retained. This closes the three current-role descriptions and the
historical-read instruction gap, not all-reference scientific qualification,
other-owner semantic acceptance, whole P1-R or M3. Receive these instructions
with their already qualified consumers; do not restart a closed scientific
case or add a native regression campaign merely to qualify the wording.

## Connected research entry and current handoff — 2026-09-29

Review of the connected candidate `667a9f62` found an agent-facing instruction
omission: the method runtime skill still restricted report inputs and supplied
witnesses to the current run, although the shared owner accepts authorized
prior-report selections. It also omitted the now-qualified original-proof
self-map route. The program description, design and operator instructions
already described both capabilities; the free-exploration skill correctly
delegated to the method skill. The maintained-document search found no second
active copy of the incorrect same-run-only restriction.

The method skill now names the existing `{method_root, report_path}` selector,
full recorded path rather than a potentially ambiguous short reference,
and complete self-map witness checks. It preserves authorization, report
nonauthority, fresh category proof, scoped identity and failed-witness
nonresults. This is instruction alignment, not a new execution path, schema,
method archive or compatibility layer.

Twenty existing method advertisement/input controls pass in **2.820 s**,
including prior-report selection and refusal before accounting. The fifteen
DSH profile/skill-mount controls pass, with **0.316 s** reported suite duration.
The optional standalone skill validator could not start because its PyYAML
dependency is absent from the configured and default interpreters; frontmatter is
unchanged and the actual DSH mount controls pass. No dependency was installed
solely for this prose correction. No live model was run and no new literal
wording lock was added. The current
source also reopens original theory reports/comparisons and the complete
published full-chain episode with writes and backend launch refused; the
[current candidate record](theory-incremental-receiving-2026-09-24.md#current-candidate-closeout--2026-09-29)
owns those results and the ordinary integration qualification.

The existing receiving quick start now explicitly selects one current source
and its connected increments. Status drops the duplicate superseded gate
chronology, whose original failures and successes remain in dated records.
The execution plan links this current entry. No full-chain/numerical worktree
was changed or accepted; all-active shared semantic receiving, joint structure
and whole P1-A/P1-R remain open. This closes the bounded instruction/handoff
gap rather than declaring a repository-wide semantic review complete.

## Standalone method parent discovery — 2026-09-29

The next instruction-to-execution review found a missing standalone input
discovery verb, not merely stale wording. The method-only launcher is an
advertised entrypoint, but its permitted result/receipt IDs could only be
listed through stacking/gauging in free exploration. The
[shared-owner repair and actual original-input qualification](method-development-loop-2026-09-17.md#retained-parent-discovery-for-standalone-research--2026-09-29)
close this gap. Runtime method guidance, operator instructions and architecture
now name the direct shared listing and preserve optional-diagnostic/nonresult
scope. Adjacent free-exploration, symmetry and finite-symmetry skills need no
new constructor promise or extra workflow. This finite semantic review does
not close other-owner meanings or all-active documentation acceptance.

## Current theory capability and receiving owner — 2026-09-30

After the completed original rank-18/max-17 rho half-braiding unit at
`5ab58757`, a bounded source/instruction trace found no new defect in the
selected proposal-to-completion-to-verification-to-evidence responsibilities.
This is not blanket architectural or mathematical approval. It did expose a
current-state problem: STATUS still said later method deltas were pending
despite its own fixed-delivery acceptance table. It also called the graded
twisted-double basis increment unreceived. The implementation `c8ce7f298` is
already an ancestor of the independently accepted core `53b17679`; accepting
that code does not independently qualify every subsequent scientific record.

The review compared the actual validation/evidence/retained-input/method owners,
current README, theory architecture/roadmap/execution/handover guidance and
method runtime instructions at their affected sections with the original
receiving reports. In particular, the accepted fixed delivery and T1–T3 must
not be reopened as new work, while `c3d99ab9`, `9a2142f9` and `8c10da01` remain
their own unreceived code increments. The last has focused qualification after
the combined `54e19ff3` gate, not a gate claim inherited from that source.

STATUS now separates current capabilities, code qualification, actual
receiving, structural obligations and selected scientific structures. Repeated
experiment chronology and individual historical source-size deltas route to
the existing reports rather than competing with them. The execution plan's
existing input/runtime row now includes standalone parent discovery. Current
scientific distinctions remain explicit: complete N/F versus N/F/R, original
parent no-braiding versus center half-braidings, one rho point versus the full
center, partial Haagerup tensors versus a complete category, unknown identity,
and physical qualification versus mathematical validity. No historical report,
completed data, acceptance predicate or source-scale target is rewritten.

This is a finite P1-R current-state/consumer-semantic correction, selected over
automatically extending the closed rho case into all phases or a full center.
It adds no release gate, tracking framework, mandatory science case or code
replacement. Other-owner STATUS sections, bounded R4/scalar/external evidence
and all existing heading targets are preserved; the new scientific-structure
section only consolidates already recorded results.

The final scoped checks pass: **469 local links**, all original STATUS heading
targets, the four protected status ranges (R4/scalar, external, full-chain and
the closing obligations), all 14 checkpoint duties, **81 scientific-reference
bindings**, lifecycle inventory and whitespace. Privacy's 20 self-controls and
the intended-file scan pass. STATUS changes from **1,597 to 1,291 lines**;
executable sources remain **452 /216,022**. No source snapshot, new evidence
copy or persistent computation is created. Ordinary G0/G1 and native category
proofs are not rerun for this prose-only change; earlier scientific evidence
keeps its producing source. This is local document closeout, not independent
receiving, remote publication, all-active semantic approval or M3 completion.

## Framework-first development allocation — 2026-09-30

This scoped documentation correction uses theory source `4f0aaa2b`. The release
target already said agent-facing research framework, but active task instructions
still described scientific case completion as a concurrent P1-A duty. That
mismatch could keep producing useful case results without closing capability
or structural gaps. The correction replaces affected current prose in place;
historical research and earlier dated decisions are not rewritten.

The tracked-prose reconciliation finds **744 Markdown files**, with the same
**120 inventoried paths** and no new/unclassified maintained document. The
remaining 624 are the historical/excluded set. The six tracked `.txt` files
are dependency manifests; no other tracked prose extension is present. The
120-path policy screen includes root/module/host guides, scientific designs,
hidden runtime instructions, authoring guidance and examples. The five original
generated views retain their historical disposition. Keyword/context inspection
is a targeted allocation-consistency review, not a new proof, command/API audit
or blanket scientific approval of all 120 files.

The owning roadmap and execution plan now select finite framework capability,
qualification and structural outcomes. Current orientation, contribution,
architecture and handoff documents follow them. The checkpoint preserves all
fourteen outstanding duties while distinguishing release-used scientific
records from independent research. In particular:

- P1-A uses authentic high-rank/genuine-multiplicity research to discover
  unknown limits, develop useful methods and qualify actual agent consumers.
  A study need not begin with a known bug or production consumer; finding that
  existing tools suffice is a valid ending without a code change.
- P1-R ends when the declared whole-chain conditions hold, not after every
  case is solved or an indefinitely smaller implementation is found. Necessary
  interfaces and independent mathematics remain; the existing scale constraints
  require their own explicit resolution, not arbitrary deletion.
- Mathematics/performance and Python/native changes serve an identified
  capability, cost or structural need. Every relied-on reduction retains its
  full hypotheses and proof. Independent results retain attribution without
  importing an entire campaign's code, dependencies or research agenda.
- Development allocation does not become runtime research quotas, another
  reviewer/approval layer, a common memory system or a transfer of other owners'
  implementation responsibilities. Runtime skills and scientific examples need
  no new such instruction and remain unchanged.

The [shared-guidance handoff](theory-incremental-receiving-2026-09-24.md#framework-first-guidance-handoff--2026-09-30)
is separate from code and scientific-result receiving. The next implementation
unit reconciles the relevant newer main baseline, then closes finite capability
and structural gaps with same-unit mathematical/performance qualification,
actual consumer receiving and combined release review. Optional scientific
continuation does not automatically precede these duties.

Focused checks pass: **2,037 local inline links** across the 120 selected files
and two receiving/review records, **20 privacy self-tests**, the 26-file intended
change scan, **81 scientific-reference bindings**, executable lifecycle inventory,
task-ledger validation and whitespace. The seven first-release capability rows
are unchanged; the fourteen remaining checkpoint duties and prior completion
history are preserved. The executable census stays **452 /216,303**. Runtime
skills, generated examples, category data, mathematical predicates, historical
scientific results and other-owner implementations are unchanged. No full
G0/G1, native proof, model campaign or scientific novelty claim follows from
these document checks. Temporary inspection tooling is disposable; no source
checkout, environment or DB copy was created. This unit closes only the local
allocation correction, not downstream acceptance, publication or whole P1-A/P1-R.

## Downstream role claim boundaries — 2026-10-01

Theory reviews the three runtime instructions above on `bef601db`, after local
receipt of main `eba28b05`. Full-chain source `73c9c1b0` assigns its next unit
to automatic F-R2 witness/budget inputs and actual role/comparison integration.
This independent instruction co-review is selected over another known-category
construction: its value is a previously open theory/consumer semantic review,
not a new algorithm or repeat of the published mathematical producer.

The instructions and affected public owners agree at this scope:

- `category_input.presentation_slice` and `lattice_program.category_data`
  expose original scalar/matrix coordinates, complete ordered channels and
  zeros; missing R in complete NF remains missing. Construction groups,
  grading, fusion bases and metrics are not automatically microscopic symmetry,
  on-site spaces or physical qualification. The proposer cannot invoke theory
  verification or grant itself phase authority.
- `proposal_check_program` binds the selected subject and preserves individual
  claim/control/diagnostic roles. An intentionally false control failing does
  not reject the candidate. Reused source, exact input binding, execution and a
  separate model context do not establish mathematical independence or qualify
  a generated checker. This review does not qualify its action kernel.
- `comparison_program` keeps category association distinct from unresolved
  identity, a conditional physical interpretation and measured finite data.
  Unknown correspondence/directions do not trigger target fitting; equal coarse
  predictions cannot discriminate categories, and alternative support cannot
  overwrite the original target assessment. Missing interpretation or numerical
  precision does not become category refutation or a physical negative.
- `study_handoff` preserves default target-blind numerical inputs and original
  feedback. Explicit target-exposure overrides remain separate; developer
  knowledge and target-aware comparison are not independent blind evidence.

No actionable discrepancy is found in these claim boundaries, so the runtime
instructions and production implementation are unchanged. This conclusion is
not an assertion that every command, external theorem, numerical algorithm or
scientific judgment in those roles has been independently verified.

The 14 selected category-navigation, role, comparison and handoff controls pass
in **6.103 s** (**6.90 s** whole process, **163,659,776 B** maximum RSS); three
check-role controls pass in **0.080 s** (**0.38 s**, **90,046,464 B**). Both runs
have zero swaps. The navigation controls use exact stored scalar/matrix data;
handoff controls use explicitly transport-only target fixtures and tiny existing
dimension-four numerical fixtures, including unavailable attempts. They do not
reprove category coherence, supply new physical evidence or constitute a live
agent/full F-R2 E2E. No heavy category or model campaign is launched.

`WORK/theory-role-semantics.dBgq5s3e` retains the selected command and two small
logs; all test staging is disposed of and no worker remains. No source snapshot,
environment or category DB is copied. This closes the three instructions'
bounded theory co-review, not full-chain's new integration or the wider active
documentation/whole P1-R obligations. Reuse this evidence for unchanged meanings;
review actual affected consumers when F-R2 changes. The existing owner packet
links this input without creating another acceptance gate or delivery batch.

## Current theory status and receiving boundary — 2026-10-01

On `8d5d5f53`, `STATUS.md` repeated theory delivery and qualification chronology
from the existing reports. Its receiving section both called #111–#113 merged
and retained an obsolete "not merged" statement. The current code, receiving,
refactoring and category-delivery introductions now share one current delivery
table and point to the original source-specific reports. Later records outside
`7ca94e83`, scoped numerical co-review and pending F-R2 integration remain
explicit; historical gates do not become current-head qualification.

The status document falls from 1,721 to 1,582 lines. All headings and 22 other
sections are unchanged, including scientific result tables, nonclaims, campaign
attribution and numerical/full-chain state. All 42 local links in the four
changed sections resolve; lifecycle validation passes. No runtime, proof, test,
original artifact or dated scientific evidence is changed. This is a bounded
documentation ownership repair, not executable-code savings or whole P1-R
acceptance; no mathematical or full G0/G1 qualification is rerun. Actual F-R2
receiving and the sufficient joint structural/scale decision remain open.

## Operator and symbolic-tool instructions — 2026-10-01

On `6c996fae`, this closes the two previously unreviewed instruction rows
through their actual consumers, not another category campaign or full gate.
Read the operator skill and symbolic design, the preparation/dispatch owner,
host approval policy, confined calculation/algebra calls and historical reader.
The full-chain and numerical heads remain unchanged at this review.

The operator skill and host operator guide omit the received F-R2 options.
Both now describe the existing alternative between supplied interpretation and
profile/witness/deadline, and preserve confined file selection. Preparation
delegates to `lattice_task`; its producer checks the original category and
supplied witness. The fixed transition filter does not forward those options
to a blind numerical role. Dispatch still needs the host's approval and
operational status does not become scientific evidence. No permission, runtime
implementation, artifact format or public API changes.

The symbolic design is unchanged. Its consumers use existing confined Python
calculations, finite tensor expansion/checking and real-linear solving in a
supplied span. They preserve interactions, parity strings, complete requested
residuals, exceptional-parameter nonresults and source-bound outputs. They do
not supply general symbolic completion, phase classification or another category
verifier. The abstracts of the cited [stability result](https://arxiv.org/abs/1001.0344)
and [Schrieffer--Wolff analysis](https://arxiv.org/abs/1105.0675) support the
document's conditional theorem/approximation boundary; this is not a fresh
proof audit or qualification of a new application.

**33 existing focused tests pass**, no skips, 9.293 s (9.71 s whole process,
149,471,232 B reported maximum RSS, zero swaps): nine operator controls,
sixteen finite-algebra controls, three historical-reader controls and five
confined public-consumer controls. Operator routing uses transport fixtures
and mocked spawning, not a live approval UI or a new F-R2 native proof.
The historical-reader controls preserve fixture bytes and expose scope defects;
they do not revalidate historical mathematics. Finite algebra includes direct
occupation/Kronecker controls. No model, numerical study or original-category
proof is run.

The skill validator passes using an existing offline PyYAML tool cache after
the default/scientific interpreters report the missing tool dependency; the
shared scientific environment is not changed. `WORK/theory-instruction-closeout.NIa1Y3`
retains only the small driver, log and result; successful test staging is
disposed of, without a source/environment/database copy. This closes the
bounded instruction review/correction, not other-owner semantic acceptance,
the remaining active-document review or joint P1-A/P1-R/M3.

## Post-baseline active-file coverage — 2026-10-01

Reconcile the fixed inventory against theory `a8ba5ffa`, not another document
registry. All **120** inventoried paths remain tracked. Since `cef0267c`, the
only added Markdown outside reports and decision records is
[the full-chain P1-R replacement plan](../design/fullchain-p1r-replacement-plan.md);
there are no deleted paths in that non-record delta. The inventory plus this
review therefore covers **121 paths**. The original 120-file/43,232-line table
remains the historical baseline, not a current size measurement or a claim
that every scientific statement in 121 files is newly verified.

Read the added plan completely. Its current scientific separation, received
F-R2/F-R3/F-R4 scopes, implementation-before-scale-decision order and preserved
constraints agree with the theory goal. Its reference to the numerical reader
and detached-operation responsibilities is checked against the detailed
full-chain handoff at `18f7f92f8`. The existing
[owner packet](theory-p1r-owner-handoff-2026-09-30.md#requested-work-in-dependency-order)
now requests those remaining deliveries, replacing its obsolete next-work
listing of already closed F-R2/F-R3/F-R4 units. No new numerical implementation,
reader protocol, category verifier or promised contraction is introduced.

This closes the current file-coverage reconciliation and bounded theory review
of the added plan. Existing per-file dispositions, including historical
generated examples, remain; other-owner semantic acceptance and final combined
candidate reconciliation are not inferred from path coverage. No runtime suite
or scientific calculation is repeated for this documentation-only handoff.
Changed-document link/anchor, privacy, lifecycle, checkpoint and ledger checks
pass; all fourteen remaining duty groups and earlier completion history remain.

## Theory reconstruction boundaries and planning — 2026-10-02

The inspected implementation is **`a16365886`**. Reconcile the same **121 active
paths**: all 120 original inventory entries plus the full-chain P1-R plan, with
no added or removed current-document path. This is a scoped positioning and
reconstruction-plan review, not a fresh audit of every formula, runtime command,
external reference or other-owner scientific claim. Historical reports/ADRs and
the earlier per-file dispositions retain their recorded scopes.

The current package already supplies substantial qualified matrix mathematics
and an actual method-research interface. The completed C2 transfer is evidence
that a new selected construction can use those tools without an installed
constructor or new acceptance path. It neither proves universal capability nor
establishes that the surrounding organization is sufficiently clear.

### Findings and coherent correction

1. The execution plan explicitly said it was not a framework-rebuild proposal,
   while current priority selected another independent capability investigation.
   Replace those instructions with the requested boundary study and discussion
   before implementation; do not stack an override above the old selection.
2. Several guides called complete-category acceptance the entire theory loop.
   Distinguish open method research and direct mathematical calls from that
   acceptance path. Deterministic predicates do not prescribe an efficient
   construction/completion strategy or prove model advantage.
3. README called only verified categories positive scientific outputs. Narrow
   that to category outputs; preserve findings, methods and counterexamples with
   their own assumptions/evidence. Mechanical proposal checking does not turn
   every research argument into a machine proof.
4. Current package locations risk becoming permanent architecture constraints.
   Keep them as the implemented map until a reviewed cutover, while the study
   compares in-place reorganization and a bounded replacement entry path.
   No observed seam by itself proves a whole owner redundant or justifies a
   new facade, duplicate framework or mathematical rewrite.
5. Product guidance must distinguish research/category deliverables from M4's
   future authoritative writer. Keeping a method or finding is not trusted-tool
   adoption, a category proof, or activation of a generic knowledge platform.

The [architecture](../ARCHITECTURE.md#theory-package-boundary) owns the package
position and product boundaries. The
[existing execution plan](../design/theory-development-execution-plan.md#framework-mainline-reconstruction-study)
owns the inheritance map, five source-backed seams, migration alternatives and
open design choices. The [roadmap](../ROADMAP.md#priority-order) owns current order
and unchanged release requirements. No additional design registry was created.

### Whole-active-set disposition

| Surface | Paths | Scope of this pass |
| --- | ---: | --- |
| Project guides | 33 | Reconcile positioning, current versus proposed architecture, work order, scientific products and cross-session boundaries. Preserve existing mathematical/product requirements and other-owner duties. |
| Scientific designs | 29 | Review relevant theory/research/retention and shared-consumer instructions. The new plan is not a new schema, numerical implementation or general completion/inference promise. Unaffected mathematical and physical designs remain unchanged. |
| Runtime instructions | 23 | Keep existing executable tools and role grants. The free-exploration skill now points to the already implemented untrusted-report option for non-category research; the method skill already specifies its actual behavior. No developer migration or discussion policy is injected into runtime research. |
| Host guides | 5 | Keep current DSH operation, transport and provider responsibilities. No host replacement, external-package patch or new agent manager is selected. |
| Module guides | 10 | Clarify the current prototype map and historical/debug KB boundary where affected; retain existing native/kernel, bounded-enumeration, schema and external-source scopes. |
| Examples/templates | 21 | Screen for conflicting theory scope/authority instructions; no scientific input, rendered example or authoring contract needs modification for this planning change. Earlier generated/historical dispositions remain. |

The coherent correction changes **29 active Markdown files**, not every file
merely to claim coverage. This appendix records the work in the existing report.
The checkpoint keeps all **14** remaining duty groups and earlier completion
history; it now selects the boundary study instead of another case. The task
writer records this bounded planning unit separately from implementation.

### Validation and stopping boundary

The 121-active-document inline local link/anchor check finds **1,728 references,
zero findings**, compared with 1,693 references and zero findings on the baseline.
The final check including this updated report covers **1,982 references**, also
with zero findings. Original report/ledger prefixes and earlier checkpoint
completion history are unchanged; all fourteen duty groups are preserved.
The privacy scanner's **20 self-tests** pass, as does the scoped changed-file
scan. Scientific-reference structure passes for **82 registered dependencies**;
source lifecycle passes with **181 live-core /276 claim-scoped /1 historical**.
These are documentation/structural checks, not fresh qualification of the
mathematics. No full gate, model experiment or heavy computation is needed or
claimed for this prose-only change.

**Stop before implementation.** Exact module/API boundaries, the first actual
cutover case and result organization remain discussion items. No code move,
runtime/API/schema change, data migration, remote action or change in another
session's worktree occurred. Existing mathematical qualifications and original
category/proof bytes are unchanged. Shared documentation is prepared for owner
review; no receiving, whole P1-A/P1-R closeout or release acceptance is asserted.

## Finite theory reconstruction and release plan — 2026-10-03

The executable baseline remains **`a16365886`**. This continues the preceding
design discussion and refines the existing plan; it does not implement a
replacement or authorize a computation. The 121-path active-document inventory
remains the consistency scope. Only affected current instructions are changed;
the earlier report, source qualifications and other-owner acceptance retain
their original scopes.

### Evidence and decisions

- Read the local numerical reconstruction draft based on `9b2099195` without
  changing that worktree. Operation/policy separation, producer-independent
  reads, selective mathematical reuse and consequential-choice tests transfer
  to theory. Its solver/coverage workflow and conditional numerical evidence
  do not replace theory's exact category predicates. This is learning from an
  in-progress implementation, not accepting or qualifying the numerical rebuild.
- Revisit the first campaign at `537ee9198` and the multiplicity-laws campaign
  at `9d88e5d82`, alongside their retained theory reviews. Method invention,
  ansatz revision and conjecture/certificate research motivate open mathematical
  execution, not only constructor scheduling. Their results keep attribution
  and evidence strength; reported categories without original proofs and
  conditional mathematical claims remain unresolved. No campaign is absorbed
  wholesale or added to release requirements.
- The [architecture](../ARCHITECTURE.md#theory-package-boundary) now distinguishes
  exact data, mathematical operations, research execution and scientific products.
  Direct callers and open methods share scientific owners. These are four
  responsibilities, not four new frameworks or a prescribed directory tree.
- The [existing execution plan](../design/theory-development-execution-plan.md#finite-transition-to-the-first-release)
  specifies four finite cutovers: direct operations/readers, open-method research,
  remaining capabilities/actual consumers, then combined release closeout.
  Prefer replacing the control path while selectively reusing qualified
  mathematics; do not preserve every legacy workflow or rewrite sound kernels.
- Select the existing rank-4/multiplicity-2 N/F-to-R study as the first research
  vertical, reusing its genuine agent evidence. It is neither a mandatory model
  rerun nor qualification of all high-rank behavior. Keep the distinct release
  controls, required independent evidence, bounded/external claims and all
  fourteen remaining duty groups. No new category, theorem or full R4 census
  becomes a release gate.
- Full-chain can review a changed public boundary before cutover and accept
  usable increments afterward; final closeout joins those acceptances. Numerical
  co-review concerns changed physical meaning, not every theory code move.
  Unrelated numerical readiness does not block an independent theory batch.

The roadmap remains the sole ordered release backlog. Each cutover names its
responsibility, callers, scientific evidence and predecessor disposition in
the existing work unit. Final APIs and any needed conversion follow actual
consumers. The plan does not add a generic schema, theorem registry, memory
service, per-experiment source/DB copies or perpetual compatibility machinery.
P1-R ends at the existing structural and release conditions, not after an
unbounded search for smaller code. Required mathematics is not deleted by quota.

### Validation and boundary

The active-document consistency pass reconciles the changed priority, entry-mode,
first-vertical and implementation-authority instructions. Privacy self-tests
pass all **20** controls; scientific-reference structure passes for **82**
dependencies and source lifecycle remains **181 live-core /276 claim-scoped
/1 historical**. Prior completion history and original report/ledger prefixes
are unchanged; all **14** duty groups remain. Changed-text privacy passes for
the **32** files in the accumulated documentation batch. The final inline local
link/anchor check covers **122 documents** (121 active paths plus this report),
**1,991 references**, with **zero findings**. Diff whitespace, checkpoint
preservation and task-ledger checks pass. These checks do not qualify new
mathematics, runtime behavior, a complete rebuilt framework or other-owner work.

No executable code, original category/proof, environment, permission or other
worktree changed. No new framework, data migration, experiment, commit, remote
operation or release acceptance occurred. This closes the finite planning unit;
implementation remains outside this batch and whole P1-A/P1-R remains open.

### Implementation-stage consistency follow-through — 2026-10-03

The later [combined theory reconciliation](p1r-release-target-review-2026-09-21.md#combined-reconstruction-and-receiving-boundary--2026-10-03)
checks the same 121 active paths for contradictory phase instructions. It removes
the remaining planning-only/stop-before-implementation wording from current
contributors, agent guidance, roadmap and execution-plan text. Affected prototype
and search guides point to the agreed finite cutovers. Status owns local results;
the existing owner packet distinguishes code, guidance and scientific-record
receiving. Historical planning evidence above remains unchanged. This is scoped
instruction reconciliation, not full scientific approval of every active document.

### Independent category product instructions — 2026-10-04

While the combined source `4e1d5ead5` runs its isolated gate, review the affected
host instructions against `search.execution`, `search.programs.validate`,
`programs.retained` and the category/run readers. Five maintained surfaces still
describe the retired path: the DSH developer, operator and requirements guides,
the DSH development skill and the finite-symmetry runtime skill.

Correct those surfaces in place: structured research dispatch belongs above
mathematical operations; complete method/stacking inputs bypass construction;
new output is one independent proof plus optional construction information;
identity and provenance belong to the selected research record. The outcome
table now preserves `verifier_positive` when complete proof exists but identity
is uncomputed or fails. The run layout and retained-root instructions name
current proof/identity locations and distinguish original archives. New
mathematical functions/methods need not acquire a DSH program or family entry.

Scientific scopes, permitted tools, grants and constructor domains
are unchanged. The three advertisement/manifest/retained-catalogue controls
pass; the received browser correction has its separately recorded real
producer/consumer qualification. A targeted active-prose search finds no
remaining live instruction invoking `CandidateExecution`,
`completion.finite_symmetry` or `search.deligne`; retirement descriptions and
original-archive guidance are intentionally preserved. This is not a fresh
live-model test, full upstream harness audit or blanket semantic approval of
all active documents. No other-owner implementation or frozen gate source is
edited. The changed guidance travels with the existing
[remaining theory delivery](theory-p1r-owner-handoff-2026-09-30.md#combined-source-qualification-and-receiving-tail--2026-10-04).

### Current P1-A/P1-R receiving-guidance reconciliation — 2026-10-07

Scope: the theory worktree over `f741ec12c`, including its already qualified
but uncommitted reconstruction and later pointed fermionic increment. HEAD alone
does not identify those working bytes. This is a documentation-only correction;
the fixed receiving source/tail and original scientific products are unchanged.
The [current handover](../HANDOVER.md#cross-session-receiving) selects deliveries;
this dated entry records what was reviewed, not another execution queue.

The active-set screen covers the existing 121 maintained Markdown paths,
including skills, nested guides and host instructions. Semantic review here is
bounded to theory P1-A/P1-R scope, actual mathematical/product ownership,
research-path freedom and receiving instructions. It is not a complete audit
of every command, mathematical statement or another owner's implementation.

| Confirmed stale or misleading instruction | Disposition |
| --- | --- |
| Root/architecture/source guides name pending old-executor retirement or the old owner for current proofs. | Replace with the implemented category operation, independent current record, required historical reader and source-scoped receiving distinction. Trace the current reader against `evidence.category`, `category_record` and `programs.retained`. |
| Handover and execution plan still order scalar/batch migration or repeat boundary preparation after their local qualification. | Remove obsolete work orders in place. Finite reconstruction criteria remain acceptance conditions; Status supplies actual completion, and a demonstrated gap can reopen its affected obligation. |
| Current receiving links select the September `667a9f62`/#111–#113 packet. | Route current entrypoints to HANDOVER. Label the old quick start by its 2026-09-30 scope; retain original source-specific records and qualify the new fixed source separately. |
| Diagrams make completion or identity part of every category acceptance path. | Show complete supplied data entering verification directly, with retained proof before optional identity/derived claims. Findings and methods remain independent products. |
| Candidate-yield and model-allocation language conflates validity with identity, or treats a calibration baseline as every research method's quota. | Distinguish verifier-positive from distinct-identity yield. Matched-comparison methodology does not impose a fixed path, share or mandatory campaign on open research. |
| First-release wording can turn pointed super-modular output into a general fermionic-comparison gate. | Keep the approved bounded producer and affected receiving obligation; unavailable predictions remain explicit. A separately advertised comparison needs its own qualification. No spin-TQFT engine, universal classifier or numerical campaign is assigned. |
| A local copy of the joint plan reads as a current full-chain implementation plan, permanent producer freeze or current count. | Identify it as theory's receipt of joint boundaries. Date the earlier F-R implementation/counts and retain owner responsibilities, current receiving and explicit joint scale decision. |

The reconstruction harness remains the existing semantic obligations, ordinary
tests and actual dependency/consumer review. No new runtime, registry, approval,
hash lock, interface or authority was added. Existing documentation policy
already required in-place correction; this batch applies it to the conflicting
instructions instead of adding a second policy layer.

Historical review results and merged history remain evidence at their original
scope. Only active navigation within the two mixed receiving reports changes;
the scientific records and their then-current conclusions are not rewritten.
The later fermionic supplement stays separate from the fixed reconstruction,
and guidance review does not imply another session's acceptance.

Validation: 121 active documents plus the four affected/relied-on receiving
reports contain **2,408 checked local inline references**, with no missing path
or Markdown anchor. The targeted obsolete-instruction screen has no remaining
matches in the active set. Scientific-reference checks pass for 83 dependencies;
task-ledger, whitespace and scoped privacy checks pass. This is a structural and
targeted semantic documentation check, not rerun mathematical tests, live-agent
qualification, external-link verification or whole-release acceptance.

Sixteen active documents are corrected in place; two older receiving reports
have only their active navigation clarified, and this existing inventory records
the unit. The checkpoint preserves the goal, completed history and all fourteen
remaining duty groups while replacing its current documentation/focus summary.
No source/environment copy, executable change, original-data migration, new
experiment, other-worktree edit, publication or acceptance on another owner's
behalf occurs.

### Whole-corpus historical applicability and reference review — 2026-10-07

The preceding 121-active-document pass was insufficient for stale-guidance
risk: reports, ADRs and retired designs remain reachable through search and
current citations. This follow-up covers the same theory worktree over
`f741ec12c`; it does not receive newer remote or other-session source.

Inventory and local-reference screening cover **800 text-extension files**:
**794 Markdown documents**, including **606 reports** and **58 numbered ADRs**,
plus six dependency manifests. No additional rst/adoc/org/HTML prose or
extensionless root guide was found. Review also checks the task/recovery
boundary and the eleven JSON example inputs without rewriting generated views.
Ignored run stores, credentials and other worktrees are not this corpus.
These counts describe coverage, not a full semantic reading of every report.

Semantic inspection follows the ADR status/supersession chain and high-risk
historical references: release ordering, mathematical scope, research-path
requirements, method reuse, retired execution protocols and resource policy.

| Confirmed misleading guidance | Correction |
| --- | --- |
| ADRs still affirm classification-first M3, global theory-before-realization, or a universal bosonic/UMTC input. | Mark the original decisions' actual applicability and link the present release/scientific owners; retain classification, equivalence and refinement evidence obligations for claims that require them. |
| Initial method/design records present scalar-only qualification, hash locks, compulsory identity and full producer-ledger replay as current. | Distinguish the recorded original protocol from current complete-data verification, authorized experimental execution and separate finding/method products. Execution grants and original proof binding remain necessary. |
| Old audit headers route "current status" to another old audit, or revive retired registry/scope-policy gates. | Correct those navigation/status blocks and route present duties directly to Status, Roadmap and Handover. Keep dated scientific and operational observations. |
| The 32 GB review profile reads as a universal launch setting; an old PR source reads as live remote state. | Scope the resource figure to its measured allocation and the PR reference to its recorded source. Neither asserts a current machine or remote state. |
| Fourteen inline source links name retired files. | Link exact historical Git blobs at the six report/ADR-introduction revisions; all files exist there and all six commits are ancestors of locally recorded `origin/main`. This repairs navigation, not proof that a historical run used a different source. No old code is restored. |

The documentation policy now distinguishes reviewing historical material from
rewriting it. No generic warning is appended to every report, no experiment is
silently promoted to an implemented feature, and no original decision body or
scientific result is normalized to today's implementation. The catalogue
identity/certificate ADRs are not blanket-deleted as "hash redundancy":
mathematical equivalence and original proof binding have distinct valid roles.
Already explicit retired source-parser, KB-migration, lattice-data and symbolic
study notes retain their historical scope. Task events remain append-only;
recovery summaries do not reopen completed local construction work.

The local-reference check spans all 794 Markdown files and reports no missing
path or anchor after repair. The fourteen historical source targets are checked
with Git; the 83-dependency scientific-reference check, task-ledger validation,
scoped privacy and whitespace checks pass. Example JSON parsing is structural,
not physical or mathematical qualification. These checks do not establish the
correctness of every historical theorem/command, verify external URLs, rerun
scientific gates or grant receiving/release acceptance.

This closes the bounded stale-authority/reference correction, not all P1-A/P1-R.
Current consumer receiving and joint release duties remain with their existing
owners. This unit changes documentation and recovery notes only: no executable
source, original DB/proof, frozen source, permissions, other worktree or remote
state changes. The privacy review keeps local configuration out of shared prose.

### Receiving-instruction propagation recheck — 2026-10-07

This follow-up reviews the result of the whole-corpus correction, not a new
scientific qualification. The previous pass repaired the documentation policy
and historical applicability but missed several current entrypoints and
receiving-table summaries. Correcting an owner without reconciling those
consumers can still reintroduce obsolete work.

Six current documents are corrected in place:

- README no longer orders the already locally qualified direct/reference
  caller migrations again; actual-source receiving remains outstanding.
- Handover, Roadmap, Continuity and the theory execution plan consistently
  apply whole-corpus guidance/applicability review, not an active-file-only
  cutoff. Historical decisions/results are preserved; review coverage does
  not become a requirement to rerun all historical research.
- Status scopes the numerical 2026-10-01 repair observations to their original
  sources and recorded later PR #138 merge, removing the contradictory
  "ready for independent review" instruction. This uses existing local
  receiving evidence, not a fresh remote check or numerical-owner acceptance.
- Roadmap has one strict numerical-acceptance heading. The later dated
  scientific-receiving follow-through is identified as such, with its link
  pointing to the unchanged acceptance conditions. Earlier controller and
  environment observations do not authorize a current restart.

All 794 Markdown files are rechecked for local references. A supplementary
backticked-source-path screen outside the historical report/ADR directories
finds twelve upstream DSH path occurrences and one explicitly historical
receipt-test path, not missing current local entrypoints. They are retained
at their stated scopes. This limited path recognizer is not proof that every
command or dynamic import in prose executes.

The theory P1-R criteria and M3 capability table, numerical seven-obligation
list and common-head follow-through list are unchanged byte-for-byte.
All local Markdown paths/anchors, 83 registered scientific dependencies,
task-ledger validation, scoped privacy and whitespace checks pass. No
mathematical, live-agent, full-release or external-URL validation was rerun.
The current fixed reconstruction, later pointed fermionic producer and shared
guidance remain separate receiving scopes; no other owner is declared done.

The existing checkpoint retains its task, baseline, completed history and all
fourteen remaining duty groups. Only its current documentation/focus summary
changes. No code, original scientific record, frozen source, other worktree,
permissions or remote state changes. This closes the identified propagation
and stale-instruction issues at the reviewed source; final combined-source
receiving still checks the actual instructions delivered to its consumers.
The numerical chronology/navigation edits above remain subject to the owner
confirmation below, not a numerical audit conclusion.

### Theory scope and numerical editorial review — 2026-10-07

This continuation follows the user's clarification: trace theory claims across
the whole documentation corpus, including historical material, without taking
over numerical scientific review. Documentation policy and the receiving brief
now state this ownership boundary explicitly. No numerical implementation,
acceptance obligation, study plan or scientific result changes in this unit.

Two earlier editorial changes need numerical-owner confirmation:

- **Status, numerical E2E/precision paragraph:** dated 2026-10-01 source and
  PR #138 publication wording were reconciled with the existing local record.
  Confirm that chronology and the removal of the obsolete review-ready
  instruction; this was not a fresh remote or numerical-source audit.
- **Roadmap, numerical sections:** the duplicate acceptance heading was
  separated from dated receiving follow-through, with a link to the unchanged
  strict acceptance list. Old controller/recovery observations were marked
  historical, not current restart instructions. Confirm that interpretation
  and navigation; the seven obligations and common-head follow-through list
  were preserved byte-for-byte in the preceding correction.

Neither confirmation is required to continue independent theory work. These
items do not request numerical execution, impose a new gate or assert that
another owner's audit/receiving is complete.

The theory trace checks the complete-data verifier, record retention/reopening,
research validation/feedback and their documented boundaries. Twelve selected
`CategoryCoreTest` controls pass in 4.003 s, including direct NF/NFR checking,
equivalent encodings, typed nonresults, required parent evidence and cold reads
with constructors, verification and subprocess execution excluded. The existing
`test_recorded_nonresults_reach_feedback_and_method_reads` control also passes
in 0.233 s; its injected outcomes test propagation, not new mathematical claims.
No new defect is established in that bounded trace. It is not a matrix/native,
live-agent, physical-interpretation or full-release qualification. The fixed
reconstruction and later pointed fermionic supplement keep separate receiving
scopes; neither is accepted on a receiver's behalf.

The local-reference check covers 794 Markdown files and 3,918 references with
no failures; the 83 registered scientific dependencies, scoped privacy,
whitespace and task-ledger checks pass. This is reference/consistency coverage,
not semantic approval of every document or independent numerical review.
No code, original scientific data, frozen source, other worktree or remote state
was changed in this continuation.
