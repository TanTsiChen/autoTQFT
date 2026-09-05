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

The executable layout at the protected P1-R121 code checkpoint is intentionally
asymmetric:

- the 66-source live core owns the proposal-to-retained-result vertical and its
  repository gates;
- the remaining 604 claim-scoped sources are named experiments,
  exact kernels, or focused qualifications, not additional architecture
  stages; and
- the flat `prototype/` namespace remains transitional laboratory debt and
  must continue to contract by whole scientific consumer rather than by
  filename or line count.

P1-R114 removes two orphaned claim-scoped Julia batch identity roots after
pre/post controls of the live `ScalarIdentity` route, retained Spine semantics,
Python identity checks, and the complete finite-symmetry vertical. It adds no
replacement batch framework. A later exact two-member differential rejected
process-local orbit-context/lattice reuse because its 0.72-percent aggregate
time gain came with about 63-percent higher peak RSS. The candidate outputs
were byte-identical and independently validated, but the live route was
restored exactly and exposes no prepared-context or persistent-cache API.
The later fixed-workload optimization therefore stayed inside orbit
canonicalization: it streams candidates and avoids repeatedly serializing
common support/lattice material without changing the identity format.

P1-R115 removes only the subsequently closed residual own-canon known-match
leaf and its two controls. That deliberately retires the current executable
replay of the old comparison while retaining its frozen data/results and exact
Git history. New reference comparison must consume the live completion,
verification, identity, and evidence owners; no compatibility wrapper replaces
the deleted stack. The protected inventory is 62 live-core plus 624
claim-scoped executables, or 686 sources and 284,758 lines.

Current consumers use direct N and based-ring component owners, the shared
independent C6/C7 mathematics selected by their claims, and the common
finite-symmetry completion/verifier/identity/evidence boundaries. The former
flat Atlas Runtime, CR-1 transport, layered release/package graphs, rank-eight
development framework, causal/factorized symmetry framework, and one-shot
profile campaigns are absent. The completed A1 levels-5-through-13
manifest/run/resume wrapper and its level-specific replay adapter are also
absent; the general A1 constructor and independent formula replay remain. No
compatibility Runtime, reminted artifact, or parallel wrapper replaces them. A
future G5 or other milestone selects the minimum current checks required by its
own proposition.

P1-R100 also removes the isolated legacy SymPy
categorification/braiding/discovery route. That route could retain positive
proposals but could not certify its returned solution count or close a census;
it is therefore not an architecture stage or a completeness authority. The
separate bounded fusion-ring enumerator remains for its finite
non-multiplicity-free window, and current completion, verification, identity,
and evidence still flow through the stage-shaped vertical and selected Julia
exact kernels. The exact detached development gate passed at commit
`9f8ea094`.

P1-R101 removes the dedicated AnyonWiki FP-conflict
certificate/dossier/review orchestration rather than preserving it as another
external-source architecture layer. Its accepted assertion-scoped human
report and exact producing revisions remain. The reusable source-universe,
exact Python and independent Julia/Nemo FP derivations, and generic typed
external-error admission boundary stay current. This changes no source truth,
record disposition, release, or product authority. The exact detached
development gate passed at commit `f277cbf5`.

P1-R102 removes the dedicated AnyonWiki universal-grading conflict
certificate/dossier layer. Its exact proposition is now checked directly in
the retained based-ring exact-structure integration: registered clean source
snapshot, independent page parse, two source-blind exact-N derivations, group
axioms and group-name agreement, and exhaustive abstract versus
degree-compatible relabelling. The three residuals remain historical pending
candidates without source-truth, disposition, release, or product authority.
The exact detached development gate passed at commit `2b779cea`.

P1-R103 removes the unconsumed process-local presentation-transport batch
envelope and its sole control. It did not own solver or verifier mathematics:
after source-lineage validation it dispatched to the retained single-object
fusion or parent-bound braiding verifier, and every serialized authority was
false. The current verifier owners and complete finite-symmetry vertical remain.
The exact detached development gate passed at commit `8b13d75b`.

