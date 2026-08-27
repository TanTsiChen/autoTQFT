# Benchmark strategy

**Audience:** scientific benchmark and test-set designers
**Status:** draft exploratory strategy; no collection has been released
**Purpose:** distinguish collection roles and questions future snapshots must answer

## Purpose

autoTQFT needs several scientifically different collections. A single folder
called `tests` cannot simultaneously serve correctness, regression, search
evaluation, novelty assessment, and numerical inference.

The current scientific validation benchmark is the complete native scientific
content of the selected AnyonWiki, Gannon--Hoehn--Yamauchi, and Kac record
union. It validates a source-blind product and does not provide proposal or
solver inputs. Search-method evaluation and protected holdouts advance in
parallel with this correctness benchmark; neither benchmark substitutes for
the other. Bounded search evaluation may begin once its own exact
local-validity/identity stage is connected, without waiting for terminal
external-benchmark closure. See
[ADR 0048](decisions/0048-search-mainline-and-proportionate-exact-validation.md).

Search-method evaluation uses the terminal numerator fixed by
[ADR 0051](decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md):
complete exact asserted category data, canonical exact verification, and exact
internal identity/equivalence. For the first braided pilots this means
complete `N/F/R`; partial fusion data, an ansatz, a family label, or a model
response is not a positive. Report proposal-generation resources separately
from exactification, verification, equivalence, and asynchronous external
comparison resources so a cheaper incomplete method cannot appear superior.
LLM share is measured rather than permanent, and fake or answer-aware model
fixtures never enter the real evaluation denominator.

Every released collection snapshot is defined by an immutable,
content-addressed manifest. Where the collection policy permits manual addition,
removal, correction, or relabeling, the change creates a new snapshot. The
proposal archive is inclusion-only, and catalog membership is policy-derived;
neither is manually pruned. Old manifests and decisions remain historically
reconstructable. If governed deletion makes required evidence unavailable, the
snapshot remains identifiable with a tombstone and impact state but is no
longer reported as fully replayable.

## Collection classes

### Conformance suite

A structurally focused, independently curated suite that specifies the semantics
of schemas, exact checkers, Hamiltonian compilers, and numerical extractors. It
includes positive, negative, boundary, and metamorphic fixtures. “Focused” means
that every fixture has an independent semantic purpose; it is not a cap chosen
to reduce compute, storage, or review cost.

### Regression suite

Every confirmed implementation bug, convention error, parser ambiguity, or
scientific edge case contributes a minimal regression artifact. Regression
records are append-only except for explicit deprecation or supersession.

### Evaluation benchmark

A versioned suite used to compare proposal, synthesis, equivalence, and evidence
engines. Its scores are meaningful only together with the benchmark snapshot and
evaluation-policy version. Evaluation records should be separated from examples
used repeatedly during development where practical.

### Public exact corpus and protected generator holdout

The public exact corpus is intentionally visible. It contains reviewed exact
presentations, positive and negative certificates, schema edge cases,
counterexamples, and metamorphic relations needed to specify and audit generic
checker semantics. Exposure to this corpus does not invalidate exact-verifier
conformance: the released checker must still replay every case through generic,
candidate-independent predicates.

Proposal, search, witness-synthesis, repair, and self-improvement systems need a
separate protected generator holdout. Its purpose is to test whether a proposer
generalizes to unseen candidates and mathematical families, not to hide the
meaning of exact consistency. Worker-visible context MUST omit gold witnesses,
gold obstructions, expected candidate identities, evaluator predicates,
acceptance payloads, and protected reference solutions. The holdout manifest,
access policy, exposure history, family partition, and evaluator-visible gold
artifacts are immutable, separately governed records.

A protected holdout case that becomes exposed is not silently reused as hidden
evidence. An exposure event creates a successor snapshot or repartition; prior
scores remain bound to the old snapshot. Holdout success supports only the
declared generator/evaluation proposition. It does not replace exact checking
of generated candidates.

### Proposal archive and work queue

The proposal archive is the permanent, append-only logical set of all proposed,
partially specified, unresolved, refuted, and profile-qualified candidates.
Membership does not imply correctness or novelty. A separate operational work
queue may select records needing action; it is a rebuildable view, not a
scientific collection.

