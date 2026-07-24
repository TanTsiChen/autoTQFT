# Verifier validation report — the external-DB campaign

**Status: IN-PROGRESS snapshot (regenerated per campaign wave; the FINAL version accompanies
the ledger genesis). GENERATED — do not hand-edit; every number cites its committed artifact.**

## The claim (stated precisely)

On the COMPLETE union of the external answer key (AnyonWiki × Gannon–Höhn × Kac), within the
declared reach window (ranks 1–5 full; 6–7 full-corpus — closed loop C 120/120, 710/710
graded, per the tables below; 8–9 partial; window expanding), the verifier produces
**zero incorrect verdicts** and **proven-complete enumerations**, and every out-of-window or
blocked item carries a **mechanical explanation** — nothing silently skipped. This is a
window-relative claim; the window itself is versioned and grows with the roadmap.

## Pillar 1 — Correctness (zero false verdicts)

| Evidence | Result | Artifact |
|---|---|---|
| Closed loop A: derived S/T vs AnyonWiki's own (ranks 1–5) | **83/83 unitary UMTC ROUNDTRIP_CONFIRMED, 0 unitary mismatches** | `db_roundtrip_julia_report.json` (sha256:7fda483509abf506) |
| Closed loop B: rank-8/9 frontier (F/R exist in NO external DB) | **390/390 derived UMTC fingerprints confirm the rings' own DB S/T** | `hexagon_stage_b_first_close.json` (sha256:fd55fc174780c032) |
| Closed loop C: ranks 6–7 chain (710 corpus cats) | **120/120 unitary modular ROUNDTRIP_CONFIRMED, 0 unitary mismatches**; +54 non-unitary modular derived beyond the DB | `r67_roundtrip_report.json` (sha256:89a42de208b73cd4) |
| Cross-source consistency | **68 multi-source union rows, 0 c-disagreements** | `union_ledger.json` (sha256:9e553c1424c6babf) |
| S-MATRIX-level cross-check vs GH | full S: **7/7 S_MATCH, 0 mismatches** (overall-sign freedom tracked); row-0 (qdims/√disc): **68 MATCH / 1 mismatch = a caught GH data error**; D²: **83/83 MATCH** | `gh_s_level.json` (sha256:f2be41fa586b9f54) |
| Solver-output certification | **497/497 candidates exact-checker certified across every solved ring** (incl. the 2 triang.lib closures: 8/8 + 64/64) | `solver_validation_r13.json` (sha256:c6b5dc3900eab2be), `solver_validation_r45.json` (sha256:030b42390d546428), `solver_probe_89_tranche1.json` (sha256:5b35089800aa2c3d), `solver_validation_triang_close.json` (sha256:0ea05cf221d36632) |
| Physics constants | c(Vec)=0, c(semion)=1, c(Ising)=1/2, c(Fib)=14/5; Ising 16-fold-way odd half 8/8; sVec fermion | `hexagon_stage_b_first_close.json` (sha256:fd55fc174780c032), `db_roundtrip_julia_report.json` (sha256:7fda483509abf506) |
| Cohomology identities | 128=|H³((Z₂)³)| at |Aut|=168=|GL(3,2)|; 27=|H³((Z₃)²)| at |Aut|=48=|GL(2,3)| | `class_orbit_rebaseline.json` (sha256:7cad10f823b73dca) |
| Gauge-invariance consistency | gauge-equivalent F-reps yield IDENTICAL braiding sets | `hexagon_stage_b_first_close.json` (sha256:fd55fc174780c032) |
| Rejection tests (earlier campaign) | metamorphic 18/18 invariances; negative 80/80 axiom-breaking inputs rejected | STATUS.md (committed results) (citation debt: prose source, not a sha-pinned fixture — to be re-pointed at the committed fixtures) |

## Pillar 2 — Completeness (nothing missed, and the accounting is complete)

