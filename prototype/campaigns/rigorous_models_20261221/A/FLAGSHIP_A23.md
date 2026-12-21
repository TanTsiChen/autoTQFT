# A23. A two-body Hamiltonian for doubled Fibonacci

A particle moves within each decorated hexagon. On its way out it excludes conflicting neighbors at three shared triangles. Its internal transitions implement changes of fusion basis. At the end it tests a loop on just two surviving edges. The motion is part of a static Hamiltonian.

**Result.** The [recommended two-body cell](results/r4_fib22.json) uses **22 ququarts**. Its whole ground space on the periodic tensor product is known exactly, has dimension four and is in the Levin–Wen phase of \(Z(\mathrm{Fib})\). The uniform full gap is between \(J/2\,971\,184\) and \(J/39\,456\). This is a frustration-free decomposition into positive groups whose sum expands into one- and two-site interactions. There is no large penalty limit. For **individually frustration-free one- and two-site projectors** of equal strength use [A74, 98 ququarts](results/r4_fib98.json) in §15, with gap at least \(J/70\,866\,371\). Section 13 gives a real 110-site alternative. Allowing three-site assisted hopping and a blockade gives a **14-site** cell with gap between \(J/69\,335\) and \(J/9\,486\).

**Coefficient selection.** In the positive real reflection family of §16, all four recoupling angles and the loop weight may vary independently on each face. A common zero forces every parameter to its Fibonacci value. The energy penalty is quadratic on compact subsets. This is a local consistency principle within the specified family. The ordinary symmetries alone do not enforce it.

**Reading prescription.** Sections 1–5 specify the original 25-site A23 (gap at least \(J/792\,620\)). Apply §6, the A44 phase and A46 ratios in §7 for the [23-site precursor](results/r3_fib23.json) with explicit reservations, then replace all reservations and owner penalties by (10) in §11 for A59. A47 is unnecessary on eliminating the triangle. A48 is optional. Section 10 gives the improved lower bounds at unchanged couplings, §12 explains coefficient rigidity and §14 bounds the gaps from above. See [the comparison with prior work](NOVELTY_A23.md) for the scope of the novelty claim.

**Proof dependencies.** Both periodic lengths must be at least ten. For the two current two-body models, the following steps suffice for the unperturbed claim.

1. The physical terms and the cost of invalid clock configurations are in §§1, 6–7, 11 for A59 and §§13, 15 for A74. Both use the logical gate list of §§2 and 6. A58 explains why the two models require different encodings.
2. On the allowed clocks, transport reduces the kinetic terms to a scalar tree (§3), or bounds them below by such a tree with the same zero space (§15). Equation (4) holds only with vertex guards. Equations (7)–(8) prove the required *global* implication without the separate vertex branch. This proof can bypass the two-pass estimates of §§6–7.
3. Equation (9) transfers this data gap to all clock configurations in the allowed sector. Compare its result with the cost of invalid configurations. The phase path of §5, with the changes in §§11 or 13–15, identifies the category. The [stability proof](WALK_STABILITY.md) and the coefficient-selection theorem of §16 are separate results.

## 1. Sites, conventions and coefficients

Take an \(L_x\times L_y\) triangular lattice of face centers, primitive vectors \(e,f\) of equal length at \(60^\circ\), periodic in these vectors, \(L_x,L_y\ge 10\). The dual is the honeycomb. Use identical cyclic vertex labels \(0,\ldots,5\) counterclockwise in each hexagon, starting with the corner shared with the faces in directions \(e,f\). The boundary bit \(b_j\) runs from \(j\) to \(j+1\) modulo six, and \(a_j\) is the exterior edge at \(j\). Write \(h=b_5\). A physical edge is shared. Index its four states by logical bit plus twice a spare bit. The exterior uses of an edge always read just the logical bit in this basis.

* One data site per edge gives three sites per cell.
* One reservation site per translate of \((0,e,f)\) has basis \(0,1,2,3\) for free and the three owners in that order. Each cell has three incident triangles, one in each role. The three neighbors along the edges of each triangle conflict in pairs. These translates cover precisely the six nearest displacements. The four users of a data edge are the vertices of a rhombus, the nearest opposite pair using it as boundary, the other pair as exterior. Only the two exterior uses can overlap without a reservation. They commute even during a move.
* Each clock site has a vacancy \(\emptyset\) and three occupied levels. Use sites \(j=0,\ldots,q-1\) with occupied labels \(3j,3j+1,3j+2\). The root is label 0. A23 has \(q=21\). Section 6 gives all changes for \(q=19\).

Here and below take the **sum over cells** of the terms in this section and §2, times one common \(J>0\). All omitted factors are identities. No subspace constraints are imposed by hand.

**Diagonal terms.** For cell \(i\) write \(n_j\) for its site's occupied projector and \(N=\sum_j n_j\). In role \(\ell=1,2,3\) let \(o_\ell\) be the corresponding owner's projector on that triangle, and \(d_{\ell j}\) the projector at clock site \(j\) onto occupied labels at least \(l_\ell=1,2,4\), respectively. Include
\[
 (N-1)^2+\sum_{\ell=1}^3 (o_\ell-\textstyle\sum_j d_{\ell j})^2 .
\]
Explicitly the number term is \(1-\sum_j n_j+2\sum_{j<k}n_j n_k\). Each other square is
\(o_\ell+\sum_j d_{\ell j}-2\sum_j o_\ell d_{\ell j}+2\sum_{j<k}d_{\ell j}d_{\ell k}\).
These include long connections within a cell. Their range is bounded in primitive lattice units.

**Kinetic terms.** For each edge below use
\[
 H_{uv}(V;r)=r^2|u\rangle\langle u|+|v\rangle\langle v|
 -r\big(|v\rangle\langle u|\otimes V+|u\rangle\langle v|\otimes V^\dagger\big).
 \tag{1}
\]
Use only the listed joint states. On their orthogonal clock complement the term is zero. Its form is \(\|\psi_v-rV\psi_u\|^2\).

1. Use \(0\to1\to2\to3\to4\), all with \(r=1/3,V=1\). For steps ending in \(1,2,4\) use the joint states (source, free) and (destination, role \(\ell\)) of that clock site and its triangle. In particular if someone else holds the triangle there is no residual diagonal energy on the blocked side. For \(2\to3\) and all other intersite transfers the joint states on the two clock sites are \((u,\emptyset),(\emptyset,v)\). Label 4 is the anchor.
2. All further edges have \(r=1\). Take every \(j=2,\ldots,20\) and transfer \(3j-1\to 3j\) with \(V=1\), **except** use \(4\to9\) in place of \(8\to9\). The remaining edges on the same clock site are \(4\to5,6\to7,7\to8\) for the vertex branch, then \(3j\to3j+1\to3j+2\) for \(j=3,\ldots,20\) for the flux branch. There are no returns.
3. Each same-site data step in §2 specifies a binary predicate \(P\) on data site \(c\), and a Hermitian involution \(B\) on a different site \(k\). Write \(A=I-2P\). Starting at the anchor with \(W_j=I_4\) on each data wire separately **for each branch**, put
\[
 V=\frac{ W_c A W_c^\dagger+i W_k B W_k^\dagger}{\sqrt 2},\qquad
 W_c\gets W_c(I-P+iP),\quad W_k\gets W_k (I+iB)/\sqrt2 .
 \tag{2}
\]
The two summands in \(V\) have implicit spectator identities. Insert them separately into (1), with the two scalar diagonal terms included just once. Each off-diagonal contact now acts on the **one clock site and one data site**. All coefficients are fixed by this recursion, including phases. The \(W\)'s define matrices in the Hamiltonian and need no additional bonds. A one-site success \(Q\) at location \(v\) on wire \(k\) contributes \( |v\rangle\langle v|\otimes W_k(I-Q)W_k^\dagger\). Use a separate term for each test.

The quadratures in (2) make \(V\) unitary. In the old frame,
\[
 (A+iB)/\sqrt2=(I-P+iP)(I+iB)(I-P+PB)/\sqrt2 .
\]
This follows by setting \(P=0,1\). Thus consecutive physical labels implement the listed controlled operations followed by the current product of frames. An external control only picks up diagonal phases.

## 2. All data steps and tests of A23

Put \(d=(1+\sqrt5)/2,\ t=1/\sqrt d,\ D=1+d^2\), so \(d=1+t^2,\ t^4+t^2=1\). Use the real unitary matrix
\[
 F=\begin{pmatrix}t^2&t\\t&-t^2\end{pmatrix}.
\]
Bit addition below is xor unless an ordinary integer sum is explicitly tested. A bit flip acts on both values of the spectator bit. A block action fixes other levels. Predicates refer to the then current logical coordinates before (2) is applied.

* At label 4 test spare zero on each of \(b_0,\ldots,b_5\).
* On the three vertex steps, act on the four levels of \(h\) by the transpositions \((1\,2),(0\,1),(0\,1)\), respectively controlled by \(a_0=1,a_0=1,b_0=1\). At label 8 test \(h\ne1\) as a four-level label. On clean input failure is exactly the ordinary sum \(h+a_0+b_0=1\).
* On the flux branch use four successive eight-step lists, \(j=0,1,2,3\). Denote the current bit of \(h\) by \(a\), set \(b=a_0\) for \(j=0\) and \(b=b_{j-1}\) otherwise, \(c=a_{j+1}, z=b_{j+1}, x=b_j\). Let \(u,v,s\) be the spares of the sites carrying \(a,z,x\).

| Step | Predicate on one site | Involution on another site |
|---|---|---|
| 1 | \(c=1\) | flip \(u\) |
| 2 | \(b=1\) | flip \(v\) |
| 3 | \((a,u)\ne(1,1)\) | flip \(s\) |
| 4 | integer \(z+v=1\) | swap levels 2 and 3 of the \(x\) site |
| 5 | \(z=v=1\) | \(F\) on levels 0 and 1 of the \(x\) site |
| 6,7,8 | as in 3,2,1 | as in 3,2,1 |

* For the last four steps put \(x=b_4\). Flip the logical bit of \(b_3\) controlled by \(a_5=1\). Flip \(h\)'s spare controlled by \(x=1\). Flip the logical bit of \(x\) controlled by \(h\)'s spare. Finally, controlled by \(a_5=1\), apply on the four levels of \(h\)
\[
 B=I-2\frac{(v_0-v_1)(v_0-v_1)^t}{\|v_0-v_1\|^2},
 \quad v_0=(1,0,0,d)^t,\quad v_1=(0,1,1,td)^t .
\]
At label 62 test the logical bit of \(b_3\) zero, the whole \(b_4\) site in level zero and \(h\) in \(Q=v_0v_0^t/D\). These are three independent terms.

This finishes the Hamiltonian on **all** occupancies. [The coefficient file](results/r3_a23_terms.json) gives the complete one-cell list. The entry convention and replay instructions are in §8.

## 3. The exact kernel

