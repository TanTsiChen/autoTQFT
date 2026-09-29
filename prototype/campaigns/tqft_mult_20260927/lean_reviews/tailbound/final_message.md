A uniform cutoff \(N_0=4872\) suffices for every ring listed below. Thus no orders above 5000 remain unchecked. The supplied Python checker is numerical, however: it uses floating-point Gauss sums, `scipy.optimize.linprog`, rounded output, and a tolerance of \(10^{-9}\). It does not extract or verify rational certificates. The exact formulas and certificates below supply the missing arithmetic proof.

Let \(s>1\) be squarefree, fix the embedding
\[
F=\mathbb Q(\sqrt s)\subset\mathbb R,\qquad \sqrt s>0,
\]
and put
\[
\delta=\operatorname{disc}(F)=
\begin{cases}
s,&s\equiv1\pmod4,\\
4s,&s\not\equiv1\pmod4,
\end{cases}
\qquad
h=\sqrt{\delta/s}\in\{1,2\}.
\]

The moment problem relevant to §4.4 is the existence of finitely supported **rational** weights
\[
w_\xi\in\mathbb Q_{\ge0},\qquad \xi\in\mu_\infty,
\]
such that
\[
\sum_\xi w_\xi=W,\qquad
\sum_\xi w_\xi\xi=P_1,\qquad
\sum_\xi w_\xi\xi^2=P_2,
\]
where \(W\in\mathbb Q_{\ge0}\) and
\[
P_j=p_{j,0}+p_{j,1}\sqrt s\in F.
\]
Write
\[
p=(p_{1,0},p_{1,1},p_{2,0},p_{2,1})\in\mathbb Q^4.
\]

Rationality of the original weights is essential to the averaging argument. The real LP introduced after averaging is a relaxation in the four coordinate equations; it is not the unaveraged moment problem with arbitrary real weights. For example, real weights
\[
w_1=\frac{2+\sqrt2}{2},\qquad
w_{-1}=\frac{2-\sqrt2}{2}
\]
realize \((W,P_1,P_2)=(2,\sqrt2,2)\). No rational weights realize these moments: \(P_2=W=2\) forces every supported root to satisfy \(\xi^2=1\), after which rational weights make \(P_1\) rational.

For a root \(\xi\) of order \(n\), let \(E_n=\mathbb Q(\xi)\) and define
\[
\operatorname{Av}_F(\xi^j)
=
\frac{1}{[E_nF:F]}
\operatorname{Tr}_{E_nF/F}(\xi^j)
=
a_j(\xi)+b_j(\xi)\sqrt s.
\]
If \(F\subset E_n\), this is averaging over \(\operatorname{Gal}(E_n/F)\). If \(F\not\subset E_n\), then \(E_n\cap F=\mathbb Q\), and restriction identifies
\[
\operatorname{Gal}(E_nF/F)\cong\operatorname{Gal}(E_n/\mathbb Q).
\]
In the latter case both averages are rational. Writing \(\operatorname{Gal}(E_n/F)\) when \(F\not\subset E_n\) would be incorrect.

To average an entire realization, take one cyclotomic field \(L\) containing \(F\) and all supported roots, and average over \(\operatorname{Gal}(L/F)\). Restriction and the trace tower formula give the averages above. Since the weights are rational and \(P_j\in F\), averaging preserves the equations. Consequently
\[
\sum_\xi w_\xi
\bigl(a_1(\xi),b_1(\xi),a_2(\xi),b_2(\xi)\bigr)=p.
\]

Conversely, a rational mass assigned to an orbit can be distributed equally over that orbit. Thus rational orbit masses give an equivalent formulation of the original rational moment problem. Allowing nonnegative real orbit masses gives the four-row LP used to find certificates.

For \(y\in\mathbb R^4\), define
\[
f_y(\xi)=y\cdot
\bigl(a_1(\xi),b_1(\xi),a_2(\xi),b_2(\xi)\bigr).
\]
If
\[
f_y(\xi)\le1\quad\text{for every root of unity }\xi,
\]
then every realization satisfies
\[
y\cdot p=\sum_\xi w_\xi f_y(\xi)\le\sum_\xi w_\xi=W.
\]
Therefore \(y\cdot p>W\) refutes realizability. This is weak duality, requiring no strong-duality theorem. Rationality of \(y\) is not mathematically necessary; it makes exact verification straightforward. Below every certificate is rational.

