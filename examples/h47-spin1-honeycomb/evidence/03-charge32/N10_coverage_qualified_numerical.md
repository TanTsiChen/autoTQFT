# N10 full-sector numerical qualification

The original four-class scan is complete in `ed44/N10_gd24_1/summary.json` and its k00,k01,k02,k12 records and columns. All computations use the unchanged32-site periodic torus and full ordinary-C3 onsite space. The checked coefficient-preserving momentum classes in `momentum_symmetry.json` exhaust all16 momenta.

| Class | Multiplicity | Block dimension | Lowest returned physical E | Physical residual |
|---|---:|---:|---:|---:|
|00|1|46,443,940|+0.0766102076359303|9.12713e-9|
|01|6|46,440,608|+0.10311431713499886|9.97048e-9|
|02|3|46,443,940|+0.08482371398858035|9.55348e-9|
|12|6|46,440,608|+0.10473478310215256|9.77513e-9|

The multiplicity-weighted dimensions sum to743,063,056, the entire N10 support. All four smallest-algebraic GD searches returned their requested root with ncv24. The last class12 completed277iterations/262matvecs; its closed record includes the explicit physical residual and Gram defect3.55e-15. No intermediate Ritz plateau was used as a minimum or bound input.

## Separate eigenvalue-index assessment

The physical action was checked against the accepted native action (`ed_action_checks.json`), and the explicit-workspace native solver was qualified against completed same-geometry searches (`gd32_qualification.json`, `gd16_qualification.json`). The lowest observed class00 has the completed independent enlarged search described in `N10_k00_independent_assessment.md`: changed cold seed, ncv24→16, and requested/returned count1→2. Its first energy is+0.07661020763561055 and its second+0.08467189207366843. The primary first ray agrees with independent index0 in energy to3.19744e-13 and directly phase-aligned norm to1.2228721e-8 (`N10_k00_independent_comparison.json`). The native seed API was independently audited; no Gaussian/Haar initialization is assumed.

The full physical blocks, exhaustive momentum coverage, smallest-algebraic searches, solver/action checks and enlarged independent critical window together support assigning the N10 minimum to00 for **numerical qualification**. The three noncritical classes have one completed search each. The two critical searches share GD and the physical action. This is not a formal many-body inertia/interval proof, and the second k00 ray is not an independently replicated full-sector excitation-gap assignment.

For the all-charge comparison, adopt this numerical lowest-index assessment and a1e-7 downward allowance on the primary full-sector estimate. The resulting conditional physical lower input is E10≥0.0766101076359303, with exact rational conversion and field-rounding terms handled by script39. **The index assignment is a separate numerical premise; neither a variational upper estimate, a small residual, positivity of returned energies nor command completion alone establishes this lower input.** The allowance does not prove that no lower eigenvalue was missed.

Under that premise the geometry-specific auxiliary-r-particle theorem can now use r10. Its dark-singlet branch must still be evaluated, not discarded by assumption. Propagation to all65 charges, comparison against the N8 pair and determination of the closest different charge are performed separately in `39_final_charge_coverage.py`. The one-body/operator argument and exact rational propagation do not remove the many-body spectral premise.
