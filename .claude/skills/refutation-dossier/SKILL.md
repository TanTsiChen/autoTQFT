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
2. **Data-internal contradiction search**: can the source be shown inconsistent with ITSELF,
   convention-free (e.g. byte-identical F between a passing and a failing sibling)? That is
   the top grade: REFUTED-DATA-INTERNAL.
3. **Convention sweep** (`prototype/convention_sweep.py` — the station): the violated
   equations must fail under EVERY swept conventional variant for
   REFUTED-CONVENTION-ROBUST.
4. **Typo-signature test**: a real refutation is localized at CAUSE level (one value, one
   pairing, one upstream script slip replicating over a family). Diffuse systematic
   disagreement defaults to "disputed, undecided — suspected our-side" EVEN IF no our-side
   bug was found.

## Grades and routing

REFUTED-DATA-INTERNAL > REFUTED-CONVENTION-ROBUST > AS-PARSED. AS-PARSED is NOT a refutation
verdict: it must be escalated through steps 2-3 at judgment time; whatever cannot climb to
the top two grades is machine-classified "disputed, undecided" into the unresolved register —
never left as "refuted" for a human to finish.

## The dossier (refutation-dossier@v1)

Machine-generated, one per refutation: judged data + sha, declared convention mapping, the
violated equation instances with all substituted values, residual magnitudes vs sibling-pass
controls, recognition certificates, the swept variants. Reference emitters:
`prototype/corpus_finding_fr6106.py`, `corpus_finding_fr71212.py`. Refuted rows + dossiers
live in the annex permanently (never deleted); the human expert review at the genesis gate
CONFIRMS strong-grade dossiers — if that review has to complete the work, that is itself a
process defect. Record the outcome in the ledger and the union ledger's row annotation.
