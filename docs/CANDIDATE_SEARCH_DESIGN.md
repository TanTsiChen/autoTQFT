# Candidate search design

Candidate search maximizes distinct complete verifier-positive categories per
scientific and computational cost. It does not maximize plausible snippets,
model fluency, raw solver outputs, or number of background jobs.
Research also produces useful methods, mathematical arguments and informative
failures. These feed subsequent experiments and separately qualified tool
improvements; they do not count as category identities or proof by themselves.

<details>
<summary><strong>Contents</strong></summary>

- [Search contract](#search-contract)
- [Terminal path](#terminal-path)
- [Coordinates](#coordinates)
  - [Bounded-enumeration/coverage coordinate](#bounded-enumerationcoverage-coordinate)
  - [Symmetry/structured-construction coordinate](#symmetrystructured-construction-coordinate)
- [Proposal methods](#proposal-methods)
- [Allocation and scoring](#allocation-and-scoring)
- [Cheap filters](#cheap-filters)
- [Completion](#completion)
- [Verification and identity](#verification-and-identity)
- [Retention](#retention)
- [Source blindness and external comparison](#source-blindness-and-external-comparison)
- [Performance and observability](#performance-and-observability)
- [Conservative resume](#conservative-resume)
- [Live implementation](#live-implementation)
- [Deliberate nondecisions](#deliberate-nondecisions)

</details>

This document defines the maintained search design. Current priorities are in
[the roadmap](ROADMAP.md), and exact live ownership is in
[the architecture](ARCHITECTURE.md).

The scientific focus is symmetry plus LLM category proposal for nontrivial
high-rank/multiplicity problems. Development delivers the framework that
supports this research; selected studies expose gaps and qualify its tools.
Low-rank enumeration is a control and bounded solving a tool, not a prerequisite
census. The roadmap's [P1-A allocation](ROADMAP.md#p1-a-allocation-framework-capability-and-research-validation)
selects development work, not runtime research questions or a compulsory
constructor catalogue. A larger parameter or unimplemented known construction
is not by itself a novelty opportunity or a framework gap.

This is the search part of the [theory research package](ARCHITECTURE.md#theory-package-boundary),
not its only caller or product. Direct verification/comparison need not create
a search run, and a method investigation need not manufacture a complete category
to preserve useful results. The [reconstruction plan](design/theory-development-execution-plan.md#framework-mainline-reconstruction-study)
uses those boundaries for finite cutovers; it does not require a new candidate
format or a second set of tools.

## Search contract

Every proposal is an immutable method-labelled record containing:

- scientific coordinate (`category` or `symmetry`);
- proposal method and ruleset;
- exact payload bytes and schema;
- requested profile and claim;
- source-firewall and experiment bindings; and
- untrusted-proposal status, without scientific verdict or writer authority.

Proposal identity includes the payload and method provenance needed for
evaluation. Scientific category identity is computed later and is independent
of who proposed the parameter.

## Terminal path

```text
candidate
  -> schema and scope validation
  -> cheap exact necessary filters
  -> structured construction or necessary exact completion
  -> complete-coordinate accounting
  -> canonical exact verification
  -> scoped exact identity/equivalence where computed
  -> retained outcome and public reopen
```

Braided positives require complete exact `N/F/R`; a fusion-only result instead
requires complete exact `N/F` and carries no braiding claim. A candidate that
stops at `N`, an ansatz, an invariant, or a numerical seed remains proposal or
diagnostic material even if it is mathematically suggestive. Preserve a complete
positive when identity is unresolved, without counting it as a new distinct
class or a physical TQFT.

Every slot receives a typed disposition. Invalid, rejected, unresolved,
unsupported, resource-exhausted, implementation failure, duplicate, and
complete positive must not be collapsed into one success/failure bit.

## Coordinates

### Bounded-enumeration/coverage coordinate

Enumerate complete based-ring intents inside a frozen finite window, apply
proved obstructions, solve the exact categorical equations, and verify every
normal-return presentation. Exhaustiveness is limited to the declared rank,
multiplicity, and solver/completion proposition.

### Symmetry/structured-construction coordinate

Declare the construction, mathematical assumptions and selected inputs, then
construct and verify complete data. Proposals may include new exact generators
or restricted ansatze, not just parameters of a preinstalled family. Any
coverage claim is family-relative and does not replace category-window
completeness. Finding one witness need not exhaust either window.

The same category may be reached from both coordinates. Their results meet at
exact identity/equivalence, not at matching names, rank, fusion rules, or
modular summaries.

Structured composition supports complete scalar or matrix N/F or N/F/R
Deligne products and explicit full fusion subcategories. The product family's
parameter interface remains scalar braided; general complete products use
the existing presented-data route. The two operations have distinct contracts.
For subcategory selection, the simple set must contain the unit, duals and
every tensor-product summand. Restriction preserves the parent's exact indexing
and basis. Each fusion or braided subcategory parameter requires a
profile-matched complete parent; it does not silently discard a supplied R
table. The child has the same N/F or N/F/R obligation. Matrix indexing is not
silently scalarized when selected multiplicities happen to be one. The child
is ordinarily verified; a parent name or construction record alone is not
proof. A failed selection does not
prove absence of other subcategories. A complete child is not a partial parent,
ambient coverage, a condensable algebra or a physical symmetry action.
Own retained N and exact self-braiding may guide selection under the experiment's
declared information boundary. Evaluate this selection task against an
appropriate deterministic closure/selection baseline; its result does not
settle the model's usefulness for other construction or method-research tasks.

## Proposal methods

Method classes include deterministic construction/search, LLM category
proposal and method research, GAP-backed structure, literature-informed
heuristics and human proposal. A method may operate in either coordinate and
cannot change trusted acceptance. Current executable support remains separately
scoped in status. The [case-study policy](design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research)
permits authorized isolated experiments, not automatic trusted-source updates.

Closed V4, held-out quadratic and structured-selection calibrations retain
their original scopes and producing-source observations. Their outcomes live
in [status](../STATUS.md#rapid-llm-compatible-symmetry-lane) and linked reports,
not a new model-run queue. Constructor availability does not imply a useful
selection contest, model advantage or permanent allocation. A different
construction or method-research question needs its own strong baseline.

Finite-family proposal tools accept exact natural constructor parameters or
existing codes/ordinals. Complete supplied/generated tables and confined
programs use the existing method-development route; the family menu is not
the category research domain. Catalogue pages report their partial scope and full
source metadata. They do not redefine a frozen denominator. Only downstream
complete verification, supported identity and retained evidence establish
positive yield; a catalogue lookup or unverified preview does not.

See [LLM proposal experiments](design/agentic-theory-control-and-proposal-experiments.md).

## Allocation and scoring

No permanent LLM or method share is fixed. After a frozen denominator closes,
compare:

- complete materialization rate;
- verifier-positive rate;
- distinct exact identity yield;
- duplication;
- typed failures;
- elapsed, CPU, and memory cost by stage; and
- reproducibility across held-out strata.

Proposal-generation resources are reported separately from completion,
verification, identity, and external comparison. Hidden model inference
compute is not assumed equal to deterministic compute.

Keep a deterministic exploration floor and use held-out source-blind strata
before adapting method shares. Do not optimize to one exposed finite family.

## Cheap filters

Use only proved necessary conditions that preserve the selected proposition.
Each filter records:

- exact predicate and scope;
- whether rejection is of one presentation, one completion problem, or a
  finite domain;
- complete input/decision accounting; and
- focused positive and mutation controls.

A heuristic score may order work but cannot reject a candidate unless a
separate exact necessary predicate does so.

## Completion

Completion is family/profile-specific but its output contract is common:

- every required coordinate key is present exactly once under the declared
  normalized-unit convention;
- exact values use canonical encodings;
- source and constructor inputs are content-bound;
- no undeclared truncation or sample cap is used; and
- the complete spec can be validated without trusting producer state.

Completion is not verification. The canonical verifier still discharges the
complete coherence claim, either directly or through a qualified sufficient
proof whose actual premises and full supplied-data binding it checks. A family
name, source tuple or constructor assertion alone never replaces that check.

For difficult structured candidates, study independent unknowns, matrix blocks,
coefficient fields, gauge and exact expression growth before enlarging a CAS
run. A full exact generator requires only expansion; solving residual unknowns
is completion-assisted work. A discovery ansatz may restrict the solution set,
but omitted verification predicates require a proof recovering the complete
claim. Measure whole-path cost, including transformations and reconstruction,
under the execution host's authorized allocation and time-first policy. A smaller resident footprint
obtained by expensive repeated calculation is not the primary objective.

## Verification and identity

The qualified exact verifier checks every complete candidate in its admitted
domain. Candidate-specific code cannot declare a pass. Independent evidence is
added only when verifier qualification or the selected claim requires it.

Identity/equivalence runs after positive verification. Cache/reuse is allowed
only for exact immutable subjects under the identical identity proposition.
One pair decision does not create a partition; a selected partition must cover
its complete member and pair denominator.

## Retention

Retain proposal provenance, complete specs, verifier receipts, identity
results, and terminal disposition through canonical content references. Write
the result root last and reopen it through the public validator.

Interrupted staging output, progress events, logs, and resume checkpoints have
no standalone scientific authority. Preserve complete negative/unresolved
evidence when it answers a bounded algorithmic question; do not fill the
scientific catalog with arbitrary process debris.

## Source blindness and external comparison

A source-blind experiment freezes what the proposer may see before generation.
Known source rows, product identities, post-freeze comparison answers, and gold
witnesses remain outside its context unless the experiment explicitly studies
literature-informed proposal.

External comparison uses a named authenticated source snapshot. In source-blind
experiments it follows the declared blind-proposal boundary; literature-informed
research instead preserves its explicit exposure. Complete positive data may
be compared even when general category identity is unresolved: an
N-isomorphism, compatible source datum or modular match is then recorded only
at that narrower scope. Category-equivalence and novelty claims still require
their own evidence. Comparison may finish asynchronously; it neither blocks
early search development nor changes whether a candidate was complete or
verifier-positive.

## Performance and observability

Instrument completion, solver, verifier, and identity separately. Finite loops
report exact denominators. Opaque symbolic kernels expose phase boundaries and
available basis/queue/degree/protocol movement.

An optimization is accepted only on a frozen workload with unchanged exact
scientific projection and complete accounting. Once a real run starts, do not
hot-patch it; use its observations to design a new version.

## Conservative resume

Resume skips only a whole independently reopened unit under identical input,
source, code, runtime/dependency, ruleset, and denominator bindings. It does not
reuse partial symbolic bases, incomplete numerical iteration, compiler staging,
or verifier state.

Completed compiler, verifier, retained-result, and database artifacts are
immutable downstream inputs, not attempt checkpoints.

## Live implementation

The maintained vertical is under:

- `prototype/autotqft/search/`
- `prototype/autotqft/completion/`
- `prototype/autotqft/verification/`
- `prototype/autotqft/identity/`
- `prototype/autotqft/evidence/`
- `prototype/autotqft/backends/`

Claim-scoped generic solvers and past campaigns remain in the flat prototype
corpus. Do not add compatibility imports from the live package to those files.
The shared pointed-quadratic owner covers the V4, `Z/2 x Z/4` and `Z/3 x Z/3`
profiles through one constructor implementation, not separate workflows.
The shared braided-TY owner covers V4 and fixed E3
controls, while the odd-metaplectic owner covers only one fixed published
member. Neither constructor's presence opens a campaign or family census.

## Deliberate nondecisions

This design does not choose:

- a permanent proposer fraction;
- one universal category or symmetry family;
- a generic LLM-agent topology;
- a global category-equivalence algorithm;
- one CAS for every exact workload;
- product admission or public writer policy; or
- an external novelty claim.

Each requires evidence from the preceding complete scientific boundary.
