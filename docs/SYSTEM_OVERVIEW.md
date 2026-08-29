# System overview

**Audience:** developers, scientific contributors and reviewers
**Status:** active logical overview; implementation mechanisms remain revisable
**Purpose:** explain components, data flow and authority boundaries

autoTQFT is organized around an artifact and claim graph rather than a single
script. Search, exact verification, numerical work and human curation all feed
one scientific memory while retaining different standards of evidence.

The current language boundary is governed jointly by the surviving structured-
contract rules in
[ADR 0012](decisions/0012-exact-core-julia-oscar-and-structured-cross-stack-contracts.md)
and accepted
[ADR 0052](decisions/0052-python-first-control-plane-and-native-exact-backend-boundaries.md).
Python is the default for new control/search/accounting code; Julia remains a
bounded exact, measured-threaded, or independent/historical implementation.
Cross-language or control-selected native exact processes use narrow adapters,
with solver migration evaluated before the canonical verifier.  The first
scoped cutover is `prototype/backends/julia_process.py`, used by the v2
proposal adapter only for Julia command construction.  The active finite-
symmetry vertical is grouped under `prototype/search/`.  Neither directory,
the ADR, nor the cutover grants scientific authority or authorizes a blanket
source translation.

## Logical components

```text
proposers/searchers
        |
        v
candidate and witness artifacts
        |
        v
exact verification authority ----> exact claims / refutations / data
        |                                      |
        |                                      v
        |                     authenticated current view / writer
        |                                      |
        |                                      v
        |                              scientific knowledge base
        |                                      ^
        v                                      |
typed TQFT construction ----> lattice proposals ----> numerical evidence
```

### Proposal layer

Mechanical enumerators, symbolic solvers, constructive routines, humans, and
AI systems may create untrusted candidates and possible witnesses. The target
system has one main agent choosing eligible actions through a constrained
control kernel; whether a dedicated AI topological-data worker is useful is an
experimental method choice
(`docs/design/agentic-theory-control-and-proposal-experiments.md`). Track T has
two mandatory production coordinates whose completeness mechanisms are
mechanical: category-coordinate L0 earns global completeness over a declared
finite `(categorical rank, maximum fusion multiplicity)` window, while
symmetry-coordinate construction earns
coverage only over a declared family/operation manifest and may retain a typed
realization seed
(`docs/design/symmetry-native-proposal-lane.md`). Neither replaces the other;
their candidates meet only at exact equivalence. This layer is intentionally
flexible and may be nondeterministic. It has no authority to accept its own
output.

[ADR 0051](decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md)
separates this scientific coordinate choice from proposal method. A real LLM,
a deterministic constructor, inspected-literature guidance, or a GAP-backed
finite-structure adapter may operate within either coordinate. No method has
a permanent allocation. The initial generated-LLM 50/50 pair is calibration,
with a deterministic exploration floor; future allocation follows measured
terminal verified yield, distinct exact identities, cost, and failures. For
the first braided pilots, a proposal reaches that numerator only after
deterministic materialization of complete exact `N/F/R`, the canonical exact
verifier, and exact internal identity/equivalence. Partial `N`, an ansatz, or
a model response stays in the proposal archive. The fixed GAP S3/D11/A4
control exercises this boundary but supplies no verifier, solver, novelty, or
release authority. The finite-symmetry pointed-`V4` control additionally
exercises the existing parameter-to-complete-`N/F/R` constructor, shared
scalar verifier/identity owner, atomic retention, and public reopen. It is
known-family plumbing, not a new authority or discovery result.  The selected
32-point pointed-`V4` quadratic-form denominator composes those existing
owners through one fixed terminal campaign.  Its only continuation unit is a
fully published bridge member under the identical clean commit/tree and exact
input plan; it emits the SP2 partition only after all 32 terminal members
reopen.  At exact commit `785b4611`, the fixed campaign returned exit zero,
published `RESULT`, its SP2 partition, and root-last `COMPLETE`, and deeply
publicly reopened all 32 members.  Its selected labelled stratum has 10 exact
SP2 classes of sizes `1/3/3/6/3/3/3/6/1/3`, 22 duplicate presentations, and
zero unresolved.  This is a bounded exact identity/equivalence result, not a
global quotient, external novelty result, or higher lifecycle authority.

