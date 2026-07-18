# Julia/Oscar verifier (Phase 0)

The exact-arithmetic verifier engine. Chosen over sympy/Sage after a layered benchmark: building a
primitive-element number field for the degree≥3 F-symbol frontier stalls in BOTH sympy
(`primitive_element`) and Sage (`number_field_elements_from_algebraics`) at >200s, while Hecke's
`compositum` builds it in ~0.5s and Nemo/Calcium `QQBar` decides `iszero` exactly. Engine is
UNTRUSTED (propose/verify); Lean stays the E4 apex; sympy is kept as an independent E3 cross-check.

- `src/Exact.jl` — algebraic-number core: rebuild each F/R value as a Nemo `QQBar` from its integer
  minimal polynomial + numeric value (roots + nearest-selection), exact `iszero`.
- `src/Verify.jl` — the pentagon checker (`verify_fusion_category`), exact over `QQBar`.
- Input: JSON specs exported by `../export_spec.py` (Python recognition → (minpoly, value) per symbol).

Setup: `julia --project=. -e 'using Pkg; Pkg.add(["Nemo","Hecke","JSON"])'`
Run:   `julia --project=. -e 'include("src/Verify.jl"); using .Verify; println(verify_fusion_category("spec.json"))'`
