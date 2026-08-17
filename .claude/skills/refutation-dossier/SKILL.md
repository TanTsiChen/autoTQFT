---
name: refutation-dossier
description: The escalation ladder for any mismatch against an external corpus - self-suspicion checklist, data-internal contradiction search, convention sweep, confidence grading, dossier emission. Use BEFORE drafting any claim that external data is wrong; refuting external data is the project's heaviest claim class.
---

# Refutation epistemics, executed

Owner: docs/ROADMAP.md §2 "REFUTATION EPISTEMICS". The prior: external DBs are highly
reliable; on ANY mismatch the FIRST hypothesis is OUR-side error (parse / convention /
recognition / checker — FR_7_1_2_11, our caught false-negative, is the standing proof). The
ladder runs at judgment time, to exhaustion, with recorded artifacts, BEFORE a refutation may
even be drafted.

## The ladder

1. **Self-suspicion checklist** (record each step's artifact):
   - re-parse the source data independently; diff against what the pipeline consumed;
   - re-check the declared convention mapping (basis order, dual convention, F/R index
     order, gauge); sibling rings that PASS under the same mapping are the control;
   - re-run recognition (is the algebraic reconstruction of their numerics faithful? check
     residuals vs sibling-pass controls);
   - suspect the checker: does the same rung pass its fixture battery
     (`python3 prototype/run_manifest.py`)?
2. **Bind the exact claim**: identify the pinned source bytes, source-local
   record, precise field or relation, the source's actual assertion, and the
   exact theorem or identity that would contradict it. Absence, failed parsing,
   failed recognition, a bounded miss, or a disagreement under one mapping is
   not an external-error proposition.
   A source Boolean `false` is itself only a source-negative assertion. It is
   not a mathematical nonexistence certificate and does not establish that the
   source is correct or wrong. If the project needs a terminal negative, bind
   the separate validation-derived exact certificate required by ADR 0045.
3. **Complete the acquisition and interpretation audit**: source/version,
   parser, normalization, entity resolution, every admissible convention,
   solver, and checker must each carry a terminal artifact. A finite
   convention sweep is adequate only when the dossier proves that the list is
   complete for the bound claim.
4. **Replay independently**: a second implementation with a distinct parser or
   canonicalization path and arithmetic/checking kernel must recompute the
   exact nonzero residual or contradiction. Repeating the same implementation
   in another process is not independent replay.
5. **Data-internal contradiction search**: a source-internal inconsistency
   (for example, byte-identical F data paired with mutually incompatible R
   claims under one source convention) can support
   `REFUTED_DATA_INTERNAL`, but it still binds the exact identity, source
   record, controls, and independent replay.
6. **Cause analysis**: a typo, pairing slip, or repeated upstream-generator
   defect is strong supporting evidence, not a logical prerequisite. A
   systematic error may be claimed only when the same exact theorem/replay
   standard closes. Diffuse disagreement defaults to
   `DISPUTED_UNRESOLVED`, even when no our-side bug has been found.

## Grades and routing

The current strong grades are `REFUTED_DATA_INTERNAL` and
`REFUTED_THEOREM_REPLAYED`. `DISPUTED_UNRESOLVED` is accepted as an honest
non-release outcome. Historical `REFUTED-CONVENTION-ROBUST` and
`REFUTED-AS-PARSED` rows are not grandfathered: they must migrate to the v2
contract or remain unresolved. A human cannot supply missing proof at review;
that would demonstrate that the dossier was incomplete.

## The dossier (`external-error-dossier@v2`)

The mechanical contract is
`prototype/schemas/external_error_dossier_v2.schema.json`, enforced by
`prototype/external_error_dossier.py`. It binds the source snapshot, record,
claim paths, exact primary contradiction, independent replay, complete audit
matrix, controls, review events, and `database_wide=false`. Numeric residuals
may be diagnostic but cannot carry the theorem claim. A typo-cause block, when
present, records `logical_prerequisite=false`.

The historical emitters `prototype/corpus_finding_fr6106.py` and
`prototype/corpus_finding_fr71212.py` produce calibration evidence only. Their
v1 rows require an explicit v2 migration; do not relabel or hand-edit the old
fixture. Source rows and every dossier outcome live in the validation annex
permanently. Only a strong v2 dossier with a terminal `HUMAN_EXPERT`
confirmation event is release-facing, and its claim scope never exceeds the
named source version, record, field, or relation. Record the review outcome in
the ledger and the source-row annotation.
