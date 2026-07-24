# Risk register

**Audience:** project maintainers and component owners
**Status:** active living index
**Purpose:** expose cross-cutting failure modes and their current controls

This is a concise living index of known project risks. Detailed failure
fixtures belong with the component that can test them; future task and risk
state should be stored as structured records rather than an ever-growing prose
table.

| Risk | Consequence | Current control | Status |
|---|---|---|---|
| A proposer, LLM or candidate-specific program is treated as authority | False scientific acceptance | Separate proposal artifacts from released exact checkers and evidence | Open |
| Floating-point agreement is used to establish an algebraic identity | Incorrect exact claim | Exact representations and replay; Lean 4 as the highest assurance target | Open |
| Failure to find a witness is reported as a refutation | False no-go result | Distinct unresolved, refuted and operational-failure states | Mitigated; mechanical control operative (ADR 0011 classifier verdicts; AGENTS.md invariant 3) |
| A category is identified with an unspecified TQFT | Ill-typed scientific claim | Typed constructions record dimension, tangential structure, anomaly and premises | Open |
| A verifier or its production path is wrong | Systematic false results | Literature-backed positive/negative fixtures, independent replay and verifier release evidence | Open |
| Numerical lattice evidence is promoted to exact proof | Overstated physical conclusion | Separate Hamiltonian conformance, runs, analyses, uncertainty and exact claims | Open |
| Dynamic test or catalog membership changes evaluation meaning silently | Irreproducible comparison | Versioned collection snapshots and provenance-bound results | Open |
| Records, memory, prompts or model inputs are truncated for convenience | Decisions are made from hidden partial evidence | Preserve full sources; use reference-backed views, exhaustive chunking and explicit incomplete states | Open |
| Scientific records lose provenance or cannot migrate | Unreliable long-term database | Early identity/version/history boundaries; vertical-slice migration tests | Open |
| Credentials, personal paths or private endpoints enter Git or CI output | Privacy or security incident | Lightweight deterministic repository lint, safe diagnostics and history audit | Open; control = the privacy scanner + pre-push scan (`scripts/privacy_scan.sh`) |
| A later deletion commit is mistaken for privacy remediation | Prohibited bytes remain reachable | Rewrite earliest affected commit and descendants; rescan replacement history | Open; policy defined |
| A push occurs without the declared full suite | Broken remote milestone | The mechanized shared gate (`scripts/prepush_suites.sh`) at every entrance: native git pre-push hook + harness hook + ship verb, re-run by CI | Mitigated; mechanical control operative |
| Recent operational incidents dominate the scientific architecture | Scope drift and unreadable design | Short high-level spine; operational details remain with their owner | Open; current control exists |
| Speculative machinery is built before a real workload tests it | High complexity with weak confidence | Small end-to-end scientific slices and explicit revisit conditions | Open |
| Simplification defers schema, provenance or migration foundations | Expensive integrity-breaking retrofit | Long-horizon invariant review alongside practice-driven implementation | Open |

Risks are not scientific verdicts. A risk closes only when the owning component
has evidence appropriate to the stated failure mode; rewriting prose alone does
not close it.

## Threat model and deferred adversarial controls

The risks above are scientific and operational. Several drafted mechanisms —
the ledger-genesis bootstrap
([verifier trust](VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md) §9.1), Byzantine
tamper-evidence and privacy-receipt acyclicity
([write protocol](WRITE_PROTOCOL_AND_INTEGRITY.md) §2, §4), and benchmark
anti-cheating ([benchmark strategy](BENCHMARK_STRATEGY.md)) — instead address an
**adversarial** threat model the project has not yet stated. Until it is stated
and shown to apply, that depth is scope-tangential (ADR
[0001](decisions/0001-design-review.md) D7) and is retained as a design sketch,
not a current-milestone obligation.

The adversarial assumptions to make explicit before those controls are built out:

| Assumed adversary | Control it justifies | Activates when |
|---|---|---|
| A writer forging or reordering committed history | hash-linked tamper-evident ledger, writer attestation | a shared/multi-party ledger with untrusted writers exists |
| A self-improving generator gaming its own evaluator | protected holdout, anti-cheating gate, evaluator isolation | an automated generator is scored against a protected benchmark |
| Circular trust in the first release with no prior ledger | one-time genesis bootstrap | the first authoritative ledger is actually released |

Single-operator, pre-release scientific development does not exhibit these
adversaries. Accordingly the first based-ring slice uses a **migratable
pre-ledger store** rather than the full ledger and genesis path, as decided in
[ADR 0003](decisions/0003-pre-ledger-persistence.md): content-addressed
artifacts, an append-only record trail and replay are kept, while the one-time
genesis, tamper-evident hash-linking and admission control are deferred until a
shared/multi-writer ledger or a first authoritative release actually requires
them (storage architecture since decided in ADR 0014).
