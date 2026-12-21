# Spectral bounds for the reservation clocks

This is a finite-volume argument. Volumes may be arbitrarily large. All energies below are in units of \(J\). The results apply to the walks in [MODEL.md](MODEL.md), including the two original walks. A clock spectral index will be compared to an integer obtained by counting classical configurations. The comparison controls the entire list with multiplicities. The bounds are very conservative. They do not resolve individual levels within those intervals.

## 1. Main statement

First use the matched, consistent sector with one clock in every cell. The term "matched" excludes the isolated incorrect readout branches of the original construction. In the tree frame let \(K\) be the scalar clock Hamiltonian with return bonds of nontrivial loops omitted. Write \(M\) for an upper bound on the number of locations per matched tree. Let \(\mathcal L\) be the legal clock configurations. Form the polynomial
\[
     I(x)=\sum_{\eta\in\mathcal L} x^{|\eta|},
     \qquad |\eta|=\#\{\text{clocks off their root}\}.
\]
Arrange the exponents with multiplicity in nondecreasing order \(k_j\), starting with \(k_0=0\). Then
\[
 \boxed{\quad e^{-19} k_j/M^2\le \lambda_j(K)
           \le 2(1+M)e^{19} k_j .\quad}                 \tag{1}
\]
For example, below \(e^{-19} k/M^2\) the number of clock levels is at most the sum of the first \(k\) coefficients of \(I\), for every integer \(k\ge1\). This is stronger than a gap bound alone. The exponents count reserving stems too. There is no factor of the volume in either comparison constant.

In the reference data space let \(E=\sum_i(1-P_i)\) be the commuting failures of the model, with the modifications for original scratch given below. For each eigenvalue \(e\) of \(E\), with its full multiplicity, form all numbers \(k_j+e\), and sort the combined list to get \(a_j\). Put
\[
 \begin{split}
 D&=\text{maximum number of conflicting neighbors},\qquad m=D+1,\\
 \rho&=\max_i\sum_{s\ne0}w_{is}^2,\qquad
 \gamma=(1-D\rho)/M^2,\qquad p=w_{\min}^2(1+\rho)^{-m},\\
 b&=p\gamma/(3L),\qquad
 g=\min\{\gamma/2,b/(32m)\}.
 \end{split}                                                     \tag{2}
\]
Here \(w_{is}\) is the path product from the root, \(w_{\min}>0\) its minimum including all stems, and \(L\) bounds both the sum of norms of local readout and return terms and the corresponding sum in the data frame. See [exact constants](results/r2_constants.json). For \(H\) in this sector one has
\[
 \boxed{\quad
 \tfrac12\min\{e^{-19}/M^2,b/(16m)\}\,a_j
 \le\lambda_j(H)\le
 \max\{2(1+M)(1+2M)e^{19},32\}\,a_j .\quad}                         \tag{3}
\]
The full-space gap is at least \(g>0\). Section 5 extends the spectral bounds to all number, consistency and unmatched sectors. Section 6 gives an exact gap and an integer ladder in a modified Hamiltonian. Section 7 treats the separate domain-wall variant. In (3) the ordering can interlace different data sectors. Only for the older clean construction is there a direct decomposition into individual syndromes without the comparison.

The proof of (1) is a comparison by continuous change of the fugacity of a hard-core gas. A commutator removes the extensive variation of the vacuum. The bounds use only the local closed-neighborhood weights and independence numbers. They hold without regular lattices, including arbitrary induced subgraphs of the conflict graph defined next.

## 2. From a tree walk to a hard-core gas

Use a vertex \(i\) of an auxiliary graph for each nonroot position of a particular clock. Two vertices conflict if they belong to the same clock or require ownership of the same physical reservation. Write \(N_i\) for the **closed** neighborhood, \(z_i=w_i^2\), \(\mathcal I\) for the independent sets, and \(F(S)=\{i:N_i\cap S=\varnothing\}\). An independent set specifies all positions, including a root for each clock not represented, and ownership is determined. Two useful bounds are
\[
    d=\max_i\sum_{j\in N_i} z_j\le\tfrac12,\qquad
    \max_{i,\ S\in\mathcal I}|N_i\cap S|\le 7.                    \tag{4}
\]
Indeed each closed neighborhood is covered by the clock's own clique and at most six reservation cliques. In a triangle the other two cells have the other two roles. With \(l\) reservations, \(l=3\) or 6, the closed weight is bounded by \(\rho+2\sum_{k=1}^l\sum_{s\ {\rm past}\ k}w_s^2\), since each role occurs twice in neighboring cells. The depth of reservation \(k\) is \(k+\lfloor(k-1)/2\rfloor\). For the old clocks take \(r=1/4\), for the new three-reservation clocks \(r=1/3\). Each tree has exactly one position at each of depths 0 through 3 and weight \(r^4\) from depth four onward. A two-shell intermediate design with six reservations uses \(r=1/4\). The largest bounds from (4) for the reported final walks are \(5553/16384\) at six reservations and \(3176/6561\) at three. In particular \(D\rho<1\) as well. Deleting choices only improves the estimates.

