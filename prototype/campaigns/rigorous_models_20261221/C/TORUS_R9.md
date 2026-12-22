# C132–C135 · Torus transport from the signed Majorana lattice

**Question raised by REF3.** Can one get more than a new check of the abstract modular identities? Here the input to the torus calculation is the oriented skew hopping matrix, its projection and the microscopic permutation action. The calculation constructs gapped comparison paths implementing a shear and a quarter-turn. It takes a thermodynamic limit after subtracting the common area phase. In particular no Ising conformal weights or covering-space topological amplitudes are used to compute that limit.

**Answer at genus one.** The two band operators admit an explicit simultaneous basis giving the [35-state](results/r9/c98_torus.json) and [49-state](results/r9/c113_torus.json) S and framed T. All phases below are exact limiting phases. The transport before taking the limit is defined but need not have root-of-unity entries. The normalization of T in the files removes the common framing factor. The result is much more specific than an abstract match of ranks, and weaker than a direct microscopic calculation of every localized braid.

**Remaining interface with physics.** §7 states separately the general modular-liquid assumptions used to pass from these calculations to an anyon category. They include the interpretation of the geometric operations and the edge anomaly. In that framework the two *specific* amplitude inputs in [REF3](../REF3/REFEREE_C98.md) can be avoided. No theorem reconstructing all localized sectors from the spin algebra alone is asserted. Projective band matrices in an arbitrary basis by themselves do not give such a theorem.

## 1. C132 · An empty dimer with no permutation phase

Start with [C98 `1–6](FLAGSHIP_C9x.md) or [C113 `1–5](FLAGSHIP_C11x.md) with **one excitation per port and per clock**, using their actual interactions and periods. We use their proved band and gap. The operations here are diagnostic Hamiltonian paths, without a claim that intermediate comparison terms meet the body-count bound for a new model.

Undo the local clock circuit and use the rejecting projectors for the clock and the noninvariant star space as in those files. The old and new clock costs share a kernel, commute with matter and have a fixed positive lower bound on its complement. One can increase the penalties for invalid registers before restricting local terms to good incident registers. The change per bad register is bounded by a fixed incident norm sum, including along a path with summable tails. Likewise unused logical levels can be given a fixed local energy above the band. We work first with the resulting gauge-invariant space. We will bound discarded gauge sectors along the comparison as well.

A sheet has one four-state triangle at each honeycomb vertex and one spin at each of the two ports on each long link. On a triangle use **six** Majoranas \(b_a,c_a\) with
\[
 A_a=i b_a c_a,\quad C_a=i c_a c_{a+1},\qquad \prod_a A_a=1 .
\]
These realize exactly the four-state matrices. In the ordering of binary words encoding negative signs, phases at \(0,3,5,6\) can be chosen \(1,-1,1,-1\) as in the [local check](results/r9/c132_local.txt). At each port use two pairs with \(Z=i b_L p=i b_R q,\ X=i p q\), on even parity. Choose local empty modes with \(i b c=+1\) at each half-edge (p or q at a port). Graded permutation of sheets is the original spin permutation on these even subspaces.

Each nonfield contact is a matched edge between two such half-edges. There are seven per cell per sheet, including the direct contact and three on each long link. Write \(u,w\) for the two ends, in path order, suppressing the sheet permutation. Copy the eigenvalue \(s=\pm1\) of \(B=-i b_u b_w\) to a blank bit. These are commuting even operations on disjoint pairs, controlled by the original permutation transport. Indeed the spin contact is \(B\,i c_u c_w\). For fixed s the empty matched state and the new annihilator are
\[
 |\Omega_s\rangle=(1+sB)|++\rangle/\sqrt2,\qquad
 f=(c_u-i s c_w)/2,\qquad i s c_u c_w=1-2 f^\dagger f.
\]
The two states \(\Omega_s,f^\dagger\Omega_s\) span the required B eigenspace. Each endpoint parity flip changes s to \(-s\) on the empty vector, with **positive** coefficient. A flip at u negates f in the new coordinates and one at w preserves it. Every empty vector is even and the empty product is invariant under pair permutations. These identities follow by multiplying four Majoranas, including the sign in \(B\). They fix the scalar of the Fock-space lift, often lost if one uses only the orthogonal single-particle map.

The inverse operation reconstitutes those two local states and uncopies B. The endpoint even constraints have become Gauss invariance under independent binary signs at each triangle or port. Gauge-fix the signs along the cell tree (direct contact and four triangle-to-port contacts). The two remaining link matrices are signed permutations in
\[
 F=(\mathbb Z_2)^3\rtimes G,\qquad G=C_3\ {\rm or}\ S_3.
\]
The seven complex modes per primitive cell transform in seven copies of the signed permutation representation at that cell. This describes the *whole* legal, Gauss-invariant spin space, not just the band. Indeed on a tree all gauge orbits have a unique straightening when the root is fixed. Restoring gauge variables by the normalized sum over nonroot frame choices is the inverse isometry. The remaining Gauss test is the average at the root. Keeping the outer G star unprojected also works, with the binary invariances still imposed. Every operator used for the quadratic paths below is even, gauge covariant on the links, and gauge invariant after contracting its endpoints. It pulls back locally through the isometries. Inverting the copy gives operators even at each original spin site on the physical subspace, hence local spin operators without Jordan–Wigner tails. The explicit order of the f modes only fixes the graded tensor convention.

## 2. A gapped reduction to one band inversion

