# Project status

**Audience:** current scientific and engineering contributors
**Status:** active dynamic coordination view
**Purpose:** show what is complete, what is active, what comes next and what is blocked

This is the repository's single human-maintained owner for current project
coordination. It summarizes design direction only to orient execution and links
to the documents that own the underlying principles, capability order and
scientific meaning. It creates no scientific verdict.

There is no separate `TODO.md`. Until a structured task ledger exists, accepted
current work and its order live here. Git versions each state of this file; a
future ledger will become canonical and generate this view.

## At a glance

| Field | Current state |
|---|---|
| Current stage | **P1 (Bar 1) — v1 verifier exact-complete, 4 of 5 items done** ([ADR 0009](docs/decisions/0009-verifier-scope-and-phased-roadmap.md)). The verifier makes all **four certified decisions** — R2 consistency (based-ring → pentagon → hexagon → modular/UMTC), R3 identity, R4 completeness, R5 characterization — exact + E-graded + certificate + blocker, all inside the one complete-and-verify engine. **L5 unitarity is VERIFIED, not assumed**; **R5 is built** (Tier A+B+C); Singular now supports **number-field (algebraic-coefficient) ideals**, so radical-coefficient counts reach E3. Object is a typed profile family (UMTC+c = v1). Still owed: R4 stratification (the one remaining P1 item — a latent gap, no fixture triggers it), then P2 (E3 + reach: multiplicity N>1, discover past the Gröbner frontier), P3 (E4/Lean above based-ring), the L3 lattice lane, formal T0 scope + sourced curation |
| Active scientific task | Finish **P1 item (d): R4 completeness stratification** — the last exact-complete gap, latent (no tested fixture triggers it yet). Then P2 reach: **layered generative search** (L0 enumerate fusion rings → L1 built → L2 braid → L3 index) to **reproduce existing low-rank databases** (AnyonWiki / Gannon–Höhn as regression oracles) before novelty, plus multiplicity (N>1); then P3 the E4/Lean climb |
| Last completed milestone | On `main`: **L5 unitarity verified** in `verify_modular.py` (gauge-invariant pseudo-unitarity via the F-bubble product + |R| = 1 monodromy — PROVED now means a *verified* unitary MTC); **R5 characterization** (`characterize.py`, Tier A invariants + B type-flags + C relations — Deligne primality/Galois-orbit/named-family+NOVEL); **Singular number-field support** (`singular_backend.py` Q(a)/minpoly ring) lifting radical-coefficient hexagons to E3; the **acceptance manifest** (`run_manifest.py`, 26/26 fixture cases). Preceded by the discovery-engine core: R3 identity (`identity.py`), R4 completeness (`completeness.py` pentagon + `braid_completeness.py` hexagon) with Singular `vdim_radical` E3 distinct-counting, exact number-field arithmetic (`numberfield.py`) |
| Released scientific capability | None; the slice is a prototype, not release-graded (no authoritative-source curation or independent review yet) |
| Blockers | None active. One **latent** exact gap: R4 count stratification (P1 item d) — the honest `count_certified` flag already reports E2/UNRESOLVED rather than over-claiming, so it is not blocking any current entry; and a number-field ideal Singular cannot handle degrades that count to E2 + a first-class blocker (recorded, not silent) |

## Completed work

### D0 repository foundation

D0 established the project and repository floor:

- the project principles, scientific and system overviews, capability roadmap
  and Project Continuity mechanism;
- a documentation hierarchy with explicit audiences, status and purpose;
- a lightweight deterministic privacy lint, focused synthetic test and short CI
  workflow;
- commit, push, privacy-remediation and documentation policies; and
- a private remote with successful repository-check CI for the milestone.

Evidence: commits `b061b0b` and `212ec71`, the versioned scripts and workflow,
and the corresponding remote repository-check results. D0 produced engineering
evidence only; it released no TQFT verifier, reference set or scientific claim.

### Post-D0 design review

The project reviewed program-evolution search as a later proposal method,
defined its separation from exact verdicts and completeness certificates, and
audited the repository-wide documentation structure. The result is the
[candidate-search design](docs/CANDIDATE_SEARCH_DESIGN.md) and clearer document
authority routing.

Evidence: commit `014f255`. The search design remains a hypothesis to test only
after T0 and the first exact verifier slice.

### Based-ring prototype vertical slice

A thin end-to-end scientific slice now exists, built as a user-directed tracer
bullet ahead of the formal `TASK-0001`/`TASK-0002` scoping:

