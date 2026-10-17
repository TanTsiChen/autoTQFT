# Reproducing the round-6 search

Run from this directory. Every Python computation uses the requested environment:

```bash
source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
python scripts/build_corpus.py
python scripts/check_cards.py
python scripts/quantum_and_products.py
python scripts/verify_outputs.py
```

Dependencies are Python, NumPy and SymPy, already installed in `instrMCPdev`.
No network, GAP, Sage, external character-table package, or numerical
eigenvalue rounding is required. Each script uses assertions for exact
mathematical consistency, and writes stage outputs before proceeding.
The group and ring inputs are not modified.

`CARDS.md` is the 19-card ledger; `FLAGSHIP.tex` gives the failed-search
decision, the unqualified prime-support question, full proofs of the two
corollaries, and the twisted-double indicator counterexample. It deliberately
does not label the remaining question SURVIVES.

To build the typeset decision document:

```bash
source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
pdflatex -interaction=nonstopmode -halt-on-error -output-directory results FLAGSHIP.tex
pdflatex -interaction=nonstopmode -halt-on-error -output-directory results FLAGSHIP.tex
```

The two passes resolve internal cross-references. They are optional for
replaying the exact arithmetic. A successful run writes `results/FLAGSHIP.pdf`.
In this session the installed MiKTeX executable produced no output or log
and was interrupted. No PDF build is claimed; the delivered TeX received
static environment, brace, and cross-reference checks.

The scripts have these responsibilities:

| File | Responsibility |
|---|---|
| `scripts/exact_groups.py` | Group tables, conjugacy classes, subgroups/quotients, degree spectra, double/electric/magnetic wall spectra |
| `scripts/build_corpus.py` | 306 explicit presentations; exact associativity and commuting-triple checks; family formulas; 163 electric walls, 31 magnetic walls, 517 sequential children; 15 McKay comparisons |
| `scripts/check_cards.py` | 115 based-ring checks; exact cyclic cocycle identities and indicators; all 19 card records; independent parity fiber counts; input hash check |
| `scripts/quantum_and_products.py` | Exact D4 level-2 and SU3 level-3 Weyl dimensions; 4,278 support-pattern product tests and arbitrary-product certificates; 136 cyclic twisted doubles |
| `scripts/verify_outputs.py` | Output completeness, data/ledger consistency, exact spectrum checks, and unchanged input manifest |

The character-degree algorithm forms the integer matrix of the central group
algebra element `sum_[x,y] [x,y]` in the conjugacy-class-sum basis. Its exact
eigenvalues are `|G|² / chi(1)²`. Their multiplicities give the degree histogram.
This differs from the supplied floating-eigenvector character routine.
Ranks of doubles are independently checked by commuting triples; five PSL
and five symmetric-group formula overlaps are checked against explicit groups.

Important data files:

| Results file | Scope |
|---|---|
| `groups.json` | Explicit groups, Rep and double spectra, class sizes and element orders |
| `formula_groups.json` | PSL(2,q) formulas, symmetric hook degrees, separately labelled recalled sporadic degree lists |
| `classical_frobenius.json` | Root counts and divisibility for each explicit group through its exponent |
| `walls.json`, `magnetic_walls.json`, `condensations.json` | Constructed untwisted wall and local-child spectra |
| `indicators.json`, `twisted_abelian.json`, `twisted_cyclic.json` | Exact cocycle/indicator or projective-degree calculations |
| `parametric.json`, `parity_fiber_certificate.json` | Large-power tests, formulas, independent hom-count certificates |
| `mixed_products.json` | Two-simple prime-cover certificates and 4,278 mixed-product tests |
| `ring_checks.json`, `ring_counts.json` | N-only checks; 28 integral spectra among 115 rings, without categorification claims |
| `cards.json`, `coverage.json`, `verification.json` | Machine-readable verdicts, actual coverage and arithmetic verification |
| `literature_access.json` | Failed retrievals and their precise limitations |

There are 296 presentations of order at most 60, including all 102 abelian
isomorphism types in that range. Presentations are not deduplicated up to
isomorphism, and the nonabelian catalogue is **not exhaustive**. The 69 PSL
formula records are not 69 independent character-table reconstructions.
Sporadic degree lists were recalled and checked for their degree-square sums;
no primary sporadic table or sporadic double was independently verified.

All finite decisions use integer, rational, finite-field or algebraic arithmetic.
Existence of the named categories uses standard constructions. No arbitrary
F/R solve, formal proof-assistant run, or full associator classification is
claimed. The mathematical arguments in `FLAGSHIP.tex` cover the stated infinite
families; large finite powers alone do not prove those arguments.

`results/input_hashes.json` records all 24 supplied files before work began.
The verification scripts compare their final SHA-256 hashes with that manifest.
Fresh literature searches failed DNS or browser authentication, so no novelty
claim is made. The missing parts of the mandatory gauntlet are explicit.
