# Retained32-site N8 neutral coverage

The original `ed44/N8_gd3/summary.json` now contains completed cold lowest-three searches in all four coefficient-preserving C3/inversion momentum classes:00 (multiplicity1),01 (6),02 (3),12 (6). These exhaust all16 translations on the unchanged4x4 torus. Full fixed-N8 support is49,721,892. No additional local-state, band, physical-filling or manifold projection was applied.

Class minima (full physical energies):

|class|multiplicity|lowest returned E|
|---|---:|---:|
|00|1|-.7567377527844457|
|01|6|-.5036120098946917|
|02|3|-.5136691907124629|
|12|6|-.5015758674025648|

The lowest00 window is [-.7567377527844457,-.750561445410213,-.4972452820462614]. All12 original returned pairs have recomputed physical residuals below1e-8. This controls eigenpair accuracy, not their indices by itself.

Numerical index support comes separately from the complete physical action tests (`ed_action_checks.json`), coefficient-preserving symmetry/coverage audit (`momentum_symmetry.json`), cold smallest-algebraic full-block searches rather than a retained-MPS variational subspace, and an independent cold start with changed native workspace and enlarged requested window. The latter, `ed44/N8_independent_gd32_4/k00.json`, returns four levels [-.7567377527845878,-.7505614454103089,-.4972452820464639,-.4908525153300154]. In `independent_ED_comparisons_01.json`, shared energies agree within2.03e-13 and the low-two subspace difference is1.12e-8. Agreement does not constitute formal inertia or interval certification; assigning lowest indices remains a documented numerical-search qualification, not a residual-only theorem.

The natural leading cluster is therefore two-dimensional *within N8*: internal width.00617630737423; next neutral level -.51366919071246 in the02 orbit; separation from cluster top.23689225469775 (or.24306856207198 from the first ray). The rank was inferred from the large observed successive gap, not prescribed as the requested count. The independent enlarged window supports this inference.

This does NOT yet establish the unrestricted ground charge or isolated unrestricted cluster. The separately qualified N7 minimum -.6871049387800632 (`ed44/N7_gd2/summary.json`, `gd32_qualification.json`, `ed44/N7_independent_gd24/summary.json`) is above the N8 first ray by.06963281400 and above its cluster top by.06345650663. The geometry-specific weak bounds (`geometry_bounds.json`) exclude N0..6 and33..64 from undercutting the N8 candidate. At this observation, N9 global coverage and N10..32 remain unresolved. The converged N9 k00 eigenpair alone is not a lower bound on the N9 sector minimum.

A complete physical-cut purity/interference calculation has now been launched conditionally in this N8 space using the existing exact coefficient cache (`cut44_k00_prefix16/definition.json`). It is a follow-on to the neutral coverage and independent-space tests, not a substitute for the pending all-charge qualification. Density scalarity alone has already been found inadequate: `N8_k00_coherent.json` and `N8_k00_symmetry_order.json` record non-scalar bonds/currents and finite nematic action, with no thermodynamic order conclusion.