Write \(Q_v\) for the vertex projector forbidding exactly one incident logical 1. On admissible words let \(X_i\) insert a \(\tau\) loop inside face \(i\), where bit 1 is \(\tau\) and 0 is the unit. With \(a\) fixed its matrix is
\[
 (X_i)_{b'b}=\prod_{j=0}^{5}
 [F^{\,1\, b_{j-1}\, a_j}_{\,b'_j}]_{\,b'_{j-1},\, b_j}.
 \tag{3}
\]
For \(F^{abc}_z[e,f]\) require the triples \((a,b,e),(e,c,z),(b,c,f),(a,f,z)\) to pass. Otherwise use zero. The only nonscalar block has \(a=b=c=z=1\) and is the matrix in §2. The other allowed entries are one. Define \(P_i^{\rm net}=(I+dX_i)/D\) on words with all six good vertices, zero on the orthogonal complement. Set
\[
 K_i^0=\prod_{j=0}^5 [\mathrm{spare}(b_j)=0],\quad
 P_i=K_i^0 P_i^{\rm net},\quad E=\sum_i(1-P_i).
\]
Exterior spares are untouched. These are the usual commuting tests. Loop fusion gives \(X_i^2=I+X_i\) on allowed words. Insertions in disjoint face interiors commute by associativity, and a neighboring insertion preserves each shared vertex test. Zero extension is therefore compatible with commutation, including on invalid sectors. The common kernel of \(E\) consists of the clean edge registers and the ordinary Fibonacci string-net vacuum. \(E\) has integer spectrum.

**Local derivation.** In the clean space the first two steps store the opposite controls. The third routes away from the \(F\) block unless \(a=c=1\). With admissible inputs \(b+z=1,\ a+c\ne2\) implies \(a+c=1\) because one nonzero leg alone is impossible. The change of intermediate bit is then a flip. It is \(F\) on four ones and otherwise identity. This is precisely recoupling from the two triples \((a,b,x),(x,c,z)\) to \((b,c,x'),(a,x',z)\). All spares return even for dirty inputs. After four such moves the face has two sides \(x,h\) and exterior labels \(b_3,a_5\). Undoing the last change from a tadpole with tail 0 and loop \((1,d)/\sqrt D\) gives equal exterior labels and vector \(v_{a_5}/\sqrt D\) in order \(00,01,10,11\) of \((x,h)\). In particular for common label 1 the \(h=1\) contribution uses \(d F|0\rangle=(1,td)^t\). See König–Reichardt–Vidal [0806.4583](https://arxiv.org/abs/0806.4583), Lemmas 1–2. The last two xor transfers pack \(x,h\) into \(h\), with \(x\)'s final logical value the old spare of \(h\). The reflection exchanges the two equal-norm vectors.

Let \(R_i\) be the product of the three final successes pulled back to the anchor. It commutes with \(K_i^0\). Indeed the old spare of \(h\) is tested zero, the old spare of \(x\) is preserved and tested, and all earlier completed moves preserve all spares. Within the clean space \(R_i\le Q_{i5}\) by the two vectors and the fact that complete moves leave \(x,h\) as logical controls. Also
\[
 K_i^0 R_i\prod_{v\in i} Q_v=P_i.
 \tag{4}
\]
This follows from recoupling or by the exhaustive exact comparison with (3) in §8. The adjoint gives the opposite order. There are 1,221 nonzero invalid input columns before imposing vertex rules. Discarding this issue would give an incorrect local identity.

Let \(S_i\) sum all the individual one-site failures pulled back along their own branches. Then \(S_i\le10(1-P_i)\) since every summand kills \(P_i\). The anchor and terminal failures imply \(S_i\ge1-K_i^0R_i\ge1-Q_{i5}\). The diagonal vertex branch with the anchor similarly gives \(S_i\ge1-Q_{i0}\). From (4),
\[
 1-P_i\le 1-K_i^0R_i+\sum_{v\in i}(1-Q_v),\qquad
 E\le 7\sum_i S_i .
 \tag{5}
\]
Vertices 0 and 5 each cover one of the two sublattices exactly once as the center varies. Each vertex occurs in three faces. No commutativity between individual transported failures of different faces is needed.

**Global transport.** Particle numbers and the signed differences inside the squares commute with every term. Number changes are transfers, and a step across a reservation changes both indicators together. With the original squares each incorrect sector costs at least \(J\). In the zero sector positions \(\eta_i\) determine all triangle labels uniquely. A configuration is legal if no triangle has two owners. Each clock can always retreat. On a legal configuration let \(\mathcal U\) apply, for each cell, the ordered product of physical \(V\)'s from the root to the indicated position, with later matrices on the left. Only fully reserved cells act on data. Their simultaneous actions commute, including on shared exterior controls. This position-controlled unitary extends with bounded depth by coloring the finite overlap graph. For definiteness, use the identity for a cell with incorrect number or any of its own three mismatches. The tests defining this extension are diagonal, of bounded support and unchanged by all clock moves.

In this sector \(\mathcal U^\dagger H\mathcal U/J=K+\sum_iY_i\). The scalar tree \(K\) uses (1) with \(V=1\). Each \(Y_i\) is the sum of position indicators times the corresponding pulled-back failures. Put \(w_s=\prod_{e\in 0\to s}r_e\), i.e. \(1,1/3,1/9,1/27\) for the first four positions, \(1/81\) thereafter. Then
\[
 |\Omega\rangle=Z^{-1/2}\sum_{\eta\ {\rm legal}}\prod_i w_{\eta_i}\,
 |\eta,\mathrm{owners}(\eta)\rangle,\qquad
 Z=\sum_{\eta\ {\rm legal}}\prod_i w_{\eta_i}^2 .
\]
Retreat to the common root and (1) show this is the unique scalar vacuum. Every test location is available with neighbors at root. Positivity and (5) give the entire zero space
\[
 \boxed{\quad\mathcal U\bigl(|\Omega\rangle\otimes
 |0\ldots0\rangle_{\rm spares}\otimes\mathcal G_{\rm LW}(\mathrm{Fib})\bigr).\quad}
\]
The vector factors are reordered by the obvious site identification. The torus rank four follows from the fixed point discussed in §5.

## 4. Uniform gap theorem, two proofs

Work in units of \(J\). The hypotheses are the geometry above, positive squares with unit coefficients, the indicated tree and readouts, and the inequalities \(E\le a\sum S_i,\ \ker E\subseteq\ker S_i\) with commuting reference failures of unit gap on their complement. The two proofs also work with the modifications specified below for A43 and [A21](FLAGSHIP_A21.md). Write \(M\) for the number of positions per cell, \(L\) for a bound on the sum of local failure norms and on the norm of \(Y_i\), \(m=7\) for the largest closed neighborhood, and
\[
 \rho=\sum_{s\ne0}w_s^2=\frac1{9}+\frac1{81}+\frac1{729}+\frac{M-4}{6561},
 \quad p=\frac{1}{6561(1+\rho)^7}.
\]
Here \(M=63,\ L=10,\ a=7,\ \rho=878/6561\). The A21 extension allows a return from a path endpoint to its anchor with unitary holonomy \(U\), the same weight at the two ends, and otherwise includes just the tree in \(K\). Such a return contributes \((1-U)^\dagger(1-U)\) to \(S_i\) and an edge with that holonomy to \(Y_i\). Count four units of \(L\) per return. The unit lower bound in incorrect sectors uses the original squares. For A47 use \(1/M^2\) on one-particle incidence defects, and for A48 use the additional number bounds of §7.

**Theorem.** With these hypotheses and constants the spectrum above the full kernel is bounded below by both of the following quantities whenever their respective positivity conditions hold:
\[
 \begin{aligned}
 g_1&=\min\{\gamma/2,\,p\gamma/(6Lm\max\{16,a\})\},
 &\gamma&=(1-6\rho)/M^2>0,\\
 g_2&=\min\{(1-\delta)/(2M^2),\,1/(2maC)\},
 & C&=4L(18M+1)/p,\qquad
 \delta=\rho+2\sum_{k\in\{1,2,4\}}\sum_{s\ge k}w_s^2<1 .
 \end{aligned}\tag{6}
\]
For A23, \(\delta=3050/6561\), \(g_1\ge1/2\,138\,964\,463\,195\) and \(g_2\ge1/70\,317\,530\,943\), where the grouped digits in each denominator form one integer. [Rational arithmetic](results/r3_bound.json) gives the unrounded fractions. A sharper certified bound appears in §7 for a reweighted design.

**Proof I, conditional variance.** Set \(\psi_\eta=\Omega_\eta f_\eta\), allowing data-vector values. A tree edge in the form has weight \(\pi_{\rm child}=\Omega_{\rm child}^2\) multiplying the squared difference of the two \(f\)'s. With other clocks fixed, the allowed locations form an ancestral subtree. The conditional variance is bounded by the mean squared difference from the root, then by \(M^2\) times the conditional tree energy. Each path uses at most \(M\) edges and each edge has at most \(M\) descendants of no greater mass.

Resample each cell at rate one from its conditional law. Couple two copies at common clocks by maximal coupling. If neighbors agree there is no new discrepancy. Otherwise the two laws have common mass at least \(1/(1+\rho)\) at root. The derivative of the expected number of mismatches is at most \(-(1-6\rho)\) times that expectation. Applying this to pairs on which a nonconstant eigenfunction differs, and letting time grow, bounds the resampler gap below by \(1-6\rho\). Its form is the sum of the conditional variances. Hence \(K\) and every conditional block of it have gap at least \(\gamma\). This also proves uniqueness on the block, since retreats are always possible with fixed exterior.

Freeze the exterior of cell \(i\) and its conflicting neighbors. Let \(\Pi\) project onto this conditional block vacuum times all data. Each required location with all those neighbors at root has conditional probability at least \(p\), since the block partition sum is at most \((1+\rho)^7\). Both endpoints of a return are then available and equally weighted. Thus \(\Pi Y_i\Pi\ge p\Pi S_i\). Splitting a vector into its two \(\Pi\) components and bounding \(\|Y_i^{1/2}\Pi\psi\|^2\) by twice each of the two contributions gives
\[
 \langle S_i\rangle\le (2/p)\langle Y_i\rangle+
 (2L/p+L)\|(1-\Pi)\psi\|^2 .
\]
Consequently \(p\gamma S_i/(3L)\le K_{\mathrm{block}}+Y_i\). Every kinetic edge is counted at most \(m\) times in the sum. Use half of \(H/J\) for this estimate and half for \(K/2\). The reference \(K,E\) act on separate factors with a common kernel. This proves \(g_1\), retaining 16 as a common denominator with [CLOCK.md §4](CLOCK.md).

**Proof II, direct jumps and paths.** This proof uses no heat bath, eigenfunction decay or conditional vacuum estimate.

1. Replace every nonroot location \(x\) by a choice of activity \(z_x=w_x^2\), incompatible with every other choice at the same cell and with any choice holding a common triangle. The allowed configurations are independent sets \(S\). The closed neighborhood of \(x\) has total activity at most \(\delta\). Indeed count its own cell, then the two other roles in each of its three triangles. Each role appears twice in that upper bound. For the comparison operator \(D_*\), let \(d_x\) jump directly from no choice to choice \(x\), using (1) with \(\sqrt{z_x}\) and identity on the data, only when allowed. Sum over all choices.
2. Each \(d_x^2=(1+z_x)d_x\). Compatible jumps commute, since availability for one is unchanged by the other. For incompatible \(x,y\), only common lower endpoints contribute to the anticommutator. At each such \(S\) write \(e_x=\psi_{S+x}-\sqrt{z_x}\psi_S\). The cross term \(2\sqrt{z_xz_y}\operatorname{Re}\langle e_x,e_y\rangle\) is at least \(-z_y\|e_x\|^2-z_x\|e_y\|^2\). Summing gives \(D_*^2\ge(1-\delta)D_*\). Its unique scalar zero is \(\Omega\). Each direct jump can be telescoped on the tree, with at most \(M\) differences, coefficients at most one because all ratios are at most one, and at most \(M\) destinations charging each edge. Thus \(K\ge D_*/M^2\). This proof also holds on every induced restriction by fixed outside owners.
3. Use the same block of at most seven clocks, fixing outside positions. In the variables \(f\) of Proof I every allowed block configuration has product mass, normalized conditionally. To reach a specified test from any starting configuration, retreat all block clocks to root in fixed order and advance the center to the test. The path has at most \(8M\) edges. Every tree edge on any such path has conditional conductance at least \(p\) **when it is used with other clocks at root**. During retreat other clocks can still be excited. For these edges use the following congestion bound instead. For a given directed retreat edge, the as-yet untouched positions are fixed by the edge. The sum of initial masses using it divided by its conductance is at most \(M(1+\rho)^6\), since the started clock has at most \(M\) descendants of no greater weight and already cleared cells contribute at most their unrestricted partition sums. This is at most \(1/p\) for these trees. For the final advance and terminal test the ratio is at most \(1/p\) directly.
4. For a projector failure \(Q\), telescope \(Qf\) to the test value and use Cauchy–Schwarz. For a loop, telescope \((1-U)f\) by two such paths to its endpoints and the return difference between them. The total length including readout is at most \(16M+1\). Each term in the resulting sum is a squared difference on a tree edge, a test, or the return. An edge is used at most four times between the two paths, counting retreat and advance separately. The preceding congestion estimates, averaging over starts, give \(S_i\le C(K_{\mathrm{block}}+Y_i)\), with slack in \(C\). For ordinary tests one path is enough. Summing and reserving half the energy for the scalar clock proves \(g_2\). The arguments are valid on any subset of active centers whose immediate neighbors can be cleared. They make no simultaneous diagonalization assumption about \(S_i\). \(\square\)

## 5. Identification of the phase and category

Keep the squares, let \(K_{\rm full}\) consist of the scalar copies of all tree edges on the original tensor product, and add the **unconditional** \(E\). This auxiliary Hamiltonian has exactly the conjugated ground space in §3. Its gap is at least the smaller of one and the scalar clock bound. Indeed wrong sectors cost at least one with these squares, and in the good sector the factors separate. The straight segment from the conjugated microscopic Hamiltonian to this auxiliary Hamiltonian stays gapped by comparison with the common ground-space complement. No global sector projector occurs in either endpoint. Continuously multiply every scalar ratio by \(\lambda\in[0,1]\), decreasing to zero. The direct-jump proof remains uniform because all descendant weights and closed activities decrease. At zero each occupied nonroot position has its incoming edge and costs at least one in a legal configuration. The clocks and triangles have a unique product vacuum. The commuting reference can be replaced by the usual sum of spare, vertex and guarded flux failures by the same common-kernel interpolation. A bounded-depth unitary can likewise be joined to identity locally. These are uniformly gapped bounded-range paths, allowed to contain higher-body interactions. This argument uses the ordinary equivalence of phases under such paths with decoupled trivial sites. It identifies the intrinsic order without postulating that every microscopic excitation is a fixed-point syndrome.

The unitary input has \(\tau^2=1+\tau\), self-dual \(\tau\) and positive dimension \(d\). Its associator is exactly §2–3. The Levin–Wen bulk has the center of this fusion category, by the half-braiding construction of [Kitaev–Kong](https://arxiv.org/abs/1104.5047), §§3 and 5, and the string-net fixed point. For a separate algebraic check see [Jones–Naaijkens–Penneys–Wallick](https://arxiv.org/abs/2307.12552), Corollary D on boundary DHR bimodules. The latter statement concerns the boundary net. The spherical unitary structure here is the usual positive one, with trivial self-duality sign. Choose
\[
 R^{\tau\tau}_{1}=e^{-4\pi i/5},\qquad R^{\tau\tau}_{\tau}=e^{3\pi i/5}.
\]
The nontrivial simple is not transparent by its squared exchange eigenvalues. Hence the two central embeddings with opposite braidings give a braided equivalence by Müger Thm. 7.10, as recalled in [DMNO](https://arxiv.org/abs/1009.2117), Eq. (11),
\[
 Z(\mathrm{Fib})\simeq \mathrm{Fib}\boxtimes\mathrm{Fib}^{\rm rev}.
\]
This supplies four simples \(00,10,01,11\) of dimensions \(1,d,d,d^2\), global dimension \(D^2=5d^2\notin\mathbb Z\), **L2**. The surface state space has one torus basis vector per simple. Fusion and associators are componentwise, with inverse exchange on the second factor. This is a category-level identification. The [input](results/Fib.json) and [doubled data](results/ZFib.json) have exact PROVED pentagon, invertibility, duality bubble and both hexagon checks from the frozen scalar verifier [log](results/r3_r2_category.log). The doubled file includes 25 nonzero fusion coefficients, 161 displayed associator entries and 18 exchange entries. The code check alone would not identify a Hamiltonian. Equations (3)–(5) and the gapped path make the connection.

## 6. Removing the vertex branch. A41 and A43

Use \(q=19\), locations \(0,\ldots,56\). Keep all three reservations and all six anchor tests, remove the vertex branch, use every transfer \(3j-1\to 3j\) for \(2\le j\le18\), and put the first flux gate on \(4\to5\). Continue in increasing order of the same-site steps. The sole deletion within the four flip lists is **step 7 of the fourth list**. Its target is now the spare of edge 4. In the final four transitions keep the first three unchanged and use the following simpler involution in the last one:
\[
 B'=\begin{pmatrix}
 0&0&1&0\\
 0&-t&0&t^2\\
 1&0&0&0\\
 0&t^2&0&t
 \end{pmatrix}.
\]
At 56 test the logical bits of \(b_3,b_4\) zero and \(h\) in \(v_0/\sqrt D\). This specifies the entire variant, including the frame recursion of (2). \(B'\) exchanges \(v_0,v_1\). It replaces a dense Householder matrix by one swap and a two-channel reflection. The deleted xor into the spare of edge 4 commutes in the logical circuit with every remaining gate and the revised terminal tests. Its control is the frozen label of \(b_2\). It can therefore be omitted also on dirty words. The initial anchor still checks this spare. The pulled-back terminal test preserves cleanliness and on clean data is the same \(R_i\). This uses **35** data steps, three reservations and 18 transfers, hence 57 positions, 19 clocks, three data sites and one triangle.

Here is the independent reason that the missing vertex branch is safe. Denote the nine-failure sum by \(S_i\), set \(T_i=K_i^0R_i\), so \(1-T_i\le S_i\le9(1-P_i)\). Every odd vertex is the vertex 5 of one face. Thus the total of their violations is at most \(\sum S_i\). For each fixed exterior word the logical range of \(T_i\) has an explicit \(64\times8\) spanning matrix \(V\). For each three-bit prefix append \(b_3=a_5\) and the vector \(v_{a_5}\) on \(b_4,h\), then apply the inverse four recouplings using their full extension. For forbidden inputs the extension flips when \(a+c\ne2,\ b+z=1\), acts by \(F\) on four ones and is identity otherwise.

The following is a finite row-span certificate. An illegal pattern is written as \((a_j,b_j,b_{j-1})\). Rows in a supplied forbidden set \(B\) are required zero. A row in the span of those rows must then vanish. The table gives **all** remaining possible illegal patterns, union over exterior words, by exact elimination.

| Supplied forbidden rows | Vertex 0 | Vertex 2 | Vertex 4 |
|---|---|---|---|
| Any illegal odd vertex | 001 | 001,010,100 | 001,010,100 |
| Same, plus the two excluded patterns at 0 from every translate | 001 | none | 100 |

Moving the same even vertex from position \(j\) to \(j+2\) in another face rotates the tuple left by one. This gives the second set \(B\) using each even position of the current face, without assuming any additional rule. Position 2 covers all even vertices once. [Exact elimination](scripts/r3_eliminate.py) uses the first nonzero column of each reduced row in lexicographic input order, retaining the linear combinations of independent forbidden rows. In \(\mathbb Q[t]/(t^4+t^2-1)\) every implied row in both passes has coefficient sum at most 6 when each scalar costs the 1-norm of its four rational coefficients. This also bounds its complex absolute coefficient sum because \(0<t<1\). The irreducible quartic follows from \(t^2=1/d\) of norm \(-1\) in the quadratic field. [Log](results/r3_eliminate.log) includes the pivot rank distributions. A third redundant pass tests closure. A42 shows why the equality test on \(b_3\) was retained.

For a diagonal projector \(A\) onto the excluded row patterns of one pass and \(B\) the diagonal projector onto that pass's supplied rows, one obtains
\(\|AT_i\psi\|\le 8\cdot 6\|BT_i\psi\|\)
by summing at most 64 output rows per exterior block, also with vector coefficients. Splitting off \(1-T_i\) twice gives
\[
 A\le b_*[(1-T_i)+B],\qquad b_*=2+4\cdot64\cdot6^2.
\]
This includes arbitrary spare words. Summing pass 1 costs at most \(c_1\sum S_i\) for the exclusions at position 0, \(c_1=4b_*\). Each supplied vertex occurs at most three times. Thus pass 2 costs at most \(c_2\sum S_i\) for the full violation at position 2, \(c_2=b_*(4+3c_1)\). Using (4) yields
\[
 E\le (4+3c_2)\sum_i S_i=3\,059\,085\,484\sum_i S_i .
\]
Consequently §§3–5 apply with \(a=3\,059\,085\,484,\ M=57,\ L=9\). The route proof gives a conservative **full gap at least \(J/24\,884\,063\,236\,966\,712\,164\)**. The very small bound reflects repeated worst-case inequalities. Equality of the single-face unguarded test with the string-net projector is still false.

## 7. Physical choices and stronger bounds

### A44. Rational clock phases

Multiply the occupied clock state at each position by \(((1+i)/\sqrt2)^{n_s}\), where \(n_s\) counts controlled gates on its path. This product of diagonal on-site unitaries gives the same spectrum. It replaces \(V\) in (2) by
\[
 \frac{1+i}{2}(W_c A W_c^\dagger+iW_k B W_k^\dagger).
\]
In conjugations by the target frame use \((I+iB)O(I-iB)/2\), so the square roots of two disappear from every coefficient. The equal magnitudes and the quadrature are needed for this implementation of a full controlled involution. For example an additive unitary of the form \(a A+i b B\), real \(a,b\), needs \(a^2+b^2=1\), and its two conditional branches have traceless relative action on a two-level \(B\) block only if \(a^2=b^2\). Neither this normalization nor a chosen clock phase is a Fibonacci symmetry.

In this gauge only 18 of the 78 hopping matrices plus 10 readout matrices of A23, counted together, require anything outside \(\mathbb Q(i)\). For A43 that count is 17 out of 79. These count occurrences in the contact list, including the spread of \(F\) into later frames. The count is basis dependent. The only nonrational input parameter can be taken to be \(t\). All interactions are finite-range static matrices. The kinetic groups each have norm at most \(2J\). The flux readout has an intrinsic suppression since a location beyond the anchor has unnormalized mass \(1/6561\). A46 raises that mass ninefold.

### A45–A46. Stronger estimates and one less attenuated transition

In the first pass of §6 let \(A\) select the two excluded patterns at 0, and in the second pass all three at 2. For each pass let \(B\) be the supplied forbidden rows. Put \(A'=A(1-B)\). [The exact certificate](scripts/r3_sharp.py) verifies
\[
 V^\dagger(kB-A')V\ge0
 \quad\text{for all 64 exterior words with}\quad k=1,\ 3
\]
respectively. These are eight-column congruence tests. At a positive pivot eliminate its row and column by congruence. At a zero pivot require a zero remaining row. Signs of nonzero field elements are enclosed with rational endpoints isolating the positive quartic root. No eigenvalues are used.

On \(\mathrm{ran}(T_i)\), \(A'\) factors through \(B\) by a map \(C\) of norm at most \(\sqrt k\), extended by zero off the image. Thus \(A'\psi=CB\psi+(A'-CB)(1-T_i)\psi\). Orthogonality of the input ranges of \(A',B\) gives \(\|A'-CB\|\le\sqrt{1+k}\). Cauchy–Schwarz bounds \(A'\) by \((1+2k)(B+1-T_i)\). Restoring the overlap with \(B\) costs at most one more in the factor. We may take \(c_1=16,\ c_2=416,\ a=1252\).

For either cell in the gap proof use the failure of the **product** of the commuting tests at each single location, keeping the actual Hamiltonian unchanged. Each such failure is dominated by the sum there. All the lower comparisons still hold because they use joint success at the anchor, terminal and, if present, vertex. There are \(n=3,2\) tested locations respectively. In the block route split the difference at the all-root value, using twice each square. Retreat costs at most
\(R=7M^2(1+\rho)^6\)
by the congestion proof. Advance including the terminal failure costs at most
\(A=(M+1)(1+\rho)^7/z\)
where \(z\) is the smallest squared weight. Only the center's own kinetic terms are used for advance. On summing over centers, only retreat is charged to seven blocks. Thus with \(C'=2n(7R+A)\) we have \(E\le a C' H/J\) in the conjugated good sector. The gap is at least
\[
 J\min\{(1-\delta)/(2M^2),1/(2aC')\}.
\]
For A46 change just the fourth stem ratio, on \(3\to4\), to **one**. At all intermediate ratios between \(1/3\) and 1 the direct-jump proof remains valid. The heat-bath estimate with \(6\rho\) need not remain positive. Use \(\delta\) for these rows.

| Cell | \(z\) | \(\delta\) | Certified lower bound in units \(J\) |
|---|---:|---:|---:|
| A23, 25 | \(1/6561\) | \(3050/6561\) | \(1/119672694\) |
| A23 with A46 | \(1/729\) | \(706/729\) | \(1/64724066\) |
| A43, 23 | \(1/6561\) | \(3008/6561\) | \(1/12500940987\) |
| **A43 with A46** | \(1/729\) | \(664/729\) | **\(1/6198584664\)** |

See [exact fractions](results/r3_sharp.json). No lower bound here is a prediction of the actual gap.

There is also a rigorous **upper bound** on the energy scale. In the conjugated frame take the normalized scalar vacuum times a ground datum with one spare flipped. This is orthogonal to the ground space. The kinetic energy vanishes. Only the two users of this edge as a boundary can respond, since exterior spares are ignored. In each such face one anchor failure, at most three terminal failures and, in A23 only, one vertex failure can contribute. Each relevant position has probability at most \(z\) by conditioning on the other clocks, since the root always has weight one. The variational principle gives \(\mathrm{gap}\le 10Jz\) for A23 and \(\mathrm{gap}\le 8Jz\) without the vertex branch. This bounds the full gap. The lightest anyon mass remains unknown.

### A47–A48. Reducing the number of density couplings

Two optional changes leave the one-particle, matched Hamiltonian **exactly unchanged**. Keep either stem choice. Let \([s]\) denote a single occupied-level projector.

* **A47.** Replace all ownership squares by
\[
 \sum_{\ell=1}^3\big(o_\ell[0]+(1-o_\ell)[l_\ell]\big).
\]
This requires only four distinct clock–triangle site pairs per cell, including the three already used for reservations. The signed differences remain conserved. At \(N=1\), if a clock has any missing ownership past its threshold, take the deepest missing one. The particle can retreat to its after-state, since every later crossed threshold is matched. There it pays one. If there are only extra owners it can retreat to root, where it pays at least one. These arguments keep exterior clocks fixed. On any such retreat path one can solve (1) from ancestor to child as a unitary transport of norm at most one plus its error. Squaring the sum of at most \(M\) terms and summing over initial locations costs at most \(M^2\), since at fixed signed differences, exterior positions and exterior ownership indicators the local triangle labels are determined by a possible initial position. This gives gap \(J/M^2\) on a mismatched one-particle cell without any hypothesis about the data state. Other cells' terms are positive. With the original number square bad number still costs one.
* **A48.** For the 19-site clock, use A47 and partition the clock sites, in order, into contiguous blocks of sizes \(1,1,3,3,3,3,3,2\). Mark the central site of each odd block and the right site of the last block. Let \(\mathcal D\) consist of all pairs in a common block and all pairs of marks in different blocks. Replace the number square by
\[
 \frac{1-N}{48}+\sum_{\{j,k\}\in\mathcal D} n_j n_k.
\]
There are \(16+28=44\) clock density pairs, down from the 171 of the number clique. The chemical coefficient \(1/48\) is a cost of this version. Positivity here groups the chemical term with the cell's kinetic and density terms. There is still a sum of positive groups with a common zero.

Here is the proof for all particle numbers in A48. For \(N\ge2\) discard the kinetic edges between blocks and the stem reservations. The resulting problem conserves the count in each block. For \(r\ge2\) in a block the internal pairs cost \(\binom r2\ge r/2\). For exactly one in a nonsingleton block the path is a uniform walk of length 6 or 9 positions, including the transfers. Replacing the data-vector amplitudes by their norms decreases every edge cost by the reverse triangle inequality, even if path labels do not commute. A singleton is a fixed marked position. Two singly occupied blocks therefore pay at least \(1/20\) from their two path forms and the simultaneous-mark penalty. To verify this last number let \(D_{ab}\) be the unweighted graph Laplacian on the Cartesian product of the two position paths plus potential one when both positions are on the marked sites. For each pair of sizes \(a,b\in\{1,2,3\}\), [positive rational vectors](results/r3_charge.json) solve \((D_{ab}-1/q)x=\mathbf1\) with \(q\le20\). For any vector \(y\), subtracting the diagonal potential \((D_{ab}x)_s/x_s\) leaves the nonnegative form \(\sum_{s\sim r}x_s x_r|y_s/x_s-y_r/x_r|^2\), edges counted once. This proves the claim by arithmetic.

For \(k\ge2\) singly occupied blocks, sum the two-block lower bounds and divide by \(k-1\), paying each kinetic term once and each marked pair at most once. The cost is at least \(k/40\). For \(k=1\) drop that block. Together with the multiple-occupation costs, this gives at least \((N-1)/40\) before the chemical term. Hence all \(N\ge2\) cost at least \(1/240\), and \(N=0\) costs \(1/48\). For \(N=1\), A47 applies unchanged. The certified gap in the table is smaller than each of these bounds. The same-kernel convex path restores the original squares. No new degrees of freedom or perturbation theory are involved.

### A49–A52. Which coefficients matter

**For the exact model.** Multiplying any positive group by a strength in a fixed interval \([c,C]\) with \(c>0\) preserves the kernel and multiplies the gap bound by at least \(c\). This includes independent readout energies and independent transition energies, with the relative diagonal and off-diagonal coefficients *within* each group retained. Changing the positive stem ratios in the region of the jump bound changes the ancillary amplitudes. Scalar phases on tree edges are on-site gauge choices. For a loop the net phase matters.

**What symmetry requires.** Particle number, the three incidence differences and lattice translations alone impose no golden ratio. One can continuously change the angle of the controlled reflection in every cell while preserving these symmetries. If instead one demands covariance of the logical fusion channels under changes of fusion tree, with trivial allowed scalars, a real symmetric reflection \(F(u,v)=\left(\begin{smallmatrix}u&v\\v&-u\end{smallmatrix}\right)\) and \(u,v>0\), there is no angle left to choose. One four-\(\tau\) pentagon entry with total \(\tau\) and path indices \((0,1,1,0)\) gives \(u=v^2\). Orthogonality gives \(u^2+v^2=1\). Thus \(u=t^2,v=t\). The positive vacuum character of the loop obeys \(d^2=d+1\), and the digon vectors follow. The rank-one fusion projectors for the first and second adjacent pair sandwich with factor \(u^2\) in the two-channel sector. This is a constraint of coherent recoupling on the *encoded* sector. Neither the particular off-code extension nor either full four-level reflection is selected by the pentagon. The clock Hamiltonian has no demonstrated microscopic line symmetry enforcing these entries. [The polynomial test](results/r3_symmetry.log) gives every residual for those four inputs and that total channel in this ansatz.

**Exact obstruction in this encoding.** Even allowing the ground energy to vary, no Hermitian matrix over \(\mathbb Q(i)\) can have precisely this ground space in the displayed product basis, or even have the ordinary clean string-net vacuum space as the image of its ground space under the coordinate projection to all roots and clean spares. Indeed the characteristic polynomial has rational real coefficients and all its roots are real. Its splitting field is totally real. The orthogonal ground projector is a polynomial in the matrix with coefficients in this field, by interpolation on the distinct roots. Real and imaginary parts of the projected columns therefore lie in a totally real field.

On two adjacent hexagons take zero exterior. Starting with the empty word a single ring has relative amplitude \(d\) by (3). For the neighboring face the ring leaves exterior \(110000\) up to rotation. The three allowed boundary words \(011111,100000,111111\) have amplitudes in the ratio \(1:1:\sqrt d\) by the rank-one matrix in [the exact check](results/r3_symmetry.log). At least one vacuum vector has nonzero empty amplitude. For example evaluate a closed labeled net on the torus embedded as the boundary of a solid torus in three-space, in the ribbon Fibonacci category with surface framing, normalized trivalent bases and empty evaluation one. The vertex and local recoupling relations hold, and a contractible inserted loop evaluates to \(d\). Thus this functional equals its composition with every vacuum projector. Its adjoint is a vacuum vector with empty coefficient one. The same local relations fix these ratios on every vector with nonzero empty component. One projected column must have such a component, so a ratio in the real part of the coefficient field must equal \(\sqrt d\). This is impossible since its irreducible polynomial \(x^4-x^2-1\) has a nonreal pair. Irreducibility follows since \(d\) has norm \(-1\). This argument concerns the specified coordinate slice. It imposes no lower bound on the number of irrational couplings in an arbitrary encoding of the phase.

**Rational models in the phase.** After A44 set
\[
 u=(1-q^2)/(1+q^2),\quad v=2q/(1+q^2),\quad
 d_q=1/u,\qquad q_*=t/(1+t^2)=t^3 .
\]
In the actual coefficient formulas use \(u,v\) for \(t^2,t\), \(d_q\) for \(d\), \(v/u\) for \(td\), and \(1+d_q^2\) for \(D\). Use the resulting normalized lines, frames and involutions. For instance in \(B'\) the two-level block is \(\left(\begin{smallmatrix}-v&u\\u&v\end{smallmatrix}\right)\). These matrices remain unitary where required and the digon vectors have equal norm. For rational \(q\) all physical entries are Gaussian rational. One explicit sequence is \(q_n=2^{-n}\lfloor 2^n q_*\rfloor\), using \(q_*^4+4q_*^2=1\) to compute it by integer comparisons. No particular small denominator is certified. By the [stability proof](WALK_STABILITY.md), for all sufficiently large **fixed** \(n\) the family has an isolated four-state band of vanishing width separated by a uniform gap, in the same phase. This is an open-neighborhood result. It does not assert exact frustration freeness for the rational points. The result also covers small independent bounded-range perturbations of the physical contacts. A useful numerical tolerance and a simple native symmetry remain open.

### A54. Fewer irrational contacts at an exact point

Start with A43. Immediately after step 5 of flips \(j=0,3\), insert one extra same-site clock step each, acting on the target \(b_j\) only. Let \(W\) be its frame **just before** step 5 and \(F_4=F\oplus I_2\). The added physical label in the original phase convention is
\[
 V_{\rm reset}=W(I-iF_4)W^\dagger/\sqrt2.
\]
Use \(W\) again for that target thereafter. This cancels only the rotation appended by (2), leaving the logical controlled operation and the control frame intact. Renumber all same-site steps in order, starting at \(4\to5\) and using both steps on each subsequent clock site, with consecutive intersite transfers. Two extra steps give 20 clocks, terminal 59 and **24 total sites**. Alternatively insert all four resets, giving 21 clocks, terminal 62 and **25 total sites**. Include each reset when accumulating the phase in A44. All earlier bounds apply with the new \(M\), the same two tested locations and \(a=1252\). At the A46 ratios the 24- and 25-site variants have gaps at least \(J/6930616014\) and \(J/7717574344\), respectively.

In the full reset case each flip needs just its \(F\) transition and reset as irrational matrices. The last conditional digon reflection and the final line account for the other two. These counts are for the displayed basis after phase removal. A rational parameter in the stability interval removes all these incidences at the cost of the exact fixed-point statement.

## 8. Rebuilding and checking the Hamiltonians

The following are per primitive cell. A density pair can receive several contributions. The readout column counts summands before grouping. The last column counts non-Gaussian-rational hopping and readout matrix occurrences after A44.

| Version | Data | Triangle | Clock sites | Positions | Data steps | Readouts | Irrational |
|---|---:|---:|---:|---:|---:|---:|---:|
| [A23](results/r3_a23_terms.json) | 3 | 1 | 21 | 63 | 39 | 10 | 18 |
| [A43](results/r3_a43_terms.json) | 3 | 1 | 19 | 57 | 35 | 9 | 17 |
| [A54, two resets](results/r3_a54_24_terms.json) | 3 | 1 | 20 | 60 | 37 | 9 | 13 |
| [A54, four resets](results/r3_a54_25_terms.json) | 3 | 1 | 21 | 63 | 39 | 9 | 10 |

The base files use the original phase and ratios and retain the incidence squares. Supports are local indices of one translated cell. Each entry has the following meaning.

* **scalar, density** give the signed coefficient and the tensor product of indicators of the listed level sets. Clock sites are c0, c1, … with vacancy coded by \(-1\), and t1, t2, t3 are the cell's distinct incident triangles with owner indices \(1,2,3\) respectively.
* **reservation, transfer, return** give the source and destination joint words and the ratio in (1). Use \(V=1\).
* **ends** adds two diagonal occupied-level projectors. Each **hop** adds \(-|v\rangle\langle u|\otimes D/\sqrt2\) and its adjoint. For A44 replace \(1/\sqrt2\) by \((1+i)/2\) before taking the adjoint. The numerator is called \(D\) only in this file convention. A **test** adds the level projector times its failure matrix.
* A sparse matrix key is row,column starting at 0. Its value is two lists, for real and imaginary parts, each a polynomial in \(t\) in ascending powers with exact rational strings. Missing entries and empty lists mean zero. The extra A21 **single** and **character** entries each specify the entire (1) with ratio one, using the permutation of level images or diagonal powers of \(\omega\).

For the explicit A44+A46+A47 choices see [23 sites](results/r3_fib23.json), [24 sites](results/r3_fib24.json) and [25 sites](results/r3_fib25.json). The [sparse 23-site version](results/r3_fib23_sparse.json) also uses A48. In these files **forward** already includes the minus sign and all phase and magnitude factors. Add its adjoint. Density coefficients may be fraction strings. The site-pair counts including transfers and data couplings are 238 for the 23-site number clique and 117 for the sparse variant, of which 50 clock pairs include the 44 density pairs. [The export test](scripts/r3_variants.py) also checks all incidence mismatches of one particle and their retreat endpoints.

From this directory run the following serial jobs. The script sources the supplied environment, invokes the pinned interpreter with bytecode disabled and records per-process status, elapsed time and memory.

```sh
zsh scripts/r3_run.zsh r3_a23 r3_eliminate r3_bound r3_sharp r3_charge r3_symmetry
zsh scripts/r3_run.zsh r3_a21 r3_variants r2_category pentagon r3_audit
```

[The independent checker](scripts/r3_a23.py) and [its bond routines](scripts/r3_terms.py) read no old gate lists or construction scripts. They expand the squares, verify the transition supports, increments and normalized matrix identities, and recover the logical gates from the two **physical** matrices and the two frame changes. Scalar square roots of two are kept as normalization factors. They test the routed flip with all 256 input bit and spare assignments. A separate reverse calculation starts with the terminal range and propagates its eight columns per exterior through these recovered gates. Their outer products give the complete clean-space pullback, including the bad words. On all 4,096 inputs this agrees after guarding with the separately evaluated product (3), with 322 admissible inputs and 1,836 nonzero entries. Both orders of guarding, scaled idempotence and the surviving vertex-5 rule are checked. Reset versions are compared gate by gate. See [the log](results/r3_a23.log). [The row proof](scripts/r3_eliminate.py) is a separate exact computation from the logical description. The exploratory modular reduction in [r3_guard](scripts/r3_guard.py) is unnecessary for any conclusion.

* [Original and independent gap constants](scripts/r3_bound.py), [sharper certificate](scripts/r3_sharp.py) and [number-sector proof](scripts/r3_charge.py) use exact fractions or polynomial quotient fields.
* [The symmetry check](scripts/r3_symmetry.py) computes the pentagon polynomials, the two-face ratios and the rational chart. Its dyadics are arithmetic examples only.
* [The verifier replay](scripts/r2_category.py) uses the frozen scalar-category interface on both full braided inputs. The tetrahedral table is independently checked by [pentagon.py](scripts/pentagon.py). No diagonalization, stochastic sampling or empirical energy estimate enters any test.

In this sandbox Darwin's timer prints elapsed time and exits with a permission error on the kernel clock-rate query. The wrapper runs `/usr/bin/time -l` around the interpreter with a separate child exit record. [Timing files](results/r3_a23.time) include process resource usage from getrusage and monotonic wall time. The timer status and interpreter exit are distinguished in [the replay table](results/r3_replay.tsv). There is an 840-second alarm.

**Round 4 offline checks.** From this directory, with the supplied earlier exports and literature cache in place, use the following commands independently.

* To audit the saved results without rebuilding the models, run `zsh scripts/r4_run.zsh r4_audit`. This checks the files and logs, independently sums edge cuts for the lower bounds, verifies the blocking polynomials at all prefix counts and checks the resource records.
* To decode the strict 98-site coefficients again and then audit them, run `zsh scripts/r4_run.zsh r4_decode r4_audit`. This reads the file as written.
* To regenerate all Round 4 mathematical certificates, run `zsh scripts/r4_run.zsh`. This executes one job at a time in dependency order, ending with the same audit. It refreshes the Round 4 exports and uses the archived literature results without making network requests.

The [offline audit](scripts/r4_audit.py) also checks the two A59 files directly against the original A43 matrices. It multiplies each stored signed forward coefficient by \(-1+\mathrm i\) to recover its §8 numerator \(D\), comparing rational coefficients separately. This tests all 70 contacts and the nine readouts without using either intermediate 23-site file. See [the replay table](results/r4_replay.tsv), [the independent decoder for A74](scripts/r4_decode.py) and [the audit log](results/r4_audit.log). The [separate referee review](../REF/REFEREE_A23.md) covers the original 25- and 23-site cases through §10. Its scope ends before the new encodings in §§11–16.

## 9. Comparison and scope

| Model | Microscopic resources | Where the Fibonacci projector enters |
|---|---|---|
| A23 / A43 | 25 / 23 four-level sites, body order two | Exactly through the common kernel, with a finite-coupling gap proof. No series in a weak interaction. |
| Thread B, B05 | Six qutrits per cell, bond singlets, three-site blockade and corner exchange | A sixth-order loop, with cyclic braid phases and categorical line symmetry on legal paths. |
| Thread C, C15 | Seven ququarts per cell, three-site hopping and pair sources with a mobile tail | Four strong incidences per cell on disjoint trees give a fourth-order weak process. The thread's gap audit supplies a sufficient small-coupling interval. |
| Eck–Fendley [2408.04006](https://arxiv.org/abs/2408.04006) | Constrained fusion labels with a vertical \(\tau\) background, three labels in a strong term and seven in weak terms including controls | The anisotropic fourth-order Fibonacci loop \(J_x^2J_y^2/J_z^3\) and a noninvertible line symmetry. See §§III B, VI, (39)–(41), App. E. |

B05 and C15 are comparisons with their supplied model files, including the C15 gap audit, without an independent certification of their stability bounds here. They use far smaller cells and explicitly categorical interactions. Here the extra sites permit a strict two-body expansion and an exact finite-coupling ground space. All three directions require control of specific matrices at their exact categorical points. An array of multilevel superconducting circuits with cluster charging, density interactions and selective transition quadratures is a candidate platform. The number clique or the reduced network A48, many different transition matrices, and the small readout scale are significant engineering costs. No material realization, practical tolerance or minimal-cell theorem is claimed. Whether a few natural couplings suffice for the physical bar P remains open.

**Evidence level.** The exact points are nonperturbative, grouped frustration-free ground-space and full-gap results, rigorous for the phase. The unresolved interacting levels prevent full spectral R0. There is no effective order \(K\) or perturbative R1 derivation of these Hamiltonians. The perturbation theorem certifies a neighborhood of the exact point. The target is doubled, with zero net chirality. This mechanism uses fusion-path recoupling and does not refute the finite-gauging theorem in [THEOREMS.md](THEOREMS.md). It implements neither a free-particle reduction nor microscopic Temperley–Lieb bonds on the entire tensor product. The most immediate open question is a small explicit rational chart point with a usable tolerance, or a native symmetry enforcing the encoded covariance.

**Literature scope.** I checked the earlier full-text sample in [MODEL.md §§5 and 10](MODEL.md) and two additional targeted OpenAlex title samples [first log](results/r3_lit.log), [second log](results/r3_sources.log). These covered two-body walks, digon gates, penalty sparsity, spectral gaps, gauge magnets and arithmetic obstructions. One failed network query in the first sample was retried in the second. Empty or unrelated results carry no negative inference.

* A38, A39, A45 and A46 use elementary comparison, coupling and quadratic-form methods. Xia et al. [2612.12097](https://arxiv.org/abs/2612.12097), §II and Eq. (13), also relate a coherent hard-core state to heat-bath dynamics. Our direct-jump calculation is only a comparison for an interacting tree with readouts. [CLOCK.md](CLOCK.md) supplies the earlier all-index comparison with different constants and hypotheses.
* A41, A43, A44 and A54 use standard recoupling and changes of circuit basis. König–Reichardt–Vidal already give the tadpole reduction, and Bseiso et al. [2407.21761](https://arxiv.org/abs/2407.21761) treat small Fibonacci circuits. Compare the clock literature of Ocko–Yoshida [1107.2697](https://arxiv.org/abs/1107.2697) and Rudolph–Gharibian–Nagaj [2401.02368](https://arxiv.org/abs/2401.02368). The particular issue here is the two-pass row implications and physical contact counts.
* For A47–A48 the searches included single-particle penalties, domain walls and sparse one-hot encodings. Chancellor [2019](https://doi.org/10.1088/2058-9565/ab33c2) studies a different wall encoding. Here the kinetic energy itself supplies a lower bound on unmarked pairs. Only a title-level comparison with the additional encoding literature was made.
* A49–A52 use standard coherence, linear algebra and stability methods. Freedman et al. [1106.3267](https://arxiv.org/abs/1106.3267), Thm. IV.5, concern local changes of basis of a nonunitary Galois conjugate. The coordinate-slice obstruction here is an elementary different question. [The stability proof](WALK_STABILITY.md) identifies the cited results and hypotheses used. For the category and rank also see Kirillov [1106.6033](https://arxiv.org/abs/1106.6033), Lemmas 5.3–5.4 and Theorems 5.1, 6.4, and Balsam [1012.0560](https://arxiv.org/abs/1012.0560), Theorem 2.2. The closed surface string-net space is the Turaev–Viro space, identified with the Reshetikhin–Turaev space of the center. Cutting the torus gives one \(\operatorname{End}(s)\) per simple. The factorization criterion is also [DGNO](https://arxiv.org/abs/0906.0620), Proposition 3.7.

This is a targeted survey. No claim of priority is made for any of the constructions, estimates or special cases.

## 10. Improved full gap without changing any coupling (A55–A57)

All bounds in this section concern the Hamiltonians already specified. The independent derivation below replaces the loose constants for the full gap. It needs only the readout projectors, (4), the last-corner rule, and the scalar tree in §3. The older local form bounds still suffice in [the stability argument](WALK_STABILITY.md). Work in units of \(J\).

### A55. Charge each bad vertex once

For A43 and the reset versions take one data failure per face
\[
 F_i^{\rm fail}=1-K_i^0 R_i=(1-K_i^0)+K_i^0(1-R_i).
\]
The two terms are orthogonal projections by §3. Below, write \(F_i^{\rm fail}\) as \(F_i^*\) for brevity, where the star is a label. With \(P_{\rm data}=\prod P_i\) we claim
\[
                 1-P_{\rm data}\le 18\sum_i F_i^*.                    \tag{7}
\]
This is a gap inequality. An extensive version follows below. First, every boundary spare bit commutes with \(K_i^0 R_i\), since the latter has support in the all-clean sector. Exterior spares are spectators. Any dirty sector already costs at least one.

On clean words put \(Q_i^{\rm disk}=\prod_{v\in i}Q_v\). By (4), \(R_i\) splits into \(P_i\) and an orthogonal projection on the locally invalid sector. Charge a score \(s_i\) to a boundary word by summing the following entries divided by 18. A legal vertex scores zero. At a violation take the column indexed by the position of the unique 1 in \((a_j,b_j,b_{j-1})\), indexed from 0, **plus** \(\lfloor j/2\rfloor\) modulo three. Thus the same offending edge is in the same column when a vertex is viewed from the next face, since the tuple rotates left.

| Corner | 0 | 1 | 2 |
|---|---:|---:|---:|
| 0 | 6 | 6 | 0 |
| 1 | −5 | −5 | −5 |
| 2 | −4 | −4 | 1 |
| 3 | −5 | −5 | −5 |
| 4 | −1 | −1 | 0 |
| 5 | 11 | 11 | 11 |

The local inequality is
\[
            1-R_i\ \ge\ Q_i^{\rm disk}-P_i+s_i .                    \tag{8}
\]
Here is a reproducible finite certificate. On any of the 64 exterior blocks let \(V\) be the eight columns of §6 with the unnormalized digon vectors, \(V^t V=D I\), and retain only the invalid rows in \(V_b\). The score is at most one. Any row scoring one violates corner 5, hence has zero row in \(V_b\). Omit those rows. On the remaining invalid rows (8) is equivalent by a diagonal congruence and the equality of the norms of a matrix and its adjoint to
\[
       D I_8-V_b^t\operatorname{diag}((1-s_i)^{-1})V_b\ \ge\ 0 .
\]
[Exact arithmetic](scripts/r4_data.py) checks this directly and also checks the equivalent condition with **all** rows and weight \(-s_i/(1-s_i)\), omitting the same zero rows. It uses [the unguarded columns](scripts/r3_eliminate.py), [congruence pivots](scripts/r4_score.py) over the real quartic field and rational endpoints isolating the positive root. A zero pivot requires a vanishing remaining row. There are [1,221 nonzero invalid rows](results/r4_data.log). On the locally legal block (8) is equality.

Summing the three rows of either parity gives exactly one in **each** column before division. Thus the total score is the number of bad vertices divided by 18, even on words with many defects. The sum of this diagonal count and the clean guarded flux failures in (8) consists of commuting terms. Its only zero is the net vacuum, and every other simultaneous eigenvector costs at least \(1/18\). This proves (7) without iterating operator-norm losses through the two passes.

**A71. An extensive comparison with factor 54.** The identical right side of (8) works for \(F_i^*\) on the whole tensor product. On a dirty boundary the left side is one, while \(P_i=0\). If all triples pass, \(Q_i^{\rm disk}=1\) and \(s_i=0\). If any fails then \(Q_i^{\rm disk}=0\) and \(s_i\le1\). Writing \(V_{\rm bad}=\sum_v(1-Q_v)\) and \(D_{\rm loss}=\sum_i(Q_i^{\rm disk}-P_i)\), one obtains
\[
 \sum_i F_i^*\ge D_{\rm loss}+V_{\rm bad}/18,\qquad
 E\le D_{\rm loss}+3V_{\rm bad}\le54\sum_i F_i^* .
\]
The middle estimate uses the union bound on commuting vertex indicators and three incident faces per vertex. In particular \(E\le54(\sum_{i\notin B}F_i^*+|B|I)\) for any omitted set \(B\). This replaces the extensive factor 1252 in the global stability comparison. It also gives a proof of vertex recovery on the torus independent of the two-pass elimination. The latter is still useful on a local patch in §12, where a boundary-sized additive error would not suffice.

For A23 with the extra branch, include the further projector \(K_i^0(1-Q_{i0})\) in the local data sum, with its own readout. Now the constant in (7) is **one**. On clean data \(1-R_i\ge Q_i^{\rm disk}-P_i+(1-Q_{i5})\) by (4) and the corner-5 rule. Corners 0 and 5 cover the two sublattices once. This argument uses no pairwise commutation of different unguarded readouts.

### A56. Conditional variance and a free face

Use \(z_x=w_x^2\) including \(z_0=1\), \(\rho=\sum_{x\ne0}z_x\), \(t_\ell=\sum_{x\ge l_\ell}z_x\). The stem ratios here are at most one. Let
\[
 r(x,y)=\sum_{e\in[x,y]} z_{\mathrm{child}(e)}^{-1},\quad
 c=\sum_x z_x r(x,0),\quad
 \beta=\frac{2\sum_\ell t_\ell}{1+\rho},\quad
 G=\frac{c}{1-\beta},\quad B=\frac{c}{1-2\rho/(1+\rho)}.
\]
The segment \([x,y]\) is the unique tree path. Assume both denominators positive. In the variables \(\psi=\Omega f\) of §4 a location has relative mass \(z_x\) and an edge conductance \(z_{\rm child}\), divided by the same local normalization. Cauchy–Schwarz along each path to root bounds conditional variance by \(c\) times conditional tree energy. Blocked positions form a deleted suffix and only decrease this bound.

For the heat bath, changing one neighbor either does nothing or truncates the conditional distribution at the shared threshold. The lost probability is at most \(t_\ell/(1+\rho)\). Indeed if truncation matters all earlier states are available, and adding allowed later states increases the lost fraction. The column sums for disagreement growth are at most \(\beta\) since each of the other roles is seen twice over the three triangles. The coupling proof of §4 therefore gives inverse scalar gap at most \(G\). With the center and the exterior fixed, the six neighbors induce a six-cycle and each column sum is at most \(2\rho/(1+\rho)\). The inverse scalar gap for **only those six moving clocks** is at most \(B\). Fixed external owners cannot increase either bound. This also works for the square geometry of A21 whose conflict graph is triangular.

Write \(A_i\) for the clock event that no neighbor holds one of the center's three triangles, and \(\Pi_i\) for projection onto the conditional vacuum of the six neighbors times all data. For any fixed center and exterior the event has probability at least \(1/h\), where
\[
                   h=\prod_{\ell=1}^3 (1+\sum_{k\ne\ell} t_k).
\]
To see this, send each blocking neighbor to root. Each of the three pairs sharing a triangle with the center has at most one blocker. The sum of preimage weights divided by the weight after clearing is bounded by the displayed product, even if other constraints remove some choices. This gives the lower probability without setting harmless neighbors to root.

### A57. From a single path to the full gap

Use a list of data operators \(L_{i\alpha}\) per center. In (7) the two operators are the two orthogonal failures on its first line, tested at 4 and the flux tip. For A23 add the clean corner-0 operator at 8. At each tested position the pulled-back sum of actual failures dominates \(L_{i\alpha}^\dagger L_{i\alpha}\). In A21 and A53 use the two open failures and the differences \(1-U\) for each return, with the constants in [their data comparison](FLAGSHIP_A21.md). Let
\[
 1-P_{\rm data}\le a_0\sum_{i,\alpha} L_{i\alpha}^\dagger L_{i\alpha},
 \qquad \left\|\sum_\alpha L_{i\alpha}^\dagger L_{i\alpha}\right\|\le W .
\]
For a test at \(v\) define
\[
 d_v=\sum_x z_x\big[r(x,v)+1/z_v\big].
\]
On the event \(A_i\), all center positions are available. Fixing everything else, telescope the projection of \(f_x\) to the readout. Weighted Cauchy–Schwarz charges the projected kinetic energy and the readout by \(d_v\), after summing the mass of every start. Two orthogonal failure projections can thus use **the maximum** of their constants because they split the kinetic cost orthogonally. A return between equally weighted \(v,u\) uses the two paths from \(x\) and the actual return residual. Use
\[
 d_{vu}=\sum_x z_x[2r(x,v)+2r(x,u)+1/z_v].
\]
Indeed in the difference between the two transported sums an edge can occur twice. Its coefficient has norm at most the multiplicity, whose square is at most twice that multiplicity. Add constants for operators not combined orthogonally. Write \(D_0\) for the resulting sum, and \(H_i=K_i+Y_i\) for the cell group after transport in the correct sector. We have proved
\[
             \sum_\alpha\|A_i L_{i\alpha}\psi\|^2\le D_0\langle H_i\rangle .
\]

Let \(u=\langle\Omega|\psi\rangle\) be a data vector. In a conditional six-neighbor block with event probability \(p_i\),
\(\Pi_i A_i\Pi_i=p_i\Pi_i\) and
\(\|\Pi_i A_i(1-\Pi_i)\|=\sqrt{p_i(1-p_i)}\).
Insert \(A_i\) and solve for the vacuum component. For any vector \(b\), summing blocks by the triangle inequality gives
\[
  \|\Pi_i b\|\le\sqrt h\|A_i b\|+\sqrt{h-1}\|(1-\Pi_i)b\|.
\]
The full clock vacuum belongs to each conditional vacuum range. Apply this to \(b=L_{i\alpha}\psi\), then sum in the direct-sum norm over centers and readouts. Each kinetic group occurs in six rings. With \(H'=\sum_i H_i\),
\[
 \left(\sum_{i,\alpha}\|L_{i\alpha}u\|^2\right)^{1/2}
 \le \left(\sqrt{hD_0}+\sqrt{6(h-1)WB}\right)\sqrt{\langle H'\rangle}.
\]
For \(\psi\) perpendicular to the kernel, \(P_{\rm data}u=0\). The scalar gap bounds \(\|\psi\|^2-\|u\|^2\) by \(G\langle K\rangle\). Consequently a **full inverse gap** bound in units of \(J^{-1}\) is
\[
 \boxed{\quad G+a_0\left(X+Y+2\lceil\sqrt{XY}\rceil\right),\qquad
 X=h D_0,\quad Y=6(h-1)WB .\quad}                                  \tag{9}
\]
Compare also with the wrong-sector costs. In all rows below these costs are higher, including A47 and A48 where specified. No thermodynamic exchange of limits or diagonalization enters (9).

| Cell | \(a_0,W\) | Original stem, gap divided by \(J\) at least | A46, gap divided by \(J\) at least |
|---|---|---:|---:|
| A23 | 1,2 | 1/792620 | 1/256074 |
| A43 | 18,1 | 1/11550824 | **1/2971184** |
| A54 two resets | 18,1 | 1/12285354 | 1/3274767 |
| A54 four resets | 18,1 | 1/13029269 | 1/3597845 |

[Fractions](results/r4_gap.json) and [calculation](scripts/r4_gap.py). For A43+A46 the two individual constants are 3989 and 46629. Here \(c=13444/9,\ \beta=520/873,\ h=81376880/43046721\). The largest remaining losses are the full path to the distant flux test, the factor 18 on the worst invalid subspace, and adding the two norm bounds coherently. The change from §7 exceeds a factor 2,000 at **identical** couplings. Restricting (8) to the clean legal block alone removes the 18 there but does not justify removing it on the whole tensor product.

### A58. Why the compact vacuum has no termwise pair parent

This obstruction applies to this exact microscopic space. Remove the particle at one selected cell by taking a ground state slice with that clock at position 3, then replacing its state by all vacancies. Keep any triangle labels. The slice is nonzero and orthogonal to the correct number sector. The slices at 2 and 3 have identical other factors up to a scalar, since that step is a pure transfer with both earlier reservations held, the third free of this owner, and no data operation. This also holds for A59 with either charging rule. Deleting the redundant triangle labels in §11 preserves the two slices and their proportionality.

Suppose a one- or two-site operator annihilates the original state. If it touches at most one of this cell's clock sites, condition on the occupied label 2 or 3 on a clock site it misses. Exact number one already fixes every other clock site to vacancy. Applying the replacement on the conditioned site commutes with the operator, so it kills the new vector. If it touches two of the cell's clock sites, condition on an occupied third site. Such a slice exists by taking all other cells at root. The pair operator must kill the double vacancy itself. Thus **every** such annihilator kills the same extra vector. Subtract individual minimum energies to apply the result to any termwise frustration-free pair parent. This explains why one must change the history to get strict pair positivity as in [MODEL.md §8](MODEL.md). It also explains why the graph-state no-gos alone would give an incomplete answer.

## Dated changelog

* **2026-12-21, round 3.** The §7 estimates were \(J/119672694\) for A23 and \(J/64724066\) with A46, \(J/12500940987\) for A43 and \(J/6198584664\) with A46. With the reweighted stem A54 had \(J/6930616014\) and \(J/7717574344\) for two and four resets. Those bounds and earlier intermediate estimates are retained above for reproduction.
* **2026-12-21, round 4.** Equation (9) supersedes the lower bounds at unchanged couplings. A43+A46 improves to \(J/2971184\). A59 removes one site without changing this estimate. A60 uses assisted hopping and A64 uses a different encoding to obtain termwise pair positivity. [NOVELTY_A23.md](NOVELTY_A23.md) gives the literature comparison.
* **2026-12-21, round 4 after resumption.** The bounds \(J/140354649\) and \(J/280709298\) for A64 and A70 in §13 improve at identical couplings to \(J/64155915\) and \(J/127649184\) by A75. The new complex pair-projector design A74 saves twelve sites. Section 16 extends §12 to arbitrary independent positive parameters in the stated family.

## 11. Smaller cells

### A59. Remove the reservation site

Take [22 sites](results/r4_fib22.json) or [22 with sparse charging](results/r4_fib22_sparse.json). Use A43+A44+A46 and the original number square, optionally A48. Keep the transfer \(2\to3\). Omit the physical triangle, **all** owner penalties and the three old reservations. For each translate of \((0,e,f)\) and each role \(r\) define
\[
 p_r=\sum_{0\le j<l_r}[j]_r,\qquad
 D_r=2-\sum_{s\ne r}p_s,\qquad l=(1,2,4).
\]
These \(j\)'s are positions in the respective participant clocks. Group levels on the same site in a single projector. At threshold \(l_r\) let \(h_r\) be the ordinary **one-site** hop (1) with identity label, from \(l_r-1\) to \(l_r\), at the indicated stem ratio. Put one group per role per triangle
\[
      (1-D_r)h_r+3D_r(D_r-1)/2 .                                  \tag{10}
\]
The first factor reads clocks other than the moving one. If \(2-D_r=\sum_j b_j\) in one-site projectors on distinct sites, the group expands to
\[
          -h_r+\sum_j b_j h_r + 3(1-\sum_j b_j+\sum_{j<k} b_j b_k).
\]
Thus the entire model is still two-body. The coefficient 3 provides slack. All strengths are independent of system size.

**All sectors.** The integer \(D_r\le2\), even at wrong particle numbers. For \(D_r\le1\) both terms of (10) are nonnegative. At 2 the group is at least one because \(\|h_r\|\le2\). With correct numbers, \(D_r\) counts the other two holders. The group is the desired hop at 0, vanishes at 1, and costs at least one at 2. In particular it lower bounds the projector onto the other two both holding. The sum of those projectors detects every collision. The collision-free subspace reduces the full Hamiltonian, since an attempted entry into a collision has zero transition element. Its orthogonal complement at correct numbers costs at least one. Number conservation still holds. The A48 proof for bad numbers uses only internal block kinetic edges and is unchanged by (10).

On the surviving subspace deleting the redundant owner labels is an exact isometry preserving all matrix elements. The kernel formula of §3 just drops the owner ket, and (9) still gives **\(J/2971184\)**, also for the sparse version. To compare the phases, adjoin free product triangles fixed by a unit penalty on nonzero labels and compute the unique legal owners by local controlled permutations. Color the bounded overlap graph to schedule these operations in finite depth, choosing any fixed tie rule off the legal configurations. The resulting ground space agrees with the original one, so the common-kernel interpolation of §5 applies. [WALK_STABILITY.md §4](WALK_STABILITY.md) separately establishes stability to small local perturbations for A59 and A60, including the rational chart of §7.

[The expansion check](scripts/r4_lock.py) verifies all prefix counts, including illegal numbers, and 72 representatives of the single-particle thresholds. [The bond count](results/r4_lock.log) is 239 distinct pairs, or 118 with sparse charging. Thus deleting a site costs one additional distinct pair. In the files a label such as R2c1 means clock site 1 of the third cell at the indicated triangle offsets, indexed from 0. A **blocked_hop** is its signed factor times \(h_r\) on the first site times the listed projectors on the remaining sites. Add the full Hermitian group just once. All other entries use §8.

### A60. Fourteen sites with occupation-dependent hopping

[This variant](results/r4_fib14.json) uses three four-level data sites and eleven four-level clocks per translate, with **no triangle site**. It has 33 positions. Three-site contacts are required. They consist of a joint density control on a clock transition, hopping between clock sites coupled to a single data observable, and a diagonal blockade in a local product basis. These are natural operator forms for assisted tunneling and blockade. Their number and the changes of single-site basis are demanding. A native implementation is an open physical question.

Use (10) with the number square and ratios \((1/3,1/3,1/2,1)\) for the four stem edges in order. The transfer \(2\to3\) uses vacant endpoints. Test all six spares at 4 as before. There are two branches with independent frames, each starting at 4.

* **Vertex.** On \(4\to5\), controlled by \(a_0\), flip the spare of \(h\). At 5 penalize logical \(h\) plus its spare plus logical \(b_0\) equal to one as an ordinary integer. This is a single clock-conditioned two-data-site blockade conjugated by the product frame. On clean words the failure is \(1-Q_{i0}\).
* **Flux.** Use \(4\to6\), then consecutive positions to 32. Every edge is a controlled involution even at transfers. For move \(j=0,1,2,3\) use the wires of §2. At the following **destination** labels, with \(k=6+6j\), apply the indicated gates.

| Destination | Control | Action |
|---|---|---|
| \(k\) | \(b=1\) | flip spare \(v\) of \(z\) |
| \(k+1\) | \((a,c)\ne(1,1)\) | flip spare \(s\) of \(x\) |
| \(k+2\) | \(z+v=1\) | swap 2 and 3 on \(x\) |
| \(k+3\) | \(z=v=1\) | \(F\) on 0 and 1 of \(x\) |
| \(k+4\) | same as \(k+1\) | flip \(s\) |
| \(k+5\), only for \(j<3\) | same as \(k\) | flip \(v\) |

At 29–32 use the four closing gates of A43 with \(B'\). At 32 use its three tests, ignoring the spare of \(b_4\). All ratios beyond the stem are one. This is the entire program.

**Actual hoppings.** For a single control use (2) in the A44 phase gauge. For the two joint controls per move take the predicate \(P=1-[a=1][c=1]\), with spectator spares. Use
\[
 V=\frac{1+i\epsilon}{2}\left((1-2P)+i\epsilon W_x B W_x^\dagger\right),
 \quad W_x\gets W_x (I+i\epsilon B)/\sqrt2
\]
with \(B\) the spare flip and \(\epsilon=+1,-1\) in order. The control frame \(1-P+i\epsilon P\) cancels between these two steps since neither control is used in between. They have identity frames on entry. This permits exactly the required joint predicate without propagating an entangling change of basis. Each joint control is within **one** clock site. For a transfer the two entries of (1) are again \((u,\emptyset),(\emptyset,v)\). Each individual quadrature then multiplies the transfer by a single-site Hermitian involution, which is a signed density in its eigenbasis. In the export the first clock or first two clocks of **forward** and **ends** are understood in this convention. The phase in the signed forward matrix is already included. **test** on two data sites uses their listed tensor order.

The logical move makes the same routing decision as §2 without the copy of \(c\) and its inverse. For clean inputs this gives exactly the same recoupling, including its extension to invalid logical words. On arbitrary spares a complete move still returns the spares. The last omitted copy commutes through the revised tests as in A43. The last packing checks the old \(h\) spare and preserves the \(b_4\) spare. The joint terminal success therefore commutes with the clean projector. Concurrent uses of an exterior edge still read diagonal operators on it. These facts give the same transported kernel as §3 with the new clocks and no owner labels. The clean vertex check and the corner-5 rule give \(a_0=1,W=2\) in §10.

Here \(\rho=35/162,\ \beta=133/197,\ h=216247/104976\), and the path costs are 1601, 11483, 1993 for anchor, flux and vertex, so \(D_0=13476\). Equation (9) gives **gap at least \(J/69335\)**. Use the conditional variance proof during the ratio path of §5, since the older direct-jump condition is unnecessary. As all ratios decrease by a common factor, each normalized tail probability decreases by monotone likelihood ratio, and \(c\) stays bounded since each descendant weight is no larger than any ancestral one. At zero the incoming edges give the product vacuum directly. Together with (10) this proves the same uniformly gapped phase path.

[The checker](scripts/r4_small.py) verifies the physical frame identities and branch readout, compares all pulled-back columns to the original column construction and checks every guarded entry against (3). [Log](results/r4_small.log), [exact costs](results/r4_small_gap.json). There are 26 three-site forward contacts with their adjoints and one three-site test per translate. This construction deliberately trades body order for a shorter clock and restoration of the direct vertex test.

### A61. A restricted failed shortening

Try at most three controlled permutations of the four levels of \(x\), one \(F\) on the low pair controlled by any single leg being 1, and at most three more controlled permutations. Each permutation is an involution applied when one leg is zero. The desired output is clean. For each of the eleven legal scalar cases propagate the known input level forward and the desired output level backward. The two eleven-component words must agree. Wherever the \(F\) gate fires they must lie on its two spectator levels, since no permutation could undo a nontrivial superposition. On four ones the other gates are idle. [Enumeration](scripts/r4_route.py) reaches 1, 24, 384 and 6012 distinct words at minimal depths 0–3 on each side. [No intersection passes the test](results/r4_route.log). The other runs in the log are exploratory packed controls. This is no obstruction to changing the encoding or the gate class.

## 12. Rigidity from three actual faces (A62–A63)

This gives a local structural principle for the exact angle selection. It does not assume covariance under changing the fusion tree. Keep the clock, readouts, permutation gates and the form of the real reflections as specified for A43. Vary **two** things independently, everywhere with the same parameters.

1. In every recoupling replace the upper row by \((u,v)\), \(u,v>0\), \(u^2+v^2=1\), and the lower row by \((v,-u)\).
2. In the vacuum and digon use \(w>1\) in place of \(d\), and \(s=\sqrt{w^2-1}\) in place of \(td\). The block of \(B'\) now uses \(1/w,s/w\) in place of \(t^2,t\). This still exchanges \((1,0,0,w)\) and \((0,1,1,s)\).

Use the new matrices throughout the frame recursion. The hop and test forms remain positive. A zero state gives a clean data state satisfying the deformed terminal successes simultaneously, by the same transport and retreat proof, without invoking a pentagon or (4). We first allow an arbitrary exterior and require only one nonzero empty-patch component.

### A62. Path consistency

Let \(P,Q,R\) be the centers \(0,f,f-e\), meeting at one vertex. Hold all edges leaving their union at zero. For each face the four exposed perimeter bits on its outside arc are equal on a legal net. Write \(p,q,r\) for these three values and \(x,y,z\) for the shared edges \(PQ,PR,QR\), respectively. In cyclic order from slot zero the three boundary words and external words are

| Face | Boundary | Exterior |
|---|---|---|
| \(P\) | \(xypppp\) | \(qzr000\) |
| \(Q\) | \(qqzxqq\) | \(00ryp0\) |
| \(R\) | \(rrrryz\) | \(q000px\) |

For each displayed change below fix all other bits, including the far exterior. Matrix entries of a vector may themselves be exterior vectors. The deformed recoupling still maps legal trees unitarily to legal trees, because the two-channel block is orthogonal and the scalar cases are unchanged. At the end the equal-label digon vector is supported on legal triples, and the earlier tree depends on the fixed output labels only. Hence the terminal projection reduces the legal subspace on these six vertices. Illegal input amplitudes cannot enter the relations below. On the external words used here the legal success space has rank one. To compute it, set the first three final tree bits to any legal prefix, append the fixed common exterior label and the unnormalized digon vector, then apply the four inverse moves **on legal triples only**. Exactly one prefix survives per exterior word. [The symbolic check](scripts/r4_patch.py) does this with independent symbols, including all six rotations. For example exterior 111000 gives amplitudes \(1,wv^2,wu,-wuv\) on \(110000,011111,101111,111111\), respectively.

Denote the amplitude on \(pqrxyz=000000\) by \(a\). Each of the three single rings \(100110,010101,001011\) has amplitude \(wa\). The table lists the required multiplier from input to output. [All rows](results/r4_patch.log) use the symbol \(d\) for the variable \(w\).

| Face | Input | Output | Multiplier |
|---|---|---|---|
| P | 001011 | 101101 | \(wu\) |
| R | 100110 | 101101 | 1 |
| P | 001011 | 101111 | \(wv\) |
| R | 100110 | 101111 | \(s\) |
| P | 010101 | 110011 | \(wu\) |
| R | 010101 | 011111 | \(s\) |
| P | 011111 | 111011 | \(wv^2\) |
| R | 110011 | 111011 | \(v/u\) |

If \(a\ne0\), the first two output comparisons require \(wu=1,\ wv=s\). The last common output gives \(s wv^2=(wu)v/u\), so \(wv^2=1\). Thus
\[
         u=v^2,\quad u^2+u=1,\quad w=\varphi,\quad v=1/\sqrt\varphi .
\]
Even allowing different positive normalizations of the face vectors cannot change these ratios. These are consistency conditions for the *programmed microscopic zero equations*, including the digon, derived by two ways of growing a patch. Translation invariance alone still permits all the deformations.

### A63. Removing the empty-patch assumption locally in parameter space

For sufficiently small deformations of this two-parameter family, **frustration freeness itself** selects the Fibonacci point. In fact the minimum energy per cell is bounded above and below by positive constants times
\(J\eta^2\), where \(\eta=|u-1/\varphi|+|w-\varphi|\). Constants and the neighborhood are existential. Use the positive energy convention of the specified groups. The result holds on sufficiently large tori at fixed stem ratios, including the 22-site version. Here is the argument.

* Choose a fixed square of faces containing the triad and a buffer. At the exact point, every vector passing all the local data tests there belongs to the reference kernel in a smaller square. Indeed the odd-vertex condition and the two passes of §6 are local, with only a fixed collar lost, and (4) then applies. For A23-type direct vertex tests only one neighboring layer is needed. Increase the buffer so the data compression result of [WALK_STABILITY.md §2](WALK_STABILITY.md) applies to the projector onto the empty patch, including the outgoing edges and clean spares. Its compression on the local kernel is a positive scalar times the kernel projector. Positivity follows by restricting one large exact torus containing the patch, using the nonzero empty amplitude construction in §7. This is a statement on a fixed finite patch, also valid for arbitrary spectators.
* Let \(e\) be the sum of expected data failures \(1-K_i^0R_i\) on the buffered square for a unit vector. On a fixed finite patch small \(e\) and small \(\eta\) imply a **uniform** lower bound on the norm of the empty-patch component by compactness of local density matrices. Otherwise a limit at \(e=\eta=0\) would violate the preceding compression. In the table each amplitude relation has vector error at most \(C\sqrt e\). Indeed projection onto the local success changes the vector by at most \(\sqrt e\), the corresponding two coefficient maps are contractions, and the multipliers are locally bounded. Take common zero spares for the measured patch. Amplitudes outside the patch can be kept as vector coefficients. The table and the three single-ring relations now give
\[
 |wu-1|+|wv-s|+|s wv^2-(wu)v/u|\le C'\sqrt e .
\]
All relevant divisors are bounded away from zero. This implies \(|wv^2-1|+|u-v^2|\le C''\sqrt e\). The derivative of \(u^2+u-1\) is positive here, so \(e\ge c'\eta^2\). If \(e\) is above the fixed small cutoff the same conclusion holds by decreasing \(c'\).
* For clarity the bound transfers locally to the clock even in wrong sectors. Enlarge the fixed patch by two or more layers of cells, keeping the complete positive groups for those cells and their incident reservations. Include number terms on the outer participants, and, for (10), all three role groups of each incident triangle. Keep only a fixed set of complete cells for kinetic and test terms, so one can freeze other clocks except for retained reservation groups. For the comparison below one may **lower** the outer role groups of (10) to their diagonal penalties \([D_r=2]\) if the moving cell is outside the retained set. With explicit triangles retain owner differences for the moving cells and freeze outside ownership. Nonzero retained number or incidence errors cost a constant, by the squares or A47–48 with complete cell groups. For (10) after fixing correct numbers one can further lower each role group to its enabled hop plus \([D_r=2]\). Collision indicators now commute with this lower Hamiltonian and a collision costs one. In the remaining sectors, clocks on the retained set have exactly the scalar-tree reduction with fixed outside constraints. Interior centers in the original square have their six neighbors present. The local route of §4, with these fixed finite weights, bounds the expectation of their data failure sum by a constant times this enlarged physical patch energy. It requires neither (4) nor any gap hypothesis on the deformed data. Thus even this patch energy is at least \(c'''J\eta^2\). Summing translates counts each positive group a bounded number of times. For sparse charging keep the cell groups together, with interblock and reservation terms separate as in the lower bound of A48.
* Conversely use an exact-point vacuum as a trial vector. Each smooth positive group vanishes on it at the reference point and hence has vanishing first derivative in expectation there. Uniformly bounded second derivatives per cell give the upper bound.

In particular no sequence of nearby off-point models can keep an exact common zero by choosing a sector that avoids the empty triad. This conclusion is compatible with a stable gapped **phase** in §7. It is rigidity inside the given real ansatz. It neither selects that ansatz by a native material symmetry nor determines irrelevant off-code matrix entries. The energy-density argument uses only a finite patch and makes no claim about which excitation is lowest.

## 13. A64, strict pairwise frustration freeness on 110 sites

Section 15 gives the current lower bounds at these same couplings, \(J/64155915\) for A64 and \(J/127649184\) for A70. The simpler comparison below is retained to show the cost of using one rate for the entire tree.

This is a separate existence result for the strongest customary meaning of “two-body frustration-free.” It changes the clock encoding, as required by A58. Here is a full prescription, with additional local checks for the wall rules in [MODEL.md §8](MODEL.md).

Use the three edge data sites and the original one triangle site per translate. Use three stem sites, 34 triples \((p,q,s)\) and a single last site \(s_{35}\). All have dimension four. Use **only** the 35 logical A43 gates of §6, one per triple and one last gate. There are no physical frame changes. For a positive pair hop use the form (1) on its two indicated states with identity data action. Put unit diagonal penalties on forbidden states or pairs. Multiply the sum by \(J\).

* Stem alphabet \(L,R,u,v\). Forbid initial \(R\). Between successive stem sites allow \(LL,Lu,Lv,uR,vR,RR\) and hop \(vR\leftrightarrow Lu\). At the stem in each role impose equality between \([v]+[L]\) and the ownership indicator by a pair penalty. Hop \((u,\mathrm{free})\leftrightarrow(v,\mathrm{owner})\). In left-to-right order the first **four** stem hops have ratio \(1/3\) and the fifth has ratio one. All later ratios are one.
* On \(p,q\) use alphabet \(L,R,U,F\) and allow \(RR,UR,LR,FF,LU,LL\). At \(s\) use \(0,a,x,b\). If \(s\ne0\) require \(p\in\{L,F\}\) and \(q\in\{R,F\}\). If \(s=0\) forbid \(F\) on either. These are two separate pair rules. Hop \(LR\leftrightarrow FF\) on \(p,q\), \(U0\leftrightarrow La\) on \(p,s\), and \(Rb\leftrightarrow U0\) on \(q,s\).
* Between triples allow \(RR,FR,UR,LU,LL,LF\) on \(q,p_{\rm next}\), with hop \(UR\leftrightarrow LU\). Between the last stem and the first \(p\) allow \(LL,LU,LF,uR,vR,RR\) and hop \(vR\leftrightarrow LU\). At the other end impose \(q_{34}=L\) if and only if \(s_{35}\ne0\), with hop \(U0\leftrightarrow La\) there.
* At every \(s\), including the last, write \(a,x,b\) for its three occupied components of a vector. For the prescribed control \(P\) and involution \(B\) of that logical step add **two different** pair terms with forms
\[
          \|x-(1-2P)a\|^2,\qquad
          \|b-(1+B)a/2-(1-B)x/2\|^2 .
\]
The six anchor failures are conditioned on \(v\) of the last stem and the three final failures on \(b\) of \(s_{35}\). Each is one gate or stem site and one data site.

The only extra local word permitted by the diagonal triple rules beyond the intended ones is \(LR0\). The flag hop couples it to \(FF0\), which has a unit penalty. On this pair the lower matrix has diagonal \(1,2\) and off-diagonal \(-1\), hence is at least \(I/3\). Thus the diagonal and flag sum bounds \(1/3\) times the projector onto any illegal wall or owner configuration. A legal word has a unique active position. A whole triple is waiting \(RR0\), passed \(LL0\), or in one of
\[
 UR0,\ LRa,\ LRx,\ LRb,\ FFa,\ FFx,\ FFb,\ LU0 .
\]
Indeed a waiting triple forces all later ones to wait and a passed triple requires all earlier ones passed. The boundary rules force exactly one active position, allowing the stem and last site as alternatives. Every hop preserves this span on legal inputs. In particular a flagged triple cannot transfer, and only the \(LU0\) position has its second letter \(U\). This proves reduction and the lower bound on its complement.

On legal states compare the two pair equations to a fork \(a\to x,a\to b\) with labels \(1-2P\) and \(1-P+PB\). For the two fork errors \(r,s'\), the actual form is \(\|r\|^2+\|s'-(1-B)r/2\|^2\), at least a third of their squared norms summed. Retain only the flag hop joining the two copies at \(a\). The omitted flag hops annihilate every transported vacuum because the copies have identical transports. Thus the comparison has the same kernel and gives a lower bound with just one global factor \(1/3\). Equivalently, a history has one copy of the fork at each flag value with equal amplitudes at corresponding nodes.

The resulting tree has \(6+34\cdot8+3=281\) positions. In the listed triple order the local parent indices, relative to its first index, are \(-1,0,1,1,1,4,4,3\). The last fork uses \(-1,0,0\). Thresholds are 1, 3 and 5, counting the root as 0. All nonstem positions have weight \(1/81\). The A43 comparison (7) applies. Equation (9) with the factor three gives **full gap at least \(J/140354649\)** by [exact rational calculation](results/r4_wall.json). The same proof as §5 needs one detail for the scalar endpoint. Keep the flag penalty with the two copies while reducing stem weights, or keep the tree comparison with a diagonal projector onto each illegal local word. The latter is bounded-range and suffices on the phase path. Condition the scalar tree hops locally on the appropriate triple words, using only the retained flag hop at \(a\). Legal words remain invariant, and illegal words pay at least one. The controls for the position-dependent data unitaries can be extended by identity for an invalid local wall, and implemented in bounded depth. At zero ratios every nonroot legal position costs its incoming edge, and the unique ancillary vacuum is a product. This establishes the same category and torus rank. No pair in this version needs a negative chemical term or a grouping across distinct pairs.

### A70. A real sum of projectors at one strength

[Complete coefficient file for A64 and A70](results/r4_fib110.json). Its basis strings give the four levels in order. The three stem sites are k1–k3. The three incident reservation sites t1–t3 have the roles of §1. For each listed support take the real rectangular matrix \(L\) in **factor**, with the indicated number of rows, columns in the tensor order of the support, last index fastest, zero-based indices and §8 polynomial encoding. For A64 sum \(J L^\dagger L\) once per entry and translate. For A70 use
\[
           H_{70}=J\sum_{\text{translates, entries}}
                     \frac{L^\dagger L}{\text{strength}} .
\]
Each summand divided by \(J\) is an orthogonal projector. The diagonal exclusions and tests have strength one. A hop has strength \(1+r^2\), and each fork equation has \(LL^\dagger=2I\) since the coefficients of \(a,x\) in the second are complementary projections. The script checks \((L^\dagger L)^2=\text{strength}\cdot L^\dagger L\) separately for all 364 terms. There are 152 with strength one, 208 with two and four with \(10/9\). They use 220 distinct pairs and one single site. Only six term matrices require irrational entries, the four \(F\) targets, the \(B'\) target and the line test, on five distinct pairs. Thus \(H_{64}/2\le H_{70}\le H_{64}\) with the same kernel and phase, giving **\(\Delta_{70}\ge J/280709298\)**. Equal strength leaves many distinct programmed projectors.

[r4_pairs.py](scripts/r4_pairs.py) constructs the rectangular factors and enumerates all allowed words by extending compatible prefixes. It checks the entire 281-position tree and all 68 redundant flag transitions, the eight external blocking masks, and the logical projection against (3) on the 322 legal inputs, with 1,221 nonzero invalid columns before guarding. [Exact output](results/r4_pairs.log). The analytic argument above supplies the lower bound on illegal words. [The stability proof §5](WALK_STABILITY.md) covers both real Hamiltonians, also giving rational projectors at sufficiently close rational parameters in the same phase. Exact common zeros at such rational parameters are not asserted.

## 14. An upper bound from the distance to a test (A67)

Use the exact point on sufficiently large tori for the local data compression in [WALK_STABILITY.md §2](WALK_STABILITY.md). In the transported, collision-free sector select one logical edge \(e\) and let \(n=[e=\tau]\). Then \(P_{\rm data} n P_{\rm data}=pP_{\rm data}\) for a scalar \(0<p<1\). Indeed the vacuum functional of §7 has nonzero coefficients on the empty lattice and a single contractible ring through \(e\). For a normalized vacuum datum \(\xi\), the nonzero vector
\[
                   \zeta=(n-pI)\xi
\]
is perpendicular to every vacuum datum. It is clean and admissible. Only the two faces using \(e\) as boundary can fail their flux tests. All other uses of \(e\) are diagonal controls or spectators. All vertex tests still pass.

For each of those two faces, let \(v\) be the flux tip, \(R=r(0,v)\) in the resistance metric of §10, and \(a(x)\) the last common ancestor of \(x,v\). Use the profile
\[
 f(x)=1-r(0,a(x))/R.
\]
Multiply the scalar clock vacuum by the two corresponding profiles and tensor with \(\zeta\). This vector is nonzero at all roots and is orthogonal to the ground space. It kills all readout energies, since the profiles vanish at their tips. Other clocks pay no kinetic energy. Fix all positions except one of these two clocks. Its contribution to the norm squared at root contains the full common mass of this slice, including the other profile squared and the data norm. Relative to this mass its kinetic cost is bounded by
\[
 \sum_{y\in(0,v]} z_y\left(\frac{1}{Rz_y}\right)^2=\frac1R .
\]
The interval denotes the path excluding the root. Side branches cost zero. Truncation by fixed neighbors only deletes nonnegative summands, and the root remains allowed. Summing the slices bounds the energy for each clock by \(J/R\) times the full norm squared. The Rayleigh principle gives
\[
                \Delta\le 2J/R .                                    \tag{11}
\]
This argument uses a legal trial state and no estimate of equilibrium correlations. It applies equally with redundant owner labels, and to A48 since this state has exactly one particle per cell.

| Cell | \(R\) | Proved interval for \(\Delta/J\) |
|---|---:|---|
| A43+A46, A59, including sparse charging | \(9+81+54\cdot729=39456\) | \([1/2971184,1/19728]\) |
| A60, omitting the vertex branch from the path | \(9+81+29\cdot324=9486\) | \([1/69335,1/4743]\) |

[Exact sums](results/r4_resist.log). Thus the long attenuated path really does limit the physical gap. The ratio of upper to lower is below 151 for A59 and below 15 for A60. No assertion of an eigenstate or optimal weights is needed.

### A69. A single puncture halves the upper bound

The torus admits a sharper argument for every size in §1. Let \(N_f=L_xL_y\). Within clean, vertex-legal data, impose all reference flux projections except the one at face \(i\). This leaves a **five-dimensional** space. Here is the dimension argument, for which the distinction between an unfilled puncture and a specified charge is important.

* Use the triangulation dual to the honeycomb and place a puncture at every vertex of the triangulation. By [Kirillov, 1106.6033v1](https://arxiv.org/abs/1106.6033v1), (4.1), (5.2) and Lemma 5.3, the admissible edge space is the string-net space on that punctured surface. Each triangle has the trivalent invariant space, of dimension one or zero. The plaquette is insertion of the dimension-weighted loop in Theorem 3.9, Fig. 6, with denominator \(\sum_a d_a^2\). In the normalized fusion basis, changing a corner inserts exactly the \(F\) entry of (3). In trivalent skein normalization the extra fourth-root factor at corner \(j\) is \((d_{b_{j-1}}d_{b'_j}/(d_{b_j}d_{b'_{j-1}}))^{1/4}\) or its inverse according to orientation, so the product is unchanged. This also follows from the virtual-loop prescription of [König–Reichardt–Vidal, App. A](https://arxiv.org/abs/0806.4583). Thus one can apply Theorem 3.9 with the ambient surface already missing \(i\). Filling all other punctures identifies the desired image with the string-net space of a once-punctured torus.
* Apply Lemma 5.3 again using the one-vertex cell decomposition of the closed torus by a rectangle with opposite edges identified, allowed explicitly in §4 of that paper. Split along a diagonal. The two triangles have the same three unoriented labels. Self-duality and multiplicity one leave precisely \(000,011,101,110,111\). This gives five before the last projection. Equivalently the one quadrilateral gives \(\sum_{a,b}\dim\operatorname{Hom}(1,a b a^* b^*)=5\). No degeneracy of a punctured *microscopic* Hamiltonian was assumed.

Since the full data vacuum has dimension four, choose a unit vector \(\zeta_i\) in the remaining line. The commuting reference tests give \(P_i\zeta_i=0\) and \(P_j\zeta_i=\zeta_i\) for every \(j\ne i\). Distinct \(i\)'s give orthogonal data vectors. Use only **one** profile \(f(\eta_i)\) from A67 and datum \(\zeta_i\). Every readout again vanishes. The single kinetic cost is at most \(J/R\) times the norm squared. Cross matrix elements between different trials vanish, since the remaining kinetic operator is scalar on data. The span of these \(N_f\) nonzero vectors is perpendicular to the kernel. With eigenvalues ordered from 1 including multiplicities, min–max proves
\[
 \boxed{\qquad 0<\Delta=E_5\ \le E_{4+N_f}\ \le J/R . \qquad}         \tag{12}
\]
This is a count of levels in an interval. The trial vectors need not be eigenvectors. The final intervals for \(\Delta/J\) are **\([1/2971184,1/39456]\)** for A43+A46 and A59 and **\([1/69335,1/9486]\)** for A60. They have ratios below 76 and 8, respectively. These improve (11) and remove the large-size qualification of its local compression argument.

## 15. Individually frustration-free pair projectors on 98 sites

**A74.** The [98-site model](results/r4_fib98.json) uses the wall of §13 with **31** gates. It has the same rank-four torus kernel after decoding and the same gapped path to doubled Fibonacci. Its gap is at least \(J/70\,866\,371\). Every one of the 324 terms per translate is \(J\) times an orthogonal projector on one or two ququarts. The projectors use complex entries. The real alternatives in §13 have 110 sites. The 22-site expansion in §11 has a different positivity property.

### A72. A limit on a simpler route

Take the single-leg scheme of A61 and allow arbitrary permutations of the four target levels, as the two equations of A32 permit. Keep a single low-block \(F\) activated by one specified leg being 1, and all permutations activated by one leg being 0. The clean output is required only on admissible inputs. On an input with a single zero at any other leg, the scalar channel has input and output level 1. It must be on a spectator level at the \(F\) step, since no permutation can remove a genuine superposition. Thus each of the other three legs must be read on **both** sides. Seven total gates would require exactly three permutations on either side. For each activating leg, enumerate all \(3!\,23^3\) lists per side and propagate the eleven scalar rows forward or backward. Filter out words missing the spectator requirement. [Exact search](scripts/r4_perm.py) gives two disjoint sets of 112 words each time, and [an eight-operation witness](results/r4_perm.log). This minimum concerns only that single-leg scheme.

### A73. Two pair equations for three different actions

We can save a gate by using the two **packed** controls \(z,v\) of §2. Steps 4 and 5 there have a common target and mutually exclusive control predicates. In one gate at a site with levels \(0,a,x,b\), take the control projections and target projections
\[
 P_0=[z=v=0],\quad P_1=[z=v=1],\quad P_2=[z+v=1],
 \qquad T_1=(I-F_4)/2,\quad T_2=(I-X_{\rm hi})/2,\quad T_0=I-T_1-T_2 .
\]
Here \(F_4=F\oplus I_2\) and \(X_{\rm hi}\) swaps 2 and 3. The two negative lines are orthogonal. In the \(P_i\otimes T_j\) sectors the required unitary is the sign table
\[
 S=\begin{pmatrix}1&1&1\\1&-1&1\\1&1&-1\end{pmatrix}.
\]
It has rank three. The ordinary controlled fork of §13 has only two independent target coefficients. To implement this sign table, let \(h=(1-\mathrm i)/2\). Use the following rows, whose columns refer to amplitudes at \(a,x,b\) in that order. The vacuum column is zero.
\[
 M=\begin{pmatrix}0&1&\mathrm i\\-1&1&0\\\mathrm i&1&0\end{pmatrix},
 \qquad
 N=\begin{pmatrix}-1&0&1\\-h&1&\bar h\\-h&1&-h\end{pmatrix}.
\]
With \(M_i,N_j\) denoting rows, the two physical terms divided by \(J\) are
\[
      \frac12\sum_i M_i^\dagger M_i\otimes P_i,\qquad
      \frac12\sum_j N_j^\dagger N_j\otimes T_j.                    \tag{13}
\]
Each is a projector since all the rows have squared norm two. The first term touches only the clock and control, the second only the clock and target. In joint sector \(ij\) their two equations have the unique solution for \(x,b\) given \(a\)
\[
 x=\mathcal X_{ij}a,\quad b=\mathcal B_{ij}a,\qquad
 \mathcal X=\begin{pmatrix}-\mathrm i&-\mathrm i&1\\1&1&1\\-\mathrm i&-\mathrm i&-\mathrm i\end{pmatrix},
 \qquad
 \mathcal B=S\operatorname{diag}(1,1,\mathrm i).
\]
Both arms therefore carry unitaries, including on arbitrary forbidden data. Put \(V=T_0+T_1+\mathrm iT_2\). The output has the desired action followed by \(V\) on the target. This extra phase depends only on the upper swap.

The next gate is step 6 on the same target, with control on a different wire. In the second fork equation of §13 replace \(C=(1+B)/2,D'=(1-B)/2\) by \(CV^\dagger,D'V^\dagger\), where \(B\) is the spare flip. This undoes \(V\) before step 6 with no additional edge. The two target coefficients still satisfy the row normalization \(CC^\dagger+D'D'^\dagger=I\). No outside leg is modified. In particular the phase is absent in the pulled-back readouts. A time-dependent operation is unnecessary.

### A74. Full specification

Take the three edge sites and the one reservation site of §1. Use three stem sites, thirty triples and the last site \(s_{31}\) with the §13 basis, all its wall and transfer rules, and last boundary \(q_{30},s_{31}\). The first five ratios in order are \(1/4,1/4,1/3,1,1\). Use unit ratios thereafter. Keep all six anchor and three final tests, moving the last tests to \(s_{31}=b\). In the A43 list replace steps 4–5 in each flip by (13) and amend step 6 as above. This gives four special gates numbered \(4,11,18,25\) starting from 1. The old deletion of step 7 of the fourth list remains. Use the last four gates of §6 unchanged. Multiply every exclusion and test projector by \(J\), every scalar hop (1) by \(J/(1+r^2)\), and each ordinary or amended fork form by \(J/2\). Use (13) with coefficient \(J\). Equivalently the file convention of A70 applies to **every** entry, dividing by its listed strength.

The illegal-wall bound of §13 loses at most a factor two, hence gives \(J/6\). On legal words the tree now has \(6+30\cdot8+3=249\) positions, with the same parent rule per triple and the final fork at \(246,247,248\). Thresholds remain \(1,3,5\). The flag copies have equal transport, including the extra phases on the special arms. In §3's kernel formula use the comparison-tree transport with the two unitaries just given, the amended gates and the wall kets, with weights \(1,1/4,1/16,1/48,\ldots,1/48\). The always available scalar root paths, cleanliness and the unchanged terminal success prove the same common kernel as in §13 after decoding. This proves termwise frustration freeness. The phase interpolation in §13 uses the restricted scalar tree with all data labels removed. It remains uniformly gapped by §10 since the normalized tails only decrease on scaling down the ratios. The resulting category is the one established in §5. [Stability §5](WALK_STABILITY.md) gives the small-perturbation statement.

[The exact check](scripts/r4_switch.py) uses the §13 wall terms and builds the data equations separately. It recovers the wall graph from the factors, verifies both arm solutions against the physical equations, checks all gate and projector identities, and reverses the phase-cancelled gates on the 64 exterior blocks. There are 322 legal input words, 1,836 legal nonzero entries and 1,221 nonzero illegal columns before guarding. Of the 324 terms on 196 distinct pairs and one single site, only six need coefficients outside \(\mathbb Q(\mathrm i)\). See [all counts](results/r4_switch.log). The price for saving twelve sites is the complex phase pattern, including the change in the following fork.

**Independent reconstruction from the exported coefficients.** [r4_decode.py](scripts/r4_decode.py) imports no construction code. It reads the file in the primitive-element representation \(z=t+\mathrm i\). Indeed substituting \(t=z-\mathrm i\) in \(t^4+t^2-1=0\) gives \(a+\mathrm i b=0\) with \(a=z^4-5z^2-1,\ b=2z-4z^3\). The checker works modulo \(a^2+b^2\), verifies \(b\) invertible and recovers \(\mathrm i=-a/b\). The degree is eight since \(t\) has degree four in a real field and adjoining \(\mathrm i\) doubles it. Conjugation sends \(z\) to \(t-\mathrm i\).

It checks Hermiticity and idempotence after normalization of every term, reconstructs all 253 scalar wall projectors from the allowed words and transfers, and compares the nine readouts as matrices. For each gate it tensors each of the two exported equations with its missing spectator. With \(a\) arbitrary, the stacked system has 32 unknown components \((x,b)\) and 16 input columns. Exact elimination gives 992 invertible pivots across the 31 systems. Both recovered arms are unitary in every case. The outputs reproduce the specified logical gates after the four adjacent phase cancellations. The six irrational **projectors** use five distinct pairs. [Full decoder log](results/r4_decode.log).

### A75. A gap comparison with different costs on the two arms

In the ordinary normalized fork let \(r_x,r_b\) be the errors in the two unitary transports from \(a\). The actual form is
\[
 \tfrac12\left(\|r_x\|^2+\|r_b-Dr_x\|^2\right)
 \ \ge\ \tfrac18\|r_x\|^2+\tfrac15\|r_b\|^2 .
\]
Here \(\|D\|\le1\), also for the amended fork. Subtracting the last term on the right and completing the square in \(r_b\) leaves at least \((1/2-1/3)\|r_x\|^2\). For (13), on sector \(ij\) let \(A\) be the two by two matrix formed by deleting the \(a\) column from the rows \(M_i,N_j\). The form is the matrix \(A^\dagger A/2\) on the errors, and
\[
                 A^\dagger A/2\ \ge\ \operatorname{diag}(1/32,1/10).
\]
One can check this by the first pivot and determinant for the nine matrices. This also establishes uniqueness of the two arm solutions. [Exact pivots](scripts/r4_switch.py) use the [two-row calculation](scripts/r4_planes.py).

The independent decoder checks the error form for all 27 ordinary or amended forks, including that \(DD^\dagger\) is a projection. It verifies that the four special forks have identical rows in the file and extracts the blocks of their quadratic form on \(x,b\) by normalized traces on each \(P_i,T_j\). It verifies scalar action on each sector before using its trace. After subtracting the indicated diagonal rates all nine first pivots are positive. The determinants are \(11/64,3/640,3/16,13/640\) with multiplicities \(1,2,2,4\), respectively.

Keep the comparison tree and omit redundant flag hops as in §13. If the scalar edge \(e\) carries coefficient \(\kappa_e\), replace each \(1/z_{\rm child}\) in the **path metric** of §10 by \(1/(\kappa_e z_{\rm child})\). The conductance in the weighted norm is exactly \(\kappa_e z_{\rm child}\) up to conditional normalization. Thus the same Cauchy–Schwarz and conditional variance arguments give (9) without any extra global multiplier. Neither stationary weights nor test coefficients change. This extension also sharpens the two real models at their original couplings.

| Model | Scalar hop \(\kappa_e\) | Ordinary \(x,b\) | Special \(x,b\) | \(\beta\) | \(d_{\rm anchor},d_{\rm tip}\) | Lower bound on \(\Delta/J\) |
|---|---|---|---|---|---|---|
| A64 | \(1\) | \(1/4,2/5\) | none | \(3316/7657\) | \(99527/2,1456493\) | \(1/64155915\) |
| A70 | \(1/(1+r^2)\) | \(1/8,1/5\) | none | \(3316/7657\) | \(84494,2897953\) | \(1/127649184\) |
| A74 | \(1/(1+r^2)\) | \(1/8,1/5\) | \(1/32,1/10\) | \(1778/2703\) | \(59724,938453\) | **\(1/70866371\)** |

Use \(a_0=18,W=1\) for the two orthogonal tests and check the illegal floor separately. [Exact constants](results/r4_weighted.json) and [calculation](scripts/r4_weighted.py). These are bounds on the entire tensor-product Hamiltonians. The estimates do not determine the lightest excitation.

## 16. Frustration freeness fixes all five local parameters, even without translations

**Theorem (A76–A79).** Keep A43, A59 or A60, or either strict wall of §§13 and 15, at the specified fixed strengths. At face \(i\) independently vary the four reflections of its four recouplings and the final digon according to
\[
 F_{ij}=\begin{pmatrix}u_{ij}&v_{ij}\\v_{ij}&-u_{ij}\end{pmatrix},
 \qquad 0<u_{ij}<1,\quad v_{ij}=\sqrt{1-u_{ij}^2},\quad j=0,1,2,3,
 \qquad w_i>1,\quad s_i=\sqrt{w_i^2-1}.
\]
Use the two §12 digon vectors with \(w_i,s_i\), the corresponding \(B'\) block and line, and the prescribed frames or fork projectors built from those entries. Other parameters are unchanged. Each occurrence uses its **own face's** parameters even on a shared physical site. Then on every torus of §1 there is a common zero **if and only if**
\[
                   w_i=\varphi,\qquad u_{ij}=\varphi^{-1}
                  \quad\text{for every }i,j .                        \tag{14}
\]
The equalities follow from a bounded patch of the microscopic zero equations. In particular they need no input pentagon, covariant family of fusion trees, assumption of empty support, small angle change, or equality of the couplings between cells.

There is also a uniform energetic statement. Take the parameters in a fixed compact subset of the indicated open domain. For sufficiently large tori there exist \(c,C>0\), depending only on this subset and the chosen version, such that
\[
 \begin{split}
 d_i^2&=(w_i-\varphi)^2+\sum_{j=0}^3 (u_{ij}-\varphi^{-1})^2,\\
 cJ\sum_i d_i^2 &\ \le\ E_{\min}\ \le\ CJ\sum_i d_i^2 .               \tag{15}
 \end{split}
\]
Here energy zero is fixed by the given positive groups. The constants in (15) are existential. This result strengthens the exact-point and quadratic-cost statements of §12. It says nothing about a minimum over arbitrary unprogrammed spin interactions.

### A76. Recovery of every vertex in the open parameter range

Use \(T_i=K_i^0R_i\) for the deformed success on data, as in §6. It is still a projector. The full moves restore the spares, the last redundant copy is immaterial and the two digon vectors have the same norm. The modified A73 equations still work, since they use orthogonality of the negative lines of \(F_4\) and \(X_{\rm hi}\). The microscopic zero conditions therefore imply \(T_i=1\) for every face, by retreat and availability. Conversely a common data success lifts to a microscopic zero, since the vertex check in A60 follows from the vertex recovery below.

The vectors of §6 span the clean success range for each of 64 fixed exterior words. In the inverse construction, at move \(j\) use \(u_{ij},v_{ij}\) instead of \(t^2,t\). The scalar cases, including the permutation on inadmissible inputs, are unchanged. Every nonzero row passes corner 5. Thus one obtains all odd vertices. In fact the two forbidden patterns at 0 of the first pass, 010 and 100 in §6's ordering, are already absent from the support. Indeed for \(h=0\) the digon has \(b_4=a_5=b'_3\), where primes denote the recoupled bits. At each inverse move with \(h=0\) the input \(x'=z\) gives \(x=x'\oplus b\oplus z=b\). Descending from \(j=3\) gives \(b_0=a_0\), excluding both patterns.

[Symbolic elimination](scripts/r4_rigid_explore.py) treats all ten symbols \(u_0,\ldots,u_3,v_0,\ldots,v_3,w,s\) at one face as independent. Construct the eight columns just described, order the supplied rows first by number of nonzero entries and then lexicographically, and reduce by the first nonzero entry in the row, in insertion order of pivots. For pass 2 the supplied rows are an odd violation or an even violation with the location of its unique 1 plus half its corner number equal to 0 or 1 modulo three. This implements the pattern rotation of §6. Among supported rows violating corner 2, 478 are supplied directly and the remaining 60 reduce to zero. Across the blocks needing elimination the 172 pivots are signed monomials in the ten symbols, with one exception \(-v_2 s(1+u_3)\). Each numerator and denominator has coefficients of one sign. This is a certificate on the **entire positive domain**. Specializing a generic rank without checking the pivots would not suffice. See [pivot list](results/r4_rigid_explore.log), where the program writes \(a_j,b_j\) for \(u_j,v_j\). Corner 2 over all faces covers the even sublattice.

For later use, on a fixed patch let \(e=\sum_i\|(1-T_i)\psi\|^2\) for a unit data vector with arbitrary spectators. Each required interior vertex failure has norm on \(\psi\) at most \(C_1\sqrt e\), allowing a fixed collar. For the first pass and the odd tests, apply their row projections to \(T_i\psi\) and use the error \((1-T_i)\psi\). For pass 2 the elimination coefficients are bounded on a compact parameter set, so every requested row of \(T_i\psi\) is a bounded linear combination of supplied rows. Use the first bounds on \(\psi\), then the error of \(T_i\) again. The finite number of rows and the finite overlap of faces give the assertion for vector-valued coefficients as well. A dirty boundary is already in \(1-T_i\). Two neighboring layers beyond the faces used for the vertex rules suffice.

### A77. Why the empty component cannot vanish

Use grid coordinates in the basis \(e,e-f\) of the face centers. Face \(i\) has edges \(b_5,b_4\) towards its positive first and positive second neighbor respectively. For **either** of these edges let \(Z_\ell\) set its logical bit to 0 by orthogonal projection. On the image of \(T_i\),
\[
          \|Z_\ell \xi\|\ \ge\ (1+w_i^2)^{-1/2}\|\xi\| .             \tag{16}
\]
Indeed the earlier moves preserve both logical bits as controls. In either normalized digon vector each bit has an amplitude of modulus \(1/\sqrt{1+w_i^2}\) at 0. The remaining labels distinguish the orthogonal prefixes and exterior blocks even after projection and inverse transport. This is a statement about the range of one success projector. No independence of different faces is assumed.

Use the rectangle \([-1,2]\times[-2,1]\) in these coordinates. Start at \((2,1)\). Visit rows from top to bottom and each row from right to left. At each new center project the edge to its right neighbor to zero, except in the right column where the edge to the center above is used. This is a spanning tree of fifteen edges. No earlier tree edge is on the new face boundary, since both its endpoints have already been visited. Exterior controls are diagonal. Hence all previous projections commute with the **new** \(T_i\), and (16) can be applied successively.

Both horizontal edges of every elementary square and the vertical edges of the right column now vanish as logical bits. Work through the squares from right to left. Each square has its diagonal from top left to bottom right. Two zeros in the right triangle force the diagonal zero by the vertex rule, then the other triangle forces the left vertical edge zero. All 33 internal grid edges are now zero. They include all 24 edges of the triad and its outgoing legs in §12. In particular the clean empty-triad component is nonzero for any nonzero simultaneous success, independently of all exterior data. This reasoning only uses the 16 faces and the vertex implications in a fixed collar.

Quantitatively, take the same local error \(e\) including the collar and let \(m=\min_i(1+w_i^2)^{-1/2}\) over the allowed compact set. If \(A\) is the product of projections already applied, then \(\|(1-T_i)A\psi\|\le\sqrt e\). Inserting \(T_i\) gives
\[
       \|Z_\ell A\psi\|\ge m\|A\psi\|-2\sqrt e .
\]
The fifteen steps give at least \(m^{15}-30\sqrt e\). Completing each triangle can lose at most \(C_1\sqrt e\) in norm by A76, since all the bit and vertex projections commute. Imposing zero spares costs at most another fixed multiple of \(\sqrt e\). Thus the norm of the clean empty-triad component is at least \(m^{15}-C_2\sqrt e\). [The grid check](results/r4_sweep.log) includes the 18 triangle completions.

### A78. Five path comparisons with independent coefficients

Use the triad \(P,Q,R\) and words \(pqrxyz\) of §12. Its centers in grid coordinates are \((0,0),(1,-1),(0,-1)\). Put \(P'=100110,\ Q'=010101,\ R'=001011\) for the single rings. Starting from the empty configuration, grow to the output along either path in the table. The two products of multipliers have been divided by the product of \(w\)'s of the occupied faces of the output. In the last two rows this is \(w_Pw_Qw_R\).

| Output | First intermediates | Second intermediates | First product | Second product |
|---|---|---|---|---|
| 011110 | \(R'\) | \(Q'\) | \(u_{Q2}\) | \(1/w_R\) |
| 101101 | \(R'\) | \(P'\) | \(u_{P1}\) | \(1/w_R\) |
| 110011 | \(Q'\) | \(P'\) | \(u_{P0}\) | \(u_{Q3}\) |
| 111000 | \(R',011110\) | \(R',101101\) | \(u_{P1}u_{Q2}\) | \(u_{P1}u_{Q3}\) |
| 111011 | \(R',011111\) | \(R',101111\) | \(v_{P0}v_{P1}v_{Q2}\) | \(v_{P1}u_{Q3}\) |

[The calculation](scripts/r4_sweep.py) generates the shared labels from the grid, checks legality, and obtains each multiplier from the unique column with legal rows at that exterior, using [independent symbols](scripts/r4_angles.py). No phase convention for the exterior vector enters the ratios. The table is valid on a projected local success even in the presence of other, invalid input rows. On each exterior used here the legal output rows have a single common column. [Exact products](results/r4_sweep.log).

For a common zero, cancel the same nonzero empty component on both paths. The first four rows and \(u_{P1}>0\) force
\[
 u_{Q2}=u_{P1}=u_{P0}=u_{Q3}=1/w_R=\lambda.
\]
The last row gives \(1-\lambda^2=\lambda\) after division by \(v_{P1}>0\). Thus \(\lambda=1/\varphi\). Translating this single oriented triangle fixes entries 0 and 1 of every face as \(P\), entries 2 and 3 as \(Q\), and the digon weight of every face as \(R\). This proves necessity in (14). Sufficiency is the exact model.

### A79. Local mismatch costs energy throughout the positive domain

For a unit vector on a buffered patch, if \(e\) is below a fixed cutoff, the last estimate in A77 bounds the empty component away from zero. Each step of A78 holds with vector error at most \(C_3\sqrt e\) by replacing \(\psi\) by \(T_i\psi\) for that step. The relevant amplitude maps are contractions and all scalar ratios are bounded on the compact set. Therefore all five differences of products are \(O(\sqrt e)\). Every divisor used to deduce equality of the four \(u\)'s is bounded away from zero. The function \(\sqrt{1-u^2}\) is Lipschitz on the relevant compact intervals, and \(1+2\lambda\ge1\) for \(\lambda=1/w_R\). The last difference thus bounds \(|1-\lambda^2-\lambda|\), and consequently \(|\lambda-1/\varphi|\), by \(C_4\sqrt e\). The same estimate holds for \(|w_R-\varphi|\) and the four \(u\) deviations. Above the cutoff it holds with an enlarged constant by boundedness. Sum squares over translates. Each local failure is used at most a fixed number of times, giving the operator bound
\[
                    \sum_i(1-T_i)\ \ge\ c_5\sum_i d_i^2\, I .
\]

Here is the transfer to the microscopic Hamiltonian, including its wrong sectors. Conjugate by the actual deformed tree transport, extended as in [WALK_STABILITY.md §§1, 4–5](WALK_STABILITY.md). The comparison needed is only \(H_*/J\ge c_6\sum_i(1-T_i)\). In a correct sector this is the bounded seven-cell route of §4, using the anchor and flux tests. On any such route \(1-T_i\) is bounded by the sum of the two joint failures, since the clean and terminal projectors commute. Neither a lower gap of the deformed data nor commutation of different \(T_i\)'s enters. All tree weights and readout strengths have fixed positive lower bounds and all transports are unitary. For A74 the fork estimates in §15 are uniform, as the nine two-row matrices are independent of the angles. For A60 discard the vertex test in the lower bound.

For wrong numbers and owner mismatches reserve the fixed cost per bad cell of §7. With (10) use the lowered crossing Hamiltonian of stability §4, which charges collisions between good holders even if the third number is bad. With the walls reserve half of the illegal-word estimate and restrict the remaining lower comparison to valid centers as in stability §5. In each case freeze the omitted centers only in this lower operator. Outside a fixed collar of the bad set the same seven-cell argument applies with a fixed exterior. The omitted \(1-T_i\)'s are projections numbering at most a fixed multiple of the bad-cell count, so the reserved cost covers them. This proves the comparison on the whole space and the lower half of (15).

For the upper half use an exact Fibonacci vacuum as trial state. The number, exclusion and wall rules are unchanged. Each parameter-dependent positive term or group is local to its controlling face, smooth on a compact box inside the domain joining the parameters to the Fibonacci point, and annihilates this vacuum at that point. Its expectation has zero first variation there and bounded second derivatives. Summing Taylor bounds proves the upper half of (15).

The mechanism is compatibility of local zero equations. Ordinary translation symmetry still allows continuously many angles, and the result does not explain why a device should implement these particular equations. A gapped band can persist away from the common-zero locus by [the stability result](WALK_STABILITY.md).
