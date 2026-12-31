# Development sessions and full-chain handoffs

This is the working agreement for the theory, full-chain integration and
numerical methods sessions, plus the user-assigned shared execution session.
It owns coordination and handoff requirements, not a second status or release
record. All development sessions follow the [remote issue rule](REPOSITORY_GOVERNANCE.md#remote-issue-tracking):
each identified issue needs a remote record, with its owner, evidence and repair
validation linked in the handoff; a local finding or PR comment is not enough.
[Status](../STATUS.md) owns implemented facts; the
[roadmap](ROADMAP.md#parallel-category-to-lattice-development) owns priority;
[architecture](ARCHITECTURE.md) and the scientific designs own module boundaries.
Earlier C implementation instructions remain in Git and the
[backend qualification report](reports/numerical-execution-backend-qualification-2026-09-09.md).

<details>
<summary><strong>Contents</strong></summary>

- [Objective and allocation](#objective-and-allocation)
  - [Incremental numerical receiving and adoption](#incremental-numerical-receiving-and-adoption)
- [Public-contract evolution](#public-contract-evolution)
  - [Producer and direct-consumer changes](#producer-and-direct-consumer-changes)
  - [Real E2E acceptance of numerical scientific deliveries](#real-e2e-acceptance-of-numerical-scientific-deliveries)
  - [Shared host adapter changes](#shared-host-adapter-changes)
- [Starting and closing work](#starting-and-closing-work)
  - [Review and checkout identity](#review-and-checkout-identity)
- [Storage responsibility at handoff](#storage-responsibility-at-handoff)
- [PR scope boundary](#pr-scope-boundary)
- [Accepted full-chain handoffs](#accepted-full-chain-handoffs)
  - [Theory category-input handoffs](#theory-category-input-handoffs)
- [Numerical execution and recovery](#numerical-execution-and-recovery)
- [Retained source copies and dependencies](#retained-source-copies-and-dependencies)
- [Context, scientific isolation and delegation](#context-scientific-isolation-and-delegation)

</details>

## Objective and allocation

The scientific objective is to propose lattice Hamiltonians for qualified
TQFT interpretations of rigorously verified categories, then obtain finite-size
evidence that supports, challenges or leaves those interpretations unresolved,
including evidence for other admissible theories. Known verified categories
suffice. Complete rank/ring enumeration and new-category discovery do not block
this work.

| Development session | Responsibility | Handoff and excluded authority |
| --- | --- | --- |
| Theory | Develop and qualify the high-rank/multiplicity category research framework: symmetry plus LLM category proposal, candidate-specific methods, exact completion/verification/identity and retained evidence; modularity and maintainability of that owned chain. Research reveals gaps and tests improvements, rather than imposing a parallel case-completion agenda. Bounded enumeration supports explicit finite claims and controls. | Complete typed category data, scoped operations and evidence through public boundaries. Scientific co-review or downstream use does not transfer lattice construction, target comparison, feedback or numerical implementation to theory. Experimental code is not trusted acceptance; complete data is not an implicit physical TQFT interpretation. |
| Full-chain integration | Develop the lattice proposer's autonomous construction research, tools and consequential method evolution; organize F studies, comparison/feedback, physical-input and category-interpretation receiving, research-history use and scientific consumer integration. | Research loops preserve independent checking and original evidence. Full-chain owns role inputs, information exposure and scientific transitions; shared transport and execution engineering have their own delivery owner. |
| Numerical methods | ED/DMRG solvers, convergence, spectral coverage, state and measurement semantics, numerical research judgment, complexity reduction and performance; scientific command drivers, demand estimates and numerical result interpretation. | Coherent numerical capabilities include affected direct consumers, applicability and validation. Full-chain co-reviews changed physical-input/exposure meaning; shared execution receives changed command requirements. Category meaning requires theory co-review. |
| Shared execution | Complete bounded repairs and qualifications of common local/PBS execution, process lifetime, resource accounting, transport, provider-error preservation, operational recovery and deployment. Own reproduction, implementation, affected-path tests, review fixes and integration/publication preparation for each assigned unit. | Scientific owners retain algorithms, intervention decisions, role grants and evidence meaning. Use existing common execution and host boundaries. A runtime receipt does not establish scientific acceptance or authorize new research, deployment cutover or publication beyond the user's scope. |

These are development assignments. Full-chain owns the numerical agent's
shared research consumer, allowed inputs, history, comparison and feedback
connections. Numerical methods owns reliable solver, spectral/subspace, error
and measurement operations and their direct consumer semantics. A runtime
numerical role selects methods, allocations and analyses within the supplied
physical question, including sizes and points that question leaves open. The
[follow-up boundary](design/lattice-proposer.md#numerical-follow-up-questions)
permits caller-selected growth and retained-state accuracy/coverage objectives
without prescribing solver settings or supplying target answers.
This development allocation does not determine the number of scientific
agents or merge their context and checking boundaries. Development builds and
qualifies those capabilities; it does not substitute its own research answers
for the isolated scientific roles.

The shared execution session supplies engineering capacity to those three
research systems. Each work unit names one lead owner and affected consumers
in the existing issue/handoff. Full-chain does not become the default implementer,
test runner or publication coordinator for another owner's runtime delivery.
Reuse unchanged qualification and review only consequential consumer changes.
Preserve an in-progress author branch until its owner explicitly hands it over;
receiving or reviewing that delivery is not permission to edit its worktree.
Ordinary research continuation remains with the runtime researcher, without an
additional development-session approval step. External dependencies retain
their actual blockers rather than expanding a finite execution unit indefinitely.

Before selecting a complete implementation or validation unit, inspect its
existing issue/PR, producing source and latest owner checkpoint. Shared execution
scope is not an automatic claim on every open runtime issue. Compare the actual
capability, failure and consumer: different files can still duplicate the same
work. Preserve an active owner's implementation, integration and retesting;
take a distinct assigned unit or an uncovered task with no competing implementer.
An explicit transfer receives the existing code, remaining work and evidence.
Resolve an ambiguous overlap before editing, while other independent work continues.

Receiving does not automatically require another review or test suite. Reuse
source- and platform-matched evidence; perform an assigned independent review or
check a concrete uncovered consumer/failure boundary. Repeating an owner's
retest requires a distinct qualification purpose; routine receiving reuses it.
An unavailable test prerequisite is recorded,
not worked around by repeated attempts or automatically promoted into new
production work without a demonstrated supported consumer need.

Theory's [framework-mainline reconstruction study](design/theory-development-execution-plan.md#framework-mainline-reconstruction-study)
proceeds through bounded capability-preserving units; its current progress is
recorded in Status, not a request to pause other owners. It preserves both theory-agent
research and direct full-chain mathematical calls; complete category DBs,
findings and method source are distinct products. Before a changed public API,
result layout or consumer cutover, theory supplies the old/new boundary, inherited
scientific guarantees, affected readers and qualification evidence. Full-chain
reviews its actual consumers; numerical methods co-reviews changed physical
meaning, not every internal theory reorganization. No receiving claim follows
from accepting this direction, and numerical-to-category inference remains
scoped research rather than a promised universal inverse solver.
Review the proposed public boundary before a relevant cutover; accept changed
consumers as usable batches arrive. Final joint closeout combines those actual
acceptances rather than deferring all receiving until theory refactoring ends.
Reuse unchanged evidence; do not restart numerical studies to acknowledge an
internal theory change.

For F-R2 TQFT interpretation, theory owns the original-parent/supplied-witness
mathematical connection, native deadline/progress and public derived output.
Full-chain owns explicit witness/budget forwarding, task/Worker/comparison
integration and role exposure. Numerical methods co-reviews consequential
S/twist orientation, dimensions, entropy and geometry conventions; the blind
numerical role does not receive target predictions. A supplied-output check
does not qualify an untested automatic input path. This does not transfer DSH
repair or numerical execution to theory. The [bounded owner packet](reports/theory-p1r-owner-handoff-2026-09-30.md)
separates sender qualification, consumer acceptance and publication.

The [first-release interpretation boundary](design/category-proposal-input.md#first-release-interpretation-boundary)
states the supported output and nonclaims. Modular-data literature or a useful
research supplement does not add witness discovery, inverse category inference
or a numerical measurement campaign to this handoff. Preserve mathematical
meaning and actual consumers, not the predecessor's task/session envelopes.

Whole-repository P1-R is the agreed reconstruction, not an open-ended maintenance
programme. Each session completes its scientific and architectural responsibilities
on its new line; full-chain coordinates shared consumers and combines their
actual receiving. Extract useful structures from required science rather than
inherit old interfaces or repeatedly ablate old workflows. Do not shift unfinished
reconstruction to later maintenance, claim joint acceptance from one local unit,
or make every future owner update a prerequisite. A repeated representation is
not proven redundant when scientific meaning, input mutability or recovery
lifetime differs.
The published F-R3/F-R4 trace closes its bounded consolidation. Numerical
methods owns physical solve/state/measurement operations, independent results
and necessary pending-execution dependencies; full-chain independently receives
their shared consumers. Historical reader names, research envelopes and output
layouts are not successor requirements. Theory returns its remaining
category-chain obligations, reusing qualified kernels and original-proof reviews.
Do not assign the remaining repository gap to one
session or count proposed changes as savings. Complete the agreed finite
implementation and consumer-receiving units before the joint scale decision,
as the user directs; that decision is not an implementation prerequisite.
Scope/constraint changes still require an explicit decision. Final joint claims
require the roadmap's structural and scientific acceptance, not merely an
interface test or a source count.

All development sessions follow the shared
[task-selection rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review)
within their owned priorities. Review useful outcomes and relevant alternatives,
not activity counts or automatic continuation of one case. These release/allocation
decisions do not become runtime research quotas, change scientific acceptance
or merge blind contexts. A shared-document handoff requests review of this
meaning, not takeover of another session's plan or implementation.

The existing [input increment](reports/hypothesis-informed-research-2026-09-13.md)
qualified explicit packets, immutable history and separate original/alternative
assessments. Those completed informed/control episodes and their original
sources remain unchanged. Numerical delivery `6d33fdb9` supersedes earlier
recommendations with a default of no supplied target answers, optional selected
hypothesis assistance and no mandatory baseline/disclosure sequence.
Full-chain owns preparation, shared role instructions, historical exposure and
comparison/feedback receiving. Numerical methods owns evaluation of useful
blind physical interpretation, using independently grounded finite facts and
specific unanswered questions. Passing transport or eigensolver controls alone
does not qualify that judgment. Reuse existing inputs and tools; request a
producer change only for a concrete numerical gap. The current receiving work
is recorded in the [policy report](reports/numerical-blind-policy-receiving-2026-09-13.md).
Supplied hypotheses do not establish numerical correctness or phase identity.
A context-bearing development session cannot substitute for a blind scientific
role, and deleting hypothesis text cannot make prior informed research blind.
No central runtime agent is required. Qualified deterministic policies may make
their declared adaptive choices without an LLM at each step.

E/F/G scientific coordination belongs to full-chain; D, scientific command
drivers and numerical execution consumers remain with numerical methods.
Shared execution owns common local C and cluster/PBS engineering under the
boundary below. The earlier temporary C compatibility review remains a closed
historical delivery; the present user-assigned execution role owns its newly
selected units. Full-chain integrates the scientific connection of C/D to
research workflows and historical readers. A separate task or checkout is used
only for a bounded independent need.

Receive a complete useful capability or repair, rather than integrating every
intermediate commit. Numerical and theory development can continue while
full-chain develops lattice proposer construction, feedback and method reuse
on an explicitly selected usable baseline. A pending delivery blocks only
work that requires it. Known defects retain their restrictions; an older
acceptance does not make an affected operation safe. Receiving remains a
bounded responsibility alongside lattice proposer research, not its replacement.

### Incremental numerical receiving and adoption

Receive usable numerical deliveries alongside construction research and valuable
candidate studies. At a work-unit checkpoint and before selecting or launching
a new numerical inquiry, review relevant owner deliveries against the concrete
scientific question. A correctness finding affecting active work or retained
conclusions needs earlier impact review, even while its repair is pending.

Separate notice of a finding, qualification of a delivery and actual consumer
adoption in the existing handoff. Review the changed semantics, tested source,
applicability, affected callers and whether original states or measurements
remain usable. Scientific-core acceptance follows the
[real E2E rule](#real-e2e-acceptance-of-numerical-scientific-deliveries); a promising
diagnostic or guidance experiment is not yet a qualified repair. Reuse unaffected
evidence and run the checks warranted by the changed responsibility.

Adopt a reviewed usable baseline in a new inquiry or explicitly recorded
continuation. Running work retains its frozen source and original receipts.
If a confirmed defect invalidates an active operation, assess and stop or repair
the affected work through its owning caller at a safe boundary. Preserve valid
completed evidence; do not hot-patch the running source or restart unaffected
studies merely to synchronize versions. Different-source continuations keep
their attribution and do not become one fresh common-source release campaign.

Receive completed numerical results through independent comparison and actual
original-proposer consequences where that proposer exists. Review whether a
caller-supplied subquestion still carries the original scientific objective;
finishing the selected investigation alone need not answer it. Numerical owns
within-inquiry scientific judgment, while full-chain owns this delegation and
receiving boundary. A reasoned finite conclusion or unresolved stop remains
valid. No new controller, report schema or fixed continuation quota is required.

For numerical receiving of #561, selected deterministic stages run independently
of model turns. Long ED/DMRG commands still need scientific attention at intervals
chosen from their stage, progress and possible intervention, including without
new output, as described in the [numerical role](../prototype/autotqft/numerical/README.md#research-role).
The existing Host resumes the same supplied question/context and original jobs
at that review time; transport-access retries use inference-free observations.
The #562 native control qualifies this execution boundary, not the merits of its
scripted decisions. Actual autonomous decisions and reasonable-stop controls
remain with #545/#560. Running studies retain their declared inputs and sources.

For actual F studies, isolated numerical roles select methods and any unspecified
sizes, schedule solves and perform initial analysis using permitted physical
inputs, numerical policy/resources and original history. Qualified deterministic
policies and drivers may make the declared adaptive choices without an LLM at
every step. Full-chain frames the research question and receives frozen results
before target-aware comparison and feedback. Selected questions and hypotheses
enter only through explicit research packets with recorded exposure; a
development session's context is not an implicit numerical input. See the
[numerical input boundary](design/numerical-input.md).

Each theory handoff retains its completeness type, especially complete N/F
versus complete N/F/R, the verifier's proposition/domain, assumptions,
conventions and identity/equivalence scope. Partial data and nonresults keep
their actual type. Neither completeness type alone establishes a modular
physical TQFT. Use existing contracts, without another wrapper or schema.

Concurrent theory work stays separately owned. Locate active owners through
Git worktree metadata and follow the
[tracking rule](../PROJECT_CONTINUITY.md#track-concurrent-theory-development).
Consume public interfaces and compatible completed evidence; preserve other
worktrees and their computations. Directory names and copied source do not
establish an accepted version or a new development owner.

## Public-contract evolution

Ownership requires reviewed changes; it does not freeze a public contract
permanently. Numerical methods may propose and implement improvements to public
interfaces or physical representations when a concrete scientific or performance
need justifies them. The delivery states the need, applicability, changed
semantics, implementation and validation, including relevant failure cases and
effects on existing consumers and retained artifacts.

Full-chain coordinates scientific acceptance and scientific-consumer integration. Changes
affecting category meaning, including category completeness, conventions,
identity or interpretation as a physical target, require theory co-review.
Until acceptance, the proposed contract remains a scoped candidate; no session
silently replaces the shared interpretation in another worktree.

A physical representation defines the physical problem, not solver knobs,
expected target multiplicities or phase-acceptance fields. Preserve that
separation and the blind input boundary when evaluating an extension. Use
the existing contract and writers; introduce a new version only when an actual
contract change requires it, not for each refactor or handoff. Do not rewrite
completed evidence to make a changed implementation appear compatible.

### Producer and direct-consumer changes

Assign a coupled change by its scientific meaning, not by file or directory.
The producer owner includes affected direct readers, comparisons and retained
history paths in the same delivery. For example, moving a measurement from a
physical field into a diagnostic field requires its comparison consumer to
retain the diagnostic without treating it as a physical result. A numerical
owner may make that coordinated change in a shared module; full-chain reviews
the integration rather than leaving the consumer half unassigned.

Numerical methods leads changes to state identity, spectra, precision,
measurement meaning and allocation. Full-chain leads changes to prepared role
inputs, exposure, research-loop transitions, target/alternative interpretation
and lattice proposer feedback. Category completeness, conventions, identity
and mathematical TQFT interpretation require theory co-review. If one change
crosses these meanings, agree its lead owner and affected consumers before
editing; preserve other sessions' worktrees and avoid concurrent edits to the
same coupled implementation.

Sender controls exercise the changed public operation and its failure boundary,
including affected direct consumers and historical records. Receiver controls
exercise the cross-module handoff and consequential use of its result. An E2E
episode checks composition but does not replace targeted checks for state
selection, physical/diagnostic distinctions, decoding/allocation or retained
evidence. Neither side's passing tests alone establish the other's acceptance.

Scientific-core reviews in all three sessions require real-agent E2E evidence
through the affected scientific operation and its consumers. Inspect the actual
claims, evidence and consequential research use. Focused tests and retained-data
replays supplement this requirement; select the E2E scope from the changed
scientific responsibility and the
[motivating failure or capability gap](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review),
not an inherited benchmark list. A successful different category, lattice
candidate or numerical model does not close the original gap. Full-chain
receiving checks how the original affected evidence reaches comparison,
feedback and the next research decision; reaching a terminal record alone is
insufficient. Reuse unaffected results without bypassing the changed decision.
Publication gates and purely operational changes retain their own validation
scope.

### Real E2E acceptance of numerical scientific deliveries

The [full E2E release scope](ROADMAP.md#first-release-benchmark-and-publication-boundary)
covers all models in testsets 1 and 2 under the roadmap's evidence requirements.
That owner also defers the set-3/4/5 capabilities beyond first-release
development and acceptance; retained catalogs or references do not create
implementation, integration or qualification duties for this release.
The full topological-data list remains the agent's general research goal;
release acceptance is a separate evaluator responsibility. Numerical research
owns evidence and physical assessment; the target-aware comparison role owns
comparison with the proposed TQFT. Do not pass benchmark answers or the reduced
release checklist to the numerical agent, or treat a missing required extraction
as a negative phase verdict. Numerical also supplies
defensible assessments of every historical lattice proposal; full-chain owns
complete coverage, usable inputs and consequential feedback. At each checkpoint,
the two owners judge further exploration from its scientific value and actual
work through the common PBS layer, without treating smaller budgets as the
efficiency objective. These obligations retain the roadmap's distinct endpoints.
A focused delivery receives only its
demonstrated scope; neither session can replace full acceptance with a mature
subset or model-specific repair instructions. Use the same general tools and
role, keeping evaluator answers outside the numerical agent's context.

Every delivery affecting the numerical scientific core requires real-agent E2E
evidence for acceptance, including incremental changes to solvers, state or
measurement semantics, convergence assessment and scientific interpretation.
Exercise the delivered capability from the physical Hamiltonian and conditions
through actual computation, retained measurements and research assessment. A
measurement-only change may reuse qualified original states while actually
executing the changed measurement; it does not requalify their solver. The
full-chain receiver also checks consequential use through the affected comparison
and lattice proposer feedback. Keep the numerical role blind to target answers;
target-aware comparison remains a separate role. A scripted replay, mocked
solver, retained-data-only review or successful process exit does not replace
this acceptance.

Select cases for the delivery's scientific scope and affected consumers. An ED
run does not qualify a changed MPS path; a successful easy case does not qualify
changed difficult-MES decisions. Check the actual state precision, measurement
applicability, conclusions and downstream action, not only whether a run ends.
Do not prescribe the desired phase or manufacture unavailable topological data
to obtain a pass. Conditional or unresolved science can be a correct result;
never reaching the delivered operation leaves that part unqualified. Focused
failure controls remain necessary alongside E2E, and a restricted regression
episode must be labelled separately from normal autonomous research.

Record the tested source and receiving head, physical inputs, actual methods
and sizes, delivered capabilities exercised, original evidence, conclusions and
remaining gaps in the existing handoff/report. Numerical methods owns the
scientific qualification; full-chain owns independent consumer acceptance.
Retain completed evidence and reuse unaffected qualification after reviewing
intervening changes. Do not rerun scientific campaigns for unrelated prose
changes. These acceptance runs are separate from the ordinary pre-push and CI
selection; they add no per-push campaign, runtime acceptance controller or new
handoff schema. Unavailable execution leaves receiving incomplete without
rejecting the physical candidate or blocking unrelated development.

The [initial receiving exercise](reports/fullchain-numerical-e2e-receiving-2026-10-12.md)
records a fresh ED-to-feedback episode separately from retained-evidence review
and the unexercised native-solver, MPS and remote-execution scopes.

### Shared host adapter changes

All three sessions use the same
[PBS submission owner](../prototype/autotqft/execution/PBS.md#project-wide-submission-boundary).
Shared execution coordinates common execution changes and concurrent-caller receiving;
theory and numerical owners qualify their own commands, environments and host
grants through that entry. Any session may implement the agreed shared change,
with one editing owner. Do not build per-domain cluster managers, node locks or
independent retry policies. Common execution does not merge scientific roles.

Use the useful qualified DSH services through explicit domain bindings; current
Worker, program and Session packaging is not a required successor interface.
Scientific operations, necessary domain research state and independently usable
products keep their owning meanings. Common transport does not imply a common
research controller, runtime context, grant or information exposure.

Any development session may propose and own a justified shared-adapter change.
Name one editing owner and the affected consumers in the existing handoff before
coupled edits. Shared execution leads generic transport/lifetime integration;
full-chain leads scientific transitions, role exposure and comparison/feedback.
The unit's lead owner carries integration and actual receiving to completion. Keep one
implementation of each needed common transport/lifecycle responsibility, not
per-domain Worker forks or a universal context/registry. Check other roles where
shared behavior changes. Independent domain work continues between handoffs.

Theory applies its [research/DSH boundary](design/theory-development-execution-plan.md#theory-research-and-the-dsh-adapter),
including open method execution, feedback, reusable findings and independent
category products. Joint design input is reviewed against the owner's actual
code and scientific goals; it is not blanket acceptance of another worktree,
new runtime permission or a requirement to copy numerical/lattice organization.
Record accepted design, implemented cutover, qualification and consumer receiving
separately. Use the [existing owner packet](reports/theory-p1r-owner-handoff-2026-09-30.md#theory-review-of-the-joint-host-boundary--2026-10-04)
for the current theory disposition, not another coordination mechanism.

## Starting and closing work

Apply the [reconstruction guidance rule](DOCUMENTATION.md#reconstruction-guidance)
to active instructions received with each coherent unit. Sender guidance does
not become a joint decision solely by being committed; every owner, including
full-chain, records its actual scoped reconciliation.

Read AGENTS.md, this agreement and current status/roadmap. Identify the owning
session, receiving branch and selected reviewed baseline. Theory, full-chain
and numerical methods retain their owning worktrees; each publication uses
an isolated branch under the [PR scope boundary](#pr-scope-boundary). A receiving
branch's accepted checkpoint is not automatically accepted in main or published
remotely.

Each handoff supplies:

- the scientific question or defect, lead owner and intended receiver;
- the exact baseline and delivery commit, its branch, and any necessary
  inherited dependency delta; identify uncommitted work separately;
- its own changed files, changed semantics and affected direct/public consumers;
- the scientific proposition, applicability, focused validation, retained
  failure evidence, limitations and evidence locations;
- any live worker, source-path or runtime dependency that still needs the copy;
- the intended receiving branch, outstanding decisions and next owner action.

Use this list in the existing task, PR or handoff note; no new schema or
per-commit report is required. All sessions apply the
[local configuration boundary](PRIVACY_AND_INFORMATION_POLICY.md#local-configuration-boundary)
to handoff text, filenames and attachments. Keep concrete deployment settings
local and identify retained runs with neutral IDs.

A new or resumed session reads this agreement and the current status/roadmap
before using a delivery. Updating one checkout
does not update another session's context or checked-out files.

Prefer focused commits on that baseline. For an uncommitted delivery,
distinguish its owned delta from inherited dirty changes; `git diff HEAD`
alone may include both. Preserve the original source while transferring only
the reviewed delta. Resolve shared-file conflicts in the receiving workflow,
retaining already qualified behavior rather than copying an entire old tree.

| Completion state | Required record | Does not establish |
| --- | --- | --- |
| Method/delivery complete | Sender records the baseline, owned implementation, declared applicability, validation and failure evidence. | Consumer integration, broader scientific claims or publication. |
| Integration complete | Receiver reviews actual bytes, checks affected consumers and relevant historical reads, records the accepting commit and receiving branch, and synchronizes task status. | Acceptance in a different branch, remote publication or a product/database release. |
| Publication complete | Record the actual published revision and destination, its reviewed scope and publication checks under the existing procedure. | Stronger mathematical/physical claims or product authority beyond that scope. |

Record these states separately in existing task/report records; do not add a
new status framework. A patch that applies, a passing sender test or uncommitted
integration work is not a completed recorded integration. The receiver replays
relevant task events through the ledger writer, without merging independent
ledger files verbatim or duplicating events. Sender and receiver synchronize
their own task status at handoff closure. Subsequent work uses the accepted
baseline, not an accumulating old delivery copy. Publication remains a
separately authorized action.

### Review and checkout identity

At review start, record the PR/base and proposed head, the actual checkout HEAD
and whether its working tree has changes. Obtain the remote PR head when
available. If offline, name the cached commit and leave remote freshness
unconfirmed. Compare the actual review source with the proposed revision before
attributing a finding or test result to the PR. Uncommitted checks remain
checks of that explicit delta, not of the remote commit.

Git worktrees share objects and references, but have independent checked-out
files. A push or fetch does not advance a sibling worktree's HEAD, especially
a detached review snapshot. Reuse a suitable idle checkout for the selected
revision; preserve active frozen computations and their source. If the PR head
changes during review, state which commit the result covers and review the
relevant intervening delta before declaring the new head checked.

Record publication, receiving and review identities in the existing task/PR
record. Retire an obsolete review copy after its consumers have ended, retaining
required evidence and a restoration route for any source still needed under the
[source lifetime rule](guides/execution.md#safe-copy-rule).
This requires no permanent review session, new controller or current-code lock
on completed scientific results.

## Storage responsibility at handoff

Apply the [work-unit storage lifecycle](guides/execution.md#close-completed-work-without-retaining-every-working-copy).
Each creator owns its temporary source, staging and transfer copies. Receivers
declare remaining path/runtime dependencies and release them explicitly when
finished. Reuse suitable source/environments, keep independent run outputs and
retain necessary science plus recoverable actual source. Record disposition in
the existing handoff; do not assume a copied checkout must remain indefinitely
or delete original scientific evidence merely because receiving passed.

## PR scope boundary

Publish a complete usable responsibility and its necessary consumer changes,
not an internal module or an entire long-lived development branch by default.
Review can proceed by focused commits and owner responsibilities before that
delivery is complete. Local incremental receiving does not require incremental
main-branch cutovers.

Category/theory science and repository-wide reconstruction use their own
publication branch, head and PR, separate from numerical/full-chain increments.
Scope follows scientific responsibility rather than directory names: this
theory cutover includes its mathematical operations, independent products,
research/direct callers and necessary shared-consumer adaptations. Theory and
full-chain confirm that dependency closure on named sources and review their
respective responsibilities. This is not a general mixed-PR exception, a transfer
of ownership or permission to include independently useful lattice/numerical
reconstruction. Do not restore obsolete interfaces solely to split one coupled
theory responsibility. Separate prerequisite PRs remain appropriate when each
merged state works on its declared scope. Numerical and full-chain changes may
share their own PR when they form one coherent reviewed delivery.

Numerical reconstruction is delivered as its own complete owner package after
its full E2E qualification, including affected direct consumers. Public meaning
and dependencies can be reviewed earlier. Neither that owner E2E nor a theory
package pass establishes final joint release qualification; unrelated theory
and lattice work need not wait for numerical readiness.

Start a publication branch from a named, reviewed published-main commit and
assemble only the agreed delivery. Before the first review push, complete its
required consumer join, affected whole-path checks and ordinary development-push
gate on the actual proposed head. A draft PR may then expose the complete
cutover for contributor review without claiming final release acceptance.
Independent review is required before merge; corrections stay in that PR and
refresh affected validation. Push and merge remain separately authorized.

Before each push for a PR, inspect both its commits and its full diff against
the intended base. Keep only the declared delivery and its necessary receiving
changes. Review and test the exact proposed head, including applicable E2E
checks; refresh affected validation when integration changes that head. A pass
on an earlier combined snapshot does not qualify a differently assembled head.
Preserve contributor credit and replay coordination events through their
existing writers when assembling deliveries. Do not copy another session's
checkpoint or turn all its local history into publication scope. The existing
handoff names sources, included/excluded responsibilities, validation and
remaining dependencies; no new publication framework or gate is needed.

## Accepted full-chain handoffs

The [finite-space ED receiving review](reports/numerical-ed-release-receiving-2026-09-12.md)
accepts numerical `e83c3cc6` through the existing shared consumers. Explicit
states, ordered products, finite TEE/MES and conditional modular measurements
retain their physical and spectral assumptions. The full-chain session receives
these tools; continuing solver, sector/archive and measurement qualification
belongs to the numerical methods session. Current and completed research runs
keep their original frozen sources.

The numerical owner delivers the bounded [requested-count increment](reports/native-hermitian-requested-count-2026-09-10.md): an explicit optional PRIMME boundary, partial-return handling, native work units and qualified precision controls. Full-chain receives the small shared option/source-binding delta through its existing entrypoint. The [expanded numerical qualification](reports/parallel-matrix-free-policy-2026-09-11.md) rejects a universal PRIMME cutover because it loses previously verified useful subspaces. That earlier calling policy is historical. The current standard SLEPc replacement is qualified in the [standard-ED receiving review](reports/standard-ed-fullchain-receiving-2026-09-13.md); further changes must compare every required subspace and complete cost.

PR #38 supplies the accepted full-chain/numerical/optional-symbolic baseline
`0fd3954d`, following PR #36 at `c082fc8f`. Theory receives that committed
baseline while preserving its own later mathematical and refactoring changes.
Joint qualification and its receiving commit belong in current status; the
upstream merge alone does not qualify the combined theory checkout. New shared
work uses a selected accepted baseline, not an old delivery copy's dirty state.
The current development allocation above governs new work. The
[PR #40 receiving](reports/theory-pr40-receiving-2026-09-15.md) joins the newer
remote main with retained theory changes and qualifies their shared consumers.
Current baselines belong in [status](../STATUS.md), not in the older PR
milestones above.

### Theory category-input handoffs

The [category-to-lattice delivery status](../STATUS.md#category-to-lattice-delivery)
owns current receiving commits, pending increments and publication state.
This agreement does not maintain a second handoff chronology. Detailed checks
remain in the linked delivery and receiving reports.

Each increment requires its own receiving record: an accepted complete category
entry does not implicitly accept later construction data, gauge normalization,
subcategory propagation, navigation changes or product construction. Sender-side
mechanical lattice reads qualify transport, not receiving-owner acceptance or
scientific construction usefulness.

Completed readers preserve original N/F or N/F/R and evidence, supplied gauge
and exact values, and absence of optional historical metadata. They do not
construct missing data. Group/modules, splitting bases and coordinate-metric
candidates retain their declared status; they do not establish physical symmetry
actions or the identity-metric physical profile. Unavailable optional
double-braiding arithmetic does not block an otherwise complete category input;
its absence means uncomputed, not absent braiding or a trivial transparent sector.
Physical interpretation and microscopic usefulness require their separate checks.

Numerical methods owns producer-side scientific and public-interface tests;
full-chain owns receiving from planning through collection, analysis and
feedback. Reuse representative immutable outputs across these tests rather
than duplicating all expensive numerical work. C is not a mandatory dependency
of isolated method tests. Its minimal public execution contract does not add a
persistent model service or a second cross-job scientific scheduler. The
[minimal C review](reports/minimal-numerical-execution-review-2026-09-11.md) and
[symbolic receiving review](reports/symbolic-receiving-review-2026-09-12.md)
retain their exact deliveries, failures and applicability.

C's [provenance correction](reports/numerical-execution-provenance-2026-09-09.md),
the [adaptive D delivery](reports/adaptive-low-energy-manifolds-2026-09-10.md)
and [C compatibility review](reports/c-adaptive-execution-compatibility-2026-09-10.md)
are accepted. The [receiving review](reports/adaptive-study-integration-2026-09-10.md)
records exact source comparisons, affected consumers and unchanged historical
reads. Preserve original request/job/result attribution, private raw-request
boundaries and blind-history limitations. F's resource and geometry planning,
working-column accounting, original failures and frozen analyses remain under
the [finite-size study report](reports/finite-size-geometry-study-2026-09-10.md).
These accepted deliveries do not complete F's convergence, useful scaling,
spectral coverage or phase claims.

Earlier E/G, C/D, provenance-correction, compatibility-review and integration
checkouts are retained delivery or dependency sources, not additional active
development owners. Locate their exact baselines through Git and local records;
neither a branch name nor copied source establishes acceptance. No directory
removal follows from this handoff closure.

## Numerical execution and recovery

Shared execution owns audit, implementation and maintenance of the common local
command backend, cluster configuration, PBS submission/job controls, resource
accounting and execution-policy plumbing.
Theory and numerical owners specify their scientific execution policies and
qualify their callers; numerical methods also owns its scientific drivers,
numerical environments and result interpretation. Shared execution owns generic
result transfer/collection; changed scientific artifact meaning stays with its
producer and direct consumers. This does not create separate remote-execution
implementations for each side. Use the existing
[numerical execution contract](design/numerical-input.md#numerical-execution-and-scheduling)
and scoped backend qualification rather than starting another scheduler.

Maintenance ownership does not make cluster execution numerical-specific.
Theory, numerical and full-chain callers use the one shared
[PBS command boundary](../prototype/autotqft/execution/PBS.md) for submission,
observations and job controls. Each side selects its execution policy as ordinary
resource/placement requirements; do not embed that policy in scientific kernels,
add a per-side submitter or make C dispatch on scientific roles. Native PBS owns
queueing and allocation. Site pool names, topology and optional occupancy
commands remain one shared, operator-owned private configuration authority,
not independent copies per session or worktree. Changes to common placement, resource
accounting or observation behavior must be received through the affected direct
and agent-host consumers; a theoretical caller fix alone is not shared closeout.
The current shared pool-placement work is tracked in
[#346](https://github.com/TanTsiChen/autoTQFT/issues/346), separately from
[#246](https://github.com/TanTsiChen/autoTQFT/issues/246)'s site qualification.
This boundary correction does not itself implement native pool placement or
change existing private host grants.
The theory sender's [receiving packet](reports/shared-cluster-policy-handoff-2026-10-17.md)
records current changes, private-reference access, remaining work and acceptance.

Recovery ownership is not a promise of new recovery behavior. State and test
the supported failure model and reusable unit. Reconnection and collection of
completed results are not partial eigensolver resume or host-reboot recovery.
Existing conservative resume rules and immutable completed-data boundaries
remain unchanged; unsupported recovery stays explicit.

The compute-side driver runs admitted stages without agent heartbeats,
provider access or a live control connection. A passive watcher cannot submit,
retune or stop science. Use separate qualified job controls; preserve failed,
unknown, refused and unresolved outcomes. Operational success is neither
solver convergence, complete spectral coverage nor a phase conclusion.

## Retained source copies and dependencies

Closing a development role does not make its directory disposable. An old
checkout may supply runtime dependencies or source required by a running
computation, historical reader or retained evidence. Review these references
before any separately authorized cleanup; ancestry, a clean tree and an ended
terminal are insufficient on their own. No directory removal is part of this
agreement. Keep machine-local dependency locations in ignored local records.

Detached worktrees are computation, validation or review snapshots, not extra
development owners. Known-long work follows the existing
[safe-copy rule](guides/execution.md#safe-copy-rule). Preserve independent
write roots and measured aggregate resource headroom.

## Context, scientific isolation and delegation

Developers may know the target. Runtime blind planning and initial analysis
use fresh isolated contexts with only allowed physical inputs, numerical
policy/resources and blind history. Development conversations, target
predictions, proposer/comparison context and revealing operational metadata
are excluded. Freeze blind results before target-aware comparison; later
feedback cannot rewrite them. Neither an execution host nor an integrator
acquires scientific acceptance authority from its operational role.

Runtime scientific tasks follow the
[task conversation and handoff contract](design/lattice-research-database.md#task-conversations-and-scientific-handoffs).
Original native conversations remain task/role-local; other tasks receive
selected scientific products and scoped questions through existing channels.
The development handoff checklist above does not authorize sharing a developer's
or another role's conversation with blind research. Shared knowledge and message
delivery do not transfer task authority or require monitoring every peer.

Use one context-bearing development session per workstream. Necessary bounded
delegation follows [AGENTS.md](../AGENTS.md#delegation), including
`gpt-6-astra` with `reasoning_effort: "max"`; this agreement does not authorize
subagents or create a runtime agent hierarchy. Existing sessions must explicitly
reread it; changing a document does not refresh their memory or runtime access.

Write repository text in English. Local credentials, provider configuration and
unnecessary machine-specific details stay outside Git and delivered source.
