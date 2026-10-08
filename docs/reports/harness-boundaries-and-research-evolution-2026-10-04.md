# Harness boundaries and research evolution

## Scope and conclusion

This source study informs the joint reconstruction at lattice head `dc91693a9`.
It compares the project's pinned DSH revision with a fixed current Pi revision:

| System | Inspected revision | Scope |
| --- | --- | --- |
| DSH | `a66e4702047846cdaa10c66c9d3df3951f5ea70d`, `dsh-v0.1.2-rc.1` | Architecture, public agent/factory, scope, session and persistence sources, selected lifecycle tests. |
| Pi | `b2b5c42f6138b73ec4b2f49ec0ca468800f88586`, agent package `1.0.2` | Agent loop/types, extension and durable-session documentation, changelog and selected loop tests. The former `badlogic/pi-mono` URL redirects to `earendil-works/pi`. |

Both provide useful engineering mechanisms for extending an agent system while
containing changes. Neither establishes autonomous scientific improvement merely
by exposing tools or hooks. The transferable lessons concern explicit ownership,
small responsibilities, controlled extension points and behavioral tests. They
support our existing scientific-domain organization; they do not justify another
project-owned harness, a host migration, or a plugin framework inside each domain.

The findings below distinguish upstream mechanisms from our design conclusions.
Selected source files were read without installing either project or running its
upstream test suite. This is an engineering study, not an upstream release audit
or new qualification of our agent behavior. No host pin or runtime code changes.
DSH's plugin composition carries dependency and lifecycle complexity; Pi's
separate application and durable layers still contain substantial machinery.
Narrowing one core does not establish simplicity of the complete application.
Our adoption criterion remains the complete scientific path and its actual cost.

## What the implementations actually separate

**DSH separates an agent's public contract from its default driver.** Its agent
registry delegates creation/resumption to a registered factory; the concrete loop
supplies that factory. Consumers need not import the loop implementation. Plugins
compose capabilities at the host boundary, and durable session events, live agent
events and capability interception have distinct purposes. The shipped stdio and
one-shot profiles apply composition once at startup, rather than changing their
dependencies while they own work. These are explicit limits on extensibility,
not an assumption that arbitrary live replacement is safe.
[Architecture](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/docs/architecture.md),
[agent implementation](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/packages/core/agent/src/index.ts).

**DSH makes registration lifetime an owned responsibility.** A scoped context
controls visibility and cleanup; repeated disposal awaits the same completion.
The agent handle grants disposal authority, while an ordinary lookup does not.
The selected tests cover failed-creation rollback, stale detach versus replacement
entries, and repeated/concurrent cleanup. A shared service container does not
remove the need to say which caller owns a resource.
[Scope contract](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/docs/subsystems/scope.md),
[agent controls](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/packages/core/agent/tests/agent.spec.ts),
[scope controls](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/packages/core/scope/tests/scope.spec.ts).

