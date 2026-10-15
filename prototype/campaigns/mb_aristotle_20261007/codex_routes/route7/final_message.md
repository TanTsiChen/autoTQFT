**The spherical \(\nu_3\) bridge is proved in the note, and the obstruction extends to all character branches. The full budget theorem remains open.**

The key identity is
\[
R^{-1}V_gR=U_g.
\]
Its proof uses typed rigid mates, composition-dual bases, inverse absorption maps, and snake identities. The required part of Izumi’s normal form then follows from finite-dimensional algebra, without Hermitian adjoints or positivity.

Consequently, for spherical categories:

| Parameters | Necessary conclusion |
|---|---|
| \(N\equiv2\pmod3,\ 3\mid k\) | **Impossible**, for every character branch |
| \(N\equiv1\pmod3,\ 3\mid k\) | Equal multiplicities of the three block-trace phases |
| \(N\equiv1\pmod3,\ 3\nmid k\) | Every block trace equals \(1\) |

For the remaining residues, I proved
\[
\nu_{uj}=\chi_\Delta(u)\sigma_u(\nu_j)
 +(1-\chi_\Delta(u))\,\frac{k\,|G[j]|}{2}.
\]
Combining this with \(\nu_2,\nu_4,\nu_6\) gives additional phase and conductor restrictions. In particular, \(k\ge3\) forces \(2f\mid M\), where \(f\) is the dimension field’s fundamental discriminant and \(M\) is the centre twist exponent. These restrictions do **not** exclude every remaining case.

Exact calibration gives
\[
(\nu_2,\nu_3,\nu_4,\nu_6)
=(1,\;3-i\sqrt3,\;1+2i,\;3)
\]
for \(\mathbb Z/3+6\). The sixth trace uses 1,629 fusion-tree basis states. Rotation covariance passes under all eight coefficient-field automorphisms.

For **all five requested representation categories**, the note proves coend commutativity through central-type supports: only trivial supports or normal Klein four supports occur. Their twists are cocommutative, so the coend degrees are all \(1\), contradicting degree matching.

[Proofs and 17 named lemma statements]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route7/SPHERICAL_INDICATORS.tex) and [exact-check script]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route7/spherical_round7.py) are saved. Checks passed in `<local-python-env>`; `TODO.md` and `BUDGET_STATUS.md` are updated.

**Still open:** the remaining parameter/phase families, reconstruction from the weaker bare `NGDimSystem`, and Lean formalization of these new proofs. No new kernel verification is claimed.