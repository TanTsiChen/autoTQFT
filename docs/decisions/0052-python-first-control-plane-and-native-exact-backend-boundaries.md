# 0052 — Python-first control plane and native exact-backend boundaries

**Status:** accepted human rule-evolution decision, 2026-08-29;
implementation proceeds one proposition-scoped cutover at a time; no backend
qualification, scientific result, release, writer, product, or genesis
authority follows from acceptance alone

**Builds on:**
[ADR 0012](0012-exact-core-julia-oscar-and-structured-cross-stack-contracts.md),
[ADR 0039](0039-solver-verifier-execution-contract-and-lossless-proposal-accounting.md),
[ADR 0044](0044-claim-scoped-validation-gates-and-artifact-lifecycle.md),
[ADR 0046](0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md),
and [ADR 0051](0051-complete-category-proposal-portfolio-and-rapid-verified-search.md)

## Decision boundary

The human review accepted all six decisions below on 2026-08-29.  This record
supersedes ADR 0012 only where the two decisions conflict; ADR 0012's
structured-contract, independent-oracle, and no-prose-scraping rules remain in
force.  Acceptance authorizes the migration order and responsibility boundary,
not a blanket source migration.  Each active cutover must replace one selected
local launcher after its dependency audit and qualification; it must not leave
a second permanent execution framework beside it.

A read-only Python owner now binds the already selected frozen Z14 target bytes
and declared finite denominator without importing the adapter or executing a
backend.  That input-control step does not qualify a process boundary, freeze
a runtime budget, or authorize a Z14 solver call.

The supporting static evidence and migration matrix are recorded in the
[2026-08-28 architecture audit](../reports/python-julia-native-backend-architecture-audit-2026-08-28.md).
Its `language-backend-inventory@v2` refinement resolves 349 Python standard-
library process callsites at the selected revision, of which 93 visibly carry
a Julia or `.jl` token and 256 remain backend-unresolved at the callsite.  This
is static boundary evidence only.  It specifically forbids treating the older
147-file lexical signal—or the 93 visible-token callsites—as an automatic
migration denominator.

## Context

Python already owns most scientific control, contracts, artifact closure,
identity, campaign, search, external-data, and product mechanics.  Julia owns
important exact kernels through Nemo, Singular, and Hecke, plus a small number
of threaded implementations, but also carries a large driver/replay/dynamic-
JSON surface.  Many Python modules locally reconstruct Julia launch and
configuration behavior.

The current architecture question is not whether Python or Julia is
scientifically authoritative.  Neither language is.  The question is how to
reduce execution-boundary and maintenance risk while preserving exact
mathematics, complete accounting, independent evidence, historical replay,
and rapid search development.

Long `R4_005` intervals occur predominantly in native Singular standard-basis
work.  Changing the host language alone does not remove that complexity.
Conversely, waiting for every external reproduction or a full exact-core
rewrite would incorrectly serialize the ADR-0051 rapid search line.

## Decisions

### D1 — Python is the default first-party control language

New orchestration, proposal/search control, LLM and GAP coordination,
contracts, artifacts, campaign state, conservative resume, monitoring,
identity/equivalence coordination, knowledge-base integration, reporting, and
product accounting are implemented in Python by default.

This is a maintainability and boundary decision, not an exactness or verdict
claim.  A Python implementation receives no authority beyond its registered
proposition, qualification, and selected evidence.

### D2 — Control-selected exact backends cross narrow contracts

Every cross-language or control-selected replaceable exact solver or verifier
backend is reached through a small versioned adapter with predeclared
structured input, output, progress, failure, and resource semantics.  This
does not force typed in-process calls inside one exact backend through another
process or adapter.  The boundary adapter does not parse prose, infer
completion from process absence, select a scientific verdict, or write
canonical state.

Backend name, backend/profile version, source binding, complete input binding,
and relevant resource controls are part of the frozen request and resume
identity.  A backend or implementation change creates a fresh attempt; it
never imports partial internal state from the predecessor.

### D3 — Julia is a bounded compatibility and kernel implementation, not the control plane

New Julia code requires one of three explicit justifications:

