# Interpreting the completed N8 local/order probes (clarified spin time reversal)

This note supersedes `N8_local_order_interpretation.md` for interpretation, without changing any numerical measurement. Sources are `N8_k00_coherent.json`, `N8_k00_symmetry_order.json`, `N8_full_static_response.json`, and the supplied `inputs/question.json` physical-definition reference. Scope: the numerically qualified N8 pair; this note itself does not assign an unrestricted ground window.

## Uniform density is not local indistinguishability

Both rays have momentum00 and inversion eigenvalue+1. Translation averaging and sublattice-exchanging inversion imply P n_i P=(N/32)P=0.25P for any coherent vector in this space. The measured density width below2.95e-11 is expected from symmetry and fixed charge, not by itself evidence of topological local indistinguishability.

The full ordinary-C3 onsite algebra also contains D_i=n_i(n_i−1)/2. Its representative diagonal entries are approximately0.000412623565 and0.000435281450, with offdiagonal entries of order1e-12. The measured coherent width is **2.26579e-5**, not zero. A fixed-number state's one-site reduced density matrix is diagonal, with probabilities

    (p0,p1,p2)=(1−<n>+<D>, <n>−2<D>, <D>).

The eigenrays' one-site trace distance is approximately4.5316e-5 using their density equality. The larger non-scalar bond and directional-current matrices provide additional finite-torus distinctions, including coherent-phase sensitivity. Density scalarity cannot be extended to the full local algebra.

## Correlation normalization and conventional-order scope

For the unit-amplitude ladder, **B†B=n−D**, not n. Thus Tr rho_B=N−<D_total>≈7.98679605 for the first ray. Its largest eigenvalue0.84030088 is0.10521126 times the physical particle number; this ratio must retain its B-correlation normalization, not silently invoke a canonical-boson sum rule. Small pair-correlation eigenvalues and the measured density covariance are finite-size observations, not a thermodynamic exclusion of condensation or density order.

Vanishing nematic expectation in an individual spatial-C3 eigenray does not exclude coherent nematic response. The pair's nematic matrices have substantial offdiagonal entries. The full static susceptibility is about2.88565 in the recorded per-cell conjugate-field convention; the low partner supplies21.54%, despite contributing only0.2526% of the equal-time variance. The loop probe has unequal diagonal low-space currents but essentially no partner transition response, consistently with its spatial-C3 symmetry.

## Physical spin time reversal is not coefficient conjugation

The earlier note's reference to complex hopping needs this explicit distinction. For physical spin-one time reversal Theta,

    Theta i Theta^(-1)=−i,
    Theta B Theta^(-1)=−B†,
    Theta n Theta^(-1)=2−n.

Every bilinear hopping term plus its adjoint, including the imaginary Dzyaloshinskii–Moriya part, is invariant under this operation. **Complex DM hopping alone is not explicit spin-time-reversal breaking.** Coefficient conjugation without spin reversal is a different operation and sends phi→−phi.

Here the linear spin field h+U/2=2.3 is nonzero (V=0); the specified Hamiltonian therefore does explicitly break physical spin time reversal through that field. The measured current i[K,n_j], with K the hopping Hamiltonian, transports Sz (since n=Sz+1). It is even under physical spin time reversal: both i and n's nonconstant part change sign. Consequently a nonzero allowed magnetization loop current alone is not evidence of spontaneous spin-time-reversal breaking. The same reversal plus conjugation, up to a global charge rotation, underlies the hopping-only particle-hole relation used in the charge-bound method; full energies shift with the field.

No response here is a transport stiffness, full flux curvature, thermodynamic order theorem or modular invariant. Conditional cut/interference evidence does not replace competing-charge coverage.