P1-R104 removes the unconsumed structured-ansatz N-only exactifier, finite
batch envelope, authority-free observation, focused controls, and private
schemas. That cluster did not own a completion or verifier stage: it checked a
fusion tensor as an exact based ring and emitted only an N-only proposal. The
generic proposal envelope still permits structured ansatz inputs, and selected
families still reach complete exact N/F/R through the common live stages. The
exact detached development gate passed at commit `2ba6860a`.

P1-R105 removes only the self-consuming R4_005 presolve-differential
launcher, focused control, and private schema. It was an experiment-specific
control/persistence envelope around retained exact owners, not a completion,
solver, verifier, or identity stage. The generic ring runner, R4 input,
current exact and toric profiles, minimal whole-unit resume boundary,
telemetry, and Git-bound evidence remain. The protected checkpoint has 717
executable sources and 302,560 physical source lines. Its exact detached
development gate passed at commit `507531e6`.

P1-R106 removes the completed self-consuming AnyonWiki `S+h`
source-occurrence primary/replay/control cluster and private schema. Its
source-token accounting observation remains in the append-only ledger and Git;
the accepted semantic profile, source universe, native-claim owner, shared
Julia exact parser used by independent based-ring FP derivation, and immutable
external data remain. The protected inventory is 61 live-core plus 652
claim-scoped sources, or 713 executable files and 299,305 lines. The exact
detached development gate passed at commit `9f44b801` in 240.25 seconds with
2,877,718,528 bytes peak RSS and zero swaps.

P1-R107 removes the obsolete generic detached operations controller and its
self-contained control rather than retaining a second process supervisor
beside `tmux`. The C4/NOCAT environment-freeze function moves once to the
claim owner that validates and consumes its algorithm manifest. Claim-specific
drivers continue to own execution and conservative whole-unit resume; ordinary
Git and the native hook own publication. No solver, verifier, identity,
immutable result, frozen snapshot, or scientific authority changes. The
protected inventory is 61 live-core plus 650 claim-scoped sources, or 711
executables and 297,892 physical source lines. Its exact detached development
gate passed at commit `a029d33c`.

P1-R108 removes the unconsumed generic agent-profile adapter cluster: its
profile source, generated prompts, vendor projections, and sole generator.
Typed proposal and audit contracts remain under `harness/contracts/`; the live
S1 proposer owns its own exact request messages and enters the ordinary
deterministic completion/verifier/identity/evidence chain. Historical proposal
receipts and frozen snapshots retain their original labels and bytes. The
protected inventory is 61 live-core plus 649 claim-scoped sources, or 710
executables and 297,797 physical source lines. Its exact detached development
gate passed at commit `e444d40a` in 216.90 seconds with 2,833,039,360 bytes peak
RSS and zero swaps.

P1-R109 removes the self-consuming normalized product spine-record prototype,
its sole qualification, and its private schema. No current runtime, writer,
database, retained-result, artifact, or protected worker consumes that
cluster. The live evidence owner continues to retain every method-labelled
proposal origin with complete exact N/F/R, verifier receipt, and full SP2
identity, while the finite-symmetry campaign retains all members and
deduplicates only by complete SP2 envelope. That is sufficient for the current
scientific search loop but is deliberately not a product record model. ADR
0023's append-only multi-origin reconciliation remains an explicit open M4
requirement and must be implemented only with its approved consumer; Git and
the dated report preserve the retired proposal mechanism. The protected
inventory is 61 live-core plus 647 claim-scoped sources, or 708 executables and
296,118 physical source lines. Its exact clean safe-copy development gate
passed at commit `9578d0e8` in 234.61 seconds with 2,903,441,408 bytes peak RSS
and zero swaps.

P1-R110 removes the separate proposal-only genesis-migration implementation
cluster: the current-worktree old-identity inventory/plan owner, the synthetic
all-root scanner/manifest owner, their sole controls, proposal surface
registry, and private schemas. Both pre-cut propositions pass, but no current
runtime, ordinary gate, writer, released manifest, result, protected worker,
or product consumer calls them. Their historical self-consistency remains in
Git and the append-only ledger. This does not waive ADR 0023: M4 still requires
a minimum consumed implementation that binds every then-authoritative root,
replays registered complete scanners, assigns every item an exact disposition,
resolves every target envelope, independently remints identities, and reaches
zero unresolved records. The protected inventory is 61 live-core plus 643
claim-scoped sources, or 704 executables and 293,136 physical source lines;
its exact committed clean-safe-copy gate passed at `525ecefa` in 229.68 seconds
with 2,495,315,968 bytes peak RSS and zero swaps.