**Pi keeps the agent loop usable below the coding application.** The loop takes
context, tools, configuration, an event sink or stream, cancellation and a model
stream function. Message conversion and context transformation are explicit
boundaries. The inspected agent package depends on its model library and schema
library, not the coding application's UI or extension loader. This is a bounded
dependency direction, not independence from every external type or library.
[Loop source](https://github.com/earendil-works/pi/blob/b2b5c42f6138b73ec4b2f49ec0ca468800f88586/packages/agent/src/agent-loop.ts),
[package dependencies](https://github.com/earendil-works/pi/blob/b2b5c42f6138b73ec4b2f49ec0ca468800f88586/packages/agent/package.json).

**Pi's extension surface is broader than its loop.** Extensions can add tools,
providers and lifecycle behavior without moving those features into the loop.
Its instructions distinguish branch-sensitive state, session entries and data
outside a session; they also distinguish registration from starting processes and
require cleanup at shutdown. Extensions run with process permissions, so this
mechanism alone does not enforce our blind numerical role or protect trusted
verification from generated code.
[Extension contract](https://github.com/earendil-works/pi/blob/b2b5c42f6138b73ec4b2f49ec0ca468800f88586/packages/coding-agent/docs/extensions.md).

**Small cores require active maintenance, not just initial design.** Pi's
2026-10-01 agent-core change removed experimental harness/session/storage features
from that package, directing durable-session users to a separate package. Its
September turn-hook change also documents a semantic migration rather than
pretending all old callbacks remain equivalent. The contribution guidance says
even extension hooks need justification because their interactions can enlarge
the core. The separate durable harness remains explicitly experimental. Thus
neither a package name nor an extension API is a promise of perpetual stability.
[Agent changelog](https://github.com/earendil-works/pi/blob/b2b5c42f6138b73ec4b2f49ec0ca468800f88586/packages/agent/CHANGELOG.md),
[contribution principles](https://github.com/earendil-works/pi/blob/b2b5c42f6138b73ec4b2f49ec0ca468800f88586/CONTRIBUTING.md),
[durable harness](https://github.com/earendil-works/pi/blob/b2b5c42f6138b73ec4b2f49ec0ca468800f88586/packages/durable/README.md).

**Behavioral boundaries are tested explicitly.** Pi's selected loop tests cover
conversion ordering, concurrent completion versus persisted source ordering, and
continuation producing one next request instead of duplicate scheduling. These
are useful examples of testing extension interactions. They do not demonstrate
scientific stopping, evidence quality or discovery efficiency.
[Loop controls](https://github.com/earendil-works/pi/blob/b2b5c42f6138b73ec4b2f49ec0ca468800f88586/packages/agent/test/agent-loop.test.ts).

## Application to our three scientific domains

These are project conclusions from the study, not upstream prescriptions.
Our stable core is the scientific meaning and ownership of operations, research
state and products. DSH's stable boundary is a host boundary. Copying the latter's
session/event vocabulary into scientific inputs would confuse the two.

| Responsibility | Reconstruction decision |
| --- | --- |
| Domain research | Each domain owns questions, choices, hypotheses, interpretation and continuation. Domain research is not reduced to kernels controlled by a universal workflow agent. |
| Scientific operations | Use explicit mathematical/physical inputs and results. Concrete implementations may change without adding provider messages, Worker objects or unrelated run records to the public input. |
| Reusable methods | Preserve ordinary source, premises, selected materials and observed outcomes. A new method can execute and be reused through the existing research capability without becoming a trusted tool or adding a dispatch branch. |
| Host integration | Keep DSH model/tool iteration and conversation recovery. The adapter maps actual scientific calls, role exposure and operational errors; it owns no category or phase verdict. |
| Persistent work and evidence | The execution owner manages submitted computation; completed products and material retain their own readers and lifetimes. Host shutdown must neither kill accepted independent jobs nor delete completed scientific evidence. |
| Cross-domain workflow | Deliver selected scientific products and questions. New solver or constructor internals do not require a shared session model or a new global controller. |

The existing three lattice preferences remain data for one research path. They
do not require three plugins, three execution loops, or analytical versus
numerical candidate-admission pipelines. Analytical operations belong in usable
modules with scoped outputs; access to an algebra tool is not evidence that
commuting-projector construction must be attempted.

Evolution has two different scales. Ordinary research can revise a method,
execute it, retain failures, compare results and reuse the better-supported
version without a framework change. A demonstrated limitation may instead call
for changing a reusable scientific operation or host adapter. That implementation
change is qualified at its owning boundary and affected consumers. Neither
scale gives generated code authority to declare its own acceptance. No automatic
method registry, promotion service or additional review agent is required.

## Current gaps and the next implementation unit

At `dc91693a9`, selected check/decision readers and changed-input method reuse
already provide useful independence. Their actual-agent qualification remains
scoped to the [selected-check episode](lattice-selected-check-boundary-2026-10-04.md)
and the recorded method/preference work; those controls do not establish the
entire reconstructed chain.

The concrete remaining ownership defect is unchanged:
`lattice_task.freeze_task` writes all selected bytes; `lattice_program.Session`
copies them into invocation inputs; calculation retention writes returned input
copies; selected checking and feedback materialize them again. Source inspection
agrees with the [matched storage audit](lattice-storage-ownership-audit-2026-10-04.md).
Independent readers alone have not removed session-shaped material ownership.
DSH does not require this copying: these are our task/record interfaces.

Replace that whole local reuse path with the already selected durable
product/material, writable inquiry and host-recovery responsibilities. Keep
temporary isolated execution and explicit independent export distinct. Do not
turn the repair into a common storage service or copy upstream session stores.
The theory boundary receives coherent direct scientific products. Numerical
reconstruction receiving stays deferred; its owner chooses the replacement
implementation. Only necessary physical input/result meanings constrain the
future join.

Use the existing work-unit controls to test these engineering decisions:

1. A new or revised research method can run on changed inputs and be read in a
   fresh inquiry without editing the Worker, host router or tool registry.
2. A completed selected product remains usable when its producer conversation
   and scratch are unavailable; selected original evidence is still checked.
3. Repeated material use grows records and new outputs rather than multiplying
   durable original payloads. Mutation, failed execution and explicit export
   keep their distinct ownership tests.
4. Direct and hosted calls preserve exact data, scientific subjects and failure
   meanings. Context rendering cannot silently narrow the research domain or
   turn an operational failure into a negative scientific result.
5. A committed decision survives lost acknowledgement and leads to one intended
   continuation or stop. Conversation restoration is tested separately from
   scientific continuation and persistent numerical execution.

These are affected-path acceptance cases, not a new global gate, a mandate for
multiple host adapters, or a requirement to rerun every scientific solver for a
host-only edit. Useful framework evolution is established through consequential
research and independently supported outputs, not the number of extension hooks.

The [joint plan](../design/fullchain-p1r-replacement-plan.md#replaceable-research-hosts-across-all-domains)
owns these boundaries. This study refines the next implementation and its
qualification; it does not change the pending owner-delivery sequence or claim
the storage reconstruction complete.

## Cross-domain reconstruction check

The follow-up compares the engineering lessons with actual local implementations,
not only their plans. Lattice source is `dc91693a9`, with documentation changes;
theory is clean `175fe6a4f`; the numerical working draft is based on `9b2099195`
and includes uncommitted sources. Numerical observations describe that inspected
draft, not the named commit alone or an accepted delivery. The received theory
cutoff remains `309aa42c`, received at `f2a2269f5`.

| Area | Source evidence and judgment |
| --- | --- |
| Theory | `evidence.category` reads the original complete proof; optional construction information is separate. The old `run_real`/`CandidateExecution` production control is retired. Method reuse retains the recorded helpers; new versions alone capture current helpers. Retain this qualified line and receive later coherent increments, rather than restarting it. |
| Numerical draft | Explicit ED requests, direct selected-state measurements, separate subspace analysis and ordinary empirical functions address earlier ownership defects. Direct physical data need no invented solve evidence. Existing C and the DSH review adapter have distinct execution/host responsibilities. These are useful bounded observations; autonomous consumer integration, legacy retirement and release acceptance still belong to the owner's delivery. |
| Lattice | Independent product/check readers, one scientific decision consumer, method reuse and soft preferences are real capabilities. The task/invocation/calculation/check/feedback materialization still has the measured ownership defect. Replace that complete material path while retaining the qualified capabilities. |
| Workflow and host | DSH model iteration, cross-domain delivery and lattice research decisions are different responsibilities. Multiple loops or an old import name alone do not establish redundant scientific control. Change adapters with their actual consumers; do not prescribe a universal replacement Worker. |

Eighteen focused controls passed during this assessment, with no skips:

| Source | Controls | Result |
| --- | --- | --- |
| Theory | Four `MethodDevelopmentAdvertisementTest` cases: cold import without current mathematics, helper capture only for new versions, history/report reads without execution sources, and original native-helper reuse. | 4 passed in 0.363 s. |
| Lattice | Two `CategoryHandoffTest` cases for independent product access; three `LatticeProgramTest` cases for candidate/calculation independence and shared preference semantics; the independent `CheckRoleTest` reader; two `ConstructionResearchTest` cases for relocated method reuse and exact decision subjects. | 8 passed in 1.643 s. |
| Numerical draft | Three `SelectedMeasurementTest` cases for explicit columns, direct physical data/parity and independent precision; two `SubspaceTest` cases for source order and estimation without state loading; a spectrum-analysis case without state loading or solver calls. | 6 passed in 1.040 s. |

These run through the existing qualified Python environment with per-call
single-thread settings. They are bounded direct/consumer controls, including
native state operations, not a full gate, a new live-agent E2E or numerical
receiving. The original analytical and preference pilots keep their separate
reports and limitations. No new discovery or general evolution efficacy is
inferred from these tests.

The unchanged `source_lifecycle_inventory.source_paths()` census, counting
physical lines, includes tests and present untracked executable sources:

| Working source | Executable sources | Physical lines |
| --- | ---: | ---: |
| Lattice `dc91693a9` | 465 | 228,307 |
| Theory `175fe6a4f` | 462 | 226,726 |
| Numerical draft based on `9b2099195` | 477 | 231,356 |

These are separate trees, not disjoint contributions or numbers to add. The
active lattice gap against 300 /120,000 is 165 sources /108,307 lines. Domain
organization, retired wrappers and independent import paths do not yet provide
a complete net-reduction forecast. The scale constraint remains unchanged and
unresolved; tests and unique scientific methods are not expendable to meet it.

The [reconciled implementation plan](../design/fullchain-p1r-replacement-plan.md#remaining-work-and-handoffs)
replaces stale theory and lattice instructions with accepted capabilities,
remaining ownership, affected consumers and explicit retirement conditions.
It selects one complete lattice material-ownership unit, keeps numerical
receiving deferred and brings the scale decision to the next joint receiving
node. This updates the implementation plan without rebuilding all three lines,
freezing old APIs or claiming a runtime storage repair.

Documentation closeout checks pass: 386 local links/anchors, including inbound
references to the revised plan; ledger validation through event 3926; checkpoint
JSON; whitespace checks; and the privacy scan of all six changed files. No
executable source or existing scientific test is changed by this unit.

## Active guidance reconciliation — 2026-10-04

This documentation review uses full-chain `0a48d0403`, theory `a90812ed8`
and numerical rebuild `573a8aabc`. The latter two trees are read only; no
numerical implementation or new theory publication policy is received here.
The earlier source-specific findings and tests above retain their own limits.
The review concerns active reconstruction guidance, not a new audit or
qualification of every runtime path.

| Guidance | Finding and disposition |
| --- | --- |
| Full-chain roadmap | Its opening and P1-R summary still described a continuing maintenance axis, despite the received finite-scope guidance. Reconcile them to the agreed scientific and architectural reconstruction, with actual consumer receiving and the existing structural/scale obligations. Missing duties cannot be deferred, and unrelated future research cannot renew the task automatically. |
| Lattice proposer design | The introduction still described the first cutover's Worker/product and principle-lifecycle coupling, and task preferences, as current open work. Replace that stale chronology with links to current status and the joint implementation plan. Preserve the original reports and do not freeze the successor's current interfaces either. |
| Historical handoff | The preceding correction `0a48d0403` marks the old numerical implementation table historical and identifies the fixed theory packet as received. Its original evidence and link anchor remain intact; use current scientific responsibilities for future receiving. |
| Theory publication guidance | `a90812ed8` commits the later complete-cutover proposal, including a bounded joint-PR exception. Its coherent-dependency concern is useful, but this inspection does not adopt the exception or accept an assembled publication head. The receiver's publication boundary and recorded user instructions remain in force pending the applicable decision. |
| Numerical rebuild guidance | The inspected architecture and strict-release sequence explicitly derive state/measurement access from physical data, reject predecessor API/checkpoint inheritance, preserve qualified numerical functions and require actual research/consumer qualification. These statements fit the joint direction. They do not qualify the implementation or receive it into full-chain. |

The [documentation policy](../DOCUMENTATION.md#reconstruction-guidance) now owns
the guidance rule for all three sessions; the router and session agreement link
to it. Current instructions must distinguish required science, implemented
entry points, historical evidence and proposed changes. Development controls
must not become restrictions on scientific-agent research. This change adds no
audit service, runtime policy, approval workflow or permanent compatibility path.

### Owner receiving actions

- **Theory:** reconcile the common guidance and the earlier handoff correction
  into its current source, preserving its newer scientific and publication work.
  Keep the proposed publication change distinct from recorded cross-session
  acceptance; resolve its actual consumer closure in that separate work unit.
- **Numerical methods:** reconcile the common guidance while retaining the
  owner-selected new physical-data boundary and scientific release duties.
  Current examples, test fixtures and historical solver/results must not
  reintroduce old research or execution objects as scientific prerequisites.
  No implementation delivery or new numerical campaign is requested here.
- **Full-chain:** apply the same rule to lattice, workflow and receiving work.
  This correction repairs its own stale instructions. Continue the declared
  construction/feedback work and receive later qualified owner deliveries at
  their actual boundaries, without reopening completed units by copied prose.

Each owner records semantic receiving in its existing handoff and keeps its own
checkpoint and ledger. The full-chain commit supplies this documentation delta;
it is not evidence that the other running sessions have reloaded or accepted it.
Historical scientific reports and the three sessions' existing qualifications
remain unchanged. No scientific data, executable source, runtime role
instruction or release constraint changes in this unit.

Validation passes: thirteen added local links/anchors; unchanged historical
report bytes, earlier checkpoint duties and all five acceptance conditions;
ledger, lifecycle and whitespace checks; twenty privacy self-tests and the
nine-file privacy scan. No runtime suite or new agent episode is claimed.
