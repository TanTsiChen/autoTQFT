# Thread A: laws for physical constructions

This directory contains a research search, not a theorem certification. The immutable
`inputs/` directory contains the previous exemplar and an N-only fusion-ring canon.
The new corpus separates realized categories, recorded operation data, and formal
ring candidates. A ring passing a test is never counted as a categorical example.

Research records are written incrementally to `CARDS.md`, `FLAGSHIP.tex`, and
`results/`. Exact scripts will live in `scripts/`. All Python runs use:

```bash
<activate the local Python environment>
```

Reproduce the current corpus with `python scripts/build_corpus.py`, the independent
ring audit with `python scripts/check_rings.py`, and the additional gauging tests with
`python scripts/stress_gsd.py`. Then run `python scripts/special_tests.py`,
`python scripts/certify_genera.py`, `python scripts/run_cards.py`,
`python scripts/export_evidence.py`, and `python scripts/audit_results.py`.
Run these commands from this directory after activating
the environment above. SymPy 1.14 and Python 3.11 were used.

`scripts/exact.py` implements exact cyclotomic quotient arithmetic. A field element
printed as a polynomial in `z` means `z = exp(2*pi*i/n)`, where the JSON record gives
`n`. Equality and integral genus dimensions are checked in the quotient field;
floating-point estimates are not used to certify a pass.

The corpus includes SU(2) levels 1–32, odd-level SO(3), selected SU(3) levels,
Fibonacci/Yang–Lee, eight Ising structures, TY categories, small finite-group
representation categories and doubles, cyclic twisted doubles, metaplectic
gaugings, ADE and conformal-embedding algebras, products, and separate exotic
dimension controls. Higher SU(N) simple-current and permutation-gauging tests
are recorded separately. The ADE list includes A (trivial), bosonic D, E6, E8;
the E7 modular invariant is not misidentified as a new connected étale extension.

Known-category provenance is not an independent F/R reconstruction. Explicit
pointed cocycles have their pentagons checked. Recorded WZW, centre, and extension
data use standard existence results. Missing confined dimensions are null, and
N-only rings never enter a category evidence count. The results are a test corpus,
not a classification of all constructions in any of these families.

`results/all_genus_certificates.json` is stronger than a finite genus scan: for each
operation, `scripts/certify_genera.py` certifies the growth-ratio inequality for all
integer genera at least one. It expands the cross product as an exponential sum,
bounds the negative tail by its largest base, and checks the remaining finite prefix.
`scripts/real_cyclo.py` certifies signs by rational intervals for the largest real
root of the real cyclotomic polynomial. No numerical sign guesses are used. The
current corpus needs at most two prefix checks per operation. This proves the
inequality for these recorded spectra, not for all categories or all condensations.

The retained candidates are provisional. The literature audit in
`results/literature.json` does not establish novelty. A19 is a universal extension
of Natale's known theorem; all its current examples are already covered by that
theorem. A13 has stronger original computational evidence, but its relation to a
pre-existing named open problem remains unresolved. Neither is advertised as a
fully qualified new flagship.

The requested source document is `FLAGSHIP.tex`, with generated evidence appendices
in `results/`. An optional PDF compilation through the installed MiKTeX stalled
without output and was terminated; no compiled PDF is claimed. TeX environments
and included file paths are checked by the audit. This does not replace compilation.
