**I can prove the spherical Heisenberg compression. I cannot prove \(k\le2\), exclude \((N,k)=(5,8)\), or construct a \(k\ge3\) category.** There is a substantive problem with the proposed translation of Izumi’s equations: his reduction and reconstruction use positivity, beyond merely identifying adjoints with inverse matrices.

Below are a proved spherical reduction, an exact four-\(\rho\) pentagon equation, and an explicit demonstration that the most immediate quadratic rank argument cannot work. None of this proves that a different pentagon argument is impossible.

Write \(m=kN\). Throughout, \(d\) is the **spherical** dimension, possibly the negative root of
\[
d^2=N+md.
\]
Since \(g\rho=\rho\) and \(d\ne0\), every \(g\) has spherical dimension \(1\).

**Lemma 1. The character identity is valid spherically.**

Strictify the category, keeping chosen representatives for the simple objects. Choose isomorphisms
\[
f_g:g\otimes\rho\longrightarrow\rho,\qquad f_0=1_\rho.
\]
There are unique multiplication isomorphisms
\[
\mu_{g,h}:g\otimes h\longrightarrow g+h
\]
such that
\[
f_g(1_g\otimes f_h)=f_{g+h}(\mu_{g,h}\otimes1_\rho).
\tag{1}
\]
Associativity of composition, followed by cancellation after tensoring with \(\rho\), proves associativity of the \(\mu_{g,h}\). Thus the pointed associator is cohomologically trivial.

Choose
\[
s:\mathbf1\longrightarrow\rho^2,\qquad
p:\rho^2\longrightarrow\mathbf1,\qquad ps=1.
\]
Set
\[
s_g=(f_g\otimes1_\rho)(1_g\otimes s),\qquad
p_g=(1_g\otimes p)(f_g^{-1}\otimes1_\rho).
\]
These are composition-dual:
\[
p_gs_h=\delta_{g,h}1_g.
\]

By rigidity there is a unique isomorphism
\[
u_g:\rho\longrightarrow\rho\otimes g
\]
normalized by
\[
(1_\rho\otimes f_g)(u_g\otimes1_\rho)s=s.
\tag{2}
\]
Taking mates in (1) gives
\[
(1_\rho\otimes\mu_{g,h})(u_g\otimes1_h)u_h=u_{g+h}.
\tag{3}
\]
Consequently
\[
\mathcal U_g=(1_\rho\otimes f_g)(u_g\otimes1_\rho)
\in\operatorname{End}(\rho^2)
\]
is a genuine representation of \(G\).

Put \(T=\operatorname{Hom}(\rho,\rho^2)\). Define
\[
U(g)t=\mathcal U_g t.
\]
On each one-dimensional group channel, write
\[
\mathcal U_gs_h=\chi_h(g)s_h.
\]
Each \(\chi_h\) is a linear character. Let
\[
\mathsf A=\bigoplus_{h\in G}\chi_h.
\]

The decisive calculation is
\[
\begin{aligned}
(1_\rho\otimes p)(\mathcal U_g\otimes1_\rho)(1_\rho\otimes s)
&=(1_\rho\otimes ps_g)u_g\\
&=\delta_{g,0}1_\rho.
\end{aligned}
\tag{4}
\]
The last equality uses \(\operatorname{Hom}(g,\mathbf1)=0\) for \(g\ne0\).

Because \(ps=1\), the expression on the left is \(d^{-1}\) times the spherical partial trace of \(\mathcal U_g\). Taking the remaining trace gives
\[
\operatorname{tr}_{\mathcal C}(\mathcal U_g)=d^2\delta_{g,0}.
\tag{5}
\]
On the other hand, decomposition into simple summands gives
\[
\operatorname{tr}_{\mathcal C}(\mathcal U_g)
=\sum_h\chi_h(g)+d\,\operatorname{Tr}_T U(g).
\]
Therefore
\[
\boxed{d^2\chi_{\rm reg}=N\chi_{\mathsf A}+Nd\chi_T.}
\tag{6}
\]

This is precisely the categorical version suggested in [Izumi’s pivotal construction]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route2/papers/Izumi_1512.04288.tex:805). No Hermitian form occurs.

To use irrationality correctly, take **irreducible-character multiplicities**, rather than separate coefficients pointwise. For \(\psi\in\widehat G\), let \(a_\psi,b_\psi\) be its multiplicities in \(\mathsf A,T\). Equation (6) gives
\[
d^2=Na_\psi+Nd\,b_\psi.
\]
Subtracting \(d^2=N+kNd\), irrationality gives
\[
a_\psi=1,\qquad b_\psi=k.
\]
Hence
\[
\boxed{\mathsf A\cong\mathbb C[G],\qquad U\cong k\,\mathbb C[G].}
\tag{7}
\]

