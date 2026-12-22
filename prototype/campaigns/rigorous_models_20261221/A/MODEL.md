# Microscopic models for surface and bulk topological orders

## Round 17 · Fibonacci order in a three-site physical cell

[Hamiltonians and proofs](FLAGSHIP_PHYS6.md) · [Lattice](results/phys6_contact.png) · [All pair terms](results/phys6_cell.json) · [Independent calculation](results/phys6_check.log) · [Literature](NOVELTY_PHYS.md#round-17--physical-fibonacci-tests)

**No physical L2.** A300 and A306 realize exactly the Fibonacci branching space. Their dynamics expose two separate obstructions to a leading doubled Fibonacci plaquette. A306 is R1 at K = 2 **for the trivial phase only**.

Use two four-level spin–orbital ions \(Q_v=(x_v,y_v)\) per honeycomb cell and a shared spin half \(S_c=z_c\) on its intracell z bond. Write \(x(v),y(v),z(v)\) for the neighbors, \(c(v)\) for the cell, and \(X_v,Y_v,Z'_c\) for the three respective bit flips. The fast energy D penalizes each weight-one triple and each disagreement on an x or y link. Add \(-t\sum_v(T_v+U_v)\). The ten density terms and four compass terms per cell are addressed ion forces. Doublet exchanges and simultaneous flips on one quartet are single-ion axes. The platform assumes that unwanted motional phases can be canceled.

| Model | \(T_v\) | \(U_v\) | Empty-ring entry at order four, in \(t^4/D^3\) units |
|---|---|---|---|
| A300 | \(X_vY_v X_{x(v)}\) | \(Y_v Z'_{c(v)}\) | \(-5/2\) |
| A306 | \(X_vY_v Z'_{c(y(v))}\) | \(Y_v X_{z(v)}\) | \(-19/48\) |

**Exact parents.** [A307](FLAGSHIP_PHYS6.md#a307--why-ordinary-rings-do-not-fix-the-exact-parent) covers the two-quartet encoding A294 and the layout above. A rotation by \(\pi/4\) of the copied occupation preserves every physical two-site marginal. It flips the relative sign of a vacuum ring, giving conditional plaquette failure \(4/5\) when the six exterior labels vanish. Thus arbitrary signed pairs plus standard cyclic quartet permutations cannot have precisely the copied vacuum as their ground space. This works at any coupling ratio. The extra multi-site terms must conserve the specified occupation for the proof to apply.

**Range and tuning.** For the specified diagonal fast Hamiltonian and canonical effective coordinates, a fourth-order alternating hexagon on the nearest constraint graph requires a perfect matching. Two of its edges give a unique second-order hop on another legal word. This holds even for arbitrary complex nearest-pair matrix elements. Distance two suffices for this hexagon with no earlier kinetic terms. Its coefficient in A306 is \(-31/24\), giving the ratio \(62/19\) where the target requires \(\varphi^{-3}\). [The full pinned-face calculation](FLAGSHIP_PHYS6.md#3-exact-processes-on-one-face-and-in-the-lattice) covers each of 64 spectator words for each model.

There is a more severe problem in the lattice. [Equation (10a)](FLAGSHIP_PHYS6.md#why-tuning-the-drives-cannot-give-a-leading-ring) isolates the squared modulus of a T matrix element by varying three independent legal labels. Any second-degree pair correction has zero third difference. With the A306 flip patterns even arbitrary positive defect costs and complex strengths leave a nonconstant potential whenever the empty resonance survives. For uniform D and t, the excess second-order energy above the filled word is at least \(t^2/(12D)\) per nonfilled vertex. Two local unitary sweeps, a termwise relative bound controlled by nearby defects, and Yarotsky's Theorem 1 give a gapped path in the physical Hilbert space to that product. The gap is at least \(c_*t^2/D\) for sufficiently small fixed \(t/D>0\) on large periodic arrays compatible with a fixed blocking. No moderate-ratio threshold is certified.

**Independent constraints.** [A301](FLAGSHIP_PHYS6.md#5-a301--a-coefficient-obstruction-after-local-unitary-dressing) uses two annular support projections of an exact vacuum subspace. Their sandwich has eigenvalue \(\varphi^{-2}\), whose conjugate \(\varphi^2\) is impossible for orthogonal projections. This excludes exact doubled Fibonacci vacua even after finite-depth unitary changes of basis when the real and imaginary parts of the microscopic entries lie in a totally real number field. [Theorem F](BARRIER.md#f-exact-charge-measurements-and-the-coefficient-field-a301-round-17) extends this implication to weak integrality under explicit exact preparation and measurement hypotheses. [A303](FLAGSHIP_PHYS6.md#6-a302a303--a-spin-32-chiral-test) rules out any bounded-support frustration-free parent of the finite spin-3/2 projected Laughlin droplets by full local rank. [A305](FLAGSHIP_PHYS6.md#7-a304a305--a-bounded-six-site-test-for-a290) excludes only the indicated private ternary sum encoding under positive pair checks.

**Open step.** A native spectator-dependent quantum-group loop gives the known rank-four \(Z(\mathrm{Fib})\), global FP dimension \(5\varphi^2\), outside P. Eck–Fendley's fourth-order mechanism already uses constrained recoupling operations. For physical pairs one needs a different first-order interaction or encoding that avoids (10a) and supplies the required partial moves. The results leave gapped deformations of the fixed point and signed chiral parents open. The [exact reference checks](results/phys6_annuli.log) concern the target data only.

## Round 16 · A290, three chiral Ising sheets with exact cyclic gauge symmetry

[Hamiltonian and proof](FLAGSHIP_PHYS5.md) · [Cell](results/phys5_cell.png) · [Forces](results/phys5_pairs.json) · [Returning clusters](results/phys5_check.log) · [Covers](results/phys5_cover.log) · [Prior art](NOVELTY_PHYS.md#round-16--three-positive-ising-sheets-and-cyclic-exchange)

**A290, R1 at K = 2, prime L1.** Each square cell has three matter quartets, four ternary electric charges and one four-level ion carrying two internal spins. Independent end trits on the two directed links take dimension \(3^4>4^3\), and the two spin polarizations raise this encoding to eight sites even with repacking. These are trapped-ion compass forces, level-dependent hopping, light shifts and matching energies. The proposal requires independent addressed pairs with residual phases canceled. There are 66 pair rows and three field rows, with magnitudes \(D,t=\lambda D,f=\gamma t,j=t^2/D\). All ratios are fixed independently of size. At every vertex the cycle on matter times the phases of all four incident trits commutes exactly with the Hamiltonian.

Opposite end charges match at energy zero. A link return changes both charges and the spin polarization overlap supplies the missing Fourier character of the transported bond. A neutral force equalizes the rung compensation. The result is three independent chiral quartets with mass \(1/3\), joined by a ternary connection. The two crossed drives on one ion give \(-f^2\mathrm{Re}\,B_v/(4D)\), where B is the frame change on links alone. [Equation (4)](FLAGSHIP_PHYS5.md#2-exact-returning-clusters) includes the other harmonics and the larger \(j\gamma\) mixed force. The mixed force flips the binary fluxes at a perpendicular bond. Its quadratic response cannot change a flat connection without changing that binary pattern. The bare star compresses on the matter vacua to the full Gauss action times \(\mathrm{tr}(\rho^3)\ge1/16\), up to superpolynomial errors. The signed curvature estimate, two disk bounds and neutral spectral flow give the full-space band theorem.

At fixed \(0<\lambda\le\gamma<\gamma_0\) and large \(4\mid L\), the 35-state width is \(O_{\lambda,\gamma}(D L^{-\infty})\) and the gap from its top exceeds \(f^2/(128D)\). K = 2 counts powers of λ at fixed nonzero small γ. On \(f=j\) the splitting scales as fourth order. No size or moderate-ratio threshold is certified. The main step for independent review is the filtered quadratic response in [§6.2](FLAGSHIP_PHYS5.md#62-neutral-flow-and-the-charge-coefficient).

With Kitaev parity gauging and ordinary permutation sewing on covers, A290 gives [C98](../C/FLAGSHIP_C9x.md)'s known prime rank-35 order, global FP dimension 576, \(c_-=3/2\) and 264 ordered multiplicity-two triples. The frozen checkout [proves the full based ring](results/phys5_based_ring.json), [both ambient inputs and the triplet subcategory](results/phys5_verify.log). [C98's exact module reader replay](results/phys5_reader.log) checks every F and R coordinate by realization. Direct rank-35 NFR intake in power coordinates would exceed the memory cap. No one-call frozen rank-35 proof, L2 claim or general six-site obstruction is asserted.

## Round 15 · A278, twisted exchange at third order

[Full model and proof](FLAGSHIP_PHYS4.md) · [Diagram](results/phys4_cell.png) · [Physical forces](results/phys4_pairs.json) · [Independent calculation](results/phys4_check.log) · [Frozen proof](results/phys4_verify.log) · [Prior work](NOVELTY_PHYS.md#round-15--nonabelian-permutations-and-a-twisted-bilayer)

**A278, R1 at K = 3, prime L1.** Four four-level ions and two qutrits in a square cell. Use the two sheet spins of A265, a pair of switch ions carrying the outgoing and incoming copies, and one three-level transmission ion on each outgoing edge. The ion forces of [§1](FLAGSHIP_PHYS4.md#1-physical-magnet) give \(H=D H_f+t(V_{\rm tr}+V_{\rm el})+jW\) with \(t=\lambda D,\ j=2t^2/(3D)\). Thirty-seven addressed pairs and four single-ion fields have magnitudes \(D,t,j,2j\). Close the motional mode on each addressed pair or cancel the unwanted pair phases. No finite-period drive bound is assumed.

The off-diagonal inverse of the excited qutrit block is \(Z_e/3\) in D units. It routes both Ising sheets at order two. The electric drives have isolated costs 8,4,4 and give \(-2D\lambda^3\) times a signed four-link flip. Its phase is the derivative of the nontrivial Z₂ cone cocycle up to local diagonal conjugation. The microscopic drive breaks the particular guarded charge of the proof. Compressing the matter swap gives a purity at least \(1/4\). Two successive rotations, one for the matter vacuum and one for the charge count, bound the errors and give the full-space gap \(>D\lambda^3/4\) above 15 states at sufficiently small fixed ratio and large \(4\mid L\). The delicate steps are (9) and §6.3.

Assuming Kitaev parity gauging and finite permutation gauging with SPT stacking, this is the other gauging of two positive Ising factors. It has rank 15, global FP dimension 64 and \(c_-=1\). The four large lines have two different squared twists, separating it from A265. Full N/F/R is PROVED and no nontrivial proper subcategory is modular. The target is known. A278 takes the requested twist alternative. A compact S₃ model and a practical coupling window remain open.

**Separate quantitative result for Round 14.** [Explicit window](WINDOW_PHYS3.md) · [Arithmetic](results/phys4_bounds.log). With \(\Lambda=2^{-300000}\), A265 works for \(0<\lambda\le\Lambda\), A266 for \(0<\lambda\le\gamma\le\Lambda\). At the joint upper endpoint the gap in D units exceeds \(2^{-1200013}\). The original Round 14 document is unchanged.


## Round 14 · Slower electric exchange in a six-ion chiral bilayer

[Hamiltonians, proofs and scope](FLAGSHIP_PHYS3.md) · [A265 terms](results/phys3_pairs.json) · [A266 terms](results/phys3_half.json) · [K = 4 independent test](results/phys3_words.log) · [Prior art](NOVELTY_PHYS.md#round-14--implementing-the-full-exchange-generator)

**A265 and A266, R1, prime L1 at sufficiently small fixed ratios.** Use two four-level sheet ions, two four-level link ions and two four-level face ions in a square cell. Let \(H_f,V,W,U\) be the explicit fields and pair exchanges in [§1](FLAGSHIP_PHYS3.md#1-physical-magnet). The spin–orbital bonds are driven by addressed state-dependent forces, the switch is a selective doublet transition, and the face couplings are signed Ising pairs. The platform requires closed motional loops on individual pairs or cancellation of cross phases. Put \(t=\lambda D,\ j=t^2/D\). There are 38 pair and eight single-ion rows per cell.

| Card | Physical Hamiltonian | Magnitudes | Bound above the first 15 states |
|---|---|---|---|
| A265 | \(D H_f+tV+j(W+U)\) | \(D,t,j,2j\) | \(>D\lambda^4/8000\) for sufficiently small fixed \(\lambda>0\) |
| A266 | \(D H_f+tV+j(W-\sum Q_{va})+fU\), \(f=\gamma t\) | \(D,t,j,f\) | \(>f^2/(8000D)\) for \(0<\lambda\le\gamma<\gamma_0\) with \(\gamma_0>0\) existential |

The bounds hold throughout the respective comparison paths for sufficiently large \(4\mid L\), with superpolynomially narrow bands and determinant handle counts \(9,2,2,2\). The projection of the bare opposite-link process onto the flat switches gives \(-\kappa f^2 B_v/D\) at each vertex, \(1/1000<\kappa<1/900\), with \(f=j\) for A265. The spin swap \(S_v\) is missing from this flip, but \(B_v=S_vG_v\) with the **exact conserved** Gauss operator \(G_v\). On the chiral matter vacua the swap compresses to the one-quartet purity \(\ge1/4\) up to rapidly vanishing errors. The leading charge splitting has the desired sign. For A265 the complete degree-four coefficient also contains interacting switch-diagonal terms, [equations (4)–(6)](FLAGSHIP_PHYS3.md#2-exact-calculation-on-the-returning-clusters). A266 has an exact K = 2 calculation at fixed nonzero \(\gamma\), and uses K = 4 when \(\gamma=\lambda\).

**Stability.** The proof in §§3–6 uses a signed-flux and high-mode cost on arbitrary covers. An extension of Thread C's C188 disk estimates bounds the leading diagonal errors independently of the number of violated exchange charges. A second bound includes the charge count for smaller errors. The spectral filter only uses separation within the all-positive sector, since the generator preserves each charge exactly. After a local Schrieffer–Wolff change of basis the large fast energies can be restored by a positive form comparison and the residual leakage controlled by a second flow. The proof concerns the full tensor product. Its main point to audit is the operator-norm reduction for disk probes on the signed cover in §4.

**Identification.** Under Kitaev parity gauging and ordinary finite permutation gauging the starting projector gives the canonical exchange gauging of two positive Ising layers. The [frozen verifier](results/phys3_verify.log) proved the C57 N/F/R presentation again. The [reader](results/phys3_data.log) checks all eleven fusion subcategories. The target is prime, rank 15, FP dimension 64, \(c_-=1\), still weakly integral. The category calculation and the two physical inputs have separate roles.

**Limits.** The hierarchy is one low-order expansion with ratios fixed independently of size. There is no certified moderate operating point or bound on laboratory errors. If P demands the former, that qualification remains. No literal R0 star has been placed in the allowed interactions. The fixed-ratio A252 path (14) remains open. The most useful next improvement is a quantitative interval for the neutral stability and charge error bounds. No L2 result.

## Round 13 · Interacting sheets and permutation gauging

[Full Hamiltonians, proof and limitations](FLAGSHIP_PHYS2.md) · [Interactions](results/phys2_spokes.json) · [Gauge model](results/phys2_pairs.json) · [Literature and NOV §29](NOVELTY_PHYS.md#round-13--dynamics-of-the-selector-and-gauging-the-layer-exchange)

**A253, R1/L1 by product.** Stack \(q=3,4,5\) copies of the positive-mass axial quartet A234. With B their dimensionless sum, use a single additional transverse Ising doublet per cell. The full spin Hamiltonian is
\[
  JB-J\sum_v X_v+g\sum_{v,a}Z_v Q_{va}
      +U\sum_{v,a<b}Q_{va}Q_{vb}.
\]
The ion proposal uses addressed multipolar compass pairs, polarization pairs and resonant drives. The direct U term is a K=1 quartic. The transverse spin gives a K=2 kernel \(-4Jg^2/(4J^2+\omega^2)\) for different sheets. The fast-centre scaling A242 instead takes the centre field D and \(J=g^2/D\), and gives instantaneous attraction \(-g^2/D\) per mass pair with the exact K=4 correction in (3). A243–A246 exclude specific free-branch and current-tensor matches to Fibonacci proposals. In particular the rank-14 Hu–Kane projector cannot be diagonal in a basis of coordinate rotations.

For sufficiently small size-independent \((|g|+|U|)/J\) in **A253**, reflection and periodic comparison charge every bad base face, and weak-fermion gap stability handles all flat sectors. The physical projection retains \(3^q\) states. Spectral flow connects the interacting magnet to \(\mathcal I_+^{\boxtimes q}\), with FP dimension \(4^q\). The weak ball is existential. It does not extend by this argument to A242 or to a transverse perturbation of the spontaneously ordered A237. [Proof and all stability hypotheses](FLAGSHIP_PHYS2.md#3-a253--a-stability-theorem-for-the-interacting-product).

**A252, R2/L1 conditional, the candidate beyond products.** The [full list in (5)](FLAGSHIP_PHYS2.md#41-every-term) gives a six-quartet square cell with two sheet ions, two link ions and two face ions. Four pair and field magnitudes are \(D,D/4,D/16,D/8\). Each link supplies one switch and a virtual doublet. Opposite-link exchange drives the switches, while signed face Ising exchanges favor even flux. An exact local frame change swaps the two matter ions and transforms the adjacent doublets. The terms can be addressed using four-level ion forces. No three-site term is required in the physical model.

At K=2 one gets equal-channel transport with the switch choosing the target layer, plus a positive coefficient \(\kappa D/16\) for a four-link flip in minus H. The [exact calculation](results/phys2_gauge.log) keeps all sixteen intermediate face spins. The flip lacks the matter swap contained in the gauge generator. Nevertheless, [physical spin reflection](FLAGSHIP_PHYS2.md#81-a-charge-gap-for-the-complete-second-order-hamiltonian) proves a cost of at least \(61\kappa j_0/240\) per negative gauge charge above the minimum of the full K=2 Hamiltonian. A separate estimate charges more than \(J_r/110\) per negative dressed face, where \(J_r=2j_0=D/8\). The neutral excitation gap of K=2 remains open.

Replacing the flip by the full generator in a **comparison Hamiltonian** gives an exactly solved exchange gauging with 15 states and a gap above the band \(>J_r/1000\) for \(4\mid L,\ L\ge160\). The signed-connection proof includes nonclosing lifts and sheared handles. The [dressed loops](FLAGSHIP_PHYS2.md#43-an-exact-family-of-loop-observables-in-the-physical-magnet) in (6a) commute with every physical pair as well. In the comparison band their two handle signs have multiplicities \(9,2,2,2\). These multiplicities would persist along a gapped path. [Independent tests](results/phys2_loops.log).

The one unresolved model-dependent assertion is the [uniform spectral gap (14)](FLAGSHIP_PHYS2.md#82-the-full-path) on an explicit full-space path from the comparison to the physical pairs. A local correction can exceed the electric scale. No theorem used for A253 resolves that question. With the gap and the ordinary Kitaev and finite-gauging inputs, the phase is the prime permutation orbifold of same-handed Ising squared, global dimension 64 and \(c_-=1\). [Thread C's known target](../C/FLAGSHIP_C57.md) passed a fresh [full frozen NFR verification](results/phys2_verify.log) and a separate [primality check](results/phys2_data.log). This gives a conditional microscopic proposal for a known category. No R1 beyond products or L2 this round.

## Round 12 · Two interleaved chiral spin–orbital liquids

[Hamiltonian, proof and checks](FLAGSHIP_PHYS.md) · [Pauli pairs](results/phys_model.json) · [Literature](NOVELTY_PHYS.md) · [Physical cards](CARDS.md#round-12--physical-spinorbital-and-majorana-magnets)

**A237.** Put a four-level spin–orbital ion at each square-lattice corner r and a two-level ion at each center p. Let \(Q=-ZZ\), \(P_1=XI,\ P_2=-XZ,\ P_3=(ZX-IY)/\sqrt2,\ P_4=(ZY-IX)/\sqrt2\) on the two doublets, \(a=(1,1),\ b=(-1,1)\). With \(J>0\),
\[
 H=-J\sum_r(P_{1,r}P_{2,r+a}+P_{3,r}P_{4,r+b})
   +\frac{J}{4}\sum_p\sum_{r\in\partial p} Z_p Q_r .
\]
Here \(\partial p\) consists of four corners. Each term is a two-site compass or Ising exchange. [The two networks](results/phys_lattice.svg) share the Ising spins. Pair-addressed state-dependent forces on trapped ions produce these exchanges in the corresponding rotated bases. This is a platform proposal with ideal pair selection.

**R0 at the Kitaev standard, L1 by product.** At fixed center signs the physical projection gives independent sign gauges on the two corner parities. The two real matter components per quartet have perpendicular pairing axes. An exact reflection comparison on each component charges \(J/16\) per unsaturated mass and \(J/25\) per negative plaquette surrounded by a common saturated sign, relative to the best flat unprojected energy. The periodic part of the bound is a degree-32 polynomial inequality checked by [rooted walks](results/phys_moments.json) and [Laurent traces](results/phys_laurent.log). There is no perturbation order. For periods \(La,Lb,\ 4\mid L,\ L\ge84\), all centers align, the two bands have equal Chern sign, and three projected spin structures survive on each component. The full 18-state band has width below \(J/500\) and a gap above it greater than \(39J/500\). Two orientations are locally distinguishable. One orientation has nine topological states.

The local gauging circuit and a bounded vortex separation cost justify applying Kitaev's odd-band parity-gauging result. Each orientation realizes \(\mathcal I_{\pm1}^{\boxtimes2}\), with the same sign on both factors. A dimension-two particle excludes one sixteenfold category times a pointed theory. The [complete rank-nine N/F/R tests](results/phys_category.log) and [independent modular checks](results/phys_data.log) verify both choices of data. The order is weakly integral, of global dimension 16. A unit translation exchanges the factors. An imposed seam A239 gives three states per orientation.

**A240.** Set \(a=(2,0), b=(0,2)\) with the same sites and pairs. The proof gives four chiral Ising copies, rank 81 per orientation and global dimension 256. Translations and a quarter-turn have dihedral image of order eight on the factors. This is an exact spatial symmetry action. The bulk gauge fields are still signs.

The potential contribution is this small-cell exchange realization and the uniform sector proof. The intrinsic orders are known products. Neither L2, dynamical permutation gauging nor stability against arbitrary small perturbations is claimed. The weakest input is the standard correspondence from the gauged Chern band to the braided category. A separate operator-algebraic derivation is open here. The smallest extension is control under a transverse field on the centers. The cancelled Round 12 text is [archived](results/phys_cancelled_model.txt).

## Round 11 · Rigidity of commuting face sums

The result meeting the alternative target is a class theorem with a quantitative test for proposed escapes. **No clock-free L1 or L2 example meeting the specification was established.** [FLAGSHIP_GAP2.md](FLAGSHIP_GAP2.md) gives the terms, hypotheses, circuit, inequalities and independent checks. [Literature screen](NOVELTY_GAP.md#round-11).

### A215, A216, A220 and A222

Take a periodic trivalent polygonal tiling with simple faces of length at least four and the intersections specified in §1. Give each vertex at most four states. Allow arbitrary centered pair matrices on the perimeter and arbitrary fields in each face sum. Require the sums to commute, a common minimizing space, and noncommutation between the two terms at each corner of each face. No flux signs or Pauli representation are input. The six endpoint algebras force dimension four, contributions of operator Schmidt rank one, and zero fields. In even-bit-triple coordinates \(Z_i\) reads slot i and \(T_i\) flips slots \(i,i+1\), cyclically. The two contributions on an edge between slots i,j are real multiples of \(Z_i\otimes T_j\) and \(T_i\otimes Z_j\).

On the torus there are \(2^{c+o/2}\) residual states per vector of the fixed-character factors, with o odd faces and c components of the bipartite double cover. A density of odd faces leaves extensive degeneracy. In the even case take bipartite periods. Local indistinguishability forces a single sector and one line per bounded group. A finite-depth rotation and half-edge CNOTs decode the **whole** vacuum to the untwisted toric code. This covers arbitrary pair interactions within disjoint bounded groups generated by those face words, including matched exchange. Overlapping interacting groups or inactive corners are outside the conclusion.

**Physical test A222, R0, L0.** Replace each square-grid vertex by a little square of four spin–orbital ququarts \(N,E,S,W\). For clockwise edges take \(-J(IZ\otimes XI+IX\otimes ZZ)/2\). Join N to S one cell north and E to W one cell east with \(-J(ZI\otimes XX+XX\otimes ZI)/2\). Add \(J(\sqrt2+\sqrt{4+2\sqrt2})\) per cell. A programmable ququart circuit array is a possible platform. The exact single-polygon matrix factors on squares and octagons give
\[
  \Delta=2J(\sqrt{4+2\sqrt2}-1-\sqrt2)\in(39J/100,41J/100)
\]
on even periods at least four. Each bond has norm J. The square–octagon geometry and Gamma mechanism have direct precedents. This is an exact example of the theorem, with no claim of a new phase. [Six physical pairs](results/r11_pairs.json), [cycle polynomials](results/r11_cycles.json), [independent verification](results/r11_check.log).

### A218, A219, A221, A223 and A224

For an anticommuting crossing and prescribed cylinder charge bases, the smallest possible worst squared leakage in the abstract problem is \(1/(1+\sqrt3)\) for \(D(S_3)\) and \(1/(1+\sqrt5)\) for doubled Fibonacci. A separate conditioning argument removes the length of the strings from a gap test. It needs an exact description of the whole vacuum by commuting local checks, plus the strip and erasure hypotheses of §§5–6. It allows noncommuting physical energies.

![The honeycomb test moves a string off four faces](results/r11_detour.svg)

For example under §7.2 with two-column blocks, one hexagon-supported check per face and scalar compressions of the A191 centers, some original center S must satisfy \(\|[H,S]\|>\sqrt{191}\Delta/96\). For positive physical groups annihilating the vacuum the required change from A191 on some face exceeds \(19J/1000\) in group operator norm. Wider cuts have explicit constants too. Exact cylinder data are an assumption on the proposed realization. A phase label alone cannot certify them. The smallest open microscopic step is a consistent non-Pauli exchange between adjacent stars that evades the local algebra test and gives a uniform full gap. The isolated color-star sign has rank four across its two triples.

Offline reproduction uses **/bin/zsh scripts/r11_run.zsh**. [Sign calculation](results/r11_cross.log), [local algebras](results/r11_local.log), [conditioning](results/r11_blocks.log), [honeycomb detours](results/r11_clean.log).

## Round 10 · A193, clock-free spin–orbital exchange

| Model | Sites, pairs per primitive cell | Degree | Full torus gap in bond units | Order |
|---|---|---|---|---|
| A193, matched hexagons | 4 ququarts, 6 pairs | 3 | \(39/100<\Delta/J<41/100\) | R0, L0 toric code |
| A191, pure \(\Gamma\) | 2 ququarts, 3 pairs | 3 | \(4-2\sqrt3\) | R0, L0 toric code |

[Full term list, energy origin and proof](FLAGSHIP_GAP.md) · [A193 pair file](results/r10_a193_pairs.json) · [A191 pair file](results/r10_a191_pairs.json) · [Independent checker](scripts/r10_check.py) · [Search](NOVELTY_GAP.md)

![Matched hexagons of the interacting honeycomb model](results/r10_faces.svg)

There is one spin and one orbital Pauli doublet per honeycomb vertex, suitable as a four-level spin–orbital exchange model. For black-to-white bond \((r,i)\), join \(b_r\) to \(w_{r+d_i}\) with \(d_i=0,(1,0),(0,1)\) in order. For \(i,j,k\) cyclic in X,Y,Z define
\[
 A=(\sigma^j\tau^i)_b(\sigma^k\tau^i)_w,\quad
 B=(\sigma^k\tau^i)_b(\sigma^j\tau^i)_w,\quad AB=\sigma_b^i\sigma_w^i .
\]
In units \(J/2\) the pair is \(-A-B-t_e(AB-I)\). Set \(t_e=1\) on X bonds with even horizontal coordinate of the black site and zero elsewhere. Both periods are at least four and the horizontal one even. All bonds have norm \(J\). Add the scalar \((\lambda-1)J/2\) per doubled cell using the root in [§5](FLAGSHIP_GAP.md). The exchange ratios involve no algebraic tuning. A191 drops the added exchange and shifts by \(2J\) per original cell, allowing either horizontal parity.

The anticommutation components of A and B are six-cycles. Each has two central products and one \(M_4\) factor at fixed signs. The only global restrictions require even parity of each type of minus sign. All resulting matrix products have multiplicity four. The extra spin-only exchange joins exactly two factors per group, so all energies come from a 16-dimensional algebra with 16 sign assignments. The full gap is \(J(\lambda-\mu)\) for the two isolated roots in §5. The two cheapest defects of one species can occur on distinct matched pairs. The ground space has all signs positive and the unique maximizing vector per pair of faces, leaving the fourfold spectator. Positive groups commute and have a common kernel. Full pair ranks rule out any termwise positive parent for those same vacua. This is exact at the stated coefficients with no effective expansion or clock. The [independent Pauli traces](results/r10_check.log) recover the polynomials directly from the physical exchanges.

A bounded-depth circuit maps the kernel to the closed-loop toric code with pins, yielding the untwisted double **as a category**. The full gap stays above \(27J/200\) along the entire interpolation of the added exchange between zero and one. [§9](FLAGSHIP_GAP.md) checks small generic perturbations by Michalakis–Zwolak, with a possibly split bottom band and no explicit perturbation threshold. No material implementation is demonstrated.

The pure \(\Gamma\) limit already appears in [Chulliparambil et al.](refs/r10_2010.14511.pdf). The proposed contribution is the matching of spin exchanges with the exact interacting spectrum, finite-size gap and circuit. Priority remains open. The obstacle to higher categories is now concrete. A195 and A196 show that keeping the local center signs sharp forces a separate toric factor even with interacting residual degrees of freedom. This rules out the pure \(S_3\) double and doubled Fibonacci under those hypotheses. An immediate target is an interaction that relaxes at least one family of signs while retaining a bounded local spectral problem.

The uniform extension of the same exchange in [§10](FLAGSHIP_GAP.md) puts the spin term on **every** bond. A204 proves exact fourfold degeneracy and a charge gap greater than \(J(1-t)^3/514\) for \(0\le t<1\). A205 also controls the neutral excitations and proves a **full** gap greater than \(4J/25\) at \(0\le t\le1/16\) by a convergent Kirkwood–Thomas equation. The bulk order is toric along that interval. [Exact local checks](results/r10_uniform.log) include the second-order coefficient. This supplementary result leaves grouped frustration freeness open for nonzero uniform coupling. The complete finite-block solution and the full-strength result concern the matched model.

Independently, [A197–A199](FLAGSHIP_GAP.md) give \(J/\Delta\ge\sqrt{(\sqrt5-1)/4}/\max_i c_i\) under the exact doubled-Fibonacci cylinder hypothesis, where \(Jc_i\) sums microscopic commutator norms with one of two crossing strings. The leakage constant is sharp for compressions. With logical charge measurements of error \(\eta\), subtract \(8\eta\) under the square root whenever it stays positive. The estimate depends on strip costs and can be weak for a generic system. [Exact tests](results/r10_cross.log). These conclusions do not change the earlier L2 gap bounds.

## Round 9 · A164 and A168

### What the termwise results settle

[A178–A179, §13](FLAGSHIP_DIM2.md) sharpen A152 for the actual clock encoding. On sufficiently large tori with \(n\) translates, **even one** A164 or A146 vacuum forces at least \(104^n\) common zeros in any termwise positive pair parent on the same sites. Blocking the next crossing with a neighbor at position 18 separates the first 18 clock amplitudes. The vacancy and the first twelve positions can then be chosen independently in every cell. Conditioning the clocks leaves the bare Fibonacci state with full one- and two-edge supports, so all \(3n\) data bits become free. [The support checks](results/r9_prefix.log) cover both clock ratios. A168 always has the factor \(13^n\) per retained logical dimension, without a full-rank data assumption. This obstruction survives an on-site embedding in qutrits.

I found no unrestricted positive-pair qutrit realization, even for the toric code. [A158, §1](FLAGSHIP_DIM2.md) instead excludes exact one-site indistinguishability if **one** pure common zero has a rank-three center and three distinct leaves \(p\) with \(\mathrm{rank}\,\rho_{ip}\le\mathrm{rank}\,\rho_p\le3\). The proof produces a single nontrivial action with three one-site implementations. Every pair misses at least one. This handles singular contractions and strictly positive conditional entropy, with no restriction on the exterior. The middle pair of the [six-site Motzkin state](results/r9_termwise.log) has rank six. The proof gives no size-independent distinguishability estimate for approximate codes.

[A172, §10](FLAGSHIP_DIM2.md) excludes fixed torus rank greater than one for periodic spin-one pair kernels given by proper sums of spin channels, with every site on some bond forbidding spin two. Bond-specific spin frames are allowed. A branching graph of two- and three-site AKLT segments has an [empty eight- or nine-site intersection](results/r9_cartesian.log). Otherwise component multiplicity forces rank one or at least \(2^L\) on an \(L\times L\) torus with common zeros. For ordinary site-transitive invariant models the uncovered case has a ferromagnetic multiplet. [§11](FLAGSHIP_DIM2.md) also excludes generic qutrit constraints with a rank-five cover on a two-dimensional component. On the nearest-neighbor honeycomb with three positive forbidden ranks, sum at most four gives a product zero without fields. Sum at least six generically gives no common zero, even with translations tied. Sum five and specially chosen higher-rank equations remain open. A150 still lacks a working termwise clock.

### A164 · Doubled Fibonacci on qubits

Choose a triangular torus with both periods at least ten. Use one qubit on each undirected nearest bond and 124 private clock qubits at each center. [Sections 2–3](FLAGSHIP_DIM2.md) give the full local lists and the [translated coefficient file](results/r9_pairs.json) is sufficient to construct the Hamiltonian. With \(s_x=|0\rangle\langle1|_x,\ n_x=s_x^\dagger s_x\), it has the form
\[
 H/J=\sum_i\left[
 \frac{1-N_i}{128}+N_{A,i}(N_{A,i}-1)
 +8\sum_{\ell\in i}\left|\sum_x w_{\ell x}s_x\right|^2
 +8\sum_{(x,q,V,h)\in i} n_x(1-hV_q)/2
 +\sum_{k=0}^{5}E_{ik}+\sum_{k=0}^{2}D_{ik}\right].
\]
Here \(|R|^2=R^\dagger R\), \(N_i\) counts all clock excitations in the cell and \(N_{A,i}\) the first 24. \(E,D\) are (4),(5) of the specification. They expand into fields, signed exchange and pair densities. The [row lists](results/r9_rows.json) specify \(w,V,h\). The complete number and local program group is positive, as are the exclusion groups. The individual expanded pair terms need not have a common minimum.

The key change is a three-position equation \(s_{x_0}/w_0+s_{x_1}/w_1=L\) with two fields that force the branch amplitudes into complementary eigenspaces of a single data qubit. Its signed hops allow a vanishing branch. Eleven weighted splits implement a recoupling with a data-independent squared norm \(73/16\) on the private positions. Four such moves and a digon suffice. Reading two checks directly on the branches avoids a separate suite of vertex guards. Across translates the two tested corners cover both vertex sublattices. The [decoder](scripts/r9_check.py) verifies every coefficient and checks both orders of the guarded identity on all 4,096 disk columns, including the 1,161 invalid inputs with nonzero unguarded response.

| Model | Qubits per translate | Distinct pairs | Maximum degree | Certified gap interval in units of its own \(J\) |
|---|---:|---:|---:|---|
| A146 | 351 | 2,705 | 641 | \([1/97\,147,1/25\,325]\) |
| **A164** | **127** | **1,050** | **92** | \([1/89\,962,1/9\,269]\) |

An exact comparison charges wrong numbers and collisions, reduces the remaining kinetic estimate to a 29-position scalar tree and leaves commuting data failures. Conditioning on the six neighbors of one failed test gives the [full lower bound](results/r9_gap.json). [A177, §12](FLAGSHIP_DIM2.md) uses an unfilled puncture and a profile resolving each flip into four groups. Its [physical quadratic forms](results/r9_upper.json) place at least \(L_xL_y\) excited levels below the upper endpoint counting multiplicity. The two intervals overlap. No improvement in the actual gap at fixed largest contact is inferred.

The entire zero space is \(\mathcal U(\Omega\otimes\mathcal G_{\rm LW})\) in (13), of rank four. A uniformly gapped local path removes the bounded-depth dressing and the scalar clock. The string-net center theorem and nondegeneracy of the [verified Fibonacci gauge](results/r9_category.log) give \(Z(\mathrm{Fib})\simeq\mathrm{Fib}\boxtimes\mathrm{Fib}^{\rm rev}\), global dimension \(5\varphi^2\), L2. This is an exact ground-space, gap-bound and phase solution. The clock numbers are conserved, but a reduction of the remaining excited sectors would be needed for full-spectrum R0. There is no perturbative order, R1 expansion or assumed remainder bound.

### A168 · All unitary fusion categories on qubits

[Sections 7–9](FLAGSHIP_DIM2.md) specify a second Hamiltonian for every fixed unitary fusion category in orthonormal bases with its positive spherical structure. Use the same exclusions, the first 29 positions for \(N_A\), chemical coefficient \(1/(120H^2)\) and unit program multiplier. Here \(e,m\) count bits for simple labels and fusion digits as in (16), and \(H=6e+4m\) is a depth bound. Each binary query tree records a word, then projects the mutable bits onto a common plus vector on designated leaves. All other outcomes remain in the Hamiltonian. Scalar rows (18) between the leaves of two trees now implement an arbitrary unitary on the data, including complex associators. The signed orientation conventions and reduction to a digon follow [D18–D24](../D/THEOREM_COMPILER.md). This part requires full category data.

With \(C(s,t)=(2+2t)2^s-2\) and \(L=1/\lceil\sqrt{2H}\rceil\), the cell and a conservative bound are
\[
\begin{split}
 n &= 29+3e+2m+6C(3e+m,0)+12C(3e+m,m)\\
   &\quad+8C(5e+2m,e+2m)+C(4e+2m,2e+2m),\\
 \Delta/J&\ge\frac{(9/14)^{12}L^4}{1020\cdot2^{2e+2m+1}(1+6H)} .
\end{split}
\]
The comparison uses 27 scalar leaves on a 56-position tree. The phase path gives the braided center at category level. For A169 use [H3](../B/results/r2/h3.json) with \(e=3,m=0\). [The exact field calculation](results/r9_h3.log) checks orthogonality, the full pentagon, duality and digons. [Evaluating the sharper tree bound](results/r9_general.json) gives 2,172,912 qubits per cell and \(\Delta\ge J/1\,160\,376\,969\). This L4 example has bulk \(Z(\mathcal H_3)\) and twelve torus vacua from the known center. The formula specifies the coefficients without exporting millions of qubits. The center's braided tables were not recomputed.

**Physical scope and next steps.** Both models use periodic finite-range qubit pairs, with programmable exchange and conditional fields as in superconducting circuits. Their exact proofs use fixed finite coefficients. Even A164 has 58 distinct nonconstant coefficient values in its file. A single \(J\) gives no microscopic symmetry enforcing them. The cell size, calibration and wiring remain significant P limitations, especially for A169. Neither establishes robustness to arbitrary fabrication errors. A sharper physical target is a low-degree implementation with fewer independent contact ratios. The sharp termwise target still requires going beyond the obstructions above. [The literature audit](NOVELTY_DIM.md) compares all surviving cards. Priority remains provisional. The offline check runs with `zsh scripts/r9_run.zsh` from this directory.

## Round 8 · A146, doubled Fibonacci on qubits

Use [FLAGSHIP_DIM.md](FLAGSHIP_DIM.md) §§1–4 with (16) for every support and coefficient, or the [expanded Hamiltonian](results/r8_pairs.json). Each triangular-lattice translate has 348 clock qubits and three shared honeycomb edge qubits. The Hamiltonian sums occupation terms, signed exchange, pair densities, and \(nX,nZ\) between clocks and data. A146 has 2,705 distinct pairs per translate, maximum degree 641 and additive constant \(3073J/1024\) per cell. A144 uses the [same local blocks](results/r8_cell.json) with all-pairs number charging, for 62,807 pairs. Both are **grouped frustration free**. All positive groups are sums of one- and two-qubit terms. No termwise qutrit realization is asserted.

The clock first excludes simultaneous work at adjacent faces by exact cancellation at the exit of each four-position step. It tests branching and implements four recouplings and a digon reduction. Scalar exchange through intermediate qubits with additive, data-dependent potentials implements each reflection by completing squares. The four combinations of hopping and field signs make the intermediate norm independent of the data. This gives a local unitary change of coordinates and a lower bound by a constrained 41-position scalar tree with endpoint tests. At zero energy both saturate. The [independent check](results/r8_check.log) obtains both orders of the guarded loop identity on all 4,096 disk inputs and checks the 512 shared-edge tensors. The [pair decoder](results/r8_pairs_check.log) independently reads all 3,350 nonconstant operator coefficients.

For every \(L_x,L_y\ge10\), on the **full periodic tensor product**, the ground space is (14), a bounded-depth encoding of the explicit scalar vacuum and the Levin–Wen data space. In particular
\[
       \dim\ker H=4,\qquad J/97\,147\le\Delta\le J/25\,325 .
\]
The [lower certificate](results/r8_sharp.json) uses §10 of [A23](FLAGSHIP_A23.md) and one failed commuting test. The [upper certificate](results/r8_upper.json) uses one unfilled puncture per trial state. A uniformly gapped finite-range path to the string net and the modular center theorem give **L2** at category level, \(Z(\mathrm{Fib})\simeq\mathrm{Fib}\boxtimes\mathrm{Fib}^{\rm rev}\), of global dimension \(5\varphi^2\). [Frozen exact gauge checks](results/r8_category.log) cover both braided presentations.

This is an exact ground-space and phase solution at fixed \(J>0\), with no perturbative order, thermodynamic selection or unproved stability assumption. A complete reduction of the interacting excited sectors would still be needed for full-spectrum R0. There is no R1 expansion. The model reaches minimum nontrivial site dimension for grouped positivity. For P the large cell, high degree, chemical coefficient \(1/1024\) in A146 and many calibrated ratios are serious limitations. A programmable superconducting qubit array is a possible setting. No small natural material cell or error tolerance is established.

The remaining sharp dimension question is termwise positive pairs on qutrits. §12 proves an obstruction under extra entropy hypotheses. §15 gives an independent obstruction whenever even one ground vector has exactly one occupied site in a subset with three or more possible positions and a unique vacancy at each site. Arbitrary exterior entanglement is allowed. For (14) specifically, any termwise pair parent containing it has at least \(4\cdot2^{L_xL_y}\) zero states. A local two-qutrit controlled sign works in a selected sector, but a termwise clock enforcing that sector and connecting it to the next step remains open.

The [targeted review](NOVELTY_DIM.md) checks the background claims and distinguishes this result from finite-group clocks, quantum 2-SAT constructions, perturbative string nets and two-body blockade models. It supports a candidate novelty claim for the combination of exact finite-volume kernel, qubit pairs, full gap and non-weakly-integral order. Priority is unverified. Run the offline verification with `zsh scripts/r8_run.zsh` as described in §16 of [the specification](FLAGSHIP_DIM.md).

## Round 7 · A130, a 3D fracton magnet with immobile Fibonacci permutation defects

Use [FLAGSHIP_FRACTON.md](FLAGSHIP_FRACTON.md) for every coefficient, support, proof, check and non-claim. The recommended [127-site cell](results/r7_stop.json) has 3 qubits, 3 qutrits and 121 ququarts. The [expanded Hamiltonian](results/r7_pairs.json) has 551 genuine pairs, maximum degree 48, with a constant of 35 per translate in units of \(J\). A129 [uses 125 sites](results/r7_cell.json) and 555 pairs. Both are translation invariant with one energy \(J\). The addressed transitions suggest multilevel superconducting circuits. The large cell, small gap and many calibrated complex amplitudes are substantial costs. I have no native material proposal.

An X-cube field determines a two-sheeted cover of each resolved square layer. Its exchange connection is \(A=(\delta_z u_x+\delta_x u_z,\delta_z u_y)\). Its flux is precisely the cube parity. At every odd cube the lifted surface branches. Each coordinate plane has even total parity, which makes an isolated corner immobile. Each filled cover carries \(Z(\mathrm{Fib})\), identified by the spherical string-net and center theorems with [exact NFR checks](results/r7_fusion.log). The even subgroup of global sheet switches acts on that state space. For the allowed bare coplanar arrays the vacuum-channel growth per corner is \(1+\varphi^2\), of noninteger square. Four separated corners have four channels, eight have 197. This is an L2 witness on restricted excitations. A single modular category of 3D particles is not assumed.

The Hamiltonian sums affine occupation penalties, a hopping path with framed controlled operations and local readouts. A130 adds two positive terms that stop the path at a failed cross or cube test. The complete product of pulled-back successes is the commuting data projector in each cell. The scalar path and conditional variance argument gives a full gap for every \(L_x,L_y,L_z\ge6\), throughout the original tensor product. In A130,
\[
 \dim\ker H=2^{2L_x+2L_y-3}(22^{L_z}+7\cdot6^{L_z}),\qquad
 J/75\,904\,993\le\Delta\le J/847\,188 .
\]
A129 has lower bound \(J/74\,156\,075\) and the same upper bound. The kernel and a uniformly gapped phase path are exact. A130 has the additional invariant subspaces of Eq. (15), on which the Hamiltonian acts as identity on the fusion indices times a scalar clock problem. No perturbation order or unproved stability input is involved. A full R0 solution would still need a reduction of the remaining interacting clock and data sectors. A practical next target is a shorter path with a larger physical gap.

The [novelty review](NOVELTY_FRACTON.md) credits Williamson–Cheng for the swap-gauged Fibonacci idea and Vadali et al. for closely related composite planar symmetry constructions. The novelty candidate is the pair Hamiltonian with explicit sector, count and gap proofs. I have no proof of a distinct foliated equivalence class. For an offline replay use `zsh scripts/r7_run.zsh`.

## Round 6 · A fermionic spin state sum with fusion multiplicity

**A113** realizes the Aasen–Lake–Walker theory of \(\mathcal S=SU(2)_6^{\rm even}/\psi\) on a honeycomb with triangular primitive periods at least six. [FLAGSHIP_FERMION.md](FLAGSHIP_FERMION.md) gives the exact theorem and [the cell](results/r6_cell.json) gives the microscopic coefficients. Use the spin signs of equation (4) on each odd summand of the file even with periodic boundaries. The preferred implementation has 71 spin ququarts and 20 two-orbital fermion sites per cell, with 427 distinct pairs. It uses physical fermions, pairing and arbitrary on-site matrices of the stated degree. Programmable ququarts coupled to superconducting islands are one possible platform.

The Hamiltonian in units of \(J>0\) consists of squared affine occupation and ownership charges, path terms \(r^2[A]+[B]-r(T+T^\dagger)\), and single-wire failures controlled by clock positions. The charge squares expand into on-site and pair contacts. Of the 222 transitions, 86 are scalar, 118 have two even data summands in quadrature and 18 have two odd data summands. In the last case \(T\) multiplies an odd clock matrix unit by the sum of two anticommuting one-site involutions divided by \(\sqrt2\). Each summand is even on two sites. Two such steps coherently separate an internal fusion digit from the total parity. Four graded changes of tree and a digon test implement the vacuum flux. The digon also forces one vertex sublattice. A separate guard tests the other.

The [signed pentagon](results/r6_pentagon.log), [ordinary braided lift](results/r6_auto.log) and [parity shifts and Racah signs](results/r6_lift.log) fix the category. The [independent physical decoder](scripts/r6_check.py) tests the one-sided disk identity on every exterior word, including all 1,584 legal columns. The [overlap check](results/r6_overlap.log) verifies commutation on 1,920 strips with both orderings. The microscopic contacts themselves need not commute. Their signed terms have positive groupings.

In the zero-charge sector the translated triangle owners exclude simultaneous access to shared targets. Products of **even physical** transports identify the exact kernel with the spin-net ground space dressed by the scalar clock amplitudes. The ancillary state has a uniform gapped path to a product. Conditioning on a free face and using the six-neighbour variance bound of A23 §§4,10 gives the lower estimate on the whole microscopic Hilbert space. A centered edge projector with two clock profiles gives the upper estimate. [Exact constants](results/r6_gap.json) give
\[
    J/2\,676\,813\le\Delta\le 23\,019\,228J/6\,618\,945\,437\,471 .
\]
The construction uses no perturbative expansion or scale limit. **A116**, [§9](FLAGSHIP_FERMION.md#9-a116--option-with-fermions-on-every-site), replaces every spin by fermionic degrees of freedom. This gives 736 two-orbital sites, 2,188 addressed pairs, the same phase and \(\Delta\ge J/194\,245\,090\). [The cost check](results/r6_binary.log) covers the substitutions and the estimate. [A second decoder](scripts/r6_fock_check.py) checks the [all-fermion coefficients](results/r6_fock.json) across 139 physical products and 21 readouts.

With the physical fermion retained the particles form the nonsplit braided category \(\mathcal B\boxtimes_{\rm sVec}\mathcal B^{\rm rev}\) for \(\mathcal B=SU(2)_6^{\rm even}\). Its FP dimension is \(48+32\sqrt2\). The orbit \(Z=[1,1]\) in integer-spin labels obeys \(N_{ZZ}^Z=N_{ZZ}^{\psi Z}=2\), hence **L3**. See the [orbit computation](results/r6_particles.log) and [spin sewing](results/r6_torus.log). Graded torus dimensions are \(4|0\) if either cycle is antiperiodic and \(2|2\) if both are periodic.

The ground space, spin theory and gap bounds are exact. A solution of the remaining kinetic and readout spectrum would be needed for a full-spectrum R0 claim. The model is nonperturbative, so neither R1 nor R2 describes its proof. The physical weaknesses are the large cell, the small gap even from above, and calibration of the algebraic coefficients. The [targeted search](NOVELTY_FERMION.md) found published instances of this spin theory and its associator. It found no match for the full pair realization with a proved uniform gap. Priority remains provisional.

## Round 5 · A cubic magnet with chiral Fibonacci surface ribbons

**A91 + A97** is the new model. [FLAGSHIP_WW.md](FLAGSHIP_WW.md) specifies every microscopic term and proves the theorem. The [153-site cubic cell](results/r5_bulk153.json) and the [A94 variant on 180 sites](results/r5_bulk180.json) are alternative implementations of the same surface theory. They have respectively 4,275 and 1,074 distinct interacting pairs per cell. Every site is a qutrit or ququart. Every summand has support on at most two sites. Individual terms can be signed, with a positive grouping having a common zero.

Take the point-split cubic graph with a hub and three leaves per old vertex, retaining horizontal squares at both smooth slab surfaces. For each square use a particle clock. Each corner grants at most one of its twelve incident squares access to data. A denied query receives the entire probability mass of the unavailable continuation. The selector state is then a product over old vertices, followed by a layer of conditional clock preparations scheduled in finitely many colors. The data dressing is an additional finite-depth circuit. This proves exact preparation of the **ancillary** factor from a product, with no limiting path argument.

In units of one \(J>0\) the Hamiltonian sums occupation and answer penalties, selector and clock hops, and single-wire rejection tests. Each controlled recoupling uses a hop labeled by the sum of two commuting involutions in quadrature, expanding into two clock–data bonds. Two pairs of controlled reflections per crossing implement the signed \(R\)'s, then eight changes of fusion basis reduce the resolved decagon to a digon. Three short arms and the final digon test recover every trivalent constraint. [Sections 1–5](FLAGSHIP_WW.md#1-resolved-lattice-and-smooth-cut) give the matrices and the complete guarded local identity. [Independent checks](results/r5_plaquette.log) cover all 1,024 exterior words. [Neighboring insertions](results/r5_geometry.log) commute on all overlap types. The pair magnet itself is noncommuting.

The serialized coefficients use the mirror projection of Walker–Wang p. 10. To reproduce their printed signs with the same \(R\) data evaluate all coefficient polynomials at \(z^{-1}\) with \(t>0\) fixed. This exchanges the two chiralities. [The comparison](FLAGSHIP_WW.md#2-reference-operators-and-orientation) includes the telescoping change of \(F\) convention. The [slab generator](scripts/r5_slab.py) gives every boundary contact. The [link check](results/r5_slab.log) independently traces the capped surfaces.

There is no perturbative order. Conditioning first on the selectors and then on the affected face reduces the gap estimate to product variances and tree resistances. [Theorem and constants](FLAGSHIP_WW.md#7-uniform-gap) apply on the full tensor product for periods at least five and slab height at least one. For the compact version
\[
     J/95\,917\,324\,515\ \le\ \Delta\ \le\ 4J/2\,453\,367\,609 .
\]
For A94 the bounds are \(J/100\,549\,504\,171\) and \(4J/3\,400\,281\,423\). [The independent audit](results/r5_audit.log) reconstructs both from the physical term files.

Cutting the RT space of the thickened graph on every attaching circle selects the vacuum label there. Each cube contributes an unmarked sphere. The closed three-torus ground space has rank one and the slab has two independent torus factors of rank two, giving **rank four**. The [punctured surfaces and ribbon action](FLAGSHIP_WW.md#8-surface-count-chirality-and-an-upper-bound) distinguish the two chiralities at category level. The [verified data](results/r5_category.log) have \(R^{\tau\tau}_{\mathbf1}=e^{-4\pi i/5},R^{\tau\tau}_{\tau}=e^{3\pi i/5}\) on one surface, conjugate on the other. Each is L2 with global dimension \((5+\sqrt5)/2\) and \(c=\pm14/5\bmod 8\). A pinned pair on one torus has six sector minima at energy \(2J\) for the whole slab. The invertible bulk supplies the relative framing response. This does not produce an isolated strictly 2D chiral Hamiltonian.

The kernel, full gap and sector minima are exact. The complete excited spectrum is open, so I do not assign full R0 or a perturbative R level. Programmable superconducting qudits are a possible setting. The small gap, dense connectivity and unprotected calibration make the physical bar the weak point. An immediate research target is a smaller set of native couplings that enforces the recouplings and phases. [The targeted search](NOVELTY_WW.md) found no public match for the complete combination, subject to incomplete coverage. The reference Walker–Wang physics and the general nonperturbative gadget idea have clear precedents.

## Earlier two-dimensional models, 21 December 2026

The authoritative specifications are [FLAGSHIP_A23.md](FLAGSHIP_A23.md) for doubled Fibonacci and [FLAGSHIP_A21.md](FLAGSHIP_A21.md) for the tetrahedral double. The older cells and estimates below document the derivation. The current choices use finite, fixed couplings, site dimension at most four, and no perturbative expansion. One particle per cell moves through local changes of basis and tests a loop or a gauge projection. Adjacent moves exclude one another only where the data actions conflict.

| Model and specification | Sites per cell | Physical interactions | Full gap in units of \(J\) |
|---|---:|---|---|
| **A59**, doubled Fibonacci, [coefficients](results/r4_fib22.json) or [sparse charging](results/r4_fib22_sparse.json) | **22** | Two-body, grouped positivity, 239 or 118 distinct pairs per cell | \(1/2971184\le\Delta/J\le1/39456\) |
| A43+A46 with explicit reservations, [A47 coefficients](results/r3_fib23.json) | 23 | Two-body, grouped positivity | \(1/2971184\le\Delta/J\le1/39456\) |
| A60, doubled Fibonacci, [coefficients](results/r4_fib14.json) | 14 | Also three-body assisted hopping and a blockade | \(1/69335\le\Delta/J\le1/9486\) |
| **A74**, doubled Fibonacci, [complex factors](results/r4_fib98.json) | **98** | 324 individually frustration-free, unit-strength projectors on one or two sites | \(\Delta/J\ge1/70866371\) |
| A64 / A70, doubled Fibonacci, [real factors](results/r4_fib110.json) | 110 | Individually positive, frustration-free one- and two-site terms, optionally all unit projectors | \(\Delta/J\ge1/64155915\) or \(1/127649184\) |
| **A66**, [tetrahedral double](results/r4_tetra17_fast.json) | **17** | Two-body, grouped positivity, Gaussian-rational coefficients | \(\Delta/J\ge1/1119353\) |

The torus kernel is exact. A uniformly gapped local path identifies the category as \(Z(\mathrm{Fib})\) (rank four, L2) or \(\operatorname{Rep}D(A_4)\) (rank fourteen, L1 with fusion multiplicity two). A58 rules out a termwise frustration-free pair parent of the *same* compact Fibonacci kernel. A64 and A74 change its encoding. [WALK_STABILITY.md](WALK_STABILITY.md) covers small perturbations of all the entries above. It gives a separated band with vanishing width and no practical tolerance.

For A74, [§15 of the Fibonacci specification](FLAGSHIP_A23.md) gives the two pair equations that let a single control select identity, a swap, or a Fibonacci reflection. This saves twelve sites. Section 16 proves that within the specified positive reflection family, a common zero fixes all four recoupling angles and the digon weight separately at every face. This remains true with spatially varying parameters. On compact subsets the energy cost is comparable to the sum of their squared deviations. The starting gate forms and relations between entries within each gate remain assumptions.

The proof establishes the ground space, phase and uniform full gap. The interacting excitation spectrum prevents a full R0 designation. There is no Schrieffer–Wolff order or scale hierarchy. Programmable multilevel superconducting circuits are a potential platform. The number and arrangement of separate couplings, including calibrated rotations, are the weak point for P. The most immediate open physical step is a small set of native interactions enforcing those rotations. [NOVELTY_A23.md](NOVELTY_A23.md) compares the precise claims with prior work and records limitations of the search.

## Historical guide

**Round 3.** For the complete Hamiltonians start with [FLAGSHIP_A23.md](FLAGSHIP_A23.md) and [FLAGSHIP_A21.md](FLAGSHIP_A21.md). Section 11 below records the choices that reduce the cells to 23 and 18 sites. [WALK_STABILITY.md](WALK_STABILITY.md) proves the perturbation statement for both. The numerical sizes and open questions in §§1–10 refer to the earlier rounds.

**Round 2 guide.** The 20-site tetrahedral and 25-site Fibonacci cells start in §6. Section 7 proves lower bounds within the same class. Section 8 gives individually frustration-free terms with 90 and 125 sites for pairs alone, or 63 and 86 allowing a three-site blockade. Section 9 tests the original B05 interactions. See §10 for literature and replay, [CLOCK.md](CLOCK.md) for all-index spectral inequalities and [THEOREMS.md](THEOREMS.md) for the finite-gauging and Temperley–Lieb theorems. The remaining exclusion dynamics prevent a full R0 claim.

## Scope of the round 1 result

These are exact two-body Hamiltonians on **unconstrained tensor products**. They have a closed-form entire ground space, a size-independent spectral gap bound, an exact sector reduction and explicit excited sectors carrying the target anyons. There is no Schrieffer–Wolff expansion. The price is a large decorated cell and a remaining interacting stochastic spectrum. I do not claim the requested small-cell P + full R0 result. In particular a soluble ground space of a stochastic Hamiltonian does not give its full excitation spectrum. Frustration freeness here refers to the positive terms **with the charging and ownership squares kept grouped**. Expanding those squares gives a Hamiltonian of body order two. The individual summands in that expansion need not be simultaneously minimized.

The common physical idea is a mobile excitation in each cell. A cell first reserves the neighboring spins that it shares, then tests a charge or a flux by a walk through local transformations. Only one reservation in a triangle is permitted. All forbidden states have finite energy. The controls are exchanges of excitations, level-selective transitions and density interactions. A possible setting is a programmable array of capacitively coupled multilevel superconducting circuits, with a charging energy per cluster. The required connectivity within a cluster, accuracy of matrix elements, and static implementation are engineering assumptions. No material realization or small-error tolerance is claimed.

The next sections specify a Hamiltonian by local rules. Clock sites count as microscopic sites throughout. The data and ordered lists of gates for the two models are given below. All operations on data in those lists are used to **specify static bonds**. There is no external circuit running in time.

## 1. Microscopic rule

Let the interaction graph of the checks be covered by triangles. Each pair of checks with overlapping data must be in a common triangle. Let the maximum degree be at most 12. A cell is responsible for a commuting projector test, or several simultaneous tests at the same location. Use units of one common energy \(J>0\).

* Each triangle has one four-state spin with basis free, owner 1, owner 2, owner 3. Each owner is one vertex of this triangle.
* Each clock site has a vacuum and at most three occupied states. A location is one of the occupied states. Let \(N_i\) sum the nonvacuum projectors of all clock sites in cell \(i\). Include \((N_i-1)^2\) in \(H/J\). This expands into a constant, single-site energies and two-site density couplings, even for a cell with many sites.
* The clock graph within a cell is an oriented tree, outward from a root. Before the data operations it has a stem. Each reservation uses one within-site step on a clock site jointly with its triangle spin. That step joins (before, free) to (after, owned by me). Consecutive steps can share a middle location on a ququart. Use two reservations per ququart, with the last single reservation on a qutrit if needed. Join sites by ordinary hops. An ordinary hop from a location on one site to a location on a second site joins (occupied, vacant) to (vacant, occupied), annihilating every other pair. The root is the first before-state.
* On each incidence \((i,t)\) add the square of the difference between the triangle's indicator of ownership by \(i\) and the number of occupied locations of clock \(i\) past that reservation, **including** the after-state. This too is at most two-body. Every step preserves the differences and \(N_i\). In particular a blocked reservation costs zero kinetic energy at the blocked side. It is not a hop with a diagonal term left behind.
* On an edge with source \(u\), destination \(v\) and unitary \(U\), put the positive term
\[
 h_{uv}(U;r) = r^2 |u\rangle\langle u| + |v\rangle\langle v|
 -r (|v\rangle\langle u|\otimes U+\mathrm{h.c.}).
\]
Identities on spectator factors are implicit. The two labels mean the **joint** states just described for intersite hops or reservation steps, with \(U=I\). A within-site hop may use \(U\) on one other spin. A controlled identity hop between two locations on one site is \(h_{uv}(I;r)\otimes P\) for a single-spin projector \(P\). The coefficient \(r\) is \(1/4\) for the first four edges of the stem and one thereafter. The three-reservation stem already has four edges counting the hop between its two sites. Energies of all positive edge terms are bounded by \(2J\).
* Join the end of the stem to the input of the first gate by an ordinary hop. Join successive gates and the readout in the same way. A single-spin unitary, if needed, is a within-site step on a qutrit. In a list of gates, single-spin basis changes can be carried forward for free as described next.

### A controlled gate on two data spins uses just two clock sites

Take two ququarts with occupied states \((a,u,v)\) and \((x,y,b)\). For a projector \(P\) on the control write \(Q=1-P\). All these edge ratios are one. Include

1. the conditioned edges \(a\! -\! u\) on \(P\) and \(a\! -\! v\) on \(Q\),
2. the edge \(u\to v\) with a unitary \(V\) on the target,
3. ordinary hops \(u\! -\! x\) and \(v\! -\! y\),
4. the edges \(y\! -\! b\) on \(P\) and \(x\! -\! b\) on \(Q\).

For \(P\) the path is \(a,u,v,y,b\) with the additional leaf \(x\) at \(u\). For \(Q\) interchange \(u,v\) and \(x,y\). The extra leaf is essential for equal graphs. The controlled permutations fix both endpoints and the intervening target unitary leaves the control unchanged. Thus in the common tree the middle step transports by \(P\otimes V+Q\otimes V^\dagger\). Choosing \(V^2=U\) gives a controlled \(U\) followed by the local frame change \(V^\dagger\). In detail, if physical data are in frame \(W=\bigotimes W_k\) relative to the listed circuit, use \(W_cPW_c^\dagger\) and \(W_t V W_t^\dagger\) on the bonds and replace \(W_t\) by \(W_tV^\dagger\) for later gates. A listed one-site gate \(L\) can instead be absorbed as \(W_t\gets W_tL^\dagger\). Conjugate endpoint projectors by the final frames. All frames start as identities. This prescription is exact and may create complicated single-spin axes.

### Readout

A terminal product test \(X\otimes Y\) uses a ququart with input \(a\) and choices \(b,c\). Include \(a-b\) on \(X\) and \(a-c\) on \(1-X\), all at ratio one. Add
\[
 |b\rangle\langle b|\otimes(1-X)+|c\rangle\langle c|\otimes X
 +|b\rangle\langle b|\otimes(1-Y)+|c\rangle\langle c|.
\]
In the matched branch the endpoint energy is \(1-XY\). The wrong branch is isolated and pays at least one. For two tests the two input locations are separate children of the last gate output. A single-spin test just uses one terminal location with the failure projector there. Root tests of private scratch spins are analogous. All terms above are added with a plus sign. These rules and the lists below define \(H\) everywhere, also at multiple or zero occupancy.

## 2. Exact reduction, gap and phase identification

### Local change of basis

If any number or ownership constraint fails, the energy is at least \(J\) since their eigenvalues are integers and the other terms are positive. Work first with one clock per cell and consistent ownership. On reaching its gate region a clock holds *all* its triangle reservations. No two cells using common data can be there together. Different reservation orders cannot deadlock the proof, since reverse steps releasing reservations are always possible.

For each gate relabel the two alternatives by the controlled swaps above. For readout relabel the matched location as the same leaf and the unmatched one as a separate bad state. Unmatched states cost at least one. These relabelings can be done on disjoint clock locations within a cell. Then for each position apply the inverse of the transport from the root along the unique path to that position, controlled on position. This conjugates every hop to the scalar edge rule. In particular it respects the hop across a gate boundary. It transforms endpoint tests to the pullbacks by their listed circuits. No partial transform is applied on the stem. All these operations extend to finite-support unitaries, for instance by acting trivially outside the one-clock sector of the cell. Color overlapping cells to apply them in finite depth independent of system size. On consistent configurations two nontrivial overlapping transforms never occur together. This gives an actual change of basis on the good sector, independent of a choice of data eigenstate.

In the good sector with clean scratch the result is exactly
\[
 H'/J = K\otimes I + \sum_{i,\alpha}
  D_{i\alpha}\otimes (1-P_{i\alpha}),\qquad
 K=\sum_{\text{legal edges}} h_{uv}(I;r).
\]
Here \(D_{i\alpha}\) selects the readout leaf, and \(P_{i\alpha}\) are the original commuting target projectors. The sum defining \(K\) denotes the restriction of the local rules to legal configurations. The dressed check projectors are conserved in this sector. In the scratch construction below dirty scratch labels are also conserved after pullback. Dropping all readouts gives a lower bound in such a sector. A dirty scratch costs a projector onto its cell's root. No assumption of commuting dirty-data checks is needed.

### Uniform bound for the clock gap

For a position \(s\) of a clock write \(w_s\) for the product of edge ratios along its path. Legal clock configurations form a subset of the product of trees closed under moving any one clock to an ancestor. Ownership is uniquely determined. They are connected through all roots. The unique zero of \(K\) is
\[
 \Omega(t)=Z^{-1/2}\prod_i w_{t_i},\quad
 Z=\sum_{t\ {\rm legal}}\prod_i w_{t_i}^2 .
\]
Put \(M\) equal to an upper bound on positions per tree, including the root, with \(M\le 800\) in these examples. Apart from the unique initial stem, all depths of at least four have squared weight \(4^{-8}\). Hence
\[
 \rho=\sum_{s\ne 0}w_s^2\le \rho_*:=1/16+1/256+1/4096+800/65536,
 \qquad 12\rho_*<1.
\]
The same upper bound works if all ratios are multiplied by any \(0<\lambda\le1\).

Conjugation by \(\Omega\) turns the quadratic form into a reversible Dirichlet form for \(\pi=\Omega^2\). Conditional on the other clocks, one site has a rooted subtree with probabilities proportional to \(w_s^2\). The contribution of a parent-child pair to its conditional form is the child's conditional probability times \(|f_c-f_p|^2\). Compare the conditional variance with the mean square difference from the root. Cauchy–Schwarz along each path costs at most \(M\). An edge is then charged by at most \(M\) descendants each of weight no greater than the child's. Thus the conditional variance is bounded by \(M^2\) times this form.

For clarity, the continuous-time heat bath that resamples each clock at rate one has gap at least \(1-12\rho_*\). Couple two copies using common update times and maximal couplings of the two conditional laws. They coincide if all neighbors agree. Otherwise the mismatch probability is at most \(\rho_*\), since both laws have root probability at least \(1/(1+\rho_*)\). The expected Hamming distance has derivative at most \(-(1-12\rho_*)\) times itself. Applying the contraction to a nonconstant eigenfunction on the finite configuration space proves the bound, with no assumption about the thermodynamic limit. The heat-bath form is the sum of conditional variances, so
\[
 K\ge \gamma (1-|\Omega\rangle\langle\Omega|),\qquad \gamma=(1-12\rho_*)/M^2.
\]

A bad clean-data syndrome adds at least one leaf potential. A specified leaf has probability at least
\[
 p_* = 4^{-8}(1+\rho_*)^{-13}
\]
at the physical couplings. In fact all its neighbors can be put at root with probability at least \((1+\rho_*)^{-12}\) by successive conditioning, and then the leaf is available. The same bound suffices for a dirty root penalty. For a position projector \(D\) of probability \(p\), the lower operator \(\gamma(1-|\Omega\rangle\langle\Omega|)+D\) has minimum at least \(\gamma p/(1+\gamma)\), by the two-dimensional block with trace \(1+\gamma\) and determinant \(\gamma p\), or directly when \(p=1\). Consequently
\[
 \mathrm{gap}(H)\ge J\gamma p_* /(1+\gamma)>0 .
\]
This is a conservative bound, with no prediction of a large experimental gap. Ground states are exactly the inverse local change of basis applied to \(\Omega\) times a target ground state and clean scratch.

There is also a physical drawback visible in an **upper bound**. Each tested leaf has probability at most \(4^{-8}\) by conditioning on the other positions, since the root is always available. As a trial state use \(\Omega\) times clean scratch and an orthogonal target state. In §3 a nontrivial one-dimensional character evaluated on one edge multiplies a ground-state wavefunction by a phase and creates two electric violations with no flux. In §4 replace one allowed vertex triple of nonzero ground-state weight by the forbidden triple \(100\) using a local matrix unit and normalize. This state is orthogonal to the code and can affect at most twelve tests, since each of three edges occurs in four tests. Thus by the variational principle the gaps are at most \(2J/4^8\) and \(12J/4^8\) respectively. These are analytic inequalities. The attenuation that makes the mixing proof easy has a substantial energy cost despite simple bare couplings.

### Why this identifies the anyons

In the transformed basis construct an auxiliary Hamiltonian on the full tensor product. Use the same number, ownership, and scalar tree terms, penalize dormant unmatched readout locations by one, and add unconditional target failures and scratch penalties. This is local with a uniform gap by the clock argument and commutativity of the target. Its ground projector is exactly the one just proved. The convex segment from the conjugated physical Hamiltonian to this auxiliary one therefore stays gapped, by comparing both with their common ground-space complement. This avoids a nonlocal projection of the interpolating Hamiltonian onto legal states. Scale all auxiliary hopping ratios to zero. The conditional-variance proof is uniform, and at zero every nonroot legal position has its incoming edge, hence costs at least one. The auxiliary clocks now have a unique product vacuum. This is a bounded-range uniformly gapped path, followed in reverse by a finite-depth change of basis. The auxiliary path can have higher-body terms. It certifies the phase of the stated two-body Hamiltonian.

Equivalently, on a punctured lattice omit the tests at the punctures. In the microscopic model choose \(N_i=0\) there. No lock is held by a missing clock. With the other tests satisfied one obtains exact eigenstates at \(J\) per missing clock, for arbitrary allowed total charge and fusion state at those holes. Any unused private scratch is a removable local degeneracy. The reduced clock ground state is the same for all fusion states at fixed holes. This describes an exact set of excited sectors, including locally trivial holes. It does not assert that a bare clock vacancy has a unique charge or is the lightest quasiparticle. Ground-state equivalence with decoupled gapped ancillary spins, or quasi-local spectral flow along the path, transports the target ribbon algebra. Standard assumptions are the ordinary infinite-plane topological interpretation of the quantum double and Levin–Wen fixed points and invariance under finite-depth unitaries and uniformly gapped local paths. The clock path itself acts only on the ancillary factor once the target ground space is isolated. No extrapolation from torus rank is involved.

### An invariant copy of the entire target spectrum

There is a useful stronger consequence of the holes construction. Group all tests of one cell into the commuting product \(P_i=\prod_\alpha P_{i\alpha}\). On the target space decompose by the joint eigenvalues \(p_i\in\{0,1\}\) of these products. For each nonempty joint sector put \(N_i=p_i\). Use zero scratch everywhere, the normalized legal clock state on the occupied cells alone, and the inverse transport circuit above with vacant cells acting as identities. Denote the direct sum of these maps by \(W\). The number sectors are orthogonal, so \(W\) is an isometry. All readouts that are present succeed. At an absent cell even the root penalty is absent. The only surviving energy is its charging square. Consequently
\[
 H W= W J\sum_i(1-P_i).
\]
This includes configurations with arbitrarily many anyons, without a dilute approximation. For the gauge model a failed star and a failed face in the same cell together cost one in this target convention. The isometry uses different normalized clock states in different number sectors. It need not be a local circuit on the full excited space. There is no assertion that this invariant copy is isolated as a spectral band. Other levels can occur at lower energies. The phase proof uses the common ground space and the gapped path, independently of this embedding.

## 3. A11 — the tetrahedral gauge theory

### Data and geometry

Use the square lattice with every horizontal edge pointing east and every vertical edge pointing north. Put a ququart and a qutrit on each edge. Write \(V=\mathbb F_2^2\) with bitwise addition and let \(R\) cycle the nonzero words \(1,2,3\) in that order. Store \((X,r)\) in **right coordinates**, meaning the affine permutation \(z\mapsto R^r(z+X)\). Then
\[
 (X,r)(Y,s)=(R^{-s}X+Y,r+s),\qquad (X,r)^{-1}=(R^r X,-r).
\]
This is \(V\rtimes C_3=A_4\). The digit \(r\) is mod three. There is no gauge constraint on the microscopic tensor product.

A cell rooted at a vertex checks its star and the square immediately northeast. Name the outgoing edges east and north \(h,n\), the incoming west and south \(w,d\), and the opposite vertical and horizontal edges \(u,v\), respectively. The flux word based at the vertex is \(h u v^{-1} n^{-1}\). The six edges give exactly the overlap displacements \(\pm e_x,\pm e_y,\pm(e_x+e_y)\). Use all triangles \((j,j+e_x,j+e_x+e_y)\). Acquire the three incident reservations in order of the cell's role 1, 2, 3 in these translates. The construction is periodic with one such cell per square. Assume large enough tori that these neighborhoods do not wrap into themselves.

### The 28 elementary controlled gates

Here are the instructions in the input frame. Each line of the following table expands as specified below. Subscripts denote edge registers. A missing update leaves that register alone.

| Order | Operation | Binary controlled gates |
|---|---|---|
| 1 | For each \(b=w,d\) in order, rotate \(X_b\gets R^{-r_h}X_b\), add \(X_h\) to it, and add \(r_h\) to \(r_b\) | 12 |
| 2 | Subtract \(r_h\) from \(r_n\), rotate \(X_n\gets R^{r_n}X_n\) using this new value, and add \(X_h\) to it | 6 |
| 3 | Rotate \(X_n\gets R^{-r_u}X_n\), add \(X_u\) and \(X_v\) to it, and set \(r_n\gets r_n-r_u+r_v\) | 10 |

To add a ququart, control each of its two bit translations by the respective source bit. To add or subtract a qutrit or perform a controlled rotation, apply the corresponding power for control 1 then for control 2. Each instruction is a binary projector controlling a single-target permutation. For order three take \(V=U^2\). For order two take \(V=((1+i)I+(1-i)U)/2\). Thus all gate bonds and final frames have Gaussian-rational entries. Even the uniform-state *projectors* are rational. These choices require no tunable algebraic angle. Up to local axes the contact rules use conditional hops, translations, rotations and their indicated square roots.

Attach two terminal tests. One requires both digits of \(h\) in their respective uniform superpositions. The other requires both digits of the transformed \(n\) equal to zero. The cost per primitive cell is **65 physical sites** (4 data, 1 triangle, 2 stem sites, 56 clock gate sites and 2 readout sites). There are \(5+28\cdot6+4=177\) matched positions. This construction is considerably decorated. In particular the charging square within a cell couples many pairs unless implemented as a collective interaction.

### Identification

The first two steps are reversible changes to the independent coordinates
\[
 h,\quad wh,\quad dh,\quad h^{-1}n,\quad u,\quad v,
\]
where the fourth coordinate is now stored with its **left** affine translation \(R^{r_n-r_h}X_n+X_h\) (using original digits on the right). Left multiplication of outgoing edges by \(g\), and right multiplication of incoming edges by \(g^{-1}\), changes only \(h\mapsto gh\). The group average \(A_j\) is the projector onto the uniform \(h\). Step 3 uses that the left translation of \(uv^{-1}\) is \(R^{r_u}(X_u+X_v)\). Both new digits vanish exactly when \(h^{-1}n=uv^{-1}\), i.e. the usual zero-flux projector \(B_p\). The final operations do not touch \(h\). Thus the **pullbacks** are exactly Kitaev's \(A_j,B_p\). The terminal branches implement a joint gauge-invariant test of the flux digits. They commute by left/right multiplication and conjugation invariance of flatness. The exact reduction and gap theorem in §2 apply at finite couplings. Equivalently one can undo the split gauging of \(C_3\) permuting the three nontrivial \(V\) elements. The group-law derivation fixes the fractionalization and excludes a hidden cocycle twist.

With the positive exchange convention \(v_g\otimes w\mapsto g w\otimes v_g\), the braided category is \(\operatorname{Rep}D(A_4)=Z(\mathrm{Vec}_{A_4})\). This follows at category level from the fixed-point model, including the untwisted associator on graded vector spaces. The electric sector is \(\operatorname{Rep}A_4\). Its nontrivial 3-dimensional simple \(T\) has character \((3,-1,0,0)\) on classes of sizes \((1,3,4,4)\). Hence \(\langle\chi_T^2,\chi_T\rangle=(27-3)/12=2\) and
\[
 T\otimes T=1\oplus q\oplus q^2\oplus 2T .
\]
This is a protected fusion multiplicity. It does not count local color states or distinct momenta. The whole double has rank 14, dimensions \(1^3,3^5,4^6\) (exponents count objects), squared total dimension 144 and 23 ordered coefficients equal to two.

### Complete category data

Run `scripts/double.py` then `scripts/pentagon.py`. The first constructs the homogeneous graded representations, all splitting maps and all \(N,F,R\). A simple has one grade orbit with an irreducible centralizer representation. The centralizers are \(A_4,V,C_3,C_3\). In the code the generators act by permutations times sixth roots of unity. All action and grade laws are checked. A splitting \(c\to a\otimes b\) has support on triples of matching grade. Equivariance fixes each orbit up to scalar, or kills it by a stabilizer phase. Set the first coefficient to 1 on each surviving orbit. The columns of different channels are orthogonal and span the tensor product, as checked directly. This gauge is generally **not orthonormal**.

For every source-row channel, compose its two splittings and expand in the other tree with the exact Gram factors. For \(R\) first apply the graded exchange. The code reconstructs each vector on every input basis state, including cancellations. With \(\zeta=\exp(i\pi/3)\), every entry is in \(\mathbb Q[\zeta]\). The second script independently decodes the emitted primitive polynomials, applies matrix inverses to obtain the opposite crossing, and checks both hexagons and the pentagon on every nonunit input path. Unit slots are canonical identities. The machine-readable files are [the full presentation](results/D_A4.spec.json) and [the basis](results/D_A4.basis.json). The \(TT\to T\) exchange is the off-diagonal swap. Logs record 20,113 recoupling vector equalities, 493 braid vector equalities, 824,233 pentagon rows and 20,113 rows per hexagon. Package structural validation passed. The exact coherence check used independent code. No autoTQFT native matrix-verifier verdict is claimed. Even the smaller reference matrix job was quoted at 1.6 GB against the 1.5 GB cap.

### Assessment

This is an L1 solution at the level of exact ground states, a uniform gap, and exact topological sectors. It has a finite list of rational local rules, one overall scale and no small coupling limit. A full R0 spectral claim would require solving the residual exclusion dynamics in every syndrome sector. The immediate physical problem is shrinking the cell and replacing its many intra-cell bonds. Merely encoding a ququart as two spins would also change locality. No claim of a honeycomb-sized model is made.

## 4. A12 — doubled Fibonacci by five recouplings

### Lattice and test

Use one data qubit on every edge of a honeycomb, with 0 the tensor unit and 1 the Fibonacci object. At a vertex let \(Q_v\) forbid exactly one incident 1. For each hexagon \(p\) the desired projector is
\[
 P_p=\Big(\prod_{v\in p}Q_v\Big) B_p ,
 \qquad B_p=\frac{I+\varphi B_p^\tau}{1+\varphi^2}
\]
on valid triples, and zero off that subspace. Here \(B_p^\tau\) inserts a unitary-gauge Fibonacci loop, and \(\varphi=(1+\sqrt5)/2\). Evaluation and insertion of loops gives \((B_p^\tau)^2=I+B_p^\tau\) on allowed states. These are commuting projectors by the Levin–Wen construction, with the usual extension by zero on invalid adjacent vertices. One can see why the extension is harmless by decomposing into local vertex syndromes. A loop preserves those syndromes, and neighboring insertions on valid common vertices commute by recoupling. Requiring every \(P_p=1\) enforces every vertex and every vacuum-flux condition.

The overlap region of a test includes the six sides and the six external legs. On the triangular lattice of face centers take basis vectors \(e,f\) at 60 degrees. A data edge belongs to exactly four tests, at the two adjacent faces and the other faces at its endpoints. These points form a rhombus. The overlap graph therefore has the two neighbor shells of lengths 1 and \(\sqrt3\). Use the translates of \((0,e,f)\) and \((0,e+f,2f-e)\) as reservation triangles. Each covers one shell of bonds, with three incidences per cell in each family. Order reservations by family, then by role in the triple.

### Specification of the static bonds

Use the rule of §1 with the following gate list. Label the exterior legs \(a_i\) at vertex \(i\) and the boundary qubits \(b_i\) from vertex \(i\) to \(i+1\) cyclically. Use five private ququarts \(A,B,C,D,E\), with a root penalty for each being nonzero at the first clock location. Additions on these registers are cyclic mod four. At the readout the sole test is \(E=3\), with a qubit as the single occupied-location clock site. A conditional increment on a counter is the order-four shift. To fix all bonds choose its unitary square root by spectral calculus with the eigenvalues \(i^j\mapsto \exp(i\pi j/4)\) for \(j=0,1,2,3\). For involutions use the same prescription as in §3.

1. For \(k=0,1,2,3,4\), use central bit \(b_k\) and external bits \((a,b,c,d)=(b_5,L_k,a_{k+1},b_{k+1})\), where \(L_0=a_0\) and \(L_k=b_{k-1}\) for \(k>0\), using updated values. The last move uses the same external bit twice. Apply the following 14 binary controlled gates per step.
   * Increment \(A\) by \(a\), then by \(c\), and \(B\) by \(b\), then by \(d\).
   * For \(j=1\) then \(j=2\), exchange levels \(j,3\) of \(A\) conditional on \(B=j\). Conditional on \(A=3\) apply \(X\) for \(j=1\) or \(F\) for \(j=2\) to the central bit. Reverse the exchange.
   * Undo all four increments.

   The matrix on the two-channel space is
   \[
   F=\begin{pmatrix}\varphi^{-1}&\varphi^{-1/2}\\
   \varphi^{-1/2}&-\varphi^{-1}\end{pmatrix}.
   \]
   On clean counters this flips the central bit for \(a+c=b+d=1\), applies \(F\) when all four legs are 1, and acts trivially otherwise. For adjacent pairs of 1s the allowed intermediate bit must flip. For opposite pairs, three 1s, or all zeros it is unchanged. Thus this is a unitary extension of the Fibonacci associator on admissible channels. Both temporary counters are restored for **every** initial value.
2. The new graph is a binary fusion tree ending at a tadpole. For each \(k=0,\ldots,4\) count \((L_k,a_{k+1},b_k)\) into \(A\) by three controlled additions. Increment \(C\) for the first three triples, \(D\) for the last two, if \(A\ne1\). Undo the three additions after each use. This costs 35 gates. Increment \(D\) also if the tail \(b_4=0\).
3. Increment \(E\) if \(C=3\) and separately if \(D=3\). Increment it once more on the one-spin projector onto
   \[
    |\Phi\rangle_{b_5}= (|0\rangle+\varphi|1\rangle)/\sqrt{1+\varphi^2}.
   \]
   The last step uses this projector as a binary control, exactly as allowed in §1. The last four increments including the tail are four gates.

There are 109 binary gates and \(9+6\cdot109+1=664\) matched clock locations. The count per honeycomb primitive cell is **232 sites** (3 data, 2 triangle spins, 3 stem, 218 gate, 1 terminal, 5 private). No helper needs dimension greater than four. Sites within a cell must be able to interact at bounded but potentially substantial distances. The bond rules use a finite alphabet of operations. Implementing them would require careful control of the local basis rotations. Recoupling fixes the irrational ratio mathematically, but I have no microscopic symmetry enforcing it on the laboratory bonds.

### Exact pullback on the full tensor product

After the five moves the last five tree triples must be valid, the tail must be zero and the loop in \(\Phi\). This is precisely the tadpole formula of König–Reichardt–Vidal, arXiv:0806.4583, Lemmas 1 and 2. The composite of extended moves maps the original admissible subspace onto the transformed admissible subspace. On the tail-zero space the loop vertex is automatically legal. Thus the final filter vanishes on the entire image of the original invalid subspace. On valid inputs the two counter conditions and the loop test are commuting and the count equals three exactly for their joint success. Importantly the temporary **raw counts** of triples are uncomputed. Only the number of passed tests is used, so there is no measurement of which valid tree occurred.

For dirty counters the first stage is a block unitary controlled by the **initial** \(A,B\), restoring them. The counting stage is a permutation of counter words controlled in the joint tree-bit and loop-projector basis. Conjugating the final diagonal test by such a permutation leaves it diagonal in the initial counter words. Consequently the pullback commutes with all initial counter labels even off the clean sector. This validates dropping readouts and using a single root penalty for that sector in §2.

For an independent local calculation, [scripts/plaquette.py](scripts/plaquette.py) compares the scaled pullback with
\[
 \delta_{b',b}+\varphi\prod_{i=0}^{5}
 [F^{\tau\, b_{i-1}\, a_i}_{b'_i}]_{b'_{i-1}, b_i}
\]
on valid inputs and outputs, using the displayed bit convention. Both sides are zero on invalid inputs. Arithmetic is in \(\mathbb Z[t]/(t^4+t^2-1)\) for \(t=1/\sqrt\varphi\). All 4,096 input words, including 322 allowed words, agree. The computation sums sparse fusion paths, with no spectral calculation. See [the log](results/plaquette.log).

### Category and rigor

The ground-space and gap proof of §2 gives the phase of the unitary Fibonacci Levin–Wen fixed point. Its bulk category is the Drinfeld center (Levin–Wen 2005, Kitaev–Kong arXiv:1104.5047). Nondegeneracy of the ordinary braided Fibonacci theory then gives
\[
 Z(\mathrm{Fib})\simeq \mathrm{Fib}\boxtimes\mathrm{Fib}^{\rm rev}.
\]
In the chosen gauge \(R^{\tau\tau}_1=e^{-4\pi i/5}\) and \(R^{\tau\tau}_\tau=e^{3\pi i/5}\). The second factor has inverse crossings. Labels \(1,x,y,z\) correspond to the bit pairs \(00,10,01,11\). The nontrivial simple of Fib is not transparent by its two squared crossings. The four doubled dimensions are \(1,\varphi,\varphi,\varphi^2\), with squared total dimension \(5\varphi^2\), giving L2. No chiral Fibonacci claim is intended.

The full doubled \(N,F,R\) was constructed using the product gauge. The package's Python exact scalar verifier `autotqft.verification.scalar.check_stages` returned PROVED on both stages for Fib and its double, including all 161 nonunit associator entries and 18 braiding entries of the double. See [results/ZFib.json](results/ZFib.json) and [results/Fib_checks.json](results/Fib_checks.json). These files use the scalar presentation format.

This mechanism genuinely uses interacting fusion-path recoupling. It is not an ordinary finite-group gauging of free particles. The unresolved R0 issue is the general stochastic spectrum. This is an exact ground-state and gap result outside the requested small-cell regime. The first compression target is a direct local realization of a recoupling with the branching constraint, reducing the 14 controlled gates per flip and avoiding a second set of checks for forbidden triples.

## 5. Novelty checks and reproducibility

### A11

I checked the gauge construction against Kitaev's quantum double, König [arXiv:0901.1333](https://arxiv.org/abs/0901.1333), Brell–Flammia–Bartlett–Doherty [arXiv:1011.1942](https://arxiv.org/abs/1011.1942), Ocko–Yoshida [arXiv:1107.2697](https://arxiv.org/abs/1107.2697) especially Apps. C–D, Green–Chamon [arXiv:2209.14333](https://arxiv.org/abs/2209.14333), Yu–Green–Chamon [arXiv:2411.03584](https://arxiv.org/abs/2411.03584) and the symmetric-blockade work [arXiv:2511.04414](https://arxiv.org/abs/2511.04414) and [arXiv:2609.39475](https://arxiv.org/abs/2609.39475). The last reference proves its principal result for a particular sign model and gives the general nonabelian extension in §VII and App. G. Do not infer a still-open general charge-gap claim just from the earlier paper. The weak-field regime, combinatorial gauge symmetry and exact holonomy clocks are distinct mechanisms. Multiple sites making up a clock are already in Ocko–Yoshida. The specific point to compare is simultaneous exclusion of overlapping tests with open paths, an exact two-ququart controlled gate, and a direct uniform bound on the legal clock gap. The untwisted group theory is standard.

### A12

The five flips, tadpole and loop vector are known string-net technology. I checked König–Reichardt–Vidal [arXiv:0806.4583](https://arxiv.org/abs/0806.4583), Fendley [arXiv:0804.0625](https://arxiv.org/abs/0804.0625), the circuit approach of Liu et al. [arXiv:2110.02020](https://arxiv.org/abs/2110.02020), and Brell–Bartlett–Doherty [arXiv:1407.4829](https://arxiv.org/abs/1407.4829) on perturbative two-body PEPS parents including string nets. The last paper is particularly relevant prior art for the goal of a two-body realization. The present proof uses a static frustration-free walk with local consistency terms and a direct finite-coupling gap estimate.

### Shared mechanism

I also checked the space-time Hamiltonian literature including [arXiv:1311.6101](https://arxiv.org/abs/1311.6101), low-dimensional quantum satisfiability and unitary-labelled paths [arXiv:2401.02368](https://arxiv.org/abs/2401.02368), and nonperturbative coupling devices [arXiv:2506.05323](https://arxiv.org/abs/2506.05323). The overlapping histories approach is related to circuit Hamiltonians. Neither clock propagation nor the use of a classical mixing estimate is a claim of novelty. I did not locate the full combination of rules and proofs above in this sample. This is a targeted check, with searches for two-body/exact quantum doubles, clock Hamiltonians, frustration-free simulations, string-net gadgets and Fibonacci plaquettes. It included reading selected sections of the closest papers and title/abstract checks of additional hits. Later arXiv queries were rate-limited. OpenAlex and Crossref were used to supplement them. No priority claim or exhaustive exclusion of other constructions follows.

### Reproduction

From this directory, load `. ../theory.env`, then for each name below run `/usr/bin/time -l "$AUTOTQFT_PYTHON" -B scripts/NAME.py` in order. Running `zsh scripts/replay.zsh` does this serially, recording Python exit codes separately. All scripts are local and the package is read-only. The following are proofs and exact-arithmetic tests. No diagonalization, sampling or finite-size fits enter the argument.

| Script | Check and retained files |
|---|---|
| `dihedral` | Untwisted group-character controls in `results/dihedral.json` |
| `double` | Graded splitting, all recouplings and braid matrices for the tetrahedral double in `results/D_A4.*` |
| `pentagon` | Independent sparse matrix coherence from the emitted literals in `results/pentagon.log` |
| `scalar_slice` | Public `category.verify` returns PROVED on the closed three-character subcategory only, in `results/scalar_slice.log` |
| `fibonacci` | Complete scalar checks for both chiral and doubled data in `results/Fib_checks.json` |
| `plaquette` | Hexagon loop insertion against the recoupled filter in `results/plaquette.json` |
| `local_checks` | [Ordered gate lists](results/gates.json), geometric overlaps, local branch transport, all elementary affine identities, and exact rational lower bounds on gap divided by \(J\) |
| `trace_test` | Farey bounds for the fusion tower, Dynkin path counts and equivariant genus counting in `results/trace.json` |
| `identities` | Six-strand Temperley–Lieb diagram algebra and the two Ising condensation channels in `results/identities.log` |

In `gates.json`, an A4 row is [control, predicate, value or bit mask, target, permutation, amount]. A Fibonacci row is [control, projector, target, operation]. Use the frames and the two-site rule of §1. In `D_A4.basis.json`, grades and actions use **left** coordinates \((x,r)\) with \(x=R^rX\). For each object the action rows run over the listed group in order, with entries [target index, exponent of the sixth root]. Splitting entries are [input index, left index, right index, exponent]. These vector indices are zero-based. Multiplicity labels in `D_A4.spec.json` are one-based in order of the splitting list. Dividing each splitting by its column norm gives an orthonormal gauge if desired.

The system's Darwin `/usr/bin/time -l` reports wall time and then fails to read `kern.clockrate` under sandboxing. The shell wrapper retains this diagnostic. Each script also measures wall time and peak RSS in bytes with `resource.getrusage` and carries a 14-minute alarm. See `results/*.time` and `results/replay.tsv`. The largest check used under 160 MB and the longest was under 20 seconds on the original runs. Literature requests are separate, bounded downloads archived in `refs/`. HTTP errors are logged and excluded from mathematical inferences. The native matrix check is resource-unresolved and is deliberately outside the replay list.

After a replay, `scripts/audit.py` checks the recorded exit codes and resource bounds, file links, card count, handoff length and agreement of the retained table sizes. Its output is in [results/audit.log](results/audit.log). The additional algebra script checks the Jones–Wenzl relation and the Ising induction calculation directly. See [OBSTRUCTION.md](OBSTRUCTION.md) and [CARDS.md](CARDS.md).

## 6. Round 2 microscopic Hamiltonians

**Results.** The smallest cells obtained here have 20 sites for the tetrahedral double and 25 for doubled Fibonacci. The construction with the B05 dimer encoding takes 34. All three are exact finite-coupling, grouped frustration-free models. The comparison in [CLOCK.md](CLOCK.md) bounds **every ordered eigenvalue** within size-independent factors, including the older clocks. It also gives an exactly isolated low part of the spectrum for a change of the chemical potential. It does not diagonalize the exclusion dynamics. Sections 1–5 above record the earlier construction.

| Construction | Data | Reservation spins | Clock sites including stem | Other sites | Total | Max \(d\) | Body order after expansion |
|---|---:|---:|---:|---:|---:|---:|---:|
| A11 original | 4 | 1 | 60 | 0 | 65 | 4 | 2 |
| A20 original chart, reversible ternary gates | 4 | 1 | 20 | 0 | 25 | 4 | 2 |
| A21 generator and character tests | 4 | 1 | 15 | 0 | **20** | 4 | 2 |
| A12 original | 3 | 2 | 222 | 5 | 232 | 4 | 2 |
| A22 four routed moves and the A23 digon, with both shells locked | 3 | 2 | 23 | 0 | 28 | 4 | 2 |
| A23 read-only exterior legs | 3 | 1 | 21 | 0 | **25** | 4 | 2 |
| B05 as supplied in Thread B | 6 | 0 | 0 | 0 | 6 | 3 | 3 |
| A27 singlet encoding, changed dynamics | 6 | 1 | 27 | 0 | **34** | 4 | 2 |

All counts use the original primitive translations including the orientation choice. No initial state preparation or projection of the microscopic tensor product is part of the Hamiltonian. The controls are static quadrature-dependent transitions on multilevel sites. Programmable superconducting qudits with density interactions would be one possible setting. The charging squares still require many couplings inside a cell. No implementation with a few native analog couplings is known here.

### A17. One transition for a binary controlled reflection

Use the charging term, triangle variables, ownership differences, ordinary hops and edge form \(h\) of §1. For a control projector \(P\), put \(A=1-2P\). Let \(B=B^\dagger=B^{-1}\) act on a different data site. Label **one within-site transition** of the clock by
\[
 V=(A+iB)/\sqrt2.
\]
The cross terms cancel in \(V^\dagger V\). On the two values of the control,
\[
 V=\big[(1-P)+iP\big]\frac{1+iB}{\sqrt2}
 \big[(1-P)+PB\big].
\]
The last bracket is the desired gate. The first two brackets are one-site frames. More explicitly, if \(W\) is the current product of frames use \(W V W^\dagger\) on the hop, then right multiply \(W\) by the first two brackets. Absorb a listed local operation \(L\) by \(W\gets WL^\dagger\). At a test substitute \(W Q W^\dagger\) for each listed one-site projector \(Q\). Each path starts in the identity frame. This rule applies also to controls conditioned on a subset of levels. On an exterior bit used only as a control, all frame changes are diagonal in that bit.

In \(h\), each off-diagonal summand now touches the clock and **one** data site. The diagonal terms are scalar on data. The positivity statement is for \(h\) as a whole. For the equal transition weights one can also use \( \sqrt{2}\, h(V;1)\), with coefficients 1 on both off-diagonal contacts. The equal quadratures fix the angle of the entangling operation. This alone supplies no microscopic symmetry protecting the Fibonacci matrix.

Use three reservations in the order of §3 for the square and the first family of §4 for the honeycomb. In both cases each cell has six conflicting neighbors. Set the first **four** ratios to \(1/3\), including the intersite hop after the second reservation. All subsequent ratios are 1. Call the location just after the third reservation the anchor. It occupies the second slot of clock site two. Its third slot is available for a first gate. Attach the remaining sites by ordinary hops between consecutive lists of up to two transitions. A new branch can leave any location by an ordinary hop to the first location of another site. Readouts cost one, multiplied by the corresponding location projector. No extra clock level is needed to read several individual projectors at one location.

In units of \(J>0\), the Hamiltonian is the sum of the §1 number and ownership squares, all specified edges including any return hops, and the readouts. No other terms are understood. This specifies also the action at bad number and reservation values. The proof of positivity, the distinction between grouped and termwise frustration freeness, and the full-space comparison are important. In particular this is outside a definition that requires a common minimum for **every individual pair interaction**.

### A20 and A21. Square lattice

A20 uses the exact circuit of §3 with no counter sites. Each cyclic operation controlled by a trit is three A17 gates. On three letters write \(s_j(z)=j-z\bmod3\). If the control \(r\ne0\), first apply \(s_0\), then apply \(s_1\) for \(r=1\) or \(s_2\) for \(r=2\), interchanging those choices for subtraction. For the rotation, identify the three nonzero words with \(0,1,2\) in their cyclic order and fix the zero word. Each of the five vector additions still uses two binary gates. The 37 gates plus three reservations fit in 20 clock sites. At the end use the **sum** of the four single-digit failure projectors for \(h,n\) from §3. Its kernel is precisely the required intersection. This saves the branching readout at the cost of using the comparison proof below.

A21 uses the right coordinates of §3 throughout the lattice. Denote the gauge transformations at the base vertex by \(U\) for \(R:z\mapsto Rz\) and \(T\) for translation by the low-bit word \(1\). Put \(\ell(x)=x\bmod 2\). Use the following paths.

1. From the anchor by an ordinary hop, go through a path of six single-site gates. Shift \(r_h,r_n\) by \(+1\) and, for each of \(w,d\), shift its trit by \(-1\) and rotate its vector by \(R\). Return to the anchor by an ordinary hop. The holonomy is \(U\).
2. From the anchor use another path, with an ordinary hop at both ends, implementing the four phases of \(C=\omega^{r_h+r_u-r_n-r_v}\), \(\omega=\exp(2\pi i/3)\), in that order. For both closed paths use the literal one-site unitaries on the hops, without dropping any final frame.
3. Use the anchor's spare transition and eight further sites for an open path of 17 A17 gates. In order perform the following operations. Each arrow changes only the indicated vector. All vector additions are xor.
   * Set \(H=X_h\gets R^{r_h}X_h,\ N=X_n\gets R^{r_n}X_n\), costing six hops.
   * Add the low bit of \(H\) to the low bit of each of \(X_w,X_d,N\), costing three hops.
   * Use \(X_u\) as workspace. Set \(X_u\gets X_u+X_v\), then \(X_u\gets R^{r_u}X_u\), costing two and three hops.
   * For \(j=1,2\) swap levels \(2,R^{-j}2\) on \(X_u\) conditional on \(r_h=j\). These two hops reproduce the **low bit** of a further \(R^{r_h}\) because 2 is the only nonzero word in the kernel of \(\ell\). Add that low bit to \(N\)'s low bit, costing one more hop.
   * Test the \(+1\) eigenspace of low-bit flip on \(H\) and the value zero of the low bit of \(N\).

The two closed branches use three and two clock sites. Ten sites carry the stem and open path. There are 45 matched positions.

To check the pullback, the \(T\) transformation flips the low bit on both outgoing **left** translations \(H,N\), and on both incoming right translations. Only \(H\)'s flip survives the additions. The second readout fails with indicator \(D\) for a nonzero value of
\[
 \ell\left(R^{r_h}X_h+R^{r_n}X_n+R^{r_h+r_u}(X_u+X_v)\right).
\]
When \(C=1\) this is the low bit of \((hu)(0)+(nv)(0)\). The sum of rotations in the last exponent matters in right coordinates. Omitting \(r_h\) or \(r_u\) generally gives the wrong flux. The full vector transforms by \(R\) under \(U\) on the flat-trit sector. No nonzero vector passes all three rotated bit tests. The two generators \(T,U\) generate \(A_4\), since \(R\) permutes the three nonzero translations transitively. Therefore
\[
 S=(1-T)/2+D+(1-U)^\dagger(1-U)+(1-C)^\dagger(1-C)
\]
has kernel projector \(P=A_jB_p\) on the **entire** local Hilbert space. A uniform local inequality useful below is
\[
 (1-P)/16\ \le S\le 10(1-P).
\]
Indeed with \(\delta_g=\|(1-g)\psi\|\), every gauge element is \(U^iT U^j\) or \(U^i\), \(i,j=0,\pm1\). Thus \(\langle1-A_j\rangle\le 2(\delta_T^2+\delta_U^2)\le8\langle S\rangle\) by averaging the squared displacements and dividing by two. Also
\(\langle1-B_p\rangle\le \delta_C^2/3+5\langle D\rangle+4\delta_U^2\)
by summing the three bit tests and bounding the two rotated norms by the triangle inequality. This proves the lower bound. The upper one follows from the common kernel and the norms. The individual transported tests need not commute.

[The local calculation](results/r2_local.log) checks the reversal and chart rules, the translation, and flatness for all \(12^4\) assignments by composing permutations of four letters. The full target is the untwisted double with the category, multiplicity and braid conventions of §3.


### A22–A23. Honeycomb

Replace each data edge by a ququart, with logical bit and spare bit, indexed by logical \(+2\) spare. In the reference frame, a clean edge has spare 0. Use the same orientation of the six vertices for every face, so vertices 0 and 5, taken over the faces, cover the two sublattices exactly once. Keep the notation \(a_i,b_i,L_i\) of §4 and write \(h=b_5\). Every exterior leg is used **only** as a control in its logical bit basis. The two faces that touch the same edge only as exterior users can execute all their steps simultaneously, because their transformations commute even part way through a step. For each edge the other pairs of users are nearest neighbors. This removes the second reservation family of §4. The displacement test is in [scripts/r2_local.py](scripts/r2_local.py).

At the anchor penalize each nonzero spare on the six boundary edges. Attach two branches.

* **Vertex 0.** Use the third slot of site two for the first of three controlled transpositions on \(h\). Use one more clock site for the next two. In order they are \((1\,2)\) then \((0\,1)\) controlled by \(a_0=1\), then \((0\,1)\) controlled by \(b_0=1\). Penalize level 1 on \(h\) at this tip. On clean inputs this catches exactly \(h+a_0+b_0=1\).
* **Flux.** Depart by an ordinary hop from the anchor. Use 18 clock sites for 36 transitions. At each \(k=0,1,2,3\), in order, let \(a=h,\ b=L_k,\ c=a_{k+1},\ z=b_{k+1},\ e=b_k\) with their then current logical values. Denote the spares of \(a,z,e\) by \(u,v,s\). The following list gives the eight A17 operations for the move.

| Steps | Rule |
|---|---|
| 1–2 | \(u\gets u\oplus c,\ v\gets v\oplus b\) |
| 3 | Toggle \(s\) unless \(a=u=1\) |
| 4 | On \(z+v=1\), apply \(X\) to \(e\) in the \(s=1\) block, identity elsewhere |
| 5 | On \(z=v=1\), apply \(F\) of §4 to \(e\) in the \(s=0\) block, identity elsewhere |
| 6–8 | Reverse steps 3, 2, 1 |

Every predicate and every controlled involution is on a single physical site. All spares are restored for **every** starting word. On allowed clean inputs, \(z+b=1\) and \(a+c\ne 2\) imply \(a+c=1\), since a single nonzero exterior label is impossible. The step is therefore \(X\) on the four adjacent-pair cases, \(F\) when all legs are one, and the identity on the other allowed channels. The extension to forbidden words is fixed by the table.

After four moves the two surviving edges are \(e=b_4,h=b_5\), with exterior labels \(b_3,a_5\). The remaining vacuum condition on admissible inputs requires \(b_3=a_5\). In the order \((e,h)=00,01,10,11\), the two unnormalized vectors for common label 0 and 1 are
\[
 v_0=(1,0,0,\varphi),\qquad v_1=(0,1,1,\sqrt{\varphi}).
\]
For example with exterior label 1, \(h=0\) forces \(e=1\), and with \(h=1\) the inverse last flip sends \(\varphi|0\rangle\) to \(|0\rangle+\sqrt{\varphi}|1\rangle\). Both vectors have squared norm \(1+\varphi^2\). These are precisely the fifth flip applied backwards to the tadpole test.

The last four transitions add \(a_5\) to \(b_3\) modulo two, copy \(e\) into \(h\)'s spare by xor, xor that spare back into \(e\), and apply the reflection
\[
 I-\frac{2|v_0-v_1\rangle\langle v_0-v_1|}{\|v_0-v_1\|^2}
\]
to the now packed \(h\), conditional on \(a_5=1\). Test \(b_3=0\) in its logical bit, the entire \(e\) site in level 0, and \(h\) in the line of \(v_0\). All readouts use individual failure projectors. There are 63 clock positions.

**Why the guards suffice.** Write \(K_i^0\) for the projection onto six clean boundary sites and \(R_i\) for the pullback of the **product** of the three final successes. The first four moves leave every spare unchanged. In the last transfer the final logical \(e\) records the old spare of \(h\). Thus \(R_i\) commutes with \(K_i^0\), including away from its range. In the clean space the vectors above enforce the original \(Q_5\), because vertex 5 was untouched, with \(e,h\) used only as unmodified logical controls during earlier flips. More precisely the earlier flips commute with \(Q_5\) after each eight-step move. On inputs obeying all six original vertex tests, ordinary recoupling and the digon formula give
\[
 R_i\prod_{v\in i} Q_v=P_i^{\rm Fib}
\]
on clean boundary bits, where \(P_i^{\rm Fib}\) is §4's zero-extended flux projector. Its adjoint gives the other product order. The [independent calculation](results/r2_cells.json) checks this also on all 4,096 words. It finds 1,221 nonzero invalid columns **before** the guards, all orthogonal to the allowed space.

Let \(S_i\) sum all the transported failures, including the six spare tests, and let \(P_i=K_i^0 P_i^{\rm Fib}\), with exterior spares ignored. These \(P_i\) commute. Every \(S_i\) vanishes on \(P_i\), so \(S_i\le10(1-P_i)\). The spare and individual terminal tests imply \(S_i\ge 1-K_i^0 R_i\ge 1-Q_{i5}\). Similarly \(S_i\ge1-Q_{i0}\) from the diagonal first branch with the spare penalties. Finally
\[
 1-P_i\le (1-K_i^0R_i)+\sum_{v\in i}(1-Q_v).
\]
Use the assigned 0 and 5 tests for each vertex, which occur either here or on adjacent faces. Summing proves
\[
 \tfrac17\sum_i(1-P_i)\le\sum_i S_i\le10\sum_i(1-P_i).
\]
This step is needed since the separate final failures have no general commutativity property. In particular the eigenstates of their sum cannot be labelled by bare plaquette syndromes without further proof.

### A25–A27. What transfers from the B05 singlets

Use the port convention \(0=(0,1),1=(1,0),2=(1,1)\) and \(t=1/\sqrt\varphi\) of Thread B. For its original six qutrits per cell the following statements concern **exact** properties at finite coupling. They do not question the sixth-order derivation.

1. Let \(G\) project onto all legal ground dimers. For the centered B05 exchange \(W\), \(GWG=0\). A diagonal entry follows from the one-end singlet compression \(G_e P G_e=t^4 G_e\) on the legal sector. Off-diagonal changes cannot match the unchanged remote endpoints. The same zero compression holds for the centered sum. If even one such ground dimer vector were a ground state of the full Hamiltonian with these strong penalties and the centered perturbation, positivity after subtracting its ground energy would put the **entire** legal dimer subspace at that energy. Indeed the compression of the shifted Hamiltonian would vanish. In particular simultaneous minimization of the original strong and vertex terms cannot isolate the desired vacuum. For the individual overlapping singlet projectors the obstruction is already \(G_e P G_e=t^4 G_e\) with \(0<t^4<1\).
2. More strongly, consider a vertex operator preserving the legal subspace and restricting there to \(cI+\sum c_i P_i+qT\) in B's notation. This is the span specified by B's open-line calculation, which we take as the definition of the tested class. Allow arbitrary action within illegal triples. A two-body extension has zero \(222\leftarrow000\) matrix element. Of these four nonscalar terms only \(T\) contributes, with nonzero coefficient on both sublattices, forcing \(q=0\). At a specified pair \(i,j\) compare \(220\leftarrow000\) to \(222\leftarrow002\) in pair-first order. They must agree by two-body locality. The second vanishes by legality preservation. Only \(P_{ij}\) can contribute to the first, with nonzero coefficient, forcing its coefficient to vanish too. Repeat at all pairs. [The four pivots](results/r2_bonds.json) are extracted in exact coordinates \(1,t,t^2,t^3,r,rt,rt^2,rt^3\), with \(r=e^{3\pi i/5}\), directly from B's read-only export. These coordinates are independent since \(t\) has degree four and \(r\) is nonreal quadratic over the real field. The separate classical blockade is also genuinely cubic, by its mixed third finite difference on levels 0 and 2. No conclusion follows for extensions leaking out of the legal sector, extra sites or changes in the encoded Hilbert space.
3. For a positive variant keep the actual bond vectors
   \[
    |00\rangle,\qquad t^2|11\rangle+t|22\rangle,
   \]
   enlarge the A end to four levels and keep the B end a qutrit. Define the two-valued measurement on A by \(\{0,3\}\) and \(\{1,2\}\). At every exterior use this measurement. Before both branches of A23, **after** the reservations, decode the six boundary dimers. For each use the right swap \((1\,2)\) controlled by A level 2, then the right swap \((0\,1)\) controlled by A in \(\{1,2\}\). Rotate \(t^2|1\rangle+t|2\rangle\) on A to \(|1\rangle\) in that two-dimensional subspace, absorbing this operation in the frame. These operations commute with the A measurement. In the resulting basis the spare-zero A levels are \(0,1\), the spare-one levels are \(3,2\) in logical order, and B is in level 0. Test zero on all right ends and zero spare on A at the new common location. Now run exactly the two branches above on the A ends. Use the spare transition after the stem to start the 12 decoding hops, then the vertex branch starts in the spare slot after those hops. There are 81 positions. The local proof is the A23 proof conjugated by the product of all dimer decoders. The extra six tests raise the upper norm bound to 16. The product of all other decoders commutes with every exterior measurement.

A27 **replaces the interactions**. The singlet condition is a readout during a coherent walk. The exact physical ground state is a dressed dimer code and has no requirement to stay in the bare dimer space at all clock locations. The original three-body exchanges have not been decomposed into two-body operators. In particular this is neither a proof of R0 for B05 nor a six-site pairwise variant. Its energy splitting is at finite coupling, with no power series in \(J/\Delta\).

### Gap, category and physical status

For the unmodified walks the [rational bounds](results/r2_constants.json), rounded down to reciprocal integers, give
\[
 \mathrm{gap}(H_{\rm A21})\ge J/990245773958,\qquad
 \mathrm{gap}(H_{\rm A23})\ge J/2138964463195,\qquad
 \mathrm{gap}(H_{\rm A27})\ge J/6278266634033 .
\]
These inequalities are uniform over the allowed torus sizes. They are deliberately conservative. For example the same choice \(\mu=10^{-13}\) in all three modified charging terms of [CLOCK.md §6](CLOCK.md) gives **exactly** \(10^{-13}J\) for their respective vacancy gaps. The onsite coefficient is then tuned close to cancellation. The inequality for the unmodified gap gives no estimate of its proximity to this value.

[The spectral proof](CLOCK.md) gives a lower bound on the **full** gap and both lower and upper bounds at every spectral index. In the good number and ownership sector it compares the Hamiltonian after tree transport to a scalar clock plus the commuting reference failures. It also proves that the two have exactly the same kernel. Use the auxiliary interpolation of §2 with this reference and with the number and ownership squares retained. The same finite-depth construction works because simultaneous exterior controls commute. The convex segment stays uniformly gapped by the common-kernel lower bound, and decreasing the scalar clock ratios to zero stays gapped. In A27 the decoding product is one more local unitary. The reference spares and extra B ends decouple in the ground space. The full Hilbert space stays a tensor product along the path. As in §2, the interpolation certifies a phase and need not have body order two throughout.

With the fixed-point and gapped-path hypotheses of §§2–4 this identifies A21 with \(\operatorname{Rep}D(A_4)\), L1 with multiplicity, and A23 and A27 with \(Z(\mathrm{Fib})\), L2. The inputs and full categorical checks were already supplied in §§3–4. No inference from a fusion ring alone or from torus degeneracy is used. For actual punctures the vacancy construction still works when the remaining local successes hold. Removing A23 checks can remove vertex guards for their neighbors. One must impose the ordinary target conditions outside the holes to use that construction, and one should not identify the full punctured kernel with just one prescribed anyon sector.

The levels achieved are exact ground spaces, gap and spectral inequalities, with the additional low-energy result in [CLOCK.md](CLOCK.md). They do not meet full R0 as defined in the question. The cell is still large, and the A23 and A27 angles are not protected here by B05's open-line symmetry. In particular the latter does not automatically transfer to a partially completed history. The bare scale of the displayed walks is \(J\). A leaf beyond the anchor has squared weight \(3^{-8}\) before normalization, so a small readout scale is still intrinsic. No thermodynamic stability for arbitrary inaccurate programmed contacts is claimed.


## 7. Two cost bounds and their scope

**A28.** Consider one check per primitive cell with the data layout of §3 or §6. Require a separate reservation spin per triangle, exclusion for all six nearest conflicts and a one-excitation clock with a distinct vacuum on each site. Assume each data-bearing transition of the propagation tree has a unitary label which is a sum of one-site operators, as required by a two-body expansion of a within-site transition. Return bonds may be scalar. Branching readouts count here as individual one-site conditions at positions. Allow loops of single-spin gates, each tested by requiring its product to fix the input. Require a tree path to each such loop, with the same transport used on return. Labels on the tree edges going around a loop are counted only once. Count no shortcut that uses an additional data-dependent return edge. These hypotheses include the unbranched propagation of §6 and its two separate holonomy branches. The controlled routing of §1 uses different resources.

Make a graph on the data registers. Connect the two registers in each entangling label. For a single-spin holonomy branch, connect its \(k\) touched registers by a spanning tree. In making this count the cycle part uses at least \(k\) one-spin transitions. It shares no data-bearing transitions with another cycle. Every gate, pulled-back one-site condition and loop condition acts within graph components, so the common kernel projector factors over those components. This remains true for individual branches, and for matrix elements in product auxiliary states.

Here are two useful facts for this count.

* A unitary \(V=\sum_i V_i\) with one-site summands has at most two nonconstant sites. Separate scalar parts and expand the traceless parts in Hermitian one-site bases. In \(V^\dagger V\) the coefficient of every cross-site basis pair is \(2\operatorname{Re}(\bar c_i c_j)\). The real spans of the complex coefficients from distinct nonconstant sites are nonzero mutually perpendicular subspaces of \(\mathbb R^2\). There are at most two. For \(q\) different clock sites of dimension at most \(d\), within-site tree edges number at most \(q(d-2)\), by restricting the tree to at most \(d-1\) occupied vertices per site. An intersite transition already touches two clock sites.
* An \(n\)-register connected component therefore costs at least \(n-1\) data transitions. Transitive connectivity through work registers can only increase this requirement. A triangle at one translate can cover at most three undirected bonds. Six neighbors imply at least one triangle per cell and three incidences on average. Thus
  \[
      q(d-2)\ \ge\ n-1+3
  \]
  for one identical check per primitive cell. The same inequality holds on average with a uniform value of \(n\). The three extra transitions are the stipulated separate reservation steps.

For the affine model require the **local** joint success projector to be \(A_j B_p\). Applied to the all-identity input, it gives the uniform sum over the gauge orbit at the base vertex. The four incident trits are tied up to signs, the two outgoing vector digits agree, and the two incoming vector digits agree. The incoming vector is \(R^r X\) given the outgoing \((X,r)\). A product across a cut cannot maintain these constraints. In detail, equal or sign-related nonconstant digits must lie together. The remaining relation among \(r,X,R^r X\) does not factor across any split, as can be seen by fixing \(X=1\) and changing \(r\), or fixing \(r=0\) and changing \(X\). This connects the eight star registers. All four remaining digits on \(u,v\) must join them because the diagonal support is exactly flatness. For example take \(u\) with only the tested digit changed and compensate with \(h=u^{-1}\), holding \(n=v=1_G\). Combining the far part of this word with the identity star breaks flatness. The argument for \(v\) uses \(h=v\). Hence \(n=12\).

For the Fibonacci case require only that the clean matrix element of a local success projector act as the vacuum projection on **admissible** inputs. The zero input yields the superposition of no ring and a full ring with nonzero coefficients, joining the six boundary bits. This uses the full product output on those bits after taking the clean matrix element, and does not constrain the rule on inadmissible inputs. With all boundary labels 1 every exterior word is legal. The diagonal for \(k\) exterior ones is
\[
     (1+\varphi(-\varphi^{-1})^k)/(1+\varphi^2).
\]
In particular the value at zero is nonzero, every singleton vanishes and every doubleton is nonzero. Factorization of this scalar function forbids splitting the six exterior labels. Finally the transition clearing the whole ring is nonzero at zero exterior labels and zero at six exterior ones, while both diagonals there are nonzero. This joins the two groups. Again \(n=12\). A27 obeys the same bound if its six encoded boundary pairs are counted as six blocks, with allowed within-block preprocessing. Its exterior registers can also be regarded as individual blocks with a fixed product choice across blocks.

Consequently at \(d=4\) at least **seven clock sites** are needed in this class. This means at least **12 sites for the square, 11 for the honeycomb, 14 for its singlet version** with the indicated data layouts. At \(d=3\) at least 14 clock sites would be needed even apart from fitting the four-state locks and data. These are lower bounds for this realization class only. They do not exclude a different encoding, a different overlap structure, a genuinely pairwise positive parent or an exact method without clocks. No optimality for the sizes in §6 follows.

For A19 the separate search [scripts/r2_flags.py](scripts/r2_flags.py) tests a reversible classifier starting in level zero. The output subsets for \(X,F,I\) must be disjoint on the 12 relevant words. Fix the first control by the symmetry of the two opposite pairs, then order the two members of the other pair by first occurrence. An unused control cannot distinguish 1111 from an adjacent word of weight three. A relabeling fixing zero makes the first move send zero to 0 or 1. The recursion prunes only when the same current state and remaining control sequence would require different answers. No sequence of five involutory queries suffices, even with repeated queries. Shorter words can be padded with an involution fixing the starting level. The [witness](results/r2_flags.log) at six queries and the separate [edge-register test](results/r2_encoding.log) motivated moving the channel into the central edge itself.


## 8. Individually frustration-free terms (A32–A33, A35–A37)

This variant removes both the many-site charging squares and the need to group the two quadratures of A17. The price is a longer cell. The data programs use the same two target categories. All constraints below are **individually positive on one or two sites**. Their common kernel is nonempty and uniformly gapped. The interaction range and the degree per site are bounded independently of the volume.

### A32. Two pair constraints for a controlled unitary

Use three positions \(a,x,b\) at one site with a fourth vacuum symbol 0. Write the corresponding components of a state as \(a,x,b\) as well. For a control projector \(P\) on one data site, set \(A=1-2P\). For any unitary \(U\) on a different data site set \(C=(1+U)/2,\ D=(1-U)/2\). Add the two terms whose quadratic forms are
\[
      \|x-Aa\|^2,\qquad \|b-Ca-Dx\|^2 .
\]
For example the second term is \(L^\dagger L\) with \(L=\langle b|\otimes I-\langle a|\otimes C-\langle x|\otimes D\), and is supported only on the position site and target. Each term has norm two since \(CC^*+DD^*=1\). The simultaneous zero satisfies
\[
    x=Aa,\qquad b=(C+DA)a=((1-P)+PU)a.
\]
All three components have equal norm. There is also a uniform comparison to the ordinary unitary tree with the two edges from \(a\) to \(x,b\). Set \(r=x-Aa,\ s=b-((1-P)+PU)a\). Then
\[
 \tfrac13(\|r\|^2+\|s\|^2)
 \le\|r\|^2+\|s-Dr\|^2
 \le3(\|r\|^2+\|s\|^2),
\]
by \(\|D\|\le1\) and the triangle inequality in both directions. Local unitaries can again be incorporated by changing the frames of all subsequent terms. This gate implements even a general binary-controlled permutation without taking square roots.

### A33. Excluding an empty position with two flags

Give each gate a consecutive triple of sites \(p,q,s\). The first two have alphabet \(L,R,U,F\). Here \(L\) means passed, \(R\) means waiting, \(U\) is a transfer position, and \(F\) is a flag. The third has alphabet \(0,a,x,b\) from A32. Enforce the following diagonal conditions by the unit penalty for each forbidden pair.

* On \(p,q\) allow \(RR,UR,LR,FF,LU,LL\).
* At \(s\ne0\) require \(p\in\{L,F\}\) and \(q\in\{R,F\}\). At \(s=0\) forbid \(F\) at either partner. These are two pair conditions, on \(p,s\) and \(q,s\).
* Between the \(q\) of one triple and \(p\) of the next allow \(RR,FR,UR,LU,LL,LF\).

Add \(h_{LR,FF}(1;1)\) on \(p,q\), in §1 notation. Its role is essential. The diagonal rules alone allow \(LR0\). The pair term links it to \(FF0\), which pays a flag penalty. On these two invalid words even one such penalty gives the lower matrix
\[
     \begin{pmatrix}1&-1\\-1&2\end{pmatrix}\ \ge\ \tfrac13 I
\]
by its principal minors. The complete legal local list in \(p,q,s\) order is now
\[
  RR0,\quad UR0,\quad LRy,\quad FFy,\quad LU0,\quad LL0,
        \qquad y\in\{a,x,b\}.
\]
In particular both \(LRy\) and \(FFy\) are retained as positions. The local constraint sum bounds \(1/3\) times the diagonal projector outside this list. This follows by inspecting the other forbidden pairs and the two-word block just proved. No rank-one requirement on a flag superposition has to be put into the list.

Use ordinary ratio-one positive hops \(U0\leftrightarrow La\) on \(p,s\) and \(Rb\leftrightarrow U0\) on \(q,s\), with the letter order always that of the displayed pair of sites. Between successive triples use \(UR\leftrightarrow LU\) on \(q,p_{\rm next}\). Put the two A32 terms on \(s\) and its indicated data partners. These operators never leave the legal span when applied to a legal word. For example, the first hop can only act at \(UR0\) or \(LRa\), and the last within-triple hop at \(LRb\) or \(LU0\). A flagged position cannot transfer to the next triple. The inter-triple rule permits either a sequence of passed triples, one triple at one of its eight positions and a sequence of waiting triples, or a wall in the preceding stem. It forbids an empty boundary \(LL0,RR0\) between two triples.

### Stem and Hamiltonian

Keep the one triangle per cell and three roles of §6. Before the gate triples put three sites with alphabet \(L,R,u,v\), one per reservation. In the intersite rule for successive stem sites only, allow \(LL,L u,L v,uR,vR,RR\), and use a transfer hop \(vR\leftrightarrow Lu\). For the last stem to first gate boundary allow \(LL,LU,LF,uR,vR,RR\), with a hop \(vR\leftrightarrow LU\). Forbid \(R\) on the very first stem and \(L\) on the very last \(q\). Require the owner indicator of each triangle role to equal the indicator of \(v\) or \(L\) on its corresponding stem site. This equality is now a single pair penalty. The within-site reservation joins \((u,\mathrm{free})\) to \((v,\mathrm{owned})\) on that site and triangle. Use ratio \(1/3\) on these three transitions and on the two transfers between stem sites. All other hops have ratio one. A reservation can always be released in reverse. The root is the first \(u\).

Sum all the indicated penalties, hops, gate constraints and the one-site data tests conditioned on the specified clock location, with overall coefficient \(J\). The following programs are linear paths.

* For \(D(A_4)\) use the original 28 binary gates of §3 directly as A32 gates. Use the four individual digit failures of A20 at the last \(q=U\).
* For \(Z(\mathrm{Fib})\) check the six starting spares at the last stem's \(v\). Compute the vertex-0 flag of §6 with **two** gates, by combining the first two controlled swaps into the permutation \(0\mapsto1\mapsto2\mapsto0\) fixing 3. Read the failure at the second gate's \(q=U\) and undo both gates. Continue with the 36 flux gates of A23 and its three terminal tests at the last \(q=U\). This gives 40 gates.
* For the B05 encoding prepend the 12 gates of A27 and move the initial spare and right-end tests to the twelfth gate's \(q=U\). This gives 52 gates including the vertex computation and its inverse.

At a specified \(q=U\) the triple necessarily reads \(LU0\). Each such readout is a positive two-site term. In a legal word exactly one wall position exists, by the diagonal list and the endpoints. During a reservation step ownership changes with the position, and during a transfer the past indicators do not change. Thus the legal subspace reduces the Hamiltonian. The sum of diagonal and flag penalties alone bounds \(1/3\) times the projector onto its complement. To see this globally, apply the local list lower bounds and add the other diagonal conditions. Their right-hand sides are all diagonal, so a violation of any condition contributes at least \(1/3\). In particular a missed flag cannot give a low-energy empty clock.

### Rigorous gap and identification

On the legal span substitute the comparison tree of A32 for each pair of gate terms, keeping the flag edges. The two copies of the little tree on \(LRy\) and \(FFy\) are joined by identity edges at \(a,x,b\). Their transports agree. Keep just the flag edge at \(a\) when lower bounding this operator. The other two flag edges vanish on every zero state of that tree, since both copies have the same paths. There are six stem positions and eight positions per gate. Undo transport as in §6. This gives the same reference tests and the same readout inequalities, with the additional factor \(1/3\) for A32. For \(n\) gates take
\[
 M=6+8n,\quad
 \rho=\sum_{k=1}^4 9^{-k}+(M-5)9^{-5},\qquad
 \gamma=(1-6\rho)/M^2,\qquad p=9^{-5}(1+\rho)^{-7}.
\]
The entire physical gap is at least \(J p\gamma/(3L\cdot7\cdot32\cdot3)\) with the \(L\)'s below. This follows from the conditional block proof of [CLOCK.md §4](CLOCK.md), which only requires \(6\rho<1\). The extension of the all-index estimate to these walls is given in [CLOCK.md §7](CLOCK.md).

| Target | \(n\) | \(M\) | \(L\) | Data + triangle + stem + gate sites | Max \(d\) | Positive term body order |
|---|---:|---:|---:|---|---:|---:|
| \(D(A_4)\) | 28 | 230 | 4 | \(4+1+3+84=92\) | 4 | 2 |
| \(Z(\mathrm{Fib})\) | 40 | 326 | 10 | \(3+1+3+120=127\) | 4 | 2 |
| Dimer \(Z(\mathrm{Fib})\) | 52 | 422 | 16 | \(6+1+3+156=166\) | 4 | 2 |

For the phase path one may impose the diagonal local-list projectors and the remaining diagonal rules as unconditional legality terms of an auxiliary Hamiltonian. Use the scalar spanning tree just described, with local transitions restricted to their legal patterns on the triple and adjacent boundaries, and unconditional commuting reference tests. Illegal sectors pay at least one, and the legal block has the same kernel as the transported physical Hamiltonian. The convex segment and the contraction of all tree ratios to zero give a uniform gap as in §2. These auxiliary legality terms may have higher body order. This establishes the same categories and no extra topological sectors. The residual spectra have not been diagonalized.

[Exact wall checks](results/r2_wall.log) enumerate the local words, check the spurious \(LR0\) block and both term equations, and verify closure and connectivity through four consecutive gate triples. The list argument proves closure at arbitrary length. In particular the two small cells of §6 and the larger strictly pairwise positive ones here have different resource counts. Only the latter have the stronger term-by-term property proved in this work.

### A35. A failed merger of two neighboring triples

Try replacing the right marker of the first gate and the left marker of the second gate by a shared site. Even the isolated five-site clock already gives a counterexample to this prescription. In marker order \(p,q,r\) followed by gate sites \(s,t\), ask for a history with nonzero amplitude on precisely
\[
 URR00,\quad LUR00,\quad LLU00,\quad
 LRRy0,\quad FFRy0,\quad LLR0y,\quad LFF0y
 \qquad(y=a,x,b).
\]
For any pair of sites \(D\), some word in this list agrees on \(D\) with \(LFR00\) and is the **only** listed word with its values on \(D^c\). For \(D=pq,pr,ps,pt,qr,qs,qt,rs,rt,st\) take respectively
\[
 LFF0a,\ LLR0a,\ LFF0a,\ LLU00,\ FFRa0,\ LFF0a,\ FFRa0,\ LLR0a,\ FFRa0,\ LLU00 .
\]
Projecting the complement onto those values shows that any operator supported on the pair that annihilates the history must kill the corresponding pair of the empty word. Thus a frustration-free one- and two-site parent of this isolated history also admits \(LFR00\) as a ground state. This test already fails for identity gates. The argument concerns the stated history support. It neither counts other clock encodings nor assumes the pair terms are diagonal.

### A36. A shared marker with one three-site blockade per interior gate

Keep the three reservation sites, their penalties and their first five transitions unchanged. For \(n\) gates take \(n\) ququarts \(s_i=0,a,x,b\) and \(n-1\) intervening qutrit markers \(m_i=L,U,R\). Write \(m_0\) for the last stem site and \(m_n=R\) for a fixed symbol requiring no site. For gate \(i\) set \(p=m_{i-1}\), \(q=m_i\).

* Allow just \(LL,LU,LR,UR,RR\) on \(p,q\), with \(uR,vR\) also allowed when \(p=m_0\). Ignore letters outside the relevant alphabets. At nonzero \(s_i\) require \(p=L,q=R\) by pair penalties.
* Forbid **one more word** by the unit diagonal projector onto \(p,q,s_i=LR0\). This is the only three-site interaction for this gate. On the final gate it is a pair. Thus \(s_i\ne0\) holds exactly at a boundary \(LR\).
* At the entrance use \(U0\leftrightarrow La\) on \(p,s_i\), replacing \(U\) by \(v\) at the first gate. Use A32 at \(s_i\). On \(q,s_i\) for \(i<n\) use \(Rb\leftrightarrow U0\). All these hops have ratio one. Intermediate tests after gate \(i\) use \(m_i=U\). At the end use \(s_n=b\). The initial tests, gate lists and data conventions are those of A33.

Each legal string is at a stem position, one marker \(U\), or a string of \(L\)'s followed by \(R\)'s with a single active gate at the boundary. Conversely these choices give all words. At an interior transfer both neighboring gate sites are empty, so exactly the two required moves are enabled there. The first transfer preserves ownership since both \(v\) and \(L\) hold the triangle. Thus the legal subspace reduces the Hamiltonian and its complement costs at least one. Replacing A32 by the two-edge comparison gives a tree with \(M=6+n-1+3n=5+4n\). Each test occurs at just one position. The same proof as for A33 gives the gap displayed there with this \(M\), and with the same \(L\). The [exact check](results/r2_wall.log) verifies the tree for one through five gates under every exterior blocking pattern.

This is a diagonal blockade proposal. Its experimental implementation is open. There is also a grouped two-body version. Replace the blockade by
\[
   \left({\bf1}_{p=L}-{\bf1}_{q\in\{L,U\}}-{\bf1}_{s_i\ne0}\right)^2 .
\]
On the allowed marker pairs its zero condition, together with the other pair rules, is exactly the same. Its expansion uses only density terms on singles and pairs. The positive groups then include squares on three sites.

### A37. A smaller pairwise-positive endpoint

Starting instead with A33 and \(n\ge2\), keep \(n-1\) whole triples. Drop the right boundary ban on \(L\). Let \(q\) denote the last remaining right marker. For the last gate add only its site \(s_n\), with the pair penalty enforcing
\[
                  q=L\quad\Longleftrightarrow\quad s_n\ne0 .
\]
Use \(U0\leftrightarrow La\) on \(q,s_n\), the two A32 terms and terminal readouts at \(s_n=b\). Indeed \(q=U\) occurs exactly at \(LU0\) of the preceding triple. The new hop changes this to \(LL0\) and opens the last gate. If \(q=L\), all triples have passed. No preceding gate move can then change \(q\). If \(q=F\) or \(R\), the last site is blank. This proves closure and replaces eight positions by three. The flag lower bound and transport argument are unchanged, with \(M=6+8(n-1)+3\). All terms are individually positive and at most two-body.

| Target | A36 sites, \(d_{\max}=4\) | Three-site blockades in A36 | A37 sites, \(d_{\max}=4\) | Body order in A37 |
|---|---:|---:|---:|---:|
| \(D(A_4)\) | 63 | 27 | **90** | 2 |
| \(Z(\mathrm{Fib})\) | 86 | 39 | **125** | 2 |
| Dimer \(Z(\mathrm{Fib})\) | 113 | 51 | **164** | 2 |

With \(d_{\rm data}\) denoting the number of data **sites**, the costs are \(d_{\rm data}+3+2n\) and \(d_{\rm data}+2+3n\). The explicit constants are in [r2_blockade.json](results/r2_blockade.json) and [r2_terminal.json](results/r2_terminal.json). Both variants have the same fixed-point reductions and limitations as A33. Neither changes the B05 exchange obstruction.


## 9. A34. No undressed dimer eigenvector for the symmetric exchange family

The obstruction in A26 admits an exact norm identity. Use the original B05 qutrits on a simple honeycomb with no pairs of vertices joined by multiple edges. Set \(\alpha=t^4,\ \beta=t^6=\alpha(1-\alpha)\). On the legal space write \(W_{vi}=P_{vi}-\alpha I,\ Z_v=T_v-\beta I\), with B's cyclic phases. Let \(G\) select the legal vacuum dimers and
\[
 V=\sum_v\left(\sum_{i=0}^2 c_{vi}W_{vi}+q_v Z_v\right)
\]
with real coefficients. For every unit vector \(\psi\in\operatorname{ran}G\),
\[
 \boxed{\ 
 \|(1-G)V\psi\|^2
   =\beta\sum_v\left[
       \sum_i(c_{vi}-\alpha q_v)^2+
          \alpha(2-3\alpha)q_v^2
    \right].\ }
\]
In particular **no** nonzero choice of these coefficients has a bare legal dimer eigenvector, even upon adding any operator preserving the dimer subspace. This addresses exact protection in that subspace. A perturbatively dressed eigenvector, or an exact different encoding, is outside the conclusion.

To prove the formula, decompose by the commuting dimer projectors. For \(W_{vi}\) the one-active-port compression of \(P_{vi}\) is \(\alpha\), at either active port. The third port enters only by its central label. Thus \(W_{vi}\psi\) has exactly its two incident active dimers excited. For \(T_v\) compression on **any two** incident ports gives \(\beta\), so \(Z_v\psi\) has at least two incident dimers excited. In both identities the other ports are unrestricted subject to vertex legality. They follow by tracing the indicated ports with probabilities \(1\) on level 0 at fixed central 0 and \(t^4,t^2\) on levels 1,2 at fixed central 1. The unchanged far end of a compressed dimer enforces equal input and output levels. [scripts/r2_bonds.py](scripts/r2_bonds.py) checks every such matrix element on both sublattices and verifies the Hermitian projection identities and \(P_{vi}T_v=0\) on all 21 legal vertex states.

Different vertices share at most one dimer. Their resulting vectors are orthogonal, as are different \(W\)'s at one vertex. At a single vertex the squared norms of \(W_i\psi\) and \(Z\psi\) are respectively \(\beta\) and \(\beta(1-\beta)\), while their inner product is \(-\alpha\beta\). Completing three squares gives the stated identity, since \(1-\beta-3\alpha^2=\alpha(2-3\alpha)>0\). In particular the choice \(c_i=\alpha q\) that cancels the leading B05 pair contribution still leaks at one exchange.


## 10. Round 2 comparisons and replay

* **A17–A21, A28, A32–A33.** The group target, generator test and permutation identities are standard. Compare the quantum double walks of Ocko–Yoshida [1107.2697](https://arxiv.org/abs/1107.2697), Apps. C–D, and the perturbative construction of Brell et al. [1011.1942](https://arxiv.org/abs/1011.1942). Rudolph–Gharibian–Nagaj [2401.02368](https://arxiv.org/abs/2401.02368), Thms. 1.1–1.2, §§3.1 and 4, already encode entangling gates by multiple paths and realize small-dimensional positive clocks. Their Eq. (12) routes through operations in different orders. The points for comparison here are the additive transition in §6 and the kernel of two pair equations followed by the flag rule in §8. The cited work concerns complexity and circuit length. It does not by itself prove a uniform gap for an array of overlapping test circuits. The connectivity bound concerns only the specified propagation class.
* **A22–A24.** Recoupling a face to a tadpole is known [0806.4583](https://arxiv.org/abs/0806.4583), Lemmas 1–2. Bseiso et al. [2407.21761](https://arxiv.org/abs/2407.21761), §III and Fig. 4, use minimal graphs and gate protocols for doubled Fibonacci. The digon state is a direct recoupling identity. Here it permits a static two-body test with a separate argument for forbidden words. Brell–Bartlett–Doherty [1407.4829](https://arxiv.org/abs/1407.4829) develop perturbative two-body parents for encoded PEPS. Section 8 gives individual frustration-free pair terms at finite coupling.
* **A25–A27, A34.** The singlets, symmetric span and overlap data are from Thread B. The active-leg contractions in §9 are closely related to B's perturbative cancellations. The norm formula is a consequence of these overlaps and the geometry. Eck–Fendley [2408.04006](https://arxiv.org/abs/2408.04006), §VI, Eqs. (39)–(40) and Apps. E–F, give the related braided fusion surface construction, dimer coefficients and a commuting-projector limit with larger interactions. A27 changes the microscopic Hamiltonian and keeps the dimer encoding.
* **A29–A30.** Comparison of Dirichlet forms is classical. See e.g. Dyer et al., [Markov chain comparison](https://doi.org/10.1214/154957806000000041). Heat-bath mixing for a hard-core gas is extensively studied, e.g. [2305.00186](https://arxiv.org/abs/2305.00186), §10.1, on a different update problem. Relative bounds after unitary transport are important in gap stability, including Michalakis–Zwolak [1109.1588](https://arxiv.org/abs/1109.1588). The explicit Poisson equation in [CLOCK.md](CLOCK.md) compares ordered levels even as the stationary measure becomes singular at zero fugacity. No perturbation stability theorem for the new microscopic walks is invoked. A30 uses an ordinary chemical potential to give a soluble low-energy interval.
* **A31.** [THEOREMS.md](THEOREMS.md) gives the precise relation to Bytsko's homogeneous calculation and Rowell–Wang localization.
* **A35–A37.** The same search for positive clocks applies. In particular Rudolph–Gharibian–Nagaj, App. B, Eq. (60), illustrate the standard qutrit clock with a moving boundary, and Eqs. (61)–(62) use auxiliary indicators. The extra issue here is enforcing the presence of the A32 gate site at that boundary. A36 pays for a single forbidden triple per interior gate. A37 is a boundary simplification of A33. These are elementary variations on history-state clocks. No priority claim is intended.

The comparison was targeted. It combines the original full-text sample, specified passages in the additional papers, and three OpenAlex title scans with at most ten hits per query. See the [first set](results/r2_titles.log), [spectral and algebra comparisons](results/r2_titles_more.log) and [pairwise clocks](results/r2_titles_wall.log). Of eight additional arXiv queries, three returned results and five encountered throttling or a timeout. See [the raw log](results/search_r2.log). Empty, off-topic or blocked searches provide no evidence of absence. The survey does not settle priority.

**What remains open.** At the physical couplings even the scalar clock has unresolved level spacings. The comparison controls their scale versus configuration counts. An exact diagonalization method or a way of avoiding the exclusion gas would change the R0 assessment. For the smallest cells a separate task is to replace the programmed angles, charging interactions and relatively large motifs by symmetry-selected native couplings. The individually positive construction shows that grouping is dispensable with substantial extra space. There is no claim of a full P + R0 winner.

**Replay.** From this directory run `zsh scripts/r2_replay.zsh`. This sources the supplied environment and runs only one measured calculation at a time. The B05 check reads the original sibling file `../B/results/qutrit.csv` without importing B's scripts. [The status table](results/r2_replay.tsv) records the separate Python and Darwin timer exits. The clock-rate restriction described in §5 applies. All jobs use the alarm and RSS logging. Run the updated [audit](scripts/audit.py) with the same environment and timer after the two status tables exist.

| Script | Principal witness |
|---|---|
| [r2_flags](scripts/r2_flags.py), [r2_encoding](scripts/r2_encoding.py) | Exhaustive small reversible classifiers and the vertex flag |
| [r2_local](scripts/r2_local.py) | [Counts and local equalities](results/r2_cells.json), including the entire forbidden-word test |
| [r2_programs](scripts/r2_programs.py) | [Machine-readable gates](results/r2_programs.json) and an extra permutation check of the A21 list |
| [r2_bonds](scripts/r2_bonds.py) | [Exact B05 witness rows](results/r2_bonds.json) and [compression checks](results/r2_bonds.log) |
| [r2_clock](scripts/r2_clock.py) | [Exact rational constants](results/r2_constants.json) for the two original and four compressed models |
| [r2_tl](scripts/r2_tl.py) | [Error arithmetic](results/r2_tl.log) |
| [r2_wall](scripts/r2_wall.py) | [Pairwise-positive counts](results/r2_wall.json), [blockade variant](results/r2_blockade.json), [short terminal](results/r2_terminal.json) and [merger obstruction](results/r2_wall.log) |
| [r2_category](scripts/r2_category.py), [pentagon](scripts/pentagon.py) | [Scalar package checks](results/r2_category.log) and [independent matrix coherence replay](results/r2_pentagon.log) |

The ordered lists use rows [control, set of control levels, target, level permutation or named matrix]. \(F01\) applies §4's \(F\) to levels 0 and 1 and fixes the other two. The digon entry is the specified reflection. Permutations list images starting with level 0. The loops in A21 are single-spin rows with phase signs indicating exponents \(+r,-r\) of \(\omega\) for trit \(r\). Location groups are occupied levels per clock site. At a split, an ordinary hop to the new site leaves the indicated split location. For A27 apply the on-site rotations and basis order in §6 after decoding. Use the exterior A measurement for all external controls even though logical gates are recorded in A23's convention. The A33 tetrahedral program is the original list in [gates.json](results/gates.json). No native matrix-verifier result is claimed for the large category.


## 11. Round 3 specifications and choices

[The doubled Fibonacci Hamiltonian](FLAGSHIP_A23.md) keeps the original A23 in §§1–5 and gives the precise shorter prescription in §§6–7. [The tetrahedral Hamiltonian](FLAGSHIP_A21.md) similarly includes both A21 and A53. Both gains use the distinction between a local test and the common kernel of a lattice of tests. The old proofs and data above remain for comparison. In particular the shortened Fibonacci cell respects the A24 counterexample.

| Choice of a translated cell | Sites | Data | Reservation | Clock | Uniform gap lower bound | Physical coefficient file |
|---|---:|---:|---:|---:|---|---|
| A23, original | 25 | 3 | 1 | 21 | \(J/119672694\) | [A23](results/r3_a23_terms.json) |
| A43 with A44, A46, A47 | 23 | 3 | 1 | 19 | \(J/6198584664\) | [Fibonacci](results/r3_fib23.json) |
| Same with A48 | 23 | 3 | 1 | 19 | \(J/6198584664\) | [Reduced density network](results/r3_fib23_sparse.json) |
| A54, two target frame resets | 24 | 3 | 1 | 20 | \(J/6930616014\) | [13 irrational contacts](results/r3_fib24.json) |
| A54, four target frame resets | 25 | 3 | 1 | 21 | \(J/7717574344\) | [10 irrational contacts](results/r3_fib25.json) |
| A21, original | 20 | 4 | 1 | 15 | \(J/112913445125\) | [A21](results/r3_a21_terms.json) |
| A53 with A44 and A47 | 18 | 4 | 1 | 13 | \(J/248176911815\) | [Gaussian rational](results/r3_tetra18.json) |

All table entries refer to exact points, with two-body expansions of positive groups on a tensor product with site dimension at most four. The gap estimates are bounds on the actual Hamiltonian. The reweighted high-activity designs need only the direct-jump inequality. They are outside some of the small-activity hypotheses in [CLOCK.md](CLOCK.md). No all-index or puncture-ladder extension for those designs is asserted.

A43 removes the vertex branch by a two-pass implication on the eight-dimensional fixed-exterior range of the digon. A neighboring odd test first removes two patterns from a specified even corner. All even vertices then exclude those two patterns, which forces the last one via the other faces. A53 uses covariance of the vector bit under the *neighboring* translation action to enforce trit flatness. It eliminates the cubic phase loop exactly. In each case a bounded form comparison replaces an assumption of independent commuting readouts.

For Fibonacci the root-slice obstruction and the positive perturbation result answer different questions. A Gaussian-rational Hamiltonian cannot reproduce the exact vacuum image obtained here by projecting every clock to its root and every spare to zero. The [uniform stability proof](WALK_STABILITY.md) shows that sufficiently close rational Hamiltonians nevertheless have the doubled Fibonacci phase. No explicit simple denominator is certified. For the exact models neither a full interacting R0 spectrum nor a native mechanism for all the microscopic contact ratios is known. The earlier categorical and finite-trace obstructions in [THEOREMS.md](THEOREMS.md) still hold.