- an exact `BasedRingProfile@v1` engine (`prototype/verify_based_ring.py`)
  returning PROVED / DISPROVED / INPUT_INVALID / INPUT_INCOMPLETE with a
  localized counterexample, at `EXACT_CERTIFIED`;
- a Lean 4 counterpart (`prototype/lean/BasedRing.lean`) certifying the same
  axioms in the kernel (`decide` / `native_decide`), which raises a presentation
  to `VERIFIED` for the theory lane; reproducible `lake` target, toolchain pinned;
- an 11-example test set (7 positive, 2 refutation, 2 input-failure) spanning the
  physics-chosen cases, each with the expected outcome and replayable;
- a pre-ledger content-addressed store, append-only records and replay
  (`prototype/store.py`, per [ADR 0003](docs/decisions/0003-pre-ledger-persistence.md)),
  with one query/dossier.

Evidence: commits `35e4a21`, `78bb39b`, `ff78f90`, `94af487`.

This is a PROTOTYPE, not a released capability. Still owed for release grade:
authoritative-source locators and independent curation review for the fixtures
(`TASK-0002`), the formal T0 scope document (`TASK-0001`), the UNSUPPORTED /
non-simple-unit boundary, and the release admission bar. The two engines check
the same axioms and agree on their overlap, so the `EXACT_CERTIFIED` → `VERIFIED`
elevation is sound for the based-ring layer.

### Categorical ladder to the UMTC (exact / E2)

The exact verifier ladder now runs from a based ring up to the terminal object of
[ADR 0004](docs/decisions/0004-tqft-boundary-and-realizations.md) — a unitary
modular tensor category (a (2+1)d TQFT object) — each rung a necessary condition
checked before the next:

- `verify_fusion_category.py` — the pentagon equations (F-symbols); domain
  arithmetic in the F-symbols' number field + fusion pruning; multiplicity N>1 → UNSUPPORTED;
- `verify_braided.py` — the two hexagon equations (R-symbols), with the same pruning;
- `verify_modular.py` — derives the quantum dimensions, twists, S-matrix and the
  chiral central charge `c` (Gauss sum) from `(N, F, R)` and checks modularity, as
  **exact arithmetic in the modular data's number field** (`numberfield.Field`).

All zero tests are **exact** — `numberfield.is_zero` via the minimal polynomial / a
fixed algebraic-field domain — never a numerical threshold (ADR 0006 §7).

Validated on four UMTCs with the physical invariants reproduced exactly: Fibonacci
(`S = (1/D)[[1,φ],[φ,-1]]`, **c = 14/5**), Ising (`d_σ = √2`, `θ_σ = e^{iπ/8}`,
**c = 1/2**), the semion (`θ_s = i`, **c = 1**) and the toric code (**c = 0**);
plus a symmetric category Rep(Z₂) → `NOT_MODULAR` (degenerate S), and
pentagon/hexagon refutations → DISPROVED with localized residues. The Ising and
toric-code F/R data were pinned by solving the pentagon/hexagon with the checkers
used as an oracle — no external input.

Alongside the ladder, the TQFT boundary and realization design were fixed:
[ADR 0004](docs/decisions/0004-tqft-boundary-and-realizations.md) (object = UMTC + c;
lattice = the primary realization; action = a field-theory presentation) and
[ADR 0005](docs/decisions/0005-realization-production-topology.md) (parallel
discovery streams joining at the object; identity/realization factorization),
with the `EFT_CORROBORATED` / `EFT_DERIVED` non-Lean rungs added to
[credibility grading](docs/CREDIBILITY_GRADING.md) §4.

Evidence: commits `a2d02c4`, `9ba0d9a`, `509972d` (ladder), `ca31935`, `19a81ad`
(thickened fixtures), and `66c80e9`, `dd677ec`, `354c73b` (design — ADR
0004/0005/0006). Still a prototype: the E4 (Lean) lane covers only the based-ring
rung; the categorical ladder above it is E2 (exact, sympy). Owed: the E4 climb
above based-ring, productizing the categorification solver (ADR 0006), the L3
lattice lane, and sourced curation.

### Verification-engine design and the categorification solver

