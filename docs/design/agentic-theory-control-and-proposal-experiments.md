# Agentic theory control and AI-proposal experiments

**Audience:** agent-system, theory-search, verifier, and governance builders
**Status:** main-agent control implemented and mechanically gated; a
specialized AI topological-data proposer remains an experimental decision
**Owners:** `T-MAIN-AGENT` (required control architecture) and
`T-AI-PROPOSE` (proposal-placement experiment)
**Purpose:** separate the required main-agent control architecture from the
open question of whether a theory-proposal subagent improves scientific search

**2026-08-29 implementation-layout successor:** accepted
[ADR 0052](../decisions/0052-python-first-control-plane-and-native-exact-backend-boundaries.md)
keeps new proposal/search control in Python.  The active finite-symmetry
vertical now lives in `../../prototype/search/`, spanning strict real-response
validation, deterministic complete-`N/F/R` constructors, matched method
evaluation, retained outcomes, and the bounded pointed-quadratic campaign.
Two fixed historical calibration executors were removed rather than preserved
through import wrappers.  Configured Julia command construction for the first
selected v2 consumer now crosses `../../prototype/backends/julia_process.py`;
the consumer retains all I/O, failure, progress, accounting, and scientific
semantics.  This organization changes no proposal share or authority.  The
real pointed-V4 model response remains unrun; deterministic symmetry work
continues without waiting for it, R4, or external-database closure.

**2026-08-27 proposal-portfolio successor:**
[ADR 0051](../decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md)
keeps one controlling agent but treats LLM proposal as one replaceable method,
not a permanent agent topology or fixed fraction. Proposal method is
independent of category versus symmetry coordinates. The first real matched
pair uses 50/50 allocation only to calibrate context-free against
literature-informed proposal under the same downstream boundary; later shares
must follow terminal verified yield, distinct exact identities, resource cost,
and failure evidence, with a deterministic exploration floor. A run counts
only when a real configured model harness produced it; fake backends,
answer-aware responses, and the controlling agent substituting its own answer
are tests, not experimental observations. The first braided numerator
requires complete exact `N/F/R`, canonical exact verification, and exact
internal identity/equivalence. The fixed GAP finite-group control is a
deterministic proposal comparator, not a second verifier or an AI result. Its
S3 and D11 scalar members now reach the same shared SP2 identity boundary used
by symmetry-facing scalar controls; A4 remains explicitly unresolved at the
general-matrix identity capability boundary after exact verification. A thin
claimed-exact scalar outcome owner can retain a complete supplied presentation
through verifier, fresh replay, identity, root-last publication, and public
reopen, but this contract control is neither a generated-LLM run nor discovery
evidence. The finite-symmetry handoff now exercises that exact owner from one
frozen pointed-`V4` parameter through complete `16/27/9` `N/F/R` and a fresh
byte-identical public reopen. Producer origin is retained only for accounting:
the same parameter from a different method has the same proposal bytes and
SP2 identity but a distinct provenance candidate. This closes plumbing for a
matched trial; it supplies no LLM observation, permanent share, method
advantage, equivalence, novelty, or lifecycle authority.  The complete
32-point labelled quadratic-form successor now has a fixed terminal campaign
over the same owner.  Constructor, canonical-verifier, conservative
continuation, unresolved, and synthetic SP2-partition controls pass.  The
exact-commit `785b4611` campaign returned zero, published root-last complete
evidence, and deeply publicly reopened all 32 complete presentations.  The
selected labelled stratum partitions into ten exact SP2 classes of sizes
`1/3/3/6/3/3/3/6/1/3`, with 22 duplicate presentations and zero unresolved.
This is measured known-family identity yield, not proposer advantage, ten new
categories, a global quotient/census, external novelty, or lifecycle authority.

**Current Stage-I boundary (2026-08-27):** the control plane is implemented,
but autonomous theory-product genesis is not. The registered discovery
actions terminate at an object-existence-only local admission check. They do
not create an authenticated product current view, invoke a common guarded
writer, decide category equivalence or novelty, or validate the external
database union. The causal scalar qualification package, authority-free
writer candidate with a passing real two-package extension, and the symmetry
causal package with primary transport/local-validity/SP2 plus separately
implemented per-member local-validity evidence are summarized in the
[current repository science/code audit](../reports/repository-science-code-and-documentation-audit-2026-08-27.md);
[ROADMAP section 5](../ROADMAP.md) owns current status and order.
The candidate symmetry C6 assurance join now passes without category-algebra
recomputation. Independent C7 now passes at strict candidate scope for the four
A1 members of ranks 2--5: a separate implementation replays all eight F/R C7
identities, closes all six cross-member pairs by rank-cardinality obstruction,
and recovers the unique level-1 full-category cross-path. It is not a family/
category census. Transitive release closure, released admission,
qualification, release, and writer traversal were open at that earlier
four-member checkpoint. The exact four-member A1 evidence now composes with
two factorized category-coordinate siblings into a six-member authority-free
qualification, package, common-writer traversal, and ADR-0050 two-clean
P0/P1/P2 plus independently validated P3 mechanics. Unsupported registered
profiles still return early nonterminal no-write `INDETERMINATE`.
Release/bootstrap, edge adequacy, selected-tip qualification, trust, and
activation remain open.
The AI proposal-placement experiment is scientifically useful, but it is not a
prerequisite for closing that deterministic product path.
Nor does it replace the active external benchmark. Complete external-profile
validation and exact-verified proposal experiments proceed in parallel under
the same verifier boundary. Compare proposal strategies by verified yield and
diversity as soon as their connected stage is qualified; reserve complete
three-database-relative status for candidates whose finite external comparison
scope actually closes.

ADR 0047 adds a positive capability requirement without changing authority:
the main agent must have an inspected open-literature knowledge plane and may
use papers, citation graphs, and general retrieval before and during proposal
work to obtain constructions, theorem hypotheses, ansatzes, and search
strategies. This is not an exhaustive literature audit, and no individual
candidate needs one. Retrieval remains untrusted proposal context; exact
external database rows and post-freeze comparison answers remain behind the
source firewall, and every theorem actually used by a claim enters through the
scientific-reference policy.

## Conclusion of the architecture review

autoTQFT should be an **agent system with one main agent controlling the
pipeline through a constrained action surface**. That requirement does not
imply that the system should have a permanent AI subagent whose job is to emit
topological data. The latter is a search-method choice and must be decided by
controlled experiments.

Four roles must remain distinct:

```text
main agent
  chooses goals, actions, budgets, workers, retries, and proposal strategies
        |
        v
constrained control kernel
  checks action schemas, dependencies, locks, frozen-run identity, and budgets
        |
        +----> mechanical workers / CAS / enumerators / constructors
        |
        +----> optional AI subagents (untrusted proposals or engineering)
        |
        v
exact verification and admission
  independently checks mathematics, equivalence, coverage, and writer gates
```

The main agent is the operating intelligence. It is not a scientific
authority. A subagent, when used, is a replaceable worker and gains no authority
from specialization.

“Main agent” describes where strategic control lives, not where every
candidate must be authored. The main agent may submit a candidate through the
same untrusted proposal contract, delegate candidate generation, or choose a
mechanical producer. Agentic control therefore does not imply a recursive
agent swarm or a dedicated proposer role.

## What the repository implements today

The current `harness/system/agent_system.py` now separates strategic
nomination from deterministic execution:

- `main-agent-state@v1` exposes every currently eligible ledger action with
  exact ledger, ruleset, coverage, directive, registered-profile, source-mode,
  campaign-snapshot, manifest/item-accounting, and current-summary bindings;
- one tool-free main-agent session emits `main-agent-action@v1` by selecting
  exactly one existing action fingerprint;
- the kernel recomputes the state before lease, rejects any stale or altered
  nomination, and executes through the pre-existing per-kind adjudicator;
- controller failure consumes no scientific task attempt and selects the
  fresh creation-order FIFO fallback;
- the only generative AI task kind is `propose-lattice-model`;
- the theory-side kinds `campaign-retry-wave`, `campaign-next-wave`,
  `harvest-validate`, `wall-digest`, `knife-trial`, and `harvest-commit`
  are zero-LLM committed verbs; the last is local-only and requires an exact
  staged-set machine attestation;
- `algorithm-proposal@v1` is a separate advisory engineering contract bound to
  a mechanical wall digest, exact fallback, controls, and a mandatory
  falsifier; it cannot issue theory candidates or scientific verdicts;
