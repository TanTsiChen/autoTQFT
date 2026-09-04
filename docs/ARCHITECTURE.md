# Current architecture

This document owns the live system shape. It does not restate historical
implementation chronology; dated reports and ADRs retain that record.

## 1. Scientific vertical

The current theory architecture is the direct image of one scientific loop:

```text
proposal                 untrusted, method-labelled
  |
  v
exact completion         complete N/F or N/F/R for the asserted profile
  |
  v
exact verification       qualified verdict for the frozen complete bytes
  |
  v
identity/equivalence     exact deduplication at the declared scope
  |
  v
retained evidence        content-bound, root-last, reopenable
```

No stage may infer a stronger claim from a prior stage's success. In
particular, proposal success is not category existence, verifier success is not
novelty, and one pair decision is not a global quotient.

## 2. Live owners

The live Python code is under `prototype/autotqft/`:

| Package | Responsibility | Main public boundary |
| --- | --- | --- |
| `search` | method-neutral candidate envelope and exact finite-symmetry constructors | validate/build parameter candidates; construct complete family data |
| `completion` | request/bundle accounting and deterministic materialization | complete one supported symmetry parameter into a process-local exact proposal batch |
| `verification` | complete-spec validation, exact backend execution, and typed receipts | verify and freeze one complete presentation |
| `identity` | based-ring spine, gauge lattice, and complete scalar SP2 | compute or validate identity for the same frozen complete spec |
| `evidence` | canonical JSON, references, atomic files, and retained result | run or reopen one complete finite-symmetry result |
| `backends` | exact-runtime observation only | observe the configured exact runtime without owning science |

The retained finite-symmetry entrypoint is
`autotqft.evidence.finite_symmetry.run_real`; its public read path is
`reopen`. It accepts a method-labelled parameter candidate, completes exact
`N/F/R`, requires a positive verifier result, computes identity, writes all
closed artifacts to staging, validates them, and publishes the directory
atomically. It has no partial-result resume path.

The live exact Julia closure is intentionally narrow:

- `prototype/jl/scalar_closed_driver.jl` with `src/ScalarSpec.jl` and
  `src/ClosedScalar.jl` owns scalar based-ring, pentagon, and hexagon checks;
- `prototype/jl/scalar_identity_driver.jl` with `src/ScalarIdentity.jl` owns
  exact scalar SP2 kernel computation;
- `prototype/jl/scalar_independent_c6_driver.jl` with
  `src/AtlasFIndependent.jl` and `src/AtlasRIndependent.jl` owns the selected
  separate exact C6 replay used to qualify a closed scalar presentation;
- `src/Exact.jl`, `src/CanonicalIdentity.jl`,
  `src/IdentityDomainRegistry.jl`, and `src/CanonicalGaugeLattice.jl` are the
  shared exact identity substrate; and
- `scientific_exact_verifier_progress.jl` and
  `exact_runtime_probe.jl` expose verdict-inert progress/runtime observations.

The verifier executes a frozen source snapshot whose component references are
bound into its receipt. Python independently checks the identity result's
complete coordinate domain, canonical gauge lattice, and SP2 envelope binding.
It does not independently reevaluate every exact invariant value. Binding the
identity implementation/evaluator and any claim-required independent C7 replay
remain release-review items, not hidden current authority.

## 3. Repository lifecycle

Every executable source has one class in
`scripts/source_lifecycle_inventory.csv`:

- `live-core`: current owner used by an active scientific or repository path;
- `claim-scoped`: a named experiment, qualification, mutation, or milestone;
- `historical`: supported frozen replay with no current import; or
- `retire`: a reviewed predecessor waiting for physical removal.

The inventory gate rejects unclassified source, a flat `prototype/*.py` live
owner, live imports/includes of non-live source, non-live package initializers,
live `sys.path` mutation, and live cross-stage private calls.

The large flat `prototype/` tree is transitional claim/history laboratory
debt, not the architecture or desired end state of the current vertical.
Lifecycle classification prevents it from silently re-entering live code, but
classification alone neither makes the repository focused nor grants a
retention reason. It is not bulk-moved or deleted from static reachability
alone: source-bound artifacts, dynamic includes, and selected independent
replay consumers must be resolved first. After that review, an obsolete whole
owner/backend/glue/test chain is removed rather than preserved behind a
wrapper or merely moved to another historical directory.

