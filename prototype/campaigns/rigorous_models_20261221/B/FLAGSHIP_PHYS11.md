# A dihedral bulk from a Rydberg doublet

Thread B · Round 21 · [B348–366](CARDS.md#round-21) · [prior art](NOVELTY.md#round-21) · [independent checker](scripts/p21_independent.py)

**B358/B361 and B363.** Use two atoms per cell. Store two binary labels in the four levels of the first. The second has a ground level and two virtual lines. One state of the first atom exchanges the costs of those lines. The interference on return then has opposite sign. A flux can use a fourth level or the other optical quadrature of the same two lines. The only drive form is a blockade-conditioned Rabi transition with two level-resolved spectators. Both spectators are adjacent to the driven cell. No six-spin term is applied.

**Result for the ideal static Hamiltonian (3).** R1 at second order, with a direct finite-coupling proof. L1 bulk \(\mathcal Z(\mathrm{Vec}_{\mathbb Z_2^3}^{\,\omega_{\rm III}})\simeq_{\rm br}\mathrm{Rep}\,D(D_4)\), \(D_4\) of order eight. On an \(L\times M\) torus in primitive periods, \(3\mid L,M\), \(L,M\ge6\), order the energies of the **full tensor product** from 1. With \(d\) the marker exclusion degree, \(\eta=0\) for the real four-level version and \(1\) for the three-level version, take
\[
 U>0,\quad U\le V\le 2U,\quad t,h>0,\qquad
 a=(d+1)\frac{4t^2+4(1+\eta)h^2}{U^2}\ \le\ \frac{11}{27}.
 \tag{1}
\]
Then
\[
 \boxed{\ E_1=E_{22},\qquad E_{23}-E_{22}>
             \frac{3}{4U}\min(t^2,h^2).\ }
 \tag{2}
\]
For \(V=U,\ h=t\) only two strength values are needed. Examples include every positive ratio through the indicated point.

| Geometry | Marker levels | Largest \(t/U\) used in this row | Gap at that point |
|---|---:|---:|---:|
| Stretched, ten neighbors | 4 | \(1/15\) | \(>U/300\) |
| Stretched, ten neighbors | 3 | \(1/18\) | \(>U/432\) |
| Regular triangular, twelve neighbors | 4 | \(1/16\) | \(>3U/1024\) |
| Regular triangular, twelve neighbors | 3 | \(1/20\) | \(>3U/1600\) |

The separation is uniform in both periods. The ground band has zero width. A local gapped path identifies the category. A scalar interacting blockade gas remains unsolved at general excitation energy. The physical price is **coherent, basis-selective conditional drives and exact kinetic blockade**. [B366](#tail) also covers the full state-independent repulsive van der Waals interaction between markers. A bare-laser realization and a gap including leakage or general tails remain open.

![Two planes of atoms, the four arms and the excited lines](results/phys11/array.svg)

<a id="atoms"></a>

## 1. Atoms, levels and drives

Use cell labels \(v\in\mathbb Z^2\), steps \(x=(1,0)\), \(y=(0,1)\), \(b=y-x\). A subscript \(u\) in a local formula denotes cell \(v+u\). Use a data layer at height zero and a marker layer at height \(1/2\) in horizontal lattice units. At in-plane position \(i x+j y\) the physical horizontal coordinates are \((i+j/2,j)\) in the stretched array and \((i+j/2,\sqrt{3}j/2)\) in the regular array. The primitive cell contains

* one \(^{87}\mathrm{Rb}\) atom \(D_v\) with four dressed states \(|p,q\rangle\), \(p,q=0,1\),
* one \(^{133}\mathrm{Cs}\) atom \(M_v\) with dressed states \(0,+,-\), and optionally \(f\).

Letters \(p,q\) designate level partitions of **one** atom. \(Z^p=(-1)^p\), \(X^p|p,q\rangle=|1-p,q\rangle\), and likewise for \(q\). Write \(n^\mu_v=|\mu\rangle\langle\mu|\), \(n_v=1-n^0_v\) on the marker. A marker transition is dark when any other occupied marker is closer than \(15/8\) in the marker plane. Its usual PXP factor is
\[
 \mathcal P_v=\prod_{w\in N(v)} n_w^0 .
\]
For the stretched array \(4r^2=(2i+j)^2+4j^2\). The squared distances inside are \(1,5/4,13/4\) with multiplicities \(2,4,4\). The next distance is 2. The set is \(\pm x,\pm y,\pm b,\pm(x+y),\pm(2x-y)\). In the regular array \(r^2=i^2+ij+j^2\), adding \(\pm(2y-x)\). The cutoff describes the kinetic rule. There is no infinite number in (3). States with neighboring occupations remain in the Hilbert space.

### Four data operations and a local energy selector

At center \(v\) set
\[
\begin{array}{ll}
 P_v=X^p_{-x}X^q_x,  & R_v=Z^p_{-x}Z^q_x,\\[2pt]
 Q_v=X^q_{-y}X^p_{-b}(-1)^{p_{-y}q_{-b}}, &
 S_v=Z^q_b Z^p_y,\qquad C_v=(-1)^{p_0q_0}.
\end{array}
\]
Within each formula the sign on \(Q\) reads the untouched label of each of its two atoms. It is part of a signed pair transition. \(C\) is a single-atom sign, negative on just \(|11\rangle\). In particular \(P,Q,R,S,C\) at the same center are commuting Hermitian involutions. \(P\) commutes with \(R\) by two sign changes. Put \(A_v=C_v P_v Q_v,\ B_v=R_v S_v\). Neither of the latter two operators is an applied interaction.

For \(\sigma=\pm1\), let
\[
 T_{v\sigma}=t(P_v+\sigma Q_v)+i\eta h(R_v+S_v),\qquad
 T_{vf}=h(R_v+S_v)\quad\text{only when }\eta=0.
\]
A sum over \(\mu\) uses only available excited levels. The Hamiltonian is
\[
\boxed{\begin{split}
 H_0&=\sum_v\left[U n_v + V\sum_{\sigma=\pm1} n^\sigma_v
                    \frac{1-\sigma C_v}{2}\right],\\
 H&=H_0-\sum_v\mathcal P_v\sum_\mu
        \left(|\mu\rangle\langle0|_v T_{v\mu}
                     +|0\rangle\langle\mu|_v T_{v\mu}^\dagger\right).
\end{split}}\tag{3}
\]
The two values of the doublet energy are \(U\) and \(W=U+V\). All \(f\) excitations cost \(U\). The second term of \(H_0\) is an ordinary pair shift between specified level sets. The drive is a **sum** over arms. A single transition uses only one pair of data atoms besides the blockade factor. There are six arm addresses per cell in the real version and eight in the complex version before resolving level partitions.

### Meaning of one conditional type

A precise primitive is \(\mathcal P_v(e^{i\phi}|\mu\rangle\langle0|_v+\mathrm{h.c.})\) restricted to chosen level subsets of two neighboring data atoms in a specified local basis. Equivalently give the Rabi line opposite phases on even and odd signs of two level partitions. This is one PXP-type drive, with two distinguished controls in addition to the common kinetic blockade. Counting all projectors, a resolved term can touch \(d+3\) atoms. The two- or three-active-atom convention here uses the explicit blockade allowance in the brief.

| Arm | Spectator bases on the two atoms | Relative amplitude sign |
|---|---|---|
| \(P\) | \(X^p\) west, \(X^q\) east | product of the two eigenvalues |
| \(Q\) | \((Z^p,X^q)\) at \(-y\), \((X^p,Z^q)\) at \(-b\) | product of the X eigenvalues times \((-1)^{p_{-y}q_{-b}}\) |
| \(R\) | \(Z^p\) west, \(Z^q\) east | product of eigenvalues |
| \(S\) | \(Z^q\) at \(b\), \(Z^p\) at \(y\) | product of eigenvalues |

Even the \(Q\) table needs only two disjoint partition choices. For \(p_{-y}=0\) use the sign of \(X^p\) on the second atom, and for \(p_{-y}=1\) use that of \(X^p Z^q\). Multiply by the first atom's \(X^q\) sign. This gives \(Q\) by the two orthogonal projectors on \(p_{-y}\), with unit matrix elements. There is no physical CCZ pulse, extra ring or adjustable \(1/\sqrt2\) coupling. With projector pairs of definite signs the rows require respectively 4, 8, 4 and 4 subset addresses per use. This amounts to 32 subset addresses for the real model or 40 for the complex model per cell before parallelization, with at most four strengths. In the \(P,Q\) computational basis the same terms are a marker transition accompanied by two toggles, including pairing as well as exchange.

**Platform and scope.** Use offset tweezer layers with microwave/Raman-resolved hyperfine states and Rydberg dressing. A common detuning gives \(U\). A short vertical state-selective van der Waals shift gives \(V\) for the two unlike partitions in (3). The optical phases set the signs, including the quadrature \(i\). For \(t,h\) the intended mechanism is a parity-conditioned Rabi line. Resolve the allowed control subsets by blockade or differential dipolar shifts, address the two parities with phases differing by \(\pi\), and select the bright/dark superpositions for an X read by Raman dressing. The common Cs blockade suppresses a line when another marker is occupied. The X and Z bases here are **interaction-dependent**. A single global rotation cannot turn (3) into classical density controls. [Guo et al.](results/phys11/2405.19564.txt), [Rej et al.](results/phys11/2601.06665.txt), [Lienhard et al.](results/phys3/2001.10357.txt) and [Wang et al.](results/phys11/2612.14627.txt) motivate parts of this prescription.

For clarity, one algebraic way to test a single channel is to conjugate a blocked marker Rabi drive by a conditional \(\pi\) phase \(e^{i\pi n^\mu_v d_j}\) for each negative partition \(d_j\). The drive acquires exactly \((1-2d_1)(1-2d_2)\). For a selected subset, the half sum or difference of the conjugated and bare drives selects the positive or negative sector. The two disjoint \(Q\) choices above use that identity on the idle label. This is an implementation check for individual terms by pair shifts and on-site rotations. A sequence of conjugations and short drives would in general have finite-step errors. The theorem assumes the **static sum** of resolved conditional Rabi terms. It assumes independent channel selection, exact darkness in the blocked sector, and cancellation or absence of stray spectator shifts, unwanted flips and tails except as in §10. It does not treat the errors of an optical elimination or of a finite pulse cycle. All dimensions count retained dynamical levels. No additional atom or clock occurs in the spin model.

<a id="return"></a>

## 2. What returns in two steps

Let \(\Pi_0\) project onto empty markers, with every data state free. This is precisely the zero manifold of \(H_0\) with gap \(U\). The drive has zero compression and exactly one occupied site after the first step. It cannot return through another site. Within the intermediate state the two cost projectors on \(C_v\) commute with the arms at \(v\). Sum over the two physical \(\sigma\)'s. One costs \(U\) and the other \(W\). For the complex version, the products between the real and imaginary pieces cancel because the two pieces commute. Suppressing the empty markers,
\[
\begin{split}
 H^{[2]}_{\rm eff}=-\sum_v\bigg\{&
  2t^2\left(\frac{I+A_v}{U}+\frac{I-A_v}{W}\right)
   +2h^2\left(\frac1U+\frac{\eta}{W}\right)(I+B_v)\bigg\}.
\end{split}\tag{4}
\]
This is the exact second-order coefficient with the drives included. At \(V=U,\ h=t\), it is \(-t^2/U\) times \(5I+A+2B\) or \(6I+A+3B\) per cell. On the two words related by the four toggles, \(A\) is the off-diagonal Pauli matrix times \((-1)^{p_0q_0+p_{-y}q_{-b}}\). The sign changes without changing any of the four toggled labels. Reusing the plus level with real \(R+S\) in place of a separate flux level fails already on the all-zero column. [Individual paths](results/phys11/cell.log) · [formal inverse-gap coefficients](results/phys11/returns.json).

This calculation involves one marker, the data atom under it and its six data neighbors. [The first checker](scripts/p21_cell.py) sums the paths with Gaussian-integer numerators, keeping both drive variables and the two reciprocal costs separate, on all \(4^7\) columns of each model. [The second](scripts/p21_independent.py) starts from the level-resolved X characters, a Bell pair for the two commuting west/east parities and independent Z labels. It checks all \(2^{10}\) active lines per model. A local expansion alone would not imply a thermodynamic gap. Sections 4–6 control the entire Hamiltonian.

<a id="rank"></a>

### Why use a quadrature on a qutrit?

Here is a sharp restriction on this choice of four arms. Allow real coupling vectors \(p',q',r',s'\) on an arbitrary excited space and any real positive inverse-cost form \(G_C\) depending on the central sign. Keep the four vectors independent of \(C\). For each \(C\), the four arm eigenvalues can take all sixteen sign patterns, as seen in the Bell test. Therefore all six pair characters have separate coefficients in the return. To switch the sign of \(\langle p',q'\rangle_{G_C}\), the two star vectors must be linearly independent. This kills a one-line proposal even with arbitrary positive state-dependent cost. Vanishing mixed terms require both flux vectors to be orthogonal to their span at each \(C\). Nonzero flux requires at least three real excited directions. B358 saturates this count. For complex couplings the condition concerns **real parts**. B363 places both flux amplitudes in the imaginary quadrature, using only two excited levels. These bounds concern the displayed return in the four-arm family.


<a id="lattice"></a>

## 3. Three square complexes in one array

Give each cell \(v=(i,j)\) the auxiliary color \(i-j\bmod 3\). A label \(p_v\) is the edge between \(v+x\) and \(v+b\). A label \(q_v\) is the edge between \(v+y\) and \(v-x\). The physical coefficients never use colors. Each color has square combinatorics with forward steps
\[
 u=b-x=(-2,1),\qquad w=x+y=(1,1).
\]
They span the index-three color-preserving lattice. Each site has an outgoing \(p\) and \(q\) at \(-x\) and \(x\), respectively. \(P\) toggles these two. \(Q\) toggles the two incoming edges at \(-y,-b\), reading the other label at each site. \(B_v\) is the Z boundary of the square \(v,v+u,v+u+w,v+w\). In particular, \(A\) is a signed star. At each data atom the two labels have **different colors**.

All \(B\)'s commute with all stars by even boundary incidence. For \(A_v,A_{v+x}\) the derivative of one sign under the other flip plus the converse derivative is
\[
 q_v+p_{v-y}+p_{v+x}+q_{v+x-b}\pmod 2 .
\]
This is the exponent of \(B_{v-b}\). At \(y\) the same two derivatives both equal \(p_v\), at \(b\) they both equal \(q_v\). Opposite orientations are translates. There are no other nonzero commutators of full stars. Thus on flat data (\(B_v=1\) everywhere) the \(A\)'s commute. On curved data one must keep the flux cost. [Symbolic overlap test](results/phys11/geometry.log).

On a disk of flat data write edge bits as differences of potentials \(s\) within each color. Set \(s_0,\ldots,s_5\) at \(v+x,v+y,v+b,v-x,v-y,v-b\), respectively. The star sign exponent becomes
\[
 (s_0+s_2)(s_1+s_3)+(s_3+s_5)(s_4+s_0)
     =\sum_{j\bmod 6}s_js_{j+1}.\tag{5}
\]
This is the derivative at \(v\) of \(\sum_{\text{fine triangles }ijk}s_i s_j s_k\). Keeping the X toggles but erasing both signs gives three independent toric codes, with \(4^3\) torus states. The sign is essential. [Section 7](#category) identifies the signed ground space, including all holonomies.

### Relation to the two earlier stars

In the fine triangular notation \(d_j=(x,y,b,-x,-y,-b)_j\), let \(e_j(v)\) connect \(v+d_{j-1}\) to \(v+d_{j+1}\). Then \(p_v=e_1(v)\), \(q_v=e_2(v)\). The omitted \(e_0(v+b)\) is a diagonal of the \(B_v\) square. To restore it on flat data, initialize a zero bit per square and compute the XOR of the two edges on either path between its endpoints. This is a bounded-depth CNOT isometry. The two path values agree precisely when \(B_v=1\). Flat data now have both triangular checks. The star toggles the restored diagonals incident at its center as well. Inside the six-CZ cycle of [Iqbal et al.](results/phys/2305.03766.txt), the triangle identities \(e_0=e_2+e_4,\ e_3=e_1+e_5\) make the phase \(e_1e_2+e_4e_5\). Thus the signed ground checks agree exactly after this isometry. Restored diagonals are proof variables.

[D262 §§1–2](../D/FLAGSHIP_PHYS9.md) keeps those bits dynamically and excites two triangle checks. Here the zeroth-order data space contains **every rhombus curvature**. Both the star and the flux first occur at order two. Dressing by a marker is exactly removable in the ground sector, and the two versions use the same geometry.

<a id="frame"></a>

## 4. Removing the virtual transitions from the data

Within the independent sets of occupied markers the following is an exact change of basis. At one center use the joint spectral resolution of \(P,Q,R,S,C\). In a joint line, order the occupied doublet by cost, first \(\sigma=C\), then \(\sigma=-C\). Remove the phases of the drive coefficients by rephasing excited states, using phase 1 on a zero coefficient. In the real model, rotate the two equal-cost levels (the first one and \(f\)) to put the whole transition vector into the first. Complete the rotation by any orthogonal vector, using identity at a zero vector. Leave the empty state fixed. Call the resulting unitary \(G_v\). This construction is a basis change in the proof and uses neither a programmed square root nor a microscopic multi-atom gate.

The need for blockade is algebraic. At distance one \(P_v\) changes the selector \(C_{v+x}\) on \(p_{v+x}=1\). At the next shell \(R_v\) anticommutes with \(Q_{v+x+y}\). For simultaneous occupations **outside** the ten specified directions all five generating operations of one center commute with all five of the other. This can be checked by overlapping the two six-neighbor lists. At the first shell all six translations conflict. Farther away the only conflicts are \(R,Q\) and \(S,P\), or their reverses, at \(\pm(x+y),\pm(2x-y)\). The [complete calculation](scripts/p21_geometry.py) takes each Boolean sign difference, including its constant part.

Extend \(G_v\) by applying it only if \(\mathcal P_v=1\). The gates preserve occupation. Neighboring nonidentity actions exclude each other, and the rest commute. Their product is a bounded-depth local unitary, by coloring the bounded overlap graph if necessary. When an allowed drive at \(v\) acts, every other occupied center has commuting data operations. Gates on empty markers are identity. Thus in the new basis the cost is \(U\) or \(W\), with the unused extra level of the real model at \(U\). The two nonnegative transition amplitudes are the positive square roots of
\[
 \begin{array}{ll}
 D_{v,1}=2t^2(I+A_v)+2h^2(I+B_v),& \Delta_1=U,\\
 D_{v,2}=2t^2(I-A_v)+2\eta h^2(I+B_v),&\Delta_2=W.
 \end{array} \tag{6}
\]
They depend only on \(A_v,B_v\). This statement holds even when \(A_v\) fails to commute with an adjacent star. It follows by taking the two separate squared norms before summing with inverse costs in (4). In particular every \(B_v\) is conserved in this basis.

**Full tensor product.** The set of markers having at least one occupied neighbor is invariant. Such a cluster cannot lose a member or acquire a new neighbor. A fixed nonempty set of this kind costs at least \(U\) per member, after dropping the positive \(V\)-terms there. Its neighbors outside the set are fixed empty. The remaining Hamiltonian is the same independent-set problem on the induced available graph with the full data space. In the real version any occupation of the decoupled level in the transformed independent sector also freezes that site and its neighbors, at cost \(U\). Section 5 bounds the remaining bottom by that of the scalar problem on this subgraph. Embedding its states with the deleted markers fixed empty proves that the scalar bottom on the subgraph is no lower than the full scalar bottom. These arguments do not assume that the occupation rule is an infinite-energy constraint.

<a id="intervals"></a>

## 5. Comparison by imaginary-time intervals

Write \(H_*\) for a scalar hard-core marker Hamiltonian. Its basis consists of independent sets with one flavor label per occupied vertex. A flavor costs \(\Delta_j\ge U\), and can be created or destroyed with matrix element \(-g_j\) if the neighbors are empty. The rates may depend on the site. A zero amplitude level can be deleted, treating its occupations by the frozen-site argument. Equal-cost flavors combine by an on-site rotation, with dark levels frozen in exactly the same sense. The vacuum connects the active configuration graph. Denote the bottom by \(E_*\).

For the **good** scalar comparison take the following squared amplitudes, splitting identical flavors for bookkeeping.

| Flavor | \(g_j^2\) | \(\Delta_j\) |
|---|---:|---:|
| star | \(4t^2\) | \(U\) |
| flux | \(4h^2\) | \(U\) |
| extra flux for \(\eta=1\) only | \(4h^2\) | \(W\) |

When all \(A_v=B_v=1\), (6) is exactly this problem after combining identical-cost lines. An inactive \(W\) level in the real model is handled as above. The scalar ground state is unique by Perron–Frobenius.

For an empty-to-empty imaginary-time matrix element over \([0,T]\), expand in transitions, retaining diagonal propagation exactly. Occupancy intervals \([s,s+l]\) at the same vertex or adjacent vertices may not overlap. An interval contributes
\[
 g_j^2 e^{-\Delta_j l}\,ds\,dl .
\]
The unordered integral has the usual \(1/k!\) for \(k\) intervals. Sorting endpoints gives the original ordered expansion, with unit Jacobian and no further factors. After summing flavors the good kernel is
\[
 k_*(l)=4t^2 e^{-Ul}+4h^2(e^{-Ul}+\eta e^{-Wl}).
\]
In the transformed data problem the corresponding operator is
\[
 K_v(l)=D_{v,1} e^{-Ul}+D_{v,2} e^{-Wl} .\tag{7}
\]
Indeed move a creation coefficient to its destruction through all intervening endpoints. During that interval only sites with commuting operations can act. This works also for crossing intervals. Contract each complete interval in order of its closing time and sum its label. Products for temporally separated intervals may fail to commute. We bound them by a product of norms, without claiming simultaneous diagonalization in a curved sector.

* In any fixed flux sector \(0\le K_v(l)\le k_*(l)I\). At a site with \(B_v=-1\) the flux contribution vanishes completely. In particular one can bound the norm there by the scalar kernel in which just the ordinary flux flavor is raised from \(U\) to \(2U\).
* If all \(B_v=1\), decompose simultaneously by stars. For \(A_v=-1\) the star flavor now costs \(W\ge2U\). Bound the kernel there by the good kernel with that flavor raised to \(2U\). Other sites are bounded by the unchanged kernel.

**Why this bounds the bottom even for states orthogonal to the empty markers.** Use arbitrary initial and final occupation and flavor labels on the independent graph. Complete intervals give the same estimate. Remaining boundary intervals end on a single cut or span the entire time. For a single cut there is one transition of bounded norm and \(\int_0^T e^{-Us}\,ds\le 1/U\). A spanning interval has weight at most 1. At most two boundary intervals occur per vertex. A complete interval passing a boundary endpoint in the contraction meets only commuting operators there. After the norm estimate one can discard all restrictions due to boundary intervals. Summing the finite choices and bounding the matrix norm by the maximum block norm times the number of blocks gives
\[
 \|e^{-T H_{\rm sector}}\|\le c_{L,M}\,
                  \langle\varnothing|e^{-T H_{\rm comp}}|\varnothing\rangle
              \le c_{L,M}e^{-T E_{\rm comp}} .
\]
Here \(c_{L,M}<\infty\) is independent of \(T\). Taking \(T\to\infty\) at each size proves \(E_{\rm sector}\ge E_{\rm comp}\). This also applies on the subgraphs in §4 with no detuning increment. In particular there is no assumption of a gap inside a non-Abelian excited sector.


<a id="gap"></a>

## 6. Two uniform inequalities for the scalar gas

Let \(D=d+1\), \(G^2=4t^2+4(1+\eta)h^2\). We need only that the sum of squared amplitudes per vertex is at most \(G^2\), the costs are at least \(U\), and \(a=DG^2/U^2\le 11/27\). The next arguments apply on every induced subgraph.

### Cost of detuning one line

Fix a site and a flavor with amplitude \(g>0\). For a proposed interval of length \(l\) there, the integrated weight of all intervals incompatible with it is bounded by
\[
 DG^2\int_0^\infty (l+r)e^{-Ur}\,dr = a(1+Ul).
\]
The probability that none is present is at least \(\exp[-a(1+Ul)]\). To see this, separate all intervals of a configuration into those compatible with the proposed interval and those incompatible. Drop restrictions involving the latter in the upper bound on the partition integral. The extra unrestricted sum is the exponential of their total intensity. This proof works in a finite time box and for any other detunings at least \(U\).

At a cut far from both caps, insert an interval of that flavor covering the cut. There is at most one, so its expected count is the occupation probability. In the symmetric infinite-cap limit this is the ground expectation, since the empty state has positive overlap. The measure of starts covering the cut at fixed \(l\) tends to \(l\). Thus for a variable cost \(u\),
\[
 \langle n_j\rangle_u \ \ge\
 g^2\int_0^\infty l e^{-ul-a(1+Ul)}\,dl
       =\frac{g^2 e^{-a}}{(u+aU)^2}.
\]
The bottom on the active graph is simple. Hellmann–Feynman integrated from \(U\) to \(2U\) gives
\[
 E_{\rm raised}-E_*\ \ge\
  \frac{g^2}{U}\frac{e^{-a}}{(1+a)(2+a)}.
 \tag{8}
\]
For \(g=2t\) or \(2h\), monotonicity and the cubic lower polynomial for \(e^{-11/27}\) give at least \(78454/100035>3/4\) times \(t^2/U\) or \(h^2/U\), respectively. The comparison in §5 requires just one changed line. It does not count separated defects additively.

### Gap above the good scalar ground state

Here one must exclude low modes **within** the preferred sector. Take two independent copies of the positive interval measure with empty caps. Draw a graph on their intervals, joining distinct intervals if they conflict in space and overlap in time. Each edge goes between copies. For two fixed interior time cuts at distance \(T\), exchange the copies on every component meeting the first cut. This is a measure-preserving involution, including flavors. In the unordered integral one may first fix the union of intervals and then color its components. Every proper coloring has the same weight. On the event of no component connecting the cuts, the first cut configurations are interchanged and the second ones stay fixed. In the two-copy identity for a covariance of bounded diagonal observables, the product of differences changes sign. Its absolute expectation is therefore bounded by a fixed multiple of the connection probability.

A connection contains a simple path of distinct intervals with sum of lengths at least \(T\). Its first copy has two choices, then copies alternate. The factorial density for any chosen list is bounded by the product of single-interval intensities. This follows by inserting the chosen intervals and using that the remaining restricted integral cannot exceed the unrestricted partition integral in each copy. We may ignore nonconsecutive restrictions. For the first interval the measure of starts is at most its length, and each next interval of length \(r\) has start range at most \(l+r\) after one of length \(l\). The spatial multiplicity per step is at most \(D\), **without** another factor of two.

Multiply all the weights by \(e^{m l}\), with \(m=U/160\), and extract \(e^{-mT}\). In scaled length \(s=(U-m)l\) use \(f(s)=1+12s/17\). A continuation step applied to this upper weight is bounded by
\[
 \frac{DG^2}{(U-m)^2}\int_0^\infty(s+u)e^{-u} f(u)\,du
 =\frac{a}{(159/160)^2}\left(\frac{41}{17}+\frac{29}{17}s\right)
 \ \le\ \rho f(s),
\quad
 \rho\le\frac{11}{27}\frac{29}{12}\left(\frac{160}{159}\right)^2
       =\frac{2041600}{2047761}<1.
 \tag{9}
\]
The first integral with its start-length factor, the two copy choices and the finite volume factor is finite. Summing the geometric series proves a covariance bound \(c_{L,M,F,H}e^{-mT}\) uniform in the caps, hence in the ground state. At any fixed size each basis coefficient of the scalar ground state is strictly positive. Diagonal operators applied to it span the active space. In particular, dividing any real first excited vector entrywise by the ground vector gives a diagonal observable with connected autocorrelation proportional to \(e^{-(E_2-E_1)T}\). This proves a scalar gap at least \(U/160\). No volume-independent prefactor is needed. Dark occupations and the explicitly blocked clusters have already been charged at least \(U\).

Equations (8)–(9) and the comparison give (2) once the common \(A=B=1\) space has dimension 22. Indeed \(\min(t^2,h^2)/U^2\le a/(8D)\), so \(U/160\) exceeds the right-hand side of (2). The [rational checker](results/phys11/bounds.log) also verifies the swap on 41,160 nonconnecting pairs of short site histories. The general proof uses the involution, independent of that test.

<a id="path"></a>

### A gapped path, including the endpoints

Conjugate by the gates of §4, continuously along bounded local logarithms in a fixed number of layers. Now add, with coefficient increasing from zero to \(J=U\),
\[
 H_{\rm data}=\sum_v\left(\frac{I-B_v}{2}+\frac{I-A_v}{2}\right).
 \tag{10}
\]
This is a positive comparison operator used only on the path. It kills exactly the common vacuum on the data and has gap at least 1. Indeed, curvature costs at least 1 and on the flat subspace all terms commute. Adding it preserves the bottom space and cannot decrease the gap by min–max. Keep it on and decrease both drives linearly to zero **in the transformed basis**. The change of basis is fixed along this scaling. On its data kernel the scalar bound holds uniformly, including the product vacuum at zero drive. On the orthogonal data space in the active graph, the bottom is at least the scalar bottom by §5 even without (10), and (10) supplies \(J\). Frozen sectors keep their cost by positivity. Equivalently the transformed ground vector before adding (10) is always a tensor product of the scalar ground vector with any vector in this data kernel. At zero drive one can remove residual positive detunings above \(U n\) by interpolation, since they annihilate empty markers. The endpoint is (10) times \(J\) and product-state pins.

This is a bounded-range, uniformly bounded interaction path per site on bounded-degree lattices, piecewise smooth with bounded local derivatives for any fixed starting couplings. Each segment has a size-independent isolated lowest band of fixed rank. A finite coloring for the local gates suffices uniformly, and commuting controlled gates can also be interpolated with commuting controlled logarithms. These are the finite-dimensional, finite-range hypotheses for local gapped equivalence, or for the spectral flow of [Bachmann et al.](results/papers/1102.0842.txt) on increasing compatible tori. No estimate on an extensive Schrieffer–Wolff remainder and no stability theorem for a frustrated excited block enter the proof. We use phase equivalence by a uniformly gapped local path with product-state ancillas. No finite tolerance to arbitrary hardware perturbations is inferred from the numerical value in (2).


<a id="category"></a>

## 7. Identifying the bulk, including the global constraints

### From the three complexes to a twisted gauge model

Use \(G=\mathbb F_2^3\) with coordinates \(R,G,B\) in color order and
\[
 \omega(g,h,k)=(-1)^{g_R h_G k_B}.
\]
Trilinearity proves the normalized cocycle identity. We give the map on the full flat subspaces, so the identification does not rest on the ground count or on a local disk resemblance.

Take the usual triangulated twisted double of [Hu–Wan–Wu](../NOV/refs/1211.3695.txt) on the fine triangular lattice with vertices branched in color order. A flat connection integrates locally to \(g_i\in\mathbb F_2^3\). In that local trivialization the gauged vertex move multiplies by the ratio of the two coned cocycle weights, before and after changing its potential. To see this, cone both disks to the same extra vertex with potential 0. Fill the local vertex move by the tetrahedra swept out by the triangles meeting the changed vertex. On each triangle the cocycle identity on the cone of its swept tetrahedron trades the swept weight for the ratio of the cone weights and side faces. All side faces containing the changed vertex occur twice. Unchanged boundary faces cancel. The inverse orientation has the same sign here. This gives the flat-sector move directly from the twisted double tetrahedron rule, also across a choice of seam.

For a triangle \(i,j,k\) in color order the cone sign exponent is
\[
 (g_i)_R\, (g_i+g_j)_G\, (g_j+g_k)_B .
\]
In the derivative, the three expanded terms depending on at most two vertices cancel across edges. For example both terms supported on \(i,j\) occur on the two incident triangles with that ordered color edge. The remaining term is \(s_i s_j s_k\) with \(s_i=(g_i)_R,\ s_j=(g_j)_G,\ s_k=(g_k)_B\). Consequently each vertex has two bare potential toggles in its other components. Toggling the component of its own color gives (5). This phase is independent of the additive ambiguity in the local potentials, as its edge expression shows.

For the precise change of edge registers, do the following separately in each component \(c\).

1. Keep the value on each edge of the \(c\)-square graph by summing the fine \(c\)-connection on a two-step path. Assign each other vertex \(i\) a neighboring vertex \(a(i)\) of color \(c\) by a fixed local rule. Use \(a(i)=i\) at color \(c\) and keep one additional bit \(\tau_i\) on each non-\(c\) vertex, the value from \(a(i)\) to \(i\).
2. Recover a fine edge \(ij\) by \(\tau_i+\tau_j\) plus the sum on a bounded square path from \(a(i)\) to \(a(j)\), taking \(\tau=0\) at the kept vertices. Choose paths in a common local lift to the plane. Their lengths are bounded since the square steps span the color lattice and there are only finitely many displacements. The paths around a fine triangle close on the cover. The same is true for the fine paths around a coarse face. Flatness on either side therefore implies flatness on the other, and the composites are identity on flat cochains. This construction works in every holonomy sector. It never sets a noncontractible period to zero.
3. These binary maps give a local isometry by computing the output into zero ancillas with bounded-range CNOTs and uncomputing the input using the reverse formulas. The bounded congestion permits constant depth. A bare toggle at a discarded vertex toggles just its \(\tau_i\). Imposing all such gauge checks puts those bits in \(|+\rangle\). A retained toggle also flips the \(\tau\)'s assigned to it, which act trivially on this product state. Its remaining action on the square edges, with (5), is exactly \(A_v\).

Thus the code kernel tensored with product states equals the fine twisted double ground space after a bounded-depth local circuit. For a positive parent on the fine side one can gate each vertex projector onto flatness on the incident faces. Curvature is preserved, costs at least one face penalty, and on the flat subspace the twisted vertex moves represent the gauge transformations. This gives a gapped parent with the usual kernel. With the added product pins, both parents after comparison are positive with the same kernel and uniform gap. Their convex interpolation has at least the smaller gap by the operator inequality on the common orthogonal complement. These ancillas prove stable phase equivalence. They are absent from (3).

### Rank and quantum dimensions

Each color square graph is a connected torus with as many faces as vertices. There are \(2LM\) binary edges in total and \(LM-3\) independent face checks. The image of vertex toggles has rank \(LM-3\) as well. Hence flat orbits are labeled by \(g,h\in G\), the two holonomies. A signed orbit supplies one invariant line precisely when the three global toggle relations have positive sign.

In the twisted gauge model the sign of a constant transformation \(k\) at fixed \(g,h\) is the closed time-cylinder amplitude with those three periods. Equivalently glue the two ends and triangulate a fundamental cube by the six orderings of the coordinate steps. Flat edge sums give the alternating product of \(\omega\) on their permutations. Internal triangulation changes leave the product invariant by the cocycle identity. This gives
\[
 (-1)^{\det_{\mathbb F_2}(g,h,k)}.
\]
It is trivial for every \(k\) exactly when the first two periods are dependent. There are \(8+7\cdot2=22\) admissible pairs. [Direct lattice test](results/phys11/independent.log) multiplies the actual signs independently on all 64 representatives on each of five tori. No quotient by an extra redundant charge is taken.

For fixed flux \(g\), the slant factor is
\(\alpha_g(r,s)=\omega(g,r,s)\omega(r,s,g)/\omega(r,g,s)\).
Its commutator has radical \(G\) for zero flux and \(\{0,g\}\) otherwise. The twisted group algebra has center supported exactly on that radical. In the latter case the central idempotents split the regular algebra into two equal four-dimensional simple blocks (the nonidentity central basis element has trace zero). This gives eight dimension-one objects and fourteen dimension-two objects, total squared dimension 64. In particular the non-Abelian objects are in the **bulk**.

### Why the untwisted dihedral double

There is a direct Morita calculation fixing the convention. Write group elements as \((i,x)\in\mathbb F_2\times\mathbb F_2^2\), let \(\lambda(x,y)=x_1 y_2\), and take the subgroup algebra \(L=\bigoplus_i(i,0)\) inside \(\mathrm{Vec}^{\,\omega}_G\). Its restricted associator is trivial. This is a connected separable algebra over \(\mathbb C\) by the usual subgroup average. A simple \(L\)-bimodule \(M_{a,x}\) has vectors \(e_i\) of degree \((i,x)\), regular right shift by \(k\) and left shift with sign \((-1)^{ak}\). Indeed the right action identifies the two graded fibers on a coset and the remaining left/right difference is a representation of \(\mathbb Z_2\). This exhausts the simples. On balanced products use
\[
 e_i^{a,x}\otimes e_j^{b,y}\ \longmapsto\
 (-1)^{bi}\,e_{i+j}^{\,a+b+\lambda(x,y),\,x+y}.
\]
Moving a subgroup element around the two factors gives precisely the extra \(\lambda\) from the original associator. The maps balance, intertwine both shifts and have trivial new associator, also seen on the degree-zero-in-the-first-slot vectors. The two coordinate lifts are involutions with nontrivial central commutator and product of order four. This dual category is \(\mathrm{Vec}_{D_4}\). Morita invariance of the braided center gives the claimed braided equivalence, for example [Naidu–Nikshych, Thm. 1.4](results/phys11/0705.0665.txt). [Hu–Wan §5.4.4](results/phys11/2007.15636.txt) use a different section and coordinates in their dihedral example. The calculation here avoids identifying cocycles by their names alone.

[Exact arithmetic](scripts/p21_category.py) checks every slant identity, balanced product, bimodule map and associativity equation above. The frozen verifier returns **PROVED** on the unbraided [pointed input](results/phys11/typeIII.spec.json), all 64 fusion rows and 343 nonunit associators. [Log](results/phys11/category.log). The braided result uses the center theorem. A full 22-object \(F,R\) table was neither supplied nor required for this identification.

<a id="screen"></a>

## 8. Scope of the low-order obstruction

**B364.** Suppose the zeroth manifold is unrestricted data in the displayed occupation basis with auxiliary atoms in a fixed product vacuum. Suppose the reduced inverse is diagonal in the data labels, with arbitrary positive blocks on the excited auxiliaries. Require the **exact** target signed code space in these data coordinates as the ground space through the order considered. Let each virtual step change at most \(r\) data atoms. A two-step reduced-inverse matrix element changes at most \(2r\) data atoms. In particular a two-body perturbation has \(r\le1\) on vacuum-to-excited steps since it must touch an auxiliary. A direct first-order pair term has support at most two as well. Arbitrary diagonal reads, complex phases and site dependence do not help.

Any two distinct words on one flat gauge orbit differ in at least four data atoms. In a color with a nonconstant applied potential their difference contains a nonempty edge cut of the square graph. Its size is at least four. For example, the dual boundary is an even subgraph, hence contains a cycle. The cover has girth four and no quotient path of length at most three can wind for the stated periods. For clarity, the cover displacement of \(a u+b' w\) is \((-2a+b',a+b')\). If \(|a|+|b'|\le3\), a period requires \(a+b'=0\), then \(|3a|\le3<L\). Edges of one color occupy distinct data atoms, even when other colors flip too.

Take a normalized uniform signed orbit vacuum. Dephasing it in the word basis leaves the expectation of **any** Hamiltonian connecting at most three changed atoms unchanged. If the vacuum were a ground state, every word in its support would individually minimize the energy. None is fixed by a four-edge star. This contradicts exact equality to the target ground space, without a frustration-free hypothesis on the proposed return. Thus \(r=2\) is necessary in this class at second order, and (3) attains it. This excludes a direct substitution of one ordinary pair coupling per virtual step. It says nothing general about another code basis, another zeroth manifold, a nondiagonal resolvent, higher orders or just the same phase.

**Other screens.** In B349 the semidirect product uses \((a,i)(b,j)=(a+(-1)^i b,i+j)\). On the uniform rotation-valued flat connection the reflection on two outgoing links changes both labels on each, and right multiplication on the two incoming links changes their binary labels. The distance-six entry of the direct average is nonzero. Two pair moves with a diagonal resolvent cannot reach it. For B350 each real stoquastic product divided by a positive virtual cost enters the off-diagonal with a minus sign. This excludes one fixed sign convention, with no claim of an intrinsic sign obstruction. In B352, the direct seven-atom count is two horizontal diagonal bits, four other targets and a separate central control. At fixed cost a product on six atoms misses at least one essential variable. This explains the usefulness of contracting the diagonals and moving the central sign into the energy.

## 9. Reproduction, novelty and smallest open step

From B run `sh scripts/p21.sh`. The driver sources the supplied theory environment, uses its Python with bytecode writing disabled, and replays the offline checks serially under Darwin time. The explicit Python exit status and self peak RSS supplement a sandbox-blocked closing clock-rate query.

| Evidence | What to inspect |
|---|---|
| [Cell](results/phys11/cell.log) and [formal returns](results/phys11/returns.json) | Physical paths including both orders and any unwanted word |
| [Geometry](results/phys11/geometry.log) | All translated overlaps, D262 support count and sign derivatives |
| [Independent](results/phys11/independent.log) | Character inversion, simultaneous parity lines, metric and signed torus orbits |
| [Bounds](results/phys11/bounds.log) | Rational comparison, activity, gap and replica swap |
| [Category](results/phys11/category.log) | Pointed input, slant radicals, bimodule tensor law |
| [Novelty](NOVELTY.md#round-21) and [search index](results/phys11/index.log) | What has already been done and depth of the comparison |

The candidate advance is the two-atom, two-return realization and its exact spectral comparison at finite couplings. The dihedral order, the CCZ derivative, the virtual interference idea and blockade quantum doubles have clear precedents. The most consequential next test is local. Demonstrate a **simultaneous** signed \(P,Q\) pair of conditional lines and the \(C\)-dependent detunings, preserving the other spectator bases and the dark neighboring sector. Then bound spurious terms including finite blockade and residual long-range shifts. The hardest assumption is independent selectivity of incompatible bases on a shared atom. A proof for (3) does not establish those controls on a specific atomic spectrum.


<a id="anisotropy"></a>

## 10. Two tests of physical sensitivity

**B365, directional variation.** In (3) use amplitude \(\lambda\) on \(P,R\) and \(\kappa\) on \(Q,S\), both strictly positive. This uses \(U,V,\lambda,\kappa\). All terms still use the same primitive. The first pair is on the two horizontal sites. The other pairs use the oblique sites. Write \(L_\pm=(\lambda\pm\kappa)^2\). The two coefficients of the interval kernel (7) at eigenvalues \(A,B\) are now
\[
  L_A+L_B,\qquad L_{-A}+\eta L_B .
\]
This follows by squaring the two amplitudes before the equal-cost rotation. Use the same coefficients divided by \(U,W\), respectively, and a minus sign for the second-order energy. At good signs,
\[
 G^2=(2+\eta)L_+ + L_- .
\]
A bad star moves a squared amplitude \(L_+-L_-=4\lambda\kappa\) from \(U\) to \(W\). A bad flux removes at least that much at low cost. Split off this one flavor in the comparison. All intervals remain positive, and the same norm argument applies in curved backgrounds. Thus (1) with \(a=(d+1)G^2/U^2\) implies \(\Delta>3\lambda\kappa/(4U)\). For example the stretched real model allows \(0<\lambda,\kappa\le U/15\) independently. This allows an actual directional mismatch. The relative phases and matching of the doublet lines are still exact.

<a id="tail"></a>

### B366, full repulsion between markers

This test addresses only the **marker–marker** tail. Keep the kinetic exclusion and the vertical and conditional couplings as specified. In the stretched model take \(V=U,\ t=h\) and add
\[
 H_{\rm vdW}=\sum_{\{v,w\},\,v\ne w} J r_{vw}^{-6}\, n_v n_w,\qquad
 0\le J\le (15/8)^6 U.
 \tag{11}
\]
Here \(r\) is shortest periodic distance in horizontal lattice units, with each unordered pair counted once. There is no truncation. \(J=C_6/a_{\rm lat}^6\) for a common repulsive coefficient of all occupied Cs states. The point \(J=U\) adds no strength value. The largest allowed \(J\) illustrates a shift of \(U\) at the kinetic cutoff. Equal, state-independent repulsion is an assumption. In particular the density term cannot by itself enforce the exact conditional zeros.

**Claim.** For \(G^2=(8+4\eta)t^2\le U^2/40\) the rank stays 22 and
\[
 E_{23}-E_{22}>\frac{4t^2}{5U}.
\]
For four levels at \(t=U/18\) this gives \(>U/405\), and for three at \(t=U/22\) it gives \(>U/605\). This holds throughout the interpolation from zero to the full \(J\). The marker change of basis preserves occupation. All scalar and operator interval sums acquire the same positive pair weights. Equation (4) is unchanged because the intermediate state has one marker. The rank statement still follows from the exact separation into the same code and one scalar ground vector. Every finite-range cutoff of (11) has the same bounds and finite-range gapped path. For the full tail the path turning it off is uniformly summable with \(r^{-6}\) decay in two dimensions. We use this explicit gapped interpolation and factorization. We do not invoke exponential locality of a finite-range spectral-flow theorem for (11).

**Shell bound.** In active independent sets all further interactions have \(r\ge 2\). Put
\(\xi=\sup_v\sum_{w:\,r_{vw}\ge2}J r_{vw}^{-6}/U\).
The infinite plane bounds the torus by choosing one minimizing image per other site. Sum \(\max(|i|,|j|)\le10\) exactly, excluding \(r<2\). For a larger shell \(n\), \(r^2=(i+j/2)^2+j^2\ge4n^2/5\), and there are \(8n\) points. The remaining contribution is at most
\[
 8(5/4)^3(15/8)^6/(4\cdot 10^4).
\]
Together \(\xi<5861/1000<6\). Frozen clusters only have additional nonnegative costs. Boundary-interval interactions in §5 can be dropped for the upper bound.

**Local penalty.** A soft pair of intervals of lengths \(l,r\) with overlap time \(s\) has weight \(\exp(-J_{vw}s)\), where \(J_{vw}=J r_{vw}^{-6}\). Inserting a proposed interval multiplies the activity of each possible other interval by a factor \(b\in[0,1]\), zero for hard conflicts. The ratio of new to old partition integrals is at least \(\exp[-\int(1-b)d\nu]\), where \(\nu\) is the original single-interval intensity. Indeed decompose \(\nu=b\nu+(1-b)\nu\), mark each interval by its part, and discard all repulsions involving the second part for an upper bound on the old integral. For the soft pairs \(1-b\le J_{vw}s\), and the integral of \(s\) over all relative starts is \(lr\). The new exponent cost is bounded by
\[
 a+(a+\xi G^2/U^2)Ul\le 11/40+(17/40)Ul.
\]
The Hellmann–Feynman argument now gives at least
\(4(1-11/40)/[(1+17/40)(2+17/40)]=4640/5529>4/5\)
times \(t^2/U\). The same method applies to a flavor raised only at one site.

**Scalar gap.** For each pair in the union of the two copies let \(b\) be its same-copy weight. Its factor is exactly
\[
 b+(1-b){\bf1}_{\rm different\ copies}.
\]
In the expansion draw a bond for the second term. At fixed bonds every proper two-coloring has equal weight, so component exchange still works. Given the two original configurations, only unlike-copy pairs can carry bonds, independently with probability \(1-b\). Their factorial densities are still bounded by products of single-interval intensities. Along an alternating simple path the integrated step bound \(D(l+r)\) becomes \(D(l+r)+\xi U lr\). This argument needs no spatial cutoff on the soft bonds.

Use \(m=U/80,\ \beta=1-m/U=79/80,\ z=(U-m)l\) and \(f(z)=1+6z/5\). The constant and linear coefficient ratios of the step bound to \(f\), writing \(c=6/5\), are bounded by
\[
 \frac{11(1+2c)}{40\beta^2}=\frac{5984}{6241},\qquad
 \frac{11(1+c)/\beta^2+6(1+2c)/\beta^3}{40c}
   =\frac{1417520}{1479117}.
\]
Both are less than one. The scalar gap is at least \(U/80\), which exceeds the claimed gap throughout this window. [Shell sum, direction polynomials and bond checks](scripts/p21_tail.py) · [log](results/phys11/tail.log). The long-range calculation does not bound data–data forces, level-dependent tails, imperfect blockade or changes in the driving bases.