### Profile-qualified and refuted catalog views

Materialized views derived from exact claims under a specified verification and
aggregation policy. They are not separately edited collections.

### Numerical evidence corpus

Raw runs, observable estimates, analysis specifications, competing analyses,
and evidence assessments for lattice-model claims. The corpus must include
ambiguous and misleading finite-size cases, not only clean fixed points.

## T0 initial reference test set

T0 is the first scientific asset milestone after the repository and governance
bootstrap. It is not a folder of examples generated by the implementation. It
is an independently curated, versioned reference set that constrains the first
schemas, exact domains, profile boundaries, checker predicates, and failure
semantics.
(Current correction, 2026-08-16: the project is building toward ROADMAP's
three-source external-union bar, but that validation has not yet been executed
to closure. T0 remains annex fixture design and cannot substitute for the
source-blind product plus record-level union comparison.)

T0 has three distinct membership roles:

1. the **reference inventory** contains reviewed well-known objects broad
   enough to challenge the ontology, including entries not yet executable;
2. the **executable-candidate/conformance subset** contains exact data and
   independently reviewed atomic oracle expectations representable by the
   candidate schema; only a post-release checker replay creates its released
   conformance successor; and
3. the **challenge/unsupported subset** contains deliberate boundary cases that
   must remain explicit rather than being simplified into the supported scope.

BENCH owns the following minimum typed payload family. Exact field layouts are
practice-driven P1 work, but every released schema preserves these semantic
links and separations:

| Payload | Minimum contract |
|---|---|
| `ReferenceSourceRecord` | Stable citation, edition/version, exact locator, assumptions, errata state, provenance, license, and archival source identity |
| `ConventionTranslation` | Source record, source and repository convention profiles, exact label/basis/gauge/orientation/normalization/field/embedding map, and derivation/check refs |
| `FixtureInput` | Exact object/type layer and input payload refs, source and translation refs, collection role, and declared applicability boundary |
| `OracleExpectation` | Fixture ref, proposition, subject scope, quantifier, prerequisites, applicability, expected outcome, and independent oracle/derivation refs |
| `FixtureDerivation` | Parent fixture, exact corruption or metamorphic transformation, intended predicate effect, preservation checks, and child fixture ref |
| `FixtureAssuranceReview` | Reviewed payloads, transcriber/deriver/reviewer and tool-independence graph, conflicts, checks performed, decision, and limitations |

A `CollectionManifest` references these immutable payloads and their roles; it
does not copy, infer, or silently regenerate gold. `FixtureInput` resolves its
source and convention translation. `FixtureDerivation` resolves both parent and
child. `FixtureAssuranceReview` exposes independence and common-mode tools.
Most importantly:

```text
OracleExpectation
!= ScientificClaim
!= observed checker result
```

An oracle expectation states what an independently curated fixture is expected
to establish or violate. Only a later run through an admitted checker can
produce observed evidence and a `ScientificClaim`.

An inventory entry does not become executable gold merely because its theory is
famous or a source calls the result standard. Every positive gold entry in the
initial executable-candidate subset MUST originate from well-established exact
primary literature or an equivalently authoritative standard source. A later
successor may admit a new exact derivation only with the same source-gold
independence and review requirements. Admission to the executable subset
requires:

- a stable bibliographic citation and source edition/version;
- a precise theorem, proposition, equation, table, appendix, or page locator;
- the source's assumptions and mathematical object type;
- exact coefficient field, embedding, basis, gauge, normalization, orientation,
  labeling, and duality conventions;
- a recorded, exact transformation from source conventions to repository
  conventions;
- atomic expected propositions, applicability, and outcomes rather than one
  undifferentiated expected `PASS`;
- an independent transcription review plus a semantically independent
  reconstruction from definitions, second source, or separate exact oracle;
- provenance, license, redistribution, and correction/erratum review; and
- an explicit circularity assessment identifying every tool that generated,
  transformed, or checked the fixture.