Use the positive orientation \(a=x-y,\ b=x+y\), a square of L by L *blocks* with two primitive cells per block. This is exactly the period lattice in the spectral proof. Take offsets \(0,x\) in a block. Straighten the x-link from offset 0 to x. The two y-links then go to blocks \(-a\) and b. The remaining x-link goes to \(a+b\), and on flat connections its value is the corresponding two-step transport. Tree fixing, inverting the first y-link, and replacing the diagonal link by its difference from this two-step product are local reversible link-coordinate changes. Flat frames are thus ordinary square-lattice flat frames, with the spare variable fixed to identity. There are fourteen complex modes per block on one sheet.

Write M for the Hermitian \(iK\) of the Majorana solution, or its unitary Nambu transform. In the Nambu pair \((f_k,f^\dagger_{-k})\) the matched reference has \(M=-\sigma_z\) and the occupied projector is the **positive** projector of M. The energy convention is ground value \(-\tfrac12\operatorname{Tr}|M|\), with quasiparticle energy \(2|\lambda|\) in units of J. Particle-hole symmetry sends \(P(k)\) to \(1-\sigma_x\overline{P(k)}\sigma_x\) at \(-k\), with an orbital identity understood.

Here are the only input invariants. At zero triangle weight turn the transverse port terms off continuously. Each open long path has the unique odd-edge perfect matching with constant nonzero Pfaffian. In the f coordinates the endpoint is the empty reference. Turn the port terms back on and count the crossings as the triangle weight t increases. After eliminating the path interiors the determinant is
\[
 (1-3t^2)^2+t^2(1-t^2)(6-2\Re(x+y+x/y))
\]
with x,y now the two Bloch phases. Only the origin at \(t=1/\sqrt3\) closes. The three Pauli derivatives in the two-dimensional real kernel have determinant \(+1/6\) in primitive momentum and t coordinates. The [check](scripts/c132_local.py) recomputes that sign. The positive projector gains Chern number +1 with convention \((2\pi i)^{-1}\int{\rm tr}\,P\,dP\wedge dP\). Folding preserves the integral by summing both preimages of momentum. Of the four real momenta on the folded torus only the origin flips its Pfaffian component. This crossing counts invariants and is **not** traversed by the gapped path.

For clarity, the following elementary homotopy argument justifies using a very simple representative. Spectrally flatten M, keeping its positive projector. On the four inversion-fixed momenta skew complex structures in the same Pfaffian component are path connected, since the space is \(O(2n)/U(n)\). Away from those points the target is \({\rm Gr}_n(\mathbb C^{2n})\), simply connected with \(\pi_2=\mathbb Z\) measured by the first Chern number (use the unitary-group fibration). Triangulate the quotient pillowcase with the four branch points as vertices and lift. After matching the vertices extend the homotopy over the edges, choosing one per free pair. Each obstruction on a face prism is an integer. Partner faces have equal integers, since inversion preserves orientation and complex conjugation and complementation each reverse \(c_1\). Their full sum is the Chern difference, by cancellation of the side cylinders. Changing the homotopy on a free edge by a sphere transfers one integer between the adjacent quotient faces. A dual spanning tree therefore kills all obstructions when the difference is zero. This gives an equivariant homotopy, smoothable relative to the ends by matrix approximation, symmetry averaging and taking the nearby spectral projector. On the compact parameter interval smooth Bloch data have uniformly rapidly decaying hopping amplitudes. This argument avoids inferring homotopy solely from an unqualified integer stable index.

Keep thirteen empty orbitals. In a small momentum disk take \(\lambda_\tau=k_y-\tau k_x\), with \(\Im\tau>0\). At \(\tau=i\) use the normalized occupied column
\[
 (v(|\lambda_\tau|)e^{-i\arg\lambda_\tau},\,u(|\lambda_\tau|))^t,\qquad
 u^2+v^2=1,
\]
where real nonnegative smooth u,v interpolate from \(v=1\) near zero to \(v=0\) outside a sufficiently small radius. Extend by the empty projector. The projector is smooth even at the origin, satisfies particle-hole symmetry and has precisely the desired fixed-point components. Its Chern integral is \(-(2\pi)^{-1}\int d(v^2)\wedge d\arg\lambda=1\). The disk can remain well inside the Brillouin zone over the entire shear. These facts and the preceding argument give the gapped *one-particle* reduction.

### Why this is legitimate on the spin band

Lift each hopping to an oriented lattice path of length \(O(1+|r|)\) for displacement r, with the inverse path on reversal. For long displacements use the full periodized sum. Weight every hop by its signed parallel transport. On flat links this is exactly the Bloch sampling on the allowed twists. Arbitrary fluxes need not have a one-particle gap.

Here is a uniform way to exclude them along these proof paths. Choose a smooth function \(g(s)\ge |s|\) on a common norm interval, equal to \(|s|\) outside the common flat gap. Such a gap exists by compactness. On a row at distance R from the nearest bad plaquette, cap R by a small fraction of L. The diagonal of \(g(M)\) agrees with the flat plane to \(O_p((1+R)^{-p})\) for every p. To see this, truncate hopping lengths at \(c\sqrt R\) and approximate g on the norm interval by a polynomial of degree \(\lfloor c\sqrt R\rfloor\). Both errors are rapid. For the first use summable row and column tails and the operator Lipschitz bound from the Fourier integral of a smooth compact extension of g. For the second take the cosine series of \(g(B\cos t)\) for a common bound B. All retained walks straighten inside a disk, including the routing of the transports. The constants are uniform in the interpolation. The same proof applies with a bounded endpoint change of routing.