A deterministic search scorer or ranker still belongs to this proposal layer;
only the released exact-verifier path can establish an exact scientific claim.
Operational search populations are replaceable views over retained proposal
records, not the scientific archive itself. See
[Candidate search design](CANDIDATE_SEARCH_DESIGN.md).

### Exact verification layer

Versioned exact checkers consume canonical inputs and produce replayable proof,
refutation or diagnostic artifacts. Lean 4 is the highest planned authority.
Faster symbolic or compiled checkers may sit below it and must state what was
independently checked.

The permanent execution boundary is untrusted solver to exact verifier. Under
[ADR 0046](decisions/0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md),
one versioned implementation becomes the canonical production verifier only
after domain-scoped qualification. It then checks each ordinary in-domain
candidate completely once. Differential implementations remain qualification
evidence and per-result evidence only where a claim-specific assurance profile
requires them. A fresh same-implementation replay authenticates persisted
bytes or causality but is not algorithmic independence.

The current execution-topology candidate keeps that exact boundary while
amortizing startup: one content-bound Julia worker serves separately sealed F
and parent-bound R batches and retains complete C1/C4/C5 checks. The ordinary
source-blind F-to-dependent-R path now consumes it together with a distinct
persistent untrusted proposer. This is an integrated candidate route, not a
released canonical-verifier domain or release component.

Python and Julia are complementary, not mutually replaceable theory stacks.
Julia owns the expensive exact algebraic kernels and reusable mathematical
contexts for its declared domains. Python owns scientific control, lossless
source/occurrence accounting, typed contracts and failures, orchestration,
cheap routing, and immutable reference lookup. A second-language route is run
when it qualifies a changed production path or a selected claim requires that
evidence; symmetric double execution is not a default production invariant.

For a finite solution family, the current scalar architecture separates four
cost and authority boundaries. The solver publishes a complete durable normal-
return batch. The one-object verifier checks each complete presentation. The
set/equivalence layer proves finite-domain coverage and exact quotienting. A
fresh qualification process independently replays local validity and identity
and groups equivalent presentations without losing their evidence. This
causal finite-family package is the solver--verifier handoff. A current view or
writer must not rerun any of those mathematical stages.

This vertical is implemented for the scalar multiplicity-free category
control. The symmetry coordinate of the same production search line has exact
A1 family science, raw causal
attempt/package archival, four typed construction-presentation memberships,
lossless logical N/F/R transport, fresh subject-bound F then dependent-R
validity, primary SP2, and a separately implemented per-member local-validity
replay. A candidate two-path C6 assurance join now binds exact primary/
independent subjects and complete execution inventories without rerunning
category algebra. Independent C7 now passes at strict candidate scope for the
four A1 members of ranks 2--5: the separate path replays all eight F/R C7
identities, closes all six cross-member pairs by rank-cardinality obstruction,
and recovers the unique level-1 full-category cross-path. It is not a family or
category census. The exact four-member symmetry evidence now composes with two
factorized category-coordinate siblings into one six-member authority-free
qualification, 611-artifact portable package, and common-writer traversal. Its
public view retains nine mathematical records, eleven memberships, eleven
physical presentations, and twelve assurance occurrences. The ADR-0050
projector separately derives P0/P1/P2 and one exact run-local P3; a two-clean
development trial agrees at P0/P1/P2 and validates each P3 independently.
Construction/relation-edge closure, released category identity/admission,
authority-bearing scope, trust, activation, and every product authority remain
open.
Matrix-valued local
verification exists, while general matrix solving and quotient/census
capabilities remain claim-triggered open work.

The active external-validation milestone is a separate scientific capability
test. External source records never seed proposals or solver answers. After a
blind product freezes, assertion-level comparators and exact-negative routes
support individual source items; only a deterministic complete-record
assembler may mint one of the five record dispositions. A human-confirmed
error dossier is not sufficient by itself: its exact mathematical, source,
component, runtime, and review closure must first receive an independently
replayed content-bound admission receipt.