P1-R111 removes the completed GHY residual-resolution and Lee--Yang
proposal-generation implementation, its controls, and three private schemas.
The exact external artifacts remain immutable and reproduce at their bound
`8994900a` revision; no current runtime, database, writer, ordinary gate, or
active computation consumes the generators. The current architecture retains
the GHY capture and source-universe owners plus the generic external-error
contract/admission. Consequently every source residual and human decision
remains explicit rather than being mistaken for a released mapping or error
verdict. The protected inventory is 61 live-core plus 636 claim-scoped, or 697
executables and 290,108 physical source lines. Its exact clean-safe-copy gate
passed at `86f8072f` in 204.25 seconds with 2,901,934,080 bytes peak RSS and
zero swaps.

P1-R112 removes the unconsumed external exact-negative certificate and
source-item applicability prototype, its four private schemas, and private
reference binding. It does not remove the mathematical obstruction: the live
canonical verifier still compares every coefficient of complete exact `N`
against the reversed product and the complete Vec(S3) control exercises the
negative result. ADR 0045 remains the normative future external-admission
contract; its released certificate/applicability implementation and every
external disposition remain open. The protected inventory is 61 live-core
plus 632 claim-scoped, or 693 executables and 287,126 physical source lines.
Its exact clean-safe-copy gate passed at `4a52f054` in 208.47 seconds with
2,881,257,472 bytes peak RSS and zero swaps; the exact Vec(S3) negative control
also passed on that commit.

P1-R113 removes the duplicated rank-two/rank-three three-database action
executors, their focused tests and integration harnesses, and two private
dossier schemas. One compact claim-scoped reference-input owner retains only
the exact scope reopening, source/rank binding, and complete-`N` subjects used
by the terminal S2 comparison. The fixed pre-cut rank-two/rank-three controls,
post-cut byte-identical S2 scientific projection, focused retained-boundary
controls, and exact full gate pass. The protected inventory is 61 live-core
plus 629 claim-scoped sources, or 690 executables and 286,093 physical source
lines. No external disposition or scientific authority changes.

The current external-source architecture retains source universes, accepted
source semantics, the three-database union/policy/scope, the live complete-N
braided-commutativity obstruction, the generic exact modular
comparator, and targeted A1 bridge decisions. The claim-scoped pointed S2
consumer now deeply reopens terminal categories, reuses the frozen
three-database rank/`N` scope and two-path complete based-ring fibre, and grants
only necessary-exclusion and typed-unresolved authority. It also supplied the
fixed rank-eight non-weakening control for P1-R113's removal of the duplicated
older rank-two/rank-three action executors. Kac and GHY process-local native
profiles and the AnyonWiki parse-profile/source-datum-validity campaign are
not current layers. ADR 0045's released exact-negative certificate and
source-item applicability route remain queued. The shared Julia AnyonWiki
exact parser remains only
because independent based-ring FP derivation consumes it. The complete
historical 410-pair validity observation remains bound to its producing
revision and reports; current executable replay is deferred and carries no
source-truth or disposition authority.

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
64-point `Z/2 x Z/4` domain. The latter has one designated control and one
selected orbit mate through the common bridge, plus an exact 30-orbit
parameter audit. `search.pointed_quadratic_s2` owns its frozen held-out
denominator, matched four-plus-four proposal plan, eligible-only response
validation, proposal prompt, and root-last eight-slot accounting. It reuses
the local zero-tool transport in `search.pointed_bicharacter_proposer` and
delegates each slot to `evidence.finite_symmetry`; it does not duplicate
completion, verification, identity, retention, or campaign ownership. The
domain remains intentionally absent from `finite_symmetry_campaign`.
Supporting and freezing this bounded proposal plan does not produce a
category, a full family partition, a proposer-method verdict, or a permanent
allocation. Its completed eight-slot execution produced retained complete
categories only through the common bridge and still grants no full-family,
method-advantage, novelty, admission, or release authority.

