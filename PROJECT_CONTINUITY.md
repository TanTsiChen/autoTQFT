# Project continuity

This document preserves durable lessons for working on autoTQFT. It does not
own current status, priorities, commands, or task history; those belong to
[STATUS.md](STATUS.md), the [roadmap](docs/ROADMAP.md),
[Install and operate](docs/INSTALL_AND_OPERATE.md), and `tasks/ledger.jsonl`.

<details>
<summary><strong>Contents</strong></summary>

- [Preserve the scientific mainline](#preserve-the-scientific-mainline)
  - [P1-R supports scientific research](#p1-r-supports-scientific-research)
  - [Name proposal roles explicitly](#name-proposal-roles-explicitly)
  - [Tie process obligations to a concrete purpose](#tie-process-obligations-to-a-concrete-purpose)
  - [Periodic scientific-focus review](#periodic-scientific-focus-review)
  - [Track concurrent theory development](#track-concurrent-theory-development)
  - [Review contributed numerical methods and reuse verified evidence](#review-contributed-numerical-methods-and-reuse-verified-evidence)
  - [Keep development branches and run snapshots distinct](#keep-development-branches-and-run-snapshots-distinct)
  - [Complete objects, not attractive fragments](#complete-objects-not-attractive-fragments)
  - [Keep coordinates and methods orthogonal](#keep-coordinates-and-methods-orthogonal)
  - [Separate existence, enumeration, and novelty](#separate-existence-enumeration-and-novelty)
- [Build trust at proposition boundaries](#build-trust-at-proposition-boundaries)
  - [Qualify the verifier, then verify every candidate](#qualify-the-verifier-then-verify-every-candidate)
  - [Treat identity and equivalence as science](#treat-identity-and-equivalence-as-science)
  - [Preserve typed nonresults](#preserve-typed-nonresults)
  - [Keep external claims source-local](#keep-external-claims-source-local)
- [Make long computation inspectable](#make-long-computation-inspectable)
  - [Use prior evidence to classify heavy work](#use-prior-evidence-to-classify-heavy-work)
  - [Instrument the black box itself](#instrument-the-black-box-itself)
  - [Separate process durability from resume](#separate-process-durability-from-resume)
  - [Isolate heavy work](#isolate-heavy-work)
- [Keep the repository shaped like the science](#keep-the-repository-shaped-like-the-science)
  - [One owner per stage](#one-owner-per-stage)
  - [Retire obsolete experiments without perpetual compatibility](#retire-obsolete-experiments-without-perpetual-compatibility)
  - [Prefer minimal scientific machinery](#prefer-minimal-scientific-machinery)
  - [Configure numerical threads per job](#configure-numerical-threads-per-job)
  - [Choose languages per fixed workload](#choose-languages-per-fixed-workload)
  - [Treat code quality as a correctness condition](#treat-code-quality-as-a-correctness-condition)
  - [Audit the mathematics before changing its implementation](#audit-the-mathematics-before-changing-its-implementation)
  - [Separate operation cost from acceptance](#separate-operation-cost-from-acceptance)
  - [Qualify the complete verifier path](#qualify-the-complete-verifier-path)
  - [Read a nonresult from its cause chain](#read-a-nonresult-from-its-cause-chain)
  - [Probe integration seams with the smallest real request](#probe-integration-seams-with-the-smallest-real-request)
  - [Children share descriptors and process groups](#children-share-descriptors-and-process-groups)
  - [Keep physical-node observation and native allocation distinct](#keep-physical-node-observation-and-native-allocation-distinct)
  - [Keep attempt denominators separate from successful outputs](#keep-attempt-denominators-separate-from-successful-outputs)
  - [Exhaustive canonicalization dies on ties](#exhaustive-canonicalization-dies-on-ties)
  - [Cleanup globs must not match evidence](#cleanup-globs-must-not-match-evidence)
- [Keep collaboration controllable](#keep-collaboration-controllable)
- [Keep documentation coherent](#keep-documentation-coherent)
- [Human decisions remain explicit](#human-decisions-remain-explicit)

</details>

## Preserve the scientific mainline

A researcher may bring fusion rules, a target theory or a Hamiltonian.
Keep each entry point useful independently. Exact verification answers
questions about the supplied data. Physical interpretation records the
additional assumptions behind predictions. Independent numerical work
produces observations and an assessment before comparison with a target.

When these systems are connected, preserve the input and evidence for
each claim. An unresolved physical interpretation must leave the
mathematical result available. A measurement remains useful even if the
comparison requires a theory beyond the interpreter's supported cases.

For full-chain research, automation should produce scientifically valuable points
for human assessment and guidance, including credible positive leads and scoped
adverse findings. Apply the [research objective](docs/design/lattice-proposer.md#scientific-progress-and-expert-intervention)
without equating useful progress with continuous execution or zero intervention.
Keep the threshold for surfacing a promising candidate separate from phase
confirmation, and examine missed positive opportunities when qualifying behavior.

The numerical scientific mainline is **2+1-dimensional phases with intrinsic
topological order described by a low-energy TQFT**. Scientific progress must
increase evidence about two-dimensional candidates: candidate ground manifolds,
bulk-gap and splitting trends, local indistinguishability, robustness, topology
and geometry dependence, and applicable entanglement or modular measurements.
The general numerical research goal is autonomous, reliable ED/DMRG extraction
of the
[declared TQFT comparison data](docs/design/first-round-numerical-protocol.md#topological-comparison-boundary),
with the necessary low-energy and physical diagnostics. The
[first-release criterion](docs/ROADMAP.md#first-release-benchmark-and-publication-boundary)
evaluates a specified subset on the agreed benchmarks; it neither narrows those
general goals nor becomes an instruction to measure every observable on every
candidate. Qualify accurate observables and useful agent judgment; a larger
tool catalogue is not the release target. Here small ED sizes are relative to
DMRG, tensor-network and VMC methods; they are not a fixed 3x3 limit. Prioritize the existing research
cycle's correctness and scientific usefulness, with size growth chosen to
resolve its physical questions. The largest reachable dimension alone is not
the acceptance criterion.
One-dimensional chains, ordinary magnets, symmetry-breaking, SPT and boundary
controls qualify methods or distinguish competing explanations. Their larger
Hilbert spaces or successful calculations alone do not advance that mainline.
Use such controls for a concrete unresolved numerical or interpretive need;
do not make a broad generic ED campaign a prerequisite to useful 2D research.
Keep numerical algorithms and finite-space interfaces generic. A well-studied
topological benchmark does not authorize a constructor-specific solver or
feeding its expected answers or construction recipe to the lattice proposer
or a target-blind numerical role. Knowing the overall research objective does
not imply that any supplied Hamiltonian must realize topological order.

The eventual knowledge base connects theory, numerics, and experiment. Keep
real-material modeling distinct from quantum-simulator implementation, and
record what each experiment actually tests. State preparation, controlled
dynamics or braiding, and evidence for a Hamiltonian's low-energy phase do not
establish one another. Analog/digital labels alone do not determine the claim.
DFT combined with strong-correlation numerical methods belongs to a later
material-modeling extension, outside the current version's design scope.

Complete-category acceptance constructs or completes only missing data, then
verifies the full declared NF/NFR and retains its evidence. Scoped identity and
physical interpretation are separate operations, not retention prerequisites.
This is a path within theory research, not a required workflow for every
mathematical call or partial finding. Realization can consume a suitable
fixed target while theory development continues independently. Keep exact
category validity, numerical support, and product/database authority distinct;
progress in one does not establish the others.

The theory delivery is an extensible, replaceable agent-facing research chain
with qualified tools, through whole-repository P1-A/P1-R closeout. High-rank/
genuine-multiplicity research through symmetry plus LLM category proposal is
the principal use case. Development uses research to discover capability gaps,
test scientific reliability and improve practical methods; completing the
research agenda is not a parallel framework-delivery obligation. Independent
scientific results retain their value and attribution. Low-rank demonstrations
remain controls. Refactoring serves clear ownership, usable tools and practical
method extension, not a continuing shrinkage target or counts alone. A case study
or local refactor does not close the whole release. Other-owner acceptance
remains an obligation, not permission to edit another session's worktree.

Optional research tools must preserve existing scientific paths. Review actual
tool and skill exposure, defaults and callers: a module's representation limits,
experimental qualification and execution budget apply to that module, not to
candidate admissibility elsewhere. An unsupported optional calculation must
leave other applicable research paths available. Human-operation instructions
and approvals stay in that interface; autonomous scientific roles must not
inherit them through shared skill discovery. Test the relevant existing paths
with the new capability unavailable, as well as testing the new capability.

### P1-R supports scientific research

P1-R names the agreed reconstruction line, with its scientific and architectural
work completed together, not an indefinitely open repository-improvement axis.
Rebuild from required scientific capabilities and actual research/direct-consumer
use cases. Extract useful mathematics and necessary structure; do not inherit
the old module/interface inventory and repeatedly ablate it. Old workflows have
no default right to survive. Whole redundant chains can then be excluded rather
than wrapped, while qualified kernels and necessary independent checks remain.
Conversely, reuse is not contamination: an existing implementation, protocol or
interface should remain when it serves a clear necessary responsibility without
irrelevant preconditions or redundant coupling. Neither novelty of design nor
passing isolated kernels establishes whole-chain architectural acceptance.
The finite scope limits scientific obligations, not the removal of redundancy
within them. Known unnecessary structure cannot be excused as later maintenance.

This defines the reconstruction task, not a new research direction or a transfer
of responsibility from the development session to runtime agents. Support the
current context-bearing research practice, including substantive research and
human scientific discussion. Reduced human participation is not an independent
success criterion. Existing information and verification boundaries remain.

Repeatedly restating boundaries did not prevent old policy from surviving inside
apparently independent mathematical modules. The failure was to treat qualified
mathematics as permission to inherit its surrounding implementation, then repair
the old call path until selected tests passed. Do not repeat that construction
strategy under a new branch or owner name. The responsibilities are defined;
the [successor construction procedure](docs/design/theory-development-execution-plan.md#construction-procedure-for-the-successor)
now requires a running mathematical/product path and inspected implementation
dependencies before adapting research callers. Existing code supplies reference
science and reusable algorithms, not the default successor skeleton. One
maintained path replaces its predecessor after qualification; temporary migration
does not justify a permanent wrapper or parallel stack. Keep design, implemented
behavior, architectural qualification and receiving explicitly distinct.

Scientific preservation and structural acceptance are separate propositions.
Check consequential boundaries with the excluded producer, host or protocol
unavailable, and trace the actual caller switch. A lower kernel's independence
does not qualify the surrounding research framework. Also change or omit
nonmathematical metadata and vary valid encodings: copying old preconditions
into an independently importable module preserves the coupling. Mathematical
relation checks compare exact values under the declared conventions; original
proof reads still bind their recorded bytes. Neither kind of equality replaces
the other. In particular, deterministic JSON does not require NFC labels or
descriptions. Preserve code points and distinguish exact mathematical fields
from finite-number research inputs and diagnostics. Define these behaviors
before choosing inherited interfaces and
keep unmet obligations visibly open in ordinary tests and the current plan.
Preserve necessary scientific/permission assertions while replacing tests that only freeze retired
packaging; do not declare completion from either a test total or a source count.

The [theory product boundary](docs/ARCHITECTURE.md#research-products-and-maintained-tools) keeps
complete category data, research findings and method implementations as distinct
scientific products. Deterministic verification does not prescribe the agent's
construction, decomposition or method-revision strategy. Preserve necessary
evidence/source, not every run copy; retaining research neither promotes it into
the core nor requires a common memory system.

Judge refactoring by scientific correctness, actual research use, complete-path
cost and ease of understanding and changing methods. Existing-case test passes
alone do not establish that a removed research interface is unnecessary.
Neither a simple diagram nor a file/line count proves completion. The
[roadmap](docs/ROADMAP.md#p1-r--physical-repository-focus-and-usability) owns
acceptance and the unchanged scale constraints; they are not deletion quotas.
Complete the agreed scientific/architectural responsibilities, caller changes,
retirement, receiving and instructions on the new line. Do not move missing
reconstruction work outside its scope to claim completion. Resolve the existing
joint scale question on the implemented result, without silently extending the
task through successive small cuts. Later research, maintenance or a possible
better architecture does not reopen a qualified reconstruction automatically.
This clarification adds no task stream, runtime mechanism or release gate.

### Name proposal roles explicitly

Use the full names **category proposer** and **lattice proposer** whenever
referring to either role, including conversation, research instructions,
documentation, comments and handoffs. Do not shorten either name to
"proposer", even within a discussion focused on one role. When both are meant,
name both explicitly. This keeps their scientific responsibilities clear
across sessions and prevents context drift. Preserve exact existing interface
identifiers and immutable historical artifacts when citing them.

### Tie process obligations to a concrete purpose

Required reading, coordination, reporting, reflection and checks need a clear
scientific or operational purpose: resolve a relevant uncertainty, inform a
consequential choice, or protect a correctness, authorization, recovery or
execution boundary. Availability of a document, tool or collaborator does not
make consulting it mandatory. An initial allocation alone does not permanently
restrict scientific choices; explicit task and physical constraints remain
binding. Activity counts do not establish value.

Use the scope and frequency needed for that purpose. Consult relevant original
evidence instead of scanning every peer or all history. Reuse applicable
knowledge and qualification; repeat work when its premises, inputs, mutable
state or required assurance warrant it. Record material decisions and results
in their existing home. Routine continuation needs neither repeated unchanged
reports nor renewed permission within existing authorization.

Timing matters when it can inform an action. A quiet numerical command may
need review at a stage-appropriate interval because elapsed time, expected
progress or available intervention matters. A clock tick alone does not justify
a model call or fresh reflection; decided deterministic work proceeds without
one. Preserve complete candidate verification, necessary original-evidence
checks and fresh native/compute-local capacity observations at their owning
boundaries. Removing ceremonial work must not weaken those responsibilities.

Apply this principle while designing or revising an instruction or interface.
It adds no per-step justification form, alternative quota, review agent,
monitoring service or approval gate. Correct a clearly unjustified obligation
without requiring a campaign to prove that it is unnecessary; separately qualify
any claimed improvement in scientific decisions or complete-path elapsed time.

### Periodic scientific-focus review

These are development decisions, not another runtime agent, approval service
or experiment quota. Review when selecting the next work unit, a new heavy/model
experiment or integration, and when evidence, dependencies, costs or scope change
the choice. Elapsed time may reveal an incorrect cost or progress assumption;
it does not impose an hourly review, interrupt useful execution or require an
unchanged progress message. Follow the [purpose rule](#tie-process-obligations-to-a-concrete-purpose).

Separate **choosing a task** from executing it. At that choice, weigh relevant
open alternatives using existing evidence; do not manufacture a comparison or
repeat unchanged reasoning for each routine step. If no relevant alternative is
available, the reason for the selected work is sufficient. Consider:

- What scientific question, usable agent capability, release gap or whole-chain
  maintenance responsibility will change? Is it release-required at its agreed
  scope, continuing research, or maintenance? What is lost if it is not done now?
- Which session owns the changed operation and research question? Separate
  owned implementation, required consumer evidence and scientific co-review;
  a downstream calculation involving categories does not transfer its workflow
  or research agenda to theory. Follow the existing session allocation.
- Why is this work worth doing now? Where relevant alternatives exist among the
  project's actual open needs, why choose it over them? Would it still be first
  without the time already invested? Should we leave this route altogether?
- What evidence ends the unit, and what dependency, cost or scope change
  requires reconsideration? A negative or inconclusive result may answer the
  question; success need not mean a new category or a model advantage.

Choose validation from the capability or failure that motivated the work,
not by habit from an earlier campaign. Follow the
[E2E capability-repair procedure](#repair-capabilities-exposed-by-e2e)
for observed gaps. A benchmark catalog groups examples; it does not define
every repair's acceptance scope. Mature regression controls remain useful
without substituting for the newly failing cases.

The existing checkpoint needs only the selected outcome, reason for the choice,
ending/reconsideration condition and next decision. Do not add a
scoring system, template file or duplicated task registry. At the boundary,
choose continue, conclude, defer or switch from the evidence. Continued work
means continued pursuit of the goal, not automatic renewal of the current
case. New subproblems do not inherit priority merely by being dependencies of
an optional study. A deferral preserves the task and original results; it is
not mathematical refutation, deletion authority or cancellation of a release
obligation. Routine in-scope choices need no human approval per iteration.

Update the existing checkpoint with the conclusion and next unit. Add a ledger
event only for a changed decision or material result, not an unchanged clock
tick. Preserve the full remaining backlog. An inconclusive or unfavorable
matched model result can complete an experiment; advance knowledge without
requiring an LLM advantage, novelty, unrestricted enumeration or a new framework.
That endpoint does not by itself complete a research-capability release. Keep
numerical correctness, physical applicability, autonomous decisions and the
original acceptance obligations separate. Explicit uncertainty is not evidence
that a feasible consequential next calculation was evaluated. Do not treat
terminal jobs, checked contractions or a well-qualified limitation paragraph
as substitutes for missing positive capability. Reopen a mistaken completion
at its original scope and preserve the valid evidence; neither shrink the
goal nor demand a thermodynamic proof as a reaction to the mistake.
Changing priority does not move an agreed TODO past release. Retained
pre-release obligations need completion evidence or an explicit user-approved
scope change; a closed method comparison does not close unfinished capability,
refactoring, finite coverage, external-validation or receiving obligations.

Before performance implementation, inspect the complete cost and the proposed
reduction's potential contribution, including preparation, conversion, proof,
tests and maintenance. A tiny stage cannot materially accelerate the current
whole path even if eliminated. A change that enables an otherwise infeasible
domain, reduces growth or removes a duplicated responsibility has a different
justification: name and qualify that benefit. Use cheap discriminating checks
first, then the affected full controls. Do not compensate for a low-value
change by weakening correctness tests or call a kernel gain a whole-path gain.

Review actual outcomes, not commits, test counts, report length or how much of
an optional case remains. If successive units only extend local diagnostics or
intermediate calculations while capabilities and release gaps stay unchanged,
reselect the work before another launch. Research results can be valuable
without becoming production tools, but cannot be counted as reusable agent
capability or receiving. Useful existing methods need no new study per input.

For theory, usable high-rank/genuine-multiplicity capability remains first after
concrete P0 repairs. Select research for the framework question it can answer:
an unknown capability limit, a method gap, scientific reliability or useful
complete-path cost. A study need not start with a known bug or existing
production consumer, but its next mathematical subproblem does not inherit
release priority. Distinguish existence/construction, classification/equivalence
and executable complete exact data; a known family can expose a useful gap.
Follow the roadmap's
[P1-A allocation](docs/ROADMAP.md#p1-a-allocation-framework-capability-and-research-validation).
Retain independent results without claiming that every such result improves
the framework. P1-R resolves the finite whole-chain structural obligations,
with the same scientific guarantees, not a fixed alternating quota,
refactor-first gate or indefinite shrinkage exercise. A unit may serve both
P1-A and P1-R. Reconcile old TODOs against the current approved
release scope before implementation: keep applicable duties, identify continuing
research or separate product work, and retire superseded requirements with a
reason. Historical task status is not a perpetual release obligation. Changing
the approved capability or adding a new mandatory case needs an explicit scope
decision; applying the existing scope to stale tasks does not add another gate.
Development release priorities do not become runtime scientific-agent search
quotas or expose development context to a blind role. Other sessions retain
their scientific priorities and implementation ownership.

Keep scientific review grounded in reproducible checks, complete denominators
and appropriate independent evidence; distinguish data checks, theorem
implications and unresolved hypotheses. Inspect contributed programs and
assumptions before judging known results or failed methods. Neither the largest
case nor a tool catalogue defines the scientific agenda. A supported refusal
is not a qualified construction; an inventory is not scientific assimilation.

`T-SCI-ARCH-REVIEW` remains the recurring scientific/architecture responsibility.
Review affected claims and whole owners after a substantial capability change,
external-design reception or replacement; review the combined public chain and
active documents at release. Full-chain and numerical owners co-review their
semantics. Record finite scope, evidence and the resulting decision in existing
records, not a new all-tests gate, review daemon or framework. Reuse adequate
evidence and test changed propositions/consumers. Add ledger events for changed
decisions or material outcomes, not unchanged clock ticks. Completing one review
does not complete future research or the whole release.

#### Repair capabilities exposed by E2E

Use an E2E trajectory to improve transferable tools and autonomous research,
with scientific correctness and accuracy first. Completing a particular model
is evidence of capability, not a reason to encode its solution. This procedure
uses existing issues, work records and tests; it adds no runtime controller,
mandatory per-step approval or new tracking format.

1. **State the consequential gap.** Record the original question, physical or
   mathematical input and conditions, producing source, decisive calls/results,
   observed decision and its scientific consequence. Describe the capability
   needed, not a preferred sequence of calls. A justified unresolved result is
   not automatically a defect, but may leave an agreed benchmark capability
   unqualified. Check intervening changes; when they could have repaired the
   behavior, test the current head before claiming the defect persists. Keep
   the old trajectory as evidence and potential regression coverage.
2. **Locate the cause with a discriminating test.** Separate incorrect or
   missing computation, inaccessible/misleading information, interface meaning,
   research reasoning/instructions, execution failure and an artificially
   restricted test question. Check what the agent actually saw and could do.
   Use retained data, a faithful smaller reproduction or a targeted agent test
   to distinguish plausible causes. Developer-supplied methods can diagnose a
   tool, but do not qualify autonomous method selection. Do not default to a
   prompt patch because a study failed, or to another long run without a
   question that its result can resolve.
3. **Repair the responsible capability.** Inspect supported native operations
   before adding numerical or mathematical code. Correct the shared owner and
   affected consumers for a simpler complete path. Add a missing reusable
   operation, clarify an actual interface ambiguity or supply discoverable
   general guidance where the evidence calls for it. Keep reliable algorithmic
   defaults separate from physical interpretation; do not force a target result
   through thresholds, benchmark-name branches or prescribed parameter ladders.
   A test-scope correction repairs evaluation, not production capability. If no
   implementation gap is established, record that finding and select the next
   open capability question rather than manufacture a patch or indefinitely
   extend the same model investigation.
4. **Verify the effect at the required scope.** A bug regression should fail
   before repair and pass afterward where reproducible; new capabilities need
   independent mathematical or physical controls. Exercise the original affected
   input and consequential consumers, plus an appropriate distinct case for a
   reusable-improvement claim. For agent decisions, return to the general task
   without prescribing the remedy and inspect actual calculations, interpretation
   and continuation/stopping. Accept valid alternative methods; compare scientific
   effects rather than literal trajectories, and use further matched trials when
   one stochastic result cannot distinguish improvement from variation. Reuse
   valid states for a measurement/continuation claim; start from the Hamiltonian
   when fresh autonomous planning or preparation, rather than retained-state
   refinement, is the claim. Focused, composed,
   autonomous and full E2E checks have different scopes, not a compulsory large
   campaign for every edit. Passing familiar models cannot replace the new
   failing cases, and weakening the question cannot close their gap.
5. **Close the development unit with an explicit disposition.** In the existing
   issue, connect observed failure, causal evidence, changed owner, validation
   and remaining limits. Distinguish implementation, qualification, research
   findings and receiving. End the unit with a validated repair/capability,
   evidence that no change is needed, or a specific unresolved cause and the
   next discriminating check. A test pass, solver completion or detailed report
   alone does not establish autonomous scientific improvement. Keep unmet
   release obligations visible. If a required long test is pending, continue
   independent focused development on separate source/output roots without
   invalidating its evidence; repeat E2E for the affected behavior or release
   claim, not for every local edit.

Numerical development follows the dependencies of the extracted data: adequate
states and an identified low-energy span, applicable cuts and reliable MES,
then the justified overlap/action route to S. Once numerical accuracy and finite
low-space evidence make an extraction informative, let the general-role inquiry
attempt it using the retained states; do not keep it in state refinement until
an unrelated precision target or thermodynamic proof is reached. Agreement with
the reference manifold is useful evaluator evidence, not a state-accuracy
certificate or a rank supplied to the blind researcher. The extraction itself
can reveal which upstream accuracy matters.

Diagnose an unsuccessful extraction by discriminating changes: hold the states
and cut fixed to test entropy contraction and MES optimization; hold the
measurement definition fixed to assess state/span refinement; check physical
cycles, action and conventions before attributing a matrix discrepancy to
either algorithm. Incomplete coverage, inaccurate states, inadequate MES
sampling, finite-cut effects and an unsuitable physical route require different
responses. A nonunitary raw S alone does not select among them or justify
another larger solve. These are research comparisons, not an exhaustive
runtime checklist or new numerical gates.

Review T applicability explicitly for each relevant benchmark: what the paper
actually extracted, with which geometry, state method, operation and conventions,
and whether that route applies to the current inquiry. Use the
[benchmark receiving rule](harness/benchmarks/numerical/README.md#modular-extraction-review)
to distinguish unreported T, an inapplicable tested route, unresolved numerical
evidence and a missing implementation. Where reproducing a demonstrated finite
T result is part of the claim, an omitted result needs an explicit explanation.
This does not require every model to yield T. TEE remains independent support,
not a required stage before MES/S. These dependencies guide evaluation and
research, not deterministic physical acceptance gates or a compulsory runtime
tool sequence.

Advance downstream implementation, focused checks and agent-use tests while an
upstream E2E is running, using independently qualified retained states/subspaces
and explicit physical conventions. Do not wait merely because a new upstream
result is pending. Reuse supported numerical data without inheriting an old
session protocol. When that result arrives, compose the actual upstream output
with the downstream operations and inspect autonomous choices and conclusions.
A successful measurement test on supplied good states does not qualify the
agent's ability to obtain those states. Progress from operation-level controls
to autonomous partial-chain tests and the affected complete general question
as the path becomes usable; one long run need not finish before the next
development stage begins. Preserve separate test scopes, valid prior evidence
and the fresh whole-study obligations of the selected release.

Benchmark answers, expected ranks/phases and developer diagnosis stay outside
target-blind research context. Independent references remain evaluator-owned.
The lattice proposer retains its legitimate category target; numerical research
receives the physical model and conditions; target comparison separately receives
theory predictions. The agent may infer structure and design model-specific
experiments from its own evidence. Passing the fixed catalog does not establish
unrestricted generality.

### Track concurrent theory development

During full-chain development, consult theory work when a relevant finding,
delivery or dependency can affect the selected question or consumer. Inspect
changed upstream semantics before relying on them or qualifying an integration.
Use the existing handoff and accepted revision; if the active worktree is needed,
locate it through `git worktree list` and branch metadata rather than directory
names or old files beside a bare repository.

Read the relevant contract, changes and evidence. Consult status, roadmap or
ledger/checkpoint records when ownership, priority or acceptance is unclear;
do not reread the entire set at every work unit. Reuse unchanged receiving
knowledge. Distinguish committed changes, reviewed local work and still-running
calculations. Record consequential implications for proposal capabilities,
complete N/F versus N/F/R, physical interpretation, identity and retained-result
readers. Use public interfaces and compatible completed evidence; newly
available theory capabilities should inform consumer priorities. A targeted
read-compatibility check does not qualify every new domain or a combined tree.
Preserve the other worktree and its running snapshots. Integrate scoped,
reviewed changes with affected-consumer checks instead of implicitly merging
its ongoing refactor or copying its private algorithms.

### Review contributed numerical methods and reuse verified evidence

Hu's ED and Xiao's DMRG work are sources of useful ideas, implementations,
benchmarks and experimental experience. Reuse compatible work; there is no
requirement to design it again independently. Already explicitly discussed
and agreed choices remain authorized within that scope, unless new evidence
requires reconsideration.

Before incorporating a design or implementation whose compatibility is in
doubt, review its scientific purpose, assumptions and consequences against the
project's 2+1D intrinsic-topological-order objective and numerical principles.
Record whether the specific idea is accepted, adapted or rejected in the
existing review/handoff. Suspected conflicts are not accepted implicitly
through a branch merge, wrapper or contributor workflow. A confirmed conflict
cannot be imported unchanged. Preserve general physical interfaces, qualified
standard solvers, double precision, honest finite-size interpretation and the
agreed numerical-input boundary; contributor provenance does not override them.

Benchmark model sets may directly supply developer evaluation inputs without
adopting the contributing architecture. Verify previous tests, experiments and
lessons before accumulating or reusing their evidence: identify the actual
physical input, conventions, method, retained outputs and reference scope.
Repeat only the checks needed to resolve a gap or mismatch. A summary without
replayable states can still inform a question but does not establish a newly
verified computation. Benchmark expectations remain evaluator-side for blind
research roles and do not prescribe constructions to the lattice proposer.

Promote contributed experience to a general capability only after qualification.
First reproduce the selected physical operation with its actual assumptions
and conventions, using retained evidence where suitable. Compare with an
independent reference, such as complete small ED or a previously qualified
composition. Then vary the assumptions relevant to the proposed scope: local
space, charge/parity, geometry, candidate count, phases, or state precision.
Include cases where the method should fail or leave the interpretation
unresolved. Static checks alone do not qualify a numerical method. Select
representative tests for those claims; no all-model/all-size Cartesian campaign
or repeated external-package benchmark is required.

Generalize the supported operation through the existing owner after these
experiments. Keep model-specific physical actions, target values, state counts
and parameter schedules outside shared defaults. Approximation requires its
own observable-error and complete-operation cost evidence. A reviewed idea,
one reproduced model and a qualified general capability are different stages.
The numerical agent should use tested experience conditionally and recognize
when its assumptions fail; more prompt instructions do not demonstrate that
ability. Record transfer and judgment results in the existing experiment
reports rather than adding an adoption framework.

Selecting a benchmark model does not make every published lattice size a
release requirement. Choose affordable representative instances for the
implementation, physical-observable and interpretation claims being qualified;
reuse existing independent checks. A larger literature profile can remain a
deferred reproduction or scale target without blocking ED release or DMRG
integration. Smaller instances retain their actual finite-size conclusions;
do not force the expected order or claim reproduction of another size.

### Keep development branches and run snapshots distinct

Use one active integration branch and a separate branch only for an independently
owned task. Start from a named reviewed commit. Copying an integration tree's
uncommitted changes into several branches makes their Git deltas ambiguous:
inherited code, delivered work and new changes become indistinguishable without
external baselines. Prefer a reviewed commit for shared dependencies; if a
pending dependency must be tested, identify it separately from the task's own
delta. A dependency checkpoint is not scientific acceptance.

Close each handoff by recording the receiving commit and affected-consumer
checks. Continue subsequent development from that accepted baseline. Retain
the original source when necessary, but remove its obsolete active-owner role
from current instructions. Frozen calculation/review checkouts have their own
lifetime: inspect active consumers and cross-checkout runtime links before
physical cleanup. Clean Git state or merged ancestry alone is insufficient.
Keep machine-specific worktree paths and dependency maps in ignored local
records. The [working agreement](docs/FULLCHAIN_PARALLEL_WORK.md) assigns the
current full-chain development owners.

### Complete objects, not attractive fragments

A family label, based ring, ansatz, partial associator, numerical fit or model
response is not a complete category. Require the full exact `N/F` or `N/F/R`
domain and qualified verification for the claimed fusion or braided profile.
Supplied complete data need verification, not a missing-data solve. Validity
can be retained with identity unresolved; neither establishes novelty.

Fast iteration may use a structured constructor, a supplied complete witness
or candidate-specific mathematical reduction. Cheap families are controls and
useful research choices, not the ceiling of high-rank/multiplicity work.
Early rejection and cost reduction must preserve the terminal standard.

### Keep coordinates and methods orthogonal

Bounded enumeration and symmetry/structured construction are scientific search
coordinates; both produce categories. Preserve existing `category_coordinate`
identifiers in byte-level contracts, not the ambiguous old lane name in new
prose. LLM, deterministic, GAP-backed, literature-informed and human category
proposal are methods within those coordinates. No method has a permanent share
before complete verified yield, distinct-identity yield, failures and full cost
are compared under the same downstream chain.

Structured proposal and exact verification do not depend on a rank/ring census.
Research the actual candidate's completion and verification costs. R4's solving,
coverage and classification questions remain distinct; their difficulty blocks
only claims that need those results, not other constructions or category-to-
lattice development. High-rank enumeration is not the primary research route,
and full-chain development does not own the enumeration implementation.

The useful role of an LLM is an experimental question, not a prior restriction
to constructor parameters. It may propose structure, a complete exact N/F(/R)
table, or a fully specified formula/program that emits every required entry.
Materializing such a witness needs no missing-data solve. Compare those roles
against strong deterministic methods using complete verified yield, failures,
duplicates and total cost. Solving unknown coefficients is completion-assisted
work and must be labelled and costed separately. The model never certifies its
own output; every accepted category crosses the same full exact verifier.

### Separate existence, enumeration, and novelty

One verified witness resolves its scoped existence question, not practical
enumeration, a complete quotient, external identity or novelty. Non-exhaustive
search can produce complete exact categories; a known example cannot be counted
as discovery. Preserve each claim's denominator and evidence, without making
enumeration or algorithm research a universal prerequisite for other work.

## Build trust at proposition boundaries

Trust attaches to a frozen proposition and its evidence, not to a programming
language, package, agent, or person.

### Qualify the verifier, then verify every candidate

Qualify the canonical exact verifier for its domain with appropriate independent
and adverse evidence, then verify every new candidate completely. Ordinary
acceptance does not require duplicate full execution after qualification;
stronger selected claims may still need independent assurance.

A retained proof establishes its recorded subject, predicates and assumptions,
not changed category data or a different claim. Reopening that original proof
checks its recorded evidence; it neither re-executes the verifier nor compares
the producing implementation/runtime with today's. A fresh execution and
conservative attempt resume have their own source/runtime bindings. Keep these
boundaries separate; a refactor does not invalidate a completed DB.

### Treat identity and equivalence as science

Presentation equality, gauge equivalence, category identity, family
partition, and external matching are different propositions. A local pair
decision is not a global quotient. Preserve the exact transformation group,
coordinate domain, source bindings, and completeness denominator used by each
identity result.

### Preserve typed nonresults

Interrupted, timeout, resource-exhausted, unsupported, positive-dimensional,
unresolved, and implementation-failure outcomes remain nonterminal unless a
specific exact contract proves otherwise. A search miss is not a nonexistence
certificate. Keep negative or incomplete runs when they teach a bounded
algorithmic fact, but do not promote them to validity evidence.

### Keep external claims source-local

External reproduction is an important benchmark and evidence lane, but it is
not a prerequisite for trial search. A mismatch becomes a source-error claim
only after authenticating the source bytes, fixing conventions, stating the
source-level proposition, and independently validating the counterevidence.

Direct checking of supplied mathematical assertions need not wait for full
category enumeration. Use bounded real external positives and negatives to
test retained mathematics during refactoring. Keep full-database coverage and
product workflows separate. Provenance hashes protect input identity, not
mathematical correctness; unrelated edits must not trigger historical-result
reminting or a new version/wrapper hierarchy.

At a scientific-use boundary, join a recorded positive receipt to its actual
mathematical kernel and exact subject. Individually well-formed, hash-consistent
artifacts can still contradict one another. Keep raw historical inspection
available without treating that inspection as permission for scientific use.

Before promoting an external mismatch, run a proposition-specific
convention/gauge/normalization sweep and state its finite scope. Passing a
curated list of transformations does not exhaust every possible source
reading.

## Make long computation inspectable

Past long R4 and A1 executions showed that an alive outer process is not enough.
The expensive inner operation must expose meaningful progress before a long
real run is admitted.

### Use prior evidence to classify heavy work

Before launch, inspect earlier wall times, logs, task records, and the
transitive backend. A renamed wrapper, smaller public function, or “focused”
label does not reset knowledge that the same exact stage is long. Unknown
duration is not evidence of cheapness when a route can enter opaque symbolic
algebra. Match the actual branch, coefficient field and arithmetic entrypoint,
not only rank or group order: the short Z5 member-10 constructor did not predict
member 7's old QQBar cost. Check the currently qualified constructor before
launching a historical bridge. A complete current output may be compared to
the original complete artifact without rerunning a superseded expensive path;
an unfinished old run supplies no speedup ratio or negative verdict.

### Instrument the black box itself

For a finite loop, report exact completed/total work at a dynamic rate suited
to its cost. For symbolic algebra without a denominator, report phase entry,
input dimensions, basis/queue/degree or native protocol movement, elapsed
time, and return/failure. Never invent progress percentages.

Exercise a new or materially changed progress path on a small representative
input and fake failure before its first known-long use, including producer and
output together. Reuse the passed controls for unchanged paths at new sizes.
Give each observation one pacing owner; a second throttle can discard useful
internal progress. Observation must be verdict-inert and must not change
scientific bytes. An hour-scale silent phase is a reason to improve
the next version's internal boundary, not by itself a reason to kill a running
job.

Observability and performance experiments reinforce each other: early phase
data should reveal where time is spent and allow a candidate optimization to
be reviewed without waiting for the full run. Once a real run starts, keep its
code immutable; do not hot-patch it.

Before optimizing a costly arithmetic primitive, check whether its caller is
reproving a consequence of already verified mathematics. For a square change
between complete orthonormal bases, one-sided orthogonality and full support
containment imply reconstruction; multiplying every reconstruction again is
unnecessary. State and check the exact premises, compare complete blocks and
full consumers, and distinguish derived checks in the log. This does not
permit skipping checks on arbitrary input or inferring a full-chain speedup
from a small arithmetic comparison.

A smaller coefficient field need not be a faster presentation. Transport the
whole actual coefficient/conjugate alphabet exactly, inspect rational heights,
and compare complete input rows or blocks in the real consumer. Reduced degree
can be offset by larger coefficients and allocation volume. Retain the current
route when the proposed change has no measured benefit; do not turn a correct
field-containment proof into a performance claim or add an unused rebasing API.

### Separate process durability from resume

Run heavy computations directly in named `tmux` sessions. This keeps them
visible and alive across client interruptions. A generic repository supervisor
duplicates this operating-system tool and adds lifecycle ambiguity; do not
reintroduce one. `tmux` does not survive a host reboot, so the sole frozen
snapshot for known-long work belongs in persistent local work storage rather
than a system temporary directory. Temporary safe copies remain appropriate
for bounded disposable gates.

Resume is a narrower scientific rule. Reuse only a whole independently closed
unit under identical scientific input, code, dependency/runtime, and rule
bindings, and reopen it before skipping it. Do not serialize partial Newton or
Singular state, incomplete compiler output, or partial verifier state merely
to save time.

A completed compiler or verifier result can be an immutable downstream input.
A completed database or released artifact is outside attempt-resume policy and
must never be mutated or invalidated by applying checkpoint rules to it.

### Isolate heavy work

Known-long work runs from frozen safe copies with fresh external writable
roots. The main development worktree stays available for disjoint development.
One watcher observes one worker and has no authority to supervise, resume,
stop, or validate it. After host interruption, terminal artifacts—not watcher
logs—decide whether a whole unit completed or may be reopened.

Before reusing a snapshot for a different gate, check that its file layout
meets the actual consumer's source requirements. Byte equality does not make
hard links private files. Where private regular files are required, materialize
them in that same snapshot before launch, preserving bytes and prior evidence;
do not weaken the consumer or create another checkout to mask the mismatch.

Concurrent heavy work is acceptable only after measuring CPU/memory headroom,
separating write roots, and selecting a natural yield boundary. Do not create
anonymous background tasks merely because cores are idle.

Use **memory estimate** for predicted numerical memory requirements. Its sole
purpose, together with thread requirements, is to arrange concurrent tasks
without resource contention. Cover the complete finite calculation, including
selected postprocessing, using peak simultaneous residency across stages rather
than adding sequential peaks. Lightweight correlation analysis runs directly;
it needs no separate quota or admission step. Include reasonable spare capacity;
do not knowingly underestimate. Exact peak prediction
is useful but not necessary. Do not turn this estimate into a budget, a cost-
saving objective, a scientific decision rule or a request/process termination
threshold. Correct underestimated requirements and arrange the required work.
Only actual physical capacity and explicit user restrictions constrain resource
availability. Keep those facts distinct in code, tests and documentation; see
the [resource-estimation contract](docs/design/numerical-input.md#local-resource-planning).

Retire clearly superseded, reproducible development experiments owned by the
active workflow without asking for permission at every iteration. A short note
in the existing task record is enough; neither a complete run nor a separate
report for every version is required. Keep useful diagnostics, but do not let
archiving block the replacement experiment or development. This does not
authorize deleting completed scientific results, stopping another owner's
task, or silently discarding a still-needed independent comparison.

Do not promote a development-machine target into a project constraint. Local
work primarily develops and tests the implementation; its resource settings
remain local. A shared pool's capacity covers the aggregate concurrent work,
not a separate allowance for every task. Production research uses the execution
machine's actual authorized allocation, independently of local test settings. The
[operating policy](docs/guides/execution.md#memory-budget-and-host-safety)
separates requirement estimates, authorized capacity, temporary availability
and actual host-safety stops. Preserve old cost measurements without making
their machine profiles prerequisites for current science. Carry capacity
changes through the task context and next launcher; a preview must not turn
an observed pool value into an omitted caller ceiling or numerical memory prior.

## Keep the repository shaped like the science

The live code should let a reviewer follow the scientific vertical directly.
Code volume, abstraction count, and number of receipts are not progress.

### One owner per stage

Search, completion, verification, identity, and evidence each need one current
responsibility owner. Their current packages are not a permanent target layout;
a reviewed replacement must make ownership clearer without losing mathematics.
Do not keep predecessors alive through wrappers, call another
stage's private helper, mutate `sys.path`, or create a parallel framework for
one experiment.

A validation level is a claim boundary, not a permanent owner for one old
experiment. In particular, each scientific milestone selects the current
checks required by its proposition; a completed package-specific replay must
not become the universal G5 implementation.

### Retire obsolete experiments without perpetual compatibility

Main maintains the current scientific workflow, not every historical experiment.
Retire replaced protocols and their exclusive harnesses/readers/tests when no
current scientific or consumer obligation needs them. An old test or artifact
alone does not impose perpetual current-code compatibility. Producing revisions
remain in Git; no forwarding wrapper or new version lock is required.

Check static/dynamic callers, retained artifacts and live processes, including
relevant archives outside Git. Qualify retained exact mathematics, independence,
complete accounting, local resume and current readers with actual consumers.
Historical replay may use producing source, but Git does not supply missing
data or runtimes, and an untested replay is not a pass.

Protocol retirement does not rewrite or delete completed DBs or scientific
evidence. Maintain one current format; convert needed old packaging once rather
than keep a parallel reader. Compare all mathematical values, source mode, proof
subject, gauge, identity scope and affected consumers. Storage IDs may change;
missing evidence, changed conventions or promoted claims are not packaging.
Preserve original scientific bytes and the concise mapping, including receiver
dependencies; no generic migration service or permanent old-format suite is
needed. A concrete scientific loss needs a scoped decision, not repeated approval
for otherwise qualified retirements.

Preserve failed slots, repeated exact sources and the original denominator when
retiring a producer. A positive-only inventory is not the trial history. A current
history claim uses its completed-run reader, not a second inventory framework
or a binding to today's source.

### Prefer minimal scientific machinery

Review a release expansion against the final scientific objective, exact
acceptance requirements, executable workloads and maintainable ownership.
Earlier scalar or narrower-profile qualification remains evidence only for
that scope; it does not automatically qualify high-rank/multiplicity research.
Keep the capability, present evidence and remaining acceptance gap together
in the existing roadmap/status owners, not a new release framework.

An open issue is a problem report, not an accepted design or automatic gate.
Separate its reproduced defect or scientific need from its proposed mechanism
and priority. Reuse existing owners, preserve prior bounded obligations and
reject unnecessary compatibility/hash machinery. A real correctness defect
can change the work order; a new issue cannot silently expand the release.

Confirmed scientific objectives and evidence boundaries guide development.
Concrete interfaces, algorithms, and numerical protocols are proposals until
reviewed together at the relevant increment with bounded evidence. A design
document or successful prototype does not silently settle every downstream
choice. Routine work within a confirmed scope can proceed without repeatedly
reopening that decision. Treat illustrative examples as coverage cases unless
a design is explicitly selected; an example does not establish a preferred
workflow or representation.

Every module, tool and harness needs a concise purpose tied to the scientific
mainline: the question it serves, its input and output, and the responsibility
that would be lost without it. Separate numerical experiment choice, numerical
evidence, job execution and physical interpretation. These responsibilities do
not require one new module or agent each. A fixed study recipe may execute a
selected experiment; it must not become a prerequisite for otherwise reusable
solvers, measurements or research decisions. Freeze each submitted experiment
and completed evidence while allowing subsequent decisions from the observed
results. Retire a redundant intermediate step by moving its necessary behavior
to an existing owner, with its actual consumers and retained evidence checked.
Judge a repair by the scientific usefulness, clarity and maintainability of
the resulting complete chain, not by patch size or lines removed. Necessary
abstractions and interfaces can make research easier even when they add code.
Resolve duplicated responsibility when demonstrated, rather than preserving
it behind another local exception or assuming every refactor must delete code.

Overdesign can restrict or distract the scientific agents. Enforce physical
semantics, access boundaries and evidence authority at the relevant interfaces;
leave research questions, methods, tool composition and exploratory order to
the agents. A weak research result does not by itself imply a missing framework
component. First examine existing tool usability and the actual scientific
obstacle. Prefer a simpler change, including removing redundant requirements,
when it preserves those boundaries. Assess added structure by its effect on
research capability and cost, not by the number of fields, stages or reports.

Repository development coordination differs from the scientific agent runtime.
The latter uses separate category-proposal, lattice-proposal, numerical
and target-aware comparison roles. New numerical research receives the complete
physical definition and general research question without supplied target
answers, answer-bearing model names or target-aware feedback. The agent may
develop hypotheses from the physical evidence. Preserve historical exposure;
informed or unknown history is not input to new blind research. Follow the
[numerical input contract](docs/design/numerical-input.md#responsibilities-and-limits)
for structured identifiers, free text and reference access. Deterministic
contracts and dispatch connect these roles;
no scientific main agent is required. A human-operation assistant may provide
oversight without forwarding its full context. Freeze numerical outputs before
separate target-aware comparison/reanalysis, and keep record retention and stronger
scientific admission separate from any proposer's approval. Allocation of
candidate priorities is distinct from ownership of numerical methods/analysis.
One contributor may implement and test several stages. Preserve their module
responsibilities and runtime access boundaries; numerical integration checks
are legitimate without moving computation into the lattice contract or proposer.
Qualify data transformation, numerical conformance and agent isolation separately.

A cross-session proposer continuation must bind the original candidate and give
the proposer both the unchanged initial numerical analysis and the separate
target-aware interpretation. Do not require a duplicate Hamiltonian submission
merely to record a new research decision. Preserve all attempted numerical
outcomes and distinguish missing observations from failed physical hypotheses.

A numerical study's run limit and the research driver's remaining rounds are
different allocations. A lattice proposer may request continued research;
the driver applies its separate allocation, and the numerical role owns the
next study's design and policy. Exhausting one study or lacking execution tools
does not establish that another round is unauthorized. Preserve an actual pause
and assess its stated reasons separately; do not rerun for a desired decision.

Authoring verbs should compose through the resource identifiers their writers
return. A private draft consumer may accept its returned draft resource and
flat name while preserving one namespace, exact bytes and traversal checks.
Do not require a model to infer an undocumented prefix-removal convention.

Construction-principle evolution is scientific research, not only prompt or
runtime optimization. Reuse the existing research records and fixed task
snapshots for sources, derivations, explicit assumptions, counterexamples and
versioned decisions. A principle may be retained as a hypothesis before it is
proved. Bind independent checks to the exact version; new-instance reuse needs
an applicability argument and does not inherit a phase verdict. Research import
must not install skills/programs, alter canonical checks or give target context
to the numerical role. The bounded reconstruction pilot is not a claim to have
discovered a new construction framework.

Automatic lattice research must accept a suitable complete retained category
without requiring category-worker accounting that did not produce it. Use the
public category exporter and preserve an existing task's separate physical
interpretation, complete history and exact check subjects. Do not reconstruct
an interpretation from a family label or invent missing validation provenance.
A research-only terminal preserves useful work but does not exercise candidate
checking or numerical feedback. When formula research needs operator action,
prefer the existing physical interpreter to another generated evaluator;
finite independent action controls keep their stated denominator.

When auditing model-visible evidence, distinguish original tool delivery from
later context-pruning replacements. Reopen the original result and check each
replacement's source-event relationship before counting reads or declaring
missing evidence. Complete delivery does not establish model understanding or
continued retention in the active context. Preserve both the scientific
artifacts and the actual exposure history.

DSH run isolation also includes package resolution. An inherited `NODE_PATH`
can select another worktree's bundle before the profile-local installation;
checking the copied profile bytes alone does not establish what executed.
The launcher removes this ambient path. Qualify effective model settings and
actual tool delivery through a real boot. Generic spill previews are disabled
because they can corrupt structured JSON and refer to files an isolated role
cannot read; role-owned pagination and later context compaction remain separate.

Derive requirements from the scientific goal, then reconcile them with the
existing design owners, historical decisions, code and prior audit findings
before proposing a change. Reading a source or citing an audit is not enough:
each recommendation should identify the current behavior, a concrete example
or counterexample, the smallest justified amendment, and its consumers.
Preserve useful definitions and route connections instead of replacing them
with a new high-level framework. Bring substantive semantic choices to joint
review while they are still proposals; a written draft does not settle them.

For the current full-chain work, defer support for additional operating systems
and CPU architectures. Use the existing local environment and pursue scientific
generality; hardware portability is not a current task or acceptance gate.

For lattice contracts, conventional geometry and local tensor factors do not
imply periodicity, translation invariance, uniform couplings or finite range
of H. Keep general Hamiltonian definition separate from assessed properties,
benchmark structure and numerical-backend capabilities.
Define the operator with local spaces, supports, coefficients and conventions;
keep proofs of stability or self-adjointness, exhaustive symmetry discovery,
and phase acceptance out of mandatory model fields. Preserve the parent
ordinary-boson action when a numerical request selects a sector or cutoff.
Use package comparisons to remove unnecessary abstractions: translated
patterns and explicit records should resolve to the same ordered term objects.
At a numerical handoff, bind local normalization, basis transport and scalar
conversion explicitly. Equal sorted spectra cannot establish operator equality
in a declared basis. Keep source instrumentation distinct from an unmodified
worker. Choose development and conformance test sizes from the validation
objective and estimated or measured reference-construction, backend-assembly
and solving costs. Use a matrix dimension around 16,384 as a flexible upper
reference for tests, allowing modest variation as needed. Smaller tests are
appropriate when sufficient. This guidance applies only to tests and imposes
no bound on production calculations or the lattice contract. Supported new
sizes use the same qualified numerical implementation and parameterized cost
model directly. They require neither a same-size benchmark nor a cost trial.
Per-result convergence, precision and coverage assessment remain necessary;
development comparisons and allocator calibration are not repeated admission
steps. Review cost evidence when implementation changes or actual usage
meaningfully disagrees with the estimate.

Keep implementation smoke sizes separate from scientific spectrum size sets.
A frozen small-instance study proves neither adequate two-dimensional size
coverage nor gap/GSD scaling. Plan scientific sizes from physical lengths,
shape/commensurability and relevant scales, then use qualified low-energy
solver costs to assess feasibility. Preserve unfulfilled scientific requests
when a consumer or resource is missing; do not substitute smoke results or a
new universal site-count threshold. The dense reference's full-spectrum scope
must not become a production ED requirement.

Qualify the reference eigensystem as carefully as the production result.
Two partial package calls can agree in ordered energies and have small
residuals while both omit a direction of an exact excited eigenspace. Such
agreement does not supply an independent multiplicity check. Start with small
full diagonalization. A larger symmetry-resolved reference must check the
physical action, invariant projections, total sector dimension and every
sector's coverage of the compared energy range. Preserve a disproved reference
and its original results; use a separately qualified replacement for acceptance.
Do not turn a failed excited-state index into a claim about ground-manifold
selection or all uses of the native package. The
[interacting study](docs/reports/numerical-autonomous-2d-qualification-2026-09-13.md)
retains a concrete counterexample and its independent resolution.

Logging, resume, schemas, receipts, adapters and orchestration should clearly
support their actual scientific or execution responsibility. Reuse an existing
contract when it fits; a concrete first-use need can justify a new abstraction.
Do not turn reuse counts or minimum code size into implementation gates.

Closed-result validation must not silently rerun proposal mathematics. Retain
the exact artifact bytes its existing inventory names, and validate their
recorded joins on read. An inventory of hashes cannot replace missing bytes;
distinguish a new complete-storage version from an old format instead of
weakening old checks or rewriting completed results. Count outer completion
calls and inner formula evaluations separately: removing one layer of repeated
work does not prove the other layer is gone.
For a legacy format that omitted construction bytes, qualify original replay
on its producing source separately from complete current mathematical
reproduction. The same old proposal reproduced by current code is a regression
control, not another real-model observation. A hash-bound legacy reader failing
after a refactor is not a category refutation; neither fake attachment recovery
nor indefinite new compatibility machinery is justified by that failure.

When a selected claim needs source/runtime proof attachments, preserve the
actual typed execution through its existing writer before discarding it.
Do not repeat expensive verification merely to recover still-available bytes,
or invent old runtime evidence from a source hash. Separate completed validity
proofs from later identity/search completion. Bind every raw and parsed input
view to the same actual transport before launching an independent checker;
matching names and counts alone cannot prevent subject misassociation.

When an API promises physical reopening, share loaded state only within that
call. A public handle may become stale before its first use; a one-shot cache
is not a physical reopen. Tests must remove or corrupt an input between
handle creation and first consumption, not only after a previous successful
read.

Retiring an entrypoint requires checking captured callables and production
route bindings, not only direct calls. Migrate their substitution controls
with the consumer; do not retain a forwarding wrapper to hide a missed binding.

Minimal does not mean opaque. A five-line wrapper around a twenty-hour silent
call is not adequate. Complexity should be spent inside the scientific
bottleneck where it establishes correctness or meaningful progress.
Inspect the selected library algorithm, not just the operation's name:
a generic determinant may perform expensive inversions even on a scalar.
Use the weakest sufficient exact test (nonzero or a checked isometry) and
retain the general fallback when its sufficient certificate fails.

### Configure numerical threads per job

Set the standard BLAS/OpenMP thread environment for each independent numerical
job before importing its numerical libraries. Use the variables appropriate
to the linked library, such as `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` and
`OMP_NUM_THREADS`. Keep the settings in the child environment so concurrent
jobs can have different allocations without changing the submitting process.
The existing C execution boundary already supplies this environment.
Compiled matrix-free ED also uses `NUMBA_NUM_THREADS`, independently of BLAS
settings. C passes the same declared thread allocation before Numba is imported.

`threads=N` declares CPU occupation and sets supported library thread parameters;
it does not itself enforce a process-wide CPU quota. Independent or nested
thread pools can exceed N CPUs even when each library respects its setting.
The person or agent preparing the environment follows
[numerical environment setup](docs/guides/environments.md#numerical-environment-setup)
for compute-host backend selection and verification. Installed package names or
thread variables alone do not establish actual linkage; C does not select it.
The [execution guide](prototype/autotqft/execution/README.md#cpu-and-thread-semantics)
separates declarations, library settings, enforcement and observations.

Standard libraries may
choose serial execution for small matrices or short kernels because thread
dispatch costs more than the work. This is normal behavior, not a failed
parallel configuration. Some standard sparse operations do not call BLAS at
all. One-core CPU use alone therefore establishes neither a configuration bug
nor a reason to add a thread pool around a standard numerical operation.
Check the job environment and applicable library settings first. Use small
full-diagonalization cases for correctness and sufficiently large actual
requests for cost and parallel observations; do not require small tests to
saturate their thread allocation or invent a single-core acceptance gate.
Thread count includes sleeping workers; CPU time includes busy waiting.
Neither alone measures useful parallel speedup. Compare the same complete
numerical workload before changing runtime defaults.

### Choose languages per fixed workload

Python owns new control, contracts, filesystem behavior and evidence. Retain
Julia or other native kernels for qualified exact mathematics, independence or
measured complete-path cost. A language label or file count is not a scientific
or performance argument.

For a cutover, freeze the complete workload, compare exact outputs and accounting,
measure resources/progress, and replace the actual consumer and predecessor.
Preserve the accepted solver-first migration qualification: experiment on the
untrusted proposal/solver side before changing trusted canonical acceptance.
This is not a requirement to solve every generic completion problem before
independent matrix research or refactoring. Identify the selected workload's
actual bottleneck; an old R4 observation does not establish today's allocation.
Verifier migration still needs its own complete scientific qualification.

### Treat code quality as a correctness condition

Chronological filenames, duplicated contracts, large wrapper stacks, and
multiple current owners obscure proof boundaries and make scientific drift
more likely. Refactor when the mapping from scientific stage to implementation
can no longer be explained compactly, while preserving exact artifacts and
independent evidence.

A test-only bypass does not justify an unused writer framework. Review the whole
consumer cluster and preserve needed readers and mathematical qualification at
their current owners. Compare complete outputs and selected equivalence claims;
keep independent equation checks separate from database preflight.

Validate state as well as output during owner consolidation: success or rejection
must not overwrite execution callpoints. Source-file cardinality is not the
scientific denominator or a reason to version unchanged scientific data.

### Audit the mathematics before changing its implementation

After state reconciliation and before a major kernel change or known-heavy
launch, review correctness, numerical/exact accuracy, object completeness,
verification coverage, search strata and equivalence scope separately. Repeat
the affected review before expanding a campaign or scientific release.

Inspect mathematical structure before low-level tuning: fusion support,
symmetry actions, coefficient fields, grading, linear constraints and exact
decomposition can eliminate work that a faster wrapper cannot. A reduction
must preserve or explicitly reconstruct the original problem, including zero
strata; sampled agreement is not a completeness proof. Combine static
reasoning, complete small controls and discriminating mutations.

For a coefficient-field shortcut, prove the embedding injective and replay
every actual input and conjugate; never use an equation being tested to supply
its own conjugates. For an algebraic zero/nonzero split, distinguish equality
of point sets from scheme multiplicity. A correct split of solutions does not
by itself justify adding branch `vdim` values as a completeness certificate.

Repeated seed misses or duplicate exact inputs should trigger a review of the
remaining linear and necessary polynomial constraints before increasing the
allocation. A numerical rank is only a clue; exact reconstruction, embedding
and zero-stratum checks must justify any reduction. If that closes the source
domain, use it as the next deterministic floor instead of continuing to label
the same branch a high-headroom model target. Preserve any already frozen
trial unchanged and disclose the new knowledge in its subsequent analysis.

Keep optimization acceptance separate from completion-cost measurement. A
failed fixed performance gate stays failed; a later endpoint experiment needs
its own declared finite budget, not a retroactive threshold change. Record
findings in existing owners/tasks without creating another audit framework.
An old benchmark failure is not a standing veto under a newly reviewed design
budget. Prioritize complete scientific endpoints and algorithmic efficiency,
not repeated tuning solely to recover a superseded memory score.
When the budget changes, revisit the actual decision, not just its label:
distinguish repeated work deliberately exchanged for lower memory from
mathematical reductions that improve both. Rebenchmark a proposed cache on the
current coefficient representation, not only its historical predecessor.
Repeated calls alone do not establish a bottleneck; measure their contribution
to the complete path. Keep parent-field invalidation and independent evidence
boundaries even when more memory is available.
For repeated validation, locate the exact trust boundary before removing work.
A private transport may return untrusted kernels to one complete final-result
validator; arbitrary supplied documents still receive every required check.
Recorded implementation provenance is not a requirement to keep today's source
bytes. Check fresh execution separately, and test old completed reads without
current-code access or a new algebra process.

### Separate operation cost from acceptance

Keep an operator benchmark's workload separate from a complete constructor's
acceptance gate. An exact algebraic identity can be compared on every element
of a fixed input without asserting that the input solves its source equations.
Do not add a costly repeated source-equation replay to that comparison by
accident. This does not permit a validation bypass in artifact loading,
construction, public reopen, or scientific acceptance. Record a mis-scoped
diagnostic as such; preserve its log and start a fresh correctly scoped run.

### Qualify the complete verifier path

Scientific predicates and caller isolation do not by themselves qualify runtime
efficiency. Trace data ownership from public intake through native arithmetic,
verification, retained proof and reopening. Distinguish necessary independent
checks from repeated parsing, reconstruction, transport or expanded objects
that no remaining consumer needs. Reuse requires a checked mathematical domain
and safe ownership; sharing mutable exact values without proving read-only use
can turn a performance change into a correctness defect.

Use complete feasible inputs and adverse controls for the changed path, with
fixed-workload time, peak live memory and meaningful internal progress. A bounded
intake result is only an intake result, not a full-verification speedup. Respect
the execution host's authorized capacity and prioritize total time over an
arbitrary smaller memory target. Known-family sunk computation is not a reason
to restart a costly proof for a benchmark. Review analogous causes along the
affected chain, then conclude the finite corrective unit; do not demand a
globally optimal verifier or open another permanent optimization programme.

### Read a nonresult from its cause chain

An owner that wraps every failure in one rejection type hides the
difference between a disproved object, an unbound domain, and a resource
stop. A consumer must classify from the cause chain and name the stage it
reached, or it will report a timeout as a mathematical negative.

### Probe integration seams with the smallest real request

A framework can refuse a whole configuration section silently, skip a
mis-named patch row with a warning, or import one module twice under two
names. Before trusting a composed surface, send it one minimal real request
and bisect the configuration; a passing unit test over the same bytes proves
nothing about the boot path.

### Children share descriptors and process groups

A subprocess that inherits a standard descriptor can change the shared file
description (non-blocking mode) for the parent; a subprocess started in its
own process group survives the parent's terminal. Give exact backends their
own descriptors, reassert the parent's mode before reads, and stop process
groups, not sessions.

For foreground verification sharing its runner's group, an internal deadline
must not kill only a computing Python owner and strand its native child. The
retained verifier's calling adapter directly owns both the Python mathematical
worker and the lazy native process. The frozen worker selects mathematical
source and inputs; the adapter handles process transport, deadlines and reaping.
Do not rely on a computing worker's SIGTERM handler: C-backed algebra can delay
it indefinitely, and cancellation can interrupt entry into child cleanup. Kill
and reap the owned processes before returning the timeout, never the caller's
shared group. Keep calculation deadlines separate from cleanup, and test C-backed
input algebra, internal expiry, external stop and already-warm native sessions.
This does not enforce ownership against arbitrary code that detaches into
another session; that remains the common executor's scope.

### Keep physical-node observation and native allocation distinct

Per-command selection belongs in the common executor. Every new task needs
current observations from its eligible actual compute nodes, including work
outside PBS; a profile default or PBS-free listing cannot replace that check.
The native scheduler reserves resources after selection, so concurrent idle
observations can still queue on the same host. Recheck before payload startup,
preserve original jobs on re-entry, and keep scientific continuation decisions
with the scientific caller. Avoiding a second scheduler does not require new
administrator-managed node labels. Review the full new-task and original-read
paths when changing a narrower reservation or host integration boundary.

### Keep attempt denominators separate from successful outputs

Distinguish a call refused before scientific admission from an admitted
attempt that fails, produces no candidate ID, or falls outside the selected
stratum. Keep admitted attempts and their costs in the declared denominator;
otherwise allocation rewards methods for unreported failures. A malformed
tool invocation may be refused without consuming a scientific slot, but its
transport cost does not disappear. Repeated validations need their complete
cost history, even when only the latest verdict is displayed.

### Exhaustive canonicalization dies on ties

A canonical form computed by enumerating every relabeling of tied labels is
factorial in the tie class; the rank-16 group ring has fifteen identical
labels and never finishes. A pruned search must return the identical
canonical form (stabilizer-orbit and bound pruning) and be qualified against
the exhaustive one on small cases before it replaces it.

### Cleanup globs must not match evidence

A pattern that removes run roots must not match the report directory beside
them. Name the directories to delete explicitly; never `rm -rf` a glob prefix
that a sibling evidence directory also matches.

## Keep collaboration controllable

All development subagents follow the mandatory model/effort selection in
[AGENTS.md](AGENTS.md#delegation). Include that rule in new-session and
cross-worktree handoffs; a document change does not reconfigure an already
running session.

The [session agreement](docs/FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation)
assigns theory, full-chain integration and numerical methods their scientific
workstreams. A user-assigned shared execution session takes complete, bounded
common execution/runtime units: local command and process ownership, PBS,
transport, operational recovery and affected-consumer qualification. Numerical
methods retains algorithms, scientific drivers, demand estimates, result meaning
and scientific intervention decisions; full-chain retains research workflow,
information exposure and comparison/feedback. This adds development capacity,
not another scientific role or research controller.

Sessions do not share continuous memory. Shared interfaces need explicit
handoffs and one lead owner for each coupled delivery. The execution owner
handles reproduction, implementation, validation, review fixes and integration
preparation; scientific owners receive changed behavior at their actual
consumers. Existing author branches and frozen research sources are received,
not silently reassigned or edited. Public interfaces may evolve through reviewed proposals;
category-semantic changes require theory co-review. The receiver checks affected
consumers and records its accepting commit; method, integration and publication
completion remain separate in existing task records. Development knowledge
of the target never supplies context to runtime blind numerical roles.

Delegate only a bounded independent task with frozen inputs and outputs, such
as read-only reproduction of separate external databases, an exact-byte audit,
or a small isolated module/contract. State permitted files, authority, tests,
and whether heavy work is allowed. The main agent reviews bytes and reruns the
claim-scoped checks before integration.

The development-subagent model requirement and project defaults are owned by
[the delegation rules](AGENTS.md#delegation); they do not change this boundary.

Parallelism comes from these independent development workstreams and frozen
computations, not from splitting one coupled refactor among subagents. Keep
main as the integration/development worktree and use separate development
worktrees where ownership isolation requires them; heavy runs use frozen copies.

## Keep documentation coherent

One current fact has one owner: status, roadmap, architecture, operation, or
continuity. Replace obsolete current prose instead of prepending successor
blocks. Put detailed dated evidence in reports, durable decisions in ADRs, and
task events in the ledger.

Documentation locations can be review references, but literal prose tokens
are not executable scientific controls. Editing an obsolete roadmap sentence
must not require restoring it to satisfy a code gate. Test the actual owning
boundary and its scientific or operational failure cases instead.

Git preserves old living documents. Released scientific artifacts, databases,
ADRs, and dated reports are preserved at their own historical boundary and
must not be rewritten to match new code.

## Human decisions remain explicit

Product L0/L1/L2 scope, admission, trust selection, signatures, writer
activation, release, and public database policy are not inferred from theory
progress. They require a later explicit human review once the scientific
vertical has terminal evidence suitable for the proposed product claim.

When a missing choice would materially change scientific scope or external
state, stop and ask. When the work is a reversible implementation step inside
an accepted proposition, proceed and report the evidence.
