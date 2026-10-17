Round 8, thread B: construction-routine search

Decision: no qualified flagship. CARDS.md contains 17 complete cards:
11 REFUTED, 5 KNOWN, 1 UNRESOLVED. FLAGSHIP.tex records the decision,
the unqualified eight-integral-extension question (B816), its reduction,
the gauntlet, and a standard-theory negative counting result (B802).

Input files in inputs/ are read-only. New scripts and machine-readable output
belong in scripts/ and results/. No summary Markdown file is generated.

Reproduce arithmetic and group calculations:
  source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
  python scripts/exact_routines.py
  python scripts/group_corpus.py > results/group_run.log
  python scripts/verify_results.py

Optional TeX compilation attempt (30-second timeout per pass):
  python scripts/check_tex.py
The installed pdflatex timed out before producing output. FLAGSHIP.tex passed
static environment, brace and bibliography checks; no compiled PDF is claimed.
The attempted build is recorded in results/tex_validation.json.

Python, SymPy and NumPy are used; no GAP, Sage, floating character recovery,
or network access is required for these calculations. Every constructed group
table is checked on all associativity triples. Formula checks independently
verify the double ranks of the abelian, dihedral, dicyclic, affine, and
extraspecial families. The group corpus is NOT exhaustive SmallGroups data.

Important outputs:
  results/exact_checks.json: exact arithmetic run status
  results/verification.json: independent formula and deliverable checks
  results/cyclic_doubles.json: 1,829 cyclic twisted-double calculations
  results/type_iii.json: full cocycle/slant/radical certificate
  results/fractionalization_obstructions.json: counts and integral bar cycles
  results/group_corpus.json: 165 presentations, 1,478 walls, 379 quotients
  results/ring_audit.json: all 115 N-only rings and the TY(C6) witness
  results/arbitrary_power_checks.json: all-k formulas and exact sample integers
  results/output_count_bounds.json: cohomology/Morita output-count bounds
  results/input_manifest.json: hashes of all 28 read-only input files
  results/literature/: retrieved primary PDFs, extracted text, search captures

The categorical existence/classification/nonexistence theorems used by the
scripts are stated and cited in CARDS.md and FLAGSHIP.tex; their proofs are
not claimed to be computer verified. In particular B816's known range already
includes all categorical examples tested. Its universal novelty and smallest
open case were not established. The TY(C6) witness is a real fusion category
but has no braiding, so it is not a modular counterexample.

The primary-source search was targeted, not exhaustive. Google/other failed
or irrelevant search responses are retained as access limitations, not treated
as evidence of novelty. No summary Markdown file was generated.
