# ADR 0001 — Design review: verification grading, project goal, and effort allocation

**Audience:** contributors deciding how to build and grade the knowledge base
**Status:** accepted (rationale record; normative content lives in the linked owners)
**Purpose:** record the decisions from the first whole-repository design review, with their rationale and revisit triggers

This is the project's first Architecture Decision Record and it establishes the
`docs/decisions/` log. An ADR records **why** a decision was made, what was
rejected, and what would reopen it. It does not restate normative content: the
owners linked below remain authoritative. Later ADRs are numbered in sequence and
never rewrite an accepted one; a reversal is a new ADR that supersedes.

## Context

At the time of review the repository was documentation-complete for milestone D0
(principles, overviews, an ~80-type core ontology, integrity/trust/benchmark
drafts) with no scientific code, no machine-readable schema and no Lean. A whole-
repository review examined whether the framework and documentation were adequate
for the project goal. The decisions below were reached through that review.

## Decisions

### D1 — Over-design means scope-tangential effort, not specification volume

Detailed specification is legitimate and wanted for a durable, provenance-first
knowledge base. The failure mode to avoid is disproportionate effort on small
corners unrelated to the current scope. Design precision should track
scope-centrality.
- **Rejected:** "invert the spec/code ratio", "freeze/trim the specs" — the wrong
  lens for a specification-first scientific system.
- **Revisit:** if a specification grows that serves no obligation of the current
  or next milestone (test with the [Project Continuity](../../PROJECT_CONTINUITY.md)
  "when a local mechanism grows" questions).

### D2 — "Verified" is lane-relative

An exact-algebraic (theory) proposition counts as verified only via a Lean
formal-kernel proof; a lattice-realization result counts as verified via a scoped
numerical evidence assessment. Each module's bar is set at the highest standard
achievable for its kind of proposition.
- **Rationale:** theory decides exact theorems (formalizable); lattice decides
  finite-size empirical inference (never a theorem). Forcing one standard on both
  is either impossible or dishonest.
- **Owner:** [PROJECT_CONSTITUTION.md](../PROJECT_CONSTITUTION.md) (principle),
  [CREDIBILITY_GRADING.md](../CREDIBILITY_GRADING.md) (mechanism).

### D3 — One unified `VERIFIED` label; the difference lives in a per-module assurance bar

The status vocabulary is uniform across modules; the theory/lattice difference is
carried by each module's versioned assurance bar, under two guardrails: (a) the
label is never authoritative without its bound `assurance_bar_id@version`; (b) the
outcome scheme is not unified (exact `PROVED` is unconditional; numerical is
scope-bound and defeasible).
- **Rejected:** two lane-tagged predicates (`THEORY_VERIFIED`,
  `LATTICE_NUMERICALLY_VERIFIED`) — vocabulary sprawl and a poorer fit to the
  derived-view architecture.
- **Rationale:** uniform vocabulary keeps queries/aggregation clean; the bar is
  exactly the existing `MethodAssuranceProfile` + a per-domain policy under the
  [CORE_MODEL.md](../CORE_MODEL.md) §7 derivation rule.
- **Revisit:** if a module appears whose bar is neither exact nor numerical and
  cannot be expressed as an assurance-profile binding.

### D4 — Credibility grading is faceted, not a scalar ladder

A grade is ⟨lane, rung, scope⟩. Dominance is defined only within a lane; across
lanes there is no total order. Most hard theory results will sit for years at the
exact-but-not-Lean middle (`EXACT_CERTIFIED`), which is first-class and citable.
- **Rejected:** a single ladder with Lean at the top and numerical evidence at the
  bottom — the same category error as identifying a category with a TQFT.
- **Owner:** [CREDIBILITY_GRADING.md](../CREDIBILITY_GRADING.md).

### D5 — LLMs never issue a verdict; irreducible judgment is a capped floor