At the current candidate boundary, the real `FR_6_1_2_1` exact-negative v2
item is `OPEN` and owns no record disposition. The typed admission replayer
passes a synthetic fixture and the real FP assertion-scoped successor route.
Ten historical `PENDING` predecessors remint to different-ID review-confirmed
successors, but their receipts remain `OPEN`; six release blockers remain and
no candidate receipt may feed the assembler.
The 353-page AnyonWiki science profile likewise closes only source-local token,
availability, and polarity inventory. Seven multiline character tables now
have lossless token-grid reconstruction but unresolved numeric semantics. The
46 data-present SL2 records separately pass lossless source-occurrence replay
for 97 physical S blocks and 410 S+h ordinal pairings. Their dual-first-index
source convention is accepted. Corrected Python/SymPy and separate Julia/Nemo
parser paths now exact-join every current source-value projection; the replay
found and repaired a primary canonical-root-order defect. A complete exact
primary PARI/GP-or-SymPy validity route and separate Julia/Nemo replay now
agree on the targeted `FR_6_1_0_14` fourteen-equation result, an
assertion-level refutation candidate. The complete frozen 410-pair campaign
now passes exact primary/independent replay over all 46 records and 97
physical `S` blocks, retaining 382 proved self-consistency candidates, eight
exact refutation candidates, and 20 typed-unresolved data. The separate source-
blind product layer now has exact Julia/Nemo and Python/SymPy projections, two
complete based-ring-isomorphism-fibre enumerators, and an exact two-path
`S+h` comparator. Its first real sentinel matches anti-semion (`h=-1/4`,
`c=7`) and semion (`h=1/4`, `c=1`) to the two `FR_2_1_0_1` rows respectively
and rejects both crossed pairs exactly. That comparator now also consumes the
actual live causal product-projection execution and live primary/independent
source-parser executions, after the source-blind product freeze. Durable
comparison closure remains open, but the complete current process-local
campaign now executes 780 exact comparisons over 41 complete fibres for all 46
records/410 assertions: 2 are covered, 388 have no isomorphic based ring in the
current four-assurance denominator, and 20 retain typed unavailable source
exact data. Broader product coverage, reproduction, source correctness,
database-error review, record disposition, and stronger results remain open.
Five manual categorification claims stay open,
with source truth, reproduction, and disposition authority false.

The compact current-byte Vec(Z2) discover sentinel now executes the production
N-to-persistent-proposer-to-C4/C5 prefix and the registered action-local post-
freeze identity successor, then performs singleton own-canon construction and
comparison in test code. It passed in 72.83 observed seconds and ended at the
exact rank-one known match while all higher authorities remained false. This
proves the deployed identity transition and an anti-false-novelty composition.
It does not deploy production finite-reference disposition, close a reference
universe, or prove novelty. Proposal and survivor verification run without all
seven external-
source variables and without `KB_DIR`. No reliable maximum-RSS or swap
telemetry was captured; telemetry is observational, not a verdict.

The legacy all-entry theory-boundary v1 validator is restored. A separate
claim-scope candidate validates caller-declared selected graphs, but has no
human-frozen typed subject schemas or deterministic dependency compilers. It
therefore remains `scope_policy` unresolved and never launch-ready; it is not a
production authority path.

### Current-view and writer layer

The authority-free candidate transaction consumes one freshly reloadable
qualification package and current candidate snapshot. It loads state once,
performs cheap exact schema/reference/parent/coverage/collision checks, and
uses the already proved mathematical identity to decide whether to add a
category row or only new presentations, assurances, and origins. The complete
single-package Vec(Z2) vertical and a real two-package rank-one existing-
identity extension through generation two both pass. Release/bootstrap
authentication and activation remain open. The package-bound router derives
its domain from the exact package root: current scalar F/R and the exact
six-member category/symmetry package traverse the writer, while every other
well-formed registered profile returns nonterminal no-write `INDETERMINATE`
before full package replay, product-state access, locking, or writer
invocation. The ADR-0050 projector and two-clean development trial close
P0/P1/P2 equality and independent run-local P3 receipt validation, not edge
adequacy, final-tip qualification, trust, or product authority.