The live `search.pointed_quadratic_z3_z3` adapter is a bounded exception to
changing that source-bound owner: it imports the existing generic
quadratic-form formulas, supplies only the `Z/3 x Z/3` parameter state and
exact primitive-third-root encoding, and binds both source files into its
implementation closure. This preserves the frozen V4 and `Z/2 x Z/4`
identities while avoiding a second mathematical implementation. It is routed
through the same completion, verification, identity, and evidence owners and
is absent from all campaigns. Its one complete control and five-orbit audit
authorize feasibility only.

The live `search.braided_ty` owner now covers braided
Tambara--Yamagami coordinates over both `V4=(Z/2)^2` and `E3=(Z/2)^3` without
duplicating their mathematics. One dimension-general elementary-2 core owns
the group law, bicharacter, quadratic refinement, Gauss sum, associator, and
braiding; thin strict contracts bind each finite denominator. The established
V4 module-level interface and all 64 complete specs remain byte-identical.
E3 adds a 896-point source denominator and a fixed complete rank-nine control
through the existing completion, verification, identity, and evidence owners.
It is absent from the family campaign registry: its sixteen parameter orbits
and usable fixed-member runtime authorize pre-S3 feasibility only, not a
campaign, model allocation, family quotient, or novelty claim.

The live `search.metaplectic` owner is an even narrower fixed-formula path. It
admits only the odd-metaplectic `so(5)_2` parameter
`(p,r,kappa,lambda)=(2,1,1,1)` and binds the parameter, formula source,
implementation closure, complete-coordinate counts, and exact spec digest.
Completion invokes the existing `backends.julia_process` boundary to run
`OddMetaplecticSO5.jl`, which materializes the published exact `N/F/R` table
and performs only formula-local associativity and orthogonality checks. The
ordinary canonical verifier remains the sole pentagon/hexagon verdict owner;
the ordinary identity and evidence stages remain the sole SP2, atomic
retention, and reopen owners. This adds neither a generic metaplectic family,
campaign, proposal transport, solver shortcut, nor second process framework.
The process adapter is live because both a current completion path and the
bounded Z14 research path consume the same scrubbed Julia invocation contract.

`Z/4 x Z/4` is not a live profile. Its fixed rank-16 resource diagnostic uses
the generic two-factor formula outside repository routing, then invokes the
existing scalar verifier and identity kernels directly. The verifier closes
cheaply, while the generic SP2 owner materializes dense saturated F and joint
F/R kernel bases and a 67.6 MB identity kernel. The independent Python
validator accepts those bytes. This exact subject is an algorithm differential
for the existing identity owner, not permission to add a family route,
campaign, compact-identity shortcut, second equivalence relation, or weaker
replay path.

The first fixed-subject optimization changes only how the existing Julia
producer establishes a basis it has just constructed. Over the pinned PID
`ZZ`, the kernel operation returns a basis of the integer kernel; row-Hermite
canonicalization preserves that lattice. The producer therefore retains
shape, rank, HNF, annihilation, and independence checks without immediately
replaying dense Smith form. The public supplied-basis validator still performs
the full saturation test, and the Python replay remains independent. Exact
rank-16 kernel bytes and SP2 are unchanged. This is a kernel implementation
improvement, not another identity owner or Python/Julia framework layer.

The accepted successor at `acba2fbf` streams the exact automorphism orbit.
It uses a compact immutable support key, retains only the least invariant
vector per support layout, and serializes the common saturated basis once per
layout. Full canonical signatures are still compared across layouts, and the
independent Python validator is unchanged. Fixed p11/p13 output bytes remain
identical while both time and memory fall materially. This does not alter the
identity representation or activate `Z/4 x Z/4`; the residual 67 MB
SP2-mint/canonicalization cost is a separate fixed-workload question.

P1-R116 removes the duplicated Julia orbit-identity kernel.
`ScalarIdentity.jl` is now the sole Julia source owner of current canonical
based-ring layout, saturated F and joint F/R lattice signatures, canonical
coordinate pullback, and registered SP2 minting. Claim-scoped `Spine.jl`
imports that owner and keeps only small same-signature entries needed by named
C4, Atlas, C7, causal-survivor, refinement, and compatibility consumers. Its
remaining legacy short-ID, multi-member orbit, catalogue-routing, and evidence
folding logic is a different compatibility proposition and is not a second
current SP2 implementation. The fixed exact-output consumer suite and complete
clean-safe-copy gate pass at `b201018b`; do not recreate the removed kernel or
treat this source cutover as an identity-format migration.

