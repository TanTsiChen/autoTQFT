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

- `live-core`: a current owner used by an active scientific or repository
  path;
- `claim-scoped`: a named experiment, qualification, mutation, or milestone;
- `historical`: a supported frozen replay with no current import; or
- `retire`: a reviewed predecessor awaiting physical removal.

The inventory gate rejects unclassified source, a flat `prototype/*.py` live
owner, live imports/includes of non-live source, non-live package initializers,
live `sys.path` mutation, and live cross-stage private calls.

At protected checkpoint P1-R124, the 66-source/17,993-line live core owns the
proposal-to-retained-result vertical and repository gates. The remaining 581
claim-scoped sources and 250,833 lines are named laboratory experiments,
qualifications, or independent kernels, not extra architecture stages. The
whole executable checkout is 647 sources and 268,826 lines, above the P1-R
ceilings of 300 sources and 120,000 lines.

Lifecycle classification prevents dependency drift but does not grant a
retention or deletion reason. A physical cut begins with a whole scientific
consumer, backend, glue, and test boundary. Its static, dynamic, artifact,
gate, protected-process, and historical dependencies are mapped; the retained
owner is checked against the same proposition; then the predecessor is removed
without a wrapper. A fixed-workload language/kernel cutover follows the same
rule. File age, naming, reachability, or line count alone is insufficient.

Released database bytes, retained scientific artifacts, dated reports, ADRs,
and append-only ledger events remain at their evidence boundaries. Git history
does not replace current scientific capability, but it preserves retired
implementations for exact historical replay when a dated claim requires it.
Schemas, fixtures, `kb/`, and generated data are not executable owners and
are audited separately.

The retained external-source architecture consists of source universes,
accepted source semantics, three-database union/policy/scope, the live
complete-N braided-commutativity obstruction, generic exact modular
comparison, and targeted A1 bridge decisions. Unresolved source records remain
unresolved. No repository cut may turn an archived observation into source
truth, external-error disposition, novelty, release, or product authority.

P1-R124 is the latest checkpoint. It retires the historical positive-strata
launch/test cluster while retaining its frozen evidence, shared exact kernels,
and scientific boundary. P1-R123 retired the proposal-only Atlas MC1--MC4
registry cluster while retaining the identity-domain successor and current
scientific vertical. Detailed chronology and controls belong to their dated
reports, not this live architecture owner.

## 4. Proposal lanes and methods

Scientific coordinates and proposal mechanisms are orthogonal:

```text
coordinates: category | symmetry
methods: deterministic | LLM | GAP | literature-informed | human | other
```

A proposal method has no validity, identity, equivalence, novelty, release, or
writer authority. Every accepted slot enters the same complete materialization,
qualified verification, SP2, retention, and reopen boundary.

The rapid symmetry coordinate has three compact exact-construction owners:

- `search.pointed_quadratic` covers the V4 control and the finite
  `Z/2 x Z/4` domain; `search.pointed_quadratic_s2` owns the frozen
  held-out four-plus-four comparison and delegates every slot to the common
  vertical;
- `search.pointed_quadratic_z3_z3` adds only the exact odd-root parameter
  encoding around the same generic quadratic formulas and is a bounded
  feasibility control; and
- `search.braided_ty` and `search.metaplectic` own the dimension-general
  elementary-2 TY formulas and one fixed `so(5)_2` formula route,
  respectively.

These owners produce complete data, not search conclusions. Their current
finite parameter spaces are deterministic-floor-saturated controls and remain
outside broader campaigns. `Z/4 x Z/4` is not a live profile; its fixed
rank-16 objects are performance subjects for the existing identity kernel.

`ScalarIdentity.jl` is the sole Julia owner of current canonical based-ring
layout, saturated F and joint F/R lattice signatures, canonical coordinate
pullback, and registered SP2 minting. Claim-scoped `Spine.jl` retains only
distinct legacy catalogue/routing propositions. Fixed rank-16 improvements
stay inside the existing kernel and preserve exact output plus independent
Python replay; they do not create another identity or language framework.

The claim-scoped finite-symmetry campaign aggregates independently retained
members through `autotqft.evidence.finite_symmetry.run_real`; it does not own
family formulas or duplicate the vertical. The development model arm is a
direct, zero-tool local Codex call owned by
`search.pointed_bicharacter_proposer`. A local ignored command list may
advance across configured Codex commands only on explicit quota failure; the
project never reads or copies Codex auth. Release later uses the same response
contract over a separate API transport and credential.

The category coordinate uses the retained causal attempt boundary: exact
solver/ring-runner normal returns are archived and completely accounted before
batch verification. R4 and Z14 claim-scoped experiments consume these or
narrow exact Cuntz/compiler owners; they are not additional live architecture
stages. GAP may support group, cohomology, orbit, or representation
subproblems, but is not presumed to solve generic symbolic pentagon systems.
Backend selection remains proposition- and fixed-workload-specific.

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

