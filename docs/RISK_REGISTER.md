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
| Failure to find a witness is reported as a refutation | False no-go result | Distinct unresolved, refuted and operational-failure states | Open |
| A category is identified with an unspecified TQFT | Ill-typed scientific claim | Typed constructions record dimension, tangential structure, anomaly and premises | Open |
| A verifier or its production path is wrong | Systematic false results | Literature-backed positive/negative fixtures, independent replay and verifier release evidence | Open |
| Numerical lattice evidence is promoted to exact proof | Overstated physical conclusion | Separate Hamiltonian conformance, runs, analyses, uncertainty and exact claims | Open |
| Dynamic test or catalog membership changes evaluation meaning silently | Irreproducible comparison | Versioned collection snapshots and provenance-bound results | Open |
| Records, memory, prompts or model inputs are truncated for convenience | Decisions are made from hidden partial evidence | Preserve full sources; use reference-backed views, exhaustive chunking and explicit incomplete states | Open |
| Scientific records lose provenance or cannot migrate | Unreliable long-term database | Early identity/version/history boundaries; vertical-slice migration tests | Open |
| Credentials, personal paths or private endpoints enter Git or CI output | Privacy or security incident | Lightweight deterministic repository lint, safe diagnostics and history audit | Open; D0 control exists |
| A later deletion commit is mistaken for privacy remediation | Prohibited bytes remain reachable | Rewrite earliest affected commit and descendants; rescan replacement history | Open; policy defined |
| A push occurs without the declared full suite | Broken remote milestone | Clean-tree review plus all documented commands and matching CI | Open; current control exists |
| Recent operational incidents dominate the scientific architecture | Scope drift and unreadable design | Short high-level spine; operational details remain with their owner | Open; current control exists |
| Speculative machinery is built before a real workload tests it | High complexity with weak confidence | Small end-to-end scientific slices and explicit revisit conditions | Open |
| Simplification defers schema, provenance or migration foundations | Expensive integrity-breaking retrofit | Long-horizon invariant review alongside practice-driven implementation | Open |

Risks are not scientific verdicts. A risk closes only when the owning component
has evidence appropriate to the stated failure mode; rewriting prose alone does
not close it.
