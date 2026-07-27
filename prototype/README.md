# Prototype: the exact verifier

**Status:** prototype; replaceable; not released authority

This directory holds the PYTHON LANE — the E3 oracle, recognition (validation annex), corpus
adapters, KB machinery, and orchestration glue — plus, under `jl/`, the JULIA EXACT CORE
(ADR 0012: Singular.jl + Nemo + Hecke) where the trusted checker, the classifier and the
solver live. Contracts between the lanes are the versioned schemas in `schemas/` (spec@v2
— `db_schema.py` SPEC_V2/validate_spec_v2 — and spec@v1, verdicts@v1,
ring_result@v2 (historical v1 remains read-only),
kb-entry@v2 — `kb_entry_v2.schema.json` — and kb-entry@v1). The verifier's **four certified decisions**
([ADR 0009](../docs/decisions/0009-verifier-scope-and-phased-roadmap.md)), each exact,
E-graded, with a certificate and a first-class blocker:

- **R2 consistency** — which declared categorical profile, if any, does the
  supplied presentation satisfy? (the ladder below)
- **R3 identity** — is it the same as X? (`identity.py`)
- **R4 completeness** — are these all, up to equivalence? (`completeness.py`, `braid_completeness.py`)
- **R5 characterization** — what is it, and how does it relate? (`characterize.py`)

R2 is an exact-checker ladder up the categorical hierarchy from a based ring to a
modular tensor category, each rung a
necessary condition checked before the next. Consistency is the axiom set L0–L4;
unitarity is a verified CLASSIFICATION predicate, not a consistency rung — the
classifier semantics of [ADR 0011](../docs/decisions/0011-verifier-as-classifier-scope-hierarchy-julia-engine.md)
(authority: `jl/src/Verify.jl`) supersede this lane's historical L5 gate: non-unitary
objects are classified catalogue entries, never rejections. A unitary TQFT
claim additionally needs the typed construction, compatible-unitary evidence
and invertible/anomaly data required by ADR 0017 and the active contracts. Results are
stored through the pre-ledger persistence of
[ADR 0003](../docs/decisions/0003-pre-ledger-persistence.md).

Every checker is an **E2** result — `EXACT_CERTIFIED`, exact and replayable but
not yet Lean — per [credibility grading](../docs/CREDIBILITY_GRADING.md); a completeness
count reaches **E3** (`EXACT_CROSS_CHECKED`) when the Singular backend confirms it, and the
based-ring rung additionally has a **Lean (`VERIFIED`, E4)** lane. Python and the
file-based store are **replaceable prototype choices**; the semantics — the
profile predicates, the topological data and the record model — are what matter.

## Current drivers (the mechanical chain)

- `ring_pipeline.py` — the one-command orchestrator (intake → solve → certify → classify → ingest), optional per-ring watchdog (`0` disables it), quarantine, idempotent resume, `--jobs`.
- `verify_parallel.py` + `merge_verdicts.py` — the committed parallel-classify instantiation of the GENERAL parallelism rules (`docs/design/ring-pipeline.md`); optional chunk/spec watchdogs produce an honest unresolved TIMEOUT lane, never scientific completion.
- `s2_campaign.py` — certificate campaigns
  (strata/hexagon/spine/edges sweeps from a code snapshot, resumable
  `TIMEOUT_BUDGET` lane; `--budget 0` disables the operational time limit).
  Child output remains a bounded in-memory diagnostic tail rather than an
  algebraic inner-loop I/O workload. Its governed positive-strata mode proves that
  `--code` is the exact tracked `prototype/` tree at the recorded commit,
  rejects mixed-generation result sinks, resolves the complete ordered spec
  partition against the source-local AnyonWiki tree pin, and removes all six
  external-database locations from each solver child.
- `positive_strata.py` + `campaigns/positive_strata_v1.json` — the no-ingest
  whole-set writer/barrier replacing the historical 19/23 summary. The
  manifest binds both the AnyonWiki commit and the portable hash of its own
  `data/`; a resource exit remains unresolved and cannot enter the governed
  fixture.