The flat-current Atlas candidate graph is not a live owner. Its frozen
artifacts and selected mathematical validators remain claim-scoped. Its stale
composite Runtime and final admission/support/state/assembly/session consumer
are now absent, together with the unselected current-CR1 and selected-origin
projection replay. The downstream scalar/A1 release profile, origin-support,
Runtime, callback/source projection, and repository-envelope audit graph is
also absent; none is refreshed or preserved behind compatibility wrappers. Pure
category-v2 claim and assurance-qualification semantics remain independently
testable without that aggregate. No broad flat-current writer is selected: a
future Atlas role must establish a new proposition-sized differential and
build only its minimum successor from read-only inputs.

The stale independent-C6 through category-membership composite Runtime
loaders and registry-v17 scanner are absent from the current architecture. The
exact 43-file independent-C7 source declaration now belongs directly to
`category_l0_exact_independent_c7_archive_core_candidate`; selected R4
consumers bind that core rather than the retired CR-1 wrapper. The separate
single-sample factorized replay tree is absent after P1-R75. The shared
independent-C6 archive core now consumes the current
`autotqft.verification.independent_scalar_c6` boundary directly. The obsolete
causal finite-family package/release/qualification graph and its legacy causal
external-modular consumer are absent; the independent exact modular comparator
used by the current source-shaped comparison remains. Frozen candidate bytes
and Layer-49/58/62/66 replays remain historical evidence, not current
orchestration.

Obsolete flat-current control Runtimes and their predecessor inventory
wrappers are not architecture layers. Current consumers use direct
source-closed components or named independent replay paths; immutable frozen
records remain at their producing revisions. No compatibility Runtime or
reminted artifact replaces a removed aggregate.

The executable Python CR-1 receipt/successor, source-blind-postfreeze, and
full own-canon-index graph is absent after P1-R76. The selected source-blind
known-match sentinel uses the existing survivor-identity coordinate owner and
retains complete N/F/R, verifier, identity, and own-canon comparison checks.
P1-R77 also removes the stale executable numbered Atlas component/subject/
identity ladder and unselected Python refinement packaging. P1-R90 completes
the residual direct-component cut: the flat current component loader and the
eight lower identity/subject sources are absent, while its frozen descriptor
artifact remains unchanged as historical evidence. N uses its direct owner
functions. The based-ring E3 owner constructs and validates its own exact
28-file source/toolchain binding and no longer accepts a generic caller-
supplied component identity. No compatibility Runtime or refreshed descriptor
replaces the retired sources. The independent Julia refinement checkers remain.
P1-R91 also removes the package-specific Layer-37-through-85 independent Julia
archive chain and its G5 launcher. Its frozen records and schemas remain
historical evidence, but the absent package bytes and old release graph are not
current architecture. G5 now selects the minimum current verifier, identity,
and claim-required independent checks for each named milestone.
P1-R92 removes the remaining complete-envelope Python transport and fixed
Julia CR-1 archive replay. Those six sources formed a self-consuming
archive-only assurance implementation and did not recompute category algebra.
Their schemas, reports, external archive/receipt bytes, and exact producing
revisions remain the historical replay boundary; they are not live search,
verification, identity, or evidence-publication owners.

P1-R93 removes the self-consuming category-v2 release/qualification and
lane-neutral handoff package. The retained category-v2 owner still represents
exact members, pair dispositions, and finite partitions used by selected
claim-scoped experiments; the live five-stage vertical owns complete-category
verification and evidence publication. Frozen runtime JSON and its referenced
schemas remain historical evidence, not executable architecture layers.

P1-R94 removes the Kac native-profile primary/replay experiment and the
process-local selected-native adapter stream. Their only cross-cluster edge
was the stream's full integration control; neither had a current scientific
consumer. Current external architecture retains the source-record union,
three-database role/capability policy and scope, generic and AnyonWiki native
profiles, exact-negative path, and reviewed Kac/GHY A1 bridge decisions. Kac
semantic inputs and captures remain data, not an executable adapter layer.
Future external benchmarking must attach a minimum source-specific adapter to
a selected current comparison consumer; the retired diagnostic is not a
compatibility layer.

