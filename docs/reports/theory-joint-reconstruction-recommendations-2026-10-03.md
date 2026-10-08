# Theory recommendations for joint repository reconstruction

Receiving note (full-chain): three links into sections present only in the
reviewed theory draft are written as source references in this copy. The
recommendation content is unchanged; the joint plan owns the coordinated
target, and receiving this report does not import that draft implementation.

Date: 2026-10-03. Author: theory development session. Recipients: full-chain
integration and numerical methods sessions, with the project maintainer.

**Recommendation for discussion, not an approved repository layout or completed
refactor.** Agree the repository-wide responsibility map, dependency directions,
scientific-product ownership and incremental receiving boundaries now, while
the three owners continue their independent reconstruction. Extend the existing
[joint P1-R plan](../design/fullchain-p1r-replacement-plan.md); do not introduce a
fourth research system or a new reconstruction harness.

This report supplies theory's position and concrete review questions. It does
not change another session's plan, public API, release scope, source-count
constraint or worktree. After agreement, the existing architecture and roadmap
should own the resulting structure and order; this report remains the dated
decision input. The [session agreement](../FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation)
continues to assign implementation and receiving responsibilities.

## Evidence and limits

The review used local source and maintained working drafts, not a new remote
review or an acceptance test:

| Material reviewed | Observed state and limitation |
| --- | --- |
| Theory at `f2bbe6c76`, with the subsequent local scope clarification | The minimum mainline (theory draft, `docs/design/theory-development-execution-plan.md#minimum-mainline-scope`) selects shared mathematical operations, independent products and actual caller cutover. The preceding three repairs and passing gate are inheritance evidence; the ordinary `validate_candidate -> evidence.finite_symmetry.run_real` control chain has not been rebuilt. |
| Full-chain at `3fd8be078`, with its working joint-plan and lattice-design drafts | The joint plan already maps owners and receiving. Its theory section still records the earlier bounded return rather than the newly selected control replacement. The lattice draft selects a research-control rebuild while leaving concrete APIs and source organization open. |
| Numerical methods at `9b2099195`, with its working architecture and implementation | The numerical replacement separates research decisions, computation, C execution and retained states. The new `autotqft.numerical.ed` source exposes direct solve/save/load operations. This inspection does not independently qualify that implementation or its consumer cutover. |
| Current theory-tree package and caller inspection | `realization/` contains lattice research, numerical methods/execution, result readers, comparison and feedback. `lattice/` already supplies mechanical physical-model definitions. These are migration seams, not proof that all their code is redundant. |

The head identifiers locate the committed baselines; they do not claim that
the reviewed working drafts are contained in those commits. No draft is
received merely by reading it. The in-tree joint-plan copy also predates some
owner changes. Reconcile the actual owner versions when agreeing the plan,
rather than copying one session's older file over another's work.

## Scientific boundaries to preserve

The project builds three cooperating research systems and reusable scientific
tools. Theory agents can invent constructions, decompositions and algorithms;
lattice agents develop microscopic models and accumulate construction
experience; numerical agents select useful calculations and interpret empirical
evidence. These roles do not imply identical implementations or a shared memory
service. Scientific research qualifies and improves the framework, without
requiring every interesting research problem to become a release task.

Preserve complete N/F versus complete N/F/R, exact coordinates and genuine
multiplicity, qualified theorem premises, independent checking and typed
nonresults. Category validity, identity, novelty, conditional TQFT predictions
and physical realization are distinct claims. A supplied presentation failing
does not prove that no category exists. A numerical failure, unavailable
interpretation or target mismatch likewise has only its declared scope.

The minimum-design principle concerns a clear, usable whole chain. It does not
require deleting capabilities, flattening distinct responsibilities, minimizing
human participation or making every unit smaller. Preserve necessary extension
points and independent assurance. Retire a predecessor when its responsibility
is obsolete or covered by the qualified replacement, not because its directory
is large or its file count is inconvenient.

## Proposed repository structure

Organize the maintained scientific implementation primarily by domain, with a
thin cross-domain workflow and external adapters. The following is a placement
sketch, not a decision to create every directory or immediately rename packages:

```text
autotqft/
  theory/          exact category mathematics, research and category products
  lattice/         physical-model definitions and construction research
  numerical/       solving, measurement, numerical research and compute jobs
  workflow/        cross-domain receiving, comparison and research feedback

integrations/      provider and external transport adapters
tests/             scientific, operation-boundary and necessary whole-path checks
docs/              current design/operation guidance and separate dated records
scripts/           development and operational entry points
```

The package root may remain at its current location during migration; choosing
`src/` and consolidating tests are packaging decisions, not prerequisites for
the first responsibility cutover. Native mathematics belongs to its scientific
owner even if build constraints require a separate physical source directory.
Do not split ownership into parallel Python and Julia frameworks or bundle a
language-wide rewrite. Keep justified exact/native kernels and established
numerical libraries behind their actual operations.

