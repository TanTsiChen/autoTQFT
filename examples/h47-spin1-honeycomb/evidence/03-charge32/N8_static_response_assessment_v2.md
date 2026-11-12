# Full neutral static response: final interpretation

This replaces the interpretation in `N8_static_response_assessment.md`; numerical results are unchanged. Original observations are `N8_full_static_response.json`, supported by `N8_k00_symmetry_order.json` and the completed neutral/independent spectral checks. Identification of the first N8 ray with the unrestricted ground ray inherits the numerical index premises in `charge_coverage_final_conditional.json`.

For the16-cell intensive probes, H(eta)=H−16 sum_mu eta_mu O_mu specifies only the derivative at eta=0, not a changed Hamiltonian calculation. The static convention is

    chi_mu,nu =32 Re sum_(m>0) <0|O_mu|m><m|O_nu|0>/(E_m−E0).

Uniform probes preserve N and momentum; the resolvent was computed in the full k00 block, with the low pair deflated and the partner contribution separately restored. It is not a two-dimensional response approximation.

| Probe | Partner | Full complement | Total per cell |
|---|---:|---:|---:|
| D1 nematic x |0.62164843|2.26400327|2.88565170|
| D1 nematic y |0.62164844|2.26400327|2.88565171|
| Signed D2 loop current |3.7e-18|0.31094545|0.31094545|

The partner supplies21.5427% of the nematic susceptibility, but only0.2526% of its equal-time variance. Most static response lies outside the pair. The loop mean−0.02786757561 and variance0.00417951544 coexist with negligible partner transition weight: different diagonal loop currents do not imply a large transition susceptibility between different spatial-C3 eigenvalues.

**Correction to the earlier assessment:** complex DM hopping alone does not explicitly break physical spin time reversal. At these parameters the nonzero linear spin field h+U/2=2.3 does. The measured magnetization current is even under physical spin time reversal, so it is not by itself a spontaneous-time-reversal order parameter. See `N8_local_order_interpretation_v2.md` and the supplied question's physical definition.

CG used112,112,103iterations, with recomputed residuals1.81e-10,1.81e-10,5.68e-11. The input eigenray residuals were8.80e-9/8.74e-9. The complementary k00 gap reference0.2594924707 carried a1e-6 numerical allowance, not an interval/inertia certificate. Response Hermiticity defect was9.59e-15; nematic diagonals differed by1.29e-8 and real cross terms were about1e-9. These controls are not total uncertainty bounds: stored CG brackets address iterative error only and exclude spectral-index/input uncertainty and floating arithmetic. Their rounded equality does not mean zero uncertainty.

Only the real symmetric part is this static susceptibility. Neither the imaginary offdiagonal response nor these linear conjugate-field derivatives are quantized transport, full flux curvature or Berry/modular data. One finite torus does not establish or exclude thermodynamic conventional/topological order. Numerical arrays remain at their original recorded paths.
