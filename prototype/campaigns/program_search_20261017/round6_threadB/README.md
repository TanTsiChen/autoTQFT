# Reproducing the round-6 symmetry search

All new files are in this directory; `inputs/` is read-only source material.
`CARDS.md` is the research ledger, `FLAGSHIP.tex` will contain the qualification
decision and the most informative candidates, and `results/` contains exact
machine-readable evidence. No separate summary Markdown file is generated.

Run every Python verification in the required environment:

```bash
source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
python scripts/run_exact.py
```

The runner checks the 24 input hashes, writes deterministic JSON evidence,
and asserts exact cocycle, subgroup, fusion, and conformal-weight identities.
`scripts/symmetry_exact.py` covers pointed anomalies, module ranks, ADE graphs,
minimal models, compact bosons, lattice and permutation CFT construction inputs.
`scripts/group_exact.py` builds the finite-group tables and checks electric and
magnetic children and equivariant walls. Arithmetic uses integers, fractions,
and symbolic radicals; matrix entry bounds exclude integer overflow.

Finite computations, categorical construction inputs, all-parameter arguments,
and unperformed tests are distinguished in the ledger. There is no GAP/SmallGroups
or Sage executable, so the 305 presentations are not an exhaustive small-group
census. The orbifold VOAs and ADE module categories are cited constructions,
not outputs of a new F-symbol or vertex-algebra solver.

`scripts/card_certificates.py` binds every card to its counterexample and lists
the categorical or CFT construction needed to interpret the arithmetic.
`results/morita_phase_counts.json` independently compares both sides of the
Fourier-dual family. `results/products_fibers.json` includes all-parameter
arguments as well as the enumerated prefix. `results/literature_access.json`
records the unsuccessful external retrieval attempts; it is not a successful
literature search. `results/validation.json` records the replay environment
and the input integrity check.

To compile the requested TeX report when a TeX installation is available:

```bash
source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
python -c 'from pathlib import Path; Path("results/tex").mkdir(exist_ok=True)'
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=results/tex FLAGSHIP.tex
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=results/tex FLAGSHIP.tex
```

In this session, the installed MiKTeX engine produced no output or PDF and was
interrupted. TeX received static checks for balanced braces/environments and
resolved citation/reference keys; no successful PDF build or visual inspection
is claimed. These results are in `results/artifact_validation.json`.

No card is marked SURVIVES. The report records a completed failed search,
with the flagship research objective still unresolved. In particular, the
quadratic-anomaly vacuum formula is a standard-theory consequence and the
spectral-budget candidate is false.
