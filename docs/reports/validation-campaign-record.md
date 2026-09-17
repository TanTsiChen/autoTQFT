# The validation campaign record (development chronicle)

**Role:** the NARRATIVE line of the external-DB validation campaign — what happened, in what
order, what was found, what was fixed — with pointers into the evidence. Numbers live in the
fixtures and the [validation report](verifier-validation-report.md) (every figure sha-pinned);
this file is the story that connects them. Snapshot anchors: `sources/manifest.json`.
Hand-maintained; append per wave; never a substitute for the fixtures.

> **Assurance correction (2026-07-25):** phases 1--8 below preserve the
> campaign's historical vocabulary. `UMTC`/“unitary” meant the then-current
> pseudo-unitary branch and does not prove compatible unitarizability.
> `ROUNDTRIP_CONFIRMED` in the AnyonWiki lanes compared derived T multisets
> with candidates recognized from finite-decimal `twistfactors`; it did not
> compare S, establish exact source identity, or prove categorical
> equivalence. The 564-row “union” was a rank-plus-signature ledger rather
> than object-level entity resolution, and old R-spine comparisons used the
> now-quarantined relative R gauge convention. This record remains useful
> calibration history; it is not a current completeness or release claim.
> The historical Kac reference also deduplicated T-coincident source records,
> and the 46-ring Verlinde calibration tested only one S block per successfully
> parsed S-bearing ring. Current source re-closure requires their lossless
> regenerations under the theory audit. The three historical “corpus
> findings” also predate `external-error-dossier@v2`: they remain strong
> mismatch candidates, not current external-error verdicts, until each binds
> the pinned source/version/record and exact violated theorem, passes the full
> parser/entity/convention/solver/checker audit, replays through an independent
> implementation, and receives expert confirmation.

## Phase 0 — instrument building (pre-campaign)

The exact checker ladder (based ring → pentagon+M1 → hexagons → modular CLASSIFIER, ADR 0011)
and the solver (pentagon from N, hexagon per certified F) on the Julia exact core (ADR 0012),
with negative/metamorphic/textbook-fixture suites. See `git log` up to the campaign start and
`prototype/README.md`.

## Phase 1 — the answer key, one by one (ranks 1–5 + rings)

353/353 AnyonWiki rings based-ring PROVED; 279 categorifications verified; closed loop A:
derived T fingerprints vs admitted external candidates — 83/83 historical
matches (`prototype/fixtures/db_roundtrip_julia_report.json`). Kac reference
recomputed locally (`prototype/fixtures/kac_reference.json`); the historically named
`verified_local_db` modular-signature index was built with per-source evidence
tags (`prototype/fixtures/verified_local_db.json`).

## Phase 2 — the frontier from N alone (ranks 8–9) and the second source

Solver-only frontier: 235 certified F-classes; the full hexagon sweep classified 4721 braidings
(0 timeout, 0 unresolved) — closed loop B
(`prototype/fixtures/hexagon_stage_b_first_close.json`,
`prototype/fixtures/hex_full_sweep.json`). Gannon–Höhn added as a genuinely
independent second source: 476/476 one-by-one grades
(`prototype/fixtures/gh_one_by_one_grades.json`), then the S-MATRIX-level
upgrade — full-S 7/7, row-0 68/1, D² 83/83
(`prototype/fixtures/gh_s_level.json`, commit `1658d63`).
The three-external-database signature ledger: 564 historical fingerprint rows
carried a status (`prototype/fixtures/union_ledger.json`). AnyonWiki and
Gannon--Hoehn--Yamauchi are online; Kac is a versioned local generated database.
The ledger is not an object union, and common-mode provenance affects
corroboration independence rather than source membership.

## Phase 3 — ranks 6–7 and the recognition wall (v1)

The r67 chain (710 categorifications): 523+ real verdicts, 176 INPUT_INCOMPLETE at the
recognition frontier; closed loop C v1: 56/56 unitary confirmed
(commit `963ad01`). First DISPROVED ever fired (16) — investigated one by one.

## Phase 4 — historical mismatch candidates (the bar's teeth)

