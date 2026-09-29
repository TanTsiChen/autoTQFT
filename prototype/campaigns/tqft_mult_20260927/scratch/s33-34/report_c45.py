import sys
p = sys.argv[1]
s = open(p).read()
anchor = "*Even $k$ and even $|G|$* (session 39, proposer-level, not checked in-house)."
add = r"""**Corollary 4.5 (rank-one extensions; main-workflow generalization of Theorem 4.4; algebraic core Lean-checked; not refereed).** Let $\mathcal C$ be a spherical fusion category whose Grothendieck ring is a rank-one extension $R(K,\kappa)$ (§3). Here $K$ is an integral fusion ring with $N=\mathrm{FPdim}\,K$, $c\rho=\rho c=d_c\rho$ and $\rho^2=\sum_{c\in K}d_c\,c+\kappa\rho$. If $N$ and $\kappa$ are both odd, then $\nu_2(\rho)=\kappa/N$, and hence $\kappa=N$.

The simples of $K$ span an integral fusion subcategory of odd dimension $N$. By Ng–Schauenburg (arXiv:math/0601012, Cor. 8.2(ii)), an integral spherical fusion category with a nontrivial self-dual simple has even dimension. So $\mathbf 1$ is the only self-dual simple in $K$, and $\sum_{c\in K}d_c\,\nu_2(c)=1$. Integral fusion categories are pseudo-unitary, and self-duality depends only on the ring, so this holds for any spherical structure on $\mathcal C$.

*Proof.* Repeat the proof of Theorem 4.4 with $n$ replaced by $N$, $nk$ by $\kappa$ and $a_Z$ by $\sum_{c\in K}d_c[F(Z):c]$. Summing the Ng–Schauenburg formula with weights $d_c$ gives $A_j+dB_j=D\sum_cd_c\nu_j(c)$. The norm $DD'=N(4N+\kappa^2)$ is odd, and $\kappa^2+4N\equiv5\pmod8$. Elimination gives $B_1=B_2=\kappa$, $NC_1=\kappa d'$ and $NC_2=\kappa d$, so $N\nu_2(\rho)=\kappa$. $\square$

The corollary does not use the Dong–Schopieray divisibility $N\mid\kappa$. For near-groups with $n$ odd it gives $m=n$ for every odd $m$, in agreement with Nikshych–Ostrik Thm A.6 (irrational near-groups have $n\mid m$). For the conjecture, it shows that **no spherical fusion category categorifies a violator $R(K,M)$ with $\mathrm{FPdim}\,K$ and $M$ both odd**, because a violator has $M\ge3N-\operatorname{rank}K+1>N$. What remains for rank-one extensions is even $N$, or even $\kappa$. The algebraic core is Lean-checked as `nearIntegral_indicator_core` and `nearIntegral_kappa_eq_of_indicator`.

"""
assert s.count(anchor) == 1
s = s.replace(anchor, add + anchor)
a = "| No pseudo-unitary (indeed spherical) categorification of $R(G,kn)$ for $\\lvert G\\rvert=n$ odd and $k\\ge3$ odd | proved on paper (session 39; checked line by line in-house; not refereed) | T4.4 |"
b = a + "\n| No spherical categorification of a rank-one extension $R(K,\\kappa)$ with $N=\\mathrm{FPdim}\\,K$ and $\\kappa$ both odd and $\\kappa\\ne N$; in particular, no spherical categorification of an MB violator with $N$ and $M$ odd | proved on paper (main workflow; uses NS Cor. 8.2(ii); algebraic core Lean-checked; not refereed) | C4.5 |"
assert s.count(a) == 1
s = s.replace(a, b)
a = "Only even $k$ and even $|G|$ remain for near-groups.\n"
b = "Only even $k$ and even $|G|$ remain for near-groups. The same argument excludes every spherical categorification of an MB violator $R(K,M)$ with $\\mathrm{FPdim}\\,K$ and $M$ both odd (Corollary 4.5).\n"
assert s.count(a) == 1
s = s.replace(a, b)
a = "| `nearGroup_indicator_core`, `nearGroup_k_eq_one_of_indicator` | algebraic core of Theorem 4.4 (steps 5–6); the indicator equations, the Galois automorphism and $\\nu_2=\\pm1$ are hypotheses | proved |"
b = a + "\n| `nearIntegral_indicator_core`, `nearIntegral_kappa_eq_of_indicator` | algebraic core of Corollary 4.5: $N\\nu_2(\\rho)=\\kappa$, hence $\\kappa=N$ | proved |"
assert s.count(a) == 1
s = s.replace(a, b)
a = "**File:** `prototype/lean_budget/MultiplicityBudget.lean` (1,384 lines)"
b = "**File:** `prototype/lean_budget/MultiplicityBudget.lean` (1,440 lines)"
assert s.count(a) == 1
s = s.replace(a, b)
open(p, 'w').write(s)
print('ok')
