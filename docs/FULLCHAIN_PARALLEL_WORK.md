# Full-chain working agreement

This is the current coordination entrypoint for full-chain development. It
assigns development ownership and explains how to deliver and close a change.
[Status](../STATUS.md) owns implemented facts; the
[roadmap](ROADMAP.md#parallel-category-to-lattice-development) owns priority;
[architecture](ARCHITECTURE.md) and the scientific designs own module boundaries.
The earlier C implementation instructions remain in this file's Git history
and its [qualification report](reports/numerical-execution-backend-qualification-2026-09-09.md).

## Objective and allocation

The scientific objective is to propose a lattice Hamiltonian whose low-energy
theory realizes a rigorously verified category's qualified TQFT interpretation,
then obtain finite-size evidence that supports, challenges or leaves that
interpretation unresolved, including evidence for another admissible theory.
Known verified categories suffice. Complete rank/ring enumeration and
new-category discovery do not block this work.

| Session | Current development branch | Ownership |
| --- | --- | --- |
| Theory | `main`, located through Git worktree metadata | Category/symmetry proposal, exact completion, verification, identity, and their refactoring/performance work. Deliver complete typed category data and evidence through public interfaces. |
| Full-chain | `research/lattice-construction-feedback`, from merged `0fd3954d` | Lattice proposal and G capability, F research workflows, comparison/feedback, shared numerical consumers, and integrated qualification/publication. Receive C/D deliveries and reconcile shared interfaces. |
| Numerical methods | `research/numerical-ed-release`, from delivery `e83c3cc6`; bounded C decisions remain in the [minimal review](reports/minimal-numerical-execution-review-2026-09-11.md) | Qualify standard Hermitian solvers, reliable adaptive subspaces, gap/coverage evidence and complete execution cost. Own numerical execution needs and proposed C corrections. Deliver shared-consumer changes for full-chain integration; preserve the physical contract and keep C a small job tool. |

These are development assignments. Full-chain owns the numerical agent's
shared research consumer, allowed inputs, history, comparison and feedback
connections. Numerical methods owns reliable solver, spectral/subspace, error
and measurement operations. A runtime numerical role selects concrete sizes,
methods, allocations and analyses; this does not transfer the whole research
framework to the numerical-methods development session.

The [input increment](ROADMAP.md#hypothesis-informed-research-implementation-order)
allows explicit hypotheses from initial numerical planning and retains blind
analysis as an optional control. The input, history, DSH and comparison changes
are implemented: explicit research hypotheses stay beside the unchanged physical
contract, and original versus alternative assessments remain separate. Frozen
`f5d87bfd` passes focused receiving, DSH integration and ordinary G0/G1. Actual
informed/no-packet episodes, a separate comparison and a bounded construction
follow-up complete and reopen; their final receiving is recorded in the
[increment report](reports/hypothesis-informed-research-2026-09-13.md). Full-chain
owns this boundary, with producer changes requested only for a concrete numerical
gap.
Numerical `4c25e384`'s proposal for a staged disclosure default is a separate
policy decision; this implemented route permits hypotheses from initial
planning. Joint competing-q gap/splitting and reliability requirements are
received without adding a GSD classifier.
Supplied hypotheses do not establish numerical correctness or phase identity.
A context-bearing development session cannot substitute for a blind scientific
role, and deleting hypothesis text cannot make prior informed research blind.
No central runtime agent is required. Qualified deterministic policies may make
their declared adaptive choices without an LLM at each step.

`review/c-df-execution` was the temporary C compatibility handoff for the
accepted D increment. Its independent development role is closed; the original
controls, findings and source dependencies remain retained. Further
execution-method work belongs to the numerical-methods session; the full-chain
session retains shared-consumer integration.
An additional branch/session is used only for an independently assigned task.

Concurrent category/TQFT development stays separately owned. Locate its active
checkout through Git metadata and follow the
[tracking rule](../PROJECT_CONTINUITY.md#track-concurrent-theory-development).
Use public interfaces and complete compatible evidence; preserve its working
source and computations. Complete N/F does not supply missing braiding or
establish a modular physical TQFT.

The branch names above identify responsibilities, not interchangeable source
versions. Read each owner's task and exact source baseline before making a
change. A review checkout containing copied D code is not evidence that D has
been committed or accepted into the shared branch.

## Starting and closing work

Follow the [development-source discipline](../PROJECT_CONTINUITY.md#keep-development-branches-and-run-snapshots-distinct).
Start new shared-consumer work from a selected reviewed commit of the active
integration branch. New theory work follows its own owner. Do not start another
full-chain task by copying an old checkout's entire dirty tree.

Each handoff supplies the information needed to review the actual change:

- the exact base commit and any inherited dependency patch or source manifest;
- the task's own changed files and proposed shared-consumer edits;
- focused checks, retained failure cases, limitations and evidence locations;
- any live worker or runtime dependency that still needs the source path; and
- the receiving branch and task events that need replay through the ledger writer.

Prefer focused commits on the declared baseline. For the existing uncommitted
handoffs, compare against their supplied baseline and preserve the original
source while integrating only the owned delta. `git diff HEAD` includes copied
inherited work and must not be mistaken for that delta. Shared-file conflicts
are resolved on the integration branch, retaining already reviewed behavior.

The receiving session reviews the delivered bytes and checks affected consumers.
Record the accepting commit and qualification in the existing task/report.
Then close that development delivery: subsequent work uses the accepted
baseline, rather than continuing to accumulate changes in its old source copy.
Do not merge independent ledger files verbatim; replay relevant event bodies
through the existing writer without duplicating already represented events.
A source handoff, integrated qualification and publication are distinct states.

## Current handoff boundaries

The [finite-space ED receiving review](reports/numerical-ed-release-receiving-2026-09-12.md)
accepts numerical `e83c3cc6` through the existing shared consumers. Explicit
states, ordered products, finite TEE/MES and conditional modular measurements
retain their physical and spectral assumptions. The full-chain session receives
these tools; continuing solver, sector/archive and measurement qualification
belongs to the numerical methods session. Current and completed research runs
keep their original frozen sources.

The numerical owner delivers the bounded [requested-count increment](reports/native-hermitian-requested-count-2026-09-10.md): an explicit optional PRIMME boundary, partial-return handling, native work units and qualified precision controls. Full-chain receives the small shared option/source-binding delta through its existing entrypoint. The [expanded numerical qualification](reports/parallel-matrix-free-policy-2026-09-11.md) rejects a universal PRIMME cutover because it loses previously verified useful subspaces. The existing default and bounded fallback remain; future policy changes must compare every required subspace and complete cost.

The same owner maintains the [local C parallelism increment](reports/local-numerical-parallelism-2026-09-10.md).
Numerical methods supplies actual solver context and workloads; full-chain
reviews the delivered C changes against the shared workflow. The
[minimal receiving review](reports/minimal-numerical-execution-review-2026-09-11.md)
retains resource-accounting, submission and observation corrections without a
cross-job queue or persistent inference service. Full-chain remains focused on
the lattice proposer and scientific workflows. Numerical agents review solver output/logs; full-chain consumes their
outcomes. C process sampling and due reminders are not scientific review.
Implementation `26ebf682` passes the focused and receiving checks; no queue or
LLM service is a pending C milestone. The separate D delivery `4f6a4cfd` arrived
as concurrent cherry-pick `cea285bf`; combined consumers and G0/G1 pass on
`ae104718`. Its larger physical evidence needs a separate receiving review
before scientific comparison and lattice proposer feedback.
Shared receiving includes trusted thread-grant propagation, diagnostic CPU-time
accounting and removal of forced single-thread overrides. Actual small-kernel
and concurrent ED measurements qualify those changes. The full-chain owner
retains study-entry and dependency scheduling ownership; no second physical
contract or alternate full-chain writer is introduced.

Numerical methods owns scientific tests and the producer's public-interface
contract: real option invocation, bound outputs, reopening, and explicit
unresolved/failure semantics. Selected real ED controls exercise its C adapter
for allocation, concurrency, monitoring and collection. C is not a default
dependency of method development or ordinary numerical tests. Full-chain owns
receiving tests from planning through execution/collection, analysis, size
comparison and feedback, including structured result delivery and input
isolation. Reuse representative inputs and immutable outputs across these
tests; do not duplicate the full workflow or all expensive solver experiments.
An experimental method can be developed independently, then reach the existing
public consumer as an explicit option with scoped evidence. Interface changes
need producer-side contract tests and receiving-side workflow tests before
claiming integrated capability; neither side alone establishes both claims.

The [combined numerical receiving review](reports/numerical-methods-receiving-2026-09-10.md)
records the exact finite-size, Majorana reference-count and double-arithmetic
increments received from the independent numerical session. Shared consumer,
source-closure, scheduled-assessment and historical-read checks and ordinary frozen G0/G1 pass on `fda7d1fe`. The physical contract and default solver
policy are unchanged. Subsequent numerical development belongs to the
standard-block-policy and physical-vector-cost tasks, with separate receiving
review before shared cutover. Existing source patches and original producer
qualifications remain retained as evidence.

C remains a small tool/harness boundary. Numerical methods owns scientific
requirements; full-chain owns review and integration of delivered changes to
shared consumers. See [current C
status](../STATUS.md) and the [receiving order](ROADMAP.md#parallel-category-to-lattice-development).
The public execution interface can evolve through those deliveries without
moving numerical planning into the lattice proposer or extending the physical
contract. Preserve original request/job/result attribution, historical-read
limits and the private raw-request boundary, already qualified by the
[execution-provenance correction](reports/numerical-execution-provenance-2026-09-09.md).
Its old `fix/numerical-execution-provenance` source is a completed delivery;
its branch head alone does not contain that uncommitted correction. Earlier
controls retain their original scope while the new design is reviewed.

The [adaptive D delivery](reports/adaptive-low-energy-manifolds-2026-09-10.md)
and [C compatibility review](reports/c-adaptive-execution-compatibility-2026-09-10.md)
are accepted in merged PR #36 (`c082fc8f`). C contributes two test overlays and a
report over the exact D baseline; the inherited D implementation is transferred
once. The [receiving review](reports/adaptive-study-integration-2026-09-10.md)
records source comparisons, affected consumers and unchanged historical reads.
These bounded deliveries are closed. Further C/D work starts from the accepted
shared baseline in the numerical-methods session, with a separately selected
proposition; their qualification does not complete F.

The next [adaptive-window delivery](reports/adaptive-window-qualification-2026-09-10.md)
is accepted at full-chain commit `1c55b4bd`, after exact source comparison,
207 combined controls, unchanged historical/current F readers and frozen G0/G1.
Use the latest accepted receiving source for subsequent numerical-method work.
The original
`research/numerical-methods` source is retained as delivery evidence; do not
mistake its older branch head or dirty delta for the shared accepted baseline.
The [receiving report](reports/research-retrieval-and-evidence-loop-2026-09-10.md#numerical-methods-receiving-review)
separates this capability from F jobs produced on earlier frozen sources.

The local-space repair is received at `52582ffa` and its qualification closes
at `d84298ae`. The subsequent finite-size and Majorana reference-count deliveries
are included in the combined receiving review above. Further standard-solver,
physical-workspace and C execution changes require their own receiving review;
do not treat accumulated dirty worktrees as one accepted delta. Neither
reference counting nor conditional extrapolation alone supplies a feasible
larger F study or a microscopic phase result.

F retains its qualified resource preflight, working-column accounting,
geometry/size requests, original failures and frozen blind analyses. Further
D integration must preserve these consumers. The
[finite-size study report](reports/finite-size-geometry-study-2026-09-10.md)
records the current scientific limitations. A successful C job or a converged
returned frame does not establish complete spectral coverage or a phase.

## Retained source copies and computational dependencies

The following earlier branches no longer select new full-chain development:

| Retained branches | Role |
| --- | --- |
| `integration/category-realization-loop`, `research/proposer-algebra-ablation` | Earlier full-chain/E/G delivery sources. Their inherited dirty files require comparison with the accepted publication snapshots, not a new wholesale merge. |
| `research/numerical-execution`, `research/low-energy-ed` | Original C and D delivery sources, superseded for development by the current owners above. |
| `research/low-energy-manifolds`, `research/numerical-methods` | Completed earlier D deliveries; new method work uses the current numerical branches above. |
| `fix/numerical-execution-provenance`, `review/c-df-execution` | Completed C correction and compatibility-review sources accepted by the active integration branch. |
| `integration/fullchain-checkpoint-20260909`, `integration/theory-publication-20260909`, `integration/lattice-contract-main`, `integration/category-lattice-ed` | Historical publication/review checkpoints already included in local main. |

Retiring a development role does not make its directory disposable. An old
checkout can host a Python environment or DSH dependencies used by newer
runs. Inspect those references and active processes before moving or removing
it. Keep local dependency locations and the physical worktree inventory in
ignored local coordination records; they are not portable repository settings.
No directory removal is part of this working agreement.

Detached worktrees under persistent work storage are calculation, validation
or review snapshots. They are not additional development owners. Preserve
sources needed by running tasks, retained evidence, archive readers or runtime
links. Commit ancestry, a clean working tree and an ended terminal session do
not by themselves establish that a snapshot is removable. Long work follows
the existing [safe-copy rule](INSTALL_AND_OPERATE.md#safe-copy-rule).

## Scientific and execution boundaries

The [numerical input design](design/numerical-input.md) and
[numerical research contract](design/first-round-numerical-protocol.md) remain the
contracts. C owns accepted-job lifetime, resource admission, inspection,
controls and collection. D and the numerical policy own solver choices,
convergence, coverage, low-energy gap assessment and adaptive state/subspace
selection. Numerical agents choose and assess studies under those contracts.
Lattice proposal does not acquire those responsibilities.
Reuse the reviewed implementation, including hu's qualified source where
applicable, before adding another mechanism.

Numerical qualification addresses internal manifold splitting, exterior gaps
and their numerical uncertainty, while distinguishing the number of computed
states from the dimensions of candidate low-energy subspaces. Window growth,
degenerate-state and omitted-state checks must support these assessments;
unresolved isolation, coverage or competing dimensions remain explicit.
Neither the target category nor its expected GSD chooses either count. The
retained 3-by-3 convergence/cost case is one qualification input. The method
objective applies across its declared domain; a completed case does not alone
establish this reliability or a thermodynamic gap/GSD claim.

Development sessions may know the scientific target. The numerical planning
and initial-analysis roles must run in fresh isolated contexts with only
physical inputs and permitted blind history. Target-aware comparison follows
frozen blind evidence. Proposer feedback cannot rewrite that evidence or
control database admission. Neither DSH nor an integrator acquires scientific
acceptance authority from its operational role.

The compute-side scheduler owns admitted work independently of agents,
provider access and network connections. No observer may silently resubmit,
retune or cancel it. Use the existing execution controls and preserve failed,
unknown, refused and unresolved outcomes. Tests use reasonable bounded sizes;
scientific studies have separately justified allocations.

All repository text is English. Local credentials and provider configuration
stay outside Git and delivered source. Any authorized development subagent
must use `gpt-6-astra` with `reasoning_effort: "max"`; follow
[AGENTS.md](../AGENTS.md#delegation) for whether delegation is appropriate.
This agreement neither requires subagents nor creates another agent hierarchy.