P1-R95 removes the GHY native-profile primary/replay experiment and its
private successor-projection and legacy-adapter contracts. Its only executable
consumers were its own controls; it was not the current union, policy, scope,
comparison, or A1 bridge owner. The GHY legacy universe, source captures,
legacy/current semantic documents and schemas, current-support adapter
contract, and targeted A1 bridge decisions remain. A future GHY comparison
consumer may add the minimum normalization it actually needs, but the removed
process-local parser/replay pair is not an architectural compatibility layer.

P1-R96 removes the process-local AnyonWiki exact-`S+h` primary/replay profile,
source-datum-validity checkers, backend wrappers, and source-specific modular
comparison integration. They formed a self-consuming experiment rather than
the current external-comparison architecture. The shared Julia exact parser
remains because independent based-ring FP derivation consumes it; this is a
mathematical dependency, not retention of the retired profile/campaign layer.
The current external boundary remains the AnyonWiki source universe,
occurrence inventory, accepted source semantics, generic exact modular
comparator, exact-negative path, three-source union, targeted A1 bridges,
frozen reports, and external source data. The complete historical 410-pair
validity campaign remains recorded at its exact producing commit; it is not a
current architecture layer, and current executable replay is deferred. Its
assertion-level observations have no source-truth or disposition authority.

P1-R78 removes the completed executable L0 qualification/performance/
activation producer chain. The retained L0 experiment consists of the
partial-canonical and incremental-associativity implementations plus the v3
whole-subtree campaign; it consumes the immutable activation-review JSON as a
content-bound selection prerequisite. That JSON and the earlier qualification
JSON, schemas, Lean proofs, released rings, and producing Git revisions remain
evidence, but their one-shot writers and private controls are not current
architecture layers.

P1-R79 removes the separate A1 fusion-path verifier/performance experiment,
including its level-five construction freeze and the unmaterialized
levels-five-through-thirteen differential. That candidate was source-bound to
an older dense `Verify.jl` and therefore failed closed rather than silently
claiming equivalence after the verifier changed. The current architecture does
not replace it with a wrapper: complete A1 construction, dense exact
verification, identity, persistence, dual-origin replay, and the independent
family same-campaign resume path remain the selected scientific controls. The
frozen scheduler-qualification JSON and its schema remain evidence, not an
executable architecture layer.

P1-R80 removed the last executable flat-current composite Runtime consumer.
At that checkpoint the package-specific G5 path still used the
Layer-85-to-37 chain and `CompleteEnvelopeIndependentReplay`; P1-R91 later
retired that historical package path after its archive became unavailable and
its current scientific replacement was named, and P1-R92 later retired the
residual archive-only reader/transport cluster after the surviving real
archives reopened. The generic exact record engine and direct F/R C7 owners
remain available to selected current consumers.
Frozen Runtime, layer, and observation JSON retain their historical bytes.

P1-R81 removes the last isolated process-local symmetry-primary F-to-R
validity splitter. It was a tested optimization experiment, not a selected
architecture owner: no consumer used its private receipts, and its R driver
avoided pentagon only by retaining a live positive F execution in the same
process. The current architecture keeps the complete A1 construction,
pentagon/two-hexagon verification, independent member replay, identity, and
persistence paths. It does not retain a second receipt framework solely for
that unselected optimization.

P1-R82 removes the separate bounded-rank-five planning-manifest owner. The
active architecture already exposes the complete released L0 canon, including
all sixteen rank-five based rings, as the direct input boundary. No duplicate
executable manifest layer is retained merely to describe a future category
run; when selected, that run must bind the current canon and add only the
actual proposal/completion/verification stages it executes.

P1-R83 removed the remaining executable readers for the stale flat-current
88-profile scalar/A1 projection. Frozen JSON and schemas remain evidence, but
they are not architecture owners. Current verified search uses the five-stage
live vertical directly; P1-R91 subsequently removed the separate 85-profile
historical G5 execution path.