Within each domain, separate research decisions from reusable operations and
scientific data where the callers require it. This does not prescribe matching
subdirectories, class hierarchies or a common agent protocol across all three.
Retained experimental programs remain research products unless explicitly
qualified and adopted; their existence does not require an installed tool entry.

| Existing responsibility | Proposed destination and important limit |
| --- | --- |
| Theory `search`, `completion`, `verification`, `identity` and scientific evidence | Cohesive theory ownership with the selected control-path cutover (theory draft, `docs/design/theory-development-execution-plan.md#concrete-inheritance-and-control-path-cutover`). Preserve qualified mathematics, not all historical orchestration or packaging. |
| Mechanical definitions in `lattice/` | Keep a small public physical-model surface usable by lattice construction and numerical tools. Importing these definitions must not load a lattice research session, model provider or numerical solver. A separate shared-definition package is an option only if the actual dependency trace justifies it. |
| Lattice research currently under `realization/` | Lattice domain: question/candidate selection, construction tools, useful research records and local revision. Distinguish these decisions from cross-domain handoff and target comparison. |
| Solvers, measurements, state readers and C execution currently under `realization/` | Numerical domain: retain its qualified methods, direct operations, resources and compute lifetime. C remains maintained by numerical methods; it is not absorbed into a new general agent supervisor. |
| `category_input`, supplied-witness interpretation and other cross-domain readers | Scientific producers own their data/proof meaning and public reads. Full-chain owns exposure and receiving; theory owns categorical interpretation and numerical methods co-reviews physical conventions. Exact file placement follows these interfaces, not a blanket move of all adapters into one domain. |
| `study_handoff`, target comparison and cross-domain portions of `research_loop` | Workflow connects public operations and original products. It does not reproduce category verification, numerical evidence checks or either domain's research strategy. |
| DSH/provider launch and transport | External integration boundary, retaining role isolation and necessary continuation. Scientific operations and records do not depend on provider transcript formats. Existing infrastructure may be reused or replaced after the affected caller review. |

This is a proposed responsibility map, not a complete per-file move list. The
first joint decision should settle these directions; each implementation unit
then names its actual sources and callers. No new generic `core`, universal
context object, plugin registry or serialization platform is required by this
proposal. Share a primitive when it has a concrete consumer and one clear owner;
do not move domain semantics into a common package merely to remove an import.

## Dependencies and public scientific boundaries

Workflow calls domain operations; domain research uses its own tools and public
data; qualified tools call their mathematical or numerical libraries. A tool
must not require the workflow's Worker, session, transcript or mutable research
history to perform a supplied scientific calculation. Independent product
readers should not start the producer, rerun the calculation or require its
old control framework. Keep optional runtime dependencies off ordinary read
paths where they are not needed.

Public cross-domain calls are allowed. For example, full-chain can ask theory
to verify supplied exact data or perform a supported completion without
starting category search. Numerical tools can consume the physical-model
definition without receiving a category target. Scientific feedback can form a
cycle; that does not require circular imports or shared mutable agent context.

The initial boundary agreement needs only the following meanings, not a
universal message format:

| Boundary | Necessary content and authority |
| --- | --- |
| Theory to consumers | Complete N/F or N/F/R, exact conventions, original proof and applicable construction information. Identity and supplied-witness physical interpretation remain separately scoped; neither is invented when absent. |
| Lattice research to numerical research | Explicit physical model, selected research question, permitted history and actual resource authorization. Target predictions and target-aware comparison remain outside the default blind numerical role. |
| Numerical research to consumers | Original states/measurements or their readable references, conventions, precision/coverage/applicability and empirical assessment. A finite observation is not an exact categorical certificate. |
| Cross-domain comparison and feedback | Declared target, original observations and justified comparison scope, followed by research feedback. A changed candidate or claim receives the checks appropriate to that new subject. |

Validate at the boundary that owns the input or claim, then pass checked values
within that operation. Preserve necessary independent reads and scientific
checks; do not introduce repeated hash/schema checks, current-code locks or
method self-certification. Existing byte binding of retained evidence remains
distinct from ordinary development compatibility.

## Scientific products and storage

| Product | Owner and ordinary reuse |
| --- | --- |
| Complete category DB entries and proofs | Theory; consumers use public original-result readers without a live search or fake constructor provenance. |
| Lattice models, analytical results and construction experience | Lattice research; preserve hypotheses, failures, applicable methods and evidence strength. A useful analytical result need not produce a numerical candidate. |
| Numerical states, measurements and empirical analyses | Numerical methods; preserve physical conventions and meaningful accuracy/coverage. Loading a state is separate from resuming its producing process. |
| Mathematical findings and reusable method source | Originating research domain; retain attribution, assumptions, evidence and recoverable source. Preservation does not install a method as trusted code or upgrade a conjecture to a theorem. |
| Cross-domain assessments | Workflow; refer to the original products and record the comparison, rather than copying producer databases or numerical states. |

