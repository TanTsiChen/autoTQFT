Saved [CARDS.md]($AUTOTQFT_WORK/program-search-20261015/A/CARDS.md), [FLAGSHIP.tex]($AUTOTQFT_WORK/program-search-20261015/A/FLAGSHIP.tex), scripts, and exact results. **No survivor yet satisfies every flagship criterion.**

- A01 Rank monotonicity — **REFUTED:** \(SO(9)_2\), rank \(8\to9\).
- A02 Module-rank monotonicity — **REFUTED:** \(SO(7)_2\), \(8>7\).
- A03 Confinement compensates splitting — **REFUTED:** \(SU(2)_4\), confined \(1<3\) local.
- A04 Branching trace law — **KNOWN:** type-I modular-invariant identity.
- A05 Multiplicity-free condensates — **REFUTED:** electric \(D(S_3)\) algebra has coefficient \(2\).
- A06 Boundary count ≤ bulk rank — **REFUTED:** four toric-code layers, \(270>256\).
- A07 Zero thermal Hall implies boundary — **REFUTED:** anisotropic pointed \(\mathbb Z_5\).
- A08 Trivial higher charges imply boundary — **REFUTED:** \(\mathrm{Fib}^{20}\).
- A09 Integral condensation cost — **REFUTED:** E6 algebra dimension \(3+\sqrt3\).
- A10 Entropy drop \(=\log\mathrm{FPdim}(A)\) — **KNOWN**.
- A11 Gauging multiplies global dimension by \(|G|^2\) — **KNOWN**.
- A12 Genus-two monotonicity — **REFUTED:** \(SO(17)_2\), \(280\to289\).
- A13 Genus growth-ratio law — **SURVIVES:** exact all-genus certificates.
- A14 Cyclic restrictions detect anomalies — **REFUTED:** type-III cocycle on \((\mathbb Z_3)^3\).
- A15 Every boson is condensable — **REFUTED:** simple \(10\) in \(SU(2)_{13}\).
- A16 Fusion rules determine gaugeability — **REFUTED:** differently twisted \(\mathrm{Vec}_{\mathbb Z_2}\).
- A17 Minimal-extension dimension doubles — **KNOWN**.
- A18 Galois preserves positive categorical dimensions — **REFUTED:** Yang–Lee.
- A19 Weakly integral pointed/Ising endpoint — **SURVIVES:** universal extension remains conjectural.
- A20 Sixteen-copy boundary cancellation — **SURVIVES:** consequence of A19, not independent.

The strongest quantitative candidate is: for a unitary modular category \(\mathcal C\), connected étale algebra \(A\), and local category \(\mathcal D=\mathcal C_A^0\),
\[
Z_{g+1}(\mathcal C)Z_g(\mathcal D)\ge
Z_g(\mathcal C)Z_{g+1}(\mathcal D),\qquad g\ge1,
\]
where \(Z_g(\mathcal X)=\dim V_{\mathcal X}(\Sigma_g)\).

Exact certificates establish this for **all genera in 145 unitary operation records**, plus one nonunitary control. The proof routine checks a finite prefix and bounds the infinite tail. Most likely kill: an exceptional noninvertible condensation with a nonpointed child and many small split objects. Novelty and a connection to a pre-existing named open problem remain unresolved.

The second candidate says every unitary weakly integral modular category condenses to a pointed category or a pointed category times Ising; integral categories admit a pointed endpoint. All **74 applicable base-corpus examples** already fall under Natale’s known theorem. A nonpointed, completely anisotropic integral modular category would kill it and refute the weakly-group-theoretical expectation. **This extension is not claimed new.**

The audit passed: **1,481 test rows**, **115 separately labelled fusion rings**, and unchanged input hashes.