- the `orchestrator` profile is attached to those verb records but is not run
  as a reasoning session;
- accepted agent artifacts can land only in `proposals/lattice_models/`,
  `proposals/audits/`, `proposals/algorithms/`, `proposals/ops/`, or the
  decision-record-only `proposals/control/`;
- session actions delegate exactly once to the already registered worker
  profile; mechanical actions do not delegate, and the nomination cannot add
  capabilities;
- `theory-candidate@v1` now content-binds full exact presentations, partial
  constraints, structured ansatzes, generator programs, and heuristic
  payloads under one claim-scoped envelope; and
- three mechanical discovery kinds now run the registered first-positive,
  fresh-replay, and local admission-check adapters. Their names grant no
  verdict authority, and no AI theory-proposer session kind exists yet.

The controller boundary is therefore ready for the proposal-placement
experiment. Adding a theory proposer is no longer blocked by missing control
architecture or a generic proposal envelope; the remaining work is the
controlled comparison below and, if justified, registration of a bounded
untrusted proposer profile.

## Verification cost is asymmetric, but not uniformly cheap

The repository supports the intuition that checking a supplied presentation is
often cheaper than discovering it, but it does not support the blanket claim
that every topological-data validation is cheap.

Current committed telemetry reports:

- for a full exact ladder with fewer than 500 F entries, median wall time is
  about 9.8 seconds and p90 about 12.3 seconds;
- for 1,500--2,999 F entries, median is about 96 seconds and p90 about
  217 seconds; and
- the largest bucket contains runs above 2,200 seconds.

The committed debug objects range from small kilobyte presentations to roughly
175 kB and 1,331 F entries even at rank five. High rank, multiplicity spaces,
large coefficient fields, and complete refinement data grow the payload and
the equation set further.

More importantly, checking one concrete `N/F/R` presentation is only R2-like
work. The following remain separate and may dominate:

- parsing and exact algebraic-number reconstruction;
- proving total field/embedding and symbol coverage;
- compatible-unitary, pivotal, spherical, balanced, and ribbon refinement;
- exact category equivalence, internal identity, and three-database comparison;
- exhaustive enumeration of every completion or refinement; and
- independent replay or formal assurance.

This still leaves a strong propose/verify asymmetry worth exploiting. It means
the AI-proposal question is empirical and representation-dependent.

## Main-agent policy

### The main agent may

- read the ledger, roadmap, campaign registry, coverage state, artifacts, and
  typed diagnostics;
- choose among mechanically eligible actions rather than merely accept FIFO;
- enqueue proposal, campaign, audit, replay, and engineering tasks;
- select a worker implementation or subagent profile;
- allocate and revise operational time, memory, and parallelism within
  declared host-safety limits;
- use exact verifier residues and operational diagnostics to choose the next
  proposal or repair;
- use inspected literature and general retrieval to propose constructions,
  theorem-driven coordinates, ansatzes, and proof strategies without treating
  retrieval rank or search absence as evidence;
- pause exploration to close mandatory coverage obligations; and
- draft rule, checker, or algorithm changes for the rule-evolution gate.

### The control kernel, not the agent, must enforce

- task/action schema validation and dependency closure;
- campaign snapshot and frozen ruleset identity;
- external-source firewalls for blind production;
- one-writer and data-path restrictions;
- resource isolation and process ownership;
- explicit accounting for every member of a completeness manifest;
- typed operational outcomes with no verdict collapse;
- certificate replay, equivalence, coverage, and admission postconditions; and
- the two human gates.

The main agent may choose an action; it may not declare that the action
succeeded. Mechanical postconditions advance state.

### “The agent cannot touch the verifier” is a runtime rule

During a frozen scientific campaign, neither the main agent nor a worker may
modify the checker, profile, equivalence relation, canonicalizer, evidence
threshold, or source interpretation that judges the campaign.

During development, an AI engineer may inspect and propose changes to any of
those components. Such a change is ordinary rule evolution: separate branch or
change set, focused counterexamples and conformance tests, version bump where
semantics change, human review, then a new frozen campaign. Prohibiting AI from
ever editing verifier code would prevent the present development workflow;
allowing runtime self-modification would destroy the evidence boundary.

## Completeness and heuristic discovery

The two discovery coordinates retain their separate completeness owners:

- category-coordinate L0 earns global completeness only through a
  deterministic, independently replayed finite-window cover; and
- symmetry-coordinate construction earns family completeness only through a
  frozen, replayed parameter/operation manifest and total constructor.

An AI proposal may feed either lane, suggest a new constructor, or jump outside
their current scopes. A verified positive candidate is scientifically useful
immediately. An AI miss, timeout, duplicate stream, or stopped search has no
negative or completeness meaning.

If an AI discovers a reusable construction rule, that rule can later contribute
to completeness only after it becomes reviewed, versioned, deterministic
machinery with its own coverage proof. The model session itself never becomes
part of the completeness certificate.

The current discover implementation is reviewed by executable stages and then
as one whole chain; see the
[discover E2E scientific review](../reports/source-blind-discover-e2e-scientific-review-2026-08-20.md).
Proposer/accounting, local validity, identity/equivalence, internal
deduplication, three-database-relative status, and admission have separate
transition obligations. A stage-local test,
including an AI-yield experiment, cannot establish whole-chain correctness or
completeness.

The current ordinary direct F/R route uses one persistent untrusted proposer
and one persistent canonical verifier. Each proposal request receives a durable
intent before dispatch and a terminal only after its complete normal-return
batch is archived. Request completion is not process exit; worker failure is an
operational nonterminal and has no negative or completeness meaning. The
one-shot proposer remains a development differential and must not also run in
the production candidate loop.

## The specialized topo-data subagent is an open method choice

The propose/verify asymmetry justifies testing AI candidate generation. It does
not by itself justify a separate subagent. Placement and representation are two
independent design axes.

Possible placements are:

| Placement | Potential advantage | Potential cost |
|---|---|---|
| main agent proposes directly | already holds global frontier, coverage, and scheduling context; no handoff | proposal work can crowd out control reasoning and correlate planner and proposer errors |
| general worker on demand | isolates a bounded hypothesis and can be replaced per task | context transfer and result integration may exceed the benefit |
| permanent specialized proposer | reusable topology context, independent hypotheses, model diversity, and bounded parallel campaigns | role ossification, duplicated context, coordination cost, and a biased proposal monoculture |

A permanent subagent is useful only if specialization or independent search
adds robust scientific yield or diversity beyond what the main agent can obtain
directly. “Subagent” is not itself a scientific method.

### Provisional routing policy before that experiment closes

The system should not wait for the permanent-role decision before it can search.
Until comparative evidence exists, the main agent should route proposal work
by the following defeasible policy:

1. use the deterministic enumerator, constructor, or exact solver whenever the
   task lies inside one of their declared domains;
2. let the main agent submit a bounded proposal directly when the hypothesis is
   small, depends strongly on the global frontier, and does not displace
   mandatory coverage work;
3. use an on-demand general worker when a self-contained context can produce a
   genuinely independent hypothesis, when context isolation reduces leakage,
   or when bounded parallel diversity is valuable; and
4. do not assume a permanent topology specialist. Register one only after the
   controlled experiment below demonstrates reproducible marginal value.

This is a routing default, not a scientific ranking. A verified object has the
same admission status regardless of which route proposed it. The main agent
must retain a deterministic no-AI fallback and may not create recursive
delegation or new capabilities merely by selecting a worker.

Possible proposal representations are:

| Representation | Proposed output | Fit to current architecture | Main risk |
|---|---|---|---|
| direct-data proposer | full or partial exact `N/F/R` and refinement payload | simple proposal/check loop for small objects | tensor volume, exact-number syntax, duplicates, and poor scaling |
| structured-ansatz proposer | family, gauge/basis choice, constraints, partial symbols, or repair hypothesis | aligns with the symmetry coordinate and solver interfaces | needs a typed ansatz compiler and exact coverage semantics |
| generator-program proposer | restricted code or declarative constructor that emits candidates | highest leverage and potentially replayable after review | sandboxing, semantic review, and accidental promotion of finite tests to a family theorem |

A feedback-driven variant of any option may consume localized exact residues and
try again. It must use a search-facing checker as an oracle while final
admission uses a pinned independent replay path, so adaptive search cannot turn
an implementation quirk into authority.

