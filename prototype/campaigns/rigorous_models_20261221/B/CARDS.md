# Controlled perturbation cards

Here 0 denotes the tensor unit and 1 denotes τ for Fibonacci. In the branching basis the allowed triples are 000, 011, 101, 110, 111. Tests refer to bulk disks large enough for the indicated configurations or large honeycomb tori.

1. **DEAD. Uniform transverse field on branching bits, Fib.** Try to get a ring from six flips. The all-1 configuration and the same configuration with one edge cleared both obey branching. Their first-order matrix element is the field. The same field cannot create the isolated hexagon from the empty net at first order.
2. **DEAD. Rational blockade ring, Fib.** Try to generate golden ratios by summing rational virtual paths. Two six-edge complement flips have amplitudes 1 and φ^(-3) for τ insertion. Vacuum exterior legs give the first and alternating old labels with all exterior legs occupied give the second. See MODEL.md.
3. **DEAD. Arbitrary two-body exchange and assisted fields on bare Fib edge qubits.** If first order is scalar, the all-1 net is an exact eigenvector. Two zeros on adjacent edges can instead be cleared in a legal background with the third edge zero. See MODEL.md, Theorem 1. This needs neither rational entries nor diagonal strong terms.
4. **KNOWN. Fusion surface mechanism in its original geometry.** Eck and Fendley, arXiv:2408.04006, Secs. III B and VI, Eqs. (39)–(41). The two z-bond vacuum states have middle labels τ and φ^(-1) 0 + φ^(-1/2) τ. Eq. (39) has seven-label weak terms. This gives the right target mechanism but does not directly pass the physical locality test.
5. **ALIVE. Qutrit bond singlets plus three-site corner Hund projectors.** With a τ tail on each half-edge, insert a singlet projector across each corner. The full single-face contraction is t²⁴ X_p with t=φ^(-1/2), including the minus signs. All 720 denominator histories sum to 63/8. See scripts/plaquette.py and results/plaquette.txt. Tree contributions, microscopic criteria and stability are separate checks.
6. **DEAD. Real unbraided corner projectors.** They pass the isolated real face calculation, but the six orderings of the three centered exchanges around a vertex give −33+15√5 on 000 and 0 on 111 before the common denominator 4. Each touched bond sees two hits. Other third-order words returning to the ground space repeat the same corner three times and are scalar. See scripts/star.py and results/star.txt.
7. **DEAD. Preserve the line symmetry with strictly two-site exchange at one vertex.** On the legal sector with fixed middle labels the vertex intertwiner space has dimension 5. Excluding three-port changes and two-port changes which also act into forbidden triples reduces it to scalars. See scripts/symmetry.py and results/symmetry.txt. The obstruction assumes exact preservation of the two constraints.
8. **DEAD. Stoquastic virtual paths for Fib, even allowing configuration rephasing.** Use a diagonal blockade and off-diagonal entries of V nonpositive in that basis. For exterior 111111 the three states 010111, 101011, 111111 have τ-loop weights −t⁶, t⁶, t⁶ around a triangle. See results/obstructions.txt. The product sign contradicts a stoquastic leading term, as proved in MODEL.md.
9. **DEAD. Generate the irrationals with real algebraic Hund ground eigenvectors.** Assume all microscopic matrices and the observables distinguishing the configurations have entries in a totally real or CM field. A squared-transition ratio is d⁻³, with a negative conjugate. The proof in MODEL.md allows entangled encodings with the stated label readout. The singlet model evades it through t.
10. **DEAD. Fixed simple tail for SU(2)_k.** A fundamental tail at k=3 already needs six states per port. More decisively, the parity of each endpoint label is conserved, since a+r+m is even. Keeping the middle label fixed in any weak exchange cannot give the odd loop. See results/obstructions.txt and MODEL.md.
11. **DEAD. Direct Rep(A4) singlet ports.** A 3 tail already requires eight states, including the two 3⊗3→3 channels. A character tail acts invertibly and has only the vacuum in its product with its dual. Extra central multiplicity data are required even apart from the port count. See scripts/obstructions.py.
12. **DEAD. Direct H3 construction using one simple tail and braiding it through every label.** None of the three noninvertibles commutes with the generator of the invertibles in the fusion ring. The required half-braiding is impossible. Even at the level of dimensions one of these tails requires 15 port states. See results/obstructions.txt and MODEL.md.
13. **ALIVE. Total-charge Hund projector.** Replace three pair exchanges by one symmetric three-tail vacuum projector per vertex. Exact contraction of one port of the centered projector is −t⁴ W, verified in scripts/hund.py and results/hund.txt. It gives the same sixth-order projector, with an extra factor t²⁴. This is a second Hamiltonian in the family of 05.
14. **ALIVE for the phase, DEAD as an exact single-projector ansatz.** Stack 05 with a ququart double-semion layer where a pair exchange flips central bits only for equal auxiliary bits. The new layer gives −Y/32 on a hexagon before denominators, see scripts/semion.py and results/semion.txt. The full gauge check in results/stack_category.txt identifies SU(2) level three. The order-six Hamiltonian is additive across layers and cannot contain the required simultaneous transition of the product projector.