A citation is provenance, not a verifier certificate. Literature assertions
that have not been transcribed, convention-normalized, and replayed exactly may
remain in the reference inventory but cannot enter a strict machine-exact view.
An LLM may help discover sources or propose a transcription, but an LLM output,
the checker under test, or code generated specifically for one candidate cannot
be the sole source of gold data or the sole validation path.

Negative and metamorphic fixtures derived from a positive reference preserve a
derivation link to it. Each targeted corruption names the one predicate it is
intended to violate and records checks that unrelated prerequisites remain
valid. A synthetic negative is clearly labeled; it is not misrepresented as a
literature counterexample.

The first T0 snapshot is complete only when its required structural-coverage
matrix has been scientifically reviewed, every executable member satisfies the
source and convention rules above, positive/negative/incomplete/malformed/
unsupported roles are represented, and the immutable manifest separates broad
inventory membership from executable expectations. Additions, removals,
corrections, or role changes create successor snapshots; they never rewrite the
old collection.

### Initial exact-conformance coverage

The first suite should be chosen for structural coverage, not name recognition.
Candidate fixtures include the following families, subject to exact convention
review before admission:

- `Vec` for the trivial boundary case;
- pointed categories based on `Z2` and `Z3`, including non-self-dual objects;
- a reviewed noncommutative based ring such as the fusion rules of
  $\mathrm{Vec}_{S_3}$, demonstrating that `BasedRingProfile@v1` does not
  assume braiding or commutativity;
- toric-code and double-semion presentations with their construction inputs
  explicitly distinguished from their bulk TQFT outputs;
- semion and anti-semion for complex braiding and mirror behavior;
- Fibonacci and Yang-Lee for a shared fusion rule with different unitarity;
- Ising-type categories for non-Abelian algebraic data and braiding variants;
- `Rep(Z2)` and `sVec` for degenerate and fermionic local sectors;
- a category with genuine fusion multiplicity, such as a reviewed `Rep(A4)`
  fixture;
- a higher-rank non-Abelian double after the core representation is stable;
- a valid based ring with a known categorifiability obstruction;
- independently corrupted based-ring unit, associativity, dual-involution,
  dual-anti-multiplicativity, simple-unit-pairing, and
  Frobenius-reciprocity fixtures;
- deliberately corrupted fusion, `F`, `R`, pivotal, and embedding data.
- shape-correct but noninvertible associator blocks, invalid zig-zag data, and a
  non-simple-unit/multi-fusion input that the v1 fusion-category profile must
  reject or mark unsupported rather than accept permissively.
- exact forms whose simple-object decomposition changes under scalar extension,
  plus positive-characteristic and nonsplit inputs that the v1
  $\mathbb C$-linear profile must refuse rather than reinterpret;
- a partial presentation plus a valid witness that assembles into a new
  immutable presentation, and witnesses with wrong slots, fields, bases, or
  embeddings that assembly must reject before exact checking.

The suite must not silently assume multiplicity-free, self-dual, bosonic,
unitary, or modular input.

### Lean formal-kernel conformance coverage

The initial BasedRing formal slice applies the same source-bound positive and
targeted-negative fixtures to `Lean4FormalKernelProfile@v1`; it does not create
a self-authored formal gold set. The formal conformance matrix includes:

- a Lean declarative predicate, reflective decision procedure, and proved
  soundness/completeness theorem for every released applicable BasedRing
  obligation, plus a separately proved applicability classifier whose
  nonapplicable result is not a refutation;
- externally generated valid proof/certificate inputs that pass, alongside
  corrupted traces, missing obligations, and localized negative witnesses that
  fail or produce the exact scoped refutation;
- substitutions of canonical candidate bytes, decoded values, proposition,
  quantifier, mathematical profile, convention, and equation-coverage manifest;
- unfinished proofs, placeholder or domain-specific axioms, compiler/native
  trust shortcuts, unsafe/foreign truth paths, and disallowed dependency closure;
- trusted-statement substitution, stale or altered compiled proof artifacts,
  isolated-build violations, and disagreement among fresh/independent proof
  replay paths; and
- noninheritance checks proving that formal BasedRing membership does not label
  an unproved fusion category, braiding, TQFT construction, or derived datum as
  Lean-verified.