These products need not share a store or schema. Keep each required original
once, with explicit references, source recovery and necessary environment
information. Running jobs retain their dependencies until collection/closure;
logs, staging, session state and checkpoints do not become permanent scientific
products by default. Apply the existing
[storage lifecycle](../INSTALL_AND_OPERATE.md#close-completed-work-without-retaining-every-working-copy).
Do not create a checkout or parent DB copy per research attempt.

Current `kb`, `sources`, `rings`, `symmetry` and proposal material must be
classified by scientific role, not treated as source code or disposable files
because of their location. This report authorizes no data relocation or cleanup.
Needed packaging conversions are scoped, checked and preserve originals; they
do not require perpetual compatibility with every historical workflow. M4
production DB activation, trust/signatures and release authority remain separate.

## Proposed implementation and receiving order

1. **Reconcile the joint target now.** Update the existing joint plan with the
   three current reconstruction directions, public-boundary owners and the
   proposed dependency map. Theory supplies its minimal mainline; full-chain
   resolves lattice/workflow responsibilities; numerical methods supplies its
   direct-operation, state and C boundary. Settle consequential shared-interface
   choices before dependent edits, without stopping unrelated owner work.
2. **Implement each owner's first complete path.** Theory changes shared
   complete-operation control and actual Worker callers. Lattice changes its
   selected research-intent/action/record chain. Numerical methods continues
   its direct solve/state/measurement/research path. Each uses qualified
   mathematics and tests changed assumptions, not the old framework wholesale.
3. **Receive usable boundaries incrementally.** Switch affected real consumers,
   test failures and original reads, and record the accepting source. Retire
   replaced live paths and exclusive procedural instructions when covered.
   Temporary development isolation must not become two permanent frameworks.
4. **Reconcile the combined repository.** Confirm remaining advertised science,
   independent assurance, method extensibility, direct use and actual feedback.
   Update all affected active documentation and dispose of temporary materials.
   Then make the already planned joint structural/scale decision from measured
   nonoverlapping outcomes, before release acceptance.

The existing scale constraints remain in force; this report neither waives
them nor establishes that the proposed structure will satisfy them. File moves,
test relabelling and another owner's partial pass are not contraction or joint
acceptance. Do not remove necessary science to meet a count. No new category,
complete R4 census, universal solver or novel phase is added as a refactor gate.

Reuse the current test runner and qualified evidence. Select changed-path checks
that show direct complete category verification/read, genuine-multiplicity
method failure/revision, lattice analytical work without mandatory numerics,
physical-input solve/state reuse without target leakage, and comparison-driven
revision with preserved subjects. These are acceptance scenarios for affected
boundaries, not a new mandatory campaign on every edit. A changed agent research
decision may need relevant live-agent evidence; unchanged kernels do not need
their entire historical studies repeated.

## Decisions requested from the other owners

| Decision | Requested owner response |
| --- | --- |
| Domain structure and dependency direction | All three: identify any concrete required dependency that the proposed map cannot express. Confirm responsibilities before deciding directory names; do not freeze current API packaging. |
| Lattice definitions versus construction research versus workflow | Full-chain, with numerical co-review: select the small shared physical-model interface and separate local research decisions from cross-domain comparison/receiving. |
| Numerical products and execution | Numerical methods: identify the public request, state/result reader and C operation boundaries ready for a receiving unit, and any open semantic changes. Full-chain names its affected consumers. |
| Category products and direct theory calls | Full-chain: identify actual reads/calls needed for lattice research and feedback. Theory preserves exact NF/NFR/proof meaning and supplies the control-path cutover; numerical methods co-reviews changed physical conventions only. |
| Joint-plan and documentation reconciliation | Full-chain coordinates the existing joint plan with both owner inputs; each owner reviews its scientific scope. Record agreement and later accepting commits separately. |

Implementation details internal to one domain do not require a three-session
vote. Agreement on this report would establish direction, not implementation,
qualification, receiving or publication. No new queued approval gate is created
for independent theory work; its next implementation remains the
first minimal-mainline cutover (theory draft, `docs/design/theory-development-execution-plan.md#finite-transition-to-the-first-release`).

## Delivery scope

This is a documentation-only theory recommendation based on bounded source and
design inspection. It does not claim a full scientific audit, independent
qualification of numerical/lattice changes, or a feasible final source count.
The report and navigation are checked locally; runtime tests are not rerun for
this document. No other worktree is modified and no PR, merge or publication is
performed. The existing owner packet links this report for cross-session review.
