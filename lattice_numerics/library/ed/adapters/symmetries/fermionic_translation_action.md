# Fermionic Translation Action Adapter

Let `P` be a runtime-validated canonical site permutation. For occupied modes
`i1 < ... < iN`, map the ordered list to
`P(i1), ..., P(iN)` and sort it into canonical order. The many-body action is

\[
\Gamma(P)|n\rangle=
\operatorname{sgn}(P|_{\mathrm{occupied}})|Pn\rangle,
\]

where the sign is the inversion parity of the mapped occupied list. A simple
bit permutation is the bosonic action and is forbidden here.

Before momentum sectors are built, verify

```text
Gamma(P) * c_i^dagger * Gamma(P)^-1 = c_{P(i)}^dagger
Gamma(P)^L = identity
[Gamma(P), H] = 0
```

Record canonical and implementation labels, row maps, parity convention,
generator period, sector eigenvalue convention, and physical-momentum map.
Short-orbit stabilizer compatibility includes the fermionic sign.
