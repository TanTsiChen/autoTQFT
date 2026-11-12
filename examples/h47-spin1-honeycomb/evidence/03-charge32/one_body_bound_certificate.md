# Exact one-body input and weak all-charge exclusions

This strengthens the status of the earlier weak bound, without changing the model or using a smaller geometry. Sources are the audited physical instance `instance_44.json`, the full coefficient graph in `geometry_bounds.json`, the192 lifted forward occurrences and adjoints in `study_common.py:literal_edges`, and the completed exact-arithmetic calculation `34_exact_one_body_bound.py` → `one_body_exact_certificate.json` and `weak_all_charge_certified.tsv`.

## Complete same-torus one-body spectrum

Write u=sqrt(5). Fourier characters on this4×4 torus are exactly1,i,−1,−i. All16 two-by-two Bloch blocks have eigenvalues d±sqrt(R²):

| Momentum class | Multiplicity | d | R² |
|---|---:|---|---|
|00|1|−9(u−1)/10|3969/2500|
|01|6|−3(u−1)/10|10441/2500|
|02|3|3(u−1)/10|18769/2500|
|12|6|3(u−1)/10|(15241+1800u)/2500|

These expressions were derived with exact rational quarter-turn characters from the lifted displacement list, not inferred from iterative Ritz values. Integer-isqrt rational enclosures for the radicals verify the ordering of all32 one-body eigenvalues. In particular,

    lambda_min = −(3/10)(sqrt(5)−1)−sqrt(10441)/50
               ≈ −2.414444624854171925.

The minimum occurs at the six class01 momenta. The complete rational endpoints are in the JSON; decimal midpoints are for display only.

The same exact interval arithmetic bounds the difference between the nominal algebraic coefficient matrix (t2=3/5,t3=−29/50,phi=2pi/5) and the saved complex128 coefficient matrix by an operator norm of at most7.315e-16, using a rational row-sum bound. Thus the retained conservative value

    lambda_safe = −2.4144446249541724

is proved below both minima. Neither a residual nor a variational energy supplies this lower bound. The numerical Fourier/eigenspectrum comparisons in the JSON are separate consistency audits, not its proof.

## All-charge operator bound

Positivity of T−lambda_safe I and B†B=n−D give K>=lambda_safe N. Because Tii=0, the onsite reversal |n>→|2−n> combined with complex conjugation preserves K, giving f_N=f_(64−N). Therefore

    E_N >= h_safe N + lambda_safe min(N,64−N),   N=0,...,64,

where h_safe is the smaller of23/10 and the exact rational value of the stored floating2.3. This covers both the specified nominal graph and the stored floating coefficient graph. All65 bounds and comparisons with−3/4 are calculated rationally in the TSV; its decimal column is not an outward-rounded interval endpoint.

Consequently **N=0..6 and33..64 contain no states below−0.75**. The closest excluded small charge isN6, with lower bound approximately−0.6866677497250354; N33 is already bounded above zero from below, at1.052216626420650.

This proves only the weak exclusion and its one-body input. By itself it leavesN7..32 unresolved. The N7/N8 many-body index assessments remain numerical, and the N9/N10 tasks are separate. In particular, the exact one-body certificate does not convert an iterative many-body residual or upper estimate into a sector-minimum lower bound. Later use of the auxiliary few-particle theorem must still explicitly qualify its many-body spectral input.