In fact, starting without the assumption that \(G\) is abelian gives the same conclusion: for an irreducible representation \(\pi\),
\[
a_\pi=\dim\pi.
\]
Since \(\mathsf A\) contains only linear characters, every irreducible representation must be linear. Thus this argument also proves the spherical abelianness assertion.

**Lemma 2. The Heisenberg decomposition requires no C* structure.**

Define the second representation
\[
V(h)t=(f_h\otimes1_\rho)(1_h\otimes t)f_h^{-1}.
\tag{8}
\]
Define \(\beta(g,h)\) by
\[
u_gf_h
=\beta(g,h)(f_h\otimes1_g)(1_h\otimes u_g).
\tag{9}
\]
Coherence of \(f\) and \(u\) shows that \(\beta\) is a bicharacter. Substituting (9) into the definitions gives
\[
\chi_h(g)=\beta(g,h),\qquad
U(g)V(h)=\beta(g,h)V(h)U(g).
\tag{10}
\]
Equation (7) says that the characters \(\beta(-,h)\) enumerate \(\widehat G\) exactly once. Thus \(\beta\) is nondegenerate.

Let
\[
E=T^{V(G)}.
\]
The Weyl relation transports the trivial \(V\)-weight space to every other weight space. Explicitly,
\[
T_x=U(-x)E,\qquad T=\bigoplus_{x\in G}T_x.
\]
The isomorphism
\[
\Phi:\mathbb C^G\otimes E\longrightarrow T,\qquad
\delta_x\otimes e\longmapsto U(-x)e
\]
satisfies
\[
U(g)(\delta_x\otimes e)=\delta_{x-g}\otimes e,\qquad
V(h)(\delta_x\otimes e)=\beta(x,h)\delta_x\otimes e.
\tag{11}
\]
Consequently
\[
\boxed{T\cong\mathbb C^N\otimes E,\qquad \dim E=k.}
\tag{12}
\]

This closes the spherical compression gap in the previous route. It supplies no upper bound: the operators in (11) exist for every finite-dimensional \(E\).

To specify the associativity data, put
\[
V_{ab}^c=\operatorname{Hom}(c,a\otimes b).
\]
Choose inclusions \(i_{ab}^{c,\alpha}\) and composition-dual projections \(p_{c,\alpha}^{ab}\), so that
\[
p_{c,\alpha}^{ab}i_{ab}^{c',\alpha'}
=\delta_{c,c'}\delta_{\alpha,\alpha'}1_c,\qquad
\sum_{c,\alpha}i_{ab}^{c,\alpha}p_{c,\alpha}^{ab}=1_{ab}.
\tag{13}
\]
These are bilinear dual bases, not orthonormal bases.

Define \(F^{abc}_z\), with rows indexed by right fusion trees and columns by left fusion trees, through
\[
\alpha_{a,b,c}
(i_{ab}^{e,\alpha}\otimes1_c)i_{ec}^{z,\beta}
=
\sum_{f,\gamma,\delta}
F^{abc}_z
\begin{bmatrix}f,\gamma,\delta\\ e,\alpha,\beta\end{bmatrix}
(1_a\otimes i_{bc}^{f,\gamma})i_{af}^{z,\delta}.
\tag{14}
\]
Applying the dual projections defines every entry. Reversing this change of basis gives \(F^{-1}\); complex conjugation plays no role.

Use \(\mu^{-1},f^{-1},u,s_g\) for the multiplicity-one fusion bases. The mixed matrices are then:

| Triple | Group output \(x\) | Output \(\rho\) |
|---|---:|---:|
| \(g,h,\rho\) | — | \(1\) |
| \(\rho,g,h\) | — | \(1\) |
| \(g,\rho,h\) | — | \(\beta(h,g)\) |
| \(g,\rho,\rho\) | \(1\) | \(V(g)^{-1}\) |
| \(\rho,g,\rho\) | \(\beta(g,x)\) | \(U(g)\) |
| \(\rho,\rho,g\) | \(1\) | \(W(g)\) |

Here group intermediate labels are determined by the output, and
\[
W(g)t=(1_\rho\otimes u_g^{-1})(t\otimes1_g)u_g.
\tag{15}
\]
For example, the group-output entry in the last row follows from the mate identity
\[
(1_\rho\otimes u_g)s_{h+g}
=(s_h\otimes1_g)\mu_{h,g}^{-1}.
\]
All-group associators are \(1\).

