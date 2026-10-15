**I found a rigorous partial obstruction; the uniform \(k\ge3\) theorem remains open.**

In the all-trivial-character **Izumi rotation normal form**, combining \(\nu_3\) with the centre’s Galois unit moments gives:

| Parameters | Necessary conclusion |
|---|---|
| \(N\equiv2\pmod3,\ 3\mid k\) | **No solution**, including mixed \(C\)-phases |
| \(N\equiv1\pmod3,\ 3\mid k\) | The three \(C\)-phases each have multiplicity \(k/3\) |
| \(N\equiv1\pmod3,\ 3\nmid k\) | \(C\) is scalar, with phase forcing \(\nu_3=k\) |

The proof compares Eisenstein-integer traces of the rotation blocks with the centre’s forced value \(0\) or \(k\). Its normal-form hypothesis is established for C* categories; the bridge to arbitrary spherical `NGDimSystem` remains missing.

Exact calibration gives:

| Control | \(\nu_3(\rho)\) | \(\nu_4(\rho)\) |
|---|---|---|
| \(\mathbb Z/3+3\) | \((3-i\sqrt3)/2\) | \(0\) |
| \(\mathbb Z/3+6\) | \(3-i\sqrt3\) | \(1+2i\) |

For odd cyclic \(N\), scalar \(C\), and positive FS sign, I proved
\[
\nu_4=q\bigl(d^{-1}+\operatorname{tr}(PB_0)\bigr).
\]
Every permitted zero-block signature gives valid fourth-root multiplicities for **every \(k\ge1\)**, even imposing the half-turn trace. Thus this fourth-indicator test supplies no bound on \(k\).

The 52 numerical \(k=3,4\) starts found no solution. Residuals remained predominantly off diagonal, including runs imposing an allowed \(\nu_4\) exactly. These are local failures, not exclusion certificates. Both positive controls passed complete fusion-tree pentagons with maximum error below \(1.88\times10^{-15}\).

Full proofs, lemma statements for Lean, and the precise gaps are in [NONLINEAR_INDICATORS.tex]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route6/NONLINEAR_INDICATORS.tex). [Exact results]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route6/results/nonlinear_indicators_exact.json) and numerical checkpoints are saved. `BUDGET_STATUS.md` and `TODO.md` are updated. All computations used `<local-python-env>`; no new Lean verification is claimed.