P1-R84 removes the separate process-local callback activation Runtime. The
retained flat descriptor owner now source-validates one selected component
when its existing descriptor binding is minted or checked; it does not import
or return the callback. Current N and based-ring controls call their named
owners directly and retain the same eleven descriptor identities. The stale
F/R/scalar projection remains fail-closed inside the immutable descriptor
artifact and is not treated as a current test dependency. Frozen Runtime and
repository-envelope JSON retain their historical callback identities without
keeping executable callback-loader glue in the architecture.

P1-R85 removes the residual scalar/A1 release-snapshot executables. They were
self-consuming readers and controls around occurrence, callback-binding,
registry-snapshot, and semantic-seed artifacts, not architecture stages. The
selected archive path remains the independent Layer 37--85 receipt chain, and
the current search path remains the five-stage live vertical. Frozen data and
schemas remain evidence and are not regenerated or rewritten by this cut.

Schemas, fixtures, `kb/`, and generated scientific data are data/evidence, not
executable owners. Released or completed database bytes are never rewritten by
repository contraction.

## 4. Proposal lanes and methods

Scientific coordinates and proposal mechanisms are orthogonal:

```text
coordinates: category | symmetry
methods: deterministic | LLM | GAP | literature-informed | human | other
```

The first rapid path implements finite symmetry families for which a small
parameter deterministically yields complete exact category data. A model may
suggest the parameter; it never supplies a validity verdict. The generic
category lane may solve pentagon/braiding systems, but every normal-return
candidate enters the same complete verification and identity boundary.

The matched pointed-V4 model calibration is an aggregate consumer of the
public `autotqft.evidence.finite_symmetry.run_real` entrypoint, not another
scientific vertical. Its plan/accounting code compares proposal methods; each
successful slot is independently retained and publicly reopened by the common
bridge before the aggregate observation can exist.

The live `search.pointed_quadratic` owner has two immutable profiles over the
same exact finite-abelian construction: the established V4 calibration and a
64-point `Z/2 x Z/4` pre-S2 domain. The latter has one designated control and
one selected orbit mate through the common bridge, plus an exact 30-orbit
parameter audit, but is intentionally absent from `finite_symmetry_campaign`.
Supporting a constructor route does not open a campaign, freeze a source-blind
denominator, or grant proposer allocation.

The claim-scoped `autotqft.search.finite_symmetry_campaign` owner runs a fixed
finite constructor denominator through that same public bridge. It adds one
pre-run plan, conservative reuse of a whole independently reopened member
inside the identical incomplete campaign, and one root-last terminal SP2
partition. It does not own family formulas, completion, verification,
identity, release, or a generic workflow framework.

The model arm is a claim-scoped direct call owned by
`autotqft.search.pointed_bicharacter_proposer`. It sends one fixed tool-free
request, validates the existing four-slot response, and writes the existing
portable run manifest last. It is not a scheduler, retry system, agent role,
or alternate completion/verifier/evidence path.

The standalone `first_positive` Python/Julia wrapper is not an architecture
layer. Its self-contained candidate experiment remains recoverable from Git;
current category-coordinate work uses the causal attempt boundary that archives
every normal-return proposal before exact batch verification. The exact solver
and ring runner are retained independently of either wrapper.

The frozen A1 level-14 A0 JSON remains an authority-free performance
denominator; its executable generator/test are retired. It has no dedicated
execution architecture: a future selected stress run must use the retained A1
constructor and cross the minimum current completion, verifier, and evidence
boundaries instead of restoring the retired parallel persistence harness.

The frozen released-L0 rank-five manifest likewise remains an exact input
denominator, not an active search owner. Its never-run parallel
execution/persistence wrapper is absent. A future selected rank-five
experiment must use the minimum current completion, verifier, identity, and
evidence boundaries.

GAP is useful for group, cohomology, orbit, and representation computations.
It is not assumed to replace a symbolic pentagon solver. Backend selection is
made per exact proposition and fixed workload.

## 5. Trust boundaries

Trust attaches to a proposition and its frozen evidence, not to a language,
agent, package, or actor.

