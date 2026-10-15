### 4.4 Odd-order groups with odd $k$

> **Theorem 4.4** (campaign session 39; proof checked line by line in the main workflow; algebraic core Lean-checked; not externally refereed). Let $G$ be a finite group of odd order $n$ and let $k\ge3$ be odd. No pseudo-unitary fusion category over $\mathbb C$ has the near-group fusion ring $R(G,kn)$.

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
- **Lean.** Steps 5–6, the elimination from the indicator equations to $k=1$, are machine-checked as `nearGroup_indicator_core` and `nearGroup_k_eq_one_of_indicator`, with steps 1–4 as hypotheses (§11.3). Step 4, the number theory ($\sigma_2(\sqrt s)=-\sqrt s$ for squarefree $s\equiv5\pmod 8$ with $s\mid M$, $M$ odd, $\sigma_2(\zeta_M)=\zeta_M^2$), is machine-checked as `cyclotomic_two_neg` (2026-09-29, by prime Gauss sums). The assembly of the whole argument from the Ng–Schauenburg formula and the other categorical inputs, carried as named hypotheses, is `NearIntegralIndicatorData.kappa_eq_N` and `nearGroup_k_eq_one` in `NearIntegralIndicator.lean` (§11.5, item 10): every input is a field of `NearIntegralIndicatorData` (the fields include the parity and numerical setup) and, for `nearGroup_k_eq_one`, the relation $\kappa=Nk$. Since 2026-09-29 (late) the statement also exists **for a spherical fusion realization**: `CentreData.kappa_eq_N` and `CentreData.k_eq_one` (`SphericalBridge.lean`, §11.5 item 15) start from a `SphericalRealization`, assume the rank-one and parity hypotheses, derive the ring-side quantities from the category (dimension character, non-vanishing, absorption), and take the Drinfeld-centre inputs collected in `CentreData` as supplied data whose existence is not formalized. The fields are a numerical interface to those inputs (some are the literature statements, some their numerical consequences, some auxiliary choices; see §11.5 item 10). With `d` read as $\mathrm{FPdim}\,\rho$ they cover the pseudo-unitary case; with `d=\dim\rho$ and $\dim c=d_c$ (from $c\rho=d_c\rho$ and $\dim\rho\neq0$) they cover every spherical structure, for either root $d$.
- **Validation.** On the real centres of $C_3{+}3$ and $C_5{+}5$, computed from Izumi's Cuntz data, session 38 found $\nu_2(\rho)=1=k$, as the elimination predicts. For $C_3{+}6$ it found $\nu_2(\rho)=1\ne k=2$, consistent with that centre's even twist exponent 12.
- **Novelty.** Our literature scan (§8) did not find this argument, but it is short and uses standard tools; specialists may know it.

**Corollary 4.5 (rank-one extensions; main-workflow generalization of Theorem 4.4; Lean-checked from the named inputs of §11.5 item 10; not refereed).** Let $\mathcal C$ be a spherical fusion category whose Grothendieck ring is a rank-one extension $R(K,\kappa)$ (§3). Here $K$ is an integral fusion ring with $N=\mathrm{FPdim}\,K$, $c\rho=\rho c=d_c\rho$ and $\rho^2=\sum_{c\in K}d_c\,c+\kappa\rho$. If $N$ and $\kappa$ are both odd, then $\nu_2(\rho)=\kappa/N$, and hence $\kappa=N$.

The simples of $K$ span an integral fusion subcategory of odd dimension $N$. By Ng–Schauenburg (arXiv:math/0601012, Cor. 8.2(ii)), an integral spherical fusion category with a nontrivial self-dual simple has even dimension. So $\mathbf 1$ is the only self-dual simple in $K$, and $\sum_{c\in K}d_c\,\nu_2(c)=1$. Integral fusion categories are pseudo-unitary, and self-duality depends only on the ring, so this holds for any spherical structure on $\mathcal C$.

*Proof.* Repeat the proof of Theorem 4.4 with $n$ replaced by $N$, $nk$ by $\kappa$ and $a_Z$ by $\sum_{c\in K}d_c[F(Z):c]$. For a general spherical structure write $x=\dim\rho\neq0$; then $c\rho=d_c\rho$ gives $\dim(c)\,x=d_c\,x$, so $\dim c=d_c$, $x^2=N+\kappa x$ and $\dim Z=\sum_cd_c[F(Z):c]+x[F(Z):\rho]$, and the argument below is unchanged with $d=x$ (either root). Summing the Ng–Schauenburg formula with weights $d_c$ gives $A_j+dB_j=D\sum_cd_c\nu_j(c)$. The norm $DD'=N(4N+\kappa^2)$ is odd, and $\kappa^2+4N\equiv5\pmod8$. Elimination gives $B_1=B_2=\kappa$, $NC_1=\kappa d'$ and $NC_2=\kappa d$, so $N\nu_2(\rho)=\kappa$. $\square$

The corollary does not use the Dong–Schopieray divisibility $N\mid\kappa$. For near-groups with $n$ odd it gives $m=n$ for every odd $m$, in agreement with Nikshych–Ostrik Thm A.6 (irrational near-groups have $n\mid m$). For the conjecture, it shows that **no spherical fusion category categorifies a violator $R(K,M)$ with $\mathrm{FPdim}\,K$ and $M$ both odd**, because a violator has $M\ge3N-\operatorname{rank}K+1>N$. What remains for rank-one extensions is even $N$, or even $\kappa$. The algebraic core is Lean-checked as `nearIntegral_indicator_core` and `nearIntegral_kappa_eq_of_indicator`.

*The even-parity case: square moments* (session 40; identities checked in-house; certificates proved exactly for all orders and refereed on 2026-09-29, see *Tail bound and exact certificates* below). Let $\mathcal C$ be spherical with ring $R(K,\kappa)$ and $\Delta=\kappa^2+4N$ not a square. Put $x=\dim\rho$, $x'=\kappa-x$ and $t_j=\sum_{c\in K}d_c\nu_j(c)$.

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

The controls $R(C_3,6)$ ($16\le22$), $R(C_2,2)$, Fibonacci and $R(C_n,n)$ for $n\le7$ survive. The known exclusions $R(C_3,12)$, $R(C_1,2)$ and $R(C_1,4)$ are recovered. The main workflow re-derived $B_j$, $A_j$, $P_j$ and $W$.

*Independent checks of the certificates.*
- **Session 42 (adversarial referee).** Confirmed steps 1–4. Found that the $\mathbb Q(\sqrt{10})$ functional behind the $R(C_4,12)$ and $R(C_2\times C_2,12)$ bounds exceeds 1 at a primitive cube root of unity ($3/2$; checked by hand in-house). Repaired it, and re-derived every other certificate for all conductors.
- **Main workflow (third implementation).** After averaging over $\mathbb Q(\sqrt s)$-Galois orbits, the moment problem for $j=1,2$ becomes an exact four-row linear program over orbits of roots of unity. It was solved over all orders $\le3400$, for both roots $x$, both signs of $\nu_2(\rho)$ and every admissible $t_2$. The dual functionals were then checked to be $\le1$ on every orbit of order $\le5000$ (script `lp_all_main_workflow_check.py` in the campaign scratch directory).

| Ring | min mass (LP; dual value) | $W$ |
|---|---|---|
| $R(C_4,12)$, $R(C_2\times C_2,12)$ | $89$ | $151/2$ |
| $R(C_4,16)$ | $134$ | $128$ |
| $R(C_5,20)$ | $203$ | $202$ |
| $R(C_6,18)$, $R(\mathrm{Rep}\,S_3,18)$ | $575/2$ | $339/2$ |
| $R(C_7,28)$ | $1022$ | $398$ |
| $R(C_3,12)$ (Larson) | $158$ | $70$ |
| $R(C_1,2)$ (Ostrik) | $8$ | $2$ |
| controls: Fibonacci, $R(C_3,3)$, $R(C_5,5)$, $R(C_3,6)$, $R(C_2,2)$ | $2,8,7,16,4$ | $2,10,22,22,11/2$ (all survive) |

For $R(C_4,12)$ the weakest branch ($t_2=0$) needs 89. Session 42's figure of 121 is the $t_2=2$ branch. For Fibonacci the minimum equals $W$ exactly, as the real centre data require. A first run of the main-workflow LP had a bug: squaring moves an odd-order orbit by the character value at 2. That run "excluded" Fibonacci and $R(C_3,3)$; the controls caught it before anything was recorded.

*Tail bound and exact certificates (2026-09-29; gpt-6-astra referee, constants and certificates re-derived and checked exactly in the main workflow).* Fix $F=\mathbb Q(\sqrt s)\subset\mathbb R$ with $\sqrt s>0$, $\delta=\operatorname{disc}F$ ($=s$ if $s\equiv1\pmod 4$, else $4s$), $h=\sqrt{\delta/s}\in\{1,2\}$, $H=\varphi(\delta)$, and let $\chi_\delta$ be the primitive quadratic character of conductor $\delta$. The weights $w_\xi$ are rational, so the moment equations may be averaged over $\mathrm{Gal}(L/F)$ for one cyclotomic field $L\supset F$ containing all supported roots; a root $\xi=\zeta_m^u$ of order $m$ averages to $a(\xi)+b(\xi)\sqrt s$ with
$$a(\xi)=\frac{\mu(m)}{\varphi(m)},\qquad b(\xi)=\begin{cases}0,&\delta\nmid m,\\ \dfrac{h\,\chi_\delta(u)\,\mu(q)\,\chi_\delta(q)}{\varphi(m)},& m=\delta q,\end{cases}$$
by the induced Gauss-sum evaluation $\sum_{(a,m)=1}\chi_\delta(a)\zeta_m^a=\mu(q)\chi_\delta(q)\sqrt\delta$. For $\xi^2$ the order is $m/\gcd(m,2)$ and, for odd $m$, the label $\chi_\delta(u)$ becomes $\chi_\delta(2u)$ (the sign rule that the first LP run missed). Hence $|a|\le1/\varphi(m)$, $|b|\le h/\varphi(m)$, and a nonzero $b$ requires $m=\delta q$ with $q$ squarefree and coprime to $\delta$, so $|b|=h/(H\varphi(q))$. A dual certificate $y\in\mathbb Q^4$ with $f_y(\xi)=y\cdot(a_1,b_1,a_2,b_2)\le1$ for every root of unity and $y\cdot(P_1,P_2)>W$ refutes the moment problem by weak duality (no strong duality or rationality of $y$ is needed).

*Tail.* With $S\ge\|y\|_1$, the elementary bound $\varphi(m)\ge8(m/30)^{7/8}$ (the factor $p^{a/8}(1-1/p)$ is $\ge1$ for $p\ge7$; the product of the three exceptional factors at $p=2,3,5$ is $8/30^{7/8}$; checked for $m\le12{,}000$ in-house) gives $\varphi(m)\ge S$ for $m\ge M_S:=\lceil30(S/8)^{8/7}\rceil$. Let $\mathcal Q=\{q\ \text{squarefree},\ (q,\delta)=1,\ \varphi(q)<hS/H\}$ (here always $\subseteq\{1,2,3\}$). Then for every $\xi$ of order $n>N_0:=\max(2M_S,\,2\delta\max\mathcal Q)$ each coordinate has absolute value $\le1/S$, so $|f_y(\xi)|\le1$. The cutoffs are

| ring(s) | $(s,\delta,H,h)$ | $S$ | $M_S$ | $\mathcal Q$ | $N_0$ |
|---|---|---|---|---|---|
| $R(C_4,12)$, $R(C_2^2,12)$ | $(10,40,16,2)$ | $18$ | $76$ | $\{1,3\}$ | $240$ |
| $R(C_4,16)$ | $(17,17,16,1)$ | $19$ | $81$ | $\{1,2\}$ | $162$ |
| $R(C_5,20)$ | $(105,105,48,1)$ | $51$ | $250$ | $\{1,2\}$ | $500$ |
| $R(C_6,18)$, $R(\mathrm{Rep}\,S_3,18)$ | $(87,348,112,2)$ | $227/2$ | $622$ | $\{1\}$ | $1244$ |
| $R(C_7,28)$ | $(203,812,336,2)$ | $675/2$ | $2161$ | $\{1,3\}$ | $4872$ |
| $R(C_3,12)$, $R(C_1,2)$ | $(39,156,48,2)$, $(2,8,4,2)$ | $99/2$, $6$ | $241$, $22$ | $\{1\}$, $\{1,3\}$ | $482$, $48$ |

Every $N_0\le4872$, so the finite check below covers all remaining orders.

*Certificates.* Write $\kappa=Nk$, $\Delta=c^2s$, $x-x'=\eta c\sqrt s$ ($\eta=\pm1$), $\nu=\nu_2(\rho)=\pm1$, $t=t_2$, $v=\nu-kt/2$; then $(P_1,P_2)$ has coordinates $p=(-k^2/2,\,-\eta ck/2,\,-k^2/2,\,\eta cv)$. For $\eta=-1$ negate the second and fourth entries of $y$. With $e_\delta=1$ if $\delta\equiv4\pmod 8$ and $0$ if $8\mid\delta$, the certificates are
$$E_\delta^{\sigma}=\bigl(-\tfrac32,\,-\tfrac{H-e_\delta}2,\,-\tfrac12,\,\tfrac{\sigma H}2\bigr),\quad A_\delta=\bigl(-\tfrac32,\,-H+\tfrac12,\,-\tfrac12,\,\tfrac32\bigr),\quad B_\delta=\bigl(-\tfrac32,\,\tfrac32,\,-\tfrac12,\,-H+\tfrac12\bigr),\quad Z_\delta=(0,0,0,-H),$$
used as $E^{\sigma(v)}_\delta$ ($\sigma(v)v=|v|$) for $R(C_4,12)$, $R(C_2^2,12)$, $R(C_6,18)$, $R(\mathrm{Rep}\,S_3,18)$; $E^{-1}_\delta$ for $R(C_7,28)$, $R(C_3,12)$, $R(C_1,2)$; $A_{17}$ ($t=0$) and $Z_{17}$ ($t=2$) for $R(C_4,16)$; $A_{105}$ ($\nu=1$) and $B_{105}$ ($\nu=-1$) for $R(C_5,20)$. The referee proved $f\le1$ at every order for each of these by hand (the rational part is $\le1$ always; a nonzero quadratic part occurs only at $m\in\{\delta r,2\delta r,4\delta r\}$ with $r$ odd squarefree coprime to $\delta$, where the bound is explicit), and their least dual values over all branches $(\eta,\nu,t)$ are the "min mass" column of the table above: $89,134,203,575/2,1022$ against $W=151/2,128,202,339/2,398$ ($158>70$ and $8>2$ for the known exclusions). The main workflow re-checked all of this with exact rational arithmetic (`exact_certificates_check.py` in the campaign scratch directory, 2026-09-29): for every certificate vector used, $f_y(\xi)\le1$ on every orbit of order $n\le12{,}000$ (maximum exactly $1$); every dual value exceeds $W$; every $N_0\le12{,}000$; and the $\varphi$ bound holds for $m\le12{,}000$. The controls get no refutation from this family, as required (for Fibonacci the family is not even dual-feasible). The earlier floating-point LP checker is superseded for the certificate check; its "min mass" values are the same dual values, and the referee reconstructed matching exact primal solutions.

*Categorical reduction, made explicit by the referee.* (i) $\dim c=d_c$ for $c\in K$ from $c\rho=d_c\rho$ and $\dim\rho\ne0$, so $\dim\mathcal C=2N+\kappa x$. (ii) The equivariance $\sigma_u(t_j)=t_{uj}$ follows from the indicator formula of the integral subcategory itself, $t_j=\frac1N\sum_{Y\in\mathrm{Irr}\,Z(\mathcal D)}(\dim Y)^2\theta_Y^j$ with integer $\dim Y$; it is not a Galois rule for individual indicators. (iii) $V\subset I(\mathbf 1)$ with $F(V)=\mathbf 1+k\rho$, $k=\kappa/N\in\mathbb Z$, comes from Ostrik's induced-unit theorem, irrationality of $x$ and positivity; $\mathbf 1$ and $V$ have twist one. (iv) $(A_0,B_0,C_0)=(2N^2,N\kappa,2N+\kappa^2)$ from $FI(R)=2NR+N\kappa\rho$, $FI(\rho)=\kappa R+(2N+\kappa^2)\rho$ with $R=\sum_cd_cc$. (v) The branch sets $t_2\in\{0,2\}$ ($C_4,C_6,C_2$), $\{-2,0,2,4\}$ ($C_2^2$, $\mathrm{Rep}\,S_3$), $\{1\}$ ($C_1,C_3,C_5,C_7$) cover every assignment of $\nu_2\in\{0,\pm1\}$ to the simples of $K$.

**Status.** With the tail bound and the exact certificates, the exclusions of $R(C_4,12)$, $R(C_2\times C_2,12)$, $R(C_4,16)$, $R(C_5,20)$, $R(C_6,18)$, $R(\mathrm{Rep}\,S_3,18)$ and $R(C_7,28)$ as spherical fusion categories are proved, and **MB holds for all spherical fusion categories with $M\le15$ (T3.20(c))**, subject to a human specialist's reading of the categorical reduction (i)–(v), which has been checked in-house and by the gpt-6-astra referee but not by a human. The certificates are not formalized in Lean (§11.5, item 11). Evidence: session 40, `method-experiments/square-moment-independent-audit/v0002/experiments/0002`; the referee report and `exact_certificates_check.out` in the campaign scratch directory.

*Even $k$ and even $|G|$* (session 39, proposer-level, not checked in-house). A coupled quadratic-trace bound over all conductors gives proposed contradictions in every retained inventory branch for $R(C_3,12)$ (Larson-excluded, a consistency check), $R(C_5,20)$ (weighted root mass $203>202$), $R(C_7,28)$, $R(C_4,16)$ and $R(C_6,18)$ (both the full-$C_6$ and the 42 central-fermion branches). $R(C_3,6)$ survives, as it must, and $R(C_5,10)$ is unresolved. These rest on the inventory computations, which are not refereed. Evidence: session 39, `method-experiments/independent-moment-proof-audit/v0001/experiments/0003`.