- `kb_validity.py` + `nocat_recert.py` + `campaigns/c4_nocat_v2.json` — append-only evidence
  validity and two-phase C4 re-certification. The historical 24 NOCAT assertions are partitioned
  into 18 active no-ingest targets plus exact-positive-evidence-bound invalidations for `R6_013`,
  the constructive `Rep(D(S3))` subcategory realization of `R6_015`, and an independently
  verified exact F-table for each of `R6_026` and `R7_038`. A fifth counterexample identifies
  `R7_016` exactly with `Rep(D_11)` by reconstructing the order-22 dihedral representations,
  character orthogonality, and all tensor decompositions over `Q(zeta_11)`. A sixth
  counterexample is an exact solver-produced F-table for `R7_027`, independently replayed
  against every Pentagon equation. The last active transition diagnostic, `R7_029`, closes by a
  replayed exact identity in the complete transformed localized ideal; the finite-field support
  calculation is only an untrusted proposer and is re-solved over `QQ`. The formal frozen
  campaign produced 17 replayed `EMPTY` results before `R7_029` honestly stopped at the soft
  8 GiB envelope; resuming the same snapshot at 10 GiB reran only that target and produced the
  eighteenth replayed `EMPTY`. The whole-set barrier validated all 18 active artifacts and all
  six bound invalidations before the single writer released `autotqft-rules@0.2` and upgraded
  all 18 active KB entries. Its frozen N-only workers stop with the non-ingestible
  `COUNTEREXAMPLE` status as soon as one emitted F-table receives an exact `PROVED` verdict;
  this refutes NOCAT without pretending to enumerate all F-symbols or solve any hexagons.
  The older e52 snapshot still contains `R6_026` as an active
  target and is therefore audit-only, never harvestable.
  `c4_nocat_v1.json` remains immutable audit history for the stopped first wave.
- `export_spec.py` / `db_verify_julia.py` / `db_roundtrip_julia.py` — answer-key lane (external corpora → spec@v1 → classifier → closed-loop roundtrip).
- `kb_ingest.py` / `kb_assemble.py` — the dynamic KB (intent-event-first, plan-then-commit,
  idempotent; the registry rule-set release is also a mechanized writer action).
- Witness chain — `jl/witness_replay.jl` + the witness-replay playbook (engine-free replay of emitted witness@v1 certificates through SparsePolys).

## External validation snapshots

The two online external databases and the local Kac external database are
validation inputs, never production dependencies. Raw corpora, the Kac
archive/executable, and the full Kac source/derived captures live in the
separate external-data workspace. Follow the
[installation and operation runbook](../docs/INSTALL_AND_OPERATE.md), then
configure them with `ANYONWIKI_DIR`,
`GANNONHOEHN_DIR`, `KAC_ARCHIVE`, `KAC_BIN`, `KAC_SOURCE_CAPTURE`, and
`KAC_VALIDATION_DERIVED`; none of their absolute paths is committed.

[`sources/manifest.json`](../sources/README.md) pins exact content. Its tree identity is computed from
records sorted by NFC-normalized POSIX-relative name, each encoded exactly as
typed NUL-delimited directory/file records (file records additionally carry
the ASCII file SHA-256), so empty directories are identified while absolute
paths, mtimes, permissions and machines do not affect it. Symlinks and special
files fail closed. Relative names are rooted at the source-specific logical
root recorded in the manifest—AnyonWiki's resolved `data/` or exactly
`GANNONHOEHN_DIR`—never at the autoTQFT repo. A new contributor copies the same
snapshot package, changes only the env paths, then runs:

```bash
python3 prototype/gen_sources_manifest.py --check
python3 prototype/gen_kac_reference.py --check-derived-v1
```

Never use `--write` to make a migrated machine pass. A hash mismatch means
different bytes and therefore a different versioned external snapshot. Missing
corpora make the external-validation lane unavailable; they do not block the
blind production chain or the hermetic pre-push suites.

The pinned Kac executable is platform-specific even though the captured JSON is
portable. A contributor on an incompatible host can check the capture,
recompute the validation-derived layer, and do all ordinary work; full
official-program generative replay needs a compatible host or VM. Another
official platform binary is useful independent corroboration but receives its
own version and binary hash rather than replacing this pin.

