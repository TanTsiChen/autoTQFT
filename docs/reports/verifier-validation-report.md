# Verifier validation report — the external-DB campaign

**Status: IN-PROGRESS snapshot (regenerated per campaign wave; the FINAL version accompanies
the ledger genesis). GENERATED — do not hand-edit; every number cites its committed artifact.**

## The claim (stated precisely)

On the COMPLETE union of the external answer key (AnyonWiki × Gannon–Höhn × Kac), within the
declared reach window (ranks 1–5 full; 8–9 partial; window expanding), the verifier produces
**zero incorrect verdicts** and **proven-complete enumerations**, and every out-of-window or
blocked item carries a **mechanical explanation** — nothing silently skipped. This is a
window-relative claim; the window itself is versioned and grows with the roadmap.

## Pillar 1 — Correctness (zero false verdicts)

| Evidence | Result | Artifact |
|---|---|---|
| Closed loop A: derived S/T vs AnyonWiki's own (ranks 1–5) | **83/83 unitary UMTC ROUNDTRIP_CONFIRMED, 0 unitary mismatches** | `db_roundtrip_julia_report.json` (sha256:7fda483509abf506) |
| Closed loop B: rank-8/9 frontier (F/R exist in NO external DB) | **390/390 derived UMTC fingerprints confirm the rings' own DB S/T** | `hexagon_stage_b_first_close.json` (sha256:fd55fc174780c032) |
| Cross-source consistency | **68 multi-source union rows, 0 c-disagreements** | `union_ledger.json` (sha256:0839fb347de4fcf6) |
| Solver-output certification | **425/425 candidates exact-checker certified across every solved ring** | `solver_validation_r13.json` (sha256:c6b5dc3900eab2be), `solver_validation_r45.json` (sha256:030b42390d546428), `solver_probe_89_tranche1.json` (sha256:5b35089800aa2c3d) |
| Physics constants | c(Vec)=0, c(semion)=1, c(Ising)=1/2, c(Fib)=14/5; Ising 16-fold-way odd half 8/8; sVec fermion | `hexagon_stage_b_first_close.json` (sha256:fd55fc174780c032), `db_roundtrip_julia_report.json` (sha256:7fda483509abf506) |
| Cohomology identities | 128=|H³((Z₂)³)| at |Aut|=168=|GL(3,2)|; 27=|H³((Z₃)²)| at |Aut|=48=|GL(2,3)| | `class_orbit_rebaseline.json` (sha256:7cad10f823b73dca) |
| Gauge-invariance consistency | gauge-equivalent F-reps yield IDENTICAL braiding sets | `hexagon_stage_b_first_close.json` (sha256:fd55fc174780c032) |
| Rejection tests (earlier campaign) | metamorphic 18/18 invariances; negative 80/80 axiom-breaking inputs rejected | STATUS.md (committed results) |

## Pillar 2 — Completeness (nothing missed, and the accounting is complete)

| Evidence | Result | Artifact |
|---|---|---|
| R4 enumeration certificates | **PASS: every solved ring certified vdim == extracted** (23/23; zero multiplicity) | `r4_completeness_certificates.json` (sha256:a655e2763a712dee) |
| Corpus class reconciliation | **19/19 rings: automorphism-orbit count == corpus count** (slice = Σ|orbit|×residual) | `class_orbit_rebaseline.json` (sha256:7cad10f823b73dca) |
| One-by-one coverage: union | **564 rows, EVERY row verdicted** (BEYOND_CURRENT_REACH=520, IN_REACH_UNMATCHED=3, REPRODUCED_BY_OURS=41) | `union_ledger.json` (sha256:0839fb347de4fcf6) |
| One-by-one coverage: GH | **476/476 entries graded**, all 3 in-reach mismatches mechanically explained | `gh_one_by_one_grades.json` (sha256:068a41f5e624a580) |
| One-by-one coverage: rings | 353/353 based-ring PROVED | union ledger rings section |
| Boundary accounting | every blocked item names its wall: 11th-root recognition frontier (maxdeg), multiplicity>1 (5fieldsx), budgeted TIMEOUTs, extractor UNRESOLVED (2) — **zero unexplained items** | `gh_one_by_one_grades.json` (sha256:068a41f5e624a580), `union_ledger.json` (sha256:0839fb347de4fcf6) |

## Pillar 3 — Honesty / calibration (what makes 1 and 2 meaningful)

- `DISPROVED` is issued ONLY on an exact axiom violation; self-consistent objects are
  CLASSIFIED, never rejected off-profile (ADR 0011). Zero DISPROVED across the campaign.
- Non-answers are first-class and graded: TIMEOUT (budgeted), UNRESOLVED (named cause),
  INPUT_INCOMPLETE (recognition), UNSUPPORTED (multiplicity), BEYOND_CURRENT_REACH (window).
- Discoveries beyond the oracle are reported as findings, not errors: 25 non-unitary MTCs
  derived beyond AnyonWiki's unitary-only listings; corpus counting conventions discovered
  (up-to-automorphism; braidings up-to-reversal) and verified campaign-wide.

## Remaining for the FINAL report

Ranks 6–7 chain + rank-8/9 full sweep ingested; maxdeg 8→16 closes the 11th-root pair;
Kac re-verification over the extended union; GH %%modular S-level checks; the reach window's
frontier program (high-rank long tail). The FINAL version re-generates with the same script
when the union ledger's in-reach rows are 100%% REPRODUCED-or-explained.

