# Retained-state refinement: measured accuracy, not a sweep-only verdict

The original retained N8 chi1024 state was continued at chi2048 without changing the physical32-site torus or Hamiltonian. `states/N8_ret2048_solve.json` records21 actual sweeps with max_sweeps configured20 (native endpoint convention). Final E=-.7567299706311338. The native sweep-stability criterion was **not met**: last deltaE=-5.93e-8 and deltaS=.0001134. Canonical norm defect3.45e-15 certifies normalization only, not ground-state accuracy.

Accuracy was tested separately. `full_accuracy_ret_N8_chi2048.json` reconstructs the complete49,721,892-component fixed-N8 physical ket, with no momentum projection, and applies the qualified unit-ladder Hamiltonian. E=-.7567299706310884−1.15e-14i, variance7.28164637726e-5, residual.00853325634. The method was cross-checked on the original chi1024 ray against its independent native local-product variance (`full_accuracy_old_N8_chi1024.json`), agreeing within3.7e-14 in energy and3.3e-15 in variance. That old variance was.00375076537211.

Exact overlaps with the independently checked N8 low pair (`projection_ret_N8_chi2048.json`) give weights(.999567162111088,.000432384443923), with4.53445e-7 outside their span. The original chi1024 weights were(.898375194591960,.101551061205554), outside7.37442e-5. Thus refinement greatly improves both span fidelity and first-eigenray fidelity; the remaining low partner is small but measurable. It is not enough to infer accuracy from the small sweep energy change alone.

`preparation_observable_comparisons_01.json`, using `states/N8_ret2048_measure.json` and the completed coherent ED arrays, quantifies the residual preparation bias:

|quantity|chi2048 native ray|first N8 ED eigenray comparison|
|---|---:|---:|
|energy excess|7.78215e-6|reference N8 lowest numerical ray|
|density range|.2499983924..2500013155|max site deviation1.61e-6|
|D_total|.01320422169|ED .0132039541|
|largest one-body eigenvalue|.8402732781|ED .8403008775|
|largest pair eigenvalue|.0007386690|ED .0007356546|
|largest density covariance eigenvalue|.2746591182|ED .2745983484|
|max bond expectation difference|3.14e-4|over all lifted bonds|
|max current expectation difference|1.86e-4|over all lifted bonds|
|physical strip S2|2.4432949605|ED first-ray2.4746272351|

Most remaining bond/current and entropy differences are explained by the coherent low-partner admixture rather than outside-span contamination: relative to the normalized two-ray projection, maximum bond/current differences are6.91e-6/3.60e-6; projected strip S2=2.4432559209. The native small nematic means(-.00022516,-.00039114) are correspondingly preparation-dependent, whereas the exact first ray has no static C3-breaking nematic mean. This does not remove the finite coherent nematic action of the full candidate space.

Legacy measurement records did not measure pair matrices; the comparison leaves those entries unknown rather than supplying invented values. Bond/current/continuity summaries for legacy rays are derived algebraically from their stored one-body matrices and the literal Hamiltonian. A first postprocessing attempt failed on the missing legacy pair key; `measurement_schema_audit.json` and `observable_comparisons_v2.py` document the repair. No state or spectral solve was repeated for that error.

The independent chi2048 preparation is still running at this observation. Unrestricted charge coverage remains separate from these N8 state-accuracy results. See `N8_coverage_qualified_numerical.md` for the neutral-space assessment and its numerical-index assumptions.