The pentagon on \((\rho,g,\rho,h)\), with group output \(x\), now reads
\[
\beta(g,x-h)\beta(h,g)=\beta(g,x).
\]
Bicharacter multiplicativity therefore gives
\[
\boxed{\beta(g,h)=\beta(h,g).}
\tag{16}
\]
Thus the symmetric bicharacter used by Izumi is also obtained algebraically.

The remaining three-\(\rho\) matrices are
\[
F^{\rho\rho\rho}_g:T\longrightarrow T
\]
and
\[
F:=F^{\rho\rho\rho}_\rho=
\begin{pmatrix}
P&Q\\
R&L
\end{pmatrix}
:
\mathbb C^G\oplus(T\otimes T)
\longrightarrow
\mathbb C^G\oplus(T\otimes T).
\tag{17}
\]
In particular, \(F\) has size \(N+m^2\). One must retain its **full inverse**. An inverse block generally is not the inverse of the corresponding block.

Here is an exact spherical replacement for the four-\(\rho\) equations. It is not Izumi’s minimal \(B_g\) presentation, but it uses the proved compression and involves no unproved normal-form assertion.

For fixed admissible initial and final fusion trees, the pentagon is
\[
\begin{aligned}
&\sum_{p,\alpha,\beta,\gamma}
F^{\rho\rho\rho}_{f}
 \begin{bmatrix}p,\alpha,\beta\\e,i,j\end{bmatrix}
F^{\rho p\rho}_{z}
 \begin{bmatrix}q,\gamma,w\\f,\beta,\ell\end{bmatrix}
F^{\rho\rho\rho}_{q}
 \begin{bmatrix}h,u,v\\p,\alpha,\gamma\end{bmatrix}\\
&\hspace{12mm}=
\sum_{\eta}
F^{e\rho\rho}_{z}
 \begin{bmatrix}h,u,\eta\\f,j,\ell\end{bmatrix}
F^{\rho\rho h}_{z}
 \begin{bmatrix}q,v,w\\e,i,\eta\end{bmatrix}.
\end{aligned}
\tag{18}
\]
Every multiplicity index has its fusion-space range from (14). Equation (18), for every admissible choice, is the entire family of four-\(\rho\) pentagons.

Take all five displayed channel labels \(e,f,h,q,z\) to be \(\rho\). Then \(i,j,\ell,u,v,w\) index \(T\), and (18) becomes
\[
\boxed{
\begin{aligned}
&\sum_{\alpha,\beta,\gamma\in G\times\{1,\dots,k\}}
 L_{\alpha\beta;ij}\,
 L_{\gamma w;\beta\ell}\,
 L_{uv;\alpha\gamma}\\
&\qquad+\sum_{g\in G}Q_{g;ij}\,U(g)_{w\ell}\,R_{uv;g}\\
&\hspace{12mm}=
\sum_{\eta\in G\times\{1,\dots,k\}}
 L_{u\eta;j\ell}\,L_{vw;i\eta}.
\end{aligned}}
\tag{19}
\]
The cubic term is the intermediate channel \(p=\rho\); the correction is the sum of intermediate group channels. This follows directly by expanding the two paths around the pentagon.

In the compressed basis, if \(w=(x,r)\) and \(\ell=(y,s)\), the correction is exactly
\[
\boxed{\delta_{r,s}\,Q_{y-x;ij}R_{uv;y-x}.}
\tag{20}
\]
This is relevant to the proposed rank argument: the correction contains the **identity on \(E\)**. Its rank on that factor is \(k\); it does not supply an operator of rank at most two.

Equations (18), together with the mixed pentagons, inverse equations, and rigidity/pivotal equations, are a valid algebraic system for a spherical analysis. Discarding the group-channel terms in (19) would change that system.

The difficulty in replacing this system by Izumi’s (p1)–(p10) is concrete.

First, [the derivation of (p9)]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route2/papers/Izumi_1512.04288.tex:3053) uses equality in Cauchy–Schwarz. A nondegenerate bilinear pairing cannot justify that inference. For the standard bilinear pairing on \(\mathbb C^3\),
\[
x=(1,0,0),\qquad y=(1,1,i)
\]
satisfy
\[
(x,x)=(x,y)=(y,y)=1,\qquad x\ne y.
\tag{21}
\]

Second, [the reconstruction lemma]($AUTOTQFT_WORK/multiplicity-budget/codex/budget-route2/papers/Izumi_1512.04288.tex:1367) uses a sum of positive squares to prove that off-diagonal blocks vanish. Replacing adjoints by dual maps does not preserve that implication. Those off-diagonal equations must be retained or proved separately.