The long-term verification architecture is fixed by
[ADR 0006](docs/decisions/0006-verification-engine.md): a solver *proposes*
(untrusted, any method) and a checker *certifies* (trusted, exact → Lean); no
external database is ever a dependency; certificates form a cascade graded by
trust basis; completeness and highest-credibility are graded "highest-reachable +
blocker" targets, lane-relative; and the lattice realization stays the primary
target (ADR 0004/0005). A **categorification solver** (`categorify.py`: fusion ring →
F-symbols, by solving the pentagon) is prototyped and productized behind the checker:
from the Fibonacci fusion rules alone it returns the two categorifications — unitary
Fibonacci and non-unitary Yang–Lee, a Galois orbit — each independently
checker-verified; cheap obstructions (`obstructions.py`) can refute categorifiability first.

### Discovery engine: identity, completeness, exact substrate

[ADR 0007](docs/decisions/0007-discovery-engine.md)/[0008](docs/decisions/0008-layered-search-tooling-assurance.md)
fix the discovery engine (two coupled search+verify loops; the verifier's four
decisions R2/R3/R4/R5; the layered L0–L3 search; the tooling ladder; the object as a
typed profile family). Built on `main`:

- **R3 object identity** (`identity.py`) — the linchpin: fusion-ring isomorphism
  (`canonical_form` join key), modular-data refinement (compare twists), and an
  explicit gauge-equivalence witness, validated against hand-derived automorphism groups;
- **R4 categorification completeness** (`completeness.py`) — Gröbner 0-dimensional
  certification of the gauge-fixed pentagon ideal, with the optional **Singular** backend
  (`singular_backend.py`) supplying an E3 `EXACT_CROSS_CHECKED` `vdim` count; validated
  Vec 1 / Fibonacci 2 / Z₃ 3 / Ising 2;
- **exact number-field arithmetic** (`numberfield.py`) — the exact `is_zero` substrate
  the whole ladder rests on (the old numerical zero test is gone).

Evidence: commits `0214935`, `39883f5`, `2f56f8c`, `d307329`, `0f105cc`, `9e50e52`,
`9dc7d9f`. Prototype, not release-graded. Owed: the layered search L0/L2/L3,
multiplicity (N>1), richer/extended profiles, and the E4 (Lean) climb.

### The four verifier decisions, verified unitarity, and R5 (P1 / Bar 1)

[ADR 0009](docs/decisions/0009-verifier-scope-and-phased-roadmap.md) pins that the
verifier is ONE complete-and-verify engine making **four certified decisions**, all
inside it, and fixes the phased roadmap. All four are now built on `main`, each exact +
E-graded + certificate + first-class blocker:

- **R2 consistency** — the exact rung ladder `verify_based_ring` → `verify_fusion_category`
  (pentagon) → `verify_braided` (hexagon) → `verify_modular` (UMTC);
- **R3 identity** (`identity.py`) — R3a fusion-ring iso / R3b modular-data / R3c gauge
  witness; dedup at the **(S,T)** level, with the Mignard–Schauenburg
  necessary-not-sufficient caveat surfaced (an (S,T)-collision is a lower bound on distinct
  UMTCs, not a proof of equality);
- **R4 completeness** (`completeness.py` pentagon + `braid_completeness.py` hexagon) — the
  COUNT is certified via Singular `vdim_radical` (the number of DISTINCT solutions):
  `k == vdim_radical` → **E3**; `vdim_radical > k` PROVES sympy under-enumerated → **UNRESOLVED**
  (never a silent short count); a number-field ideal Singular cannot handle → **E2** + a
  first-class blocker; an honest `count_certified` flag on every result;
- **R5 characterization** (`characterize.py`) — Tier A invariants (rank, FPdim, D, central
  charge, (S,T), quantum dims, twists, R3a fusion fingerprint) + Tier B type-flags (pointed
  / abelian / (weakly-)integral / self-dual / has-fermion / has-condensable-boson) + Tier C
  relations (Deligne primality via a Müger-centraliser search, named-family placement with a
  **NOVEL** flag, cyclotomic Galois orbit). Tier C-hard (Drinfeld-center recognition,
  gauging / anyon-condensation edges) is deferred (ADR 0009 D3).

**L5 unitarity is now VERIFIED, not assumed.** `verify_modular` gates two gauge-invariant
tests before PROVED: `pseudo_unitary` — the categorical |d_a| (read from the F-bubble
`[F^{a a* a}_a]_{1,1}` product, which cancels the gauge factor) equals the Frobenius–Perron
dim; and `unitary_braiding` — the monodromy `|R^{ab}_c R^{ba}_c| = 1`. A PROVED modular
result is therefore a **verified unitary MTC**; `data.assumptions` no longer claims
pseudo-unitarity, only a residual caveat that the checks are read in the presented gauge
(full unitarizability of an arbitrary presentation is not separately certified). Complete
consistency = the UMTC axiom set L0–L5 (the RT bridge: UMTC + c ⟺ (2+1)d unitary TQFT); L3
ribbon is partial, L5 verified.

