# Finite gauging and a finite obstruction at the Fibonacci loop weight

The first result specifies a class of exact reductions whose particle categories are weakly integral. Its main categorical implications are established theorems. The second concerns representations on the full microscopic Hilbert space. It isolates the one trace factorization needed in a Jones–Wenzl argument and gives an explicit error bound at the Fibonacci root. Neither result excludes a general interacting lattice realization of doubled Fibonacci.

Throughout, fusion categories are over \(\mathbb C\). Write \(d_X=\operatorname{FPdim}(X)\) and
\[
       \Delta(\mathcal C)=\operatorname{FPdim}(\mathcal C)
               =\sum_{X\in\operatorname{Irr}(\mathcal C)}d_X^2 .
\]
Weak integrality means \(\Delta(\mathcal C)\in\mathbb Z\). For the unitary theories of interest this is the square of the total quantum dimension. Individual \(d_X\) need not be integers.

## 1. The finite-gauging barrier (A01)

**Definition.** An ordinary complete finite gauging of a neutral braided fusion category \(\mathcal C\) consists of a faithful \(G\)-graded crossed braided fusion category \(\mathcal E=\bigoplus_{g\in G}\mathcal E_g\), with \(\mathcal E_1=\mathcal C\), and the equivariantization \(\mathcal E^G\) for its crossed action. The group is finite. The extension, action and all coherence data must exist. The definition allows symmetry permutations, fractionalization and compatible cocycle twists.

**Theorem 1.** Start with pointed fusion categories, \(\mathrm{sVec}\), and minimal modular extensions of \(\mathrm{sVec}\). Apply a finite sequence of the following operations whenever defined.

1. Take Deligne products, fusion subcategories or braided equivalences.
2. Take ordinary complete finite gaugings.
3. In a braided category \(\mathcal C\), pass to the local modules \(\mathcal C_A^0\) of a connected étale algebra \(A\).

Every resulting fusion category is weakly integral. For every simple object in every step, \(d_X^2\) is an integer. More precisely,
\[
 \Delta(\mathcal E^G)=|G|^2\Delta(\mathcal C),\qquad
 d_A\in\mathbb Z,\qquad
 \Delta(\mathcal C_A)=\Delta(\mathcal C)/d_A\in\mathbb Z .
\]
The module statements assume a weakly integral parent. If the braided parent is nondegenerate then also \(\Delta(\mathcal C_A^0)=\Delta(\mathcal C)/d_A^2\). The conclusion about local modules does not require nondegeneracy.

**Proof.** First recall the individual-square property of Etingof, Nikshych and Ostrik [1, Prop. 8.27]. Here is a useful short proof. Each \(d_X\) is a positive algebraic integer and the spectral radius of an integral fusion matrix. Under any embedding \(\sigma\) of a common number field containing the dimensions, \(\sigma d_X\) is an eigenvalue of that same matrix. Hence \(|\sigma d_X|\le d_X\). If \(\Delta\) is rational then
\[
    \Delta=\left|\sum_X(\sigma d_X)^2\right|
       \le\sum_X|\sigma d_X|^2\le\Delta .
\]
Every term attains its upper bound in modulus. Equality in the triangle inequality and the unit term imply \((\sigma d_X)^2=d_X^2\) for all \(X\). Thus each \(d_X^2\) is a rational algebraic integer. This also proves closure under fusion subcategories since the positive dimension function restricts to the Frobenius–Perron dimension function.

Pointed categories have dimension their rank. The dimensions of \(\mathrm{sVec}\) and its minimal modular extensions are 2 and 4 respectively, the latter by the dimension formula for a subcategory and its centralizer. Products multiply dimensions.

For a faithful grading put \(r_h=\sum_{Y\in\mathcal E_h}d_Y[Y]\) in the real Grothendieck algebra. If \(X\) is simple of degree \(g\), rigidity gives
\[
    [X] r_h=d_X r_{gh}.
\]
Indeed the coefficient of \(Z\) of degree \(gh\) is the dimension of \(X^*\otimes Z\), all of whose constituents have degree \(h\). Taking dimensions proves equality of the component dimensions, since every \(g\) occurs. This is [1, Prop. 8.20]. For equivariantization, fix a simple \(X\) of \(\mathcal E\) with stabilizer \(H\). The equivariant simples over its orbit correspond to irreducible projective \(H\)-representations \(\pi\) with the multiplier specified by the action on \(X\). One sees this by restricting an equivariant object to its \(X\)-isotypic piece. The other pieces are its translates and a reducible multiplicity space would yield an equivariant subobject. Conversely translating such a multiplicity space over the cosets gives the equivariant object. Its dimension is \([G:H]d_X\dim\pi\). Semisimplicity of the twisted group algebra gives \(\sum_\pi(\dim\pi)^2=|H|\). Thus the orbit contributes
\[
      [G:H]^2 d_X^2 |H|=|G|\,[G:H]d_X^2 .
\]
Summation gives the second factor of \(|G|\). This calculation is independent of the multipliers.

