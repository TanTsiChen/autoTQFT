# Development plan

[autoTQFT](../README.md) · [Contents](README.md) · [Development](DEVELOPMENT.md)

<a id="development-roadmap"></a>


For the scientific aims and open questions, see the [research roadmap](RESEARCH_ROADMAP.md).
This page sets software priorities and release criteria. The
[status page](../STATUS.md) records which results and interfaces are
available. The [architecture](ARCHITECTURE.md) maps them to code.

[Priorities](#development-priorities) · [Open work](#open-work-and-acceptance) · [Predictions and comparison](#topological-predictions-and-comparison) · [Release criteria](development/project.md#release-criteria) · [Specifications and tests](development/specifications.md)

<details>
<summary><strong>Contents</strong></summary>

- [Development priorities](#development-priorities)
- [Open work and acceptance](#open-work-and-acceptance)
- [Topological predictions and comparison](#topological-predictions-and-comparison)
- [Governing scientific loop](#governing-scientific-loop)
- [Priority order](#priority-order)
  - [P0–P2 delivery sequence and acceptance](#p0p2-delivery-sequence-and-acceptance)
  - [P1-A allocation: framework capability and research validation](#p1-a-allocation-framework-capability-and-research-validation)
  - [Sustained execution and self-review](#sustained-execution-and-self-review)
- [Parallel category-to-lattice development](#parallel-category-to-lattice-development)
  - [Numerical input policy receiving](#numerical-input-policy-receiving)
  - [Numerical research and independent target comparison](#numerical-research-and-independent-target-comparison)
  - [Continuing construction and supporting work](#continuing-construction-and-supporting-work)
  - [Numerical topological-extraction release](#numerical-topological-extraction-release)
  - [Mathematical tools for lattice construction research](#mathematical-tools-for-lattice-construction-research)
- [Theory development checkpoints](#theory-development-checkpoints)
  - [M0 — active-mainline extraction publication boundary](#m0--active-mainline-extraction-publication-boundary)
  - [P1-R — agreed scientific and architectural reconstruction](#p1-r--agreed-scientific-and-architectural-reconstruction)
  - [P1-A — active rapid LLM-compatible symmetry search](#p1-a--active-rapid-llm-compatible-symmetry-search)
  - [P1-B — preserve the closed selected Z5 scientific partition](#p1-b--preserve-the-closed-selected-z5-scientific-partition)
  - [P1-C — bounded generic completion and the closed R4 reference](#p1-c--bounded-generic-completion-and-the-closed-r4-reference)
  - [P2-A — closed frozen source-blind Z14 calibration](#p2-a--closed-frozen-source-blind-z14-calibration)
  - [P2-B — bounded-enumeration and coverage algorithms](#p2-b--bounded-enumeration-and-coverage-algorithms)
  - [Broader external coverage and P3 product layers](#broader-external-coverage-and-p3-product-layers)
  - [Remaining task-ledger routing](#remaining-task-ledger-routing)
- [Release nodes](#release-nodes)
  - [First matrix research release](#first-matrix-research-release)
  - [External evidence and issue admission](#external-evidence-and-issue-admission)
  - [Readiness and publication](#readiness-and-publication)
- [Long-computation policy](#long-computation-policy)
- [M0 closure boundary and remaining refactor](#m0-closure-boundary-and-remaining-refactor)

</details>

<details>
<summary><strong>Development priorities</strong></summary>

## Development priorities

1. Resolve demonstrated scientific errors on the affected path. Preserve
   the original calculation and test both a valid result and the failure
   that motivated the change.
2. Extend [category research](#first-matrix-research-release) to larger
   ranks and nontrivial fusion multiplicities. Evaluate construction,
   exact verification and downstream use together.
3. In parallel, improve [lattice research](#parallel-category-to-lattice-development)
   and [independent numerical assessment](#numerical-topological-extraction-release).
   Use concrete models to identify missing methods and limitations of the
   feedback that guides the next proposal.

The theory release combines research capability (P1-A) and the implementation
and validation work needed to support it (P1-R). Its acceptance criteria,
the numerical benchmark and the scientific assessment of individual
models have different scopes. The [release requirements](#release-nodes)
and [task routing](#remaining-task-ledger-routing) distinguish them.

</details>

<details>
<summary><strong>Open work and acceptance</strong></summary>

## Open work and acceptance

These questions span more than one component. Each row names the evidence
still needed from the team responsible for the work. For the full backlog,
see the [open issues](https://github.com/TanTsiChen/autoTQFT/issues?q=is%3Aissue+is%3Aopen)
and the [task ledger](#remaining-task-ledger-routing).

| Area | Current capability and next check |
| --- | --- |
| Category data | The reviewed cases of duplicate storage are resolved. Further work on [large theory inputs](https://github.com/TanTsiChen/autoTQFT/issues/352) should identify a consumer that still retains redundant data and measure peak memory through reuse. |
| Lattice model search | Two independent searches considered different [construction routes](https://github.com/TanTsiChen/autoTQFT/issues/569) for the same target. Assess whether this leads to useful alternatives. When a calculation loses its scientific purpose, verify both the [decision to stop](https://github.com/TanTsiChen/autoTQFT/issues/580) and whether the job stopped. |
| Scientific decisions | Assess [when a study has answered its question](https://github.com/TanTsiChen/autoTQFT/issues/612) separately from [where to spend the next allocation](https://github.com/TanTsiChen/autoTQFT/issues/626). [#649](https://github.com/TanTsiChen/autoTQFT/pull/649) passes time allocations to the research process. Check the decisions and their consequences in actual searches. |
| Numerical methods | Three autonomous tests exercised sector selection, reuse of states and stopping decisions after [#636](https://github.com/TanTsiChen/autoTQFT/pull/636). The next step is to [review these results in the integrated workflow](https://github.com/TanTsiChen/autoTQFT/issues/632). Broader benchmarks have separate acceptance criteria. |
| Numerical records | The [archive reader](https://github.com/TanTsiChen/autoTQFT/issues/685) currently rejects extra files. Allow unrelated files alongside an archive while continuing to detect missing or modified arrays used by the result. |
| Research continuity | A controlled session resumed after compaction. [Recovery of the original study](https://github.com/TanTsiChen/autoTQFT/issues/606) remains unresolved. The waiting controls in [#630](https://github.com/TanTsiChen/autoTQFT/pull/630) also need [evidence from the calling agent](https://github.com/TanTsiChen/autoTQFT/issues/629) that routine status checks no longer trigger inference. |
| Shared execution | [#595](https://github.com/TanTsiChen/autoTQFT/pull/595) separates access to history from command placement. Verify that [actual research commands](https://github.com/TanTsiChen/autoTQFT/issues/592) require only the selected inputs at the execution site and retain the original access restrictions. |
| Agent interfaces | [DSH decoding](https://github.com/TanTsiChen/autoTQFT/issues/686) can reject a large floating-point argument that has an integer value. Distinguish floating-point parameters from exact integers and preserve exact coefficients. |

</details>

<details>
<summary><strong>Topological predictions and comparison</strong></summary>

## Topological predictions and comparison

The [classification of the given braiding](../STATUS.md#topological-qualification)
was merged in [#755](https://github.com/TanTsiChen/autoTQFT/pull/755).
The remaining work builds on the existing calculations. The following
items describe planned capabilities and the evidence needed for each.

| Work | What a user should be able to establish | Check |
| --- | --- | --- |
| [Bosonic observables](https://github.com/TanTsiChen/autoTQFT/issues/750) | Obtain the supported modular data, dimensions, entropy and central-charge information for a verified unitary modular category. | Use independent examples with different labels, duals, braidings and bases. Check orientation, normalization and phase conventions. |
| [Fermionic observables](https://github.com/TanTsiChen/autoTQFT/issues/751) | Identify which orbit data and state counts follow from the bulk and which parity or spin information requires a chosen extension. | Compare several super-modular inputs and different extensions of the same parent. Preserve unresolved quantities individually. |
| [Agent access](https://github.com/TanTsiChen/autoTQFT/issues/752) | Request and reuse the original predictions with their assumptions. | Inspect the actual agent call and its result, including unsupported and partial cases. Keep theory information out of independent numerical tasks. |
| [Scientific comparison](https://github.com/TanTsiChen/autoTQFT/issues/753) | Assess a physical target using the available theory and measurements, including externally specified predictions. | Check the reasoning when the interpreter supplies no answer or covers only part of the target. |
| [Integrated lattice research](https://github.com/TanTsiChen/autoTQFT/issues/754) | Use the comparison to guide another calculation, a revised model or an explicitly limited conclusion. | Exercise actual proposals and independent numerical work with computed, supplied and incomplete predictions. |

The interpreter answers a mathematical question deterministically. The
comparison agent decides what the finite observations support. The proposed
[finite-comparison repair](https://github.com/TanTsiChen/autoTQFT/pull/757)
concerns missing spectral coverage and failed projections in existing
comparison tools. A tool returning a number cannot resolve these limitations.
These development tasks do not restrict category research to unitary inputs.

</details>

<details>
<summary><strong>Governing scientific loop</strong></summary>

## Governing scientific loop

Research includes selecting and revising mathematical methods, not just choosing
parameters for existing tools. Direct mathematical calls and partial research
results need not traverse a category-production workflow. The following path
governs acceptance of a **complete category**, within that broader research loop:

```text
complete supplied/generated exact N/F or N/F/R
  -> canonical exact verifier
  -> retained evidence

optional methods: structural checks, construction, completion, enumeration
  -> complete data, or separately retained findings and method source
scoped identity/equivalence: optional, separately recorded claims
```

A complete supplied witness skips missing-data solving, not verification.
For a braided positive terminal, N/F/R must all be complete and verified.
Complete N/F alone does not supply braiding or physical qualification.
A positive category remains usable when identity is unresolved; it cannot then
count as a proved distinct class or novelty.

The optional theory property supplement (#537) keeps unitarizability, supplied
ribbon compatibility and braided degeneracy separate from general NF/NFR
admission. Its bounded direct assess/retain/read path is adopted through #542.
The separate #538 interpreter/category-input increment is adopted through #544,
after direct and actual lattice-role receiving, independent correction reviews
and theory semantic co-review of conditional predicate reuse.
Do not turn either step into exhaustive refinement search or a new FC/BFC
admission requirement.

Symmetry/structured construction and bounded enumeration are complementary
coordinates; LLM, deterministic, literature-informed and human proposals are
methods, not validity authorities. Existing `category_coordinate` identifiers
remain unchanged. Candidate-local existence does not establish coverage of
all roots, gauges, a family or a rank window. Rank, multiplicity and absence
from a database are neither universal cost estimates nor novelty certificates.

Even complete-data verification can be expensive. A structured certificate
may replace predicates only after all of its premises are discharged.
A failed ansatz refutes at most that ansatz; unsupported inputs, resource
exhaustion and unfinished algebra are not category nonexistence. A hard case blocks
only claims depending on that result, not unrelated symmetry research.
The [fixed-N decidability boundary](design/multiplicity.md#mathematical-decidability-and-executable-capability)
distinguishes mathematical feasibility, equation generation and executable cost.

</details>

<details>
<summary><strong>Priority order</strong></summary>

## Priority order

The [rank-12 study](reports/theory-rank12-extension-2026-10-16.txt) illustrates
the distinction between a research result and a reusable implementation.
Review of a construction and its novelty claim is independent of whether a
method should become a maintained tool.

After concrete P0 correctness or relevant baseline work, **usable high-rank/
genuine-multiplicity research capability is the highest theory development
priority**. P1-A closes the declared capability and qualification gaps; P1-R
implements and accepts the agreed reconstruction line, including its scientific
and architectural obligations. It is not a standing maintenance queue. Select
the unit with the greatest justified framework benefit and its actual
dependencies. A unit may advance both; neither fixed alternation nor
refactor-first ordering is required. Research is a way to discover gaps and
test improvements, not a parallel obligation to finish a case. Rank growth,
a local optimization and a case's next subproblem do not inherit priority.

The [first-release capability table](#first-matrix-research-release) and
[P1-R structural conditions](#p1-r--physical-repository-focus-and-usability)
define acceptance. The [task-scope reconciliation](#first-release-task-scope)
separates current release duties, continuing research, product work and
superseded engineering. A change to approved capabilities, scientific guarantees
or physical repository constraints requires an explicit decision; reconciling
obsolete tasks under the approved scope does not reopen that decision.

The agreed theory reconstruction unit is concluded. The complete mathematical,
execution/product and caller cutover is independently received, reviewed and
merged in #157 at `21538dcdc`; the separately reviewed optional pointed fermionic
interpretation is merged in #158 at `8ae22bbf`. The subsequent bounded
research-boundary correction is independently received and merged in #161;
#163 publishes later scientific receiving without production changes.
[Status](../STATUS.md#current-code-state) owns the current baseline. The [closeout record](reports/theory-p1r-owner-handoff-2026-09-30.md#published-theory-reconstruction-unit-closeout--2026-10-08)
names the evidence and remaining boundaries. Earlier qualifications retain
their source scopes; their then-pending receiving/publication steps are not
current TODOs. This closes the defined theory unit, not joint whole-repository
P1-A/P1-R or M3 acceptance.

The C12 diagnosis led to the
[finite verifier corrective unit](design/theory-development-execution-plan.md#complete-verifier-path-qualification),
now independently received and published in #164. Its actual consumer checks
and complete-path measurements close that responsibility, not every possible
efficiency improvement. A reproduced new defect reopens its affected claim;
an unmeasured larger workload or an optional optimization does not reopen the
whole reconstruction or require restarting C12.

The [minimum mainline scope](design/theory-development-execution-plan.md#minimum-mainline-scope)
remains direct complete-data verification, optional construction/completion,
shared exact acceptance, independently retained products and open research
using them. Identity and derived claims are optional operations; methods and
partial findings need no carrier category. The reconstructed callers preserve
that boundary. Do not repeat caller migrations, old-executor retirement,
unchanged gates or mathematical-family qualifications without a new defect or
affected claim.

The selected proof tool and its direction correction are [received and closed](reports/theory-research-proof-check-2026-10-12.md#merged-receiving-and-issue-scope-closeout--2026-10-13-utc)
through #275 on main `fc6d0a59d`. The verifier ownership, native-exit diagnostics,
shared lifetime and parallel-verifier deliveries are also received through
#164/#212, #215, #216 and #255. They are not a fresh implementation queue. Lean
remains optional; neither a general MB proof nor another proof-tool campaign is
needed to close those units.

The existing documentation and scoped scientific packet are [independently
reviewed and published](reports/theory-research-products-receiving-2026-10-12.md#independent-review-and-merged-closeout--2026-10-13)
through #265 then #279 on main `3c609dad7`. That finite delivery is closed;
its next mathematical question, specialist acceptance and novelty do not
reopen publication or authorize campaign methods as maintained core tools.

Execute the remaining theory work in this order. Independent research and
resource preparation may proceed alongside bounded receiving:

1. **Use high-rank/genuine-multiplicity research to expose consequential gaps.**
   The selected-pentagon #405, ordinary partial-input #408 and selected-hexagon
   #412 deliveries are merged. The current [independent research entry](reports/theory-autonomous-entry-2026-10-20.txt)
   can use or bypass these tools. Its discovery objective does not make a new
   category a software-release requirement. Closed known-object controls do not
   automatically expand into another reconstruction campaign; the exited
   rank-24 proof remains unresolved, with no automatic heavy restart.
   Agents may
   revise or bypass construction/completion tools; no mandatory family or route
   is introduced. Distinguish missing mathematics, representation/implementation
   limits, host/call failures and intrinsic exact-algebra cost. Fix a demonstrated
   supported-capability blocker along its affected whole path before optional
   optimizations; otherwise do not invent a core implementation task. Receive
   complete outputs and assess novelty separately. Adopt methods for demonstrated
   reusable value, not simply because a campaign produced them. C12 stays stopped.
2. **Reuse #250's received finite qualification for actual research.**
   Reuse the merged block-parallel verifier and existing command backend.
   Theory owns the exact runtime, input/block/field-based requirement assessment,
   whole-process-tree memory observations, scientific progress and original-proof
   readback. Shared owners qualify physical separation/capacity (#246) and
   per-command placement (#346), reusing the closed #247/#259 hosted-access
   capability. Prepare bounded inputs and checks
   independently, but do not claim deployment readiness before actual site
   evidence. Predicted demand, allocated capacity and observed peak stay distinct;
   uncertain symbolic growth is not a mathematical rejection. No new scheduler,
   fixed global memory cap, automatic heavy retry or universal memory predictor.
   Apply the [theory execution policy](guides/environments.md#theory-environment-setup):
   use command-specific estimates and headroom for shared-host admission.
   Complete-input verification has a fixed predicate domain, while construction,
   completion and exact encoding need their own assessed requirements and growth
   observations. Those labels or uncertainty alone do not require an entire
   host. A concrete isolation requirement must be explicit, as in the current
   operating policy. Qualify that outcome rather than a particular
   placement flag. The [ordinary whole-resource control](reports/theory-cluster-receiving-2026-10-11.md#ordinary-whole-resource-reservation--2026-10-14)
   now passes actual shared-pool accounting, competing-command waiting,
   sequential completion and resource release on the theory destination. Native
   `exclhost` in #251 is an optional means, not a prerequisite when ordinary
   allocation already establishes the required behavior. Reservation allowance
   is not an estimate of the command's actual memory or CPU use.
   Select new tool sources only at an idle research boundary; C12 and the exited
   rank-24 attempt do not restart automatically.
   The existing external research caller's [ordinary-PBS handoff and actual
   read-only access](reports/theory-cluster-receiving-2026-10-11.md#existing-research-caller-handoff--2026-10-13)
   are complete; do not repeat that access check or the unchanged environment
   qualification. The subsequent [bounded current native control](reports/theory-cluster-receiving-2026-10-11.md#bounded-native-progress-and-memory-qualification--2026-10-14)
   passes complete multiplicity-two N/F/R, internal progress, process-tree RSS,
   fresh original-proof reading and release under this allocation. Independent
   receiving/publication is complete through #285; do not reopen a
   placement wait, repeat the control or automatically launch a larger campaign.
   The observed cgroup/address-space settings have no finite per-job cap;
   over-limit termination is untested. Future heavy commands assess actual
   requirements/occupancy without claiming a universal memory bound. Confined-host
   integration and other destinations retain their separate owners. The private
   caller note is corrected without changing its per-command authority or imposing
   a scientific method, construction family or local-only route.
3. **Resolve scoped scientific and author tails.** The
   [rank-17 receiving and scope review](reports/theory-research-architecture-assessment-2026-10-07.md#completed-campaign-and-bounded-scientific-receiving--2026-10-09-utc)
   and bounded [Multiplicity Laws review](reports/multiplicity-laws-receiving-2026-09-30.md)
   retain their source-specific checks. The
   [later 226-module continuation](reports/multiplicity-budget-continuation-receiving-2026-10-28.md)
   now has completed mechanical and scoped semantic receiving, including fresh
   kernel replay; use its qualified results rather than treating the earlier
   35-module snapshot as the latest proof scope.
   The [manuscript/premise handoff](reports/multiplicity-laws-receiving-2026-09-30.md#manuscript-and-premise-handoff--2026-10-09)
   now identifies the author-side updates: supplied Session 28 material,
   completed thesis review, bibliographic credit, separate Lean assurance
   scopes and the implemented pointed fermionic extension. The
   [five-case written categorical supplier](reports/even-centre-premises-2026-10-25.md)
   is independently reviewed and merged through #571. Its original arithmetic
   audit remains historical evidence; later formal suppliers and kernel-proof
   replacements belong to the continuation's receiving scope. General MB, final
   priority assessment and author adoption remain separate. Do not rerun unchanged
   finite proofs or make full formalization
   of the general conjecture a framework-release gate. Missing original research
   products block only their dependent claims. Receive new independent findings
   at their actual proposition, not merely their successful process status.
   R4/bounded enumeration and targeted external records remain available controls
   when an affected claim needs them; unrestricted enumeration and full external
   DB reproduction are not prerequisites to this research release.
4. **Finish only justified remaining reconstruction duties, then decide joint scale.**
   The defined theory reconstruction is closed, not the whole repository's P1-R.
   Review a demonstrated redundant ownership/coupling problem across its affected
   chain; qualify any Python/native change on the complete consumer. Do not
   replace this with a language-wide rewrite, file-count deletion programme or
   another core reset. The [current whole-checkout census](../STATUS.md#current-code-state)
   remains above the agreed joint ceilings. Other owners finish their agreed
   responsibilities; then assess actual structure and scale together, preserving
   necessary mathematics and tests. End obsolete source/storage dependencies when
   their real consumers finish. Current instructions must match the accepted
   source; do not rewrite historical findings into current authority.
5. **Conclude joint release acceptance when its inputs are ready.** Join affected theory
   qualification, public capabilities, original reads, current documentation,
   storage disposition and actual receiving. When other owners' agreed packages
   and E2E are ready, full-chain coordinates joint structural/scale and M3
   acceptance. Theory co-reviews changed category meanings; it does not assume
   numerical readiness, take over lattice/numerical implementation or waive
   repository constraints. A new category is not a framework-release gate.

The [research-entry and route-choice boundary](design/theory-development-execution-plan.md#research-entry-and-route-choice)
remains a later design question: thin entries must not force enumeration or
symmetry/LLM search. Existing qualified integrations remain usable. Neither a
new launcher nor a decision between domain-local and shared entry is a condition
for reopening or re-closing this completed core unit.

Apply the [finite-unit criteria](design/theory-development-execution-plan.md#finite-transition-to-the-first-release)
to a demonstrated scientific-correctness, research-usability or structural gap
before selecting more implementation. Independent high-rank/genuine-multiplicity
research can continue while other owners work. A case's next theorem, rank
increase, local optimization, contributed campaign or unchanged test is not
an automatic first-release duty. Mathematical/performance and Python/native
work serves an affected whole path, not a language-wide rewrite. Preserve
useful DSH transport, grants, accounting and feedback while mathematics and
category reads remain independent of the host and constructor catalogue.

Numerical readiness remains user-notified; do not poll unchanged owner heads,
rerun closed qualifications or use a new mathematical result as a release gate.
Review new shared behavior when there is an actual receiving change.

F-R2's supplied-witness automatic input and its independently reviewed
publication are complete through #143, followed by #144's bounded reader
replacement; [current status](../STATUS.md#receiving-and-shared-baseline)
records the receiving sources. Do not reschedule this closed delivery.
Qualify later changes only for their affected consumers and claims. Numerical
methods co-reviews consequential observable conventions and applicability.
Reuse existing supplied-output and automatic-path evidence at its actual scope;
do not redevelop transport, the producer or unchanged proofs. Full-chain's
scientific purpose remains consequential lattice construction and
feedback-driven research.

In parallel, each owner develops a concrete P1-R responsibility replacement
where justified. The bounded F-R3/F-R4 trace and checked-input replacement
now have a passing theory co-review and are published through #144,
without treating them as a sufficient whole-repository contraction.
Numerical capability development and #136 scientific acceptance proceed
independently. The [three-session discussion](reports/theory-p1r-owner-handoff-2026-09-30.md#three-session-discussion-evidence)
has produced an explicit owner/implementation handoff at `18f7f92f8`, not a
promise to close the whole source-count gap. The approved order is now to
complete the justified owner implementations and actual consumer receiving
first, then make the joint scale decision from the resulting code and measured
outcomes. Keep the existing constraints; do not make that decision a prerequisite
to implementation or trade away science to meet a count. Final qualification
joins the required capabilities and actual consumers on the release candidate; it does
not import every contributed campaign or require another numerical campaign
merely to check an interface.

The #93/#94 P0 repair is merged through PR #96. The
[post-#96 delivery boundary](reports/theory-incremental-receiving-2026-09-24.md#post-96-delivery-batches)
now has [independent acceptance through the later research tools and scoped records](reports/theory-receiving-closeout-2026-09-29.md#publication-receiving-reconciliation--2026-09-30).
Do not repeat those completed receiving units. Review later scientific records separately
and qualify actual consumers of the [co-reviewed F-R2 interpretation connection](reports/theory-receiving-closeout-2026-09-29.md#theory-co-review-of-f-r2)
under the theory-producer/full-chain-consumer allocation. Required interface instructions travel with their code;
this is not a reason to postpone all documentation until the last batch.
The published storage PR #99 is [received locally by theory](reports/theory-incremental-receiving-2026-09-24.md#theory-receives-main-99--2026-09-28);
it does not accept the later theory delivery in the other direction. Receiving
work does not block independent capability qualification or a theory-owned
structural improvement, and none of these batches
establishes sufficient whole-repository refactoring or release qualification.

<a id="next-execution-sequence"></a>

<details>
<summary><strong>P0–P2 delivery sequence and acceptance</strong></summary>

### P0–P2 delivery sequence and acceptance

The sequence above records the closed theory unit and orders remaining work.
The following rows allocate continuing capability duties and joint closeout;
they do not reopen completed theory cutovers, require finishing all P1-A before
P1-R or delay actual receiving until the final joint batch.

| Priority/responsibility | Delivery | Completion evidence |
| --- | --- | --- |
| P0: affected correctness/baseline | Repair demonstrated defects and receive relevant shared changes without losing either owner's work. Correct instructions affecting the selected claim before using them. | Complete affected positive, negative, operational and original-read controls on the actual combined source; appropriate ordinary gate and task-writer reconciliation. An unrelated receiving wait is not a P0 blocker. |
| Shared Worker lifetime (#171 / #213 / #216) | Closed through merged #216; retain the original receiving evidence. Review future changes at their actual owning boundary. | Python owns admission, request identity, interruption and process liveness; the adapter owns startup/release and observation. No lattice-product dependency, second registry or scientific deadline. |
| Full-chain: lattice and numerical receiving | Main contains #211, #224–#232, #235, #239/#240, #242, #244/#245 and #253/#254. The bounded [joined lifecycle receiving](reports/fullchain-lifecycle-receiving-2026-10-12.md) closes #234; the final theory #255 handoff is independently received and merged. Continue consequential lattice construction and parameter feedback. | Preserve blind numerical inputs, explicit physical conditions and original products. A late invocation failure does not invalidate a validated product; interruption still prevents dispatch. Scientific release #136 remains separate, and original research sources are not hotpatched. |
| Shared remote research access | PBS command correction #252 and local-command environment correction #258 are independently received and merged; bounded thin access #247 is closed after #259/#314/#315/#316 and actual role/reconnection receiving. Next receive #346 per-command placement and #246 physical-capacity/accounting at actual callers, with separate theory/numerical environments. #251 is closed without merge; theory/numerical thread qualifications retain their received scopes, including closed numerical #248. | Actual compute observations, admission serialization, effective limits and predicted demand remain distinct. Qualified native jobs survive agent/connection loss. No second scheduler or repeated submission to work around a site refusal; local scientific work continues. |
| Shared local command ownership (#519) | The selected Linux implementation checkpoint adds an explicitly configured PID-namespace owner to common C. It registers the owner before payload execution, preserves native command exits, retains occupation for surviving descendants and preserves original-job re-entry. Actual raw-C/Files lifetime controls, command comparisons and native startup/stop regressions qualify the selected runtime. | Review and adopt this scoped implementation separately from arbitrary macOS descendants, cooperative group-only originals and PBS/site termination semantics. Existing scientific sources and jobs remain unchanged; this component does not close #519 or the scientific release. |
| P1-A/P1-R: verifier corrective unit | Closed in #164 with independent review and actual consumer receiving; retain the [finite verifier criteria](design/theory-development-execution-plan.md#complete-verifier-path-qualification) for an affected future change, not another automatic audit. | Analogous causes have dispositions, complete feasible paths preserve mathematics and evidence, and costs are measured without a whole-proof speedup claim. Joint release still needs the other owner packages and structural/scale decision. |
| P1-A: research capability | Close missing or insufficiently qualified capabilities in the declared high-rank/genuine-multiplicity chain through the [allocation below](#p1-a-allocation-framework-capability-and-research-validation). Use representative research to discover limits and test repairs; reuse adequate existing evidence. Deliver qualified tools through the [existing packet](reports/theory-incremental-receiving-2026-09-24.md#receiver-quick-start), separately from independent scientific results. | Actual proposal/task/worker consumption of complete NF/NFR, retained mathematical inputs, informative failures, authorized revision, fresh proof and scoped comparison/retention. Preserve zeros, multiplicities, exact fields, bases and unknown identity. A constructor/export alone is not integration; completing a new case is not an additional acceptance condition. |
| Same unit: mathematics/performance | Address a demonstrated capability/cost gap or investigate an unknown framework limit. Prefer structure, support/grading, field/basis choice, block decomposition, exact elimination and sufficient certificates to a longer naive CAS sweep. Python owns control/evidence; qualify a native replacement on its whole consumer. | Preserve all predicates, zero strata, embeddings and failure meanings. Measure complete construction/conversion/proof/identity/read costs and meaningful internal progress under the execution host's authorized allocation and time-first policy. Discharge every premise of an adopted reduction. A neutral or failed alternative may close the experiment; it does not require another optimization. |
| P1-R: agreed reconstruction line | The published theory cutovers and finite verifier correction are concluded under their [bounded reconstruction criteria](design/theory-development-execution-plan.md#finite-transition-to-the-first-release). Other owners finish their domain units; theory reviews changed category meanings. | Preserve qualified science/retirements and address any reproduced affected defect, without another core reset. Joint closeout must meet all five conditions and resolve the scale obligation. Unrelated families or optimizations do not reopen a completed theory unit. |
| P1: continuous receiving | Review and receive coherent scientific/method, refactor and shared-document increments locally in dependency order through the existing packet. Do not wait for all P1-R or create a PR per source commit; publication follows the [complete-cutover boundary](FULLCHAIN_PARALLEL_WORK.md#pr-scope-boundary). | Full-chain checks actual combined category/task/worker consumers and records its accepting source; numerical co-reviews affected physical meanings. Method completion, integration and publication remain separate. Sender tests and baseline synchronization are not receiving. |
| P2: claim-required controls/issues | Maintain bounded enumeration, selected source-native/external comparisons, independent assurance and real repairs at their [routed scopes](#remaining-task-ledger-routing). Reconcile DSH operation meanings with full-chain. | Every advertised claim has its required evidence or an explicitly approved scope change. Preserve finite denominators and distinguish exact equivalence, decimal compatibility, missing evidence and source errors. No automatic higher-rank/three-DB census or issue-driven framework. |
| P2: all-active documentation | Theory completes the existing [inventory's semantic review](reports/active-documentation-inventory-2026-09-24.md), including maintained guides, designs, skills and examples; other owners co-review their meanings. | Current instructions match actual owners, domains, commands and receiving. Replace stale text, preserve historical records, and review the combined result before publication. An inventory or link check is not semantic approval. |
| M3: joint closeout | Reconcile all [release capabilities](#release-nodes), P1-R conditions, retained scoped obligations and actual downstream use on the release candidate. | Normal G0/G1 and only claim-required additional assurance; original reads, independent evidence, current docs, actual receiving and storage closeout. Remote publication and M4 product/DB activation require separate authority. |

<a id="p1-a-allocation-delivery-and-question-led-research"></a>

</details>

<details>
<summary><strong>P1-A allocation: framework capability and research validation</strong></summary>

### P1-A allocation: framework capability and research validation

P1-A has one development objective: a usable, scientifically qualified research
package at the declared release scope. Its reusable mathematical tools support
method invention/revision as well as deterministic calls; a fixed constructor
menu is insufficient. Complete categories, scoped mathematical findings and
method implementations are distinct scientific products. The
[implementation/receiving boundary](design/theory-development-execution-plan.md#implementation-and-receiving-ownership)
keeps lattice construction, cross-domain comparison and numerical research with
their owners; needing category semantics or theory co-review does not transfer
their implementation into P1-A. Research is an essential
means to expose unknown limitations, develop reusable mathematics and test actual agent use;
it is not a coequal obligation to settle scientific questions. A study can
start before a particular bug or production consumer is known. State what it
will teach about the framework and when that inquiry ends. Reuse the existing
matrix verifier and adequate method studies rather than repeat known-case
demonstrations or demand novelty.

Select a capability gap, qualification uncertainty or practical limitation
using the [shared decision rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review).
When research is the appropriate test, choose a concrete question and available
input or complete parent, not a campaign across every family. Check relevant
primary literature and retained evidence: construction/existence,
classification/equivalence and executable complete exact F/R are different
questions. State the framework benefit,
necessary dependencies, strongest applicable deterministic method and ending
or reconsideration condition in the existing checkpoint. This is developer
allocation, not a new registry, approval step or runtime search quota.

Current theory continuation pairs independent research with the
[novelty-informed investment rule](design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research):
close sufficient known-object controls instead of automatically enlarging
them. In parallel, receive whole-host grants, allowed destinations and the
actual exact runtime through the shared execution owner under #346; do not
build another submitter or take over #344 P&D. Local light research need not
wait for that receiving, and closed theory reconstruction remains closed.

The user-requested [modular-data and R-symbol inquiry](reports/modular-data-r-symbol-study-2026-10-04.md)
is complete at its reading/convention scope. Its primary project use is
independent mathematical support for later theory-observation comparison;
full-chain bridges actual products, while numerical development is unchanged.
The [operation boundary](design/theory-development-execution-plan.md#modular-data-and-r-symbol-literature-inquiry)
does not inherit old comparison protocols. A selected R-normal-form research
method remains an optional further use, not general F completion or a measured
production speedup. No automatic constructor/classification campaign or new
release prerequisite follows; remaining P1-A/P1-R obligations keep their scope.

| Possible research vehicle | Framework-development selection boundary |
| --- | --- |
| Available parent or construction | A concrete high-rank/genuine-multiplicity question that probes expression, construction, verification, feedback, comparison or reusable method support: for example, a compatible braiding, algebra/local-module construction, symmetry action or exact obstruction. Select the shortest justified test of the framework need; name unavailable prerequisites. These examples neither promise general operation support nor require implementing every operation. |
| Bounded exploratory leads | Near-group, generalized Haagerup--Izumi/subfactor and related constructions can reveal limits not exercised by known controls. Name the framework uncertainty and a finite study boundary. Retain contributed results and negative evidence; neither larger parameters, a new campaign nor an unfinished center calculation automatically becomes the next development task. |
| Controls, parents and method sources | Known group representations, twisted doubles, standard quantum-group/WZW examples and constructions within established classification ranges, including selected zesting or extension cases. Reuse them for a named qualification or method gap; distinguish family membership from a proved identity of a particular output. Do not count another known example as novelty or repeat a saturated model comparison. |

Gauging, condensation, extensions, higher-Lie constructions and zesting are
possible methods or questions, not a mandatory first-release checklist.
A moderate-size genuine-multiplicity question can be more informative than a
larger known case. Neither this preference nor a family label predicts novelty.

Execute the selected question through the ordinary proposal/data/program,
necessary completion, exact verification, feedback/revision and retention
owners. Compare direct complete data, formulas/programs and structured methods
only where the question needs that comparison; do not run every arm by default.
A complete category, scoped proved obstruction/structural result or clearly
diagnosed unresolved outcome can end the study. Then decide whether the
framework need is resolved, requires a specific repair or is outside release
scope; do not automatically follow the next mathematical dependency. Timeouts,
failed ansatze and unsupported inputs still do not prove nonexistence. Count a
result as reusable capability only after actual consumer qualification. A study
finding that existing tools suffice can close without a code change.

Mathematical reductions, performance work and Python/native changes serve that
capability inquiry or a concrete structural need, not a standing optimization
queue. Assess the affected complete path and preserve full predicates, exact
premises and cost accounting. Mathematics used to accept, reject or reduce a
calculation must be proved at its stated scope; calling research optional never
waives a relied-on proof. Independent results and campaign contributions remain
attributed scientific records. Absorb a method or implementation for a concrete
scientific or execution responsibility, integrating with or deliberately
evolving the shared chain rather than importing a campaign's framework,
dependencies or agenda wholesale. No discovery is required for M3, and one does
not discharge receiving, maintainability or physical claims. Runtime agents
remain free to pursue their authorized scientific questions; this policy
governs development work, not their research choices.

</details>

<details>
<summary><strong>Sustained execution and self-review</strong></summary>

### Sustained execution and self-review

Use the existing [scientific-focus rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review)
when selecting work or an experiment, and when evidence, dependencies, cost or
scope change that choice. Name the framework outcome and any research question
used to test it, the reason for the choice, whole-path value and
ending/reconsideration condition in the checkpoint. Then choose continue,
conclude, defer or switch from evidence.
Do not add a reviewer agent, audit framework or per-edit gate.

Reuse the [first-release evidence reconciliation](reports/theory-incremental-receiving-2026-09-24.md#first-matrix-release-evidence-reconciliation--2026-09-26)
and [bounded theory audit](reports/theory-scientific-architecture-review-2026-09-25.md).
Their closed checks are not a queue to rerun. Review an affected claim at a
material change and the combined chain at release, rather than inserting
another all-repository audit ahead of independent capability work.

A new model study needs a named unanswered question, allowed information,
complete output profile, strong mathematical baseline, resources and accounting
for every success, duplicate, failure and unresolved result. No fixed LLM share
or advantage is promised. Follow the [case-study policy](design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research):
experimental code cannot approve itself, alter trusted acceptance, shared main
or completed DBs. Useful methods must reach actual consumers before being
claimed as reusable agent capability; independent research remains valuable
at its own stated scope.

The [historical whole-owner review](reports/p1r-release-target-review-2026-09-21.md#whole-owner-replacement-decision-input--2026-09-26)
identified a joint structural/scale gap; it is not an instruction to reopen the
subsequently completed theory reconstruction. Other owners complete their agreed
implementation and receiving before the joint decision. Evaluate those results
by concrete ownership, data flow, usability and extension needs, not a reduction
quota. Reorganization or a needed interface may be useful without deleting
files; smaller counts or hypothetical savings alone do not establish acceptance.
Preserve needed mathematics and independent assurance, and coordinate rather
than overwrite other owners.
Raise a demonstrated scope/ceiling conflict explicitly; do not relax targets
or delete science to make the arithmetic fit.

Receiving continues alongside development. Pending acceptance blocks only its
dependent integration/release claim, never unrelated useful theory work.
Deliver only the affected later delta, record actual accepting commits, and
reuse unchanged qualification. The [current packet](reports/theory-incremental-receiving-2026-09-24.md#receiver-quick-start)
and [status](../STATUS.md#receiving-and-shared-baseline) own that cutoff.

#### Current scientific question and closed dependencies

The nonintegral rank-12/multiplicity-two Haagerup center remains a **deferred
optional research lead**, not the default next allocation or a new M3 gate.
The [existing study](reports/splitting-basis-pentagon-study-2026-09-21.md#exact-cubic-root-transport-of-a-noninvertible-quotient)
retains finite algebra/action maps, selected associators and field transports;
full binary tensor maps and original-gauge F/R binding remain unproved.
The non-real reference and original-source necessary unitary obstruction are
not a full coherence or physical-qualification result. Resume only for a
selected framework investigation or separately chosen scientific study with its
shortest complete dependency and ending condition; the latter does not extend
M3. No automatic all-pairs or generic large-pentagon sweep follows.

The R-on-proved-NF method extension is also [deferred on actual run costs](reports/method-development-loop-2026-09-17.md#fixed-nf-braiding-consumer-cost-decision--2026-09-27).
The dependent-R owner already exists. Reopen the method coupling for material
repeated-NF cost or a demonstrated missing consumer, preserving exact parent/
gauge and full fresh verification whenever NF changes.

Closed dependencies stay closed at their scopes:

| Reusable evidence | Boundary for further work |
| --- | --- |
| [Scalar/R4/Z5/Z14 and affine/matrix controls](../STATUS.md#scientific-state-by-lane), [received matrix/method batches](reports/theory-high-multiplicity-receiving-2026-09-25.md) | No automatic repeated model study, old worker restart or surrounding census. |
| [Near-group source proof and generated-method consumer](reports/source-question-admission-audit-2026-09-11.md#public-source-theorem-proof-and-generated-method-consumer) | Selected Z17 complete NF does not supply R, general identity, novelty or a new family theorem. |
| [Original-parent quotient construction](reports/fusion-closure-and-single-construction-2026-09-13.md#nonzero-public-operation-qualification), [A–E receiving](reports/theory-incremental-receiving-2026-09-24.md#quotient-and-comparison-receiving-acknowledged-by-theory), [affine local modules](reports/theory-search-campaign-review-2026-09-22.md#nonpointed-local-modules-of-the-affine-category) | Selected gauging and supplied-algebra results are not general gauging, orbifold, physical realization or a need for a new eigensolver. |
| [Execution-owner retirements](reports/theory-execution-owner-contraction-2026-09-15.md), [scalar contracts](reports/theory-contract-redundancy-audit-2026-09-23.md#scalar-verification-record-and-bounded-consumer), [source extraction](reports/theory-search-campaign-review-2026-09-22.md#source-extraction-without-temporary-replay-artifacts) | Replaced protocols are not pending cuts or the remaining whole-gap budget. |
| [Rejected scalar-format migration](reports/theory-contract-redundancy-audit-2026-09-23.md#scalar-input-retirement-rejected-on-complete-path-cost), [same-call image reuse](reports/splitting-basis-pentagon-study-2026-09-21.md#same-call-coefficient-image-reuse-not-adopted) | Reopen only with a new measured reason, not because the local mechanism is possible. |

The [Agentic Theory Research Campaign (2026-09)](reports/theory-search-campaign-review-2026-09-22.md#research-system-milestone)
remains attributed research, not merely a bag of inputs. Original search,
review, adopted mathematics/tools and receiving stay distinguishable in
[commit/PR history](reports/theory-search-campaign-review-2026-09-22.md#commit-and-pr-history);
no published-history rewrite is needed. S13 selected validity and all fifteen
S16 complete rank-22 proofs/finite partition are closed. Literature identities,
wider coverage, novelty and 213 Boolean census assertions remain separately
unresolved; known-family membership or semilinear transport is not complex-linear
braided equivalence.

General gauging/orbifold, broader constructions and general matrix physical
interpretation require their own premises and consumers. A menu label, selected
example or installed optional package is not that capability. Preserve received
pointed interpretation without reopening numerical implementation. The
[task routing](#remaining-task-ledger-routing) keeps these obligations visible.

</details>

</details>

<details>
<summary><strong>Parallel category-to-lattice development</strong></summary>

## Parallel category-to-lattice development

Full-chain development prioritizes useful general interacting-lattice research
that automatically reaches and presents scientifically informative points for
human assessment or guidance. The existing construction/check/study/comparison/
decision loop supports that objective. Known
verified categories and qualified execution routes are sufficient to start new
inquiries while independent numerical and theory capability work continues.
The [publication baseline](reports/fullchain-publication-baseline-2026-09-16.md),
[symbolic receiving](reports/symbolic-closeout-review-2026-09-15.md) and
[precision correction](reports/numerical-coordinate-roundoff-receiving-2026-09-23.md)
retain their producing scopes; they are not uncompleted publication prerequisites.

The full-chain milestone covers its owned construction, independent-check,
blind-input, interpretation/comparison, feedback and common execution consumers.
Theory retains category mathematics and scientific co-review; numerical methods
retains solvers, state/manifold preparation, MES and measurements. Receiving those
deliveries does not transfer their development queues. The current sixteen-input
[numerical release criterion](#first-release-benchmark-and-publication-boundary)
and theory's [first matrix research release](#first-matrix-research-release) remain
separate parts of joint acceptance. A completed full-chain development unit,
an honest unresolved study or passing CI does not establish the whole release.

Advance two full-chain objectives concurrently: develop general proposal,
construction and search capabilities, and consume scientifically valuable
candidates. Real candidate studies test the common loop and guide useful tool
improvements. Prioritize a candidate's next discriminating question from its
evidence, uncertainty, expected information and alternatives; elapsed investment
or historical inclusion alone does not select more computation. Reuse matching
Hamiltonian/condition evidence across histories while keeping distinct physical
mechanisms and research questions available.

Qualify the [scientific-progress objective](design/lattice-proposer.md#scientific-progress-and-expert-intervention)
from actual trajectories and delivered evidence. Evaluate the value and timeliness
of positive leads, scoped adverse findings and consequential research choices,
together with elapsed research time, computational cost, reuse and the substance
of human input. Activity, automatic continuation, completed inquiries and fewer
interventions alone do not demonstrate better research performance.

In particular, inspect whether credible positive evidence was recognized,
communicated and given a justified next disposition. Missing or suppressing such
a lead through an unnecessarily strong phase-confirmation threshold is a
capability failure even if receiving and search control work correctly. Establish
that diagnosis from evidence available at the decision, not hindsight resemblance
to a successful model. A useful adverse result or justified pause can qualify its
own research function; it does not demonstrate positive-lead recognition or
discharge a required positive benchmark. Use existing records rather than a new
per-turn score or checklist. General instruction improvements require observed
research behavior and transfer; prompt exposure and software tests alone do not
qualify them. The agreed first-release scientific obligations remain unchanged.

At work-unit checkpoints and before choosing or launching a numerical inquiry,
apply the [incremental receiving boundary](FULLCHAIN_PARALLEL_WORK.md#incremental-numerical-receiving-and-adoption).
Use qualified owner updates where they answer an actual candidate's gap; keep
diagnostic proposals and still-pending qualifications explicit. A complete
numerical development goal is not a prerequisite to using an accepted delivery.

Select work in this order, with candidate studies, affected-route repairs and
other-owner receiving in parallel rather than as a whole-repository serial queue:

1. Pursue distinct new construction questions and deepen selected valuable
   candidates using shared historical results, failures and experimental methods
   when relevant. Complete comparison and original-proposer receiving for
   delivered results before duplicating their calculations. At each scientific
   checkpoint assess the information expected from continuing and weigh useful
   alternatives when available.
   More computation can be justified; uniformly smaller budgets, process counts
   and stored methods do not establish efficient search or consequential reuse.
   Existing retrieval and role interfaces support this work. Add general tools
   only for a demonstrated scientific or execution need, without a new controller.
2. Repair reproducible shared defects on their affected paths and adopt reviewed
   capabilities in new callers. #519 retains the actual confined-consumer
   completion repair and deployment adoption; #531 retains supported upstream
   error preservation. #540 retains separate blind/comparison-owner integration.
   #514 retains its scoped diagnosis. The remaining exclusive-placement check in #346 does
   not block ordinary shared searches or justify whole-node reservation.
3. Receive numerical state/manifold/measurement improvements and their actual
   comparison/feedback consequences. The historical seventeen-input numerical package has
   scoped receiving, with feedback-assisted 208-B distinguished from the sixteen
   original-inquiry acceptances; #136 retains joint release. The bounded #328 positive
   qualification and distinct transfer are now received; preserve their original
   source and finite scope rather than automatically requiring another larger
   solve. Numerical owns algorithms,
   method selection and state quality; full-chain owns the input, execution and
   consumer boundaries. Co-review #545's original-question and stopping diagnosis
   at that boundary before adopting any proposed guidance repair. No fixed
   ED-first or compulsory DMRG route is introduced.
4. Receive the [completed fixed bridge co-review](reports/theory-affine-bridge-coreview-2026-10-25.md)
   under #336 where that correspondence is used, and record the consequence in
   the original inquiry. Explicit interpretation and finite consequences are
   already received; missing broader classification does not prevent exploratory
   construction or make a general fusion/braided category a modular bulk target.
5. Complete defensible historical dispositions and missing original consequences
   under #333. Historical products are evidence, methods and possible consumers,
   not an automatically renewed experiment queue. A further calculation needs
   its own scientific value and ending condition; preserve unresolved questions.

The earlier finite #462/#464/#326/#327/#495 and one-method #298 obligations remain
closed at their accepted scopes. The [current #336 reconciliation](https://github.com/TanTsiChen/autoTQFT/issues/336#issuecomment-6386818719)
distinguishes qualified finite reuse from unqualified broad autonomous selection.

The executable chain connects LLM-guided symmetry/structured category proposal,
necessary completion and strict verification, lattice proposal, staged numerical
assessment and feedback. Qualify its scientific usefulness under the objective
above, rather than treating loop closure as the final deliverable.
Its scientific evidence can support the intended
low-energy TQFT, another legitimate TQFT or a different physical explanation,
with counterevidence and unresolved outcomes preserved. Known verified
categories suffice; neither a novel category nor a favorable phase is required
to qualify the implementation.

Complete rank/ring enumeration, including its agent/system design, is outside
this increment. Its theoretical or computational difficulty does not block
this development. Each accepted candidate still needs complete verification
for its asserted profile. Physical TQFT interpretation remains distinct from
category validity, and numerical inference remains distinct from either.

The current shared baseline and later receiving are recorded in
[status](../STATUS.md); PRs #41 and #42 remain earlier published milestones.
Start new work from the accepted receiving baseline under
the [working agreement](FULLCHAIN_PARALLEL_WORK.md), selecting a separate
development branch only for an independently owned task. Earlier publication
and proposer/C/D copies retain their evidence and local dependencies but no
longer select new integration work. Reconcile later deltas against their
declared baselines and preserve other worktrees and completed evidence.
Reconcile theory/numerical changes at the selected consumer boundary rather
than importing an ongoing refactor wholesale. Computation, verification and
runtime information access retain their respective owners.

Reuse the [lattice v2 release](design/lattice-model-v2-release.md),
[category input exporter](design/category-proposal-input.md),
[proposal binding](../prototype/autotqft/realization/proposal.py) and
[physical-only numerical input](design/numerical-input.md). The initial
[DSH authoring connection](design/lattice-proposer.md#executable-authoring-connection)
now provides prepared inputs, draft writing, definition checks, frozen proposals
and feedback decisions, with separate numerical and comparison sessions. Bounded
actual-model pilots do not establish general research yield or qualify future
arbitrary-code execution; see the implemented scope in status.
The [reference study](reports/full-chain-reference-study-2026-09-08.md) and
[cyclic-double sample](design/examples/cyclic-double-proposal-review.md)
provide bounded controls. Detailed implemented coverage belongs in
[status](../STATUS.md), not a second list of unfinished interpreter tasks.

The following priorities apply to this integration line and do not reschedule
independent theory workstreams. Work through two completion boundaries:

- **Integrated research episode:** one supported category proposal route reaches
  a complete verified record, a qualified physical target, an actual LLM lattice
  proposal, independent checks, a computed study with declared hypothesis
  exposure, frozen comparison and
  inspectable feedback. Small existing consumers can qualify these connections;
  inconclusive finite-size evidence remains inconclusive.
- **Scientifically useful ED study:** a justified size/geometry series uses a
  qualified low-energy consumer and independent execution, with explicit
  spectral coverage, manifold splitting, exterior gaps, uncertainty and an
  actual assessment of scaling adequacy. A completed small handoff does not
  satisfy this boundary. The result may support, challenge or leave unresolved
  a candidate; favorable target agreement is not a completion requirement.

The bounded A and B handoffs and the
[integrated E connection](reports/integrated-research-episode-2026-09-09.md)
are complete for their qualified routes. E reopens the actual category/proposal
inputs and two new numerical/comparison/feedback rounds; the first recorded
continuation caused an executed blind follow-up. These small allocations do
not satisfy the scientifically useful ED boundary. C's local backend is connected
through individual numerical experiments. D's reviewed low-energy modules and standalone
producer/reopener are qualified through C; the optional mixed study policy now
connects partial-spectrum semantics to the shared role and blind history. C/D gate long
calculations and the second boundary.
The letters below identify work packages, not new modules, schemas or agent roles.

The [parallel work handoff](FULLCHAIN_PARALLEL_WORK.md) assigns E/F/G coordination
to full-chain integration and C/D maintenance to numerical methods, alongside
the independent theory session. Concrete F sizes, solve scheduling and initial
analysis belong to isolated numerical roles, not the target-aware development
session. The temporary C review is closed after its accepted handoff; its execution
capability remains maintained. Shared consumers have one integration owner.
Apply the [handoff completion criteria](FULLCHAIN_PARALLEL_WORK.md#starting-and-closing-work):
method delivery, receiver-qualified integration at a recorded accepting commit,
and actual publication are separate task states. Proposed public-contract
improvements follow reviewed acceptance, not a permanent interface freeze.

| Priority / dependency | Work | Reviewable completion boundary |
| --- | --- | --- |
| A / P0, complete for the qualified routes | Connect category proposal, verification feedback and physical interpretation | The [actual finite-symmetry episode](reports/category-program-proposal-handoff-2026-09-08.md) reaches retained category evidence and a complete lattice-proposer input. Immediate duplicate feedback informs a subsequent proposal. The strict and opt-in fourth-root pointed-V4 interpretations preserve complete input and conditional predictions; the [changed-associator episode](reports/construction-applicability-results-2026-09-10.md) qualifies the latter through actual research and checks. Broader domains still need their own qualification. |
| B / P0, complete for the fixed-source control | Follow open lattice proposals through separate checks | The [checked revision episode](reports/proposal-check-feedback-and-revision-2026-09-09.md) connects the actual category input, an explicitly injected honeycomb transcription defect, independent check feedback, an actual LLM revision and fresh independent rechecking. Original failures and mechanism nonresults remain visible. This qualifies the connection; general formula checking, additional physical constraints and complete effective-model calculations require their own scientific work. |
| C / P0, minimal local job tool qualified | Preserve usable allocation, observation and durable execution | The [minimal C review](reports/minimal-numerical-execution-review-2026-09-11.md) qualifies explicit CPU/memory admission, private resident-memory credit, deferred requests, independent job lifetime, controls and unchanged collection through the shared consumers. Agents/harnesses own reviews and drivers or existing batch backends own cross-job dependencies. Future behavior needs qualification for its actual workload; a generic scheduler or inference service is not a pending milestone. |
| D / P0, bounded method qualification and integration complete | Qualify reliable low-energy gap assessment and adaptive state/subspace selection | The [reliability receiving review](reports/adaptive-ed-reliability-receiving-2026-09-10.md) integrates separate spectral support and state precision, normalized counted spans, bounded recovery and generated counterexample qualification. Its predecessors retain their original outcomes. Applicable exact counts and generic empirical coverage remain distinct; universal coverage and broader operator domains stay open. Numerical methods owns the continuing qualification cycle. |
| E / P0, complete for the bounded connection | Reopen a complete research episode and its executed continuation | The actual category/proposal/check inputs join two new blind-study/comparison/feedback rounds. Both decisions are continue; the first caused a fresh study, while the second remains research intent beyond the allocation. All original outcomes remain inspectable. Scripted controls also cover stop, required revisions, changed-model checks and rejected history injection. This completion is not useful scaling or phase evidence. |
| F / P1 physical-evidence milestone; can use retained candidates | Obtain and assess scientifically useful finite evidence | Execute the numerical side's justified size/geometry study, retain splitting and gap series with uncertainty, and assess competing interpretations using applicable qualified local/correlation/entropy and modular evidence. ES/counting is outside first-release standard measurements. Record unavailable coverage and sensitivity of the analysis. This is the second completion boundary, not a universal test for a topological phase. |
| G / first P0 research connection complete; broader research and measurements remain | Improve research and discriminating measurements | The [open research episode](reports/open-lattice-research-and-scoped-stop-2026-09-09.md) connects arXiv retrieval and confined diagnostics, retains a pre-submission stop and independently checks its scoped mechanism failure. Use that criticism to investigate a different mechanism/constraint and qualify generality incrementally. Further tools follow actual gaps. Applicable TEE, modular/chiral routes and target-aware raw-state reanalysis retain their separate prerequisites and later measurement scope. |

The [post-qualification capability audit](reports/fullchain-post-qualification-capability-audit-2026-09-13.md)
separates working interfaces from autonomous construction, cumulative method
improvement and useful physical evidence. Its findings identify problems to
investigate, not a list of new components. Apply the
[minimal-machinery principle](../PROJECT_CONTINUITY.md#prefer-minimal-scientific-machinery):
preserve scientific and information boundaries while leaving research questions,
methods and exploratory order to the agents. Prefer existing tool composition,
simpler interfaces and removal of redundant requirements where they address the
actual obstacle. A weak scientific result alone does not justify another schema,
mandatory report, agent or workflow stage.

The completed
[category-conditioned cohort](reports/category-conditioned-reuse-results-2026-09-10.md)
retains scoped transfer, candidate proposals, independent checks and transport
failures. `T-FULLCHAIN-CATEGORY-CONSTRUCTION` closes that bounded increment,
not general construction yield. New cohorts preserve source exposure, adverse
controls and operational nonresults. New F data is useful feedback, not an
entry requirement for G/B research.

**Completed numerical-boundary increment.** The
[assembled release](reports/assembled-research-release-results-2026-09-13.md)
closes the declared developer-framework increment, including actual role runs,
feedback re-entry, numerical isolation and completed-study continuation.
Preserve its controls when changing an affected interface. A reproduced shared
correctness, isolation or evidence-loss defect takes precedence over capability
work; broad scientific coverage is not retrospectively part of that completed
release. Prior receiving, original failures and producing sources remain in
their reports and [status](../STATUS.md). The completed boundary increment enabled
explicit target hypotheses and preserved their input history.
The input/history/DSH and separate hypothesis-assessment increment is implemented
through `f5d87bfd`, with focused receiving, DSH integration and ordinary G0/G1
passing. Actual informed/no-packet episodes, a separate comparison and a bounded
construction follow-up complete; their final receiving is recorded in the
[increment report](reports/hypothesis-informed-research-2026-09-13.md).
Numerical raw-Hamiltonian, complete-path cost, cold recovery and sparse-storage
deliveries through `39559a7d` were received with original authorship. The ordered
units below record the completed increment's implementation order and regression
criteria. Continuing construction work follows below; this developer release
does not establish improved research yield or a microscopic phase.

<details>
<summary><strong>Numerical input policy receiving</strong></summary>

### Numerical input policy receiving

The [earlier receiving](reports/numerical-blind-policy-receiving-2026-09-13.md)
records the physical/default-input and retained-evidence controls on
`c7706ff2`, including its then-supported informed-input route. The current
[P0 correction](reports/numerical-test-strategy-retrospective-2026-09-26.md#p0-implementation-and-qualification)
qualifies strict new-research intake without supplied or unknown target
context through preparation, continuations, direct workers and the actual
launcher. The old informed-input route is not a current research option.
Original studies preserve their actual exposure and remain readable for
independent comparison. Current scientific scope and receiving follow below.

</details>

<details>
<summary><strong>Numerical research and independent target comparison</strong></summary>

### Numerical research and independent target comparison

New numerical research follows the
[physical-input boundary](design/numerical-input.md#responsibilities-and-limits):
complete Hamiltonian and physical conditions, a general question and available
resources, without supplied target answers or answer-bearing model names.
Research agents may develop hypotheses from physical evidence. Historical
informed studies remain readable for independent comparison; they cannot be
relabelled as blind research or used to supply target-aware continuation input.
The earlier hypothesis-informed input plan is no longer an implementation task.

The existing chain keeps numerical observations and target interpretation
separate. Numerical methods owns the solver, coverage, precision, measurement
and research-tool behavior; full-chain receives their public consumers and
coordinates lattice research. Scientific role boundaries do not require a new
controller or move numerical decisions into the lattice proposer.

1. Prepare neutral physical inputs and eligible original numerical history.
   Review descriptions, filenames and supplied references as well as structured
   identifiers. Preserve geometry, filling, symmetry, units and every physical
   term; recognizing the Hamiltonian does not replace numerical evidence.
2. Let the numerical role choose experiments, measurements, precision and an
   endpoint. Keep insufficient requested k, incorrect returned lowest-k states,
   state error, sector coverage and physical applicability distinct. An assumed
   q cannot establish a ground manifold or select a scaling form.
3. Compare frozen observations with original and alternative TQFT hypotheses in
   the separate comparison role. Preserve complete complex data, orientation,
   vacuum branches and contradictory observations. Equal measured predictions
   remain indistinguishable; a finite mismatch is not automatically a bulk
   refutation. Alternative predictions do not overwrite the original target or
   turn reused evidence into an independent confirmation.
4. Return the unchanged numerical analysis and separate comparison to the
   lattice proposer for a consequential research decision. Continuing an
   unchanged Hamiltonian does not require a fictitious model revision. A new
   numerical study retains its input boundary and chooses its own calculations;
   target-aware interpretation is not forwarded into its research context.

Use retained studies and focused actual consumer tests for unchanged readers
and arithmetic. General-task episodes qualify spontaneous planning and useful
feedback at their demonstrated scope. Incorrect supplied targets must remain
visible in comparison rather than manufacture numerical agreement. Source and
provider failures retain their execution meaning, independently of scientific
results. No exhaustive category search, repeated solve, universal gap-ratio
cutoff or compulsory high-cost observable bundle follows from a mismatch.
The numerical [development queue](#numerical-topological-extraction-release)
owns remaining numerical qualification; this section does not create a second
serial development queue.

</details>

<details>
<summary><strong>Continuing construction and supporting work</strong></summary>

### Continuing construction and supporting work

The earlier bounded P0 and P1-4/P1-5 interface increments are received.
[Matched construction receiving](reports/matched-construction-experience-2026-09-14.md)
retains the completed six-object episode and changed-category pair: both arms
pause without selecting a candidate, and the treatment does not retrieve the
added experience. The subsequent
[construction and method-use allocation](reports/lattice-method-evolution-2026-09-17.md)
does execute a retained coefficient program on a changed category, preserves
its domain refusal and derives a different qubit construction. This is
consequential program use and revision within a known construction lineage,
not cross-framework transfer or a causal yield gain. Broader capability
remains open.

The following order is a development allocation, not a research recipe for the
lattice proposer. The active tasks remain
`T-FULLCHAIN-MICROSCOPIC-TRANSFER` and `T-FULLCHAIN-F-2D-EVIDENCE`.

The [joint P1-R implementation map](design/fullchain-p1r-replacement-plan.md)
now combines the theory/numerical handoffs with actual full-chain call traces.
The independently reviewed F-R2 input join and bounded F-R3/F-R4 reader changes
are published through #143/#144. Continue consequential construction/parameter
research. Numerical #136 scientific acceptance proceeds in its own scope;
the joint scale decision follows the remaining owner implementations and
their consumer receiving. Neither is a reason to repeat completed theory
delivery or block useful independent lattice work.
F-R6 qualifies the selected combined candidate; a local consumer pass is not
whole-P1-R or numerical release acceptance.

The [hypothesis-selection allocation](reports/lattice-hypothesis-selection-2026-09-16.md)
completes P1-1 -> P1-3 -> P1-2 and its P1-4 review through an actual selected
candidate, blind numerical study, comparison and consequential research/check/
feedback. It obtains a scoped all-orbit finite-spin constraint and preserves
the unresolved physical target. The subsequent
[flux-penalty and orbital-field allocation](reports/lattice-flux-penalty-research-2026-09-16.md)
completes two independent-context checks and consequential feedback: changed
Hamiltonians have conditional finite selection/cluster bounds and an interacting
effective block, without a selected candidate. The next inquiry should address
an actual remaining physical premise or test a retained method in a distinct
useful setting. Repeating the excluded maximal-spin study, completed rank audit
or already checked perturbative bookkeeping will not establish improvement.
Keep original H0 numerical evidence separate from either changed Hamiltonian.
Broader historical-program transfer, construction yield and a new framework
remain open. Neither exhaustive nonflat analysis nor
complete analytic TQFT proof is a submission gate. Keep the reviewed size
domain and test/production resource distinction; numerical methods owns
qualified study representations, sizes and measurements. The theory-co-reviewed
[optional self-dual positive-ribbon profile](reports/self-dual-ribbon-receiving-2026-09-16.md)
now supplies conditional predictions for the unchanged negative-indicator
presentation through existing consumers. Select it explicitly for fresh
research inputs; preserve the positive-cup profile and historical comparisons.
The [general pointed profile](reports/pointed-interpretation-handoff-2026-09-22.md)
handles non-self-dual pointed inputs; its numerical and full-chain receiving
are complete and its scoped implementation is published in PR #63.
The supplied [matrix metric/ribbon profile](design/category-proposal-input.md#supplied-matrix-unitaryribbon-interpretation)
and its [automatic-input receiving](reports/fullchain-matrix-interpretation-2026-10-01.md)
cover qualified original-basis witnesses, including weighted metrics and
non-self-duals. Witness discovery and broader physical profiles remain separate
research needs. Their absence neither invalidates the category nor blocks
construction research. Reuse the existing interpretation and research-input
boundaries; the bounded consumer increment is independently reviewed and
published through #143.
The [explicit-scope handoff](reports/theory-interpretation-scope-2026-10-23.md)
removes implicit interpretation from fresh category-run preparation. Direct
mathematical callers select a profile; existing subject-bound interpretations
remain reusable. The finite pointed-fermionic comparison in #495 is adopted
through #498/#502; finite #495/#464/#462 receiving is closed. The original
category-driven construction consequences are received under #336. Its fixed
rank-11 bridge co-review is complete; full-chain receiving and the effect on that
dependent inquiry remain separate. Broader
construction and method-selection usefulness is continuing research. These duties
neither restrict theory to UMTCs nor require a general category classifier or
complete spin-TQFT reconstruction.
The separately received [fixed S3 fusion-basis normalization](reports/s3-normalized-fusion-receiving-2026-09-16.md)
makes fresh public output usable by the existing positive-cup interpretation.
Its receiving is closed; historical S3 research retains its original inputs.
The [positive-filter inquiry](reports/lattice-positive-filter-research-2026-09-16.md)
now uses the qualified output and both earlier research lineages through five
actual roles. It retains scoped gap/boundary mechanisms and consequential
criticism, then pauses without selecting a numerical candidate. The allocated
cycle and its P1-4 review are closed. The subsequent
[construction allocation](reports/lattice-method-evolution-2026-09-17.md)
defines and selects explicit S3 and qubit candidates and independently checks
their declared claims. S3 numerical planning yields three resource nonresults;
comparison withholds a phase judgment and lattice feedback derives a new,
still unqualified representation program. Qubit research completes three ED
jobs and seven measurements, with limited, non-exclusive target support and
honest finite-size/MES limitations. Consequential feedback proposes a separate
local-algebra bound. Both allocations and their P1-4 scientific review are
complete; the two new independent-check requests remain beyond their declared
research allocation. Next test a useful retained argument or pursue another
justified mechanism, rather than repeat closed finite tables or metric
reconstruction. Literal program use is observed; general method qualification,
cross-framework transfer and causal gain remain open. Complete ribbon proof
and a favorable candidate remain optional outcomes.

| Priority and work unit | Concrete work | Reviewable completion boundary |
| --- | --- | --- |
| P0-1: shared numerical baseline received | Published main `84d22b4a` includes PR #53, PR #57 and PR #58: correlation, entropy/source-quality, requirement-only estimates, and retained ED/MPS measurement execution with original-source collection and recovery. | Reviewed public consumers and original-evidence boundaries are received. The constrained nine-role E2E and scripted integration controls retain their scopes; neither qualifies general autonomous size growth or TQFT identification. Preserve original authors/evidence and replay later incoming ledger events through the writer. |
| P0-2: selected public category increments received | Splitting-basis delivery `461230b2` and named symmetry entry `804e85a3` pass [public receiving](reports/category-public-receiving-2026-09-16.md). Child-construction and complete-reader increments pass [receiving at b0e3035e](reports/subcategory-construction-receiving-2026-09-16.md). | Original records and actual lattice readers preserve complete data; affected controls and ordinary G0/G1 pass. No reconstruction on read, physical-profile upgrade or unrelated ongoing theory refactor. |
| P1-1: autonomous microscopic construction | Pursue an unanswered construction or correspondence question using a qualified category, explicit optional context and existing tools. | A defined candidate when justified, or substantive scoped progress/counterevidence about microscopic degrees of freedom, interactions, controlled regimes or low-energy correspondence. Neither a full analytic proof nor a selected candidate is compulsory. A research-only allocation does not close the capability objective. |
| P1-2: consequential method evolution | Retain, revise, combine or reject methods based on feedback; observe their use or reasoned rejection in a fresh relevant inquiry. | Useful changed construction steps or avoided errors. More notes, retrievals or tool calls alone are not improvement. A maintained tool requires a useful further application and independent qualification of its asserted domain. |
| P1-3: independent evidence and consequential feedback | Independently check selected construction claims. For a selected candidate, receive the numerical role's original observations before target/alternative comparison and execute the lattice proposer's justified next action. | Traceable effects on the model, physical hypothesis or next experiment; retain target failure, alternative phases, conventional/coexisting order and unresolved outcomes. The runtime numerical role selects unspecified sizes, methods and analyses within the caller's physical question through numerical-owner tools. |
| P1-4: review at complete boundaries | Assess microscopic progress, declared inputs, method use, failures and whole cost. Use matched controls when making a causal improvement claim. | A scoped keep/change/retire decision; distinguish supplied/recalled constructions, known-model reproduction, generalization and new frameworks. Test affected interfaces and reopen original evidence. |
| Parallel P1: receive coherent public capabilities | Numerical capabilities through PR #62 and retained-MES delivery `37e1ef56` are received. The latter and isolated theory `c563bf30` pass local [combined receiving](reports/fullchain-pointed-numerical-receiving-2026-09-22.md) on `5b719ff1`; those publication heads were separate. Receive later coherent useful changes at their actual consumers. Theory's complete matrix/generated-method and basis/proof output through `93f09330` is independently qualified on combined `aa874b4d`; later deltas need their own scoped receiving. | Full-chain owns shared joins and consequential feedback; numerical methods owns numerical semantics, direct consumers, convergence and cost. Theory owns complete-category mathematics and co-reviews interpretation changes. Apply the [PR scope boundary](FULLCHAIN_PARALLEL_WORK.md#pr-scope-boundary): unrelated owner work stays separate; necessary coupled consumers travel with their reconstruction. Complete ground-manifold discovery, thermodynamic identification and general causal learning remain open. C stays minimal. |
| Parallel F: useful physical evidence | Let numerical research select justified retained-state or size/geometry studies that discriminate remaining physical explanations. | Useful finite evidence with honest assessment of coverage, geometry, convergence and scaling adequacy. A physical research question is not automatically a numerical release obligation. |
| P2-1: measured maintenance | [Parent-CPU accounting is corrected](reports/fullchain-cost-accounting-2026-09-16.md). Fix further observed input/navigation costs when they matter to a scientific consumer. | Original request totals and method costs agree without double counting; historical child-only fields remain readable. No additional profiler or scheduler. |
| P2-2: broader scientific outputs | Exercise existing research/evidence indexes and add justified dynamics or platform-specific observables through their owners. Preserve coupled-wire, continuum/FQHE and effective-action routes. | Explicit physical mapping, applicability and provenance. Materials, analog and digital simulators remain distinct; material DFT and production DB activation stay later scope. |

The [2026-09-29 allocation](reports/lattice-construction-followthrough-2026-09-29.md)
closes its two research/check/feedback rounds and P1-4 review. It retains
source-specific local-kernel and finite-open-box spectral arguments, a corrected
region claim, all counterexamples and the justified research pause. Native
conversation recovery closes the observed interruption; it grants no scientific
authority. No candidate or new numerical study was selected. Next prefer a
consequential candidate/physical-study or coupling-region question over further
refinement of the same conditional table. Do not require an analytic
correspondence proof before candidate submission or impose a parameter scan.
Broad construction yield, method transfer and autonomous physical identification
remain open; later theory/numerical deliveries receive separate scoped review.

On published main `03681352`, including PR #60, PR #61 and PR #62, full-chain continues
**P1-1 -> P1-2 -> P1-3**, with P1-4 at complete boundaries and a bounded
receiving step for a coherent useful delivery. The
[post-PR #58 continuation](reports/lattice-method-evolution-2026-09-21.md)
answers the pending qubit local-algebra check, revises its method and receives
the independent follow-up. That allocation is closed with an operational pause
and unchanged numerical uncertainty. Do not repeat it or mistake it for a gap,
stability or phase proof. The next inquiry should test consequential method
transfer or address a materially different microscopic/correspondence obstacle,
including the S3 representation question or physical protection when justified.
Let the lattice proposer select the research step from original evidence;
retain other mechanisms and failed controls. The complete theory input and
optional-diagnostic boundaries are received through PR #60. Subsequent theory
research remains on its own publication head and does not block construction
research. The [post-PR #60 work unit](reports/lattice-construction-and-numerical-continuation-2026-09-22.md)
completes conditional S3 method transfer and the initial same-model numerical,
comparison and lattice feedback episode. Two further independent checks and
lattice proposer responses develop source-level common-kernel population and
non-overcounted energy bounds, then close with an operational pause. The
completed episode reopens on `3227378c` with 7,503 unchanged files. The observed
variance-centering cost is corrected, and all 340 combined numerical consumers
plus the original same-state measurement pass. Independent PR #62 review
then exposed optional-planning and capacity/scope-ordering defects. The
[joined repair on ad9f7c27](reports/pr62-numerical-review-repair-2026-09-22.md) passes
396 affected controls and unchanged original-evidence receiving. Follow-up
`8347d084` corrects the omitted partial-study test expectations, with all 34
selected controls passing and no production-code change. PR #62 is merged
after independent review. Subsequent numerical MES work and isolated theory
interpretation have separate receiving/publication records in the linked
reports. Select the next substantive inquiry from both retained research
archives without reopening that completed review. Broader microscopic
correspondence, mathematical method
qualification and useful two-dimensional evidence remain open. Repeating the
answered finite fixtures or polishing constants does not close the capability
objective; tools follow a demonstrated consumer need.

The [P0 research joins](reports/fullchain-research-joins-2026-09-29.md) qualify
the existing research packet, numerical checkpoint continuation and bounded
exact-data navigation. Their scripted controls close those interface defects;
they do not close autonomous construction or phase-region capability.
The representative scientific E2E remains part of P1-3 and its P1-4 review.
After receiving the current theory/numerical deliveries, test consequential
parameter-region research within that loop. A Hamiltonian family, an evaluated
parameter point and a supported phase region are different scientific subjects.
The lattice proposer may use numerical feedback to change couplings, investigate
another region or revise the mechanism; the numerical role owns sampling,
size/method choices and initial analysis within the declared family. Existing
parameter and revision interfaces permit this, but source-coefficient repairs
and isolated parameter controls do not establish autonomous phase-region search.
Do not require a scan, prescribe its route or promise a favorable phase. First
observe actual research and fix demonstrated capability barriers through existing
owners. Preserve unsuccessful points and assess promising choices with further
physical evidence, without changing the interpretation rules to favor the target.

Use a scientific question about the candidate's low-energy order, rather than
selecting observables to exercise a repaired tool. The numerical role chooses
applicable topological diagnostics and useful size/method refinement from the
evidence. Assess what those results support or exclude, including alternative
TQFTs and insufficient evidence. A constrained regression or an operational
pause does not close this scientific qualification; no universal measurement
checklist or positive phase verdict is required.

Selected public inputs and numerical receiving retain their documented
scopes; the PR #53 and PR #58 independent reviews and publication are closed.
Theory's S4 public
construction, group/module context, complete selected product and retained-reader
increments are explicitly accepted at `c5d8bdcf`; see the
[receiving report](reports/theory-progress-receiving-2026-09-20.md).
Review the public delta required by a concrete inquiry on a scoped publication
head with its necessary consumers; existing accepted categories remain usable
during that work.
Prior criticism informs method revision and use in the fresh inquiry;
the next independent results feed subsequent iterations. Review numerical
deliveries there without serializing construction behind another method release.
The committed numerical `b67e7961` candidate-operator and `e8700593`
constrained-MPS increments pass [combined receiving](reports/fullchain-mps-candidate-receiving-2026-09-17.md),
including original jobs, candidate-matrix feedback and ordinary G0/G1.
The [supported numerical capability delivery](reports/numerical-stable-capability-2026-09-17.md)
is also received at `0862dd1a`. Do not repeat its completed benchmark questions
merely for another publication. The general MPO cost/progress repair is now
received and published; its old refusal is retained evidence of the producing
code, not a current blanket limit. Further numerical-method work follows a
demonstrated consumer need without serializing independent construction research.
The lattice proposer may choose exact constructions, interacting mechanisms,
analytic work, a numerical hypothesis or another justified approach. Complete
analytic TQFT proof is not a submission gate. Use existing recall/read and
research operations before adding tools or memory infrastructure.

Exact-ground-space constructions and interacting low-energy mechanisms share
this loop and may inform one another. Quantum-double/Levin-Wen reconstruction
is a capability benchmark; independent beyond-known-framework discovery is a
long-term scientific objective, not a release checkbox. No known parent, model
family quota, mandatory commutator success or positive phase outcome is required.
Repeated research-only results remain evidence about the current capability;
they do not close the microscopic-construction objective. The
[guided microscopic transfer](reports/construction-transfer-protocol-2026-09-12.md)
and earlier supplied controls keep their original exposure and authority.

Keep coherent, qualified increments locally reviewable. The declared finite ED
release is published; subsequent full-chain work does not wait for DMRG or a
new numerical release. Review publication at a complete consumer/research
boundary, without requiring a new category, new lattice model or positive
phase result. Before publication, review delivered numerical changes, run affected
producer/consumer checks and ordinary gates, qualify changed agent surfaces
with actual roles, and reopen representative original evidence. State the
observed scientific limits. Publication never implies scientific DB admission
or requires a second release framework.

A retained candidate can exercise C/D/F without waiting for a new category run.
C/D development does not require a scheduler on every developer machine, but
an actual long launch requires a qualified persistent backend. This ordering
does not reschedule the independent theory, enumeration or repository work.

The [standard ED receiving](reports/standard-ed-fullchain-receiving-2026-09-13.md)
integrates the numerical default/robust delivery and native-memory correction
through `50397a75`, plus `dfe63cdd` measurement/scaling qualification, `4dbcaec9`
original-prefix precision repair, `047db0c6` spectral-failure terminology and
`6ec0e2d7` retained-initial-space reuse. Compact-history and conditional-comparison
receiving are subsequently repaired through `4891fdc8` without changing solvers.
Current and historical consumers preserve original assessments; actual blind
studies and immutable-archive receiving pass. The [autonomous receiving results](reports/autonomous-construction-screening-results-2026-09-13.md)
include fresh blind measurements of original states without new ED. The
[conditional screening increment](reports/conditional-ed-screening-results-2026-09-13.md)
already supplies a deterministic target-prefix and registered-size view of
frozen evidence. It neither makes the initial study target-aware nor implements
hypothesis-directed execution. General solver qualification and useful physical
scaling stay with their declared owners and scopes; autonomous lattice research
continues independently on its registered source.

Current full-chain development uses the existing local execution environment.
Support for additional operating systems or CPU architectures is outside the
current work scope and is not a completion requirement. Generality work targets
scientific inputs, models, mechanisms and checks. Numerical resource control
and independent job lifetime remain requirements within the chosen environment.

For open-proposer capability, the completed authoring and sign-repair controls
motivated the now-connected literature retrieval and proposal calculation tools.
The initial scoped stop and the subsequent
[algebra-tool pilot](reports/proposer-algebra-ablation-results-2026-09-09.md)
support retaining failed mechanisms and optional exact research tools without
an exact-solution gate. The later read/dependency interface corrections are
qualified. Successful-session host shutdown remains an operational concern;
preserve scientific completion separately from idle-host cleanup.
The optional [mathematical research tools](#mathematical-tools-for-lattice-construction-research)
support scoped algebra and experimental tool reuse inside lattice construction
research, without gating the numerical chain.
The [construction-principle pilot](reports/construction-principle-loop-results-2026-09-09.md)
now establishes bounded abstraction, separately checked feedback, revision and
fresh-session reuse through the existing ledger. It does not close E or
establish autonomous framework discovery. Multi-version retrieval, actual
question selection and the independently checked order-three transfer are now
connected. Use the retained criticism to select a target-bearing construction
question. Extend across mechanisms and suitable complete categorical inputs,
preserving counterexamples and unsuccessful outcomes. Generated
program adoption remains a separately qualified boundary.
Then broaden the prospective scientific sample beyond its single V4 target
and predominantly mediator-based proposals. Use actual sources, formulas,
diagnostics and separate checks; report tool nonuse, failures and duplicate
constructions. Do not infer a diversity benefit from the small first sample or
require fixed model-family quotas. The
[concrete research brief](design/examples/first-open-lattice-proposal-task.md#ready-to-use-research-instruction)
remains a starting point, not a universal selection rule. Qualify generality
incrementally across microscopic degrees of freedom, geometries and mechanisms.
Independent numerical preflight/evidence remains a separate follow-up; these
research calculations do not establish ED feasibility or a phase.
A successful sign-repair control is neither that generality test nor a new
lattice-realization result. Do not replace the open proposer with a catalogue
of fixed constructors or grow the physical contract to carry these checks.

The completed A route and existing complete verified records provide a small development catalogue.
External records may join through compatible public import/verification readers,
with their original provenance and full required data. Field-only validation
cannot substitute for a complete category, and a universal external importer
is not a prerequisite. Generic category export still does not choose a physical
TQFT: the selected interpretation must check its extra premises and derive only
its supported predictions. Preserve useful construction data for proposal;
target predictions stay with the proposer and separate comparison role. New
numerical research receives the physical Hamiltonian, conditions and an
answer-free research question, not an informed-target override.

The [first theory construction-context delivery](reports/category-construction-handoff-delivery-2026-09-10.md)
implemented the then-current v3 construction reads and checked the V4 group-to-label map
against complete N. Full-chain's accepting commit `fdd4760e` qualified
automatic staging, both interpretation profiles, old proposal reads and role
isolation, with receiving documentation in `4f8a02a4`. The later one-current-format
replacement has its own receiving boundary; historical acceptance does not
require a permanent v3 reader. Preserve that reviewed
integration in the already received combined baseline. Full-chain acceptance
`e7b62804` separately covers the optional double-braiding view and fixed
untwisted S3-double public entry/output. The construction-group/module delivery
`8b36b31c` is separately accepted at `78dc9353`, including original-data reads
and actual lattice submission. No repeat receiving or category-algebra run is
required merely to transport this already accepted data. Scientific usefulness
of the extra context remains a research question, not a result of transport.
Additional group roles, matrix basis/metric witnesses and fusion-only inputs
follow their actual consumers and proof scopes. Do not make universal structure
extraction a prerequisite, rerun old category algebra on export, or displace
the next scientific question and mandatory P1-R work with a new framework.

For E, reuse the existing handoff/preparer and immutable artifact writers, adding
only missing routing and joins. A continuation carries the physical candidate
and allowed blind evidence to a fresh numerical study; raw proposer rationale
and target-aware feedback are excluded. New settings, model revisions and
follow-up selection remain inspectable. Retention begins with the first attempt
and includes failures and unresolved results. A small reopenable research index
serves the initial DB need without imposing scientific admission or product
release. Neither a proposer nor an execution-success flag decides a TQFT claim.

Use the [numerical research contract](design/first-round-numerical-protocol.md) for
solver, measurement and evidence requirements and the [execution boundary](design/numerical-input.md#numerical-execution-and-scheduling)
for resource adaptation, supervision and job control. Numerical algorithms,
convergence checks, study design and initial analysis remain numerical-owned.
The isolated [numerical foundations delivery](reports/numerical-foundations-and-topological-measurements-2026-09-12.md)
adds qualified finite-space/sector and state-selection kernels, continuing
lowest-k/reference adversaries, and common TEE/MES/conditional S/T measurements.
Receive the actual shared consumers and old evidence before using those new
capabilities in another research episode. Continue with perturbations and
useful two-dimensional geometries, public sector archives and matched full
costs. Finite MES overlap, competing candidate bases and inadequate state or
size precision remain evidence to analyze; no model-specific constructor or
benchmark answer becomes a proposer instruction.
The accepted [sparse/transport receiving increment](reports/numerical-sparse-transport-receiving-2026-09-12.md)
brings common CSR/tensor actions and public discrete path measurements into
the current consumers; actual DSH and ordinary gates now pass on `3944228c`.
The [experience comparison](reports/retained-experience-comparison-2026-09-12.md)
uses this qualified source for autonomous lattice research with matched common
inputs. Both original episodes now complete and reopen. They demonstrate
method composition, criticism-driven repair and explicit stopping with missing
physical premises, but no candidate yield advantage. Follow the new
changed-category episode on `83b2c74d`, which receives both complete histories
and the unchanged general goal. Review actual method applicability, reuse,
revision or nonuse before selecting another capability increment; do not
replace this research with successive operator-written physics recipes.
The [task-reader optimization](reports/research-task-read-performance-2026-09-12.md)
now halves the measured median complete read on an actual retained input while
preserving every original byte check. Its frozen `9acf43cd` passes affected
controls, all 55 DSH tests and G0/G1. Treat that limited operational gain
separately from autonomous method transfer and microscopic realization yield;
the completed matched episodes keep their earlier source.
The [original-PDF research increment](reports/original-pdf-research-views-2026-09-12.md)
addresses an observed inability to inspect source diagrams. Its real-model
control exposed a text-only provider declaration despite successful image
rendering; the correction passes the shared gates and a fresh actual-model
visual control on the unchanged input. The model directly identifies both
pages at two resolutions. Make the qualified capability available through the
existing research roles and assess actual scientific use. Preserve the original
failed access; no source interpretation, construction route or positive
candidate is prescribed.
For numerical receiving, qualify interacting path/size studies, fine-spectrum
precision and new observations of completed original states through the existing
history boundary, without changing frozen prior analyses or repeating ED merely
to recover saved states. The
[sector-union receiving increment](reports/numerical-sector-union-receiving-2026-09-12.md)
now accepts complete sector accounting and the original interacting path
archives. Frozen `639b59f6` passes all 55 DSH tests, unchanged reopening of 1,640
original files and ordinary G0/G1, including the original-text check handoff
repair. Missing or partial sector coverage remains unresolved; complete spectra
are not a universal ED requirement. Useful size scaling and broader completed
state reuse remain open. Review subsequent numerical deliveries separately.
The [experiment-memory receiving](reports/numerical-experiment-memory-receiving-2026-09-12.md)
now qualifies smaller per-plan ceilings, stricter per-experiment quality
requirements and accurate initial real/complex workspace accounting on
`83b2c74d`, including original blind continuation, larger two-dimensional and
concurrent-job evidence. Keep numerical method and scientific precision work
with its owner; these resource fixes do not add a C management layer or select
the lattice proposer's next research question.
An online numerical agent can request an intervention; offline, the accepted
plan continues to its declared stopping conditions. Target-aware comparison
still waits for frozen blind results. DMRG examples inform these interfaces
without bringing DMRG implementation ahead of ED.

</details>

<details>
<summary><strong>Numerical topological-extraction release</strong></summary>

### Numerical topological-extraction release

**Completed dependency: #257 / #262.** PRs #262 -> #267 -> #271 are reviewed
and merged at `5a9278602`; 102 selected merged-source tests pass without skips.
The public local conditions, actual constrained input, physical-coordinate
measurements and invariant-space momentum adapter are available to full-chain.
The original finite generic-agent qualification remains valid at its declared
source/scope. Larger constrained enumeration, a phase campaign and general
constrained MPS are separate work, not outstanding duties of this input handoff.
See the [merged receiving boundary](reports/numerical-local-constraint-receiving-2026-10-12.md#merged-main-closeout).

**Completed receiving: #268 / #269.** Research-priority guidance and the
square magnetic inputs/catalog are independently reviewed and merged at
`8d821c60b`. Suitable MES/S normally leads characterization of a supported
candidate; independent TEE is useful support or a cross-check, and T is
qualified separately. That receiving covered 20 catalog entries and 18
prepared input pairs, including the then-current 11 set-2 entries and original
case-014 (currently 209). The [current catalog](../harness/benchmarks/numerical/README.md)
also distinguishes newly prepared A parameter points; those are not retroactive
qualifications of this earlier receiving.
The [receiving records](reports/numerical-square-inputs-receiving-2026-10-12.md)
retain the bounded checks; neither new input files nor focused retained-state
decisions qualify a complete autonomous phase study.

**Completed receiving: #272 -> #274 -> #277 -> #278.** The reviewed combined
tree is merged at `f0e2cf1d9`; #260 is closed at its finite qualification scope.
The [cross-cut action unit](reports/numerical-cross-cut-action-qualification-2026-10-13.md)
in #278 qualifies actual retained ED/native-MPS
comparison use, without making contraction tests a substitute for remaining
interacting-MPS, autonomous-decision or integrated-release evidence.
The [follow-through record](reports/numerical-request-followthrough-2026-10-13.md)
separates recovered existing research, request diagnostics and remaining science.

**Finite issue closeout:** #151, #261 and #266 are closed after the accepted
comparison, conditional-spin and priority/consumer qualifications above.
This does not close general research decisions or release #136. The
[current follow-up record](reports/numerical-followup-decision-2026-10-13.md)
records a completed general-role retained-state episode with actual new sector
solves, independently checked measurements and a positive finite physical
assessment with a justified stopping decision. A disclosed operator-runtime
correction limits unaided-launch qualification; this is not a fresh release
campaign or completion of every ED/MPS decision control.

Current numerical work starts from the independently received studies and
implemented operations, not from the earlier queue of method gaps. The
[current capability summary](../STATUS.md#numerical-capability-and-qualification)
records the scoped closeouts of physical regions/entropy (#150/#152), interacting
native-MPS preparation (#155), finite physical-T extraction (#293), research
planning (#357), fixed-cut MPS S1 evaluation (#428) and compiled ED action
cost (#503). Their positive and adverse controls remain evidence; closing those
bounded issues does not qualify every model, larger state space or autonomous
choice. Do not rebuild those tools or repeat completed large calculations merely
because an older report calls them unfinished.

The historical seventeen-input package has received its finite scientific scope,
including applicable conditional relative-spin evidence for 102/209. Preserve
the original versus feedback-assisted outcomes. Next units follow demonstrated
remaining capability questions and actual candidate needs; limitations in a
completed report do not all become mandatory release work. The subjects below
belong to developer evaluation, not answers or recipes for numerical roles:

| Priority | Work and ownership | Completion / handoff |
| --- | --- | --- |
| 1 / original-question reassessment | Numerical owns #545's diagnosis of within-inquiry scientific judgment; full-chain co-reviews caller scope and receiving. Prioritize the affected stopping decisions with successful adaptive and conventional-stop controls. Retained-record interpretation alone does not qualify autonomous computational follow-through. | Distinguish context, supplied scope, interpretation and actual tool gaps before adopting a repair. Test consequential investigation and reassessment, or a justified finite stop, without requiring a prescribed size, solver, phase or ideal matrix. |
| 1 / state and measurement capability for selected candidates | The [bounded #328 receiving](reports/fullchain-manifold-receiving-2026-10-25.txt) accepts original 30-spin preparation, useful conditional S and distinct 206 transfer. Select further preparation, coverage or MES work where an actual candidate's question requires it. The 207 fixed-state control distinguishes search-domain choice from state error; it does not qualify all autonomous choices. | Reuse qualified states and measurements where applicable. Distinguish precision, relevant low-space coverage, exterior gap, cut applicability and search-domain effects. Change tools or guidance for demonstrated deficiencies and retain the actual affected-consumer evidence. Unresolved original 36-spin preparation is not automatically the next task. |
| 2 / applicable T and interpretation transfer | Preserve the final package's scoped 102/209 receiving and #293's distinct finite method control. Apply the [first-release criterion](#first-release-benchmark-and-publication-boundary) to the actual observable and conventions. #442's separate correspondence question needs discriminating evidence; do not retune the Hamiltonian to fit a matrix. | Carry vacuum, attachment, direction and framing alternatives into actual comparisons. New candidates need their own applicability assessment; prior conditional relative-spin receiving does not qualify universal T extraction. |
| 2 / practical execution and research efficiency | Shared execution owns remaining #346/#246 placement and physical-accounting duties; numerics supplies actual affected commands and useful trajectory/cost observations. #236/#248/#400 are closed at their received scopes, and #251 is closed without merge. | No duplicate submission, estimate-based scientific refusal or forced method switch. The agent chooses scientific work/concurrency; C observes eligible nodes, checks declared occupation and preserves original jobs. An operational pause is not a phase conclusion. |
| 3 / integrated acceptance | #136 evaluates all current testset-1/2 inputs, using the required evidence below and actual numerical/comparison/feedback consumers. Full-chain owns their integration; numerical owns state/measurement and trajectory receiving. Historical proposer coverage under #333 is a distinct full-chain obligation. | Record every required case's achieved scope and remaining gap. A completed episode or a justified unresolved answer does not discharge a missing positive extraction. Reuse compatible evidence; changes to relevant behavior require fresh affected validation before integrated acceptance. |

State/coverage and measurement work can proceed in parallel on independent
inputs. A measurement inquiry may use a qualified retained space without
waiting for an unrelated larger solve. Conversely, precise MES arithmetic does
not repair an unsuitable source manifold. During a long E2E, use the observed
failure patterns for focused tool, interface and decision controls, then check
the affected chain; do not let the campaign serialize unrelated development.
The shared [validation rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review)
selects failures from testset 2 or actual research first, with testset 1 as
regression/transfer evidence when it addresses the same responsibility.

Keep the successful and failed physical-T experiments at their actual scope.
The [seam tests](reports/numerical-direct-t-paths-2026-10-14.md),
[covariant rotation](reports/numerical-covariant-action-2026-10-15.md),
[general-role adoption](reports/numerical-covariant-adoption-2026-10-15.md) and
[interacting follow-up](reports/numerical-seam-path-qualification-2026-10-14.md)
distinguish stable numerical transport from a valid modular operation. The
[later finite Dehn-path receiving](https://github.com/TanTsiChen/autoTQFT/issues/293#issuecomment-6378776441)
closes #293 with actual numerical and comparison consumers, retaining relative-T
branches, path-dependent common phase and finite physical limitations. It is
neither a standard-204 benchmark result nor general bulk-phase acceptance.
Do not repeat unchanged mesh refinements or claim every model admits T.

Current independent ED, native finite-MPS, physical-input, measurement and
operation-requirement foundations are delivered; see the
[foundation record](reports/numerical-contract-benchmarks-publication-2026-10-10.md).
The [fresh Study-entry closeout](reports/numerical-entry-closeout-2026-10-14.md)
preserves original evidence and already admitted jobs without making the old
producer a new-research dependency. Closed #159/#160 and unmerged #251 are not
integration prerequisites. Scientific operations retain no execution/Worker
or method-mode dependency. Full-chain owns the actual research/comparison/
feedback join and receives numerical increments at their declared scopes.

Development of flat-band-projected Hamiltonian computation (set 3), iDMRG
(set 4) and native SU(2) DMRG (set 5) is deferred beyond the first numerical
release. All three are outside both its development plan and acceptance,
as defined in the [release boundary below](#first-release-benchmark-and-publication-boundary).
Optional ES #463 is a diagnostic opportunity,
not a general target observable or release gate. TEE remains a general research
goal and useful independent cross-check; its absence does not create a new
first-release task after the acceptance rule below has been met.

The first numerical release is defined by the agreed scientific scope below,
not by completing every historical item below. Deliver a useful
general ED/DMRG research capability for 2+1D intrinsic topological order:
correct finite calculations, applicable topological measurements, and an agent
that interprets their physical significance and chooses justified next work or
stopping. Preserve scientific correctness and necessary accuracy while
iterating quickly. Maximal precision, an exhaustive study of each model,
perfect records for every intermediate version and every possible improvement
are not release requirements.

The numerical research agent must receive no preset low-energy TQFT answers,
expected multiplicities, target matrices or benchmark solution recipes. Hu's
known physics belongs to developer/evaluator material. Category predictions
belong to the separate comparison role. Neither harness routing nor numerical
tool logic may branch on a benchmark model's expected phase. P0 removed legacy
opt-in target-disclosure paths for new numerical research; original informed
evidence remains readable for independent comparison.

The numerical agent's general extraction targets remain the complete
[declared topological-data list](design/first-round-numerical-protocol.md#topological-comparison-boundary):
topology-dependent GSD, TEE/total quantum dimension, individual quantum
dimensions, S and topological spins/relative T. These are research goals,
not merely available tools and not a compulsory bundle for every Hamiltonian.
The agent chooses useful applicable routes progressively from the scientific
question and evidence. Gap, splitting, size/geometry comparisons and local
diagnostics establish physical premises; MES and physical actions are methods.
Derived fusion and c_minus modulo 8 remain dependent consistency checks.

The [first-release criterion](#first-release-benchmark-and-publication-boundary)
is a separate evaluation of the delivered capability:

| Boundary | General numerical research | First-release evaluation |
| --- | --- | --- |
| Scope | Given Hamiltonian and physical conditions; the complete declared topological-data targets. | All current testset-1/2 inputs and the required evidence defined below. |
| Decisions | The agent chooses methods, sizes, precision, applicable measurements and stopping from evidence and scientific value. | The evaluator checks results and trajectories against the agreed requirements and matched references. |
| Information | Physical inputs, general guidance, tools and the agent's own observations and hypotheses. | Benchmark identities, literature answers and release criteria; none is a preset answer or recipe for the blind numerical role. |

The release subset does not narrow research goals or prescribe stopping.
Conversely, the complete target list does not require every observable on every
Hamiltonian or make every unmeasured quantity a release failure. Scientific
conclusions and release completion remain separate: missing evidence is not
negative phase evidence, and a justified unresolved result is not automatically
a pass of the required positive extraction. Correctness and necessary accuracy
apply to every calculation, whether or not it is a release requirement.
Do not expand the target list into a separate physical-response programme;
justified Berry holonomy, including Dehn-twist paths for modular extraction,
remains within scope.

Release requires three kinds of actual evidence:

1. **Correct extraction.** Qualify the routes required by the
   [first-release criterion](#first-release-benchmark-and-publication-boundary),
   with positive benchmarks and meaningful adverse controls. Reuse the reviewed
   Hu/Xiao models and original evidence, including interacting examples beyond
   ideal toric code. These contributions supply controls and experience, not
   the capability ceiling or model-specific research recipes. The deliverable
   is general numerical tools and an agent able to use and assess them under
   changed physical assumptions. Check ED and native-MPS routes where applicable against
   full small-system ED, qualified independent references or already validated
   modules. Check states/subspaces and complete complex matrices as well as
   scalar energies. Derived quantities need not be measured twice. In
   particular, D and log(D) obtained from S are dependent modular evidence,
   distinct from an independently measured entropy constant.
2. **Observable accuracy and applicability.** State the justified precision
   goal for the actual quantity and demonstrate refinement or independent
   agreement at that precision. Separate contraction/solver error, state error,
   manifold coverage, physical-operation validity and finite-size effects.
   Accurate finite arithmetic alone does not qualify bulk GSD, a gap, TEE or
   modular data. Preserve conventions, ambiguity and adverse outcomes.
3. **Useful autonomous judgment.** Actual numerical-agent runs choose and
   manage ED/DMRG, sizes/geometries, sectors, state counts, bond/sweep refinement
   and applicable measurements, returning evidence for the separate target-aware
   consumer or stopping with justified uncertainty. Assess both useful
   positive extraction and recognition of insufficient/adverse evidence.
   Universal abstention, callable interfaces and scripted success alone do not
   qualify this capability. Preset target answers must not enter numerical
   research; independent comparison consumes its results afterwards.
   Choose bond dimension, truncation error, sweep count and size for the accuracy
   needed by the physical question; refine the actual observable and reuse
   available states. Scientific correctness and accuracy take precedence over
   effort optimization. Avoid indefinite expansion when another calculation
   cannot resolve the consequential uncertainty; a scoped unresolved conclusion
   is preferable to relaxing its required precision. Memory estimates remain
   requirements for concurrency planning, not scientific effort limits.

   Qualify this with complete studies under the same general role instruction,
   leaving scientific planning and stopping to the agent. Model-specific
   refinement questions and developer-directed continuations are guided
   controls, not evidence of independent whole-study capability. Keep reference
   answers on the evaluator side and assess both achieved results and feasible
   opportunities missed by the agent.

<details>
<summary><strong>First-release benchmark and publication boundary</strong></summary>

#### First-release benchmark and publication boundary

**Full E2E acceptance requires every distinct model in testsets 1 and 2:**
currently six entries in [set 1](../harness/benchmarks/numerical/set-1/cases.json)
and ten parameter entries in [set 2](../harness/benchmarks/numerical/set-2/cases.json),
sixteen physical inputs in total. Square-spin 208-A retains its finite-ED
MES/S reference; 208-B is explicitly deferred as set-5/503. A result at either
parameter point does not qualify the other. This user-selected scope replaces
the earlier six-model, selected-nine-input and seventeen-input release scopes.
The manifests identify the
inputs; neither those historical subsets nor passing a majority discharges
the complete scope. Testsets 3, 4 and 5 and their corresponding capability
development remain outside the first-release scope, as specified below.
The triangular-spin case formerly numbered 209 is explicitly deferred to
[set-5/case-501](../harness/benchmarks/numerical/set-5/README.md): its reference
uses non-Abelian SU(2) DMRG, which the current finite TeNPy route does not
implement. The kagome J2=J3=0.5 point formerly numbered 211-A likewise moves
to [set-5/case-502](../harness/benchmarks/numerical/set-5/README.md); its
selected reference uses finite SU(2) DMRG, with separate U(1) flux insertion.
The J2=J3=0.6 finite-ED modular reference remains set-2/case-210.
Square-spin J1=1, J2=0, Jchi=1, formerly 208-B, moves unchanged to
[set-5/case-503](../harness/benchmarks/numerical/set-5/README.md) on 2026-10-26:
its selected finite-cylinder reference uses SU(2) DMRG and reports no S/T;
its separate pump uses U(1) iDMRG. This explicit deferral does not forbid
ED/U(1) DMRG or automatically move every reference that also uses SU(2).
The current 32-spin ED study for historical 208-B continues as deferred 503
capability research, not a first-release dependency.
The completed nineteen- and seventeen-input campaigns keep their original
denominators, identifiers and scientific findings. Relocation is not a new
sixteen-input campaign or an upgrade of any unresolved result.
Record every required case's scientific coverage and open gaps in the existing
receiving report; do not silently omit an unsuccessful or temporarily
unavailable case. Publication of a bounded repair remains separate from full
E2E acceptance.

**Deferred development, not just deferred acceptance:** the following are
post-first-release capability extensions. Their implementation, integration
and autonomous qualification are excluded from the first-release development
plan as well as its acceptance requirements.

| Reference set | Future capability |
| --- | --- |
| [Set 3](../harness/benchmarks/numerical/set-3/README.md) | Computation with flat-band-projected many-body Hamiltonians, including preparation of the projected physical input. |
| [Set 4](../harness/benchmarks/numerical/set-4/README.md) | iDMRG and extraction paths based on infinite MPS ([#534](https://github.com/TanTsiChen/autoTQFT/issues/534)). |
| [Set 5](../harness/benchmarks/numerical/set-5/README.md) | Native non-Abelian SU(2) DMRG ([#532](https://github.com/TanTsiChen/autoTQFT/issues/532)). |

Retain these catalogs, reference data and historical results for future work;
their presence creates no current implementation task or release dependency.
General-boson numerical treatment is also deferred (#554). The current lattice
contract must not accept unbounded onsite occupation until its representation,
feasible local dimensions and cutoff/scientific qualification are established.
Draft #556 is experimental material, not an accepted consumer or a new release
requirement. Physically finite-occupation models remain in scope.
The first release concentrates on general ED/finite-DMRG research and the
testset-1/2 studies above. Its scope does not narrow the agent's general
topological-data goals.

A passing first-release study answers two physical questions:

1. **Existence of intrinsic topological order.** Identify a reliable low-energy
   manifold, its topology-dependent degeneracy and the gap above it, using
   informative finite-size and geometry/boundary comparisons. Distinguish
   internal splitting from the exterior gap and topological degeneracy from
   symmetry breaking or boundary states. A near-degenerate prefix on one small
   instance, or a torus/cylinder count change alone, does not establish the
   physical origin. Use additional discriminating evidence when it is needed;
   no fixed geometry ladder or universal numerical threshold is imposed.
2. **Candidate identification using S.** For supported positive candidates,
   extract and assess the complex S through a justified MES/cut or physical-action
   route. Its accuracy must distinguish the relevant candidate interpretations,
   not reproduce an ideal matrix to arbitrary precision. S need not identify a
   unique full category/TQFT. Conventional controls pass through adequate
   conventional-physics evidence without artificial S measurements.

**T is a conditional first-release requirement:** when the corresponding
reference actually extracts T (including an explicitly identified modular-U
convention), the benchmark must qualify its T extraction and comparison too.
Match the physical input, method, geometry and phase/framing conventions;
an analytic prediction or a result for another parameter point is not an
extraction for this case. A missing tool or unsuccessful current geometry
does not discharge a demonstrated reference-T obligation. A different validated
extraction path can satisfy it; reproducing the paper's algorithm or largest
size is not required. Where the reference does not extract T, this milestone
imposes no T pass requirement; the agent's general T research goal is unchanged.

**TEE is not a first-release pass requirement.** Retain computed entropy
evidence with its applicability and finite-size limitations. Unresolved finite
TEE does not fail an otherwise qualified case; trustworthy contradictory
evidence still needs physical explanation. S-derived log(D) is not independent
TEE. Neither a missing T nor unresolved TEE alone refutes intrinsic order;
scientific existence and completion of a required extraction are separate claims.

Reconcile Hamiltonian, parameters, physical conditions, geometry, method and
conventions before reference comparison. Nearby parameter points and infinite-
system calculations retain their separate scope. The evaluator records achieved
evidence and remaining identification gaps; state/measurement correctness and
accuracy remain necessary. An honestly unresolved attempt can pass its scoped
judgment test without satisfying a benchmark's positive identification obligation.
Developers and evaluators may inspect paper answers; those answers and successful
recipes stay outside blind role inputs.

Entanglement spectra (ES, including particle and symmetry-resolved spectra)
and level counting are optional auxiliary evidence, not generic target
topological data or acceptance requirements. This is a scientific boundary,
not a first-release deferral. Further ES route selection and qualification
under #463 serve separately selected questions, not prerequisites for #136.
A reference paper's use of ES or unresolved MES/S does not add a required
measurement to our benchmark. Retain existing ES observations with their scope;
assess identification from the agreed data and preserve its actual gaps.

All historical lattice-proposer proposals also require defensible numerical
assessments under #333. Full-chain reconciles every original proposal, variant
and condition with an assessed physical subject or explicit pending input/
research obligation. Numerical owns accuracy, coverage, physical interpretation
and checkpoint judgment; full-chain owns input repair, dispatch, comparison and
actual proposer follow-through. Adequate retained evidence may be reused at its
producing scope. The historical denominators are separate from these 16 inputs,
whose missing identification capabilities have first numerical priority.

At every research checkpoint assess remaining uncertainty, observed progress,
what another calculation could distinguish, its likely incremental work and
any relevant alternative questions. Continue valuable exploration, change
method/subject when appropriate, or return a justified scoped result. Explicit limits remain
operational constraints; reaching one is not a scientific conclusion. Efficiency
does not mean reducing budgets, precision or the required scientific question.
#236 and the common PBS layer supply trustworthy work/control facts; numerical
and proposer roles retain scientific decisions. Full-chain receives the evidence,
decision and actual next action across proposals to qualify useful throughput.

[#670](https://github.com/TanTsiChen/autoTQFT/issues/670) is closed at the shared
original-inquiry publication, notification and receiving boundary, including
frozen-caller adoption and physically different natural returns. The external
attachment repair #715 is also received. Use these existing paths; research
yield and decision quality remain separate qualifications. The
[receiving closeout](reports/fullchain-receiving-closeout-2026-11-27.txt) records
the measured scope. [#719](https://github.com/TanTsiChen/autoTQFT/pull/719)
subsequently addressed #717 by sharing [comparison input selection](reports/fullchain-comparison-inputs-2026-11-26.txt)
between local access and explicit remote preparation. Check the actual
staged inputs at the next inquiry. Preserve the limitations of earlier studies.
The [task-scope correction](reports/fullchain-owner-scope-2026-11-08.txt)
for [#671](https://github.com/TanTsiChen/autoTQFT/issues/671) was merged
in [#677](https://github.com/TanTsiChen/autoTQFT/pull/677). Check that the
objective selected on entry persists across recovery. Keep the question
of which investigation to continue separate from task preparation.

[#553](https://github.com/TanTsiChen/autoTQFT/issues/553) retains continuing-owner
adoption: use the shared task/position assembly at explicit continuing launch
and re-entry, then qualify useful scientific decisions in production. The
[isolated owner control](reports/fullchain-owner-continuation-2026-11-12.txt)
establishes one bounded follow-through, without changing frozen experiments or
requiring a successor after every inquiry.
[#702](https://github.com/TanTsiChen/autoTQFT/issues/702) narrows the next owner
qualification to exploratory investment under mechanism uncertainty. The common
owner guidance now distinguishes grounds for an informative test from a claim
of realization and preserves justified stopping. The
[bounded receiving controls](reports/fullchain-owner-exploration-2026-11-13.txt)
do not establish improved production yield. Assess actual scientific decisions
and their consequences without prescribing a mechanism, parameter scan or
positive outcome; keep existing independent experiments frozen.
[#678](https://github.com/TanTsiChen/autoTQFT/issues/678) connects task-local
conversations, shared scientific records and purpose-specific cross-task
handoffs. First qualify original ordinary-file product receiving and selected
handoff consumption through the existing DB and task owners; then qualify
actual native-owner entry/re-entry and consequential use. The catalogue is not
a new conversation runtime or an index-completion gate on research. Respect an
explicit user pause when scheduling actual research adoption.
Continue useful existing inquiries while qualifying these affected boundaries;
do not restart completed calculations or gate unrelated search on all repairs.

The [renewable time allocation](https://github.com/TanTsiChen/autoTQFT/issues/623) implemented in [#624](https://github.com/TanTsiChen/autoTQFT/pull/624) lets a
researcher limit new work, inspect existing jobs after expiry and renew
the allocation explicitly. See [allocation and renewal](guides/research-control/allocation.md).
The remaining question is how the caller selects a useful interval and
when an extension changes the next scientific decision. Evaluate this in
real searches, separately from the numerical agent's [choice of effort](https://github.com/TanTsiChen/autoTQFT/issues/622)
within one investigation.

Run autonomous studies from the ordinary Hamiltonian and physical conditions
on one clean common candidate, using the same general numerical role and
qualified tools. No retained research states, researcher history, benchmark
labels, evaluator reference answers or successful size/sector/bond recipes
enter a fresh study. Inputs may define physical filling or constraints; they
do not prescribe a computational method or expected low-energy multiplicity.
Scientific computations use qualified, operator-authorized resources; local
site preferences and capacity settings remain outside shared documentation. Preserve
original results and jobs when resuming; a retained-state continuation does
not establish fresh planning or preparation. Reuse unaffected qualification
where it applies to the delivered behavior, and rerun decisions affected by
consequential changes. Do not manufacture a common-head pass by combining
incompatible behavioral revisions.

The purpose is transferable capability: follow the
[general-repair boundary](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review).
No model-specific implementation branch, prompt hint, fixed expected rank,
parameter recipe or desired phase may be added to obtain a pass. The agent's
own input-derived hypotheses and experiment choices remain unrestricted by
the evaluator's expected route. Full-chain receiving follows actual numerical
evidence through independent target comparison, lattice proposer feedback and
the consequential next decision, including a justified stop or revision.

The following original set-1 families retain their method controls and
qualified evidence. They do not add release requirements beyond the
[first-release criterion](#first-release-benchmark-and-publication-boundary); the
[set-2 evaluator catalog](../harness/benchmarks/numerical/set-2/README.md)
supplies the remaining physical inputs and reference qualifications.

| Original set-1 family | Method-control scope | Qualified evidence and limits |
| --- | --- | --- |
| Toric code | Low-energy manifold/gap, appropriate entropy/MES and full complex S/relative T; adverse state, region and action controls. | Existing exact ED/native-MPS controls provide the baseline. They cannot alone qualify interacting-model extraction or agent autonomy. |
| Honeycomb hard-core bosons | Interacting finite-state accuracy, useful complex S and relative T with justified action/cut conventions, applicable entropy and size interpretation. | Reuse the original finite 4x4 ED reference and retained ED/MPS refinements. The completed general study and independent receiving qualify useful finite extraction and a conditional endpoint; no automatic 6x6 or higher-bond obligation. |
| Checkerboard hard-core bosons | Candidate-space/sector correctness, finite MES and complex S, ED/MPS accuracy and useful geometry/size reasoning. | The original q=4 ED/MES/complex-S reference and independently checked native controls qualify finite extraction. The curtailed large-size transfer is partial evidence. A reference without a qualified T route supplies no T requirement or invented T answer. |
| Honeycomb spinless fermions | Fermionic signs and sectors, finite state/measurement correctness, available complex S and appropriate physical interpretation. | Reuse matched small ED and original retained finite evidence. The original large reference size is not a compulsory new solve; fermionic conventions and unavailable T remain explicit. |

Every required case needs applicable actual computation/measurement checks and
agent-judgment evidence. A released extraction route needs a positive result,
not only correct refusal. In particular, interacting S/relative-T capability
cannot be qualified solely on ideal toric code. An independently verified
finite mismatch or physically justified unresolved conclusion can pass its
specific judgment test. Failure to reproduce an applicable known finite
extraction because of our tool or agent does **not** pass by being labelled
unresolved. If a test is inapplicable, explain the physical reason and retain
the unmet capability elsewhere; do not silently drop the model.

Assess full arrays/subspaces and physical claims against independent finite
references and stated numerical uncertainty. Expected low-energy TQFT data
remain evaluator-only and do not dictate the finite answer. State accuracy
must support the actual observation; final topological data need resolution
sufficient for the claimed physical distinction, not maximal digits. No one
universal tolerance or mandatory fit form establishes that distinction.
The emphasis is physically justified task planning, not requiring a specially
tuned tolerance for each model or an explicit numerical error bound for every
observation. Assess whether unresolved precision could change the proposed
physical conclusion and whether the next calculation addresses that uncertainty.

Use focused actual tool/integration tests, unprescribed decision tests and
complete general-task studies for their respective claims. Full acceptance
requires qualified general-research coverage of all required cases and
measurements under the [first-release criterion](#first-release-benchmark-and-publication-boundary).
Review other useful routes as research decisions without turning the complete
target list into a compulsory bundle. Preserve concrete method/geometry limits
and any unmet required extraction; generic uncertainty does not discharge it.
Earlier screening may justify stopping conventional controls. A scoped judgment
test, reused old endpoint or developer-ended campaign does not supply fresh
whole-study evidence.
Every size/backend/observable combination need not receive a new full E2E.
The existing report records each family's pass/open scope and actual source,
without another release controller or permanent duplicate archives.

There are two delivery nodes: a tested finite increment can be handed off for
integration; the **first numerical release** occurs only after the full-scope checks,
general-agent and execution/recovery qualifications, consequential comparison/
feedback consumer checks and applicable repository checks pass on the
delivered behavior. No known correctness, target-leakage or lost-supervision
defect may be hidden by a narrower test. Future accuracy/cost improvements and
broader physics are not prerequisites after this scope is met. Repository-wide
theory release and remote publication remain separate decisions.

Apply the [numerical test-selection boundary](design/first-round-numerical-protocol.md#numerical-test-selection-and-autonomous-acceptance)
throughout development, starting complete autonomous studies when the research
path first becomes usable. At release, review their coverage of the delivered
behavior and repeat affected studies; focused tool/integration passes cannot
replace the missing whole-study evidence. Reuse unaffected qualifications.

The [current capability assessment](../STATUS.md#numerical-capability-and-qualification)
separates qualified finite methods from remaining research and release claims.
The priority table at the start of this section is the numerical development
queue; the quantity table below identifies scientific responsibilities, not a
second serial queue.
Reuse qualified state/observable, native-contraction, retained-probe and
projection-accounting controls. Further work needs an unmet claim, reproduced
defect or material accuracy/cost benefit. Native `max_sweeps` remains an agent
parameter to assess with actual progress and warm continuation; neither a
fixed ladder nor an automatic native-default policy has been adopted.

These are developer qualification tasks. The numerical research agent owns a
model's sizes, parameters, measurements, analysis and endpoint. Developers
provide verified tools and evaluate that ability without prescribing a model's
answer or next calculation. An unresolved model can be a valid scientific
outcome; an unqualified required extraction capability stays open.

</details>

<details>
<summary><strong>Quantity-level focused development and goal correction</strong></summary>

#### Quantity-level focused development and goal correction

Develop and test the dependency exposed by an actual trajectory. Solving states,
qualifying a low space, extracting a measurement and choosing useful next work
are distinct responsibilities. While an E2E is running, independent focused
work can test the next dependency using qualified retained states; it cannot
pretend those states were autonomously prepared by that test. The
[test-strategy retrospective](reports/numerical-test-strategy-retrospective-2026-09-26.md)
records both earlier over-focused instruction and later wait-only drift. Its
historical goal and task order are not a current queue or an active goal.

| Quantity / prerequisite | Focused question and evidence | Boundary |
| --- | --- | --- |
| States, low space, GSD and gap | Compare appropriate complete small ED, qualified partial solves and native-MPS refinement. Check residuals, independent rays, sector/level coverage, splitting versus exterior separation and useful geometry/boundary changes. | Requested k is not measured q. Accurate returned rays do not prove the lowest space; an imposed physical charge differs from a computational symmetry restriction. Correct finite evidence need not settle the thermodynamic phase. |
| MES and S | Hold the source space fixed when testing cut, entropy objective, search domain, optimization or physical-action effects. Recontract selected rays independently and retain complete complex overlaps and all surviving conventions. Test agent recognition/selection of a useful alternative separately from developer-directed controls. | A numerical minimum need not be the appropriate MES, a raw overlap need not be S, and more favorable reference agreement does not validate a route. Do not repair matrices to an ideal target or change state-solver tolerances to pass a measurement comparison. |
| Relative T / spins | Establish the microscopic operation or deformation, cycle action, endpoint map and required low space; test numerical convergence separately from physical applicability. Retain mixed-action, vacuum, direction and common-phase ambiguities. | S alone does not provide T. Reference-required T stays an evaluator obligation when a tested route fails; T is not available for every model or geometry and is not a prerequisite to supported intrinsic-order evidence. |
| TEE and entropy-derived D | Use valid physical regions, the applicable disk/annulus/cylinder convention, independent contractions and region/size comparisons when the question warrants them. | Distinguish numerical entropy accuracy from bulk interpretation, and independent entropy evidence from S-derived log(D). TEE remains a general goal/supporting cross-check, without a first-release pass requirement. |
| Individual d_a and S-derived D | Apply the existing ratios only to a physically interpreted S with stated vacuum and numerical/convention uncertainty. Compare independent evidence when available. | These are dependent modular data, not new measurements or independent confirmation. Do not add a separate measurement workflow for the same arithmetic. |

Use the existing ED and native finite-MPS operations and standard numerical
libraries before proposing new algorithms. A change needs a reproduced
correctness/capability deficiency or a material whole-path cost improvement
without loss of correctness. Separate contraction error, state error, low-space
adequacy, physical operation and finite-size effects. An already qualified
route stays qualified at its recorded scope unless changed implementation or
new evidence requires rechecking it.

For a focused unit, record the scientific question, independent reference,
actual precision and cost, physical limitations, and whether a code change is
warranted. Conclude the unit when its claim is supported, refuted or narrowed.
An accurate nonresult can close that experiment without closing a missing
positive release capability. The next subproblem of one model is not
automatically the project's next task. Scale studies and optional algorithm
improvements follow concrete scientific value, not a compulsory largest size,
bond dimension, optimizer count or universal numerical tolerance.

</details>

<details>
<summary><strong>Strict numerical release acceptance</strong></summary>

#### Strict numerical release acceptance

The overall completion judgment on `f8968e17` was withdrawn on 2026-09-27.
The [acceptance correction](reports/numerical-p1-autonomous-qualification-2026-09-26.md#acceptance-correction)
and [subsequent scientific receiving](reports/numerical-science-receiving-2026-09-29.md)
retain original calculations, interventions and consumer limits. Those six
studies are historical evidence, not today's complete testset-1/2 qualification.
The single current measurement/scope authority is the
[first-release criterion](#first-release-benchmark-and-publication-boundary).

Use focused correctness and actual-agent decision controls first for a changed
responsibility, then review the complete affected Hamiltonian-to-assessment
chain and its actual comparison/feedback consumers. Complete autonomous
qualification starts from physical inputs under the same general instruction,
without supplied model identities, expected answers or a prescribed successful
recipe. Compatible unaffected qualifications can be reused; a changed method or
research decision needs new relevant evidence. An old endpoint, a directed
continuation or an assisted restart must not be relabelled a new autonomous
whole-study pass. Documentation-only corrections do not require another
campaign. Neither a universal fit nor reproduction of every paper's largest
system is required.

Release receiving checks both positive extraction at the required scope and
well-supported conventional controls. Missing evidence cannot become negative
phase evidence or be hidden by generic uncertainty. Numerical correctness and
necessary accuracy precede performance; this does not require arbitrary extra
digits once the physical question is resolved. Keep original unsuccessful and
interrupted attempts in the comparison denominator, alongside later recovery.
The report skill and current catalog define readable, source-matched evidence;
no extra acceptance controller, runtime model classifier or lifecycle registry
is needed.

Earlier contributions remain reusable scientific evidence:

| Record | Reuse / limitation |
| --- | --- |
| [Finite ED qualification](reports/numerical-ed-p1-release-qualification-2026-09-15.md) and [receiving](reports/numerical-ed-p1-receiving-2026-09-15.md) | Physical actions, state/measurement and bounded decision controls at their original sources; not the current release denominator. |
| [Hu native-MPS study](reports/numerical-hu-mps-topology-2026-09-18.md), [contributor action comparison](reports/numerical-contributor-action-comparison-2026-09-22.md) and [reliability transfer](reports/numerical-reliability-transfer-2026-09-22.md) | Matched contributor experience, raw complex matrices and positive/adverse transfer. Reuse the physical method, not the predecessor's Study/Worker interfaces or model-specific recipes. |
| [Native compression](reports/numerical-mps-compression-2026-09-22.md), [entropy judgment](reports/numerical-entropy-judgment-2026-09-22.md) and [entropy analysis](reports/numerical-entropy-scaling-2026-09-24.md) | Separate compression/contraction accuracy, state uncertainty and physical interpretation; historical estimates or acceptance bars are not new runtime defaults. |
| [Lifecycle audit](reports/numerical-lifecycle-audit-2026-09-21.md), [binding audit](reports/numerical-binding-scope-2026-09-22.md) and [original Study closeout](reports/numerical-entry-closeout-2026-10-14.md) | Stable scientific data and original-job recovery. New research does not inherit obsolete registries, request protocols or repeated full-array validation. |

The lattice proposer retains its construction and feedback responsibilities;
a verified category or familiar model name does not define a Hamiltonian or
establish a phase. Current integration uses the physical contract, conditions,
independent operations and actual retained observations. The
[consumer requirements](design/lattice-contract-consumer-requirements.md) and
[implementation architecture](ARCHITECTURE.md#full-chain-and-numerical-owners)
own these boundaries, rather than an early worker mapping or future protocol.
DSH is a replaceable agent host; it does not own scientific validity or durable
numerical execution. Method choice remains with research, without an ED-first
or ED-to-DMRG prerequisite.

A missing premise, invalid physical definition or inadequate method blocks the
affected claim or operation; return the limitation and continue useful
independent work. Unfinished category enumeration, novelty, database activation
and experimental integration are not numerical release prerequisites. Future
response, continuum, material or platform research follows separately justified
questions; it must not grow this numerical release's target list.

</details>

</details>

<details>
<summary><strong>Mathematical tools for lattice construction research</strong></summary>

### Mathematical tools for lattice construction research

The [maintained design](design/symbolic-study.md) makes mathematics an optional
capability of lattice construction research. The
[consumer cut](reports/general-symbolic-research-contraction-2026-09-14.md)
removes the dedicated symbolic producer and fixed-field framework, preserves
read-only historical receiving and the shared numerical Pauli primitive, and
repairs binary/reference and request-scope boundaries.

The earlier contraction's P0-1--P0-3 cut and P1-1/P1-2 experiments are complete and received.
Actual research demonstrates method revision, helper reuse and a new finite
compression argument prompted by numerical feedback. Two complete numerical
episodes and the separate nonpointed research pause retain their actual scope;
the latter is not counted as numerical execution. The report records the
remaining mathematical qualifications and all nonresults.

Earlier symbolic-cut allocations are recorded below in their historical order.
The [continuing construction section](#continuing-construction-and-supporting-work)
owns the current allocation and execution order.

1. P0 closeout — published at `faa1f826`: the [scoped public receiving](reports/fullchain-public-receiving-2026-09-15.md) covers
   optional braiding context and S3-double entry, numerical shape/modular results,
   historical MES reuse and accurate role capabilities. The affected combined
   tree, ordinary push gate and existing PR update pass. Receiving, the symbolic
   reflection, affected controls and actual-role reviews are complete. Keep unchanged completed
   results and their original source; no compulsory rerun of saturated controls.
   The [closeout audit](reports/symbolic-closeout-review-2026-09-15.md) records
   the corrected generality defect and the construction-only research pause
   separately from numerical E2E evidence.
2. P1-1: select an unanswered microscopic construction or correspondence question
   through the existing lattice research loop. The nonpointed episode's
   balanced maps now have independent-context checks, with global premises and
   separate algorithm qualification still open. The
   [post-publication microscopic inquiry](reports/lattice-microscopic-followthrough-2026-09-15.md)
   supplies a defined hard-core flux trial and scoped symmetry obstructions,
   followed by complete checking and feedback. The changed-category Fibonacci
   inquiry also completes with an interacting boson trial and a conditional
   categorical mechanism. Neither trial is selected as a numerical candidate.
   The allocated construction episodes are received; next use their methods
   to address a physical correspondence or controlled regime, or choose another
   mechanism. Further auxiliary algebra alone does not supply that result.
3. P1-3: use independent evidence and numerical feedback to select a concrete next
   action: revise the model, resolve a missing premise, distinguish competing
   interpretations, request a justified study or pause. Preserve frozen original
   evidence and explicitly supplied hypothesis exposure.
   The two post-publication reports contain 50 and 40 rows, all explicitly
   answered. Missing physical premises and separate checker qualification remain
   visible. No numerical study is forced when no candidate is selected.
4. P1-2: revise, combine, retain or reject methods based on that feedback. Assess
   retained-method use, prospective transfer and total construction progress at
   complete research boundaries. A public adapter or kernel needs an observed
   obstacle, reviewed mathematics and a useful further application. Exact and
   interacting mechanisms share this cycle; no new symbolic coordinator is planned.
   Both allocations develop scoped successor methods. Changed-category research
   reads and reasons about prior principles but writes new code; it does not
   execute retained programs. This is applicability/revision evidence, not a
   measured causal gain. The new all-occupation density-invariance criterion
   remains a research result, not a mandatory physical constraint or new kernel.
5. P2: exercise the existing research index and scoped numerical/experimental
   outputs for human and agent use. Improve observed navigation or evidence
   gaps without a new DB platform. Larger methods and additional measurements
   follow an actual unresolved scientific question and their existing owners.
   The [actual-history navigation review](reports/lattice-research-navigation-2026-09-15.md)
   receives current outputs and removes repeated check-report payloads from
   program lookup, preserving complete search and exact reads. Final receiving
   preserves ten principles, 12 programs and all attempts, and reopens the
   separate nine-measurement numerical calibration without new computation.
   The bounded P2 task is complete. Further expansion needs a new observed
   consumer problem.

These historical cycles used P1-1 → P1-3 → P1-2. At their stage boundaries,
P1-4 reviewed microscopic progress, method applicability/transfer, failures and
whole research cost, including whether another tool actually helps the next
question. Both allocated post-publication cycles and their P1-4 reviews are
complete; neither establishes a new phase or broad autonomous construction
capability. Their tested implementation and receiving are in the merged
baseline. A bounded experiment may complete with an inconclusive result;
further scientific work follows the current allocation without treating a pause or a
completed PR as completion of the project's discovery objective.

The additional [symbolic-selection audit](reports/symbolic-research-selection-audit-2026-09-15.md)
is complete: four allocations, 13 unique actual roles, explicit scoped feedback
and no selected Hamiltonian. It fixes a missing guide and a real multi-check
launch defect without imposing exact solvability or creating another symbolic
layer. Its unused convenience tools, one target and differing check work do not
support a causal preference or efficiency claim. The [numerical delivery](reports/numerical-research-receiving-2026-09-15.md) is
now received at `a127c7c8`. The subsequent
[S3 construction-context allocation](reports/lattice-construction-context-research-2026-09-15.md)
also completes: optional original module coordinates inform a recalled
quantum-double source, a 28-row check and an electric-string successor, with
no selected numerical candidate. These increments are in the published baseline;
their original research-only outcomes remain unchanged.

Current work follows the continuing section's **P1-1 -> P1-2 -> P1-3 -> P1-4**
allocation. Use retained methods and actual evidence; an unresolved low-energy
mechanism does not preclude a well-defined numerical candidate. Completing the
known S3 ribbon network is an optional calibration, not a prerequisite.
Selected normalized-basis and physical-profile deliveries are received;
broader metric/profile changes still require theory co-review when needed.
The numerical owner's supported finite capability qualification is received
at `0862dd1a`. Subsequent compiler-cost and scientific-method questions keep
their owners without blocking independent lattice construction research.

No fixed coefficient field, model-name menu or dimension whitelist defines the
research space. General mathematical libraries, existing retained programs and
independent checks supply capability without a second CAS or scheduler. Quantum
double/Levin--Wen reproduction is useful calibration, not the research objective.

</details>

</details>

<details>
<summary><strong>Theory development checkpoints</strong></summary>

## Theory development checkpoints

These checkpoints define remaining acceptance boundaries. Closed experiments
and exact producing revisions belong in [status](../STATUS.md) and its linked
reports; they are not another queue of tasks to rerun.

<details>
<summary><strong>M0 — active-mainline extraction publication boundary</strong></summary>

### M0 — active-mainline extraction publication boundary

The first live-vertical extraction is closed: current stage owners, justified
native kernels, lifecycle coverage, the contracted ordinary gate and a complete
retained finite-symmetry path were qualified together. This is the first
extraction wave of [ADR 0053](decisions/0053-scientific-mainline-repository-contraction.md),
not satisfaction of that decision's full-repository completion conditions.
M0 neither finishes physical P1-R nor gates disjoint search on inherited
R4/Z14 computations.

<a id="p1-r--physical-repository-focus-and-usability"></a>

</details>

<details>
<summary><strong>P1-R — agreed scientific and architectural reconstruction</strong></summary>

### P1-R — agreed scientific and architectural reconstruction

P1-R is the implementation, qualification and acceptance of the **already agreed
reconstruction line**, not an indefinitely renewable repository-improvement axis.
Its scientific and architectural duties must both be completed within that line.
Do not declare it complete by moving missing mathematics, scientific qualification
or architectural replacement to a later maintenance task. The
[finite theory sequence](design/theory-development-execution-plan.md#finite-transition-to-the-first-release)
names the responsibilities and caller cutovers; the
[joint owner plan](design/fullchain-p1r-replacement-plan.md) keeps each domain's
implementation with its owner. Their current implementation/receiving state is
recorded in [Status](../STATUS.md#current-code-state), not a second checklist here.

For theory this covers exact data and mathematical operations; the shared
complete verifier and selected identity/derived operations; open method execution
and its host boundary; independent category, finding and method products; and
theory's direct/research callers plus the public boundaries used downstream.
Full-chain implements and accepts its consumers; theory supplies the changed
mathematics/products and reviews affected category meaning. Follow the
[ownership boundary](design/theory-development-execution-plan.md#implementation-and-receiving-ownership),
not an all-category-related-code migration. Preserve all agreed supported
science, including genuine multiplicities, coefficient/basis conventions,
reduction premises, independent assurance and original evidence. Reuse qualified
mathematical kernels where adequate, not their obsolete surrounding protocols.
A lower independent kernel, a narrow new facade or a toy subset cannot discharge
the whole cutover. Required original-archive reads are not a parallel production
framework.

Rebuild from the required scientific capabilities and use cases, not by pruning
or migrating the old module inventory one item at a time. Select only structures
with a necessary mathematical, evidence, execution or consumer responsibility;
old interfaces and workflows have no default inheritance right. This permits
whole redundant control/packaging chains to disappear rather than survive behind
new adapters. Known unnecessary structure within the agreed scope blocks its
architectural acceptance; a finite scope is not an allowance for redundancy.

The following five conditions qualify that defined reconstruction, not a search
for every possible future improvement. Use the
[actual owner map](ARCHITECTURE.md#one-complete-category-through-the-actual-owners)
and complete consumers to demonstrate:

1. **Scientific ownership:** one current owner and a small explicit public
   boundary per responsibility. Necessary independent mathematics retains its
   distinct proposition, not a duplicate acceptance or storage workflow.
2. **Direct data flow:** trace structured and supplied/generated inputs through
   necessary completion, complete verification, optional scoped identity,
   retention and actual category/task/worker delivery. No private cross-stage
   coupling or obsolete protocol; completed reads need neither today's
   constructors nor solver execution.
3. **Maintainable implementation:** give transformations, checks, interfaces
   and records clear purposes and owners. Reorganize or add structure when it
   improves scientific use; remove demonstrated redundancy or obsolete code
   when its responsibilities are covered. Independent mathematical checks and
   useful research interfaces are not redundant merely because current tests
   pass without them. Simplicity is a quality constraint, not a minimum-code goal.
4. **Practical extensibility and replaceability:** useful methods and qualified
   kernels can be added, adapted or replaced through clear scientific
   input/output boundaries. Evolve an inadequate interface rather than freeze
   today's cases or require a parallel runner/store. Python/native ownership
   follows the workload; an abstraction need not wait for a second use.
5. **Preserved usable science:** complete positive, negative, incomplete,
   operational and original-read controls preserve NF/NFR, multiplicities,
   exact conventions, independent assurance and identity scope; the receiver
   checks its actual consumer.

Complete the listed responsibilities, affected caller switches, justified
predecessor retirements, scientific/architectural checks, receiving and current
instructions on an explicit combined source. A demonstrated failure of these
obligations remains in P1-R until repaired on the new line; inspect analogous
causes along the affected path, not every unrelated subsystem. Other useful
research, optimizations, language migrations or maintenance do not automatically
enter this batch. Extending its scope requires an explicit decision, recorded
in the existing plan, rather than another registry or per-edit approval process.
No current API, package name or model capability is frozen by this scope boundary.

Conclude the reconstruction when those obligations and its existing joint
structural/scale disposition are satisfied. Record theory delivery, receiving,
whole-repository reconstruction acceptance and M3 release separately. Do not
claim whole P1-R from theory-only completion, or keep a completed theory unit
open solely to follow other owners' later HEADs. A new scientific case is not
needed to prove unchanged reconstruction obligations again.

Source and complete-path evidence must establish these properties. A prose map,
import check, gate or census alone cannot. The approved **test-inclusive
ceilings remain 300 executable sources /120,000 source lines** unless an
explicit reviewed decision changes them. Meeting them does not close an
unresolved structural condition; neither these ceilings nor their gap authorizes
capability removal or selects the next task. Necessary additions can advance
P1-R while increasing a local count. Raise a genuine conflict between supported
science and the ceilings for explicit decision instead of pruning science or
silently changing the limit. Complete the agreed finite implementation and
consumer-receiving units before that joint scale decision; it is not an
implementation gate. If the implemented result still misses the constraints,
report the concrete gap and seek a decision on scope, constraints or a named
bounded addition; do not generate an endless sequence of small cuts. This
scope definition neither waives the constraints nor pre-approves that decision.
The [current census](../STATUS.md#repository-contraction-and-scientific-evidence)
and [target review](reports/p1r-release-target-review-2026-09-21.md) retain the
gap. Relabelling, arbitrary file merging, compression, excluding tests or
deleting unique mathematics cannot manufacture compliance.

For a selected replacement, inspect static/dynamic/artifact/gate/process and
historical dependencies. Qualify its complete current consumer, changed
mathematics, adverse outcomes and original reads. Remove the predecessor and
its exclusive controls when it is obsolete or fully covered by the qualified
successor; do not make removal a condition for every refactoring unit. Resolve
remaining dependencies explicitly rather than silently losing them or keeping
obsolete paths indefinitely. Preserve zero strata, C6/C7/LRAT
independence and necessary scalar/matrix specializations. Follow the
[retirement boundary](../PROJECT_CONTINUITY.md#retire-obsolete-experiments-without-perpetual-compatibility):
obsolete protocols can use their producing Git revision, while needed
packaging conversions are scoped and leave originals unchanged. Do not
recreate an obsolete path solely to run its old tests or add compatibility
wrappers, parallel frameworks or reminted evidence.

Python owns control/accounting/evidence by default. Keep native kernels for
exact mathematics, independent assurance or measured complete-workload value.
The [language boundary](../PROJECT_CONTINUITY.md#choose-languages-per-fixed-workload)
preserves solver-first migration qualification, exact fields and failure
semantics without gating unrelated matrix research. An unused shadow
implementation is not a cutover. Closed/rejected replacements stay in
[status](../STATUS.md#repository-contraction-and-scientific-evidence), not the
[active sequence](#next-execution-sequence).

</details>

<details>
<summary><strong>P1-A — active rapid LLM-compatible symmetry search</strong></summary>

### P1-A — active rapid LLM-compatible symmetry search

The [first-release table](#first-matrix-research-release) owns capability
acceptance; the [P1-A allocation](#p1-a-allocation-framework-capability-and-research-validation)
owns framework-development selection. Extend or qualify the common chain for
an identified capability gap or uncertainty, including supplied/generated
constructions beyond fixed menus and authorized candidate-specific experiments.
An isolated constructor is method delivery, not runtime integration. Unknown
identity remains distinct from a new class; universal GL classification is not
a preceding gate.

For new model work, use the [selection rule](#sustained-execution-and-self-review)
and one method-neutral executor. Keep source-informed and answer-blind access
distinct; feedback is labelled, not silently added to a frozen observation.
Account for complete verified and proved-distinct yields separately, preserving
every failed, duplicate and unresolved slot and whole-path costs. Use the local
development model contract; API deployment is separate.

Closed selection, parameter, subcategory, composition and braiding studies stay
in [status](../STATUS.md#rapid-llm-compatible-symmetry-lane). Do not repeat exposed
questions after refactoring. Their outcomes establish neither general LLM
advantage nor general uselessness.

</details>

<details>
<summary><strong>P1-B — preserve the closed selected Z5 scientific partition</strong></summary>

### P1-B — preserve the closed selected Z5 scientific partition

The [selected theorem partition](reports/z5-theorem-partition-2026-09-10.md)
closes ten positive parents into three classes with seven within-class proofs
and three between-anchor exclusions. Preserve the complete denominator,
source/Cuntz/F/metric premises, negative controls and recorded no-algebra reads.
Never promote a provisional pair or saved Boolean into a fresh theorem.
General C7 remains necessary outside this scope; partition, family coverage,
physical refinements and novelty are different claims. This closed reference
does not hold up another scientific question or P1-R.

</details>

<details>
<summary><strong>P1-C — bounded generic completion and the closed R4 reference</strong></summary>

### P1-C — bounded generic completion and the closed R4 reference

Generic completion remains a scientific coordinate:
based ring N -> exact F/R completion -> common verification/identity/evidence.
Its current role is candidate-local completion, calibration and expressly
required finite coverage, not the primary high-rank discovery objective.
The [ten original multiplicity-free R4 inputs](../STATUS.md#rank-four-bounded-enumeration-and-coverage)
have their complete joined positive/empty coverage and quotients, not an
unrestricted rank-four classification. Do not restart the old R4_005 tasks.

New work needs a named open rank/multiplicity/profile window or a measured
bottleneck in a maintained consumer. Preserve every admissible stratum,
inverse-backed unit, ideal equivalence, root count and quotient premise.
An early witness proves existence only; a partial/empty proposal stream does
not prove exhaustion or nonexistence. Alternative engines need the same full
mathematical input or a proved transformation, not merely a similar presolve
representation. Partial toric, CAS, numerical and verifier state is not resume.

</details>

<details>
<summary><strong>P2-A — closed frozen source-blind Z14 calibration</strong></summary>

### P2-A — closed frozen source-blind Z14 calibration

The [selected Z14 calibration](../STATUS.md#z14-and-external-sources) is closed.
The historical 144-slot mechanical plan was not exhausted: its four selected
coarse directions were misses. Subsequent complete N/F, positive verification
and source-orbit/parent identity joined a complete retained parent; the earlier
formal survivor alone was not a category.

Preserve both sign strata, the denominator-zero exclusion, exact embeddings,
all 239 source equations and six automorphisms, plus the original model/control
failure, duplicate and cost accounting. Source identity is not general category
GL identity; same-implementation artifact replay is not independent mathematics.
Do not restart the stopped workers, old slots or already exposed allocation.
A different non-exhausted branch needs a new question and matched deterministic
floor. The selected Z17 theorem-assisted N/F qualification, canonical public
proof/retention and generated-method integration are complete at the
[received scope](reports/theory-high-multiplicity-receiving-2026-09-25.md#d-complete-near-group-proofs-and-public-research-consumers).
No broad pentagon restart, R/identity claim or additional Z17 family result
follows.
Completed DBs are outside conservative whole-unit attempt resume.

</details>

<details>
<summary><strong>P2-B — bounded-enumeration and coverage algorithms</strong></summary>

### P2-B — bounded-enumeration and coverage algorithms

Preserve the closed original R4, R3_003/R3_004 and selected R5 references at
their exact scopes. New rank-eight/nine or multiplicity work needs a scientific
question and justified denominator, not idle CPU or a historical task label.
Do not turn this supporting queue into the symmetry/LLM critical path.

- Reduce polynomial systems through proved structure, selection rules,
  elimination and decomposition before adding a large CAS sweep.
- Compare alternative exact engines through complete scientific outputs and
  whole downstream costs. GAP is for a justified group/cohomology/orbit
  replacement, not a generic pentagon-solver assumption.
- A Python scalar cutover must replace a named whole consumer and pass complete
  R2/R3 plus affected fixed-input/failure controls. Do not restore the rejected
  unconsumed shadow implementation.
- Keep the qualified parent-F/child-R proof reuse. Remeasure only an actually
  changed or newly selected workload, not the already closed comparison.
- Keep general multiplicity solving, GL/child quotients and compatible
  unitary/pivotal/ribbon profiles explicit. They bind claims that need them,
  not every scalar existence search.

Both proposal coordinates must feed observations back into exact algorithms
and the verifier. Proposer speed cannot compensate for lost completeness or
an opaque downstream calculation.

</details>

<details>
<summary><strong>Broader external coverage and P3 product layers</strong></summary>

### Broader external coverage and P3 product layers

Named source-native assertion checks and relevant selected complete-object
reproduction are near-term science. Use supplied structure or targeted
completion where useful; even full DB reproduction does not logically require
enumerating every category first. Preserve missing fields, unresolved mappings
and algebraic failures. Exact category equivalence, decimal compatibility and
a proven source error are different conclusions.

Full external coverage/union is a later obligation, not the first search-chain
release gate. Keep source provenance, actual finite comparison scope and
required independent evidence. Preserve closed FP/S+h controls rather than
treating them as a fresh allocation. The historical 32 convention observations
include eight incomplete inputs and eight errors, not 32 violations; neither
those observations nor a disproved finite transform list proves robustness
against every convention, gauge, normalization, orientation or entity mapping.

Product L0/L1/L2, trust/signatures, current-view/writer state and released-DB
activation require later human review. If that scope opens P3/M4, build the
minimum approved consumer of live retained results, not a retired compatibility
product. T-KB-CHAR retains characterization/lineage migration; an L0 artifact
covers only its exact released finite window. All open tasks are routed below.

</details>

<details>
<summary><strong>Remaining task-ledger routing</strong></summary>

### Remaining task-ledger routing

This table selects tasks that affect the research priorities and release
criteria below. For **all open tasks**, run the following from the repository
root after loading the local environment.

```sh
"$AUTOTQFT_PYTHON" -B scripts/task_ledger.py show
```

The [ledger](../tasks/README.md) records coordination. An `in_progress`
entry can outlive a merged implementation. For example, comparison input
preparation and notice handling landed in [#719](https://github.com/TanTsiChen/autoTQFT/pull/719) and [#722](https://github.com/TanTsiChen/autoTQFT/pull/722). Before
resuming either task, check the remaining acceptance criteria against the
merged work and the [handover](HANDOVER.md). Record completion with its
evidence or name the successor for superseded work. Keep unresolved
scientific questions visible under [open work](#open-work-and-acceptance).

| Work | Existing tasks | When it enters execution |
| --- | --- | --- |
| Complete discovery, symmetry and method-neutral proposal | `T-DISCOVERY`, `T-SYM`, `T-AI-PROPOSE`, `T-LIT-KNOWLEDGE` | P1-A/P1-R capability duties now; independent discovery and further scientific results remain continuing research, not automatic M3 gates. Generic R4 has the explicit P1-C boundary above. Reuse the implemented solver/verifier owner rather than reopening its original construction ticket. Literature-informed and answer-blind methods retain distinct input contracts. |
| Mathematical foundations and exact group-tool reuse | `T-SCI-REF`, `T-GAP-CAP-AUDIT` | At an affected mathematical/backend decision or selected external claim; use primary sources and fixed-workload controls, not another blanket audit or generic CAS adapter. |
| Continuing scientific and architecture review | `T-SCI-ARCH-REVIEW` | Review affected claims and whole responsibilities at substantial capability, external-design receiving and refactoring boundaries; review the combined public chain and active documents at a release candidate. Follow the [existing self-review rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review). Each bounded review produces findings and an execution correction; the ongoing maintenance task is not an indefinitely open release gate. The [September theory review](reports/theory-scientific-architecture-review-2026-09-25.md) records its scientific and architectural findings. Check each remaining obligation against the actual release candidate. |
| Contributed DSH construction-scope reconciliation | `T-DSH-P3` | The [theory-side catalogue reconciliation](reports/theory-scientific-architecture-review-2026-09-25.md#contributed-construction-catalogue-theory-scope-reconciliation--2026-10-01) maps the original terminology to current inputs, qualified selected gauging, pointed Z2 x Z4 extension and truthful unsupported orbifold exposure. Five actual Worker controls pass; no new production defect is identified. Full-chain co-reviews the proposed residual scope and any concrete unfinished consumer requirement before task closure. No public identifier removal, independent orbifold wrapper, general-gauging claim or new M3 constructor requirement follows from the menu. |
| Optional operator integration | `T-DSH-OPERATOR` | Reconcile its remaining integration/publication scope with the owning full-chain session. Preserve category-role isolation; operator completion supplies neither scientific acceptance nor a reason to delay disjoint theory development. |
| Mathematical construction research | `T-SYMBOLIC-STUDY` | Optional tools and retained methods inside lattice construction research. The dedicated symbolic producer is retired; actual construction progress and consequential reuse determine further capability work. Independent of category enumeration and F study completion. |
| Category coverage, multiplicity and refinements | `T-BRAID-COMP`, `T-49`, `T-UNIT-RIB`, `T-51`, `T-46` | Selected P1-C dependencies first, then P2-B expansion; local matrix validity is not a general solver or global quotient. |
| External qualification, native-profile reproduction, mappings and negatives | `T-EXT-QUAL`, `T-EXT-CENSUS`, `T-EXT-OBJECT`, `T-EXT-NEG`, `T-DISC-REFS`, `AUD-13` | A named unresolved source-native assertion or complete-record comparison during P1; preserve closed FP/S+h controls. Full census/union remains later. Discharge the comparisons required by a selected external/novelty claim, not every historical comparison before every trial. |
| Physical-mechanism research and full-chain qualification | `T-FULLCHAIN-MICROSCOPIC-TRANSFER`, `T-FULLCHAIN-F-2D-EVIDENCE` | The full-chain and numerical sessions own their remaining research/integration work. PR #43 supersedes the old source-specific `T-SESSION-INTEGRATION-REAL-E2E-20260914` task; its original nonresult remains in the publication-baseline report. Scoped ED/MPS and research deliveries do not establish useful two-dimensional scaling or unrestricted E2E capability. Theory supplies qualified category inputs without taking over blind numerical decisions. |
| Characterization and realization applicability | `T-KB-CHAR`, `T-WITT` | Category-to-proposal and study integration on the independent full-chain branch, using the released lattice contract and public retained readers. Keep boundary/convention controls and no new-discovery prerequisite. |
| Historical product coverage and CI decision | `T-SPINE`, `AUD-5` | Historical entry-level coverage remains open for the selected product/migration claim, not ordinary research. Remote scientific CI requires the existing governance/infrastructure decision; local scientific validation is implemented. `AUD-9`'s in-place legacy-field backfill is superseded, not a reason to rewrite original DBs or restore a retired registry. |
| Blind product regeneration, whole-union closure and activation | `T-50`, `T-45`, `T-STAGE1-RELEASE`, `T-PRODUCT-COMP` | Later reviewed product/release scope. The integrated Stage-I contract retains its selected discovery and complete external-union obligations; trial search does not inherit them. |

#### First-release task scope

The [2026-09-26 reconciliation](reports/theory-incremental-receiving-2026-09-24.md#first-release-task-scope-reconciliation--2026-09-26)
checks original ledger obligations against the accepted M3 research-framework
target. These broad tasks remain open; their titles are not additional release
gates. Later research is neither cancelled nor declared implemented.

| Task | First-release duty | Genuine remaining work and trigger |
| --- | --- | --- |
| `T-AI-PROPOSE` | Usable method-neutral proposal, complete scalar/matrix input, confined method revision, typed feedback, full verification and actual receiving. Reuse the completed direct/formula, generated affine and fixed-N/F braiding studies at their different scopes. | Admission/instruction through `ab5a9a7b` / `447cbc15` is received and published through PRs #87–#92; qualify and receive only affected later changes. Broader method-placement, transfer and share comparisons remain research questions; no permanent specialist or new model trial is required without a named unmet question. |
| `T-SYM` | Structured construction and supplied/generated methods share the complete NF/NFR chain and usable construction metadata. The received high-multiplicity controls qualify their named domains, not just a scalar pilot. | Higher-Lie-type complete F/R, broader root-data constructions and additional closure operations remain unfinished. Select one for an identified framework investigation or separately scoped scientific study, with explicit premises and a complete-output or scoped-nonresult endpoint. Existing group examples do not complete those research duties, but all of them are not required before M3. |
| `T-49` | Genuine-multiplicity exact validity and selected witness/pair/partition consumers. Preserve unknown identity and the distinct NF/NFR/physical claims. | Arbitrary-N matrix completion, global product-GL/child quotients and multiplicity L0 remain open. They become prerequisites only for the selected completion, exhaustive-window, identity or product claim that needs them, not every complete positive candidate. |
| `T-GAP-CAP-AUDIT` | Preserve the qualified fixed group/character, full-N and discrete-action controls and ordinary complete-category consumers. GAP has no verifier authority. | Keep the residual audit queued until a concrete finite-group/cohomology/orbit/backend replacement is selected. Qualify that replacement's actual premises and full consumer; do not reinstate retired trial producers, version locks or the entire historical trial list as M3 gates. |

The [delivery sequence](#next-execution-sequence) selects current release work;
the table above does not restore the old placement experiment, all-root-data
roadmap, universal matrix classification or broad GAP trial list as gates.
The four-task review established no additional missing first-release algorithm.
A reproduced defect or demonstrated missing capability can change that result;
an open classification question alone cannot.

Closed/superseded engineering stays at its recorded scope: the
[engineering-obligation review](reports/p1r-release-target-review-2026-09-21.md#retired-identity-declarations-and-engineering-obligations--2026-09-26)
closes `T-SV-EXEC` and supersedes `AUD-9`'s in-place legacy backfill, without
closing `T-SPINE`, general matrix quotients, product authority or whole P1-R.
[AUD-2 runtime attribution](reports/theory-execution-owner-contraction-2026-09-15.md#aud-2-runtime-attribution-reconciliation--2026-09-21)
is closed, not a negative-category proof. `AUD-5` still needs its separate
remote-CI decision. `T-FULLCHAIN-CORRELATION-PUBLISH` is closed at the received
PR #53/#57/#58 scopes. None is permission to repeat closed tests, rewrite DBs
or start unrequested infrastructure work.

Before a scientific candidate release, package the actual verifier/identity
implementation and runtime bindings, obtain claim-required independent
evidence and finish the selected reference comparisons. The missing historical
G5 artifact bytes remain an explicit availability gap: restore them for an
applicable historical replay or define a reviewed successor claim, never
relabel a source hash as the missing proof.

Publication and local cleanup follow [AGENTS](../AGENTS.md#privacy-and-publication)
and the [worktree policy](../AGENTS.md#frozen-safe-copy). Preserve dirty work and
needed frozen sources; no remote branch cleanup or publication is authorized
by this roadmap. Neither operation waits for unrelated R4 computation.

</details>

</details>

<details>
<summary><strong>Release nodes</strong></summary>

## Release nodes

### First matrix research release

The first developer-facing scientific release is a **usable, extensible
agent-facing category research framework with qualified tools**, at M3 rather
than product/database M4. Its scientific emphasis is high rank and genuine
multiplicity. Agents must be able to explore new categories and methods, not
only select a fixed constructor. This does not promise solving every category
problem, arbitrary-input completion, unrestricted classification or a new
discovery on demand. The framework is the working research chain below, not
an additional orchestration, memory or method-approval layer.

The [package boundaries](ARCHITECTURE.md#theory-package-boundary) clarify this
existing scope: reusable mathematical calls, open method research and scientific
products. Category DBs and research findings/methods are usable deliverables;
that does not activate M4's public writer or require formalizing every research
claim. The agreed reconstruction plan implements these existing capability
and structural conditions; its local batch results are not joint release acceptance.

The earlier scalar braided M3 qualification remains valid at its recorded
scope. It supplies baseline evidence, not readiness of this expanded release.
Complete objects and complete search coverage remain different requirements.
Complete N/F, braided N/F/R, compatible unitarity, nondegenerate braiding and
physical interpretation keep distinct acceptance scopes. In particular,
representation-category matrix controls do not qualify general UMTC research;
exporting a metric or a constructor name does not establish its compatibility
or modularity. Select and qualify any additional UMTC claim at its actual
consumer, without making unrestricted UMTC classification an engineering gate.
The first release must satisfy the following capabilities together with the
whole-repository P1-A/P1-R goal; a documentation review alone does not close
the physical refactor.

Close these finite capability and structural obligations, then release at the
qualified scope. Research may continue afterward without reopening M3 merely
because another category question is unresolved. A demonstrated defect in an
advertised capability, missing relied-on proof or unreceived required consumer
is different and must be resolved or explicitly scoped before release.

| Required capability | Concrete first-release acceptance |
| --- | --- |
| Complete scalar and genuine-multiplicity data | The shared public path consumes and retains complete exact N/F and N/F/R with all multiplicity indices, zero coordinates, unit conventions and supported algebraic fields. Advertise arithmetic and operation domains honestly; accepting a matrix-shaped JSON file is insufficient. Scalar regression remains intact. |
| Nontrivial construction and proposal | Qualified structured constructors and supplied/generated exact data or finite programs reach complete verification through actual method-neutral entrypoints. Use Rep(A4) gauge controls, the retained rank-11/multiplicity-9 affine case and the rank-14/multiplicity-2 D(A4) case for their distinct demonstrated obligations, plus scalar restrictions. These are reusable controls, not a universal family whitelist, rank ceiling, novelty proof or instruction to rerun exposed model questions. |
| Executable and extensible method research | The existing isolated loop supports candidate-specific construction/completion experiments, revision, useful readable results and fresh-output verification. A new experimental method uses the ordinary data/program and result interfaces, without a second verifier or category-record protocol. Replacing a trusted method requires affected scientific qualification, not permanent retention of its predecessor. Reuse the substantive generated affine study and real completion study at their scopes; missing evidence must be named before another run. Experimental code cannot approve itself or edit trusted acceptance. |
| Exact correctness and useful performance | Qualify the advertised matrix predicates using mathematical review, appropriate independent controls, scalar specialization, complete nontrivial positive inputs and discriminating negative/complex-gauge cases. A reduction discharges every premise and omitted predicate. Measure complete-path time/memory and internal progress; do not replace validation by sampling or claim a universal verifier cost bound. Independent qualification does not require duplicate execution of every ordinary candidate. |
| Scoped identity and research products | Actual consumers can compare the selected complete matrix subjects with exact label/basis witnesses and supported pair decisions, retain finite partitions and reopen their evidence. Unknown identity remains unknown and cannot count as proved distinctness or novelty. Findings and experimental source remain inspectable/reusable at the [product boundary](ARCHITECTURE.md#research-products-and-maintained-tools), with actual inputs, assumptions and evidence; preservation does not adopt them into trusted tools. A report need not carry a category and does not prove classification. |
| Conditional modular/TQFT data | Preserve the [existing interpretation scope](design/category-proposal-input.md#first-release-interpretation-boundary), including complete matrix input with a supplied compatible witness. Exact values, conventions, applicability and original subject association reach actual consumers. Missing structure and operational failures remain nonpredictions without rejecting the category. This requires neither a universal physical interpreter nor metric/ribbon discovery, general S/T-to-category inference or a new numerical campaign. |
| Actual downstream use | Theory delivers public matrix inputs, applicable group/module/fusion-basis/metric data and its already scoped mathematical operations. Full-chain implements and accepts the actual affected consumers at an explicit source, including a matrix task/worker path, not only an exporter. This receiving obligation does not assign lattice construction, target selection, comparison/feedback or numerical implementation to theory. Preserve the existing F-R2 split. N/F, N/F/R, physical interpretation and numerical realization remain separate; no physical realization for every category is promised. |
| Whole-repository maintainability and handoff | Trace a candidate through clear stage owners and explain how a method/kernel is extended or replaced without parallel acceptance or evidence machinery. Remove qualified duplicate/obsolete responsibilities; meet the [P1-R structural and physical conditions](#p1-r--physical-repository-focus-and-usability). Counts do not substitute for this architectural acceptance. Preserve needed mathematics, independent controls, current commands/docs, original-result reads, recoverable source/environment and storage closeout. |

The control set is selected for scientific coverage: high rank without genuine
multiplicity, a stacked example alone, or a constructor and checker sharing the
same unchecked formula cannot qualify the matrix extension. Already adequate
evidence is reused at its actual scope. Expanding an advertised domain requires
its own justification; finite controls do not promise arbitrary-input
completion, universal performance or general GL quotient exhaustion.

The completed modular-data/R-symbol inquiry supplies research evidence and
convention controls, not another first-release implementation stream. Preserve
the F-R2 producer/consumer responsibilities above; do not require classification
table reproduction, production R recovery or additional observables solely from
that reading. A concrete defect in a supported claim still takes priority.

### External evidence and issue admission

Low-rank and original R4 evidence remain controls for foundations and
refactoring. Targeted external records provide independent source/convention
and full-object comparisons where available. Recovering all three external
databases, completing every rank or settling all source mappings is not a
prerequisite for this research release. Keep required comparisons and their
evidence at the advertised claim's scope; review older pre-release TODOs against
the current target rather than inheriting every former census or experiment.
The [task routing](#remaining-task-ledger-routing) preserves broader scientific
and separately authorized product obligations without silently closing them.

Open issues are inputs to review, not accepted designs or automatic release
gates. Judge their scientific need, current implementation, necessary consumer,
maintenance cost and proposed scope separately:

- [#55](https://github.com/TanTsiChen/autoTQFT/issues/55) is closed for the
  published complete matrix research capability, including the selected A2
  neutral-factor target. Do not rebuild its owners or interpret closure as
  arbitrary-N completion, universal classification, novelty or whole-P1-A
  acceptance. Broader research is selected for framework value, not inherited
  as an automatic gate from the original issue.
- [#56](https://github.com/TanTsiChen/autoTQFT/issues/56) is closed for the
  published readable, untrusted research-report channel. Broad modular/Witt/
  condensation/atlas algorithms and their scientific claims remain separate;
  no new report-hash contract or carrier category is needed.
- [#29](https://github.com/TanTsiChen/autoTQFT/issues/29) is closed for the
  published complete cross-attempt comparison. Strict replay/resume and
  retained DB authority remain unchanged. Do not introduce another ID service
  or revive the retired campaign owner.

The [2026-10-01 issue review](reports/theory-scientific-architecture-review-2026-09-25.md#remote-issue-scope-and-disposition--2026-10-01)
records main-source checks, bounded fresh tests, closure reasons and the twenty
remaining numerical/full-chain issues. These are not twenty new theory tasks.
F-R2's supplied-witness consumers are received through #143/#144; do not
reschedule that closed delivery. The remaining agreed owner implementations
and their affected consumer receiving precede the joint P1-R structural/scale
decision and final candidate qualification.
The [bounded theory co-review](reports/theory-scientific-architecture-review-2026-09-25.md#numerical-interpretation-co-review--2026-10-01)
of numerical PR #138 at `69c50d82` closes the current #114/#122/#124/#130
meaning review, not whole-PR approval or receiving. Unresolved precision is
not a physical violation; finite measured data and exact category predictions
remain separate. Numerical methods owns its algorithms, tolerances and
qualification; full-chain owns integration. Reuse that co-review when unchanged
and review affected meanings of later deltas, without a new framework or gate.

A proven scientific defect in an advertised profile takes precedence.
A missing optional operation narrows that operation, not unrelated verified
results. New issue text, merged code, an unsupported stub or a passing gate
cannot silently change the release scope. Remote comments/closure require
separate authority.

### Readiness and publication

Use existing status, task records and evidence to match each advertised
capability and supported domain to the release candidate's source, scientific
controls and actual consumer acceptance. Name the still-unmet obligations;
neither an older passing source nor a broad open research ticket decides
readiness of the changed candidate. Do not add a release registry,
compatibility matrix or hash-lock system.
Before readiness, finish the obligations of the current approved release scope,
record the disposition of superseded TODOs, obtain required independent
and actual receiving evidence, and review current documentation for consistency.
A completed named study or scalar milestone alone closes neither P1-A nor P1-R.

Development uses the local proposer contract. API deployment is separate and
credentials never enter a release bundle. New-category novelty, unrestricted
enumeration/GL classification, exhaustive external reproduction, universal
physical realization and demonstrated LLM superiority are not guaranteed
first-release outcomes. Preparing readiness does not authorize a remote push,
release tag, product writer or database activation.

| Node | Required outcome | Explicit nonclaim |
| --- | --- | --- |
| M0 active-mainline extraction | coherent stage owners, lifecycle/gate checks, current docs, safe-copy regression | no full physical source contraction, new category, or product release |
| M1 experimental search readiness | real method-neutral calibration plus complete verifier-positive retention at its declared scope | no matrix qualification inferred from scalar controls, permanent LLM share or novelty |
| M2 source-blind scientific candidate | a complete positive with scoped identity/equivalence and retained provenance | no global census or database admission; literature-informed research is a separately labelled valid method |
| M3 scientific candidate release | for the first matrix research release, all capabilities and P1-A/P1-R conditions above, with claim-required independent evidence and actual receiving | earlier scalar M3 evidence retains its smaller scope; no product activation |
| M4 product/database release | separately reviewed trust, signatures, writer, migration, and rollback policy | no authority beyond the declared release scope |

</details>

<details>
<summary><strong>Long-computation policy</strong></summary>

## Long-computation policy

[AGENTS](../AGENTS.md#long-computations) and the
[operating guide](guides/execution.md#memory-budget-and-host-safety) own
launch, observability, conservative resume and storage rules. Use prior route
evidence, reusable immutable source/environment, fresh external outputs, actual
tmux compute and one passive observer per worker. Instrument the long phase,
not just liveness; report exact denominators or honest phase/native movement,
with dynamic cadence and no invented ETA. A running computation does not block
safe independent development.

</details>

<details>
<summary><strong>M0 closure boundary and remaining refactor</strong></summary>

## M0 closure boundary and remaining refactor

[M0](#m0--active-mainline-extraction-publication-boundary) is closed only at its
first-extraction scope. Whole P1-R must still satisfy its
[structural and physical conditions](#p1-r--physical-repository-focus-and-usability);
closed Z5/R4 science does not supply repository-wide maintainability or product
authority.

</details>