These observations do **not** prove that a spherical analogue of (p9) is false. They identify missing proofs in the proposed translation.

For precision, the following is the **formal algebraic transcription** of the displayed (p1)–(p10). Its equivalence to arbitrary spherical near-group data is **unproved here**.

Assume Izumi’s \(A,C,J\) normal form has an algebraic counterpart, with basis involution \(r\mapsto\bar r\), signs \(\epsilon_r\), characters \(\chi_r\), quadratic refinement \(a\), and nonzero scalars \(c_r\). The bar on an index denotes that involution. Introduce \(b\) and reverse coefficients \(\check b\), replacing conjugate coefficients by reverse/dual coefficients and conjugate phase scalars by inverses.

Then (p1)–(p3) become
\[
\frac1{\sqrt N}\sum_h\beta(g,h)b^{r,s}_{t,u}(h)
=\epsilon\epsilon_r\epsilon_t c_u a(g)\chi_u(g)
 b^{s,\bar t}_{\bar r,u}(g),
\tag{A1}
\]
\[
\sum_r b^{r,s}_{r,u}(0)=-\frac{\delta_{s,u}}d,\qquad
\sum_s b^{r,s}_{t,s}(0)=-\frac{\delta_{r,t}}d.
\tag{A2–3}
\]
Define reshuffled matrices by
\[
\mathcal B_g[(r,t),(s,u)]=b^{r,s}_{t,u}(g),\qquad
\mathcal B_g^\flat[(s,u),(r,t)]=\check b^{r,s}_{t,u}(g).
\]
With \(\delta=\sum_r e_r\otimes e^r\) and \(\tau=\operatorname{Tr}_E\), (p4)–(p5) transcribe as
\[
\mathcal B_g^\flat\mathcal B_g
=\mathcal B_g\mathcal B_g^\flat
=\frac1N I-\frac{\delta_{g,0}}d\,\delta\otimes\tau.
\tag{A4–5}
\]
The selection rule is
\[
\chi_r\chi_s\ne\chi_t\chi_u
\ \Longrightarrow\ b^{r,s}_{t,u}(g)=0.
\tag{A6}
\]
The two reflected formulas become
\[
\check b^{r,s}_{t,u}(g)
=\epsilon_s\epsilon_u a(g)\chi_u(g)
 b^{t,\bar s}_{r,\bar u}(-g),
\tag{A7}
\]
\[
\check b^{r,s}_{t,u}(g)
=\epsilon_t\epsilon_r\frac{c_r}{c_t}a(g)\chi_r(g)
 b^{\bar r,u}_{\bar t,s}(-g).
\tag{A8}
\]
The formal version of (p9) is
\[
b^{r,s}_{t,u}(g)
=\epsilon_r\epsilon_s\epsilon_t\epsilon_u
 \frac{c_t}{c_r}\frac1{\chi_r(g)\chi_s(g)}
 b^{\bar t,\bar u}_{\bar r,\bar s}(g).
\tag{A9}
\]
Finally, writing \(h,\ell\in G\), the formal cubic equation is
\[
\begin{aligned}
&c_r\epsilon_r
 \sum_{g,q,s,t}\frac{\epsilon_t}{c_t}
 \check b^{v,w}_{q,s}(g)
 b^{\bar r,u}_{\bar t,s}(g+h)
 b^{p,x}_{q,t}(g+\ell)\\
&=\epsilon_u\epsilon_w
 \frac{\chi_r(h)}{\chi_u(h)\beta(h,\ell)}
 \sum_y b^{p,y}_{v,r}(\ell)b^{x,\bar w}_{y,\bar u}(h)\\
&\qquad-
 \frac{c_u\epsilon_{\bar p}\epsilon_v}{d\sqrt N}
 \delta_{r,u}\delta_{w,\bar v}\delta_{x,\bar p}.
\end{aligned}
\tag{A10}
\]

The distinction matters: these are a **candidate presentation**, whereas (18)–(19) are established categorical equations. Neither the algebraic normal-form theorem nor the redundancy/reconstruction assertions needed to replace the full equations by (A1)–(A10) have been proved above. In particular, \(\check b\) cannot simply be declared to be the transpose of \(b\), or the entrywise inverse of \(b\).

**Lemma 3. Even the genuine C* equations (p2)–(p5) do not bound \(k\).**

This gives a rigorous obstruction to the most immediate quadratic rank approach.

