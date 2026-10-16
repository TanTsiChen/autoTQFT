**A13 is false, already at \(t=0\), for an actual condensation.**

Let \(L=\langle r,s\mid r^{20}=s^2=1,\ srs=r^{-1}\rangle\), with \(\pi(r)=1,\pi(s)=0\) in \(C_2\), and \(H=\ker\pi\). Define
\[
G=\{(g_1,\ldots,g_{25})\in L^{25}:\pi(g_1)=\cdots=\pi(g_{25})\}.
\]
The dimension-two algebra \(\operatorname{Fun}(G/H^{25})\) in \(Z(\mathrm{Vec}_G)\) has local category \(Z(\mathrm{Vec}_{H^{25}})\).

The exact calculation gives
\[
\Delta_0=
2^{199}\left(15\cdot1600^{25}+16\cdot1252^{25}-7\cdot1651^{25}\right)<0.
\]

The [full proof]($AUTOTQFT_WORK/program-search-20261015/A3/A13_PROOF_OR_KILL.tex) supplies explicit modular data, branching formulas, and an infinite family of realized counterexamples. Thus both the category-level law and the Lean modular-data target are refuted.

[Exact certificates]($AUTOTQFT_WORK/program-search-20261015/A3/results/fiber_double_certificate.json) and [reproduction instructions]($AUTOTQFT_WORK/program-search-20261015/A3/README.txt) are saved. Checks passed in `<local-python-env>`, including independent enumeration of the order-\(800\) two-factor group. No Lean verification is claimed.