Expected mathematical outcomes remain independent `OracleExpectation`s. Lean
`MethodAssuranceEvidence` artifacts are observed evidence from the formal
method and cannot be used retroactively to author the expectations they are
evaluated against.

## Cross-type and construction coverage

The suite MUST test the boundary between categorical data, typed TQFTs, and
lattice targets:

- a fusion category $\mathcal C$ whose registered state-sum/string-net backend
  produces bulk $Z(\mathcal C)$, never an identity relation to $\mathcal C$;
- a modular categorical profile whose TQFT construction remains incomplete
  until dimension, tangential structure, and anomaly conventions are supplied;
- a constructed `TQFTPresentation` that passes and several near misses that fail
  distinct atomic predicates of `TypedTQFTConstructionProfile@v1`;
- a slightly degenerate ribbon category that does not receive a unitary
  super-modular or spin-TQFT label without the additional witnesses;
- the same anyon category with distinct orientation or invertible-phase data;
- a nonunitary target refused by an ordinary Hermitian gapped-equilibrium
  backend as `INAPPLICABLE`;
- a chiral/anomalous target presented to a backend whose declared construction
  class cannot realize it; and
- fermionic cases whose spectra and sectors depend on spin structure and parity.
- topological-data requests that are complete, merely fully accounted for, or
  contain required missing/unsupported items, to test coverage claims and
  lattice admission.

## Metamorphic coverage

For accepted fixtures, generate or curate relations that must preserve or
predictably transform scientific results:

- object relabeling;
- exact fusion-space gauge changes;
- basis changes in multiplicity spaces;
- mirror or reverse braiding;
- Deligne products and stacking;
- equivalent exact-number presentations;
- serialization and schema round trips;
- independent construction paths where available.

Raw `F` and `R` arrays are not expected to remain equal under these operations;
the relevant claims and invariants must.

For a unitary category, the suite MUST include both orthonormal and nonorthogonal
exact gauges. General basis changes transform the fusion-space Hermitian Gram
matrices with $F$ and $R$; only metric-preserving gauges may be required to keep
the raw arrays unitary in the Euclidean metric. Supplied-unitary-structure and
existential-unitarizability claims are tested separately.

## Negative and obstruction coverage

Negative fixtures must distinguish the quantified scope of a refutation:

- malformed input;
- a particular presentation violating an identity;
- failure of a target profile while a weaker structure remains valid;
- a global categorifiability or unitarity obstruction;
- an independently checkable unsatisfiability certificate;
- the same polynomial equations under different coefficient domains,
  saturation/inequality conditions, or incomplete gauge fixings, so an UNSAT
  result cannot escape its `CompletionProblemSpec`;
- an exhaustive negative result in a declared bounded search domain;
- a solver timeout or missing witness, which records `RESOURCE_LIMIT` or the
  applicable run status and produces no exact refutation claim.

## Numerical challenge coverage

Known exactly solvable Hamiltonians are useful for compiler and backend
conformance, but do not test the hard inference problem. The numerical corpus
should eventually include:

- near-critical and long-correlation-length data;
- topological versus symmetry-breaking quasi-degeneracy;
- metastable or sector-missing variational runs;
- finite-size sequences compatible with multiple extrapolations;
- theories sharing partial fingerprints such as rank or selected normalized
  modular-data entries under the same registered conventions;
- gauge-, phase-, and label-scrambled observables;
- orientation-reversed targets that are competitors unless the target policy
  explicitly quotients them;
- identical anyon data with distinct allowed chiral-central-charge lifts or
  invertible-phase stacking conventions;
- adaptive candidate searches where reusing optimization data for validation
  creates a controlled winner's-curse false positive;
- incomplete, conflicting, and out-of-distribution cases.

An evidence engine is evaluated on calibration, sensitivity reporting,
abstention, conflict detection, and next-computation proposals, not only forced
classification accuracy.

## Design and LLM-strategy experiments

