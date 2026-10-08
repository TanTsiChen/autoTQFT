# Typed proposal interface

**Status:** active contract boundary. Per [ADR 0054](../decisions/0054-dsh-proposal-host-and-plugin-program-contracts.md)
the external DeepSeek Harness is the proposal host; no scheduler, subagent,
or vendor surface is load-bearing for validity.

Bounded callers may produce typed proposal or realization artifacts.
Scientific authority remains with the applicable exact checks or empirical
evidence, not the caller. Existing confined research execution and numerical
job control serve their specific consumers; they are not a common agent
scheduler or an autonomous trusted-code adoption path. Model proposal policy is in
[LLM proposal experiments](agentic-theory-control-and-proposal-experiments.md).

The [theory package boundary](../ARCHITECTURE.md#theory-package-boundary) is broader
than one proposal call: agents may research and revise methods, while qualified
mathematical operations also serve direct callers. Research findings and method
source are useful outputs without being complete categories or trusted code.
The current host and program interfaces describe implemented behavior, not a
constraint on their replacement. Theory reconstruction may replace coupling
and protocol packaging without changing scientific authority or execution
permissions. Keep host adapters outside mathematical operations and category
products; it is not a new common agent framework. The
[development boundary checks](theory-development-execution-plan.md#executable-support-not-another-harness)
are ordinary focused tests, not another runtime agent or approval layer.
Their [semantic obligations](theory-development-execution-plan.md#semantic-reconstruction-acceptance)
test more than import isolation: mathematical behavior must not depend on
descriptions or valid serialization choices. A failing reconstruction probe
records an unmet boundary, not a reason to weaken scientific checks or change
the runtime agent's permissions.

## Cross-domain interface

Theory, realization, and external inputs communicate through typed artifacts,
not free-form agent conclusions. For realization, a measured `(S,T,c)` plus
error model may propose correspondence to an exact category. Recognition and
exact checking still reconstruct the categorical input and preserve ambiguity
when modular data are not a complete invariant.

## AI roles

| Surface | Permitted role | Authority |
|---|---|---|
| theory research | propose parameters, complete data, exact generators or candidate-specific experimental methods | untrusted inputs; independent complete verification |
| numerical research | select sizes, methods and analysis from permitted physical inputs and blind history | scoped empirical evidence, not exact category validity |
| lattice search | propose Hamiltonian families and falsifiers | untrusted proposal only |
| main workflow | select tasks and integrate reviewed code | no mathematical verdict by role |

No persistent subagent or vendor surface is load-bearing. A real model result
requires a configured real endpoint; a fake backend is transport evidence.
Development-session context is not an input to a blind runtime role. The
[session agreement](../FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation)
separates implementation ownership from scientific information access.

## Existing interface responsibilities

1. **Contracts:** typed proposal, lattice-model, analysis, extraction, and
   correspondence artifacts.
2. **Bounded callers:** one selected experiment owns its explicit backend,
   budgets, fresh output root, and portable provenance manifest.
3. **Governance:** deterministic adjudication, no-leak/source firewalls, exact
   validation, and claim-selected release gates.

Free-form reasoning narrows into a contract before it can affect scientific
state.

## Current lattice boundary

New lattice proposals use `format: "lattice-model@v2"`, the
[mechanical specification](lattice-model-contract-draft.md), and its
[JSON grammar](../../harness/contracts/lattice-model.v2.schema.json).
The actual entry is `autotqft.lattice.interpret`, also exposed as
`python -m autotqft.lattice validate INPUT.json`. Grammar-only checking is
insufficient: scoped references, factor assignment, field coverage and operator
action must resolve. The [authoring and consumer guide](lattice-model-v2-release.md)
provides executable examples without requiring a generic agent scheduler.

Target data, proposal rationale, computation requests and evidence stay
outside the physical model. Mechanical validity does not establish that a
formula was transcribed faithfully or that its low-energy phase realizes a
target. Historical `lattice-model@v1` remains a structural skeleton; no model
name or opaque selector is automatically upgraded to a physical definition.

## Nomination versus confirmation

An executor may nominate a symmetry, conversion, convergence rule, or physical
mechanism. A nomination has no verdict authority; the relevant consumer checks
the stated proposition:

- symmetry: explicit commutator/action predicate;
- lossless conversion: round-trip equality;
- convergence: reported accuracy, coverage and justified refinement/scaling analysis;
- category proposal: complete exact construction and verification; and
- correspondence: declared observable/error-model comparison.

An empirical convergence or correspondence assessment remains scoped evidence,
not an exact proof of a thermodynamic phase.

Failure, timeout, or malformed output remains operational/nonterminal. Research
callers may develop isolated experimental code within explicit execution grants;
they may not change trusted acceptance, shared source, completed databases or
permissions, or promote their own proposals.

## Current theory boundary

The existing programs expose selected symmetry constructions, retained-parent
operations and confined method development. A method may emit complete scalar
or matrix N/F or N/F/R, or an explicitly untrusted research report. Complete
outputs enter the ordinary verifier; reports do not acquire category validity.
Exact identity and physical interpretation remain separately scoped.

Authorized reuse selects source, assumptions and recorded feedback without
inheriting execution grants or mathematical verdicts. Every newly produced
category is verified. The [case-study policy](agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research)
and [live owners](../ARCHITECTURE.md) define the actual interface. Earlier
pointed calibrations remain evidence at their original scopes, not the current
capability ceiling. Current execution state belongs in [Status](../../STATUS.md).

Apply the [implementation-quality rule](../../AGENTS.md#minimal-implementation-rule):
support research with clear, adaptable interfaces, not a code-reduction target.
Scientific frameworks and tools describe responsibilities, not mandatory
matching software layers. Do not require a common memory system or a separate
continuation demonstration before useful research or interface receiving.