Finally let \(A\) be commutative, separable and connected, so that \(\dim\operatorname{Hom}(1,A)=1\). The category of right modules with the tensor product induced by a braiding is fusion, and has dimension \(\Delta/d_A\) by [2, Lemma 3.11]. Apply the preceding eigenvalue bound to its simples. For every embedding, extending the field if necessary,
\[
       \frac{\Delta}{|\sigma d_A|}
           =|\sigma\Delta(\mathcal C_A)|
           \le\Delta(\mathcal C_A)=\frac{\Delta}{d_A}.
\]
Expanding \(A\) in simples of \(\mathcal C\) gives \(|\sigma d_A|\le d_A\). Equality in this last estimate and the positive unit summand force \(\sigma d_A=d_A\). Hence \(d_A\) is integral. The rational number \(\Delta/d_A\) is also an algebraic integer. The local modules, characterized by invariance of the action under double braiding with \(A\), form a fusion subcategory of \(\mathcal C_A\) [2, §3.5]. The subcategory argument applies. In the nondegenerate case the additional formula is [2, Cor. 3.32]. Induction proves the theorem. \(\square\)

**Physical corollary.** Suppose a two-dimensional gapped family admits the following description of its topological sectors.

* The ungauged matter is a finite stack of invertible gapped fermion bands with no intrinsic fractional sectors, bosonic invertible vacua, and optionally pointed layers. Forget protecting global symmetries when identifying intrinsic particles. A stable harmonic vacuum can be included if it has a gapped deformation to a product vacuum.
* Ungauged microscopic fermions are retained as local fermions when using \(\mathrm{sVec}\), or ordinary parity gauging of the invertible stack gives a minimal modular extension. A common parity field is counted once. Separate parity gaugings are separate operations.
* The remaining static backgrounds are finite connections. The vacuum sector is locally flat up to a fixed background, local fluxes are gapped and deconfined, all symmetry cuts and junctions are included, and projection by their residual gauge actions accounts for all mobile sectors. In categorical terms the defect and projection steps are ordinary complete gaugings as defined above. For a nonsplit fermionic symmetry extension one must verify the parity and quotient steps including their induced fractionalization. Equivalence of microscopic and reduced theories must preserve local observables and the algebra of strings. Background selection, ancillary sectors or projection cannot introduce an additional topological theory omitted from the description.
* Further operations are those of Theorem 1. Degeneracies from broken symmetry or free local states are excluded from the protected count.

Then this construction cannot yield a non-weakly-integral category. For instance one invertible fermion stack with a common parity gauging followed by a finite quotient gauging of order \(n\) has \(\Delta=4n^2\) before further operations. In contrast,
\[
      \Delta(Z(\mathrm{Fib}))=(1+\varphi^2)^2=5\varphi^2
      \quad\text{for}\quad\varphi=(1+\sqrt5)/2 .
\]

**Proof.** Parity gauging has the dimension-four input of Theorem 1. In the free-fermion description it has dimensions \(1,1,\sqrt2\) for odd index and four unit dimensions for even index [3, Tables 1–3]. The other input factors are pointed or trivial. The stipulated completeness identifies the output with a category in Theorem 1. \(\square\)

The sector hypotheses do mathematical work. Knowing only that a fixed-background Hamiltonian is quadratic does not prove the absence of additional fusion constraints. In particular one can append decoupled free fermions to an interacting commuting-projector code and label the sectors by check eigenvalues. That reduction has no reason to supply the indicated defect theory. Neither a spectral gap for arbitrary flux backgrounds nor a factorization of the output as a sixteenfold-way phase times a pointed category follows. A simple counterexample to the factorization is the split, untwisted order-three gauging of the Klein-four double. It gives \(D(A_4)\), which has three invertible sectors and a two-dimensional electric fusion channel.

### Relation to the literature

