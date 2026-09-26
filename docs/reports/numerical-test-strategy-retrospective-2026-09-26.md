# Numerical development before and after general-task E2E

This retrospective reviews retained instructions, numerical results, actual
agent events, development changes and successive checkpoints. It answers a
development question: did introducing general-task E2E displace useful focused
work, and which evidence should each kind of test supply? It launches no new
research study and does not claim a numerical release. The subsequent scope
decision below ends the large-size continuation campaign without changing its
scientific input or claiming convergence. The snapshot is 2026-09-26;
timestamps below are UTC unless stated.

The evidence supports a real correction in development planning. Feedback and
attention became too dependent on unfinished general studies, especially in
the later part of the interval. It does **not** support saying that focused
development completely stopped: substantial measurement and accuracy work was
completed while E2E ran. Nor does it support a percentage decrease in developer
productivity. There is no matched work allocation or developer-time record;
commit counts and research-agent polling counts cannot supply one.

## Before the general-task correction

Earlier work was not exclusively unit testing. It included actual ED/DMRG,
C execution, real numerical agents, retained-state refinement, independent
receiving and downstream consumers. For example, the
[September 13 ED study](numerical-autonomous-2d-qualification-2026-09-13.md)
let an agent select geometries and observables, but had eight solves, a
twelve-cell ceiling and an ED-centered scope. The
[September 17 qualification](numerical-stable-capability-2026-09-17.md)
covered four Hu models, with selected method questions and explicit study
allowances. These are useful bounded qualifications, not evidence that the
later full ED/DMRG extraction responsibility was already qualified. Historical
resource restrictions in those records are not the current resource policy.

The later directed studies demonstrate both the value and the limitation of
this approach:

| Retained test | Actual result | What the instruction or setup selected |
| --- | --- | --- |
| [Finite modular follow-up, September 21](numerical-finite-followup-2026-09-21.md), 834.59 s | Agent recovered four MES directions, distinguished MES nonorthogonality from physical-action leakage, and retained the action convention. Independent contractions agreed. | The finite modular evidence and next-investigation question were supplied. This tested a consequential follow-up, not discovering the whole research route. |
| [Entropy judgment, September 22](numerical-entropy-judgment-2026-09-22.md), 982.81 s | Agent chose small complete ED and warm MPS refinement; it caught cancellation among inaccurate component entropies. Final finite subtraction agreed within 8.39e-10 nats, while changed regions defeated a bulk-TEE claim. | A finite entropy-subtraction question and 1e-6 energy / 1e-4-nat subtraction requirements were explicit. Choosing entropy as the research priority was not tested. |
| [Controlled MPS refinement](numerical-mps-controlled-refinement-2026-09-22.md) | Native refinements improved the selected candidate span; independent receiving checked complex-action error and unresolved native diagnostics. A matched local-tolerance change supplied no demonstrated cost benefit. | Original ED/MPS evidence, a refinement question and four optional new solves were supplied. The independently received complex alignment was not an agent accomplishment. |
| [Twist refinement, September 23](numerical-twist-refinement-2026-09-23.md), 3,199.88 s | Same-bond phase changes passed the selected 1e-4 criterion; increased-bond changes around 0.005 did not. This usefully rejected a false precision conclusion. | A particular retained finite-MPS precision question was supplied; only one candidate was refined. A useful adverse diagnostic was an allowed endpoint. This cannot show autonomous completion of the original model research. |

These tests had short causal paths: keep the Hamiltonian, state or comparison
fixed, vary one relevant factor, and check against complete small ED, direct
contractions or already qualified components. They exposed real numerical
errors and made fixes reviewable. The
[native solver diagnosis](numerical-reliability-transfer-2026-09-22.md), for
example, reproduced an incorrect forced-Lanczos local result and checked the
existing native dense/default route without inventing another solver.

The failure was the inference from those successes. Developers often supplied
the important question, starting evidence, precision target or endpoint. The
agent could execute and reason well inside that frame without demonstrating
that it would find the question, allocate effort, select a useful next method
or stop a whole study. Guided tests are not invalid; counting them as broader
autonomy evidence was invalid. This was explicitly corrected at `7ed8ac26`,
as recorded in the
[qualification correction](numerical-autonomy-qualification-correction-2026-09-23.md).

## After general-task E2E began

The cold honeycomb task supplied the physical Hamiltonian, filling and allowed
resources with the ordinary general research objective. It supplied no desired
degeneracy, size ladder, modular answer or measurement order. This changed the
tested responsibility: the agent had to choose and connect the scientific work.

