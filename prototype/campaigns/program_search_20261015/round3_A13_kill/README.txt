A13 counterexample artifacts

Read A13_PROOF_OR_KILL.tex for the full proof. A13 is false at genus one
for an actual index-two electric condensation of finite-group doubles.
All supplied inputs are read-only.

Reproduce the computation from this directory:

  <conda init script>
  conda activate <local-python-env>
  python scripts/fiber_double.py
  python scripts/verify_certificate.py

scripts/fiber_double.py counts homomorphisms from pi_1(Sigma_g) x Z into
the dihedral group of order 40, for g=1,2, grouped by their composite
to C2. A fiber-product identity determines the large counterexample.
results/fiber_double_certificate.json records every sector count, the
exact four moments, cross-product, and the exponent prefix.

The TeX file explicitly specifies the modular data and branching matrix.
Their validity follows from the proved uniform finite-group construction;
the enormous matrices are not expanded or approximated numerically.

scripts/verify_certificate.py verifies the closed counting formulas and
symbolic identities and records input hashes. It also directly enumerates
the group G_2 of order 800 and computes both double moments from its
centralizer commutator histograms, without using the fiber-product formula.
Those independent counts are in results/fiber_square_check.json.
The passing audit is in results/audit.json.

FINAL_RESPONSE.txt is the requested interruption-safe response draft.
Static TeX checks pass. PDF compilation and Lean verification are not claimed.
