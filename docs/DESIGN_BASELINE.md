# Design Baseline Manifest

Baseline ID: `AUTOTQFT-DESIGN-0.1.0-draft.1`  
Status: review candidate; not yet a released scientific-computation baseline  
Prepared: 2026-07-15

## 1. Purpose

This manifest binds the documents that define autoTQFT before implementation.
It makes the design itself versioned and reviewable, so an implementation,
database record, benchmark result, or scientific claim can state which semantic
contract it followed.

The draft is ready for architectural and scientific review. It MUST NOT be
described as frozen until the review actions in Section 5 are complete and a
content-digest manifest has been published.

## 2. Baseline contents and authority

| Document ID | File | Role | Authority in this baseline |
|---|---|---|---|
| `CONST` | [PROJECT_CONSTITUTION.md](PROJECT_CONSTITUTION.md) | Mission, design philosophy, trust boundaries, execution principles | Normative |
| `CORE` | [CORE_MODEL.md](CORE_MODEL.md) | Canonical claim envelope, status vocabularies, artifact names, collections, initial profile graph | Normative within its declared scope |
| `TYPE` | [THEORY_AND_REALIZATION_CONTRACTS.md](THEORY_AND_REALIZATION_CONTRACTS.md) | Categorical/TQFT type boundary, initial exact profile contract, completion domains, topological data, realization targets | Normative |
| `CLAIMS` | [SCIENTIFIC_CLAIMS_AND_EVIDENCE.md](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md) | Exact proof/refutation semantics and numerical-evidence policy | Normative |
| `WRITE` | [WRITE_PROTOCOL_AND_INTEGRITY.md](WRITE_PROTOCOL_AND_INTEGRITY.md) | Atomic ingestion, concurrency, canonical bytes, publication, recovery, retention | Normative |
| `KB` | [KNOWLEDGE_BASE_AND_GOVERNANCE.md](KNOWLEDGE_BASE_AND_GOVERNANCE.md) | Identity, provenance, history, revalidation, curation, query and display governance | Normative |
| `ARCH` | [ARCHITECTURE.md](ARCHITECTURE.md) | Module boundaries, scientific dependency graph, workflows, and system invariants | Normative except explicitly illustrative diagrams and examples |
| `BENCH` | [BENCHMARK_STRATEGY.md](BENCHMARK_STRATEGY.md) | Conformance, regression, evaluation, negative, metamorphic, and numerical collections | Normative policy; initial membership is future work |
| `ROADMAP` | [ROADMAP.md](ROADMAP.md) | Capability order and vertical slices | Planning guidance, not scientific evidence |
| `RISKS` | [RISK_REGISTER.md](RISK_REGISTER.md) | Known failure modes and required containments | Living governance record |

This manifest assigns every member the baseline document version
`0.1.0-draft.1`; member files need not duplicate that mutable draft label. A
released baseline will bind the exact canonical bytes and
digest of each member; the baseline ID alone is not a substitute for that
digest manifest.

## 3. Precedence and conflict handling

The constitution has highest authority for project purpose and trust. The core
model owns canonical schemas and vocabulary; the theory/realization contract
owns scientific type boundaries and the initial physical contracts; the claims
policy owns epistemic meaning; the write protocol owns durability and integrity
guarantees. The knowledge-base and architecture documents apply those
contracts. Benchmark and roadmap convenience cannot weaken them.

Documents with disjoint scopes complement one another rather than forming a
simple total order. If two normative documents genuinely conflict:

1. the implementation MUST fail closed on the affected operation;
2. the conflict MUST be recorded as a design issue with the exact sections;
3. the owning documents MUST be revised together;
4. a new baseline version MUST be issued; and
5. impact analysis MUST identify implementations, claims, snapshots, and
   benchmarks requiring migration or re-evaluation.

An implementation MUST NOT resolve a semantic conflict silently in code.

## 4. What this baseline fixes—and what it does not

This baseline fixes the project-level contract:

- exact categorical and typed-TQFT construction or obstruction claims use
  replayable symbolic evidence and fixed generic checkers;
- proof, refutation, unresolved work, operational failure, applicability,
  evidence validity, and policy coverage are distinct;
- lattice realization is assessed through scoped numerical evidence, not
  promoted to exact proof;
- declarative Hamiltonian specifications are separated from compiled code and
  simulation output;
- LLMs may propose and explain but cannot issue authoritative scientific
  outcomes;
- artifacts and claims are immutable, while policy-derived views and work
  queues may evolve;
- proposal archives, test sets, benchmarks, catalog snapshots, and human
  interventions are versioned and auditable; and
- the durable product is a callable, queryable, human-readable knowledge base.

It deliberately does not choose a programming language, database, CAS,
numerical library, workflow engine, deployment platform, or user-interface
framework. Those are implementation decisions constrained by conformance to
this baseline.

## 5. Release gate for `0.1.0`

The first non-draft design baseline requires:

1. scientific review of the initial fusion-category, braided, modular, and
   fermionic/super-modular profile definitions;
2. schema review showing that every example conforms to `CORE`;
3. integrity review of canonical serialization, concurrent writes, historical
   cutoffs, backup, and recovery;
4. an initial versioned proposition/profile registry design;
5. named owners and acceptance tests for every open high-severity risk;
6. a machine-readable manifest containing document digests and the precedence
   graph; and
7. a recorded approval event. LLM authorship or review does not count as that
   scientific approval.

## 6. Change classes

- **Patch:** clarification that changes no schema, proposition, status meaning,
  profile membership, acceptance rule, or replay result.
- **Minor:** backward-compatible additions such as new artifact types,
  predicates, profiles, relation types, or optional fields.
- **Major:** incompatible reinterpretation, removal, changed quantifier or
  outcome meaning, changed canonical bytes, or a policy change that alters old
  results without an explicit migration path.

Every change records rationale, author/reviewer provenance, affected sections,
compatibility, migration, revalidation scope, benchmark impact, and risk
changes. Released baselines are immutable; corrections create successors.
