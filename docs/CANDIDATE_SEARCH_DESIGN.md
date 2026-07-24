# Candidate search design

**Audience:** scientific search designers, verifier authors and reviewers
**Status:** draft design hypothesis; no search engine had been selected at drafting —
technology selection since DECIDED 2026-07-20 (mechanical core; generative runtime
proposals rejected; see the superseding-framing note below)
**Purpose:** define the authority boundary and first experiments for candidate search

## Decision

Candidate search is a proposal activity. It may use exhaustive enumeration,
constructive algorithms, stochastic optimization, program evolution, LLMs or
human input, but none of these methods can issue a scientific verdict.

The [project principles](PROJECT_CONSTITUTION.md) own this authority boundary.
This note applies it to replaceable search experiments; it does not redefine
scientific claim or archive semantics.

The accepted candidate-search decisions are
[ADR 0002](decisions/0002-candidate-search.md); the propose/verify engine that
turns proposals into certified results — or into checkable non-existence
certificates — is [ADR 0006](decisions/0006-verification-engine.md).

> **Superseding framing.** The current controlling design for search is
> [ADR 0007](decisions/0007-discovery-engine.md) (search and verifier are one
> coupled system — the verifier's localized residue is the search's fitness) and
> [ADR 0008](decisions/0008-layered-search-tooling-assurance.md) (the **layered**
> search L0 enumerate fusion rings → L1 categorify → L2 braid → L3 invariant index,
> with three entry points; the tooling ladder; reproduce existing low-rank databases
> before novelty). The "two proposal lanes" below (direct enumeration vs.
> generator-program evolution) are an implementation choice *within L0*, not the
> top-level architecture. Read this note's specifics through ADR 0007/0008.
> Technology selection DECIDED 2026-07-20: mechanical core (canonical-form backtracking + proof-carrying construction library); LLM at the rule-evolution gate only; generative runtime proposals rejected — see `docs/design/ring-enumerator.md`.

*[Superseded by the 2026-07-20 technology decision (note above): the
generator-program lane and its controlled comparison are retired; the T0
nomenclature is historical; enumeration campaigns already run R1-R7.]*

The first search experiment will begin only after T0 and the first exact
fusion-rule/based-ring verifier slice work end to end. It will compare bounded
direct enumeration with a restricted generator-program lane while holding the
canonical input and exact verifier fixed.

The central boundaries are:

```text
search score != profile-scoped exact verdict
search success != coverage or completeness certificate
```

## What program-guided search can and cannot contribute

Enumerating isolated fusion tables is natural but blind to the structure a family
of candidates shares. Search can instead propose the ordering, gauge choices and
construction parameters that drive a fixed constructor and the exact verifier —
the parts that decide *what to try and in what order*, never whether an object is
consistent. What is proposed is the search strategy, not the category; the axioms
and coherence equations stay enforced by the fixed constructor and the released
verifier.

Three properties make this workable here, each in the project's own terms:

- **Checks run cheapest-exact-first, and each is a recorded result.** A proposal
  is checked against the based-ring profile (integer arithmetic), then the
  fusion-category profile (number-field pentagon and hexagon), then the
  formal-kernel layer — sensible use of an expensive verifier. Every check that
  runs is a durable scoped claim at its assurance level, so a candidate that
  passes based-ring and fails fusion-category holds two real results. The order
  follows the grading lanes, the project's epistemic ladder; search rides that
  ladder, it does not reduce it to a ranking.
- **The counterexample is the feedback.** A refuted proposal returns its
  localized counterexample — the failed equation and its nonzero residue — or its
  obstruction certificate to the proposer. This is a rich, exact signal to act on
  while the verdict stays binary; it guides the next proposal without softening
  the refutation. There is therefore no need, and no licence, to manufacture a
  soft “consistency score”.
- **Both outcomes are results; diversity spans them.** A decided candidate is a
  result whether consistent or refuted, so accepted, refuted and unresolved
  candidates all stay in the inclusion-only proposal archive with their verdict
  and exact evidence — here a failure is a theorem, not noise to discard. Results
  are keyed by exact invariants — rank, Frobenius–Perron dimension, Galois orbit,
  and for refutations the obstruction type — so search maps distinct consistent
  families and distinct failure modes. A refutation constrains later search only
  within its certified scope; steering away from merely similar candidates is a
  proposal heuristic, not a proven exclusion.

A concrete refutation is itself a valuable search output; a search that merely
found nothing is not. Establishing that a fusion ring has no categorification is a
global claim requiring the checked coverage certificate of the completion-problem
contract ([theory](THEORY_AND_REALIZATION_CONTRACTS.md) §5). The authority,
feedback and diversity choices here are recorded in ADR
[0002](decisions/0002-candidate-search.md).

## Roles and authority

### Candidate generator