The likely high-leverage route is structured ansatz or restricted constructor
proposal rather than token-by-token emission of large F/R tables, but the
repository does not yet contain evidence sufficient to make that a permanent
choice. Direct data remains a legitimate experimental arm, especially for
small objects, local repairs, and algebraic-pattern tests.

### LLM proposal share is a measured control, not a coordinate lane

The fraction of proposals produced with an LLM is not fixed in advance and is
not identified with the symmetry coordinate.  Proposal method and mathematical
representation are two independent axes:

- the proposal method may be a deterministic enumeration or constructor, an
  LLM-guided selection or ansatz, or a bounded human proposal; and
- the representation may be symmetry-constructor parameters,
  category-coordinate constraints, direct exact data, or a restricted
  generator.

Consequently, a three-way allocation such as "deterministic symmetry / LLM
symmetry / LLM category" is not by itself a controlled comparison: it changes
both axes at once.  The first symmetry-facing calibration must instead pair a
deterministic and an LLM-guided proposal inside the same frozen target stratum,
with the same constructor, cheap exact prefilters, complete-category verifier,
source firewall, and proposal and tool budgets.  This matched calibration has
equal proposal slots by design; its temporary 50% LLM share is an experimental
control, not a recommended project-wide or steady-state share.  The existing
context-free/literature-informed structured-N experiment remains a separate
category-coordinate precursor and cannot determine the symmetry allocation.

Proposal slots and expensive verification resources are reported separately.
Cheap schema-valid or N-only output is not a success and may not inflate LLM
yield.  The primary numerator is a terminal, complete, exact `N/F/R` category
that passes the ordinary verifier and remains a distinct internal category
identity after quotienting.  Time-to-terminal-outcome, CPU time, peak memory,
solver invocations, unresolved normal returns, and exact rejections are part of
the denominator.  A later three-database-relative novelty disposition is a
separate metric and is never fed back into the frozen blind proposal batch.

After enough matched terminal outcomes exist, a versioned budget controller
may move only the discretionary proposal share according to complete verified
distinct-category yield per measured resource.  It must retain a deterministic
exploration floor in every selected representation, report LLM-guided symmetry
separately from LLM category-coordinate proposals, and avoid reallocating from
partial, still-running, or source-aware observations.  Until such evidence
exists, there is no scientifically supported permanent LLM percentage.

### Current cyclic near-group seed calibration

The first larger structured-ansatz calibration is now frozen before either
arm's outcomes.  Its source-blind `Z5+5` target has 12 exact pairing/`a`/`c`
branches.  Each arm receives four normalized polar seed directions per branch
(48 slots), zero solver/verifier feedback rounds, and the same bounded
coarse/fine numerical refinement, algebraic recognition, exact residual,
complete-F, and general matrix-pentagon route.  The plan ID is
`cyclic-near-group-seed-calibration-plan-sha256-fffeb4cfeb39d87b71eb00e859b6e95467680754240531c74556fea22017dd5e`;
the current mechanical denominator ID is
`cyclic-near-group-seed-proposals-sha256-2d3ec58b1c16e1e4853883c7374523660e6702eda0c00f58854c4ec40393815d`.
Equal slots are only a calibration control and set no permanent LLM share.

The LLM-guided response is deliberately absent until a clean-context proposer
that has not seen the mechanical outcomes supplies all 48 typed directions.
The active main-agent context has seen development probes and therefore cannot
honestly fill that arm.  This absence does not block deterministic development
or execution, but it prevents a fair arm-comparison result from being minted.
The response-import boundary is now implemented separately from proposal
authorship: it accepts exactly the response schema plus the ordered 12 branch
sets of four directions, then uses the existing proposal constructor to mint
the fixed experiment bindings and all-false authority maps.  It records that a
clean context was requested but explicitly cannot attest that condition.  It
does not consume solver/verifier feedback or run a category computation, and a
fresh imported proposal remains absent until the separate proposer response is
actually obtained.

Interruption recovery is intentionally local.  A clean external work root may
skip only a fully returned seed-to-exact slot after deep revalidation under the
same target, plan, proposal, engine-source closure, Project/Manifest, and Julia
runtime.  No partial numerical vector is serialized.  Complete F, verified
category, published, and database artifacts are outside this resume input
domain.  Engine drift rejects reuse; documentation and verdict-inert progress
format changes do not enter the source closure and therefore do not waste
valid completed slots.  A representative exact slot passed fresh start,
atomic checkpoint reopen, same-binding resume, schema validation, changed-code
rejection, and a broken-observer byte-invariance control.  Eliminating repeated
same-process input rederivation reduced that slot's measured evaluation phase
from about 8.2 seconds to about 3.8 seconds; this is a development observation,
not a runtime guarantee or scientific bound.

The immutable mechanical seed-to-exact run at commit `fc382eda` has now
returned all 48 slots without resume in about 994.8 seconds.  Its operational
summary reports 25 coarse numerical misses, 23 exact-invariant occurrences,
10 distinct exact-invariant coordinate keys, and 39,834 residual evaluations.
These counts are a complete seed-stage observation, not complete F,
category validity, category identity, equivalence, or proposal-method evidence;
the current-checker survivor inventory at exact commit `c27a28bf` subsequently
replayed all 48 checkpoints in about 194.3 seconds and retained the same 23
exact occurrences and 10 coordinate keys under inventory ID
`cyclic-near-group-seed-survivor-inventory-sha256-fac4a79b29e73b40808b0b00caf2a90f88ff9b887793c8a20c1c77f8588ef22f`.
The downstream survivor-inventory boundary does not enlarge interruption recovery. It
requires all 48 checkpoints, reopens each under the original run binding, and
reruns every embedded invariant through the current exact checker.  It retains
every successful slot occurrence and chooses the lowest slot ordinal only as a
representative for one complete-F compilation per equal exact-invariant
coordinate tuple.  That coalescing is exact-input reuse, not category
deduplication or equivalence, and the inventory grants no category or
lifecycle authority.  Focused controls close a synthetic 48-slot denominator
with two exact occurrences of one coordinate, reject a missing checkpoint,
and preserve the complete occurrence accounting through canonical write,
standalone reopen, and source replay.