Let \(\chi_\delta(a)=(\delta/a)\) be the primitive quadratic Dirichlet character of conductor \(\delta\). For an integer \(m\) divisible by \(\delta\), set
\[
G_m=\sum_{\substack{a\bmod m\\(a,m)=1}}
\chi_\delta(a)e^{2\pi ia/m}.
\]
Writing \(m=\delta q\), the induced Gauss-sum formula is
\[
G_m=\mu(q)\chi_\delta(q)\tau(\chi_\delta),
\qquad
\tau(\chi_\delta)=\sqrt\delta.
\tag{1}
\]
In particular,
\[
G_m=0
\quad\text{unless }q\text{ is squarefree and }(q,\delta)=1,
\qquad
|G_m|\le\sqrt\delta.
\tag{2}
\]

For completeness, the induction step in (1) follows by inclusion-exclusion over primes dividing \(m\) but not \(\delta\). If \(r\) is their product, then
\[
G_m=
\sum_{d\mid r}\mu(d)\chi_\delta(d)
\sum_{b\bmod m/d}\chi_\delta(b)e^{2\pi ib/(m/d)}.
\]
Because \(\delta\mid m/d\), splitting the inner sum into periods of length \(\delta\) makes it zero unless \(m/d=\delta\). The sole possible surviving term has \(d=q\); it exists precisely when \(q\) is squarefree and coprime to \(\delta\). The remaining identity is the primitive quadratic Gauss-sum evaluation.

Let \(\zeta_m=e^{2\pi i/m}\), and write a primitive root as \(\zeta_m^u\). The quadratic subfield lies in \(\mathbb Q(\zeta_m)\) precisely when \(\delta\mid m\). Averaging with the projector \((1+\chi_\delta)/2\) gives
\[
\operatorname{Av}_F(\zeta_m^u)
=
\begin{cases}
\displaystyle\frac{\mu(m)}{\varphi(m)},&\delta\nmid m,\\[6pt]
\displaystyle\frac{\mu(m)}{\varphi(m)}
+
\frac{h\,\chi_\delta(u)\mu(q)\chi_\delta(q)}
     {\varphi(m)}\sqrt s,
& m=\delta q.
\end{cases}
\tag{3}
\]
There is no additional factor of two in (3): the orbit has \(\varphi(m)/2\) elements, while its indicator contributes the factor \(1/2\).

For \(\xi=\zeta_n^u\), the orders relevant to the two coordinates are
\[
m_1=n,\qquad m_2=\frac n{\gcd(n,2)}.
\]
If \(n\) is odd, then \(\xi^2=\zeta_n^{2u}\), so its quadratic orbit label is
\[
\chi_\delta(2u)=\chi_\delta(2)\chi_\delta(u).
\tag{4}
\]
If \(n\) is even, then \(\xi^2=\zeta_{n/2}^{u}\); whenever the second field contains \(F\), its label remains \(\chi_\delta(u)\). If that field does not contain \(F\), its quadratic coordinate is zero. Equation (4) is the repaired odd-order sign rule.

Equations (2)–(3) prove the explicit bounds
\[
|a_j(\xi)|\le\frac1{\varphi(m_j)},\qquad
|b_j(\xi)|\le\frac h{\varphi(m_j)}.
\tag{5}
\]
Thus a valid common constant is
\[
\boxed{C(s)=h=
\begin{cases}
1,&s\equiv1\pmod4,\\
2,&s\not\equiv1\pmod4.
\end{cases}}
\]
For example, with \(S=\sum_i|y_i|\), the immediate conductor-uniform estimate is
\[
|f_y(\xi)|\le \frac{2C(s)S}{\varphi(n)}.
\tag{6}
\]
To obtain a cutoff below 5000, one should also use the vanishing in (2).

An elementary lower bound sufficient here is
\[
\boxed{\varphi(m)\ge8\left(\frac m{30}\right)^{7/8}
\qquad(m\ge1).}
\tag{7}
\]
Indeed,
\[
\frac{\varphi(m)}{m^{7/8}}
=
\prod_{p^a\parallel m}p^{a/8}(1-1/p).
\]
For \(p\ge7\), the factor with \(a=1\) is at least one: \((p-1)/p^{7/8}\) is increasing, and \(6^8>7^7\). The only factors below one occur at \(p=2,3,5\); multiplying those three gives \(8/30^{7/8}\). Higher exponents only increase the factors.

