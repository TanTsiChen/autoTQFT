# LLM-driven lattice proposal: design for review

Status: executable DSH authoring, public-source retrieval, confined proposal
diagnostics and scoped check feedback; broader scientific capability remains incremental.
The `lattice-proposal` program reads prepared inputs, authors physical models,
checks definitions, freezes versions and records proposer feedback decisions.
Independent proposal checks can now feed a fresh continuation and revision;
changed candidates require fresh independent checks.
Bounded actual research and integrated episodes qualify their declared input,
tool and role-isolation paths. Broader research yield, new domains and new
capabilities require incremental qualification; the current
[status](../../STATUS.md) records their evidence. This design preserves the
separate solver, physical-contract and scientific-assessment responsibilities.

The objective is to propose microscopic Hamiltonians for a qualified
category/TQFT target and obtain scoped evidence for the intended low-energy
theory, a competing theory, or an unresolved outcome. Known categories suffice.
General interacting lattice models are the mainline. Toric code and Z3 quantum
double calibrate the chain; extending their constructor catalogue is not the
primary scientific output.

## Reconstruction target and scientific preferences

This domain follows the [joint responsibility and dependency target](fullchain-p1r-replacement-plan.md#target-structure-and-dependencies).
Lattice proposer research decisions stay separate from numerical research and
cross-domain comparison; mechanical model definitions remain directly usable
by both domains. Runtime resource authorization is not part of that definition
or a construction decision.

This section defines the reconstruction target, including three soft research
orientations and the analytical-operation boundary. The [first consumer cutover](../reports/lattice-decision-cutover-2026-10-03.md)
and its [boundary audit](../reports/lattice-reconstruction-boundary-audit-2026-10-03.md)
record the earlier transition and the coupling it exposed. They are historical
evidence, not current interfaces or another queue of already completed repairs.
[Status](../../STATUS.md) owns implemented and qualified capabilities; the
[joint plan](fullchain-p1r-replacement-plan.md#remaining-work-and-handoffs)
identifies received replacements and remaining work. Passing functional controls
and achieving the architectural boundary remain separate conclusions. Derive
any further replacement from scientific dependencies and actual consumers,
rather than inherit either the first cutover or the current API by default.

The target extends beyond that first cutover. The live interfaces described
below are updated with their consumers; retained historical records keep their
original meaning. Existing interfaces are subjects of the review,
not constraints on the replacement. Derive responsibilities and necessary data
flow from the scientific work, then compare retaining, changing or replacing
each interface. Preserve scientific meaning and needed evidence; current API
names, object shapes, file formats and directories are not inherently optimal.
A stable core describes the intended result, not a requirement to freeze the
current design. Apply the [joint inheritance rule](fullchain-p1r-replacement-plan.md#reconstruction-inheritance-rule):
derive the scientific boundary first, then select implementations, then qualify
their actual consumers. Qualified reuse preserves useful responsibilities,
not a permanent right for a particular decision/product interface to survive.
Natural microscopic realizations and new checked construction
frameworks are valuable project outcomes. Neither preference is a definition
of a valid Hamiltonian or a reason to weaken its scientific checks.

### Research orientation belongs to the task

One lattice proposer supports three output preferences through an optional
prepared task resource. The brief states the scientific question and purpose.
They share the same tools, research loop and evidence standards;
they are not disjoint classes of model or separate agent systems.

| Orientation | Preferred contribution | Research freedom to preserve |
| --- | --- | --- |
| Microscopic realization | Natural degrees of freedom and interactions that are practical to implement and investigate, with useful numerical questions. | Abstract constructions, auxiliary descriptions, exact limits and analytical work may lead to such a realization. No fixed local-dimension, interaction-order or implementation score defines eligibility. |
| Exactly solvable construction | Checked exact mechanisms, constructions or reusable frameworks, including contributions beyond established approaches. | Known methods can supply useful models, reductions or controls. Incomplete exact work may yield a conditional result or a worthwhile numerical candidate; it need not manufacture an exact solution. |
| Neutral | Select useful contributions from the category, prior findings and actual research opportunities without favoring either output class. | Analytical and numerical methods remain available. Current tool support does not define scientific validity; lack of a preferred output does not require endless exploration. |

`prepare_lattice_task(preference=...)`, its `--preference` CLI option and the
operator's task-preparation option accept `microscopic`, `exact` or `neutral`.
They freeze one small text resource of kind `research_preference`, separately
from retrieval permissions. `describe.research_preference` exposes the selected
value; absence adds no output preference. Both the common role guidance and
actual DSH persona follow this choice. Preserve that intent on continuation; a changed
task intent is explicit and does not rewrite earlier evidence. Changing a
method does not require changing orientation. Neutral means no added output
preference in the task or common instructions, not a claim that the base model
or its available tools have no behavioral bias.

Orientation influences question and candidate selection inside lattice
research. It is not a required field in the category product, physical lattice
contract, analytical kernel or numerical request. Workflow dispatches explicit
actions without a mode-specific branch. Downstream consumers receive the
selected object, question, necessary premises and permitted material; the same
scientific request keeps the same meaning and evidence standard under any
orientation. Provenance still records that a target-aware lattice proposer
selected a question; withholding target answers does not make selection blind.

Judge microscopic practicality through stated tradeoffs in degrees of freedom,
interactions, tuning, realization and study methods. Separate those judgments
from temporary local execution capacity. Exact solvability is a scoped claim,
not a consequence of task selection or successful operator checks. Recalled
quantum-double, Levin-Wen and string-net methods are usable knowledge. Attribute
what is reused and identify the actual additional contribution; neither method
membership nor a renamed combination proves novelty or makes a result worthless.
Reproduction may answer a control question without becoming the main output.

The current large-local-space bilayer remains analytical research with no new
complete ED/DMRG allocation selected. No universal dimension cutoff follows.
An authored Hamiltonian does not automatically request numerics, and useful
analytical research need not deliver a Hamiltonian. Numerical study requires a
consequential physical question and an applicable method chosen by its owner.

### Analytical research, operations and checking

Analytical work can generate a construction, revise it or become a research
product in its own right. It is not only a downstream test of an already
authored model, and it is not synonymous with exact solvability.

| Responsibility | Owner and boundary |
| --- | --- |
| Research decisions and derivation development | Lattice research chooses questions, approaches, hypotheses and revisions from feedback. It may develop analytical methods and programs without encoding each method in its control loop. |
| Reusable analytical operations | Independently callable lattice-domain modules compute on explicit scientific inputs and premises. They return results, applicable scope and relevant limitations; they do not decide research priority, phase validity or the next candidate. Existing category mathematics uses theory's public operations. |
| Independent checking | A separately scoped check examines the stated claim and evidence. Shared execution or a second context alone is not algorithmic independence. Its report does not acquire candidate-selection or DB-admission authority. |

This separation does not create a fourth research domain, a mandatory analysis
agent or an analytical checkpoint before every numerical study. A substantial
derivation may use a separate research context when useful; assistance does not
thereby become independent verification. Direct operations need no agent, and
the lattice model interpreter must remain usable without research control.

Operation results retain the scientific distinctions needed by their consumers:
exact identities, conditional derivations, approximations with their order and
uncontrolled terms, counterexamples and operational nonresults. An effective
model and its parent Hamiltonian remain different subjects linked by an explicit
mapping and assumptions. Neither an effective calculation nor a representation
change silently transfers evidence to the original microscopic model.

Reuse follows an actual calculation or extension need. Existing exact arithmetic,
operator algebra, physical-model interpretation, confined execution and evidence
readers are starting points. Prefer established mathematical libraries where
suitable. Do not prebuild a universal analytical engine or require each research
method to enter a common formula language. New operations need explicit inputs
and results without the whole Session, Worker, transcript or campaign directory.

Research programs and derivations remain usable products with their original
inputs, failures, scope and source. A later inquiry can reuse or revise them
without installing them as tools. Adopt a public operation when its scientific
use and maintenance boundary justify it; qualify the claims it actually makes.
Neither a second example nor a tool count is an adoption rule, and successful
self-tests alone confer no verifier authority. Changing an analytical method
should ordinarily leave the research loop, workflow and numerical interface
unchanged. Revisit a public boundary only for a changed scientific meaning.

### Common research core and dependencies

The relatively stable core supports one research cycle: receive selected
inputs and prior evidence, let the lattice proposer investigate and choose an
action, execute that action through its owner, retain the outcome, and continue
or conclude. The model chooses questions and methods; the core handles subject
references, permitted role exposure and delivery of that choice to its owner.
The existing host handles the model/tool loop and conversation recovery;
persistent numerical execution remains with C. The core does not prescribe an
analytical-to-numerical sequence or contain model-family search strategies.
The shared reconstruction direction uses DSH through an adapter that calls this
core's public interfaces. Lattice research state and decisions keep their own
scientific meanings independently of DSH messages or sessions. Adapter changes
and new scientific methods should ordinarily remain local to their respective
owners; no universal Worker context is introduced between them.

Each public operation has one owner and states its scientific inputs, result
and side effects. An operation consumes explicit values or selected resource
references, not another component's mutable state, private helpers or directory
layout. Numerical work and model transport keep their own execution state;
the research core consumes their public outcomes. Shared mathematical
representations are useful dependencies, not a reason to pass a universal
context object through every operation.

The boundaries are concrete: theory delivers complete category data and its
scoped evidence; analytical operations return calculations with their premises;
numerical research receives the physical model, selected question and permitted
history, then supplies its own evidence; the model adapter translates between
the provider and the selected research interface. Each owner can change its
implementation without changing those scientific meanings. Changes to an
operation's actual meaning require an explicit consumer change, not an implicit
dependency on its producer's internals.

Reusable scientific operations must be callable in a focused test without
starting an agent or recreating an entire research run. Dependency boundaries
follow real responsibilities. Choose a direct function or data contract for
its fit to the resulting whole path; evaluate existing and replacement forms
on the same basis. Do not introduce a wrapper layer, common schema or
dependency-injection framework merely to make an interface look uniform.

Model transport and configuration stay outside scientific records and control
logic. Continue using the qualified shared DSH launcher and runtime for the
selected full-chain cutovers, while keeping their adapter outside scientific
operations and products. Apply the joint
[host-reuse decision](fullchain-p1r-replacement-plan.md#replaceable-research-hosts-across-all-domains)
before proposing a replacement; no new runtime or universal host interface is
required. Replacing the base model must not require rewriting the physical
contract, research records or mathematical kernels merely because the provider
changes. Qualify affected behavior and actual consumer cutover.

Validate inputs and results at their owning boundary, then pass checked values
within the operation. Preserve fresh evidence checks at independent reads and
recovery, mathematical premises, physical definitions and role isolation.
Avoid mandatory per-idea workflows, repeated defensive checks and speculative
fallback layers. Acceptance concerns the complete research path and useful
method extension, not the number of tools or layers.

The [replacement map and controls](fullchain-p1r-replacement-plan.md#lattice-proposer-replacement)
belong to the joint implementation plan, including when to refine the design
and update operating guidance. Existing scientific operations and research
evidence survive the cutover; replaced control paths and their exclusive
instructions retire after their actual consumers are qualified. The development
tasks do not add runtime forms or a prescribed sequence for scientific inquiry.

### Selected scientific boundaries

The following boundary decision is derived from three actual uses: checking an
analytical construction without a Hamiltonian, revising a physical candidate
after feedback, and applying a retained program to new inputs. It defines
scientific responsibilities before selecting successor code. It is not a new
common object hierarchy, serialization format or mandatory sequence of tools.
The [joint plan](fullchain-p1r-replacement-plan.md#lattice-proposer-replacement)
owns implementation and receiving order. The
[selected-check unit](../reports/lattice-selected-check-boundary-2026-10-04.md)
replaces claim/check reading and analytical feedback; the audited candidate,
parameter-feedback and whole-run history couplings remain open.

Concurrent theory and numerical reconstruction follows the joint
[public-boundary decision](fullchain-p1r-replacement-plan.md#public-boundaries-during-concurrent-reconstruction).
The next candidate reader can proceed independently; category intake and
numerical feedback require coherent producer/consumer receiving. Their old
task, study and execution envelopes do not define the lattice research core.

| Scientific use | Necessary input | Output and responsibility | Context that is not a prerequisite |
| --- | --- | --- | --- |
| Read or develop a finding | The stated question/claim, premises, conventions and selected supporting material | Lattice research retains a derivation, conditional result, counterexample or unresolved question, with its actual evidence scope | A Hamiltonian, a versioned principle lifecycle, every earlier research record or an active agent |
| Define and read a candidate | The mechanical model and source formulation; parameters, conventions and applicability needed to interpret them; explicit scientific references used by its claims | Lattice owns the proposed construction and its model/source relationship. Target association is a separate scientific hypothesis, not part of the physical model contract | Worker ledger, stage aliases, invocation status, the entire task manifest or unrelated earlier notes |
| Run a research calculation | Exact program/operation, explicit inputs and output selection; separate authorized execution limits | The operation returns actual results or operational nonresults. Retention records code/input correspondence, output and limitations; successful execution grants no verification authority | Whole Session, candidate identity for unrelated mathematics, orientation or a method-registry entry |
| Request an independent check | Exact scientific subject, the proposition/question to check, relevant assumptions/conventions and explicitly permitted supporting material | The checker returns its own scoped report with subject and evidence bindings. It does not choose the next candidate or certify a phase from tool success | A newly manufactured principle, the proposer's whole conversation or a second lattice research controller |
| Study a physical candidate | Mechanically defined physical model/family, physical question, allowed parameter domain when relevant, and permitted numerical history/general references | Numerical research chooses actual calculations and returns their instantiated physical subjects, observations and empirical assessment | Target category/predictions in the default blind role, construction history, orientation or proposer-selected solver settings |
| Compare and act on feedback | Original empirical evidence, explicit target/conditional predictions for the separate comparison, and the selected research question | Comparison records agreement, disagreement and unresolved scope. Lattice research decides what to investigate, revise, retain or stop | A positive target match, unique category classification or automatic entry into another research loop |

Each row uses the relevant existing scientific representation where it fits.
For example, the physical interpreter can consume a model directly, and a
calculation can use explicit code and files. Publishing a candidate is a separate
operation from interpreting its model. A shared `Product`, `Context`, evidence
graph, uniform status envelope or registration service is not needed.

#### Analytical subject to independent feedback

The [retained algebra inquiry](../reports/lattice-decision-cutover-2026-10-03.md#real-agent-analytical-qualification)
provides a concrete case: its subject is an
explicit multiplication, and its check needs the stated F/R conventions, unit
normalization, Gram forms and complete relevant multiplicity channels. A check
can reference that note and its needed mathematical data directly. Its scientific
subject is not the surrounding `construction_principle` record with a task hash,
predecessor, research decision and feedback lifecycle.

The same boundary accepts a Hamiltonian/source conformance question or a
representation-change argument. This does not make their checks interchangeable:
the question and evidence determine the proposition, and each method must
support it. Return the original scoped result to lattice research; the lattice
proposer may then revise, investigate another question or conclude without
creating an artificial new version of an unchanged claim. Missing required
mathematical data yield an explicit nonresult, never a weakened or sampled check.

Independent role context and independent mathematical assurance remain different
claims. Generated checking code and its controls stay available as research
products; a successful report does not install that code as a trusted verifier.
An optional analytical nonresult does not exclude a well-defined numerical
candidate. A demonstrated definition or source-conformance defect does require
correction before studying that declared candidate.

#### Candidate and parameter feedback

Keep the construction hypothesis, H(lambda) and actual finite calculations
distinct. Lambda may have several components. Lattice research supplies the
family and scientifically motivated domains/questions; numerical research
selects actual parameter points, sizes, methods and accuracy under its authorized
scope. It must return the actual instantiated Hamiltonian and parameters. A
point in an unchanged declared family does not require a new proposal envelope
merely to obtain another numerical result. A change to the family, terms or
applicability is a new construction choice with an explicit relationship to
the prior one.

The [coefficient-3 to coefficient-5 regression](../reports/lattice-physical-decision-research-2026-10-03.md#capability-defect-found-during-the-work)
illustrates the necessary
subject binding: a question selected for the latter model must accompany that
model, and its result must not be attributed to the former. Reuse is governed
by physical identity and the numerical operation's requirements, not proposal
ordinal or identical prose. A source-only revision may require another
conformance check without changing the Hamiltonian; old numerical evidence stays
on its original physical subject.

Numerical feedback and target comparison remain separate products. Evidence for
another phase stays usable when the intended target is unsupported. Unresolved
classification, current execution capacity and unavailable optional methods
do not become scientific rejection. A continuation should identify what new
evidence or method could change the assessment; the workflow must not repeat an
unchanged failed request automatically or impose a universal search quota.

#### Method reuse and scientific products

A reusable method consists of its source, stated inputs/outputs, necessary
dependencies, applicability and retained evidence about its behavior. A new
inquiry can select that material and execute it on new explicit inputs, without
importing its original campaign or registering it as a framework tool. Record
each actual execution separately; a source revision does not rewrite previous
outputs or inherit their scientific qualification. Failed experiments remain
available to explain limitations and guide subsequent method development.

Use ordinary files and existing appropriate value representations. A candidate
reader needs its model/source and their declared scientific dependencies; a
calculation reader needs its selected code/input/output correspondence. Neither
needs unrelated research merely because it occurred earlier. Bind each product's
actual scientific dependencies when it is retained instead of attaching the
entire prior ledger and trying to trim it later. Research context may reference
more material for retrieval without making all of it a prerequisite to every
product. This distinction does not authorize ignoring a dependency already
declared by an original product.

Original scientific evidence and invocation recovery have different lifetimes.
The provider adapter owns transcript, delivery and attempt recovery; numerical
execution owns pending compute state. They refer to scientific products and
cannot become required inputs of ordinary scientific readers. A fresh inquiry
selects products; it need not revive the producing invocation. Portable export
copies selected required data deliberately and validates their bindings. Existing
historical archives are read through their valid producing path or a scoped
checked conversion, with originals preserved; they do not set the new product's
format or force permanent compatibility branches.

#### Research control and implementation selection

One lattice research owner chooses the next scientific work. Investigating,
checking, studying and concluding are semantic choices, not a requirement to
preserve the current `decide` signature or build a four-state machine. Operations
return results; they do not create another lattice research loop. Transport
delivers the selected work and its result, preserving exact subjects and durable
delivery across interruption. A full-chain agent is not required by this boundary.

Retain the mechanical interpreter, exact arithmetic, finite operator kernels and
confined execution where their actual inputs/dependencies fit. Extract reference
resolution and retention from Session-bound calls. Replace the mandatory
principle check selection, whole-run product ownership and nested routing
responsibilities rather than wrapping them as the successor. The existing
provisional cutover can supply tested semantics and implementation pieces; its
package names and public signatures have no priority over this decision.

The first implementation unit is selected scientific material -> independent
check -> original report -> lattice research feedback. Exercise both an
analytical subject without a model and a model/source conformance subject through
that boundary. Include direct product reading and method reuse needed by those
uses, without building a general storage platform. Numerical solving is not
needed to qualify this first boundary; candidate/parameter feedback and actual
numerical-owner receiving follow separately. Task orientations are added to the
common research entry after its boundary works. This selects an implementation
scope, not a claim that it has already been implemented or accepted.

## Existing foundations and the missing capability

The [realization design](realization-protocol.md) owns scientific requirements,
construction routes, mechanisms and evidence. The
[theory/realization contracts](../THEORY_AND_REALIZATION_CONTRACTS.md#8-lattice-construction-backend-contract)
already distinguish proposal, assembly, finite instantiation, implementation
conformance and numerical assessment. The
[early-design audit](../reports/early-realization-design-preservation-audit-2026-09-04.md)
preserves direct proposals, new families, hybridization, optional effective
theories, few-body simplification and feedback. Historical compulsory mechanisms,
stable-region entry requirements, fixed search quotas and universal measurement
ladders are not reinstated.

| Existing component | What can be reused | What remains open |
| --- | --- | --- |
| [Category input](category-proposal-input.md) | Public retained reader, complete qualified scalar/matrix N/F or N/F/R, source parameters, bases, conventions and provenance | Further physical interpretations and useful construction context at their separately qualified scopes; missing optional diagnostics do not prevent proposal research |
| [`prepare_proposal`](../../prototype/autotqft/realization/proposal.py) | Bind supplied source, model, assembly notes and optional category/construction declarations | Generate a candidate, normalize it and independently check source fidelity |
| [Lattice v2](lattice-model-v2-release.md) | Mechanical model definition, interpretation, local action and readable view | Proposal-side physical checks and the selected numerical adapter |
| [Physical numerical input](numerical-input.md) | Transport v2 definitions; separate ED/native MPS tools, persistent execution, retained states and frozen analysis | Additional methods and physical domains justified by actual research needs |
| [Numerical studies and feedback](first-round-numerical-protocol.md) | Qualified finite spectral and retained-state measurements, same-model history, separate comparison and lattice feedback | Broader autonomous research reliability, useful size scaling and applicable topological evidence beyond the qualified controls |
| [DSH integration](../../integrations/dsh/README.md) | Actual LLM authoring, arXiv retrieval, confined proposal diagnostics, distinct numerical/comparison roles and recorded feedback | Additional sources and scientific tools selected from actual research gaps; OS/CPU portability is outside current scope |

## Research input

Prepare a readable research brief linked to existing exact artifacts. It must
make the following information available without inventing unavailable data:

- **Target:** complete qualified scalar/matrix N/F or N/F/R with gauge, basis
  and exact-coefficient conventions; supplied unitary/ribbon or spin structures;
  orientation, dimension and permitted
  equivalences. Distinguish verified category data from its physical
  interpretation and state unresolved prerequisites. Complete N/F supplies
  neither braiding nor an identification of the constructed bulk with that input.
- **Useful construction information:** groups, cocycles, representation labels,
  gradings, known presentation relations, center/condensation/stacking witnesses
  and available realization seeds. Preserve multiple lineages. They are optional
  guidance with their own evidence, not an imposed microscopic symmetry.
- **Predictions and competitors:** only the quantities justified by the selected
  interpretation, their measurement prerequisites and known ambiguities. Category
  data alone does not specify a microscopic gap scale or an entire dynamical
  response curve.
- **Physical constraints:** distinguish task requirements from preferences and
  free choices. Specify the conventional boson/fermion/qudit tensor-product class;
  let a selected task constrain local dimensions, interaction order/range,
  geometry or platform only when scientifically intended. Repeated geometry
  imposes no Hamiltonian translation symmetry. Nonuniform, disordered and extra
  long-range couplings remain available under the model contract.
- **Existing evidence:** source literature, models, attempted changes, actual
  numerical observations, unresolved questions and implementation capabilities.
  Capability gaps affect planning, not physical validity.

Use summaries and indexed retrieval to make large inputs usable, while keeping
the complete exact data accessible through public boundaries. This is a context
quality measure, not a token-saving reason to discard F/R or construction data.
Do not wait for every optional theory property before exploratory proposal.
Missing a premise required by one claimed construction remains explicit.

Availability does not imply heuristic relevance. The lattice proposer chooses
which optional construction resources to inspect and use; it need not invent a
physical interpretation for each field or use every supplied lineage. Unknown
uses remain discoverable. Assess usefulness from concrete construction work and
checked transfer, not resource-read counts or a required relevance score.

### Storage ownership and task preparation

#### Implemented ownership boundary

The retained category archive owns its exact proof. A prepared lattice task
owns a complete, checked category view and the explicitly supplied research
resources. A proposal revision owns its physical model, source formula and
reasoning, and binds `inputs/category.json` through `category_resource` instead
of embedding that complete category again. The binding includes the resource
name, SHA-256 and byte count. The candidate record also binds the complete
proposal through `proposal_binding`; the proposal's `research_context` names
standing category/interpretation/policy information and selected feedback
materials. These references preserve original bytes without making the task
manifest or unrelated research history product dependencies.

`lattice.products.read_selection` reads an original candidate-record reference
and its payloads through a caller-supplied resource reader.
`study_handoff.selected_proposal` separately joins that product to its complete
category proof and physical-only numerical input. Discovery by run/revision may
read the original ledger once; subsequent feedback and workflow joins carry the
selected reference. Full invocation inspection/recovery retains its own ledger
and complete-resource checks. Earlier records without an independent proposal
binding use their actual archive reader; no successor record is fabricated.
Reading an earlier embedded target checks its recorded value without rewriting
the original proposal. Operator thread identity still uses original category
input bytes; it is not a mathematical equivalence claim.

Counterexamples and original reports used to revise a candidate remain
available as explicitly bound context. They do not certify the successor.
Choosing an independent candidate does not implicitly select its producing
research history. An explicitly selected ongoing research session can retain
that history for continuation; numerical inputs still exclude this target-aware
context. Independent product reuse and session continuation are distinct calls.

Task preparation composes input values before writing its final snapshot.
`construction_inputs`, `candidate_inputs` and `feedback_inputs` use the
existing scientific readers and return the same `(kind, bytes)` resources that
`freeze_task` already accepts. Feedback does not require an intermediate
`feedback-base` directory. Registering several completed research runs likewise
validates and combines all selected inputs before publishing one task.
Restoring a completed step checks the fresh output against its declared source
owners and existing role outputs before any write or role launch. Read-only
input composition does not replace this caller-owned placement check.

Construction imports give historical material its existing content-derived
`history-<sha256>.<representation>` name. Equal historical payloads reuse that
name; a different payload cannot replace it. Current task inputs retain their
own names even when their bytes equal a historical payload. A later round may
replace its brief, target or routing guide without changing historical bindings.
This boundary needs no list of mutable filenames. Original record bytes,
version links, failed attempts and required checks remain available. Historical
indices whose feedback changes keep their earlier bytes separately. Program
recall exposes each recorded attempt once despite matching current input bytes.
No research result is dropped or ranked to reduce storage.

The isolated reconstruction now retains new material outside the invocation and
uses selected original files across task preparation, role reads, method inputs,
independent checking and feedback. `lattice.materials` owns local file selection;
scientific operations still consume ordinary bytes and the existing readers
still determine the necessary proof/product closure. Local locators do not
appear in model-visible task manifests or change the lattice/category contracts.
Each later independent read checks required originals; a call-local byte view
is not permission to accept missing or changed evidence. Explicit export owns
independent copying. See the [operating interface](../INSTALL_AND_OPERATE.md#lattice-research-storage-layout).

The [earlier pilot audit](../reports/lattice-storage-ownership-audit-2026-10-04.md)
remains evidence of the previous defect. Its original products are unchanged.
The replacement is qualified on selected-material reuse and current consumers;
newly authored byte inputs are frozen, not searched globally for equal content.
Separate initial category ingresses do not imply a global deduplicated category
store. Numerical state ownership remains with its unreceived reconstruction.

#### Selected reconstruction storage boundary

Use the existing external data root and ordinary files. The
[operating layout](../INSTALL_AND_OPERATE.md#lattice-research-storage-layout)
separates durable scientific material from invocation state, writable research
space and disposable execution staging. Directory names are a local arrangement,
not new scientific identifiers or a shared theory/numerical storage protocol.

| Material | Owner and lifetime | Ordinary use by another inquiry |
| --- | --- | --- |
| Framework source and qualified runtime | One recoverable source revision/environment, shared read-only where suitable | Record the producing revision and selected dependencies; do not copy the repository or runtime into every agent invocation. |
| Original category data and proof; numerical states and measurements | Their respective scientific owner | Resolve selected public products and preserve their scientific scope. Lattice storage does not copy whole archives or adopt either owner's internal layout. |
| Acquired references, derivations and reusable program versions | A durable original material/product location | Read the selected immutable version. A revised program or source creates new material; a new citation to unchanged material does not. Record source provenance separately from content identity. |
| Candidate model/formula, parameter choice or family, assumptions, calculations, findings and decisions | Lattice scientific products | Read the exact selected product and its necessary dependencies. Keep definition checks, author claims, independent checks, target comparison and numerical evidence distinguishable. |
| Drafts and an agent's working files | One writable inquiry workspace | Freeze the actual selected version when it becomes an execution input or retained product. An immutable product never points at a mutable draft or routing guide. |
| Transcript, images, delivery and invocation recovery | Host adapter | Retain what its qualified resume path needs; scientific product reads do not require these files. A fresh inquiry selects products rather than restoring the old session. |
| Private execution inputs and temporary outputs | The particular calculation/check execution | Materialize only the selected inputs where confinement requires it. Retain new outputs and exact input/source references, then end the temporary copy's lifetime. |

Each retained local payload has one durable owner by default. References use
the existing exact-byte bindings and an owner-scoped resource resolved by the
caller. The role adapter grants only the selected resources, not arbitrary
filesystem access. Domain operations consume scientific values or a supplied
reader; they do not know provider homes, producer worktrees, numerical job
directories or machine-local absolute paths. Local placement belongs in local
configuration. No object-store service, common product database, global garbage
collector, universal manifest or persistent validity cache is required.

Ordinary task/check/feedback preparation records selections and new small task
material. It must not turn every referenced proof, derivation, PDF or prior
program into another permanent payload. Calculation records bind the actual
input version: already immutable input is referenced; selected mutable input is
frozen once. Reusing code keeps distinct execution records and outputs, including
failures, without copying unchanged code and input bytes at every layer. Hashes
bind bytes; they do not establish mathematical equivalence, novelty or a claim's
validity. A model used under another target retains the original model and adds
the new scoped association rather than changing its earlier conclusions.

A small candidate/finding catalogue may index subject, parameter point, original
product references and scoped conclusions for humans and agents. It is a view of
the owning records, not a second authority, transcript dump or copy of the
evidence. Negative results, useful failures, incomplete conclusions and evidence
for a different phase remain retrievable; storage organization is not a
target-success or novelty filter. Do not add a catalogue service before a
concrete retrieval need warrants it.

Portable export is a separate explicit operation. It selects and validates the
necessary dependency closure, copies it into an independent destination and
checks the receiving reader. It does not mutate original evidence. Ordinary
local continuation is not an implicit portable export. Private execution
copies remain independent; shared writable hardlinks are not an ownership fix.
Copy-on-write support is optional and cannot substitute for the lifetime rule.

Create products in durable storage from the outset, or complete a checked
transfer before retiring their producer workspace. Required evidence cannot
remain solely in disposable work storage. An original owner remains until its
consumers no longer depend on it or a qualified independent copy serves them.
Deleting a transcript must not break ordinary product reads; deleting an actual
required proof must still be detected. No cleanup follows solely from duplicate
hashes, age, a completed session or a failed scientific hypothesis. Historical
archives retain their valid readers/conversion boundary; do not silently change
their existing dependency obligations.

The isolated material-ownership implementation replaces the task -> run ->
calculation -> check -> feedback materialization path together. The
[joint implementation map](fullchain-p1r-replacement-plan.md#product-operation-and-invocation-ownership)
names each affected caller and the condition for retiring its old responsibility;
the [acceptance controls](fullchain-p1r-replacement-plan.md#implementation-baseline-and-qualified-boundary)
close the complete path on the isolated lattice line. The
[qualification report](../reports/lattice-material-ownership-2026-10-04.md)
records direct candidate/check, original and changed-input method reuse,
hosted recovery, mutable-input isolation and missing-evidence refusal, plus a
completed real-agent method/check/feedback episode on `2c7a41f6`. Repeated
ordinary selections retain one original; explicit independent export has its
separate ownership and receiving check. These controls qualify this material
path, not general construction efficacy or numerical reconstruction. Follow the existing
[work-unit lifecycle](../INSTALL_AND_OPERATE.md#close-completed-work-without-retaining-every-working-copy)
when retiring work, preserving every original still required by a consumer.

Numerical results, ED/MPS states and their selected retention/export remain
owned by the numerical contract. Full-chain comparison and feedback consume
the original results, scientific bindings and stated availability. They do not
create an alternative state lifecycle or treat unavailable remeasurement as
physical rejection. The storage boundary keeps role exposure and scientific
acceptance unchanged.

## The LLM research loop

The lattice proposer is one role in the
[agent boundary design](realization-protocol.md#agent-roles-and-information-boundaries).
It owns microscopic proposal and revision, not numerical study design, program
management or initial data analysis. Those belong to the numerical side,
which receives no target answers by default. Explicitly selected hypothesis
packets may inform a numerical question; their current and historical exposure
is retained separately from the physical model. Expected multiplicity cannot
establish spectral coverage, define a measured manifold or relax accuracy.
A separate comparison agent compares frozen numerical evidence with the target.
The lattice proposer must analyze the original
frozen numerical feedback and the distinct target-aware assessment, then decide
whether to revise, continue or stop the candidate or mechanism. This closes its
proposal loop; it does not replace numerical initial analysis or decide the
validity of the returned evidence. The category proposer has the corresponding
feedback responsibility for completion, exact verification and identity results.
There is no required scientific main agent spanning these contexts; deterministic
code routes checked artifacts between roles.

### Per-round evidence and continuation

The independent comparison freezes a candidate `summary` alongside every scoped
comparison. It names the hypothesis, physical and finite-size scope, the existing
direction/discrimination/robustness/data-adequacy axes, evidence strength with
its basis, reasoning and limitations. These are the
[existing numerical assessment axes](../CORE_MODEL.md#22-outcome-schemes), not
a new acceptance grade. Alternatives and missing evidence remain explicit.
Direction concerns the stated physical hypothesis at its declared scope.
Measurement quality or applicability failures can weaken or remove support;
they do not alone supply contrary physical evidence. Keep those limitations in
evidence strength, robustness and data adequacy. A directional tension needs an
applicable physical prediction and a discrepancy assessed with numerical and
finite-size uncertainties; it is not a vote over diagnostic comparison rows.
The writer validates structure and citations; scientific adequacy still needs
claim-specific review. No pass count, agreement vote or model confidence is
converted into a phase verdict or DB admission. Older frozen assessments lacking
a summary remain readable, with `summary_status=not_recorded`; no new conclusion
is synthesized for them.

The lattice proposer's single `decide` operation records `research`, `check`,
`study` or `stop`, with an explicit reason and original source references. A
study selects the exact candidate record resource; an unchanged candidate needs
no new submission. A changed candidate goes through fresh checks. `check`
selects named immutable `subjects`, a question and additional materials explicitly.
A claim, derivation, code or model/source pair needs no `principle` wrapper.
A `principle` may still record a hypothesis or finding without requesting work.

The first selected-material implementation is described in the
[check-boundary receiving report](../reports/lattice-selected-check-boundary-2026-10-04.md).
`lattice.checks` reads a scoped report and its selected evidence without a Worker
ledger or theory runtime. `lattice.research.read_decision` reads one selected
decision and its explicit material references. These readers validate original
bindings, not scientific adequacy. A generated check still requires separate
qualification. The host discovers committed decisions, isolates check tasks and
delivers original reports; checkpoint restoration remains a host responsibility.

For analytical continuation, selected sources and check materials define the
context carried forward. The role explicitly selects reusable programs, input
files and relevant failures; neither all earlier attempts nor an entire principle
history is imported implicitly. Cited checker outputs retain their calculation's
code, inputs and outcome. Original invocation histories remain available at their
producer. Current report obligations are retired at a subsequent numerical
feedback boundary while their original bytes remain historical evidence.
Candidate intake and numerical/parameter feedback still use their prior owner;
this unit does not certify replacement of that separate boundary.

A stop names `pause`, `abandon_candidate` or `complete_episode`; abandonment
also identifies its candidate. These dispositions do not change independent
evidence or grant phase/admission authority. Research and analytical completion
need no Hamiltonian. Candidate feedback and initial inquiry use this same
operation and shared research allocation. Historical responses and research
records remain readable in their original bytes; only the public read view
normalizes their selected action.

For `study`, optional `decide.numerical_research` records the
next concrete physical uncertainty using the existing question/resources packet.
The driver carries it into the next study; it does not extract instructions
from the target-aware response's prose. Explicitly supplied and recorded
questions must agree. The packet excludes preset target answers and is marked
as selected by a target-aware lattice proposer. Its numerical output remains
useful evidence, with that selection provenance retained rather than described
as an independent blind confirmation. Numerical research chooses parameter
points, sizes, geometries, solver methods and precision.

Candidate checking carries the last explicitly selected numerical question for
the same model and source through a subsequent `continue`. A `revise` question
belongs to its selected successor. Changing either the model or source clears
the previous question unless the lattice proposer explicitly supplies one for
that candidate; the next study then uses its ordinary physical inquiry. A
later question replaces the earlier one. The router reads the original bound
responses rather than deriving intent from check outcomes or free-form reasons.

Here `H(lambda)` can have many independent couplings. The lattice proposer
develops the microscopic family, mechanisms and meaningful parameter regimes;
numerical research investigates them against retained evidence. No mandatory
grid, fixed optimizer or endless parameter scan is implied. Another round
needs a physical question whose answer can change the next research decision.
Repeated inconclusive results can justify changing a mechanism, completing the
current question or pausing it. A supported unexpected or unnamed phase remains
valuable; the original target assessment is retained separately and is never
overwritten by a post hoc alternative. Identification may become a separate
theory question, without a universal inverse-classification prerequisite.

Numerical `pause` records unfinished research without a fabricated analysis
or cancellation of durable jobs. The full-chain result identifies its original
task and latest invocation for the existing continuation interface. A finished
numerical continuation can then join the existing comparison/feedback path.
`latest_episode_sources` and `latest_research_run` identify current research
recovery inputs even when no new numerical round has completed; the historical
`last_completed_round` keeps its original meaning.

For initial candidate generation, `decide(action=study)` selects the exact
submitted candidate record. During feedback it can select the unchanged
predecessor record or a submitted direct successor. The same decision operation
also selects research, named checks and scoped stopping. Other submissions,
including invalid definitions, remain evidence rather than implicit selections.
No decision leaves an explicit selection boundary. Directory order and a
favorable check never choose the candidate.

The bounded [research-loop driver](../../prototype/autotqft/realization/research_loop.py)
also accepts an existing prepared lattice task and an explicitly selected
retained complete category. This preserves supplied physical interpretations,
original references and reviewed construction history without requiring a
category worker run. Its public reader checks the same complete evidence and
the task's target binding; it does not invent missing search accounting.
The worker-run route remains available when original proposal and validation
outcomes are part of the supplied evidence.

The driver starts from a complete reopened episode, or with `initial=True` from an
explicitly selected category source, lattice candidate and independent
check records. An optional proposal brief starts one stage earlier: the existing
category handoff prepares the selected target, the lattice proposer generates
and explicitly selects an action. `run_lattice_research` consumes initial,
check-feedback and numerical-feedback decisions through one loop. It launches
selected research/check contexts and returns a selected checked candidate for
numerical study. No check callback interprets the next decision or enters a
second controller. Its check allocation permits changed candidates to receive
fresh evidence, including after numerical feedback. The same history importer carries construction research and original
failures forward. Only the model, formula and normative physical contract reach
the check role; the router supplies no target category or desired outcome.
Formula text may itself contain target claims and remains untrusted input;
this is not an exposure-free control.

When selecting study, the loop reuses independently supplied checks that the
lattice proposer cites from its current feedback, if they bind the selected
model and source bytes. Subject names are labels; additional subjects and every
row's original scope remain intact. It does not repeat a check just because the
earlier request was a named-material research check. Authored report lookalikes
are not independent feedback, and a changed model or source cannot borrow the
earlier check. Reuse does not assert coverage of all physical requirements or
turn an unresolved mechanism into a positive result.

Generated reports retain `qualification=required_separately`, checker source,
calculation artifacts and scoped nonresults. Their reader checks original task,
subject and evidence bytes, not mathematical reliability. Check feedback exposes
the original code, calculation inputs/outputs and report through a resource map,
so the lattice proposer can inspect actual counterexamples and nonresults.
The mapped programs remain data; their presence installs no tool. They can inform
exploratory revision and numerical investigation, but never establish trusted
conformance, a physical phase or DB admission. Qualified checker adoption still
requires separate evidence. `prepare_initial_task` checks original joins and refuses
reported definition/source defects before creating physical numerical input
with separate research hypotheses. Unsupported checks retain their stated limits; this does not qualify a
generated checker. The first study becomes round zero only after numerical,
comparison and feedback outputs reopen. The explicit additional-round
allocation applies after that first episode; zero permits the requested initial
study but no further round. No prior blind history is invented for it.
The driver calls existing task preparers, launches each role in a fresh
context and reopens the actual frozen output before advancing. It carries
earlier lattice research through the existing construction-history importer;
same-model numerical history preserves each study's original input exposure. The operator
supplies numerical policy independently of target-aware feedback. The driver
does not choose sizes, methods, fits or measured outcomes.

| Condition | Action |
| --- | --- |
| `continue` with allocation remaining | Launch the next numerical study with eligible history, then separate comparison and lattice proposer feedback; no automatic target disclosure. |
| `revise` with an explicitly selected successor and check routing enabled | Run its independent-context check and lattice proposer feedback. Further selected revisions repeat within the check allocation. |
| `revise` without a selected successor, or with check routing disabled and no supplied successor checks | Return the revision/check boundary. Never choose among submitted revisions or qualify a generated checker automatically. |
| Explicit checked successor | Use the existing predecessor/check join; a changed physical model starts fresh numerical history. |
| Failed definition or source conformance | Return the existing repair requirement; an optional mechanism failure alone does not veto a numerical study. |
| `stop` | Retain the stop kind, reason and independent candidate summary; create no new task. |
| Additional-round allocation exhausted | Return `round_limit_reached`, preserving research intent and all uncertainty. This is not convergence. |
| Check/feedback allocation exhausted | Return `check_round_limit_reached`, retaining the selected untested revision and every preceding check. This is not rejection. |
| Interrupted/failed launch or incomplete artifact | Return `stage_incomplete` with the pending stage and last completed round; do not retry or cancel numerical jobs. |
| Explicitly supplied completed study | Reopen the frozen result against all prepared numerical inputs before launching comparison; reject incomplete or mismatched substitutes, and the predecessor of a continuation. |

Each completed round records the exact source locations, candidate summary and
research response. Stage requests and outputs remain inspectable after an
incomplete initial study, which has no completed round or candidate assessment.
Its `initial-request.json` preserves the requested selectors and policy before
preparation, including when no task could be created.
Candidate selection belongs to the lattice proposer's explicit frozen response
or the caller's explicit selector. Independent checker qualification remains
external to automatic routing. A successful process exit
without frozen scientific artifacts
does not advance the loop. Continuation after an incomplete stage requires
inspection through the existing public readers and a fresh explicit launch;
this driver does not restart unfinished computations. Numerical job lifetime
remains with C's compute-side backend. A new scientific target, checker
qualification and scientific DB admission remain separate boundaries. The check
and numerical round limits are operational allocations, not evidence grades.
An invocation may finish with research but no submitted candidate. This is not
an unrestricted autonomous research controller.

### Agent-selected research before model selection

The framework supplies durable research, tools and independent feedback. The
lattice proposer owns the scientific questions, method choices and changes of
direction. A research allocation is not a sequence of operator-written physics
briefs. Keep the supplied goal and category fixed while the lattice proposer
decides what to investigate from its accumulated evidence. Notes and retained
programs are useful outcomes without a model or a formal construction principle.
Normal entry accepts a separate supplied interpretation or a selected built-in
profile. An unavailable profile remains a bound nonprediction record and does
not prevent research on the verified category. Supplied predictions must bind
that exact retained result and presentation, with their checks and physical
scope; qualification still belongs to their producer. Complete N/F or N/F/R and
construction coordinates remain distinct from these physical predictions.
The public scalar/matrix data view exposes ordered fusion outputs and complete
F/R blocks in their recorded bases, including zeros and implicit unit identities,
without redoing exact verification or decoding algebraic roots. Missing R in an
N/F input remains unavailable. Recorded cyclic label coordinates are checked
against all N products; they impose no
microscopic symmetry and establish no F/R action or grading.

`decide` delivers the next action in initial inquiry and after either check or
numerical feedback. `research` carries the intended inquiry and recorded sources
to a fresh research context. `check` supplies explicit questions and materials.
`study` selects one candidate by its exact record resource. `stop` records its
scope. The successful tool call ends the agent turn; no additional model reply
is required to deliver the committed choice. A live direct caller can revise a
choice before ending its invocation; each immutable record is preserved, and
the checkpoint selects the latest decision explicitly.

The driver does not invent a question, result, principle or check. Original
completed studies remain unchanged. A guide from an earlier stage is historical
data, not a new unanswered obligation. Returned original checks must be cited;
a new principle version is only needed when its scientific contents change.

Original UTF-8 source materials, including HTML and TeX, can be selected directly.
The existing task namespace carries them as `.txt` with unchanged bytes; the
material index preserves their original resource identifiers and bindings.
This does not extract, render or execute the source. Binary sources still need
a retained text extraction. The writer and research router share this naming
rule, so a valid request cannot later fail only because of the original suffix.

`research_loop.run_lattice_research` reuses the separate check role and
selected-material task writer. An explicit continuation needs no check. Requested
checks send their named subjects, questions and selected materials to fresh
contexts; no principle record is required. It forwards no whole target or history implicitly. The checks return
the existing scoped outcomes; original inputs, checker code, calculations,
reports and failures remain readable in fresh lattice feedback. Generated
checks still require independent scientific qualification.

A candidate can remain available across analytical feedback before conformance
checking. Its continuation input retains the original model, formula and product
with no invented check evidence. An unchanged candidate needs no resubmission.
An invalid submission remains checkable research material; only a mechanically
valid candidate can enter a numerical study. Questions and check reports keep
their original model/source subject when the selected candidate changes.

The check role shares exact JSON-value navigation with the lattice proposer
through `read(json_path=[...])`. It can run an immutable code resource with new
explicit inputs using `calculate`; original programs and failures stay retained.
These tools provide evidence access and confined method reuse. They do not
qualify inherited code or make its execution an independent source oracle.

New lattice tasks include the existing shared `backends/exact_algebraic.py`
as `exact-algebraic.txt`, an optional source reference. The researcher can pass
those bytes to the ordinary confined calculation, load them with `runpy`, and
use exact literal decoding, serialization, common fields and zero-status
queries. No repository import, new execution privilege, tool registry or
category-specific arithmetic is added. The task and calculation retain the
selected source; history and explicit check requests carry it like any other
research dependency. Reuse does not substitute today's helper or require an
old task to acquire it. Arithmetic nonresults remain nonresults. A shared
codec is not an independent checker, a phase verdict or an exact-solvability
requirement; the researcher still chooses the mathematical and physical work.

The check role's `action` tool can select product states and compute complete
exact Hamiltonian columns through the same confined physical interpreter used
by the lattice proposer. The original source closure, input states and all
destinations remain in its calculation records. This permits fresh tests without
depending on the lattice proposer's selected columns or reimplementing the
contract interpreter. An independent source derivation is still needed for
source conformance, and shared-interpreter replay does not qualify that
interpreter or establish algorithmic independence.

The current feedback guide binds the requested subjects and reports, gives
their actual read identifiers, exposes the lattice proposer's continuation
decision when present, and states the remaining research allocation.
The lattice proposer retains a principle response to each requested subject,
including failed, unsupported and unresolved checks. Earlier feedback remains
history. A changed principle can request another check; its predecessor's
result never becomes evidence for the changed claim. Missing responses and
incomplete stages remain explicit operational nonresults. A completed research
round establishes neither an all-size theorem nor a microscopic phase.

The full-chain driver's optional `max_research_rounds` enables this path during
initial candidate generation. An explicit model response selects the existing
candidate route instead; pending optional construction questions remain
recorded and do not acquire numerical gate authority. Candidate/source checks,
numerical study design, target comparison and numerical feedback keep their existing
owners. With no model selected, the episode may end in research only, or pause
at an exhausted check allocation. This allocation is separate from model-check
and numerical rounds and is not a scientific adequacy threshold.

### Construction research choices

The lattice proposer is a tool-using research process, not a fixed template selector.
It can retrieve sources, compare mechanisms, perform symbolic calculations and
small experiments, write Hamiltonians, inspect feedback and revise its approach.
`calculate` accepts immutable program identifiers as well as drafts, with new
explicit inputs on each invocation. This permits direct reuse and further
experiments without retyping or installing the program. Every invocation keeps
its exact code, inputs, outputs and failures in the existing confined research
store. Usefulness on new questions needs evidence; retention, execution and
reuse alone do not qualify a method or confer independent-check authority.
Prioritize scientific capability and sufficient reasoning depth over token
economy. Record model/tool configuration and usage for reproducibility; do not
inherit the category pilot's four-slot budget or method-allocation ratio.
Numerical work follows the numerical side's cost-staged contract. The proposer
may recommend candidate priorities or further evaluation after frozen feedback.
The numerical side owns the actual study plan and resource estimates under its
authorized policy; the [continuation boundary](realization-protocol.md#agent-roles-and-information-boundaries)
governs any request for more evidence.

```mermaid
flowchart LR
  I[Verified inputs and research brief] --> P[Lattice proposer research]
  P --> H[Explicit formula and lattice v2 model]
  H --> C[Definition, physical and conformance checks]
  C --> N[Numerical planning and computation]
  I -. explicit research inputs .-> N
  P -. optional selected hypothesis input .-> N
  N --> B[Frozen numerical analysis and evidence]
  B --> A[Separate hypothesis comparison]
  B -. frozen numerical feedback .-> P
  I --> A
  C --> P
  A --> P
  P -. optional argument .-> M[Mechanism and effective-model analysis]
  M --> C
  A --> M
```

These are scientific responsibilities with required information isolation,
not one LLM session or one new registered schema per box. Formula-first
normalization, structured-first construction,
and mechanism-led derivation may all reach the same physical model. There is
no rule that anyons must map one-to-one to microscopic cluster operators.
Direct interacting proposals need no quantum-double witness.

Useful research operations include changing local degrees of freedom, deriving
or simplifying interactions, combining mechanisms, studying an anchor away from
its exact limit, and proposing a new family. A new group parameter within a
known construction is recorded as such. Search need not remain inside a known
ansatz, and no fixed proportion of proposals is prescribed for each operation.

An optional mechanism companion identifies its actual predicted output, map to
the target, assumptions, scales and unresolved steps. For a strong-coupling or
parton argument, expose projection, auxiliary versus physical degrees of freedom,
generated terms and the domain where the argument is meant to apply. Check
applicable algebra and selected effective-model comparisons separately. Exact
subclaims, controlled approximations and conjectures keep different grades.
Failure of an approximation can invalidate that argument without refuting the
Hamiltonian's phase.

Optional operator tools answer a question selected by the researcher. The
`action` verb evaluates selected product kets using the existing v2 interpreter,
including graded signs and unrestricted local occupation states. It retains
complete sparse columns, without projection onto the input kets or a numerical
cutoff. Product states can be supplied inline or through a JSON draft/registered
resource, including a calculation output. The same array checks apply, and saved
state bytes are retained without retyping or reserialization. The source closure, exact input and result are retained through the
existing confined diagnostic writer. Its finite call allocation limits cost,
not eligible Hamiltonians. This is a physical-definition operation; scientific
source checks and numerical studies keep their separate owners. Prefer it to
writing another interpreter when the question only needs the existing action.
The
[finite algebra interface](examples/operator-algebra-research-guide.md) accepts
explicit local matrices, graded tensor embeddings and exact relations; its
linear operation can solve for a charge at fixed H, interactions at fixed Q,
or another supplied operator equality. It returns the complete answer within
the declared finite span, not a classification of all symmetries. The kernel
is separate from the proposer and has no target-category input.

State whether the question concerns the whole Hamiltonian, an individual
summand, a finite patch, or a chosen effective expression. Charge conservation
can involve cancellation between summands. Local CAR/CCR or JW consistency,
conservation laws, commuting-projector structure and integrability are different
properties. A failed optional commutator corrects that exact claim; it does not
establish absence of a topological phase. Conversely, a conserved operator does
not establish integrability or topology. Approximate conservation and phase
stability need their own applicable arguments or evidence. An exact tool checks
the supplied transcription, not the validity of a perturbative reduction that
produced it.

Neither exact solvability nor its absence earns preference by itself. Preserve
exact anchors, deformations and uncertain interacting candidates, with concrete
reasons for choices. Do not require every proposer to call the algebra tools,
find an extra symmetry, minimize commutators or achieve a passed-check count.
The declared physical requirements still need their separate checks. An
unsupported query or an exhausted operation budget remains a nonresult.

Critique should seek a concrete inconsistency, missing interaction, competing
phase or informative counter-test. A separate model/context can supply useful
criticism when a task warrants it; a fixed agent hierarchy and model voting are
not required. Agreement among LLMs supplies no independent mathematical or
numerical evidence. Keep proposer critique within the proposal role and retain
actionable criticisms and responses. Never fork a target-aware research context
into the numerical role or treat persuasive prose as acceptance.

## Reviewable output and separate checks

Use the existing proposal/assembly responsibilities, starting with a few files
and references rather than a new universal schema. One reviewable candidate
contains its source formula and definitions, the authoritative lattice v2 file,
the generated readable view, assembly choices, target and source bindings,
optional mechanism analysis, and explicit physical parameters and extension
rules needed to instantiate the model. The numerical side produces the study
request; target discriminators stay on the target-aware side.
Record changes to a predecessor and what feedback motivated them. Several
mechanisms or targets may relate to the same Hamiltonian; a model family may
contain different phases at different parameters.

A prior proof of the target phase is not required to submit a reasoned candidate
for independent checks and numerical investigation. Unresolved correspondence
belongs in the candidate's assumptions and proposed interpretation. The lattice
proposer may also decline a route for a concrete reason; a scoped non-submission
does not refute the Hamiltonian or become a universal eligibility rule.

| Question | Check and authority boundary |
| --- | --- |
| Is there a mechanically defined operator? | Existing lattice interpretation checks geometry, local spaces/operators, ordered supports, coefficients and boundary semantics. Names and prose supply no hidden operator meaning. |
| Does it express the proposed formula? | Review the actual sums, multiplicities, Hermitian conjugates, normalization, units and fermion ordering/JW conventions; compare independently obtained finite actions when available. Re-rendering the same JSON checks readability, not independent source fidelity. |
| Does it meet the selected physical requirements? | Separate checks for Hermiticity, claimed conserved quantities, imposed locality and relevant sector/cutoff or stability conditions. State checked domains; these are not new mandatory fields or proofs in the lattice contract. |
| Does the mechanism hold? | Check its mathematical subclaims and approximation assumptions; compare physical/effective models where informative. An asserted IR action alone supplies no microscopic realization evidence. |
| Is the numerical result trustworthy? | A qualified consumer checks compilation, basis/scalar conversion, coverage, residuals and other method-specific quality. LLM-written scratch code is a proposal or diagnostic until the relevant check is qualified. |
| Which low-energy claims are supported? | Apply the declared observation and comparison rules with finite-size limitations and competitors. Neither the proposer nor a successful solver run assigns the phase by assertion. |

Mechanism arguments remain available for lattice research and later comparison.
Numerical tasks withhold target answers by default; a selected argument may
address a concrete hypothesis-assisted question. The numerical agent
owns proposed measurement/analysis code under its numerical contract, with
separate conformance and quality checks. Scratch calculations by the proposer
can support proposed algebra or mechanisms but do not supply qualified phase
evidence. The proposer cannot repair a disappointing result by editing the
verifier, numerical evidence or analysis/acceptance rules.

## Numerical boundary, feedback and retained knowledge

The numerical side owns study planning, solver management and initial analysis
under the [role and information boundary](realization-protocol.md#agent-roles-and-information-boundaries).
Pilot spectra, eigenpair windows, size growth and scaling rules belong in the
[numerical protocol](first-round-numerical-protocol.md), with later measurements
in the [capability map](lattice-contract-consumer-requirements.md#ed-dmrg-and-dynamics-capability-map).
They are not proposer instructions. A proposer may use frozen feedback to
request further evaluation of an unchanged candidate, including larger-size
evidence. That intent passes through the checked continuation boundary; it does
not directly set solver parameters, sizes or analysis criteria. The numerical
side independently plans the accepted follow-up. Target predictions and lattice
proposer rationale are not automatic numerical inputs. A selected research packet
may supply relevant hypotheses with their assumptions and declared exposure. Model changes use a new proposal
version; hypothesis-only changes can reuse the original physical data.

The numerical agent freezes its observations and interpretation before a
separate comparison evaluates the original target and alternatives with the same
evidence axes. The comparison has no execution or upstream-write tools. A new
numerical context may receive scoped feedback and retains every original input,
analysis and shared-data dependency. Default tasks withhold target answers and
refuse supplied or unknown historical packet exposure. Explicitly informed
continuations preserve that exposure. General methodological knowledge remains
available; neither a fixed disclosure sequence nor complete target ignorance
is required.

Feedback must distinguish a definition/transcription error, failed physical
constraint or mechanism premise, unavailable numerical capability, insufficient
quality, target counterevidence, conditional target support, and an unresolved
alternative phase. Only adequate evidence supports an alternative TQFT claim.
A target mismatch may motivate another hypothesis; it cannot manufacture a
complete new category or re-label old exploratory data as independent validation.

Retain unsuccessful proposals, parameter/size choices, measured values and
quality, competing analyses, sources and subsequent revisions. Keep exploratory
tuning separate from confirmatory evidence; select fresh validation appropriate
to the claim. Preserve both successful and failed mechanism predictions for
future retrieval. This reuses the project's knowledge/evidence model and does
not require building a new database service before the first study.

Retaining research records is automatic according to their actual status;
assessing the strength of a scientific claim needs a later dedicated numerical
evidence workstream. The
proposer does not choose which failures survive or which model realizes a TQFT.
Numerical quality, separate hypothesis comparisons and exact prerequisites feed
that assessment. Mechanical integrity/provenance and specified diagnostic checks
are useful now, but they do not decide whether the finite-size evidence is good
enough. Preserve provisional scientific analyses and uncertainty; do not impose
a universal evidence score or binary admission criterion in this increment.
Scientific admission and publication/writer authority remain separate open
boundaries, not an assumed consequence of a passing technical check.

Evaluate substantive microscopic diversity, useful scoped evidence, informative
failures, unresolved cases and human intervention. Count known reproductions,
new-realization proposals, stable-region evidence and new-phase claims separately.
Exact model duplicates, heuristic similarity, proven model equivalence and
category identity are different relations. Novelty remains a scoped literature
and equivalence question, not a model confidence score or a JSON hash.

## Executable authoring connection

The live [task preparer](../../prototype/autotqft/realization/lattice_task.py)
reopens an existing retained category through the public exporter and snapshots
the complete input, research brief, optional physical interpretation and
selected references/feedback. It includes the existing physical specification,
grammar and authoring worksheet. It does not rerun search or impose a microscopic
constructor. The operator selects input resources; no new category is required.

The [worker program](../../prototype/autotqft/realization/lattice_program.py)
provides `describe`, `read`, `write`, `check`, `propose` and `decide`, plus
`search`, `fetch` and `calculate` for the first research capability.
Reads use catalogue identifiers with explicit pagination. Writes affect only
flat text drafts. Each submission retains its exact formula/model bytes and
notes, including definition-invalid attempts. A corrected version names its
predecessor and change reason; responses bind available frozen feedback by
resource and digest. Independent proposal checks, original numerical feedback
and target-aware analysis remain distinct resources. The handoffs below check
the relevant proposal/check or model/study correspondence;
resource labels and byte bindings alone neither qualify the numerical method
nor establish target blindness.

`propose` returns bound `read_resources` for the files it actually retained;
its historical `artifact` field remains an archive-relative path. This lookup
metadata does not change the stored proposal record. `principle.note` names an
existing Markdown draft, rather than containing the note text. Feedback keeps
the active research policy by kind and refuses a generated-resource collision
before writing a task; adding standard authoring references cannot replace it.

`check` reuses the authoritative v2 interpreter and renderer. `propose` reuses
`prepare_proposal`; source fidelity, physical constraints, mechanisms and phase
assessment remain explicit separate checks. A mechanically valid, incorrectly
transcribed or non-Hermitian model is not silently approved scientifically.
There is no numerical planning, solver or category-verifier tool in this role.

The `autotqft-lattice` profile uses a fresh home/session, only the selected
program skill, and this program's tool allowlist. Category free exploration
does not serve this role. Prepared inputs and submissions are read-only through
the tools; this is not an operating-system sandbox. The separate
[numerical role](numerical-input.md#separate-numerical-session) has its own access
qualification. `search` retains an explicitly paginated arXiv metadata response;
`fetch` retains original article bytes and available HTML/PDF text. Abstracts,
extracted text and source bytes remain distinct. Retrieval does not cover all
literature or determine novelty. PDF text extraction requires the optional
`pypdf` package and uses the same confined execution boundary.
Both lattice proposer and check-role `read` can also render an explicitly
supplied original PDF by zero-based `pdf_page`, using optional PyMuPDF in that
same confinement. Original PDFs can cross a selected construction-check
handoff without conversion. Source bytes, selected page, raster resolution,
visible-page boxes and renderer version remain distinct from any scientific
interpretation. The existing DSH attachment service delivers the image;
renderer and normalized attachment bytes remain under `session/images` after
temporary home cleanup. A provider can further rescale its request image.
There is no ambient document access, OCR, source-claim verification or new
research manager. Unavailable rendering and explicit image-size limits never
silently substitute an abstract or crop the requested page.

`calculate` copies selected inputs and runs one Python diagnostic with a clean
environment, read-only runtime/inputs, declared output files, and denied network
and child processes. The currently qualified backend is macOS Seatbelt; an
unavailable backend never executes without confinement. CPU/wall/output budgets
and a sampled resident-memory threshold apply to these short diagnostics,
separately from numerical study budgets. Source, inputs, outputs and nonresults
are retained, and submitted proposals bind their prior research records. Reopen
checks their bytes without promoting them to independent scientific checks.
`write(..., freeze=true)` preserves a research note or trial definition without
a proposal/check precondition. A stop before submission is a legitimate research
outcome; it needs no invented candidate or calculation solely for retention.

The existing run manifest records lattice revisions and responses separately
from exact-category candidates/validation. Category slot/allocation controls
are inapplicable and rejected; the lattice manifest records zero category slots
and verifier requests. Repeated definition checks do not consume a category
pilot budget. A completed session means the host turn completed, not that a
candidate realizes a TQFT. See the [operating commands](../INSTALL_AND_OPERATE.md#lattice-proposer-session).

The [first actual-model pilot](../reports/local-codex-auth-lattice-pilot-2026-09-08.md)
exercised these tools through a local Codex login, retained one definition-valid
candidate and repaired an invalid feedback-reference request. This qualifies
one authoring attempt, not independent formula conformance or a phase. Its
response explicitly stops the bounded authoring task while retaining the
candidate; the response tool does not infer a candidate/database state change
from that research decision.

## Independent proposal checks and revision

The separate `proposal-check` role selects and produces checks for an explicit
principle or model/source pair. Its prepared task contains the exact subject,
a brief and selected references; it does not import the proposer's whole
history or numerical context. `describe`, `read`, `write`, `calculate` and
`report` are its only scientific tools. Calculations reuse the existing
confined backend and preserve actual code, copied inputs, outputs and failures.
The host freezes the existing scoped report with exact subject and checker
source bindings. It adds no mathematical verifier or universal check selector.
Each newly produced row declares `role`: `subject_claim` concerns the supplied
principle or model/source pair; `control` concerns explicit selected control
bytes and declares `expected_status`; `diagnostic` reports an investigation of
its own explicit input. Controls/diagnostics name `subject_resource` in a draft;
the writer binds and retains those bytes. Status reports that row's observed
claim outcome. An expected failed mutation is distinct from a failed claim
about the submitted model. Only failed definition/source `subject_claim` rows
request model repair. Historical unlabelled rows remain readable and keep the
prior conservative failure routing; their meaning is never inferred from prose.
Exploratory numerical eligibility establishes no qualified source conformance.

The generated checker and report remain unqualified until their actual claims
and methods receive separate scientific qualification. A fresh context is
not algorithmic independence, and a report schema is not a proof. Qualify
useful positives, counterexamples and applicable transformations before
reusing a generated checker or passing its results as independent feedback.
An operator still selects the inputs and exposure; a `reference` filename
cannot certify target blindness. The role supplies no numerical study, phase
assessment, model proposal, code installation or DB admission. Its first
scientific qualification follows the
[check-production protocol](../reports/independent-check-production-protocol-2026-09-10.md).

The existing `study_handoff check-feedback` command reopens the retained
proposal and its category through public readers, checks each supplied report's
model/source binding, and prepares a fresh lattice-proposer task. It runs no
checker or numerical solver itself. The separate check producer owns its
implementation and scientific qualification. Supplying a report is an explicit
selection; this handoff does not discover all applicable checks or certify that
the selection covers every physical requirement.

Each report identifies its exact model/source bytes and checker source, and
carries a nonempty list of checks with `id`, `area`, `status`, `claim`, `scope`
and `findings`. Areas distinguish definition, source fidelity, physical
constraints and mechanisms. Outcomes preserve `passed`, `failed`, `unsupported`,
`not_checked`, `unresolved` and `implementation_failure`; the report's
`phase_assessment` is always `not_assessed`. The reader validates structure and
subject correspondence. Neither a name nor a source digest qualifies the
checker or authenticates an arbitrary supplied result.

The task uses the existing `previous` predecessor mechanism with
`feedback_stage = proposal_checks`. The proposer must cite every supplied
current check in the next decision. It can retain the candidate without
resubmitting it, or submit a successor with a change reason. If the formula is
unchanged, `propose` accepts `previous.source_resource` with
`predecessor = previous` to preserve the original source bytes. An old check
cannot be cited as a check of changed model/source bytes. New definition
feedback remains usable on the new revision, with its narrower authority.

A second invocation checks the new revision independently and prepares its
own continuation. Earlier inputs and checks remain historical references,
distinct from the new required check set. Original proposals and reports stay
unchanged. This adds no tool, scientific admission rule or lattice-contract
field, and it does not weaken the separate numerical continuation's requirement
to read both frozen numerical and comparison analyses.

The existing claim-scoped `honeycomb_proposal_check --review-candidate` is the
first independent check producer. It permits a changed mechanical transcription
of the already reviewed source formula and compares exact finite actions at
its fixed coupling point. Per-instance failures retain counterexamples;
resource and implementation failures remain nonresults. Successful conformance
allows finite Hermiticity checks and the existing selected zero-field
perturbative identities. A full finite effective Hamiltonian, higher-order
error control and the phase remain unchecked. Different source bytes produce
`unsupported`; this is neither automatic formula parsing nor a general
Hamiltonian verifier. The generic handoff does not import this checker.

## Frozen comparison and proposer continuation

[`study_handoff`](../../prototype/autotqft/realization/study_handoff.py) prepares
the comparison from a retained proposal revision, its publicly reopened category
and a frozen numerical study. It checks the original formula/model/target
bindings, the physical-only model export and every planned instance. Plans may
change declared physical parameters, size and boundaries, but cannot substitute
local spaces or interaction definitions. It reopens every attempted run,
including failures, and verifies the frozen analysis references the same full
attempt set. Available arrays, spectra, quality and prefix artifacts are checked
against their bindings. This is correspondence/integrity checking, not another
eigensolve, exact-category verification or evidence-strength test.

The resulting text catalogue contains the complete target, supplied physical
interpretation and reference records, original model/source, original numerical
analysis and numerical text artifacts. `handoff.json` maps upstream resource
identifiers to this catalogue. Binary arrays remain bound in the upstream
archive; the current comparison role has no raw-state estimator. Optional
independent reviews preserve their own scope and authority.
When present, the original numerical `model.md` is carried as a readable view;
it does not replace the bound structured physical definition or add evidence.

[`comparison_program`](../../prototype/autotqft/realization/comparison_program.py)
runs alone as `target-comparison`, with `describe`, `read`, `compare_quantity`
and `assess`. The deterministic comparison preserves every finite prefix/state,
uncertainty, geometry/coverage prerequisite and original data dependency. Its
first domain is conditional closed-surface dimensions on a periodic 2D model
and the finite TEE entropy combination in natural logarithms. This neither
recomputes numerical estimators nor identifies the thermodynamic phase.
The bounded `read` tool accepts exact JSON keys and array indices through
`json_path`, preserving the binding of the complete original resource.
`describe.registered_analysis_resources` lists current and historical frozen
size/sector analyses eligible for an assessment's `registered_analyses`.
This catalogue exposes existing evidence; the name does not imply prospective
registration, independence or improved numerical assurance. Other observations
remain available through their ordinary evidence references.
It freezes one assessment with explicit claim assumptions, reasoning,
limitations and bound target/evidence references. Per-claim relations are
`compatible`, `tension`, `unresolved`, `not_measured` or `inapplicable`. These
describe interpretations of finite evidence; they are not phase acceptance or
refutation labels. Alternatives, missing evidence and feedback remain explicit.
The assessment binds the original analysis, every numerical attempt and all
derived comparisons. Strong labels need actual analysis and tested-hypothesis
references; these presence checks do not establish scientific sufficiency.
Equal measured coarse predictions cannot alone distinguish categories. The
same comparison row may support both the supplied category/physical
interpretation and an explicitly cited alternative; alternative selection must
not remove that row from the original target's evidence. The agent cannot change
upstream data, schedule a numerical run or admit a phase.
An alternative's `supplied_before_study` origin refers to the current numerical
study. Both its prepared research packet and its bound history can contain
hypotheses derived from older data; preserve that dependence in scope and retain
the older analysis. Current-study outputs cannot precede that same study. Input
timing does not make reused evidence independent or prospectively registered.

The feedback preparer copies the same observations unchanged, adds the separate
assessment and binds the original proposal as `previous` in a fresh proposer
session. `decide` requires references to both original numerical analysis and
target-aware assessment. The proposer can continue, revise or stop based on
both; a changed candidate names its predecessor and reason. An unchanged
candidate needs no duplicate submission. Original observations, comparison
and research decision stay separate; the latter two share the same numerical
evidence and are not independent confirmation. The continuation does not send
target-aware context back to an active blind study.

`study_handoff.inspect_episode` reopens the selected actual category validation,
its proposal and scoped checks, every numerical attempt, the original comparison
and all proposer responses. The latest response must address the bound previous
candidate; earlier decisions remain visible. `prepare_followup_task` then routes
that recorded decision through the existing numerical input owner:

| Decision | Next preparation |
| --- | --- |
| `continue` | Retain the same candidate and supply eligible original numerical history to a fresh numerical session; hypotheses require explicit selection. No duplicate proposal is required. |
| `revise` | Require an explicitly selected submitted successor, its predecessor binding and fresh checks of its own model/source bytes. An unsubmitted revision remains `revision_required`. Changed physical models start without inherited numerical history. |
| `stop` | Create no numerical task. Preserve the decision and evidence without turning it into a phase refutation. |

A reported failed definition or source-fidelity check requires repair before
this route creates numerical input. Failed optional mechanisms do not impose an
exact-solvability gate. Unsupported and unresolved checks remain explicit, with
their limitations; the routing code does not grade scientific evidence strength.
Numerical policy is a separate numerical-side input. The research packet carries
scientific questions, hypotheses and scoped feedback; it does not select solver
settings or modify the physical model. The numerical agent chooses the concrete
experiments. The default route withholds target answers and refuses supplied or
undeclared historical packet exposure. Allowing target context does not itself
copy any category, proposal or comparison resources.

Task preparation is not execution. `reopen_followup` checks that a fresh actual
numerical run consumed the prepared inputs and froze its attempted results.
The next comparison and proposer response use the ordinary existing owners.
These operations can repeat across studies; they do not select favorable outcomes
or create a global scientific controller.

See [operating commands](../INSTALL_AND_OPERATE.md#frozen-target-comparison-and-proposer-feedback)
and [status](../../STATUS.md) for the exercised scope. This first connection
joins explicit proposals and frozen studies; it is not a campaign scheduler,
general observable service, adversarial host sandbox or DB-admission rule.

## Construction principles and scientific self-evolution

The research object can be a microscopic candidate, a reusable construction
principle, or a wider construction framework. The scientific ambition includes
using known ideas correctly, finding useful algebraic or physical mechanisms,
testing generalizations, and developing other frameworks. Useful checked
changes to candidates or reusable methods provide evidence of improvement.
More notes, code or tools alone do not. Known quantum-double and Levin-Wen
constructions are available knowledge and optional calibration subjects, not a
rediscovery milestone or output vocabulary.

At proposal time, complete category input and its qualified physical
interpretation should be usable together with accumulated experience and
construction capabilities to produce a candidate or a scoped non-submission.
At research time, the same proposer can investigate limitations, learn from
independent feedback and develop better methods. Mature methods can become
executable tools with explicit domains and independently qualified behavior;
exploratory ideas remain useful as research records. Candidate production and
growth of reusable construction capability are both scientific outputs.
Assess applicability, checked candidate quality, failures and complete-path
cost separately. More retained records, favorable target agreement or higher
model confidence do not establish improvement. Runtime installation retains
its separate qualification boundary below.

Two connected research directions serve this objective. Exact-solvable models
can expose construction rules, operator algebras and controlled anchors.
Interacting models can have a TQFT low-energy limit without a known exact
solution. Shared principles may pass from an anchor to a deformation or
effective model, and from an interacting mechanism to a useful exact limit.
Each transfer needs its own assumptions, locality/scale conditions and checks.
Neither an exact parent nor a failed commutator is an admission condition for
the interacting direction; noncommuting summands alone do not establish
non-solvability. The current principle/source/feedback records support these
relations without separate model classes, agents or construction quotas.

State exactly what is solved: a ground space, a spectral bound, a local algebra
or the full spectrum. One model may retain an exact ground space while its
interacting excitation spectrum remains unsolved. A failed reduced coordinate
can motivate a richer local state description without invalidating the broader
construction. A mechanism trial with a product vacuum stays research material;
it must not become a target candidate merely because its definition is valid.
The [connected construction experiment](../reports/connected-construction-research-2026-09-10.md)
tests these distinctions with separate checks and fresh-session transfer.

Known-framework reconstruction is an optional control for a named knowledge-use,
implementation or transfer question. It is not a required development stage or
evidence of independent discovery. Pretrained knowledge cannot be removed by
disabling retrieval; available knowledge and literature may be used openly.
Distinguish source reproduction, a checked derivation, a reusable construction
rule and checked transfer to another problem. A single anchor does not establish
a general framework. Assess improvement through consequential feedback, useful
method revision and subsequent application, retaining failures and unresolved
cases. Beyond known frameworks requires separately checked scientific and
novelty claims; model confidence and recalled names provide neither.

The construction's input category and realized excitation theory require an
explicit correspondence. For example, a string-net fusion input has a center
as its excitation theory; supplying the target modular category as that input
does not by itself realize the original target. See
`scientific-ref:Christian_et_al_string_net_center@arxiv_2303_04711v1` and
`scientific-ref:Levin_Wen_string_net_construction@arxiv_cond_mat_0404617v2`.
An anchor-to-interacting phase argument also needs the actual stability
premises; see `scientific-ref:Bravyi_Hastings_Michalakis_local_TQO@arxiv_1001_0344v1`.
These are review references, not mandatory constructor inputs for a proposer.

The executable first increment reuses `lattice-proposal` and its immutable
research ledger. `principle` retains a readable Markdown derivation and a small
structured list of claim IDs, statements, assumptions and scopes. It records
the research decision, exact sources, predecessor and responses to checks.
`propose`, `revise`, `retain`, `withdraw` and `reuse` describe research actions,
not truth levels. Unknowns and failed approaches remain available. The note
should explain inputs, outputs, reasoning, usable parameter/domain conditions,
limitations, counterexamples and next testable questions. No universal grammar
for all construction frameworks or executable constructor is required.

```mermaid
flowchart LR
  S[Sources and prior research] --> P[DSH proposer session]
  P --> R[Frozen construction principle]
  R --> C[Separate scoped checks]
  C --> F[Exact-version feedback]
  F --> Q[Fresh proposer session]
  Q --> V[Revise, retain or withdraw]
  V --> U[New-instance applicability and reuse]
  U --> H[Candidate formula and physical lattice contract]
```

[`construction_research`](../../prototype/autotqft/realization/construction_research.py)
imports a selected principle into a separately prepared task. The original
input context and research prefix are reopened from their existing ledger;
explicitly cited model revisions and proposer responses carry their source,
predecessor and feedback dependencies. Invalid predecessors remain available;
unrelated later revisions and responses are excluded. Imported responses remain
research context, not a new task's active candidate or numerical history.
Identical resource bytes are copied once. The new task can have a different target.
The base task may already contain other selections. Repeated preparation
appends exact versions and all their supplied checks without overwriting those
selections; duplicate versions are refused, including checkless duplicates.
The alternative `--all-principles` imports every recorded principle of the
explicitly supplied run and its indexed input histories. It merges identical
versions with the union of their required checks. Research notes survive even
when a run produced no principle; its scoped ledger preserves that denominator.
This makes all supplied versions discoverable without manually selecting a
preferred successor. It does not scan other runs, rank outcomes, index unprovided
ancestors or imply a complete knowledge base. Supply the original runs when
earlier histories retained unindexed versions. The selected-prefix mode retains
its narrower behavior. Both modes leave original evidence unchanged.
`describe` pages the resource catalogue; `recall` lists or searches principles.
Reading a selected principle at offset zero exposes its current dependency
identifiers without rewriting old records. Reuse needs a new applicability argument. It cannot
inherit the predecessor's check as evidence for changed claims or a new model.

Independent feedback uses the existing scoped-check shape, with
`subject.principle_binding` replacing the physical model/source subject. The
handoff requires exact subject bytes and an explicitly identified checker; it
does not establish producer independence or prove the check scientifically.
The selected checker must be qualified for its actual proposition. Every
required feedback report must receive a retained response. Research calculations
remain author diagnostics and cannot be relabelled as independent feedback by
the proposer. No generic scientific acceptance score is introduced.

The current handoff explicitly imports supplied research. Original PDF
references retain their exact bytes alongside the extracted text; text-reading
tools direct the agent to that extraction. Other unsupported binary material
is refused instead of being dropped. `recall` searches the prepared catalogue
and current-session principles. It returns every matching version with explicit
pagination, in catalogue order, retaining failed and withdrawn versions.
All whitespace-separated query terms must occur, case-insensitively, across
that version's claims/reason, its own notes or its required checks. The result
identifies matching resources; it does not rank truth, infer applicability or
search ancestors and source papers implicitly. An empty query lists all versions.
The proposer reads these records, chooses a question from actual limitations
and records the rationale in an ordinary frozen research note. A new library,
embedding service or global filesystem search is not needed for this boundary.
Research records are retained outputs; DSH transcripts are execution history;
skills describe how to use capabilities; programs supply executable operations.
None substitutes for the others. Importing a principle installs no skill or
generated code and changes no verification, numerical or admission rule.
Qualified program changes follow the existing quarantine/adoption boundary;
active frozen sessions and independently submitted compute jobs retain their
original capabilities and inputs.

The optional task resource of kind `research_policy` has exactly one field,
`literature_access`, either `enabled` or `disabled`. The existing task builder
exposes it as `--literature-access`; omission preserves the historical enabled
behavior. `describe` reports the frozen choice. Disabled `search` and `fetch`
retain an unavailable request without reaching retrieval or pacing; drafts
cannot change it. Confined diagnostics and supplied-resource reading keep their
existing boundaries. Independent proposal-check feedback and later comparison
feedback preserve the policy. Construction reuse obeys the destination task's
policy while retaining the historical policy as source context. This permission
does not certify source independence, remove imported literature, select a
model family or enter the physical/numerical contract.

The [bounded pilot protocol](../reports/construction-principle-loop-protocol-2026-09-09.md)
and its [results](../reports/construction-principle-loop-results-2026-09-09.md)
exercise reconstruction, scoped feedback and new local-operator reuse. Broader
evaluation must test distinct construction mechanisms and targets, failed
generalizations and held-out applicability, including non-exactly-solvable
candidates. The retrieval mechanism enables question selection and reuse; their
scientific usefulness needs actual qualification. New scientific tools and
construction frameworks remain further capability work, not conclusions of one pilot.

Prepare the destination category/brief through the existing task builder, then
import the selected principle and any separately produced checks:

```sh
python -m autotqft.realization.construction_research \
  --base-task "$NEXT_RESEARCH_TASK" --research-run "$PREVIOUS_RESEARCH_RUN" \
  --principle research/0004/record.json --check "$SCOPED_CHECK" \
  --output "$CONTINUATION_TASK"
```

The example record number is selected from that run's research ledger, not a
fixed role or semantic identifier. Omit `--check` for explicit hypothesis reuse
without new independent feedback. The usual DSH `--lattice-task` entry consumes
the prepared task; no new host or session-resume mechanism is introduced.
To add a different selected version, use that output as `--base-task`, supply
the next run/principle and all its checks, and write another fresh output.
Every selected version stays available; no implicit latest-version filter or
success-only retrieval is applied. Required check responses still bind the
exact predecessor chosen for `principle`.

## DSH: reuse the host, extend the research capability

The accepted host decision is
[ADR 0054](../decisions/0054-dsh-proposal-host-and-plugin-program-contracts.md).
This review reads the committed integration and upstream at pinned commit
`a66e4702047846cdaa10c66c9d3df3951f5ea70d` (`dsh-v0.1.2-rc.1`), using its
[architecture](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/docs/architecture.md)
and [optional subagent capability](https://github.com/deepseek-ai/deepseek-harness/blob/a66e4702047846cdaa10c66c9d3df3951f5ea70d/docs/subsystems/subagent.md).
Upstream exposes model adapters, tool registration, persistent sessions and
profile composition. The actual integration uses these services; physical
semantics remain in autoTQFT. The earlier
[run evidence](../reports/dsh-phase-exit-2026-09-07.md) concerns category programs.
The [selected-check episode](../reports/lattice-selected-check-boundary-2026-10-04.md)
adds three actual research roles that develop a finite calculation, check it
and decide from feedback. The
[method-reuse control](../reports/dsh-exact-transport-boundary-2026-09-30.md)
also exercises real-model retrieval, correction and reuse. Scripted native-host
controls separately qualify interruption, delivery and recovery. These scopes
do not establish autonomous phase discovery or superiority over another host.
Preserve this useful runtime while simplifying our scientific integration;
host independence is not a DSH-removal objective.

| Current integration fact | Consequence for lattice proposal |
| --- | --- |
| [`cordis.patch.yml`](../../integrations/dsh/packages/bundle/cordis.patch.yml) disables general filesystem, shell, web, jobs, subagents and workflows; `autotqft-lattice` supplies a lattice persona | Scoped worker tools add public arXiv retrieval and confined proposal calculations. General base tools remain disabled; the pinned sandbox's write-only confinement would not protect private reads. |
| [`tools.ts`](../../integrations/dsh/packages/bundle/src/tools.ts) derives tools from worker verbs; [`dshworker.py`](../../prototype/autotqft/dshworker.py) dispatches through the program registry | Reuse working transport and call public scientific operations. The current registry and Worker envelopes need not become their interfaces. Do not put physical model or ED semantics into TypeScript or a category constructor. |
| [`autotqft-program@v1`](../../integrations/dsh/contracts/autotqft-program.v1.schema.json) distinguishes a `lattice` coordinate, v2 model output, authoring and definition checks | Category and symmetry profiles retain their original roles. Optional finite exact algebra is proposer research; independent checks and numerical studies retain their separate authorities and interfaces. |
| [`policy.ts`](../../integrations/dsh/packages/bundle/src/policy.ts) retains category budgets and rejects them for lattice authoring | Repeated local checks do not consume category slots. Numerical resource estimation and execution remain with their existing owners. |
| [`run-surface.ts`](../../integrations/dsh/packages/bundle/src/run-surface.ts) records domain outcomes separately and delivers committed lattice decisions without another model acknowledgement | Session completion, definition validity and physical evidence retain distinct meanings. Numerical support must never be serialized as an exact-category verifier-positive terminal. |

The integration uses role-scoped DSH sessions/programs for lattice
proposal, numerical research with optional selected hypotheses and separate comparison, alongside the existing
category role. Tools and outcome accounting follow each role. Preserve
existing category-program behavior and its source-blind benchmarks. Lattice
research normally benefits from explicit literature access; record what was
read instead of imposing a source-blind restriction globally. A future
source-blind model-proposal comparison is a separate experiment.

The proposer needs read access to public category/target data, documentation,
literature, prior models and evidence; it needs write/compute access to an
isolated proposal workspace. Its inputs cannot become the numerical workspace.
Numerical agents receive only an approved physical view and numerical policy;
the target-aware agent receives target data and frozen numerical outputs.
Use fresh contexts, separate skills/tool allowlists and restricted artifact
readers. Keep verifier sources, frozen studies and retained evidence outside
agent-writable workspaces. Scope the
profile change against ADR 0054's current firewall and record the actual tool
set; silently re-enabling base tools would trigger its existing drift guard.
The drift guard remains active. The launcher now copies only the selected
program skill, or the category skills for category free exploration. Lattice
proposal, numerical study and target comparison are served separately with
their prepared resource snapshots. Their current access controls are tested
against the declared tools and loaders; new capabilities need their own
qualification. Running several agents with the same context/files would not
implement numerical blindness.

Use DSH's existing adapters and reasoning controls; the host choice does not
require a particular model vendor. Scientific information and checking
boundaries remain separate regardless of the number of agent instances.
Deterministic dispatch suffices for routine artifact delivery. Whether a
full-chain agent adds useful reasoning remains an open choice under the
[joint workflow boundary](fullchain-p1r-replacement-plan.md#target-structure-and-dependencies);
no such role may inject its full context into a blind numerical session.

## Incremental review and delivery

The [roadmap](../ROADMAP.md#parallel-category-to-lattice-development) owns order.
The [first open-task draft](examples/first-open-lattice-proposal-task.md) now
supplies a concrete research brief and actual verified input bindings:
its interpreted scope, useful data, genuinely required microscopic constraints,
free choices, and the evidence that would distinguish success from ambiguity.
The task must allow a proposal without a standard quantum-double construction.
Using the already verified Z2 target is a possible way to isolate proposer
development from new target-interpretation work, not a fixed model family or
an approved microscopic restriction.

The physical-input transformation, actual LLM authoring, separate numerical
role and frozen comparison/feedback handoff are implemented. Use actual inputs
and outputs to refine the remaining details. Review an actual
LLM-proposed formula, its mechanical model and readable view, its unresolved
scientific claims, and the numerical agent's separately owned first study
request. Integration qualification may invoke an existing numerical consumer;
its calculations and checks retain numerical ownership.
These are the natural human decision points. Routine retrieval, normalization,
correction and qualified checks within the accepted scope proceed autonomously.
Human review does not need to precede every tool call, and a successful example
does not automatically settle all later interfaces or scientific choices.
These are development review points, not mandatory human approvals for every
candidate in the intended automated loop.
