import sys
p = sys.argv[1]
s = open(p).read()
a = ("None of this changes the table: every case stays **open** until the premises are verified. Those premises are the induced-unit decomposition, the Galois action on $T$ for the anomaly-free centre, the spherical Cauchy theorem and the Ng–Schauenburg indicator formula. The main workflow checked the Cauchy theorem as stated in the abstract of arXiv:1310.7050.")
b = ("*Premise audit* (main workflow, 2026-09-29). The cited theorems were checked against primary texts and say what the arguments use:\n\n"
"- the induced unit: for spherical $\\mathcal C$, the summands of $I(\\mathbf 1)$ are the objects $A_E$, one for each $E\\in\\mathrm{Irr}(K(\\mathcal C))$, with $[I(\\mathbf 1):A_E]=\\dim E$ and $\\dim A_E=\\dim\\mathcal C/f_E$ (Ostrik, arXiv:1309.4822, Thm 2.13);\n"
"- indicators: $\\nu_n(V)=(\\dim\\mathcal C)^{-1}\\operatorname{ptr}(\\theta^n_{K(V)})$ for spherical $\\mathcal C$ (Ng–Schauenburg, arXiv:math/0601012, Thm 4.1 and eq. (4.3)); the FS exponent equals the order of the twist of $Z(\\mathcal C)$ (their Thm 5.5);\n"
"- the Galois action on twists: $\\theta_{\\hat\\sigma(i)}/\\sigma^2(\\theta_i)=\\zeta/\\sigma^2(\\zeta)$, where $\\zeta$ is a sixth root of the anomaly (Dong–Lin–Ng, arXiv:1201.6644, Prop. 4.7). The centre has anomaly $1$, so $\\sigma^2(\\theta_i)=\\theta_{\\hat\\sigma(i)}$;\n"
"- the Cauchy theorem: the primes dividing $\\dim Z(\\mathcal C)$ and $\\operatorname{ord}(T)$ coincide (Bruillard–Ng–Rowell–Wang, arXiv:1310.7050, as stated in its abstract).\n\n"
"What remains unrefereed is the derivations built on these theorems: the central inventories, the moment formulas and the lifting lemma. Sessions 33, 35 and 37 replayed them with independent exact implementations. The chain excludes none of the categorified controls, but no specialist has reviewed it. So every case stays **open** in the table, as a conditional exclusion awaiting review.")
assert s.count(a) == 1
s = s.replace(a, b)
a2 = "The primary-text hypotheses of the cited categorical theorems (induced unit, Galois action on $T$, indicators, descent, spherical Cauchy) have **not** been verified. So $R(C_5,15)$ stays **open** in the table above."
b2 = "The cited theorems were later checked against primary texts (premise audit, below). The derivations have not been refereed, so $R(C_5,15)$ stays **open** in the table above."
assert s.count(a2) == 1
s = s.replace(a2, b2)
a3 = "A proposed pseudo-unitary exclusion of $R(\\mathbb Z_5,15)$ awaits verification of its cited premises (§4.3)."
b3 = "Proposed pseudo-unitary exclusions of $R(\\mathbb Z_5,15)$ and $R(\\mathbb Z_4,12)$, and of odd $k$ for $C_p$ with $p\\le47$, await specialist review of their derivations; their cited theorems have been checked (§4.3)."
assert s.count(a3) == 1
s = s.replace(a3, b3)
open(p, 'w').write(s)
print('ok')