| Evidence | Result | Artifact |
|---|---|---|
| R4 enumeration certificates | **PASS: every solved ring certified vdim == extracted** (23/23 + the 2 triang.lib closures, vdim 8/64; zero multiplicity) | `r4_completeness_certificates.json` (sha256:a655e2763a712dee), `solver_validation_triang_close.json` (sha256:0ea05cf221d36632) |
| Corpus class reconciliation | **19/19 rings: automorphism-orbit count == corpus count** (slice = Σ|orbit|×residual) | `class_orbit_rebaseline.json` (sha256:7cad10f823b73dca) |
| One-by-one coverage: union | **564 rows, EVERY row verdicted** (NAMED_DEFERRED=454, REPRODUCED_BY_OURS=110); REPRODUCED split honestly: **56 solver-lane (input = N only, true independent reproduction) + 54 recognized-lane (their F/R verified + closed-loop; upgrades to solver-lane in the #50 production campaign)** | `union_ledger.json` (sha256:9e553c1424c6babf) |
| One-by-one coverage: GH | **476/476 entries graded**, all 3 in-reach mismatches mechanically explained | `gh_one_by_one_grades.json` (sha256:068a41f5e624a580) |
| One-by-one coverage: ranks 6–7 | **710/710 cats graded** (NONUNITARY_BEYOND_DB=54, NOT_BRAIDED=177, NOT_MODULAR=263, OTHER:TIMEOUT=8, OTHER:braided_nonspherical_nonunitary=4, OTHER:nonmodular_nonunitary=2, REJECTED=24, ROUNDTRIP_CONFIRMED=120, UNRECOGNISED=36, UNRESOLVED=6, VERIFIED_NO_DB_DATA=16) | `r67_roundtrip_report.json` (sha256:89a42de208b73cd4) |
| Recognition window widened (deg-16 ladder + any-conductor cyclotomic rung) | INPUT_INCOMPLETE **176 → 36** across ranks 6–7 (the 11th-root wall closed: FR_5_1_0_10 145/145 recognized); residual 36 = the deep-real field-structure frontier, probe-certified beyond deg 24 | `r67_roundtrip_report.json` (sha256:89a42de208b73cd4) |
| Honest TIMEOUT lane (budgeted, resumable) | **8** budget verdicts, all on the single densest ring FR_6_1_0_14 — the guillotine falls on the expensive tail only, never a stalled campaign | `r67_roundtrip_report.json` (sha256:89a42de208b73cd4) |
| Rank-8/9 braiding layer CLOSED | **235/235 certified F-classes swept, 4721 braidings ALL classified, 0 timeouts, 0 unresolved** (UMTC=1990, premodular=2628, symmetric=103) | `hex_full_sweep.json` (sha256:5b5d1ce6af8041dd) |
| One-by-one coverage: rings | 353/353 based-ring PROVED | union ledger rings section |
| Boundary accounting | every blocked item names its wall: 11th-root recognition frontier (maxdeg), multiplicity>1 (5fieldsx), budgeted TIMEOUTs, extractor UNRESOLVED (2) — **zero unexplained items** | `gh_one_by_one_grades.json` (sha256:068a41f5e624a580), `union_ledger.json` (sha256:9e553c1424c6babf) |

## Pillar 3 — Honesty / calibration (what makes 1 and 2 meaningful)

- `DISPROVED` is issued ONLY on an exact axiom violation; self-consistent objects are
  CLASSIFIED, never rejected off-profile (ADR 0011). The ranks 6–7 chain fired 24 DISPROVED —
  ALL mechanically PROVEN corpus data errors (see Corpus findings below): the verifier both
  fires and fires correctly.
- **The attribution machinery fires BOTH ways.** The same bar caught a verifier-side FALSE
  NEGATIVE: 6 FR_7_1_2_11 cats whose braided data is exactly self-consistent (raw hexagons to
  ~1e-50) were DISPROVED at the modular block — root cause a NON-SPHERICAL pivotal (complex
  categorical dims on a non-self-dual pair). Fixed under the rule-evolution gate: non-modular
  self-consistent braided data now CLASSIFIES (:nonmodular / :braided_nonspherical), with the
  UMTC control unchanged and corpus errors still DISPROVING. This is the strongest calibration
  evidence in the campaign: the bar tests the verifier too, not only the corpus. (`verifier_finding_nonspherical_fr_7_1_2_11.json` (sha256:15fbc38932d06fe3))
- Non-answers are first-class and graded: TIMEOUT (budgeted), UNRESOLVED (named cause),
  INPUT_INCOMPLETE (recognition), UNSUPPORTED (multiplicity), BEYOND_CURRENT_REACH (window).
- Discoveries beyond the oracle are reported as findings, not errors: non-unitary MTCs
  derived beyond AnyonWiki's unitary-only listings; corpus counting conventions discovered
  (up-to-automorphism; braidings up-to-reversal) and verified campaign-wide.

## Corpus findings — external-DB errors caught by the one-by-one bar

The bar's purpose realized: per-entry checking surfaced PUBLISHED external-DB errors — axiom
violations **in the raw ~63-digit numerics themselves** (evaluated at 30-digit precision with
NO recognition in the loop; recognition separately audited clean at ≤ 7.8e-16), and a
(h,d)-pairing misprint caught by the S-matrix-level lane.

| Ring | Scope | Axiom violated | Raw residual | In-ring control floor | Our constructive truth | Artifact |
|---|---|---|---|---|---|---|
| FR_6_1_0_6 | **20 of 32 cats** (families 3_*, 5_*, 6_{3,4}) | hexagon | **≥ 14.4** | ~1e-30 (12 sibling cats, identical evaluation) | each broken F-family's actual braiding set (4 certified premodular_nonunitary); **DATA-INTERNAL proof**: passing and failing siblings share BYTE-IDENTICAL F-tables — no consistent reading convention can validate both R-sets, independent of our equation-form choice | `corpus_finding_fr_6_1_0_6.json` (sha256:ae333fe81662b1a8) |
| FR_7_1_2_12 | ALL 4 published cats (the ring's entire corpus data) | pentagon | **0.30** | (no valid sibling exists) | N-only solve: honest TIMEOUT at the 1800s budget (resumable; rank-7 pentagon frontier) | `corpus_finding_fr_7_1_2_12.json` (sha256:bd1b55b7950649bd) |
| GH `3fieldsx` (rank 3, h={0,2/7,6/7}) | the record's (h,d) PAIRING is inverted | — (data pairing, not an axiom) | no (h,d)-preserving bijection exists; dims match as a multiset (diff 0.0) | 68/69 ROW0_MATCH elsewhere; GH's own note "order may be wrong, missprint in RSW" carried mechanically | our pairing confirmed by the verified object (h_j=j(j+1)/7 vs d_j=sin((2j+1)π/7)/sin(π/7)) | `gh_s_level.json` (sha256:f2be41fa586b9f54) |

Convention transforms (reciprocal / transpose / both) were mechanically refuted as
explanations, and family 6 of FR_6_1_0_6 SPLITS (braidings 1–2 pass, 3–4 fail under the
identical convention) — no global convention can produce that. Most plausible upstream
cause: an F-gauge/R pairing mismatch in the corpus generation.

## Remaining for the FINAL report

The recognition window is closed to its deep-real frontier (36 cats, probe-certified beyond
deg 24 — the per-ring field-structure program); the S-track makes every completeness
quantifier constructive (hexagon certificates, R4 stratification, replayable witnesses,
the L0 enumerator owning the ring list); the spherical-structure capability may upgrade the
nonmodular/braided_nonspherical entries to terminal verdicts; then the E2E clean-room replay
of the FULL union through ring_pipeline alone (the autonomy test + genesis rehearsal), from
which the FINAL version of this report is generated. The reach window's frontier program
(high-rank long tail) continues beyond v1.

