# Replaying the round-4 search

All input files are read-only. New code lives in `scripts/`, exact certificates
and machine-readable coverage records in `results/`. The research ledger is
`CARDS.md`; statements and limitations belong in `FLAGSHIP.tex`.

The completed ledger has 19 cards: 12 refuted, 4 known/direct corollaries,
2 trivial at ring level, and one provisional survivor. No certified-new
flagship is claimed. The survivor is an exponential rank–dimension bound;
the report states its precise scope and unresolved qualification gaps.

Run Python only in the requested environment:

```bash
<conda init script> && conda activate <local-python-env>
python scripts/search.py
python scripts/deeper_checks.py
python scripts/schur_ring.py
python scripts/audit_records.py
```

The supplied `dg_maxmult.py` uses floating-point eigenvectors and rounding.
Its numerical outputs will not be represented as exact certificates here.
The new corpus uses integer group operations, integer partition counts,
exact algebraic arithmetic and explicit finite combinatorial witnesses.

`search.py` checks explicit groups and walls and also certifies all group
orders through 60 without needing the SmallGroups database. The latter is a
necessary class-equation bound, followed by exact rank lower bounds; it is
not an enumeration of all isomorphism classes. Symmetric-group double ranks
come from the Euler product with exponent `sigma_1(j)`. Large exponents are
compared without allocating the corresponding enormous integers.

The main outputs are:

- `groups.json`, `electric_walls.json`, `magnetic_walls.json`: 128 explicit
  presentations, 1,481 electric walls and 455 magnetic walls.
- `all_orders_through_60_bounds.json`: class-equation certificates covering
  every order through 60, including groups not explicitly constructed.
- `fiber_patterns.json`: commuting-pair/triple sector counts for five fiber
  families, exact high-power evaluations, and all-power tail cutoffs.
- `sequential_condensations.json`: four nonabelian chains and one compatible
  twisted chain.
- `a13_independent_replay.json`, `s6_wall_replay.json`: independent exact
  replay of the two earlier failure mechanisms.
- `schur_frobenius_ring.json`: an integral rank-7 ring passing the checked
  Frobenius/Schur conditions but violating the candidate.
- `validation.json`, `manifest.json`, `literature.json`: artifact checks,
  hashes, and the scope of the literature inspection.

`deeper_checks.py` and `schur_ring.py` build the second-stage certificates;
`audit_records.py` should run last to refresh the manifest and validate links,
card counts, JSON, and TeX environments/references/citations. Its literature
step uses optional local primary-source paths; unavailable papers on another
machine are reported as unavailable, not silently treated as inspected.

The 115 supplied based rings are rechecked for unit, dual and associativity.
Dimension comparisons use exact algebraic values, rational Collatz bounds or
integer row-sum bounds. They are exclusively ring-level controls.

External literature access was attempted: `curl` could not resolve arxiv.org,
and the browser tool returned `unsupported Codex auth method: apikey`.
Locally cached primary TeX sources were subsequently found and searched,
including arXiv:1910.12059, 2102.13239, 1208.1500, 1512.04288, 1906.07397 and
2609.25185. Their relevant passages were inspected. The checked literature is
still narrow, particularly for effective rank bounds and exceptional Morita
partners. Novelty is unestablished.

Only the TeX source is delivered. The available MiKTeX engine produced no
output and was interrupted; no successful PDF build is claimed. Static TeX
checks passed. This does not affect the completed exact arithmetic runs.
