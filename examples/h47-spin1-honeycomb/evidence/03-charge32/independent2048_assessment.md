# Retained and independent N8 preparations at chi2048

The independent preparation began from a separately seeded product state, not the retained MPS (`06_ind512.py`, seed471108), and continued through1024 to2048 (`11_ind2048.py`). Its saved endpoint and measurement are complete. Actual sweeps were25 although the configured maximum was24; native sweep stability is **false**. Final deltaE≈−6.02e-8 and deltaS≈1.13e-4 have not met the requested stability criteria. Canonical normalization defect3.27e-15 is a different, much easier test. See `N8_ind2048_endpoint_summary.json` and its cited original solve/measurement records.

## Accuracy and content, measured separately

`31_independent2048_accuracy.py` reconstructed all49,721,892 N8 coefficients without restricting momentum, applied the qualified unit-ladder Hamiltonian, projected onto the two returned ED rays, and evaluated the native full-MPS endpoint overlap. This method was previously checked against the retained native variance; it is not an energy-only convergence judgment.

| Quantity | Retained2048 | Independent2048 |
|---|---:|---:|
| Energy (native) |−0.7567299706311338|−0.7567299335021513|
| Excess over first N8 ED ray |7.7822e-6|7.8193e-6|
| Full-action variance |7.28165e-5|7.28142e-5|
| Full residual norm |0.00853326|0.00853312|
| First-ray weight |0.9995671621|0.9995610512|
| Second-ray weight |0.0004323844|0.0004384948|
| Outside returned two-ray span |4.53445e-7|4.54068e-7|

The full-action independent energy agrees with its native contraction within1.8e-13, and its reconstructed norm agrees within7.4e-15. These are direct consistency observations, not total error bars. Projections refer to the numerically qualified returned ED space, whose finite residual/index limitations remain. Sources: `full_accuracy_{ret,ind}_N8_chi2048.json`, `projection_{ret,ind}_N8_chi2048.json`, and `preparation_observable_comparisons_02.json`.

Both endpoints have substantially improved relative to the retained1024 state (variance0.00375077; outside-pair weight7.3744e-5; first-ray weight0.8983752). Nevertheless, the residual exceeds the narrow intrapair splitting0.0061763, and the coherent partner admixture is much larger than the outside-pair leakage. They are excellent approximations to a direction in the low space, not fully converged exact first eigenrays.

## Independent preparation is reproducible, not a second direction

`N8_endpoint_overlap.json` gives |<ret|ind>|=0.9999999863164446. The normalized preparation Gram eigenvalues are1.36836e-8 and1.9999999863. The independently reconstructed projected overlap agrees with the full overlap up to the bounded outside-space remainder (Cauchy bound4.53756e-7). Thus the two preparations reproduce essentially the **same direction**; they cannot be counted as two independent manifold states. The rank2 spectral evidence comes instead from the qualified ED window and its enlarged cold check.

## Observables and physical-cut entropy

The independent endpoint has density0.249998254..0.250001358, total double occupancy0.01320422756, largest one-body eigenvalue0.8402725612, pair eigenvalue0.0007386928, and density-covariance eigenvalue0.2746596787. Its nematic components are−0.000226126 and−0.000394045; the mean loop current is−0.02786257192. The first eigenray's nematic components vanish numerically. No exact onsite truncation is justified by the small nonzero double occupancy.

Maximum bond/current discrepancies versus the first ray are3.1630e-4/1.8733e-4; versus its own normalized low-space projection they are only7.2826e-6/3.7578e-6. This separates coherent partner bias from outside-space errors. Continuity divergence is7.52e-7 and the hopping/field energy reconstruction error is1.18e-14.

For the defined physical16-site half-torus cut, independent native/projected S2=2.44308350/2.44303747 nats, compared with2.47462724 for the first ED ray. Thus very small outside-span weight does not imply first-ray entropy accuracy. Retained and independent endpoints agree closely but share a finite bond-dimension/coherent-direction bias. Their lower-chi predecessors likewise favored the same low-entropy direction.

## Scoped assessment

Retained-state reliability and independent preparation have now been quantified, with normalization, sweep stability, variance, span fidelity, first-ray fidelity and observable bias explicitly distinguished. No further MPS refinement is scheduled in this role: the ED references provide the cleaner fixed-torus spectral/coherent information, while these states are characterized at the measured accuracy above. None of these variational measurements supplies a lower bound on a competing charge or resolves the still-unfinished unrestricted comparison.
