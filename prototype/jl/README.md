# Julia/Oscar verifier

The exact-arithmetic verifier engine. Chosen over sympy/Sage after a layered benchmark: building a
primitive-element number field for the degree≥3 F-symbol frontier stalls in BOTH sympy
(`primitive_element`) and Sage (`number_field_elements_from_algebraics`) at >200s, while Hecke's
`compositum` builds it in ~0.5s and Nemo/Calcium `QQBar` decides `iszero` exactly. The engine is
UNTRUSTED (propose/verify); Lean stays the E4 apex; sympy is kept as an independent E3 cross-check.

## Files
- `src/Exact.jl` — algebraic-number core: rebuild each F/R value as a Nemo `QQBar` from its integer
  minimal polynomial + numeric value (roots + nearest-selection), exact `iszero`.
- `src/Verify.jl` — the ladder: `verify_fusion_category` (pentagon), `verify_braided` (hexagon),
  `verify_modular` (S/T, modularity, admissibility, central charge), all exact over `QQBar`.
- `verify_batch.jl` — verify every spec in a directory (used by `../db_verify_julia.py`).
- `Project.toml` / `Manifest.toml` — the pinned environment (Nemo/Hecke/Calcium via FLINT), for
  reproducible certificates.
- Input: JSON specs from `../export_spec.py` (Python recognition → {rat} | {minpoly, re, im} per symbol).

## Setup (once)
```
julia --project=. -e 'using Pkg; Pkg.instantiate()'   # fetches the pinned Nemo/Hecke/JSON
```

## Run
Single spec:
```
julia --project=. -e 'include("src/Verify.jl"); using .Verify; println(verify_modular("spec.json"))'
```
Whole corpus over a rank range (export + verify + aggregate):
```
python3 ../db_verify_julia.py 1-5 /path/to/batch_dir      # ANYONWIKI_DIR must be set
```