For a bound \(S\ge\|y\|_1\), choose
\[
M=\left\lceil30(S/8)^{8/7}\right\rceil.
\]
Then \(m\ge M\) implies \(\varphi(m)\ge S\). Equivalently, the displayed integer \(M\) can be verified without numerical exponentiation by
\[
8^8M^7\ge30^7S^8.
\tag{8}
\]

Put \(H=\varphi(\delta)\). A nonzero quadratic coordinate has \(m=\delta q\), with \(q\) squarefree and coprime to \(\delta\), and therefore
\[
|b_j|=\frac h{H\varphi(q)}.
\]
Define the finite exceptional set
\[
\mathcal Q=
\left\{q:
q\text{ squarefree},\ (q,\delta)=1,\
\varphi(q)<\frac{hS}{H}\right\}.
\]
For the rows below, \(hS/H<4\). The elementary classification
\[
\varphi(q)\le2\iff q\in\{1,2,3,4,6\}
\]
therefore determines every exceptional set exactly.

A valid cutoff is
\[
\boxed{N_0=\max\bigl(2M,\;2\delta\max\mathcal Q\bigr).}
\tag{9}
\]
For \(n>N_0\), both relevant orders exceed \(M\), so both rational coordinates have absolute value at most \(1/S\). A nonzero quadratic coordinate either has \(q\notin\mathcal Q\), giving the same bound, or would force
\[
n\le2m=2\delta q\le N_0,
\]
a contradiction. Hence every coordinate has absolute value at most \(1/S\), and
\[
|f_y(\xi)|\le\frac{\|y\|_1}{S}\le1.
\]

All constants are as follows. The norms for the controls and the two known exclusions were also reconstructed exactly.

| Ring(s) | \((s,\delta,H,C(s))\) | \(S\) | \(M\) | \(\mathcal Q\) | \(N_0\) |
|---|---:|---:|---:|---|---:|
| \(R(C_4,12),R(C_2^2,12)\) | \((10,40,16,2)\) | \(18\) | \(76\) | \(\{1,3\}\) | \(240\) |
| \(R(C_4,16)\) | \((17,17,16,1)\) | \(19\) | \(81\) | \(\{1,2\}\) | \(162\) |
| \(R(C_5,20)\) | \((105,105,48,1)\) | \(51\) | \(250\) | \(\{1,2\}\) | \(500\) |
| \(R(C_6,18),R(\mathrm{Rep}\,S_3,18)\) | \((87,348,112,2)\) | \(227/2\) | \(622\) | \(\{1\}\) | \(1244\) |
| \(R(C_7,28)\) | \((203,812,336,2)\) | \(675/2\) | \(2161\) | \(\{1,3\}\) | \(4872\) |
| \(R(C_3,12)\) | \((39,156,48,2)\) | \(99/2\) | \(241\) | \(\{1\}\) | \(482\) |
| \(R(C_1,2)\) | \((2,8,4,2)\) | \(6\) | \(22\) | \(\{1,3\}\) | \(48\) |
| \(R(C_3,6),R(C_2,2)\) | \((3,12,4,2)\) | \(7\) | \(26\) | \(\{1\}\) | \(52\) |
| Fibonacci, \(R(C_5,5)\) | \((5,5,4,1)\) | \(6\) | \(22\) | \(\{1,2\}\) | \(44\) |
| \(R(C_3,3)\) | \((21,21,12,1)\) | \(16\) | \(67\) | \(\{1,2\}\) | \(134\) |

Thus the finite verification through order 5000 covers every order not covered by the tail proof. There are no remaining unchecked orders.

The exclusion certificates can additionally be verified directly at every order. This removes dependence on a numerical finite check.

Write
\[
\kappa=Nk,\qquad \Delta=c^2s,\qquad
x-x'=\eta c\sqrt s,\qquad
\eta\in\{1,-1\},
\]
and put
\[
\nu=\nu_2(\rho)\in\{1,-1\},\qquad t=t_2,\qquad
v=\nu-\frac{kt}{2}.
\]
The target vector is
\[
p=
\left(-\frac{k^2}{2},-\frac{\eta ck}{2},
      -\frac{k^2}{2},\eta cv\right).
\tag{10}
\]
It suffices to give certificates for \(\eta=1\). For \(\eta=-1\), replace
\[
(y_1,y_2,y_3,y_4)
\quad\text{by}\quad
(y_1,-y_2,y_3,-y_4).
\tag{11}
\]
The orbit columns are invariant under the corresponding simultaneous sign change of their quadratic coordinates.

