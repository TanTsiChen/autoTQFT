# Fibonacci spin bilayer SOS contract

## Problem
Compute independently certified ground-energy lower bounds for the identity-periodic Fibonacci spin-(3/2,1/2) plaquette bilayer, with all eight states per rung, no imposed physical charges and the retained coupling lambda=1. After the completed 3x3 calculation, assess extending the same total-energy accuracy to 3x4 and 4x4.

## Access and resources
Read the exact model from the autoTQFT example. Construct certificates from the Hamiltonian alone. Count construction and replay work and state the actual operator support or sector dimensions. Any symmetry restriction must cover the full physical ground energy.

## Comparator
Use the retained same-instance ED value for 3x3. For 3x4 there is no external ED result. Compute from the Hamiltonian and compare the independent lower and variational upper bounds in units of J_ref. The 3x3 target is 1e-4 in absolute total energy, with the earlier 1e-6 comparison also recorded. The current 3x4 target is a certified total-energy interval of width at most 1e-8.

## What the user values
Tighter independently replayable SOS bounds for the discovered model and a quantitative comparison to ED.

## Standing corrections
- 2026-11-14. Prioritize only 3x3 in the current calculation.
- 2026-11-14. Enforce equality of the full reduced density matrices on the overlap of adjacent strips and test the 1e-6 total-energy target. Treat a selected list of observables as a restricted dual search, never as the full constraint.

- 2026-11-14. Keep the existing shared-row constraints and require each entire layer to agree with the strip on the full corresponding six-spin density matrix. Evaluate 1e-6 in total energy on the same 3x3 instance.

- 2026-11-14. Use the full Hermitian multiplier space for all three retained matrix overlap identities. A negative 1e-6 verdict requires an upper certificate on the full relaxation strictly below the target band.

- 2026-11-14. Continue improving the actual 3x3 SOS lower bound to an absolute total-energy difference of at most 1e-4. Preserve the existing local consistencies on any strengthened level and report any change of hierarchy.

## Scope limits
The bound concerns finite total energy. No topological-phase or excitation-gap claim is requested.

## Amendments
- 2026-11-14. The initial request also named 3x4. The follow-up selects 3x3 first and defers 3x4.
- 2026-11-14. Continue the matched 3x3 calculation by adding adjacent-strip marginal consistency to the existing relaxation. Determine whether it can reach an absolute total-energy difference of 1e-6 from the retained numerical ED reference.
- 2026-11-14. Strengthen the shared-row level by enforcing complete A- and B-layer six-spin marginal consistency in both strip orientations.
- 2026-11-14. Run the unrestricted Hermitian relaxation on 3x3 and distinguish a conclusive ceiling for this relaxation from scalar-subspace ceilings.
- 2026-11-14. Assess both 3x4 and 4x4 at the same coupling, boundaries and absolute total-energy benchmark. Distinguish a replayable starting bound from evidence of 1e-4 accuracy.
- 2026-11-14. Prioritize the periodic 3x4 calculation, with the same 1e-4 target in absolute total energy. Defer further 4x4 runs.
- 2026-11-15. The user confirms that no 3x4 ED file or energy is available. Calculate the 3x4 result independently and judge certification by the width of the physical total-energy interval.
- 2026-11-15. Use the certified exclusion of other physical sectors to focus the 3x4 computation on the zero-momentum total singlet. Compare the SOS lower and independent variational upper endpoints against an absolute total-energy width of 1e-4.
- 2026-11-15. Tighten the periodic 3x4 certification to an absolute total-energy width of 1e-8 in J_ref units. Reuse the previously certified physical sector and assess the gap between the SOS lower and variational upper endpoints.
- 2026-11-16. Verify the completed 3x3 and 3x4 results and submit a scoped pull request for collaborator confirmation. Preserve the pending independent specialist review and defer further 4x4 calculations.
