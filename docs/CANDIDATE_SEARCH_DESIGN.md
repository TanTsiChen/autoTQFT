# Candidate search design

**Audience:** scientific search designers, verifier authors and reviewers
**Status:** draft design hypothesis; no search engine has been selected
**Purpose:** define the authority boundary and first experiments for candidate search

## Decision

Candidate search is a proposal activity. It may use exhaustive enumeration,
constructive algorithms, stochastic optimization, program evolution, LLMs or
human input, but none of these methods can issue a scientific verdict.

The [project principles](PROJECT_CONSTITUTION.md) own this authority boundary.
This note applies it to replaceable search experiments; it does not redefine
scientific claim or archive semantics.

The first search experiment will begin only after T0 and the first exact
fusion-rule/based-ring verifier slice work end to end. It will compare bounded
direct enumeration with a restricted generator-program lane while holding the
canonical input and exact verifier fixed.

The central boundaries are:

```text
search score != profile-scoped exact verdict
search success != coverage or completeness certificate
```

## Why test program search

Searching directly over isolated fusion tables is natural, but it may hide the
structure shared by a family of candidates. A short program can instead encode
a construction, priority rule or ansatz that generates many canonical
candidates. Such a program may be easier for a human to inspect and may reveal
symmetries worth formulating mathematically.

FunSearch demonstrated this pattern by evolving a critical function inside a
human-written program skeleton, evaluating its outputs and maintaining diverse
operational populations. Its reported mathematical value came partly from
searching for interpretable programs that generate constructions, rather than
only returning a long object instance. See the
[Nature paper](https://www.nature.com/articles/s41586-023-06924-6) and the
[official illustrative implementation](https://github.com/google-deepmind/funsearch).

This is motivation for an autoTQFT experiment, not evidence that the same
method will work for fusion categories or TQFTs.

FunSearch reports its best fit when evaluation is efficient, feedback is rich
rather than merely binary, and the evolvable logic can be isolated in a
skeleton. TQFT consistency does not automatically have those properties. We
must not manufacture a soft “consistency score” merely to fit the method.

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

A restricted program produces candidate objects or witness ansatzes from typed
inputs. The evolved surface should be a declared, isolated and scientifically
meaningful proposal function; parser, canonicalizer, scorer, verifier and
policy remain fixed.

Each emitted object is verified independently. Passing a finite sample does not
prove that the generator is correct for every parameter value or that it
defines a valid infinite family. A family-level claim requires its own stated
quantifier and exact proof.

## First controlled experiment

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

Generated code is outside the exact trusted computing base. Before this lane
executes arbitrary generated code, the project must define restricted inputs
and outputs, resource bounds, isolation and failure semantics. Prefer a small
declarative language or pure restricted function when it can express the
scientific proposal space.

The public FunSearch repository explicitly omits the untrusted-code sandbox and
distributed infrastructure used internally. Its example pipeline therefore
cannot be treated as a ready trust boundary for this project.

## Deliberate non-decisions

This note does not select:

- an island count, reset schedule or clustering formula;
- a scalar objective or aggregation rule;
- a prompt exemplar count or model provider;
- a distributed worker topology;
- a sandbox implementation; or
- a stopping rule for future scientific search campaigns.

Those mechanisms remain replaceable hypotheses. They will be selected only by
experiments that preserve the boundaries above. Cost and throughput may be
recorded as telemetry but do not lower scientific adequacy.

## Revisit conditions

Review this design after the first controlled comparison, before executing
generated code beyond a restricted prototype, or when evidence shows that the
chosen representation, score or diversity signature biases the scientific
space. Promote a lesson into Project Continuity only after autoTQFT experience
establishes a reusable causal result and its boundary.