For even \(\delta\), define
\[
e_\delta=
\begin{cases}
1,&\delta\equiv4\pmod8,\\
0,&8\mid\delta,
\end{cases}
\qquad
E_\delta^\sigma=
\left(-\frac32,-\frac{H-e_\delta}{2},
      -\frac12,\frac{\sigma H}{2}\right),
\quad \sigma\in\{1,-1\}.
\tag{12}
\]
For \(\delta=17,105\), define
\[
\begin{aligned}
A_\delta&=\left(-\frac32,-H+\frac12,-\frac12,\frac32\right),\\
B_\delta&=\left(-\frac32,\frac32,-\frac12,-H+\frac12\right),\\
Z_\delta&=(0,0,0,-H).
\end{aligned}
\tag{13}
\]
Choose \(\sigma(v)\) so that \(\sigma(v)v=|v|\); either sign is allowed when \(v=0\).

| Ring(s) | Certificate for \(\eta=1\) | Least dual value over the stated branches | \(W\) |
|---|---|---:|---:|
| \(R(C_4,12),R(C_2^2,12)\) | \(E_{40}^{\sigma(v)}\) | \(89\) | \(151/2\) |
| \(R(C_4,16)\) | \(A_{17}\) for \(t=0\); \(Z_{17}\) for \(t=2\) | \(134\) | \(128\) |
| \(R(C_5,20)\) | \(A_{105}\) for \(\nu=1\); \(B_{105}\) for \(\nu=-1\) | \(203\) | \(202\) |
| \(R(C_6,18),R(\mathrm{Rep}\,S_3,18)\) | \(E_{348}^{\sigma(v)}\) | \(575/2\) | \(339/2\) |
| \(R(C_7,28)\) | \(E_{812}^{-1}\) | \(1022\) | \(398\) |
| \(R(C_3,12)\) | \(E_{156}^{-1}\) | \(158\) | \(70\) |
| \(R(C_1,2)\) | \(E_{8}^{-1}\) | \(8\) | \(2\) |

Here the branch sets are
\[
\begin{array}{ll}
t\in\{0,2\},&C_4,C_6,C_2,\\
t\in\{-2,0,2,4\},&C_2^2,\mathrm{Rep}\,S_3,\\
t=1,&C_1,C_3,C_5,C_7,
\end{array}
\]
with both signs of \(\nu\) and \(\eta\).

To verify the dual inequalities, first observe that the rational part common to (12)–(13),
\[
f_0(n)=-\frac32\frac{\mu(n)}{\varphi(n)}
       -\frac12\frac{\mu(n/\gcd(n,2))}
                         {\varphi(n/\gcd(n,2))},
\]
always satisfies \(f_0(n)\le1\). Explicitly,
\[
f_0(n)=
\begin{cases}
-2\mu(n)/\varphi(n),&n\text{ odd},\\
\mu(r)/\varphi(r),&n=2r,\ r\text{ odd},\\
\mu(r)/(2\varphi(r)),&n=4r,\ r\text{ odd},\\
0,&8\mid n.
\end{cases}
\tag{14}
\]

For even \(\delta\), a nonzero quadratic coordinate occurs only at
\[
n=\delta r\quad\text{or}\quad n=2\delta r,
\]
where \(r\) is odd, squarefree, and coprime to \(\delta\). At \(n=\delta r\), only \(b_1\) is nonzero. If \(8\mid\delta\), both rational coordinates vanish, and
\[
|f_{E_\delta^\sigma}|\le\frac1{\varphi(r)}.
\]
If \(\delta\equiv4\pmod8\), the contribution of \(a_2\) is at most \(1/(H\varphi(r))\), and the contribution of \(b_1\) is at most
\[
\frac{H-1}{H\varphi(r)}.
\]
Their sum is again at most \(1/\varphi(r)\). At \(n=2\delta r\), only \(b_2\) contributes and gives the same bound. All other orders reduce to (14). This proves
\[
f_{E_\delta^\sigma}(\xi)\le1
\quad\text{at every order.}
\]

