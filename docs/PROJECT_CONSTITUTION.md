# Project principles

**Audience:** everyone making scientific or engineering decisions
**Status:** active project philosophy
**Purpose:** provide simple rules for resolving project-level trade-offs

**On this page**

- [Mission](#mission)
- [Decision order](#decision-order)
- [Principles](#principles)
- [Boundary](#boundary)

<details>
<summary>All sections</summary>

- [Mission](#mission)
- [Decision order](#decision-order)
- [Principles](#principles)
  - [Propose freely; verify independently](#propose-freely-verify-independently)
  - ["Verified" is lane-relative](#verified-is-lane-relative)
  - [Push judgment into versioned policy](#push-judgment-into-versioned-policy)
  - [Grade reflects evidence, not effort](#grade-reflects-evidence-not-effort)
  - [Say exactly what the evidence establishes](#say-exactly-what-the-evidence-establishes)
  - [Make external scientific dependencies traceable](#make-external-scientific-dependencies-traceable)
  - [Scope completeness to the claim without weakening it](#scope-completeness-to-the-claim-without-weakening-it)
  - [Separate proof soundness from search completeness](#separate-proof-soundness-from-search-completeness)
  - [Exact means exact](#exact-means-exact)
  - [Preserve proof, refutation and uncertainty](#preserve-proof-refutation-and-uncertainty)
  - [Keep numerical evidence honest](#keep-numerical-evidence-honest)
  - [Preserve provenance and history](#preserve-provenance-and-history)
  - [Never truncate reusable information](#never-truncate-reusable-information)
  - [Build durable foundations; keep mechanisms replaceable](#build-durable-foundations-keep-mechanisms-replaceable)
  - [Avoid unjustified complexity](#avoid-unjustified-complexity)
  - [Do not trade scientific adequacy for cost](#do-not-trade-scientific-adequacy-for-cost)
- [Boundary](#boundary)

</details>

## Mission

Automate a complete propose-and-verify research loop for topological phases:
propose and exactly verify categories; for a given category with the required
typed TQFT interpretation, propose lattice models; and use verifiable
finite-size numerics to support, exclude within a stated scope, or leave
unresolved their proposed low-energy realization. Numerical characterization
must also be usable on a specified model without a target comparison.

Retained research records preserve categories, models, observations, analyses,
claims, failures, and feedback so that research is inspectable and can improve
over successive attempts. Scientific yield includes supported realizations,
informative exclusions, and mechanism knowledge. Reproduction, a new model,
a new parameter region, and a new topological phase are distinct results.

Each result carries the evidence appropriate to its proposition, with limits
and unresolved obligations explicit. Humans confirm scientific rules and
substantive design choices as development establishes concrete evidence;
ordinary candidates are then processed under the confirmed rules without a
new per-candidate approval. Scientific-rule release and product/database
activation keep their existing separate review boundaries. LLMs may propose,
critique, explain, and operate as untrusted planners or engineers; declared
checkers and evidence procedures determine the resulting scientific claims.

The target may guide proposal and test design. Desired answers must not enter
acceptance as established facts or change its standards after observation.
Theory and realization work can advance independently when the selected
study's actual inputs are ready. Global classification, platform preferences,
and particular construction methods are separately scoped research choices.

Material proposals are outside the theory-and-lattice scope described by these
principles and require a separately reviewed release scope.

Rapid complete-category search and external scientific benchmarking are
non-serial lines. Search may retain a complete verifier-positive internal
identity before external coverage is exhausted. Conversely, external
reproduction validates the instrument but does not by itself discover a new
internal identity. A claim of three-database-relative novelty or complete
external coverage must still close its exact declared comparison scope.
Whether a later product release requires either or both outcomes is a human
release decision; the [roadmap](ROADMAP.md) alone owns their current execution
order and release nodes.

## Decision order

When goals conflict, use this strict order: scientific correctness, then
evidence and replay, then long-term data integrity, then coverage, then
performance and convenience. Scientific correctness is not co-optimized with
runtime, memory, throughput, or cost; it strictly dominates them. An
optimization may preserve or strengthen a scientific contract, never narrow
the proposition, exactness, required coverage, claim-required independent
evidence, or fail-closed semantics. If the available resources are
insufficient, preserve
the contract and report incomplete work or an operational outcome such as
`TIMEOUT` or `UNRESOLVED`.

This epistemic order also determines what the project works on. First select
the scientific objective and its exact claim. Next implement every proof,
coverage, and data-preservation obligation necessary to make that claim true.
Then improve the algorithm and execution topology without changing the claim.
Optional defensive engineering, unreleased-version compatibility, generic
infrastructure, and speculative tools come afterward unless a released
consumer, supported scientific archive, or measured selected workload makes
them necessary. “Science first” therefore means both that the evidence bar is
never lowered and that engineering activity remains directed at realizing the
scientific mission. A scientifically necessary calculation is not dropped for
poor return on effort; an unnecessary defensive mechanism is not promoted
merely because it can be made comprehensive.

Necessity is relative to the claimed result, not a command to finish every
optional research question before delivery. Selecting or deferring a question
does not weaken its proof obligations or silently remove an agreed release
requirement. Development allocation follows the
[task-selection rule](../PROJECT_CONTINUITY.md#periodic-scientific-focus-review);
scientific adequacy and whether a task should run next are different decisions.
In theory development the deliverable is a usable research framework: studies
discover limitations and qualify tools, while independent scientific results
retain their own value. This distinction changes neither a runtime agent's
research authority nor the proof obligations of a method the framework uses.

Every proposed, accepted, implemented, or released decision remains
scientifically auditable. Acceptance records what was authorized at one rule
gate; it is not immunity from later counterexamples, stronger theorem checks,
implementation evidence, or cross-decision review. Each decision audit must
separate:

- the mathematical definition and its hypotheses;
- soundness, existence, enumeration completeness, equivalence completeness,
  and database coverage;
- the normative design from the currently activated product behavior;
- scientific windows from proposer controls, lossless route switches,
  capability boundaries, and operational stops; and
- proved input invalidity from implementation or resource failure.

If an audit finds a contradiction or an omitted proof obligation, authority is
reduced or blocked immediately. Performance evidence can never waive the
obligation. Historical ADR text remains historical; corrections are carried
by an explicit amendment, successor decision, status annotation, test, and
replayable audit record as appropriate.

## Principles

### Propose freely; verify independently

Use any scientifically useful method to generate candidates, including humans,
LLMs, search programs, symbolic solvers and numerical methods. A proposer never
accepts its own output; authority comes from an independent declared verifier.

Here “independent” names the permanent solver/verifier trust boundary: the
verifier does not inherit the proposer's verdict. It does not impose two
verifier implementations on every production candidate. One exact canonical
verifier is activated only after versioned, domain-scoped qualification; a
second implementation or formal path is run per result only when the selected
assurance profile requires it. Fresh same-implementation replay remains useful
provenance evidence but is not renamed as algorithmic independence. ADR 0046
owns this distinction and its requalification triggers.

Within a selected research run, autonomous operation uses a main agent and a
constrained, mechanically enforced action surface. This fixes where strategic
planning lives but does not predetermine who generates a particular candidate.
The main agent may propose directly, call a deterministic producer, or
delegate to an untrusted worker. A permanent specialized topological-data
proposer is adopted only if controlled experiments show a robust advantage
over those alternatives; being an “agent system” does not by itself settle
that method choice.

Theory research maintains two non-substitutable coordinate
systems. Bounded enumeration owns completeness over
declared finite `(categorical rank, maximum fusion multiplicity)` windows.
Symmetry-coordinate construction owns
coverage of declared root-data/family/operation manifests and may retain
traceable realization seeds. Both share the complete category/proof boundary,
but neither inherits the other's coverage claim. Cross-coordinate identity
requires exact equivalence at its declared scope. The roadmap selects which
capabilities and coverage claims are required for each release; a complete
positive category need not await a global quotient or census.

### "Verified" is lane-relative

Verification names the proposition, scope and evidence actually checked, not
a preferred tool. Complete category data use the qualified exact verifier;
other mathematical claims need the checks appropriate to their premises and
conclusions. A lattice-realization assessment retains its distinct numerical
scope. None is adequately described by a bare "verified" label.

Lean-formal names a particular formal assurance route, not the only way to
establish a mathematical result. An adequate exact certificate is not pending
formalization unless a separate, explicitly selected claim requires that
assurance. Such a claim retains all of its formal proof, input-binding and
replay obligations; other evidence cannot impersonate it. Choosing extra
assurance follows scientific consequence and total cost, not an automatic
ascent to whichever tool offers the strongest available check.

The [current research release](ROADMAP.md#first-matrix-research-release)
uses claim-specific results and their actual evidence. The possible uniform
product labels in [credibility grading](CREDIBILITY_GRADING.md) are unreleased
display policy, not research objectives or a reason to activate a writer/view.

### Push judgment into versioned policy

Where a step cannot be settled deterministically — the faithfulness of a
formalization, the adequacy of an analysis family, the completeness of a
hypothesis set — move the judgment upstream into a human-reviewed, versioned,
immutable policy, so that per-result checking stays deterministic against that
policy. This is what lets verification be both rigorous and automated: a human
reviews the rule once, and the machine applies it to every candidate. An LLM may
propose or critique such policy, but never issues the verdict.

### Grade reflects evidence, not effort

More candidates checked, more compute spent, or an LLM's completion signal do not
raise a result's grade. Automation applies qualified rules and supports research
and evidence reuse; it does not lower the evidence standard. Record the achieved
scope and any missing assurance required by the selected claim. A later
capability does not automatically regrade or invalidate an old result; a
stronger claim needs its own completed evidence.

### Say exactly what the evidence establishes

Every result names its proposition, scope, assumptions and evidence type. A
category is not an unspecified TQFT, numerical support is not an exact theorem,
and a scoped search result is not a universal completeness claim.

### Make external scientific dependencies traceable

Every imported theorem, classification, formula, convention, algorithmic
correctness result, or scientific data interpretation that supports a claim is
bound to an inspected source, stable version, precise locator, repository role,
and applicable hypotheses or convention translation. Names remembered from the
literature are not evidence. Prefer the primary source; when a secondary
exposition is used for an implementable convention, distinguish that role from
the theorem authority.

A reference is neither a proof nor a verifier. The repository still checks all
hypotheses and exact identities required by its claim, and an unresolved source
or theorem bridge leaves the affected claim open. External-database provenance
and scientific bibliography remain separate: neither can authenticate the
other. The exact placement, index, review, and structural checking contract is
owned by the [scientific reference policy](SCIENTIFIC_REFERENCE_POLICY.md).

### Scope completeness to the claim without weakening it

Candidate completeness, internal product identity, three-database-relative
discovery, finite-window census completeness, and whole-database coverage are
different propositions. An accepted discovery must contain all exact data
required by its claimed category profile, pass the qualified canonical
verifier, and close every additional assurance obligation selected by its
claim. `THREE_DATABASE_UNMATCHED` is stated only relative to the authenticated,
versioned AnyonWiki, GHY, and finite-Kac category-reference scopes and requires
complete role-aware exact comparison under the declared equivalence. A raw
name or database-search miss is not evidence; the complete finite comparison
is. Own-canon identity separately prevents duplicate product rows.

Exact category validity and admission do not depend on being externally
unmatched. Valid new internal identities may be retained first; the finite
three-database status may be computed later or in batches and is mandatory
only for a claim that reports that status or closes the selected discovery
milestone.

Open literature is essential agent knowledge for constructions, theorem
selection, ansatzes, search strategy, and scientific interpretation, but it is
not an exhaustive discovery denominator or admission gate. A literature
search miss proves nothing, and no candidate-bound literature audit is
required for the finite three-database status. Every theorem, formula,
convention, or interpretation actually used to support a scientific claim
still satisfies the scientific-reference policy. See
[ADR 0047](decisions/0047-three-database-relative-discovery-and-literature-knowledge.md).

Exactness is scoped to the proposition actually asserted. Exact local validity
and exact category equivalence may never be replaced by heuristics, numerical
proximity, labels, or search absence. Conversely, unrelated benchmark,
literature, census, release, optional-enrichment, and product claims do not
become prerequisites for retaining a narrower exact result. Search and
equivalence capability may advance while the complete external benchmark
closes in parallel. Tests, independent routes, and closure work are selected
by the changed claim and dependency impact rather than accumulated defensively
on every candidate. See
[ADR 0048](decisions/0048-search-mainline-and-proportionate-exact-validation.md).

The discovery of one such object does not require an exhaustive table of every
object in a rank, multiplicity, or symmetry-family window. Conversely, that
positive discovery supplies no finite-window, family-coverage, or database-
genesis completeness claim. Those later claims still require their full
constructive covers and exactly-once quotient evidence. Reclassifying an open
obligation by the earliest claim it blocks never deletes or relaxes it. If a
selected versioned claim requires a profile, coefficient-field operation,
coordinate representation, or equivalence decision whose exact capability is
still open, that specific proof obligation becomes a hard blocker rather than
a reason to weaken the claim. The trigger is the proposition, not incidental
candidate fields or implementation reach. In particular, supplied complete
exact multiplicity data may prove one object through the matrix verifier
without proving matrix-solver exhaustion or a global quotient. A close novelty
match may still require a candidate-specific matrix-equivalence decision and
remain unresolved if that decision is unavailable.

Discovery, finite-window census, external-union coverage, and product genesis
are separate claims. A release may select a conjunction of them only through
an explicit human-reviewed scope; completing one never silently supplies the
others. Such a selection does not authorize unbounded scope growth. Breadth
expands only to discharge a released finite-window or family-manifest
quantifier, an authenticated external-scope assertion, or a proof obligation
of the selected claim. Work outside those domains is preserved as a proposal
or successor task rather than silently added to the release gate. Exactness
and completeness inside each declared domain remain absolute, and a repository
commit or push is never product activation.

Use one verifier semantics and authority through multiple typed execution
lanes. The categorical profile is a branch DAG: fusion, braided, pivotal,
balanced/ribbon, modular, and compatible-unitary checks run only for the
blocking claim or as explicitly nonblocking enrichment. Extra supplied data
remain content-bound even when outside the claim. A failed stronger structure
cannot erase a proved lower-profile object, and an unrun stronger structure
carries no inference. Candidate three-database comparison, finite-window or
family census, and
product genesis are separate scope lanes. Their obligations are compiled from
the claim rather than appended to every verifier invocation. See
[ADR 0024](decisions/0024-claim-calibrated-verification-lanes.md) and
[ADR 0047](decisions/0047-three-database-relative-discovery-and-literature-knowledge.md).

Preserve applicable scientific capabilities, evidence and necessary independent
mathematics, not every historical implementation. Review each retirement or
replacement against its proposition, domain, current consumers and independence
claims. Keep the tests needed for those responsibilities; retire obsolete paths
and their exclusive controls together. Git-recoverable producing source can
support historical experiments without permanent runtime compatibility. A
current consumer that needs different packaging gets a scoped, scientifically
checked conversion, not an in-place rewrite. Follow the
[retirement boundary](../PROJECT_CONTINUITY.md#retire-obsolete-experiments-without-perpetual-compatibility).

The same audit must test adverse coupling into the nearer milestone. A stronger
checker must not silently turn a valid lower-profile category into a rejection;
a global quotient or census must not run as an unrelated prerequisite for
local consistency; and genesis-only identity, provenance, or coverage state
must not contaminate proposal intake. When such coupling exists, preserve the
strong capability and invoke it only for the claim or consumer that needs it.
The separation must leave its full proposition and replay path intact. It may
remove irrelevant work from the discovery hot path, but it may not bypass any
check actually required by the selected categorical profile or scientific
claim.

### Separate proof soundness from search completeness

A certificate can be sound without making its discovery procedure complete.
For example, an exact contradiction in a subideal proves that the full ideal is
empty, but failure to find such a contradiction says nothing about the full
solution set. Bounded degree, generator, chart, branch, time and memory controls
may accelerate proposal or produce an exact positive certificate; their misses
never become scientific negatives.

Any final enumeration, classification or database-coverage claim retains the
full mathematical semantics and an exhaustive cover of every required branch.
If the complete route does not finish, the outcome is `UNRESOLVED`, `TIMEOUT`,
or an explicitly incomplete coverage state. Fail-closed soundness is necessary
but is not, by itself, search completeness.

### Exact means exact

Algebraic identities require exact representations and replayable exact checks.
Numerics or computer algebra may find a witness, but approximation does not
prove equality. Selected formal proofs can supply additional assurance; an
adequate exact check does not require a second proof in Lean.

### Preserve proof, refutation and uncertainty

Proofs, counterexamples, obstructions, partial results and unresolved questions
are all valuable. Failure to find a witness is not a refutation, and an
operational failure is not a scientific conclusion.

### Keep numerical evidence honest

Lattice calculations provide evidence under stated finite-size, solver and
analysis assumptions. Preserve raw data, uncertainty and competing analyses;
do not silently promote them to thermodynamic-limit proof.

### Preserve provenance and history

Scientific records keep their inputs, methods, versions, dependencies,
citations and attributed human actions. Current views may change, but published
history is not rewritten to create a cleaner scientific story.

External source capture, our validation-derived reconstruction and the blind
product database are distinct provenance layers. Preserve a source's raw
tokens, field absences and parse state without backfilling them from our
calculations. Derived exact data link to, but never masquerade as or mutate, the
external source record. An external-error claim is itself a versioned,
record-scoped theorem obligation with independent mechanical replay; unresolved
disagreement remains unresolved.

### Never truncate reusable information

Do not silently clip records, evidence, memory, prompts or model inputs for
cost, convenience or a fixed context window. Preserve the full source and make
it usable through lossless structure, indexes, references, complete chunked
processing and additional calls. If a real external limit prevents full
coverage, report an incomplete result rather than presenting a partial view as
complete.

### Build durable foundations; keep mechanisms replaceable

Identity, provenance, verification status, versioning and migration are costly
to retrofit and must be considered early. Libraries, storage engines, search
strategies and workflows should be learned from real vertical slices and may be
replaced without changing historical meaning.

### Avoid unjustified complexity

Scientific capability, correctness, research usability and maintainability
determine the implementation. Simplicity constrains how it is built; minimizing
code, capabilities or human participation is not a scientific objective.
Address analogous affected boundaries and the whole consumer chain rather than
optimizing patch size. Necessary interfaces and abstractions may add code,
including on first use. Retire only confirmed obsolete, duplicate or fully
replaced responsibilities; neither existing-case tests nor a smaller census
alone establishes that an interface or mathematical route is unnecessary.
Future database needs remain explicit, separately scoped work; their names do
not justify speculative mechanisms in current research.

### Do not trade scientific adequacy for cost

Compute, storage and LLM usage may be optimized, but cost alone does not lower
the evidence standard or silently truncate necessary scientific work. A real
resource limit is reported as incomplete work. If the exact calculation has
feasible time and space complexity, it remains an active scientific obligation:
one timeout, memory stop, machine profile, or retry ladder cannot redefine it
as permanently out of scope. “Intractable” may describe a demonstrated
algorithmic frontier; it may not be inferred from one operational budget.
Whole-set and database-completion claims require zero operational residual.

Historical toy-machine profiles are lightweight diagnostics, not scientific
acceptance, release or automatic stopping constraints. Memory estimates cover
complete tasks and their workers; they coordinate concurrency and do not set
the evidence standard. Concurrent tasks must fit the execution host's actual
authorized allocation with necessary operating-system and other-work headroom.
Neither a memory amount nor a reserved fraction is a repository-wide default.
Exact units and any separate safety stop belong in the
[resource policy](guides/execution.md#memory-budget-and-host-safety).

Within the authorized memory capacity, time complexity and complete-path elapsed
time take priority over reducing space use. Prefer mathematical reductions
and eliminating repeated work; accept measured space-for-time improvements
without weakening exactness, completeness or maintainability. Space complexity
still matters when growth threatens that capacity or machine stability. Do not
trade substantial time or add frameworks merely to satisfy the toy profile.
This distinction applies during
development, not only final validation. Earlier experiments retain their
measured results and original benchmark outcomes, but those smaller targets
do not veto a scientifically qualified next run under its authorized allocation.
Telemetry, meaningful internal progress and host safety remain mandatory;
neither a budget overrun nor a resource stop is a mathematical refutation.

Operational watchdogs must have an explicit disabled state. Positive limits are
host-protection and diagnostic choices, not theorem parameters. Proposer-only
bounds are allowed only with a tested exact fallback or an explicit unresolved
outcome. A NO-LEAK accounting partition is useful, but named-deferred work is
still open work and cannot by itself support scientific completion.

## Boundary

These principles define direction, not implementation. Exact schemas,
verification profiles, operational steps and acceptance tests belong in their
own versioned contracts, code and runbooks.

A local incident normally changes a test or design note. Changing a principle
requires explicit scientific review of its cross-project consequences.