In the computational basis indexed by \(S\in\mathcal I\) define the real symmetric matrix \(H(t)\) for \(0\le t\le1\) by its quadratic form
\[
     \sum_{S,\ i\in F(S)}|\psi_{S+i}-t\sqrt{z_i}\psi_S|^2 .
\]
Here \(S+i\) denotes adjoining \(i\). This is a comparison operator only. At zero it is diagonal with entries \(|S|\). At one it connects every allowed choice directly to its root. Its unique normalized zero vector is
\[
    \Omega_S\ \propto\ t^{|S|}\prod_{i\in S}\sqrt{z_i}.
\]
For \(t>0\) use \(\psi_S=\Omega_S f_S\). The conductance of an edge is \(\Omega_{S+i}^2\). At \(t=1\) the actual tree walk has the same measure and its conductance on a parent-child edge is the child's mass. On every fixed exterior configuration the allowed locations form a rooted subtree. The root-to-child difference is a sum of at most \(M\) tree differences, and each edge has at most \(M\) descendants with weights no larger. Conversely bound a tree difference by the two differences from the root, using the same monotonicity. Thus
\[
      M^{-2}H(1)\le K\le 2(1+M)H(1).                           \tag{5}
\]

## 3. Controlling every eigenvalue as \(t\) changes

All functions below are on a finite independent-set space. Conjugating \(H(t)\) by its positive vacuum gives the positive generator
\[
 (\mathcal L f)(S)=
 \sum_{i\in S}(f(S)-f(S-i))+
 t^2\sum_{i\in F(S)}z_i(f(S)-f(S+i)).
\]
Solve
\[
   \mathcal L g=|S|-\mathbb E_{\Omega^2}|S|
\]
with any fixed additive normalization. This is well defined by connectivity and detailed balance. Write \(h_i(S)=g(S+i)-g(S)\) for \(i\in F(S)\) and \(h_{ij}=\nabla_j h_i\) on the common domain for compatible \(i,j\). Write \(\mathcal L_i,\mathcal L_{ij}\) for the same generator with \(N_i\) or \(N_i\cup N_j\) deleted. Taking one and then two discrete differences gives
\[
 (1+\mathcal L_i)h_i=1-t^2\sum_{k\in N_i\cap F(S)}z_k h_k,       \tag{6}
\]
\[
\begin{split}
 (2+\mathcal L_{ij})h_{ij}
  =t^2\bigg(&\sum_{k\in N_i\cap N_j}z_k h_k
   -\sum_{k\in N_j\setminus N_i}z_k h_{ik}
   -\sum_{k\in N_i\setminus N_j}z_k h_{jk}\bigg),               \tag{7}
\end{split}
\]
where all sums in (7) also require \(k\in F(S)\). For example in (6) the new death term is \(h_i\). Exactly the births in \(N_i\) disappear, accounting for the extra sum. In the next difference the births in both neighborhoods disappear from that sum, giving the positive intersection term.

For a positive generator of this form \(\|(\alpha+\mathcal L)^{-1}\|_{\infty\to\infty}\le1/\alpha\) by the maximum principle. Set \(A=\max_i\|h_i\|_\infty,\ B_{ij}=\|h_{ij}\|_\infty\), with \(B_{ij}=0\) on incompatible or equal vertices. Define
\[
   B=\max_i\sum_j z_j B_{ij},\qquad C=\max_{i,\ S\in\mathcal I}\sum_{j\in S}B_{ij}.
\]
Equations (4) and (6) give \(A\le(1-t^2 d)^{-1}\le2\) and \(\|h_i-1\|_\infty\le t^2 d A\). From (7),
\[
  2B\le t^2(d^2 A+2dB),\qquad
  2C\le t^2(7d A+7B+dC).
\]
For the first inequality interchange the \(j,k\) sums using the bound on the weighted neighborhood of \(k\). For the second, at most seven occupied \(j\)'s see \(k\). The last term first fixes \(k\in N_i\) and sums \(B_{jk}\) on an independent set. Consequently
\[
                    B\le t^2/2,\qquad C\le7t^2.               \tag{8}
\]