1. an exact mathematical kernel using current typed Nemo/Singular/Hecke
   capability for which no qualified successor exists;
2. a measured threaded kernel whose useful performance depends on that
   implementation; or
3. an independent replay or historical-compatibility route whose separation
   is itself part of the evidence.

New Julia campaign, artifact, database, search-controller, resume, and
reporting frameworks are out of scope.  Existing Julia code is not translated
merely to reduce file counts.  Live consumers are migrated demand-first;
historical-only paths may be frozen.

### D4 — The first Z14 execution uses a Python control plane

The selected source-blind Z14 cyclic near-group target may use the current
Julia exact kernel through one shared adapter.  It does not wait for a full
exact-core migration.  Before its first solver call, Python owns the frozen
target/request, seed and budget, concurrency, progress accounting, terminal
outcomes, and conservative resume boundary.  Meaningful internal-stage
observability and the smaller Z5 opening calibration must already close.

No production module outside the shared adapter may add a new direct Julia
process-launch pattern for this path.

### D5 — Solver migration precedes verifier migration

Migration proceeds in this order:

1. consolidate launch/configuration mechanics;
2. keep new search/campaign/accounting work in Python;
3. compare mature native solver backends on fixed exact workloads;
4. migrate or freeze demand-selected Julia driver/replay glue;
5. replace exact solver kernels only after qualification; and
6. consider the canonical verifier last.

R4 is a primary formulation/backend/observability experiment, but a timeout,
one returned solution, or host-language substitution does not prove solver
equivalence, exhaustive solution coverage, or performance superiority.

### D6 — Every cutover is proposition- and evidence-scoped

A backend cutover requires, at its declared domain:

- identical frozen inputs or an explicit versioned successor contract;
- exact canonical-output comparison, including complete solution and failure
  accounting;
- the applicable ordinary canonical-verifier result;
- claim-selected independent evidence;
- resource and progress observations on fixed workloads; and
- affected-domain requalification whenever verdict behavior can change.

An optimization that preserves only a selected positive witness is not enough
for a completeness, emptiness, enumeration, quotient, or equivalence claim.

### D7 — Historical and released data are immutable across migration

Historical artifacts retain their bound source bytes, backend, contract, and
meaning.  They are not rewritten, resumed, or promoted under successor code.
Released databases remain governed by their release and migration rules; the
conservative attempt-resume policy does not apply to rewriting a completed
database.  A successor may independently replay a closed input and publish a
new explicitly related result through the existing lifecycle.

### D8 — Mature C/C++ systems are dependencies, not a new custom critical path

The project may call mature native algebra systems through reviewed adapters.
It does not undertake a large first-party C/C++ exact kernel as part of this
migration.  A future small native module requires a narrow independent
contract, demonstrated need, focused memory-safety and exactness controls, and
a separate review.

### D9 — Architecture progress is outcome-based

Success is measured by fewer duplicated boundaries, preserved propositions,
complete typed outcomes, better observability, and fixed-workload performance
or maintenance evidence.  It is not measured by Python/Julia file ratios.

## Consequences

- The repository gains one shared Python-to-Julia proposal-runtime adapter
  before new Z14 execution; broader process modes are added only for a selected
  consumer.
- The current Julia verifier and exact kernels remain valid compatibility
  implementations until qualified successors exist.
- New rapid-search control development continues without waiting for full
  external-database reproduction, R4 termination, or verifier migration.
- Solver-backend experiments can proceed in parallel with science work but
  cannot modify a live attempt or silently reuse partial state.
- Any later removal of a direct boundary occurs only after all live consumers,
  tests, compatibility obligations, and historical replay needs are audited.

### 2026-09-01 bounded Z14 input implementation

The Python search owner now reopens the selected target and independently
rederives the frozen 36-by-4 mechanical proposal, numerical budgets, intended
serial limits, and all-false authorities. The Julia exact target/seed kernels
independently reproduce the same branch denominator and proposal directions,
but the Julia Z5 campaign/generator owner was not generalized. This closes the
Python input-control portion of D4 only. The shared-adapter request/outcome,
live progress accounting, atomic whole-slot checkpoint, and deep resume reopen
remain required before the first formal Z14 slot; no backend was executed by
this increment.