- **Historical candidate #1** — AnyonWiki `FR_6_1_0_6`: the campaign measured
  hexagon residuals in the raw numerics
  (residual O(10) vs sibling floor ~1e-31), on 20/32 cats. The old
  DATA-INTERNAL interpretation based on shared F tables was too strong:
  different R assignments on one F table have separate compatibility
  obligations. Shared F does not exclude every possible reading convention.
  Exact source mapping, contradiction and independent replay remain required
  (`prototype/fixtures/corpus_finding_fr_6_1_0_6.json`, commits `423dd42` → convergence wave).
- **Historical candidate #2** — AnyonWiki `FR_7_1_2_12`: the campaign measured
  a pentagon disagreement in all four published rows
  (`prototype/fixtures/corpus_finding_fr_7_1_2_12.json`,
  commit `963ad01`).
- **Historical candidate #3** — Gannon–Höhn `3fieldsx`: the campaign found an
  `(h,d)` pairing disagreement and retained the source's own “missprint in
  RSW” note as supporting, not dispositive, evidence
  (`prototype/fixtures/gh_s_level.json`, commit `1658d63`).

## Phase 5 — the recognition upgrade and v2 (the widened window)

Degree ladder 8→16 + the any-conductor cyclotomic rung (commit `032f559`):
INPUT_INCOMPLETE 176 → 36 (the residual is the probe-certified deep-real frontier);
FR_5_1_0_10 closed (145/145). The v2 re-verify under committed budgeted parallel machinery
(honest TIMEOUT lane, commit `42c0e6b`; smallest-first ordering after the front-loaded-monster
lesson, commit `1d4394c` wave): closed loop C final — **120/120 unitary confirmed,
54 non-unitary beyond the DB, 0 contradictions**.

## Phase 6 — the attribution machinery fires BOTH ways

v2's 14 new historical `DISPROVED` rows were split mechanically: eight joined
candidate #1's mismatch pattern, while six had raw braided data that was
self-consistent (~1e-50) — a verifier-side false negative
(non-spherical pivotal: complex categorical dims on a non-self-dual pair). Fixed under the
rule-evolution gate: non-modular self-consistent braided data now CLASSIFIES, never DISPROVES
(commit `db8c216`,
`prototype/fixtures/verifier_finding_nonspherical_fr_7_1_2_11.json`). The strongest
calibration evidence of the campaign: the bar tests the verifier too, not only the corpus.

## Phase 7 — convergence (this record's snapshot)

Delta re-verify under the corrected rule; final historical v2 distribution:
**24 `DISPROVED` mismatch rows pending current v2 external-error
re-adjudication**, 136 UMTC, 54 MTC_nonunitary, 4 braided_nonspherical + 2 nonmodular,
36 deep-real, 8 TIMEOUT (one dense ring, resumable), 6 UNRESOLVED. Union ledger:
**REPRODUCED_BY_OURS 110/564** — split honestly by epistemic lane: **55 solver-lane (input =
N only: true independent reproduction) + 55 recognized-lane (their F/R verified + closed-loop;
the #50 production campaign upgrades these)** — 0 c-disagreements, every non-reproduced row
wall-annotated. Report regenerated (three pillars + findings + the both-ways calibration
bullet + the provenance split).

**Phase 8 — in-reach-unmatched to ZERO + the (G2)_3 multiplicity determination
(2026-07-22/23).** The Kac-Peterson determination station computed exact-margin WZW
modular data for (G2)_3 (max fusion multiplicity N = 2), flipping the union row to
NAMED_DEFERRED (out-of-window: multiplicity) — **IN_REACH_UNMATCHED went to 0** and the
union account closed with zero unaccounted (aggregate now 110 REPRODUCED + 454
NAMED_DEFERRED; provenance split 56 solver-lane + 54 recognized-lane after the wave's
re-attribution). Coverage audit GREEN. The union-ledger fixture note constant was later
corrected 16 -> 24 DISPROVED (accounting unchanged; ledger ticket AUD-11).

## What this campaign established

The campaign supplied strong regression evidence and caught errors on both the
corpus and verifier sides. A current universal verdict or no-leak statement is
not inferred from this historical snapshot. The next report is generated only
after the corrected semantic/completeness gates and a pinned, lossless E2E
clean-room restart close — see `docs/ROADMAP.md` §5.
