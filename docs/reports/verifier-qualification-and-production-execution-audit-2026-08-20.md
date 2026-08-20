# Verifier qualification and production execution audit — 2026-08-20

**Status:** science-first pre-decision audit for
[ADR 0046](../decisions/0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md)

## Question

Must every production candidate be evaluated by two different verifier
implementations, or can a scientifically qualified canonical verifier run once
per candidate without weakening correctness, accuracy, completeness, or rigor?

## Scientific decomposition

The repository contains four distinct propositions that prior prose sometimes
grouped under “independent replay”:

1. **proposal independence:** the component choosing unknown coordinates does
   not decide whether its own candidate is valid;
2. **implementation qualification:** a verifier implementation is tested
   against its specification, adversarial inputs, and where required a second
   implementation or formal/certificate checker;
3. **artifact replay:** persisted bytes and execution closure are rerun in a
   fresh process to establish provenance or lifecycle integrity; and
4. **claim-specific independent evidence:** the selected scientific profile
   requires independent proof paths for this result.

Only the first is universally necessary for every proposed category. The
second is necessary before an implementation becomes canonical for a domain.
The third is required by persistence and release claims, not by every in-memory
predicate evaluation. The fourth is mandatory exactly where its claim profile
says so.

The mathematical validity predicate is unchanged by this distinction. A
canonical verifier must still check every fusion, rigidity, pentagon, hexagon,
balancing, unitarity, or other equation required by the candidate's declared
profile. Completeness and category equivalence remain separate, potentially
heavy propositions and cannot be inferred from one valid object.

## Alternatives audited

### A. Always run two verifier implementations in production

This offers continuing differential evidence and may catch implementation
drift. It is appropriate while a new checker or domain is under qualification
and wherever a claim-specific policy requires it.

It is not a universal correctness proof. Shared parsing, canonicalization,
equation enumeration, exact arithmetic, fixtures, or conventions can create
common-mode defects. It also doubles or multiplies expensive algebra on every
candidate, which directly reduces the number of source-blind candidates the
scientific programme can investigate.

**Verdict:** retain as qualification and claim-selected evidence; reject as a
blanket permanent production topology.

### B. Designate one implementation canonical without qualification

This maximizes throughput but merely relocates trust. A missing equation,
wrong convention, parser defect, or unsupported-domain fallthrough could issue
scientific verdicts without a mechanism that would expose it.

**Verdict:** reject.

### C. Qualify one exact canonical verifier, then run it once per candidate

The verifier is activated only for a versioned semantic domain after complete
predicate-generation checks, targeted counterexamples, mutation and
metamorphic tests, operational-failure controls, and the independent or formal
evidence required by its assurance profile. Production binds every result to
that exact implementation and domain. Changes trigger dependency-scoped
requalification.

**Verdict:** accept. This preserves the solver/verifier trust boundary and the
complete mathematical predicate while removing development differentials from
the default hot path.

## Correctness audit

The accepted design satisfies the four science-first criteria:

- **Correctness:** the untrusted proposer never supplies the verdict; the
  activated exact verifier checks the complete closed proposition.
- **Accuracy:** exact coefficient and convention contracts are unchanged;
  qualification binds parsers, canonicalizers, arithmetic, runtime, and
  transitive verdict-changing components.
- **Completeness:** every required predicate instance for one candidate is
  generated and checked. Finite-window enumeration, solution-family coverage,
  global quotienting, equivalence, novelty, and external-union coverage remain
  separately quantified certifier claims.
- **Rigor:** achieved assurance is explicit. A differential is not called a
  proof of an open algorithm; a fresh same-implementation replay is not called
  independent; unsupported inputs and resource failures remain non-verdicts.

The policy would become scientifically unsound if “qualified” were only a
label, if the domain could expand without requalification, if sampling were
used to claim a complete finite differential, or if one verifier receipt were
used to bypass a set/equivalence certificate. ADR 0046 prohibits all four.

## Current repository evidence and gaps

ADR 0039 already separates solver, single-object verifier, set/equivalence
certifier, state/assembly, and writer. It also states that rerunning the same
implementation is not independent evidence and places C6 at “the independent
implementation required by the actual assurance gate.” Those parts support
the accepted design.

The verifier-trust policy already uses achieved assurance levels and requires
differential implementations only for critical paths where the selected
profile requires them. The architecture likewise states that higher-risk paths
add independent or formal evidence. These are compatible with a qualified
canonical hot path.

