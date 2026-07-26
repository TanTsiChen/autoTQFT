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
> regenerations under the theory audit.

## Phase 0 — instrument building (pre-campaign)

The exact checker ladder (based ring → pentagon+M1 → hexagons → modular CLASSIFIER, ADR 0011)
and the solver (pentagon from N, hexagon per certified F) on the Julia exact core (ADR 0012),
with negative/metamorphic/textbook-fixture suites. See `git log` up to the campaign start and
`prototype/README.md`.

## Phase 1 — the answer key, one by one (ranks 1–5 + rings)

353/353 AnyonWiki rings based-ring PROVED; 279 categorifications verified; closed loop A:
derived T fingerprints vs admitted external candidates — 83/83 historical
matches (`fixtures/db_roundtrip_julia_report.json`). Kac reference recomputed
locally (`fixtures/kac_reference.json`); the historically named
`verified_local_db` modular-signature index was built with per-source evidence
tags (`fixtures/verified_local_db.json`).

## Phase 2 — the frontier from N alone (ranks 8–9) and the second source

Solver-only frontier: 235 certified F-classes; the full hexagon sweep classified 4721 braidings
(0 timeout, 0 unresolved) — closed loop B (`fixtures/hexagon_stage_b_first_close.json`,
`fixtures/hex_full_sweep.json`). Gannon–Höhn added as a genuinely independent second source:
476/476 one-by-one grades (`fixtures/gh_one_by_one_grades.json`), then the S-MATRIX-level
upgrade — full-S 7/7, row-0 68/1, D² 83/83 (`fixtures/gh_s_level.json`, commit `1658d63`).
The 3-source signature ledger: 564 historical modular rows carried a status
(`fixtures/union_ledger.json`).

## Phase 3 — ranks 6–7 and the recognition wall (v1)

The r67 chain (710 categorifications): 523+ real verdicts, 176 INPUT_INCOMPLETE at the
recognition frontier; closed loop C v1: 56/56 unitary confirmed
(commit `963ad01`). First DISPROVED ever fired (16) — investigated one by one.

## Phase 4 — the findings (the bar's teeth)

- **Corpus finding #1** — AnyonWiki `FR_6_1_0_6`: hexagon violations in the RAW numerics
  (residual O(10) vs sibling floor ~1e-31); finalized at 20/32 cats with the DATA-INTERNAL
  proof (passing/failing siblings share byte-identical F-tables)
  (`fixtures/corpus_finding_fr_6_1_0_6.json`, commits `423dd42` → convergence wave).
- **Corpus finding #2** — AnyonWiki `FR_7_1_2_12`: the ring's ENTIRE published data (4 cats)
  violates the pentagon in the raw numerics (`fixtures/corpus_finding_fr_7_1_2_12.json`,
  commit `963ad01`).
- **Corpus finding #3** — Gannon–Höhn `3fieldsx`: the (h,d) pairing inverted (their own
  "missprint in RSW" note harvested mechanically) — caught by the S-level lane
  (`fixtures/gh_s_level.json`, commit `1658d63`).

## Phase 5 — the recognition upgrade and v2 (the widened window)

Degree ladder 8→16 + the any-conductor cyclotomic rung (commit `032f559`):
INPUT_INCOMPLETE 176 → 36 (the residual is the probe-certified deep-real frontier);
FR_5_1_0_10 closed (145/145). The v2 re-verify under committed budgeted parallel machinery
(honest TIMEOUT lane, commit `42c0e6b`; smallest-first ordering after the front-loaded-monster
lesson, commit `1d4394c` wave): closed loop C final — **120/120 unitary confirmed,
54 non-unitary beyond the DB, 0 contradictions**.

## Phase 6 — the attribution machinery fires BOTH ways

v2's 14 new DISPROVED were split mechanically: 8 more corpus errors (finding #1's family 3)
vs 6 whose raw braided data is SELF-CONSISTENT (~1e-50) — a verifier-side FALSE NEGATIVE
(non-spherical pivotal: complex categorical dims on a non-self-dual pair). Fixed under the
rule-evolution gate: non-modular self-consistent braided data now CLASSIFIES, never DISPROVES
(commit `db8c216`, `fixtures/verifier_finding_nonspherical_fr_7_1_2_11.json`). The strongest
calibration evidence of the campaign: the bar tests the verifier too, not only the corpus.

## Phase 7 — convergence (this record's snapshot)

Delta re-verify under the corrected rule; final v2 distribution: **24 DISPROVED (all proven
corpus errors)**, 136 UMTC, 54 MTC_nonunitary, 4 braided_nonspherical + 2 nonmodular,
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