The one-survivor complete-F compiler candidate now replays only the selected
exact artifact, reconstructs the complete cyclic near-group N table, derives
the expected F-coordinate denominator directly from N, and requires the
emitted spec to cover it exactly. For `Z5+5` that contract is 41 nonzero N rows,
1,497 F coordinates, and no R coordinates. Coordinate serialization has its
own counted progress phase; a completion receipt is written last, grants no
category verdict, and is never a resume input. Survivor one has now completed
that route at exact commit `bf786c8a`: the F compiler returned its 750 outer
blocks in about 334.5 seconds, and the canonical 104,623-byte spec contains the
full 41/1,497/0 N/F/R denominator with SHA-256
`a4e5ba2db81aa5bb8c289e5f4fc61b21213ac7fe941e8dff9fece14e4ce0de5f`.
A fresh current-checker replay independently reopened its selected invariant
and complete coordinate coverage. The downstream adapter reuses the existing
typed general matrix object executor, retains its complete receipt artifact
closure, and publishes a root only after all artifacts. A completed compiler
root is an immutable pipeline boundary rather than resume state; an interrupted
verifier retains no reusable partial state and restarts at a new output root.
Focused A4 matrix controls pass, and the real Z5 general pentagon process is
now complete for survivor one: the existing matrix kernel returned `PROVED`
after all 61,250 exact pentagon predicates in about 149.91 seconds. Its typed
receipt and 26-artifact physical closure reopen exactly and identify the kernel
as `multiplicity@v2`. This proves validity of one complete presentation only;
it does not identify its category or establish inequivalence, external absence,
or novelty. The compiler's counted progress uses a wall-time fallback when
completed work accumulates short of the next stride. Its F phase now also has
one shared 3,281-unit `Z5+5` exact Gram/path-operation denominator across all
750 outer blocks, replacing the prior path-dimension cutoff without emitting
per-block lifecycle noise. Operation ordinals expose exact completed work but
do not estimate equal wall-time fractions. Because one sampled
multiplicity-five block remained unreturned for tens of minutes while repeated
samples lay inside exact QQBar operations, the same exact stage now emits one
non-counting active-coordinate observation before each
path-dimension-above-one block. There are 18 such entries for
`Z5+5`; each names the block, path dimension, local exact-operation budget, and
already completed global operation count without changing that count or the
ordinary report cadence. The compiler also computes each scalar-scaled exact
coefficient once and reuses precomputed inclusion/path adjoints. This removes
2,727 repeated adjoint evaluations under the fixed `Z5+5` fusion rules while
retaining every Gram check and path replay. Exact Z3 category bytes and both
general pentagon results remain unchanged; these structural reductions do not
claim a Z5 wall-time improvement before a fixed-run comparison. No category
semantics or authority changes. The first complete survivor-one run with the
active observations returned the exact F phase in about 368.74 seconds under
the current concurrent load and reproduced the canonical 104,623-byte spec.
It exposed that the `(rho,rho,g1,rho)` event still followed roughly 37.05
seconds of right-path materialization. The successor therefore emits before
any path map is constructed and hoists `_object_action(context,a,first_map)`
outside the `second_map` loop. The fixed `Z5+5` fusion rules reduce these exact
object-action calls from 287 to 235; every Gram, coordinate, and replay unit
remains in the 3,281 denominator. The adjacent same-machine successor returned
the F phase in about 298.29 seconds with the identical canonical spec, a
70.48-second or 19.11% reduction from the 368.77-second outer-phase
observation. The persistent heavy-job set was unchanged but transient
development-test load was not process-identical, so this is local A/B evidence,
not a universal performance bound. The next implementation retains each acted
first basis across all `d` blocks for one `(a,b,c)` triple. Fixed Z5 accounting
falls from 235 to 170 total object actions and from 99 to 34 when `a=rho`.
Twenty-five non-counting rho-triple entry events expose that cache construction;
the 3,281 mathematical Gram/path units remain unchanged. The immutable
`2bed1085` successor emitted all 25 group events and all 18 high-cost-block
events, returned the exact and outer F phases in about 232.81 and 232.86
seconds, and reproduced the same 104,623-byte canonical spec. The outer phase
is 65.43 seconds or 21.93% below the adjacent 298.29-second action-hoist
observation and 135.91 seconds or 36.85% below the initial 368.77-second
active-block observation. The persistent heavy-job set was unchanged, but
these remain local implementation comparisons rather than universal bounds.
The new event boundary separates roughly five-second acted-unitary setup from
the remaining roughly forty-eight-to-fifty-three-second multiplicity-five
Gram/path blocks, which are now the next performance question.
The successor eliminates only the repeated theorem consequence in those
blocks. It first checks every complete inclusion family across all simple
targets in one separately reported exact phase. The already checked Cuntz
object actions are unital star homomorphisms, so the right-associated path
Gram matrix then follows from two inclusion-family Kronecker deltas. Every
cross-basis inner product that determines F and every exact span replay remains
executed. The Z5 F-operation denominator consequently changes from 3,281 to
1,784, while the stronger one-time inclusion-family premise phase has 135
checks. Both canonical Z3 outputs and their 5,346-pentagon replays are
unchanged, and the 18-test survivor compilation contract passes. The immutable
`3eb9bf73` Z5 successor closed the 135 checks in about 0.139 seconds, returned
the exact and outer F phases in about 18.020 and 18.054 seconds, emitted all 18
high-cost-block and 25 action-group observations, and reproduced the previous
104,623-byte spec byte for byte. Relative to the adjacent `2bed1085` run, the
two F phases fell by about 214.795 and 214.811 seconds, or 92.260% and 92.247%.
The persistent heavy-job set was unchanged; these remain local implementation
comparisons rather than universal bounds.
The degree-sixteen survivor runs expose the next bottleneck outside F. Three
completed historical traces returned the 236-unit endomorphism replay in about
1,117.45, 1,118.22, and 1,200.01 seconds. In one trace, the first 97 units
through `RHO_ORTHOGONALITY|7|2` consumed about 435.31 seconds, while reaching
the returned `RHO_RANGE_SUM` unit consumed a further 679.65 seconds; the final
100 covariance units then returned in about 2.50 seconds. The current
successor validates all U relations before constructing the larger rho images
and caches each top-level U and rho adjoint exactly once inside that local
endomorphism build. The affected Z5 adjoint-construction requests fall from
175 to 15 while every U, rho-orthogonality, range-sum, and covariance equation
remains executed; the caches are not retained by the returned F-construction
context and are not resume data. Four non-counting landmarks now separate the
U-relation, rho-image construction, rho-orthogonality, and range-sum blocks
without changing the 236-unit denominator. The canonical Z3 primary and
conjugate bytes, both 5,346-pentagon replays, the generic N1 control, and the
18-test survivor compiler contract pass in isolated snapshots. A same-input
degree-sixteen A/B remains required before claiming a wall-time or peak-memory
improvement. A direct use of the generic Hecke common-number-field helper on
the 17 distinct degree-sixteen invariant/conjugate values was interrupted
after 120 seconds inside its own QQBar primitive-element search, so that
black-box conversion is not accepted as a hot-path replacement.  A bounded
follow-up tested the first three degree-sixteen survivor-five literal values
as explicit candidate generators instead of invoking generic primitive-
element search.  Each candidate exactly embedded tokens one through seven,
then had no root for token eight in the candidate field; the three-candidate
scan returned normally after about 66.52 seconds.  Thus none of those three
existing values generates a field containing all 49 literals, and that narrow
single-existing-generator design is rejected.  This does not rule out a
carefully measured multi-generator or constructed primitive-element backend,
but it supplies no reason to add that more complex path.  The later same-input
A/B below rejected pentagon residual replay, so a more complex common-field
backend has no active hot-path consumer.  The probe was diagnostic only and
creates no verifier, category, resume, or persistence authority.
The primary general matrix verifier now also removes one exact duplication
visible in the active Z5 verification traces.  For a fixed
`(a,b,c,d,e,f,g,k)` pentagon block, the first two left-associated RHS `F`
factors are independent of `(l,n1,r1)`.  A call-local cache forms that prefix
once only when the exact right-path reuse count exceeds one; it retains the
existing label, external-index, `s1/s2/t1`, addition, and first-failure orders.
On the frozen `Z5+5` fusion structure this changes 4,114,250 prefix requests to
219,275 exact prefix products and changes total QQBar multiplication requests
from 8,447,775 to 4,552,800 over the unchanged 61,250 pentagon predicates.
Complete A4, `Aff_1(F5)`, and both `Z3+3` conjugate controls remain PROVED, and
one fixed A4 F-coordinate mutation has the identical old/current DISPROVED
message and coordinate after exactly 210 prior completed predicates.  A
fresh-process same-input
`Aff_1(F5)` directional check under the loaded host observed old times of about
0.337 and 0.279 seconds and successor times of about 0.152 and 0.237 seconds.
This is a small local observation plus a structural operation count, not a Z5
wall-time or peak-memory bound.  The cache is not persisted, is not resume
state, and does not enter the independent Atlas implementation.  The active
survivor-5/6 workers remain bound to predecessor bytes and are not hot-patched
or reinterpreted.
After the same verifier's complete matrix-F inventory check has established
every required nonunit block and coordinate, its pentagon-only F accessor now
consumes the fusion-support facts already established by the enclosing path
loops.  The accessor retains the canonical unit-slot values while avoiding
four repeated `N`-table queries per F value.  Composed after the prefix cache,
the frozen `Z5+5` traversal makes 4,991,350 F-value accesses and therefore
avoids 19,965,400 integer support lookups; it changes no QQBar operation,
equation, summation, progress, or first-failure order.  A separate incomplete
A4 control deletes one coordinate from a sixteen-coordinate nonunit F block
and returns `INPUT_INCOMPLETE` before pentagon execution.  Complete A4,
`Aff_1(F5)`, and both `Z3+3` conjugate controls remain positive.  Two initial
opposite-order loaded-host `Aff_1(F5)` comparisons observed predecessor times
of about 0.192/0.215 seconds and successor times of about 0.177/0.198 seconds,
but a later immutable single pair reversed direction at 0.148/0.175 seconds.
After warming Aff1 itself, nine-run medians were about 0.234/0.225 seconds with
broad overlapping ranges.  No runtime direction is established.  The exact
structural reduction remains valid, and a same-input degree-sixteen run remains
necessary before a Z5 runtime or peak-memory claim.  Existing immutable workers
continue under their original source bytes.
The next verifier experiment addressed the remaining degree-sixteen arithmetic
without replacing QQBar or adding a category-specific identity.  A `spec@v3`
load assigned process-local integer tokens to canonical exact-root literals
after their ordinary full reconstruction.  The experimental pentagon route
collected each residual in the free commutative ring on those tokens, evaluated
every nonempty signature in QQBar, and reused only exact Boolean results for
byte-for-structure identical signatures.  Its fixed cache caps fell back to
uncached exact evaluation.  A read-only traversal of the completed
survivor-five spec counted 37,909 formally empty predicates and 15,643
distinct nonempty signatures across the unchanged 61,250-predicate
denominator, with 960 distinct nonzero pair monomials and 8,991 distinct
nonzero triple monomials.  Those are historical structural opportunity counts,
not a runtime claim or a current execution contract.