The current A1 proposal-edge adapter is intentionally not an admitted P1 edge.
It consumes one process-local validated construction binding, reopens every
referenced evidence byte, and emits the shared Atlas edge claim and projection.
Its retained replay checks exact structural derivation only.  A product edge
must additionally bind an independent construction replay to the same category
output.  Exact commit `1c906c33` closes that first connection for the complete
four-member A1 scope in a process-local capability: each proposal edge matches
the typed transitive closure at the same finite-manifest member, construction
replay, complete presentation bytes, and F/R SP2 output, with formula/general-
verifier, C6, and C7 evidence retained.  It does not rewrite or admit the
proposal claim.  The next boundary must consume that capability in scientific
admission, close the complete selected edge scope in the global Atlas catalog
without conflict, and establish P2 evidence adequacy. This ordering reuses the
common claim/catalog machinery and prevents origin or proposal provenance from
becoming an edge shortcut.

One source-blind guarded writer is designed to serve both category and symmetry
proposals. It
binds the old head, publishes immutable objects before one new root, retains
every occurrence, and makes retries idempotent. External database records are
never inputs; they are compared only with a frozen product in the validation
annex. This layer is not yet activated as the production current view/writer.
The candidate implements these mechanics across two real qualified packages,
including commit-response-loss recovery, collision quarantine, reopen, and
deterministic clean replay. It is not production authority until the release
contract is activated, construction/relation-edge adequacy and selected-tip
qualification close, and the accepted trust record authenticates the repeated
clean-genesis comparison evidence.

### Construction and realization layer

Registered constructions turn qualified categorical data into typed TQFT
claims. Lattice backends then propose Hamiltonians for a stated target. A
canonical Hamiltonian specification is separate from the code that implements
it, allowing implementation-conformance tests before numerical interpretation.

### Numerical evidence layer

Solvers produce raw finite-system data. Versioned analyses transform those
data into scoped evidence assessments. Neither a solver nor an analysis agent
silently upgrades numerical support to exact proof.

### Knowledge layer

The durable product stores candidates, claims, counterclaims, evidence,
citations, dependencies, versions and human actions. Records are append-only in
the scientific sense; current status pages are derived views rather than
mutable truth fields.

The same entity may have multiple presentations, verification attempts,
constructions, lattice proposals and conflicting analyses. Equivalence and
novelty are explicit claims relative to catalog and policy snapshots.

## Trust boundary

The system distinguishes three roles:

- a proposer suggests what might be true;
- a verifier establishes a precisely scoped machine claim;
- a view or explainer helps people understand recorded evidence.

LLMs may participate in all untrusted roles: main-agent planning, proposal,
views/explanation, and engineering. The currently committed theory task kinds
include claim-gated first-positive, replay, and local admission-check mechanical
verbs, but that implementation fact is not a permanent theory-proposal ban. A
heuristic theory proposal can establish no negative or coverage claim, while
the two production completeness coordinates remain deterministic and
replayed. Candidate novelty is a separate exact-evidence lane: pairwise
equivalence, record-to-presentation authenticity, and complete reference-
universe enumeration are distinct propositions. LLMs are never part of the
trusted kernel.
Generated code is treated like any other proposed implementation and must pass
independent conformance and release gates before its results become
authoritative.

Repository CI checks engineering integrity only. It does not verify TQFT
consistency. Scientific authority begins only when released scientific
contracts, checkers and evidence records exist.

## Machine sources and human views

As the implementation grows, schemas, verification profiles, test membership,
release manifests and scientific records will have machine-readable canonical
forms. [These now exist: `harness/contracts/`, `prototype/db_schema.py`,
`prototype/schemas/`.] Markdown and user interfaces will present generated views tied to exact
versions and snapshots.

Human-written documents remain appropriate for principles, scientific
explanation, design rationale and task guides. They should not duplicate
dynamic database state or manually reproduce definitions that a checker
consumes.

## Development strategy

The architecture will be learned through end-to-end vertical slices:

1. ingest a small set of literature-backed examples;
2. represent their claims and provenance;
3. run an exact checker that can both accept and refute;
4. store the resulting evidence;
5. query and render a human-readable dossier.

(This build path completed/evolved — `docs/ROADMAP.md` is the stage map.)

Later slices add search, richer categorical profiles, typed TQFT constructions
and lattice evidence. Long-term invariants such as identity, provenance,
versioning and migration are considered from the start, while replaceable
implementation mechanisms remain open to experiment.