The mechanical verification in both lanes is deterministic. The irreducible
non-deterministic spots are at the boundaries — formalization faithfulness
(theory) and model/hypothesis adequacy (lattice). These are resolved by human
review (LLM-assisted) or moved into versioned policy; where neither is possible
the result carries a judgment-lane grade that is capped below `VERIFIED`,
explicitly non-replayable, a lower bound on credibility, with LLM judgment graded
at or below human-expert judgment.
- **Owner:** [PROJECT_CONSTITUTION.md](../PROJECT_CONSTITUTION.md) ("Push judgment
  into versioned policy"), [CREDIBILITY_GRADING.md](../CREDIBILITY_GRADING.md) §4 L4, §7.

### D6 — The goal is autonomous production to the highest reachable grade

The framework produces the database autonomously; each result climbs to the
highest grade it can reach and records a blocker otherwise. Humans review rules
once (amortized per profile); the machine applies them per candidate. The database
ceiling equals the coverage of the released rule/checker library; the
rate-limiting resource is that library, not compute. A later released capability
auto-promotes the blocked backlog via dependency tracking.
- **Consequence:** two enterprises are planned separately — populate-to-ceiling
  (automated) and raise-the-ceiling (formal-methods R&D, human).
- **Owner:** [PROJECT_CONSTITUTION.md](../PROJECT_CONSTITUTION.md) (Mission),
  [ROADMAP.md](../ROADMAP.md) (sequencing, to be updated).

### D7 — Reallocate design depth by scope-centrality

The knowledge-base dependency, revalidation, invalidation and open-frontier
machinery is scope-central, because auto-climbing to the highest reachable grade
requires it. The ledger-genesis bootstrap, Byzantine tamper-evidence and
benchmark anti-cheating machinery are scope-tangential for the current phase and
should be demoted to "standard practice, decided at their milestone" stubs. The
under-specified scientific core — the fusion-category predicates and
effective-field construction, the `CompletionProblemSpec` gauge-orbit
coverage-proof methodology, and topological-data transformation laws — should
receive the reallocated depth.
- **Revisit:** the tangential corners are re-justified when their milestone (a
  released ledger; an adversarial multi-party or self-improving-generator regime)
  actually arrives. A threat model owned by [RISK_REGISTER.md](../RISK_REGISTER.md)
  should gate that.

### D8 — Handover must become agent-writable and versioned

Experience transfer is adequate for humans (Project Continuity, Status) but
mismatched to the autonomous-agent goal. Durable lessons should become a typed,
versioned, append-only knowledge-base record class (supersede, not delete),
alongside a rule-authorship-craft lane, a lightweight pre-ledger resumable
checkpoint, and a compact always-loaded agent brief of the non-negotiable
invariants.
- **Owner:** [PROJECT_CONTINUITY.md](../../PROJECT_CONTINUITY.md) and
  [CORE_MODEL.md](../CORE_MODEL.md) (record class), to be updated.

## Consequences

- New: [CREDIBILITY_GRADING.md](../CREDIBILITY_GRADING.md); four principles and the
  autonomy goal in the Constitution; this ADR log.
- Pending (subsequent increments): first machine-readable schemas (based ring,
  `ScientificClaim`, a registry stub); deepen the three scientific-core sections;
  demote the three tangential corners to stubs; add a threat model, glossary,
  repository-layout note, agent brief, lightweight checkpoint and north-star
  metric; reconcile Status/Roadmap with the goal and the first-slice persistence
  boundary.

## Revisit trigger for this ADR

Reopen when the first based-ring slice runs end to end and its real behavior
contradicts a decision above, or when a module, adversary or scale assumption
appears that these decisions did not anticipate.

## Implementation status

Append-only note; the decisions above are immutable. Landed on branch
`design/verification-grading-foundation` (unpushed): D2–D5 via
[credibility grading](../CREDIBILITY_GRADING.md) and the Constitution; the first
[machine-readable schemas](../../schema/README.md) (D6/reality-test); the D7
scientific-core deepening
([theory](../THEORY_AND_REALIZATION_CONTRACTS.md) §3.3, §5, §6) and the D7
threat-model deferral ([risk register](../RISK_REGISTER.md)); the D8
`Lesson` mechanism (D8's proposed agent brief was added then reverted as
redundant, per Occam); and the
status-persistence, metric and layout cleanup. Deferred with reason: `LICENSE`
(a user/legal choice), privacy-test fixtures for the untested rules, the
autonomous-scheduler design, and a full glossary/type-index.