P1-R117 removes the separate proposal-only A1 S0 producer, replay, test,
private schema, and pilot manifest. Complete A1 S1 is the retained owner for
levels one through four: it emits exact `N/F/R`, independently reconstructs
the q-6j and ribbon formulas, checks dimensions and twists, proves pentagon
and both hexagons, and reaches modular classification and SP2 identity. The
small exact A1 fusion rule is public there and validates every primary N
table; the three former private-helper consumers now call it directly. The old
S0 artifact format remains in Git and is not preserved behind a wrapper.

P1-R118 removes the four R4_005-specific local-verification, independent-C6,
identity, and independent-C7 archive wrappers together with their tests and
private schemas. Their current mathematical proposition is smaller than that
archival protocol stack: the retained source-blind A1-even proposal emits one
complete exact `N/F/R` object; the general closed-scalar verifier proves it;
the shared independent-C6 kernel replays F and R in a fresh process; and the
family-neutral complete-scalar identity owner reproduces the fixed fusion and
braided SP2 envelopes. One focused control owns that direct chain. The old
physical archive formats and complete-minimizer-fibre C7 result remain
historical evidence with their exact Git implementation, not current APIs or
an immutable database migration target.

P1-R119 removes the unconsumed candidate external-error admission-receipt
owner, its sole test, and its two private schemas. The architecture retains no
generic admission wrapper merely because a future release may need one. The
v2 dossier validator still owns the exact theorem/replay/audit/review shape,
source-universe owners retain unresolved records, and ADRs 0031 and 0045 still
require a content-bound released admission and five-disposition assembler.
Those release mechanisms are implemented only when a current consumer exists.

P1-R120 removes the shared exact-archive candidate owners for independent C6,
independent C7, local verification, and SP2 identity, together with their sole
focused control and the archive-source C7 closure control. Their R4-specific
callers were already removed in P1-R118, leaving only self-tests and inventory
references. The direct complete R4 proposal-to-verifier/C6/SP2 path remains
the current proposition owner, while the distinct independent C7 mathematical
implementation and its controls remain. No generic archive framework replaces
the removed cluster.

P1-R121 removes the separate claim-applicability candidate after confirming
that its only executable consumer was its own test and that every result was
explicitly non-launch-ready. The retained all-entry v1 disposition remains the
current theory-boundary phase gate. Historical candidate snapshots are not
promoted into current inputs, and no applicability framework replaces the
deleted owner.

The claim-scoped `autotqft.search.finite_symmetry_campaign` owner runs a fixed
finite constructor denominator through that same public bridge. It adds one
pre-run plan, conservative reuse of a whole independently reopened member
inside the identical incomplete campaign, and one root-last terminal SP2
partition. It does not own family formulas, completion, verification,
identity, release, or a generic workflow framework.

The model arm is a claim-scoped direct call owned by
`autotqft.search.pointed_bicharacter_proposer`. Its development contract runs
one ephemeral local Codex process in a fresh empty workspace, ignores user and
repository rules, requests the fixed response schema, and rejects any event
other than reasoning and the single final message. A local ignored command
list can order multiple Codex homes; only explicit credit/quota failure may
advance to the next command. The project never reads or copies Codex auth.
The release contract retains one tool-free OpenAI-compatible request with a
separate credential. Both validate the same four-slot response and write the
same portable manifest before entering the same completion, verifier,
identity, and evidence owners. This is not a scheduler or alternate scientific
vertical.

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

The fixed Z14 representation diagnostic establishes that the same grouped
word reduction can carry its selected coefficients in one exact degree-48
number field: all coordinates and six scalar results replay exactly, while the
five off-diagonal pair core is 625.09x faster than same-run `QQBar`. This does
not select a second Cuntz implementation or a default coefficient backend.
Any retained integration must make the existing grouped arithmetic minimally
coefficient-generic, keep `QQBar` as the exact differential, and separately
qualify construction cost and complete-block behavior. The observed remaining
setup bottleneck is repeated exact factorization after the field stabilizes,
not certified root isolation.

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
