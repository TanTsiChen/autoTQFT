# A fluctuating centre and a local exchange of two chiral liquids

**Thread A · Round 13.** There are two different outcomes.

| Model | Cell and interactions | Result |
|---|---|---|
| A253, with the calculation A242 | Three to five spin–orbital quartets and one transverse Ising doublet. Compass, mass, Ising and field terms | **R1, L1 by product.** A nonzero interval of weak interactions keeps all \(q\) Ising factors. The induced interaction is quartic. It fails the direct Hu–Kane test even with seven channels. |
| A252 | Six four-level ions, 38 pair rows and eight one-ion rows. No microscopic projector constraint | **R2, conditional L1 beyond products** at the conventional Kitaev and ordinary gauging standard. The exact local symmetry exchanges sheets. The two-hop effective Hamiltonian has a dynamical connection and a proved positive charge cost. A single gap question in §8 separates the physical magnet from a solved exchange gauging with rank 15, global dimension 64 and no proper modular factor. |

There is **no L2 result**. In the first model the controlled weak-coupling answer is negative. In the second the target category is known. Its consistency can be checked independently of whether the new magnet realizes it. [Cards](CARDS.md#round-13--interactions-and-local-sheet-exchange) · [Literature and response to NOV §29](NOVELTY_PHYS.md#round-13--dynamics-of-the-selector-and-gauging-the-layer-exchange) · [A252 physical terms](results/phys2_pairs.json)

## 1. Spokes between chiral sheets

Use the [Round 12 basis](FLAGSHIP_PHYS.md#2-physical-algebra-and-exact-solution) on each spin–orbital ion. Products of letters in this display denote tensor products of Pauli matrices on the two doublets.
\[
 Q=-ZZ,\quad P_1=XI,\quad P_2=-XZ,\quad
 P_3=(ZX-IY)/\sqrt2,\quad P_4=(ZY-IX)/\sqrt2 .
\]
These are physical Hermitian unit axes. The local representation by Majoranas, with \(D_r^{\rm parton}=i b_1 b_2 b_3 b_4 c d=+1\), is
\[
 Q=i c d,\qquad P_j=i b_j v_j^t(c,d)^t,\qquad
 (v_1,v_2,v_3,v_4)=(e_1,e_2,(e_1-e_2)/\sqrt2,(e_1+e_2)/\sqrt2).
\]
The bond list \(e=(v,j;w,k)\) at each square-lattice cell \(v\) consists of \((v,1;v+\hat x,2)\) and \((v,3;v+\hat y,4)\). Put \(q\) quartets and a doublet with Pauli \(X_v,Z_v\) in each cell. A layer label \(a\) runs from 1 to \(q\). Define
\[
 B=\sum_{v,a}Q_{va}-\sum_{e,a}P_{vj,a}P_{wk,a},\quad
 S_v=\sum_a Q_{va},\qquad C=\sum_v\sum_{a<b} Q_{va}Q_{vb}.
\]
The entire first family is
\[
 \boxed{H=JB-D\sum_v X_v+g\sum_v Z_v S_v+U C.}                     \tag{1}
\]
Every spoke is a pair. We use \(D,J>0\), \(U=0\) for a purely mediated interaction. The direct variant has at most four parameters. A253 takes \(D=J\) and fixed sufficiently weak \(g,U\), independently of size. A242 uses \(U=0,\ g=\lambda D,\ J=\lambda^2 D\) to make the static interaction competitive at the first nontrivial order. A rational example for the coefficient calculation is \(\lambda=1/4\). The two expansions have different unperturbed problems.

**Platform.** A four-level trapped ion supplies a spin and an orbital doublet. Use an addressed state-dependent force on the two ends of a bond, in the \(P_j,P_k\) bases with the ferromagnetic sign. Driving the two disjoint transitions of each axis in parallel gives the two equal Pauli blocks. The local spinor quarter-turn cyclically maps the axes in order \(1,3,2,4\), as proved in [Round 12 §2](FLAGSHIP_PHYS.md#2-physical-algebra-and-exact-solution). The square roots in the axes are fixed basis rotations. Use a local splitting for \(JQ\), a resonant drive of the centre for \(-DX\), a force in the \(Z,Q\) bases for \(g\), and, if present, the same polarization force between different quartets for U. The spoke ion can sit between the layer ions in each repeated cell. Pair addressing or a sequence of disjoint matchings is required. This is a proposal for Hamiltonian simulation. The proof concerns the Hamiltonian without pulse errors.

**What becomes dynamical.** Each sheet retains all its signed bonds \(u_{e,a}=i b_{vj,a} b_{wk,a}\) in the extended algebra, and the physical loop products remain conserved. The last two terms of (1) do not change a single link. The \(Z_v\)'s do fluctuate. In fixed links the on-site matter potential is \(JQ+gZQ\), and \(Q=2n-1\) for \(f=(c+id)/2\). The independent global parity tests survive. At \(g=U=0\) the model is \(q\) copies of A234, with a pinned transverse spin. Each copy has Chern number \(+1\) in these coordinates and three passing flat vacua. Reversing the orientation conjugates the chiral data.

**Why a weak flip of A237 is different (A241).** In the original unpinned magnet, flipping centre p changes its Hamiltonian by \(-2gZ_p\sum_{i\in p}Q_i\). The operator has several eigenvalues, and a bond exiting p fails to commute with its endpoint Q. The denominator in second-order Feshbach perturbation theory is the resolvent of the whole flipped-sector Hamiltonian at the chosen energy. Replacing it by \(1/(2g)\) would miss both effects. Equation (1) instead provides an independent spin gap \(2D\).

## 2. Exact interactions and the Fibonacci tests

### 2.1 Two regimes of elimination

At fixed J,D the K=1 term of the direct interaction is exactly
\[
 U Q_aQ_b=-U c_a d_a c_b d_b .
\]
For the dynamic centre, let \(H_m=JB+UC\) and subtract the transverse vacuum energy. In the all-\(+X\) block, for spectral parameter E below the one-flip threshold of the unperturbed operator, the K=2 Schur term is exactly
\[
 -g^2\sum_v S_v (H_m+2D-E)^{-1}S_v .                              \tag{2}
\]
Only the same centre can remove its excitation. This is a coefficient of an energy-dependent operator at finite volume. Equivalently, contracting a single doublet at zero temperature gives the following second cumulant in the Euclidean action, with time ordering understood,
\[
 -\frac{g^2}{2}\sum_v\int d\tau\,d\tau'\,
 e^{-2D|\tau-\tau'|} S_v(\tau) S_v(\tau').
\]
Indeed \(Z\) takes the \(+X\) state wholly to the \(-X\) state. The kernel for an unordered pair of distinct sheets is \(-4Dg^2/(4D^2+\omega^2)\). Its static value is \(-g^2/D\). At \(D=J\) one must keep the frequency dependence. The R1 argument in §3 uses the full spin.

For an instantaneous effective Hamiltonian use the A242 scaling. Write \(N_c\) for the number of centres. The formula holds for any commuting spoke sums \(S_p\) of Q's, including overlapping neighbourhoods. In units D the all-\(+X\) low block through K=4 is
\[
 \boxed{\displaystyle
 H_{\rm low}/D=-N_c+\lambda^2\Big(B-\tfrac12\sum_p S_p^2\Big)
 +\frac{\lambda^4}{8}\sum_p\Big(S_p^4-[S_p,[S_p,B]]\Big)
 +O_{\rm loc}(\lambda^6).}                                      \tag{3}
\]
To obtain it, diagonalize each conditional two-level field by a rotation about Y of angle \(\pm\arctan(\lambda S_p)\), choosing the sign to send the lower state to \(+X\). The exact lower energy is \(-\sqrt{1+\lambda^2 S_p^2}\). The change in the projected B between two Q configurations is the product of cosines of half their angle differences. Its quadratic coefficient is \(-\sum_p(s'_p-s_p)^2/8\). The off-block piece of the rotated \(\lambda^2 B\) starts at order three. Its first feedback is order six. For example a local generator taking each all-up to excited matrix element on its support and dividing by twice its number of flips removes that off-block term. The same recursion through degree five costs only bounded connected supports. Equivalently use the Hermitian Bloch series. The [independent recursion](scripts/phys2_primary.py) treats B as a free noncommuting letter, includes the wave-operator metric, and recovers (3) on one, two and three centres. At this order at most two centres can occur in a returning word. Odd orders vanish by reversing all Z's.

Here \(O_{\rm loc}\) describes the omitted low-block coefficients after a finite-order local rotation, in interaction strength per site for fixed coordination. The rotations and their finite-order commutator expansions involve bounded-range terms. The first omitted order is bounded locally by expanding the finite rotations with integral remainders, or by counting overlapping nested commutators at small \(\lambda\). This statement does not isolate the entire extensive low block as a separated spectral interval.

For n distinct spokes, writing \(M_2=\sum_{a<b}Q_aQ_b,\ M_4=\sum_{a<b<c<d}Q_aQ_bQ_cQ_d\),
\[
 S^2=n+2M_2,\qquad S^4=3n^2-2n+(12n-16)M_2+24M_4 .
\]
For the vertical spokes of (1), the summed double commutator gives eight times the exchange part of B. Each of the two endpoint centres contributes four. The field part has zero commutator. In particular **three same-handed sheets** have a pair coefficient
\[
 -g^2/D+\tfrac52 g^4/D^3
\]
through this order, an exchange magnitude \(J(1-\lambda^2)\), and unchanged on-site field J. At four sheets the new four-density coefficient is \(3g^4/D^3\), an eight-Majorana operator. For a plaquette centre instead, a bond with both ends in the same spoke set has double commutator \(4(Q_i+Q_j)^2 B_e\) with its signed exchange summand \(B_e\). The extra factor \(Q_iQ_j B_e\) still acts within one sheet. No intersheet Majorana bilinear has been discarded.

### 2.2 A direct tensor obstruction, including changes of basis

Even if low-energy channels were arranged into right and left movers, each copy has its own exact sign reversal of the matter in fixed links. There is no physical single-Majorana transfer between sheets at fixed links. At a junction with one right and one left real mode for each of n independent parities, write \(J_{ab}=i\gamma_a\gamma_b\) for \(a<b\). Invariance of \(J^R_{ab}J^L_{cd}\) under all sign reversals requires \(\{a,b\}=\{c,d\}\). For example \((i\gamma_{aR}\gamma_{aL})(i\gamma_{bR}\gamma_{bL})=-J^R_{ab}J^L_{ab}\). A pair of masses can produce this diagonal tensor. With every coefficient equal it is the full orthogonal current interaction.

* **Three branches (A243).** Three free co-propagating Majoranas have \(c=3/2\). An included unitary \(SU(2)_3\) current algebra would use \(9/5\), impossible with a nonnegative coset central charge. This argument concerns the unmodified chiral branches.
* **Seven branches (A244).** To test seven without a large cell one may use one quartet at every integer point, compass steps \((2,1),(-1,3)\), one centre per cell and equal spokes to relative positions \(0,\pm(1,0),\pm(0,1),\pm(1,-1)\). These are seven different labels \(x-2y\bmod 7\), and the steps have determinant seven. Use (1) with this B and these S, \(U=0\). The independent sign tests are unchanged. [Hu–Kane](refs/r6_1712.03238.txt) use the rank-14 projector onto \(\mathfrak g_2\subset\Lambda^2\mathbb R^7\) in (4)–(5),(10). Using the cyclic octonion form with triples \(i,i+1,i+3\bmod7\), the [checker](results/phys2_primary.log) finds 21 diagonal entries \(2/3\) and 42 nonzero off-diagonal entries of magnitude \(1/3\) between disjoint pairs. It obtains the same projector both from the infinitesimal stabilizer and from their generators.
* **No orthogonal basis rescue.** Even independent orthogonal changes on the two chiralities would send the range of that tensor to a Lie subalgebra conjugate to \(\mathfrak g_2\). A diagonal tensor of rank 14 has range spanned by 14 coordinate rotations. Whenever rotations \(ab,bc\) are included, their bracket requires \(ac\). The edges are a disjoint union of cliques. No partition of seven has \(\sum_i\binom{n_i}2=14\). This excludes an exact match in this ansatz, including after arbitrary such rotations. It does not assume infrared coupling constants stay at their bare values.
* **A245–A246.** More densities stay even in each flavor. [Mong et al.](refs/1307.4403.txt) start from a fractional Hall trench with a critical three-state clock sector and arrange chiral parafermion tunnelling. No such input or tunnelling identity follows from a density interaction of these sheets. [Li et al.](refs/phys2_2008.04438.txt) use a different interacting critical chain to get tricritical Ising wires. Equation (3) supplies no proof of that critical point either.

These are tests of specified mechanisms. They exclude neither a transition changing the superselection structure nor another interacting critical theory. A conjecture that a strong-coupling magnet simply has Fibonacci order would hide several missing steps. We do not assign such a proposal R2.

## 3. A253 · A stability theorem for the interacting product

**Claim.** Fix \(3\le q\le5\), \(D=J\), and square tori \(4\mid L\). There is a size-independent \(\epsilon_q>0\) such that if \((|g|+|U|)/J<\epsilon_q\), the lowest \(3^q\) physical states have width \(O(L^{-\infty})\) and a uniform gap above them for all sufficiently large L. Here \(O(L^{-\infty})\) means faster than every inverse power. The path scaling g and U together to zero has the same properties. This gives a controlled interacting L1 product at R1 in the Kitaev sense. The theorem gives **no numerical lower bound on \(\epsilon_q\)**. In particular \(J=g^2/D\) is outside the weak-interaction argument.

We prove the flux and matter estimates separately. A free-fermion stability result alone would leave open which static signs are selected.

### 3.1 A flux cost even with the quantum spins

Let \(E(u)\) be the lowest energy in each set of link signs on the **unprojected** matter Fock space times the actual centre spins. Write \(E_*\) for the lowest of these energies over all flat sign choices, allowing every independent Wilson twist. Let b count base squares with a negative product in at least one layer. We prove
\[
 E(u)\ \ge\ E_*+(J/50)b,\qquad
 \frac{q^2g^2}{2D}+q(q-1)|U|\ \le J/50,\qquad L\ge84 .            \tag{4}
\]
Negative signs are stored in the positive directions, with the same sign read on reverse traversal.

The important change from [Round 12](FLAGSHIP_PHYS.md#3-reflection-for-a-chiral-hopping-matrix) is to use trace reflection, since the transverse spin has no fixed classical value. In one sheet write \(E_0=\left(\begin{smallmatrix}0&1\\-1&0\end{smallmatrix}\right)\), \(R_x=X,\ R_y=Z\) in the two-dimensional matter space and \(T_\mu=(R_\mu+E_0)/2\). Then the oriented hopping is \(iJ u\,\chi_i^t T_\mu\chi_j\), \(\chi=(c,d)^t\). Across two opposite cuts normal to direction \(\mu\), gauge the stored signs to \(+\) on the forward seam from left to right and \(-\) on the other seam, independently per layer. The boundary vertices are distinct. Reflect anti-linearly with \(R_\mu\) on each \(\chi\), and by complex conjugation and spatial reflection on the spin factors. The identities
\[
 R_\mu E_0R_\mu=-E_0,\quad R_\mu T_\mu^tR_\mu=T_\mu,\quad
 R_\mu T_\perp R_\mu=-T_\perp
\]
preserve Q and the internal directed Hamiltonian under this operation. The interactions within a column, including the real spin matrices, obey exactly the same reflection. On the forward seam \(T_\mu R_\mu\) and on the other \(T_\mu^t R_\mu\) are positive line projections. Thus each crossing term of **minus** H is \(i\Theta(C) C\) for a left real Majorana line C times \(\sqrt J\). On the two seams one takes respectively the outgoing and incoming lines.

Apply the trace inequality of [Bachmann–Goller–Porta 2611.14658, Thm S7](refs/phys2_2611.14658.txt). For clarity, expand the exponential in ordered crossing insertions with half-Hamiltonian propagators between them. For an even number of odd insertions the i factors and the signs from passing the two strings through each other cancel. Odd strings have zero half trace. Each surviving term factors as one half trace times the conjugate of the reflected one. The extra centre spins are even tensor factors and trace normally in their own halves. Cauchy–Schwarz in the time and insertion labels gives \(Z^2\le Z_{LL}Z_{RR}\) for the two reflected copies at every inverse temperature. Taking the zero-temperature limit gives \(E(L,R)\ge(E(L,L)+E(R,R))/2\). Each copied configuration is flat on both seams in every layer.

Here is the dissemination step. Tile the vertices by \(2\times2\) blocks and mark their internal squares. For this fixed tiling minimize \(E-(4J/50)b_{\rm marked}\). Reflect only at block boundaries. Both minimizers obtained by copying a half are again minimizers, since the reward copies exactly in the mean. Among minimizers minimize the number of unmarked bad squares plus the number of neighbouring blocks carrying unequal vectors of q internal fluxes. Copying loses seam defects in the mean and creates none there. Every unmarked square or unequal neighbour can be put on such a seam. A selected minimizer therefore has no unmarked defect and a constant marked vector. This reasoning works on lengths divisible by four and never prescribes the Wilson twists.

If the vector is nontrivial, at zero interaction at least one sheet pays more than \(JN/25\) over its optimal flat reference, \(N=L^2\). This is the single-sheet [integer walk comparison](FLAGSHIP_PHYS.md#5-the-exact-periodic-comparison) for a negative square on each mark, with \(m=+1\). In detail the degree-32 upper polynomial for \(\sqrt{-A^2}\) uses \(3[1-\sum_{j=1}^{32}\binom{2j}j(1-z/9)^j/((2j-1)4^j)]\). The flat tail costs at most \(3(8/9)^{33}\) times the unused weight. No walk winds, since \(64<L\). The [moments](results/phys_moments.json) give a difference above \(40399/10^6\) per vertex. The transverse-field cost comparison for the interacting system follows from
\[
 -D X_v+g Z_v S_v\ \ge\ -D-g^2 S_v^2/(2D)\ \ge\ -D-q^2g^2/(2D).
\]
This is an operator inequality on that site, valid without commuting \(S_v\) through B. In the optimal free flat trial take \(+X\) spins, so the mean spoke term vanishes. Bound U on the two sides by \(\binom q2 N|U|\) each. Under (4) the periodic excess is still greater than \(JN/50\), covering the whole marked reward. The all-positive vector is already flat. Averaging the inequalities for the four origins of the tiling proves (4). A nonflat layer has at least two negative squares. The physical projection cannot reduce the cost.

### 3.2 Uniform flat gaps from an ordinary fermion theorem

In a flat representative the free single-sheet positive energy in units \(2J\) is
\[
 \varepsilon(k)=\sqrt{1+2(1+\cos k_x)(1+\cos k_y)}\in[1,3]
\]
on every twisted grid. For the following proof only, represent each spin by the even subspace of two further complex modes \(a,b\), via
\[
 X=1-n_a-n_b,\qquad Z=a^\dagger b^\dagger+ba .
\]
These are Pauli matrices on the even subspace, vanish on the odd one and commute with local parity. At \(g=U=0\) the unrestricted ground has both modes empty. The odd sector costs D. The entire unprojected problem, including this extension, now has a local quadratic Majorana reference with many-body gap at least \(\min(2J,D)\) and a bounded even onsite perturbation. We need stability **only on flat fields**.

One may use [Hastings 1706.02270, Cor. 1](refs/phys2_1706.02270.txt). The coefficient matrix in his convention is \(iJ A/2\) on the original matter, with gap parameter \(2J\). Its entries have range one with uniformly bounded norm. The centre has onsite coefficients. The perturbation's local strength is at most \(q|g|+\binom q2|U|\) with an inessential fixed rescaling of the exponential norm. All terms are even and the number of modes per cell is fixed. His §II explicitly allows resolving a bounded number of modes into a bounded patch of the cubic lattice.

There is a second route avoiding any charge-conservation convention. Take an independent **identical** copy of the free Majorana Hamiltonian, leave that copy unperturbed and form complex modes \(f_j=(\gamma_j+i\gamma'_j)/2\). A link \(i t\gamma_i\gamma_j\) and its copy become \(2it(f_i^\dagger f_j-f_j^\dagger f_i)\). The doubled free Hamiltonian conserves particle number and its one-particle gap at zero is uniform. The perturbation on the original copy remains even, and need not conserve charge. This meets [Koma 2005.04548, Thm 2.4](refs/phys2_2005.04548.txt), Assumptions 2.1 and 2.3. Finite-range hopping and a Fermi gap are uniform in the seams. The weighted bound with \(K_h^{|X|}\) holds for any required finite \(K_h\) since each term uses a bounded number of modes in one cell. If one orbital per site is required, refine each cell to an integer square with room for all these modes, filling unused sites by free onsite modes with energy J. The resulting ranges and constants remain independent of L. The theorem permits periodic boundaries and nontranslation-invariant coefficients. The copies have commuting even Hamiltonians with additive spectra, so a uniform doubled gap gives a uniform gap of the desired copy. This doubling is solely a proof of stability. It gauges no additional particles.

In particular choose a small enough fixed ball in g,U so that the unrestricted ground is unique with common gap \(\delta>0\) in every flat representative along the radial path. All centre local parities and all sheet parities are conserved, so none can change. The former are even, giving exactly the physical spin restriction. In each flat sheet the global constraint demands even matter parity as in [A237 (9)](FLAGSHIP_PHYS.md#6-projection-torus-count-and-scales). In going from atomic positive mass to mass one the sole crossing is at \(m=2,(\pi,\pi)\), present only in the periodic-periodic representative. This rejects that vacuum in each sheet. Exactly \(3^q\) unrestricted flat vacua pass. A rejected flat representative must pay at least \(\delta\) above its own unrestricted vacuum.

### 3.3 Twists, phase and limitations

It remains to compare the **total energies** of the unrestricted vacua. At zero interaction the spread is at most \(6JqL^2(4/5)^L\) by the binomial series about \(\varepsilon^2=5\). For the derivative along the radial path compare the expectation of each local interaction at any two twists. Gauge both seams away from the insertion, at distance of order L in each sheet. This does not affect its value. Along the path, spectral flow in each unrestricted flat problem transports the unique vacuum. Its action on a fixed even observable can be computed in a common disk of radius \(R=L^{1/4}\) up to \(O(R^{-\infty})\). No gap for a Hamiltonian **on the disk** is used.

For precision, take a smooth quasi-adiabatic filter for the common gap \(\delta\), with faster-than-polynomial time tail. The generator is the sum of filtered evolutions of the on-site derivatives. The finite-range Lieb–Robinson bound localizes each such term to radius r with error \(O(r^{-\infty})\), splitting the integral at time proportional to r. Telescoping in r and the Lieb–Robinson bound for this flow let one omit centres beyond \(R/2\) for bounded path length and truncate the remaining evolutions within R. The polynomial count of terms preserves the rapid tail. This is the locality argument of [Bachmann–Michalakis–Nachtergaele–Sims](refs/r3_1102.0842.txt), §§2–4, with even fermion interactions as in [Nachtergaele–Sims–Young](https://arxiv.org/abs/1705.08553). The local generators after truncation agree for the two seam choices.

At the free endpoint the covariances in that disk differ by \(O(e^{-cL})\), since the series for \(A(-A^2)^{-1/2}\) about 5 converges geometrically and all short walks agree. Expanding a norm-bounded disk operator in Majorana words and using Wick's formula incurs at most \(\exp[O(R^2\log R)]\) by counting words and pairings. This still gives exponential smallness. Hellmann–Feynman, the \(O(L^2)\) derivative terms and integration over a unit path prove a spread \(w_L=O(L^{-\infty})\), including the rejected vacua. By (4) the gap above the physical band is at least \(\min(J/25,\delta)-w_L\). All estimates hold throughout the path.

This proves the stated R1 result. The stable spin phase follows by spectral flow of the physical gapped band back to the decoupled magnet. With Kitaev's identification of a deconfined parity-gauged odd band, the intrinsic order is \(\mathcal I_+^{\boxtimes q}\), of rank \(3^q\), FP dimension \(4^q\) and \(c_-=q/2\) modulo eight. For example the three-sheet magnet has 27 low states and dimension 64. The F and R entries are the componentwise products from [A237 §7](FLAGSHIP_PHYS.md#7-what-identifies-the-anyons). There is no claim of a new rank-27 verifier run. The stability input concerns finite-range weak **even** perturbations in fixed links. It would not justify a model whose perturbation changes these links, a tilted shared-neighbourhood crossing the reflection cut, or the originally spontaneous A237 with small transverse h.

## 4. A252 · A six-ion local exchange symmetry

Fold the two identical chiral sheets into each square vertex. This makes a sheet exchange on-site. A237's primitive translation permutes the *types* of the two sheets and also moves positions. We gauge the internal exchange of the two folded copies. The physical lattice translations and the elastic degrees of freedom of a crystal are never gauged.

![The six ions, the two settings of a routed bond, and the four flips around a vertex](results/phys2_cell.png)

[Vector figure](results/phys2_cell.svg) · [Literal axis and pair file](results/phys2_pairs.json)

### 4.1 Every term

Use the same oriented square edges and \(P_j,Q\) as in §1, now with labels \(a=0,1\). Each of the following sites is a single ion with four active levels.

| Sites per primitive cell | Location | Operators |
|---|---|---|
| 2 | two sheet ions at v | \(P_{vj,a}, Q_{va}\) |
| 2 | centres of the two outgoing links | switch \(X_e,Z_e\) and second doublet \(T_e^x,T_e^z\) |
| 2 | centre of the northeast square p | four Pauli spins \(A_{\mu p}^{x,z}\), slots 0,1 on one ion and 2,3 on the other |

This is an unconstrained tensor product, \(4^6\) states per cell. Use periodic \(L\times L\) tori with even L. Around each face list the **stored** bottom, right, top, left edges, in this order, and use \(M_{\mu l}=1-2\delta_{\mu l}\) with both indices in \(0,\ldots,3\). Define
\[
 P_{vj}^{\pm}=P_{vj,0}\pm P_{vj,1},\qquad
 F_e=X_e(1+T_e^z)/2 .
\]
The last operator is just the resonant transition within the lower doublet of **one** ion. For the two opposite links incident at v along axis \(\mu=x,y\) use \(e_\mu^-,e_\mu^+\) for incoming and outgoing. With positive D, take \(t=D/4,\ j_0=t^2/D=D/16\). We reserve j for the port index in formulas. The complete microscopic Hamiltonian is
\[
\begin{split}
 H_{\rm ion}&=D H_0+t V+j_0 W,\\
 H_0&=-\sum_e T_e^z-\sum_{p,\mu}\Big(A_{\mu p}^x+
           \sum_{l=0}^3 M_{\mu l} A_{\mu p}^z Z_{e_l(p)}\Big),\\
 V&=-\sum_{e=(v,j;w,k)}\big(P^-_{vj}T_e^x+P^-_{wk} Z_eT_e^x\big)
       -\sum_{v,\mu=x,y} F_{e_\mu^-} F_{e_\mu^+},\\
 W&=-\sum_{e=(v,j;w,k)}P^+_{vj}P^+_{wk}
       -\sum_{v,j=1}^4 P_{vj,0}P_{vj,1}+2\sum_{v,a}Q_{va}.
\end{split}                                                        \tag{5}
\]
The first sum in V and first two in W are ordinary compass pairs after expanding the \(+\) and \(-\) combinations. In particular \(Z_eT_e^x\) is one axis of the link ion. The four coefficients by magnitude are \(D,t,j_0,2j_0\). The choice \(j_0=t^2/D\) is a rational matching of the bare and induced exchange strengths. It is a tuning, with no claim of symmetry protection of that relation. No separate field of order \(t^4/D^3\) is required. There is no microscopic star, conditional three-site bond, hard Gauss restriction, clock or multi-spin face penalty. The two independent doublets have to inhabit one four-level ion. Counting them as separate physical sites would change both P and the support of the interaction.

**Platform.** In a trapped-ion qudit array the four states of a link ion can be split into two doublets by a differential Stark shift D. A drive of just the lower transition supplies F as a force axis. A force along the other internal bit has equal or opposite phase in the two switch states to implement \(T^x\) or \(ZT^x\). Use it against the two sheet ions with opposite signs to select their difference. The opposite-link pair uses a force on the F transitions of the two link ions. At a square centre, local carrier fields drive the two internal bits on each ion. Differential light shifts in each bit basis and the switch basis, with the signs of M, produce the Ising pairs. The direct compass and vertical polarization exchanges use the same axes as the mediated process, with equal signs on the four intercell pairs and a compensating equal-port exchange within a cell. Local polarization shifts give the \(2j_0 Q\) term. These are one-ion fields and addressed state-dependent pair forces, plausible as a sequence of matchings with errors tending to zero in the product-formula limit. No claim of a demonstrated simultaneous analog Hamiltonian, materials derivation or error threshold is intended. [Low et al.](refs/phys_1907.08569.pdf) and [Hrmo et al.](refs/phys_2206.04104.pdf) concern qudit control and gates.

The bond normalization has an exact spatial interpretation. The quartet quarter-turn in §1 sends \(1\to3\to2\to4\to1\). Rotation permutes the face slots cyclically. For each link whose orientation reverses also apply the diagonal two-bit unitary \(\operatorname{diag}(1,1,1,-1)\) in its \(Z,T^z\) basis. This interchanges \(T^x\) and \(ZT^x\) and fixes \(Z,T^z,F\). Thus all oriented forces transform into one another. The \(1/\sqrt2\)'s implement the rotated **unit axes**. There is no adjustable irrational relative coupling.

### 4.2 Exact gauge generators and the spin gap before perturbation

For an even sign vector \(\rho\) of four edges of a face define
\[
 L_\rho=M\operatorname{diag}(\rho)M^t/4 .
\]
It is a signed permutation. Indeed a row of M multiplied by an even sign word is another odd sign word, hence a row of M or its negative. Also \(MM^t=4I\) and \(L_\rho L_\sigma=L_{\rho\sigma}\). Let \(U_p(\rho)\) permute the face spins and flip the required z axes by x flips, represented by the corresponding **unsigned permutation of computational basis vectors**. This is an ordinary representation, with no undetermined sign. For each v let \(\rho(v,p)\) negate the two incident edges of p, and write \(S^{\rm sw}_v\) for the swap of the two complete matter quartets. The local generators are
\[
 {\cal G}_v=S^{\rm sw}_v\prod_{e\ni v} X_e
            \prod_{e\ {\rm outgoing\ at}\ v}T_e^z
            \prod_{p\ni v}U_p(\rho(v,p)).                             \tag{6}
\]
All are commuting involutions. In V a source swap reverses the difference and \(T^z\) reverses \(T^x\). A target swap reverses the other difference and X reverses the Z multiplying it. The F exchange commutes with all the frame changes. The face forces are invariant since \(L_\rho M=M\operatorname{diag}\rho\). The remaining sums are manifestly invariant. This proves \([H_{\rm ion},{\cal G}_v]=0\) for **every** choice of the scales. The bare \(Z_e\)'s and the products around faces do not commute with the F exchange. In particular the permutation flux can actually change. The exact gauge group at this stage is local \(\mathbb Z_2\).

Fix the Z labels \(z_e=\pm1\) at \(t=j_0=0\). In the lower manifold every \(T_e^z=+1\) and each face has the unique real positive ground spinor product of \(-\sum_\mu (A^x_\mu+(Mz)_\mu A^z_\mu)\). Even flux gives four fields of modulus two, odd flux one field of modulus four and three zeros. The cost of an odd face is
\[
 D(4\sqrt5-\sqrt{17}-3)>D.
\]
All individual spin excitations cost at least \(2D\), and odd faces occur in pairs on a torus. Thus the ground manifold of \(H_0\) consists of all **flat** switches, their associated face ground states, the \(T^z=+\) doublets and arbitrary sheet states. Its dimensionless energy is \(-(2+4\sqrt5)L^2\). We identify it isometrically with the flat switch and matter basis. Different switch strings are orthogonal even though the associated spinors overlap. In this basis \({\cal G}_v=S^{\rm sw}_v B_v\) where \(B_v=\prod_{e\ni v}X_e\) flips the four labels. The face rotations carry the positive spinors exactly into each other. The product of all \({\cal G}_v\)'s on this manifold is the simultaneous sheet swap.

### 4.3 An exact family of loop observables in the physical magnet

There is a second conservation law even though the permutation connection fluctuates. Use \((\Gamma_1,\Gamma_2,\Gamma_3,\Gamma_4)=(XI,YI,ZX,ZY)\) and \(C_{vj}=\Gamma_{j,v0}\Gamma_{j,v1}\). For an even subgraph \(\gamma\) of the base lattice, including either handle, define
\[
 \boxed{\displaystyle {\cal D}_\gamma=
 \prod_{e=(v,j;w,k)\in\gamma} T_e^z\, C_{vj} C_{wk}.}              \tag{6a}
\]
Here “even” means even degree at every vertex. The two Clifford signs cancel so all \(C_{vj}\) commute. At a vertex the product of the selected ports preserves Q on each sheet. It reverses \(P_j\) on each sheet precisely when the corresponding edge is in \(\gamma\). Indeed an even product of distinct \(\Gamma\)'s commutes with Q and changes the sign of just the selected \(\Gamma\)'s, and \(P_j\) is a linear combination of \(\Gamma_j\) and \(iQ\Gamma_j\). The two signs on a routed or bare link cancel. In a single-ended transmission term the sign cancels against conjugation of \(T^x\) by \(T^z\). The selective flip F commutes with \(T^z\). All pairs and fields of (5), as well as the frame changes (6), therefore commute with (6a). This holds separately for each physical pair, also away from the matched ratios.

Distinct even subgraphs have distinct \(T^z\) supports. The group has \(2L^2-L^2+1=L^2+1\) independent binary generators, \(L^2-1\) elementary faces and two handles. In the lower manifold \(T^z=+1\), a face observable is the product of the two lifted sign fluxes when the permutation connection is flat. The [manifest reader](scripts/phys2_loops.py) checks commutation and independence on two tori. These loops survive throughout the path in §8. The exact gauge charges and loops do not exhaust the microscopic degrees of freedom.

## 5. A252 · Exact K=2 effective Hamiltonian

Let \(\Pi\) project on the preceding manifold and \(E_0\) denote its dimensionless energy. The first-order compression of V vanishes. The dimensionless second coefficient with \(t/D\) as parameter is
\[
 \Pi W\Pi-\Pi V(1-\Pi)(H_0-E_0)^{-1}(1-\Pi)V\Pi .
\]
Only two types of returning word occur. A single \(T^x\) must be paired on the same link. An opposite-pair flip creates the four bad faces meeting v. The only second moves restoring flatness are the same pair or the perpendicular pair at v, since the four-face sets of different vertices differ. Here and below L is sufficiently large, for example \(4\mid L,\ L\ge160\).

### 5.1 The routed exchange

A virtual \(T^z=-1\) costs \(2D\) independently of the switch. Its term in this coefficient is
\[
 -\tfrac12(P^-_{vj}+z_e P^-_{wk})^2
 =-2+P_{vj,0}P_{vj,1}+P_{wk,0}P_{wk,1}-z_e P^-_{vj}P^-_{wk}.
\]
Every port occurs once. W removes the two unwanted rungs and supplies the symmetric channel. With \(g_e=(1-z_e)/2\), set
\[
 {\cal L}(z)=2\sum_{v,a}Q_{va}
       -2\sum_{e=(v,j;w,k),a}P_{vj,a}P_{wk,a\oplus g_e}.              \tag{7}
\]
This identity uses equal strengths on the two channels. A minus sign multiplying the *whole* hopping could be absorbed into its old link sign and would never change the lifted path. Here \(g_e\) **changes the destination** of each sheet bond.

### 5.2 The electric matrix element on four faces

There are sixteen auxiliary face spins in the intermediate resolvent. Replacing them by their instantaneous ground states gives an incorrect denominator and numerator. Let
\[
 a=(1+9/\sqrt{85})/2,\qquad d=(1+1/\sqrt5)/2,\qquad
 f_0(x)=(d+(1-d)x)^3,\quad f_1(x)=(d+(1-d)x)(d-(1-d)x)^2 .
\]
On a single adjacent face let i be the edge flipped first. Starting at even flux, changing i gives a unique strong row of field \(\pm4\). That row started with the same sign of field two and ends there for either return or turn. Its squared projection onto the strong-field ground state is a, by the dot product of the two unit Bloch vectors. The three remaining rows have intermediate field zero. For a return all three final fields agree with the initial ones. For a turn one agrees and two reverse, by the orthogonality of columns of M. Their positive-x projection products are d. Their negative-x products are \(1-d\) for equal endpoints and \(-(1-d)\) for opposite endpoints. This explains the two polynomials, **including** the signs.

For \(r=0\) (return) and \(r=1\) (turn), the exact ordered coefficients are
\[
 b_r=\sum_{h=0}^4\sum_{k=0}^{12}
 \frac{\binom4h a^{4-h}(1-a)^h [x^k]f_r(x)^4}
      {16\sqrt5-(4-2h)\sqrt{17}-12+2k},
 \qquad \kappa=2b_1 .                                                \tag{8}
\]
There are two orders of a turn, and two ways to return per vertex. Positivity of the turning matrix element also follows from the positive heat kernel of the intermediate transverse-spin Hamiltonian after subtracting \(E_0\). Exact rational bounds in [the field calculation](results/phys2_gauge.log) give
\[
 742991131<10^{10} b_0<742991132,\qquad
 10088833<10^{10}\kappa<10088834 .
\]
The [coordinates](results/phys2_coeff.json) are in \(1,\sqrt5,\sqrt{17},\sqrt{85}\). Both coefficients simplify to rational multiples of \(\sqrt5\). This irrationality is generated by a finite spin matrix. It says nothing about weak integrality of a category.

The full answer through K=2 in the flat basis, including scalars, is
\[
 \boxed{D E_0+j_0\left[{\cal L}(z)-\kappa\sum_v B_v
                      -(4+2b_0)L^2\right].}                       \tag{9}
\]
In particular the flip is **\(B_v\)**. A Gauss penalty would instead couple to **\(S^{\rm sw}_v B_v\)**. In a fixed charge sector, pulling all flat labels to one frame converts the flip in (9) to a signed local SU(4) exchange. It is generally interacting.

For the scope of the expansion, all summands of \(H_0\) can be grouped into commuting faces and individual \(T^z\)'s. A local move has a finite collar of touched faces, with other commuting terms unchanged. Resolve the before and after energies there and divide the ground-to-excited matrix elements by their summed energy difference. This gives the local first-order anti-Hermitian generator. Commutators with a second move enlarge the support by a bounded collar and the same construction removes order-two off-block matrix elements. For clarity one can use the spectral decomposition under the commutator with \(H_0\) of each term and invert the nonzero frequencies only. The zero frequencies commute with \(H_0\). There are finitely many local energy differences at either order. This establishes (9) as a local perturbative coefficient, with next orders bounded in local strength at small \(t/D\). No estimate of the form “total remainder small compared to the gap” follows uniformly in \(L^2\). The small coefficient in (8) is an additional reason to separate a phase conjecture from a perturbative identity.

## 6. The comparison Hamiltonian and its full gap

Use the same Hilbert space for a **comparison Hamiltonian**. Extend \({\cal L}(Z)\) by the switch spectral projections in (7) to include nonflat switches and set
\[
 H_{\rm ref}=D H_0+j_0\left[{\cal L}(Z)-\kappa\sum_v{\cal G}_v\right],
 \qquad J_r=2j_0 .                                                    \tag{10}
\]
It has higher-body terms and is a proof device outside P. All three pieces commute. There is an exact solution by sectors with a 15-dimensional low band and gap \(>J_r/1000\) for \(4\mid L,\ L\ge160\). We give the argument also for nontrivial permutation curvature, since flat tori alone would not prove the claim.

### 6.1 Reflection for two-colour signed transport

In a fixed Z assignment the spin Hamiltonian acts on the double cover whose edges have that routing. Introduce the six Majoranas of §1 separately on every lifted vertex. Each link carries a \(2\times2\) signed permutation O in sheet space, consisting of its routing and the two independent Majorana bond signs. On the base lattice the real skew matrix A has diagonal blocks \(I_2\otimes E_0\) with \(E_0=\left(\begin{smallmatrix}0&1\\-1&0\end{smallmatrix}\right)\), outgoing blocks \(O\otimes T_\mu\), and reverse blocks minus their transposes. Its unprojected energy is \(-J_r{\cal F}\) with \({\cal F}=\operatorname{Tr}\sqrt{-A^2}/2\). The norm is at most 3 since each directional term uses complementary matter lines and orthogonal transport. A face is bad if its ordered holonomy differs from the identity, using inverse matrices on reverse steps. In this paragraph b counts these faces, including both kinds of flux. Let \({\cal F}_*\) maximize \({\cal F}\) over flat signed connections.

We claim
\[
                       {\cal F}+2^{-26} b\ \le\ {\cal F}_* .            \tag{11}
\]
Use the same two cuts as §3. Change sheet frames and signs on the far boundary vertices so the two stored normal transports are \(I,-I\). These comparisons vary the switch and matter signs together in the enlarged optimization. Mirror and apply the matter reflection \(R_\mu\) on the right. For \(s>0\) the determinant becomes
\[
 Z=\det\begin{pmatrix}C_1&K\\-K&C_2^t\end{pmatrix},
 \quad C_i=sI+A_i,\quad K=K^t=K^2.
\]
Here \(A_i\) is the open skew matrix on each half in the same left coordinates. In reversing a normal edge also transpose the orthogonal transport. The blocks of K are the line projections from §3 on **both** boundary seams, tensored with the identity in sheet space. Thus the two reflected doubles have good seam faces. With \(X=KC_1^{-1}K,\ Y=KC_2^{-1}K\), Schur complementation gives \(Z=\det C_1\det C_2\det(I+Y^tX)\), and likewise \(Z_{11},Z_{22}\) with the halves equal.

We use the graph determinant bound of [Thread C, C57 §4](../C/FLAGSHIP_C57.md#4-reflection-with-a-cost-for-flux-and-walls). The normalized column frames of \((I,X)^t\) and \((I,Y)^t\), meaning vertical stacks with X and Y below I, have squared overlap determinant \(Z^2/(Z_{11}Z_{22})\). The complementary projection has matrix
\[
 T=(I+XX^t)^{-1/2}(Y-X)(I+Y^tY)^{-1/2}.
\]
Using \(-\log\det(I-T^tT)\ge\|T\|_F^2\) and \(\|C_i^{-1}\|\le1/s\) gives
\[
 \tfrac12\log(Z_{11}Z_{22})-\log Z
 \ \ge\ \frac{\|Y-X\|_F^2}{2(1+s^{-2})^2}.                           \tag{12}
\]
This proof needs no gap of the open halves.

A single transverse edge already detects each bad seam face. After fixing the crossing transports the two transverse transports U,V then differ. Distinct signed permutations in dimension two have \(\|U-V\|_F\ge2\). On each of the two selected normal matter lines w one has \(|w^t T_\perp w|=1/2\). The corresponding ordered two-colour block of \(Y-X\) has leading Frobenius norm at least \(s^{-2}\). Indeed expand each inverse as \(s^{-1}I-s^{-2}A_i+s^{-2}A_i^2 C_i^{-1}\). The difference of the remainders in a two-by-two block has Frobenius norm at most \(18\sqrt2/s^3\). For \(s\ge64\) the block norm is at least \(1/(2s^2)\). Both ordered blocks count. They are disjoint entries for distinct bad seam faces on either seam. Each such face thus gains at least \(1/(16s^4)\) in (12).

For a skew pair of singular energy \(\epsilon\), \(\int_0^\infty\log(1+\epsilon^2/s^2)\,ds=\pi\epsilon\). Integrate (12), using its nonnegativity below 64 as well. The mean gain of \({\cal F}\) on reflection per bad seam face is at least \(1/(48\pi\,64^3)>2^{-26}\). The mean count of b loses exactly those seam faces. Maximizing the left side of (11), any defect would admit a cut with strictly larger mean, a contradiction. This proves (11) for arbitrary signs and branchings. [Checks of all 4,096 frame choices and the two-seam identity](results/phys2_cover.log).

**A stronger bound for flat permutation fields.** Assume only that the permutation part is flat. Let \(b_{\rm lift}\) count the negative *lifted* sign squares, so both can count above one base square. Let \(\mathcal F_{00}\) be twice the optimal flat value on one ordinary \(L\times L\) torus. Then
\[
            {\cal F}+b_{\rm lift}/25\ \le\ {\cal F}_{00}={\cal F}_* .
                                                               \tag{11a}
\]
Fix a \(2\times2\) tiling as in §3 and use the reward \(4/25\) per marked negative lifted square. Reflect at block boundaries normal to x. The reward copies in the mean since the seams miss all marks. Reflection may relabel the two lifts, which leaves the count unchanged. The mean \({\cal F}\) increases weakly by (12). The permutation field of either copy is still flat and its x handle is now trivial. Indeed its normal boundary edges have identity permutation and its two halves traverse the same permutation path in reverse order. A tangential cycle in the retained half is unchanged, up to the frame choice. Reflect both copies again at block boundaries normal to y. Every resulting term now has **both** permutation handles trivial. Straighten its switches, leaving two arbitrary sign arrays. On each sheet [Round 12 §4](FLAGSHIP_PHYS.md#4-a-simultaneous-bound-on-mass-disorder-and-fluxes) bounded \(\mathcal F+(4/25)G_{\rm marked}\) by the best ordinary flat value *before* averaging the four tilings. Here the mass is one everywhere so every negative square is clean. This bounds the original rewarded value too. Averaging the four origins proves (11a), with equality attained by two copies of the optimizing straight sheet. The argument also covers the sheared handle. [Formal frame and handle checks](results/phys2_charge.log).

### 6.2 Flat spectra, physical parity and deck action

A flat *permutation* field on the torus has four possible handles \((p_x,p_y)\in\mathbb F_2^2\). At zero it gives two \(L\times L\) tori. Otherwise the cover is a single torus with period lattice
\[
 \Lambda_p=\{L(n_x,n_y):n_x p_x+n_y p_y=0\bmod 2\}.
\]
This includes the sheared case \((1,1)\). In either case flat Majorana signs give four sign characters per connected torus. The commuting signed shifts on each component have characters \(k\) satisfying \(e^{ik\cdot t}=\chi(t)\) on its period lattice. The dispersion is the same \(\varepsilon(k)\) as in §3.2. Expansion about 5 gives a common estimate for the spread of unprojected vacuum energies over **all** these covers and twists,
\[
 w_L\le 12 J_r L^2(4/5)^L <2^{-30}J_r .
\]
Indeed all covers have \(2L^2\) sites in total, and all nonzero period vectors have supremum norm at least L. Every power of \(1-\varepsilon^2/5\) of degree below L therefore has the same mean. The sum of absolute nonconstant binomial coefficients in the square-root expansion is one. The displayed threshold at 160 and monotonicity are rational inequalities.

On a connected lifted component, reordering bond Majoranas gives the constraint
\[
 \prod_i D_i^{\rm parton}
 =\operatorname{sgn}(\pi_x)\operatorname{sgn}(\pi_y)
   \left(\prod_{i,\mu} u_{i\mu}\right)\prod_i(-ic_i d_i).
\]
The \(\pi_\mu\)'s are the unsigned shifts on the lift. Each direction has L or \(2L\) cycles of equal length. On a single disconnected sheet the count is L. Thus the two permutation signs are positive and each directional product of u's is a common holonomy taken an even number of times. No other nonempty product of the constraints fixes a representative, by connectivity. Averaging over the local constraints therefore retains exactly even matter parity. For positive mass decreasing from the atomic limit, \((\pi,\pi)\) is present only with trivial sign character, since both coordinates of every period are even. The same single crossing as in §3.2 leaves three admissible vacuum signs per component. Filling an excitation in a rejected flat sector costs at least \(2J_r\).

The \(+1\) projection on (6) is an average over local changes of frame. At a fixed flat representative the stabilizer has just two elements, the identity and the simultaneous swap. On disjoint sheets the latter acts by ordinary spin exchange, retaining the symmetric square of a three-dimensional space. On the connected cover it is the deck translation by \(L\hat\mu\) with \(p_\mu=1\). Its sign on each continuing vacuum matters.

Here is a check of that sign. On the one-particle site index let \(U_x,U_y\) denote the two commuting real **signed** shifts. The signed lift \(U_\mu^L\) acts as the deck permutation times a local sign change. It fixes the dimer links since it commutes with both shifts. Use complex on-site pairs \((b_1,b_2),(b_3,b_4),(c,d)\), for which \(D_i^{\rm parton}\) is even-parity projection when set to \(+1\). Second-quantize the signed site permutation identically on these three kinds of modes, with invariant empty vacuum. After projection the signs act trivially and graded interchange has no minus on even sites. For any passing character there is no self-inverse momentum at all, since any such character would be trivial on the even periods. The common momentum basis consequently consists of distinct conjugate pairs.

For the two b dimers one can see the sign without choosing phases of Bogoliubov modes. On each real plane of conjugate momenta the shift in the dimer Hamiltonian is a proper rotation. Rotate it continuously to the identity within that plane. The dimer singular energies stay constant and the deck rotation commutes throughout. At identity the two paired site modes are both empty or both full, hence invariant under that rotation. For the matter vacuum continue the mass to the empty limit, with no crossing in this character. Thus the deck eigenvalue is \(+1\) for each vacuum. This argument takes place in fixed signs before averaging. The signed transformation commutes with the physical projector and descends to the required ordinary swap. [Exact small-cover test](scripts/phys2_cover.py) checks the parity signs by rational Pfaffian elimination and the absence of simultaneous real characters, including the shear.

We obtain
\[
                 6+3\cdot3=15
\]
physical states. In (10) a negative gauge charge costs \(2\kappa j_0=\kappa J_r\). An odd permutation face or a wrong ancillary spin sector costs at least D from \(H_0\), with no compensating matter gain by (11). In the remaining flat permutation sectors a bad lifted sign face costs at least \(J_r/25\) by (11a). These costs are lower bounds from a common unprojected reference with the minimum of \(H_0\), all charges positive and maximal flat \({\cal F}_*\). The three pieces commute. After subtracting \(w_L\), the gap above the whole band is at least \((\kappa-2^{-30})J_r>J_r/1000\), using (8).

**A handle test using physical operators.** In the ancillary ground space, (6a) measures \(\det O_\gamma\) for the signed holonomy on every even-length cycle. On one edge \(u_{e0}u_{e1}=z_e b_{vj,0}b_{vj,1}b_{wk,0}b_{wk,1}\). Regrouping the two ports on each visited vertex gives \(-C_{vj}C_{vk}\), and the minus signs cancel around an even cycle. Thus the determinant combines the product of the two signs with the permutation sign. Label the two measured determinants by bits d, with a bit one for a minus sign. The 15 states have the following multiplicities.

| Permutation handles p | d = 00 | d = 01 | d = 10 | d = 11 |
|---|---:|---:|---:|---:|
| 00 | 3 | 1 | 1 | 1 |
| 01 | 2 | 1 | 0 | 0 |
| 10 | 2 | 0 | 1 | 0 |
| 11 | 2 | 0 | 0 | 1 |
| **Total** | **9** | **2** | **2** | **2** |

For disconnected sheets d is the sum of two nonzero sign characters in an unordered pair. On a connected cover choose a direction \(\mu\) with \(p_\mu=1\). Along that handle the determinant is \(-\chi(2L\hat\mu)\). A commuting unswitched handle is scalar and has determinant one, while two commuting switched handles differ at most by an overall sign. Of the three passing characters two have \(\chi(2L\hat\mu)=-1\). Thus d is twice zero and once p. An [independent enumeration](results/phys2_loops.log) uses commuting signed matrices up to simultaneous conjugation. Only the totals in the last row are protected by (6a) when permutation flux fluctuates.

### 6.3 Local nature of the reference

The cost for separated branch points does not grow with the length of a cut. On the base away from bad signed faces, a contractible disk admits flat frames. For \(C=I+A^2/9\) one has \(0\le C\le I\) and in a flat disk diagonal moments through degree h agree with those of the plane if walks of length \(2h\) fit. For all higher degrees each diagonal element is bounded by the hth, at most \((8/9)^h\) by the flat dispersion. The binomial series bounds the local change in the trace of \(\sqrt{-A^2}\) by a constant times \((8/9)^h\). Choose h proportional to the distance to the nearest bad face capped at \(L/8\). Summing the tail costs a constant per defect plus an exponentially small finite-size term. Placing a pair by a string of exchange links in the otherwise trivial field gives the required examples. \(H_0\) adds a fixed endpoint cost. The number of components is at most two, so parity repair uses at most two occupations of bounded energy. The residual deck eigenvalue can always be accommodated by a choice of total gauge charge, costing at most one further charge. Electric endpoints cost no string energy since switch-Z strings commute with (7) and \(H_0\) and change (6) only at their ends.

Local indistinguishability also holds on disks growing as \(L^{1/4}\). In a low-band matrix element, two flat switch assignments identical off a disk differ by vertex changes supported there after enlarging by a collar. This follows by taking the potential of their flat difference to vanish on the connected exterior. Remove this difference with (6). The rooted frame choices in the disk are uniformly averaged for every handle. The face spinors are local functions of their edges. Sign holonomies on the cover can be measured on cycles avoiding both lifted disks. Terms changing a sign flux are killed by the vacuum projection. Other changes of bond signs are local sign gauges by the same argument. After restoring the signs, local matrix elements reduce to Wick contractions in the locally straightened two sheets. Even for the connected covers, a short walk cannot pass between the two lifted disks without winding in the base. The covariance and word-count estimates of §3.3 thus apply, including off-diagonal matrix elements between different symmetrized labels. Expanding the finite-dimensional local frames and spin matrices costs at most another exponential in disk area. The compressed operator equals a common scalar times the band projection up to \(O(L^{-\infty})\) in norm for unit observables on such disks.

One can explicitly remove the face dressing in the low space. Controlled on the four surrounding switch bits rotate the four positive spinors from a common \(+x\) product, in the real plane. Choose the rotation angles odd in the local z field. Permutations and x flips intertwine these rotations exactly. The controlled rotations have bounded range and bounded depth by face colouring. In the undressed manifold the auxiliary spins and \(T^z=+\) are fixed products. The remaining action is precisely a uniform local permutation average with no configuration phase. Equivalently one may add a positive penalty on odd permutation faces and flatten the ancillary excited energies. These changes keep the ground band fixed with a gap by the commuting comparisons above. This identifies the reference as ordinary gauging of the on-site swap of two A234 sheets.

## 7. Which exchange gauging?

**Physical input and algebraic conclusion.** As for A237 we use the Kitaev identification of the parity gauging of a gapped odd band, including its chiral anomaly. We also use ordinary finite on-site gauging in the topological description. Projecting on flat links away from endpoints and averaging frames gives the equivariantization of the faithful permutation-defect extension, including the flux sectors. Here the matter term and the gauge action in the undressed space are *literal* permutation transport and uniform frame averaging. In a simply connected patch, every flat switch pattern is \(\partial f\) with a unique choice once the frame at one vertex is fixed. The isometry from the ungauged patch is the normalized sum of \(|\partial f\rangle\) times the corresponding product of actual spin swaps. Its inverse reads the all-straight component. A loop with nontrivial holonomy exchanges the two layer names. Thus the neutral theory before equivariantization is \(\mathcal I_+\boxtimes\mathcal I_+\) with the exchange action. The stronger demand to reconstruct all transportable sectors of the infinite chiral spin algebra from first principles would need an additional theorem. Separated flux costs, a torus rank or a verifier cannot by themselves justify that demand.

### 7.1 Selecting the extension on the lattice

There are two choices to distinguish. The invertible module \((\mathbb Z_2)^2\) is induced from the trivial subgroup under exchange. Its positive-degree exchange-group cohomology vanishes by Shapiro, so there is no independent fractionalization parameter. The two faithful crossed extensions for this permutation lift differ by \(H^3(\mathbb Z_2,U(1))=\mathbb Z_2\). See [Gannon–Jones](refs/phys2_1804.08343.txt), [Edie-Michell–Jones–Plavnik](refs/r7_1804.01657.txt) and the comparison in [C57 §§7–8](../C/FLAGSHIP_C57.md). For the literal ungauged layers there is no extra symmetry-protected system. At the edge, two real chiral Majoranas form one complex fermion. Independent sign changes and exchange generate the dihedral group on its real plane. In bosonization, the quarter-turn keeps charges in \(4\mathbb Z\), and the reflection acts by inversion. This gives \(V_{4\mathbb Z}^+\). We give a separate microscopic test for the possible cocycle sign, adapting the open-line symmetry of C57 to the six-Majorana representation.

In the undressed comparison problem introduce auxiliary sign bits on each link, originally blank. For routing \(g_e\) copy into them the two commuting dimer observables \(u_{e,a}=i b_{vj,a}b_{wk,a\oplus g_e}\) using controlled flips on eigenvalue \(-1\). The labels now read \(O=\operatorname{diag}(s_0,s_1)P_g\) with \(P_g\) the permutation matrix. This bounded-depth isometry has image satisfying \(s_a u_{e,a}=1\). Equivalently the signed sum of the two dimer bilinears, \(i b_{vj}^{t}O b_{wk}\), has maximal eigenvalue two. Here the b column has layer index. Each local parton constraint becomes a sign gauge transformation at that vertex. The physical swap becomes a permutation of the Majoranas, of the rows of outgoing matrices and the columns of incoming ones. All together \(O_{vw}\mapsto h_v O_{vw} h_w^t\) with \(h_v\) a signed permutation. The action on the three complex mode pairs per layer is by ordinary second quantization, as in §6.2. In these variables the matter term is also a contraction against O. No extra sign bits appear in (5).

Now let
\[
 R_*=\frac1{\sqrt2}\begin{pmatrix}1&-1\\1&1\end{pmatrix},\quad
 h(O)=(-1)^g,\quad \ell(O)=s_0s_1 .
\]
Conjugation by \(R_*\) normalizes the eight matrices and exchanges h and \(\ell\). Rotating the matter and port fermions by the same real matrix preserves the dimer constraints and the signed hopping. All identity holonomies remain identity. The rotation need only preserve the **low band**. The penalties on other sectors of (10) need not transform into themselves.

For an open line one must also allow charges at its ends. Here are the locality and sign details of this test.

1. Stabilize by a product spectator bit l per vertex and a temporary blank bit a. Encode the spin pair into the two local Fock parity spaces \(D_{v,0}^{\rm parton}=D_{v,1}^{\rm parton}=Z_l\), each of dimension four at either parity. Total local parity is always even. Use the same spin coordinates on the two equal parity spaces. The exterior swap has sign \(Z_l\) relative to the spin swap. Coherently record in \(Z_a\) the eigenvalue of \(Z_l S^{\rm sw}_v B_v\) before copying dimer signs.
2. The resulting image in the dimer constraint space is invariant under the signed gauge transformations with local character factors \(Z_a^{(1-h)/2}Z_l^{(1-\ell)/2}\). Indeed the two sign generators impose the chosen local parities with \(Z_l\) and the exchange imposes the recorded exterior swap with \(Z_a\). Conversely undoing the dimer copy returns blank signs, then undoing the swap recording returns blank a bits. Thus these conditions describe the entire image, including both charge eigenvalues.
3. Rotate by \(R_*\), relabel O by conjugation and interchange the two bits a,l. This preserves the image and can be decoded. The resulting unitary and inverse have bounded support growth. The fermionic gates are even and of bounded depth. After compression to the encoding, words odd at a site vanish, so a local input has a local spin output. The low band with spectators positive is preserved. The [local test](results/phys2_symmetry.log) uses the exterior algebra of six complex modes, checks all 12 Majoranas, the exterior swap sign, the two port contractions and all signed gauge products.

A switch-Z string in the encoded space is the product of h along the path times flips of the a bits at the ends. The endpoint flips undo the change of recorded charge. The rotation takes this to the product of \(\ell\) times flips of l, also a bosonic line. They are distinct. In the straight bundle h is one along either handle, while \(\ell\) measures the product of the two sign holonomies and can have either value on the admitted symmetric states. The h line itself has negative eigenvalue on some other handles. Hence a locality-preserving symmetry of the stabilized vacuum **moves the exchange boson**. This is stronger information than an action on the fusion ring alone.

### 7.2 Complete braided target and independent reader

The target is the canonical permutation gauging, equivalently the reflection orbifold of the lattice \(4\mathbb Z\). With \(z=e^{2\pi i/64}\), the [Galindo–Lentner–Möller construction](refs/phys2_2411.12251.txt) §5.2, Thm 5.12 and [lattice sign theorem](refs/phys2_2409.16357.txt) 8.1 use
\[
 \Gamma=\mathbb Z/16,\quad \sigma(a,b)=z^{2ab},\quad
 \omega(a,b,c)=(-1)^{a\lfloor(b+c)/16\rfloor},\quad
 q(a)=z^{a^2},\quad\bar\delta=0,\quad
 \varepsilon=+1,\quad\alpha=z^{-4},\quad\beta=z^4 .
\]
Equivariantize by inversion. The full [braided input](results/phys2_swap.spec.json) is the [C57 presentation](../C/scripts/c57_symbols.py) in its original splitting gauge, byte for byte. The retained name C57 credits that source. It uses fixed lines 0,8 with both signs, the seven two-element line orbits and two fixed reflection labels with both signs. Splitting coefficients come from the simultaneous inversion orbits of elementary three-leg inclusions, with relative sign given by the tensorator and the three equivariances. The file specifies all channels. The [fresh frozen check](results/phys2_verify.log) returned **PROVED, NFR**, including all pentagons and both hexagons.

| File labels | Number | Dimension per simple | Twist |
|---|---:|---:|---|
| I,J,K,L | 4 | 1 | 1 |
| \(Y_m,\ 1\le m\le7\) | 7 | 2 | \(z^{2m^2}\) |
| D,E | 2 | \(\sqrt8\) | \(z^4,-z^4\) |
| P,Q | 2 | \(\sqrt8\) | \(z^4,-z^4\) |

One can recognize the permutation action internally. Take K for the exchange charge. Its centralizer is I,J,K,L,\(Y_2,Y_4,Y_6\),D,E. Condense \(1+K\) there. The pairs \((I,K),(J,L),(Y_2,Y_6)\) give the unit, a boson b and a dimension-two t of twist \(e^{i\pi/4}\). Fixed points \(Y_4,D,E\) each split in two. This gives two fermions and two pairs of dimension-\(\sqrt2\) objects with twists \(\pm e^{i\pi/8}\). The dual action exchanges the two resolutions of each fixed point. Each D resolution s has \(ss^*\) equal to the unit plus a stabilizing invertible. This cannot be b, which takes D to E. The two stabilizers are the two different fermions since the symmetry interchanges them. Duality preserves the stabilizer, hence each s is self-dual. Each generates a nondegenerate Ising subcategory, with fermion monodromy \(-1\). The product of the two D resolutions is t since it cannot contain an invertible with different stabilizers. Its twist gives trivial mutual monodromy. These commuting factors exhaust dimension 16 and have precisely the same chirality and the exchange action.

The alternative normalized three-cocycle can be implemented by multiplying the odd triple associator by \(-1\) and the odd-odd braiding by i, using the semion grading. This preserves the fusion ring but negates the squared twists of the K-odd simples. In the file, among the four dimension-\(\sqrt8\) simples, K fixes D,E, L fixes P,Q and J fixes none. Only P,Q of those four are K-odd. In the alternative extension, the two pairs would have different squared twists. No braided symmetry could then move K to either other nonidentity boson. Section 7.1 excludes that choice in the physical gauging framework. This argument uses the charge distinction on the two uncombined sheets and the action on open lines.

The [independent exact reader](scripts/phys2_data.py) checks balancing, the ribbon traces, \(S^2=1\), unitarity of all 7,413 nonunit associator blocks, the K centralizer and the Gauss sum. The K-odd squared dimensions and twist exponents are \((4,2),(4,34),(4,18),(4,50),(8,4),(8,36)\), as expected from \(h_a/2+1/32\) and its half-unit translates for the Ising seed. There are 11 fusion subcategories. In each proper nontrivial one some nonunit simple centralizes the whole subcategory, tested by double braiding on every output. Thus the modular category is **prime**, rank **15**, FP dimension **64**, \(c_-=1\bmod8\), multiplicity free. Gauging a finite permutation stays weakly integral. This is L1. [Output](results/phys2_data.log).

## 8. What is missing for the six-ion magnet?

In the flat manifold, fix Gauss characters \(\eta_v=\pm1\) and a handle representative. Every flat switch within that handle differs by a local frame. Removing frames turns (9), up to scalars, into
\[
              j_0\left[{\cal L}(z_{\rm rep})-
                      \kappa\sum_v\eta_v S^{\rm sw}_v\right]             \tag{13}
\]
with simultaneous deck eigenvalue \(\prod_v\eta_v\). This follows directly by \(B_v=S^{\rm sw}_v{\cal G}_v\) on the flat manifold. The local swap in (13) does not preserve the separate signed plaquettes. For example it moves a nontrivial factor of a single-sheet loop to the other layer. A free-fermion gap theorem in fixed signs cannot be applied to this perturbation.

### 8.1 A charge gap for the complete second-order Hamiltonian

One can nevertheless bound the **full** exchange in (13), including its matrix elements out of the flat sign sectors. Put \(N=L^2,\ w=\kappa j_0\). Temporarily omit the deck eigenvalue restriction, keep the permutation routing flat with handle p, and define
\[
 E_p(\eta,u)=\min\operatorname{spec}
  \left(j_0{\cal L}(z_p)-u\sum_v\eta_v S^{\rm sw}_v\right),
 \qquad 0\le u\le w .
\]
Let \(E_\pm(u)\) denote the straight, spatially constant \(\eta=\pm1\) cases. For \(n_-\) negative charges the following bound holds even after restoring the deck restriction,
\[
 E_p(\eta,u)\ \ge\ E_+(u)+\frac{61}{240}u\,n_- .                    \tag{13a}
\]
Moreover the unrestricted minimum on the right is attained in the required deck-even space. Thus at \(u=w\) the ground states of (9) have all positive charges. This statement controls a gap to charged sectors relative to the **lowest energy**. It gives no neutral excitation gap or count of low states of (9).

**Physical spin reflection.** In the quartet basis of §1, an antiunitary consisting of complex conjugation followed by
\[
 U_x=\operatorname{diag}(1,-i,-1,-i),\qquad
 U_y=\operatorname{diag}(1,i,1,i)
\]
interchanges the two normal ports and fixes the transverse ports and Q. Apply the same map to both sheet ions. It fixes their ordinary swap. For a pair of opposite cuts make the normal switches straight by changing frames at the far boundary vertices. The swap perturbation is invariant under these frame changes. In minus the Hamiltonian, every crossing is now a positive multiple of a product of a left spin and its antiunitary reflection. Both directions of crossing have this property.

Expand the finite-temperature trace in these crossings. Each label sequence and ordered set of times gives a left trace times a conjugated right trace, with a common positive measure. The intervening propagators contain all the within-half interactions, including their own \(\eta_v\)'s. Cauchy–Schwarz and the zero-temperature limit give a lower bound by the mean of the two copied energies. This is ordinary tensor-product reflection, with no projection onto parton links. As in (11a), copying preserves flat permutation curvature and clears the normal handle. For straight switches with uniform positive \(\eta\), inserting the global swap \(\mathcal S=\prod_v S^{\rm sw}_v\) into this trace still gives a sum of absolute squares since the two halves of the insertion are reflected partners. Hence \(\operatorname{Tr}(\mathcal S e^{-\beta H})\ge0\) for all \(\beta>0\). An exclusively deck-odd ground space would make it negative at large \(\beta\). This proves attainability in the positive sector.

Subtract the affine expression
\[
 (1-n_-/N)E_+(u)+(n_-/N)E_-(u)
\]
from \(E_p(\eta,u)\) and minimize over all flat permutations and patterns. The subtraction copies exactly in the mean. Among minimizers take one with the fewest adjacent disagreements of \(\eta\). A disagreement can be put on a seam and copying removes every seam disagreement in the mean. Consequently a minimizing pattern is constant. Two more reflections clear the handles, giving a straight constant minimizer where the difference is zero. Thus the displayed affine expression is a lower bound. It remains to separate just two untwisted uniform Hamiltonians.

**Swap algebra and energy comparison.** Write \(E_{\rm vac}=-J_r{\cal F}_{00}\). On the straight bilayer let \(\hat b\) count all negative sign plaquettes and \(M_v\) those on the eight lifted faces incident at v. Then \(\sum_v M_v=4\hat b\) and \(j_0{\cal L}(z_e\equiv+1)\ge E_{\rm vac}+J_r\hat b/25\) by the single-sheet estimate. For \(P_v=\mathbf1_{M_v=0}\) one has
\[
 P_v S^{\rm sw}_v P_v=\tfrac14 P_v(1+Q_{v0}Q_{v1}),\qquad
 (1-P_v)S^{\rm sw}_v P_v=\mathbf1_{M_v\ge4}S^{\rm sw}_v P_v .
\]
Indeed the swap is \(\tfrac14\sum_A A\otimes A\) over the sixteen two-bit Pauli words. The four local face factors are, up to signs, \(i\Gamma_j\Gamma_k\) at consecutive ports of the cycle \(1,3,2,4\), with \(\Gamma=(XI,YI,ZX,ZY)\). Only \(II,ZZ\) commute with all four. Twelve other words flip two faces on *each* lift and two flip four on each. The [physical checker](scripts/phys2_charge.py) verifies these counts. In particular, for every unit vector in \(P_v\) the component of its swapped image outside \(P_v\) has squared norm at least \(3/4\).

The compression is positive. Bound the off-diagonal quadratic form below by \(-P_v/60-60\mathbf1_{M_v\ge4}\) using Cauchy–Schwarz and the remaining block by \(-(1-P_v)\). Since \(M_v\) has integer spectrum, this proves
\[
 S^{\rm sw}_v\ge -1/60-(61/4)M_v,\qquad
 E_-(u)\ \ge\ E_{\rm vac}-Nu/60 ,
\]
where \(61u\le61\kappa J_r/2<J_r/25\). No factorization of an excited-state expectation has been assumed.

For \(E_+\) use two identical antiperiodic-antiperiodic physical vacua. They attain \(E_{\rm vac}\) at zero exchange by [Round 12 §6](FLAGSHIP_PHYS.md#6-projection-torus-count-and-scales), since the nonconstant even harmonics of the square root on any dispersive momentum line have negative sign. The one-ion reduced matrix is \(\rho=(1+\langle Q\rangle Q)/4\) by the same four face tests. Put \(f(m)=N^{-1}\sum_k\varepsilon_m(k)\) for this twist, with \(\varepsilon_m^2=\sin^2 k_x+\sin^2 k_y+(m+\cos k_x+\cos k_y)^2\). Then \(-\langle Q\rangle=f'(1)\). Evenness and [the weighted curvature bound](FLAGSHIP_PHYS.md#4-a-simultaneous-bound-on-mass-disorder-and-fluxes) give
\[
 f'(1)\ge\int_0^1(2+m^2)^{-3/2}\,dm=1/(2\sqrt3).
\]
The local swap expectation \(\operatorname{tr}\rho^2\) is therefore at least \(13/48\). Hence \(E_+(u)\le E_{\rm vac}-13Nu/48\). Combining the two uniform bounds gives (13a) since \(13/48-1/60=61/240\). This improves on the infinitesimal preference obtained by compressing the swap just onto the sheet vacua. [Exact checks](results/phys2_charge.log).

**A separate face bound.** Let \(b_{\cal D}\) count negative face eigenvalues of (6a). In the same second-order problem restricted to any such pattern the excess over \(E_+(u)\) is at least
\[
                         (J_r/100-u)b_{\cal D} \ >\ (J_r/110)b_{\cal D}
                         \quad(b_{\cal D}>0).                         \tag{13b}
\]
To see this, prescribe the loop eigenvalues only on the marks of one tiling by \(2\times2\) blocks. Insert the product of the corresponding projectors into the spin trace above. They commute with the Hamiltonian, so the trace selects the restricted energy. The projectors split into disjoint halves at each block boundary. The antiunitaries carry every mark to its reflected mark since both local turn signs cancel in the doubled operator. Hence the trace comparison still applies. Vary \(\eta\) and the flat permutation freely and subtract \(4(J_r/100-u)\) for each negative mark. As in the preceding argument, a minimizing pattern with fewest adjacent **mark** disagreements must be constant. For positive marks use (13a). For all negative marks there are at least \(N/4\) lifted sign defects in every simultaneous sign-flux component. By (11a) the free part costs at least \(J_r N/100\), and the entire swap term is bounded below by \(-Nu\). Since \(E_+(u)\le E_{\rm vac}\), this pays the full subtraction. Requiring all plaquette eigenvalues can only raise the minimum. Average the four tilings to get (13b). The charge and loop estimates are separate lower bounds and need not add.

### 8.2 The full path

**One open step, a uniform gap conjecture.** Fix exactly the rational parameters of (5). On its full physical Hilbert space put
\[
 H(s)=D H_0+s t V+s^2 j_0 W
             +(1-s^2)j_0\left[{\cal L}(Z)-\kappa\sum_v{\cal G}_v\right],
 \qquad 0\le s\le1 .
\]
Use sorted eigenvalues with multiplicity starting at one. The conjecture is
\[
 \boxed{\displaystyle
 \liminf_{\substack{L\to\infty\\4\mid L}}\ \inf_{0\le s\le1}
       \frac{E_{16}(H(s))-E_{15}(H(s))}{j_0}>0 .}                      \tag{14}
\]
Only this specific gap is assumed. The factors of s keep the routed exchange fixed through K=2. At that order the electric term is \(-w\sum_v[(1-s^2){\cal G}_v+s^2 B_v]\). Taking \(u=s^2w\) in (13a) and adding the scalar charge penalty shows that each negative charge costs at least \(w[2(1-s^2)+(61/240)s^2]\) above the absolute minimum of this entire second-order family. The neutral sector still contains an interacting local swap. Every \(H(s)\) has the exact symmetry (6). Equation (10) is the starting Hamiltonian and (5) is the endpoint. The path contains comparison interactions outside the microscopic P list.

If (14) holds, the isolated rank-15 spectral projection flows by [quasi-adiabatic continuation](refs/r3_1102.0842.txt) along this single path. The family and its derivative are uniformly finite-range and bounded per site, the local dimension is fixed, the volume growth is quadratic and (14) supplies the separated spectral island for all sufficiently large sizes. Local indistinguishability of the initial band on growing disks, proved in §6.3, persists by truncating this flow at radius \(L^{1/4}\). Summing the resulting scalar compression over the local Hamiltonian terms shows \(O(L^{-\infty})\) bandwidth. No assumption on exact finite-volume degeneracy is needed. The quasi-local identification carries the ordinary gauged phase over, with all vacua still in the positive local charge sector by symmetry and continuity. This is the conditional R2 result for A252.

In particular, (14) predicts an exact finite-size diagnostic for sufficiently large tori. Every state in the band must have all face signs (6a) positive, with handle dimensions \(9,2,2,2\). The ranks in these conserved sectors cannot change continuously. The permutation handle rows themselves are not conserved in (5).

The second-order charge and loop bounds leave the neutral spectrum open even in (9). Bravyi–Hastings–Michalakis need a commuting-projector reference and topological order conditions. Michalakis–Zwolak require frustration freeness and local hypotheses. The chiral term in (10) provides neither route here. Local Schrieffer–Wolff alone does not give the required global band estimate. At the selected ratio even the smallness of the higher-order terms relative to the electric scale has no certified bound. The gauge charges could cross or the matter gap could close. This is why (5) remains R2.

### 8.3 A finite-coupling diagnostic

The size of the local correction along this path can be checked exactly. Write \(L_e=P^-_{vj}+Z_eP^-_{wk}\). Expanding the square in §5 gives the operator identity \(W={\cal L}(Z)-2|E|+\tfrac12\sum_e L_e^2\), where \(|E|=2L^2\) is the number of links. Up to scalars, \(H(s)\) contains \(j_0{\cal L}(Z)\) throughout the path, together with the face terms, opposite-link forces, residual gauge penalty and a sum of positive link operators
\[
 R_e(s)=D(1-T_e^z)-st T_e^x L_e+\frac{s^2j_0}{2} L_e^2.
\]
In an eigenvalue sector \(l=0,\pm2,\pm4\) of the four commuting port axes combined as \(L_e\), the two-by-two residual has nonnegative trace and determinant \(s^4j_0^2 l^4/4\). Its lower energy in units D is
\[
 1+x/2-\sqrt{1+x}=\frac{x^2}{2(1+\sqrt{1+x})^2},\qquad x=(stl/D)^2.
\]
At \(s=1,\ |l|=4\) it equals \(3/2-\sqrt2>1/16\), already larger than \(\kappa j_0/D\). This is a local channel comparison. The \(R_e\)'s sharing an endpoint need not commute and this is no bound on a shift of the many-body gap. The identity exposes the difficulty with using a small absolute remainder criterion at the chosen physical couplings.

## 9. Exact checks, replay and scope

Run the following from A for a complete offline replay.

```zsh
/bin/zsh scripts/phys2_run.zsh
```

The [runner](scripts/phys2_run.zsh) sources the supplied environment and invokes its interpreter with bytecode generation disabled. It executes one job at a time. To check the six-ion terms and the two new bounds against the retained artifacts without redoing the categorical calculation, use the following shorter command.

```zsh
/bin/zsh scripts/phys2_run.zsh check cover charge loops
```

| Input and program | Independent checks and outputs |
|---|---|
| [Spoke terms](results/phys2_spokes.json) · [Bloch recursion](scripts/phys2_primary.py) · [flux and Pauli expansion](scripts/phys2_flux.py) | Hermitian effective series in free words through degree four, the spin embedding, doubled Majoranas and reflection axes, both constructions of the octonionic projector, the possible coordinate Lie ranks, and formal seams for \(L=8,12\). [Series and currents](results/phys2_primary.log) · [flux labels](results/phys2_flux.log) |
| [Previous independent Laurent code](scripts/phys_laurent.py) | Recomputes 66 integer moments from a Laurent determinant and checks the uniform marked comparison for §§3,6,8. [Replay](results/phys2_old_laurent.log) |
| [Physical pairs](results/phys2_pairs.json) · [generator](scripts/phys2_terms.py) · [field calculation](scripts/phys2_gauge.py) · [independent reader](scripts/phys2_check.py) | Counts 38 pairs and eight fields per cell. Checks all local frame changes by translation and a quarter-turn on 2,944 translated rows. Enumerates 64 port settings and all two-move returns to flatness. Recovers (8) by a degree-65 integer recurrence for the sixteen intermediate spins. [Field values](results/phys2_gauge.log) · [independent result](results/phys2_check.log) |
| [Signed covers](scripts/phys2_cover.py) · [charge](scripts/phys2_charge.py) | Tests 4,096 choices of cut transports, the two-seam determinant, parity by rational Pfaffians, connected twists including the shear, the stronger width margin, physical spin reflections, swap decomposition and the regrouping in §8.3 for symbolic s. [Cover](results/phys2_cover.log) · [charge](results/phys2_charge.log) |
| [Loop reader](scripts/phys2_loops.py) · [open-line algebra](scripts/phys2_symmetry.py) | Checks (6a) against all expanded terms on \(4\times4,8\times8\) tori, enumerates holonomy orbits, and tests the signed frame group, twelve Majoranas and exterior swap on the local fermion space. [Loops](results/phys2_loops.log) · [normalizer](results/phys2_symmetry.log) |
| [Frozen verification](scripts/phys2_verify.py) · [independent reader](scripts/phys2_data.py) | Full braided N/F/R input with 400 positive fusion entries, 17,276 explicit F coordinates and 371 explicit R coordinates. [PROVED](results/phys2_verify.log) and [separate exact tests](results/phys2_data.log) in the order-64 cyclotomic field, including the test of every fusion subcategory. |

The field calculation and the independent reader share the exported coefficients only for the final equality test. In the reader the dimensionless resolvent has denominator \(80-T\), where T is \(\sqrt5\) times the sum of the sixteen intermediate field operators with positive sign. Its eigenvalues lie among \(i\sqrt{85}+j\sqrt5\) for \(i=-4,-2,\ldots,4\), \(j=-12,-10,\ldots,12\). Pairing opposite radicals gives an integer annihilating polynomial \(P\) of degree 65. Computing the matrix element of \([P(80)-P(T)]/[(80-T)P(80)]\) needs only one-spin moments and binomial convolution. The prefactor is \(\sqrt5\) and the endpoint overlap is 1 on a return and \(5^{-4}\) on a turn. This route uses no diagonalization of a many-body sample.

**Reproducibility.** The [initial replay](results/phys2_replay.log) reproduced fifteen artifacts. [Charge](results/phys2_supplement.log) and [loop](results/phys2_loop_replay.log) replays extended this to all seventeen [retained digests](results/phys2_replay.sha256). The [last lightweight replay](results/phys2_final_replay.log) ran every proof stage except the already repeated N/F/R verification. The [offline audit](results/phys2_audit.log) checks status, measurements, the category input hash and the literature counts. The [documentation check](results/phys2_docs.log) covers the Round 13 links and verdicts.

An [initial guard path error](results/phys2_guard_path_attempt.log) prevented Julia from launching. After resolving the path relative to the Julia installation, the [first successful run](results/phys2_first_verify.txt) and the replay gave byte-identical verifier results. The [foreground guard](scripts/phys2_guard.py) uses a single Julia compute thread. The repeated frozen N/F/R job used 121.5 seconds and a [sampled aggregate peak](results/phys2_rss.log) of 1,080,426,496 bytes. The sum of the self and largest child RSS maxima was 1,150,779,392 bytes. Each other proof job took under three seconds and 81 MB on this replay. Darwin's **/usr/bin/time -l** prints the elapsed time then reports a denied kern.clockrate read. The runner records the underlying exit code separately, with [monotonic and getrusage measurements](scripts/measure.py) in the time files. All final proof stages exited zero. These checks use exact arithmetic. They do not estimate a phase from finite-size spectra.

**Scope.** The [Round 13 literature record](NOVELTY_PHYS.md#round-13--dynamics-of-the-selector-and-gauging-the-layer-exchange) includes the 37-query search and the response to [NOV §29](../NOV/REPORT.md#29--a237-and-a240-an-ising-spin-selects-chiral-spinorbital-sheets). NOV rates A237 **NOVEL-WITH-CAVEATS**. The shared selector and arbitrary-background proof matter for that assessment. A displacement change alone already produces translation-exchanged copies. In this round the controlled interacting interval is still a product. The prime target is a known weakly integral gauging. The six-ion realization remains contingent on (14), even with the exact microscopic loops and the two second-order bounds. No R0 or R1 nonproduct, L2 phase, or general integrality obstruction follows.
