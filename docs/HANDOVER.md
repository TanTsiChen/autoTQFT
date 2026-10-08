# Maintainer handover

autoTQFT develops three cooperating research systems: category/TQFT research,
lattice construction/full-chain coordination and numerical research. Each
develops scientific knowledge and reusable methods/tools, not only fixed tool
calls. Their [research-system design](ARCHITECTURE.md#research-systems-and-reusable-tools)
has bounded implemented consumers; sustained autonomous improvement is not yet
qualified across all three. This is not a production database or a claim of a
new category.

This handover is deliberately short. Current facts live in
[STATUS.md](../STATUS.md), execution order in the [roadmap](ROADMAP.md), and
module ownership in the [architecture](ARCHITECTURE.md). Do not rebuild a
second status timeline here.
For theory reconstruction, the category-record successor was initially received
at `dd55edb9`. PR #157's corrected head `3fd466387` passed independent review and
was merged into main at `21538dcdc` on 2026-10-08; the merge has the same source
tree as the reviewed head. The [original receiving scope](reports/fullchain-category-record-receiving-2026-10-07.md)
and [boundary-audit closeout](reports/theory-construction-boundary-audit-2026-10-08.md#repair-and-merge-receipt)
distinguish these stages. The [repair delta is received on the newer full-chain branch](reports/fullchain-core-receiving-2026-10-08.md);
joint closeout remains separate. Do not restart completed
caller migrations from an older handoff. Optional later interpretations have
their own receiving and publication scope.

The [historical research disposition](design/fullchain-p1r-replacement-plan.md#historical-research-disposition)
defines the three owners' responsibilities, required content decisions and
finite acceptance criteria. The
2026-10-08 user order is core code reconstruction/receiving first, then the
relevant historical-content batches. A selected current consumer's required
original evidence stays usable throughout. The pointed fermionic extension
is a separate PR, not a prerequisite for core acceptance or a new cleanup gate.

Theory, full-chain integration and numerical methods are the three development
sessions in the [working agreement](FULLCHAIN_PARALLEL_WORK.md). Numerical
methods maintains C execution and D algorithms; full-chain integration owns
shared consumers and F research coordination. These development assignments
do not replace isolated scientific numerical planning and initial analysis.

## The scientific center

Qualified category/TQFT inputs support lattice-model proposals, finite-size
numerical characterization and evidence-based feedback. Category proof alone
is not a physical realization result; the [session agreement](FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation)
keeps these responsibilities distinct.

The [theory package](ARCHITECTURE.md#theory-package-boundary) supports open method
research and direct mathematical calls. Its complete-category acceptance path is:

```text
complete supplied/generated N/F or N/F/R
  -> qualified exact verification
  -> content-bound retained evidence

optional construction/completion/research methods -> data or findings/methods
optional identity/equivalence and TQFT interpretation -> separate scoped claims
```

Bounded enumeration and symmetry/structured construction are search lanes.
LLM, GAP, deterministic constructors, literature and humans supply proposal
and research methods. Results and failures inform revision and later research;
experimental code cannot self-certify. Trusted tools can evolve through
separate qualification, not through their proposer declaring success. The
[product boundary](ARCHITECTURE.md#research-products-and-maintained-tools)
separates preservation, experimental reuse and maintained-tool adoption. The
[conditional interpretation boundary](design/category-proposal-input.md#first-release-interpretation-boundary)
keeps theory's supported mathematical output distinct from downstream target
comparison and numerical measurements.

Development delivers a framework for symmetry plus LLM category proposal on
high-rank/multiplicity problems, including complete generators and isolated
mathematical methods. Research exposes capability gaps and qualifies the tools;
neither a case's next question nor an incoming campaign extends the release
agenda automatically. Whole-repository P1-A/P1-R closeout remains the goal, not
one case study or theory-only cut. P1-R is the agreed reconstruction line, with
scientific and architectural duties completed there; extract necessary structure
from the supported science instead of inheriting and repeatedly pruning the old
framework. Its [finite scope](ROADMAP.md#p1-r--physical-repository-focus-and-usability)
is not permission to leave known redundancy or defer required work to maintenance.
“Rapid” never weakens complete N/F or N/F/R
verification and declared identity scope. The roadmap's
[P1-A allocation](ROADMAP.md#p1-a-allocation-framework-capability-and-research-validation)
owns development selection; independent research retains its value without
becoming an extra release condition.

The shared construction/result path retains complete scalar and matrix N/F
or N/F/R through independent verification and category records, preserving unknown identity.
Supplied-source cyclic fusion results retain their scoped source identity,
not an implied braiding or unrestricted GL quotient. Selected exact matrix
pair and finite-partition evidence is separate from global identity. Use the
[documented public entrypoints](INSTALL_AND_OPERATE.md), not old experiment
assembly scripts; preserve original data and proof scope.

Generated methods use the same complete-proof and public-read boundary.
Experimental availability and later execution reuse do not grant a method
theorem or establish cross-run method evolution. The public inspection and
derivative-revision repair and method-input simplification have their local
qualification and independent #70--#72 receiving recorded in the
[batch report](reports/theory-batched-receiving-2026-09-24.md). Optional exact
coordinate intake is received in the
[next batch report](reports/theory-post72-receiving-2026-09-25.md). Useful
scientific research remains open; a separate memory/continuation demonstration
is not a release gate. Every new category
still needs full verification. Independent receiving is tracked per delivery, not inferred
from an older matrix acceptance. The
[first matrix research release](ROADMAP.md#first-matrix-research-release)
requires this usable research chain and whole P1-R, not just the earlier
scalar M3 evidence or an isolated high-rank constructor.

## Current code map

The active Python implementation is under `prototype/autotqft/`:

| Stage | Package |
|---|---|
| proposal | `search` |
| exact completion | `completion` |
| verification | `verification` |
| identity/equivalence | `identity` |
| retained evidence | `evidence` |
| runtime adaptation | `backends` |
| physical model definition | `lattice` |
| proposal, numerical study and frozen comparison | `realization` |

The active Julia exact-kernel closure is listed in
[the Julia guide](../prototype/jl/README.md). Python owns control and evidence;
Julia owns only selected exact kernels.

The flat `prototype/` corpus is mostly claim-scoped. Consult
`scripts/source_lifecycle_inventory.csv` before treating any old driver as
current. Do not restore deleted flat owners through compatibility wrappers.

## Work order

The [finite reconstruction criteria](design/theory-development-execution-plan.md#finite-transition-to-the-first-release)
define scientific and architectural obligations, not a queue to repeat locally
qualified implementation. The fixed category-record successor and its actual
consumers are [received at their stated scope](reports/fullchain-category-record-receiving-2026-10-07.md).
The final #157 review and merge are complete; newer full-chain publication and
whole-release acceptance remain separate. A reproduced defect reopens its affected responsibility and analogous
paths; earlier work orders do not restart completed caller switches.

Use the [remaining-path audit](reports/fullchain-reconstruction-dependencies-2026-10-07.md)
with the roadmap: independent lattice/ED work can proceed, while dependent
adaptation and retirement require the relevant producer delivery and actual
consumer review. The audit records duties, not permission for wholesale removal.
The [selected-decision correction](reports/fullchain-core-receiving-2026-10-08.md#selected-decision-and-delivery-correction)
separates completed product delivery from exhaustive invocation audit. Keep that
boundary through publication; do not publish the accumulated lattice, numerical
delivery and host-composition history as one undifferentiated PR.

Apply the [implementation/receiving boundary](design/theory-development-execution-plan.md#implementation-and-receiving-ownership):
theory owns category research tools, exact mathematics and independent products.
Full-chain owns its consumer integration and physical comparison; numerical
methods owns numerical operations and measurements. Existing F-R2 assignments
remain distinct. Category DBs, findings and methods have different authority;
unchanged original proofs are not regenerated merely to receive an implementation.

The [roadmap](ROADMAP.md) is the only current ordered backlog and release map;
read it rather than reconstructing priority from dated reports or task order.
Apply the [development decision rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review)
when selecting the next unit. A retained experiment's unfinished dependencies
are not an instruction to resume it; first compare its expected outcome with
an actual open capability or whole-responsibility gap.
Use the [case-study policy](design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research)
to distinguish intended isolated research permissions from implemented tools
and trusted-source adoption. Generated complete matrix intake, scoped pair
identity, authorized Python/Julia case studies and execution reuse are
implemented at their recorded scopes. Broader operations, cumulative method
development and remaining receiving are not enabled by a documentation update.
Existing long computations do not block disjoint development and must not be
stopped or multiplied without reviewing their scientific value, terminal
output, and resource cost.

## Cross-session receiving

This is a receiving brief, not acceptance on another owner's behalf. The
[current source audit](../STATUS.md#current-code-state) records the distinct
theory, main, full-chain and numerical revisions. Preserve unrelated work and
running frozen-source studies when reconciling them.

Select a delivery by its scientific responsibility and actual source:

| Delivery | Current receiving boundary |
| --- | --- |
| Fixed complete theory reconstruction | Combined category/lattice consumer receipt is `dd55edb9`. PR #157's independently reviewed corrected head `3fd466387` is merged into main at `21538dcdc`, with identical source trees. The [receiving report](reports/fullchain-category-record-receiving-2026-10-07.md) and [repair receipt](reports/theory-construction-boundary-audit-2026-10-08.md#repair-and-merge-receipt) preserve scope and validation limits. The [newer full-chain consumer receiving](reports/fullchain-core-receiving-2026-10-08.md) passes 187 distinct tests. Joint closeout remains separate. |
| Later pointed fermionic interpretation | This remains a separate, unreceived producer increment. Qualify its exact output and affected reads if selected. Reduced S and squared twists alone do not identify a phase or supply a complete spin TQFT; no universal fermionic comparison or numerical campaign is implied. |
| Shared documentation correction | The [documentation receiving record](reports/fullchain-category-record-receiving-2026-10-07.md#documentation-receiving-follow-through) distinguishes accepted review principles and corrected receiving entrypoints from the sender's remaining prose. Historical instructions do not override current science, completed receiving or owner responsibilities. |
| Independent numerical operations | ED is [received at its declared scope](reports/fullchain-independent-ed-receiving-2026-10-06.md), with a separately qualified [ordinary-file host/comparison/feedback path](reports/fullchain-independent-ed-host-2026-10-07.md). Later DMRG remains distinct work. Closed #145/#149 do not constitute numerical release acceptance; their [surviving duties](reports/open-pr-reconstruction-disposition-2026-10-07.md) remain recorded. |
| Physical conditions alongside H | The [qualified receiving](reports/fullchain-physical-conditions-receiving-2026-10-07.md) integrates explicit physical scope through lattice submission, joint input transport, recovery and ordinary-file feedback at `bcf14d489`. The 106 affected Python tests, two native-host controls and actual four-stage agent control pass. The latter preserves fixed filling at two sizes, distinguishes the unrestricted control and ends with a sourced lattice decision. Do not import the numerical owner's whole working tree or DMRG qualification. |
| Return to numerical methods after DMRG reconstruction | Receive `7c5029de`'s zero-winding local-charge correction and its controls from the [2D receiving handoff](reports/fullchain-2d-physical-conditions-2026-10-07.md#handoff-and-ending-decision) with the post-reconstruction DMRG handoff. This is nonurgent and does not interrupt numerical development. Full-chain already uses the qualified correction; numerical-owner acceptance remains pending. The physical contract and ED API are unchanged. |
| Default lattice research entry | The [ordinary-file cutover](reports/fullchain-default-files-cutover-2026-10-07.md) at `0a16a15c` connects these operations to the existing single decision loop. Actual checking, blind numerical research, comparison and cited lattice feedback complete; 209 affected Python tests and cold original-file continuation pass. Preserve cumulative blind history and original check locators. Remaining explicit old-format retirement, consequential construction research and independent publication review are separate. |

Theory supplies supported exact quantities and conventions; full-chain owns
physical comparison and feedback, with numerical co-review of affected measured
meanings. Optional output is still required to be correct when advertised or
used. An unavailable interpretation preserves category access and is not a
negative physical result. Later capabilities do not silently expand the fixed
publication candidate.

Earlier batch reports preserve their producing sources and qualifications.
They are not today's receiving queue or acceptance of changed consumers. Receive
actual dependencies independently, without waiting for unrelated research or
reopening closed batches. The current joint plan and Status own full-chain
coordination; a theory-local receipt of those boundaries does not replace them.
The later numerical MPS/MES work is sender-qualified research until a coherent
delivery is received. Its actual state, measurement and continuation operations
determine the affected adaptation; old Study interfaces and this receiver's
current ED host are not requirements imposed on that delivery.

| Owner | Delivery or receiving obligation |
| --- | --- |
| Theory | Deliver qualified complete-data/method increments and shared guidance separately from numerical changes, with necessary consumers, exact scope, adverse controls and costs. Trace theory instructions and claims across the documentation corpus; other owners co-review their affected meanings and status. Attribute original campaign research separately from later repairs/adoption. |
| Full-chain | Receive on an explicit combined head through category input, actual lattice-task preparation and worker reads. Preserve complete N/F versus N/F/R, bases/metrics, optional symmetry data and unresolved identity. Own shared-consumer integration and harness behavior; current experiments and defects belong in Status and the ledger. |
| Numerical | Own numerical methods, execution and measurement/precision qualification. Jointly review duality, orientation, metric or modular conventions when the theory increment affects physical inputs or interpretation. Unchanged category storage or research-tool guidance does not require another numerical study. |

Full-chain owns research questions, permitted context, integration and
target-aware comparison. Isolated numerical roles retain actual method/size
choices and initial analysis. General methodological knowledge must not be
confused with target answers in a blind evaluation, nor with measurements of
a changed model. No new central evolution manager or default memory service
is required to exercise a subsequent inquiry with existing research records.

Each receiver reports the accepting source, consumer checks and remaining
scope; method completion, integration and publication remain separate.
For campaign-related work, link the named
[research node and history correspondence](reports/theory-search-campaign-review-2026-09-22.md#commit-and-pr-history)
in the commit/PR receiving description. Identify the original contribution,
later adaptation and exact accepted increment; earlier PRs do not imply
acceptance of subsequent methods or the entire campaign.
The [documentation checkpoints](ROADMAP.md#sustained-execution-and-self-review)
start after baseline reconciliation and recur at the next actual receiving,
not only when all research ends. The [inventory](reports/active-documentation-inventory-2026-09-24.md)
records theory-led current and historical applicability review at its source.
Other owners co-review their own meanings and status; coverage is not approval
of every document or acceptance of another domain. Preserve original decisions
and scientific evidence. A bounded guidance correction does not require
repeating every historical experiment.

## Claims to keep separate

- A proposal is not a category.
- A complete presentation is not verifier-positive until checked.
- A positive verifier result is not a category identity, family census, or
  novelty result.
- Pair equivalence is not a complete quotient.
- A control or reproduction is not a discovery observation.
- Progress, resource use, and resume state are not scientific evidence.
- An external-source mismatch is not a source-error theorem without the
  source-level proposition and independent evidence.
- A completed database or released artifact is immutable historical evidence,
  not attempt-resume state.

Failures must remain typed. Unsupported, unresolved, interrupted,
resource-exhausted, and implementation failure are not mathematical
disproofs.

## How to work here

Start every change from the proposition it must establish. Name the exact
subject, denominator, output, authority boundary, and focused test before
adding framework.

Improve the whole scientific chain's usability, clarity and adaptability, not
patch size or deletion totals. Follow the [P1-R clarification](../PROJECT_CONTINUITY.md#p1-r-supports-scientific-research).
Trace a defect through its consumers and analogous boundaries; repair the shared
responsibility, adding or reorganizing support where needed. Retire predecessors
only after their remaining responsibilities are obsolete or covered.
Preserve correctness with:

- one public owner per stage;
- no predecessor chain or cross-stage private calls;
- no generic resume or supervisor framework;
- no logging layer that replaces in-kernel progress;
- no language rewrite without an exact differential and measured benefit; and
- no duplicated schema/receipt when an existing contract already expresses
  the same scientific boundary.

Scientific code quality is part of correctness. A reviewer must be able to
trace a candidate through completion, verification, identity, and evidence
without traversing obsolete wrappers or chronological filenames.

## Long work

Known-long tests and real runs execute from frozen safe copies with fresh
external output roots, normally in named `tmux` sessions. Keep the primary
`main` worktree available for development.

Before the first known-long use of a new or materially changed progress path,
qualify it on a small representative input and fake failure. Reuse that
qualification when the path is unchanged. Instrument the expensive phase
itself: finite work reports an exact denominator; opaque symbolic work reports
honest internal state and phase boundaries. Never invent a percentage or ETA.

Resume is local to a whole independently validated unit under identical input,
code, runtime, and rule bindings. Partial solver state is not reusable. A
watcher is read-only and one watcher observes one worker.

See [Install and operate](INSTALL_AND_OPERATE.md) for the executable rules.

## Validation

Load the local environment and run focused tests for the changed proposition.
The structural floor is:

```sh
source .autotqft/env.local
"$AUTOTQFT_PYTHON" -B scripts/source_lifecycle_inventory.py --check
```

The ordinary development gate is:

```sh
./scripts/prepush_suites.sh
```

Known-long full regressions run in a frozen safe copy. A gate pass proves only
its declared proposition; publication still requires an exact outbound-diff,
privacy, documentation, and scientific-claim review.

## First review checklist

1. Read the root README, status, roadmap, architecture, and ADRs 0051--0053.
2. Confirm the active worker/watcher inventory before changing or cleaning any
   safe copy.
3. Select the affected checks under the validation rules above; use the
   existing gate's declared scope, not a second gate-policy test stack.
4. Inspect the exact diff; assume unrelated dirty changes belong to the
   existing work until proven otherwise.
5. Select one complete roadmap work unit with a concrete scientific or
   whole-responsibility outcome. Check its actual consumers and analogous
   failure boundaries, without expanding into unrelated framework work.
6. Record detailed one-off results in a dated report, not by prepending another
   status block to a living document.

If history is needed, use `docs/reports/`, `docs/decisions/`, the task ledger,
and Git. Do not move that history back into the live architecture.
