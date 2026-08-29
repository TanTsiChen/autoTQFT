# Python/Julia/native-backend architecture audit — 2026-08-28

**Status:** repository-wide static audit complete; target architecture and
migration order proposed for human review; no backend migration, verifier
qualification, scientific result, release, writer, product, or genesis
authority follows.

**Evidence updated through:** 2026-08-29

This report is an implementation-architecture audit under the project's
science-first ordering.  It does not change the accepted exact-core decision
in [ADR 0012](../decisions/0012-exact-core-julia-oscar-and-structured-cross-stack-contracts.md).
The proposed successor is
[ADR 0052](../decisions/0052-python-first-control-plane-and-native-exact-backend-boundaries.md).

## Reproducible inventory and limits

The new read-only inventory is run with:

```sh
python3 scripts/language_backend_inventory.py
python3 scripts/language_backend_inventory.py --json
python3 scripts/language_backend_inventory.py \
  --revision 35d5392dee04fe0c21c6be124db79477ac333ec9 --json
python3 scripts/language_backend_inventory.py \
  --revision 1b549b45a2cdaaf2d48364d4266ef1741e61f5e5 --json
python3 scripts/language_backend_inventory_test.py
```

The baseline below inventories files tracked at parent commit
`35d5392dee04fe0c21c6be124db79477ac333ec9`; the revision mode reads those Git
blobs directly and deliberately excludes the audit additions themselves.  A
later revision will naturally change the counts.  Extension counts, line
counts, role hints, and backend-reference signals are mechanical.  Role and
boundary labels are lexical heuristics:
they do not prove runtime reachability, proposition ownership, migration
safety, or scientific authority.

The JSON form includes every tracked path under its language/role hint and
every backend-signal path, so the aggregate table remains reproducibly
drillable rather than becoming an unauditable summary.

| Language or data | Tracked files | Lines | Static role split |
|---|---:|---:|---|
| Python | 1,282 | 553,827 | 703 prototype/control, 560 test/qualification, 14 repository tooling, 5 other |
| Julia | 261 | 124,491 | 64 exact-library candidates, 126 driver/replay/implementation candidates, 71 test/qualification |
| JSON | 6,563 | 5,751,260 | data and retained artifacts; not classified as executable code |
| Markdown | 240 | 84,213 | documentation |
| Shell | 8 | 1,182 | repository/runtime glue |
| Lean | 3 | 319 | formal-assurance experiments |
| C/C++/Rust | 0 | 0 | no tracked first-party source with the inventoried extensions |

The active ordinary development gate independently records 48 Python entries,
two shell entries, and one Julia aggregate containing four fixed exact-kernel
bodies in `scripts/development_gate_entry_inventory.json`.  This is gate
topology, not a language-value metric.

The static backend scan found:

| Signal | Files | Correct interpretation |
|---|---:|---|
| Python reference to Julia | 406 | broad lexical reference, including tests and configuration |
| Python direct-Julia-process candidate | 143 | consolidation candidates, not 143 proven production calls |
| Python process-boundary candidate | 205 | all subprocess uses, not only mathematical backends |
| Python SymPy import | 44 | small exact work, recognition, controls, and independent paths require per-module review |
| Python GAP reference | 40 | bridge, tests, configuration, or prose-like code tokens require per-module review |
| Julia Nemo import | 56 | real use of typed exact arithmetic |
| Julia Singular import | 10 | real access to the native symbolic backend |
| Julia Hecke import | 4 | narrow algebraic-number functionality |
| Julia threading reference | 16 | real but limited threaded implementation surface |
| Julia dynamic `Dict{String,Any}` JSON-shape candidate | 180 | substantial protocol/driver surface rather than typed mathematical kernels |

The original file-level Julia-process signal is intentionally broad.  The
`language-backend-inventory@v2` successor therefore adds a Python AST pass
without creating a second inventory framework.  Run from the current tool
against exact analyzed revision
`1b549b45a2cdaaf2d48364d4266ef1741e61f5e5`, it resolves standard-library
process import aliases and reports:

| AST observation | Callsites | Files | Boundary |
|---|---:|---:|---|
| all standard `subprocess` callsites | 349 | 187 | static syntax only; runtime reachability unproved |
| command expression visibly contains a Julia or `.jl` token | 93 | 80 | positive token evidence, not proof that the branch executes |
| backend token not visible at the callsite | 256 | 116 | unresolved, not non-Julia; file sets may overlap the preceding row |
| Python parse failures | 0 | 0 | complete AST coverage of the selected Python files at this revision |