A clean same-input control retained the token loader and large-block
row-isometry certificate but selected the predecessor direct-QQBar pentagon
predicate.  Its first timed checkpoint tied the residual route:
`26236/61250` at about 911.55 seconds versus `26208/61250` at about 905.70
seconds.  In the next expensive region the direct route reached
`27048/61250` at about 1852.39 seconds, while the residual route had reached
only `26355/61250` at about 1827.99 seconds and needed about 2792.33 seconds
to reach `27097/61250`.  The control changed only pentagon residual selection;
intervening main commits did not change that residual algorithm.  Current
`main` therefore removes the residual branches from the matrix-pentagon hot
loop and uses the canonical exact `iszero(lhs-rhs)` predicate.  The token
engine remains reusable by row-isometry.  Exact progress, A4/`Aff_1(F5)`,
mutation, and first-failure controls pass; current pentagon progress
deliberately carries no token-residual counters, while associator progress
retains its isometry-prefixed costs.  This is strong local route-selection
evidence under concurrent load, not a universal speedup or whole-verifier
result.  The diagnostic stopped after its second planned checkpoint and is
neither terminal scientific evidence nor resumable state.
The same first degree-sixteen rerun also separated a previously unnamed stage:
after exact-value reconstruction returned, the verifier remained inside exact
polynomial arithmetic while checking full associator-matrix invertibility,
before the matrix-pentagon phase had started.  The verifier now gives that
prerequisite its own `MATRIX_ASSOCIATOR_INVERTIBILITY` denominator over every
nonempty square block.  It emits a non-counting block-start observation with
the four external labels and exact matrix dimension, then counts the block
only after its determinant returns; a singular determinant reports the same
scientific failure while closing the operational phase as failed.  The
progress callback remains verdict-inert, and no partial block or observation
is reusable state.  The common stderr adapter carries the block dimension and
the isometry-prefixed formal-zero, exact-residual, monomial-cache, and
saturation counters that the verifier supplies for that phase.  This corrects
an observability loss at the adapter boundary; the fields remain operational
and have no scientific, execution, resume, or standalone authority.
The generic successor also admits an exact sufficient certificate before an
expensive determinant on a large `spec@v3` associator block.  At dimension 16
or greater, it reuses the literal-polynomial engine to prove every row inner
product of the square matrix equals the corresponding identity entry in
QQBar.  Conjugated values are private process-local derived tokens; every
nonempty residual still reaches exact arithmetic.  A successful row-isometry
proof supplies the conjugate transpose as an exact inverse.  A failed
isometry attempt is never a singularity verdict and falls through to the
unchanged determinant.  Smaller blocks and legacy `spec@v2` inputs retain the
determinant path, and the conjugate-token table is built lazily only when the
first eligible block is reached.  Fixed cache caps retain the same uncached
exact fallback, and progress distinguishes attempts, certificates,
determinant evaluations, and replay costs.  Focused exact Hadamard and
non-isometry controls, the full
A4 matrix verifier with an unchanged first-failure mutation, and
`Aff_1(F5)` pass.  The immutable survivor-five target run has
already closed the associator-invertibility subphase, but not the whole
verifier: all 296 blocks returned in about 169.18 seconds, with 295 unchanged
determinant evaluations and one exact row-isometry certificate for the
30-by-30 rho block.  That certificate used 250 formal-zero predicates, 182
exact residual evaluations, 33 exact residual-cache hits, 441 monomial
evaluations, and 760 monomial-cache hits, with neither cache saturated.  This
is terminal phase evidence for the sufficient certificate and observability.
The following residual-route matrix pentagon was stopped nonterminal after the
planned performance checkpoints, so no whole-run speed, memory, or category
result follows from it.
The ten exact-invariant Z5 keys are now accounted without collapsing local
validity into category identity.  All ten have complete current-reopened
verifier-positive bundles; the survivor-4 and survivor-7 immutable runs at
exact commit `35d5392d` each returned zero after all 61,250 matrix pentagon
predicates.  A clean complete-inventory call retains no partition and selects
survivor 10 versus survivor 7 as the first production pair.  The pair is now
active at immutable commit `e535c8e6`; its bounded positive routes missed and
the complete route entered coefficient-home construction without a negative
verdict.  Qualified successor `708c2fbd` de-duplicates exact QQBar values
before `minpoly` and exposes timed coefficient-field substages.  On the same
real input, an isolated observation retained 66 unique values from 2,994
coordinates.  Exact successor `4b2a6c48` reuses each classified minimal
polynomial only within that same coefficient-home call while retaining exact
first-occurrence order, equality admission, primitive-coefficient order, and
descriptor semantics.  Exact successor `42f42fe0` splits candidate scaling,
candidate addition, generator/value minimal-polynomial work, number-field
construction, field factorization, and exact embedding matching into paired
verdict-inert events.  Focused gates and the full immutable Python-plus-Julia
matrix-equivalence battery pass.  The older observation reached primitive
merge 44/63; all 82 main-thread stacks in a bounded read-only sample were in
QQBar binary arithmetic over FLINT polynomial factorization before the active
candidate returned.  This strongly localizes the current hour-scale wall but
does not establish convergence, a universal backend limit, or a real-input
speedup.  This closes the object-verification denominator and improves
execution evidence, not the selected equivalence quotient or a ten-distinct-
category claim.
Exact candidate `f0bbf466` now provides a non-default relative-extension
coefficient constructor for the localized wall.  Certified complete-root
overlap selects the exact relative factor, exact field isomorphisms transport
all coordinates, and one final exact QQBar root enumeration supplies the
unchanged descriptor/replay boundary.  Real, complex, contained,
overlapping-subfield, broken-observer, exact-coordinate, and independent replay
controls plus the immutable matrix-equivalence battery pass.  Label-only
successor `822505a2` distinguishes the emitter as
`embedded_relative_candidate@v1`.  There is no real Z5 observation and the
public route remains unchanged; the next same-input experiment waits for the
older isolated duplicate to release resources and compares exact replay and
downstream pair disposition rather than primitive-descriptor bytes.
Exact commit `18207c40` makes the first half of that comparison executable
without widening authority: one read-only driver reuses the exact pair loader,
value ordering, progress protocol, relative constructor, and public descriptor
replayer, proves both coordinate maps by exact QQBar equality, and returns only
an operational hash/count/degree/timing summary.  It neither emits the
descriptor body nor decides the pair.  The A4 control and CLI protocol pass;
the real Z5 run and downstream disposition remain open.
Exact commits `bddda97c` and `7b1098c0`, with transport-test successor
`eb421937`, close the second half of the experiment surface without adding a
new execution framework.  The internal proved-parent seam accepts the relative
constructor, and the existing Python snapshot executor plus Z5 pair owner carry
one registered explicit request while the public/default command remains
unchanged.  Experimental route evidence is retained even for operational
failure and cannot be reopened as a default result.  A fresh exact A4
differential returns the same terminal `DISTINCT` proof kind; this is control
evidence only, not a Z5 observation, speedup, equivalence result, or proposal-
method measurement.
A narrow proved-parent export and
two-root adapter now connect any two positive survivor closures to the existing
full-matrix C7 executor; they retain both complete source closures and the pair
receipt closure, with artifacts first and the root last. The focused A4
genuine-multiplicity control returns the existing direct exact gauge-witness
proof and reopens every reachable byte. This avoids a second equivalence
algorithm, but remains a one-pair candidate decision with no global quotient,
stable identity, or novelty authority. The clean-context LLM denominator
follows through the same complete compiler/verifier route before pairwise
equivalence and three-database comparison. A numerical miss or non-PROVED
terminal verifier outcome remains nonnegative and cannot support a
nonexistence or search-completeness claim.