### 2026-09-01 single-slot execution implementation

The next bounded increment adds one Python-owned request/outcome/progress and
whole-slot checkpoint boundary over the shared Julia process adapter. It
binds the exact target, plan, proposal, slot ordinal, Julia source closure,
project, manifest, executable, optional sysimage, and platform; it removes
registered theory and external-source controls from the child environment.
Only a complete local seed-to-exact slot may be reused after the identical
request bytes and the current Julia checker both reopen it. The Julia driver
owns only exact branch/seed/numerical kernels and uses the existing common
seed-evaluation core with an explicit Z14 provenance function; it does not
own campaign scheduling or persistence.

Focused process, progress, mutation, missing-output, and resume controls pass.
A real Julia validate-mode control independently rederived all 36-by-4 frozen
directions and deeply reopened a synthetic complete coarse-miss outcome; it
did not run a numerical Z14 slot. At that implementation checkpoint, the first
numerical slot remained gated on a clean frozen-safe-copy full suite and a
visible `tmux` launch.

### 2026-09-01 formal one-slot preflight

Exact implementation commit `0b0e0753` passed the clean frozen-safe-copy full
suite before global ordinal 1 ran in visible `tmux`. The mechanical coarse
route returned `COARSE_NUMERICAL_MISS` after 80 iterations, 80 Jacobian
builds, 4,241 residual evaluations, and 19.039 seconds of numerical work. No
fine refinement, exactification, complete-F compilation, or general
verification ran. An identical invocation then deeply reopened the complete
checkpoint with the current Julia checker and evaluated no new slot. This
confirms the D4 single-slot process and conservative complete-slot recovery
boundary; it confers no category, negative, comparison, or novelty authority.

At this preflight the remaining 143 mechanical slots stayed closed. The
frozen plan permitted at most four new slots in an identical resumed
invocation, but the then-current owner deliberately owned only one ordinal.
Any expansion therefore required a separate decision that the evidence
justified a minimal serial plan-level owner; it did not authorize general
campaign infrastructure.

### 2026-09-01 fixed first-branch sample successor

The science review selects the four mechanical directions of the same first
exact branch as the smallest useful follow-up to the one-slot coarse miss.
The Python owner now provides only this serial continuation. A fresh sample
invocation evaluates ordinal 1; an identically bound resumed invocation deeply
reopens the contiguous complete prefix and fills the missing suffix through
ordinal 4 without exceeding the frozen four-new-slot cap. It reuses the
existing request, backend, progress, complete-slot checkpoint, and current
Julia validation boundary. It adds no aggregate artifact, general campaign
owner, concurrent scheduler, or partial numerical resume. Focused controls
pass. Exact commit `88a08b57` then passed the frozen-safe-copy full gate and
executed the real sample. Fresh evaluated ordinal 1; resume deeply reopened it
and evaluated ordinals 2--4; a final resume deeply reopened all four and
evaluated zero. Every slot returned a complete `COARSE_NUMERICAL_MISS` after
80 iterations and 4,241 residual evaluations, without entering a downstream
exact stage. This supports review of the selected seed/refinement route only,
not a negative category claim or a broader backend decision. The other 140
mechanical slots and the LLM arm remain closed.

## Accepted human decision

The 2026-08-29 review explicitly accepted all of the following:

1. Python is the default for new first-party control code.
2. Julia exceptions are restricted to exact kernels, measured threaded
   kernels, and independent/historical replay.
3. Z14 may use the current Julia exact kernel only through the shared adapter.
4. Solver migration precedes verifier migration.
5. No large custom C/C++ kernel enters the current critical path.
6. Historical/released data and partial active attempts retain the stated
   non-migration boundaries.

## Nonclaims

This decision does not establish that Python is mathematically safer or faster
than Julia, that any native backend is equivalent to the current one, that R4
has converged, that Z14 is categorifiable, that a Julia module may be deleted,
or that any candidate, database, writer, release, product, or genesis state is
authorized.