The 93 visible-token calls split into 52 prototype/control-or-implementation
callsites across 47 files and 41 test/qualification callsites across 33 files.
This refines but does not replace the broader 147-file lexical signal.  In
particular, helper variables and command builders can hide Julia from the
callsite, while an unexecuted branch can still contain a visible token.  No
one of these numbers is a migration denominator.  Consumer reachability,
scientific proposition ownership, failure semantics, and displaced-launcher
closure still require one selected-boundary audit at a time.

The Julia project declares only `Singular`, `Nemo`, `Hecke`, and `JSON` as
direct dependencies.  There is therefore real Julia ecosystem value in the
repository, especially typed Nemo/Singular objects and a few threaded
enumerators.  The assertion that no Julia-specific or Julia-ecosystem feature
is used is too strong.  The narrower finding is supported: a large fraction
of Julia is driver, replay, JSON, and compatibility surface, while most of the
hard algebraic capability comes from mature native libraries reached through
Julia packages.

## Scientific and operational findings

### 1. The current split has the right high-level intent but too many edges

ADR 0012 already assigns scientific control and structured contracts to
Python and exact kernels to Julia.  The implementation has grown many local
process launchers and dynamic JSON builders instead of one small backend
boundary.  That increases configuration drift, error-mapping drift, sysimage
selection drift, test duplication, and the chance that stdout or incidental
process behavior becomes an undeclared contract.

The immediate defect is boundary fragmentation, not the mere coexistence of
two languages.  The AST refinement confirms many concrete process callsites
while rejecting the file-level lexical count as a cutover list.  Consolidating
one selected launch boundary is lower risk and more useful than translating
mathematical code file by file.

### 2. R4 is not evidence that the Julia host language is the bottleneck

The long `R4_005` arms spend their dominant interval inside native Singular
standard-basis algorithms.  Replacing the Julia caller with Python while
calling the same algorithm on the same polynomial presentation would not, by
itself, change Gröbner complexity.  R4 remains a formulation, algorithm,
backend, observability, and exact-output-qualification problem.  It is a valid
solver-backend migration control; it is not a reason to rewrite the verifier
first.

### 3. Python is the maintainability default, not a source of mathematical truth

Python is already the dominant control, contract, artifact, campaign,
identity, knowledge, search, and reporting language.  Making it the default
for new first-party control code reduces the number of execution surfaces and
makes the fast proposal/search loop easier to evolve.  That choice grants no
scientific authority.  Exactness still comes from the proposition, the data
model, the backend contract, complete verification, and required independent
evidence.

### 4. Native libraries should be consumed through adapters

The project should use mature C/C++ exact systems through narrow structured
adapters where they improve a selected proposition.  It should not make a new
large first-party C/C++ kernel part of the critical path.  The repository has
no tracked C/C++ implementation today, and introducing memory-unsafe custom
code would add a large assurance burden without addressing the current
architecture defect.

### 5. Historical evidence and active calculations are not migration inputs

Existing artifacts remain interpreted by their bound source bytes and
contracts.  They are not rewritten to make the repository look
Python-native.  Nonterminal Z5, A1, or R4 work is not resumed across a backend
or implementation change.  A migration may replay a closed input in a fresh
output root, but partial internal state from different code is never promoted
to evidence.

## Proposed target architecture

```text
Python scientific and control plane
  proposal/search/LLM/GAP coordination
  contracts/artifacts/identity/equivalence/knowledge base
  campaign/monitoring/conservative resume/accounting/reporting
  narrow versioned clients at cross-language or replaceable boundaries
    Julia exact-compatibility adapter
    Singular/msolve-class solver adapters
    GAP structured-proposal adapter
    future exact adapters only when a selected proposition requires them
```

The backend clients exchange predeclared, validated structures and explicit
typed outcomes.  They do not scrape prose, infer completion from process
absence, assign scientific verdicts, or own persistence.  Typed in-process
calls inside one exact implementation are not forced through this control-plane
boundary.  Backend selection is part of a frozen request/profile and cannot
change during resume.

Julia remains justified, pending qualified successors, for three bounded
roles:

1. an exact mathematical kernel whose current Nemo/Singular/Hecke route has no
   qualified replacement;
2. a measured threaded kernel whose useful performance depends on that
   implementation; or
3. an independent replay or historical-compatibility route whose separation
   is itself evidentiary.

New Julia orchestration, campaign, artifact, database, search-controller, and
reporting code should not be added if ADR 0052 is accepted.  Historical Julia
drivers may be frozen rather than translated when no current claim consumes
them.

## Current implementation checkpoint