- Proposal engines are untrusted.
- Exact constructors establish completeness of the emitted coordinate set but
  do not establish coherence.
- The canonical verifier establishes only its declared exact predicates.
- The evidence owner invokes identity/equivalence only after exact verification
  of the same frozen subject; the identity kernel declares its transformation
  scope but does not re-prove validity.
- Independent implementations remain separate when their independence is
  evidence.
- Operational telemetry has scientific, execution, resume, and standalone
  authority false.
- Writer, admission, release, and product state require separate reviewed
  boundaries.

Failures remain typed: invalid, incomplete, unsupported, unresolved,
resource-exhausted, and implementation failure are not mathematical
disproofs. A search miss is not a nonexistence certificate.

## 6. Python, Julia, and native backends

Python owns new orchestration, contracts, filesystem publication, environment
scrubbing, failure semantics, and evidence assembly. Julia remains where an
exact algebraic kernel, measured threaded kernel, independent implementation,
or historical compatibility boundary justifies it.

The selected Z14 feasibility boundary follows this split without introducing
a campaign framework. `autotqft.search.cyclic_near_group_z14_slot` owns each
exact request, source-blind environment, process/progress failure semantics,
and complete-slot checkpoint. Its only plan-level consumer is the fixed four
mechanical directions of the first exact branch, executed serially through the
same slot owner and the frozen fresh/resume ceilings. It reaches the current
Julia numerical and exactification kernel only through
`autotqft.backends.julia_process`; the claim-scoped Julia driver consumes the
public validated seed-slot kernel seam and owns no scheduling, persistence,
category verdict, or downstream completion/verification stage.

The claim-scoped cyclic near-group kernel now contains two additional solver
routes inside its existing exactification owner, not a second framework.
`cyclic_phase_b_seed` and `refine_cyclic_phase_seed` preserve the theorem-level
modulus/conjugation constraints while optimizing the unchanged full residual
target. `refine_linear_b_seed` derives the complete numerical affine space of
the equation-(3.3) Fourier/conjugation system and optimizes the same target in
that space. Exact cyclic-automorphism helpers in the existing invariant-target
owner provide a labelled-branch coverage map. These routes have proposal
authority only and are not yet activated in the frozen 144-slot Python plan.
Any activation extends the existing slot/exact-artifact boundary minimally and
must not introduce another campaign, checkpoint type, or verifier path.

Algebraic recognition still proposes `QQBar` coordinates to the unchanged
exact invariant validator. The public residual API can materialize the whole
`1 + 3n + n^2` vector; the validator visits the same equations fail-fast, and
the complete Cuntz compiler forwards that inner progress. The strict persisted
artifact consumer performs that full replay once, then passes only the
immediately returned exact tuple to a private post-validation construction
worker. Ordinary compiler callers retain the public validating entry point;
there is no general skip-validation option. This removes one redundant
same-process replay at large order without weakening the persistence boundary.
An exact invariant remains compiler input rather than category evidence until
complete F construction and qualified matrix-pentagon verification return
positively.

Within complete-F construction, rho-orthogonality may group repeated exact
operand pairs and repeated coefficient multisets before their literal-zero
comparison. This is a local exact-arithmetic evaluation strategy: it preserves
every matched Cuntz-word contribution and does not create a second compiler,
verification route, checkpoint type, or authority boundary. Fixed-workload
exact differentials select such an optimization; elapsed time alone does not.

The Cuntz endomorphism replay also keeps its existing outer scientific
denominator while exposing long rho-orthogonality multiplication internally.
Classification can update a non-counting active coordinate after each 64
matched contributions; unique exact products and coefficient signatures then
report their active/returned ordinals through the same exponential wall-time
throttle. Short pairs emit no periodic noise, while a long pair exposes its
indices, operand term counts, exact stage, and completed inner work. These
events have no verdict, execution, resume, or artifact authority and do not
substitute for exact return.

Migration is proposition-scoped:

1. freeze an exact workload and scientific projection;
2. implement the candidate backend without changing the verifier claim;
3. compare exact outputs and complete accounting;
4. measure performance/resource behavior; and
5. switch only the qualified consumer.