Kac capture waits for the program's protocol prompt or process exit, not a
short idle interval. `KAC_COMMAND_WATCHDOG_SECONDS=0` (the default) disables
the optional transport watchdog; any positive-watchdog expiry rejects the
whole observation so a truncated transcript cannot become source evidence.

## The ladder (R2 consistency)

- `verify_based_ring.py` — `BasedRingProfile@v1` (L0): the fusion-ring axioms, exactly.
- `verify_fusion_category.py` — the pentagon equations (F-symbols) over a number
  field (exact, L1), plus two fusion-category axioms the pentagon alone does not
  force: **every associator F-matrix is invertible** (an isomorphism — a degenerate
  pentagon solution on a lower stratum is not a fusion category) and **F-symbol
  coverage** (every all-non-unit allowed channel must be supplied, else a missing key
  would silently default to 0). Multiplicity N>1 → `UNSUPPORTED`.
- `verify_braided.py` — the two hexagon equations (R-symbols, L2), plus **R-symbol
  coverage** (every allowed channel present) and **non-degeneracy** (every R invertible,
  |R| ≠ 0 — a braiding eigenvalue is invertible).
- `verify_modular.py` — derives quantum dimensions, twists, the S-matrix and the
  chiral central charge `c` (Gauss sum) from `(N, F, R)`, checks modularity (L4) and the
  full modular-data admissibility (Verlinde reproduces the fusion, S²=C, S unitary,
  S symmetric, T finite order, (ST)³ = e^{2πi c/8} S², |Gauss| = D); a degenerate S →
  `NOT_MODULAR`. It also evaluates the two gauge-invariant unitarity tests:
  pseudo-unitarity via the F-bubble `[F^{a a* a}_a]_{1,1}` (the categorical |d| equals
  the Frobenius-Perron dim) and a unit-modulus monodromy diagnostic
  `R^{ab}_c R^{ba}_c` (|R| = 1). NOTE (ADR 0011): this legacy sympy lane historically
  folded these into a pass/fail gate — superseded semantics kept only as the E3 oracle;
  the Julia classifier records them as the unitarity classification flag (non-unitary =
  classified, never rejected). The one residual (recorded in `data.assumptions`): the
  tests are read in the presented gauge; full unitarizability of an arbitrary
  presentation is not separately certified. The admissibility and unitarity comparisons
  run as exact domain arithmetic in the modular data's number field K = ℚ(θ)
  (exact AND fast).

Each higher checker runs the lower one first as a necessary condition.

## Exact substrate