The Singular backend now supports **number-field (algebraic-coefficient) ideals** — a Q(a)
ring with a primitive element and minimal polynomial (`singular_backend.py`) — so
radical-coefficient hexagons reach E3 and `discover` rank-2 is fully E3 cross-confirmed. The
E-ladder: E2 exact is solid; E3 is via Singular `vdim_radical` on both rational **and**
number-field ideals; E4 (Lean) remains the based-ring rung only.

`discover.py` reproduces the rank-2 RSW classification (4 UMTCs — semion c=1, toric code
c=0, Fibonacci c=14/5, Ising-type — fully E3-certified) and the rank-3 Ising sector of the
16-fold way (8 distinct), emitting a characterized catalog with per-ring honest
E2/E3/UNRESOLVED grading. The acceptance manifest (`run_manifest.py`) runs every designed
example through its rung — 26/26 fixture cases matching expected outcome, plus the
R3/R4/R5 generative self-tests.

This is P1 (Bar 1 — exact-complete) **4 of 5 done** (ADR 0009): item (a) Singular
number-field support — done; (b) L5 unitarity verification — done; (c) R5 Tier C — done;
(e) `run_manifest` test-set closure — done; (d) R4 completeness stratification — the one
remaining item, a latent gap (no tested fixture triggers it). Still a prototype, not
release-graded.

## Current execution direction

- Build known examples before novel search. The
  [capability roadmap](docs/ROADMAP.md) owns this dependency.
- Coordinate T0, a minimal knowledge record and a Lean-backed based-ring
  verifier as one end-to-end scientific slice rather than three disconnected
  frameworks, following the [capability roadmap](docs/ROADMAP.md). The name T0
  refers only to the reference asset.
- Keep literature facts, curated expectations and verifier-produced evidence
  independent. The [scientific overview](docs/SCIENCE_OVERVIEW.md) owns this
  epistemic boundary.
- Treat Lean 4 as the highest planned exact authority while allowing explicitly
  lower-assurance auxiliary tools. The
  [system overview](docs/SYSTEM_OVERVIEW.md) owns the component boundary.
- Learn replaceable schemas and mechanisms from real T0 cases while preserving
  identity, provenance, versioning and migration boundaries from the start, as
  guided by [Project Continuity](PROJECT_CONTINUITY.md).

## Current stage: T0 and the first exact slice

The `TASK-000x` ledger below tracks the **release-grade** admission of the
based-ring slice (formal T0 scope, sourced curation, independent review) — a
distinct axis from the verifier's exact-capability phasing (P0–P4, ADR 0009).
The prototype has already advanced well past based-ring in capability (the four
decisions, up to the UMTC, are built); these tasks gate when that work counts as
a *released* scientific capability, not whether the code exists.

T0 will be a versioned, literature-grounded collection of well-established
positive, negative and boundary examples. It is not conceptually limited to
bosonic theories; the first executable subset will focus on fusion rules and
based rings. Source assertions, curated expectations and observed verifier
results remain separate. The minimal knowledge record and verifier are
coordinated deliverables of the same stage, but they are not themselves T0.

The milestone is not complete as a RELEASED capability. A prototype exact
verifier, a Lean certificate lane and an 11-example fixture set now exist (see
the completed-work entry above), but they are not yet release-graded: the formal
T0 scope, authoritative-source curation and independent review remain owed. The
prototype was built as a vertical slice ahead of the formal task dependency
order; `TASK-0001`/`TASK-0002` will retro-fit it toward release grade.

## Ordered work

The order below is authoritative for current execution. Source discovery may
run alongside `TASK-0001`, but no fixture is admitted before the T0 contract
defines its requirements.