For modular inputs **both** the gauging formula and the equivalence of weak integrality before and after gauging are explicit in Cui–Galindo–Plavnik–Wang [4, Thm. 2(2)–(3)]. The general grading computation is [1, Prop. 8.20]. The crossed-extension framework is developed in [5]. The square condition is [1, Prop. 8.27], with the stronger square-class grading in [6, Thm. 3.10]. The module dimension formula and the nondegenerate local formula are precisely [2, Eq. (18) and Cor. 3.32]. The embedding argument above records why allowing degenerate braided parents causes no gap in this induction. The physical corollary organizes these results under explicit completeness assumptions. It is not a new classification of integrable Hamiltonians. Independent sufficient tests based on defect and genus counts are given in [BARRIER.md §§B–C](BARRIER.md). They require separate microscopic counting hypotheses.


## 2. One separated Temperley–Lieb generator (A13)

Let \(\mathcal H=\bigotimes_{v\in V}\mathcal H_v\) be a finite tensor product of nonzero finite-dimensional spaces. Support on \(S\subset V\) means membership in \(\operatorname{End}(\mathcal H_S)\otimes 1_{S^c}\). All relations below hold as operators on the full space in the product inner product.

**Theorem 2.** Fix an integer \(\ell\ge4\), put \(\delta=2\cos(\pi/\ell)\), and suppose \(m\ge\ell\). Let \(p_1,\ldots,p_m\) be self-adjoint projections, at least one nonzero, satisfying
\[
   [p_i,p_j]=0\quad (|i-j|>1),\qquad
   p_i p_j p_i=\delta^{-2}p_i\quad (|i-j|=1).
\]
Suppose \(p_m\) is supported disjointly from the union of the supports of \(p_1,\ldots,p_{\ell-2}\). Then each projection has normalized rank \(\delta^{-2}\), and \(\ell=4\) or 6.

In particular at \(\delta=\varphi\) there is no such family of five bond projections on six consecutive tensor factors, in arbitrary finite dimensions. Only the last separation in the theorem is needed. The intermediate generators can have overlapping or even global supports.

**Proof.** Write \(\tau\) for normalized matrix trace. Tracing the two adjacent sandwich relations gives a common trace \(r>0\). If \(X\) commutes with \(p_j,p_{j+1}\), cyclicity gives
\[
 \delta^{-2}\tau(Xp_j)=\tau(Xp_jp_{j+1})
                         =\delta^{-2}\tau(Xp_{j+1}).
\]
For \(1\le j\le\ell-2\) and \(X\) in the unital algebra generated by the first \(j-2\) projections, transport the last factor successively to \(p_m\). The empty list of generators means scalars. The support condition gives
\[
                     \tau(Xp_j)=r\tau(X).                     \tag{1}
\]

Put \(e_i=\delta p_i\) and \([s]=\sin(s\pi/\ell)/\sin(\pi/\ell)\). Let \(f_0=f_1=1\), and through \(2\le n\le\ell-1\) define
\[
      f_n=f_{n-1}-\frac{[n-1]}{[n]} f_{n-1} e_{n-1} f_{n-1}.
                                                                    \tag{2}
\]
No denominator vanishes. We recall the two properties needed here,
\[
 f_n=f_n^*=f_n^2\le f_{n-1},\qquad
 e_j f_j e_j=\frac{[j+1]}{[j]} f_{j-1}e_j
               \quad(1\le j\le\ell-1).                            \tag{3}
\]
For \(j=1\) the sandwich is \(e_1^2=\delta e_1\). Given the earlier nested projections, expanding \(f_j\) in (2), commuting \(e_j\) with \(f_{j-1}\), and using \(e_j e_{j-1}e_j=e_j\) gives the coefficient \(\delta-[j-1]/[j]=[j+1]/[j]\). Conversely the sandwich for \(j=n-1\) shows that the square of \(f_{n-1}e_{n-1}f_{n-1}\) equals \([n]/[n-1]\) times itself. This proves the projection and nesting assertions inductively.

For \(f=f_{\ell-1}\), (3) gives \(e_{\ell-1} f e_{\ell-1}=0\). Positivity gives \(f e_{\ell-1}=0\). Since \(f\) commutes with every \(e_j\) for \(j\ge\ell\), multiplying \(e_j=e_j e_{j-1}e_j\) by \(f\) shows successively that \(fe_m=0\). Disjoint support and \(e_m\ne0\) imply \(f=0\). In particular an extra summand with all generators zero cannot invalidate the vanishing argument.