A generator emits a typed proposal or a candidate witness. It may be an
enumerator, a constructive routine, a restricted generated program or another
proposal method. Its identity, inputs, search bounds and provenance are
recorded.

### Search scorer

A search scorer supplies feedback for prioritization, diversity or resource
allocation. It may consume profile-scoped exact predicate results produced by
an admitted checker, target properties, novelty features or heuristic
measurements. An underlying exact result retains its own evidence identity, but
the scorer's scalar or vector aggregation remains proposal metadata and cannot
replace a complete profile verdict.

The scorer must not be called a consistency verifier. Passing more partial
checks does not create a graded probability of mathematical consistency.

### Exact verifier

The versioned exact verifier alone produces profile-scoped proof, refutation or
unresolved outcomes. Search code cannot modify the verifier, canonicalizer,
predicate definitions, acceptance profile or reference expectations used to
judge its own proposals.

### Scientific archive and operational population

Every registered candidate enters the durable, append-only proposal archive
under the project's information policy. Relevant generation attempts and run
outcomes are retained as linked provenance or evidence. An active population,
island, queue or cache may select a changing subset for further search and may
be rebuilt or reset.

```text
active search population != durable append-only proposal archive
```

Invalid, refuted, unresolved, timed-out and unselected attempts remain useful
records. A behavioral cluster or common score does not establish mathematical
equivalence. Generation failure or timeout is an operational result, not a
refutation or evidence that no witness exists.

## Two proposal lanes

### Direct-object lane

An explicit enumerator produces canonical candidates within declared bounds,
such as rank, fusion multiplicity and label conventions. If its enumeration
logic is exact and complete for those bounds, it may later produce a separate
coverage certificate.

### Generator-program lane

*[Superseded by the 2026-07-20 technology decision (note above): the
generator-program lane is retired; enumeration campaigns already run R1-R7.]*

A restricted program produces candidate objects or witness ansatzes from typed
inputs. The evolved surface should be a declared, isolated and scientifically
meaningful proposal function; parser, canonicalizer, scorer, verifier and
policy remain fixed.

Each emitted object is verified independently. Passing a finite sample does not
prove that the generator is correct for every parameter value or that it
defines a valid infinite family. A family-level claim requires its own stated
quantifier and exact proof.

## First controlled experiment

*[Superseded by the 2026-07-20 technology decision (note above): the controlled
comparison between the lanes is retired with the generator-program lane; the T0
nomenclature is historical; enumeration campaigns already run R1-R7.]*

After T0 and the based-ring checker are available, run both lanes against the
same candidate schema, exact predicates and declared resource envelope.

Report the following where applicable:

- profile-scoped proved, refuted and unresolved outcomes;
- diversity after declared relabeling or equivalence handling;
- diversity of exact invariants and obstruction profiles;
- behavior on held-out ranks, multiplicities or mathematical families;
- sensitivity across repeated stochastic runs and model versions;
- interpretability of any discovered generator or construction pattern; and
- retained provenance and replayability of every reported result.

Best score alone is not an evaluation. Direct enumeration and heuristic search
also answer different coverage questions: only an independently checked
enumeration certificate can support completeness within declared bounds.

The public T0 corpus develops and challenges the exact verifier. It must not be
reused as the sole evidence that a repeatedly tuned generator generalizes.
Generator evaluation uses a separate versioned, family-aware split and exposure
record as described in [Benchmark strategy](BENCHMARK_STRATEGY.md).

## Generated-code boundary

*[Superseded by the 2026-07-20 technology decision (note above): generative
runtime proposals were rejected, so no generated-code lane will run; the boundary
below stands as the historical design position.]*

Generated code is outside the exact trusted computing base. Before this lane
executes arbitrary generated code, the project must define restricted inputs
and outputs, resource bounds, isolation and failure semantics. Prefer a small
declarative language or pure restricted function when it can express the
scientific proposal space.

A research implementation that illustrates a search method is not a trust
boundary: it typically omits the sandbox and isolation that running generated
code safely requires. Any generated-code lane must supply those before it runs.

## Deliberate non-decisions

This note does not select the concrete search harness:

- how a diverse population of candidates is organised and refreshed;
- the objective or aggregation used to prioritise proposals;
- the proposer's model, prompting, or degree of parallelism;
- the sandbox and isolation for any generated-code lane; or
- the stopping rule for a search campaign.

These are replaceable mechanisms, chosen only by experiments that preserve the
boundaries above. Cost and throughput may be recorded as telemetry but never
lower scientific adequacy.

## Revisit conditions

Review this design after the first controlled comparison, before executing
generated code beyond a restricted prototype, or when evidence shows that the
chosen representation, score or diversity signature biases the scientific
space. Promote a lesson into Project Continuity only after autoTQFT experience
establishes a reusable causal result and its boundary.
