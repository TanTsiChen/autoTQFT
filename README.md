# autoTQFT

autoTQFT is an extensible scientific discovery system for topological quantum
field theories. Its long-term purpose is to build a continuously growing,
strictly auditable, machine-queryable, and human-readable knowledge base of
TQFT candidates, exact consistency and obstruction results, topological data,
and candidate lattice realizations.

## Project goals

The current project has two implementation goals:

1. Search for new categorical candidates, beginning with fusion rules and their
   possible categorifications and braidings; establish or refute exact profile
   claims; then apply registered constructions to obtain dimension- and
   tangential-structure-bearing TQFT candidates without conflating these types.
2. For a TQFT that satisfies a declared exact acceptance profile, attempt to
   produce and rank lattice-Hamiltonian candidates and assess their compatibility
   with the target using reproducible numerical evidence. An empty proposal
   result remains a scoped search outcome, not success by definition.

A later major version may propose real-material realizations. The current
design preserves the required symmetry, response, microscopic, and provenance
extension points, but does not implement material search.

## Scientific contract

- Exact mathematical claims require replayable exact certificates.
- Exact refutations and no-go results are first-class scientific outputs.
- Failure to find a witness is not a refutation.
- Numerical lattice results are evidence, not thermodynamic-limit proofs.
- Ambiguous, unsupported, invalidated-evidence, not-yet-re-evaluated, and
  unresolved states are represented explicitly and never collapsed into
  refutation.
- LLMs and other heuristics may propose, plan, critique, and explain, but do not
  have authority to create official scientific verdicts.
- Candidate-specific generated code is not part of a trusted verification path.
- Scientific records are immutable and provenance-bearing; current views are
  derived from versioned claims, policies, and collection snapshots.

## The product is a knowledge base, not a one-shot pipeline

Search engines, exact checkers, lattice constructors, numerical solvers,
analysis agents, and human curators all produce or consume typed artifacts.
The durable product is the scientific knowledge base that preserves their
claims, counterclaims, evidence, dependencies, and history.

At a high level:

```text
fusion-rule and categorical proposal/search
  -> exact witness synthesis
  -> exact categorical proof or refutation
  -> typed exact topological data and relations
  -> typed TQFT construction claim
  -> RealizationTargetSpec
  -> lattice-model proposals
  -> numerical runs and competing analyses
  -> evidence assessments
  -> queryable catalog and human-readable dossiers
```

This is an artifact graph rather than a single linear pipeline. A theory may
have multiple presentations, certificates, constructions, lattice proposals,
and conflicting or superseded claims.

## Design baseline

The project is currently in its design-baseline phase. The baseline documents
are indexed in [docs/README.md](docs/README.md):

- [Design baseline manifest](docs/DESIGN_BASELINE.md)
- [Project constitution](docs/PROJECT_CONSTITUTION.md)
- [Core scientific model](docs/CORE_MODEL.md)
- [Theory and realization contracts](docs/THEORY_AND_REALIZATION_CONTRACTS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Scientific claims and evidence](docs/SCIENTIFIC_CLAIMS_AND_EVIDENCE.md)
- [Knowledge base and governance](docs/KNOWLEDGE_BASE_AND_GOVERNANCE.md)
- [Write protocol and integrity](docs/WRITE_PROTOCOL_AND_INTEGRITY.md)
- [Benchmark strategy](docs/BENCHMARK_STRATEGY.md)
- [Roadmap](docs/ROADMAP.md)
- [Living risk register](docs/RISK_REGISTER.md)

No implementation technology is normative at this stage. Scientific semantics,
artifact identities, trust boundaries, and replay requirements are fixed before
storage engines, orchestration frameworks, or numerical libraries are selected.
