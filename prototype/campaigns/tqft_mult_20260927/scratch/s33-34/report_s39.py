import sys
p = sys.argv[1]
s = open(p).read()
sec = r"""### 4.4 Odd-order groups with odd $k$

> **Theorem 4.4** (campaign session 39; proof checked line by line in the main workflow; not externally refereed). Let $G$ be a finite group of odd order $n$ and let $k\ge3$ be odd. No pseudo-unitary fusion category over $\mathbb C$ has the near-group fusion ring $R(G,kn)$.

*Proof.* Use the canonical spherical structure. Put $d=\mathrm{FPdim}\,\rho$, a root of $x^2=n+nk\,x$; its conjugate is $d'=nk-d=-n/d$. The global dimension is $D=n+d^2=2n+nkd$, with $DD'=n^2(nk^2+4)$. For a simple object $Z$ of the modular category $Z(\mathcal C)$, write $F(Z)=\sum_g u_{Z,g}\,g+b_Z\,\rho$, put $a_Z=\sum_gu_{Z,g}$ (so $\dim Z=a_Z+b_Zd$), and put
$$A_j=\sum_Za_Z^2\theta_Z^j,\qquad B_j=\sum_Za_Zb_Z\theta_Z^j,\qquad C_j=\sum_Zb_Z^2\theta_Z^j .$$

1. **Indicator equations.** By the Ng–Schauenburg formula $\nu_j(V)=D^{-1}\sum_Z\theta_Z^j\dim Z\,[F(Z):V]$ (arXiv:math/0601012, Thm 4.1 and (4.3)),
$$A_j+dB_j=D\sum_g\nu_j(g),\qquad B_j+dC_j=D\,\nu_j(\rho).$$
2. **Invertibles.** $\nu_1(V)=\dim\mathrm{Hom}(\mathbf 1,V)$. Since $n$ is odd, $\mathbf 1$ is the only self-dual invertible, so $\sum_g\nu_1(g)=\sum_g\nu_2(g)=1$. Also $\nu_1(\rho)=0$.
3. **Odd exponent.** $DD'$ is odd, so no prime above $2$ divides $D$. By the Cauchy theorem (Bruillard–Ng–Rowell–Wang, arXiv:1310.7050), the twist exponent $N$ of $Z(\mathcal C)$ is odd.
4. **The Galois automorphism $\sigma_2$.** Write $n(nk^2+4)=c^2s$ with $s$ squarefree. Since $n$ and $k$ are odd, $n(nk^2+4)\equiv5\pmod8$, hence $s\equiv5\pmod8$. Let $M=\mathrm{lcm}(N,|s|)$, which is odd. The automorphism $\sigma_2:\zeta_M\mapsto\zeta_M^2$ squares every twist. On $\mathbb Q(\sqrt s)$ it acts as the Frobenius at $2$, which is non-trivial because $2$ is inert there. So $\sigma_2(d)=d'$ and $\sigma_2(D)=D'$. Because $a_Z,b_Z\in\mathbb Z$, $\sigma_2$ maps $(A_1,B_1,C_1)$ to $(A_2,B_2,C_2)$.
5. **Elimination.** Apply $\sigma_2$ to $A_1+dB_1=D$ to get $A_2+d'B_2=D'$. Subtract this from $A_2+dB_2=D$: $(d-d')B_2=D-D'=nk(d-d')$, so $B_2=nk$, and then $B_1=\sigma_2^{-1}(nk)=nk$. From $B_1+dC_1=0$, $C_1=-nk/d=kd'$, so $C_2=\sigma_2(C_1)=kd$.
6. **Conclusion.** $D\,\nu_2(\rho)=B_2+dC_2=nk+kd^2=kD$, so $\nu_2(\rho)=k$. But $\rho$ is self-dual, so $\nu_2(\rho)=\pm1$. Hence $k=1$. $\square$

*Remarks.*
- **Scope.** The proof uses neither cyclicity nor primality, nor any central-lifting or inventory computation. It therefore replaces the finite-grid arguments of sessions 33, 35 and 37 for odd $k$. It also extends beyond pseudo-unitary categories, to any spherical structure; this extension was checked in-house. In a spherical structure $\dim g=\pm1$ and $\dim(g)^n=1$ with $n$ odd, so $\dim g=1$. Then $\dim\rho\in\{d,d'\}$, and the argument is symmetric in $d\leftrightarrow d'$.
- **Consistency with known cases.** $k=1$ gives $\nu_2(\rho)=1$ (the $m=n$ families exist). $n=1$ recovers Ostrik's rank-2 exclusion of $X^2=\mathbf 1+kX$ for odd $k\ge3$. $G=C_3$, $k=3$ agrees with Larson, and $G=C_7$, odd $k$ agrees with Schopieray Prop 4.4. The known $\mathbb Z_3{+}6$ has $k=2$ and is untouched: for even $k$ the norm $n^2(nk^2+4)$ is even and step 3 fails.
- **New cases.** It settles every odd $k$ for odd-order groups, e.g. $R(C_5,15)$, $R(C_5,25)$ and $R(C_3\times C_3,27)$, for pseudo-unitary (indeed spherical) categories.
- **Novelty.** Our literature scan (§8) did not find this argument, but it is short and uses standard tools; specialists may know it.

*Even $k$ and even $|G|$* (session 39, proposer-level, not checked in-house). A coupled quadratic-trace bound over all conductors gives proposed contradictions in every retained inventory branch for $R(C_3,12)$ (Larson-excluded, a consistency check), $R(C_5,20)$ (weighted root mass $203>202$), $R(C_7,28)$, $R(C_4,16)$ and $R(C_6,18)$ (both the full-$C_6$ and the 42 central-fermion branches). $R(C_3,6)$ survives, as it must, and $R(C_5,10)$ is unresolved. These rest on the inventory computations, which are not refereed. Evidence: session 39, `method-experiments/independent-moment-proof-audit/v0001/experiments/0003`.

"""
anchor = "## 5. Companion conjecture: the braided dimension gap"
assert s.count(anchor) == 1
s = s.replace(anchor, sec + anchor)
# §4.3 table rows
a = "| 5 | $C_5$ | **open** for every $k\\ge3$: $R(C_5,15)$, $\\sigma=(105\\sqrt5-243)/2$; … | $5\\equiv1\\bmod4$, so Schopieray Prop 4.4–4.5 do not apply. A proposed pseudo-unitary exclusion of $R(C_5,15)$ is under review (below). |"
b = "| 5 | $C_5$ | odd $k\\ge3$ **excluded** for pseudo-unitary (indeed spherical) categories (Theorem 4.4, not refereed); even $k\\ge4$ **open**: $R(C_5,20)$, … | Theorem 4.4. $5\\equiv1\\bmod4$, so Schopieray Prop 4.4–4.5 do not apply. |"
assert s.count(a) == 1
s = s.replace(a, b)
# status table row
a = "| No pseudo-unitary categorification of $R(C_5,15)$, $R(C_4,12)$, or $R(C_p,kp)$ for odd primes $p\\le47$ and odd $k$ with $3\\le k\\le11$ | conditional exclusion: cited theorems checked in primary texts, derivations replayed by independent exact implementations, not refereed | §4.3 |"
b = ("| No pseudo-unitary (indeed spherical) categorification of $R(G,kn)$ for $\\lvert G\\rvert=n$ odd and $k\\ge3$ odd | proved on paper (session 39; checked line by line in-house; not refereed) | T4.4 |\n"
     "| No pseudo-unitary categorification of $R(C_4,12)$, $R(C_4,16)$, $R(C_6,18)$, $R(C_5,20)$, $R(C_7,28)$ | proposed: inventory-based trace bounds (sessions 37, 39), not refereed | §4.3, §4.4 |")