By cyclicity, (3) and (1),
\[
 \tau(f_{n-1}e_{n-1})
  =\delta^{-1}\tau(e_{n-1}f_{n-1}e_{n-1})
  =\frac{[n]}{[n-1]}r\tau(f_{n-2}).
\]
Thus \(T_n=\tau(f_n)\) satisfies
\[
     T_0=T_1=1,\quad T_n=T_{n-1}-rT_{n-2},\quad
     T_n\ge0,\quad T_{\ell-1}=0.                                  \tag{4}
\]
Equivalently \(T_n=r^{n/2}U_n(1/(2\sqrt r))\) in terms of the Chebyshev polynomials of the second kind. A zero requires \(1/(2\sqrt r)=\cos(j\pi/\ell)>0\) for \(1\le j<\ell/2\). If \(j>1\), choose \(n+1=\lfloor\ell/j\rfloor+1\). The sine formula for \(U_n\) gives \(T_n<0\) before the last index. Hence \(j=1\) and \(r=\delta^{-2}\). Normalized rank is rational, whereas \(1/r=2+2\cos(2\pi/\ell)\) is an algebraic integer. It must be 2 or 3 since \(2\le1/r<4\), proving the claim. \(\square\)

At \(\ell=5\), (4) is simply \(1-3r+r^2=0\). The proof also applies with a faithful tracial state of rational projection weights if \(\tau(Xp_m)=\tau(X)\tau(p_m)\) for the algebra of the first \(\ell-2\) projections. Indeed this identity applied to \(f\) forces \(\tau(f)=0\). No Jones quotient or braid-image spanning assumption has been imposed.

### A quantitative version at \(\delta=\varphi\)

**Proposition 3.** Retain five exact self-adjoint projections and the support separation of Theorem 2 at \(\ell=5\), with at least one nonzero. Put \(c=\varphi^{-2}\). Let \(\epsilon\) be the largest operator norm of a distant commutator or an adjacent error \(p_i p_j p_i-cp_i\), both orientations included. If \(r=\tau(p_1)\) has reduced denominator \(q\), then
\[
   \epsilon\ \ge\
   \min\left\{10^{-4},\,\frac{|1-3r+r^2|}{284}\right\}
   \ \ge\ \min\left\{10^{-4},\,\frac{1}{284q^2}\right\}.              \tag{5}
\]
For a first bond on two ququarts the first bound implies \(\epsilon\ge1/18176\). Allowing arbitrary dimensions at most four, \(q\le16\) alone gives \(\epsilon\ge1/47996\). No optimality is asserted.

**Proof.** Suppose \(\epsilon\le10^{-4}\). Every projection is nonzero, since a zero adjacent to a nonzero one would give an error \(c\). Set
\[
   E=1-p_1,\qquad F=E-\varphi E p_2 E,\qquad
   G=F-\varphi^2 Fp_3F .
\]
These are the formal second, third and fourth Jones–Wenzl operators. We give the norm estimates explicitly, using \(\varphi<2,\ \varphi^2<3,\ 1-c=1/\varphi\). Since \(F=E(1-\varphi p_2)E\), \(\|F\|\le1\) and \(\|G\|\le4\).

* In \((Ep_2E)^2\) replace \(p_2 E p_2\) by \((1-c)p_2\). It follows that \(\|F^2-F\|\le3\epsilon\). Expanding \(F\) also gives \(\|[F,p_4]\|\le7\epsilon\).
* In \(p_3 F p_3\) move the outer \(p_3\)'s past \(E\) and replace \(p_3p_2p_3\) by \(cp_3\). The first term costs \(\epsilon\). The other costs at most \(\varphi(2+1+c)\epsilon\), including replacement of \(E p_3 E\) by \(E p_3\). Thus \(\|p_3 F p_3-c E p_3\|\le9\epsilon\). Since \(EF=F\), this gives \(\|p_3G\|\le28\epsilon\). Also \(\|FG-G\|\le(1+\varphi^2)3\epsilon\le12\epsilon\), hence \(\|G^2-G\|\le(12+3\cdot28)\epsilon=96\epsilon\).
* In \(p_4 G p_4\), the first term differs from \(F p_4\) by at most \(7\epsilon\). The second, without its factor \(\varphi^2\), differs from \(c F p_4\) by at most \((14+1+7+3)\epsilon\), by commuting past two \(F\)'s, using the sandwich, and replacing \(F p_4 F\) by \(F p_4\). Thus \(\|p_4Gp_4\|\le82\epsilon\) and \(\|G p_4\|^2\le178\epsilon\).
* Exact support separation implies both \([G,p_5]=0\) and \(\|G p_5\|=\|G\|\). The last sandwich gives \(\|G\|\le3(\sqrt{178\epsilon}+4\epsilon)<1/2\). Hence \(\|G\|\le2\|G^2-G\|\le192\epsilon\).