- `numberfield.py` — the exact-arithmetic foundation every checker verdict rests on
  (within the demoted E3-oracle lane — ADR 0012; the trusted verdicts rest on the Julia
  core's QQBar).
  `is_zero` is **exact** (0 iff the minimal polynomial over ℚ is `t`) — never a
  numerical threshold; `zero_status` is the 3-valued form (`zero` / `nonzero` /
  `unknown`, so an inconclusive exact test is reported, never guessed — used by the
  hexagon checker); `exact_sign` is the exact sign (no float threshold, used to pick the
  positive Perron eigenvector); `as_root_of_unity` canonicalises a value to its cyclotomic
  form (so a solved F/R-symbol verifies in seconds). `Field` exposes the exact
  algebraic-field domain `K = ℚ(θ)` for hot-loop domain arithmetic (coefficient vectors,
  `== field.zero`), which is how `verify_modular` runs the admissibility (exact AND fast).
  Lean-portable (minimal-polynomial representation), per
  [ADR 0006](../docs/decisions/0006-verification-engine.md) §7.
- `singular_backend.py` — an **optional, untrusted** [Singular](https://www.singular.uni-kl.de/)
  backend (per-wall escalation, [ADR 0008](../docs/decisions/0008-layered-search-tooling-assurance.md) §5):
  when on PATH it re-computes an ideal's Krull dimension, the 0-dimensional `vdim`, and
  `vdim_radical` (the number of *distinct* solutions — what certifies an enumeration
  complete), differentially confirming R4 completeness at E3 (`EXACT_CROSS_CHECKED`). It now
  builds a **number-field ring** `ℚ(a)` with `minpoly` for non-rational (radical) coefficients,
  so a radical-coefficient ideal (e.g. the hexagon ideal after F is substituted) is
  cross-checkable, not just the rational case; an ideal it still cannot read is reported
  un-cross-checkable, never silently mishandled. Absent, the core stays pure-Python at E2 and
  records the missing capability as a first-class blocker.
  In the Julia production path, ordinary hexagon-vdim witnesses replay immediately. On a
  multiplicity mismatch, the radical engine is only a proposer/diagnostic: the replayed
  quotient Groebner basis supplies its standard-monomial basis, and the exact rank of the
  characteristic-zero trace pairing certifies the number of distinct geometric points.
  A failed or absent trace-form replay remains residual and cannot populate the
  release-facing braiding-completeness grade.

## Cheap obstructions (the cascade's cheap tier, ADR 0006 §3)

- `obstructions.py` — rigorous NECESSARY conditions that rule out a braided/modular
  categorification of a fusion ring *without* the pentagon/hexagon solve:
  **commutative fusion** (braided ⇒ a commutative Grothendieck ring; self-contained)
  and **FPdim(C) is a d-number** (Etingof–Nikshych–Ostrik). A failure is a cheap
  non-existence certificate — e.g. `Vec_S₃ → OBSTRUCTED` (non-commutative, so not
  braidable) — while passing every condition is *not* existence. Each condition
  records its trust basis (a directly-proved condition is more self-contained than
  one resting on a cited theorem).

## Categorification solver (L1, ADR 0006)

- `categorify.py` — given a fusion ring (no F-symbols), *propose* F-symbols by
  solving the pentagon equations (sympy, untrusted), then *certify* each candidate
  with the L0 pentagon checker plus a non-degeneracy check — trust rests on the
  checker, not the solver. A cheap d-number obstruction can refute categorifiability
  first. On the regression fixtures it finds Fibonacci's two branches
  (Fibonacci and Yang–Lee, a Galois orbit) and the three H³(Z₃, U(1))
  associator cocycles; multiplicity → `UNSUPPORTED`. These fixture counts are
  not a general completeness guarantee for this proposer. This is the
  discovery direction (produce the data), atop the checkers (verify the data).

## Object identity — the linchpin (R3, ADR 0007)

- `identity.py` — the linchpin primitive: when are two objects THE SAME? Two graded
  layers, each rigorous.

  **R3a — fusion-ring identity.** A **fusion-ring isomorphism** (a unit-preserving
  basis bijection preserving every fusion coefficient), decided exactly in integer
  arithmetic, rigorous both ways: an isomorphism is a checked witness (`SAME`), an
  exhaustive search finding none is a certificate (`DISTINCT`, with the
  distinguishing invariant). `canonical_form` gives a relabel-invariant key — the
  join primitive for dedup / novelty. Validated against hand-derived automorphism
  groups: Vec/Fibonacci/Ising 1, Z₃ 2 (`Aut(Z₃)`), toric code 6 (`S₃`, permuting
  e,m,f), Vec_S₃ 6 (`Aut(S₃)`).

  **R3b — modular-data refinement.** Fusion-ring identity is only *necessary* for
  categorical equivalence, so `modular_equivalent` sharpens it with the gauge-invariant
  modular data. It scans the R3a isomorphisms and keeps those carrying the twists
  **T** (exactly): the S-matrix is a fixed function `S = f(N, θ, d)` of the fusion
  ring and the twists, so a fusion-ring iso that carries **T** carries **S** too —
  comparing twists is sufficient for equality of the derived modular data under
  that relabeling, not for equivalence of the underlying category. `DISTINCT`
  when none match (different gauge-invariant modular data proves inequivalence);
  `MODULAR_DATA_EQUIVALENT` when some relabeling matches (candidate corroboration only
  because inequivalent categories can share modular data; the rigorous positive
  certificate is R3c). Concretely: the toric code's
  fusion-automorphism S₃ (6) collapses to the twist-preserving Z₂ (2), and semion
  vs anti-semion — identical fusion ring and S-matrix — are separated by the twist
  alone (θ_s = i vs −i, c = 1 vs −1).

  **R3c — explicit gauge witness.** `gauge_equivalent` upgrades a modular-data match
  to a rigorous `SAME` by exhibiting the vertex gauge `u` and relabeling `σ` and
  checking *exactly* that gauge-transforming `(F, R)` and relabeling reproduces
  `(F', R')` on every symbol (propose the gauge by branch-free multiplicative
  elimination — all gauge-law exponents are ±1 — then verify; trust rests on the
  re-check, not the solver). `equivalent` orchestrates the whole ladder R3a → R3b →
  R3c into one verdict. Validated by gauge-and-recover: gauging Fibonacci's F and the
  toric code's R yields a still-valid UMTC (a non-circular guard on the gauge law)
  that R3c recovers as `EQUIVALENT`.

## Categorification completeness (R4, ADR 0007)

- `completeness.py` — legacy Python candidate enumerator for fusion-category structures.
  It removes continuous gauge freedom by a
  **transverse gauge-fix** — the gauge acts on `log F` through an exponent matrix
  `M` (entries ±1), so fixing a full-row-rank set of F-symbols to 1 kills exactly
  the continuous gauge. A Gröbner basis may certify that the slice is
  zero-dimensional, but `COMPLETE` additionally requires three independent logical
  obligations: exhaustive distinct-point enumeration, coverage of every lower gauge
  stratum, and a complete gauge-orbit quotient. The helper
  `identity.fusion_gauge_equivalent` proves SAME by an explicit witness; returning
  false does not prove DISTINCT. The legacy path therefore returns `UNRESOLVED`
  whenever any count, stratum, or quotient obligation is missing, while preserving
  every checker-verified candidate. The Julia exact-core coverage and quotient
  contracts are the production authority. Known-count fixtures remain regressions:
  Vec 1, Fibonacci 2, Z₃ 3 and Ising 2; they are not substitutes for certificates.
  C4 can prove a lower-stratum
  union empty for a no-categorification claim, but that monotone EMPTY route does not
  enumerate a surviving lower stratum; global positive-F enumeration remains open until
  every surviving chart is solved and quotient-deduplicated. When the optional
  `singular_backend` is present it computes the non-degenerate radical count and
  lower-stratum dimensions. Those results may close the count and stratum gates, but
  they do not by themselves close the quotient.
  C4 also has a full-determinant toric **EMPTY-only** route: sparse exact storage represents the
  complete presolved polynomial system. Smith character reduction plus an exhaustive bounded
  zero/nonzero branch cover can provide the proof; alternatively,
  `toric-branch-witness@v3` can replay one exact identity in the complete transformed localized
  ideal without claiming that an exponential branch table was enumerated. Finite-field support
  reduction is proposal-only and requires an exact `QQ` recheck. This is not a sparse substitute
  for a Gröbner basis, and it cannot enumerate a surviving component; positive solution
  extraction still uses the full chart ideal and exact per-table verification.
- `braid_completeness.py` — the **hexagon analogue** of `completeness`: does a fusion
  category have EXACTLY *k* braidings? With F fixed, **no gauge-fix is needed** (the
  F-preserving diagonal gauge acts trivially on R), so the R-variety is generically
  discrete. A zero-dimensional ideal does not imply that `sympy.solve` returned every
  point, so `COMPLETE` requires a matching exact distinct count; without one, the
  verified R-tables are retained under `UNRESOLVED`. Every candidate is
  hexagon-verified and tagged modular. Outcomes `COMPLETE` (count-certified) /
  `NONE` (non-commutative fusion — no braiding, k=0, a priori) / `UNRESOLVED`
  (positive-dimensional, solver-incomplete, or count-uncertified) /
  `UNSUPPORTED` (multiplicity). Singular's `vdim_radical` (of the R-non-degenerate ideal,
  now over ℚ(a)) supplies the independent count. Recovers: Fibonacci → 2 modular (c = ±14/5),
  semion → 2 (c = ±1), Ising → 4.

## Characterization (R5, ADR 0009)

- `characterize.py` — the fourth verifier decision: given a checker-accepted
  modular presentation,
  **what IS this object?** Like R2/R3/R4 it is exact and E-graded with a certificate and a
  blocker, but its output is structural **facts** (not a boolean), a tiered record:

  **Tier A — invariants.** rank, FPdim, total dimension D, central charge c, (S,T),
  quantum dimensions, twists, and the relabel-invariant fusion fingerprint (R3a canonical
  form) — read exactly from the verified modular data.

  **Tier B — type flags.** exact structural predicates on (N, d, θ): pointed / abelian /
  commutative / (weakly-)integral / self-dual / has-fermion (an invertible self-dual object
  with twist −1) / has-condensable-boson (twist +1).

  **Tier C — relations.** Deligne **primality** (Müger: prime iff its only modular
  subcategories are trivial and itself — searched via the non-degenerate S̃ submatrix of a
  fusion-closed subset); the cyclotomic **Galois orbit** of the twist vector (connecting a
  unitary entry to its non-unitary Galois cousins — semion ↔ anti-semion is orbit 2; toric
  code is Galois-stable, orbit 1); and lightweight **named-family placement** against a small
  catalogue, with a **NOVEL** flag when nothing matches (the candidate-new-object signal;
  honest — NOVEL means "not catalogued", not "provably new"). Tier A+B+C are built; the
  C-hard relations (Drinfeld-center recognition, gauging / anyon-condensation edges) are
  deferred (recorded as a blocker). Validated on the four fixtures: all four are PRIME;
  toric code is pointed/abelian/integral with a fermion; Ising is weakly-integral/self-dual
  with a fermion; Fibonacci is neither (weakly-)integral nor has a fermion.

## Generative search — L0 → L1 → L2 (ADR 0008)

The legacy Python object pipeline is **L0** enumerate fusion rings → **L1** propose
F-symbols → **L2** propose R-symbols → checker-verified braided/modular candidates.
Zero-dimensionality alone is not a completeness certificate, and the final equivalence
quotient is a separate obligation.

- `discover.py` — the legacy end-to-end candidate-cover driver. It runs
  L0 → L1 → L2 over a rank via the *completeness* enumerators (not the plain solvers,
  whose `sympy.solve` can silently return nothing where solutions exist). Candidates
  are merged only by an explicit exact gauge witness. Equal `(S,T)` without such a
  witness remains an unresolved quotient collision rather than being silently merged
  (the Mignard–Schauenburg boundary). It emits a characterized candidate cover: each
  representative is run through R5
  (`characterize`) for its central charge, named-family / NOVEL placement, Deligne
  primality and Galois-orbit size. Each ring resolves in a child process; its
  optional wall-clock watchdog defaults to disabled. A positive-watchdog exit
  is reported `UNRESOLVED` and
  counted separately. A global `complete` result requires every layer count and the
  equivalence quotient to be certified. Historical runs recovered the four unitary
  rank-2 candidates — semion
  (c=1), anti-semion (c=−1), Fibonacci (c=14/5), Fibonacci-conjugate (c=−14/5) —
  corresponding to the Rowell–Stong–Wang classification (Yang–Lee, non-unitary, is a
  CLASSIFIED in-scope entry per ADR 0011/0013 — this early driver predates that
  widening), and reaches the rank-3 Ising sector of the
  16-fold way; the higher-rank Gröbner/number-field frontier (Singular as primary solver)
  is future work for THIS python enumerator — the Julia enumerator has since
  self-enumerated ranks 1-7 exactly (1/2/4/10/16/39/43, corpus-reconciled; see
  rings/README.md).

- `braid.py` — the **L2** braiding solver: given a fusion category (N + F), propose
  R-symbols by solving the hexagon equations (untrusted, sympy) and certify each by the
  exact hexagon checker (`verify_braided`), tagging those that are modular (`verify_modular`,
  without thereby proving compatible unitarity) with their central charge `c` — the analogue
  of `categorify` (pentagon → F).
  From the bare fusion category alone it recovers the braidings: Fibonacci → 2 modular
  (c = ±14/5), semion → 2 (c = ±1), Ising → 4. `BRAIDABLE` (found some, checker-verified,
  each modular-tagged) / `NOT_BRAIDABLE` (e.g. non-commutative fusion) / `UNSUPPORTED`
  (multiplicity). Its certified-complete counterpart is `braid_completeness` (above).



- `fusion_rings.py` — the coarsest legacy generative layer (L0): from integer constraints
  alone (rank, multiplicity bound) enumerate fusion-ring candidates of that rank,
  checker-verified (`verify_based_ring`) and deduped up to fusion-ring canonical form
  (R3a). This is where *new* fusion rings first appear — L1/categorify only fills in a
  *given* ring. The search is cut losslessly (fix the unit/duality entries, reduce the
  free `N^c_{ab}` by their Frobenius orbits) and solved by **backtracking with
  associativity forward-checking** — each associativity equation is checked once, when
  its last dependency orbit is assigned, so a partial table that breaks associativity
  is pruned immediately. An uninterrupted traversal of the entire bounded tree
  is mathematically exhaustive for its declared `(rank, m)` proposition, but a
  release-facing completeness claim still needs durable cover/replay evidence.
  Historical runs **reproduced AnyonWiki's multiplicity-free classification at rank 1..6 =
  1/2/4/10/16/39** (two independent enumerations agreeing) — the reproduce-existing-
  databases milestone. rank ≤5 is fast (<5 s), rank 6 ~10 min (`--full`); rank ≥7 is
  the frontier for THIS python enumerator (stronger pruning / representative enumeration
  is future work) — the Julia enumerator has since self-enumerated ranks 1-7 exactly
  (rank 7 = 43 rings, corpus-reconciled; see rings/README.md).

## The Lean (E4) lane — based-ring rung

- `lean/BasedRing.lean` — the audited generic kernel (`BasedRingProfile@v1` as a
  decidable predicate with a soundness proof), Lean 4 core only.
- `gen_lean_cert.py` — generates a per-candidate Lean certificate from the *same*
  spec the Python engine and store consume, checked against the kernel; a
  certificate raises the based-ring result from `EXACT_CERTIFIED` to `VERIFIED`.
- `lean/check_certs.sh` — regenerate and check every certificate.

## Acceptance manifest — one command, auditable coverage

- `run_manifest.py` — runs every designed fixture through its verifier rung and checks
  the expected outcome, then prints the coverage table (exit 0 iff every case matches):

  ```bash
  python3 prototype/run_manifest.py
  ```

  It covers **26 fixture cases** across the four R2 rungs (based-ring / pentagon / hexagon /
  modular), the negative (`DISPROVED`) and input-failure (`INPUT_INVALID` / `INPUT_INCOMPLETE`)
  cases, and the out-of-scope `UNSUPPORTED` boundary (multiplicity N>1 at the pentagon rung),
  and names the R3/R4/R5 and generative self-tests to run directly (each module is executable
  and self-tests when run as `__main__`).

## Persistence and replay

- `store.py` — the pre-ledger store (content-addressed artifacts + append-only log).
- `run_slice.py` — the based-ring end-to-end runner and dossier generator.

```bash
python3 prototype/run_slice.py prototype/fixtures/toric_code.json
```

Each based-ring run stores the input as a content-addressed artifact → runs the
exact checker → records a scientific claim and run record → re-runs the checker on
the stored artifact to confirm replay → appends to the dossier. The store is
written under `prototype/.store/` (generated, not committed).

## Fixtures

- `fixtures/*.json` — the based-ring test set (positives, refutations, input failures).
- `fixtures/fusion_category/*.json` — pentagon fixtures (Fibonacci, semion, a refutation).
- `fixtures/braided/*.json` — braided/modular fixtures: the UMTCs Fibonacci (c=14/5),
  Ising (c=1/2), semion (c=1), toric code (c=0); Rep(Z₂) (`NOT_MODULAR`); and a
  hexagon refutation.
