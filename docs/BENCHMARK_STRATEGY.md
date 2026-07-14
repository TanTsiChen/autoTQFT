# Benchmark strategy

## Purpose

autoTQFT needs several scientifically different collections. A single folder
called `tests` cannot simultaneously serve correctness, regression, search
evaluation, novelty assessment, and numerical inference.

Every released collection snapshot is defined by an immutable,
content-addressed manifest. Where the collection policy permits manual addition,
removal, correction, or relabeling, the change creates a new snapshot. The
proposal archive is inclusion-only, and catalog membership is policy-derived;
neither is manually pruned. Old snapshots remain replayable.

## Collection classes

### Conformance suite

A small, independently curated suite that specifies the semantics of schemas,
exact checkers, Hamiltonian compilers, and numerical extractors. It includes
positive, negative, boundary, and metamorphic fixtures.

### Regression suite

Every confirmed implementation bug, convention error, parser ambiguity, or
scientific edge case contributes a minimal regression artifact. Regression
records are append-only except for explicit deprecation or supersession.

### Evaluation benchmark

A versioned suite used to compare proposal, synthesis, equivalence, and evidence
engines. Its scores are meaningful only together with the benchmark snapshot and
evaluation-policy version. Evaluation records should be separated from examples
used repeatedly during development where practical.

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

## Initial exact-conformance coverage

The first suite should be chosen for structural coverage, not name recognition.
Candidate fixtures include the following families, subject to exact convention
review before admission:

- `Vec` for the trivial boundary case;
- pointed categories based on `Z2` and `Z3`, including non-self-dual objects;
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
- theories sharing partial fingerprints such as rank or modular data;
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
lattice searches retain every attempted target, hypothesis set, candidate,
query, objective, policy version, exposure, selection/stopping rule, and held-out
split; challenge cases test that post-selection evidence is not rendered as
preregistered confirmation.

## Promotion and correction

A fixture enters a released collection only with:

- a stable identity and immutable artifact version;
- explicit theory and verification profiles;
- provenance and convention documentation;
- expected claims and refutations;
- independent review appropriate to its role.

Corrections create new records or versions. The previous fixture is retained as
deprecated or retracted, with affected historical runs discoverable.