For the trace, consecutive ranks differ after normalization by at most \(2\epsilon/c\le6\epsilon\). The \(p_2,p_1\) sandwich gives \(|\tau(F)-(1-2r)|\le8\epsilon\). Replacing \(F^2\) by \(F\) and using the \(p_3 F p_3\) estimate gives
\[
  |\tau(G)-\tau(F)+\tau(Ep_3)|\le3(3+9)\epsilon .
\]
To transport \(\tau(Ep_j)\) to \(\tau(Ep_{j+1})\) for \(j=3,4\), the two sandwiches and two commutations with \(E\) cost at most \(4\epsilon/c\le12\epsilon\) per step. Since \(\tau(Ep_5)=(1-r)\tau(p_5)\), the two steps and the four rank differences give \(|\tau(Ep_3)-(1-r)r|\le48\epsilon\). Adding the errors gives \(192+8+36+48=284\). The polynomial has no rational root, so its absolute value is at least \(q^{-2}\). This proves (5). The finite rank minima and arithmetic are checked in [results/r2_tl.log](results/r2_tl.log). \(\square\)


## 3. Support of a single projection

**Proposition 4.** Let \(\tau\) generate the Fibonacci fusion category and let \(n\ge4\). In any unital star representation of \(\operatorname{End}(\tau^{\otimes n})\) on a full tensor product with local dimensions at most \(d\), the projection onto the vacuum in the first two strands requires support on \(s\) sites with
\[
                            d^s\ge F_{n-1}.
\]
Here \(F_0=0,F_1=1,F_{k+2}=F_{k+1}+F_k\). No condition on the support of the other operators is needed.

**Proof.** The two matrix blocks have sizes \(F_{n-1},F_n\). Removing a vacuum pair gives ranks \(F_{n-3},F_{n-2}\) in these blocks by the same fusion recursion. The normalized matrix trace in any representation is a convex combination of the ratios of these ranks to the block sizes. The determinant of the two numerator-denominator columns has absolute value one, by the Fibonacci recursion. Both ratios are reduced, and an interior reduced rational has denominator at least the sum of the two denominators. Indeed its numerator-denominator column is a positive integer combination of the unimodular pair. The least possible denominator is therefore \(F_{n-1}\), including representations killing a block. Support on \(s\) factors bounds the denominator by their dimension product. \(\square\)

At nine strands the interval is \([8/21,13/34]\), so even two ququarts are insufficient. This uses the quotient tower. Theorem 2 starts directly from the relations without assuming this quotient.

**Proposition 5.** Let \(X\) be a simple object of a unitary fusion category and \(Y=X\otimes X^*\). Suppose along an unbounded sequence of \(n\) there are unital star representations of \(\operatorname{End}(Y^{\otimes n})\) on full tensor products with uniformly bounded site dimensions. If the projection to the unit in the first \(Y\) has support \(o(n)\), then \(d_X^2\in\mathbb Z\). Consistent inclusions, faithfulness and braiding are unnecessary.

**Proof.** In the subcategory generated by \(Y\), multiplication by \(Y\) has a symmetric fusion matrix by rigidity and self-duality. The fusion graph is connected since every vertex is reached from the unit, and its diagonal is positive since \(1\subset Y\). The matrix is primitive. For the multiplicity \(m_b(n)\) of a simple \(b\) in \(Y^{\otimes n}\), the Perron–Frobenius theorem gives
\[
   \left|\frac{m_b(n-1)}{m_b(n)}-\frac1{d_Y}\right|\le C\kappa^n
\]
uniformly for all large \(n\), with \(0<\kappa<1\). The numerator is the rank of the first-unit projector in block \(b\), since \(1\subset Y\) has multiplicity one. Its full normalized trace satisfies the same bound by convexity. If \(\alpha=1/d_Y\) were irrational algebraic of degree \(h\), its primitive integral minimal polynomial would have modulus at least \(q^{-h}\) at any rational of denominator \(q\). Bounding the derivative on \([0,1]\) then gives distance at least \(c q^{-h}\) from \(\alpha\) for such a rational in the interval. The available denominators are at most \(d^{o(n)}\), contradicting exponential convergence. Hence \(d_Y=d_X^2\) is rational and an algebraic integer. \(\square\)