Define a real skew matrix by \(Z_{S+i,S}=\sqrt{z_i}h_i(S)\), its negative on reversed edges, zero otherwise. Then
\[
  (Z\Omega)_S/\Omega_S=(\mathcal Lg)(S)/t
     =\Omega_S'/\Omega_S.
\]
It follows that \(R=H'+[H,Z]\) kills \(\Omega\). The following table gives all possible off-diagonal entries of \(R\), computed with the common lower set \(S\). Put \(l_i=\sum_{k\in F(S)\cap N_i}z_k\). Write \(h_i,h_{ij}\) at \(S\).

| Two endpoints | Entry |
|---|---|
| \(S,S+i\) | \(\sqrt{z_i}\{-1+(1-t^2l_i)h_i\}\) |
| \(S+i,S+j\), conflicting | \(t\sqrt{z_i z_j}(h_i+h_j)\) |
| \(S+i,S+j\), compatible | \(-2t\sqrt{z_i z_j}\,h_{ij}\) |
| \(S,S+i+j\) | \(2t\sqrt{z_i z_j}\,h_{ij}\) |

For the first row the diagonal difference of \(H\) is \(1-t^2 l_i\). For an exchange the product through \(S\) contributes \(t\sqrt{z_i z_j}(h_i+h_j)\). The other product, when allowed, subtracts the two gradients at their raised arguments. Two additions give the opposite difference. No states at larger distance are linked.

Since \(R\Omega=0\), the absolute quadratic form on \(\Omega f\) is bounded by the sum over unordered pairs of \(|R_{uv}|\Omega_u\Omega_v|f_u-f_v|^2\). Compare to the edge masses of \(H(t)\) as follows.

* On a single edge the ratio is at most \(2tdA\le2t\).
* Route each exchange through \(S\), using \(|x+y|^2\le2(|x|^2+|y|^2)\). Relative to the edge adding \(i\), the sum over \(j\) costs at most \(4t(dA+B)\le6t\).
* For two additions use both orders with equal weights and the same path inequality. Even charging each order in full, the first edge pays at most \(4t\sum_j z_j B_{ij}\). For a last edge adding \(i\), each possible previous \(j\) is present in its lower endpoint, hence the cost is at most \(4C/t\). The total is at most \(30t\) by (8).

We have proved \(-38tH\le H'+[H,Z]\le38tH\). Solve \(V'=ZV\) from any \(\epsilon>0\) with \(V(\epsilon)=1\). Differentiating \(V^* H V\) and integrating the two form inequalities compares it to \(H(\epsilon)\) by factors \(\exp(\pm19(1-\epsilon^2))\). Min–max and finite-dimensional continuity as \(\epsilon\downarrow0\) give the ordered comparison with the diagonal \(|S|\). Equation (5) now proves (1). There is no assumption of noncrossing levels or of a closed form for a many-body characteristic polynomial.

[scripts/r2_clock.py](scripts/r2_clock.py) checks (6), (7), transport, all entries of the table and the edge charges on a graph with unequal activities, overlapping triangles and cross edges. It solves rational linear systems only. The proof above is independent of these finite checks.


## 4. Readouts, return bonds and the gap

In a legal configuration, a data-bearing step is past every reservation. Use inverse path transport on the tree, omitting the closing edges. The original A11 branch relabeling and A12 scratch construction are as in [MODEL.md §§1–2](MODEL.md). In the shorter models, two cells simultaneously transforming shared data can only act diagonally on a common exterior control. Thus the products are well defined, including on intermediate steps. Coloring the bounded overlap graph realizes the position-controlled transformations by a finite-depth local unitary. They can be extended on a cell by the identity outside its one-particle subspace. The tree becomes \(K\otimes1\). The remaining positive terms \(Y_i\) are the transported tests at specified locations and any closing edges from an endpoint back to its anchor with the path holonomy. Write \(S_i\) for the sum of the corresponding data failures, using \((1-U)^*(1-U)\) for a return with product \(U\).

For the old A11, \(S_i\) is the sum of the star and face failures. For the old A12 fix the initial scratch digits after undoing transport. They commute with the pulled-back tests by §4 of MODEL.md. In a clean cell use \(1-P_i^{\rm Fib}\). In a dirty cell replace the reference failure by the identity. Its root penalties in \(S_i\) sum to at least one, even though the pulled-back data condition there can be arbitrary. One may sum over scratch assignments in the ordered lists. For A20, A21, A23 and A27 use the references of §6 of MODEL.md. In every case
\[
       E/16\le\sum_i S_i\le 16E.
\]
Furthermore \(Y_i\) kills the entire clock tensor factor times \(\ker S_i\) **except for a loop return**. A loop return contains a scalar endpoint difference even for trivial holonomy. For this reason one needs a tree-path estimate in the upper bound of (3) for A21, as detailed below.

For any block of clocks conditional on an exterior configuration, \(K_{\rm block}\) has its conditional vacuum projector \(\Pi\) and gap at least \(\gamma\) of (2). To recall the proof, each resampling distribution puts mass at least \(1/(1+\rho)\) on its root. Changes at one neighbor have total variation distance at most \(\rho\). Couple updates at common rate-one clocks by maximal coupling. Summing the expected Hamming distance derivative gives contraction at rate \(1-D\rho\). A nonconstant eigenfunction of the finite heat bath cannot decay more slowly, by taking two initial states on which it differs. The heat-bath form is the sum of conditional variances. Each is bounded by the squared distance to the root value, then by \(M^2\) times the conditional tree form by (5). These arguments allow all the induced restrictions used here, since roots stay available.

For a specific check use the block of that cell and all its conflicting neighbors. Once all neighbors are at their roots, the specified position is available regardless of the outside configuration. The conditional probability of any one required position together with those roots is at least \(p\) of (2), by bounding the block normalization by the unrestricted product. For a loop, the anchor and endpoint have identical weights and reservations, and the entire loop has ratios one. Evaluation on the conditional vacuum gives
\[
             \Pi Y_i\Pi\ge p\,\Pi S_i .
\]
This is a fiberwise statement with exterior positions fixed, so no commutation between distinct tests is necessary. For \(f\) arbitrary, splitting into \(\Pi\) and \(1-\Pi\) pieces and using \(\|Y_i\|,\|S_i\|\le L\) gives
\[
 \langle S_i\rangle_f
 \le (2/p)\langle Y_i\rangle_f+
           (2L/p+L)\|(1-\Pi)f\|^2 .
\]
It follows that \(b S_i\le K_{\rm block}+Y_i\). In the sum, each kinetic term occurs at most \(m\) times. Using \(H\ge K\) as well yields
\[
   H\ \ge\ \tfrac12 K + b E/(32m).                           \tag{9}
\]
Since the reference terms commute and have a common zero, (9) proves the lower bound of (3), the stated kernel and the sharper gap \(g\) in the matched sector.

For the upper bound ordinary position tests are at most their data failures. A return from \(v\) to \(u\) satisfies
\[
 \|f_v-U f_u\|^2
 \le 2\|f_v-f_u\|^2+2\|(1-U)f_u\|^2.
\]
Here \(f\) denotes **amplitudes**. The first term is at most twice the length of the path between the endpoints times its tree energy, since all intervening weights have ratio one. This argument uses the same exterior configurations at each point of the branch. The A21 paths are disjoint in edges, of length at most nine from the anchor. Consequently a valid common upper operator bound is
\[
          H\le (1+2M)K+32E.                                \tag{10}
\]
For models without returns one can use \(K+16E\). With the ordered upper constant specified in (3), (9)–(10) and min–max prove the comparison. In particular one must include the scalar cost of a return even when the gauge test succeeds.

## 5. Unmatched locations, wrong ownership and all particle numbers

Here is a prescription for **two-sided bounds on every spectral index** of the full tensor product. It also makes clear which noncommuting pieces are lost in the bounds.

1. Fix the particle numbers and signed ownership differences of §1 of MODEL.md. These commute with the full walk, since any change in a past-count is accompanied by exactly the same change in its owner's indicator. Let \(w\) be the sum of their charging and consistency energies. Mark the cells \(B\) with wrong number or any nonzero difference assigned to that cell. Then \(|B|\le w\). Temporarily remove the kinetic terms and readouts of \(B\). All removed terms are positive and their total norm is bounded by \(c_0 |B|\), where \(c_0\) may be taken to be twice the largest number of elementary positive kinetic and test terms in one cell, counting each projector separately. Thus this cut is an operator comparison in the original conserved sector. It does not impose another Gauss law.
2. After the cut, freeze the marked clocks in their position bases, including all occupancies. Omit inconsistent choices. On each triangle, the ownership bits of marked cells are now fixed by their past-counts and signed differences. They must be 0 or 1 with sum at most one. An occupied triangle removes the corresponding choices of the remaining clocks. All their other mutual exclusions are unchanged. Unmarked clocks can retreat to the root. Triangle labels are fixed by each surviving configuration. This describes a direct sum, with one copy per allowed frozen word, even when marked cells originally contained many particles.
3. In the original A11 construction separate any unmatched readout locations by the controlled relabeling of §2 of MODEL.md. They are immobile and cost at least one each. They hold all their reservations. Call their set \(B'\), and put \(W=w+|B'|\). A matched and an unmatched branch for the same test cannot mix after this relabeling. A potentially noncommuting term at another cell touching the same data is either removed or blocked at the reservations. This justifies the extra direct sum **after** the cut. Discard the bounded residual energy at the unmatched positions above one when forming the lower comparison. There is no \(B'\) for the shorter models.
4. For the remaining clocks retain all allowed prefixes of their trees. The allowable nonroot choices form an induced subgraph in §2. Do the same transport as before. For safety retain in \(E_{\rm int}\) only reference checks at graph distance greater than two from \(B\cup B'\), using the original conflict graph. Retain all data, including the unconstrained factors, for counting multiplicities. For old A12 split the remaining scratch sectors as above. The lower bound uses only blocks whose centers have distance at least two, so every reservation needed by the center is available when the block is at root. For A23 and A27 the extra vertex guards used by an interior face are within one step. Thus the argument of (9) works with \(E_{\rm int}\). Other surviving checks may be dropped for the lower bound. For the upper bound there are at most \(m^2(|B|+|B'|)\) excluded centers, each of bounded norm. The operator (10) applies on the interior.

In each of these direct summands form the list \(W+k_j+e\) with the restricted independence polynomial and the full multiplicity list of \(E_{\rm int}\). Combine **all** summands before sorting or using min–max in the original sector. If \(a_j^{\rm full}\) is the resulting list, a common choice is
\[
 \begin{split}
 c_-\,a_j^{\rm full}&\le\lambda_j(H_{\rm full})
                  \le c_+\,a_j^{\rm full},\\
 c_-&=\tfrac12\min\{e^{-19}/M^2,b/(16m)\},\\
 c_+&=2(1+M)(1+2M)e^{19}+32+1+c_0(2+m^2).
 \end{split}
\]
Indeed the removed operator has norm at most \(c_0 |B|\) on its fixed number and ownership sector, absorbed by the scalar \(w\). The remaining omitted local terms are bounded by the stated multiple of \(W\) in the post-cut summands. No assertion of simultaneous diagonalization of the original marked cells is used. Sectors with \(w\ne0\) or an unmatched readout cost at least one, so the full gap also obeys (2). In particular the original stochastic reductions now have all-index bounds in every clean syndrome and a full-space extension.

The reference multiplicities can be specified without spectral calculations. For each joint string of successes and failures take the trace of the product of the corresponding commuting projectors and complements. This is a finite tensor contraction. For the clock list count independent sets by size, for example by deletion of a vertex or its closed neighborhood. Neither prescription asserts polynomial running time. The inequalities locate entire energy scales. They are not an exact list of level spacings.

## 6. Exact bottom levels for a change of one onsite coefficient

Replace the charging square by
\[
       f_\mu(N)=(N-1)^2+(1-\mu)(N-1),\qquad 0<\mu<g .
\]
This adds only single-site energies and a constant. It has values \(\mu,0,2-\mu\) at \(0,1,2\), and increases thereafter. All terms remain nonnegative. Any nonideal number configuration costs at least \(\mu\), and the perfect-number sector has gap at least \(g\). One missing clock with the others in their legal scalar vacuum, all target checks passed and inverse path transport applied, has energy exactly \(\mu\). Thus
\[
                      \mathrm{gap}=J\mu
\]
for all six variable-occupancy walks of §§1–5, uniformly in the system size. There is no added decoupled spectator spin. The missing constraint is a real puncture, possibly carrying vacuum charge. This result is not a determination of the lightest nontrivial anyon mass.

For A11, A12, A20 and A21 more is true. In any subset of occupied cells, with all other clocks absent, (9) applies with **all present** reference checks. Their local kernel comparisons require no omitted vertex guard from a neighboring cell. Remove the absent clocks from the gas and condition all other blocks in the same way. The bound \(g\) is unchanged, since available choices can only increase on removing the holes and the original bounds were uniform. The entire spectrum strictly below \(gJ\) is then \(k\mu J\) for integers \(k\) with \(0\le k\le\#\mathrm{cells}\) and \(k\mu<g\). At fixed holes its multiplicity is
\[
     \operatorname{Tr}\prod_{i\ {\rm present}} P_i
\]
on target data, times the free private scratch dimension at absent cells when applicable. Sum this over all sets of \(k\) holes. Dirty scratch at a present clock costs at least \(g\) in addition to the hole energy. For A23 and A27 the same integer values occur but completeness of the low list is not inferred by deleting a vertex guard. Their gap statement needs no such inference.

The change of coefficient deliberately creates a small energy via a near cancellation. The sufficient interval from (2) is extremely narrow. It fails the few-natural-scales objective. The exact gap and low ladder supplement the all-index bounds. **They do not solve the rest of the spectrum or establish full R0.**


## 7. Extension to the individually positive wall construction

The number-sector prescription of §5 concerns the one-excitation models. For the optional construction in §8 of MODEL.md there is a different conserved partition. For each cell take the diagonal indicator that the word satisfies its list, boundaries and bridges and that its three own reservation indicators match the stem. The check uses only the indicator of **this** cell on each triangle. The local moves preserve the good words, hence also their complement by Hermiticity. Another cell can only change a free triangle to or from its own label. It cannot change this cell's indicator. All these indicators commute with the Hamiltonian.

First suppose all cells are good. Replace the A32 gate forms by their two-edge trees and keep just the flag edge at \(a\), as in MODEL.md. The omitted two flag links per triple are scalar following transport. Each has a path of length three through the retained flag edge with equal weights and identical exterior availability. Thus the kinetic energy including those links is at most seven times that of the spanning tree. Together with the A32 form bound this gives
\[
        (K+Y)/3\ \le H_{\rm wall}\le 21(K+Y)
\]
in the transported frame, with \(Y\) the same individual tests. The first five edges now have ratio \(1/3\), with reservation depths \(1,3,5\). The largest closed activity is at most \(8413/19683<1/2\) and a closed neighborhood is covered by four cliques. The [wall constants](results/r2_wall.json) use \(M=6+8n\) for \(n\) gates. The arguments of §§2–4 apply, so (3) holds after dividing its lower constant by three and multiplying the upper by 21.

For [A37](results/r2_terminal.json) take \(M=8n+1\). The last two-edge gate has no duplicate flag links, so both inequalities still hold. For [A36](results/r2_blockade.json) take \(M=5+4n\). There are no duplicate flag links anywhere. The upper factor may be reduced from 21 to 3 and the diagonal penalty for a bad word is at least one. This includes the version using a square. In both variants the first five ratios, conditional probability argument and clique cover stay the same and the activity bound only decreases. The good-word indicator below uses the corresponding local list and endpoint rules in each case.

More generally fix the conserved set of bad cells, of size \(k\). Remove all terms assigned to them. By the local-list estimate the removed operator in this sector is between \(k/3\) and \(c_1 k\) times the identity, with \(c_1\) the maximum sum of term norms per cell. The remaining problem splits by the frozen words of the bad cells and their ownership bits on each adjacent triangle. Keep just assignments consistent with those cells being bad and with at most one owner per triangle. The other cells have good walls, possibly truncated by the specified ownerships. The interior-check argument of §5 applies unchanged to those walls. Use the list \(k+k_j+e\), where \(e\) runs over the interior reference scores and \(k_j\) is counted for the remaining cells with the restricted choices. For a common lower constant take \(c_-/3\) of §5. For an upper constant take \(21 c_++c_1(1+m^2)\), allowing for omitted checks near bad cells. Sorting over the frozen assignments before min–max is essential here too. This extension is independent of the exact chemical-potential variant, which requires a variable number of particles.