The category-v2 bridge preserves endpoint evidence independently of pair
choice. It fully reopens the two-source pair archive, fresh-replays the existing
matrix kernel, and uses each source's own positive closed-presentation receipt
for the corresponding unclassified comparison subject. Using the
pair-specific replay receipt for both subjects would make the same presentation
acquire a different subject key in every comparison and therefore could not
support a finite selected scope. Proved-parent matrix results carry a fixed
authority-neutral provenance extension beside their mathematical witness. The
archive route validates that extension against the exact frozen pair and then
retains a content-bound mathematical-result projection with those already
validated provenance fields removed. The unchanged generic fresh replayer
accepts only the projection's original proof-specific exact field set and
re-proves it against the same bound presentations; it is not broadened to
accept arbitrary evidence. The source kernel, projection, replay receipt, and
endpoint receipts remain separate dependencies. This bridge adds no solver
and its output remains one terminal pair candidate with no stable category
identity, partition, quotient, census, external-comparison, novelty, release,
writer, or product authority.

The focused handoff control now also consumes two terminal pair outcomes in
the existing category-v2 selected-scope layer. Three complete verified
presentations form one two-member equivalence class and one singleton class;
the retained equivalence proof spans the first class and the retained exact
based-ring obstruction separates the two canonical class anchors. Every scope
member appears exactly once and no indeterminate pair remains. A thin
successor retains only the parent-receipt dependency bytes required by the
pair subjects and delegates the graph to the existing category-v2 scope,
partition, exact-closure, and root-last archive owners. Its bound 81-profile
registry is derived from the common registry by replacing exactly the matrix-
NF byte loader; the common registry itself is unchanged. The control fresh-
resolves the complete
graph, physically publishes the partition root last, publicly reopens it, and
fails closed on a missing unique presentation or a reused output directory.
This is a persisted finite contract control with domain-cover and census flags
false, not a real Z5 partition, global quotient, category identity, novelty,
release, writer, product, or lifecycle result.

The first symmetry-facing implementation checkpoint is now concrete, but it is
still a calibration surface rather than a discovery result.  It freezes all
eight two-by-two binary matrices on `V4 = (Z2)^2` whose symmetrization is
nonsingular.  Either proposal method submits only one strict typed matrix
parameter.  A single method-neutral constructor then emits the complete exact
pointed presentation with the `V4` group law, trivial associator, and
`R(a,b)=(-1)^(a^T M b)`.  Producer origin is retained for accounting but is not
consumed by construction, verification, or identity; the same parameter from
the deterministic and LLM-guided arms therefore has identical presentation
bytes.

This checkpoint reuses the ordinary proposal bundle and closed-object verifier
instead of introducing another execution framework.  A shared scalar
transport derives the logical N/F/R parents, the Atlas validity path provides
a second exact replay, and the existing scalar SP2 kernel supplies the
per-presentation braided identity.  The in-memory experiment keeps every
submitted slot in its denominator, distinguishes construction, ordinary
verification, logical replay, and SP2 invocations, and counts success only
after all four stages close.  All eight stratum points pass exact constructor
and transport controls.  A representative real-runtime control passed the
ordinary verifier, both logical replay implementations, and SP2; changing one
R sign was then rejected by an exact hexagon predicate.

The first bounded pair was frozen at exact commit `18785f9a` and then run
without changing its eight inputs.  The control took the first four matrices
in canonical stratum order.  The other arm was a main-agent structural
selection that fixed one off-diagonal orientation and covered all four
diagonal pairs.  All eight slots materialized complete exact `N/F/R`, passed
the ordinary and Atlas validity paths, and reached SP2 identity.  The control
had one distinct terminal SP2 identity, the selected arm had two, and one was
shared.  Observation
`pointed-v4-calibration-observation-sha256-22db988a42ef700ed8161eea4b28bee1e8e1340cc431995f32c3f5c3ea19c127`
binds the exact selections, inputs, plans, receipts, resources, and comparison.
This remains a 4+4 known/synthetic integration calibration: the second arm was
not an independent specialized proposer, hidden inference compute was not
attested, and one small selected difference cannot establish an LLM advantage
or a permanent LLM share.

A separate real-response successor is now implemented at exact commit
`aad50c27`; it does not relabel that historical main-agent selection as an LLM
run. The tool-free proposer may select exactly four codes from the same frozen
eight-point stratum, with duplicates retained as separate slots. Its accepted
response must carry a strict `openai-compat` `agent-run@v1` manifest. The
bridge freezes those inputs and the canonical first-four control before both
arms enter the unchanged complete constructor, ordinary verifier, logical
replay, and SP2 route, and it retains the complete exact presentation for every
terminal slot. Fake manifests are transport-test inputs only and fail at the
real bridge. Contract and mutation controls pass, while the actual real-model
response and 4+4 runtime observation remain absent. Therefore no measured
method advantage or allocation change follows.

This checkpoint does not compute a global family quotient, run C6/C7,
establish novelty, admit a category, or claim that exhausting these eight
presentations is a category census.

The first broader-family successor is a rank-five braided Tambara--Yamagami
constructor over `V4`.  Unlike the pointed calibration it contains one
noninvertible simple object.  The frozen normal-form stratum has four symmetric
nondegenerate sign bicharacters, two Tambara--Yamagami `tau` signs, four
generator square-root choices, and two final braiding signs, hence 64 exact
parameter presentations before any equivalence quotient.  The method-neutral
constructor uses inspected normal-basis associator and braiding formulas and
materializes each point as a complete `28 N / 106 F / 19 R` scalar
presentation.  All 64 points pass the strict parameter/ruleset/component and
local formula checks.  One representative passed all 5,840 ordinary pentagon
and 1,640 ordinary two-hexagon predicates; flipping only `R(m,m->0)` preserved
the pentagons and was disproved at an exact hexagon predicate.  The shared
finite-symmetry proposal adapter retains producer origin only for accounting,
so deterministic and main-agent copies of one parameter produce identical
proposal bytes.

The 64-point denominator is a literature-derived normal-form parameter
stratum, not 64 inequivalent categories.  A family quotient, SP2 partition,
C6/C7 assurance, external comparison, novelty, admission, and release all
remain open.  The first matched TY subset is now pre-registered by selection
`braided-ty-v4-calibration-selection-sha256-3fc0ca4fbd8c71bf2f89d0dcb0e6da23910ee69acd2a3e5c9374763a235f04a4`.
The deterministic arm takes canonical points 1--4.  The main-agent structural
arm takes points 8, 29, 35, and 58, covering all four bicharacter matrices and
balancing each of `tau`, both generator signs, and `epsilon` two-to-two.  The
already observed representative point 16 is excluded from both arms.  All
sixteen parameter/envelope files are deterministically materializable and all
eight selected parameters compile to complete unverified `N/F/R`; no selected
point ordinary, Atlas, or SP2 outcome was available at freeze time.  A thin
executor now reuses the shared finite-symmetry slot chain, ordinary verifier,
logical replay, and SP2 owner without adding persistence or resume state.  It
retains every slot in the denominator and embeds complete exact N/F/R bytes
only for slots that close all three verification/identity gates; unresolved or
rejected materializations cannot be emitted as categories.  Its no-runtime
control accounts for all eight operationally unresolved slots and its
progress/accounting tamper controls pass.

Exact commit `fa6df6ca` then ran the frozen 4+4 selection without changing any
input.  All eight slots materialized complete `28 N / 106 F / 19 R`, passed
the ordinary verifier and logical replay, and reached SP2 identity.  Each arm
had four terminal slots and four distinct SP2 identities, with one identity
shared between the arms.  Observation
`braided-ty-v4-calibration-observation-sha256-e4c64461315f3082698735c2dc962742f07b8d9b5f71619b4ae3e6023d754217`
binds the exact inputs, outputs, and resource accounting; its canonical result
SHA-256 is `9f734e9b055bdafa591b36f2857c3be6a2d8fda94612c3c4682ea33a327aa6b8`.
The equal distinct-identity yield supplies no evidence for a structural-arm
advantage.  Hidden inference compute was not attested, and this known-family
calibration still cannot select an LLM share or permanent proposer role.