### Relation to the literature and limits

Bytsko [7, Thm. 1, proof on pp. 11–12, especially Eq. (37)] assumes one Hermitian matrix on two identical factors satisfying the local relations on three factors. Its translates give tensor-space representations at all lengths. His result treats all positive loop parameters, recovers \(1,\sqrt2,\sqrt3\) below two, and gives rank restrictions at and above two. **The trace recurrence and vanishing by sandwiching the last idempotent with the next generators are already in that proof.** Theorem 2 uses the same method. The change is the transport (1) from one separated projection, sufficient on a single finite tensor product with nonidentical factors and no translate assumption. Bytsko's later Hecke analysis [8, Eqs. (4)–(6)] retains a repeated two-site matrix. Proposition 3 quantifies the finite argument for exact projections with approximate relations.

Rowell and Wang [9, Thm. 4.5] deduce the integer-square condition from localization of a tower of braid representations under the hypothesis that the braid images generate the full endomorphism algebras. Their Corollary 5.2 gives Jones localization exactly at \(\ell=3,4,6\). Theorem 2 uses no braid representation tower. Propositions 4 and 5 assume specific full endomorphism algebra actions but bound the support of just one projection. For the root-of-unity quotient, see Iohara–Lehrer–Zhang [10, Thm. 7.5, Prop. 8.6 and Eq. (8.12)]. Proposition 4 uses the two Fibonacci multiplicities directly. The diagram identities and finite rank intervals are reproduced in [results/identities.log](results/identities.log) and [results/trace.json](results/trace.json).

Restriction to a blockade or fusion-path subspace generally destroys the tensor trace factorization. A physical Hamiltonian may be Hermitian while its individual algebra generators are not self-adjoint in the product metric. Neither construction is excluded. The pair projectors of the B05 comparison satisfy their overlap relations on legal states. The models in [MODEL.md §6](MODEL.md) use recoupling on a selected subspace. They do not give bare full-space Temperley–Lieb bonds.

The comparison used the cited passages, the earlier Crossref and OpenAlex searches, and targeted additional searches for approximate projection relations and tensor-space realizations in [the second title log](results/r2_titles_more.log). The sample does not establish priority for the finite or quantitative refinements.

## References

1. P. Etingof, D. Nikshych and V. Ostrik, [On fusion categories](https://arxiv.org/abs/math/0203060), *Ann. of Math.* **162** (2005), 581–642.
2. A. Davydov, M. Müger, D. Nikshych and V. Ostrik, [The Witt group of non-degenerate braided fusion categories](https://arxiv.org/abs/1009.2117), *J. Reine Angew. Math.* **677** (2013), 135–177.
3. A. Kitaev, [Anyons in an exactly solved model and beyond](https://arxiv.org/abs/cond-mat/0506438), *Ann. Physics* **321** (2006), 2–111.
4. S. X. Cui, C. Galindo, J. Y. Plavnik and Z. Wang, [On gauging symmetry of modular categories](https://arxiv.org/abs/1510.03475), *Comm. Math. Phys.* **348** (2016), 1043–1064.
5. P. Etingof, D. Nikshych and V. Ostrik, [Fusion categories and homotopy theory](https://arxiv.org/abs/0909.3140), *Quantum Topology* **1** (2010), 209–273, especially Thm. 7.12.
6. S. Gelaki and D. Nikshych, [Nilpotent fusion categories](https://arxiv.org/abs/math/0610726), *Adv. Math.* **217** (2008), 1053–1071.
7. A. Bytsko, [A relation for the Jones–Wenzl projector and tensor space representations of the Temperley–Lieb algebra](https://arxiv.org/abs/1805.00466), [DOI](https://doi.org/10.1080/03081087.2019.1577796).
8. A. Bytsko, [On orthogonal projections related to representations of the Hecke algebra on a tensor space](https://arxiv.org/abs/2212.13116).
9. E. C. Rowell and Z. Wang, [Localization of unitary braid group representations](https://arxiv.org/abs/1009.0241), [DOI](https://doi.org/10.1007/s00220-011-1386-7).
10. K. Iohara, G. I. Lehrer and R. B. Zhang, [Temperley–Lieb at roots of unity, a fusion category and the Jones quotient](https://arxiv.org/abs/1707.01196), [DOI](https://doi.org/10.4310/MRL.2019.v26.n1.a8).

