# Operator justification for the all-charge comparison

This is a self-contained specialization of the supplied `inputs/history/completed-study/reused_history/few_particle_bound.md` to the unchanged32-site torus. All numerical spectral inputs used here are from this torus. No smaller-geometry spectral value is transferred. The physical model remains the full three-state onsite space and H=K+hN, with U=V=0.

Write K=sum_ij T_ij B_i†B_j, with T Hermitian and T_ii=0, and let lambda<0 be a lower bound on the least one-body eigenvalue. `one_body_exact_certificate.json` supplies such a bound for both the nominal and saved-floating coefficient graphs.

## Weak bound and particle-hole relation

Positivity of T−lambda I gives K>=lambda sum_i B_i†B_i. The specified equal-ladder operator obeys B_i†B_i=n_i−D_i<=n_i. Since lambda<0,

    f_N := min spec(K in charge N) >= lambda N.

Onsite reversal |n>→|2−n>, combined with complex conjugation, preserves K and sends N→64−N. Complex conjugation is essential for the complex hopping coefficients. Thus f_N=f_(64−N), whereas the full energies obey E_(64−N)=E_N+h(64−2N), not equality at fixed h. Combining the two hopping bounds gives

    E_N >= h N + lambda min(N,64−N),   N=0,...,64.

## Auxiliary r-particle bound without a physical hard-core truncation

Introduce two auxiliary hard-core flavors per physical site. Their collective lowering operator (a_i1+a_i2)/sqrt(2), restricted to the symmetric triplet {|00>,(|10>+|01>)/sqrt(2),|11>}, has precisely the two unit lowering amplitudes of B. The fourth local state, the antisymmetric one-particle singlet, is dark under both collective raising and lowering. This is an auxiliary extension for a lower-bound argument, **not** a replacement of the physical onsite three-state space in any solve.

Let g_r be the minimum in the full auxiliary r-particle space. Local flavor exchanges commute with the collective hopping, so this space decomposes into sectors labeled by their singlet sites. The sector with no singlets is the original physical r-sector, with minimum f_r. With at least one singlet there are at most r−1 active particles; the remaining coefficient graph is a principal compression of T. Its hopping energy is bounded below by lambda times the active number, hence by lambda(r−1). Consequently

    g_r >= min(f_r, lambda(r−1)).

A normalized r-particle reduced density matrix of any auxiliary hard-core N-particle state retains the hard-core support. The hopping is one-body, so its expectation is N/r times the reduced r-particle expectation. Applying this to an embedded physical state yields

    f_N >= (N/r) g_r >= (N/r) min(f_r,lambda(r−1)),   N>=r.

The same inequality can be applied to the hole charge64−N. The strongest available particle, hole and weak bounds may be taken together.

## Where the uncertainty enters

The argument is an operator inequality, but its use requires an actual lower input for f_r. If E_r>=L_r is established, one may use F_r=L_r−h_upper*r, then propagate min(F_r,lambda(r−1)) with h_lower*N. Exact rational arithmetic in the charge tables handles this propagation and field rounding.

A variational upper estimate does not supply L_r. A residual only locates a nearby eigenvalue and does not establish its lowest index. The present r7/r8/r9 inputs explicitly adopt separately documented numerical full-sector/index assessments with a1e-7 allowance; those propagated conclusions are therefore **conditional numerical exclusions**, unlike the analytically certified weak exclusions. The theorem cannot remove uncertainty in its spectral premise. The pending r10 assessment must meet the same distinction before any N10 value is propagated.