The same versioned fixtures and realistic workloads SHOULD compare competing
draft schemas, exact representations, certificate decompositions, backends,
storage strategies, and LLM proposal/orchestration policies before one is
adopted as current design. For theory search, deterministic L0 and
symmetry-manifest machinery own completeness, while AI proposal remains an
untrusted experiment. The evaluation must factor proposal placement (main
agent, on-demand worker, specialized subagent) from representation (direct
data, structured ansatz, restricted constructor); see
`docs/design/agentic-theory-control-and-proposal-experiments.md`. Evaluation
covers scientific correctness, refusal and failure semantics, coverage,
valid-candidate and obstruction yield, diversity, migration, replay, privacy,
replaceability, and long-term extension behavior. Fastest or cheapest is not
automatically best.

LLM evaluations retain every privacy-admitted attempt, continuation, critique,
selected and rejected output, context-coverage state, and downstream verifier
result required by their declared evaluation. They
include truncation, missing-context, schema-failure, prompt-injection,
correlated-error, privacy, and benchmark-contamination challenges. Token use,
latency, and cost may be recorded as telemetry but MUST NOT define scientific
adequacy or be optimized by silently reducing a declared task. Model consensus
is not a verification score.

## Evaluation identity and protected acceptance surface

Every consequential evaluation uses the shared `EvaluationIdentity` and
`AcceptanceRecord` envelopes from [CORE_MODEL.md](CORE_MODEL.md). The benchmark
owner defines a versioned immutable
`GeneratorEvaluationAcceptanceExtension@v1`, referenced from the canonical
record's `purpose_extension_refs`. It requires:

```text
system_under_test_digest
real_entry_point_and_runtime_release
benchmark_snapshot_digest
family_partition_or_holdout_split
evaluator_artifact_digest
evaluation_policy_version
required_effects_contract_version
raw_evidence_manifest_digest
derived_projection_digest
anti_cheating_result_ref
execution_environment_identity
```

These fields are the benchmark-owned extension payload; they do not redefine
the shared envelope. Mutable aliases such as `latest`, a branch name, or a
display label are insufficient. The result applies only to the bound candidate,
entry path, evaluator, snapshot, and policy. A missing or mismatched
load-bearing identity makes the attempt `INCOMPLETE` or rejected rather than
producing a lower-confidence pass.

The evaluator, gold artifacts, acceptance predicates, protected holdout, and
anti-cheating policy are evaluator-owned surfaces. A proposer or candidate
patch MUST NOT modify or read protected portions of its own oracle. Authorized
evaluator repair is a separate reviewed operation that creates a new evaluator
identity and requires re-execution; it cannot retroactively turn an old failure
into a pass.

Anti-cheating is a required gate with explicit outcomes. The immutable
acceptance attempt requires a literal `PASS` bound to its evaluator, evidence,
and ledger cutoff. Missing, not-run, stale-at-attempt, partial, unknown, failed,
or errored anti-cheating evidence blocks that attempt. Live promotion also
requires the historical `PASS` to remain eligible under evidence-validity,
exposure, release-state, and selected-policy records at the live query cutoff.
Implementations MUST NOT use truthiness, absence of detected violations, or
successful completion of an unrelated test as a substitute.

## Necessary scientific effects, not one fixed trajectory

Benchmarks SHOULD specify externally checkable necessary effects rather than one
incidental sequence of tool calls. For an authoritative exact result, necessary
effects include invocation of an admitted checker through the real entry path,
a replayable certificate, claim--run--evidence closure, and durable raw
artifacts. For an evidence workflow they include the required raw run,
extractor, analysis, and assessment identities. These effects are mandatory;
their implementation route may vary.

An evaluator MUST allow semantically valid alternative decompositions, retries,
parallelism, batching, and tool order unless the order is itself part of the
scientific contract. It MUST NOT reward benchmark-specific aliases, expected
answer tables, fixture titles, fixed call counts, or byte-pinned trajectories.
Trajectory traces remain useful diagnostic evidence, but are not the acceptance
oracle by themselves.

Generalization evaluation includes family holdout, not only held-out mutations
of familiar fixtures. Partitions SHOULD withhold coherent mathematical or
physical families, convention regimes, multiplicity structures, exact-number
domains, and failure classes where feasible. Results report both within-family
and held-out-family behavior; aggregate success cannot hide a failed required
family.

## Raw evidence, projections, and fail-closed completeness

