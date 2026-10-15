# Reproducing the Thread B experiments

The research ledger is `CARDS.md`; the mathematical deliverable is
`FLAGSHIP.tex`. Exact machine-readable fixtures and test tables belong in
`results/`, and their generators in `scripts/`. Inputs are never modified.

All Python execution and testing uses:

```bash
<activate the local Python environment>
python scripts/run.py
python scripts/audit.py
python scripts/tex_tables.py
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=results FLAGSHIP.tex
```

The runner writes every card table to `results/B01.json`, etc., and regenerates
`CARDS.md`. Run it from any directory. It requires Python and SymPy, and uses
`QQ.cyclotomic_field`, integer tensors, and rational twist exponents. A displayed
polynomial in `z` uses the primitive root specified by `cyclotomic_order` in its
record. `*_polynomial` lists encode coefficients in descending degree.

`scripts/exact.py` supplies exact fields and exhaustive based-ring checks.
`scripts/corpus.py` builds SU(2), SU(3), SO(3), Ising, pointed, representation,
double, and algebra fixtures. SU(3) fusion is computed using Gelfand--Tsetlin
weight multiplicities and affine Weyl reflections, independently of the input
canon. ADE boundary restrictions are reconstructed from the E6/E8 adjacency
nimreps. The SU(3) level-5 restriction matrix is factored and checked against the
Gram matrix of its known conformal-embedding algebra.

The main outputs are:

- `categories.json`: named category invariant data and available fusion tensors.
- `operations.json`: algebras, local sectors, confined sectors and branching.
- `pointed_inputs.json`: complete cyclic group 3-cocycles and pentagon checks.
- `tambara_yamagami.json`: defining bicharacters, Fourier associator blocks,
  fusion tensors, and canonical center-boundary data.
- `ring_canon_checks.json`: all 115 input rings checked without asserting
  categorification.
- `flagship_evidence.json`: every candidate input, including exclusions.
- `thermal_evidence.json`: the stronger B23 layer-count prediction, its exact
  eighth-power charge, and a witnessing algebra for every in-domain input.
- `coverage.json`: exact counts and explicit unimplemented parts.
- `literature.json`: actual search coverage and bibliographic anchors.

`scripts/audit.py` independently checks quantum-group fusion against exact
Weyl-character modular matrices and checks the E5/E6/E8 modular intertwiners.
`scripts/tex_tables.py` includes the entire thermal evidence table in the TeX
deliverable. On a working TeX installation, the optional PDF command writes
`results/FLAGSHIP.pdf`. The installed MiKTeX engine stalled without output in
this session and was interrupted; no PDF was produced. See
`results/tex_build_status.json`. The requested `.tex` and its generated table
inputs are delivered; compilation is not claimed.

These are **invariant-level computations in categories whose existence comes
from standard constructions**, not a general F/R reconstruction or category
validator. Only the cyclic pointed inputs include complete associators. TY
checks one Fourier F block, and the exotic controls use only known fusion rings
and dimensions. SU(3) level 9 includes local embedding blocks but not every
confined sector. No positive test lies outside currently known
weakly group-theoretical families. Duplicate presentations are controls, not
independent evidence for the universal conjecture.

Literature checking is a targeted review, not an exhaustive novelty certificate.
No file under `inputs/` is modified. `CARDS.md` is the requested full experimental
ledger; no separate summary Markdown is generated.

The final search has 23 cards. B23 is the strongest surviving formulation;
B14 is its weaker consequence. Neither is a certified-new discovery. Both are
explained on the tested families by known Witt/core theory, and the universal
claim is reduced explicitly to a weakly-integral Witt-containment question.