Several active summaries are broader than those owners:

- `AGENTS.md` and `CONTRIBUTING.md` can be read as forbidding removal of any
  independent replay from any optimized production path;
- the current duplication/performance audit classifies independent scientific
  implementations as a uniform “preserve” category without distinguishing
  qualification from per-candidate execution; and
- historical focused routes sometimes retain predecessor and successor
  implementations in the same execution after the differential question has
  already been answered.

These surfaces require a successor clarification. Historical ADR bodies and
measured evidence remain unchanged. Unreleased predecessors should not be kept
alive solely to make an ordinary development gate replay old behavior.

## Claim matrix

| Claim or operation | Per-candidate canonical verifier | Development/release qualification | Additional independent result evidence |
|---|---|---|---|
| local exact category validity | complete and mandatory | mandatory before activation and after affected change | only when its assurance profile explicitly requires it |
| exact category identity/equivalence | complete exact pair checker/certificate | separately qualified | as declared by the identity/equivalence profile |
| finite census, emptiness, global quotient | separate complete set certifier | complete declared-domain qualification | cannot be replaced by duplicate one-object verification |
| persisted candidate receipt | canonical verifier result bound exactly | qualified implementation identity | fresh replay as required by lifecycle; fresh does not imply independent |
| external answer-key instrument qualification | full finite supported domain | primary/independent and adversarial evidence may remain mandatory until gate closure | does not grant product or source correctness |
| external-error or released exact-negative claim | canonical theorem/certificate checker | mandatory | retain current independent replay and human-review rules |
| release/genesis activation | complete selected release proposition | milestone-specific qualification | retain current fresh/independent obligations pending separate audit |

## Performance and architecture consequence

The project seeks unknown categories after the external scientific benchmark
qualifies the instrument. Search throughput is therefore scientifically
relevant: unnecessary duplicate exact algebra reduces candidate coverage and
delays the mission. Removing duplicate verifier execution is an optimization
only when the exact predicate, domain, and claim-required evidence are
unchanged.

Safe reuse includes one process for an ordered stream of complete independent
requests, one validation of immutable exact data under its full content
identity, and one preparation of a complete mapping fibre reused for every
datum on the same subject pair. Unsafe reuse includes partial-key caches,
heuristic mapping subsets, dropped equation instances, stale qualification,
or treating one implementation's repeated execution as independent evidence.

Runtime and memory observations guide engineering but never select the theorem.
The 8 GiB theory profile remains a soft pressure test, not a product boundary.

### Consequence for the next discovery workflow

The accepted topology changes the unit of repeated work. Verifier
qualification is a version/domain campaign; candidate validation is the hot
loop; promotion is a sparse downstream event. The intended source-blind flow
is therefore:

```text
untrusted proposal batch
  -> cheap exact necessary checks
  -> one qualified canonical full local-validity verifier
  -> exact identity/equivalence and novelty only for survivors
  -> claim-selected fresh/independent/formal promotion evidence
  -> candidate archive/admission
```

The arrows are scientific boundaries, not permission to discard results:
every materialized normal-return proposal is accounted for, every executed
exact result is retained at its own scope, and only an exact counterexample may
stop dependent predicates for the same candidate. Development differentials
qualify the canonical verifier and return after affected changes; they do not
occupy the ordinary candidate loop. This is the performance prerequisite for
meaningful LLM-, constructive-, or enumerator-assisted discovery: speeding the
proposer alone cannot help if parsing, kernel startup, complete fibres, or the
same local-validity theorem are recomputed several times per candidate.

Building and profiling this blind vertical may proceed while the remaining
external answer-key comparison closes. A novel result cannot be promoted, and
Stage I cannot activate, until the applicable external benchmark and its own
identity/novelty/assurance profile close. Parallel implementation is not a
relaxation of either gate.

## Required documentation propagation

The accepted correction must be propagated to:

- project invariants and contributor guidance;
- architecture and verifier-trust terminology;
- solver/verifier and ring-pipeline execution descriptions;
- the current duplication/performance audit and ROADMAP remaining order;
- task/checkpoint state; and
- any current document that says two verifier implementations are universally
  required in the production hot path.

The propagation must preserve claim-specific stricter rules and explicitly
distinguish them from the new default. A repository-wide link, privacy,
generated-surface, stale-phrase, and documentation-consistency audit closes the
checkpoint before push.