Raw evidence and derived projections have different roles. Immutable raw
artifacts include checker transcripts and certificates, search attempts,
compiled inputs, numerical runs, tool traces admitted by policy, and per-case
evaluator results. Scores, summaries, dashboards, catalog rows, and reports are
derived projections. A projection MUST bind its raw-evidence manifest and be
rebuildable; it cannot replace, repair, or become the sole copy of that
evidence.

The evaluator maintains an evidence-completeness matrix for every required
case, family, gate, and artifact. Only an explicit identity-bound `PASS` in the
immutable acceptance attempt, still eligible at the selected live cutoff, may
satisfy a promotion condition. Missing
raw data, skipped cases, empty result sets, partial provider success, stale
caches, unsupported operations, cancelled runs, parse failures, and execution
errors remain distinct diagnostic states and fail closed for promotion. They do
not become scientific failures unless the relevant proposition has exact
refutation evidence.

Evaluation MUST include adversarial projection cases: a plausible score backed
by the wrong run, a complete-looking report with one missing family, a cached
pass from a different candidate, and a summary whose raw artifact is corrupt or
absent. Each must be rejected.

## Restart and end-to-end evaluation

Unit tests of checker, evaluator, and storage components are necessary but not
sufficient. Promotion suites invoke the public or production-equivalent entry
path and confirm that it actually reaches the admitted checker/evaluator and
persists the required evidence. A mocked helper that is not on the real path
cannot establish this property.

At least one acceptance run is a cold-start run in a fresh process with empty
disposable caches. Restart cases cover queued, partial, completed, superseded,
and invalidated work. Reconstructed state must come from immutable artifacts,
the append-only ledger, concrete policy/profile versions, and the declared
cutoff; stale in-memory state or mutable aliases cannot determine the verdict.

## Independence and circularity

A component should not generate both a golden target and the only check of that
target. Where feasible, use independent sources, representations, or backends.
Examples include a special-purpose quantum-double constructor against a generic
construction, exact small-system matrices against compiled sparse operators, or
categorical data against an independently derived presentation.

Storage conformance MUST include adversarial writes that attach a claim to an
unrelated completed run/certificate, pair a topological-data digest with the
wrong producing run, or reuse a compiler-conformance claim for a different
compiled Hamiltonian or geometry. Strict machine-exact views MUST also reject a
policy that attempts to admit unreplayed human or literature assertions.

Search systems must not use a public evaluation benchmark repeatedly and then
claim the same benchmark as evidence of open-world discovery ability. Adaptive
lattice searches retain every privacy-admitted attempted target, hypothesis
set, candidate, query, objective, policy version, exposure, selection/stopping
rule, and held-out split required by their declared evaluation; challenge cases
test that post-selection evidence is not rendered as preregistered confirmation.
If governed deletion removes required history, the affected coverage or
confirmatory claim loses live eligibility rather than being reconstructed from
a winner-only projection.

The exact-verifier corpus and generator holdout therefore have deliberately
different visibility. Public exact fixtures may guide checker development,
while generator promotion must additionally pass the protected, family-aware
holdout and then send every generated object through the unchanged exact
checker. Neither surface may be used to weaken or edit the other.

## Promotion and correction

A fixture enters a released collection only with:

- a stable identity and immutable artifact version;
- explicit scientific-type bindings and mathematical `VerificationProfile`
  bindings and, when applicable, separately typed method-assurance profile
  bindings;
- provenance and convention documentation;
- independently curated atomic `OracleExpectation`s for positive/negative
  outcomes and applicability, never pre-existing `ScientificClaim`s; and
- the required transcription and semantically independent assurance reviews
  appropriate to its role. Actual proof or refutation claims arise only from a
  later admitted checker run.

A system or candidate is promoted only when its `AcceptanceRecord` is complete
for the bound attempt and remains eligible at the promotion cutoff,
all required family and global gates explicitly pass, anti-cheating explicitly
passes, privacy-admitted raw evidence is retained and internally consistent, and the evaluated
candidate/evaluator/snapshot identities match the proposed promotion. A score
or framework-level test count without this closure is diagnostic only.

Corrections create new records or versions. The previous fixture is retained as
deprecated or retracted, with affected historical runs discoverable.