| Order | ID | State | Outcome | Depends on | Done when |
|---:|---|---|---|---|---|
| 1 | `TASK-0001` | `queued` | Define and review the T0 v0 scope and stage exit criteria | — | The document selects the reference roles, executable based-ring scope, source and convention requirements, positive/negative/boundary coverage, versioning rule, coordinated slice boundary and explicit exclusions |
| 2 | `TASK-0002` | `queued` | Curate the initial source inventory and select seed cases | `TASK-0001` | Every selected case has an authoritative exact source and locator, assumptions and object type, recorded conventions, an independent curation review and a declared collection role |
| 3 | `TASK-0003` | `in_progress` | Define the canonical based-ring input and first exact verification profile | `TASK-0001`; iterates with `TASK-0002` | Applicable exact obligations, convention choices, supported scope, input failures, refutations and unresolved outcomes are explicit and scientifically reviewed; success is not promoted to a fusion-category or TQFT claim |
| 4 | `TASK-0004` | `in_progress` | Produce the first executable T0 snapshot | `TASK-0002`, `TASK-0003` | One versioned manifest separates the broad inventory, executable fixtures and challenge or unsupported entries; every executable or derived fixture binds its applicable exact payload, source or derivation, convention translation and atomic curated expectation |
| 5 | `TASK-0005` | `in_progress` | Implement the Lean-backed based-ring verifier slice | `TASK-0003`, `TASK-0004` | Representative acceptance, exact-refutation, malformed/input-failure, incomplete and unsupported/nonapplicable cases replay deterministically with the correct scoped outcome, while the boundary between Lean authority and auxiliary computation remains explicit |
| 6 | `TASK-0006` | `in_progress` | Define and implement the minimal knowledge record, one query and one dossier | `TASK-0002`, `TASK-0003`; iterates with `TASK-0004` and may run alongside `TASK-0005` | Records bound to the same T0 snapshot distinguish candidate identity, source fact, curated expectation, observed evidence, verifier identity, profile, status and history; one query and one provenance-linked dossier use those records |
| 7 | `TASK-0007` | `queued` | Complete and review the end-to-end stage milestone | `TASK-0004`, `TASK-0005`, `TASK-0006` | A fresh snapshot replay reaches stored evidence, query and dossier across acceptance, refutation, malformed/input-failure, incomplete and unsupported/nonapplicable paths; authority and limitations are explicit, all declared validation passes, and the milestone is pushed with successful CI |

`TASK-0003`–`TASK-0006` are `in_progress` because the prototype vertical slice
advanced their substance ahead of the formal `TASK-0001`/`TASK-0002` scoping (see
the completed-work entries above); the states track *release-grade* completion,
which those tasks still gate.

## Open decisions

These are inputs to the tasks above, not current blockers or settled design:

- the exact seed examples and structural-coverage matrix for the first T0
  executable subset;
- the first supported applicability boundary for the based-ring profile;
- the concrete division between Lean definitions or certificates and any
  auxiliary exact computation;
- the initial machine-readable representation and storage mechanism;
- the amount of independent fixture reconstruction required for the first
  executable snapshot; and
- the minimum admission evidence required before the exact slice may be called
  a released scientific capability rather than a prototype;
- ~~the first slice's **minimum viable persistence**~~ — RESOLVED by
  [ADR 0003](docs/decisions/0003-pre-ledger-persistence.md): the prototype stores
  based-ring claims in a migratable pre-ledger form (content-addressed artifacts,
  append-only records, replay), deferring the full write protocol and one-time
  genesis; and
- the **north-star success metric** for the autonomous goal — for example
  verified entries per human-review-hour, the fraction of entries at their
  reachable ceiling, and human events per entry trending to zero.

Exploratory design documents contain candidate answers. An item becomes current
direction only when its owning task reviews and adopts it.

## Recognized later work

After the current slice, the [roadmap](docs/ROADMAP.md), aligned with the phased
plan of [ADR 0009](docs/decisions/0009-verifier-scope-and-phased-roadmap.md)
(P1 exact-complete → P2 E3 + reach → P3 Lean apex → P4 open scope, with
realization a parallel track), orders R4 stratification, bounded fusion-rule
search, richer categorical and typed-TQFT profiles, catalog and query growth,
lattice realization and numerical evidence. New profile instances (non-unitary /
fermionic / non-modular / non-semisimple / higher-dimensional) plug in without
rewriting the existing ones (ADR 0009 D4); material proposals remain a
future-major-version extension. These are recognized dependencies, not active
tasks in this status view.

## Maintenance rules

- Task IDs are stable and never reused. A material change of outcome creates a
  successor task rather than silently changing the old task's identity.
- Task states are `queued`, `in_progress`, `blocked`, `done` and `superseded`.
- `done` records completion evidence. `blocked` records the blocker and the
  condition that would remove it. `superseded` records its successor or reason.
- Tasks are never silently deleted. When completed detail makes this page hard
  to use, move it losslessly into a milestone record and retain a visible link.
- Update this page when milestone, ordering, task state, blocker or completion
  evidence changes materially; do not turn it into a command-by-command log.
- External issue trackers, agent plans and session notes are working views. They
  do not replace this repository state unless their changes are reconciled here.
