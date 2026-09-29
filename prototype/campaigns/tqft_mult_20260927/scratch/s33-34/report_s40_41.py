import sys
p = sys.argv[1]
s = open(p).read()
a = r"""*Even $k$ and even $|G|$* (session 39, proposer-level, not checked in-house)."""
b = r"""*The even-parity case: square moments* (session 40; identities checked in-house; certificates not refereed). Let $\mathcal C$ be spherical with ring $R(K,\kappa)$ and $\Delta=\kappa^2+4N$ not a square. Put $x=\dim\rho$, $x'=\kappa-x$ and $t_j=\sum_{c\in K}d_c\nu_j(c)$.

Choose a Galois automorphism $\sigma_u$ ($\zeta\mapsto\zeta^u$) that exchanges $x$ and $x'$. Apply it to the aggregate equation at index $j$ and subtract the equation at index $uj$, using $\sigma_u(t_j)=t_{uj}$, which holds by the Galois symmetry of the integral subcategory. This gives, for every $j$ and with no parity assumption,
$$B_j=\kappa\,t_j,\qquad A_j=2N\,t_j .$$
The induced unit contains $V$ with $F(V)=\mathbf 1+k\rho$, where $k=\kappa/N\in\mathbb Z$. Complete the square with weights $w_Z=(b_Z-ka_Z/2)^2\ge0$ and remove the two twist-one summands $\mathbf 1,V$ of $I(\mathbf 1)$. Then
$$P_j:=\sum_{Z\ne\mathbf 1,V}w_Z\theta_Z^j=(x-x')\bigl(\nu_j(\rho)-kt_j/2\bigr)-k^2/2,\qquad \sum_{Z\ne\mathbf 1,V}w_Z=W=2N+\tfrac{(N^2-1)k^2}{2}.$$
In the odd case ($t_1=t_2=1$) this reproduces $\nu_2(\rho)=k$. In general it is a moment problem: nonnegative rational weights of total mass $W$ on roots of unity must realize the forced $P_1,P_2$.

Session 40 found exact dual certificates, trace bounds valid for roots of unity of every conductor. Each shows that the mass needed exceeds $W$ for:
- $R(C_5,20)$: $203>202$;
- $R(C_7,28)$: $680>398$;
- $R(C_4,12)$: $251/2>151/2$;
- $R(C_4,16)$: $192>128$;
- $R(C_6,18)$ and $R(\mathrm{Rep}\,S_3,18)$: $345/2>339/2$;
- $R(C_2\times C_2,12)$: $443/2>151/2$.

The controls $R(C_3,6)$ ($16\le22$), $R(C_2,2)$, Fibonacci and $R(C_n,n)$ for $n\le7$ survive. The known exclusions $R(C_3,12)$, $R(C_1,2)$ and $R(C_1,4)$ are recovered. The main workflow re-derived $B_j$, $A_j$, $P_j$ and $W$; the certificates were replayed only by a second implementation inside the session. **If the certificates are confirmed, $R(C_4,12)$ is excluded, and MB holds for all spherical fusion categories with $M\le15$ (T3.20(c)).** Some margins are a single unit, so an independent check of the certificates is the next step. Evidence: session 40, `method-experiments/square-moment-independent-audit/v0002/experiments/0002`.

*Even $k$ and even $|G|$* (session 39, proposer-level, not checked in-house)."""
assert s.count(a) == 1
s = s.replace(a, b)
a = r"""| No pseudo-unitary categorification of $R(C_4,12)$, $R(C_4,16)$, $R(C_6,18)$, $R(C_5,20)$, $R(C_7,28)$ | proposed: inventory-based trace bounds (sessions 37, 39), not refereed | §4.3, §4.4 |"""
b = r"""| No spherical categorification of $R(C_4,12)$, $R(C_4,16)$, $R(C_5,20)$, $R(C_6,18)$, $R(C_7,28)$, $R(\mathrm{Rep}\,S_3,18)$, $R(C_2\times C_2,12)$ | proposed: inventory-free square-moment certificates (session 40; identities checked in-house; certificates not refereed), earlier inventory-based bounds (sessions 37, 39) | §4.4 |"""
assert s.count(a) == 1
s = s.replace(a, b)
# BG m=3 note after the session-36 paragraph
a = r"""Session 36 also gave a proposer-level argument, not re-derived here, that $m=3$ and $\theta_X=1$ force $d_X\ge4$."""
b = r"""Session 36 also gave a proposer-level argument, not re-derived here, that $m=3$ and $\theta_X=1$ force $d_X\ge4$. Session 41 extended this for $m=3$ (proposer-level). $d_X\ge4$ holds whenever $[\mathbb Q(d_X):\mathbb Q]\le2$, or the generated rank is $\le6$, or $\theta_X^3=1$. A violation with $m=3$ would need the shape $X^2=\mathbf 1+3X+Y$ with $Y$ self-dual and $\varphi\le d_Y<3$, a dimension field of degree $\ge3$, generated rank $\ge7$ and $\theta_X^3\ne1$."""
assert s.count(a) == 1
s = s.replace(a, b)
open(p, 'w').write(s)
print('ok')