For the literature search on 05, 13 and 14 see [MODEL.md](MODEL.md#literature-and-scope-of-the-search) and [results/literature.json](results/literature.json). For the exact singlet-overlap derivation on 05 and 13 see [scripts/overlaps.py](scripts/overlaps.py). The mathematical strength of the surviving Hamiltonians and the physical assumption about categorical Hund interactions are separate.

## Round 2

**B15 · KNOWN.** Test whether the thesis's sixth-order plaquette coincides with the 05 mechanism. On one face, the operator in §5.3.2, p. 94 reduces to a Pauli involution in each ferromagnetic sector. Its nontrivial loop algebra differs from Fibonacci's $X^2=1+X$. Reference [171] is Hwang, *Phys. Rev. B* **109**, 134412 (2024), App. A. See [NOVELTY.md](NOVELTY.md).

**B16 · DEAD for exact matching.** Try the smaller spin-2 tail in the integer-spin part of $SU(2)_5$. Five states per port. The centered singlet on a hexagon inserts only spin 1, since $2^2=0+1$ in spin notation. The empty-to-spin-2 entry is zero. [Exact two-tail tests](results/r2/so5_face.txt).

**B17 · DEAD for exact matching.** Use a spin-1 singlet on every corner of the same net. Six states per port. All channels occur, but the ring has ratio $1:1$ on creating spins 1 and 2, instead of $d_1:d_2$. The unweighted model can still favor the correct vacuum. [Factorization](scripts/so5_face.py).

**B18 · ALIVE algebraically, fails P.** Weight the two channel operators on one specified A corner per face by $d_1,d_2$. The exact order-six answer is $-(63/8)d_1^{-12}(J^6/Δ^5)(D B_p-I)$ with $D=\sum_s d_s^2$. The local tensor proof covers 645,869 legal hexagon entries. [Complete coherence checks](results/r2/so5_data.txt), [recoupling and symmetry checks](results/r2/so5_face.txt) and [model](MODEL.md#integer-spins-at-level-five).

**B19 · DEAD for exact matching.** On $\mathrm{Fib}\boxtimes\mathrm{Rep}(A_4)$ try the joint vacuum pair projector with simple tail $(τ,3)$. The two triplet fusion channels give coefficient 2 instead of 3. At the identity and the order-two group element the uncentered group trace is 9 and 1, so even the mixed Fibonacci term at nonidentity holonomy is wrong. [Exact characters and transfers](results/r2/a4_face.txt).

**B20 · ALIVE outside P.** In B19 weight the off-diagonal matrix units of the real triplet by $3/2$ and the Fibonacci nonunit channel by $φ$ at one corner, with product weight on their intersection. The full mixed projector passes 27,000 exact comparisons. Ports have 24 states, or 48 including the vertex multiplicity register at one port. The strongest interactions are three-site. See [a4_face.py](scripts/a4_face.py) and [the derivation](MODEL.md#an-input-with-multiplicity).

**B21 · DEAD.** Try the one-sided 05 tail $ρ$ of H3 without the phase at a crossing. A unit label and a $g$ label would require incompatible outgoing middle labels at the crossing. Even ignoring that failure, a middle-label conserving corner cannot create a $g$ ring at order six. A one-sided port has 15 states. See [H3 data](scripts/h3.py) and [the planar model](MODEL.md#two-sides-of-each-edge).

**B22 · DEAD for exact matching.** Give the two sides of an H3 edge separate $ρ$ tails. A 51-state port now suffices to avoid crossings entirely. The hexagon creates $ρ,gρ,g^2ρ$ but neither nontrivial invertible. The [rotation test](results/r2/h3.txt) gives two exact zeros.

**B23 · DEAD for exact matching.** Use $R=ρ\oplus gρ$ on both sides, with identical singlet corners. All channels appear. After centering the loop coefficients are $(1,1,1,4,4,4)$ in the order $1,g,g^2,ρ,gρ,g^2ρ$. The required ratio is $d=(3+\sqrt{13})/2$, not 4. See [h3.py](scripts/h3.py).

**B24 · ALIVE outside P.** At one corner rotate the through-channel weight $d_s/m_s$ back into the physical pair basis. The one-hexagon transfer gives **all** of $D B_p-I$ for H3, including the two invertibles. The two-sided port has 204 states. [Full associator](results/r2/h3.json), [actual pair tensors](results/r2/h3-corners.json), [exact tests](results/r2/h3.txt) and [proof](MODEL.md#two-sides-of-each-edge).

**B25 · ALIVE for the phase only, outside P.** Return to the 51-state H3 model of B22 with no mark. Put $T=\sum_iX_{g^i}, S=\sum_i X_{ρ_i}$. Its ring is $S$, with identities $T^2=3T$, $TS=ST=3S$, $S^2=3T+9S$. The projector onto the maximal eigenvalue $3d$ is exactly $(T+dS)/D$. This is a phase result with a different spectrum. [Checks](results/r2/planar_family.txt).

**B26 · DEAD.** Try to fit the faithful one-sided port of a non-weakly-integral input of rank ≥3 in four levels. Counting and rigidity force at least five. More than one tail summand costs at least twice the rank. [Proof and restrictions](MODEL.md#dimension-obstruction).

**B27 · ALIVE outside P.** Test a cyclic permutation action instead of an independent group factor. In $(\mathrm{Fib}^{\boxtimes3})^{\mathbb Z_3}$ the two-occupied orbit squared has multiplicities $(1,1,1,2,3,2,2,2)$. The marked planar formula traces all copies and gives the whole projector. Ports need 356 states before the vertex index. [Orbit representatives](results/r2/cyclic_channels.json), [exact checks](results/r2/planar_family.txt) and [category construction](MODEL.md#further-applications-of-the-planar-calculation).

**B28 · ALIVE outside P.** Retest the missing simultaneous transition of 14 using two-sided $R=(τ,0)\oplus(τ,1)$ in the exact product gauge of $SU(2)_3$. All four multiplicities are 2. A 40-state port and one marked corner give the product plaquette at order six. [Dimension and weight checks](scripts/planar_family.py) and [operator proof](MODEL.md#further-applications-of-the-planar-calculation).

For every surviving round-two card see [the search and its limits](NOVELTY.md). “Outside P” means a mathematical construction and a failed physical-site test. It does not denote a qualifying prize model.

## Round 3

**B29 · DEAD as a compression.** Retain one phase-free orbit of noninvertibles at an H3 port. At the empty short label the three possible outcomes of acting by a noninvertible tail coalesce if its species is forgotten. But $ρ_iρ_i$ contains 1 and $ρ_iρ_{i+1}$ contains $g^2$ instead. Even on the invertible orbit, identifying $g$ with 1 at just one end does not preserve the vertex test on $(1,1,1)$. No well-defined local label quotient with that test results. This does not test a dynamical gauge field. See the H3 fusion rules in [B24](MODEL.md#haagerup-input-and-smallest-examples).

**B30 · DEAD for all channels.** Use the smallest H3–H2 interface as both marks, of dimension $\sqrt3$. Its internal end is $1+g+g^2$. It gives only the $\mathbb Z_3$ average. All words, including higher orders, resolve into the same pointed subring. It annihilates no additional flux within the invariant space. See Grossman–Snyder [1102.2631](https://arxiv.org/abs/1102.2631), Definition 3.19.

**B31 · ALIVE outside P.** Add two invertibles to one $ρ$ in the B24 construction. One hexagon, $R=1+g+ρ$. Its through multiplicities are $(3,1,1,3,3,1)$ in one orientation. The same marked rotation gives the exact H3 projector with 135 path states. Reversing the orientation relabels the two large noninvertible weights. [Enumeration](results/r3/morita.txt).

**B32 · ALIVE outside P.** Insert the fixed simple of the H3–H1 bimodule in place of $R$. Its internal end contains each of the six H3 simples once. One marked exchange produces the exact H3 plaquette on **51** states. [Path matrices](results/r3/morita.json).

**B33 · ALIVE outside P.** Take a smaller H3–H1 simple instead. The three orbit choices produce a pair of different $ρ_i$ channels. Their Hermitian sum has the vacuum as unique top character. The 30-state port gives the phase at order six. [Test](scripts/morita.py).

**B34 · ALIVE outside P.** Reverse to H1, tail $η$ in H1. Its square contains every H1 simple once. The marked projector requires 37 paths, plus a vertex channel at one end per vertex. The Haagerup center is obtained by Morita equivalence. [Check](results/r3/morita.txt).

**B35 · ALIVE outside P.** The basic H2–H1 wall of index $d+1$ gives 17 states and an unweighted order-six $X_ρ$. The exact polynomial $(X_ρ^2-1)(X_ρ^2-3X_ρ-1)=0$ isolates the vacuum. [Check](scripts/morita.py).

**B36 · DEAD below 17.** Search over all three Haagerup inputs and all nonzero tails in any one invertible interface, with the same interface and tail on each side and every path retained. The smallest generating support costs 17. Full channel coverage costs 37, or 51 if the short labels are H3. [Enumeration](results/r3/morita.txt).

**B37 · ALIVE outside P.** Carry one excitation per port in seven sites with vacuum levels. One orientation of a corner acts at fixed intermediate and middle labels and therefore within a single occupied site. The other arm can change sites. Splitting B35 this way gives 42 sites per cell, local dimension at most four, body count four. The fourth site fails P. See [the encoding](MODEL.md#splitting-the-haagerup-port).

**B38 · ALIVE outside P.** Encode the three large middle sectors jointly at one end and use a conjugate singlet for the small sector. A complementary partition at the other end covers the remaining bond transition. Maximum dimension 15, twelve sites, body count three. The vacuum and order are those of B35.

**B39 · DEAD under independent port encodings.** Test a three-body implementation of B35 below twelve levels. On the seven-dimensional middle sector, the orientations of the weak terms generate the full special unitary Lie algebra via one-site sums. The five-dimensional sector supplies an independent factor. A dimer transition needs a local factor seeing both. A stronger two-direction condition raises the obstruction to 15. See the lower bound in [MODEL.md](MODEL.md).

**B40 · ALIVE outside P.** Use the B16 corner unchanged. The polynomial $X_1^3-2X_1^2-X_1+I=0$ has its largest root on precisely the vacuum. This saturates B26 at five states for a non-Fibonacci phase. [Spectral test](results/r3/small_so5.txt).

**B41 · DEAD.** Try the same two qutrits with a vacancy on both ends of B40. For short label 1 the strong bond changes both occupied slots to the opposite slots. A nonzero matrix element changes four distinct sites, impossible for a sum of three-body terms.

**B42 · ALIVE.** On one end replace a vacancy by an invariant singlet. All three good dimer vectors now lift to projectors on at most three sites. The complete corner and branching tests lift by a signed representation. Twelve sites per cell, three ququarts and nine qutrits, R1, L2. [Test](results/r3/small_so5.txt) and [encoding](results/r3/so5_code.json). The physical qualification concerns the symmetry of the three-site interactions.

**B43 · DEAD.** Try to remove the ququart from B42 in the independent port encoding class. Two independent spin doublets force dimension at least four at a dimer transition. Even allowing five-state ports, a strictly two-port open-symmetric vertex preserving the constraints is scalar. [Rank certificate](results/r3/so5_symmetry.txt).

**B44 · DEAD below 15 with two sites per port.** Drop the two-direction assumption of B39, keep independent encodings, and demand exact action of each grouped bond test on matched states. When one end alone supports a pair, contracting the opposite end forces a one-site sum on the supporting end. The three pairs cannot be covered by two two-site ports below dimension 15. B38 saturates [this bound](MODEL.md#sharp-bound-with-two-sites-per-port).

**B45 · ALIVE for the phase.** Add the independent ququart double-semion layer to B42. At order six the penalties add. In a trivalent sign gauge all 784 F entries agree with the level-five product after undoing the even-sector rephasing. The center has rank 36. [Exact test](results/r3/level_five.txt) and [stack](MODEL.md#the-level-five-product).

**B46 · ALIVE outside P.** Can a larger cell saturate the B39 bound for B35? Use determinants with one replacement and an extra site on each arm. Assign the two directions of a transition to opposite ends of a bond. The three-site sum $L_A C_B+C_A L_B-L_A L_B$ gives the exact operator and adjoint on all 87 matched states. [All 346,434 columns](results/r3/exterior_code.txt) pass, including cancellation of 13,600 unwanted components. This achieves maximum dimension 12, support three, 66 sites per cell and the B35 R0 reduction. See [the proof and guard](MODEL.md#sharp-bound-with-larger-registers).

The [round-three table](MODEL.md#round-3-results) gives the resources, [wall formulas](MODEL.md#the-basic-haagerup-wall) and [uniform count](MODEL.md#optimal-uniform-wall-counts) cover B29–36, and the [port theorem](MODEL.md#what-three-site-encodings-force) states the restrictions on B39 and B43–44. See [NOVELTY.md](NOVELTY.md#round-3) for the checks on every survivor.

## Round 4

**B47 · DEAD for shared middle sites.** Store one physical ququart m per edge and keep both adapted end labels $(a,t)$. For one matched edge the shared space has dimension $2^2+7^2+5^2+3^2=87$. This is an edge isometry of B50 below, so three-body support fails even when the endpoint storage is arbitrary. Sharing m saves a label but leaves a nontrivial recoupling on each unfavored arm.

**B48 · DEAD as a test for five levels.** Try to force a five-dimensional simple factor on the noninvertible part of one $V_ν$ by taking just off-diagonal changes of a second arm and differences on a spectator. The two discarded invertibles have to decouple in both directions. The resulting Lie span with scalars has dimension 11, short of 25. This restricted rank test fails to certify the obstruction. See [the row calculation](scripts/r4_scan.py) with the mixed diagonal rows omitted.

**B49 · ALIVE as a construction.** Resolve the 87 matched states as free $A$-bimodule maps, with $A=1+ρ$. Recover the fourth module by the missing row of the change of basis. The two strong sides have 105 and 321 nonzero entries. The centered weak term comes from the balancing projector. [Exact construction](scripts/r4_wall.py) and [matrices](results/r4/wall.json). This supplies the previously implicit interactions.

**B50 · DEAD below four-body support.** Allow arbitrary entangled encodings of complete matched edges on ququarts and arbitrary action off the legal net sector. Test the sum of all interactions, including cancellations. At one legal star, add mixed diagonal differences to B48. Seven surviving directions generate all traceless matrices on a five-dimensional subspace. A three-body sum would require a physical site carrying a nonzero representation of $\mathfrak{su}(5)$. [Exact elimination](results/r4/r4_scan.txt). The support bound is sharp by B37. See [the precise assumptions](FLAGSHIP_H3.md#lower-bound).

**B51 · DEAD for a real rephasing.** Try to remove complex signs from the B49 corner by arbitrary diagonal unitary phases on basis states. At spectator $ρ$ the cycle $(4,4),(4,5),(6,6)$ has a nonreal product, unchanged by rephasing. [Exact witness](results/r4/r4_controls.txt). Mixing basis columns is outside this test.

**B52 · DEAD without guards.** Sum only the positive legal weak and matched strong complements. A periodic product state with short triples $(g,g,g^2)$ and $(1,1,ρ)$ and middle choices $ν$ and $1$ costs zero. The intended state costs strictly more since adjacent nonzero singlet projectors have overlap squared $1/(1+d)<1$. [Port indices](results/r4/r4_controls.txt).

**B53 · DEAD with a cut in every circle.** Drop one corner per hexagon to simplify the weak interaction. All strong-cup compressions become disk diagrams. All orders are scalar and no plaquette is selected even at finite coupling near zero. This failure concerns a missing entire pairing interval. [Derivation](FLAGSHIP_H3.md#hexagon).

**B54 · ALIVE.** Compute also the scalar part of the face Hamiltonian. Periodic pairings with a distinguished complementary region give 924 formal states. Two exact recursions, including all folds through six, give the expected $ρ$ coefficient and [six scalar shifts](results/r4/r4_ring.txt).

**B55 · ALIVE.** Can the strong-coupling limit survive at equal couplings? In $K^{18}$ isolate the full strong, full weak, full strong word. Its two essential loops separate the vacuum. A positive word comparison gives a nonzero gap for every positive ratio in the good sector. [Proof](FLAGSHIP_H3.md#positive-weights).

**B56 · ALIVE.** Use positive local complements and charge the possible loss to the three adjacent faces of a fault. A cost of 14 in strong units suffices through equal coupling, and the same proof gives a unit cost at $J/Δ\le1/16$. It gives a locally gapped frustration-free decomposition in whole faces. [Guard and stability](FLAGSHIP_H3.md#stability).

**B57 · DEAD for positive two-location bond pieces in the old basis.** With short ends fixed, the two-location decomposition of $I-G$ requires pairwise commuting location projections compressed to G. On the second strong side this fails for all three equal noninvertible short pairs. [Exact obstruction](results/r4/r4_controls.txt). A location here is an ordered pair of occupied slots, one at each end.

**B58 · ALIVE, flagship, outside P.** Adapt opposite sides at the two ends. The compressed location projections commute in every bond and corner block. The positive elementary penalties occupy at most four physical sites, with ququarts the largest factors. [Exact construction](scripts/r4_positive.py), [positive decomposition](results/r4/pieces.json) and [independent replay](scripts/r4_check.py). B50 proves the sharp body count. B55–56 give a controlled path through equal coupling. See [the model](FLAGSHIP_H3.md) and [literature](NOVELTY.md#round-4).

**B59 · ALIVE as an equivalent interaction.** Rewrite the signed B42 port using the two-dimensional antisymmetric tensor. A negative transpose on the dual doublet becomes a spin-flipped ordinary matrix minus its trace. On one vertex this expresses the exchange by spectator-controlled singlet tests, their single-arm restrictions and diagonal controls. [The physical strings](results/r4/r4_b42.txt) coincide exactly on both sublattices. A sharper bad-edge estimate gives more than $\Delta/2$ per fault through $J/\Delta=1/32$. This interval is for the guards alone. There is still no demonstrated native spin symmetry forcing the other ratios.

**B60 · ALIVE as an exact expansion.** Compute all B42 scalar shifts from a vacuum diagonal element. A single visit to any vertex gives zero there. Through degree six only a vertex, an adjacent pair and a three-vertex path survive connected subtraction. The [exact three-tree recursion](results/r4/r4_b42_clusters.txt) includes the return terms. The nonconstant part is still a single spin-one loop. See [the derivation](FLAGSHIP_B42.md) and [scope of the comparison](NOVELTY.md#round-4).

**B61 · ALIVE.** Can the B58 gap at equal strengths be bounded on an appreciable scale? On one twelve-mark hole test a positive integer inequality on the 132 disk pairings and the 924 pairings with a marked region. Nonvacuum winding weights are bounded by $\sqrt2$, and through sectors obey the same upper bound. The leading disk value is at least $82624/10000$, all other sectors are at most $82311/10000$, and a row contraction separates the second disk value. The good-face gap is at least $3\Delta/100$. [Integer bounds](results/r4/r4_gap.txt) and [proof including through sectors](FLAGSHIP_H3.md#quantitative-gap-at-equal-couplings).

**B62 · ALIVE.** Can a faulty face pay only for its missing intervals? Retain every intact interval and bound its open Temperley–Lieb chain by disk word counts. One register fault deletes at most two consecutive tests. Over the 4,095 nonempty masks, guard $3\Delta$ leaves at least $1247\Delta/30000$ above the clean minimum for $0<J/\Delta\le13/12$. This proves B61's equal-coupling bound on the full spin system. [Exact test](scripts/r4_gap.py), [guard proof](FLAGSHIP_H3.md#smaller-guard) and [comparison for B61–62](NOVELTY.md#round-4).

## Round 5

**B63 · DEAD.** Try to evade B09 by obscuring all Fibonacci readouts with an arbitrary local unitary circuit and requiring just the exact vacuum. Two crossing annular supports on four clean fluxons give eigenvalue $\varphi^{-4}$ with a conjugate larger than one. See [the support proof](FLAGSHIP_NATIVE.md#a-test-using-just-the-ground-space).

**B64 · DEAD.** Generate this exact encoded vacuum from a finite-order SW block of ordinary rational spin exchange with root-of-unity phases. Test the reduced resolvent on the full finite system. Hermitian spectra preserve the conjugation property at every step. The same [proof](FLAGSHIP_NATIVE.md#a-test-using-just-the-ground-space) includes angular momentum Clebsch–Gordan coefficients in the conventional basis.

**B65 · DEAD.** Force the exact fixed point on an open set of independently variable real blockade parameters with a rational dependence on controls. The open set contains a rational point. B63–64 apply even with a different circuit at every point. This does not exclude an open phase.

**B66 · KNOWN.** Use the two allowed paths at the center of an isolated Fibonacci chain triple. The normalized vacuum projector has entries $t^4,t^3,t^3,t^2$ in that block, $t=1/\sqrt\varphi$. Blockade alone fixes neither their ratio nor the off-diagonal sign. Lesanovsky–Katsura [1204.0903](https://arxiv.org/abs/1204.0903), (4)–(5), already give the laser tuning.

**B67 · DEAD.** Try arbitrary real detunings and local complex Rabi phases on a diagonal blockade graph with one ground configuration per legal net, looking for the exact leading $-X_p$ up to phases. Each drive phase can be removed independently. The first off-diagonal Feshbach paths are then nonpositive. Three basis nets at exterior 111111 have product $+t^{18}$ for $-X$ by the [hexagon test](results/r5/check.log). See the shortest-path proof in [the earlier model](MODEL.md#other-obstructions-and-the-higher-inputs). This extends to diagonal interactions of arbitrary range.

**B68 · DEAD.** Impose branching by a diagonal pair potential on three ordinary half-label bits, with no auxiliaries. The alternating cube difference of any quadratic vanishes. Equal minima on the five legal words make this difference the sum of three strictly positive illegal costs up to sign. Even detuning the bits separately cannot help.

**B69 · ALIVE as an encoding.** Replace three branch bits by four mutually excluding markers. Absence means 111. A single marker specifies 000 or one of three missing legs. In a seven-bit vertex with three additional flags, twelve pair exclusions leave exactly 21 states. Every permitted change of branch touches at most two markers. [All 128 columns](results/r5/check.log).

**B70 · DEAD.** Leave the flags on separate qubits. Try to implement the centered B05 corner by arbitrary pairs after projecting. On the Boolean cube of $c_k,p_i,p_j$ with all other bits zero the mixed diagonal difference is $2+1/\varphi$. Every vertex of this cube is legal. The other corners have zero such difference. See [the occupation formula](scripts/r5_build.py).

**B71 · ALIVE.** Put the flag $p_{i+1}$ at the same physical site as marker $c_i$. All three previously obstructed products are now pair densities. Directed marker exchange and two conditional drives give the entire projected vertex. [Exact contacts](results/r5/contacts.json) and [independent reconstruction](scripts/r5_check.py).

**B72 · DEAD.** Treat the projected interactions as exact finite-strength operations. Complete star enumeration finds 33 matrix entries from good to bad per corner. For instance creating the two flags on an edge with both endpoint markers for 000 also breaks the endpoint exclusions. This demands control beyond the first compression.

**B73 · ALIVE.** Use only a tenth-root phase reference with unit amplitude and one additional amplitude $x$, plus signs and repeated contacts. At $x=t$ the projected dimer and all three corners are exact. Six distinct corners around the hexagon give $-(63/8)t^{24}J^6/\Delta^5$ times the loop. [Arithmetic checks](results/r5/check.log). The reference phase is prescribed.

**B74 · ALIVE.** Soften all exclusions with one finite penalty. Six ququarts and two qubits per honeycomb cell, pair interactions only. The flag and dimer eliminations must precede the stability argument. [Hamiltonian and hypotheses](FLAGSHIP_NATIVE.md).

**B75 · ALIVE.** Find the real ratio from a local spectral crossing instead of separately fitting several amplitudes. Two matched-flag determinants at fixed equal ends have a unique common lower root for $A>1$. The correction $x_*/t=1+u/4+O(u^2)$ cancels the virtual short-0 shift through the splitting order, including the mixed corner check. [Determinants](results/r5/resonance.log) and [derivation](FLAGSHIP_NATIVE.md#one-bond-calibration).

**B76 · ALIVE.** Detune the shared real control by $h\lambda^6$. At the smallest open trees the linear response is precisely a tension $-2t^5 h\lambda^6$ per occupied edge, in dimer units. The finite-size terms are [computed through six](results/r5/trees.log). The [uniform argument](FLAGSHIP_NATIVE.md#uniform-control) separates this effect from a leakage estimate.

**B77 · DEAD.** Substitute one of the other two target doubles in B63. Two diagonal fluxons of each pair use spin 1 at level three or spin 2 at level five. The inverse fourth power of the input dimension still has a conjugate exceeding one. [Proof](FLAGSHIP_NATIVE.md#two-further-exact-fixed-point-exclusions).

**B78 · ALIVE as a converse.** Allow the common amplitude error to be asymptotically larger than the ring scale. One edge then favors a definite short label. For either sign the populated reference has a unique state with no long-range entanglement. [Two-sided control of the tolerance exponent](FLAGSHIP_NATIVE.md#why-the-sixth-power-matters).

**B79 · ALIVE.** Let the same drive control a flag hopping by its amplitude and a flag field by its intensity. An occupied dimer then has zero cost at *every* amplitude after the blockade projection. Give the two-marker exchange the same quadratic dependence. The first-order weak term has zero derivative, by the vanishing partial means. The [two-site contact list](results/r5/intensity.json) allows a compensating field at finite penalty. See [the exact block](FLAGSHIP_NATIVE.md#exact-local-response).

**B80 · ALIVE.** Can the linked drive tolerate errors larger than order six? The [full three-dimer return](results/r5/response.log) has slopes $t^5(-3+q\ell)$ with $\ell=0,1,3$ on the three vertex types. The error now multiplies $\lambda^2$. A [fourth-power sufficient window and local converse](FLAGSHIP_NATIVE.md#uniform-estimate-and-converse) follow for this common control. The intensity law and either a small compensating field or a stronger penalty are required. See [the search](NOVELTY.md#round-5) for B69–80.

## Round 6

All targets here are unitary $Z(\mathrm{Fib})$, L2. Write $d=\varphi$, $q=d^{-1}$, $t=\sqrt q$, $\lambda=J/\Delta$. The [literature audit](NOVELTY.md#round-6) groups the survivors by the mechanism each tests. The [flagship](FLAGSHIP_SYMMETRIC.md) gives both microscopic Hamiltonians and the stability hypotheses.

**B81 · DEAD.** Try the negative of the pentagon adjacency as the candidate dimension, favoring the doublet of positive adjacency by the energy $-C+3U$ on the five one-particle states, where $U$ is the uniform projection. The selected value is $-1/d$, the Yang–Lee branch. It cannot be the positive dimension. [Both exact doublets](results/r6/symmetry.log).

**B82 · DEAD.** Reverse the sign of the hopping while keeping the uniform penalty. The other doublet now gives $d$. A three-$\tau$ recoupling requires a vacuum overlap probability $q^2$ as well. The [conjugate probability test](FLAGSHIP_SYMMETRIC.md#finite-cluster-obstruction) fails even after the sign correction.

**B83 · DEAD.** Obtain the missing square root by moving the hopping to a decagon or icosahedron. Their nontrivial quadratic factors are $z^2\pm z-1$ and $z^2-5$ respectively. No pair of field-constructed charge tests in the resulting Hermitian spectral spaces gives the required probabilities. [Characteristic polynomials](scripts/r6_symmetry.py) and B85.

**B84 · DEAD.** Keep four levels of a five-state clock equivariantly. Deletion of one coordinate breaks the rotation. Removing the uniform vector retains both quadratic roots of the hopping, each twice. B85 still applies. [Exact truncation test](results/r6/symmetry.log).

**B85 · DEAD.** Try to get the exact two overlapping vacuum channels at finite SW order while giving up the exact fixed-point vacuum. Start with Hermitian spectral and linear operations over a totally real or CM field, including normalized postselection as specified in the [theorem](FLAGSHIP_SYMMETRIC.md#finite-cluster-obstruction). Every algebraic conjugate of an eigenvalue of $PQP$ for two orthogonal projections lies in $[0,1]$. The other conjugates of $q^2,q$ are $d^2,-d$. This is a no-go for the specified operational requirement even on a subrepresentation. A generic Hamiltonian in the phase need not meet this requirement.

**B86 · DEAD.** Pin a vertex and fold the remaining four-site open pentagon by reflection. Its even quotient $M$ is the fusion matrix, with Perron ratio $d$. The finite Hermitian quotient alone still fails B85. [Quotient calculation](results/r6/symmetry.log).

**B87 · DEAD.** Replace $M$ by directed half-steps with $K^2=M\otimes I_2$ to access $\sqrt d$. The four-symbol constraint [in (1)](FLAGSHIP_SYMMETRIC.md#a-directed-constraint-with-a-mirror) alternates parity, so odd rings have no words and even rings retain a sector choice.

**B88 · ALIVE.** Allow both one and two steps with unit multiplicity. The entries of $T=K+K^2$ are Boolean. Every entry of $T^3$ is between 3 and 11. Reversal and the simultaneous permutation $(01)(23)$ preserve the row. The directed choice is extra input. [Exact check](results/r6/symmetry.log).

**B89 · DEAD.** Couple only to the density of one row spin. The four normalized limiting densities are two copies each of $(2-q)/10,(3+q)/10$. Rational linear combinations cannot supply $t$. [Single-site contraction](results/r6/transfer.log).

**B90 · ALIVE.** Use real transition quadratures on that same spin. Four reflection-invariant rational readouts now have limiting values $1,t,t^2,t^3$. The [construction](scripts/r6_transfer.py) uses Perron vectors. The [independent calculation](scripts/r6_check.py) obtains the same answer from the adjugate at the simple root.

**B91 · ALIVE.** Realize the uniform superposition by five excluded pairs and 22 conditional squared differences per center. For one free letter use the graph on compatible symbols. For general intervals, coupling the conditional three-step samples bounds the influence of one changed endpoint by 48. A 100-site update contracts at rate at least four. The [gap and product path](FLAGSHIP_SYMMETRIC.md#uniform-gap-and-triviality-of-the-row) include independently weighted complete groups in $[1/2,2]$.

**B92 · DEAD.** Multiply the nonconstant A60 coefficients directly by the row operator. Already the hop $8\to9$ couples two clock sites to a single data site with a nonconstant coefficient. This substitution has support four. [Slot test](results/r6/slots.log). No minimality claim.

**B93 · ALIVE.** Insert eight identity transfers before sensitive hops. The resulting 41 positions use fourteen clock sites. All 278 weak groups have support at most three, including 40 that read the row. [Physical contacts](results/r6/contacts.json) and [schedule](results/r6/build.log).

**B94 · ALIVE.** Project one weak contact at a time. In the limiting block the rational readouts implement all 28 gates and ten tests of the longer A60 walk. [Independent reconstruction](results/r6/check.log) checks 4,096 clean columns and 2,250 legal face pairs, including the need for vertex guards. The [path estimate](FLAGSHIP_SYMMETRIC.md#walk-gap) gives inverse gap at most 114571 in walk units.

**B95 · ALIVE.** Keep the actual finite-ring first SW coefficient. At length three the readouts are $10/13,6/13,5/13$. All subleading transfer eigenvalues have modulus at most one and the leading one exceeds two. Thus the local discrepancy in [(11)](FLAGSHIP_SYMMETRIC.md#first-order-calculation) is $O(2^{-N})$. [Direct word counts](results/r6/check.log) run through length eight.

**B96 · ALIVE.** Restore row excitations with a finite local rotation and control the remaining interactions by [two gap continuations](FLAGSHIP_SYMMETRIC.md#stability-of-the-microscopic-model). For sufficiently small fixed $\lambda$ the gap above four states is at least $J/458284$ on large bounded-aspect tori, even with additional local strength $J\sqrt\lambda$ at fixed range. R1, L2. The [category input](results/r6/fib.json) is PROVED. The clock and readout pattern leave P open.

**B97 · ALIVE.** Return to the pair-only eight-site geometry and use a single beam splitter with $(x,\sqrt{1-x^2})$. The two-short dimer is a normalized projection throughout the interval. Each active arm has zero mean on its good dimer for every $x$. [Pair terms (20)–(21)](FLAGSHIP_SYMMETRIC.md#physical-terms).

**B98 · ALIVE.** Cancel the response of an arm leaving a single dressed vertex. The second-order matrix element is $\langle L(5W^2/4-2C)\rangle$. Conditional diagonals and one-marker flips with weight $5/8$ cancel it. [Symbolic test](results/r6/pair.log) and [separate checks](results/r6/paircheck.log) at three rational points, with 15 nonzero uncorrected moments at each.

**B99 · ALIVE.** On one or two adjacent vertices lift the remaining zero-energy returns into marker fields, pair densities and one pair flip with its adjoint. The latter divides exactly by $x$. All five single-vertex and 15 neighboring-pair entries vanish through degree five over the full polynomial ring. [Recursion](FLAGSHIP_SYMMETRIC.md#local-compensation) and [table](results/r6/pair.json).

**B100 · ALIVE.** Test for an uncanceled three-vertex contribution. Only the costs $(2,1,2)$ can survive below degree six. A derivative at zero central drive factors it into two dressed-arm matrix elements, killed by B98. The [independent seven-dimer recursion](results/r6/paircheck.log) also gives zero in all 50 entries at each order through five for $x=4/5$. [All-$x$ proof](FLAGSHIP_SYMMETRIC.md#the-three-vertex-term-and-the-coefficient-58).

**B101 · ALIVE.** Keep the full compensation table across an interval. At $t$ the higher terms are scalars even at mismatched shorts and recover the sixth-order B74 loop exactly. For $0<\Delta/U\le\lambda^5$ the [stability proof](FLAGSHIP_SYMMETRIC.md#sixth-order-and-calibration-proof) gives some fixed $\delta_0>0$ for $\lvert x-t\rvert\le\delta_0$ at sufficiently small $\lambda$. R1, L2, with a prescribed phase grid and linked coefficients. The numerical thresholds and P remain open.

**B102 · ALIVE.** Reduce the table entries at degree $n$ modulo $(x^2-q)^{1+\lfloor(6-n)/a\rfloor}$. At $\lvert x-t\rvert\le\lambda^a$ this costs only $O(\Delta\lambda^7)$ in local strength. For $a=1,2,3$ the maximal stored degrees drop from 20 to 8, 5, 3 respectively. [All 186 divisibility tests](results/r6/jet.log). These windows concern one common control.


**B103 · DEAD.** Shrink the auxiliary row to a qutrit. For a single primitive Boolean transfer per lattice step and a fixed finite-support rational observable, the limiting matrix element lies in the Perron field. That field has degree at most three. The required $t$ has degree four. [Field proof](FLAGSHIP_SYMMETRIC.md#which-equal-weight-rows-could-work).

**B104 · DEAD.** Use any alphabet with a bare reflection that leaves the symbols unchanged. Every legal edge occurs on a ring, so word reversal forces a symmetric transfer matrix and hence a totally real Perron field. This excludes $t$ even at infinite length for these observables. [Reversal obstruction](FLAGSHIP_SYMMETRIC.md#which-equal-weight-rows-could-work).

**B105 · DEAD.** Replace (1) by the sparser $I+K$ with only seven conditional moves. Its Perron value $1+1/t$ is in the right quartic field. Each constant word on 0 or 1 is isolated under all legal single-letter moves. The difference Hamiltonian cannot pick a unique vacuum. [Frozen-word check](results/r6/alphabetcheck.log).

**B106 · ALIVE as a uniqueness theorem.** Classify every four-symbol Boolean nearest-neighbor transfer with the B103 readout and single-letter connectivity. Among 65,536 labeled relations two free permutation orbits have the requisite primitive Perron field. B105 eliminates one, B90–91 realize the other. [Relative quadratics](results/r6/alphabet.log) and [independent integral multiplication matrices](results/r6/alphabetcheck.log) give the same two classes. The [hypotheses](FLAGSHIP_SYMMETRIC.md#which-equal-weight-rows-could-work) fix the relation up to relabeling. They leave the choice of readouts and the walk open. See [the search](NOVELTY.md#round-6).

**B107 · ALIVE.** Can three free letters suffice for an explicit gap estimate in B91? The exact maximum expected number of disagreements created by one changed endpoint of a three-site resampling in our coupling is $809/780$. Each update variance costs at most $4/3$ times its single-letter energy on all 47 nonempty conditional sectors. This gives $\gamma_r\ge361/1560$ at unit weights. [Proof](FLAGSHIP_SYMMETRIC.md#uniform-gap-and-triviality-of-the-row), [positive-minor checks](results/r6/rowgap.log) and [method comparison](NOVELTY.md#round-6).

## Round 7

The exact [contact construction and proof](FLAGSHIP_ROW2.md) use the earlier B tables, A's walk and D14's H3 program. [Prior art and search coverage](NOVELTY.md#round-7) apply to each survivor. ALIVE means the specified test passed. It carries no independent priority claim.

**B108 · DEAD.** Feed H3 from a single four-state rational transfer with fixed rational insertions. Already the four-channel recoupling supplies \(v\) and \(y_+-y_-=w/6\). The two square classes over \(\mathbb Q(\sqrt{13})\) are independent by norms \(-1,-432,432\), so their joint field has degree eight. The adjugate bound excludes this one-transfer ansatz. [Proof](FLAGSHIP_ROW2.md#two-small-rows-for-an-exotic-input).

**B109 · ALIVE.** Give the row particle two successive conditional on-site moves, acquiring an input restriction then emitting an output. With just one forbidden neighbor, the step vanishes. With \(D\ge2\) incompatible modes the extension is \((D-1)(D-h)\ge0\). The number square and each step expand into pairs on at most four levels. [Local test, connectivity and gap](FLAGSHIP_ROW2.md#pair-realization-of-the-transfer).

**B110 · ALIVE.** Attain a requested real number field \(K\) of degree \(m\) with transfer dimension \(m\), using multiple physical sites per turn. Test the regular representation near the idempotent of the real place. The prescribed positive rank-one matrix has open margins for the species counts, and the \(m\) probe masks span the whole left eigenspace coordinate field. [Sharp theorem](FLAGSHIP_ROW2.md#fields-of-local-responses).

**B111 · ALIVE.** Split the H3 source into two decorated letter-link chains. On a single letter between two links, intersect both lists of allowed levels. The two matrices have entries 1 through 4 and their one-site response formulas give \(r,v,w\). [Adjugate](results/r7/weights.log), [independent trace recurrence](scripts/r7_exact.py).

**B112 · DEAD.** Keep only letter occupations on the second H3 chain. The four densities reduce to two values in \(\mathbb Q(\sqrt{13})\), missing \(w\). This says nothing against link observables or other transfer bases. [Rank test](results/r7/weights.log).

**B113 · ALIVE.** Project a change of one clock digit onto a moving boundary in the strong sector. On one cell each of the 207 or 27 intended changes has exactly one legal source and target. On one triangle all 96 legal role checks match the necessary endpoint diagonals. [Wall check](results/r7/bounds.log).

**B114 · ALIVE.** Clear the target frame immediately at each dense H3 gate. A split and a clearing hop leave just a control phase. The rational contact reconstruction verifies all four 7,776-column merges, including invalid clean inputs, and the 63 nonzero inverse digon entries. [H3 certificate](results/r7/check.log).

**B115 · ALIVE.** Merge the Fibonacci swap and reflection on disjoint levels. The rational addition sees the identity block of the split reflection. After a further two-bit packing this needs nine clock sites and 13 total. The three-wire matrix check and the full face test cover 4,096 columns and 2,250 legal pairs. [Short-cell certificate](results/r7/small.log).

**B116 · ALIVE.** Compare resampling of a letter and its two decorating links to unit moves. The worst conditional blocks have 23 and 24 states and the influences sum to less than one. Unit gaps at least \(47/23088,41/6496\) follow. [Proof](FLAGSHIP_ROW2.md#gap-of-the-decorated-rows) and [arithmetic](results/r7/bounds.log).

**B117 · ALIVE.** Use the A55–57 conditional walk comparison at the new three thresholds. The worst local event is bounded by clearing the three pairs of neighbors. Exact \(\beta=255/632,238/389\) and path costs give inverse gaps at most \(4084343,49207\) respectively for the H3 and short Fib walks. [Costs](results/r7/bounds.log).

**B118 · ALIVE.** Carry a logical datum through the species row to supply arbitrary algebraic matrices at the same body order. For a four-level datum the three perfect matchings put each off-diagonal matrix unit on a single occupied qutrit. Projection gives that unit times the selected mode probability. [General construction](FLAGSHIP_ROW2.md#a-general-matrix-readout).

**B119 · ALIVE.** Make a small explicit transfer for the preceding pair trick in Fib. A 25-position, 44-site row per edge gives all \(t^n E_{ij}\), \(0\le n\le3\). All 64 units and 625 fixed-boundary move graphs pass independently. [Construction](results/r7/rail.log) and [reader](results/r7/railcheck.log).

**B120 · ALIVE.** Combine those pair readouts with A23's logical branches on a 42-position constrained clock. All 41 wall changes project uniquely and \(g\le116996\) as an inverse gap bound. This costs 146 sites, far larger than B115. [Pair Hamiltonian](FLAGSHIP_ROW2.md#explicit-pair-only-fibonacci-hamiltonian) and [clock check](results/r7/railcheck.log).

**B121 · ALIVE.** Control virtual exits from the clock code and row vacuum. A locally legal patch extends by roots and local dephasing preserves its global legal slice. The annihilator estimate and two gap continuations give R1 for both models and their pair variants with the stated asymptotic errors. [Proof](FLAGSHIP_ROW2.md#stability-on-the-full-tensor-product).

**B122 · ALIVE.** Check that the H3 weighted loop is a simultaneous vacuum on adjacent oriented faces. The opposite two-corner panel involution covers all shared changed labels. Comparing both orders gives identical vectors on 28,188 inputs with 1,605,015 output comparisons. This independently repeats a D14 identity. [Exact contraction](scripts/r7_overlap.py), [output](results/r7/overlap.log).

**B123 · ALIVE.** Put one chosen algebraic number into a rational multiple of one physical qubit coherence. The terminal step costs one rational projection on a ququart and a qubit. At either sign its sum with the two conditional mismatch penalties has rank three on the four affected states. The [general construction](FLAGSHIP_ROW2.md#a-single-qubit-coherence-for-a-prescribed-number) leaves the minimal transfer dimension unchanged. The [explicit Fib instance](results/r7/tag.json) gives \(36\langle X\rangle\to1/\sqrt\varphi\), with [841 conditional graphs and both signs checked](results/r7/tagcheck.log). See [prior art](NOVELTY.md#round-7).

**B124 · ALIVE.** Ask for the Pauli expectation itself. Set a common rational line, then fill the exact residual with signed terminal modes at a power of the transfer. The [embedding estimate](FLAGSHIP_ROW2.md#which-numbers-can-be-one-pauli-expectation) makes their total cost fit the positive first column. This reaches precisely the real algebraic numbers in \([-1,1]\) for the stated class. The [59-site example](results/r7/direct.json) has \(\langle X\rangle\to1/\sqrt\varphi\) without a multiplier. [Exact check](results/r7/directcheck.log) and [search](NOVELTY.md#round-7).

**B125 · ALIVE.** Keep pair support for H3 by using the full octic field on a moving datum. Multiplication by \((2+s)(2+a)(2+u)\) for \(s=d-1,a=\sqrt d,u=w/2\) gives a positive eight-state transfer. [Recontracting the bare entries](results/r7/hpcheck.log) recovers 286 unitary gates and 19 tests and passes the open recouplings. [Pair-only H3](FLAGSHIP_ROW2.md#pair-only-haagerup-from-one-degree-eight-transfer) costs 2,953 sites and has gap at least \(J/27731140\) in the stated regime. [Comparison](NOVELTY.md#round-7).


## Round 8

The [prior-art screen](NOVELTY.md#round-8) precedes the following development. D22, D28, B118 and B120 are internal inputs. The [derivations and coefficients](FLAGSHIP_ROW3.md) and [replay](scripts/round8.sh) cover all the surviving cards.

**B126 · DEAD.** Feed one scalar to a unit-strength identity-plus-generator hopping matrix for Fib. Already on two levels, with fixed rational nonzero skew part bK and real scalar a, unitarity forces a²=1−b². The conjugated Z has rational Z coefficient, excluding q=1/φ. This tests only the normalized ansatz.

**B127 · ALIVE.** Put the squared norm of the step on a clock endpoint. For a single two-level rotation with K²=−I, the off-diagonal aI+K has squared norm D=1+a². The positive two-endpoint form has diagonal D,1, and reversing these diagonals returns the clock weight after conjugation. Only a and a² need row probes.

**B128 · ALIVE.** Convert this path to a controlled phase. A diagonal K with eigenvalues i and −i gives relative phase (a+i)/(a−i). Conjugating a rational swap produces the two conjugate off-diagonals. A sign change of the rational swap permits |a|≤1 for every phase, by using the half circle with nonpositive real part.

**B129 · ALIVE.** Keep an entire controlled reflection rational at the data contacts. On one control bit use (1−i)(1−2P+iB)/2 for a rational involution B. The two control values give the same target frame up to B and phase i. Strip the frame before undoing the scalar rotation. This avoids transmitting a conjugated irrational data matrix to the next hop.

**B130 · ALIVE.** Bound row size at fixed degree even for unbounded integer generators. In one column of an m-state transfer there are at most m nested layers. Each rational thickness p/q is a sum of at most four rational squares by applying Lagrange to pq. Tiny final weights need no tiny intermediate mobility. The [field lemma](FLAGSHIP_ROW3.md#quantitative-field-lemma) gives the residual-column inequalities. The [general constructor](scripts/r8_source.py) builds sources of degrees 2, 3 and 4 in [18, 35 and 50 sites](results/r8/source.log).

**B131 · ALIVE.** Keep the rational readout coefficients bounded even for large conjugates. In the two-embedding case the nonphysical coordinate of the required linear system is multiplied by the other transfer eigenvalue. Shrink it near zero before fixing the matrix. The same interpolation works for every embedding simultaneously. The [independent table reader](scripts/r8_sourcecheck.py) verifies all ten [adjugate and conditional path calculations](results/r8/sourcecheck.log), including a small Pell unit with a large conjugate. This concerns magnitudes, with no uniform bit-precision claim.

**B132 · ALIVE.** Avoid a tower of nested quadratic extensions in gate synthesis. Keep two orthogonal unnormalized rows of squared norms A,B and column x,y. The new rows with coefficients (conj(x)/A,conj(y)/B) and (y,−x) have zero inner product and column (C,0), C=|x|²/A+|y|²/B. The squared norms are C,ABC. Thus each normalized two-level operation needs only a bounded number of square roots over the original field.

**B133 · KNOWN.** Check half E₆ as a nonintegral input with two x channels. The [frozen verifier](results/r8/category.log) proves the matrix pentagons. The unitary data and the exact algebraic pair parent are Hong §4.3 and D28. SU(3) at level 3 would fail the nonintegral condition, with three dimensions 1, six 2 and one 3, giving global dimension 36.

**B134 · ALIVE.** Strip the datum and matched leaves off B119. Five ququarts with free squared weight 1/2, four restricted squared weights 1/2,1/2,1/2,1 and three unit output weights recover exactly B119’s four columns. The scalar probes suffice for B127. Each turn's unique particle takes one of fifteen modes.

**B135 · DEAD.** Replace the norm 1+a² by the square of a single row probe in the bare diagonal. Even a single occupancy n has n²=n, with ⟨n⟩²<⟨n⟩ whenever both configurations occur. Use the independent linear functional for a².

**B136 · ALIVE.** Test a scalar-only rational Fib wall. The two-level identity with a=t³ and generator −K conjugates −Z to qZ+tX. Five controlled blocks and one terminal rotation would add sixteen hops to B120, giving 57 moves and 19 clock digits. The complete cell and gap are checked below.

**B137 · ALIVE.** Use one octic row for half E₆. On the dense six-channel merge of D28 the irrational reflection has α=√2/d, β=√2/√d, α²+β²=1. Its half-angle lies in the same degree-eight real field. The chart dilation also factors by a Hadamard and a phase. The whole calculation, including a complex spectator at the last line, is checked below.

**B138 · ALIVE.** Use high-weight output modes to reduce probe strength. On the five-site row, selecting four independent classes among eight grouped densities and identity gives an expansion of all six readings with integer multipliers of magnitude at most eight, down from 48. [Exact search](results/r8/fprobe.log), [export](results/r8/fib_pairs.json) and [independent contraction](results/r8/check.log). The test concerns these classes only.

**B139 · ALIVE.** Add one to the octic generator in the unscaled monomial basis. The [small exact table search](results/r8/opt.log) gives 35 output species, and ten extra species fill column zero. Eight actual output modes suffice. The largest scalar multiplier drops from 3,072 to 320/3 relative to [the preliminary encoding](results/r8/prelim.log). [Final construction](results/r8/build.log) and [all conditional types](results/r8/check.log).

**B140 · ALIVE.** Test the nonuniform normalized clock, including graph exclusions. Minimize the conductance by removing every temporary norm gain and majorize the mass by two per outstanding factor. [Exact bounds](results/r8/bounds.log) on 58 and 706 positions yield projected inverse gap bounds 286,620 and 31,042,633. The [proof](FLAGSHIP_ROW3.md) applies these only after checking cleanliness and the full tensor product.

**B141 · ALIVE.** Combine the bounded row construction and unnormalized elimination. Already a two-channel complex Givens elimination has separate real scale and phase fields of degree at most four times the input degree. No product of two readouts occurs on a physical contact. The [general theorem](FLAGSHIP_ROW3.md) treats arbitrarily many multiplicities, using the D22 disk, B121 stability and the costs above.

B136 and B137 are now fully instantiated. [Category](results/r8/category.log), [pair decoder](results/r8/check.log), [annuli](results/r8/face.log), [neighboring half E₆ panels](results/r8/panel.log), [full physical matrices](results/r8/flatcheck.log), [clock and gap arithmetic](results/r8/bounds.log). The [novelty section](NOVELTY.md#round-8) distinguishes these mechanisms from earlier phase, arithmetic and clock results.

## Thread B, round 9 · Hopping and density, from B142

The gas cards try to realize the two noncommuting edge observables of the doubled Fibonacci disk. B151–B154 ask for a gapped, exactly locally indistinguishable multiplet of a rotationally invariant exchange magnet, already for the toric code. The [screen](NOVELTY.md#round-9--position-encodings-and-rotational-symmetry) precedes the detailed construction.

**B142 · DEAD.** Dual-rail A146 unchanged. On one occupied link, a flip connects 10 to 01. Its matrix element would have to change when a third site is occupied. In the product position basis every allowed microscopic off-diagonal element between these two words is the same hopping coefficient.

**B143 · KNOWN.** A Rabi blockade magnet on a half-filled pair per bit can realize the finite-group route. On one pair the hop is X and the second density is the bit. A large fixed number square pays for omitted interactions of bounded incident norm. See Lloyd–Terhal §V and the symmetric blockade works in NOVELTY.md. This observation supplies no nonintegral phase.

**B144 · ALIVE.** First-order option. A triangle with single-particle Hamiltonian the all-ones matrix has a doublet perpendicular to (1,1,1). In basis (2,−1,−1)/√6,(0,1,−1)/√2, its compressed densities satisfy 3n₀−I=Z and √3(n₂−n₁)=X. Thus a density pair already has the desired first-order matrix element. Only the compression is claimed.

**B145 · DEAD.** Ask B144 to keep the doublet exactly under both fields. Two commuting densities leaving a subspace invariant still commute there. On the triangle even n₀ sends the first basis vector partly into the constant line.

**B146 · DEAD.** Two symmetric rail pairs with a single antisymmetric mode per label. Give the antisymmetric modes positive Hamiltonian with distinct eigenvalues g± in the exchange basis. Opposite unit bias paths with energy one give inverse entries 1+1/g± and squared norms 1+2/g±+2/g±². Equal norms force equal inverse entries, killing X in this family.

**B147 · ALIVE.** Let one additional position couple to the odd combination of antisymmetric modes. Inverse block [[2/3,4/3],[4/3,4]] changes its first entry to 2/3 while the other channel has entry 1. The two squared norms are (5/3)²+(2/3)²+(4/3)²=5 and 2²+1²=5. See [orbital check](results/r9/orbital.log).

**B148 · ALIVE.** Opposite biases at two new clock sites. For one original clock position both paths give the same return within the two-dimensional code and opposite leakage. Their combined inverse on the code is proportional to 11I+sX. This is an identity at zero energy. The physical off-diagonal matrix elements are constant.

**B149 · DEAD.** Drop the fifth-position penalty at the original clock position. The return on that position in the high block has diagonal 24 in units of the desired flip, larger than the counterterm 11. The intended positive comparison fails even on that basis vector.

**B150 · ALIVE.** Add 24 at that position in the same units by a density pair. The odd high block of the excess becomes [[7,−8],[−8,11]], determinant 13 and positive trace. The other high mode costs 5. This allows the target X to be extended by zero.

**B151 · KNOWN.** An exchange-only qubit on a tetrahedron of spin halves. Its complete-graph exchange is affine in total spin squared. Two singlets survive, but a single cross exchange has zero compression. See Cubitt–Montanaro–Piddock Theorem 42.

**B152 · DEAD.** Demand a nontrivial exact coupling of two singlet blocks by adding biquadratic or bicubic exchanges while staying inside both singlets. Even on a single boundary spin per side, twirling each irreducible spin independently gives a scalar on compression. B153 strengthens the consequence.

**B153 · ALIVE.** Test whether one small block can store entangled singlet data inside an exact code. Erasing its singlet to a pure vector of minimal internal energy leaves every crossing energy unchanged at perfect singlet occupancy. If the block is detectable this forces a pure marginal. The quantitative theorem below allows arbitrary signed pair interactions and imperfect singlet occupancy.

**B154 · KNOWN.** A termwise parent that excludes just the highest r spin channels on each pair. The two-spin polynomial must contain the r-th power of the invariant determinant. The product over all edges divides the state. Saturation leaves a single valence-bond vector, slack leaves a free spin. See the AKLT comparison in NOVELTY.md. The hypothesis on the channel set matters.

**B155 · ALIVE.** Normalize a dressed site in the gas. Give the desired signed X field magnitude c before rescaling. For an old amplitude rescaled by h, its satellite norm squared is 5ch². Thus h²=(1−5c)⁻¹ gives total norm h². The largest c is bounded by 7/64. [Physical inverse check](results/r9/orbital.log).

**B156 · ALIVE.** Test two clocks at the same edge and two particles on a single clock. Charge the satellite count Y by 32 times its second binomial. The unused orbital energy (1−Y)H covers Y=0 and this charge covers Y≥2. A separate annihilator estimate charges excess clock number using pairs among just the first 24 sites. [Bounds](results/r9/gap.log) and [proof](FLAGSHIP_GAS.md).

**B157 · ALIVE.** Apply the finite-strength substitution to the five-reflection doubled Fibonacci disk. The [reader](results/r9/read.log) consumes all 65,265 contributions and [disk test](results/r9/disk.log) checks both products of vertex and pulled-back flux tests on 4,096 inputs. The [model](FLAGSHIP_GAS.md) has four exact vacua and a full gap, with no density-assisted hop. See [category checks](results/r9/category.log) and [literature](NOVELTY.md#round-9--position-encodings-and-rotational-symmetry).

**B158 · ALIVE.** Fuse maximal-spin bonds, then attempt a topological multiplet using lower-channel pair minima. A ferromagnetic dimer against a spin one adds one spectator half to the exclusion. Two dimers with a cross spin-half antiferromagnet fail. The [general theorem](FLAGSHIP_GAS.md#10-rotational-symmetry-b151154-and-b158159) gives the exact common-space dimension for all signed bilinear exchanges and the stated polynomial class. [Casimir check](results/r9/spins.log).

**B159 · ALIVE.** Permit arbitrary minimizing channels in the singlet-block test. Even a single forbidden channel on a crossing pair forces nonsinglet weight at least its fraction of the pair dimension, at least 1/16. [Proof](FLAGSHIP_GAS.md#10-rotational-symmetry-b151154-and-b158159) and [finite check](results/r9/spins.log).

**B160 · ALIVE.** Replace cross-edge satellite pairs by contacts with one existing clock prefix. On one edge with satellite counts \(u,v\) and prefix count \(p\), use the integer identities
\[
 L=\binom{u+p}2+\binom{v+1-p}2,\qquad
 L-(u+v-1)=\binom{u+p-1}2+\binom{v-p}2.
\]
Both quantities are nonnegative because \(\binom t2=t(t-1)/2\) for every integer \(t\), including negative values. The [two-list support bound and construction](FLAGSHIP_GAS.md#11-b160-fewer-pairs-using-one-prefix-of-the-existing-lock) give a sharp minimum under the stated quadratic penalty hypotheses. The [integer check](results/r9/sparse.log) covers 100,233 profiles. The [independent reader](results/r9/read_sparse.log) finds 42,271 pairs, saving 18,752 per cell at the cost of maximum degree 508. See [prior art](NOVELTY.md#round-9--position-encodings-and-rotational-symmetry).

**B161 · ALIVE.** Make all position biases strictly positive so the transfer intermediates can pay for themselves even without orbital hopping. One link with contrast \(1/4\) retains equal column norms and a signed flip. Dropping the positive orbital matrix costs \(11/10\) times the flip on a rail. The transfer margin \(3/2-\sqrt{221}/10>1/80\) permits a charge only through the main endpoints. The [orbital and sector check](results/r9/sector.log) and [independent reader](results/r9/read_endpoint.log) give 10,366 pairs per cell with no satellite–satellite interactions. See [§12](FLAGSHIP_GAS.md#12-b161-charging-only-through-transfer-endpoints) for the full gap argument and [prior art](NOVELTY.md#round-9--position-encodings-and-rotational-symmetry).

## Round 10

The first twelve tests target an exact toric gas. The [initial screen and follow-up](NOVELTY.md#round-10) cover every survivor. The lock and winding tests below are local. See [the full model](FLAGSHIP_GAS2.md) for joint positivity and the volume-independent estimates.

**B162 · KNOWN.** Give each spin in the symmetric Z₂ blockade model two positions. On 10,01 an ordinary hop is X. Replacing 00 or 11 by the legal basis state with identical second occupation preserves the expectation of every unpenalized term in a fixed number sector. A finite number square therefore suffices. See [NOV §23](../NOV/REPORT.md), Fell et al. 2609.39475, (6), Thm. 1 and Prop. 2. Their four-state band permits splitting.

**B163 · DEAD.** Require an exact protected degenerate minimum with all hoppings made negative by site rephasings. In each fixed vector of hopping-component numbers the graph of hard-core moves is connected. For example use a spanning tree and finalize one leaf at a time by sliding the nearest particle or vacancy to it. Perron–Frobenius gives simplicity. Distinct number vectors imply distinct expectation of at least one site density. Finite diagonal repulsion cannot change the graph.

**B164 · DEAD.** Make the exact kagome dimer liquid with bare hopping and exact support on perfect matchings. On two distinct edges a hop leaves an unmatched endpoint. Compression of all hops vanishes, so any minimum supported there is accompanied by each separate configuration in its support by the variational principle. This argument even allows complex hopping.

**B165 · DEAD.** Store A191 directly in one position register per site with no leakage. The two exchange axes at one end of one edge anticommute, whereas commuting density operators on an invariant subspace still commute. This targets the given endpoint implementation.

**B166 · ALIVE.** Separate the two Pauli readings by changing basis on a link. Four positions suffice. The signed 2 by 2 hopping block with rows (1,1),(1,−1) has square 2I. After the normalized Hadamard on one branch it is scalar. The two branchwise diagonal signs now read logical Z and X on disjoint parts of the path. This is a switch, not simultaneous invariant Pauli readings.

**B167 · ALIVE.** Store two successive clock times as the sum and difference of two positions. Projection on the second physical position is half the unnormalized difference square in time. Multiplying that occupation by either data sign's indicator enforces identity or sign propagation by repulsion alone. The two-position test also works for any classical condition on a neighbor.

**B168 · DEAD.** Apply X and Z from independently advancing rings at a shared link. The four-step commutator on one square of histories is −I. Free link-basis changes would allow that square even with the two disjoint readings of B166.

**B169 · DEAD.** Enforce mutual exclusion by penalizing a double occupation of the two outgoing times in B167. Its projector has matrix element 1/4 between the first-first and second-second physical rails of the two clocks. Pair densities cannot implement it directly.

**B170 · ALIVE.** Give each end of a lock its own two-rail crossing. Suspend the other crossing while either endpoint of this crossing is occupied. Connect each time to an ordinary readable state by unconditional hopping. For two locks the three allowed macroscopic states 00,10,01 connect via 00. The forbidden state 11 cannot leave and reaches a visible penalty by the wires. This uses no infinite blockade.

**B171 · KNOWN.** Reduce the cell by using the alternating XZXZ plaquette. Neighboring checks have two anticommutations, diagonal neighbors share the same Pauli. A staggered Hadamard makes the two checkerboard colors all X and all Z on even tori. This is Wen's plaquette model, Phys. Rev. Lett. 90, 016803 (2003).

**B172 · ALIVE.** Acquire the four side locks successively, then execute all four steps on a ring at the end of that path. Any occupied prefix can be retracted in reverse order regardless of neighboring prefixes once their crossing times have moved to readable positions. One circuit at an otherwise empty neighborhood tests exactly XZXZ. No ordering of infinitely many locks is involved.

**B173 · ALIVE.** Share idle-to-active interlocks with the ring wires. Consecutive Hadamard ports can be joined directly by a signed 2 by 2 all-unit hopping block of rank one. It connects just one end of each pair, with strength two. At a three-way junction joining a singleton to three ends with unit physical hops, use diagonal 3 on the singleton and 2 on the ends. The Schur complement is 3−3×2/2=0. The null amplitudes are √2 and 1. This gives a small coupling alphabet. The detailed design and all-sector test follow below.

**B174 · ALIVE.** Use one four-position switch and one 21-position clock per translate of the Wen checks. Make all diagonal shaping by density pairs with the switch's total occupation. On the smallest interacting pair, the two invisible crossing positions are bypassed through the preceding wires. The comparison determinant is 3/200 at retained speed 3/10. [Every term](results/r10/gas2.json), [independent reader](results/r10/read.log), [gap](results/r10/bounds.log), [category](results/r10/category.log) and [proof](FLAGSHIP_GAS2.md). The reader caught a missing positive shift at the light end of the idle path in the draft. Only gas2.json includes the correction. The precheck file is invalid.

**B175 · DEAD.** Take the natural permutation representation of S₃ and start a face test with a coordinate vector. The nonidentity transposition on the other two letters leaves it fixed. This would allow nonflat connections.

**B176 · ALIVE.** Send (1,−1,0) through the same four permutations. Its six images are distinct and the minimum squared displacement by a nonidentity element is two. The grouped gas in [§10](FLAGSHIP_GAS2.md#10-b176--an-exact-s₃-gas) tests this orbit by row and column sums. Two rings test the star generators. Target D(S₃), L1.

**B177 · ALIVE.** Test direct resolved gauge implementations against the cell budget. On a single S₃ link, two noncommuting left translations have at most two independent simultaneous eigenvectors. Together with a full classical readout they require at least 16 positions even with overlapping sets of readable rows. The [incidence count](FLAGSHIP_GAS2.md#13-b177--a-conditional-size-bound) gives at least 48 positions per cell under the extra clock hypotheses.

**B178 · ALIVE.** Remove the only attractive pair coefficient from B174. Branch the idle path. Eliminating the incoming end leaves the affine E₆ adjacency problem with null marks 3,2,1 from center to leaves. [§14](FLAGSHIP_GAS2.md#14-b178--repulsion-only) gives 28 sites, 410 pairs and gap at least J/8469 in the same L0 phase. [Table](results/r10/gas_repulsive.json) and [exact checks](results/r10/rep_read.log).

## Round 11 · Small atomic arrays

The 22 December redirect resets the round at B179. [Cancelled entries](results/phys/cancelled_cards.txt) are historical only. Neither the 30-site nor the 38/58-site gas passes the physical filter.

### Physical screen and small tests

All counts are for physical atoms, including the magnetic period. Each guess below first fixes the site type and allowed couplings. The conventional spin matrices, oscillator ladder elements and straight-bond phases are fixed by their physical representations. An ideal radial shell means a single distance interval with one strength. No claim is made that a bare van der Waals tail vanishes exactly. Zero-field perturbative tests use formal coefficients of the specified Hamiltonian. The small tests are in [phys_cards.py](scripts/phys_cards.py) and [cards.log](results/phys/cards.log). See [Round 11 prior art](NOVELTY.md#round-11) and [the two detailed proofs](FLAGSHIP_PHYS.md).

**B179 · DEAD.** One two-level Rydberg atom per cell in a rectangular array with widely separated rows. Try horizontal nearest blockade, second-neighbor repulsion, drive and detuning with rational ratios, to obtain a Fibonacci chain as the starting point for two dimensions. In a length-six projected row, match the diagonal vacuum projector sum on every allowed word to a constant, occupation and distance-two count. The pair coefficient is φ and the flip is φ⁻³ᐟ². Hence the squared ratio must be 5φ+3. No source for that tuning here. The matched chain itself is known from Lesanovsky–Katsura (5).

**B180 · DEAD.** One two-level atom per rectangular cell. Put the rows a distance 3/2 in horizontal units apart. Nearest blockade, vertical density, drive and detuning give four couplings. Test whether the vertical contact preserves the individual τ loop charges so the joining of rows could be treated as a Fibonacci interaction. On a four-label row let 1 mean τ and 0 mean vacuum. The loop from 1111 to 0111 has two diagonal factors, one scalar factor and one off-diagonal F element, giving φ⁻⁵ᐟ². Pin a single excitation immediately above the changed label. Its contact has this nonzero commutator with the row loop. Independent preservation fails even in the projected space.

**B181 · DEAD.** A qubit per honeycomb edge midpoint, three per cell. Try a radial pair penalty and detuning for a trivalent Fibonacci branching rule. On a star the uniform average over 000,011,101,110 has exactly the pair marginals of the uniform average over all eight words. Equal minimal energies of the former force the latter all to be minimal. This excludes an isolated classical star test, including nonuniform pair tables.

**B182 · DEAD.** Put one qutrit and one qubit at opposite small equal height offsets above and below each honeycomb edge midpoint. Six tweezer atoms per cell encode rotation and reflection for S₃. Try radial state-dependent blockade between nearby atoms to enforce a direct flat star, then mix with a uniform field. All 36 flat triples project uniformly to any two links, as do the 216 unrestricted triples. The same averaging obstruction applies to every pair of physical atoms. This grants arbitrary pair tables in the negative test. Auxiliary site labels or global nonlocal encodings are outside it.

**B183 · KNOWN.** Six two-level atoms on kagome link midpoints per cell, detuning, uniform radial blockade through the incident links and Rabi drive. Try a four-step RK resonance to start a non-Abelian dimer liquid. In primitive triangular coordinates the kagome vertices are integer pairs except odd–odd, with nearest links. In doubled coordinates the incident midpoints have squared distances 1,3,4. There are no four-cycles. Perfect matchings differ by alternating even cycles, hence at least six flips. The sixth-order ruby resonance is already in Verresen–Lukin–Vishwanath §II.

**B184 · DEAD.** Same six atoms, replace the Rabi term by hard-core nearest-neighbor exchange to halve the order. The shortest-distance graph consists entirely of independent triangles. Each triangle number commutes with the Hamiltonian, even with a Peierls phase. The two alternating bare hexagon coverings place their three particles in disjoint sets of such triangles. This proposed resonance is absent to all orders. Other transitions are outside this test.

**B185 · KNOWN.** Honeycomb tweezers, two two-level atoms, repulsion through the third shell, detuning and Rabi field. Try an elementary-triangle trimer liquid at order four. [Connected search](results/phys/trade.log) and [independent reader](results/phys/read.log) exclude all changes of fewer than eight trimers. Six-trimer patches leave an orphan vertex. [A periodic witness](results/phys/trades.json) saturates eight. Pure Rabi needs sixteen flips, attainable by emptying and refilling. Mao–Zhang–Kim [2211.11622](results/phys/2211.11622.txt) already identify the eight-particle move in moiré language.

**B186 · ALIVE as a sharp obstruction.** Same two sites, detuning and radial blockade, nearest hard-core hopping, optionally a uniform flux. Test the order at which the trimer space can first mix. Each occupied link of the hopping graph transfers one corner within a fixed color. A closed polygon of such transfers must lose two source triangles to cancellations. At least two colors occur. [The proof](FLAGSHIP_PHYS.md#trimer) gives twelve hops, the exact diagonal fourth-order pair energies and a saturating [sum of histories](results/phys/dynamics.log). This is a lower bound on local mixing, with no proposed high-order gadget.

**B187 · DEAD.** One cold-atom spin 3/2 per square site, two sites per magnetic cell, nearest XY exchange in uniform π flux and uniform self-energy. Try a degenerate one-excitation band for a Read–Rezayi kernel. The squared traceless Bloch matrix is 8t² at (0,0) and 4t² at (0,π/2). A constant energy shift cannot flatten the lower band.

**B188 · DEAD.** Add the entire diagonal shell with amplitude j in the same field, still two sites per magnetic cell. The straight-link phase makes its contribution proportional to sin(kₓ)sin(kᵧ). It vanishes at both B187 tests for every j. This concerns exact flatness, without excluding an interacting phase for dispersive hopping.

**B189 · KNOWN.** A four-level occupation site 0 through 3 in a cold-atom array with the uniform-flux Gaussian hopping of B191, two sites per magnetic cell. With oscillator lowering √n the onsite piece is linear in occupation. Fourfold coincidences of the sampled Read–Rezayi state vanish. This is the constrained hopping of Shen–Ji–Wang (C35)–(C38). Engineering exact oscillator weights and a hard cutoff is an additional platform issue. No priority is claimed.

**B190 · DEAD.** Use ordinary spin-3/2 XY exchange on the B191 array but subtract the self-energy, leaving only intersite hopping and at most a linear field. At two excitations the removed term has eigenvalues 6 and 4 on a split pair and a double occupation. A filtered square of one dark orbital contains both. Its double-occupation part alone is not dark, since lowering it at each site gives different orthogonal single excitations. The dark kernel is lost.

**B191 · ALIVE.** Keep the self-energy of the same dispersive exchange. Two spin-3/2 atoms per magnetic cell, one Landau projector with half a flux quantum per primitive cell. A diagonal on-site map intertwines the lowerings. [Exact solution](FLAGSHIP_PHYS.md#chiral), [symbolic checks](results/phys/solve.log) and [12-site independent spin calculation](results/phys/independent.log). Four zeros at the stated filling, total absolute twist Chern number six. No infinite-volume gap proof. SU(2)₃ is a target.

**B192 · ALIVE as a sharp bound for B191.** Which number r of independent collective lowering operators can isolate four states at N=3d/2 with d dark orbitals? For the same array, [the rank proof](FLAGSHIP_PHYS.md#threshold) works from r=3 for even d≥8. At r=2 there are at least N+1 zeros even for arbitrary coefficients. The rank-three example with r=3, d=12 has a five-site magnetic cell. The physical half-flux array uses r=d. [Exact interpolation test](results/phys/solve.log).

## Round 12 · Spin exchange and contact tests

**B186 is DEAD as a physical route** by the redirect. Its Round 11 lower bound stands. The following guesses all target the bosonic level-three RR space. [Model, proofs and conventions](FLAGSHIP_PHYS2.md) · [literature](NOVELTY.md#round-12).

**Physical screen before the tests.** Each card uses one four-level spin-3/2 cold atom per triangular or rectangular site. A single chiral cavity Landau manifold and vector Raman transition give XY exchange including the return to the same atom. The latter is the easy-axis anisotropy plus a field. Magnetic cell size is the denominator of the specified flux, two by default. A disk has an edge cut or a mode cutoff as specified, with the same underlying array. The two thin limits are diagnostics of this one-scale family on narrow periodic samples. Shell variants use at most three exchange strengths and one self-energy, with the field constant in the chosen sector. The Gaussian law is one physical projector with infinite range. Treating every link amplitude as independently programmed fails the filter. No dynamical photons, auxiliary many-body contact term or register enters the spin Hilbert space.

**B193 · DEAD.** Increase the mediator flux at fixed number of sites to produce RR holes. At M=12 raising b from 6 to 8 decreases d to 4. At N=9 the moving-degree bound excludes any zero. The dark flux has the opposite slope.

**B194 · DEAD.** Half flux. Try unrestricted RR counting by taking more unit cells at fixed N. At d=6, N=4 there are only 12 independent values for a degree-24 fourfold test. There are 114 zeros against 102 cyclic words. [Sampling](FLAGSHIP_PHYS2.md#sample).

**B195 · ALIVE.** Same spins. Insert a fixed number of dark flux quanta by growing the half-flux torus at fixed N. At N=9, d=7 the first excess quantum is at the boundary of the simple degree argument. At N=12, d=9 it is strictly inside. [The counting and sampling theorems](FLAGSHIP_PHYS2.md#cycle) give all twists for any fixed excess at sufficiently large N.

**B196 · DEAD.** Raise the bright fraction to 3/4, four atoms per magnetic cell. Try sampling all contacts at Nyquist equality. At N=4, d=3 one extra section occurs for L⁴=O(P), realized at special twists. This is a failure of an all-twist claim.

**B197 · ALIVE.** Bright fraction 4/5, five atoms per cell. At d=3 there are 15 samples for degree 12. The strict inequality works at every flux and twist, including the disk polynomial analogue. [Proof](FLAGSHIP_PHYS2.md#sample).

**B198 · DEAD.** Cut the plane exchange to a finite disk of whole sites. Even two distinct atoms have Gram determinant strictly positive. The Landau coherent states at any finite set of distinct points are independent. Only the vacuum survives.

**B199 · ALIVE.** Half-flux disk with a finite consecutive angular momentum manifold. For M=12, b=6 one obtains six polynomial orbitals by barycentric interpolation. Full filling with the disk shift forces continuum clustering. [Disk and exceptions](FLAGSHIP_PHYS2.md#disk).

**B200 · DEAD.** Try exact flatness after cutting triangular exchange to three shells and keeping the self-energy. A unique furthest directed hop contributes the square of its coefficient at twice its displacement in the two-band determinant. The smallest third-shell test uses displacement (4,0). [Range](FLAGSHIP_PHYS2.md#range).

**B201 · ALIVE.** Same three shells. Ask instead for control of the four-state band by a row-sum estimate. The first omitted distance squared in lattice units is seven. A uniform in twist, extensive min–max bound survives. [Range](FLAGSHIP_PHYS2.md#range).

**B202 · DEAD.** In a one-row rectangular thin torus, center a bright orbital on every other site. The strict limit pins those spins to the bottom, leaving d free sites. Already at d=6 the coefficient of weight nine in (1+x+x²+x³)⁶ exceeds four. There is a gap above a much larger kernel.

**B203 · DEAD.** In the two-row limit try four zeros on the shortest four-column even ring at the symmetric midpoint twist. [Exact spin equations](results/phys2/edge.log) give ten. Six and eight columns give four. The short ring cannot serve as a general proof.

**B204 · ALIVE.** Same two-row limit with a displaced guiding center. Test whether a directional imbalance yields four isolated states at N=3d/2. Five columns give [seven local obstructions](results/phys2/cycle.log). The [uniform gap proof](FLAGSHIP_PHYS2.md#gap) uses them and an invertible circuit only as a mathematical change of basis. It is an exact quasi-one-dimensional limit in rescaled units.

## Round 13 · Molecular and Rydberg electric dipoles

[Screen before deepening](NOVELTY.md#round-13) · [derivations and exact replay](FLAGSHIP_PHYS3.md). Round 12 is closed.

**B205 · DEAD on P.** Reuse the direct molecular Kitaev scheme for chiral vortices. [Gorshkov–Hazzard–Rey, Fig. 2](results/phys3/1301.5636.txt) uses 25 bare levels.

**Physical screen for B206 onward.** The common platform is a pinned closed-shell rotor in an optical tweezer, with spectator nuclear spin, one scalar and a vector of three rotational states. One resonant dipolar exchange J, no independently set bond weights. The square and triangular arrays have one site per cell and honeycomb has two. A staggered local choice, if needed, is indicated individually. Full tails and the mathematical nearest-neighbor tests use the same angular law. On-site terms use a polarization-selective level shift or a resonant field and a shift. Use J for the displayed field scale except for the 2J dimer shift in B222. Projections are algebraic tests of direct exchange. No large-gap limit is counted as a finite-coupling realization. The Rydberg tests use a common lower state and two upper states or a pair of fine-structure doublets. The target of the flux tests is a route beyond a single Ising sector. The alternative tests classify accessible interactions even when no phase follows.

**B206 · DEAD.** Honeycomb ququart, seek a Clifford bond for multiple Majorana flavors. A single resonant pair has connected rank six. Every operator on either leg has matrix rank at most two, incompatible with even one four-dimensional involution in that support. See §2 and [A237](../A/FLAGSHIP_PHYS.md).

**B207 · DEAD.** Keep the counter-rotating dipole product to obtain three Clifford axes. On one bond its three real legs still annihilate two independent states per axis. The three-component count is insufficient. See §2.

**B208 · KNOWN.** Project to the circular in-plane doublet above a common lower state for spin-orbit hopping and a possible chiral liquid. One transfer has a double azimuthal winding. [Peter (3)](results/phys3/1410.5667.txt), [Syzranov (3)–(5)](results/phys3/1406.0570.txt) and [Weber (1)](results/phys3/1803.05293.txt) already use this mechanism.

**B209 · DEAD.** Replace the two-flavor hopping by non-Abelian parallel transport in the exact rotational plane. A single link has singular values 2 and 1. A change of frame cannot make them equal. See §§2,5.

**B210 · DEAD.** Try SU(4) permutation exchange on the triangular quartet as a route to a chiral magnet. One centered swap has rank 15 versus six for direct exchange. See §2.

**B211 · DEAD.** A hexagonal flux integral in the full honeycomb ququart. On each outgoing link the external operators are independent and the inner legs generate the full matrix algebra. Commutation makes a hexagon operator scalar. See §2.

**B212 · DEAD.** Try to rescue compass axes with a site-dependent, exactly invariant qubit or qutrit. A pair of opposite transfers forces a common reducing space. Two nonparallel, nonorthogonal planar directions already fix the normal line and the plane. See §2.

**B213 · DEAD.** Uniform microwave doublet on the square. The transverse block of each compressed bond is scalar on two axes. A nonzero rank-one bond must point along the same distinguished axis on both ends. See §3.

**B214 · ALIVE as a bound.** Try arbitrary nonuniform dressed doublets on the two-site honeycomb for three orthogonal compass axes. On each edge one end must use its distinguished axis. Three edges per cell need at least three such assignments. The relative squared loss averages at least 1/6, with equality for a buckled two-site example. See §3.

**B215 · ALIVE as a construction.** Square rotor array, two distinct dressed doublets and four sites including microwave signs. Use the two directions to make one bond longitudinal on A and one longitudinal on B. Both projected couplings have magnitude √3 J/8 and opposite neighbors cancel the fields. See §4.

**B216 · DEAD.** Keep the square construction and try exact compass line conservation with its tail. The two first diagonal directions activate transverse exchange. See §§2,4.

**B217 · ALIVE as an exact hopping result.** On one triangular rotor per cell, lift one elliptic polarization and retain two flavors above the vacuum. Ask for unitary parallel transport even on longer bonds. Testing the three nearest axes fixes the missing line up to phase, rotation and handedness. The two elementary rhombi generate a dense subgroup of SU(2). These are background link matrices of the compression. See §5.

**B218 · ALIVE as a finite-field band theorem.** Same geometry, J and one positive shift Δ. Retain the **entire ququart**. One excitation gives a cubic with a strict direct gap even at Δ=J. The full inverse-cube tail is certified by [polynomial multiplication](results/phys3/tail.log) and [independent convolution](results/phys3/fourier.log). Test the polarization boundary by complex conjugation. See §§6–8.

**B219 · DEAD.** Infer a global spectral gap between the two lower bands of B218 at Δ=J. The exact values of the unperturbed tensor at Γ and a zone corner force overlap even after the shift. See §8.

**B220 · DEAD.** On the triangular qutrit or quartet with the full tail, infer a local conserved gauge flux from the background connection. The tensor couplings to exterior sites separate the interior commutators. A triangle-supported conserved operator must be scalar, and the same proof works for any finite support. The noncommuting path matrices of B217 are hopping amplitudes. See §2 for the precise statement.

**B221 · DEAD.** Replace the rotor by Rydberg S and P angular momentum doublets. Try two independent static flux flavors using the two excitation quadratures. A single allowed J=1/2 to J'=1/2 pair supplies six independent legs generating all four-state operators, which fails the same flux test. See §2.

**B222 · DEAD as a pure-compass route.** Two vertically registered honeycombs, four rotors per cell, exchange J at the vertical spacing and a polarization shift 2J. Try for three Ising axes at K=2 from a protected local orbital doublet. A pair of dimers gives full-rank rotated XXZ, with a fixed sign and bounded anisotropy. The connected coefficient falls as inverse tenth power. [Exact four-site test](results/phys3/dimer.log), §9.

## Round 14 · Local gauge laws from native conservation

The [prior screen](NOVELTY.md#round-14) precedes the [derivations](FLAGSHIP_PHYS4.md). The target for every gauge route is an interacting double, with the narrower alternatives stated individually. The verdict on a theorem concerns only its stated scope.

**B223 · DEAD on P.** A bare S₃ group-element link needs six atomic levels.

**B224 · DEAD on P.** [Büchler et al.](../NOV/refs/2511.04414.txt), Fig. 1, need 36 two-level sites at one trivalent vertex for S₃.

**P for B225–231.** Use two-level Rydberg tweezers. A laser gives one resonant or detuned flip. A van der Waals shift gives a density shell, a facilitation condition or the ideal hard blockade. Resonant exchange gives XY hopping in the exchange tests, with perpendicular polarization in the planar tail test. Use a common energy for independent nonzero coefficients. Hard blockade and conditional flips refer to the ideal constrained models. No perturbative hierarchy is used to claim that the lab implements them exactly.

**B225 · KNOWN.** One atom per chain cell, nearest blockade and a drive. One adjacent pair excludes 11, giving the matter-eliminated U(1) correspondence of [Surace et al.](results/phys4/1902.09551.txt), §III.

**B226 · DEAD.** Seek an independent diagonal Z₃ star on a square-lattice PXP array, one site per cell. A single excitation always has a legal deletion. The entire graph of independent sets connects to the vacuum, so every diagonal integral is constant there. See §1.

**B227 · DEAD.** Try to recover an additive modular charge via exactly-one-neighbor facilitation on the same square. With a single excited neighbor the central flip has nonzero amplitude and changes that weight alone. The statement leaves nonlinear fragmentation open. See §1.

**B228 · DEAD.** Put a spin on each square edge midpoint, two sites per cell. Activate all shortest XY pairs for a Z₃ divergence. At one corner a single hop connects two links with distinct remote endpoints. It changes both remote charges, even with a hard exclusion tested in the one-particle sector. See §1.

**B229 · ALIVE as a classification.** Try all finite sets of scalar XY shells, with or without a density blockade, for a modular charge. A single transfer forces equal weights. A disconnected four-site hopping cluster in §3 attains a nontrivial compact law, whereas a connected infinite component never does. See §1 for the translation bound, the compact product case and the stronger density-tail result.

**B230 · ALIVE as a sharp bound.** Try local non-Abelian permutations using compact patches on a connected periodic array. Equality of all sufficiently distant graph distances excludes a second copy of a site type from the same orbit. A six-atom cell with complete blockade-shell neighborhoods attains six. See §2 for the geometry and the additional hypotheses of the link count.

**B231 · DEAD.** Try to keep the cluster laws for planar resonant exchange with its true scalar inverse-cube tail, even by using a nonlinear compact operator. A finite support has linearly independent exterior profiles. Every internal spin must commute with the operator. See §1.

**P for B232–236.** Use the four sites per cell of §3. For B232 and B235 use three internal states in an atomic t–J array, nearest two-color XY hopping and spin exchange, plus two density shells. At the displayed point the scales are t = U, W = J = 4U. For B233, B234 and B236 use spinful alkaline-earth fermions with at most two modes per well, nearest hopping, two radial density shells and an onsite Hubbard cost. The charge/representation tests apply at finite strength. Small t is used for symbolic coefficients only. Details of each origin, truncation and coupling are in §§3–6.

**B232 · ALIVE.** Try an exact non-Abelian Gauss law with enforced singlets. A regular tetrahedron makes six equal color hops. The link partners are exactly the complete second shell. Replacing one bad vertex with a two-particle delocalized singlet proves an all-volume sector gap even for t = U. See §§3–4.

**B233 · ALIVE at the link level.** Try D(S₃) with two spinful fermions shared by a pair of wells. The occupation sectors have dimensions 1,4,1. Twisting one end by the determinant gives exactly the regular left/right action. Four levels per end saturate the necessary representation bound. See §6.

**B234 · ALIVE as an obstruction.** Try to select the S₃ flat space by deforming the link model with arbitrary parity-even symmetric pairs. Two sites can change the rotation weight by at most four and only by an even multiple of three. The extra U(1) excludes the bare flat projector and its exact ground space. See §7.

**B235 · ALIVE as a ring calculation.** Try a deconfined discrete magnetic term at one particle per link of B232. Singlet motion on one square gives a nonzero fourth-order resonance with no flippability potential. It is a two-in two-out ice move, insufficient to cycle a Z₃ link. See §5.

**B236 · DEAD for the proposed D(S₃) limit.** At two fermions per link of B233 the order-two operator first selects one fermion per end and local spin singlets. The nonzero link ring exits that space. Including folded returns gives a scalar through order four in the selected space. See §6.

**B237 · ALIVE for the sector gap.** Keep the qutrit platform, change the center spacing and replace the two density coefficients with a single inverse-sixth-power potential. Every exterior partner is included, with hopping and spin exchange confined to the first shell. The replacement estimate still gives 3U/8. The two-face mixed energy difference is strictly negative, so this changes ice dynamics. See §4 and [exact tail bounds](results/phys4/tail.log).

**P for B238–240.** Put a spin-1 or spin-3/2 multiplet at each of the four sites of §3. In the atomic array of §8 the only interactions are nearest XY, two Ising shells and a single-ion anisotropy. The couplings in energy units U are 1, 4, 1 and 5/2 with the raising/lowering convention of §8.

**B238 · DEAD as a Z₃ rotor.** Try equal sharing of two units on each link with spin one. The three allowed occupations are a regular electric register. Already a single vertex at order two prefers four middle weights. It selects a product on the whole lattice. [Exact return table](results/phys4/spin.log).

**B239 · DEAD as a Z₄ rotor.** Share three units using spin 3/2. The same local test eliminates both outer weights. A square has a nonzero fourth-order flip of magnitude 5120 t⁴/U³ on the middle pair, leaving ice. [Exact return table](results/phys4/spin.log).

**B240 · ALIVE as a sharp obstruction.** Allow arbitrary integer lifts of a regular electric charge on the same square. The most weight that an ideal flat star can put in one lifted sector is 19/27 for Z₃ or 11/16 for Z₄. The product-of-chains argument in §§7–8 extends to every N. The bound excludes a perturbatively small local dressing of the specified flat code by an exact charge-preserving Hamiltonian.

## Round 15 · Atomic flux terms

**P screen before tests.** [Geometry and interaction table](FLAGSHIP_PHYS5.md#array) · [comparison before deepening](NOVELTY.md#round-15). The physical guesses use square centers, four atoms or wells at the ports, three magnetic levels or four color/Fock levels. The candidate sign qubits of B242 add two atoms, one per link. B241 permits up to two extra fermionic wells. In the fermion example use the four-coupling [B233 extended Hubbard array](FLAGSHIP_PHYS4.md#fermions), four atoms per center on average. The other examples use opposite-end density matching and a two-body compass or permutation exchange, at most one more exchange strength for a chord. Cold nuclear colors give the permutation by exchange. The spin-one proposals require color-selective optical shifts in the indicated frames. A common-strength physical test is \(3t=U/2\) for the corner and matching shifts. The small-\(t\) coefficients and phase theorem must be distinguished from finite-strength operator identities. Only a very small, size-independent anisotropic interval is certified for the phase. No moderate-ratio claim.

**B241 · ALIVE as a bound.** Try two more wells of a spinful alkaline-earth superlattice to supply the missing \(S_3\) branch of B233. On one star the one-particle rotation logarithm is conserved by every intertwining hop. Even composite regular ends have weights \(0,\pm a_i\) twice each. The maximum ideal-double weight is \(19/27\), excluding a locally small dressing of a whole band. [Hypotheses and proof](FLAGSHIP_PHYS5.md#s3), [weight test](results/phys5/s3.log).

**B242 · DEAD.** Try a dynamical sign qubit per link controlling a magnetic qutrit pair by blockade shifts for \(S_3\). On the binary subalphabet the two possible parities have identical pair marginals. Pair densities cannot select the needed relation. [Three-site test](results/phys5/s3.log).

**B243 · DEAD.** Replace the fermions with four-level nuclear colors \(1,\epsilon,V\), a matching shift and \(SU(4)\) corner permutation. Hope to keep a flat \(S_3\) manifold until the ring. On one all-doublet star the SWAP sum has an off-diagonal entry 2 between invariants already at first order. [Matrix](results/phys5/s3.log).

**B244 · ALIVE as a bound.** Try any symmetric pair repair of the four-level split-link model. Four stars, all links in \(V\), give a flatness matrix element \(1/3\). A singly visited star must preserve the irrep tuple and then factors out of the analytic effective Hamiltonian. The transition needs at least eight visits, even without fermion parity. [Proof](FLAGSHIP_PHYS5.md#s3) and [direct Haar sum](scripts/p15_s3.py).

**B245 · DEAD.** Use three nuclear colors with \(SU(3)\) exchange around each center and a magnetic density matching for a cyclic double. One transposition leaves each population fixed as an integer. The single-star lift test of [B240](FLAGSHIP_PHYS4.md#cyclic) applies.

**B246 · DEAD for selecting the Gauss sector.** Replace transposition by cyclic color transfer, with one common Fourier density basis. One matched link shift commutes with the entire Hamiltonian and changes the two adjacent charges. The flux term is pure but distinct charge sectors are exactly degenerate. [§4](FLAGSHIP_PHYS5.md#rigidity).

**B247 · KNOWN.** Try three distinct Weyl axes at a spin-one port to retain a loop symmetry. The cyclic commutator test is precisely [Barkeshli–Jiang–Thomale–Qi](../NOV/refs/1405.1780.txt), supplement Fig. 8 and (6)–(14), including this square–octagon graph. No priority for this model.

**B248 · DEAD.** Retain diameters from the complete vertex of B235, with a directed \(2\to0\) chord of the same color law. One triangle has energies \(6,-3,-3\) at order three. Its three-port coefficient spoils the direct fourth-order check. [Exact polynomial](results/phys5/axes.log).

**B249 · DEAD.** Try alternating same-axis bonds instead of unlike axes on a bond. The fourth-order vertex ring gives \(-4\) and \(2\) on two neutral words. [Single-star entries](results/phys5/axes.log).

**B250 · ALIVE as a rigidity theorem.** Tune opposite quadratic Zeeman phases \(\pm\theta\) for a cyclic double. Two tiling neutral words have complete fourth-order diagonal difference \(\frac{80}{3}(c-1)(2c+1)\) per center, \(c=\cos(2\theta)\). Only \(-1/2\) also selects charge. [§4](FLAGSHIP_PHYS5.md#rigidity) and [crossing calculation](scripts/p15_axes.py).

**B251 · DEAD for the neutral target.** Offset all bright-color matches by one to change the loop sign. Multiplying each oriented corner by \(\omega\) gives star energies \(8,-16,8\) in order \(1,\omega,\bar\omega\). A background-charge problem remains possible. [Test](results/phys5/axes.log).

**B252 · ALIVE, R1 L0 for the ideal anisotropic spin model.** Use opposite magnetic matching and conjugate phase plates on four spin-one tweezers. The fourth-order vertex and face penalties are \(24t^4/U^3\) and \(60t^4/U^3\). All lower terms are scalar. [Full calculation](FLAGSHIP_PHYS5.md#loops), [independent bright-state contraction](results/phys5/independent.log), [window](FLAGSHIP_PHYS5.md#window), [braided data](results/phys5/category.log).

**B253 · ALIVE as a boundary test.** Invert the matching sign on every horizontal link. At odd horizontal period a flat negative holonomy leaves one state on the torus. Both sets of checks become independent. [Rank proof](FLAGSHIP_PHYS5.md#endpoint), [negative handle and removable signs](results/phys5/seams.log).

**B254 · ALIVE as a defect test of B252.** Invert the magnetic comparison just along a dual path. A signed square with odd holonomy has no ring. With \(h>0\) macroscopically separated ends the torus band has dimension \(3^h\). These are dimension-three extrinsic charge-conjugation defects. The signs are externally selected. [All signed clusters](results/phys5/independent.log), [disk and global tests](scripts/p15_seams.py).

**B255 · ALIVE as a sharper native bound.** Use the actual \(U(2)\) of a spin-blind two-fermion link. Choosing local highest weights in a whole spectral band improves the single-star bound to \(86/216=43/108\). [Character calculation](results/phys5/s3.log), [scope](FLAGSHIP_PHYS5.md#s3).


## Round 16 · A blockade for trivalent nets

**P screen before tests.** [Prior work](NOVELTY.md#round-16) · [array and controls](FLAGSHIP_PHYS6.md#array) · [first exact tests](results/phys6/screen.log). Use two-level tweezers on the three honeycomb edge midpoints per cell and zero, one or two vertex atoms. The field is a Rabi laser, shifts are repulsive, XY is Förster exchange, XX is the transverse component of a driven dipolar interaction. The comparisons use at most four strengths, with the probe strength set to U at the comparable-scale point. A hard exclusion is the allowed graph idealization. No long sequence of virtual gates is proposed. Orders above four below are exclusion tests on the same small physical Hamiltonians. The targets throughout are Fibonacci net kinematics or the doubled Fibonacci vacuum. ALIVE on a bound does not label a phase.

**B256 · DEAD.** Glue nearest-blockaded Fibonacci paths into a kagome edge array. The five vertex words use all four states of every pair of ports. Even swapping the occupied and empty convention cannot make a hard pair exclusion. [Star](FLAGSHIP_PHYS6.md#star).

**B257 · DEAD.** Try finite repulsions on the three edge types, even extending the pair range. Fix every edge outside one star to τ. The alternating difference on that cube vanishes for a quadratic, whereas every illegal singleton must cost energy. [Star](FLAGSHIP_PHYS6.md#star).

**B258 · DEAD.** Add one auxiliary on the A sublattice with radial shifts. At one B star the three adjoining centers minimize independently and supply only unary functions. The B257 test survives. [Star](FLAGSHIP_PHYS6.md#star).

**B259 · ALIVE for the vertex rule.** Put an atom on both sublattices with a shift to its incident edges and a weaker pair shift between those edges. The four local minima over the atom at k = 0,1,2,3 are 0,1,0,0 in units U. The five-site cell attains the lower bound in the vertex architecture. [Classification](FLAGSHIP_PHYS6.md#star).

**B260 · DEAD for the exact classical manifold.** Replace the two shells by a bare repulsive inverse-sixth-power interaction. Delete two distant links independently in the fully occupied net. The mixed difference equals the positive edge pair tail. [Tail](FLAGSHIP_PHYS6.md#array).

**B261 · ALIVE for the constrained dynamics, DEAD for direct plaquette generation.** Drive all five atoms of B259. A surrounded edge flips at first order. The exact components at that order are matching spaces. [Orders](FLAGSHIP_PHYS6.md#orders).

**B262 · ALIVE for a coherent vertex.** Hard-block the radial pair and resonantly drive the center at 3U. The empty vertex binds its positive superposition and a nonempty vertex fixes the center. The two states of an isolated ring are still six edge flips apart. [Orders](FLAGSHIP_PHYS6.md#orders).

**B263 · ALIVE for a sharp order bound.** Use radial XY instead of the drive in B259. The two alternating matchings of a twelve-site ring exhaust the shortest vacuum-to-loop transfers. Six is attained, with competing terms earlier. [Orders](FLAGSHIP_PHYS6.md#orders).

**B264 · DEAD as a direct Fibonacci plaquette.** Add nearest edge XX to B262. Three pair operations suffice on the vacuum face. A two-edge insertion at an empty vertex between active neighbors already acts at first order with modulus g/√2. [Orders](FLAGSHIP_PHYS6.md#orders).

**B265 · DEAD.** Use hopping between neighboring edge midpoints in B262, even with Peierls phases. The two states on the vacuum face have distinct conserved edge populations. [Orders](FLAGSHIP_PHYS6.md#orders).

**B266 · DEAD.** Try staggered occupation labels on the three orientation types to balance B265. Even granting the diagonal constraint, switching the six labels changes population by twice an odd integer. [Orders](FLAGSHIP_PHYS6.md#orders).

**B267 · ALIVE as a sharp matrix-element bound.** Try detunings and laser phases in B259 for the direct Levin–Wen term. Three single-hole configurations on one face give signs −,+,+ for loop insertion. [Plaquette](FLAGSHIP_PHYS6.md#face).

**B268 · ALIVE as a no-go for the whole net space.** Try arbitrary blockade/Rabi/density parents and ancillas for an RK point with occupation readout. Empty, one winding and two parallel windings give three distinct lines in two dimensions. [Theorem](FLAGSHIP_PHYS6.md#theorem).

**B269 · ALIVE as a disk obstruction.** Try to repair signs on a disk with local phase conventions on the same array. Separated, differently paired fusion trees have negative cross ratio. [Disk](FLAGSHIP_PHYS6.md#disk).

<a id="round-17"></a>

## Round 17 · Atomic non-invertible symmetry

[P and conventions](FLAGSHIP_PHYS7.md) · [comparisons](NOVELTY.md#round-17) · [replay](scripts/p17.sh). B270–274 use the exact B259 lift on five binary atoms, testing a *compression*, with at most one new probe at a time. The combined exclusion is a theorem about a linear space containing the probes. B275–278 use one or two binary atoms per cell. B279–287 use two- or four-level atoms, occupation shifts and on-site drives. B288–291 use two binary atoms or one three-level atom. No claim of a new anyon phase.

**B270 · DEAD.** Split the B259 manifold with a detuning commuting with all elementary loop insertions. Every hexagon can be filled with nonzero amplitude. Sweeping all faces connects any word to full, so even an arbitrary diagonal is scalar. [175 words](results/phys7/nets.log).

**B271 · DEAD.** Add a Rabi drive preserving the Fibonacci insertions. Remove one star from the full net. The loop on the face opposite its missing leg enables the previously impossible raising transition. [27 isolated entries](results/phys7/nets.log).

**B272 · DEAD.** Try to supply a counterterm with center Rabi or radial XY. Changing the center requires at least two edge changes. No such matrix element survives projection. [Physical flip and hop enumeration](scripts/p17_nets.py).

**B273 · DEAD.** Try Peierls phases on neighboring midpoint exchange. Choose the face opposite the receiving edge at its free end. The donor lies off the rim and changes in just one order of operations. [Ordered pairs](results/phys7/nets.log).

**B274 · ALIVE as an obstruction.** Allow even distant exchange to cancel a drive in the commutator. Either end of the receiving edge can supply the empty star. Their opposite faces have disjoint rims. Each ordered hopping coefficient is forced to vanish separately, then each drive. [Proof and scope](FLAGSHIP_PHYS7.md#nets).

**B275 · KNOWN.** Periodic blockade row, Rabi, detuning and distance-two shift. One and two holes give independent commutator rows. The remaining ray is [Lesanovsky–Katsura Eq. (5)](../NOV/refs/1204.0903.txt) up to an overall signed scale. [Lengths 5–8](results/phys7/nets.log).

**B276 · DEAD.** Join golden rows with a vertical density shift. A hole under an occupied spectator changes its energy along a nonzero row-line entry. This also kills any entangling diagonal preserving each row line. [Row test](FLAGSHIP_PHYS7.md#rows).

**B277 · DEAD for the unchanged line.** Replace the vertical shift with a hard cross blockade. The same output is forbidden. Even the compressed line loses its quadratic fusion law by a positive diagonal discrepancy. [Row test](FLAGSHIP_PHYS7.md#rows).

**B278 · KNOWN.** Replace each rung by a blockaded pair. The nearest-rung exclusion, bright Rabi and distance-two imbalance coupling at the integrable point give the three-color orbifold line with square 1 + F + S. [Eck–Fendley (3.19), (5.11), (5.13)](results/phys7/2302.14081.txt). Its four-rung image already mixes two patterns. Repetition alone supplies no coupled 2D mechanism.

**B279 · DEAD.** On binary honeycomb vertices and midpoints try matching an Ising vertex drive to gauge-link Rabi and XY. In the flat even sector the required vertex flip changes the three incident link differences. A sum of single flips and pair hops has zero such entry. [Swap comparison](FLAGSHIP_PHYS7.md#packing).

**B280 · KNOWN ingredients.** Place an Ising copy on midpoints and a parity ququart at each vertex. Two on-site signs determine the third. This is the local duality of [Verresen–Vishwanath (25)](../NOV/refs/2205.15302.txt) combined with the [Choi et al. swap](results/phys7/2405.13105.txt). The copies are still independent. [Packing](FLAGSHIP_PHYS7.md#packing).

**B281 · DEAD.** Couple an incident midpoint occupation and a port occupation in B280. The connected product anticommutes with the global flip and a loop through that port. It leaks out of the image of the swap. [Cross terms](FLAGSHIP_PHYS7.md#packing).

**B282 · ALIVE as an obstruction.** Seek *any* two-site bridge preserving that swap. The surviving invariant cross Pauli products would have to swap into distinct four-site products, even on the neutral sector. [Pauli support proof](FLAGSHIP_PHYS7.md#packing).

**B283 · ALIVE.** Split one edge, add a leaf and store the leaf transverse sign with its neighbor. Its partner is now a single physical port. A blockade couples the two arrays while allowing the global non-invertible swap. [Six atoms and all shifts](FLAGSHIP_PHYS7.md#array).

**B284 · DEAD.** Lift the usual equal-sign paired state. Double leaf occupation occurs and a single matched field adds instead of cancelling. [State test](FLAGSHIP_PHYS7.md#state).

**B285 · ALIVE.** Use opposite signs and a sublattice character instead. Each matched field and each matched drive annihilate the state separately as a pair. [Exact eigenstate](FLAGSHIP_PHYS7.md#state).

**B286 · ALIVE.** Test whether order measured by spin endpoints can separate from order measured by an open gauge string. A positive basis fixes the finite-volume ground sector, and the swap equates both correlators at every separation. [Ground-state test](FLAGSHIP_PHYS7.md#ground).

**B287 · ALIVE as a lower bound.** Try five atoms with one gauge bit per graph bond, clustering at most two such bits per atom and exposing a one-atom star for the blockade. A periodic two-dimensional graph needs at least one more bond than vertex per cell. Counting incidences requires at least five spins and six gauge bits, hence six atoms. [Scope](FLAGSHIP_PHYS7.md#packing) and [integer counts](results/phys7/packing.log).

**B288 · ALIVE for a rigid subsystem symmetry.** Couple the two-atom blockade rungs in both directions by exclusion. A two-sign transfer matrix represents the cosine of a lifted row charge. The nonlinear MPO family survives vertical exclusion and unequal same-rail and opposite-rail shifts. [Algebra](FLAGSHIP_PHYS7.md#dark) and [complete 6×3 torus](results/phys7/rows.log).

**B289 · DEAD.** Add equal nearest-neighbor rail hops to transport the dark state while preserving that family. On six rungs moving one minus changes the lifted sum from absolute value two to zero while preserving ordinary rail parity. [Witness](results/phys7/rows.log).

**B290 · ALIVE for an exact gapped ground space.** Use positive rung XY and a repulsive horizontal second-neighbor shell. The maximal row charges select proper three-colorings of the vertical cycle. A two-by-two positive form gives a uniform gap of at least one third of the drive matrix element at an explicit point. [Proof](FLAGSHIP_PHYS7.md#gap).

**B291 · ALIVE as a one-atom realization of B288–290.** Replace the rung by two excited states of a single three-level atom. A phase-controlled internal transition gives precisely the rung XY matrix and the same three local states. This removes the assumption of isolated exchange on a close pair. [Dictionary and limitations](FLAGSHIP_PHYS7.md#dark).

<a id="round-18"></a>

## Round 18 · The parity gap and the cost of winding

**Physical screen before the tests.** All seventeen guesses concern the *same* [six-atom B283 array](FLAGSHIP_PHYS8.md#model). Five four-level atoms, one two-level, Raman fields, level-selective diagonal two-atom shifts and one repulsion or hard exclusion. At most three amplitudes \(h,J,V\), e.g. \(h=J,V=3J\) or \(h=8J,V=h\). Matching pairs is essential. Each sign seam below is a comparison of spectra of that model. Projectors, cluster generators, ungauged copies and interpolation terms are proof devices only. No new multi-spin interaction is proposed. The targets are a spectral obstruction and, if the winding states separate, an Abelian topological phase. [Prior art and limitations](NOVELTY.md#round-18).

**B292 · DEAD.** Guess exact torus degeneracy at matching. Already a single periodic cell has the connected positive graph of [B286](FLAGSHIP_PHYS7.md#ground). This persists for both blockades at every size.

**B293 · KNOWN.** Test whether an abstract swap forces an anomaly. The unique cluster vacuum in [CSSZ §4.1](results/phys7/2405.13105.txt) disproves it. Even the same hard space permits a symmetric short-range-entangled vector by freezing the two leaf bits. [Symmetry check](FLAGSHIP_PHYS8.md#scope).

**B294 · DEAD.** Seek a momentum shift as in chain KW. Translating the two incidence deltas leaves them fixed. The square has no translation factor and the positive line has momentum zero. [Algebra](FLAGSHIP_PHYS8.md#scope).

**B295 · KNOWN.** Resolve one cycle into its two characters. A single gauge flip acquires the sign of its bond in the signed fiber. This is the usual Ising frustration dictionary of [Verresen–Vishwanath](../NOV/refs/2205.15302.txt). [All columns](results/phys8/torus.log).

**B296 · ALIVE.** Test a translated matter seam as a probe of the physical winding spectrum. In the two-even-word basis the lift of the normalized swap carries the comparison ground vector to a definite physical loop sector. The hard leaf graph still gives the needed ground parities. [Identity](FLAGSHIP_PHYS8.md#sectors).

**B297 · DEAD.** Demand conservation of the original D on the one-sided seam. A single flipped bond is unmatched on the all-zero column. The sector map remains useful between different blocks. [Test](FLAGSHIP_PHYS8.md#sectors).

**B298 · DEAD.** Use an ordinary pair of ferromagnets in two simultaneous order bases. The mixed field gives a negative double flip in the imaginary-time generator already on one soft leaf pair. [Sign](FLAGSHIP_PHYS8.md#slab).

**B299 · ALIVE.** Hold an edge history fixed and delete two spatial bridges from an obstructing cycle. Any signed inconsistency yields distant connected endpoints after deletion. [Proof](FLAGSHIP_PHYS8.md#slab) and [all 32,768 test sets](results/phys8/bridge.log).

**B300 · ALIVE.** Use a finite interval between ground-state caps. Free endpoint sums cost at most the Hilbert dimension in the exponential estimate. Optimizing the interval needs only an odd-sector inverse energy. [Estimate](FLAGSHIP_PHYS8.md#slab).

**B301 · ALIVE.** Test the longest period against the parity gap. Two cuts at half-period and the filtered commutator imply a first gap \(O(\log M/M)\) and three exponential bounds if the parity gap stays open on bounded-aspect tori. [Theorem](FLAGSHIP_PHYS8.md#constraint).

**B302 · ALIVE.** Test one negative hexagon of the contracted graph. A lifted ten-move word returns with a minus sign. A maximum-ratio estimate prices its frustration uniformly in volume and blockade. [Proof](FLAGSHIP_PHYS8.md#flux).

**B303 · ALIVE.** Test a high-field point without truncating the induced flux. Exact conjugation on a binary bond and on a fused leaf pair with one binary neighbor gives a fixed point and a gap for either projection at \(h=8J\). [Proof](FLAGSHIP_PHYS8.md#field) and [polynomial certificates](results/phys8/bound.log).

**B304 · ALIVE.** Test the four-state band against transport to an ordinary toric code. First raise an auxiliary face penalty using B302, then lower J using B303. [Uniform path](FLAGSHIP_PHYS8.md#phase) and [braided check](results/phys8/category.log). The four energies need not coincide at finite volume.

**B305 · ALIVE.** Keep one path of \(4M\) core spins. The conditional ferromagnet bounds the odd gap by an open-chain singular value, giving \(O(1/M)\) at equality and an exponential below it in \(h/J\). [Chain proof](FLAGSHIP_PHYS8.md#order).

**B306 · ALIVE.** Test the endpoints of any simple open path. A tridiagonal cofactor bounds the core correlation below independently of distance for \(J>h\). Periodic limits have parity order and equal string order. [Proof](FLAGSHIP_PHYS8.md#order).

**B307 · ALIVE.** Suppose the entire sector with trivial cycle charges stays gapped above its vacuum. Two real orthogonal vectors and their rotations cannot all have almost the same absolute value. This isolates the four states and controls all fixed local probes, without a small parameter. [Conditional theorem](FLAGSHIP_PHYS8.md#code).

**B308 · ALIVE.** Count source paths and whole winding cycles in the time-sliced ferromagnet of the same six sites. Two five-component inequalities sharpen the high-field width estimate sufficiently to certify every square of side at least 14 for \(h\ge8J\). The odd gap is at least \(2(h-3J)\) whenever \(h>3J\). [Expansion and proof](FLAGSHIP_PHYS8.md#walk) · [exact graph and vector checks](results/phys8/walk.log).

<a id="round-19"></a>

## Round 19 · What is at the ends of the swap seam?

**Physical screen first.** Throughout use the [B283 cell](FLAGSHIP_PHYS7.md#array) at matched positive \(h=8J\), with \(V=h\) or hard exclusion. Six neutral atoms of at most four levels. In a designated defect cell one extra level bit on G and a reassignment of P and M suffice. Only Raman fields, level shifts, pair dressing and the original blockade are used. Edge deletions cost no coupling. Localized changes at a defect or the edge of a sample leave the primitive bulk unchanged. Every test of a Wilson line, surface, auxiliary Ising graph or code projector below is a test of this array. None is an extra microscopic interaction. See [prior art](NOVELTY.md#round-19) and the [term table](FLAGSHIP_PHYS9.md#seam).

**B309 · DEAD.** Guess a reversible electric–magnetic swap. On the smallest torus logical algebra D kills three of four states. [Band test](FLAGSHIP_PHYS9.md#action).

**B310 · DEAD.** Restrict exchange to surviving inputs. A single transverse magnetic loop reverses a positive electric eigenvalue, whereas the electric loop is absorbed. [Crossing test](FLAGSHIP_PHYS9.md#action).

**B311 · DEAD.** Use a translation dislocation to implement the missing exchange. On the primitive torus both shifts preserve the star and face types separately. [Translation test](FLAGSHIP_PHYS9.md#action).

**B312 · KNOWN.** Identify the correct surface by summing the four electric loops. Its matrix on anyon labels is the factorized electric condensate of Roumpedakis–Seifnashri–Shao. [Line action](FLAGSHIP_PHYS9.md#action).

**B313 · DEAD.** Produce the wall by reversing the signs of the gauge flips on a strip. Even the one-edge sign is undone by a local Z. [Sign test](FLAGSHIP_PHYS9.md#action).

**B314 · DEAD.** Leave both bonds on the same single gauge bit at a crossing. The two desired output syndromes are independent even on one bond. [Incidence test](FLAGSHIP_PHYS9.md#seam).

**B315 · DEAD on (P).** With the old leaf still active in its original P slot, adding the crossed bit there would need eight levels.

**B316 · ALIVE.** Retire one leaf pair at the cut and split the crossed bond between P and G. Test the exchange of the two endpoint incidences and the regional intertwiner. [Construction](FLAGSHIP_PHYS9.md#seam).

**B317 · DEAD.** Count all holonomies of a gauged two-sheeted cover. Already one slit on a torus gives four cover bits but only two independent physical flat bits. [Relative cycles](FLAGSHIP_PHYS9.md#count).

**B318 · ALIVE.** Resolve the slit into side and tip tests. One tip face closes on the second lap. A negative character has a bounded-length frustrated orbit. [Cost](FLAGSHIP_PHYS9.md#gap).

**B319 · DEAD.** Demand exact finite degeneracy of the fully coupled bare slit array. Two slits admit a closed walk with one matter and one gauge return. [Strict splitting](FLAGSHIP_PHYS9.md#bare).

**B320 · ALIVE.** Isolate a narrow matter collar per slit. On two slits its parity dressed by half-edge signs anticommutes with a relative electric string. [Exact degeneracy and gap](FLAGSHIP_PHYS9.md#collar).

**B321 · ALIVE.** Keep all matter returns. A complex bond scale and a parity test of Taylor coefficients control the bare splitting. [Estimate](FLAGSHIP_PHYS9.md#bare).

**B322 · ALIVE.** Test the endpoint interpretation by deforming to a code with missing stars along disjoint trees. [Gapped path and local support](FLAGSHIP_PHYS9.md#code).

**B323 · KNOWN.** Shrink one slit or join two. The two fusion bases on four tips are related by a binary Fourier transform. The same-slit channels are vacuum and electric charge, as in Zhao–Chen. [Junctions](FLAGSHIP_PHYS9.md#fusion).

**B324 · ALIVE.** Restore the original two-atom matter comparison at the first and last cut of each slit. The short return now takes twelve moves, with degree still at most three. [Tip option](FLAGSHIP_PHYS9.md#seam) and [orbits](results/phys9/geometry.log).

**B325 · ALIVE.** Can one replace the orbit ratio bound by the exact cost on an isolated ring? A doubled Ising inequality handles every possible exterior insertion before taking the trace limit. [Comparison and closed lower bound](FLAGSHIP_PHYS9.md#ring).

**B326 · ALIVE.** Count negative loops directly in the two-word time expansion. Deleting a cycle only relaxes the repulsive penalty. This gives explicit small size certificates for the bare slit band. [Width and sizes](FLAGSHIP_PHYS9.md#walk).

<a id="round-20"></a>

## Round 20 · Electric slit motion and Clifford control

**P before testing.** Use [the B324 disk](FLAGSHIP_PHYS9.md#seam) at \(h=V=8J\), six \(^{173}\mathrm{Yb}\) atoms per translation cell, at most four levels each. Defect controls use fields, pins and level comparisons. The only new bond table needed even for the logical gates is a two-atom partition comparison between M and Q. Two Q labels occupy one atom. At any instant the two fixed amplitudes and at most two changing amplitudes suffice. The graph, code and projectors in the tests are descriptions of states or measurements. There is no physical plaquette interaction. [Term budget](FLAGSHIP_PHYS10.md#array) · [literature](NOVELTY.md#round-20).

**B327 · DEAD.** Identify neighboring electric strings on four tips with Majorana bilinears. Their X words commute even at a shared end. The requisite minus sign is absent. [String test](FLAGSHIP_PHYS10.md#transport).

**B328 · DEAD.** Exchange just one end of each of two disjoint intact arcs and close the Hamiltonian. The matching \((12)(34)\) would become \((13)(24)\) under \((23)\). [Matching test](FLAGSHIP_PHYS10.md#transport).

**B329 · KNOWN.** Try to use positivity alone. Products of ground projectors give a nonnegative orthogonal matrix in the positive basis. This still permits permutations on three slits. [Smith–Golan–Ringel and scope](NOVELTY.md#round-20).

**B330 · ALIVE.** In one local step keep a port on each slit and a representative of each relative path. The positive vacuum coefficient fixes the phase of each character line. Test across a port change by switching the representatives at the common Hamiltonian. [Transport theorem](FLAGSHIP_PHYS10.md#transport).

**B331 · KNOWN.** Exchange entire electric boundaries. On three slits the swap with the reference component gives a binary shear. Escobar-Velásquez–Galindo–Wang §4.3.2 give the abstract action. [Comparison](NOVELTY.md#round-20).

**B332 · DEAD.** Just turn off one unconstrained interior gauge drive. An X cycle through it anticommutes with its newly conserved Z, giving an extra copy. [One-edge test](FLAGSHIP_PHYS10.md#switch).

**B333 · DEAD on P.** Keeping both old P bits while adding the new half edge there needs eight levels on P.

**B334 · ALIVE.** Mix the two sign blocks of one core toggle with a pin. A variance bound on their ground vectors and a two-dimensional min–max estimate suffice at \(8J\). [Proof](FLAGSHIP_PHYS10.md#switch).

**B335 · ALIVE.** Cap every cut. A pair of adjacent cuts in either lattice direction admits a ten-move return. Lift one face and test one elbow. [Rank and length argument](FLAGSHIP_PHYS10.md#bends).

**B336 · ALIVE.** Replace one ordinary bond via a cell with neither carrier active. A two-face perimeter has length at most 18 after lifting. Pins pay for every discarded sector. [Physical sequence](FLAGSHIP_PHYS10.md#cell).

**B337 · ALIVE.** Exchange the unmarked ends of one slit by a half-turn. Two quarter-turns of the arms give a closed path with a uniform gap and identity geometric transport. [Schedule](FLAGSHIP_PHYS10.md#turn).

**B338 · ALIVE.** Apply the switch to move whole slits past each other in two dimensions. The commutator moves one of the three nonzero even words on three slits. This tests the microscopic realization of B331. [Paths](FLAGSHIP_PHYS10.md#turn).

**B339 · DEAD.** Add a bare matter comparison between two collars and demand an exactly degenerate qubit. A ten-move frustrated ring charges the odd relative sign. [Contact](FLAGSHIP_PHYS10.md#contact).

**B340 · ALIVE.** Reduce one slit to a single half edge. No local test needs its last drive, and the isolated matter vacuum leaves the slit charge on G. [Charge exposure](FLAGSHIP_PHYS10.md#charge).

**B341 · ALIVE.** Dress the contact comparison on Q with the sign of one idle M bit. At zero pin the contact ring locks that bit to the relative electric word without splitting the ground energy. [Electric exposure](FLAGSHIP_PHYS10.md#contact).

**B342 · ALIVE.** Use the other bit of the same atom. Opposite octants of its field sphere have opposite geometric phases. [Exact parallel transport](FLAGSHIP_PHYS10.md#phase).

**B343 · ALIVE.** Test the analogous on-site measurement sequence on an arbitrary input. Each record gives an input-independent norm and a known Pauli correction. [Kraus matrices](FLAGSHIP_PHYS10.md#project).

**B344 · KNOWN.** Alternate same-slit and interslit rotations. On four tips the gates fail to commute projectively and obey the braid relation. The general Pauli representation is the usual Ising one. Its physical compilation here is controlled. [Algebra and limits](FLAGSHIP_PHYS10.md#braid).

**B345 · ALIVE.** Sweep a vertical slit across an initially empty and isolated matter region. Reverse comparison partitions across its interface during transport. The endpoint gauge transformations restrict to identity and \(\mathcal Z_1\), respectively. [Sign protocol](FLAGSHIP_PHYS10.md#signed).

**B346 · ALIVE.** Hold the moving right tip at a contact while the other tip rounds a corner. Lock the relative sign onto M and use the octant control between two different shapes. The exchange gives \(\exp(-i\pi\mathcal X_{12}/4)\). [Loaded motion](FLAGSHIP_PHYS10.md#loaded).

**B347 · ALIVE.** Compare the two programmed half-turns on four tips. Their group commutator is a nonscalar Pauli times phase. The same paths without the controls give identity. This disproves an assignment by tip trajectories for the enlarged family. [Exchange comparison](FLAGSHIP_PHYS10.md#result).

<a id="round-21"></a>

## Round 21 · Two atoms and a dihedral bulk

**Physical screen before each test.** Except where a guess already fails on P, use an ideal dual-species Rb/Cs Rydberg array. B349 uses two split links per square translation cell, on-site shifts and pair exchanges. B350–352 test ordinary drives or the conditional ones below. For B353 onward there is one four-level data atom and at most one two-, three- or four-level marker per primitive translation. A detuning, a species-selective pair shift and one type of blockade-conditioned Rabi transition suffice. Each such transition resolves two data atoms in specified dressed levels. All use modulus \(t\). The kinetic exclusion acts on other markers. [Term and geometry budget](FLAGSHIP_PHYS11.md#atoms) · [prior art](NOVELTY.md#round-21). These are engineered conditional drives. No claim for an isotropic pair Hamiltonian with a bare laser.

**B348 · DEAD on P.** A single regular \(S_3\) link on one atom needs six levels.

**B349 · DEAD.** Try to generate the usual \(S_3\) vertex average by two pair exchanges on split links. On the square with all edges globally directed east or north take every value \((1,0)\) in \(\mathbb Z_3\rtimes\mathbb Z_2\), a flat connection. The reflection \((0,1)\) changes both labels on each outgoing edge and the binary label on each incoming one. Distance six exceeds four. [Support test](FLAGSHIP_PHYS11.md#screen).

**B350 · KNOWN.** Real nonpositive elementary hopping on a diagonal classical manifold gives nonpositive second-order off-diagonals. Insert one positive excitation cost. This excludes the desired varying sign in the specified occupation basis. [Scope](FLAGSHIP_PHYS11.md#screen) · [precedents](NOVELTY.md#round-21).

**B351 · DEAD on P.** Transplanting the literal four-island parities in D262 to four simultaneous atomic transitions requires a non-native four-atom product.

**B352 · DEAD.** Even after discarding the pin, the two control pairs and six radial flips in that packing use seven essential atoms. Two moves touching at most three each cannot produce the full signed operation by their product. [Direct reconstruction](results/phys11/geometry.log). This test excludes reading extra atoms in a denominator.

**B353 · DEAD.** Contract the horizontal diagonals and give both star arms unit signs. The three resulting incidence complexes are disjoint square toric codes. Flat holonomies give \(4^3\) lines. [Comparison](FLAGSHIP_PHYS11.md#lattice).

**B354 · ALIVE.** Put the omitted sign on two local level pairs. The commutator of adjacent stars along \(x\) is one rhombus flux. The other directions commute. All 64 assignments on a neighboring hexagon agree with the derivative of the CCZ state. [Geometry test](scripts/p21_geometry.py) · [category proof](FLAGSHIP_PHYS11.md#category).

**B355 · DEAD.** Vary just the cost of one intermediate level with the central atom. Its reciprocal stays positive and cannot reverse the interference of two fixed arms. [Marker test](FLAGSHIP_PHYS11.md#return).

**B356 · ALIVE.** Exchange the costs \(U,2U\) of a virtual doublet according to one level of the central atom. For star arms \(P\pm Q\) the negative return in units of \(t^2/U\) is \(3I+A\). [Exact columns](results/phys11/returns.json).

**B357 · DEAD.** Also couple the two flux arms to the plus level with zero relative phase. On the all-zero data column an unwanted half star has coefficient \(-4t^2/U\). [Path sum](results/phys11/cell.log).

**B358 · ALIVE.** Use a separate fourth level on the same marker. The unwanted return vanishes and the diagonal channel contributes \(-2t^2(I+B)/U\). [Local calculation](FLAGSHIP_PHYS11.md#return). B361 supplies the isolation.

**B359 · DEAD.** Drop kinetic exclusion and try to remove all virtual signs per occupied marker independently. \(P_0\) changes the neighboring detuning selector \(C_x\) when \(p_x=1\). [Overlaps](results/phys11/geometry.log). The perturbative return alone survives.

**B360 · DEAD.** Exclude just the six closest markers. \(R_0\) and \(Q_{x+y}\) anticommute. Two simultaneous excursions can have different signs in different orders. [Pair list](results/phys11/geometry.log).

**B361 · ALIVE.** Place the rhombus with its missing diagonal indexed by \(v+b\) at marker \(v\). All arms now use the six adjacent data atoms. Exclusion through the second shell suffices. Only ten of the twelve directions conflict, selected exactly by a mild stretch. [Metric](FLAGSHIP_PHYS11.md#atoms) · [finite-ratio bound](FLAGSHIP_PHYS11.md#gap).

**B362 · DEAD.** Compress B358 into two excited levels with arbitrary **real** arm amplitudes and positive marker costs. At fixed central sign the two flux vectors must be orthogonal to the two star vectors. Reversing the star requires the latter to span a plane. [Rank proof](FLAGSHIP_PHYS11.md#rank).

**B363 · ALIVE.** Couple the flux arms to both levels with phase \(i\). The four mixed terms vanish because all four arms at one center commute. The qutrit gives \(6I+A+3B\) in the negative return. [Second model](FLAGSHIP_PHYS11.md#return) · [common proof](FLAGSHIP_PHYS11.md#gap).


**B364 · ALIVE as an obstruction.** Try any two-body perturbation on this data space with product-vacuum markers and a reduced inverse diagonal in the data. A second-order virtual path changes at most two data atoms. Even a general non-frustration-free Hamiltonian with that property cannot have the target ground space. Dephasing one state gives the same energy on its whole orbit. The sharp threshold is two changing data atoms **per virtual step**, attained by B358 and B363. [Proof and scope](FLAGSHIP_PHYS11.md#screen) · [prior art](NOVELTY.md#round-21).

**B365 · ALIVE.** Use different strengths on the west/east pair and the oblique pairs. On each common eigenline the low and high squares differ by \(4\lambda\kappa\) for the star. Flux loses the same squared amplitude on a bad face. [Directional test](FLAGSHIP_PHYS11.md#anisotropy).

**B366 · ALIVE.** Add the full repulsive Cs–Cs van der Waals potential with coefficient \(J\) to the stretched array, \(V=U,\ h=t\). The two-copy graph acquires soft edges between time intervals. The integrated outside row sum is bounded by \(6U\) even at \(J=(15/8)^6U\). At \(J=U\) only two strengths are needed. [Tail theorem](FLAGSHIP_PHYS11.md#tail) · [exact coefficients](results/phys11/tail.log). The hard kinetic rule remains.

<a id="round-22"></a>

## Round 22 · A non-nilpotent double in a small array

[Before development and follow-up](NOVELTY.md#round-22) · [physical Hamiltonian](FLAGSHIP_PHYS12.md#array) · [independent check](scripts/p22_independent.py)

Physical filter first. From B369 through B379 use subsets of the same six sites per medial translation unless rejected explicitly. A three-level Rb clock, a four-level sign atom, one singlet–triplet atom and three four-level Cs markers are in an addressed tweezer array. Pair detunings or blockade forbid selected bare levels. Raman-assisted anisotropic exchange and double flips supply the strong transfer \(J\) and sources \(t\), with light shifts \(J,3J\). The trials modify the indicated arms only, retaining at most those three strengths. No generated plaquette is a microscopic ring. B380–382 are component trials on the old B363 drives, with their separate physical screen below.

**B367 · DEAD on P.** Storing a trit and an independent reflection on one four-level atom would require six distinct states.

**B368 · DEAD.** Use a trit and a bit on two atoms per oriented square link and try to select flat squares by level densities before adding exchange. Every pair of links on the flat square occurs 6 times out of 216 and is uniform, just as without the constraint. The means of arbitrary pair terms on physical atoms therefore agree for flat and unrestricted diagonal mixtures. If every flat word minimizes the diagonal cost so does every word. [Pair enumeration](results/phys12/independent.log). This revisits B182 for the square.

**B369 · DEAD.** Replace orientation reversal by a scalar multiplying a fixed resonant trit shift. On \(|0\rangle\) the required outgoing states are orthogonal. A relative phase cannot implement \(srs=r^{-1}\). [Restricted statement](FLAGSHIP_PHYS12.md#curvature).

**B370 · KNOWN as a target.** Try to obtain \(S_3\) by coupling the orbital trit to binary edge signs. [Lu, Wang and Vishwanath](../NOV/refs/2608.05294.txt) already give the signed qutrit Wen plaquette, trit inversion and binary gauge transformations in Fig. 2 and (S48). The checks are comparison operators only.

**B371 · DEAD.** Remove the orientation choices from the exchange and retain the binary charge. At a southwest corner the trit inversion reverses just the first of four powers. A line with untransported exponents \(1,-1,0,0\) initially sums to zero and afterward to \(-2\) modulo three. Its zero test is no longer gauge invariant.

**B372 · ALIVE.** Read only the bottom, left and right sides \(a,b,c\). Two vertically adjacent clock words commute up to \(\omega^{abd-c}\) with \(d\) the omitted edge. Any defect forces a cost \(3-\sqrt3\) in the sum of the two squared deviations. [Proof](FLAGSHIP_PHYS12.md#curvature) · [128 sign assignments](results/phys12/independent.log).

**B373 · DEAD.** Couple both incoming sign flips to the same spin-one field axis. With opposite incoming eigenvalues the triplet splitting vanishes and both signs of the outgoing product give the same return \(2/3\). [Triplet](FLAGSHIP_PHYS12.md#returns).

**B374 · ALIVE.** Use perpendicular axes and drive the two endpoint polarizations a quarter cycle apart. The triplet costs \(1,3,5\) in exchange units give return \(6/5\) or \(2/3\) according to the four-factor electric check. [Sixteen lines](results/phys12/cell.log).

**B375 · DEAD.** Replace the two pair sources by single excitations at \(A_a\) and \(B_c\) with C empty. In (4) the two ports now sit at the outer empty-C rows. All internal squares have trivial transport and the cross term reads just \(Z_0^a Z_2^{-c}\). There is no factor on either of the other two trits.

**B376 · ALIVE.** Excite A with C or B with C. The inverse of the two coupled resonant pairs has transmission \(49/7344\). It multiplies exactly \(W+W^\dagger\), including the reversed branches. [512 bare occupation and sign combinations](scripts/p22_cell.py) · [648 complex responses](results/phys12/independent.log).

**B377 · DEAD for the simple reduction.** Permit neighboring squares to resonate simultaneously. At the shared southeast corner of one and southwest of the other the single active factors are \(X,Z^{\pm1}\), with commutator phase \(\omega^{\mp1}\). The two simultaneous internal transports cannot be removed by the proposed independent local changes of basis.

**B378 · ALIVE.** Block side neighbors and the four incident vertex centers. The scalar gas has gap at least \(J/40\). A weighted energy comparison around one or two occupied graphs gives exactly eight lowest states with \(\Delta>t^2/(512J)\) through \(t=J/5\). [Full proof](FLAGSHIP_PHYS12.md#gap) · [ordinary double](FLAGSHIP_PHYS12.md#category).

**B379 · ALIVE.** Add nearest vertex–vertex exclusions. The same inter-center disk suffices in both layers. Closed vertex neighborhoods now have four square and five vertex centers. The two continuation ratios remain below \(9/10\), and both conductances divided by \(t^2/J\) exceed \(1/320\). [Rational inequalities](results/phys12/bounds.log).

**Bare-arm screen.** In [§7](FLAGSHIP_PHYS12.md#satellites) the new terms use two satellite atoms per parity arm with three levels each. A bare Rabi source of magnitude \(t\) sets phases by level address. Pair shifts \(2U\) add on top of detuning \(U\). Single-excitation dipole transfer of strength \(U/8\) reaches either central line. These are four strengths at \(t=U/20\). At most six atoms including both original sites are needed. The conditional insertion theorem concerns the previously specified B363 Hamiltonian and makes no new P claim for its old mixed-basis \(P,Q\) terms.

**B380 · DEAD.** Try independent parallel optical paths, each detuned by just one spectator. Their additive transfer \(f(z)+g(w)\) has zero coefficient against \(zw\) on the four assignments. A parity line needs both shifts on the same virtual response or another nonseparable mechanism.

**B381 · ALIVE as a physical drive.** Use four addressed transitions per parity, each seeing two additive bare shifts. The signed reciprocal costs yield \(1-2/3+1/5=8/15\). With transfer \(U/8\) this gives \(h=t/15\) at zero energy and a symmetric-state inverse correction bounded relatively by \(7/73\). [Schur calculation](results/phys12/satellite.log).

**B382 · ALIVE as an insertion bound.** Keep all levels of both arms. Separate density couplings require the two extra blocking directions. At twelve neighbors the full B363 comparison gives \(\Delta>U/51200\) at \(t=U/20\) with the real star drives still assumed. [Proof](FLAGSHIP_PHYS12.md#satellites) · [direct test before sorting](results/phys12/columns.log).


<a id="round-23"></a>

## Round 23 · What one radial law can do

**Physical screen first.** [Prior art](NOVELTY.md#round-23) · [Hamiltonians, platform and counting](FLAGSHIP_PHYS13.md#physical) · [Independent checks](results/phys13/independent.log). All trials are static tweezer arrays. A detuning comes from a light shift, a bare line from an optical or microwave field, density from one untruncated \(C_6/r^6\) law and transfer from a dipolar transition. B392–395 also test the alternative scalar \(C_3/r^3\) density. There is no applied spectator projector. For \(M\) cells let \(D_s=s(sM-1)/2\) be the number of unordered pairs per cell for \(s\) participating atoms. A full cross-species channel between two one-atom sublattices has \(M\) pairs per cell. These counts diverge in the infinite array. One transition includes its adjoint. Unless explicitly stated a single energy \(U\) sets detunings and density in nearest-distance units, with \(t\) for lines and \(J\) for transfer. All microscopic terms have support at most two. The broader mathematical tests grant extra controls only to strengthen an obstruction. ALIVE below labels a proved bound, with no positive phase inferred.

**B383 · DEAD.** Try to read the \(S_3\) bottom-edge sign with a scalar blockade on a three-level A and a quartet S. Two atoms, \(D_2\) density pairs, one detuning and two bare lines. On the two sign rows and columns the required singleton exclusions are incomparable. Exactly 14 of 16 threshold tables occur. [Table test](results/phys13/cell.log).

**B384 · DEAD.** Make the sign quartet dark and keep a bare \(C,T\) dipolar line to start B378 transport. Three atoms including a two-level C and a trit, \(D_1\) marker pairs, one detuning and \(M\) exchanges for a resolved transition. Even one \(0\to f\) exchange connects the proposed vacuum to a distinct trit column at order zero. All three cyclic lines separately have this problem. The dark sign supplies no read. [Columns](FLAGSHIP_PHYS13.md#read).

**B385 · DEAD.** Use bright reference levels to admit \(C=f\) only with A occupied and \(C=+\) only with B occupied. Two doublets and a trit, \(D_3\) densities, three level shifts and four lines of common modulus. On the columns \(A=0,B=0\) the two implications require a checkerboard even with arbitrary distances. [Proof](FLAGSHIP_PHYS13.md#read).

**B386 · DEAD.** Try a single repulsive sensor for a B381 parity. One sensor doublet midway between adjacent data doublets, two atoms per cell, \(D_2\) densities, one detuning and one Rabi line. The isolated diagonal return is \(-1,-1/2,-1/3\) at zero, one and two unit shifts. Its monotonicity prevents a nonconstant parity even with a positive matrix shift. [Inverse test](FLAGSHIP_PHYS13.md#read).

**B387 · ALIVE as a readout obstruction.** A three-level sensor above a data doublet, \(D_2\) densities, one common excited-level shift \(2U\), one internal Rabi line \(U\), two opposite source lines \(t\), density coefficient \(U\). Try to erase every translated response by interference. A nearest translated spectator retains \(5/26\) of the target contrast. For any finite block with static radial shifts the determinant interpolation inequality rules out exact compact support. [Equation (5)](FLAGSHIP_PHYS13.md#read).

**B388 · KNOWN.** Six doublets at kagome link midpoints, six detunings, six lines, \(D_6\) densities and optionally \(D_6\) exchanges. Try to resonate the matching manifold with two moves. No kagome four-cycle exists. Even if the full potential kept all matchings degenerate, at least six occupations must change. The hard-disk hexagon return is already in [Verresen et al.](../NOV/refs/2011.12310.txt) §II A. [Cycle test](results/phys13/cell.log).

**B389 · DEAD.** A square array of doublets with one detuning, one line, \(D_1\) densities and \(D_1\) transfers. Try to repeat a horizontal vacancy transfer as a fluctuating gauge bit. For two parallel transfers three spacings apart the mixed energy is \(-39193/2985984\) in density units. Both cannot separately cost zero on one minimum. [Four energies](results/phys13/independent.log).

**B390 · DEAD.** Same one-atom array and counts. Cancel the dipole by moving both diagonals of a square into one another. The two-exchange coefficient is nonzero, but the mixed energy of two copies is negative at every integer horizontal separation above one. [Equation (1)](FLAGSHIP_PHYS13.md) · [convexity test](FLAGSHIP_PHYS13.md#coherence).

**B391 · DEAD.** Use a binary excitation in a vertical pair at every square site, two doublets, two detunings, two drives, \(D_2\) densities and \(D_2\) transfers. The cross energy reverses sign but tends to zero from above. Independent movable copies at arbitrary distances contradict a uniform classical gap. [Vertical test](FLAGSHIP_PHYS13.md#coherence).

**B392 · ALIVE as an obstruction.** Try a motif with changing signs of its multipole interaction on a multilayer array, so all simultaneously movable copies land on zeros. In the scalar family with \(s\le6\), \(D_s\) densities, \(s\) detunings, \(s\) lines and \(D_s\) transfers, one cleared polynomial per orientation bounds the separated anchors in one box by 2701 for a four-atom van der Waals move. Every ground word has only boundedly many active sites. [Polynomial argument](FLAGSHIP_PHYS13.md#polynomial) · [independent interpolation](results/phys13/independent.log).

**B393 · ALIVE as an obstruction.** In the same family try to encode a torus partner by delocalizing a few defects. Copy the whole defect pattern about a cell-periodic background. Even if the background was initially unconstrained, a nonzero defect count must grow at least as \(L^{1/4}\) for \(p=6\). [Image and pole argument](FLAGSHIP_PHYS13.md#defect) · [periodic tests](results/phys13/independent.log).

**B394 · ALIVE as a spectral obstruction.** In the B392 family test whether arbitrary exchange distances can bypass the bound. On one square the return is (1). Widely separated virtual supports cannot complete a two-step return through an excited word. The charge variance sum implies (14), excluding a gapped locally indistinguishable band of rank greater than one for resolved labels. [Band proof](FLAGSHIP_PHYS13.md#variance) · [separated first order](FLAGSHIP_PHYS13.md#sequential).

**B395 · ALIVE as an obstruction.** Drop the classical gap in the same arrays. For a row of copies of any fixed visible transition, at most two first moves permit each end label in a length-two path. The mean absolute coherence is at most \(\sqrt{2/n}\) in every state on the exact minima. [Equation (7)](FLAGSHIP_PHYS13.md#coherence) · [graphs](results/phys13/independent.log).

**B396 · ALIVE as an exchange restriction.** Try storing a bit at each charge of two quartets, with one optically active exchange line per atom. Two shifts, four bare Rabi lines, \(D_2\) densities and \(D_2\) exchanges. The two-site return is \(-|J|^2n_A n_B/(2U)\) plus local terms. Arbitrary optical phases leave the pair attractive. [Pair and general reduction](FLAGSHIP_PHYS13.md#dark) · [625 Gaussian inputs](results/phys13/independent.log).

**B397 · ALIVE as an obstruction.** In the same implementation allow arbitrary local mixing of the unresolved levels, up to six lines per quartet at a common modulus, one shift per atom and the same pair counts. Test for an invisible partner of the positive ground vector. Tridiagonalizing from the common bright vector gives a monotone first mode. Its signed squared amplitude has total height covariance at least \(1/2\). [Inequality (16)](FLAGSHIP_PHYS13.md#dark) · [transfer checks](results/phys13/return.log).

**B398 · ALIVE as a resonant obstruction.** One trit, one detuning \(12J\), one bright line \(t\), \(D_1\) repulsions and \(D_1\) transfers with coefficient \(J\). Let a virtual excitation propagate without limiting its number of exchanges. Three collinear sites have a connected gain \(514/293645\). All visited-set coefficients are nonnegative, so the same obstruction applies. An opposite source phase breaks the sign test. [Resonant inverse](FLAGSHIP_PHYS13.md#resonant).

**B399 · ALIVE as a sharp coherence bound.** Permit weight outside the exact minima. The B392 counts still apply. The one-doublet saturating example uses only \(D_1\) repulsions at zero detuning. The balanced vacuum and single excitation give \(1/\sqrt n\) on a row. For nonzero excess energy density a simultaneous downhill change on each color bounds the off-resonant correction explicitly. [Equation (8)](FLAGSHIP_PHYS13.md#coherence).


**B400 · ALIVE as a sharp resonant restriction.** On one trit per cell drive \(d\leftrightarrow r\) and transfer \(r\leftrightarrow b\). One line \(t\), one upper shift \(U=12J\), \(D_1\) pairs with \(U/r^6\) and \(D_1\) transfers \(J/r^3\). The one-\(b\) dimer actually moves at second order. The all-\(d\) state wins for \(U>a+\sqrt c\), where \(a,c\) are the maximum absolute and squared row sums of transfer. This criterion is tight for a dimer. [Mobile return (22)](FLAGSHIP_PHYS13.md#orthogonal) · [three-site matrices](results/phys13/mobile.log).

**B401 · ALIVE as a finite-drive obstruction.** Same array and counts. Try to defeat the second-order selection with simultaneous upper occupations and full tails. Reciprocal weights on each swap bound all \(b\)-sectors. The trivial ground state is unique, with full gap \(>t^2/(24U)\) up to \(t=J\), hence \(>U/3456\) there. A nearest upper pair has probability at most \(1/46656\) at that point. Giving both Rydberg levels the same positive density interaction keeps the bound. [Full-space proof](FLAGSHIP_PHYS13.md#orthogonal) · [independent check on 243 configurations](results/phys13/independent.log).


<a id="round-24"></a>

## Round 24 · Through fourth order, B402–418

P first. All cells below have at most two physical atoms. Each pair channel uses every distance. Write \(D_s=s(sL^2-1)/2\) for the number of distinct unordered pairs per primitive cell on average with \(s\) atoms per cell. A line and its adjoint count once. Cluster size is distinct from primitive cell size. [Physical Hamiltonians](FLAGSHIP_PHYS14.md#physical) · [paths](results/phys14/cluster.log) · [independent checks](results/phys14/independent.log) · [literature](NOVELTY.md#round-24).

**B402 · DEAD.** Try to change the occupation number in a sign move. Checkerboard doublets with two detunings \(3U,2U\), two equal Rabi lines \(-t\), \(D_2\) van der Waals pairs of strength \(8U\). At a right-angle corner the two minima are connected at third order with coefficient \(-40/39\) in units \(t^3/U^2\). Two copies four sites apart have strictly negative mixed energy. [Corner test](FLAGSHIP_PHYS14.md#loops).

**B403 · DEAD.** Restore equal occupation by a four-flip square, one doublet per cell, detuning and nearest density both \(U\), one drive, \(D_1\) densities. The fourth-order diagonal swap has coefficient \(-2244352/87465\). The mixed term remains negative at separation three. [Square](FLAGSHIP_PHYS14.md#loops).

**B404 · DEAD.** Shorten a six-flip loop using resonant transfer. One polar doublet on a triangular lattice, one detuning \(U\), \(D_1\) densities and \(D_1\) exchanges with the same inverse-cube law and strengths \(U,-J\). A uniform Rabi line can be included. All 36 shortest paths resonate with the same sign on the six neighbors of a site. The mixed energy of two copies at separation seven is strictly negative. [Hexagon](FLAGSHIP_PHYS14.md#loops).

**B405 · DEAD.** Repeat the B404 couplings on the square lattice and use a balanced four-transfer loop of a two-by-four rectangle. Same cell and counts. The two checkerboards are the isolated minima. All 576 paths contribute, yet the mixed energy at seven spacings is below \(-1/1000\) in density units. [Ladder](FLAGSHIP_PHYS14.md#loops).

**B406 · DEAD.** Multiply a resonant bit flip by a distant return to obtain an extensive third-order matrix element. Two doublets, one detuning \(U\), two equal drives, \(D_2\) densities at strength \(U\). The entire dimer correction is proportional to the square of the difference of inverse costs. The distance-independent contribution cancels. [Folded terms](FLAGSHIP_PHYS14.md#fold).

**B407 · DEAD.** Use simultaneous visits to turn a fourth-order remote optical return into a flip. One atom with an inert level, a driven level and an upper level, one detuning \(U\), one line, \(D_1\) positive scalar pairs. The exact connected term is diagonal and repulsive for every finite distance. [Pair](FLAGSHIP_PHYS14.md#fold).

**B408 · DEAD.** Protect a dark bit in three equally charged low levels of a quartet above which sits just one Rydberg level. One atom, one upper shift, three equal lines, \(D_1\) densities. The optical return has one strictly negative eigenvalue. The two dark states lie above it. [Rank](FLAGSHIP_PHYS14.md#bare).

**B409 · DEAD.** Couple two equally charged low levels to two distinct excited states using three equal lines, one quartet, one detuning and \(D_1\) densities. The desired incompatible read axes have Gram matrix with diagonal 2,1 and off-diagonal 1. The bit splits at order two. [Rank](FLAGSHIP_PHYS14.md#bare).

**B410 · DEAD.** Balance the optical legs and mix the upper paths. One quartet, four optical lines of equal modulus with a single minus sign, one upper microwave, one detuning and \(D_1\) densities. A real microwave gives opposite third-order shifts. Keeping the bit forces the upper block to be diagonal in the charge basis. [Third-order test](FLAGSHIP_PHYS14.md#bare).

**B411 · KNOWN.** Store a spin in two lower levels and exchange the two upper levels with a resonant dipole. One quartet, two equal drives, common shift and \(D_1\) inverse-cube exchanges. The fourth-order resolvent gives both an exchange and a diagonal shift. [Wüster et al.](results/phys13/1011.5483.txt), (11)–(14), already have this mechanism. [Recalculation](FLAGSHIP_PHYS14.md#dimer).

**B412 · DEAD.** Try to frustrate B411 with a phase difference between the two lines on one sublattice. Double the cell, four drives at fixed modulus, common shift and \(D_2\) exchanges. Around the smallest triangle the factors multiply to one. A rotation of the stored spin removes the phases on every edge. [Phase test](FLAGSHIP_PHYS14.md#dimer).

**B413 · ALIVE as an obstruction.** In B402–405 try to restore motion with arbitrary long virtual bonds or separated lower-order selections. The largest fourth-order charge change touches eight sites. The van der Waals polynomial then has evaluation rank at most 56,953 per separated class in a box. Smooth energy filters and nested commutators bound the total charge variance even after the intermediate projections. [Theorem I](FLAGSHIP_PHYS14.md#classical).

**B414 · ALIVE as an obstruction.** Generalize B408–410 to arbitrary bare Rabi entries with the same physical counts bounded by six lines per quartet. Test whether a fourth-order resonance can act on the unresolved levels left by all lower orders. On the surviving two-by-two optical block, the second and third coefficients force exact commuting local projectors. A scalar radial interaction preserves them. [Theorem I, unresolved levels](FLAGSHIP_PHYS14.md#bare).

**B415 · ALIVE as a gapless example.** Put one end of the weak exchange in the lower doublet and balance the Stark shifts by a second drive. One quartet, two lines, common shift and \(D_1\) exchange bonds. The dimer gives true third-order XY exchange. For the ferromagnetic sign the full dipolar coefficient has a planar order parameter and arbitrarily many low states. [Third order](FLAGSHIP_PHYS14.md#third) · [infrared bound](FLAGSHIP_PHYS14.md#infrared).

**B416 · ALIVE as a finite-drive exclusion.** Test the B411 Hamiltonian itself at one atom per cell with three strengths. Allow all simultaneous upper occupations. A mixed correlation of the whole spin and the optically excited spin gives planar order in the exact ground space and in the fourth-order model for \(U\ge13J\). At every fixed \(t>0\) the microscopic gap after any fixed number of bottom states tends to zero. [Theorem II](FLAGSHIP_PHYS14.md#resonant) · [certificate](results/phys14/bounds.log).

**B417 · ALIVE as an exact one-strength example.** Reverse the detuning of B411 and ask whether large occupation gives a gapped spin liquid. Keep one quartet, two equal optical lines and \(D_1\) exchanges. At \((U,t,J)=(-1,1,1)\) a one-site removal gives \(m\ge(1+1/\sqrt5)/2\). There is spontaneous planar order and an inverse-volume upper bound on the low gaps. [Full-space proof](FLAGSHIP_PHYS14.md#wide).

**B418 · ALIVE as a fourth-order obstruction.** Keep the B411 counts and bring the virtual pair closer to resonance. An all-upper trial forces \(U>2J\) if the all-lower manifold is to be the isolated unperturbed ground space. The transverse moment of the fourth-order Hamiltonian stays above \(3/100\) all the way to this necessary threshold. This excludes a gapped band for the entire intended perturbative regime of this line. [Equation (33)](FLAGSHIP_PHYS14.md#wide) · [independent margins](results/phys14/independent.log).

<a id="round-25"></a>

## Round 25 · Finite shifts and untruncated dipoles, B419–437

**Physical screen before the tests.** All guesses aim at an \(S_3\) or order-eight dihedral double. The two six-atom families are [specified here](FLAGSHIP_PHYS15.md#atoms). Dimensions are \(3,4,4,4,4,4\) in B419/431 and \(3,4,4,4,4,3\) in B421–422/432. The C370 variant B423 uses the spare fourth level. Each uses the addressed compass contacts of its source, optical detunings and finite level shifts on **every** pair in the indicated channels. No kinetic projector or ring remains. The platform is layered Rb/Cs tweezers. For smaller tests use two optical lines to two opposite marker levels, laser fields for weak local flips, resolved level shifts for the inverse-sixth-power tables and polarized dipoles for the angular terms. Permanent moments can instead be Stark-dressed molecular rotors in traps. Each pair channel on \(s\) like sites has \(s(sL^2-1)/2\) unordered pairs per cell on average, and distinct sets of \(s,t\) atoms have \(stL^2\) cross pairs per cell. All strength counts refer to the static Hamiltonian. [Tests](results/phys15/cluster.log) · [independent](results/phys15/independent.log) · [literature](NOVELTY.md#round-25).

**B419 · DEAD.** Replace all six B378 blockade rules and the intercenter exclusions by finite shifts. Strengths \(J,3J,t\). Try to keep the same free vacuum. Three orthogonal C outputs have total squared norm \(3J^2\) per square at zero weak drive. [Bare contact](FLAGSHIP_PHYS15.md#finite).

**B420 · DEAD.** One two-state data atom and one \(0,+,-\) atom per square cell. Use two lines \(t\), cost \(U\), wrong-sign shift \(V/r^6\). Try to retain a free binary field by symmetric driving. Two data atoms at equal unit distances give larger second-order gain for equal signs by \(2t^2 V^2/[U(U+V)(U+2V)]\). [Pair test](FLAGSHIP_PHYS15.md#small).

**B421 · KNOWN.** Use C366 with both C orientations connected to one relay. The two equal-distance branch costs on the single-read cluster are \(2,2+v\), the hop is 1, the weak contacts are \(t\). The inverse between branches is \(1/(4+3v)\), exactly [C369](../C/FLAGSHIP_PHYS13.md#relax). [Test](FLAGSHIP_PHYS15.md#small).

**B422 · DEAD.** Give these two drive lines any relative phase without changing the strengths. The cross term is a nonzero linear combination of \(X,X^\dagger\), independent of the identity even at the imaginary quadrature. [Phase test](FLAGSHIP_PHYS15.md#small).

**B423 · DEAD.** Keep the extra h line of [C370](../C/FLAGSHIP_PHYS13.md#relax) and soften the remaining sign reads. Costs \(3J\), local couplings \(J,J/2\), weak contacts \(t\), shifts \(J/r^6\). Even isolating the C port perfectly leaves the B420 term from the two A orientations. [A read](FLAGSHIP_PHYS15.md#small).

**B424 · DEAD.** Obtain chirality from identically polarized hopping in the plane. One \(S,P\) doublet per cell and a single circular dipole scale. The links around a right triangle are all real negative. Their product phase is \(\pi\), invariant under time reversal. [Angular test](FLAGSHIP_PHYS15.md#small).

**B425 · DEAD for the scalar reduction.** A two-doublet cell using the three published Rb/Cs \(81S\) coefficients and one common drive. The two-species table has determinant \(-7697500\) in the quoted units. An A and B change still give a positive self coefficient 4900. [Matrix test](FLAGSHIP_PHYS15.md#examples).

**B426 · DEAD.** Two interleaved doublets, same-species shifts \(J,-J\), cross shift \(J\), common field. Try a simultaneous flip with vanishing self coefficient. At transverse separation two the mixed interaction is \(2J/125\), with a nonzero tail in that direction. [Opposite signs](FLAGSHIP_PHYS15.md#examples).

**B427 · DEAD for an unconditional theorem.** Two doublets with a single cross shift \(J\), B detuning \(J\), weak field on A. Leaving B empty frees every A spin. The three-site A–B–A cluster has four minimizing words. This is a failure of the motion bound. [Silent change](FLAGSHIP_PHYS15.md#examples).

**B428 · DEAD for a two-dimensional array of independent moves.** One polarized molecular doublet, one moment scale, one transverse field. A body-diagonal field makes both coordinate lines magic, but two single flips on a diagonal still couple with coefficient \(-J\sqrt2/4\). [Angular zeros](FLAGSHIP_PHYS15.md#examples).

**B429 · DEAD.** Three doublets with orthogonal local axes and equal moment changes, one dipole scale and one laser strength. The central pole vanishes identically. A translated right triangle sees \(-3/2^{5/2}-9/10^{5/2}\) in dipole units. [Tensor test](FLAGSHIP_PHYS15.md#examples).

**B430 · DEAD.** One quartet with two lower labels and an upper resonant pair, strengths \(J,5J,J/2,t\). Try the fourth-order swap of alternating labels. Its dimer element is \(-t^4/(1080J^3)\), yet each full checkerboard is isolated. [Resolvent and infinite family](FLAGSHIP_PHYS15.md#dimer).

**B431 · ALIVE as a finite-shift obstruction.** Recompute the actual starting space of B419 with arbitrary numbers of excited C atoms and every repulsive tail retained. The sign product is uniform, the gap exceeds \(J/700\), and the intended electric check compresses to zero. [Theorem 1](FLAGSHIP_PHYS15.md#finite).

**B432 · ALIVE as a resonant obstruction.** Give the collision model *both* full dipolar channels, including like-site exchange and the angular sign in the conversion. Strengths \(g,7g,14g,t\). The two-branch return through the full lattice inverse selects just four product words, with coefficient gap \(>t^2/(3500g)\). Subsequent fourth-order selection cannot make the double. [Theorem 2](FLAGSHIP_PHYS15.md#resonant).

**B433 · ALIVE as a bound.** On the B425–426 and B428–430 arrays, allow exact angular zeros and test a direct effective band. Even when an entire row is available, its translates cannot fill two-dimensional boxes. A second spectral test bounds the mean number of movable patches. Includes periodized tails and strong upper transitions. [Theorem 3](FLAGSHIP_PHYS15.md#cone).

**B434 · ALIVE as a bound.** Try successive gapped selections on the same small arrays when no relevant translated patch vanishes along a whole lattice line. A plane-curve intersection test restores a uniform bound on every word. The rotation then works for resolved lower labels at any fixed order, and diagonal quartets with bare drives through four. [Theorem 4](FLAGSHIP_PHYS15.md#successive).

**B435 · ALIVE as an exact interface.** Test whether a row of independent moves is compatible with a uniform classical gap. Two sites, one static atomic spin and one hard-core molecular mode. Full Ising \(J/r^6\), horizontal Ising \(-4J\), endpoint contacts \(-J\), mode cost \(2J\), complete tilted dipole density of strength J and horizontal hopping t. On odd square tori a magic row has L independent moves. Hopping gives an exact XX ring, with \(2L\) ground states and a constant separation from other geometries. [Theorem 5](FLAGSHIP_PHYS15.md#wall) · [exact tests](results/phys15/interface.log).

**B436 · ALIVE as a gapless interface.** In B435 rotate the field through the whole repulsive range and replace the cost by \(2J-\mu\), keeping four strengths. Rejoining arbitrary fragments costs less than \(2J\) per cut. For \(0<t\le J/4,\ -t\le\mu\le t/2\) the wall remains isolated. A twist proves a gap at most \(2\pi^2t/L\) above the entire odd-period ground space. Even periods have two ordered vacua and gap at least \(J/24\). [Bounds (32)–(37)](FLAGSHIP_PHYS15.md#wall).

**B437 · ALIVE as a mobile-exchange bound.** Give the free row of B435 a third doublet per cell with strong, frustrated, angular exchange and full density tails. Use \(J,2J,8J,t\). Can paths outside the weak contacts evade the fixed-order bound? Two row sites couple via a third off-row site even with zero bare row exchange. The full inverse fills the row and leaves exactly L locally distinguishable walls on odd tori at order two, gap \(>t^2/(200J)\). [Three-site test and array](FLAGSHIP_PHYS15.md#filled). More generally, [Theorem 6](FLAGSHIP_PHYS15.md#mobile) extends the resolved obstruction if the mobile excitation number is conserved by the strong terms and departure restores a unique vacuum. [Order-four products](results/phys15/propagation.log) · [independent check](results/phys15/independent.log).

<a id="round-26"></a>

## Round 26 · Four-level clocks and resonant exchange, B438–452

**Physical screen first.** The limit here is six. After the direct packing trials every guess uses the [B449 or B450/451 layout](FLAGSHIP_PHYS16.md#atoms) or removes one of its couplings. In layered Rb/Cs tweezers, one clock quartet, one sign quartet, one singlet plus triplet and three resonant markers occupy each primitive square cell. B449 uses all quartets, B450–452 reduce the last marker to three levels. All bare lines are on-site fields, two-atom compass, excitation exchange or pair creation, with ideal blockade of indicated bare pairs. The strengths are \(J,3J,t\) from resonant exchange, light shifts and optical sources. B452 adds an ordinary density cost. The source amplitude can be \(J/5\). Counting projected spectator occupations as additional active spins would exclude this whole family. [Prior art](NOVELTY.md#round-26) · [literal tests](results/phys16/cell.log).

**B438 · DEAD on P.** One atom per regular dihedral or quaternion link would need eight levels.

**B439 · DEAD on P.** For \(A_4=V_4\rtimes C_3\), the B378 sign atom would need nine independently addressable outgoing quotient pairs.

**B440 · DEAD on P.** For \(C_3\rtimes C_4\), packing both outgoing \(C_4\) labels on that atom needs sixteen levels.

**B441 · DEAD for quaternion transport.** In the quartet array, try a relative drive phase on a split reflection \(L\) to get \(s^2=r^2\). On a regular cyclic link \((\eta L)^2\) is scalar but \(X^2\) takes 0 to 2. This only tests a scalar rephasing. [Axis tests](FLAGSHIP_PHYS16.md#trials).

**B442 · DEAD.** Use second harmonics on all four square bonds to make real exchanges. Then \(W^2\) ignores every sign. Even a single flipped sign, with two wrong fluxes, passes the same clock checks and can be averaged over electric changes. [Curvature test](FLAGSHIP_PHYS16.md#trials).

**B443 · DEAD.** Replace the diagonal clock by \(XZ\) in the canonical clock basis with unchanged inversion. The fourth power is \(-1\), and at corner zero the gauge change contributes \(i^a\). Inverting two clock factors somewhere else does not repair this local covariance. [Test](scripts/p26_cell.py).

**B444 · DEAD.** Reverse the whole transition by a scalar instead of exchanging the two orientations. On the two doublets the required multipliers are \(+1,-1\). They cannot coincide. [Matrices](results/phys16/cell.log).

**B445 · ALIVE as a component.** Try a flip on one of two binary labels per quartet, with phases from \(1,-1,i\). The two axes have \(ZX=iXZ\); inversion is a single level sign. An explicit local change of basis gives the regular clock, including the sign of the inversion. [Intertwiner](FLAGSHIP_PHYS16.md#axes).

**B446 · DEAD.** Eliminate the last reference-level restriction of B451 without changing the drive or vacuum. For each choice of signs a strong C transition takes the empty word to a vector of squared norm \(J^2\). [Single-square failures](FLAGSHIP_PHYS16.md#trials).

**B447 · DEAD.** Replace the A,C pair of B450 by a single excitation of A. Every C turn must be undone on return, so the new loop has only \(Z_0^a X_1 Z_2^{-c}\). The fourth clock drops out even if the detunings vary. [Graph](FLAGSHIP_PHYS16.md#trials).

**B448 · DEAD for a common minimum.** Try to favor a quarter rotation by changing the pair-source phase to \(i\). The maximal response requires \(W=-i\) in the forward convention. Electric conjugation at the second corner takes it to the orthogonal \(+i\) space. [Local calculation](FLAGSHIP_PHYS16.md#trials).

**B449 · ALIVE.** Keep both B378 pair sources on the quartet array. Eight occupied words give three distinct response values and transmission \(49/7344\). Negative binary flux now causes anticommutation. On even tori of both periods at least six, \(E_1=E_{22}\), gap \(>t^2/(360J)\) through \(t=J/5\). [Direct array](FLAGSHIP_PHYS16.md#atoms) · [proof](FLAGSHIP_PHYS16.md#gap).

**B450 · ALIVE.** Use one A,C pair and one B exchange involving the fixed clock at corner one. Keep mutual exclusion of A and B. Six occupied words give transmission \(1/91\) at second order. The two orders of A,C exchange both contribute. [Cluster](FLAGSHIP_PHYS16.md#return).

**B451 · ALIVE.** Drop the A,B exclusion. Allow all eight additional simultaneous words. They leave order two intact but enter the positive comparison at finite drive. The only internal marker condition is now that excited C requires occupied A. With the same periods and window, \(E_1=E_{22}\), gap \(>t^2/(200J)\), including B450. [Full proof](FLAGSHIP_PHYS16.md#gap) · [ordinary dihedral double](FLAGSHIP_PHYS16.md#category).

**B452 · ALIVE.** Instead of ideal mutual exclusion of A and B, keep \(V n_A n_B\), for instance \(V=2J\). The two-particle block gains \(V I\), the comparison resolvent decreases entrywise and the retained six-word conductance is unchanged as a lower estimate. The B451 result holds for every fixed \(V\ge0\). Other kinetic zeros remain essential to this proof. [Matrix and hypotheses](FLAGSHIP_PHYS16.md#scalar).

<a id="round-27"></a>

## Round 27 · Can a finite shift protect the second-order double?

**P first.** All trials use at most the [six Rb/Cs sites](FLAGSHIP_PHYS17.md#atoms) of the mixed dihedral or paired trit and quartet arrays, or the indicated subclusters. Four levels at most. The physical terms are resolved two-site exchange, pair excitation, fields and diagonal pair shifts. The common strength list is \(J,3J,t,V\), screened at \(t=J/5,V=2J\). Species coefficients and angular factors in a radial law are fixed. The reference variant uses a half-strength occupied shift \(V/2=J\) at this screen. Counterterm tests allow more freedom in the impossibility proof than the screen needs. No ideal kinetic projections in the proposed repairs. All ALIVE entries concern obstructions or bounds. [Prior reading](NOVELTY.md#round-27) · [small tests](results/phys17/cards.log)

| Card | Guess and smallest test | Verdict |
|---|---|---|
| B453 | Start softened B451 with a completely empty square. The two bare C outputs have Gram sum \(2J^2 I\), independently of the finite penalties. | **DEAD**, the B446 problem persists. [Vacuum](FLAGSHIP_PHYS17.md#trials) |
| B454 | Move the C contact to the weak scale. A,C pair, B single and C alone have different changes of carrier count and C parity. | **DEAD** for the loop at order two. [Three entrances](FLAGSHIP_PHYS17.md#trials) |
| B455 | Drive only the occupied C doublet at J. A,C and B change C occupation differently. | **DEAD**, the two entrances cannot meet. [Counts](results/phys17/cards.log) |
| B456 | Cancel the vacuum column with opposite fourth-root transitions. The dark space has \(X^2=1\), hence the adjacent Z compresses to zero. | **DEAD** for four free clock values. [Rank two](FLAGSHIP_PHYS17.md#trials) |
| B457 | Phase the two strong C branches to cancel the sign energy. Independent leaf rephasings remove both phases. | **DEAD**. [One probe](FLAGSHIP_PHYS17.md#trials) |
| B458 | Add a direct Ising shift on the signs to compensate one square exactly. The four-sign Fourier coefficient of the mixed probe energy is strictly nonzero. | **DEAD** for exact local compensation by any pair table. [Curvature](FLAGSHIP_PHYS17.md#trials) |
| B459 | Move the product probe to the magic angle of the four closest S atoms. The next eight weights have angular factor \(8/11\) and include translated pairs in both directions. | **DEAD** for removing alignment. [Shell](FLAGSHIP_PHYS17.md#atoms) |
| B460 | Use one factorized dressing contrast to match all three published 81S coefficients. The two-species determinant is \(-7697500\) in the quoted units squared. | **DEAD** for that calibration. [Constants](FLAGSHIP_PHYS17.md#numbers) |
| B461 | Carry the sign directly as Rb ground versus 81S population and compensate by detunings. A 10 micron pair has mixed difference 2.55 MHz. | **DEAD** for a free-sign diagonal table. [Density](FLAGSHIP_PHYS17.md#numbers) |
| B462 | Remove the quarter-cycle phase from the F sources to avoid imaginary returns. All sixteen ideal responses are \(14/15\). | **DEAD**, removes the desired star too. [Triplet](results/phys17/cards.log) |
| B463 | Allow the cost of an excited C to fall when a reference atom is promoted. Charge each released branch group to the occupied carrier by concavity and a three-level inequality. | **ALIVE as obstruction**, uniform product of outgoing signs for every fixed positive strength. [Starting space](FLAGSHIP_PHYS17.md#start) |
| B464 | Recompute both returns over the actual C ground state. Repeated use of one incoming edge produces a skew term which cancels on projection. | **ALIVE as obstruction**, all bare signs conserved in the exact second coefficient, including mixed B451. [Proof](FLAGSHIP_PHYS17.md#return) · [full tables](results/phys17/direct.json) |
| B465 | Retain the finite drive and all C fluctuations. Eliminate just two F sites, test a horizontal sign and control moments of the resolvent in the exact ground state. | **ALIVE as microscopic obstruction**, \(o(t^2/J)\) above any locally indistinguishable fixed-rank band. [Proof](FLAGSHIP_PHYS17.md#gap) |
| B466 | Resolve the two spin-one transitions separately. The clean response is \((16+2G)/21\), but a local sign corrected for the two incoming defects costs only \(O(Jx^3)\). | **ALIVE as obstruction**. [Alternate vertex](FLAGSHIP_PHYS17.md#ladder) |
| B467 | Use the full anisotropy-free 81S radial envelopes in six distinct traps. Check the zero-drive wall estimate at \(V/J=2\) and all fixed ratios. | **ALIVE as application** of B463–465, conditional on level selectivity. [MHz example](FLAGSHIP_PHYS17.md#numbers) · [rational bounds](results/phys17/bounds.log) |

<a id="round-28"></a>

## Round 28 · Finite repulsion with no kinetic blockade

[Full Hamiltonian and proofs](FLAGSHIP_PHYS18.md) · [prior checks](NOVELTY.md#round-28) · [cluster sweep](results/phys18/probe.log) · [independent reconstruction](results/phys18/independent.log)

**Physical screen before the tests.** The target is the ordinary \(D(S_3)\) at order two using the [A470 contact](../A/FLAGSHIP_PHYS15.md#contact). Except where rejected immediately, the guesses use one trit, one two-sign atom and four markers in a six-trap primitive cell, at most four levels per atom. The allowed operations are density shifts, oriented dipolar or compass exchange, detunings and addressed drives. The test design has \(J,2J,4J,t\) at \(t/J=1/5\), with only the natural radial ratios and the trit phases on top. [The platform test](FLAGSHIP_PHYS18.md#platform) uses the same two Rb levels for exchange and dispersion. The two opposite population choices in §8 are an error test of this design. At \(\beta_S=2\beta\) the two extra coefficients are \(2J,4J\). ALIVE below names exactly the surviving test. The extremely small x in the lower-gap proof fails the comparable-coupling requirement. There is **no** completed P and R1 laboratory proposal.

| Card | Guess and smallest exact test | Verdict and evidence |
|---|---|---|
| B468 | Use a separate reference and two doublets for signed exchange on one marker. Five states. | **DEAD on P**. [Count](results/phys18/cards.log) |
| B469 | Leave one bare S/P line on each data atom. Exchange between translated copies is resonant. Its matrix element between swapped states cannot be canceled by fields or diagonal interactions. | **DEAD** for an unrestricted vacuum. [Static tests](FLAGSHIP_PHYS18.md#static) |
| B470 | Read one extra sign in the real part of a triplet transition. On two sign inputs the squared lengths are 3 and 7. | **DEAD** for scalar transport. [Quadratures](FLAGSHIP_PHYS18.md#static) |
| B471 | Use a tilted 60S density to drive C. Two vacant C copies have a direct pair column proportional to \(r^{-6}/4\). | **DEAD** for a dark vacuum. [Two sites](results/phys18/cards.log) |
| B472 | Also perturb both entrances to cancel remote contacts at one energy. Two copies at n and 2n isolate a positive cross term. Its value on a noncommuting example is \(200/1331\). | **ALIVE as an obstruction** for additive analytic contacts and a local single return. [Proof](FLAGSHIP_PHYS18.md#static) · [test](scripts/p28_native.py) |
| B473 | Double both C forces and start at zero shift. One square in the single-carrier sector has negative pivot 21. | **DEAD** at the proposed parent. [Elimination](results/phys18/cards.log) |
| B474 | With the actual \(2J\) nearest repulsion also double the transfer. The first negative pivot is 17. | **DEAD** at this point. [Elimination](results/phys18/cards.log) |
| B475 | Drive C only from A with strength \(2J\). The 24-state through entry c has \(3c<1/250\), below the A472 comparison already in the coefficient. | **DEAD for that benchmark**. [Exact return and excitation](FLAGSHIP_PHYS18.md#returns) |
| B476 | Keep both \(2J\) drives and the unit transfer. Include the A–B shift \(V/64\). All 63 leading minors after subtracting \(J/8\) are positive. | **ALIVE locally**. [Pivots](results/phys18/cell.json) · [independent minors](scripts/p28_independent.py) |
| B477 | Address exchange while retaining fixed Rydberg occupations on data. Even an isolated pair has a nonzero mixed population difference at order zero. | **DEAD** for the starting degeneracy. [Pair law](FLAGSHIP_PHYS18.md#platform) |
| B478 | Average independent rotated projectors, correlating relative phases on disjoint matched pairs. The local completion cuts and sum of fractions pass for 23 oriented lines. | **ALIVE for the leading average** under ideal controls. [Exact budget](results/phys18/platform.log) · [slot bound](FLAGSHIP_PHYS18.md#controls) |
| B479 | Test this full tail at every separation. Compute two inverse columns in all 63 rows for each of 648 inputs and all 16 electric returns. The coefficient gap is \((9-\sqrt{33})c_v/2\). | **ALIVE at K=2**. [Bare columns](results/phys18/bare.json) · [group checks](results/phys18/category.log) |
| B480 | Retain simultaneous occupations without projections. Use sparse interaction supports, local rotations and a filtered evolution with spatial moment \(17/8>2\). The full band has gap above \(t^2/(100J)\) at \(v=2\) for \(0<x\le10^{-130}\). | **ALIVE as a spin theorem**. The certified point fails P. [Gap](FLAGSHIP_PHYS18.md#gap) · [bounds](scripts/p28_bounds.py) |
| B481 | Let both Rydberg occupations resolve the sign product. On an even torus the centered shift enforces checkerboards. The 12-state electric inverse loses its star and the coefficient rank is \(10\cdot2^L\). | **ALIVE as obstruction**. [Ranks](results/phys18/walls.log) · [electric check](results/phys18/native.log) |
| B482 | On a stack with \(w=8\) test a \(40\times40\) staggered patch. At \(0<x\le1/5\) the ratio of bandwidth plus gap to \(Jx^2\) has limsup at most \(3279/897040<1/250\) under local indistinguishability. | **ALIVE as microscopic obstruction**. [Proof](FLAGSHIP_PHYS18.md#contrast) · [data](results/phys18/walls.json) |
| B483 | Determine the required accuracy of the S population. A \(7\times336\) patch rules out \(\beta_S/\beta\ge200x\) for the benchmark gap in the rectangle. Two consecutive spectral flows prove sufficiency at \(\beta_S/\beta\le10^{-56}x\) for weak drive. | **ALIVE for the scaling law**. [Hypotheses and proof](FLAGSHIP_PHYS18.md#tolerance) · [arithmetic](results/phys18/bounds.log) |

B465 assumes a C vacuum transition and a translated positive mismatch. Both have been removed. In B481–483 an additional, direct S population energy is essential. Its absence in A472 reconciles the two conclusions. No unrestricted finite-blockade no-go or extension of the frozen B451 manuscript is intended.
