# N9 full-sector numerical qualification

The saved four-block scan is complete in `ed44/N9_independent_gd24/summary.json` and its individual k00,k01,k02,k12 records. The command subsequently failed only in its already-identified comparison postprocessing (the scanner returned None after writing its results); no eigensolve is being repeated. The original LOBPCG scan's empty k01 partial return is not a minimum and is not used.

| Momentum class | Number of equivalent momenta | Lowest returned physical E | Physical residual |
|---|---:|---:|---:|
|00|1|−0.33455507032513054|8.90e-9|
|01|6|−0.30808950576705385|9.31e-9|
|02|3|−0.31112671346715004|9.37e-9|
|12|6|−0.2857653199127519|9.56e-9|

All16 momentum sectors are covered by the checked unitary symmetry classes (`momentum_symmetry.json`); their dimensions total202,008,896, the full N9 ordinary-C3 support. Each representative has dimension12,625,556. The action is the qualified equal-ladder action on the unchanged32-site torus (`equal_ladder_44.py`, `ed_action_checks.json`), with no band/occupation projection or momentum chosen in advance.

## Index assessment, not residual-only certification

Each block was searched cold for its smallest algebraic eigenvalue using GD with ncv24. The lowest class,00, was also searched independently with LOBPCG using a different cold preparation and workspace: `ed44/N9_lobpcg1/k00.json`. The physical energies agree to3.91e-14 and the full returned vectors agree up to phase, as recorded in `independent_ED_comparisons_01.json` (N9_k00). This cross-algorithm evidence, complete block coverage, qualified operator and explicit smallest-algebraic searches support assigning the N9 minimum to class00 for **numerical qualification**. The remaining three representative blocks have only one completed search each; there is no formal inertia/interval proof of any many-body index. No enlarged returned N9 window is claimed.

The Ritz values themselves are upper estimates. Neither a small residual nor command completion turns them into rigorous competing-sector lower bounds. For the following conditional numerical comparison, adopt the above independently supported index assignment and a conservative1e-7 downward energy allowance. This allowance is larger than the measured residuals and independent discrepancies, but it is not a proof that no lower eigenvalue was missed. All lower estimates using this input must retain that explicit qualification.

## Distant-charge consequence to evaluate separately

Using the exact auxiliary hard-core inequality from the supplied `inputs/history/completed-study/reused_history/few_particle_bound.md`,

    f_N >= (N/r) min(f_r,lambda(r−1)),  N>=r,

with r9 and the certified one-body input in `one_body_exact_certificate.json`, the numerically qualified N9 minimum can supply a conditional lower input. Here f9 is below lambda*8, so the resulting physical bound is essentially E_N>=(N/9)(E9−1e-7), with exact field-rounding allowances retained in the calculation. This should excludeN10..20 from the observed N8 pair, but notN21..32. N10's ongoing direct scan is therefore still scientifically needed for the remaining unrestricted comparison. No N10 live Ritz candidate is used as a lower input.

This identifies a competing-charge minimum, not an unrestricted ground state or an N9 excitation gap. The all-charge table is to be computed in a new ordinary record from these stated assumptions, keeping the exact weak bound and conditional many-body-input bounds distinct.