Let
\[
H=E\otimes E^\vee,\qquad
\delta=1_E,\qquad \tau=\operatorname{Tr}_E.
\]
Then \(\tau(\delta)=k\). Set
\[
Q_0=\frac1N I_H-\frac1d\,\delta\otimes\tau.
\]
The decomposition
\[
H=\mathbb C\delta\oplus\ker\tau
\]
diagonalizes \(Q_0\). Its eigenvalues are
\[
\frac1N-\frac{k}{d}=\frac1{d^2}
\quad\text{on }\mathbb C\delta,\qquad
\frac1N\quad\text{on }\ker\tau.
\tag{22}
\]
Thus
\[
\boxed{\operatorname{rank}Q_0=k^2,\qquad
\det Q_0=d^{-2}N^{-(k^2-1)}\ne0.}
\tag{23}
\]
Consequently (A4)–(A5) force every \(\mathcal B_g\) to be invertible. They do not produce a low-rank invertible operator.

Using (A2)–(A3), one can state the inverse relation exactly:
\[
\boxed{\mathcal B_g^\flat
=\frac1N\mathcal B_g^{-1}
+\delta_{g,0}\,\delta\otimes\tau.}
\tag{24}
\]
This illustrates why “replace adjoint by inverse” needs a correction even in this particular reshuffling.

More strongly, choose the positive root \(d\), let
\[
P_\delta=\frac1k\,\delta\otimes\tau,
\]
and define, for **any** \(k\ge1\),
\[
\mathcal B_g=\frac1{\sqrt N}I_H\quad(g\ne0),\qquad
\mathcal B_0=\frac1{\sqrt N}(I_H-P_\delta)-\frac1dP_\delta.
\tag{25}
\]
In the standard orthonormal matrix-unit basis these are real symmetric matrices. They satisfy
\[
\mathcal B_0\delta=-\frac1d\delta,\qquad
\tau\mathcal B_0=-\frac1d\tau,
\]
and
\[
\mathcal B_g^*\mathcal B_g
=\mathcal B_g\mathcal B_g^*
=\frac1N I_H-\frac{\delta_{g,0}}d\,\delta\otimes\tau.
\]
Hence (25) satisfies Izumi’s actual (p2)–(p5), with actual adjoints, for arbitrarily large \(k\).

**Not asserted:** these matrices satisfy (p1), (p6)–(p10), or any full pentagon system.

This example proves that neither the character identity, the Heisenberg action, nor these quadratic equations can force the cubic antisymmetrizer to vanish. For \(k=8\), for example,
\[
\dim\bigwedge\nolimits^3 E=\binom83=56
\]
while all the identities just listed hold.

The consistency checks are also useful:

- For \(k=1\), (22) is the familiar scalar identity \(N^{-1}-d^{-1}=d^{-2}\).
- For \(\mathbb Z/3+6\), \(k=2\) and \(d=3+2\sqrt3\). The reshuffled \(\mathcal B_g\) have rank \(4\), so a proposed rank-\(\le2\) bound on these matrices would already contradict the known example.
- For \((N,k)=(5,8)\), \(d=20+9\sqrt5\); the same quadratic identities remain consistent.
- Equation (19) specializes correctly to the Fibonacci and Yang–Lee scalar relation
  \[
  (-d^{-1})^3+d^{-1}=d^{-2}.
  \]

The remaining gap can now be stated without invoking a hypothetical “rank-bound lemma”:

> Starting with the mixed matrices above and the full duality-compatible system (18), prove that no invertible spherical recoupling data exist when \(\dim E\ge3\).

A proof through antisymmetrization must derive an actual identity involving the ordinary permutation operators on \(E^{\otimes3}\). Cyclic rotation of trivalent vertices does not itself provide that identity, and the group-channel correction (20) cannot be omitted.

For fixed \(G,k\), this is a finite polynomial feasibility problem: retain all \(F\)-entries, inverse entries with \(FF^{-1}=F^{-1}F=I\), and the rigidity/pivotal data. An inconsistency certificate for that system would be a concrete formalization target. Assuming (A9), suppressing off-diagonal equations, or assuming \(\operatorname{Alt}_3=0\) would introduce precisely the missing mathematics.

I obtained **no new numerical exclusion from the full pentagons**. The stretched-HI proposal also remains conditional on an existing stretched category; its fusion-ring calculation does not furnish associators. The strongest result here is the proved spherical compression, together with the explicit cubic equation and the all-\(k\) counterexample to the quadratic-only rank strategy. The displayed algebraic checks were verified symbolically in `<local-python-env>`; no Lean verification is claimed, and no files were changed.