# Agent and contributor router

This file is the vendor-neutral entrypoint for automated and human work. It
summarizes project rules and links their owners; it is not a second status,
roadmap, or scientific contract.

## Start of session

Read in this order:

1. [README](README.md)
2. [Status](STATUS.md)
3. [Roadmap](docs/ROADMAP.md)
4. [Architecture](docs/ARCHITECTURE.md)
5. [Project continuity](PROJECT_CONTINUITY.md)
6. the one scientific/design contract relevant to the selected proposition

Then inspect `git status`, active `tmux` sessions/processes, and the task ledger
plus `tasks/checkpoint.json`. The ledger/checkpoint preserve detailed backlog
and coordination context; they do not override current priority. Reconcile any
disagreement instead of silently choosing the most recent-looking paragraph.
All three reconstruction sessions follow the
[current-guidance rule](docs/DOCUMENTATION.md#reconstruction-guidance): historical
interfaces and unreceived policy proposals cannot silently become requirements.
Full-chain development also follows the
[concurrent-theory tracking rule](PROJECT_CONTINUITY.md#track-concurrent-theory-development)
when a relevant finding, delivery or dependency affects its work, and before
relying on changed upstream semantics or qualifying their integration.

During sustained development, follow the
[scientific-focus review](PROJECT_CONTINUITY.md#periodic-scientific-focus-review)
when selecting the next work unit or experiment, and when evidence, dependencies,
cost or scope change that choice. Weigh relevant alternatives; a case's next
subproblem is not the project's default next task. Name the outcome, expected
whole-path value and ending/reconsideration condition in the existing checkpoint.
Review decisions, not activity counts; do not add a framework, reviewer agent
or per-edit gate.

## Scientific invariants

### Correctness and scope

- Scientific correctness dominates performance and convenience.
- All approximate physical numerical work uses double precision: IEEE binary64
  (`float64`) for real values and two binary64 components (`complex128`) for
  complex values. This covers Hamiltonians, state/search/work arrays,
  preconditioners, eigensolvers, residuals, gaps, observables and saved arrays.
  Single, half, reduced-mantissa and mixed-precision kernels are prohibited;
  widening their output does not make it acceptable. Exact symbolic,
  integer/rational proof arithmetic and integer indices remain exact.
- Use real arithmetic for eigensolves of a Hamiltonian proved real symmetric. Use complex
  double arithmetic when its represented Hermitian action is complex. Archive
  conventions must not force real diagonalization into complex arithmetic.
  A finite-bond MPS search has a separate trial-state dtype choice: a real MPO
  can act on complex tensors, and restricting those tensors to real values can
  change the variational space at the same bond dimension. Preserve that choice.
  Non-Hermitian inputs require a separately qualified method and are refused
  by the current Hermitian ED consumers.
- Configure standard-library threading through each job's environment before
  importing numerical libraries. Library thread settings and declared CPU
  occupation are distinct from an enforced job-wide CPU limit. Serial execution
  at small dimensions is normal; follow the [numerical threading rule](PROJECT_CONTINUITY.md#configure-numerical-threads-per-job)
  before diagnosing or changing parallelism.
- Memory estimates predict requirements for each submitted command, with
  reasonable spare capacity and complete major allocations. Use the peak
  simultaneously resident data and workspace of operations actually included
  in that command; do not sum sequential stage peaks or reserve undecided later
  solves, expansions and measurements. Research chooses work and concurrency;
  C checks declared occupation. Lightweight correlation analysis needs no separate
  resource quota or admission step. These estimates are not
  budgets, scientific decision rules or request/process termination thresholds.
  Exact peak prediction is useful, not required. Keep actual physical capacity
  and explicit user restrictions distinct; follow the
  [resource-estimation contract](docs/design/numerical-input.md#local-resource-planning).
- Use established, widely used and maintained numerical libraries for ED
  eigensolvers; do not develop or extend a project-owned eigensolver algorithm
  or adopt an obscure or weakly maintained package for production. Thin calling
  adapters, documented parameter choices, Hamiltonian actions and focused fixes
  that preserve the standard algorithm are allowed. Follow the
  [solver boundary](docs/design/first-round-numerical-protocol.md#standard-eigensolver-boundary)
  for the default/robust release target and the distinction from custom recovery.
  QuSpin is an optional independent reference only; production ED, including
  symmetry reduction, must not depend on it.
- Follow the [spectral terminology](docs/design/first-round-numerical-protocol.md#spectral-failure-terminology).
  Distinguish insufficient requested/selected state counts, an observed wrong
  lowest-k spectrum, partial returns, state precision and unverified correctness.
  Never use "missing states" alone to conflate these; report k, returned count,
  selected q and the evidence appropriate to the claimed failure.
- State the exact subject, proposition, quantifier, denominator, assumptions,
  conventions, output, and nonclaims.
- A hidden cap, sample, top-k, or clipped equation set is not an optimization.
- Resource exhaustion, timeout, unsupported input, unresolved algebra, and
  implementation failure never become acceptance or refutation.
- A supplied presentation failing is not a proof that no completion exists.
- A positive witness immediately defeats a conflicting scoped nonexistence
  assertion, even when enumeration remains incomplete.

### Complete category boundary

The live complete-category acceptance chain is:

```text
complete supplied/generated N/F or N/F/R
  -> exact coordinate accounting
  -> qualified exact verification
  -> retained evidence

optional research tools: construction, completion, enumeration, analysis
  -> complete data for verification, or separate findings and method source

scoped identity/equivalence: optional, separately recorded claims
```

Optional claims must be optional in execution, not only in metadata:
complete validation returns without identity; a later identity operation reads
the original proof without construction or reverification. Mathematical tools
take their data and necessary witnesses, not a downstream task/view envelope.

Research tools may be selected, combined, revised or bypassed; this diagram
does not prescribe a research algorithm. Historical methods and records are
resources to inspect, challenge or extend, not a route whitelist. Keep tools
composable through their necessary mathematical inputs; a host should expose
task-relevant operations and actionable diagnostics, with other capabilities
discoverable on demand, not dump every internal interface into agent context.
Complete supplied data require
verification, not a missing-data solve. A
complete positive proof can be retained with identity explicitly unresolved;
it does not count as a proved distinct category or novelty.
For discovery studies, follow the
[novelty-informed continuation rule](docs/design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research):
known-object controls need a distinct purpose and endpoint, not indefinite
completion. This does not blacklist fusion rings or gate exact verification.

This acceptance path is not the whole research loop. The
[theory package boundary](docs/ARCHITECTURE.md#theory-package-boundary) preserves
direct mathematical calls, open experimental methods and distinct category,
research-finding and method products. A partial investigation need not manufacture
a complete category. Conjectures, structures and theorems are legitimate outputs
with their own premises and proof status; the category verifier is mandatory
for complete-category claims, not a gate on all research products. The
[product boundary](docs/ARCHITECTURE.md#research-products-and-maintained-tools)
separates preservation, experimental reuse and trusted-tool adoption; none
requires inheriting the original campaign's interfaces.

Research may use literature, informal derivations, numerical experiments and
conjectures without mechanically checking every intermediate proposition.
Preserve their evidence strength; heuristic prioritization is not sound pruning.
Automatically treating an agent-generated claim as proved, using it for sound
exclusion or adopting a trusted-verifier shortcut requires matching evidence
with its actual premises and coverage. Lean is an optional, selectively used
tool, not a default research route or a prerequisite to continuing exploration.
Choose checks for their scientific value and total cost; do not formalize an
already adequate exact certificate again merely because Lean is available.
Finite or ansatz-local checks do not establish unrestricted theorems. Follow the
[research-proof boundary](docs/design/agentic-theory-control-and-proposal-experiments.md#mechanically-checkable-research-claims).

For the current braided pilots, only complete exact `N/F/R` enters a positive
terminal. A ring, family label, ansatz, model response, numerical fit, partial
table, or solver state remains proposal/diagnostic material.

Verification, identity, selected partition, family coverage, external match,
novelty, admission, release, writer state, and product state are separate
claims. Never infer a later claim from an earlier one.

### Search coordinates and methods

Bounded enumeration/coverage and symmetry/structured construction are
complementary scientific coordinates. Enumeration can support finite
rank/multiplicity exhaustiveness; symmetry search can
support finite family-parameter coverage. Neither covers the other.
Both produce categories. Preserve existing `category_coordinate` identifiers
in immutable contracts; use the less ambiguous lane names in current prose.

After P0 correctness/receiving closeout, theory development prioritizes the
usable high-rank/genuine-multiplicity research framework: P1-A closes capability
and qualification gaps; P1-R completes the agreed reconstruction line's
scientific and architectural work. Extract necessary structure from supported
science and use cases, not by repeatedly pruning or wrapping the old framework.
Old interfaces have no default inheritance right; missing reconstruction duties
cannot be deferred to maintenance to claim completion. Follow the
[finite scope](docs/ROADMAP.md#p1-r--physical-repository-focus-and-usability).
The [implementation/receiving boundary](docs/design/theory-development-execution-plan.md#implementation-and-receiving-ownership)
separates theory-owned work from consumer implementation and scientific co-review;
needing category mathematics does not assign a downstream research system to theory.
Research through symmetry, LLM proposal and mathematical
methods discovers those gaps and tests their resolution. A case's next theorem,
larger parameter or contributed campaign does not automatically extend either
release task. Preserve independent research and its attribution without making
all of it framework implementation. Select the next unit by its framework value
and dependencies, not a fixed science/refactor rotation or deletion quota.
Low-rank enumeration remains a control or a useful finite subproblem.
Whole-repository closeout still requires the declared capabilities and actual
consumers, not a completed pilot or theory-only contraction. Use the roadmap's
[P1-A allocation](docs/ROADMAP.md#p1-a-allocation-framework-capability-and-research-validation).
This development rule adds no runtime research restriction. Follow the existing
[case-study policy](docs/design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research)
for isolated experimental code and selected backends. Planned access is not
implemented permission: research agents cannot change trusted acceptance,
shared main, completed DBs or other sessions.

LLM, deterministic, GAP, literature-informed, and human proposal are methods
within those coordinates. Proposal origin has no validity authority. The first
equal LLM/deterministic allocation is calibration only; later shares follow
terminal complete verified and distinct-identity yield, cost, and failures.

External records never seed a source-blind proposer. External reproduction is
an important parallel benchmark, not a prerequisite for trial search.

### Verifier trust

An untrusted proposer/solver produces candidates. A versioned canonical exact
verifier is qualified for a declared domain and then checks every ordinary
candidate completely. Independent implementations qualify it or supply
claim-selected assurance; routine duplicate execution is not required after
qualification.

A replay using the same implementation establishes persistence/causality, not
algorithmic independence. Language or engine names do not define an assurance
rung.

Qualification also covers the actual caller's representations, data lifetimes
and complete-path cost. A lower-kernel pass or loader benchmark cannot establish
that result; follow the [verifier path criteria](docs/design/theory-development-execution-plan.md#complete-verifier-path-qualification).

### External claims

Treat a mismatch as an our-side/convention/entity-mapping problem first. An
external-error claim requires authenticated source bytes, a precise local
proposition, complete convention and entity review, independent exact evidence,
and the selected human/admission process. Blank/absent fields, parse failures,
bounded misses, and source Boolean tokens are not theorem-level negatives.

Keep source occurrence, exact parse, source-datum validity, product
reproduction, exact category mapping, record disposition, and union closure
separate.

## Repository architecture

Current live theory ownership is under:

- `prototype/autotqft/search/`
- `prototype/autotqft/completion/`
- `prototype/autotqft/verification/`
- `prototype/autotqft/identity/`
- `prototype/autotqft/evidence/`
- `prototype/autotqft/backends/`

The flat Python/Julia prototype corpus is claim-scoped or historical unless
the lifecycle inventory says otherwise. Package names are current locations,
not a permanent design constraint. Follow the
[reconstruction study](docs/design/theory-development-execution-plan.md#framework-mainline-reconstruction-study)
and roadmap for the agreed bounded cutovers; planning alone does not qualify
implementation or authorize a duplicate mathematical core. Reuse an existing
implementation, protocol or interface when it fits the required responsibility;
difference from its predecessor is not an acceptance criterion. Audit actual
preconditions and consumers, not age, names or import isolation alone. Do not add:

- a flat live owner;
- a compatibility wrapper for a deleted predecessor;
- a second framework for one family/method;
- live `sys.path` mutation;
- live dependency on claim-scoped source; or
- a cross-stage call to a private helper.

Every executable source is classified in
`scripts/source_lifecycle_inventory.csv`. Retirement requires review of
source-bound artifacts, dynamic includes, frozen replays, and independence
claims. Do not delete by reachability or file count alone.
Historical experiments do not require perpetual main-branch compatibility;
follow the [retirement boundary](PROJECT_CONTINUITY.md#retire-obsolete-experiments-without-perpetual-compatibility)
to separate current scientific obligations from producing-revision replay.
Maintain the current data format, not all old formats. When needed scientific
data differ only in packaging, convert them once and check the complete values,
proof subjects and affected consumers; retire the old runtime path and its
exclusive tests. Changed mathematical conventions or missing proof are not
packaging changes and cannot be repaired by renaming fields.

Python is the default for new control, contracts, filesystem behavior, and
evidence. Retain Julia or another native system for a selected exact,
independent, or measured kernel. Follow the [fixed-workload language boundary](PROJECT_CONTINUITY.md#choose-languages-per-fixed-workload)
for complete comparisons, solver-first migration qualification and actual
consumer cutover; it is not a gate on unrelated matrix research.

## Minimal implementation rule

External packages are not modified or privately repaired for project behavior.
Use their supported interfaces through a thin autoTQFT-owned adapter. Keep
retry/wait handling with the existing caller; do not copy an external host's
scheduler, goal lifecycle or scientific state into another framework.

Across the repository, scientific capability, correctness, practical research
use and maintainability determine implementation choices. Simplicity is a
quality of the resulting whole chain, not an independent objective to minimize
code, features or human participation. Add or reorganize tools, interfaces and
abstractions when they serve a concrete scientific or engineering need; such
work may increase local code size. Logging, resume, schemas and orchestration
serve these needs rather than define separate research objectives.

Recurring reading, coordination, reflection and checks follow the
[purpose rule](PROJECT_CONTINUITY.md#tie-process-obligations-to-a-concrete-purpose).
Apply it when designing or revising a workflow, not as another per-action gate.

When an issue is identified, first trace the affected end-to-end scientific
chain and inspect other boundaries for the same or analogous cause. Then
repair the shared responsibility and its consumers for a clear, maintainable
whole chain; do not accumulate local exceptions or compatibility wrappers. Check
the affected whole path and analogous cases, without turning the repair into
an unrelated all-repository audit or another permanent review mechanism.
For research-run gaps, follow the [E2E capability-repair procedure](PROJECT_CONTINUITY.md#repair-capabilities-exposed-by-e2e)
from observed behavior through causal diagnosis, owned repair and scoped
autonomous validation. Test activity alone is not capability improvement.

Track every identified issue in the remote repository under the
[remote issue rule](docs/REPOSITORY_GOVERNANCE.md#remote-issue-tracking).
Reuse an existing issue for the same problem; retain evidence, ownership,
repair and affected-path validation there. Local reports and PR comments do
not replace this obligation for any of the three development sessions.

The three research systems need not have the same software shape. Framework
and tools describe responsibilities, not mandatory software layers. Reusable
source and scientific records do not imply a separate memory system. Research
continuation, retrieval or method management needs its own concrete consumer;
do not make an architectural demonstration a prerequisite to useful science.
The [P1-R clarification](PROJECT_CONTINUITY.md#p1-r-supports-scientific-research)
supports current research practice and adaptable tools, not a responsibility
transfer, deletion programme or independent autonomy target.

Minimal does not mean opaque: a long exact call must expose meaningful internal
progress before a real launch. A concrete mathematical or interface requirement
can justify an abstraction on its first use; a second use is useful evidence,
not an admission gate. Reuse existing contracts when they fit, and evolve them
when scientific meaning or a clear responsibility boundary requires it.
Reconstruction inherits scientific obligations, not automatically their old
interfaces. For theory the responsibilities are already defined: follow the
[successor construction procedure](docs/design/theory-development-execution-plan.md#construction-procedure-for-the-successor),
not another planning/reset cycle. Start the actual mathematical/product path
without an inherited control chain; borrow implementations only after reviewing
their necessary execution dependencies and preconditions. A qualified algorithm
does not qualify its surrounding module, source manifest or host policy.
Test important boundaries with the excluded layer unavailable. Existing-case
passes establish their scientific scope, not architectural completion. Import
isolation cannot detect an old protocol copied into the new owner. Theory's
[semantic reconstruction acceptance](docs/design/theory-development-execution-plan.md#semantic-reconstruction-acceptance)
also varies nonmathematical descriptions and equivalent input encodings while
retaining adverse mathematical and original-evidence controls. Known target
failures are not passing skips or permanent expected failures.
Do not confuse deterministic serialization with mathematical validity. Preserve
opaque text and labels without Unicode normalization; check exact numbers and
coordinates at their mathematical owner. Research parameters, annotations and
timings may use finite JSON numbers without becoming exact proof coefficients.

Retire code only after establishing that its responsibility is obsolete,
duplicated or covered by a qualified replacement. Retirement is not required
in every refactoring unit. Preserve needed independent methods and research
extension points; passing existing examples alone does not prove that a removed
interface or mathematical route is unnecessary. Do not retain obsolete paths
indefinitely once their remaining obligations are resolved.

Scientific code quality is a correctness condition. A reviewer must be able to
trace an input through its required operations, verification and evidence,
with optional claims kept separate, without following chronological wrappers.

Hashes identify inputs and retained evidence; they do not prove mathematics.
Do not add current-code/version hash locks or process self-sealing to ordinary
development and tests. A completed-result reader checks its recorded evidence,
not equality with today's implementation. Validate once at the owning boundary
and pass the checked value onward; repeated hashing/schema replay inside that
same operation needs a concrete scientific or mutable-input reason.
Test scientific semantics and affected consumers instead of requiring every
historical candidate to match current code. Ordinary refactors do not require
new schemas, version envelopes or reminted completed results. Preserve actual
byte-level contracts and conservative attempt-resume checks at their existing
boundaries; do not extend them to unrelated changes or completed databases.

## Files, data, and evidence

Preserve unrelated work in a dirty tree. Do not use destructive Git or broad
filesystem cleanup to simplify a refactor.

Canonical scientific data, releases, fixtures, and the task ledger are written
only through their committed writers. Do not hand-edit them. Typed proposal
and audit contracts under `harness/contracts/` remain ordinary reviewed source;
there is no repository-owned generic agent-profile adapter layer.

Released artifacts and completed databases are immutable historical evidence.
Maintained consumers check the declared scientific evidence in the current
format, using a scoped one-time conversion where needed; they must not rewrite
original data in place. Preserve the originals and the conversion's scientific
mapping, not a permanent compatibility framework or every old temporary copy.

Use fresh external writable roots for runs. Proposal responses, progress logs,
watcher state, caches, and checkpoints have no standalone scientific authority.

## Environment

Theory, lattice/full-chain and numerical callers share the
[PBS submission owner](prototype/autotqft/execution/PBS.md#project-wide-submission-boundary).
Keep site configuration and allocation/recovery semantics common; separate
scientific environments and host grants do not justify domain-specific cluster
managers. An idle observation is not atomic admission. Qualify concurrency at
the shared scheduler boundary without adding a second scheduler in the project.

Follow [Install and operate](docs/INSTALL_AND_OPERATE.md). Typical setup:

```sh
source .autotqft/env.local
export PYTHONPATH=prototype
```

For external theory research, follow the [direct-execution boundary](docs/INSTALL_AND_OPERATE.md#direct-theory-research-execution):
reuse the selected private environment in the actual child, execute decided
deterministic stages together, and return useful results with original evidence
available on demand. Do not add a second launcher or infer shared-host defects
from a native/direct caller failure.

When creating or changing a numerical environment, follow
[numerical environment setup](docs/INSTALL_AND_OPERATE.md#numerical-environment-setup).
The setup agent verifies the actual compute host's math-library linkage and
thread configuration as well as package versions and numerical controls.
Research normally reuses that qualified environment; C does not qualify it.

The local environment, external-source paths, depots, caches, sysimages,
credentials, and provider settings are machine-local and never committed.
Apply the repository-wide [local configuration boundary](docs/PRIVACY_AND_INFORMATION_POLICY.md#local-configuration-boundary):
account/profile names, their selection order and concrete host settings stay in
local configuration, including when preparing reports, task records, agent
instructions, output names, handoffs or remote configuration. Shared examples
use placeholders and runtime configuration interfaces.

## Validation

Choose execution by measured or bounded workload and the property being checked,
not a numerical/theory module label. Known-light, bounded development tests,
including common numerical controls, run locally in a suitable environment.
Heavy or growing computations and tests requiring remote runtime, scheduler or
data qualification use authorized remote resources. Follow the
[test execution boundary](docs/INSTALL_AND_OPERATE.md#choosing-test-execution);
do not turn cluster availability into a prerequisite for ordinary local checks.

Run focused tests for the exact changed proposition. Structural checks:

```sh
"$AUTOTQFT_PYTHON" -B scripts/source_lifecycle_inventory.py --check
```

Ordinary development gate:

```sh
./scripts/prepush_suites.sh
```

Only G0/G1 is automatic. G2--G6 requires an explicit proposition, assurance,
archive, milestone, or release scope. The shell gate owns its executable
sequence; [governance](docs/REPOSITORY_GOVERNANCE.md#gate-applicability-contract)
owns layer selection. Review changed propositions and dependencies directly;
do not duplicate the command list or pin literal test-wrapper source.

The default gate is the small common selection. Select `--theory`,
`--fullchain` and `--numerical` independently for the affected scientific
responsibilities; `--theory-regressions` expands the theory program tests.
These options may be combined without repeating shared checks. Preserve all
needed regressions and adverse controls; neither a common pass nor a slow-test
label excuses affected-domain validation. Do not rerun every domain on each
unrelated push or use research campaigns as a generic development gate.

Review CI and development-gate changes for scope and whole-run cost as well as
correctness. Follow the [bounded-work rule](docs/REPOSITORY_GOVERNANCE.md#bounded-ci-and-gate-work):
cache failures must not widen the declared work, and relevant cold-cache,
repeated-update and retry behavior needs measured qualification. Reuse unchanged
validation; do not turn that review into another automatic test battery.

Accept numerical scientific-core deliveries only with relevant real-agent E2E
evidence, actual computation and affected consumer use, as specified in the
[numerical receiving rule](docs/FULLCHAIN_PARALLEL_WORK.md#real-e2e-acceptance-of-numerical-scientific-deliveries).
Keep this receiving obligation separate from routine pre-push and CI checks.

A gate pass proves only its declared proposition. It does not mint a milestone,
release, external-union result, writer state, or product authority.

## Long computations

When starting or handing over external theory research, explicitly provide the
[remote execution handoff](docs/INSTALL_AND_OPERATE.md#remote-execution-handoff-for-theory-research)
if a cluster route is configured. A profile or a link to an old campaign does
not teach the researcher to submit, observe and read results. Keep actual site
choices private, reuse qualified setup, and preserve the selected host's grants.

### Classify before launch

Read the execution host's actual allocation and explicit local configuration;
there is no repository-wide memory amount or reserved fraction. Capacity of a
shared pool applies to concurrent jobs together, not independently to each task.
Development-machine settings and historical benchmark profiles are not
production defaults, scientific rejection rules or process kill thresholds.
Review aggregate worker memory and growth; keep scientific validity separate
from resource availability. See the [resource policy](docs/INSTALL_AND_OPERATE.md#memory-budget-and-host-safety).
Within the authorized capacity, prioritize time complexity and complete-path elapsed time
over lower memory use. A measured space-for-time improvement is welcome;
do not sacrifice substantial time merely to lower an already safe RSS peak.

Treat a route as known-long when prior same-stage runs were long, it enters an
opaque/unbounded exact-algebra call, or it covers a large complete denominator.
Inspect prior logs, ledger/checkpoint, and transitive backends. A wrapper rename,
small public input, or “focused” label does not reset known wall-time evidence.
Roughly thirty minutes is an escalation reference, not a timeout.

### Frozen safe copy

Run known-long work from a clean immutable worktree or equivalent snapshot with
a fresh output root outside the checkout. Keep the primary `main` worktree for
development. Reuse a suitable immutable source and qualified environment before
creating another copy; each run still has an independent output root. The sole
snapshot for a known-long task must live under persistent local work storage; system temporary
directories are only for bounded disposable gates and probes. A machine reboot
must not erase the exact source snapshot needed to interpret or restart a run.

Before launch expose the exact commit, checkout, input, output, command,
expected terminal artifact, progress source, watcher, resume boundary, and
resource/concurrency budget. The checkout remains read-only while any worker,
verifier, replay, or terminal assembly consumes it. Inspect processes, working
directories, and terminal panes before cleanup.

Follow the [work-unit storage lifecycle](docs/INSTALL_AND_OPERATE.md#close-completed-work-without-retaining-every-working-copy):
creators own temporary material and receiver dependencies; retain scientific
evidence and recoverable actual source, not every expanded checkout or transfer.

### Visible durability and monitoring

For local work outside a batch scheduler, run the computation itself in a
descriptively named `tmux` session; name its `compute` and `progress`
panes/windows. Running only the controlling client in `tmux` is insufficient.
For batch numerical work, the compute-side scheduler must own the driver and
solvers independently of agent/SSH lifetime, inference availability and credits.
Declared deterministic stages must progress without agent heartbeats or LLM
calls. See the [numerical execution boundary](docs/design/numerical-input.md#execution-lifetime-and-backend-choice).
Remote-access waiting belongs to the existing caller, not repeated model turns.
Keep its operational handoff separate from agent-selected scientific pauses;
probe at a fixed short interval without inference or growing network backoff.
On recovery inspect original jobs and files
before any uncertain action is repeated. Preserve native diagnostics for operator
repair, and keep access loss separate from scheduler state and scientific failure.
Use a qualified executor for long automatic numerical work; a synchronous
tool-owned subprocess alone does not satisfy this requirement. The repository
has no generic durable supervisor.
`tmux` protects against client/session loss, not host shutdown or reboot; after
a host interruption, audit terminal artifacts and the declared resume boundary
before starting any replacement worker.

One watcher observes one worker. It is read-only: it does not launch, stop,
resume, validate, or supervise science. A numerical agent may use those
observations to request authorized actions through the separate
[job-control boundary](docs/design/numerical-input.md#live-supervision-and-interventions);
the watcher itself remains passive. Keep monitoring dynamically paced and
report meaningful changes, not repetitive liveness spam.

### Observability-before-launch

Qualify a new or materially changed progress path with a small representative
input and fake failure before its first known-long use. Reuse that qualification
for unchanged paths; a previously uncomputed size does not require another
pilot, cost trial or observability test. Require:

- pre-call and return/failure events for each expensive transition;
- exact completed/total for finite loops;
- phase plus basis/queue/degree/native-protocol movement for opaque algebra
  where available;
- exact input/output sizes and elapsed time on return; and
- unchanged scientific bytes when observation fails.

Never invent a percentage or ETA. An hour-scale silent phase is an escalation
signal for the next implementation, not proof of a hang and not an automatic
kill rule. Do not hot-patch a running frozen task.

### Conservative resume

Resume may skip only a whole independently validated and reopened unit under
identical scientific inputs, source, code/tree, dependencies/runtime, rules,
and denominator. Never persist partial Newton iterations, Singular bases,
compiler staging, or verifier state merely to save time.

Completed compiler/verifier artifacts can be immutable downstream inputs.
Completed retained results and databases are outside attempt-resume policy.

### Concurrency

Theory, numerical and full-chain callers share the same cluster submission,
observation and job-control implementation in `autotqft.execution.pbs`. Execution
policies supply ordinary resource and placement requirements; do not implement
role-specific schedulers or make the shared executor classify scientific tasks.
Keep policy and site configuration separate from mathematical/solver code.
The shared execution session maintains the common cluster implementation and
one operator-owned local configuration authority shared by all scientific
sides, not editable copies per lane/worktree. Scientific owners define their
policies and qualify callers.
The [theory execution policy](docs/INSTALL_AND_OPERATE.md#theory-environment-setup)
does not impose its sharing exceptions on numerical or full-chain work.

Concurrent work needs independent output roots, distinct scientific purposes
and aggregate resource headroom under the selected execution policy. Distinguish
estimated demand, admission reservations, physical occupancy and enforcement.
Suitable immutable source and environments may be shared read-only; a separate
checkout per job is unnecessary. Native PBS owns queueing and allocation, not
an owner approval queue or a second project scheduler. Whole-host admission is
per physical host, not a restriction of the entire project to one host. Resource
estimates, exhaustion and unavailable observations are not scientific rejection.

## Delegation

Every development subagent must use model `gpt-6-astra` with reasoning effort
`max` (the requested `gpt-6-astra-max` configuration). This applies to all
delegated development, review and validation tasks, including nested subagents.
It does not authorize delegation where the scope rules below do not permit it.

Set `model: "gpt-6-astra"` and `reasoning_effort: "max"` explicitly whenever
the spawning interface permits overrides. A full-context fork that only
inherits settings is allowed only when the parent's effective model and effort
are confirmed to match. Otherwise use an explicitly configurable fork with
the required task context, or continue locally. Never assume a default or
silently substitute another model or lower effort because a task is small,
credits are limited or the required model is unavailable. A different setting
requires an explicit user instruction. Carry this rule into every development
handoff; existing sessions and other worktrees do not automatically reload it.

Scientific development belongs to three context-bearing sessions: theory,
full-chain integration and numerical methods. The user-assigned shared execution
session owns bounded common execution/runtime deliveries under the
[session agreement](docs/FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation).
It carries diagnosis, implementation, validation and delivery preparation for
those units; full-chain retains scientific workflow and role-exposure ownership.
Keep each coupled change with its owner and review shared-consumer handoffs;
development context is not permitted input to a blind scientific role.
Public contracts may evolve through the agreed proposal and acceptance boundary;
category-semantic changes need theory co-review. Record method delivery,
consumer integration with its accepting commit, and publication separately.
Do not create subagents to fill capacity, split one coupled edit, or compensate
for a long computation.

Delegation is appropriate only for a bounded independent task: separate
read-only external reproductions, an exact-byte audit, or a small isolated
module/contract. Before delegation state immutable inputs, permitted files,
expected outputs, authority, tests, and whether heavy work is allowed. Avoid
overlapping edits and use an isolated worktree when an authorized delegated
edit needs one.

The project Codex defaults are in [.codex/config.toml](.codex/config.toml).
Defaults are not an enforcement lock: explicit launches and custom agent
profiles must also comply. This rule does not authorize delegation, change
permissions, or select models for the project's scientific proposal experiments.

Scientific agent runs default to `gpt-6-astra` with effort `max` for every role,
independently of the selected host. Explicit CLI or machine-local
configuration may select another model/effort; never silently downgrade after
an error. Keep credential and provider configuration local, and retain actual
effective model/effort in run evidence. Existing DSH runs use the shared launcher;
scientific operations and products do not acquire a host-session dependency
from that choice. Qualify the selected host's actual research and recovery path.
See the existing DSH
[operating interface](docs/INSTALL_AND_OPERATE.md#local-codex-login-for-model-tests).
These configurable scientific defaults are distinct from the development
subagent requirement above. Frozen experiments retain their declared models.

The main workflow reviews exact bytes, reruns focused checks, and performs
integration. Worker status is never acceptance evidence.

For theory reconstruction, follow the
[research/DSH boundary](docs/design/theory-development-execution-plan.md#theory-research-and-the-dsh-adapter)
and [shared adapter coordination](docs/FULLCHAIN_PARALLEL_WORK.md#shared-host-adapter-changes).
Preserve useful host services and actual method research; neither inheriting
the whole Worker protocol nor building a replacement runtime is the goal.

## Documentation

Follow [Documentation policy](docs/DOCUMENTATION.md):

- `STATUS.md` owns current facts;
- `docs/ROADMAP.md` owns order and milestones;
- `docs/ARCHITECTURE.md` owns live module/language ownership;
- `docs/INSTALL_AND_OPERATE.md` owns commands;
- `PROJECT_CONTINUITY.md` owns durable lessons;
- task events belong in the ledger; and
- detailed dated results belong in reports.

Replace obsolete current prose. Do not prepend successor or override blocks.
Historical ADRs and reports retain then-current paths and conclusions.

Before publication run stale-path, link, privacy, lifecycle, documentation,
and exact outbound-diff reviews.

## Privacy and publication

Keep category/theory science and repository-wide reconstruction in separate
publication heads and PRs from numerical/full-chain increments. Publish each
complete responsibility with its necessary shared-consumer adaptations; scope
follows responsibility rather than directory names. Do not restore obsolete
interfaces solely to split a coupled theory cutover. Follow the
[PR scope boundary](docs/FULLCHAIN_PARALLEL_WORK.md#pr-scope-boundary) for owner
agreement, fixed sources, validation and independent review of the actual head.

Do not persist credentials, personal paths, private endpoints, raw conversation
content, or unnecessary host/process details. Run the privacy self-test and
scan only changes relative to main. This is the repository-wide development
policy: cache absence, changed scanner rules and retries must never trigger a
full-tree or full-history scan. Retain incremental caches within that boundary;
main pushes use the previous main tip. Inspect outgoing content and filenames for local configuration that
the scanner cannot recognize. If sensitive content enters history, a later
deletion commit is not remediation; repair the affected history and rotate
credentials where needed.

Create a local commit only for one coherent focused-tested change. Inspect
staged and outbound bytes. Push only at a reviewed milestone through the
repository's Git hooks and safe publication procedure. Product L0/L1/L2,
trust/signatures, writer activation, and database release require separate
explicit human decisions.
