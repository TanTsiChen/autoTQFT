Round 9 / thread A: structural fusion-category search

Decision: no flagship qualifies. The twelve-card ledger gives the statements,
named-problem consequences, novelty verdicts, proofs/refutations, specialization
audit, gauntlet scope and significance ranking. The fixed pre-test verdicts are in
results/literature/pretest_verdicts.json; later findings can strengthen or
correct them, and are recorded in CARDS.md.

CARDS.md is the research ledger. TODO.md tracks completed stages. Downloaded
papers, full-text extracts, and retrieval logs belong in results/literature/.
The supplied inputs/ directory is read-only and must not be modified.

All Python commands and tests use:
  source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
  python scripts/exact_checks.py
  python scripts/gauntlet_checks.py

The first command checks the A902 Tambara-Yamagami counterexample, the A911
A5 algebra obstruction, the braid certificates, all 115 supplied rings, and
twelve stretched HI rings. The second checks all 1,830 cyclic H^3 classes for
orders up to 60 using exact exponent formulas, and records analytical coverage.
These commands need no network. They must be run from this directory.

Literature acquisition is separate from exact verification:
  python scripts/network_probe.py
  python scripts/literature_audit.py
  python scripts/fulltext_index.py

The saved follow-up logs record the additional citation-chasing requests;
re-running the initial search script does not repeat all follow-up requests.
Search results change over time. Primary PDF and full-text files are retained.
pdftotext was used for extraction. The unrelated PDF retrieved under the
mistaken name fibonacci_quantum.pdf is explicitly excluded in the literature
log; nayak_review.pdf is the actual Fibonacci/Ising reference.

Principal result files:
  results/ty_exponent_counterexample.json
  results/a5_algebra_counterexample.json
  results/braid_counterexamples.json
  results/ring_screen.json
  results/stretched_rings.json
  results/near_group_dimensions.json
  results/twisted_cyclic.json
  results/gauntlet_scope.json
  results/verification.json

Categorical inputs (not proved by the scripts): Jordan-Larson dimension-18
classification, ENO Morita invariance of integrality, GNN center twists,
Davydov etale-algebra classification, and the cited braid-image results.

The input hash manifest covers all 30 supplied files. There is no FLAGSHIP.tex,
because none of the unresolved proposals meets the requested novelty,
significance and full-gauntlet requirements. No TeX compilation is applicable.

No numerical or based-ring observation alone certifies a fusion category.
An unavailable literature source is a recorded gap, not a negative search result.
No summary Markdown file is generated.