The sum over rows costs \(C b+O_p(L^{-p})\) for b bad plaquettes by summability in two dimensions. Use simultaneous local identity tests for signed curvature, including the spare diagonal relation. Their failure count and that in the original cellulation control each other up to constants by local rewritings of the face walks. Thus \(\frac12\operatorname{Tr}|M|\) can beat its flat bulk value by at most this amount. A sufficiently large **fixed** positive cost per failed test excludes all such sectors. At the original endpoint these commuting costs annihilate the band and can be added first. On flat backgrounds the unprojected vacuum energies agree to rapid accuracy, and the occupation gap is uniform. Parity and stabilizer action on a unique vacuum cannot change along the path. In particular the approved vacua remain invariant and rejected spin structures still require an excitation. Star violations are separated by the positive rejecting projectors. One can retain both old and new local flatness tests during a change of variables. Interpolating two final routings with identical flat restriction and these bounds also preserves the band. This proves a uniform separation on the comparison paths for sufficiently large L, without a vortex-core single-particle gap. The constants \(J/240\) and \(L\ge12\) refer only to the original Hamiltonians.

## 3. The two geometric operations

Enter the representative of §2 by band parallel transport and return by its inverse after re-marking. This conjugates both answers by the same isometry. On the representative perform either of the following paths.

* T changes \(\tau=i\) to \(i+1\). At the endpoint relabel \(k\mapsto(k_x,k_y-k_x)\), or real-space positions by \((x,y)\mapsto(x+y,y)\) in block coordinates.
* S rotates \(\lambda_i\) continuously into \(i\lambda_i\). Relabel \(k\mapsto(-k_y,k_x)\) and positions by this same rotation.

The endpoint Hamiltonians agree with the originals after these re-markings on flat frames. In the T relabeling the horizontal link is retained, and each new vertical link uses the old vertical and one inverse horizontal edge. This is bijective also for noncommuting matrices since the horizontal links are retained. S interchanges the two edge types, reversing one. The spare and tree variables of §2 can be restored by their inverse local charts. Use second quantization of the site permutation on f, with the reference of §1. These maps are local in the re-marked geometry, carry the Gauss projectors along with the sites, and introduce no extra flat-configuration phase. Equivalently one can first pull the covariant endpoint path back from the permuted geometry, using the routing interpolation in §2. The shear itself is a geometric permutation, not a bounded-depth circuit in the original fixed metric.

Before simultaneous conjugacy projection denote the two commuting permutation holonomies by \(g,h\). They change by
\[
 T:(g,h)\mapsto(g,hg^{-1}),\qquad S:(g,h)\mapsto(h^{-1},g).
\]
For a transitive orbit of the pair on sheets let its stabilizer lattice have columns
\[
 B=\begin{pmatrix}n&k\\0&m\end{pmatrix},\quad 0\le k<n.
\]
Thus n is the horizontal cycle length, \(nm\) is the orbit size and \(g^kh^m\) fixes the starting sheet. Products of the two binary signs along these columns are \(e^{2\pi i\alpha},e^{2\pi i\beta}\), with \(\alpha,\beta\in\{0,1/2\}\). These are complete binary invariants by spanning-tree straightening. The allowed pair is any except \((0,0)\). In that case alone there is an unpaired occupied zero momentum, odd under the central sign on this component. All other occupied modes occur in pairs. The empty reference and the paired exponential on each component are invariant under lifted translations and simultaneous sheet relabelings. Interchanging two entire allowed components costs no sign since each is even. This proves the trivial stabilizer action on each allowed vacuum line that is fixed as a label.

The momenta are ordinary plane waves on the lattice with periods \(LB\), obtained just by following the sheet shifts. Specifically
\[
 k_x={2\pi\over L}\,{j+\alpha\over n},\qquad
 k_y={2\pi\over Lm}\left(l+\beta-{k\over n}(j+\alpha)\right),\qquad
 \lambda_\tau={2\pi\over Lm}(l+\beta-\tau_B(j+\alpha)),\quad
 \tau_B={k+m\tau\over n}.
\]
Here j,l range over a reciprocal cell, extended to integers inside the small support disk. This is a Fourier identity for a finite graph. No assumption on topological amplitudes on a covering space is required.


## 4. C133 · The order-one Berry term

For each pair of opposite momenta the normalized state in the representative is
\[
 u|0\rangle+v e^{-i\arg\lambda_\tau} f^\dagger_k f^\dagger_{-k}|0\rangle .
\]
The choice of representative of the pair cancels between the odd phase and the two creators. Real self-inverse momenta other than zero are empty. In a fixed spatial gauge these plane waves do not depend on the metric. Different flat characters never mix. The parallel-transport phase angle is consequently
\[
 i\langle\Psi,d\Psi\rangle=\tfrac12\sum_k v^2\,d\arg\lambda_\tau .
\]
For the rotation include the explicit rotation of \(\lambda\). Its angular derivative is constant, multiplied by a smooth cutoff, so its sum differs from the plane integral only by rapid errors. For both operations subtract the plane integral at the density of the momentum grid. It is proportional to \(nmL^2\) on this component, so the **total** subtraction is independent of the sector. This is the framing convention used here.

