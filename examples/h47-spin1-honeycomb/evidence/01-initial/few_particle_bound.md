# Full-C3 distant-charge bound from an auxiliary hard-core representation

Scope: literal hopping only (U=V=0), any finite coefficient graph with T_ii=0 and lambda=min eig(T)<0. No positive-parent or band-projection hypothesis. This auxiliary construction proves a bound; it does not replace the physical model or import any auxiliary state as a physical answer.

At every physical site introduce two spin-half factors solely for a proof. Map n=0 to |00>, n=1 to (|10>+|01>)/sqrt(2), n=2 to |11>. This is the local triplet. Then

    B_i=(sigma^-_(i,a)+sigma^-_(i,b))/sqrt(2)

on that triplet, exactly the unit/unit lowering matrix. The auxiliary hard-core boson coefficient matrix is Ttilde=T tensor ones(2,2)/2. Its hopping restricted to the product of triplets is exactly K, and its physical charge is unchanged. The fourth local state (|10>-|01>)/sqrt(2) is a singlet of charge1, annihilated by both collective raising and lowering.

Let g_r be the lowest energy in auxiliary hard-core charge r, with no triplet restriction; let f_r be the physical full-C3 minimum. Each site singlet/triplet label commutes with auxiliary K. A block with q>=1 singlet sites is the original equal-ladder model on the remaining graph, with r-q active particles and q frozen particles. For that principal coefficient submatrix T_active, lambda_min(T_active)>=lambda. Positivity and B†B=n-D give

    K_active >= lambda (N_active-D_active) >= lambda N_active.

Every q>=1 block thus has energy >=lambda(r-q)>=lambda(r-1). The q=0 block has minimum f_r. Therefore

    g_r >= gamma_r := min(f_r, lambda(r-1)).

When f_r<lambda(r-1), in fact g_r=f_r. This decomposition remains valid on small tori with folded parallel edges: T is their summed coefficient matrix, not a deduplicated lift list.

A normalized N-particle auxiliary hard-core state can also be regarded as a symmetric first-quantized wavefunction on 2M modes, vanishing whenever two particles occupy the same mode. Its normalized r-particle reduced density matrix is supported on the r-particle hard-core space. Since the Hamiltonian is a sum of one-particle operators, for every N>=r,

    <K_N> = (N/r) Tr(K_r rho_r) >= (N/r) g_r >= (N/r) gamma_r.

Compression to the physical triplet subspace cannot lower this bound. Consequently

    f_N >= (N/r) min(f_r,lambda(r-1)),  N>=r.

All occupations0/1/2 and all physical N remain. This is not a transfer of canonical-weight many-body spectra: the factor1/2, the auxiliary hard-core constraint, and singlet sectors are essential. A direct canonical extension of B would be incorrect. For U=V=0 the checked spin antiunitary also gives f_(2M-N)=f_N, so both particle and hole bounds can be used. A field adds exactly hN. No convexity assumption is needed.

Numerical use must distinguish a theorem from its spectral input. Native lowest-r assignment and a conservative energy allowance provide a numerical lower estimate of f_r, not a rigorous inertia/interval certificate. The resulting unrestricted conclusion has that same explicit numerical qualification. Small complete spectra and an independently built auxiliary action are used to test the representation and inequality in few_particle_bound_checks.json. The original 3x3 bound application is recorded separately in seed33_global_field.json; older seed33_dilute/field_summary.json used only the weaker lambda bound and is superseded for global competition, not altered.