The selected bounded stratum is the 32 labelled quadratic-form parameters
on `V4=(Z/2)^2`: `p^(0),p^(1)` each range over `0,1,2,3`, while
`q^(0,1)` ranges over `0,1`. Braunling, Theorem 8.1 and equations (8.1)--(8.2),
supplies the explicit abelian `3`-cocycle representative: its multiplicative
`h` becomes scalar `F` and its `c` becomes scalar `R` in the repository
convention. Its implementation materializes complete exact `N/F/R` and
encodes all fourth roots without numerical selectors. Ordinary-verifier
qualification and the fixed campaign implementation are complete.  The real
terminal SP2 outcome below measures distinct internal identities only inside
this selected labelled stratum; no point thereby becomes externally novel or
admitted to the product.
<!-- scientific-ref:Braunling_pointed_braided_quadratic_cocycle@arxiv_2005_05243v1 -->

This finite source parameter cover includes nontrivial associators and moves
beyond the existing trivial-`F` bicharacter control, but it is still a known
classification slice. It is not an automorphism quotient, external novelty
result, or permanent proposer-allocation experiment. Its purpose is to close
and measure the first discovery-oriented compiler/dedup loop before rank-eight
widening. Neither an `N` tensor nor uncompiled numerical invariants count as a
category, and this work does not wait for the running rank-four category-
coordinate search.

The constructor/ordinary-verifier checkpoint is now implemented.  The strict
parameter schema and deterministic constructor enumerate all 32 labelled
points, emit complete exact `16 N / 27 F / 9 R`, and identify 24 points with
nontrivial associator coordinates.  Per point, an implementation-local exact
replay checks 256 cocycle pentagons plus 64 left and 64 right abelian
hexagons.  An opt-in canonical Julia-verifier manifest then returned
`PROVED` for all 32 complete specs and `DISPROVED` for a deliberate semion
braiding mutation.  The shared proposal adapter and retained-outcome bridge
pass their three-family focused controls.  These results qualify formula
materialization and ordinary verification.  A fixed terminal campaign owner
now binds the exact clean commit/tree, stratum/ruleset and all 32 input pairs,
delegates every member to the existing retained-outcome bridge, and permits
continuation only for complete identical-plan members.  Partial bridge staging
is orphaned and recomputed; changed code or bytes fail closed; an unresolved
member suppresses the SP2 partition; and a terminal campaign is never a resume
input.  Focused controls pass.  At exact commit `785b4611`, the fixed campaign
returned zero, published `RESULT`, `PARTITION`, and root-last `COMPLETE`, and
deeply publicly reopened all 32 complete `16/27/9` presentations.  It records
zero unresolved members and ten exact SP2 classes of sizes
`1/3/3/6/3/3/3/6/1/3`, hence 22 duplicate presentations.  The terminal
campaign is not a resume input.  This closes the selected-stratum compiler and
dedup calibration only; it grants no global quotient/census, external novelty,
admission, release, writer, product, lifecycle, or proposer-allocation authority.

Exact commit `d610fa8abb77e6a4f1c3f97f4fc69bdd2dee8942` now closes the
first genuine-multiplicity throughput calibration for that compiler boundary.
The existing finite-group representation constructor was extended in place:
it retains every exact Clebsch--Gordan inclusion, derives the dual projection
bases, and emits complete matrix F and symmetric-flip R blocks in the public
source-row/target-column convention.  A fresh A4 construction, without reading
the shipped F/R fixture, emitted 19 nonzero fusion rows, 123 complete F
coordinates, and 15 complete R coordinates with maximum multiplicity two, and
passed all 1,846 matrix-pentagon and 356
matrix-hexagon predicates.  The rank-five `Aff_1(F5)` calibration then emitted
`29/376/28` coordinates with maximum multiplicity three and
`rho^2=x0+x1+x2+x3+3rho`.  Its 23,707-byte exact spec has SHA-256
`ed4d214edb94a641b55a0388d0a6bb1066e40522b087869bcebcec5a088eb666`;
a separate general-verifier process closed all 8,317 matrix-pentagon and 946
matrix-hexagon predicates with no unknown coordinate selection or solver call.
Retained run `finite-group-matrix-aff1f5-d610fa8-20260827T051906Z` binds
generation SHA-256 `06a54a39c5a8c3b5b2b914d8b8d5076a65e333bd606a8b7ddd038b03438c0650`,
replay SHA-256 `f0c37488160d3f22928b3d1b7acb6bba31867a85e65137f93488154afccee294`,
and progress SHA-256 `52bbc6598337cfe1a101c884f2bc0a7d2196527d5f9fccd90bc1eca1a173165d`.

This calibration is a known representation-category construction, not a new
category or an AI-yield result.  It grants no family quotient, category
identity, equivalence, external comparison, novelty, admission, census,
lifecycle, or permanent-proposer authority.

Exact commit `a24d3289243620482a9a7a3cd0119b62f07adb20` then closed the
first low-dimensional Cuntz-invariant-to-complete-F compiler calibration.  It
binds the `Z3+3` specialization of the exact Evans--Gannon Corollary 5
equations, derives the algebraic branch values without using the source's
decimal table, replays the Cuntz invariant equations, reconstructs the
endomorphisms and inclusion bases, and computes every associator entry as an
exact path-basis change.  Both exact conjugate branches emit 19 nonzero fusion
rows, 263 complete matrix F coordinates, no R coordinates, and maximum fusion
multiplicity three.  Separate general-verifier processes prove all 5,346
matrix pentagon predicates for each branch.  The primary 20,520-byte spec has
SHA-256 `fff1aa6b47943bc0c03e1e60d1c56d8b5a5c7b6bc36726b176069deebc4fe5bc`;
the conjugate 20,530-byte spec has SHA-256
`2689d2a3b82af7405ab34af482cc6433b5cb34b5679c088b764339862f2db351`.
Retained run `z3-plus-3-cuntz-pair-a24d328-20260827T053938Z` binds progress
SHA-256 `8ae42b71c66891a242773429668725d02272d8a93d7d55deaa9790e514003724`
and fresh-replay SHA-256 values
`7ee53c61ee6c1a17d990fc005aae5897cbb966b4ab90c1835b7fb9a141722c3a`
and `47469f81ab546494eab94fe03061c4d473d515f1859e58a764bf2179f76d9191`.
The four compiler phases report exact terminal denominators `1/88/64/108`;
all progress fields are explicitly verdict-inert.

These are known fusion-category presentations used to calibrate the compiler,
not discovery or evidence for an AI share.  No braiding was constructed, and
the run grants no category identity, equivalence between the two branches,
external comparison, novelty, admission, census, lifecycle, or
permanent-proposer authority.

Exact commits `af828b79`, `cf239536`, `764a6a7e`, and `c46d794e` now close the
next method-neutral boundary.  The generic checker/compiler accepts exact
cyclic `Z_n+n` invariants while retaining the calibrated `Z3+3` wrapper.  A
strict no-category-authority artifact carries one complete low-dimensional
compiler input.  Separately, the source-blind target enumerator proves the
declared finite pairing/`a`/`c` denominator directly from the exact equations
and leaves every `b` coordinate absent.  The frozen `Z5+5` calibration target
has 12 base branches and 41 residuals per branch (492 branch-residual slots);
its 13,858-byte SHA-256 is
`e586784147d436ccb721423bc0e381a83661bc9129bcea592b20965278cac976`.
The already pre-registered `Z14+14` blind-discovery target has 36 base branches
and 239 residuals per branch (8,604 slots); its 125,205-byte SHA-256 is
`8ae2dc12c0bd954da897ed0c36be398dc02df24b909002a3f94da90ae69cc074`.
Fresh processes re-derived both exact target artifacts.  A residual-slot count
is expressly not an independent equation rank, and neither target contains a
`b` solution, F/R coordinates, category verdict, equivalence result, external
comparison answer, or proposal-method selection.

The equal-slot `Z5+5` denominator and common seed-to-exact-`b` boundary are now
frozen.  The mechanical arm has accounted for all 48 slots and retains 23
exact occurrences under ten exact-invariant coordinate keys.  All ten complete
survivor bundles deep-reopen with the unchanged general matrix verifier equal
to `PROVED`.  The preselected survivor-1-versus-10 run produced
a replayed exact permutation-gauge witness, but a stricter current replay found
that its artifact mislabeled the structured search as a direct hit.  The
mathematical equivalence remains a historical observation; the root is not
current category-v2 or partition evidence.  A corrected root and fresh
category-v2 handoff now close that selected edge; no quotient of all ten keys
follows.  Complete the remaining planner-selected equivalence calibration,
then freeze the measured execution
budget before opening the already frozen `Z14+14` discovery target.  The
[pointed-V4 calibration review](../reports/pointed-v4-terminal-calibration-and-next-stratum-selection-2026-08-27.md)
records why that target is selected but still gated.  LLM participation
remains limited to ansatz or seed proposal until measured terminal evidence
justifies more; only complete exact presentations accepted by the unchanged
general matrix verifier and resolved by exact identity/equivalence count as
distinct category yield.
The [focused Z5 pair review](../reports/z5-permutation-gauge-equivalence-optimization-2026-08-27.md)
records the bounded-positive optimization, historical bundle, subsequent
provenance correction, and remaining nonclaims.