For the shear write \(z=U+iV=\tau_B\), \(x=j+\alpha\), \(y=l+\beta\). Away from the origin the two kernel entries for \(d\arg(y-zx)\) are
\[
 -{Vx^2\over (y-Ux)^2+V^2x^2},\qquad
 -{x(y-Ux)\over (y-Ux)^2+V^2x^2}.
\]
They are zero on the sampled \(x=0\) axis. The origin itself is never sampled. We compute the sum minus integral of these kernels with the factor \(1/2\), on the lattice shifted by \(\alpha,\beta\).

**Control of the regularization.** Replace the smooth radial weight by \(\chi(x/L)\chi(y/L)\) for an even smooth compact cutoff equal to one near zero. The difference after rescaling is smooth, compactly supported and vanishes near zero, so Poisson summation gives rapid error in the discrepancy. With the x cutoff retained, one can remove the y cutoff in the discrepancy. In fact for the part multiplied by \(1-\chi(y/L)\), y derivatives of order p have integrated absolute size \(O_p(L^{1-p})\) for \(|x|\le C L\), \(p\ge2\). The possible \(1/y\) term is taken in symmetric principal value. One may first subtract the odd tail \(-x/y\) with the same smooth exclusion of zero, or take symmetric expanding smooth cutoffs before integrating by parts. Nonzero y Fourier modes cost \(O_p(L^{2-p})\) after summing x. The zero y integral times the x cutoff is L times a smooth compact function of \(x/L\), by the same odd-tail subtraction. Its x discrepancy is rapid too. These estimates are uniform on the compact path in the upper half-plane.

The zero y mode of the full first kernel is \(-\pi|x|\), that of the second is zero. For the remaining x discrepancy,
\[
 \sum_j |j+\alpha|\chi((j+\alpha)/L)-\int |x|\chi(x/L)\,dx
       =-B_2(\alpha)+O(L^{-\infty}),\qquad B_2(t)=t^2-t+1/6 .
\]
Indeed the second distributional derivative is \(2\delta_0\) plus a smooth scaled tail. Inserting it into the Fourier series gives the stated Bernoulli polynomial. The notation \(O(L^{-\infty})\) means smaller than any fixed inverse power, with constants allowed to depend on that power.

Use the elementary transform of \((y^2+a^2)^{-1}\), equal to \((\pi/a)e^{-2\pi a|\ell|}\), and its derivative for the other kernel. Nonzero y modes give absolutely convergent sums over \(|x|>0\), so the x cutoff can now be dropped with exponentially small error. For \(x>0,\ x\in\mathbb Z+\alpha,\ \ell\ge1\), let \(Q_{x\ell}=e^{2\pi i\ell(\beta+zx)}\). Pairing positive and negative x and using \(2\beta\in\mathbb Z\), the answer is
\[
 \bigg({\pi\over2}B_2(\alpha)-2\pi\sum_{x,\ell}x\Re Q_{x\ell}\bigg)dU
 +2\pi\sum_{x,\ell}x\Im Q_{x\ell}\,dV
 =d\arg Z_{\alpha\beta}(z),
\]
where
\[
 Z_{\alpha\beta}(z)=c_\alpha
  e^{\pi i z B_2(\alpha)/2}
  \prod_{x>0,\ x\in\mathbb Z+\alpha}(1-e^{2\pi i(\beta+zx)}),
 \qquad c_0=\sqrt2,\quad c_{1/2}=1 .
\]
These are derived Fourier products for the band connection. No chiral character is postulated. Integrating gives the endpoint phase ratio up to rapid errors. For a global rotation the shape z is constant, consistent with the plane subtraction above.

### Evaluate the endpoint ratio