For \(\delta=17,105\), one has
\[
\mu(\delta)=-1,\qquad \chi_\delta(2)=1.
\]
The only orders with nonzero quadratic coordinates are
\[
n=\delta r,\quad2\delta r,\quad4\delta r,
\]
with \(r\) odd, squarefree, and coprime to \(\delta\). Put
\[
u=\mu(r),\qquad z=\chi_\delta(r)\varepsilon\in\{1,-1\},
\]
where \(\varepsilon\) is the quadratic orbit label. Multiplying by \(H\varphi(r)\), the values for \(A_\delta,B_\delta\) are respectively
\[
\begin{array}{c|cc}
n&A_\delta&B_\delta\\ \hline
\delta r&u(2-(H-2)z)&u(2-(H-2)z)\\
2\delta r&u(-1+(H+1)z)&u(-1-(H+1)z)\\
4\delta r&u(-\tfrac12-\tfrac32z)&
u(-\tfrac12+(H-\tfrac12)z).
\end{array}
\tag{15}
\]
The first and third rows have absolute value at most \(H\). In the second row, \(r=1\) gives maximum \(H\); for \(r>1\),
\[
\frac{H+2}{H\varphi(r)}
\le\frac{H+2}{2H}\le1.
\]
This proves the inequalities for \(A_\delta,B_\delta\). Finally, (3) gives \(|b_2|\le1/H\), proving the inequality for \(Z_\delta\).

The dual values in the table follow directly from (10). For the even-discriminant certificates,
\[
E_\delta^{\sigma(v)}\cdot p
=
k^2+\frac{ck(H-e_\delta)}4+\frac{cH}{2}|v|.
\tag{16}
\]
For \(R(C_4,16)\), the two certificate choices give
\[
A_{17}\cdot p=140+6\nu\ge134
\quad(t=0),
\]
and
\[
Z_{17}\cdot p=256-64\nu\ge192
\quad(t=2).
\]
For \(R(C_5,20)\), the two values are \(203\) and \(295\). Every least dual value exceeds \(W\), so every listed exclusion follows for the rational moment problem.

An independent computation using (3), rational reconstruction, and exact `Fraction` arithmetic verified every branch through order 5000. Exact primal reconstructions attained the corresponding finite-LP dual values. The control minima were \(2,8,7,16,4\) for Fibonacci, \(R(C_3,3)\), \(R(C_5,5)\), \(R(C_3,6)\), and \(R(C_2,2)\), respectively. These are at most their prescribed masses. Any surplus mass can be added with zero first and second moments by distributing it equally over the three cube roots of unity.

The categorical reduction also needs its hypotheses and intermediate steps stated explicitly. Let \(\mathcal C\) be spherical with ring \(R(K,\kappa)\), and let \(\mathcal D\subset\mathcal C\) be the subcategory corresponding to \(K\). Since
\[
c\rho=d_c\rho
\]
and the spherical dimension \(x=\dim\rho\) is nonzero, multiplicativity forces
\[
\dim c=d_c.
\]
Thus the inherited dimensions on \(\mathcal D\) are its positive integral dimensions, and
\[
\dim\mathcal C=N+x^2=2N+\kappa x.
\]

For each simple \(Z\in Z(\mathcal C)\), write
\[
F(Z)=\sum_{c\in K}u_{Z,c}c+b_Z\rho,\qquad
a_Z=\sum_c d_cu_{Z,c}.
\]
Then \(a_Z,b_Z\) are integers and \(\dim Z=a_Z+b_Zx\). Define
\[
A_j=\sum_Za_Z^2\theta_Z^j,\quad
B_j=\sum_Za_Zb_Z\theta_Z^j,\quad
C_j=\sum_Zb_Z^2\theta_Z^j.
\]
The Ng–Schauenburg indicator formula gives
\[
A_j+xB_j=(2N+\kappa x)t_j,\qquad
B_j+xC_j=(2N+\kappa x)\nu_j(\rho).
\tag{17}
\]

The required equivariance of \(t_j\) follows from applying the same indicator formula to \(\mathcal D\):
\[
t_j=\frac1N\sum_{Y\in\operatorname{Irr}Z(\mathcal D)}
(\dim Y)^2\theta_Y^j.
\tag{18}
\]
Here \(\dim Y=\dim F(Y)\) is an integer. Therefore, in a common cyclotomic field, \(\sigma_u(\theta)=\theta^u\) implies
\[
\sigma_u(t_j)=t_{uj}.
\]
This is a statement about the weighted sum \(t_j\); it should not be assumed as an unexplained Galois rule for arbitrary individual indicators.