## Experiment required before registering a permanent subagent

Use the implemented non-canonical `theory-candidate@v1` envelope, which carries
multiple payload kinds without pretending they have equal semantics. Factor
the experiment so “who proposes” is not confused with “what is proposed.”
Under the same fixed checker and source firewall, compare:

1. a mechanical-only baseline selected by the main agent;
2. direct proposal by the main agent through the same envelope;
3. on-demand delegation of the same proposal task and representation to a
   separate worker; and
4. a specialized topology worker, tested on both structured ansatzes or
   restricted constructors and direct exact or exactifiable data on
   appropriately small instances.

The main-agent and worker comparisons must receive equivalent allowed inputs,
feedback, exactification tools, and budgets. The representation comparison must
hold placement fixed where possible. Otherwise a result cannot tell whether
specialization, delegation, representation, or merely extra compute caused the
difference.

Two budget controls are required. First, compare equal total inference and
tool budgets at the whole-system level, including context transfer and
coordination. Second, compare every delegated arm against a main-agent-only arm
that may spend the same marginal budget on additional independent proposals.
Without the second control, a “subagent advantage” may mean only that the
experiment bought more samples.

The experiment has two parts:

- **calibration:** held-out known/synthetic objects and deliberately invalid
  controls test whether the method can produce and repair useful proposals
  without evaluator leakage; and
- **blind discovery:** no external-database content, identifiers, ordering, or
  answer-key scheduling is available until the proposal set is frozen.

The first generated structured-ansatz boundary is now implemented as a
deliberately smaller precursor to the full placement experiment. It compares
one context-free and one literature-informed prompt under the same tool-free
backend allowlist, configured wall-time budget, output-token ceiling, target
ranks, proposal count, and absence of feedback. The context-free route does
not read the inspected-literature file. Accepted outputs are exactly two
untrusted multiplicity-free scalar N ansatzes, ordered rank four then rank five;
they contain no F/R coordinates and carry no verdict or lifecycle authority.
The run manifest records model and provider-reported token counts when present,
but explicitly does not treat the configured envelope or reported usage as an
attestation of equal hidden inference compute. The thin materialization bridge
is now implemented. It consumes both exact accepted response bytes and both
AgentSystem run manifests; requires the same backend, model, configured tool
set, wall budget, output ceiling, and feedback count; requires distinct run and
task identities; and retains each arm's separately reported usage without
requiring equality. It freezes the four ansatzes as ordinary theory-candidate
inputs, builds the existing matched plans and informed-arm attributions, and
deeply reconstructs a strict finite topology. A focused test sends all four
valid controls through the existing exactifier and proves that a schema-valid
unit-law fault is rejected there. The bridge neither runs F/R nor publishes a
result, checkpoint, or scientific authority. Its explicit pre-F/R review
command reopens the package, runs all four public exactifier/observation calls
inside a temporary tree, and returns an authority-free exactified/rejected
vector while leaving the package byte-for-byte unchanged. For each exactified
N-only row it also calls the existing source-blind structural profiler and
reports F-coordinate count, gauge-character rank, raw pentagon rows, and
structurally nonzero right-hand-side terms. Those integers help decide whether
to enter an expensive solver, but predict neither runtime nor categorifiability.
The review is cheap, ephemeral, and deliberately not resumable or reusable. No
new execution framework is needed for the next stage: the generated-arm
wrapper always retains two submitted proposals in the method denominator,
selects only `EXACTIFIED_N_ONLY` rows and same-ordinal informed attributions for
the existing whole-candidate outcome/resume owner, and returns an in-memory
observation containing the owner's unchanged evaluation. Zero exactified rows
create no outcome root and are not nonexistence; one exactified row remains
one of two proposed, not one of one. The paired wrapper likewise retains both
rejection counts and uses the existing comparison only when both arms have an
outcome evaluation. No real pair has run; the next step is the frozen two-arm
generation, inspection of this review, and then those already wired outcome
routes.

Report a vector, not one score:

- schema-valid, exactly representable, and checker-valid proposal rates;
- distinct exact equivalence classes and construction lineages;
- verifier and exactification cost per distinct admitted candidate;
- duplicate, malformed, unresolved, and operational-failure rates;
- diversity across rank, multiplicity, number-field degree, and family;
- sensitivity across model, prompt/policy, feedback mode, and repeated runs;
- human interventions and agent/subagent coordination overhead; and
- whether a useful pattern can be compiled into deterministic machinery.

All scientific outcomes come from the unchanged verifier and replay paths.
Search efficiency selects a proposal method; it never changes the admission
bar.

The permanent-role decision is made from a pre-registered vector of results,
not one successful anecdote or aggregate score. A specialized profile is
registered only if its advantage over main-agent-direct and on-demand workers
is robust across held-out strata and repeated runs, and the benefit is not
explained solely by more context, tools, or compute. If that evidence is absent,
the system keeps a generic proposal contract and uses the main agent or
one-off workers as appropriate; this is a successful experimental conclusion,
not a failure to be “agentic.”

## Clean-room and retention semantics

Stochastic rediscovery is not a scientific proof obligation. Every admitted
candidate must be re-verifiable from a frozen exact presentation and evidence
bundle, while its discovery transcript is provenance rather than authority.

The final restart should therefore distinguish:

1. **generative replay:** L0 windows and symmetry manifests rerun from declared
   mathematical parameters and earn their coverage claims; and
2. **retained-proposal replay:** internally generated, out-of-window heuristic
   candidates are independently reverified from their exact proposal artifacts
   without consulting an external database.

Requiring a stochastic model to rediscover the same object would make a valid
database non-reproducible for no scientific benefit. Conversely, feeding
retained heuristic candidates into a completeness count would be invalid. The
product and its release views must label these two provenance routes
separately.

## Implementation order

1. ✅ `main-agent-action@v1` over typed state and the allowlisted task
   registry.
2. ✅ Main-agent one-action nomination, deterministic revalidation/execution,
   and creation-order FIFO fallback.
3. ✅ Frozen-run identity, blind-source firewall, exact registry/manifest item
   accounting, coverage binding, and unchanged downstream state-advance
   postconditions.
4. ✅ One-level delegation to the exact registered worker capability; no
   nomination can add a profile, tool, verb, writable tree, or nested
   controller.
5. ✅ Add the generic theory-candidate envelope and claim-gated mechanical
   proposal/replay/admission actions.
6. On the Stage-I product critical path, retain the passing real two-package
   category-writer extension, independently qualify the raw causal symmetry
   package, and connect both coordinates to the same released
   current view; do not make this deterministic integration wait for an AI-
   proposer experiment.
7. ✅ Implement the bounded tool-free context-free/literature-informed
   rank-four/rank-five structured-ansatz response and generation-observation
   boundary, without claiming equal hidden compute or running a real pair.
8. ✅ Materialize accepted response rows and exact run manifests through the
   existing candidate, attribution, plan, and exactifier owners, without
   adding an execution or persistence framework.
9. Run one bounded source-blind pair, record schema-valid and exactified yield,
   and route only exactified rows through complete outcomes without external
   answer-key access.
10. In parallel or after that bridge is stable, run the broader controlled
   placement and representation comparison above.
11. Register a permanent topo-data proposer profile only if the experiment
   identifies a useful role and representation. Otherwise the main agent
   continues to use mechanical workers and creates one-off experimental
   workers when justified.

## Open decisions

- whether evidence from real control waves ever justifies extending the
  deliberately single-action v1 contract to a bounded DAG;
- the exact division between a proposal payload and generated code;
- whether search-facing and admission checkers need process or implementation
  separation for adaptive AI campaigns;
- what minimum retained provenance is scientifically useful without committing
  full private transcripts; and
- the experiment's first rank/family/field strata and fixed compute budgets.
