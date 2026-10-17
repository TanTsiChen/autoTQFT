A619 DECIDE reproduction

Read A619_DECISION.tex for the mathematical definition, two proofs of the
counterexample, the exact Casolo-Dolfi family calculation, and the literature
audit. final_message.txt is the short final response. No input is modified.

Run from this directory:
  source ~/miniforge3/etc/profile.d/conda.sh
  conda activate instrMCPdev
  python scripts/casolo_dolfi.py
  python scripts/verify_decision.py
  python scripts/psl2_extremal.py
  python scripts/check_equalities.py
  python scripts/audit_artifacts.py

The constructor uses SymPy isprime only to filter candidates. Primality is
certified independently by Pocklington witnesses in verify_decision.py, which
does not import the constructor. It also performs the independent Sylow-based
upper-bound check on all complement zero-pattern types. Its small control-group
character computations import the supplied exact_groups.py with bytecode
disabled. The large groups are treated structurally, never enumerated.

Main exact data:
  results/counterexample.json       Complete 29/13 group and prime certificate
  results/cd_literal_n3.json        Literal 289/114 source construction
  results/cd_asymptotic.json        Parameter values, n=3,...,10
  results/verification.json         Independent verification and small spectra
  results/psl2_extremal.json        Character example becomes (14,10) in its double
  results/equality_checks.json      Frobenius doubles and SU(3)_3
  results/input_hashes_before.json  Read-only input manifest
  results/literature_audit.json     Sources and levels of verification

Literature downloads and retrieval metadata are in results/literature/.
The key sources are cd1996.pdf, character_paper.pdf, and natale_pacheco.pdf.
The recent Bettio paper and its corrigendum were verified bibliographically,
but their mathematical text was not retrieved. Their asserted universal bound
is not used. The proved coefficient-3 upper bound in the manuscript is for
metanilpotent doubles, from the retrieved 1996 theorem.

Retrieve an additional source reproducibly with:
  python scripts/fetch_literature.py NAME URL
PDF-to-text conversion uses the installed pdftotext executable. Downloads are
not needed to rerun any mathematical verification.

The installed MiKTeX pdflatex process timed out after 20 seconds without
output. A619_DECISION.tex is delivered as source; no successful PDF build
is claimed. Its environments and references are checked by audit_artifacts.py.
The compiler attempt is recorded in results/tex_build.json and tex_build.log.
