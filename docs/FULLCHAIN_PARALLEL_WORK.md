# Development sessions and full-chain handoffs

This is the working agreement for three long-lived development sessions:
theory, full-chain integration and numerical methods. It owns coordination and
handoff requirements, not a second status or release record.
[Status](../STATUS.md) owns implemented facts; the
[roadmap](ROADMAP.md#parallel-category-to-lattice-development) owns priority;
[architecture](ARCHITECTURE.md) and the scientific designs own module boundaries.
Earlier C implementation instructions remain in Git and the
[backend qualification report](reports/numerical-execution-backend-qualification-2026-09-09.md).

## Objective and allocation

The scientific objective is to propose lattice Hamiltonians for qualified
TQFT interpretations of rigorously verified categories, then obtain finite-size
evidence that supports, challenges or leaves those interpretations unresolved,
including evidence for other admissible theories. Known verified categories
suffice. Complete rank/ring enumeration and new-category discovery do not block
this work.

| Development session | Responsibility | Handoff and excluded authority |
| --- | --- | --- |
| Theory | Category/symmetry proposal, exact completion, verification, identity, retained evidence, and their scientific/performance/refactoring work. | Complete typed category data and scoped evidence through public readers; no implicit physical TQFT interpretation. |
| Full-chain integration | Develop the lattice proposer's autonomous construction research, tools and consequential method evolution; organize F studies, comparison/feedback, public-input receiving and shared-consumer integration. | Research loops preserve independent checking and original evidence. Checked physical inputs enter isolated numerical roles; development context is not an undeclared input. |
| Numerical methods | ED/DMRG solvers, convergence, spectral coverage, state and measurement semantics, numerical research judgment, complexity reduction and performance; minimal C job/resource tools and durable execution. | Coherent numerical capabilities include affected direct consumers, applicability and validation. Full-chain independently reviews shared integration; category meaning requires theory co-review. |

These are development assignments. Full-chain owns the numerical agent's
shared research consumer, allowed inputs, history, comparison and feedback
connections. Numerical methods owns reliable solver, spectral/subspace, error
and measurement operations and their direct consumer semantics. A runtime
numerical role selects concrete sizes, methods, allocations and analyses.
The three development sessions do not determine the number of scientific
agents or merge their context and checking boundaries. Development builds and
qualifies those capabilities; it does not substitute its own research answers
for the isolated scientific roles.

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

E/F/G coordination belongs to full-chain; C/D capability maintenance belongs
to numerical methods. The temporary independent C compatibility review is
closed after its accepted handoff. It does not become a fourth permanent session,
and its closure does not retire execution capability. Full-chain integrates
the connection of C/D to research workflows, shared consumers and historical
readers. A separate task or checkout is used only for a bounded independent need.

Receive a complete useful capability or repair, rather than integrating every
intermediate commit. Numerical and theory development can continue while
full-chain develops lattice proposer construction, feedback and method reuse
on an explicitly selected usable baseline. A pending delivery blocks only
work that requires it. Known defects retain their restrictions; an older
acceptance does not make an affected operation safe. Receiving remains a
bounded responsibility alongside lattice proposer research, not its replacement.

For actual F studies, isolated numerical roles select concrete sizes and
methods, schedule solves and perform initial analysis using permitted physical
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

Full-chain coordinates acceptance and shared-consumer integration. Changes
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

## Starting and closing work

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
per-commit report is required. A new or resumed session reads this agreement
and the current status/roadmap before using a delivery. Updating one checkout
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
[source lifetime rule](INSTALL_AND_OPERATE.md#safe-copy-rule).
This requires no permanent review session, new controller or current-code lock
on completed scientific results.

## PR scope boundary

Category/theory iterations, including scientific-mainline advances and
repository-wide refactoring, use their own publication branch, head and PR.
Do not combine them with numerical-method or full-chain increments in one PR,
or carry unpublished category work into a numerical/full-chain PR. Scope follows
the actual work, not directory names: a theory-led repository refactor remains
a separate delivery when it touches shared files. Numerical and full-chain
changes may share a PR when they form one coherent reviewed delivery.

Start each publication branch from a named, reviewed published-main commit.
When a cross-side public-interface change has producer/consumer dependencies,
declare those dependencies and order separate PRs. After a prerequisite lands,
prepare the dependent publication head on the resulting main. Independent work
may continue in parallel. Local combined snapshots can qualify compatibility;
they do not authorize publishing a mixed scope.

Before each push for a PR, inspect both its commits and its full diff against
the intended base. Keep only the declared delivery and its necessary receiving
changes. Review and test the exact proposed head, including applicable E2E
checks; refresh affected validation when integration changes that head. A pass
on an earlier combined snapshot does not qualify a differently assembled head.
Preserve contributor credit and replay coordination events through their
existing writers when separating deliveries.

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
The three-session allocation remains in force. Theory's later receiving
commit `3557c453` qualifies remote main `5d24b312` together with its retained
theory changes; current baselines belong in [status](../STATUS.md), not in the
older PR milestone above.

### Theory category-input handoffs

Full-chain acceptance `e7b62804` covers two selected deliveries: optional
double-braiding information and the fixed untwisted S3-double public entry
with its complete category output. Both are included in PR #40, merged into main at `9d568e8f`.
This records development integration and publication, with scientific claims
retaining their original scopes. Current receiving is recorded in [status](../STATUS.md).

Construction-group/representation-module delivery `8b36b31c` is separately
accepted at full-chain commit `78dc9353`. It records exact dihedral and
S3-double group/module data in the original construction artifact and exposes
it through the same category input. Its implementation/control delta is
`completion/representations.py`, `search/representation.py`,
`realization/category_input.py` and its test under `prototype/autotqft/`, plus
`prototype/fusion_realization_test.py`. The
[input design](design/category-proposal-input.md#additional-construction-inputs-and-scoped-relations)
states the representation recipes and strict role boundaries. All five whole
public paths preserve the original SPEC/primary/SP2 bytes and reach the actual
lattice task/worker; historical exports remain unchanged. The metadata's
check is a recorded-byte binding, not independent group/representation
verification, a fusion-space metric or a physical symmetry action. Earlier
S3-double support did not accept these later group/module data. The separate
receiving report at `78dc9353`,
`docs/reports/representation-construction-input-receiving-2026-09-15.md` in the
full-chain checkout, records all 130 original files /150,212,818 bytes unchanged,
five actual lattice reads/submissions and no reconstruction or subprocess.
All three selected handoffs have accepting commits and are included in main
through PR #40. Their original receiving does not establish improved lattice
research; completed reads need no new algebra.

The subsequent parent fusion-basis delivery `461230b2` is accepted locally at
`fa732519`. Full-chain now separately receives original-gauge child propagation
`19ef4289` and its public-reader dependencies `078a9226`/`f075c551` at
`b0e3035e` through the
[child receiving](reports/subcategory-construction-receiving-2026-09-16.md).
Actual public selection and lattice-worker reads preserve both original child
inputs, complete supplied channels and missing historical metadata. This is
consumer integration, not a new physical interpretation or a demonstration of
lattice construction usefulness. Other theory refactoring remains with its owner.

The existing fixed untwisted `Rep(D(S3))` is now also connected to public
finite search as `s3-drinfeld-double`, with one `{}` parameter. Work
`theory-public-s3-double-2umQ1xPW` retains two complete rank-eight results
(116 N /2,623 F /101 R each), one identity, ordinary verification, independent
C6 and two actual lattice receiving controls. The conditional double-braiding
center consists only of the unit. This introduces no ribbon, physical group
action, microscopic realization or novelty claim; its lattice workers are
mechanical interface controls. The public entry/output and their transfer to
the lattice proposer are accepted at `e7b62804`; the newer module enrichment
above is separate.

Theory delivery `279f1759`, subsequently rechecked through `cc01fbcd`, adds
optional `scalar_braiding` / `double_braiding` information to the existing
category input. The [input contract](design/category-proposal-input.md) and
[complete fixed-N/F experiment](reports/bounded-structural-selection-2026-09-13.md#fixed-fusion-and-contrasting-braiding)
specify its exact scope and evidence. Its five implementation/control files
are `backends/algebraic_products.py`, `search/scalar_subcategory.py`,
`search/stacked_scalar_test.py`, `realization/category_input.py` and
`realization/category_input_test.py`, all under `prototype/autotqft/`.

All four actual complete category exports, lattice tasks and worker proposals
pass local receiving and original-data reopening without executing a model,
constructor or native backend. Unsupported products leave the whole optional
diagnostic uncomputed; old inputs may omit it. This is neither partial category
data nor a physical symmetry, ribbon, modular or TQFT qualification. This
optional diagnostic is now accepted at `e7b62804`; unavailable arithmetic still
does not block category input. Receiving that view does not accept the later
construction-group/module record. No receiving branch, remote ref or completed
data is changed by this coordination update.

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

Numerical methods maintains accepted-job lifetime, resource admission,
inspection, controls, collection and supported recovery; full-chain integrates
their research-workflow and historical-reading consumers. Use the existing
[numerical execution contract](design/numerical-input.md#numerical-execution-and-scheduling)
and scoped backend qualification rather than starting another scheduler.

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
[safe-copy rule](INSTALL_AND_OPERATE.md#safe-copy-rule). Preserve independent
write roots and measured aggregate resource headroom.

## Context, scientific isolation and delegation

Developers may know the target. Runtime blind planning and initial analysis
use fresh isolated contexts with only allowed physical inputs, numerical
policy/resources and blind history. Development conversations, target
predictions, proposer/comparison context and revealing operational metadata
are excluded. Freeze blind results before target-aware comparison; later
feedback cannot rewrite them. Neither an execution host nor an integrator
acquires scientific acceptance authority from its operational role.

Use one context-bearing development session per workstream. Necessary bounded
delegation follows [AGENTS.md](../AGENTS.md#delegation), including
`gpt-6-astra` with `reasoning_effort: "max"`; this agreement does not authorize
subagents or create a runtime agent hierarchy. Existing sessions must explicitly
reread it; changing a document does not refresh their memory or runtime access.

Write repository text in English. Local credentials, provider configuration and
unnecessary machine-specific details stay outside Git and delivered source.