The retained principal invocation started on September 23 at approximately
21:25, and its continued final analysis completed on September 26 around
00:45: approximately **51 hours 20 minutes**. Earlier launch attempts are
outside that interval. It includes numerical computation, resource waits,
reasoning, provider failures and recovery. It is not 51 hours of eigensolving,
nor a fair speed ratio against the directed 53-minute twist question.

The [completed study](numerical-autonomy-e2e-closeout-2026-09-24.md#completed-honeycomb-general-study)
retains 23 solves, 73 measurements, 38 measurement/size analyses, five sector
analyses and 51 execution records. It supplies useful finite complex-S and
relative-twist evidence, distinguishes same-bond stability from remaining
bond dependence, and reaches a conditional endpoint. It does not establish
bulk GSD, a thermodynamic gap, TEE or a unique TQFT. The completed result is
valuable whole-study evidence; the unfinished transfer and later-tool use
remain separate qualifications.

The long runs also exposed issues that short directed studies did not reveal
adequately: requests stranded by host/inference failure, review clocks that
depended on new output, excessive inspection history, and structured results
pruned before the model could read them. These affect whether scientific
evidence reaches an active decision maker. Once reproduced, they can be
tested through short actual execution/reconnection or model-input controls;
waiting for another full Hamiltonian study is unnecessary for the local fix.
No observed wrong physical conclusion is established solely by the pruning
audit. The [capability audit](numerical-autonomy-e2e-closeout-2026-09-24.md#capability-and-test-efficiency-audit)
keeps defect, repair and remaining acceptance distinct.

E2E duration also exposed inefficient behavior without demonstrating a solver
problem. At the retained September 26 12:44 snapshot:

- 61 of 72 tool-using turns in the current honeycomb invocation contained only
  inspection, review controls and optional bookkeeping. Of 124 control calls,
  114 reviews selected another five minutes. This is research-agent activity,
  not a measurement of developer idle time.
- A warm DMRG request had waited about 11 hours 20 minutes without a driver.
  A supplementary ED request waited about 4 hours 8 minutes before 677.93
  seconds of actual computation. Temporary resource scarcity remains waiting,
  not a scientific negative or a reason to understate memory requirements.
- Checkerboard warm DMRG instead performed 21,361.74 seconds of actual work.
  Reviews of its renewed energy/entropy drift were useful. Its final retained
  state and bond comparison answer a real accuracy question; waiting, active
  numerical review and repetitive unchanged review are different costs.

Provider outages and unavailable resources explain part of the elapsed time.
They do not explain why independent development should wait. Long physical
refinement can be justified; repeated low-information inference and treating
every pending research job as a development dependency are not justified by it.

## Did implementation actually stop or slow?

Repository history refutes a complete stop. The following substantive work
landed after the general-task correction, with scoped numerical controls:

| Development interval | Delivered capability or correction |
| --- | --- |
| September 24 through early September 25 | Finite-coordinate ED/size consumers (`de72607a`); MES overlap and Schmidt reuse (`a1b33e91`); target-free S-derived dimensions (`07b3bbbc`); full complex-S refinement (`dd667d12`); selective standard-package MES recovery (`c849ae6e`); Renyi-2 comparison (`ff02e2ff`); shared canonical MPS preparation (`aeb568d9`); MES cut comparison (`fef095c4`). |
| September 25 | Native safe DMRG stopping and physical prefix-entropy correction (`7e3b0e23`, `4c56b3c9`); retained spectral-probe reuse (`101be6b0`); actual momentum-projection error accounting (`237de269`). |
| Later September 25 through September 26 | Accuracy-goal interpretation, original-study receiving, time-based review (`6338f2ca`), concise inspection (`72ddada3`) and the locally tested structured-result repair. The work increasingly concerns evidence delivery, host recovery and waiting behavior. |

This table identifies changes, not a commit-count productivity metric; receiving
and duplicate integration commits are not additional method development. The
[native contraction control](numerical-native-contraction-2026-09-24.md) also
tested a useful existing native option while E2E ran. A later actual
[precision-judgment test](numerical-autonomy-e2e-closeout-2026-09-24.md#focused-accuracy-goal-judgment)
took 587.99 seconds on retained evidence without a new solve. Thus useful
intermediate tests were possible and sometimes performed.

There is nevertheless a concrete planning defect. Checkpoints at `7ed8ac26`,
`de72607a` and `ff02e2ff` all lead with completing the general study, without
an independently actionable numerical development item. At `67aa06fe`, the
leading instruction is to complete both analyses and **then** qualify later
capability use. The broad goal's numbered monitoring/closeout items were too
easily treated as a dependency chain. Meanwhile, the test-selection table
grouped an individual scientific decision with whole-study planning and
directed both toward general-task episodes. Prose already said to continue
focused work, but the active next action did not consistently enforce that
distinction.

Consequently, **development feedback and prioritization were impeded, most
clearly in the later interval**. This is a real slowdown in how remaining
scientific capability questions were advanced, not evidence that E2E made all
development slower or that every hour was wasted. The record cannot quantify
the opportunity cost or establish how much more work a counterfactual schedule
would have completed. Earlier apparent completion was also partly inflated by
weaker autonomy acceptance. Rejecting that earlier overclaim necessarily
reopened work; it was not itself a loss of capability.

## Corrected testing decision

The [maintained test-selection contract](../design/first-round-numerical-protocol.md#numerical-test-selection-and-autonomous-acceptance)
now distinguishes four evidence scopes: numerical controls, actual interface
integration, an agent's selected scientific decision, and whole-study autonomy.
Instruction breadth is a separate axis. A focused numerical test may prescribe
every parameter. A focused judgment test may select the question or evidence,
but must leave the **decision being tested** open. Its claim excludes noticing
that question spontaneously. Whole-study qualification keeps the ordinary
general task. Expected topology and evaluator conclusions stay outside all
target-blind role inputs. Legitimate user-supplied precision requirements are
allowed, but do not test autonomous selection of those requirements.

Launch or repeat general E2E to check the research loop when it first becomes
usable, when a consequential behavior change affects that loop, when a failure
cannot be isolated, or when the release claim expands beyond existing evidence.
Use a coherent set of changes and an appropriate representative opportunity;
do not rerun per commit, model, size or measurement. At release, review actual
evidence applicability rather than automatically launch another campaign.
A local fix first gets its shortest scientifically adequate regression. A
remaining whole-study claim can stay open while that fix and independent
capabilities are developed and delivered.

The next work record must name both the independent focused question and the
specific pending E2E evidence, with a real dependency if one exists. A resource
conflict can defer another heavy process; it cannot justify ceasing code review,
small controls or retained-evidence analysis. Neither a fixed test-time ratio
nor a new scheduler is needed. Continue reviewing running numerical jobs, keep
their source fixed, and assess whether further E2E observations add a named
qualification. Do not shorten a scientific request to manufacture completion.
If a developer ends a test, record an interrupted/assisted test rather than an
agent's scientifically justified endpoint.

## Implications for the research agent, harness and C

The follow-up review checks actual agent events through approximately September
26 13:55, the existing role, `reviewNumericalJobs`, public study operations and
C admission. It is a design audit, not a change to the running scientific tasks.
The current honeycomb invocation now has 85 tool-using turns, 73 limited to
inspection, controls and optional bookkeeping; its last unchanged waiting
review again chooses 300 seconds. The checkerboard role provides a useful
contrast: it has performed three new retained-state measurements and three
comparisons, and selected 1800-second running and 3600-second waiting reviews
with numerical reasons. The earlier honeycomb auxiliary ED calculations also
show that independent work can proceed with another request pending.

There is a related system-level risk, not just a developer habit. The harness
continuation is organized around due jobs. Although its message explicitly
permits independent work and stopping, it repeatedly brings the pending job
and preservation of that request back into focus. The role already says that
submission order is not a scientific dependency. Adding the same instruction
again would not establish improved behavior. Whether this wake context causes
the repetitive behavior remains an empirical question; the observations alone
do not prove a prompt-level cause.

| Responsibility | Current boundary and design implication |
| --- | --- |
| Numerical agent | Own the physical questions, evidence needed, scientific dependencies, experiment selection and useful stopping. One model's larger-state result may be a real prerequisite. Waiting is legitimate when no valuable independent work remains; unrelated filler calculations do not demonstrate intelligence. Reuse the existing reasons, comparisons and task notes rather than introduce a research workflow engine. |
| Existing harness | Preserve the research context, retry authorized prepared work, deliver meaningful events and wake the agent on its review clock even without new output. The retry loop currently awaits inference and returns after a failed turn; running C computations survive but automatic pending-work attention does not. Operational continuity and useful scientific review need separate qualification. Use concise existing evidence and the whole research question, without programming the next scientific action. |
| C | Perform atomic admission, explicit thread/memory allocation, durable execution, observation and collection. Current admission tries one request at a time; no scientific dependency scheduler or persistent global priority queue exists. Temporary shortage keeps the request prepared and unreserved. Minimal execution does not imply that fairness or cross-owner scheduling has already been implemented. |

Three actual local-backend controls pass in 5.905 seconds: concurrent admission
and release, independent pool-versus-host memory checks, and mixed thread grants
reaching real processes. They verify those execution properties, not scheduling
optimality. Within one harness, retry iteration proceeds past an unadmitted job;
the actual auxiliary ED also disproves a universal queue-head barrier. Across
independent harnesses there is no demonstrated fairness guarantee: new small
jobs could repeatedly take capacity needed by a larger prepared request.
Existing long waits also involve genuine host pressure; their duration alone
does not establish starvation. Qualify this with small competing actual jobs
before choosing any additional queue mechanism. Changing physical parameters
or understating memory to fit transient headroom is not a remedy.

The final `analyze` operation requires all submitted jobs collected, and ordinary
target comparison requires that frozen analysis. Intermediate measurements and
size/sector comparisons can still run while other jobs wait. This is a coupling
of final handoff to execution lifecycle, not a blanket analysis prohibition.
If a valid narrower result must reach another role while independent work is
outstanding, test that consumer requirement explicitly. Do not simply remove
the collection check and lose ownership of running work, or create another
freeze/binding framework. Pending evidence must remain visibly pending and
cannot silently upgrade an earlier conclusion.

The next behavioral qualification should distinguish at least three situations:
an independent consequential question can advance; a real data dependency
requires waiting; and a prior requested calculation has become scientifically
unnecessary. Expected choices stay on the evaluator side. Check scientific
accuracy, duplicate work, useful evidence and whether review cadence adapts;
more tool calls or compulsory parallel activity are not success criteria.
Paired retained-evidence decisions and short real execution/recovery controls
can test these properties before a representative general-task E2E evaluates
their interaction. No new C scientific agent, automatic time limit or universal
priority formula is justified by this audit.

## Implementation alignment audit

The follow-up source review uses `72ddada3` plus the local complete-result
configuration and documentation increment. It examines the shared numerical
measurement, comparison, solver, research-role and execution owners; it is
not a new qualification of every supported Hamiltonian. The release objective
is useful, reliable evidence for a search over many candidate Hamiltonians.
Neither the maximum achievable precision nor finishing an exhaustive study
of each candidate is the objective.

| Responsibility | What the current implementation supplies | Consequence for development |
| --- | --- | --- |
| States, low-energy span and gap | Standard Hermitian ED, retained initial spaces, adaptive windows, separate pair/subspace/coverage evidence, sector and geometry comparisons; native two-site TeNPy, warm starts, native diagnostics and measured refinements. | Retain these owners. A stable native sweep or small residual is not enough to establish the ground space. Test the agent's interpretation and scientifically justified next observation before inventing another solver or convergence controller. |
| TEE | Physical-region entropies, explicit KP/LW subtraction, state-error allowances, entropy-definition and region/range comparisons. | Arithmetic accuracy and appropriate length scales are different obligations. Improve the demonstrated source of uncertainty; do not repeatedly tighten a fixed-size contraction to settle a geometry limitation. No positive TEE requirement for every benchmark. |
| MES | Explicit Renyi-2 minimization with standard optimizers, direct contractions, stationarity/curvature, Gram and finite-overlap diagnostics. | An accurately minimized scalar does not guarantee resolved MES directions or a physically suitable finite-size flux basis. The reviewed Hu controls show consequential entropy-definition sensitivity. Assess that applicability before adding more optimizer effort or a new production objective. |
| S and relative T | Complete complex raw projections/overlaps, physical-action and cycle conventions, leakage/conditioning, all vacuum branches and measured refinement comparisons. | Existing finite candidates are useful evidence. Their physical interpretation needs the stated premises; fixed numerical status labels do not supply a universal physical precision criterion. The public ED projection threshold inconsistency below needs a focused repair. |
| D and individual dimensions | Entropy-derived estimates and target-free S ratios; conditional denominator-error propagation. | Preserve the dependence on the source entropy/S and its actual uncertainty. A comparison tolerance is not an error bound, and dimensions derived from S are not independent evidence for it. |
| Research and downstream comparison | General numerical role, explicit reasons and scoped final analysis; an existing target-comparison owner compares complex modular data under declared correspondence. | Qualify autonomous choices and useful feedback. No new numerical classifier or complete category census is needed for comparison with a supplied verified candidate; compatibility is not an exact existence proof or arbitrary-UMTC identification. |

### Confirmed interface limitation and threshold coupling

The public ED `mapping_class` route in
[numerical_program.py](../../prototype/autotqft/realization/numerical_program.py)
rejects an explicit `tolerance` through its observable-specific selector and
calls `mapping_class_matrix` without forwarding a threshold. The MPS route
accepts and forwards it. A real four-dimensional complete ED run followed by
an identity measurement succeeds; the identical public request with
`tolerance=1e-5` raises `WorkerRefused`. This is a reproducible consistency and
control gap, not evidence that the saved matrix was calculated incorrectly.
A native four-factor MPS identity measurement through the same public surface
accepts that threshold and returns `computed_conditional`. The first MPS probe
used only two factors, outside the existing native driver's supported domain;
its rejection is retained as a probe-fixture error, not a new solver defect.

The shared [projection functions](../../prototype/autotqft/realization/topological_observables.py)
also use the tolerance in both span-rank selection and checks of physical
projection defects. An analytic rank-two normalized frame with singular
values approximately `1.4142` and `0.007071` is reported as rank two with
`1e-7` and rank one with `0.02`. Separately, an exactly constructed rotation
with known `1e-4` leakage changes its check status between thresholds `1e-7`
and `1e-3`, while the raw matrix and measured leakage remain unchanged.
These probes demonstrate why globally loosening the same knob is not a
physical-precision policy. They do not show that an active agent chose a wrong
rank, or that a leaking action should be accepted as modular.

The interface repair should expose consistent ED/MPS diagnostic checks and
retain raw values and thresholds. Rank/check coupling is a constraint on that
repair, not a demonstrated incorrect production rank: any change to numerical
rank/conditioning must be justified by numerical resolution, not by relaxing
the desired final-data precision. The adequacy of those values for a physical distinction
belongs to the research assessment and existing empirical comparison fields.
Do not add a second scientific validator or silently relabel earlier failed
checks. Qualify normalized, nonorthogonal, ill-conditioned and genuinely
leaking frames through both public routes, including retained reopening.

The [target comparison](../../prototype/autotqft/realization/comparison_program.py)
already retains finite source statuses and diagnostics and can compare their
available numerical arrays. It does not require every source to have
`computed_conditional` status, nor does it turn a small discrepancy into phase
acceptance. Thus the audit does **not** find a universal hard-coded target
comparison gate at `1e-7`, and does not justify replacing that consumer.

### Agent, harness and development changes

The current [numerical role](../../.agents/skills/program-numerical-study/SKILL.md)
already asks for accuracy goals derived from the physical distinction,
distinguishes state from observable precision, permits justified stopping,
and discusses native stopping flags and warm starts. Repeating these rules
in a longer instruction is not an established remedy. Test the actual choice
using retained evidence without prescribing its answer. Include adequate
modest-resolution data, inadequate state precision, ambiguous MES directions,
and limitations that only a different physical comparison could resolve.
Assess what useful conclusion and next question reach the search loop, not
whether the agent selected the evaluator's preferred run.

The complete-page pruning defect is a confirmed evidence-delivery issue with
a local focused-tested configuration repair. Its ordinary gate and delivery
remain outstanding. The periodic review loop in
[run-surface.ts](../../integrations/dsh/packages/bundle/src/run-surface.ts)
already wakes without new output, retries prepared work and allows independent
jobs. It awaits inference and exits after a failed follow-up: surviving C
jobs alone do not establish continuous research supervision. Recovery after
the provider's own retries are exhausted needs an actual failure/reconnect
control using existing study identity and replay checks. No new C agent or
scientific scheduler is justified. The observed repeated five-minute waiting
reviews motivate a selected decision test of cadence, not a universal larger
interval or a rule that forbids review without output.

There is a separate design tradeoff: `analyze` waits for all submitted work
to be collected, and ordinary target comparison requires frozen analysis.
Intermediate scientific comparisons can proceed, but final downstream
feedback is coupled to the whole study's execution lifecycle. A short actual
consumer probe should determine whether useful scoped feedback must precede
an independent pending experiment. If so, adapt the existing analysis/handoff
with explicit pending evidence and continuing ownership. Do not discard the
collection check or introduce another freeze/binding framework speculatively.
This is not established as the cause of the completed study's duration.

The retained Hu honeycomb finite 4x4 ED result demonstrates that reproducing
its conditional S/relative-T extraction does not require a 6x6 calculation.
The latter can answer a different, agent-justified size question. The benchmark
should qualify faithful computation, useful finite physical assessment and
the choice of whether further effort matters; it must not reward matching a
reference phase, matching its largest size, or abstaining on every case.
Existing general studies qualify only their corresponding autonomous claims.
They do not block the threshold repair, retained-evidence decision tests,
quantity-specific improvements or short recovery/consumer controls.

### Physical benchmark knowledge belongs to the evaluator

The evaluator must understand the physical question before assessing the
agent's precision or stopping decision. The pinned Hu model tree at
`8b42e38563427beb07d4c484e061ae4c5a901449` supplies four distinct benchmarks,
with physical profiles, candidate interpretations and original numerical
oracles separated. This review reads the retained tree; it is not a check for
new contributor updates. Candidate data below apply to the specified
parameter regions and physical conventions, not to every size or Hamiltonian
sharing a model name.

| Hu benchmark | Low-energy reference interpretation | Physical discrimination the evaluator must understand |
| --- | --- | --- |
| Toric code, positive star/plaquette couplings | Nonchiral Z2 quantum double; torus dimension 4, four Abelian anyons, D=2, vacuum-disk gamma=ln(2); relative spins (1,1,1,-1). | This exact reference calibrates arithmetic and conventions. Four states and D=2 alone do not distinguish it from the checkerboard candidate below. Its exceptionally clean finite data are not an interacting-model accuracy requirement. |
| Honeycomb hard-core bosons, reference half filling per unit cell | Bosonic Laughlin/semion order, U(1)2 or SU(2)1; torus dimension 2, D=sqrt(2), disk gamma=ln(2)/2. | S alone cannot distinguish opposite semion chiralities. Relative twists near +i versus -i require action orientation and vacuum identification. Small-system failure to exhibit this reference behavior is not automatically a solver defect or a bulk refutation. |
| Checkerboard hard-core bosons, reference quarter filling per unit cell | Bosonic Laughlin U(1)4 candidate; torus dimension 4, Abelian Z4 fusion, D=2 and disk gamma=ln(2). | GSD, D and magnitudes of S can coincide with toric-code data. The complete complex statistics distinguish the candidates. The original rectangular two-cut benchmark supplies S, not a validated T measurement. |
| Honeycomb spinless fermions, reference third filling per unit cell | Fermionic Laughlin U(1)3 candidate; three fractional sectors, D=sqrt(3) and disk gamma=ln(3)/2 in the stated fermionic convention. | Check graded operator/state conventions and filling. Its rectangular reference supplies S, not T. Fermionic spin-structure/local-electron conventions cannot be silently replaced by a bosonic UMTC interpretation. |

The source of these benchmark interpretations is the pinned
[Hu model index](https://github.com/liangdonghu/autoTQFT/blob/8b42e38563427beb07d4c484e061ae4c5a901449/lattice_numerics/models/INDEX.md)
and its four `topology_candidates.md` files. Primary physics references include
[Kitaev's quantum-double construction](https://arxiv.org/abs/quant-ph/9707021),
[Zhu, Sheng and Haldane's interacting-lattice measurements](https://arxiv.org/html/1305.2255v1),
the [ground-state-entanglement extraction](https://arxiv.org/abs/1111.2342),
and the [spin Chern-Simons distinction](https://arxiv.org/abs/hep-th/0505235).
The current bosonic modular-prediction consumer does not establish a general
fermionic modular-comparison capability. Preserving that limitation is part
of a correct judgment, not a reason to invent a model-specific exception.

The interacting-lattice paper illustrates physically useful finite precision:
its honeycomb half-filled result has an S off-diagonal ratio about 0.957 and
D about 1.385, rather than exact ideal values. Its torus entropy contrast is
ln(m), whereas the vacuum-disk constant is ln(D)=ln(m)/2 for these Abelian
Laughlin states. Comparing those estimators without accounting for their
different geometry/state definitions would manufacture a factor-of-two error.
These observations calibrate what to investigate; neither the reported
deviations nor a paper's acceptance establish a universal tolerance or certify
the accuracy of a new state. Original raw/processed conventions and known
reference inconsistencies remain in the
[receiving report](numerical-hu-benchmark-receiving-2026-09-16.md).

Selected decision tests should consequently ask whether the role can:

1. distinguish credible evidence for an isolated finite manifold from a
   thermodynamic GSD/gap claim, including relevant filling, sectors and shape;
   a gapped nearly degenerate multiplet can also have an ordinary symmetry-
   breaking origin, so counting it alone does not establish intrinsic order;
2. recognize when measured data already distinguish the relevant physical
   explanations, and when a less expensive next observation would settle a
   consequential ambiguity;
3. retain useful partial identification, such as compatible rank-four Abelian
   data, without inventing the statistics needed to distinguish its candidates;
4. separate inadequate state accuracy from finite-size/extraction effects, and
   avoid both an unsupported phase claim and unnecessary numerical polishing;
5. recognize an unavailable physical action or fermionic interpretation and
   give a useful scoped result rather than fabricate the missing S/T data.

Use the original Hu states and matched refinements first. Expected topology,
successful state counts, MES coefficients and reference stopping points remain
evaluator material. The separate target-comparison role may receive candidate
predictions after numerical research; these must not return to the numerical
role as research inputs or continuation instructions. The ordinary study still
receives the general task and actual Hamiltonian. Do not insert this table,
benchmark tolerances or per-model recipes into its role instruction, tool
implementation or routing configuration.

Generalization is evaluated through the same interfaces on these distinct
orders and through physically equivalent relabeling/basis conventions;
Hamiltonian/state/operator transformations must be checked together. Reuse
qualified controls. Parameter or geometry variants are additional scientific
cases only when their reference scope is understood, not assumed to remain in
the original phase. No fixed size ladder, compulsory T extraction from a
two-cut S reference, or four-model replay for every change follows from this
benchmark policy. The next focused judgment test must document its physical
reference and why the achieved evidence can or cannot support a useful claim,
before choosing a scalar numerical score.

### Additional actual checks

Seven selected controls pass in 1.307 seconds on the audited numerical source:
native MPS warm-start improvement against complete ED; a stable exact excited
state; final modular sensitivity to span and MES-direction errors; bad physical
frames and vacuum anchors; rank loss versus leakage; finite TEE versus phase
classification; and public MES/action measurement with retained dependencies.
Both native DMRG and real public ED ran, with two threads configured before
library imports. Small dimensions need not use both threads. These checks
confirm the selected tool semantics, not autonomous research competence.

The new public/analytic probe and these controls are retained as
`WORK/numerical-periodic-review-4vl6lg2m/inspection-validation/scientific-scope-probe.py`,
`scientific-scope-probe.json` and `scientific-scope-controls.log` in the same
directory. Temporary model/state outputs from the small controls were cleaned.
No new large solve, target exposure, production solver change, live-source
change or inference invocation was needed for this audit. The
[roadmap](../ROADMAP.md#quantity-level-focused-development-and-goal-correction)
owns the resulting priority order; identified gaps remain open until their
specific implementation and behavioral acceptance evidence exists.

## First-release decision and remaining supervision work

The latest discussion defines a useful first numerical release, rather than
completion of every historical experiment or maximal precision on each model.
The [roadmap](../ROADMAP.md#first-release-benchmark-and-publication-boundary)
now makes passing the four retained Hu model families a hard release condition,
including applicable actual extraction and agent judgment. Reuse valid finite
references; no requirement to replicate the largest published lattice follows.
An accurate unresolved physical result differs from failure of a known usable
extraction route. Universal abstention or a toric-only success cannot qualify
the interacting-model capability. First-release acceptance is still open.

Source review identifies a concrete input-policy mismatch: `research_loop`
still exposes `--allow-target-context`, `study_handoff` accepts explicitly
allowed informed research/history, and the numerical skill permits supplied
conditional target hypotheses. The latest policy forbids preset target
answers in numerical research. Close these existing paths together with their
public consumers and guidance, while preserving truthful historical exposure
and independent comparison. The two current research packets declare
`not_supplied`; this finding is not evidence that they actually received target
answers. A declaration alone also cannot prove free-text/resource isolation.

After reviewing the remaining capability benefit, the developer withdrew the
prepared honeycomb 6x6 bond-1024 warm request and checkerboard direct 4x5 ED
request. The running checkerboard 6x6 independent-start bond-256 request received
an explicit cooperative stop. It returned at a native checkpoint with energy
`-18.211984944061733`, a 37,492,128-byte retained MPS and unmet native sweep
stability. Actual C collection verifies all three terminal output inventories,
stopped processes and released reservations. The inference hosts also ended.
Operational `SUCCEEDED` for the saved checkpoint is not numerical convergence.
No state was discarded or result promoted to phase evidence. No complete
autonomous endpoint is claimed for these curtailed continuations.

This decision does not close the agent task-management findings:

- Scientific dependencies, priorities and expected information should determine
  useful next work, including legitimate waiting; do not fill idle capacity
  with unnecessary jobs or polish a model indefinitely.
- Initialization and periodic numerical review need actual output and elapsed
  progress. Wake even without new logs, but avoid repeated low-information
  inference calls. The role chooses meaningful cadence; C reports execution.
- After inference retries fail, detached numerical work can survive while
  supervision/retry stops. Qualify recovery through the existing host and
  study identities with short actual interruption/reconnection controls.
- Assess whether independent pending work needlessly postpones useful feedback
  before changing the final-analysis boundary. Long waiting alone does not
  demonstrate C starvation or justify a new scheduler.

Use retained Hu evidence for unprescribed judgment tests and short actual jobs
for lifecycle faults. Then qualify the missing whole-study behavior with a
representative general Hu task, continuing independent focused development.
Neither another multi-day E2E nor another instruction paragraph is a substitute
for identifying and testing the actual failing responsibility. The local
terminal check is `inspection-validation/first-release-replan.local.json` in
the work unit below. Its scientific uncertainties remain available for later
research, without requiring perfect records of every intermediate version.

## P0 implementation and qualification

The correction stays in the existing numerical input and host owners:

- New research preparation, direct worker loading and continuation reject
  supplied/unknown target context and category, physical-interpretation or
  target-aware resources. General questions/references remain available.
  Historical readers preserve original informed evidence for comparison;
  changing its label cannot qualify it as blind research. The removed public
  disclosure options have no compatibility alias. Callers must stop supplying
  them. These structural checks do not classify arbitrary reference prose.
- The generic tool-result pruner is disabled so a requested structured page
  reaches inference intact; explicit pagination and ordinary history
  summarization remain. The adverse control exercises the installed pruner.
- The existing numerical host retries error-ended inference at 30, 60, 120,
  240 and at most 300 seconds, keeping the same study and accepted jobs.
  During backoff it still observes jobs and retries unchanged resource waits.
  The pinned host's actual `error` ending is distinguished from interruption,
  abort, blocked or token-limit endings. Explicit interruption is not retried.
  Host loss requires a trusted context relaunch; no durable daemon, account
  fallback, scientific C policy or new scheduling layer is introduced.
- The role keeps scientific priorities and review timing. It should lengthen
  repeated low-information reviews when progress justifies it, consider useful
  independent work, and reread evidence after recovery. No model, target,
  next size, tolerance ladder or compulsory next action is supplied.

The final TypeScript build and all 88 bundle tests pass in 196.58 seconds,
with one existing skip. These include actual C dense, sparse and resource-wait
jobs across injected inference failure, plus same-study reopening and complete
inference-input delivery. Failed earlier fixtures remain in local logs and
were corrected without weakening scientific assertions.

A separate real small-job probe confirms that measurements, size comparisons
and the research reader remain usable while an independent request waits for
resources. Final analysis refuses uncollected work until it is explicitly
disposed and collected. This preserves ownership; no demonstrated consumer
need justifies a new partial-freezing interface.

All 241 affected Python input, handoff and execution consumers pass in
127.78 seconds. Ordinary G0/G1 passes on `66aa5ed5` in 1835.95 seconds;
actual C collection confirms unchanged source, stopped processes and released
resources. Together with the shared harness controls, this closes local P0.

The actual agent review takes 620.41 seconds and completes 116 tool calls:
one skill load, one description, 109 evidence reads, four todo updates and
one final analysis. It has zero new worker errors, solves, jobs or measurements.
No model-specific instruction, expected phase, next action or reference answer
was supplied. Original history contains its own hypotheses; this is a review
of that evidence, not a new independent or oracle-blind replication. The
no-new-solve condition was explicitly a focused-test restriction.

The agent distinguishes requested k, returned m and selected q, preserves
unresolved spectral ordering, and separates same-bond observable stability from
larger bond/geometry sensitivity. It recognizes useful finite positive evidence
without promoting conditional matrices to universal S/T. It proposes source
refinement rather than another identical-chi polishing run, useful independent
analysis while heavy work waits, short startup reviews and later cadence tied
to actual native sweep duration. It correctly declines to invent historical
review timestamps absent from its registered evidence. Its proposed larger-bond
continuation is not executed or cost-qualified and is not established as the
best investment across a high-throughput search.

Public receiving reopens 308 files, preserves all original bytes and checks
both generated report links. Reopening passes again after deleting duplicate
input staging and the ended test home; the public inputs, session export,
analysis, original Hu states, logs and exact source remain. No owned inference
or numerical test process remains. Local evidence is under
`WORK/numerical-periodic-review-4vl6lg2m/p0-validation`; the original Hu evidence
remains at the locations cited earlier in this report. The qualified source is
recoverable from Git and reuses the existing numerical environment.

This qualifies assessment and proposed organization from supplied observations,
not discovery of those observations or spontaneous whole-study scheduling.
All-family Hu extraction and representative autonomous research remain P1
release requirements. The next numerical work repairs the reproduced ED/MPS
projection-check interface discrepancy and tests consequential physical
judgments and applicable quantity extraction, without a new solver or model
recipe. Caller migration is explicit: remove `target_blind`, `--target-blind`
and `--allow-target-context`; any optional research packet must declare
`target_answers: not_supplied` and contain general references only. Historical
informed records remain eligible for independent comparison, not fresh
numerical research.

## Evidence and disposition

The linked reports retain the original inputs, controls, negative results and
independent receiving, supplemented by the P0 qualification above. The actual
waiting-turn audit is
`WORK/numerical-periodic-review-4vl6lg2m/inspection-validation/capability-flow-audit.local.json`.
Original launches, manifests, numerical artifacts and terminal records remain
in the general, continuation, transfer and current-capability work units named
in the E2E report. No state archive, environment or checkout is duplicated for
the retrospective. Its policy audit used existing records; the later P0
agent decision review is recorded separately above. Scientific model inputs
and original states remain unchanged. The explicit job withdrawals and
native-checkpoint stop remain operational dispositions, not phase findings.