Solver experiments precede verifier migration. Host-language replacement by
itself is neither a speedup nor scientific evidence. There is no current plan
for a large custom C/C++ critical path.

## 7. Long computation, progress, and resume

Known long tests run in frozen safe copies, normally inside visible `tmux`
sessions. Core development stays in the main worktree. One watcher observes
one worker; a watcher does not supervise or alter science.

Observability belongs inside the long phase:

- exact completed/total work units when a denominator is known;
- otherwise phase and stable internal state such as basis size, queue size,
  leading degree, or native protocol movement;
- paired entry/return events around potentially long opaque calls; and
- task-relative, exponentially backed-off reporting for multi-hour work.

The cyclic near-group exact validator additionally exposes its finite residual
denominator and announces each bounded `x` block before entering potentially
long algebraic-number arithmetic. This local observation does not persist or
resume partial residual, recognition, or compiler state.

No percent or ETA is emitted without a defensible denominator/history.

Resume is deliberately local. It may reuse only a whole independently closed
unit under identical scientific inputs, code/runtime binding, and validation
rules. Partial symbolic-solver state and interrupted compiler state are not
resume inputs. A completed database is outside attempt-resume policy.
`tmux` supplies process durability; the repository does not maintain a second
generic durable-supervisor framework.

Structured-ansatz category work closes and reopens one complete candidate
outcome at a time. No generic batch-persistence owner is retained; a selected
future campaign may account for those independently closed units without
turning its aggregate result, partial solver state, or a completed database
into a resume source.

## 8. Evidence and publication

Artifacts are immutable exact bytes with content references. A retained result
is published root-last:

1. write to a fresh staging directory;
2. validate every source, completion, verifier, and identity binding;
3. write the result last;
4. flush and atomically rename the root; and
5. reopen the public root through the same validation boundary.

Attempt resume never mutates a completed result. New evidence that invalidates
old code or data creates a successor claim; released historical bytes remain
read-only and explicitly scoped.

## 9. Validation architecture

Ordinary development runs G0/G1 only. The exact command inventory is
`scripts/development_gate_entry_inventory.json`; applicability is governed by
`scripts/validation_gate_policy.py`. Named G2--G6 work is selected by the
proposition being changed or released, never inferred from a path heuristic.
G5 has no universal command: a named milestone declares and runs its own exact
current evidence closure.

The ordinary gate retains one inexpensive complete scientific vertical plus
repository/kernel invariants. Heavy real computations run separately from a
frozen snapshot. A long test known from prior evidence must not be launched in
the main development worktree.

## 10. Product and knowledge layers

The knowledge base, external-source comparison, realization, and product
planes remain valid later layers, but they are not on the immediate rapid
search critical path. They consume only appropriately verified scientific
objects and preserve claim provenance, conflicts, invalidation, and release
scope. Current theory success does not activate public writer or product
state. No current-view or product-writer implementation is selected in the
current architecture. A later human-reviewed product increment starts from
the live retained-result boundary and implements only its approved scope; it
does not inherit a historical causal-package writer by compatibility.

## 11. Architectural invariants

1. One current public owner per live stage.
2. No flat production owner, predecessor chain, or compatibility wrapper in
   the active graph.
3. No live cross-stage private call or `sys.path` mutation.
4. Complete exact data precedes a positive retained category claim.
5. Proposal method never becomes validity authority.
6. Verifier, identity, equivalence, novelty, admission, release, and product
   scopes remain distinct.
7. Historical evidence and completed databases are not rewritten.
8. Heavy computation remains isolated and observable without blocking
   development.
9. Performance changes require fixed scientific differentials.
10. Documentation must name the same current owners and priorities as code.
11. Claim-scoped code remains only for a named active proposition or selected
    independent evidence role; Git history and immutable artifacts, rather
    than duplicate current source, preserve completed obsolete experiments.
12. Repository usability is part of correctness: current science has direct
    documented entrypoints, and ordinary code search and validation are not
    dominated by inactive chronological implementations.

See [ADR 0053](decisions/0053-scientific-mainline-repository-contraction.md)
for the contraction completion conditions.