`prototype/exact_backend_process_adapter_candidate.py` and its focused test
now provide an inactive review candidate for the narrow process layer: strict
configured Julia executable/project resolution, one fixed command shape,
optional package-sysimage agreement, and uninterpreted one-shot process
launch.  A persistent mode is deliberately absent until a selected consumer
requires it.  Its focused control now compares the resolver invocation and
final command exactly with the current proposal-lane builder for no sysimage,
an accepted configured package sysimage, and resolver-disagreement fallback.
That is shape evidence, not a consumer cutover or scientific differential.
The status is explicitly
`NOT_ACTIVE`.  It owns no
environment scrub, runtime attestation, stdout schema, failure mapping,
scientific verdict, persistence, resume, writer, or migration authority.

No current consumer imports the candidate.  Existing callers are source-bound
into campaigns, runtime attestations, tests, and scientific contracts, while
ADR 0052 is not accepted.  Wiring one merely to demonstrate reuse would
silently remint those bindings.  If the proposal is accepted, migration must
proceed one audited consumer at a time, preserve caller-owned semantics, pass
the affected controls, and remove the displaced local launch helper.  The
candidate is a consolidation target, not permission to maintain two active
frameworks or to copy another launcher into each module.

The first ADR-0012-compatible Python control increment now lands strictly
before that execution boundary.  The read-only
`cyclic_near_group_selected_target_binding.py` owner reopens the already
selected 125,205-byte Z14 target, binds its file SHA-256 and domain-separated
artifact ID, reuses the existing JSON schema, and checks the declared cyclic
unit parameters, matrix and branch dimensions, 36-branch denominator,
239-per-branch/8,604-total residual accounting, source firewall, and false
authorities.  It also structurally reopens the Z5 target as a generic control.
It does not re-derive the exact algebraic roots, import or activate the process
adapter, call Julia or a solver, freeze an execution budget, or open Z14.  The
existing Julia fresh re-derivation remains the exact mathematical owner.  This
is target/input binding for future Python control, not a boundary cutover and
not evidence that ADR 0052 has been accepted.

The coefficient-home experiment supplies a separate boundary-control lesson.
Exact implementation commit `7b1098c0` adds one registered, default-off route
to the existing matrix snapshot executor and existing Z5 survivor-pair owner;
it does not import the inactive process-adapter candidate or create another
launcher.  The public/default argv is unchanged, while the experimental kernel
binds complete requested/observed route evidence and rejects default-route
reinterpretation.  This is the preferred shape for an experiment within an
already bound consumer: extend its narrow typed request and retain its existing
runtime, failure, artifact, and receipt owners.  It is not a backend migration,
does not accept ADR 0052, and does not imply that every existing launcher
should independently acquire another option.

The first practical cut is narrower than the aggregate process count suggests.
`solver_verifier_proposal_adapters.py` already owns the shared proposal-lane
Julia command and package-sysimage selection, and
`solver_verifier_proposal_adapters_v2_candidate.py` delegates that command
back to the predecessor.  A lexical direct-import audit finds 49 Python modules
importing the predecessor and 28 importing the v2 successor; these counts
include tests and do not prove runtime reachability, but they do prove that an
in-place edit has broad source-binding consequences.  The Z14 cut should
therefore use a narrowly qualified successor that delegates only process
mechanics to the shared adapter while retaining the existing scrub, temporary
artifact, stdout, failure, and proposal-accounting owners.  A given request
uses exactly one boundary.  The old module remains frozen compatibility code
until its live consumers migrate; it is not invoked in parallel merely to
demonstrate the new adapter.

## Documentation reconciliation

The repository-wide documentation review combined the tracked Markdown
inventory with a corpus search for current/live/next, language, backend, and
architecture claims.  Current navigation, coordination, architecture,
contributor, runbook, theory-execution, and prototype entry points now all
route to this audit and proposed ADR 0052 while stating that ADR 0012 remains
governing.  The proposed decision is also cross-linked from ADR 0012 without
editing its accepted historical rationale.

Point-in-time reports, superseded status blocks, frozen decision rationale,
and historical execution evidence were not rewritten to sound current.  They
retain their dates and source bindings; active entry points explicitly route
readers to the roadmap and label older live/current prose as historical.
Unrelated scientific contracts, schemas, generated agent prompts, and
external-source documentation were reviewed by relevance and left unchanged
because this proposal changes neither their propositions nor their authority.
This is a semantic reconciliation, not a requirement to touch every document
or to make historical prose conform to an unaccepted future architecture.

## Component decisions and migration timing