Choose the common cyclotomic field to contain \(\mathbb Q(\sqrt\Delta)\) as well as both centres’ twists. An automorphism exchanging \(x,x'\) exists. Applying it to the first equation of (17), and comparing with the equation at index \(uj\), gives
\[
B_j=\kappa t_j,\qquad A_j=2Nt_j.
\tag{19}
\]

The induced-unit/formal-codegree theorem supplies a multiplicity-one summand \(V\) corresponding to the other one-dimensional ring character, with
\[
\dim V=\frac{N+x^2}{N+(x')^2}
      =1+\frac{\kappa}{N}x.
\]
Its unit multiplicity under forgetting is one. Irrationality of \(x\) and positivity of the integral dimensions imply
\[
F(V)=\mathbf1+k\rho,\qquad k=\kappa/N\in\mathbb Z.
\]
The summands \(\mathbf1,V\) are distinct and have twist one, using the standard twist-one property of summands of \(I(\mathbf1)\).

Induction and adjunction give
\[
(A_0,B_0,C_0)=(2N^2,N\kappa,2N+\kappa^2).
\tag{20}
\]
For instance, with \(R=\sum_c d_cc\), the underlying induction formulas are
\[
FI(R)=2NR+N\kappa\rho,\qquad
FI(\rho)=\kappa R+(2N+\kappa^2)\rho,
\]
from which (20) follows by taking multiplicities.

Now set
\[
w_Z=(b_Z-ka_Z/2)^2\in\mathbb Q_{\ge0}.
\]
Equations (17)–(19) imply
\[
\sum_Zw_Z\theta_Z^j
=(x-x')\bigl(\nu_j(\rho)-kt_j/2\bigr).
\]
The two removed summands each have weight \(k^2/4\). Consequently
\[
P_j=(x-x')\bigl(\nu_j(\rho)-kt_j/2\bigr)-k^2/2,
\qquad
W=2N+\frac{(N^2-1)k^2}{2}.
\]
Since \(t_1=1\), \(\nu_1(\rho)=0\), and \(\nu_2(\rho)=\pm1\), this is exactly (10). The stated \(t_2\)-sets follow by assigning indicators \(0\) to non-self-dual simples and signs \(\pm1\) to self-dual simples, with unit indicator one. They include every possible categorical branch, even if some branches cannot actually occur.

The gaps in the existing presentation are therefore the following.

- The averaging field, rational-weight hypothesis, simultaneous first/second orbit labels, and fixed embedding must be specified. Averaging separately over unrelated quadratic labels enlarges or changes the columns. The odd-order rule (4) is necessary.
- The finite LP through order 3400 alone gives no obstruction at unrestricted orders. Its dual must be checked on all orders. Equations (3)–(9) close this gap, and (12)–(15) give direct all-order proofs for the exclusion certificates.
- The supplied checker is not exact. Its rounded objective values, rounded norms, and tolerance-based inequalities are not rational certificates. Rationality of a dual is optional mathematically; rigorous inequalities are mandatory.
- The checker treats every nonzero solver status as “infeasible” and omits those branches from dual verification. Neither numerical failure nor infeasibility of a truncated LP proves unrestricted infeasibility. The independent rational reconstruction found finite primal solutions in every branch used here.
- The categorical derivation needs inherited integral dimensions, the proof of (18), the formal-codegree construction and twist of \(V\), the mass calculation (20), and complete branch coverage. The argument above supplies these steps using the cited categorical theorems.
- The rejected session-40 \(\mathbb Q(\sqrt{10})\) functional remains invalid at a primitive cube root. A tail estimate cannot repair that finite-order failure. The valid certificates above replace it. Also, a dual value is a lower bound on required mass; calling it the minimum requires a matching primal realization.

No finite-order or tail inequality remains unproved for the certificates displayed here. The remaining unfinished work is:

- The Lean development in §11.5(11), beyond the existing rational-trace lemma, including the categorical-to-moment interface.
- An exact implementation of certificate generation and verification in the named Python checker. That file remains numerical; the mathematical proof above does not depend on treating its output as exact.