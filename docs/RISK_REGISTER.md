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
| A main agent's selected action or narrative is treated as a successful state transition | Silent campaign drift or false closure | `main-agent-action@v1`; deterministic kernel rechecks exact state/capability/source/snapshot/item-accounting bindings before lease, then the original writer/coverage/postconditions; invalid control uses fresh FIFO without consuming a task attempt | Mitigated mechanically; ongoing adversarial regression |
| A permanent AI topology proposer is assumed from architecture rather than measured | Biased search, duplicated context and avoidable coordination without scientific gain | Factor proposal placement from representation; compare main-agent-direct, on-demand and specialized workers under one frozen verifier | Open; `T-AI-PROPOSE` |
| Floating-point agreement is used to establish an algebraic identity | Incorrect exact claim | Exact representations and replay; Lean 4 as the highest assurance target | Open |
| Failure to find a witness is reported as a refutation | False no-go result | Distinct unresolved, refuted and operational-failure states | Mitigated; mechanical control operative (ADR 0011 classifier verdicts; AGENTS.md invariant 4) |
| A category is identified with an unspecified TQFT | Ill-typed scientific claim | Typed constructions record dimension, tangential structure, anomaly and premises | Open |
| A verifier or its production path is wrong | Systematic false results | Literature-backed positive/negative fixtures, independent replay and verifier release evidence | Open |
| A mismatch with an external database is called a source error before the exact proposition, source interpretation and independent replay close | False accusation against an external source; corrupted calibration | `external-error-dossier@v2`, full source/normalization/entity audits, independent implementation replay and expert confirmation | Open; historical mismatch candidates are not grandfathered verdicts |
| A source pin depends on an absolute path or is recomputed to accommodate a new machine | Migrated contributors unknowingly validate a different external snapshot | Portable relative-name-plus-byte hashes; no host metadata; external artifacts env-located; migration is copy + non-mutating check, while changed bytes require a new version | Mitigated in `sources-manifest@v3`; cross-machine package replay remains an I.b obligation |
| One discovery coordinate is mistaken for a complete search of the other | Structured high-rank families or unbiased finite-window objects are silently missed | ADR 0019 keeps category-coordinate global-window completeness and symmetry-coordinate family-manifest completeness as separate quantified claims | Open |
| Construction symmetry, categorical symmetry and microscopic symmetry are conflated | Unjustified lattice-model or physical-symmetry claim | Typed construction lineage and realization seeds; Track-R applicability and evidence remain separate | Open |
| Opaque characterization or derived fields conflate intrinsic facts, refinement children, construction lineage and external labels | Wrong subject identity, external-source leakage into the blind product, or lost provenance | Typed subject split; source-derived tags migrate to annex; internal construction edges regenerated independently | Open; genesis blocker `T-KB-CHAR` |
| Numerical lattice evidence is promoted to exact proof | Overstated physical conclusion | Separate Hamiltonian conformance, runs, analyses, uncertainty and exact claims | Open |
| Dynamic test or catalog membership changes evaluation meaning silently | Irreproducible comparison | Versioned collection snapshots and provenance-bound results | Open |
| Records, memory, prompts or model inputs are truncated for convenience | Decisions are made from hidden partial evidence | Preserve full sources; use reference-backed views, exhaustive chunking and explicit incomplete states | Open |
| Scientific records lose provenance or cannot migrate | Unreliable long-term database | Early identity/version/history boundaries; vertical-slice migration tests | Open |
| Credentials, personal paths or private endpoints enter Git or CI output | Privacy or security incident | Lightweight deterministic repository lint, safe diagnostics and history audit | Open; control = the privacy scanner + pre-push scan (`scripts/privacy_scan.sh`) |
| A later deletion commit is mistaken for privacy remediation | Prohibited bytes remain reachable | Rewrite earliest affected commit and descendants; rescan replacement history | Open; policy defined |
| A claimed validation layer is skipped or a development-push pass is misread as release authority | Broken repository state or false scientific milestone/product claim | One mechanized development gate at every push entrance; explicit stronger scientific-milestone and production-activation propositions under ADR 0044; each pass carries a nonclaim for higher layers | Mitigated for development pushes; milestone and production enforcement remain open until their declared gates are complete |
| Unreleased candidate versions acquire accidental compatibility obligations | Scientific development and performance work is displaced by recursive registry/provenance remints that protect no released consumer | ADR 0044: no compatibility by default before release; focused claim-selected tests; full closure SHA only for the owning milestone/release; explicit migration/archive decision required to retain old readers | Mitigated by the 2026-08-15 second gate split; broader pre-release version consolidation remains incremental |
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
adversaries. The repository now has an append-only **operating task ledger** in
`tasks/`, while scientific prototype records retain the migratable pre-release
shape decided in [ADR 0003](decisions/0003-pre-ledger-persistence.md):
content-addressed artifacts, append-only trails and replay. Neither is the
future authoritative released-science ledger. The one-time genesis,
tamper-evident shared-writer chain and admission control remain deferred until
a first authoritative release or a shared/multi-writer threat model requires
them (storage architecture since decided in ADR 0014).