| Component | Target | Timing and gate |
|---|---|---|
| Search, LLM proposal, symmetry/category coordination | Python | Work compatible with ADR 0012 and the proposal may continue now; acceptance is required only for new mandatory policy or a boundary cutover; no scientific verdict authority |
| Campaign, progress, monitoring, conservative resume | Python | Before the first Z14 long run; resume identity must include backend/profile/code/input bindings |
| Contracts, artifacts, identity, KB, product accounting | Python | Remain Python; preserve existing canonical writers and authority firewalls |
| Julia launch/configuration/sysimage mechanics | One shared Python adapter | Consolidate before new Z14 execution; callers retain their scientific error semantics |
| Current Julia exact verifier | Retain initially | Migrate last, only after successor differential and affected-domain qualification |
| Current Julia/Nemo/Singular solver kernels | Retain as compatibility backends while testing successors | Solver pilots precede verifier work; use fixed exact corpora and full output checks |
| Singular standard-basis work | Backend behind an explicit solver profile | Improve formulation/algorithm/observability; changing only host language is not an optimization claim |
| Threaded Julia enumerators | Retain only where measured and proposition-compatible | Replace only after exact-output and performance comparison |
| Julia JSON/driver/replay glue | Port, consolidate, or freeze | Demand-pulled after the common adapter; do not churn historical-only routes |
| SymPy | Python-side small-case oracle, recognition, and bounded exact work | Keep where its declared domain is complete; do not promote it to the hard exact core |
| GAP | Structured finite proposal backend | Keep outside verifier authority |
| First-party C/C++ | No large custom kernel | Consider only a small independently testable module with a demonstrated need and reviewed contract |

## Z14 cut line

The selected Z14 cyclic near-group target must not be blocked on eliminating
Julia.  Its first run may call the current exact Julia kernel through the one
shared backend adapter.  Before that run:

1. Python owns target selection, request construction, budgets, concurrency,
   progress accounting, terminal outcomes, and conservative resume;
2. the backend/profile/code/input binding is frozen before the first solver
   call;
3. the long-call observability preflight demonstrates meaningful internal
   stages rather than worker-presence alone;
4. the smaller Z5 opening calibration and its selected identity/equivalence
   obligations close; and
5. no active or incomplete campaign is reinterpreted after an architecture
   change.

This cut makes architecture review a current P0 without turning a full rewrite
into a prerequisite for scientific search.

## Ordered implementation plan

1. **Human architecture decision.** Review proposed ADR 0052.  Until accepted,
   ADR 0012 remains governing and no active boundary is cut over.  Python
   control work already compatible with ADR 0012, state reconciliation,
   focused tests, and disjoint scientific development may continue.
2. **State reconciliation.** Preserve the closed Z5 2/3/8/9 status, terminally
   finish the active fresh 4/7 verifiers, and finish the active A1 continuation
   that imported only complete levels 5--12 and restarted level 13 whole.
3. **One backend boundary.** Review the already implemented, focused-tested,
   inactive Julia process adapter; after policy acceptance, qualify a thin
   Z14 proposal-adapter successor that uses it without changing environment
   scrub, exact kernel, typed outcomes, proposal accounting, or verdict
   semantics.
4. **Python-first rapid-search control.** Keep LLM proposal, symmetry
   materialization, complete `N/F/R` verification, identity/equivalence, and
   retained outcome in the existing common chain.  The read-only selected-Z14
   byte/denominator binding is implemented without execution; the later
   request, budget, progress, outcome, and accounting owners remain Python.
5. **Solver-backend experiments.** On frozen small controls and selected R4
   presentations, compare mature native solver routes using exact input and
   output projections, typed failures, resource observations, and complete
   independent verification.  A timeout or one positive solution does not
   establish equivalence or completeness.
6. **Demand-pulled glue retirement.** Port current Julia protocol/driver code
   when a live consumer benefits; otherwise freeze historical-only modules.
7. **Exact-kernel migration.** Replace a Julia solver kernel only after output
   equivalence, failure-semantics, performance, and proposition-coverage gates
   close.
8. **Verifier last.** Consider a Python-hosted/native-backed canonical verifier
   only after solver migration evidence is stable.  Any verdict-affecting
   change triggers affected-domain qualification under ADR 0046.
9. **Repository refinement and release review.** Repeat the whole-repository
   code/document audit, remove redundant launch paths only after consumers are
   migrated, run the applicable gates, and separately review any commit/push.

## Success criteria

Architecture progress is not measured by fewer `.jl` files.  A migration
increment succeeds only when it:

- removes or centralizes a real boundary without weakening a proposition;
- preserves canonical input/output bytes or records an explicit versioned
  successor;
- preserves complete denominators, failures, and nonterminal states;
- passes the applicable ordinary verifier and independent evidence;
- improves measured maintenance, observability, or performance on a fixed
  workload; and
- leaves historical artifacts and active calculations bound to their original
  code and semantics.

The near-term deliverable is therefore a Python-first, native-backed search
control plane with one narrow Julia compatibility boundary—not a cosmetic
language rewrite.