The fixed Z14 representation diagnostic and retained PRES6 differential
establish that the same grouped word reduction can carry its selected
coefficients in one exact degree-48 number field. The private evaluator is
coefficient-generic, the ordinary `QQBar` wrapper consumes it, all selected
coordinates and six scalar results replay exactly, and the five off-diagonal
field core is 828.56x faster than same-run `QQBar`. This does not select a
default compiler coefficient backend. Construction cost and the complete
28-by-28 rho-orthogonality block require separate fixed differentials. PRES7
proved the complete exact block but failed its memory gate; PRES8 avoided most
relative merges but independent high-precision relation recovery for 406
derived coefficients failed its time gate. PRES9 then proved that the raw
source atoms do not themselves share the derived coefficients' degree-48
home: separately adjoining `sqrt(delta)` raises the absolute degree to 96.
PRES10 kept this final quadratic extension relative and propagated the same
source coordinates through the same formulas. All ordinary `QQBar` term maps,
406 derived coordinates, and 784 exact products agreed within the fixed time,
memory, and swap gates. PRES11A then added only a private, default-off
coefficient-image seam to the existing Cuntz owner. A frozen complete
differential returned the same 28 image/adjoint maps, 38,416 occurrences, 406
coordinates, and 784 products through the repository-owned formula and
orthogonality functions within the same resource gates. The relative-tower
builder remains external: no artifact bridge, second Cuntz owner, public
backend, or general arithmetic abstraction was added. PRES11B then called the
full context owner once. Its unitary and rho-orthogonality blocks returned, but
the next ordinary `QQBar` range sum exceeded the fixed time gate before return;
covariance never started. PRES11C reused the accepted private grouped evaluator
and exposed all 28 range products. The exact relation and time gate passed, but
materializing a roughly 240,000-term field sum raised peak RSS to 17.60 GB and
failed the fixed 9.70 GB gate, so the source was withdrawn. PRES11D reclaimed
at those existing progress points and reduced peak RSS to 15.22 GB, but still
failed and was withdrawn. PRES11E used one shared grouped-evaluation owner to
accumulate all 28 coefficient-pair multisets before field materialization. It
returned the exact range in 24.98 seconds and reduced peak RSS to 14.02 GB, but
still failed the same memory gate and was withdrawn. The next architectural
boundary is not another arithmetic framework or batching variant. PRES11F's
source-side diagnostic found that 247,156 output words share 6,493 coefficient
signatures; purely formal sibling reduction is insufficient, but retaining one
field value per word is unnecessary. PRES11G then interned 60 nonzero exact
values and reduced the compact Cuntz quotient to scalar one, but its 9.75 GB
peak missed the fixed memory gate by 0.53 percent, so the implementation was
withdrawn. PRES11H kept the same private quotient algorithm and fed each
unique pair product directly into 6,493 signature accumulators, but the same
scalar-one result peaked at 9.80 GB and also failed the fixed gate. PRES11I
now evaluates the fixed 75,409 signature-local entries one signature at a
time, immediately interns the result, and retains neither product tables,
incidence inversion, nor a complete exact signature-result vector. The same
scalar-one quotient returned with 8.37 GB maximum RSS, 13.70 percent below the
unchanged gate, so this private evaluator is retained at `084a5eab`. The next
architectural boundary is the existing 784-relation covariance tail needed to
complete the context. PRES11J reached that tail but its monolithic context
peaked at 11.87 GB and failed the fixed 9.70 GB gate. PRES11K extracted only a
private adjoint-owning orthogonality/range phase and a private covariance phase
with one collection between them. Its Z14 run remained exact through range and
663 covariance relations, but peaked at 10.98 GB and crossed the 900-second
tail gate. The phase split is not accepted as a complete-context route.
PRES11L retains the natural scopes while removing only inner-batch covariance
callbacks. It passed exact Z3 relation/failure controls, paired-Z3 equality,
and the frozen development gate; one Z14 context-only trial is active. This
remains one formula owner, not a second arithmetic framework. An artifact
bridge and compiler cutover remain closed.

The Cuntz endomorphism replay also keeps its existing outer scientific
denominator while exposing long rho-orthogonality multiplication internally.
Classification can update a non-counting active coordinate after each 64
matched contributions; unique exact products and coefficient signatures then
report their active/returned ordinals through the same exponential wall-time
throttle. The compact range reports both signature ordinal and cumulative
entry count against the fixed 6,493/75,409 denominators; it has no retained
product-table stage. Short phases emit no periodic noise, while a long phase
exposes its exact stage and completed inner work. These events have no verdict,
execution, resume, or artifact authority and do not substitute for exact
return.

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