Use doubled bits \((a,b)=(2\alpha,2\beta)\). In the order \(11,10,01\), Jacobi's triple product gives \(Z^2=\vartheta_3/\eta,\vartheta_4/\eta,\vartheta_2/\eta\), respectively. The positive choices on the imaginary axis fix the square roots. Under \(z\mapsto-1/z\), Poisson summation of the Gaussian interchanges the second and third theta constants and preserves the first, all with factor \(\sqrt{-iz}\). The factor for eta follows by taking the product of the three and using \(2\eta^3=\vartheta_2\vartheta_3\vartheta_4\), fixing the root on the imaginary axis. Hence no residual sign. The unit shift follows immediately from the product. The resulting action of the **direct lattice** generators is
\[
 \begin{array}{c|c|c}
 &\text{new bits}&\text{multiplier}\\ \hline
 S=\left(\begin{smallmatrix}0&-1\\1&0\end{smallmatrix}\right)
   &(b,a)&1\\
 T=\left(\begin{smallmatrix}1&1\\0&1\end{smallmatrix}\right)
   &(a,b-a)&\exp(i\pi B_2(a/2)/2).
 \end{array} \tag{1}
\]
This independently recovers the even-spin multipliers of [Read, Eqs. (2.42)–(2.43)](https://arxiv.org/abs/0805.2507).

For completeness, let \(M\) now denote a direct re-marking matrix S or T and \(B'\) the new triangular basis on the same orbit. Compute the **integer** matrix \(D=(B')^{-1}M B\). If a real oriented matrix H has columns \((p,r)^t,(q,s)^t\), the shape seen in that basis is \(f_H(z)=(q+sz)/(p+rz)\). Then \(f_{H_1 H_2}=f_{H_2}\circ f_{H_1}\). In particular \(f_B(f_M(i))=f_D(f_{B'}(i))\). Transport from the initial shape to the endpoint therefore gives
\[
 \exp i[\arg Z_{ab}(f_D(f_{B'}(i)))-\arg Z_{ab}(f_B(i))]
\]
where Z subscripts now abbreviate doubled bits. Rephase each **initial and final basis vector** by \(Z_{ab}(f_B(i))/|Z_{ab}(f_B(i))|\) in its own chart. The only multiplier left is (1) evaluated successively on any word for D, with bits changing by \(D^{-t}\) modulo two. In particular a rotation may have nontrivial chart multipliers even though its intrinsic discrepancy is zero. This derivation is sensitive to accumulated phases on nontrivial permutation backgrounds. Applying a bare permutation to the three admissible signs would miss the Dehn-twist spectrum.

## 5. C134 · Full simultaneous change of basis

Use the raw orthonormal flat labels \((g,h,\text{bits on each orbit})\) before the last G average. Apply the updates in §3 with the product of the computed multipliers. Flat sign classes of allowed vacua and relabelings carry no other scalar, by §1. Restrict to the simultaneous-conjugacy invariant subspace. There are 51 raw labels and 35 invariants for \(C_3\), 132 and 49 for \(S_3\). Raw counts here quotient **binary** frame changes only. In particular the 132 is before identifying the three conjugate choices of transposition. It uses a different stage of the quotient from the count in C113.

Here is one unitary basis change. It is constructed by diagonalizing translations and finite stabilizers, without an assumption that a generic T eigenbasis is a simple-object basis. Write \(\zeta=e^{2\pi i/288}\). On a single component use
\[
 I=(|11\rangle+|10\rangle)/\sqrt2,\quad
 p=(|11\rangle-|10\rangle)/\sqrt2,\quad s=|01\rangle .
\]
Equation (1) gives T exponents \(w=(-6,138,12)\) and S equal to
\[
 \tfrac12\begin{pmatrix}1&1&\sqrt2\\1&1&-\sqrt2\\
 \sqrt2&-\sqrt2&0\end{pmatrix}.
\]
For all three sheets use the following coefficients on the raw labels, with the single-component amplitudes just given understood.

* For \(g=1\) take an orbit of triples of these letters. Sum over its distinct triples and h fixing that triple. Assign the common letter on each h-cycle. Multiply by the chosen stabilizer character evaluated at h (transported from the orbit representative) divided by \(\sqrt{|G|}\). Orthogonality is finite character orthogonality after orbit induction.
* Otherwise take a representative g of order n, all its conjugates, and \(h=g^{-k}\), \(0\le k<n\), with the conjugation applied to both. Give the n-cycle letter i and the possible fixed sheet letter j. Put \(y=(w_i+288q)/n\) with \(q\in\mathbb Z/n\), and use coefficient \(\zeta^{-ky}/\sqrt{|G|}\). The shift advances k by one. Only wrapping k adds T on the long component, so the eigenvalue is \(\zeta^y\) times the fixed-sheet multiplier. For the inverse cyclic generator the charge numbering in the old files uses \(q\mapsto2q\).

These ingredients are enough to produce every entry by a sparse matrix product. The [constructor](scripts/c134_torus.py) checks \(S^4=1,\ (TS)^3=S^2\) before averaging, then isometry, conjugation invariance and T diagonalization. Only after forming all entries does it read either historical table. The common factor \(\zeta^{-18}\) is removed in the reported twist vector. The positive dimension row has \(S_{00}=1/24\) or \(1/48\). The [labelled match](results/r9/c134_torus.txt) is exact on 1,225 and 2,401 S entries and all 84 twists. The file coordinates are sparse lists \([i,p,q]\) representing \((p/q)\zeta^i\), reduced modulo \(X^{96}-X^{48}+1\). The raw actions store target index and exponent before removing framing. The basis stores one sparse column per displayed label.

A [separate checker](scripts/c134_independent.py) starts with every commuting pair of real signed permutation matrices. It reads the actual signs of the stabilizer walks and checks the images under the direct holonomy substitutions. The [counts](results/r9/c134_independent.txt) are 192 and 480 commuting signed pairs, 123 and 285 admitted before quotient, and 35 and 49 simultaneous signed orbits. It checks each saved matrix element by contraction. **These are exact operators in a specified band basis.** Going further to an identification of a category in spite of possible changes of basis takes additional reasoning.


## 6. An independent anomaly calibration on one sheet

Projective S and T on three states alone have a subtle ambiguity. Interchanging the two dimension-one candidates for vacuum flips the inferred nonabelian spin. One should therefore calibrate chirality independently before using extension theory. This section gives an explicit boundary for the one-sheet comparison. The only topological interpretation needed for this calibration is the usual relation between net chiral energy modes and the Gauss phase, stated in §7.

Use one sheet, \(G=1\) with the binary projection retained. The same flat comparison in §2 gives a three-state band (the single-sheet curvature bound follows by taking three identical copies, or by the comparison with a fixed added face penalty). Deform the active orbital to
\[
 M_0(k)=\sin k_x\,\sigma_x+\sin k_y\,\sigma_y+
       (-1+\cos k_x+\cos k_y)\sigma_z .
\]
Indeed \(|M_0|^2=1+2(1-\cos k_x)(1-\cos k_y)\), there is one positive north-pole preimage with positive Jacobian, and all four real components agree with §2. The equivariant homotopy and the curvature comparison apply. Keep empty spectator orbitals. Open the square-block comparison in y. This is a local boundary of the parity-gauged system. There is one binary link per square edge, signed hopping and parity Gauss law at every vertex. The construction of §1 can also be used backwards here. Allocate one spectator mode at the tail of each edge to the matched pair representation and use onsite modes for the rest. At a boundary a missing outgoing edge leaves an onsite empty mode. The local even spaces on sites with incident half-edges give a bosonic realization. Unused contractible-link variables can be pinned in the local charts of §2. The boundary is a proof device.

On the half-plane \(y\ge0\), the forward coefficient in M is \(U=(\sigma_z-i\sigma_y)/2=|+\rangle\langle-|\) in the \(\sigma_x\) basis. At momentum x along the boundary the vector
\[
 \psi_y=(1-\cos x)^y|-\rangle,\qquad \cos x>0,
\]
has eigenvalue \(-\sin x\). The missing backward term kills this spinor. To check completeness at small energy, write the off-diagonal block as \(D=B+(\cos x-1)I\) with \(B\psi_y=\psi_{y+1}\). Squaring adds \(\sin^2 x\) to \(DD^\dagger,D^\dagger D\). Since \(BB^\dagger=I\), the first block has floor at least \(\sin^2 x+(1-|1-\cos x|)^2=1\). The only low part of the second comes from \(\ker D\). Thus there is one chiral Majorana, with physical energy \(2\sin x\) at this edge. On a wide strip the very small singular value for \(|x|\ll1\) is at most \((1-\cos x)^{\rm width}\) up to a bounded factor by truncating the vector. The next singular value has the bulk lower bound after adding \(\sin^2 x\) by rank-one interlacing of the missing last row in \(BB^\dagger\). The other boundary has opposite velocity. The half-plane identities and orientation are [checked exactly](results/r9/c132_local.txt).

### Boundary fluxes can be kept expensive at fixed coupling

This point needs a different estimate from the gapped torus, since the edge is gapless. Use a cylinder of length and width L. Compare the local trace of \(|M|\) at a cell with the infinite plane or the nearest straight half-plane, taking \(R\) up to \(L/5\) and less than the distance to any failed plaquette, in units of the hopping range. Local moments through degree R agree by flat straightening. At bounded R use a constant bound.

For larger R put \(\delta=R^{-3/4}\). There are upper and lower smooth envelopes of \(|s|\) agreeing outside \(|s|\le2\delta\), with separation \(O(\delta)\) and pth derivatives bounded by \(C_p\delta^{1-p}\) for \(p\ge1\). One can smooth at scale \(\delta/4\) with an even nonnegative bump and subtract an appropriate smooth cutoff times \(\delta\) for the lower envelope. Truncating the cosine expansions as in §2 now costs \(O_p((R\delta)^{1-p})\) uniformly. Offset the polynomials by this error for pointwise bounds. On the comparison side the spectral weight of a cell within \(2\delta\) of zero is at most \(C\delta\,\rho^d\) for some \(\rho<1\), by the normalized half-plane solution at distance d from the edge and the \(O(\delta)\) length of the small momentum interval. On the plane it is zero. Hence the local error is bounded by
\[
 C(1+R)^{-5}+C(1+R)^{-3/2}\rho^d .
\]
For the second term take d to the nearer edge. One may use the nearer half-plane even in the middle of the strip, since walks of the allowed length do not reach the other edge. Summing the first bound costs \(O(1)\) per defect by two-dimensional summability. For the second, sum along the edge first and then in d. Capping R costs \(O(L^{-1/2})\) overall. Thus unrestricted vacuum energies differ from the common half-plane comparison sum by at most \(C b+O(L^{-1/2})\). A fixed positive local failure cost larger than C with margin suffices.

For even L and antiperiodic longitudinal sign the unrestricted vacuum passes the parity test. There are no self-inverse sampled longitudinal momenta. Each \(x,-x\) pair has equal positive and negative ranks in the strip block by the singular-value decomposition of D, so it has even vacuum parity (deform the occupied plane at x to the empty reference within its Grassmannian and use particle-hole symmetry at \(-x\)). The same conclusion holds for the spectators. A periodic twist can be projected at vanishing energy expense using the zero edge modes. Gauge fixing on a cylinder leaves only that sign and the total parity test. There are no further dispersing gauge degrees of freedom in the flat sector.

### Energy normalization

For the single chiral branch the low-temperature energy flux above its zero-temperature value, in units \(k_B=\hbar=1\), has coefficient
\[
 \int_0^{E_*}\frac{E\,dE}{2\pi(e^{E/T}+1)}
     =\frac{\pi}{24}T^2+o(T^2)
\]
for any fixed cutoff in the linear branch. This follows by multiplying each occupation by group velocity, changing variables to positive energy and counting each Majorana pair once. The sign is positive along the lower edge for the chosen orientation. Projection to even total parity does not halve this answer. In the free edge ensemble the parity insertion divides the partition function by the inverse product of \(\tanh(E_j/2T)\), vanishing exponentially in \(LT\) when \(LT\to\infty\). In a one-mode occupation the same bound holds with that factor omitted. For example \(T=L^{-2/3}\) populates many edge modes while sending their total energy to zero. The explicit flux bound also permits this limit as a low-energy window. In the flat sector, restricting to any small fixed positive total energy cutoff changes the result by an exponentially small amount, using the thermal tail bound \(e^{-E_{\rm cut}/(2T)} Z(2T)/Z(T)\) with \(\log Z(2T)=O(LT)+O(L^2e^{-c/T})\) above vacuum, from the strip modes. This argument computes the gapless branch contribution. It does not require a claim about general thermalization or a finite-temperature phase transition.

Equivalently one can extract the antiperiodic finite-size correction. Isolate the cusp with a smooth even cutoff in energy supported strictly below the bulk threshold. The two strip edges give \(-|\sin x|\) near zero in the vacuum energy, with exponentially small corrections on that support. The smooth rest has rapidly convergent grid averages by the polynomial locality argument in §2. The cusp contributes \((2\pi/L)B_2(1/2)=-\pi/(6L)\) beyond the continuum sum, by the same Fourier derivative argument as §4 (higher cusp terms are \(O(L^{-3})\)). This is consistent with two boundaries of velocity two and a single chiral Majorana per boundary. The area and boundary energies are nonuniversal.

## 7. C135 · What category follows in the usual physical framework?

The following is a **conditional** inference. We specify the interface to avoid hiding the distinction highlighted in REF3.

1. For a pure gapped liquid assume the deconfined ribbon processes form a unitary modular category. Local creation, transport and fusion on disks, splitting endpoint projectors, and tensoring independent systems give its usual operations. Include norm limits of localized operations. Its unpunctured torus band has one state per simple. A closed line acts in the transverse basis by normalized monodromy. Geometric re-markings by the uniform gapped comparison paths above act as the projective modular transformations, without an inserted extra logical line or anyon relabeling. The analytic band calculation does not alone prove this last geometric interpretation for a general chiral spin system.
2. Use the physical bulk-edge law that the net chiral energy coefficient in a local boundary of a phase is \(\pi c_-/12\), and \(e^{2\pi i c_-/8}\) equals its unitary Gauss phase. We computed the single-sheet coefficient by a particular boundary. This law is the anomaly-matching input. See [Kitaev `7–8 and Appendix D](https://arxiv.org/abs/cond-mat/0506438).
3. In using disk operations, permit coherent transport of the finite endpoint frame by the actual Wilson matrix on a flat strip. Tensor products, restriction to the exact flat and Gauss vacuum tests outside endpoints, and removal of local endpoint registers are respected by the ribbon interpretation. This is the operational locality premise of the lifting argument below. It makes no assignment of an amplitude to a branched cover.

### The single sheet

The three T eigenvalues are distinct. Consequently a projective torus identification has only permutation and rephasing freedom in their eigenbasis. The vacuum cannot be the third entry, whose S diagonal is zero. Either other entry gives dimensions \(1,1,\sqrt2\) by absolute values, with one fermion of spin \(-1\). Rigidity and dimensions give \(s^2=1+p\), \(ps=s\), \(p^2=1\). The two possible nonabelian twists are \(e^{\pi i/8}\) and \(-e^{\pi i/8}\). The Gauss phase in this ring is the nonabelian twist itself. §6 and premise 2 select the first. By the classification of unitary braided Ising categories, this determines the positive Ising category. We used no Ising amplitudes as input. **If only projective transport is accepted and the anomaly calibration dropped, the vacuum ambiguity must be retained.**

### Electric lines and a lower bound that saturates

Work in the original decoded permutation gauging of three spin sheets, before introducing binary auxiliary variables. For a representation \(\rho\) of G take the ordered product of \(\rho(g_{uv})\) along a path with conjugate direction on reversal. This unitary on an endpoint index changes the Gauss tests only at the ends and commutes with the transported matter. It deforms through a flat face. Tensoring indices, contracting invariant tensors and commuting crossings give the symmetric electric image of \({\rm Rep}(G)\). Its normalized closed trace sees the actual holonomy class. Every class occurs on the torus, so distinct characters remain linearly independent there. The symmetric image is the entire \({\rm Rep}(G)\) up to equivalence. Indeed the functor to its fusion image is restriction to a subgroup by finite Tannaka duality, since twists are bosonic and the target is generated by the image. A proper subgroup misses a class (the mean fixed-point count on its cosets is one, and the identity fixes more than one). Character independence forbids that restriction.

Let \(\mathcal B\) denote the unknown gauged UMTC and \(\mathcal N\) the neutral component after de-equivariantizing these charges. The rank of their centralizer in \(\mathcal B\) is exactly the dimension where the regular electric loop attains its vacuum trace \(|G|\). In a unitary theory equality of the trace with the full positive dimension forces identity monodromy. On the lattice this is the \(g=1\) space. Count by h conjugacy classes. The cyclic case gives 11 invariant triples and two lots of 3. The full group gives 10 unordered triples, 9 two-cycle and spectator choices and 3 three-cycle choices. Thus
\[
 {\rm rk}(\mathcal N^G)=17\quad\hbox{or}\quad22. \tag{2}
\]

Here is why an Ising cube embeds in \(\mathcal N\) in the stated ribbon framework. A simply connected flat patch with a root o has frames \(g_{uv}=f_u f_v^{-1}\), \(f_o=1\), with orientation chosen to move the v index to u. If P denotes literal on-site sheet permutation and \(U_f=\prod P_v(f_v)\), the rooted isometry and lifted operators are
\[
 |G|^{-(n-1)/2}\sum_{f_o=1}|g(f)\rangle\, U_f|\xi\rangle,\qquad
 O\longmapsto\sum_{f_o=1}|g(f)\rangle\langle g(f)|\otimes U_f O U_f^\dagger .
\]
The isometry is onto flat frames with all nonroot Gauss tests passed, by free transitivity of the nonroot gauge changes. Compression inverts the lift. It preserves products, adjoints, planar exchanges and transport on the flat patch. On a subdisk use a fresh root there. The change of root acts by the simultaneous sheet action of the connecting holonomy. It is implemented on a regular endpoint index by the Wilson matrix above, with no scalar cocycle. More explicitly carry all translates of a strand in a direct sum labelled by \(s\in G\). At a root use the translated map in slot s, permute slots by left multiplication on changing frame and select a slot by \(\delta_s\in {\rm Fun}(G)\). These are the mutually orthogonal idempotents after allowing regular electric algebra ends. Joining the frame lines is ordinary matrix multiplication, and in a common frame the equal-slot condition on a tensor product is exactly the relative tensor product over \({\rm Fun}(G)\). Thus contractions, duals and braiding reduce to the ungauged operations in one selected slot. This construction leaves the connection flat at the lifted punctures and gives trivial electric monodromy. There is no energy per length, since the lift conjugates the matter evolution, the connecting electric lines affect only endpoint stars, and the rooted isometry preserves norms. These checks furnish the braided tensor functor from the independent-sheet category to \(\mathcal N\) under premise 3. The G action on its objects literally permutes the three sheet names.

A braided tensor functor from a nondegenerate fusion category into a braided fusion category is fully faithful. Restrict to its fusion image. The right adjoint of the dominant functor takes the unit to a connected algebra. The two projection formulas give the same central structure on this algebra from the positive and negative braidings, because the functor is braided. It therefore lies in the source Müger center and is the unit, proving the claim by adjunction. This applies to the Ising cube. Its contributions to \(\mathcal N^G\) already have rank 17 or 22 by orbits of triples and irreducible representations of their stabilizers. All stabilizer projective multipliers are cohomologically trivial here. For cyclic groups rescale the generator. For \(S_3\) normalize the order-three and order-two lifts r,s first. In \(srs^{-1}=\xi r^{-1}\) one has \(\xi^3=1\), and rescaling r by a cube root removes \(\xi\). Every further orbit would add at least one simple. Equation (2) proves exhaustion. Thus the neutral part is exactly the cube, without assuming completeness of any twist-sector construction.

### Selecting the extension without identifying individual T eigenvectors

Use the crossed-extension theorem and the algebraic reference categories already verified in [C98 `7–9](FLAGSHIP_C9x.md) and [C113 `6–8](FLAGSHIP_C11x.md). We use their neutral de-equivariantizations, their exact module twists and the classification torsors. There is no need to identify any microscopic path integral with a topological amplitude on a cover.

* The permutation action on the neutral factors is fixed up to equivalence. A braided Ising autoequivalence fixing the labels is trivial up to isomorphism, by the tensorator calculation in C113 §8. For \(C_3\) the invertible module is induced from the trivial subgroup, so \(H^2\) vanishes. For \(S_3\) the possible lifts differ by the fixed-sheet fermion in the square of a transposition, by Shapiro and the fractionalization calculation in C113 §8. In the reference lift a minimal transposition object has dimension two before equivariantization and is self-dual. Concretely the transposition component as module is the two-sheet permutation module times the free spectator [Barmeier–Schweigert](https://arxiv.org/abs/1004.1825). All minimal species differ by invertible attachments on the pair and spectator. In squaring, a moved attachment and its partner are the diagonal fermion pair, which stabilizes the defect, and the spectator attachments cancel. The fixed-fermion shift makes every minimal species non-self-dual. Such a shift would produce a non-self-dual equivariantized simple. The centralizer of a transposition is generated by that transposition, which fixes its grade's simples up to isomorphism by crossed twist. Its multiplier is cyclically trivial, so a lift with one copy per grade exists. Forgetting it, duality would have to preserve the single object in that order-two grade. But the computed \(S^2\) for C113 is scalar. Charge conjugation in any modular interpretation must therefore be identity. This rules out the shifted lift without guessing which T-degenerate object is a minimal transposition.
* The remaining \(H^3(G,U(1))\) differences are detected by the cyclic Sylow restrictions by transfer. In \(\zeta\) exponents a class k shifts all generator fluxes of order three by \(32k\) up to relabeling the three electric charges. The inverse generator has the same shift modulo 96. Order two shifts by \(72l\) up to its charge. These follow from the cyclic cocycle \(a\lfloor(b+c)/m\rfloor\) with phase \(2\pi k/m\). The [independent check](results/r9/c134_independent.txt) compares the **whole unordered T spectrum**, testing all 288 possible common shifts for each class. No other relative phase could work because all ratios are powers of \(\zeta\). Of the three and six alternatives respectively only the unshifted reference matches, with common shift zero in twist units. This comparison uses no assumed simple-object basis on the physical torus.

The resulting categories in this framework are precisely the two verified braided presentations, not merely two matching based rings. Their fusion multiplicities, primeness and dimensions therefore transfer under the same hypotheses. This reduces the physical inputs to the general ribbon, geometric and anomaly dictionary above. It neither constructs every microscopic defect junction nor proves those general principles. In particular a Berry computation on unpunctured tori is no proof by itself that all deconfined sectors exist and obey that dictionary. The **unconditional** stronger reading flagged by REF3 remains open.

