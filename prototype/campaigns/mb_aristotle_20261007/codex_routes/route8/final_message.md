Saved proofs and named Lean targets in [PRIME_POWER_INDICATORS.tex]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route8/PRIME_POWER_INDICATORS.tex). **The full classification remains open.**

For odd \(q=p^a\), \(p\nmid N\), the determinant-one Heisenberg blocks have dimension \(N^{(q-1)/2}\) and character
\[
\operatorname{tr}R^{p^bu}
=\left(\frac Np\right)^{a-b}N^{(p^b-1)/2},
\qquad p\nmid u,\quad b<a.
\]
Crucially, their number grows: \(P_3=k\), but \(P_5=k(Nk^2+2)\).

Combining **every power trace at every unramified odd prime power**, \(p\nmid N\Delta\), excludes exactly
\[
N\equiv2\pmod3,\qquad 3\mid k.
\]
Thus this subsystem leaves precisely
\[
N\ge5,\quad k\ge3,\quad
(2\mid N\ \text{or}\ 2\mid k),\quad
(N\not\equiv2\pmod3\ \text{or}\ 3\nmid k).
\]

The first lexicographic survivor, \((5,4)\), already has a centre-moment exclusion. For **\((5,8)\)**, I constructed an exact integer inventory satisfying every centre moment, Galois transport, conductor doubling, and all prime-power rotation spectra, including the odd Heisenberg refinement. All ordinary rotation spectra through order 120 also pass. **This is a constraint witness, not a category.** For \((6,4)\), the combined constraints force \(240\mid M\), but the tested local spectra remain compatible.

A necessary hypothesis correction emerged from exact calibration:
\[
\nu_5(\mathbb Z/3+6)=2,\qquad
\nu_7(\mathbb Z/3+3)=\frac{1+i\sqrt7}{2}.
\]
Consequently, \(p\nmid N\) alone does **not** imply \(\nu_p\in\{0,k\}\).

Exact checks passed in `<local-python-env>`, including 2,501 arithmetic cases, independent block matrices, and Fibonacci calibration. `TODO.md` and `BUDGET_STATUS.md` are updated.

**Still open:** arbitrary joint ramified powers, even-cycle Heisenberg compatibility, and associator/centre reconstruction. Neither Lean `sorry` was changed.