assert s.count(a) == 1
s = s.replace(a, b)
# summary bullet near line 55 (conditional results) -> add pointer in headline list: find BG companion bullet and insert before it
a = "- **Companion conjecture BG (§5, open).**"
b = "- **Odd-order near-groups (§4.4).** For $|G|$ odd and $k\\ge3$ odd, no pseudo-unitary (indeed spherical) fusion category has the ring $R(G,k|G|)$ (Theorem 4.4, a short Frobenius–Schur/Galois argument; not refereed). Only even $k$ and even $|G|$ remain for near-groups.\n- **Companion conjecture BG (§5, open).**"
assert s.count(a) == 1
s = s.replace(a, b)
# open problems pointer
a = "Proposed pseudo-unitary exclusions of $R(\\mathbb Z_5,15)$ and $R(\\mathbb Z_4,12)$, and of odd $k$ for $C_p$ with $p\\le47$, await specialist review of their derivations; their cited theorems have been checked (§4.3)."
b = "$R(\\mathbb Z_5,15)$ is excluded for pseudo-unitary categories by Theorem 4.4 (not refereed). A proposed exclusion of $R(\\mathbb Z_4,12)$ awaits review of its inventory derivation (§4.3)."
assert s.count(a) == 1
s = s.replace(a, b)
open(p, 'w').write(s)
print('ok')
s = open(p).read()
a = "The cited theorems were later checked against primary texts (premise audit, below). The derivations have not been refereed, so $R(C_5,15)$ stays **open** in the table above."
b = "The cited theorems were later checked against primary texts (premise audit, below). Theorem 4.4 (§4.4) then gave a much shorter proof that needs no inventory. So the table lists $R(C_5,15)$ as excluded for pseudo-unitary categories, resting on Theorem 4.4 rather than on this chain."
assert s.count(a) == 1
s = s.replace(a, b)
a = "So every case stays **open** in the table, as a conditional exclusion awaiting review."
b = "For odd $k$ this chain is superseded by Theorem 4.4, which needs no lifting or inventory. The exclusion of $R(C_4,12)$ remains conditional on the unrefereed inventory derivation, so $C_4$ stays **open** in the table."
assert s.count(a) == 1
s = s.replace(a, b)
open(p, 'w').write(s)
print('ok2')
s = open(p).read()
a = "MB holds for all fusion categories with $M\\le15$ iff neither $R(\\mathbb Z_4,12)$ nor $R(\\mathbb Z_5,15)$ is categorifiable."
b = "MB holds for all fusion categories with $M\\le15$ iff neither $R(\\mathbb Z_4,12)$ nor $R(\\mathbb Z_5,15)$ is categorifiable. Theorem 4.4 (§4.4) excludes spherical categorifications of $R(\\mathbb Z_5,15)$, so among spherical (e.g. pseudo-unitary) categories only $R(\\mathbb Z_4,12)$ remains."
assert s.count(a) == 1
s = s.replace(a, b)
open(p, 'w').write(s)
print('ok3')
