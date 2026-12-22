# Thread A laboratory cards

Each verdict applies only to its stated guess. ALIVE means the cited test passed. It does not imply that the decorated model meets the physical bar. KNOWN points to a published construction. Dihedral subscripts give group order.

## First draw

| ID | Guess and smallest instance | One exact test and verdict |
|---|---|---|
| A01 | Gauge a finite symmetry of an invertible band. Try to cross into L2 already with one parity gauging and one quotient group. | **ALIVE as an obstruction.** Dimension four from parity is multiplied by the square of the quotient order. The induction, including local modules, is in [BARRIER.md §A](BARRIER.md). |
| A02 | Put three Majorana flavors in one static sign field on a spin–orbital lattice. Hope the three flavors give a tripled channel at total index three. | **DEAD.** Gauging the single common parity gives \(\sigma^2=1+\psi\). The bound states can also carry a separate symmetry degeneracy. See [BARRIER.md §A](BARRIER.md) and Yao–Lee, arXiv:1010.3724. |
| A03 | Gauge the pure exchange of two abelian Kitaev layers, each in its toric-code limit, with split extension and trivial cocycle. Target L1 with multiplicity. | **DEAD for multiplicity.** The gauge group is \((C_2\times C_2)\rtimes C_2=D_8\), the square's symmetry group. Every one of 736 nonzero ordered double coefficients is one. See [the character test](results/dihedral.log). |
| A04 | Use an untwisted \(S_3\) field with trivial matter. Try the nonabelian fluxes as the source of multiplicity. | **DEAD.** \(S_3=D_6\). All 116 nonzero ordered coefficients are one by the [same exact test](results/dihedral.json). This does not test twists or nontrivial matter. |
| A05 | Replace layer swap with order-three cycling of the nonzero Klein-four labels. Gauge the split action on the two toric-code group registers. | **ALIVE.** The affine group is \(A_4\). The inner product \((27-3)/12=2\) picks out the electric \(T T\to T\) multiplicity. [MODEL.md §3](MODEL.md) fixes the associator choice and gives a lattice realization through A11. |
| A06 | Use the nonperturbative vertex clock of Ocko–Yoshida for this same double. Test a single flat triangle. | **KNOWN.** arXiv:1107.2697 Apps. C–D. Two independent group variables give a triangle dimension \(12^2=144\), even eliminating the flux variable. This implementation misses the site bar. The test does not rely on the nonabelian shielding formula. |
| A07 | Encode one trivalent multiplication constraint of the tetrahedral double in a symmetric blockade cluster. | **KNOWN.** Büchler et al., arXiv:2511.04414 §I. There are \(12^2\) site spins for the table, in addition to link spins. The original paper treats the gap question separately. Fell et al., arXiv:2609.39475 §VII and App. G, sketch the nonabelian extension of their gap proof. It is a weak-field route with a large cell. |
| A08 | Couple literal Baxter–Fendley free clock modes to static labels and retain a Hermitian L2 Hamiltonian. Start with one independently occupiable mode. | **DEAD.** For nonzero \(\epsilon\), the points \(E_0+\epsilon e^{2\pi i j/q}\) cannot all be real for \(q>2\). See arXiv:1310.6049 and [BARRIER.md §B](BARRIER.md) for the separate zero-mode count. Real parts of a spectrum are not generally eigenvalues of the Hermitian part. |
| A09 | Put the unitary Fibonacci fusion rules directly on independent sites by a tensor fiber functor at a root of unity. Start with two copies of the generating site. | **DEAD.** A strong tensor functor to finite vector spaces would require an integer \(n>0\) with \(n^2=1+n\). The stronger bounded-support version appears in [OBSTRUCTION.md](OBSTRUCTION.md). |
| A10 | Let readable local conserved labels freeze the plane into bounded independent interacting cells. Target \(Z(\mathrm{Fib})\) from their zero modes. | **DEAD under the hypotheses below.** A local projector already distinguishes two different retained labels. With labels fixed, any cell degeneracy is locally detectable. See the proof below. |
| A11 | Replace the large triangle site by coordinate transformations on individual digits, with shared exclusion. Target \(D(A_4)\). Test one binary controlled transformation. | **ALIVE.** The two conditional trees coincide by swapping two pairs of clock positions. The net transport is a controlled square, proved in [MODEL.md §§1–3](MODEL.md) and checked in [results/local.log](results/local.log). 65 sites per cell. |
| A12 | Walk through Fibonacci recouplings, then test the remaining loop. Start with one honeycomb hexagon and its six external legs. | **ALIVE.** [All 4,096 columns](results/plaquette.json) match direct loop insertion including the null action on invalid inputs. [MODEL.md §4](MODEL.md) gives the gap and center. 232 sites per cell. |

## Follow-up draw

| ID | Guess and smallest instance | One exact test and verdict |
|---|---|---|
| A13 | Look for a finite obstruction to local Hermitian Temperley–Lieb bonds at \(\delta=\varphi\). Take five projections, one separated from the first three. | **ALIVE as a no-go.** The root recursion forces \(1-3r+r^2=0\) for a rational projection trace. [OBSTRUCTION.md](OBSTRUCTION.md) proves this at general principal roots and derives an independent single-projection support bound. |
| A14 | Carry a faithful tetrahedral or permutation connection on one edge using commuting Majorana bilinears, with independently acting orthogonal endpoint gauges. | **DEAD.** For \(M\) and its left transform \(AM\), commutation forces \(A MM^t=MM^t A^t\), hence only signs on the active representation. [BARRIER.md §E](BARRIER.md) gives the exact hypothesis and proof. |
| A15 | Replace a bond by a pair of slave genons to obtain a free \(\mathbb Z_3\) matter reduction and a parafermionic L2 phase. Start with two adjacent Wilson bonds. | **KNOWN partial reduction.** Barkeshli–Jiang–Thomale–Qi, arXiv:1405.1780 Eq. (4). Adjacent operators obey \(W_1W_2=\omega W_2W_1\), so the static links do not turn these into mutually commuting independent bonds. This does not exclude another integrability mechanism. |

### Supporting arguments

For A03 and A05, adjoining an automorphism link \(h\) to a link \(g\) composes paths by \((g,h)(g',h')=(g\,h(g'),hh')\). With the untwisted gauge projection this is the ordinary split-group double. More general fractionalization and symmetry-protected layers are outside those cards. For A03–04, [scripts/dihedral.py](scripts/dihedral.py) forms the equivariant character of each simple by transport from its centralizer, convolves the two fibers over all ordered products \(uv=w\), and pairs with the output using the normalized group average. The variables summed over are \(u,v,h\) with \(h\) centralizing both \(u,v\). Its result agrees with Li, arXiv:2306.05560, Theorem 3.2 and the dihedral series analysis. [results/double.log](results/double.log) does the stronger intertwiner test for A05.

For A10 assume a uniformly finite-depth local unitary, a tensor product of locally measurable classical registers and bounded-diameter cells, and the *entire* ground space a direct sum over retained label strings of the unrestricted tensor products of cell ground spaces. Let \(P\) be its projector. Two differing strings produce a local indicator with two eigenvalues on \(P\), violating \(POP=c_OP\) even in the thermodynamic limit. Fixing one string leaves the same issue for two ground states of a cell. If no degeneracy remains the state has a bounded-depth preparation from a product and cannot be the intrinsic double. The reasoning uses local readability and absence of a further global fusion constraint. For a different reduction in which finite handles are sewn by global charges, [BARRIER.md §C](BARRIER.md) gives a counting theorem. [results/trace.log](results/trace.log) compares a direct flat-connection count for \(A_4\) with the categorical genus formula.

## Literature checks and limits

* **A01.** Targeted full-text checks of ENO arXiv:0909.3140, DMNO arXiv:1009.2117 and Cui et al. arXiv:1510.03475, with title searches for weak integrality, gauging, condensation and genus counts. The categorical closure is standard. The two counting lemmas are included as explicit sufficient conditions. I did not establish their priority. The property-F route of Asher et al. arXiv:2611.12836 is a separate sufficient condition, unused here.
* **A05.** Checked symmetry gauging, layer exchange, finite group doubles and tetrahedral keywords, including OpenAlex. The split extension and its electric multiplicity are standard group theory. Novelty was sought only in a small-site Hamiltonian. See A11.
* **A11 and A12.** Detailed comparison and search scope are in [MODEL.md §5](MODEL.md). Relevant full-text checks included exact and perturbative clocks, symmetric blockade, circuit Hamiltonians, string-net recoupling and the PEPS route. No priority claim.
* **A13.** Full-text comparison with Bytsko, Rowell–Wang and Iohara–Lehrer–Zhang, with theorem numbers in [OBSTRUCTION.md §4](OBSTRUCTION.md). The homogeneous obstruction has prior art. I did not find the precise single-separated-generator formulation in that sample.
* **Kitaev relatives.** Yao–Kivelson arXiv:0708.0040 has decorated-honeycomb Chern-±1 vortices. Yao–Lee arXiv:1010.3724 distinguishes local sign gauge symmetry from global spin rotations and identifies SO(3)₁ in the chiral regime. Yao–Zhang–Kivelson arXiv:0810.5347, Wu–Arovas–Hung arXiv:0811.1380 and Chua–Yao–Fiete arXiv:1010.1035 use Clifford/spin representations with static signs. Chulliparambil et al. arXiv:2005.13683 treat the sixteenfold family explicitly. Checked abstracts and relevant transformations. These papers include gapless regimes and are not being assigned one common gapped category. Lu–Wang–Vishwanath arXiv:2608.05294 builds an exact translation duality for the \(S_3\) double, which cannot change A04's fusion count.
* **Other exits.** Feiguin et al. cond-mat/0612341 concerns a chain on constrained paths, and Mong et al. arXiv:1307.4403 a coupled-chain mechanism. Fidkowski et al. cond-mat/0610583 and Fendley arXiv:0804.0625 motivate the net approach. Liu arXiv:2604.27363 includes noninvertible layered gauging, not covered by ordinary finite symmetry gauging. None is used as a gap theorem for A12.

Successful searches and their queries are retained under `refs/` and `results/`. Some later arXiv Atom calls returned HTTP 429. Those queries are **unresolved**, not evidence of absence. Crossref, OpenAlex and direct article checks supplement them. The search was targeted and incomplete.

## A16. A way to get multiplicity using only Ising inputs

**ALIVE at category level, oversized in the direct bond realization.** Guess a simultaneous sign restriction on a stack, with the ordinary Higgs algebra. Test the smallest even stack in which two proper even flux supports can have nonempty intersection and full union, namely six.

Let \(\mathcal I\) be a fixed chiral Ising category from one gapped Kitaev layer. In \(\mathcal I^{\boxtimes6}\) put \(b=\psi^{\boxtimes6}\), \(A=1\oplus b\). The order-two line has trivial self-exchange and twist since six is even. It generates a Tannakian subcategory. Condense its regular algebra. The target is exactly \((\mathcal I^{\boxtimes6})_A^0\), with global dimension \(4^6/4=1024\). This specifies a category conditional on the stated Higgs operation. Its full matrices were not computed.

Write \(s_S\) for \(\sigma\) on \(S\) and the vacuum elsewhere. Choose
\[
 X=s_{1234},\quad Y=s_{1256},\quad Z=s_{3456}.
\]
All have even support, hence trivial monodromy with \(b\). No support is full, so none is fixed by tensoring with \(b\). Their inductions \(F(W)=W\otimes A\) are simple local modules, by adjunction. Now
\[
 XY=(1+\psi_1)(1+\psi_2)Z,\qquad bZ=\psi_1\psi_2 Z.
\]
Exact test by Frobenius reciprocity gives
\[
 \dim\operatorname{Hom}_A(FZ,FX\otimes_A FY)
 =\dim\operatorname{Hom}(Z,XY\otimes A)=2.
\]
An independent orbit check is in [results/identities.log](results/identities.log). The two outputs are \(2FZ+2F(\psi_1 Z)\). Their dimensions add to \(2\cdot4+2\cdot4=16\), as required. This does not depend on a choice of basis in the two-dimensional channel.

**Microscopic cost test.** On a common trivalent Kitaev lattice use four Majoranas per layer per vertex, with parton parity \(D_{ia}\). Instead of six constraints impose the five commuting \(D_{ia}D_{i6}=1\) for \(a=1,\ldots,5\). These generate the even sign subgroup. With \(u_{ij,a}=i b^\alpha_{ia}b^\alpha_{ja}\) on an oriented \(\alpha\)-edge and \(\Gamma^\alpha_{ia}=i b^\alpha_{ia}c_{ia}\), the direct bond ansatz is
\[
 -\sum_{ij,a}J_{ij}\Gamma^\alpha_{ia}\Gamma^\alpha_{ja}
 -K\sum_{ij}\prod_{a=1}^6 u_{ij,a}.
\]
The even sign Gauss laws make the last term physical. Its two endpoint factors are even Majorana monomials. The \(u\)'s commute in the extension, and in each background the first sum is quadratic. The product constraint selects parallel transport in the kernel of the all-signs character. This is the candidate lattice interpretation of the condensate. A proof of deconfined defect completeness for a chosen band and a uniform flux gap is not supplied here.

There are \(2^{12-5}=128\) physical states per vertex. One cannot just relabel this as a small-site two-body ansatz. Indeed, if each \(\Gamma^\alpha_{ia}\) lies on one microscopic factor at \(i\), all three for a fixed layer share that factor by anticommutation. Mutually commuting copies of the Pauli algebra for \(t\) different layers generate a copy of \(M_{2^t}\), so a ququart fits at most two layers. The endpoint product of the six \(b^\alpha\)'s anticommutes with each corresponding \(\Gamma^\alpha\), so its support hits at least three factors per end. In that encoding the density constraint would be at least six-body. This bound applies only to the direct factorization.

**Novelty check.** OpenAlex keyword search terms included six Ising layers, code categories, fermion condensation, and stacked Kitaev liquids (first ten hits per query, [log](results/ising_search.log)). Used the general condensation formalism of DMNO and screened titles on bilayer condensation including Phys. Rev. B **109**, 134412 (2024). The six-factor calculation is a short application of standard simple-current theory. I did not establish priority. No small-spin realization or verified full six-layer table is claimed.

The starting references Mäurer–Thiel–Vercleyen arXiv:2601.20012 (explicit center data) and Riesen arXiv:2610.13933 (a VOA announcement) were checked at abstract and introduction level. Neither of those mathematical inputs on its own supplies the required small-site bulk Hamiltonian. No L4 calculation was run.

## Round 2

The clock counts below use a vacuum plus up to three locations per site. A grouped positive term can have a two-body expansion even when its summands have no simultaneous minimum. All sizes include the clock.

| ID | Guess and smallest instance | One exact test and verdict |
|---|---|---|
| A17 | Compress a controlled reflection on two spins to a single ququart transition for A11 and A12. | **ALIVE.** For reflections on distinct sites, \((A+iB)/\sqrt2\) is unitary. Its two values at \(A=\pm1\) have ratio \(iB\), so single-spin frames suffice. Two hops fit in a ququart. |
| A18 | Do the same for a single ternary SUM in A11. | **DEAD for a unitary additive hop.** The three shifts are independent, giving operator Schmidt rank three across the two sites. A sum of one-site operators has rank at most two, invariant under local frames. |
| A19 | Use one four-state flag for the two exceptional branches of an A12 flip. Read the four legs once, with a conditional involution for each. | **DEAD for this flag.** On the 12 allowed leg words no such classifier exists, even with one extra query. Six suffice. [Search](results/r2_flags.log) and [edge variant](results/r2_encoding.log). |
| A20 | Replace each ternary-controlled cycle in A11 by three controlled reversals. | **ALIVE.** On three letters use \(s_k(j)=k-j\). For \(r\ne0\) apply \(s_0\), then \(s_1\) or \(s_2\) selected by \(r\). The result is addition of \(r\). The 28 old gates take 37 A17 hops. |
| A21 | Read one Klein translation and one translated flux bit in an A4 star and its northeast square. | **ALIVE.** The order-three generator cycles the nonzero translations and the three nonzero dual characters. Their joint kernel with the trit flatness test is the full star-flat projector. |
| A22 | Route an A12 flip through the spare bit of the central edge, using two opposite-leg pairs. | **ALIVE.** Four controls give two ordinary bits and two temporary copies. Switching the central bit into a second two-state space unless the first pair is 11 lets one select X and F by the second pair. Eight hops per move. |
| A23 | Skip the fifth flip by a direct vacuum test on the last two edges. Check the six-leg Fibonacci plaquette. | **ALIVE with vertex guards.** The two possible normalized vectors are proportional to \((1,0,0,\varphi)\) and \((0,1,1,\sqrt\varphi)\). All 1,836 nonzero matrix elements agree. [Local checks](results/r2_local.log). |
| A24 | Drop the remaining vertex guard, keeping the same local projector on every input. | **DEAD.** The pulled-back digon test has 1,221 nonzero columns on inadmissible words. This refutes the local equality. It does not classify the unguarded phase. [Counts](results/r2_cells.json). |
| A25 | Lower the body count of B05, allowing even its full middle-preserving symmetric vertex span and arbitrary extensions on forbidden triples. | **DEAD with legality preserved.** A distance-three transition and three spectator differences give four nonzero triangular pivots. See [both sublattices](results/r2_bonds.log). |
| A26 | Make the centered B05 vertex terms frustration-free while keeping the dimer subspace exactly occupied. | **DEAD for this decomposition.** Each exchange has zero compression. If one legal dimer state achieved the global lower bound of a positive shift, the full legal dimer manifold would have that energy. |
| A27 | Keep the B05 dimer encoding and change the interaction. Decode a boundary dimer by two controlled swaps inside a face walk. | **ALIVE.** Both unequal Schmidt coefficients now multiply states with the same right endpoint. The remaining rotation is on one site. See [singlet check](results/r2_bonds.log). The walk uses 34 sites. |
| A28 | Seek a cost obstruction for all three clock reductions, using the connected support of just one local test. | **ALIVE with a compiler hypothesis.** The vacuum-to-ring matrix element and the six-leg diagonal force connectivity for Fib. The affine star wavefunction and flatness do so for A4. See the lower bound in [MODEL.md §7](MODEL.md). |
| A29 | Compare the full exclusion walk to the zero-fugacity clock by transporting its vacuum. Test an inhomogeneous graph of six choices. | **ALIVE.** The Poisson commutator is form-bounded by \(38t H(t)\). This gives volume-independent factors for every ordered level of the original and shortened walks. [Proof](CLOCK.md) and [exact identities](results/r2_clock.log). |
| A30 | Change the chemical potential of the clocks so a missing check is the first excitation. | **ALIVE with a small scale.** For \(0<\mu<g\), the gap is exactly \(J\mu\). For A11, A12, A20 and A21 the entire spectrum below \(gJ\) is an integer ladder with explicit projector-trace multiplicities. See [CLOCK.md §6](CLOCK.md). This does not meet the natural-coupling criterion. |
| A31 | Quantify A13 for approximate relations of five exact Hermitian projections. | **ALIVE.** With the last projection still disjoint, the maximum relation error is at least \(1/47996\) if the first projection has support dimension at most 16. [Proof](THEOREMS.md) and [arithmetic](results/r2_tl.log). |
| A32 | Make every contact positive by replacing a controlled-unitary transition by two linear constraints on three occupied levels. | **ALIVE.** Eliminating the middle component gives the prescribed control. The positive form lies between one third and three times the reference unitary tree form. [MODEL.md §8](MODEL.md). |
| A33 | Force one wall by pairwise penalties on three ququarts per gate. Test the otherwise undetected empty word. | **ALIVE.** The vacant gap couples to a doubly flagged state. The forbidden block is bounded below by 1/3. This yields genuinely termwise two-site frustration freeness, 92 sites for A4 and 127 for Fib. [Checks](results/r2_wall.log) and [proof](MODEL.md). |
| A34 | Cancel the amplitude leaving bare dimers by combining B05 pair and total projectors. | **DEAD.** Its squared norm includes a strictly positive residual \(\beta\alpha(2-3\alpha)q_v^2\) after completing all three squares. See [MODEL.md §9](MODEL.md) and [exact contractions](results/r2_bonds.log). |
| A35 | Merge the facing A33 markers for two consecutive gates, retaining the two flagged copies. | **DEAD for this history.** Every pair of the unwanted empty word \(LFR00\) occurs in an isolated slice of the history, so every pair annihilator kills the empty word. See [ten witnesses](results/r2_wall.log). |
| A36 | Share all markers, replacing flags by a diagonal blockade of one local word. | **ALIVE.** Each \(LR0\) penalty rules out a missed gate. The comparison clock is a tree with \(5+4n\) positions. All terms have a common zero, with three-body blockades. [Counts and gap](results/r2_blockade.json) and [proof in §8](MODEL.md). |
| A37 | Use the preceding marker to activate a single final gate site in A33. | **ALIVE.** The marker reads \(L\) exactly when the terminal site is active. This saves two sites and five positions, leaving positive pair terms throughout. [Counts and gap](results/r2_terminal.json) and [proof in §8](MODEL.md). |

### Round 2 literature coverage

[MODEL.md §10](MODEL.md) gives the targeted comparison for all round-two ALIVE constructions and [THEOREMS.md](THEOREMS.md) covers A31. Searches included arXiv, OpenAlex, the earlier source cache, and selected full-text passages. Five additional arXiv queries were rate-limited or timed out. No priority claim is made.

## Round 3

A24 concerned equality of a *single* operator. A40–A42 concern intersections. The new checks use the same six vertices in cyclic order in every translate.

| ID | Guess and smallest instance | Exact test and verdict |
|---|---|---|
| A38 | Square the comparison clock that connects every position directly to its root. Test two incompatible choices. | **ALIVE.** Their sole cross term comes from the common lower configuration. Charging it by the opposite activities gives a uniform gap by a quadratic inequality. See [FLAGSHIP_A23.md](FLAGSHIP_A23.md). |
| A39 | Read a failure on a seven-clock block by routing every configuration to the designated test. | **ALIVE.** The block normalization times a path length bounds the congestion uniformly, including data vectors. This gives a second gap proof independent of heat-bath mixing. See [FLAGSHIP_A23.md](FLAGSHIP_A23.md). |
| A40 | Infer all even-vertex rules from one digon and the three odd rules on that face. | **DEAD.** Row elimination leaves the illegal triple 001 at vertex 0, and all three kinds at 2 and 4. [Exact ranks](results/r3_eliminate.log). |
| A41 | Feed the two missing patterns at vertex 0 back through adjacent faces. | **ALIVE.** On the second pass the illegal set at vertex 2 is empty. Every vertex of that sublattice occurs there once. The row bounds give an operator comparison. [Exact proof calculation](scripts/r3_eliminate.py). |
| A42 | Also omit the equality of the two exterior labels at the digon. | **DEAD for the same elimination.** All three illegal patterns at every even vertex survive the first pass, so this inference cannot start. [Log](results/r3_eliminate.log). |
| A43 | Drop the last uncopy into the spare of edge 4. | **ALIVE.** The final test ignores that spare. The omitted copy commutes through every later operation and the revised readout. Together with A41 this gives 35 gates plus three reservations on 19 clock sites, 23 sites in all. See [FLAGSHIP_A23.md](FLAGSHIP_A23.md). |
| A44 | Rephase a tree with binary controlled steps. Start with a single hop. | **ALIVE.** The factor \((1+i)/\sqrt2\) turns the two coefficients into \((1+i)/2,(-1+i)/2\). All subsequent frame conjugations cancel square roots of two. [Contacts](results/r3_a23.log). |
| A45 | Bound each vertex implication by a small multiple of the supplied violations on the eight-column image. | **ALIVE.** Exact congruence gives \(k=1,3\), reducing the total comparison factor to 1252. [Certificate](scripts/r3_sharp.py). |
| A46 | Raise the last reservation ratio to one. Test the largest closed neighborhood. | **ALIVE.** Its weight stays below one even for 63 locations. [Four bounds plus the reset variants](results/r3_sharp.json). |
| A47 | Penalize each unmatched owner only at root and each missing owner only just after the transition. | **ALIVE.** Retreat to the last missing owner or to root gives energy at least \(1/M^2\) in the wrong sector. [§7](FLAGSHIP_A23.md). |
| A48 | Replace the number square by density pairs inside triples and a clique of marked sites. Start with two triples. | **ALIVE.** A positive rational supersolution certifies at least \(1/20\) for two single particles. 44 density pairs replace 171, at chemical coefficient \(1/48\). [Vectors](results/r3_charge.json) and [argument](FLAGSHIP_A23.md). |
| A49 | Do the ordinary microscopic symmetries fix the Fibonacci angle? Test a one-parameter reflection. | **DEAD.** The number, ownership and translation symmetries allow the entire rational chart of [§7](FLAGSHIP_A23.md). |
| A50 | Impose covariance under fusion-tree changes. Test one four-\(\tau\) pentagon entry in a positive real gauge. | **KNOWN.** \(u=v^2\) and orthogonality fix \(F\). [Polynomial check](results/r3_symmetry.log). See Feiguin et al. cond-mat/0612341 and Eck–Fendley 2408.04006 App. E for the matrix. |
| A51 | Keep the exact root slice of the doubled-Fibonacci vacuum with a Gaussian-rational Hermitian Hamiltonian, allowing nonzero ground energy. | **DEAD in this basis.** A two-face ratio is \(\sqrt d\), not totally real. The spectral projectors are defined over a totally real field adjoined with \(i\). [Proof](FLAGSHIP_A23.md) and [ratio](results/r3_symmetry.log). |
| A52 | Replace that exact-slice condition by a gapped phase condition. Check a conditional clock disk. | **ALIVE.** The boundary influence contracts with row sum \(\delta-\rho<1\). A locally gapped comparison controls spectral flow even when the physical model uses neighboring guards. All sufficiently fine rational choices stay in phase. [Proof](WALK_STABILITY.md). |
| A53 | Drop A21's rotation-flux loop by using the neighboring star. Test all four translations at the northwest corner. | **ALIVE.** On each wrong trit flux exactly two translations trigger the measured bit. The resulting exact Gaussian-rational model uses 18 sites. [Proof](FLAGSHIP_A21.md), [all 20,736 inputs](results/r3_a21.log). |
| A54 | Reset the target frame just after selected \(F\)'s. Test one inverse rotation. | **ALIVE.** It cancels a frame without undoing the controlled flip. Two resets give 13 irrational contact occurrences on 24 sites. Four give 10 on 25. [Independent reconstruction](results/r3_a23.log) and [conventions](FLAGSHIP_A23.md). |

### Round 3 literature coverage

[The A23 comparison](FLAGSHIP_A23.md) covers A38–A52 and A54, and [the A21 comparison](FLAGSHIP_A21.md) covers A53. The source logs include searches that were inconclusive. No claim of priority follows.


## Round 4

All A55 onward point to the numbered sections of [FLAGSHIP_A23.md](FLAGSHIP_A23.md) unless a different file is named. See [NOVELTY_A23.md](NOVELTY_A23.md) for scope and literature.

| ID | Guess and smallest instance | Exact test and verdict |
|---|---|---|
| A55 | Assign signed scores to forbidden triples on one A43 hexagon. | **ALIVE.** The three rotations sum to one in each column. All 64 Schur tests hold with denominator 18. [Certificate](results/r4_data.log), §10. |
| A56 | Freeze the center and study only the ring of six neighbors. | **ALIVE.** The conditional influence column sum is at most twice the nonroot fraction and deleting one blocker per incident triangle proves the availability bound, §10. |
| A57 | Use a single conditional path for the digon then project onto the global clock vacuum. | **ALIVE.** The two-path cost at the anchor and tip takes their maximum by orthogonality. Equation (9) gives [these full gaps](results/r4_gap.json). |
| A58 | Realize the same compact microscopic vacuum using individually frustration-free pairs. | **DEAD.** Erase a single clock, comparing its positions 2 and 3. Every pair annihilator still kills that nonzero wrong-sector vector, §10. |
| A59 | Eliminate triangle sites using the local clock prefixes. Test one triangle including excess particles. | **ALIVE.** The affine blocking coefficient plus a quadratic penalty is positive for every prefix count. The 22-site two-body walk has the identical legal sector. [Tables](results/r4_lock.log), §11. |
| A60 | Replace a pair of copy steps by a blockade-conditioned route and use assisted transfers. Test the full 33-position circuit. | **ALIVE with three-body contacts.** The inverse route cancels the joint phase. The independent vertex test is now a single branch. [All columns](results/r4_small.log), §11. |
| A61 | Can a permutation circuit with three single-leg-controlled involutions before and three after a single controlled F handle the legal flip? | **DEAD for this ansatz.** The two sets of intermediate rows do not intersect with the required spectator condition. [Finite check](scripts/r4_route.py), [log](results/r4_route.log), §11. |
| A62 | Allow independent positive angles for the recoupling and digon. Require a zero with an empty three-hexagon patch. | **ALIVE as rigidity.** Two paths to 111011 enforce the golden ratio, independently of postulating the pentagon. [Symbolic rows](results/r4_patch.log), §12. |
| A63 | Can a nearby exact zero evade the empty-patch test? Use one buffered square. | **DEAD locally in parameter space.** Compression and compactness force empty support. The frustration energy density is quadratic in distance from the two-parameter exact point, §12. |
| A64 | Use the unguarded circuit in the strictly positive pair wall. Test a single fork and its two flags. | **ALIVE.** Identical fork transports allow removal of redundant flag edges. [281-position tree](results/r4_wall.json), 110 sites, §13. |
| A65 | Test one nonflat tetrahedral plaquette and two stars, avoiding extensive counting. | **ALIVE.** A three-dimensional minor test and the projected bit average give data gap at least 3/16. [A21 §6](FLAGSHIP_A21.md), [independent check](results/r4_affine.log). |
| A66 | Remove A53 triangle spins and raise both last stem ratios. | **ALIVE.** The influence sum is 151/200. The 17-site Gaussian-rational walk retains rank 14. [Explicit terms](results/r4_tetra17_fast.json), [bound](results/r4_tetra_gap.json). |
| A67 | Deform only the two paths meeting a logical edge, suppressing the flux tips. | **ALIVE as an upper bound.** Resistance profiles cost at most \(2J/R\) even with truncations. [Exact values](results/r4_resist.log), §14. |
| A68 | Remove triangle kets from the perturbation comparison. Test a triangle with one incorrect number and two colliding holders. | **ALIVE.** Its third role still pays at least one. The lowered Hamiltonian preserves the collision indicators and all three raw influence sums are below one. [Stability proof §4](WALK_STABILITY.md). |
| A69 | Use one puncture on a torus to confine the trial failure to a single face. | **ALIVE.** Five theta labels versus four vacua give one direction per face. Equation (12) bounds at least one excited level per face, with multiplicity, by \(J/R\). [Exact counts](results/r4_resist.log). |
| A70 | Normalize each strict pair constraint to one projector. Start with a single fork. | **ALIVE.** Each factor gives a scaled orthogonal projector with scale 1, 10/9 or 2. [All 364 real terms](results/r4_fib110.json), [clock and support checks](results/r4_pairs.log), §13 and [stability §5](WALK_STABILITY.md). |
| A71 | Extend the signed score to a dirty boundary. | **ALIVE.** The score is zero on legal rows and at most one on illegal rows. The three incidences per vertex turn the score estimate into the extensive factor 54, §10. |
| A72 | Let the single-leg routing of A61 use arbitrary permutations on the four levels of a single target. | **DEAD at seven steps.** Each other leg must occur before and after the conditional \(F\). The two sets of 112 intermediate words are disjoint in all four cases. [Enumeration and eight-step witness](results/r4_perm.log), §15. |
| A73 | Combine the \(X\) and \(F\) actions of a packed flip into a single positive gate. Test the nine joint control and target sectors. | **ALIVE.** Two rows of length three fix both arms as unitary transports. One target phase is removed in the next step. [Rows](scripts/r4_planes.py), (13). |
| A74 | Insert four of these gates in the strictly pairwise positive wall. | **ALIVE.** The [98-site file](results/r4_fib98.json) has 324 equal-strength projector terms. [Clock graph and readouts](results/r4_switch.log) verify all 249 positions and the six-bit boundary blocks. The [independent decoder](results/r4_decode.log) recovers all 31 gates, including the four phase cancellations. See §15. |
| A75 | Give the two arms of a fork different kinetic coefficients. Test the two-error form. | **ALIVE.** Positivity by a two-by-two congruence gives [three full-gap bounds](results/r4_weighted.json), including \(J/70866371\) for A74. See §15. |
| A76 | Allow four different recoupling reflections on one A43 face and independent digon amplitudes. Do the vertex implications remain valid throughout the positive orthant? | **ALIVE.** The 172 symbolic pivots are nonzero everywhere in the open domain. [Certificate](results/r4_rigid_explore.log) and §16. |
| A77 | Force a nonzero empty triad by projecting only the two last-edge directions on each new face of a \(4\times4\) rectangle. | **ALIVE.** Each digon gives a positive lower bound on the required projection. Fifteen tree edges force the other eighteen by branching. [Geometry](results/r4_sweep.log), §16. |
| A78 | Let even neighboring faces have unrelated coefficients. Compare two growth paths to each of five local nets. | **ALIVE.** The independent products force four shared angles and one loop weight at once. Translation of the argument fixes every face. [Ratios](scripts/r4_sweep.py), (14). |
| A79 | Do local violations of A78 necessarily cost energy when distributed over the lattice? Test the buffered rectangle with a data residual. | **ALIVE.** The sweep gives a norm bound even with residuals. Its finite overlap and the microscopic comparison give the two-sided quadratic estimate (15) on compact positive parameter sets. |

## Round 5 · Braided three-dimensional parents

**A80 · DEAD.** Try to use the A59 scalar vacuum directly as product clocks for a 3D Walker–Wang parent. In the smallest conflicting pair each fully advanced event has positive weight but their intersection has weight zero by [A59](FLAGSHIP_A23.md#11-smaller-cells). Thus the amplitudes in the position registers do not factor. The old gapped path to product does not itself prove exact circuit preparation. This test rules out only the direct factorization.

**A81 · KNOWN.** Choose the cubic resolution with arms joining \((+i,-(i+1))\) cyclically and insert a vacuum loop. Walking one square in [Walker–Wang §4.1.2](refs/r5_1104.2632.pdf) gives a decagon. The two exchange factors have opposite senses. The stored coefficients use the mirror projection of the [display on p. 10](refs/r5_overlines-10.png). [Port trace](results/r5_geometry.log) and [exact convention comparison](results/r5_plaquette.log).

**A82 · DEAD.** Try planar loop weights at every corner of A81, retaining the 3D graph. Already a two-edge overlap with common traversal direction gives a nonzero local commutator tensor, with a residue \(-t\) in the all-exits test. [Exact negative control](scripts/r5_geometry.py). This rejects local interchange, with no universal obstruction intended.

**A83 · ALIVE.** Replace each Fibonacci exchange on an allowed triple by a power of \(u=e^{3\pi i/5}\), namely \(R^{ab}_c=u^{a+b-c}\). The simultaneous two-loop test then needs only the two ends of the shared chain for the phase difference. All 22 neighboring incidences reduce to lengths 1, 2 or 5 and [pass](results/r5_geometry.log), including reversed orientations. The braiding rule itself is known.

**A84 · DEAD.** Give a conflict pair one binary selector switched by a single affine hopping amplitude depending on whether each endpoint has read it. An accepted or rejected branch freezes the bit, so the desired amplitudes on read flags 00,01,10,11 are 1,0,0,0. They violate the rectangular identity for a sum of one-flag controls. A diagonal energy cannot correct the off-diagonal matrix element.

**A85 · ALIVE.** Split that selector into a star. On the smallest star with leaves L and R and center 0, the edge 0–L affects only the left predicate and 0–R only the right. The control of either hop now reads just one clock. On a cubic vertex use six center locations connected by ordinary transfers and two leaves per center, all in the single-particle sector. This gives twelve mutually exclusive corner grants on six ququarts.

**A86 · DEAD.** Allow clocks to stop at the first denial with no compensating branch, starting the selectors in equal amplitudes. Summing out one clock with root and one unit-weight success multiplies the selected probability by two before normalization. Thus the proposed equal selector marginal fails even for one query.

**A87 · ALIVE.** Replace a denied suffix by a single leaf with the same squared mass. If the next query has total weight two, a pass at ratio \(1/\sqrt3\) followed by a transfer at one weighs \((1+2)/3=1\) in total, exactly the mass of a unit-ratio denial. Conditional normalization is independent of all the selectors. This makes the scalar vacuum exactly preparable at bounded depth.

**A88 · ALIVE.** Compile the signed exchanges by four controlled single-site reflections per crossing. On the two bits incident at the inward leg their product is \(u^{\pm(l-r)}\) when that leg is 1. The omitted factor is constant on the exterior word and cancels. [Gate file](results/r5_ww.json), [independent decoding](results/r5_check.log), [local phase test](results/r5_plaquette.log).

**A89 · DEAD.** Set the vertex constraints to identity when identifying one decagon. With exterior all zero and only bit 7 occupied, the rescaled unguarded test has diagonal 1 instead of 0. [Exhibited column](results/r5_plaquette.log).

**A90 · ALIVE.** Guard the clean decagon by its ten triples. The digon measurement conjugated through eight flips and two braids gives the exact vacuum loop, with zero extension. All 1,024 exterior blocks pass, 15,127 admissible inputs and 229,325 nonzero entries. [Checker](scripts/r5_plaquette.py).

**A91 · ALIVE.** Use just three extra three-gate arms at positions 0,1,3. Together with the last vertex forced by the digon, their translates on horizontal faces alone test every resolved vertex, including both boundaries. [Incidence and all physical readouts checked independently](scripts/r5_check.py). This is the 153-site construction, with the selector and balanced queries A85/A87.

**A92 · ALIVE.** Condition on the vertex selectors first. The 16 one-face laws have equal partition mass, and changing a grant changes just one law. Redistribute a missing suffix to the query site and charge the squared mean difference by subtree resistances. [Exact constants](results/r5_bias.json), [proof](FLAGSHIP_WW.md#7-uniform-gap).

**A93 · KNOWN.** Cut the boundary of the thickened graph at every attaching circle. The normalized Kirby loop selects the vacuum label independently in the modular-functor gluing sum. Each cube leaves one sphere, and each smooth torus contributes two states. Rank four on the slab. [Checks](results/r5_surface.log), [Walker–Wang §§4.2–4.4](refs/r5_1104.2632.pdf), [Dittrich §VI D](refs/r5_1701.02037.pdf).

**A94 · ALIVE.** Add nine three-state separators per face and rebalance the last twelve positions. A single separator switch conserves both adjoining window charges. The active mass changes by \(9-12(1-1/4)=0\). [Window checks](scripts/r5_gap.py) give 180 sites and 1,074 distinct pairs per bulk cell. Uses the separator idea of [D14 §1](../D/FLAGSHIP_D.md).

**A95 · ALIVE.** Force the exchange phase by varying one common power in the two twists. On two intersecting squares the commutator has a nonzero prefactor times \(1+t^2u+u^2\). Hence just the two conjugate Fibonacci choices pass in this ansatz. [Exact witness](results/r5_phase.log).

**A96 · ALIVE.** A dual square around one vertical bond carries a closed four-face non-vacuum pattern. Four sphere factors each have two marked points of the same color. This gives an exact trial space, with the minimum of four resistance profiles suppressing all offending readouts. [Upper bounds](results/r5_bias.json).

**A97 · ALIVE.** Give each selector grant and each denial amplitude ratio two. A success ratio \(\sqrt{2/3}\) and program entry ratio \(\sqrt{5/128}\) preserve conditional normalization. The compact gap is at least \(J/95,917,324,515\). [Rational certificate](scripts/r5_bias.py).

**A98 · ALIVE.** Use the outward legs as conserved puncture registers. A single top \(\tau\) sector has two lowest states and a pair has six, at energies \(J\) and \(2J\). Sewing gives the spaces and ribbon transport on them, with [torus dimensions](results/r5_surface.log) and [braiding checks](results/r5_category.log). These energies refer to sector minima.

## Round 6 · A fermionic disk and its clock

**A99 · KNOWN.** Use the fermionic quotient of the even part of SU(2) at level 6. Tensoring with the fermion exchanges 0 with 6 and 2 with 4. The smallest nontrivial product in the quotient is therefore \(x^2=1+(1|1)x\). The odd channel comes from \(2\otimes 2\to4\). [Aasen–Lake–Walker](refs/r6_1709.01941.pdf), §§6.3–6.4 (ALW), already compute the tubes and spin tori.

**A100 · DEAD.** Use the old spin-clock transition with a lone Majorana label. On one occupied step \(Z_F(|b\rangle\langle a|\gamma) Z_F=-|b\rangle\langle a|\gamma\). The adjoint has the same defect. This cannot be a parity-conserving contact.

**A101 · ALIVE.** Give the middle position of a pair of hops opposite parity. In local clock-first convention the data labels \(\gamma_i,\cos t\,\gamma_i-\sin t\,\gamma_j\) give \(\exp(t\gamma_i\gamma_j)\) by the CAR for distinct Majoranas. Each hop can be split into clock–single-mode even contacts. A clock sign and the comparisons for concurrent faces are essential.

**A102 · KNOWN.** Lift the two edge labels by a parity bit and match the usual integer-spin Racah symbols. On a single tetrahedron the change of trivalent signs in [the exact solve](results/r6_lift.log) leaves just the crossing of the first shift with the right child. The 224 entries and both hexagons agree. Compare Usher [§5](refs/r6_1606.03466.pdf), with the shift on the other side, and Zhou–Wang–Gu [App. B6](refs/r6_2112.06124.pdf), who already give the quotient matrices.

**A103 · DEAD.** Ignore the Koszul sign in the associator coherence test. Four x's with total vacuum give −1 versus +1 through the channels in [the log](results/r6_pentagon.log). Exactly 14 failures. The signed version passes all 320 comparisons.

**A104 · DEAD.** Close the auxiliary channel without spin transport. On exterior 000001, all sides x and just the last vertex odd, the unnormalised vacuum weight becomes \(-1-t^2\) instead of zero. [Cut test](results/r6_disk.log).

**A105 · ALIVE.** Collapse a spin hexagon by successive child-first recouplings with a two-channel parity register. On 64 exterior words the direct fermionic trace and inverse tree calculation agree on all 1,584 admissible columns, including every off-diagonal entry. [Disk](scripts/r6_disk.py).

**A106 · DEAD.** Use the same pitchfork frame on every incidence. Insert x into two adjacent empty faces. With both shared vertices odd on output, the two overlap coefficients are \(-t\) and \(+t\). The spectator transitions have unit weights. [Strip witness](results/r6_overlap.log) and [full two-loop calculation](results/r6_geometry.log).

**A107 · ALIVE.** Lift the rotations continuously, contributing \((-1)^{\lfloor j/2\rfloor}\) on the odd digit. Keeping separate external cut parities and the CAR sign, [two adjacent strips](scripts/r6_overlap.py) commute in 1,920 tests with 4,176 nonzero coefficients.

**A108 · DEAD.** Put two odd hops on one four-level two-orbital site with even vacancy, even entrance and even exit. This needs three orthogonal even states. Two orbitals have just two. The same count rules out an odd background with odd endpoints.

**A109 · ALIVE.** Use two sites with an odd transfer between them. At the first vertex use its spare bit to define \(A=X_m X_s\), \(B=Z_m Z_s A\), and at the next vertex use \(C=X_m\). For \(s=0\), \((B+C)(A+C)/2\) sends \((i,0;j)\) to \((0,i;i\oplus j)\). The minus from \(-AC\) on odd input cancels the CAR sign. This extracts the internal channel into an even register while leaving total parity on the next vertex.

**A110 · ALIVE.** Use two fermionic separators per extraction. Choose R,u even and v,L odd. Each transfer vR to Lu preserves each site's parity separately. Each data hop u to v flips the clock once and the data once. The clock has zero parity at every test and [the audit](results/r6_clock.log) checks all transitions through the 223 legal words.

**A111 · ALIVE.** Route the four external labels through one workspace ququart. In the all-x case a symmetric three-level reflection and a sign implement the even recoupling, a two-level reflection implements the odd one. All four instances return the spare bits on all 512 clean inputs and agree on 80 legal columns. [Independent decoding](results/r6_check.log).

**A112 · ALIVE.** Replace the fifth recoupling by an overlap test on the digon after extracting its first digit. All 64 columns satisfy the one-sided identity, including 40 forbidden by corner 5. That guard comes free. A single four-step check and reset at corner 0 suffices for the other sublattice. [Physical checker](scripts/r6_check.py).

**A113 · ALIVE.** Use all three roles of a triangular lock, the doubled odd separators, and the two disjoint vertex failures. On a primitive cell [the physical file](results/r6_cell.json) has 91 sites and 427 pairs. [The §10 constants](results/r6_gap.json) give a full inverse gap at most 2,676,813 in units of inverse J. See [the construction](FLAGSHIP_FERMION.md).

**A114 · KNOWN.** Close up the quotient tubes. ALW Thm. 4.3.1 and (219)–(220) give 4|0 for BB, BN and NB, 2|2 for NN. A direct [three-face sewing](scripts/r6_torus.py) with repeated exterior labels checks all four results from the local tensors without tube data.

**A115 · ALIVE.** Vary the boundary bit at a shared edge. Its probability of label 0 in a vacuum is exactly \(1/(1+d^2)\) since the cut edge is the free tadpole. The centered edge projection gives a trial data vector with at most two failed fluxes. The resistance profile [bounds the physical gap above](results/r6_clock.log) by \(23019228J/6618945437471\).

**A116 · ALIVE.** Replace every remaining spin by binary even Fock sectors or graded separators. A Gray cycle implements the longest four-literal sign with 14 controlled toggles. [Exact substitutions and cost](results/r6_binary.log) give 725 separators, one owner and ten data sites. The two odd owner roles balance, and the 724 odd waiting levels in the root give an even vacuum. [All-fermion rules](FLAGSHIP_FERMION.md#9-a116--option-with-fermions-on-every-site), [physical file](results/r6_fock.json), [independent check of 139 products](results/r6_fock_check.log).

**A117 · KNOWN.** Take the free module Z on spin pair (1,1) in the relative product of the two integer-spin categories. Collect (1,1) and (2,2) in its square. They give two independent even outputs to Z. The two opposite pairs give two outputs to the parity partner, with exchange eigenvalues i and −i. Thus the order meets L3. [Exact calculation](results/r6_particles.log), [ALW §6.3](refs/r6_1709.01941.pdf) and [Chen et al. §§3,7](refs/r6_2609.12750.pdf) for the parent category and quotient. No claim of new category data.

All Round 6 ALIVE cards are covered by the targeted comparisons in [NOVELTY_FERMION.md](NOVELTY_FERMION.md).

## Round 7 · Coupled layers and immobile permutation defects

For all ALIVE cards see the [comparison with previous work](NOVELTY_FRACTON.md). Their common target is an irrational restricted sector in three space dimensions. The [standalone specification](FLAGSHIP_FRACTON.md) gives all A129 and A130 contacts and the hypotheses on periods.

**A118 · DEAD.** Try assigning a nontrivial group degree to the bare Fibonacci string and condensing its parity cages. One trivalent fusion already forces \(g_\tau^2=g_0=g_\tau\). This kills every simple-label group grading of this input. It leaves extensions and other condensations open.

**A119 · DEAD.** Put two Fibonacci sheets per plane beside an uncoupled X-cube and ask for a mandatory genon at an odd cube. The four corners of an elementary \(u_z\) flip leave the product of sheet vacua unchanged. A compulsory defect needs an actual coupling.

**A120 · KNOWN.** Use the permutation symmetry of two copies to generate a branch defect. Two branch points in a disk lift to an annulus with a conjugate pair of outputs. Williamson–Cheng, [2004.07251](https://arxiv.org/abs/2004.07251), §III B, give this proposal and the Fibonacci example. The doubled input gives \(1+\varphi^2\).

**A121 · ALIVE.** Seek an exchange flux fixed to a cube. On one cube the curl of \((\delta_z u_x+\delta_x u_z,\delta_z u_y)\) is exactly its twelve-bit sum. One cross family acts trivially on that connection and the other by a gradient. [Equations (1)–(2)](FLAGSHIP_FRACTON.md), [binary check](scripts/r7_count.py).

**A122 · DEAD.** Project onto positive sheet parity independently on every layer. At two heights the nontrivial stabilizer action flips both, so two antisymmetric torus vectors already survive. In general the image consists exactly of even flips, [§6](FLAGSHIP_FRACTON.md).

**A123 · ALIVE.** Keep the global character and count the flat orbits. For the eight-cube algebra test direct enumeration gives 128 orbits per allowed holonomy pair and dimension 23,552. [Proof for arbitrary physical periods](FLAGSHIP_FRACTON.md), [eight checks](results/r7_count.log).

**A124 · ALIVE.** Count vacuum channels by cutting the double cover along pairs. Four corners give a handle with four channels. Eight corners give 197 after projection, from a 225-dimensional space with deck trace 169. [Sewing](results/r7_fusion.log) and [§7](FLAGSHIP_FRACTON.md) prove growth per corner \(1+\varphi^2\).

**A125 · DEAD.** Close a separate six-edge loop on each sheet at an odd square. Walking around it returns on the opposite sheet. The [rotation-system check](scripts/r7_fusion.py) finds a single length-twelve face there. The Hamiltonian rejects that square.

**A126 · ALIVE.** Measure both crosses on one four-level control. Two \(z\) flips cancel when both signs are selected, so the xor control plus six swaps suffices in twelve gates. [All controls and characters](results/r7_stop_check.log).

**A127 · ALIVE.** Certify the entire disk while recoupling by testing four retired triples backwards after the digon. The smallest test is the three-bit sum-one rejection. All 3,774 invalid input columns per lift vanish, with exact agreement on the other 322. [Independent decoder](scripts/r7_check.py).

**A128 · ALIVE.** Transfer an ordered product of projection successes to the clock gap. The error row of a single path has squared norm at most one by telescoping \(I-PP^\dagger\), and each gradient coefficient is a difference of two contractions. [§5](FLAGSHIP_FRACTON.md) gives the full inequality for the 30-neighbor conflict graph.

**A129 · ALIVE.** Compile one coupled cube on a 275-position exclusion path. Zero affine charges have exactly 275 local words. The physical [125-site cell](results/r7_cell.json) has 555 addressed pairs and [full gap at least \(J/74156075\)](results/r7_gap.log).

**A130 · ALIVE.** Add positive complementary hopping at the two possible failure points. The two-by-two failed block becomes \(2I\) before the test potential. This isolates **exact microscopic excited subspaces** with positions fixed and all protected fusion channels degenerate. [127-site cell](results/r7_stop.json), [check](results/r7_stop_check.log), [gap](results/r7_stop_gap.log), [equations (15)–(16)](FLAGSHIP_FRACTON.md).

**A131 · ALIVE.** Verify the optional bare-core selection by tracing a product of local tensors. The sum of squared idempotence residuals vanishes over \(8^{12}\) entries. The [cap calculation](results/r7_caps.log) also checks ranks individually for 4,096 exterior words. No cap interaction is added.

**A132 · ALIVE.** Take the sum of the four positive diagonal objects of the equivariantized neutral bilayer. Its \(n\)-th power should reproduce the physical coplanar \(2n\)-corner vacuum count. The [independent fusion check](results/r7_pair.log) agrees through 50 powers and [§8](FLAGSHIP_FRACTON.md) proves the comparison by gluing. For the known ring see [1804.01657](https://arxiv.org/abs/1804.01657), Theorem 5.3.

## Round 8 · dimension (A133 onward)

**A133 · DEAD.** Try to rule out qubit termwise parents by a spanning theorem for products of singles and dimers. On three qubits forbid the singlet and 11 on each pair. Exchange symmetry and weight at most one give exactly the span of 000 and W. A nonzero W coefficient gives Schmidt rank two across *every* one-versus-two cut. Only the first line is a product of singles and dimers. Chen et al. [1004.3787](https://arxiv.org/abs/1004.3787), (4) and Theorem 2, give existence, Ji–Wei–Zeng [1010.2480](https://arxiv.org/abs/1010.2480) give tree tensor networks.

**A134 · KNOWN.** Use existence against a code detecting all errors on at most two qubits. For a pure factor on one or two qubits in one ground vector, the complementary projector has zero expectation in every ground vector by local indistinguishability. Applying this to all factors leaves dimension one. Chen et al. Theorem 2 suffices.

**A135 · DEAD.** Directly use the A64 fork with two independent equations on one qutrit and an idle label. On the two remaining levels a nontrivial row on the control fixes the output/input ratio for at least one control sector. A nontrivial row on the target does the same for a target sector. In the four sectors, free input and a unique output require at least one such row for every pair. Therefore every row or every column of the sign table is constant, impossible for controlled Z even up to local phases.

**A136 · DEAD.** Distribute the two quadratures and a linear adder over three or more occupied-site alternatives in a one-particle pulse. In isolation each pair sees the double vacancy in a slice with the particle elsewhere. For the repeated history including matching transfers the same deletion argument as [A58](FLAGSHIP_A23.md) supplies an extra vacuum. This tests the proposed termwise encoding only.

**A137 · DEAD.** Encode the active and idle levels on two clock qubits as 10, 01 and 00, keeping a variable data operation on the transfer. The 01,10 matrix element of a sum of pair terms is scalar on every spectator. A different encoding of the *gate* is needed.

**A138 · ALIVE.** Replace direct data hopping by a diagonal response. For binary words \(s,z\) use \(1/(d(s,z)^2-1)\) with \(d=3/2+2\operatorname{dist}\). The two-control kernel has Walsh eigenvalues given by the sums of \(4/5,4/45,4/45,4/117\) with character signs, all positive. Opposite target detunings give the required vector part. See [the construction](scripts/r8_build.py).

**A139 · ALIVE.** Give both hopping signs and both field directions their own qubit, with correlated positive weights. The four leaf equations at a word have solution \(D_\theta^{-1}(u+\sigma v)\). Summing over the hopping sign kills the cross term of the norm, summing the field directions makes the remaining norm scalar. This test allows conditional rotations for the gap. See [§5](FLAGSHIP_DIM.md).

**A140 · DEAD.** Try a collision node in an otherwise ordinary nonpositive hopping path with strictly positive unblocked prefix. The equation on the first forbidden basis word has a strictly negative contribution and no positive one. Diagonal penalties alone cannot fix this exact history.

**A141 · ALIVE.** Use a signed diamond at each exclusion step. A blocked entrance has two equal intermediates and the exit receives zero. The open pair in ratio 17 to 7 has the same squared norm as the blocked pair in ratio 13 to 13. Changing a neighbor in the middle of its own entry requires *two extra diagonal settings*. See the joint comparison in [the gap script](scripts/r8_gap.py).

**A142 · ALIVE.** Extend each Fibonacci flip as a traceless reflection in every sector. Four ones require \(F\), a forced change needs \(X\), a forced fixed bit allows its signed \(Z\) and an impossible control word is free. The digon needs just one further reflection as \(F(1,td)^t=(d,0)^t\). [Decoder](scripts/r8_check.py).

**A143 · ALIVE.** Check branching by reciprocal scalar potentials at the entry. On the binary cube the scalar kernel \(1/(1+2\operatorname{dist})\) has positive Walsh eigenvalues by integrating products of \(1\pm u^2\) on \([0,1]\). Inverting on the indicator of weight one, shifting the coefficients positive and completing squares gives the check with scalar leaf norm even on bad input. See [§5](FLAGSHIP_DIM.md).

**A144 · ALIVE.** Join the checks and five changes of basis with six exclusions. The [block generator](scripts/r8_build.py) gives 348 clock spins and three shared edge spins per primitive cell. The proof uses a comparison after a rotation of the intermediate positions, not conservation of collision-free words in the physical model. [Specification and proof](FLAGSHIP_DIM.md).

**A145 · DEAD.** Rule out the *bare* Fibonacci realization by taking its one-edge state to be maximally mixed. The tree disk rule gives \(\operatorname{diag}(1,d^2)/(1+d^2)\), already a counterexample. [The background check](NOVELTY_DIM.md) gives the corrected full-rank product witness on pairs, with its geometry assumptions.

**A146 · ALIVE.** Replace all-pairs number charging by one chemical coefficient and repulsion only among the first 24 clock spins. In the smallest offending sector \(m=2\), a state avoiding all main pairs cannot make the intermediate annihilator rows small. Applying the one-particle inequality to all annihilated vectors gives \(m\le2209 N_A(N_A-1)+768G_i\) for all \(m\ge2\). [§11](FLAGSHIP_DIM.md), [2,705 pairs](results/r8_pairs.json), [independent check](results/r8_pairs_check.log).

**A147 · ALIVE.** Use zero conditional entropy along a connected graph to rule out a protected ground space. A four-site star already supplies a separable edge by equality in strong subadditivity. [§12](FLAGSHIP_DIM.md) proves propagation and a product basis, in particular for maximally mixed qutrit singles and pair kernels of dimension at most three on a branching spanning graph. This is a sufficient condition only.

**A148 · ALIVE.** Use the commuting failures in the lower operator to charge only one failed center. The six neighbors form a ring. A transfer matrix with two hold states gives the free probability for [all 117,649 exterior truncations](results/r8_sharp.log). The same physical A144 and A146 now have full gap at least \(J/97\,147\) by [§13](FLAGSHIP_DIM.md).

**A149 · ALIVE.** Spread a single failed flux line over the full spine. For a moving clock's exit, the partner's two intermediate positions have equal physical weights. Their average diagonal cost is at most \(35/208\). [Seven prefix quotients](results/r8_upper.json) and the [one-puncture proof](FLAGSHIP_DIM.md) give at least one excited level per translate below \(J/25\,325\), counted with multiplicity.

**A150 · ALIVE.** Allow simultaneous occupation of two qutrits. In each activated sign sector a single row on their pair makes the 01 amplitude equal to a controlled sign times the 00 amplitude. [All eight sector ranks](results/r8_termwise.log) give the specified lines in [§15](FLAGSHIP_DIM.md). Only a local identity survives. The selector can stay idle and a direct selector hop fails.

**A151 · ALIVE.** Ask whether entangled exterior labels can rescue one excitation over three or more qutrits in a termwise code. Either a common exterior slice gives an extra vacuum, or pair terms must annihilate every position separately. [§15](FLAGSHIP_DIM.md) proves single-site distinguishability for arbitrary occupied dimension. [Exact support tests](scripts/r8_termwise.py) include three nonorthogonal exterior lines.

**A152 · ALIVE.** Count how many extra states any termwise parent containing (14) must have. Every two of the first three physical slice rows span the root, so any subset of cells can be emptied. [§15](FLAGSHIP_DIM.md) gives a dimension lower bound \(4\cdot2^{L_xL_y}\).

For all Round 8 ALIVE cards see [NOVELTY_DIM.md](NOVELTY_DIM.md).

## Round 9 · A153–A179

The termwise cards test a protected torus kernel, already for the toric code. The qubit cards use grouped positivity for doubled Fibonacci and then a general center. Section numbers below refer to [FLAGSHIP_DIM2.md](FLAGSHIP_DIM2.md). [The Round 9 review](NOVELTY_DIM.md) covers each surviving claim.

**A153 · DEAD.** Retry the [A150 selector](FLAGSHIP_DIM.md) with a fresh clock qubit. Keep the two qutrits as spectators of the connecting hop. In a single active sign sector the hop equates the 01 amplitude to zero, although its modulus must equal the nonzero input. This repeats the §15 obstruction of Round 8. See §1.

**A154 · DEAD.** Give the selector an intermediate wall with two flags. On [five qutrits](scripts/r9_probe.py) at identity transfer, enforce every two-site diagonal exclusion consistent with the thirteen proposed words. [Nine extra words](results/r9_probe.log) remain in closed components under the transport rows. Their constant amplitudes give unintended zeros.

**A155 · ALIVE.** Try pushing a single-site action into each leaf of a star. On four sites with injective evaluations, one generic central covector works on all three supports. The third operator allows comparison of the first two on every central slice. Each pair term misses an implementation, giving a distinguishable zero by §1.

**A156 · DEAD.** Infer the injectivity in A155 from full qutrit marginals. The seven-word star in §1 has [three singular determinants](results/r9_termwise.log), positive conditional entropies in both directions on each spoke and full one-site ranks. The assumption misses this case.

**A157 · ALIVE.** Resolve the alternating possibility of a singular three-dimensional pair support. On one alternating pair and one more constrained leaf, every contraction preserving the skew space by left multiplication is scalar. Thus the triple factors out and the fourth site violates (1). See §1.

**A158 · ALIVE.** Exclude exact protection with a rank-three center and just three leaves of ranks at most three whose pair ranks do not exceed their own. On the remaining singular four-site configuration, the same central plane and exterior coefficient occur in all three excited branches. Lowering any one gives a common nonscalar action. [§1](FLAGSHIP_DIM2.md) includes the arbitrary exterior proof and the [six-site Motzkin comparison](results/r9_termwise.log).

**A159 · DEAD.** Sort the two signs of a target on a connected three-position graph using nonpositive hopping and finite diagonal potentials. In either sector the desired nonnegative zero profile vanishes on one branch. The equation there forces all neighbors to vanish, and then the input too. See §3.

**A160 · ALIVE.** Permit a positive cross hop. For one input and two private outputs the scalar square and two conditional fields in (6) uniquely give the two weighted projections. The full construction and [decoder](scripts/r9_check.py) use this identity.

**A161 · ALIVE.** Prune the four-control Fibonacci recoupling tree and balance its branches. On one target and 16 control words, eleven splits and one scalar row give precisely the reflection table and a scalar private Gram matrix \(73I/16\). See §§3–4 and [the exact comparisons](results/r9_check.log).

**A162 · ALIVE.** Reuse query branches for corner 0 and digon equality and recover the remaining vertex guards across translates. On one hexagon the unguarded success survives 1,161 invalid words but is below the corner-5 success. [Both guarded products](results/r9_check.log) agree with loop insertion on all 4,096 columns. See §5.

**A163 · ALIVE.** Charge extra particles using only the first 24 positions. The first offending sector is number two. Applying [the local inequality](scripts/r9_check.py) twice on annihilated vectors gives \(N\le49N_A(N_A-1)+128G\) for every number at least two. This pays the chemical term using 276 density pairs. See §4.

**A164 · ALIVE.** Assemble the signed splitters and six exclusions into a periodic qubit parent of \(Z(\mathrm{Fib})\). The [flat Hamiltonian](results/r9_pairs.json) on the minimum \(10\times10\) torus gives 12,700 sites, 105,000 pairs and maximum degree 92. [Independent verification](results/r9_check.log) covers 1,209 coefficients per translate and 512 strip tests. §§2–6 give the exact dressed kernel.

**A165 · ALIVE.** Charge a terminal failure one step earlier. At the last two endpoints square completion gives rate \(56/263\) while retaining \(1/32\) for propagation. The six-neighbor ring [over all \(7^6\) cutoffs](results/r9_gap.json) gives \(\Delta\ge J/89\,962\) on the entire tensor product. See §§5–6.

**A166 · ALIVE.** Store each word in the clock and erase the mutable data into common plus states. Already for one mutable bit, keeping both signs makes the intermediate norm independent of the input. Equation (17) gives the general mass. [Thirty-two exact input columns](results/r9_general.log) test two controls and three targets.

**A167 · ALIVE.** Match two copies of the erased branches by scalar rows carrying a unitary. A [complex monomial gate](scripts/r9_general.py) checks the phase convention. Equations (18)–(19) prove the ideal residual and a positive rate for arbitrary complex matrices of the specified unitary or projector types.

**A168 · ALIVE.** Apply the paired trees to a general spherical unitary fusion category. On a hexagon, six changes of vertex basis and four recouplings reduce loop insertion to the normalized line (20). The 27 trees give the size and gap (16). [Arithmetic](results/r9_general.json) includes a multiplicity-two parameter set. §§7–8 credit D18–D24 for the categorical conventions.

**A169 · ALIVE.** Instantiate A168 with [the supplied H3 table](../B/results/r2/h3.json). A single digon has 36 control pairs. [Independent field arithmetic](results/r9_h3.log) checks every norm and 46,494 pentagon comparisons. §9 gives \(Z(\mathcal H_3)\) at formula level with 2,172,912 qubits per translate and gap at least \(J/1\,160\,376\,969\).

**A170 · ALIVE.** Let a spin-one pair with its quintet forbidden interact with three more such pairs. On eight sites, stacking any single forbidden spin channel per link gives [column rank 256](results/r9_dimer.log) in the reduced basis. This includes three singlet prohibitions. See §10.

**A171 · ALIVE.** Replace the central pair by a three-site AKLT segment to allow odd covers. On nine sites the four Cartesian segment tensors again yield full column rank for each attachment. [Pauli products modulo 101](results/r9_cartesian.log) independently certify all 216 pair and 729 triple assignments. See §10.

**A172 · ALIVE.** Exclude fixed nontrivial torus rank on a periodic spin-one graph with proper spin-channel kernels and a covering by quintet exclusions. The eight- and nine-site obstructions force degree at most two after blocking. The orbit index on an \(L\times L\) torus then forces rank one or at least \(2^L\). §10 includes twisted bond frames and the separate site-transitive ferromagnetic alternative.

**A173 · ALIVE.** Specialize forbidden qutrit rows of rank at least five to contain the quintet on a cover. With two independent periods in one component, [§§10–11](FLAGSHIP_DIM2.md) force a nonvanishing minor on at most nine sites. It persists generically with tied translations, excluding all common zeros.

**A174 · DEAD.** Lower the cover rank to four using one fixed five-dimensional allowed space and singlet links. Neither the [eight-site star](results/r9_generic.log) nor the [ten-site path](results/r9_path.log) gives the desired full-rank witness modulo 101. This is a failed certificate only. See §11.

**A175 · KNOWN.** Seek product zeros on the two-site honeycomb cell for total forbidden rank at most four. Four hyperplanes still meet the Segre variety. Even with untied coefficients the row types have a weighted system of distinct representatives. See §11 and [Aldi–Gharibian–Rudolph, Theorem 1](refs/r9_2412.19623.pdf).

**A176 · ALIVE.** With all three directional ranks positive and total at least six, try ruling out generic common zeros including entangled ones. One list of [six binary rows](scripts/r9_hex.py) split three ways gives terminal full column ranks on eight or twelve sites. [The independent physical basis check](results/r9_hex_check.log) certifies the integer minors of §11. Sum five stays open.

**A177 · ALIVE.** Distribute a puncture trial over the six exclusions and four groups in each flip. Conditioning on just the neighbor with first step pointing inward improves the quotient. [Seven exact ratios](results/r9_upper.json) give \(\lambda_{4+L_xL_y}\le J/9\,269\) for A164. See §12.

**A178 · ALIVE.** Try to isolate each early physical position of A164, A168 and A146 in a termwise parent. One neighbor at 18 separates all [153 pairs of early slices](results/r9_prefix.log) when its direction is chosen at the earlier threshold. The resulting 13 independent letters per cell give a kernel factor \(13^{L_xL_y}\) per retained input. See §13.

**A179 · ALIVE.** Ask whether retaining even one Fibonacci input leaves all the data free in these additional zeros. The all-root slice and one occupied bit test the bare data supports. [Every path of length through five](scripts/r9_prefix.py) gives full pair support by the disk rule. §13 forces at least \(104^{L_xL_y}\) zeros on large tori, including after on-site embedding into qutrits.

## Round 10 · Eliminating propagation time

Target the toric code unless a harder input is named. [Search and comparisons](NOVELTY_GAP.md) cover all surviving cards. The tests below are local proofs. The two detailed spin models are in [FLAGSHIP_GAP.md](FLAGSHIP_GAP.md).

**A180 · DEAD.** Amplify the A164 positive groups after kernel projection with the star dilation of Somma–Boixo (12). Even a single failed projection gives the two-state restriction with eigenvalues +1 and −1. More generally the off-diagonal column C satisfies C†C = sum of tests. Each positive singular value gives both signs. Zero is not a minimum.

**A181 · DEAD.** Use the penalized reflection form of the amplifier instead, retaining the uniform selector. At one principal angle with sine s nonzero, Eq. (4) with scale L and penalty δ has determinant −L(L+δ)s². No finite positive penalty fixes this. This only rules out the direct use of those amplifiers as positive ground-state Hamiltonians.

**A182 · DEAD.** Encode all four torus PEPS closures with a fully injective blocked tensor and the usual injective parent. Already on the first sufficiently large periodic blocking with the intersection property, the ground dimension is one by Pérez-García et al. 0707.2260, Thm 3. This test allows virtual symmetry as an escape.

**A183 · DEAD.** Use a ququart per trivalent site for the toric-code loop tensor, storing the even three-bit words, and take the termwise pair parent. On a shared edge the reduced support contains every matched classical pair individually. The exterior fixes the other four half-edges and parity fixes the shared bit. Every compatible boundary assignment extends since the complementary graph is connected and has even total boundary parity. Thus even a single contractible loop product configuration passes every such pair. Nonneighbors have all six stubs and full support. The diagonal mixture of all loops also rules out selecting just the four equal-weight superpositions by a signed sum in this encoding. See A191 for the escape.

**A184 · KNOWN.** Shrink sites while keeping the shielded rotating toric gadget. On one triangular face imposing parity leaves four states and the one-particle circuit has twelve positions per star. This is Ocko–Yoshida 1107.2697, App. D, with the clock intact.

**A185 · DEAD.** Replace the rotating particle by six independent corner bits and cancel each incidence sign by additive diagonal fields on those bits. On two consecutive bits the four signs are +,−,−,+. Their mixed difference is four, whereas a sum of two one-bit fields gives zero. This kills the proposed additive shield with all configurations present.

**A186 · DEAD.** Split the ordinary one-flavor honeycomb Majoranas into disconnected elementary hexagons to select all toric fluxes. A disjoint hexagon uses six vertices. At F faces there are only 2F vertices, so there are at most F/3 such flux measurements. Equivalently, deleting the connecting bonds leaves a tensor product of finite spin systems. Flux conditioning as in Wang–Chen 2609.29004 uses longer spin strings.

**A187 · DEAD.** Keep the SO(3) Yao–Lee exchange and relabel matter axes at the ends of an edge to send exactly two modes along that bond. The hopping block has rank three for nonzero exchange. Independent orthogonal basis changes preserve that rank. A rank-two interaction must be supplied.

**A188 · KNOWN.** Use both off-diagonal flavors on a γ edge with common orbital factor τ_i^γ τ_j^γ. Following the off-diagonal flavor through a corner advances around a hexagon. The pure Γ point is in Chulliparambil et al. 2010.14511, (17), (32), §V B 3 and the flat-band limit on p. 13. We take no priority for this Hamiltonian.

**A189 · DEAD.** Interchange the two alternating channels at only one sublattice in the binary loop convention. On a type-i edge the X part now flips indices i and i+1 at both ends. It anticommutes with the two type-(i+1) Z checks, one at each end. Alternating along types i and i+1 continues down a zigzag chain. The anticommutation graph has winding components instead of bounded faces. This kills this particular finite-face reduction.

**A190 · DEAD.** Realize the same ring algebra with one qutrit per vertex and factorized Hermitian involutions. Adjacent different bonds meet once, forcing the corresponding local factors to anticommute. Taking determinants of UV=−VU in odd dimension gives a contradiction. In dimension two the two independent sign flips required by the three commuting Z factors already force an orbit of size four. This is a representation restriction.

**A191 · ALIVE.** Solve the pure Γ limit entirely on physical spins, with a different local basis for each sublattice. On a single face the three Z checks and three X moves have binary commutation rank two across the two triples. The sector with both products positive has the sum equal to four times the sum of two rank-one projectors minus twice the identity, with overlap 1/2. Its largest eigenvalue is four. The extension to all sectors, including the physical multiplicity and exact bulk gap, is given in the flagship. The local loop state now fluctuates outside the matched-edge support of A183.

**A192 · DEAD.** Add the same product of the two bond checks on every edge and retain the independent six-cycle solution. The product anticommutes with two generators in each of the adjacent face algebras. Its commutator links them, and all such links connect the entire dual lattice. This rejects the independent-block proof for this ansatz. A204 and A205 give a different argument for the uniform interaction.

**A193 · ALIVE.** Put the product only on edges crossing a perfect matching of dual faces. One shared edge gives a correlated two-ququart interaction, since the two factors commute on the bond and anticommute at each endpoint. Its square is one. In the positive sector of two hexagons its expectation in the unperturbed product vacuum is 4/9, with nonzero connected action into the two excited factors. A matched pair is closed under all the resulting commutators. See the flagship for the full-strength solution.

**A194 · DEAD.** Replace the binary label by an S3 variable on all half-edges at a trivalent vertex and impose ordered product one. Even one vertex leaves 6²=36 independent words. An exact on-site encoding retaining all the diagonal word projectors needs at least 36 levels. This rules out only the direct substitution.

**A195 · ALIVE.** Ask which extra pairs preserve both face symmetries of A191. At one vertex the 16 Pauli labels have 16 distinct pairs of even syndromes on the incident three faces. A nonidentity cancellation on two sites needs two common faces. The three choices per edge are exactly the two original channels and their product. [Proof, §7](FLAGSHIP_GAP.md) and [check](results/r10_cross.log).

**A196 · ALIVE.** Test an arbitrary interacting local Hamiltonian whose entire ground space has fixed values of the face centers. Swap one four-state matrix factor per face to fresh ancillas. The fixed sector becomes toric code times unrestricted ancillas. Compression forces a separate toric factor, excluding a pure doubled Fibonacci or S3 double. [Proof, §7](FLAGSHIP_GAP.md).

**A197 · ALIVE.** Test whether two exactly anticommuting string involutions can both have small leakage from a four-dimensional doubled-Fibonacci cylinder code. In the two charge bases a balanced single-bit sign has overlap eigenvalue −1/√5 for the squared modular matrix. All sign types force worst squared leakage at least 1/(1+√5). [Proof, §8](FLAGSHIP_GAP.md) and [256 sign tests](results/r10_cross.log).

**A198 · ALIVE.** Test sharpness on the four labels and one extra qubit. The two rotated label reflections have anticommutator −2I/√5. Adding equal ancillary X components cancels it and saturates the leakage inequality. The sharpness is for the compression problem. [Dilation and exact identities](scripts/r10_cross.py).

**A199 · ALIVE.** Bound a doubled-Fibonacci gap by cell commutators with crossing product strings. On one row and one column the A195 strings anticommute just at black while preserving all allowed bonds. Even a qutrit crossing suffices in general under the local scalar condition. [Conditional inverse-gap bound, §8](FLAGSHIP_GAP.md).

**A200 · ALIVE.** Put a vertex and plaquette charge on the two faces of one matched cell. With distant compensating partners held fixed, the mixed character saves strictly between J/100 and 3J/100 over separating them. [Sector and charge comparison, §9](FLAGSHIP_GAP.md).

**A201 · ALIVE.** Test whether the coupled bond is a rotated spin–orbital exchange of the usual factorized type, or a generalized XYZ dimer bond. The traceless left Schmidt space on the selected edge is closed under commutators and nonabelian. The two respective candidate spans lack closure or are abelian. [Proof, §9](FLAGSHIP_GAP.md).

**A202 · ALIVE.** Try a termwise positive parent for either exact vacuum. A191 has minimum edge eigenvalue 1/144. For A193 strict positivity of the matched-cell vector and a four-versus-two diagonal difference force both signs on every unmatched translation. All pairs have full rank, ruling out this parent on the same sites. [Proof, §9](FLAGSHIP_GAP.md).

**A203 · KNOWN.** Apply stability to whole commuting groups. Each group has a positive gap, and the local kernel maps to ordinary toric checks and pins with a constant collar. Michalakis–Zwolak 1109.1588 Thm 1 yields stability to small fixed-range perturbations. [Hypotheses, §9](FLAGSHIP_GAP.md).

**A204 · ALIVE.** Retain the interaction of A192 and select the toric sign sector by interference. The three different translations on one face close a triangle. Inserting them into an arbitrary exterior trajectory multiplies the sign by V and each rate is at least \(1-t\). The sign comparison and its dual select the positive sectors with charge gap greater than \((1-t)^3J/514\) for \(0\le t<1\). This statement leaves the neutral spectrum open. [Proof, §10](FLAGSHIP_GAP.md).

**A205 · ALIVE.** Test the neutral gap by a convergent creation-operator equation at \(t=1/16\). On one dual edge each exponential splits into two factors because creation operators sharing a site multiply to zero. The map contracts by at most \(81/125\). On the two-excitation subspace the energy correction is \(319/9720\) per bond at second order in M units. The full physical gap exceeds \(4J/25\) over the segment from zero. The toric phase follows along this path. Grouped frustration freeness remains unproved for the uniform extension. [Proof, §10](FLAGSHIP_GAP.md) and [rational tests](results/r10_uniform.log).

## Round 11. Unrestricted face exchanges and the cost of escaping them

The primary-text [screen](NOVELTY_GAP.md#round-11) preceded selection. Numbering of dihedral groups here continues to use group order. Each guess is restricted to the implementation in its row. See [FLAGSHIP_GAP2](FLAGSHIP_GAP2.md) for definitions and the extended proofs.

| Card | Guess and smallest instance | Exact test and verdict |
|---|---|---|
| A206 | Get S3 parallel transport by counting the two square-lattice Gamma hops separately. Test one edge. | **DEAD.** In Yao–Zhang–Kivelson (5) both coefficients contain the same sign. The four independent sign choices collapse to two before projection. |
| A207 | Make an order-three link by rotating a fundamental static Majorana bilinear. Test a real two-dimensional rotation \(R\) through 120 degrees against the identity coefficient. | **DEAD.** The left commutation test of [A14](BARRIER.md) needs \(R=R^t\). The off-diagonal difference is \(\sqrt3\) up to sign. A global rotation is allowed. |
| A208 | Use the double of S3 with combinatorial gauge symmetry. Count one triangular term. | **KNOWN.** Yu–Green–Chamon [Fig. 1](refs/r11_2411.03584.pdf) uses 36 matter spins before links. The microscopic symmetry alone does not certify the target. |
| A209 | Use a bare color star for the order-eight dihedral double. Test one star. | **KNOWN.** [Tantivasadakarn–Verresen–Vishwanath App. E](refs/r11_2209.03964.pdf) and [Iqbal et al. Fig. 2](refs/r11_2305.03766.pdf). The six flips alone have Hamming distance six and a nonzero matrix element, impossible for a sum of pairs on the bare bits. |
| A210 | Absorb the six-CZ sign into independent phases of two even triples. Test two binary coordinates per triple. | **DEAD.** With cyclic neighbors alternating b,c, the exponent is \(\sum_i b_i(c_i+c_{i-1})\). Modulo constants it is a nonsingular binary bilinear form. Its sign matrix has four orthogonal rows. A product of independent phases has rank one. |
| A211 | Keep the even triples and generate the star by declaring both original flips and individual CZ factors reducing symmetries. Test one incidence. | **DEAD.** A shift by nonzero u changes the bilinear sign by a nonconstant character on the second triple. Invariance would remove half its words. Invariance under all shifts of that triple then leaves zero. |
| A212 | Allow opposite center signs in the same vacuum of a commuting Gamma modification. Test a single face. | **DEAD.** The two sign eigenvectors are perfectly distinguishable by one local projection. Exact or vanishing-error local indistinguishability excludes this resolution of A196. |
| A213 | Make every microscopic pair commute and use a degenerate shared site. Test two overlapping edges. | **KNOWN obstruction.** [Bravyi–Vyalyi Lemmas 7–8](refs/r11_quant-ph_0308021.pdf) split a fixed local label into independent endpoint factors. In a ground sector a product over edges is possible. |
| A214 | Infer Pauli exchange from distant-leg commutation and six active commutators alone. Test one ququart. | **DEAD.** Three coordinate lines and three columns of a hollow conference matrix realize the graph with rank-one projections. They fail the shared-edge test. See §2. |
| A215 | Let arbitrary Schmidt rank and arbitrary fields evade a rigid face algebra. Test the three incident commuting face sums. | **ALIVE as a rigidity theorem.** Under the three noncommuting corners the leg algebras are binary and shared-edge commutation forces two complementary Pauli triples. No field survives. See §§1–3. |
| A216 | Try odd faces and bounded interacting groups after the reduction. Test one odd cycle and one pair of even cycles. | **ALIVE as a classification.** A single odd cycle has one radical direction. The unfixed multiplicity exponent on a torus is the number of components of the bipartite double cover plus half the odd-face count. Even periodic bulk with indistinguishable vacua decodes to just the toric code. See §4. |
| A217 | Infer a local string cost from the full gap alone. Test a closed ferromagnetic row with a weak selecting field. | **DEAD.** Flipping the entire row reverses each field but leaves all bonds invariant. The all-down cost is extensive while a local field can be arbitrarily weak. The rare-event or overlap hypothesis in §6 matters. |
| A218 | Use the pair of charge bases of the S3 double to detect a crossing. Test a single dimension-two charge row. | **ALIVE.** Its squared amplitudes in units of 1/9 are integers of odd sum. No sign assignment gives zero. See §5 for the full test. |
| A219 | Turn strip leakage into a size-independent obstruction by conditioning on all checks away from a crossing. Test two intersecting strips with cyclically ordered blocks. | **ALIVE.** Removing any one block erases logical information on a strip. The normalized square of the compressed string converges to identity in the low-failure regime. Only the intersection costs survive. See §§6–7. |
| A220 | Drop noncommutation of opposite *sides of a shared edge* as an input to A215. Cut one adjacency of the six-cycle. | **ALIVE.** The two end pairs use either the tensor or the direct sum of two doublets. Both force the middle pair to commute. [Block and support check](results/r11_local.log). |
| A221 | Seek the best possible crossing inequality in any pair of charge bases. Test two Hermitian compressions. | **ALIVE.** Rounding the sign of one at a time costs exactly its minimum modulus as a guaranteed factor. A qubit with a controlled rotation attains the bound for any basis. [Certificates](results/r11_cross.json), §5. |
| A222 | Test the rigidity theorem on the square–octagon lattice with uniform exchange. Solve one square and one octagon. | **ALIVE at L0.** Four ququarts, six pairs and a gap of \(2J[\sqrt{4+2\sqrt2}-1-\sqrt2]\). An illustration of the classified family. [Pairs](results/r11_pairs.json), [polynomials](results/r11_cycles.json), §8. |
| A223 | Bound the full gap without a local overlap condition by canceling a string on one block. Test the product C of the correcting involutions. | **ALIVE.** The probability of a block failure is at most \(\|[H,C]\|^2/\Delta^2\) since the corrected string misses the block. A219 then gives the size-independent [bound (12)](FLAGSHIP_GAP2.md#71-a223-remove-the-overlap-condition-by-a-local-detour). |
| A224 | Use only original Gamma centers for that cancellation on the honeycomb. Test two face rows by two columns. | **ALIVE.** Eight centers suffice. Under §7.2, a target requires some minority sign probability above \(1/192\), and a grouped change above \(19J/1000\) from A191. [Four exact torus checks](results/r11_clean.log). |

## Round 12 · Physical spin–orbital and Majorana magnets

The redirect supersedes an unfinished brief. Its [old entries](results/phys_cancelled_cards.txt) are inactive. The IDs here are the current ones. [Prior-art screen](NOVELTY_PHYS.md) preceded selection. P is the first column of each test. All viable platforms below can use individually addressed trapped ions, with a Pauli spin or a four-level ion carrying two Pauli doublets. A state-dependent force along a chosen local axis produces a compass pair and local resonant drives rotate the axes. For the material tests the alternative is a spin–orbit quartet or a d¹ Mott magnet. Unless specified the exchange magnitudes equal J. In the last column “one parity” means an ordinary gauging of total fermion parity in a gapped invertible band, restricted to the sixteenfold way. A failed solution leaving interacting matter is unclassified.

| ID | P screen, guess and smallest test | Verdict, including integrality |
|---|---|---|
| A225 | Honeycomb, two j=3/2 moments, Kitaev exchange. Try to use the three angular momenta as Clifford axes to get higher non-Abelian order. Test one ion. | **DEAD.** The spectrum of \((J^z)^2\) contains 1/4 and 9/4. No rescaling gives a Clifford involution. The interacting problem remains open. |
| A226 | Square, one quartet, two diagonal species of Γ exchange and a field. Count independent sign variables on a link to try for Ising squared. | **KNOWN.** Both hoppings contain the same sign in [Yao–Zhang–Kivelson (5)](refs/0810.5347.pdf). One parity, L0 when gapped and invertible before gauging. |
| A227 | Honeycomb, two spin–orbitals, Yao–Lee compass times Heisenberg, optional uniform oriented three-spin mass. Test the gauge flip of three species on a star. | **KNOWN.** The constraint changes all three signs together. The odd-three phase is [SO(3) level one](refs/1010.3724.pdf), L0. |
| A228 | Same two quartets, exchange \(\tau_i^a\tau_j^a\,\sigma_i^t P_a\sigma_j\) with \(P_x=(12),P_y=(23),P_z=1\). Try for a static S3 field. Test two incident links. | **DEAD.** The two transpositions fail to commute, but are fixed matrices. Their operators are multiplied by commuting scalar signs from disjoint bond Majoranas. Only the central signs fluctuate, one parity. |
| A229 | Two d¹ quartets, honeycomb SU(4) permutation. Try to retain a Kitaev orbital flux while coupling spin liquids. Test a bond leaving a hexagon. | **DEAD.** SWAP conjugates the nontrivial orbital factor at the inside end to the outside site. The resulting commutator cannot cancel against another exiting edge on that site. The interacting SU(4) order remains unclassified. |
| A230 | Two spin–orbitals, Yao–Lee plus pure spin Kitaev exchange. Try a second mobile gauge while conserving orbital signs. Test one added z bond. | **DEAD for the original free solution.** The spin term is a product of two matter parities, degree four. Its commutator with one of those four Majoranas is a nonzero cubic. Flux conservation alone leaves the integrality question open. See [Akram et al.](refs/r10_2507.21226.pdf). |
| A231 | Put an ordinary regular S3 rotor on every orbital link for a double. | **DEAD on P.** Six levels on one site. A finite-group double would be integral. |
| A232 | Try three on-site mutually commuting Pauli triples in one quartet to obtain three independently gauged compass copies. | **DEAD on P.** A unital representation of \(M_2^{\otimes3}\) needs dimension at least eight. The proposed product is weakly integral. |
| A233 | Square, one spin–orbital quartet. Try to generate an odd Chern band using only the two directed rank-one exchanges (1) below at zero mass. Test momentum \((0,\pi)\). | **DEAD for a gapped flat sector.** Its entire two-by-two symbol vanishes. One parity would still give L0. |
| A234 | Same quartet plus field \(JQ\). Try for a rigorously selected chiral non-Abelian layer. Test one perpendicular turn and a full square. | **ALIVE.** A rank-one positive crossing occurs after reflection on each axis. The oriented four-step trace is −1/4. One parity, L0. [Solution](FLAGSHIP_PHYS.md). |
| A235 | Two such quartets per cell with on-site-pair Ising exchange \(JQ_1 Q_2\). Try to condense a pair by a still-quadratic coupling. Test the two matter pairs. | **DEAD for that reduction.** \([Q_1 Q_2,c_1]=-2i d_1 Q_2\), a cubic in unfixed matter. The actual interacting phase is unclassified. |
| A236 | One quartet plus a central Ising spin, axial exchange within the square lattice and \(J/4\) Ising coupling to its four corners. Can four equal neighbors produce a mass by spontaneous order? Test one mixed neighborhood. | **ALIVE.** A mixed neighborhood has mass at most 1/2 in modulus. The uniform free-vacuum energy density has a strict curvature bound. Reflection converts this to a local cost. One parity, L0. [Mass bound](FLAGSHIP_PHYS.md). |
| A237 | Same two sites and two amplitudes, compass exchange on both diagonals, central spins shared. Seek two independent chiral Ising sectors with a translation twist. Test a primitive translation and the two Gauss stabilizers. | **ALIVE.** Even and odd square corners form separate connected matter graphs. Translation interchanges them and the center fixes the same mass on both in the ordered vacuum. Two parities, L1 product, weakly integral. [Full test](FLAGSHIP_PHYS.md). |
| A238 | Same two-site A237. Could a flipped island of center spins dynamically gauge the sheet swap and give a permutation orbifold? Test a single flipped center. | **DEAD.** Only four mass coefficients change. A path of any length in the hopping graph still preserves corner parity. No permutation flux. Even finite permutation gauging would preserve weak integrality. |
| A239 | A237 with a sheet-exchange boundary across one cycle, the same compass axes on the redirected bonds. Test two rectangular sheets glued cyclically. | **ALIVE.** The connected graph is a single twice-long torus and has three low states per orientation. This is a closed extrinsic twist of the L1 product, with no new intrinsic particles. [Boundary test](FLAGSHIP_PHYS.md). |
| A240 | Two sites, two couplings as for A237, with axial compass exchange at distance two. Try to realize noncommuting permutations of four non-Abelian sheets using space symmetries. Test one quarter-turn against a translation. | **ALIVE.** The translation flips the first parity bit. Its conjugate flips the second. The image on sheets is dihedral of order eight. Four independent Ising factors are still weakly integral, L1. [Variant](FLAGSHIP_PHYS.md). |

## Round 13 · Interactions and local sheet exchange

**P first.** All surviving devices use individually addressed four-level spin–orbital ions and, where specified, two-level Ising ions. The two-body force and field implementation, including the doublets inside the link ions, is specified for both families in [FLAGSHIP_PHYS2](FLAGSHIP_PHYS2.md). The numbers below count physical ions per primitive translation. J denotes a compass scale. A weak-coupling statement uses a single size-independent perturbation parameter. All comparisons use the same P filter. [Prior art and NOV 29](NOVELTY_PHYS.md#round-13--dynamics-of-the-selector-and-gauging-the-layer-exchange).

| Card | P screen, guess and smallest test | Verdict |
|---|---|---|
| A241 | Two ions, A237 plus a transverse field h. Eliminate a centre with a constant denominator to get a quartic term of order h². Test one flip against an exiting compass bond. | **DEAD for this calculation.** The change is \(-2g Z_p\sum_{i\in p}Q_i\), whose commutator with the bond contains a nonzero \(Q_i P_i P_j\). Even its eigenvalue depends on the corners. No conclusion about the perturbed magnet. |
| A242 | Three quartets and one centre in a cell, two compass directions per sheet, field J and spokes g, centre field D. In the fast-centre expansion try for a non-Gaussian interaction. Test one centre and two overlapping centres. | **ALIVE as an exact interaction calculation.** At \(J=g^2/D\) the pair is \(-g^2 Q_iQ_k/D\) at K=2. The canonical K=4 term includes the double commutator with exchange. [Bloch recursion](results/phys2_primary.log), §§1–2. No inference of stability in this scaling. |
| A243 | A242, three incident chiral Majorana channels. Seek a diagonal SU(2) level-three current algebra at a junction of unmodified branches. | **DEAD.** The three branches have c=3/2, below 9/5. The unitary coset would have negative c. This test does not constrain edge reconstruction. |
| A244 | Two ions. Use displacements (2,1), (−1,3), seven short spokes and the same fields. Try the Hu–Kane interaction. Test a single seven-channel contact. | **DEAD for the direct match.** Independent parity forces a diagonal right-left bivector tensor. The rank-14 octonion projector has 42 off-diagonal entries. A coordinate Lie subalgebra of so(7) cannot have dimension 14, even after changing the two bases. [Exact test](results/phys2_primary.log). |
| A245 | Four quartets and one centre as in A242. Try to generate the four-distinct-flavor term with the fourth cumulant. Test four different spokes. | **DEAD.** Its coefficient is \(3g^4/D^3\) on four Q's, eight Majoranas, even in every sheet. The K=4 dressing of a bond cannot supply the missing parity. |
| A246 | The three-sheet cell of A242 with a direct pair U of mass axes, four amplitudes J,D,g,U. Seek a Mong-style chiral transfer by single intersheet Majorana hopping. Test one proposed transfer on the component parity projectors. | **DEAD for that mechanism.** An odd operator on either component has zero compression at fixed links. The sheets also lack the input chiral three-state clock theory. This does not exclude a transition at strong coupling. |
| A247 | Two quartets and two Ising link spins. Try to gauge by multiplying the whole exchange by a link sign. | **DEAD on P.** A generic three-site conditional exchange has neither the chirality nor the ring form. |
| A248 | Four ions. Two sheet quartets and two link quartets with the two-body routing terms of A252, no faces or electric flips. Try to gauge by static switches. Test a vertex frame change. | **DEAD.** The two local switch assignments related by the frame are orthogonal and degenerate, since every switch Z is conserved. Each gauge orbit gives at least \(2^{L^2-1}\) states. |
| A249 | Put a switch and two independent transverse transmission doublets on one bond ion. | **DEAD on P.** This requires eight levels. |
| A250 | Four ions as in A248. Use both transverse axes of the same excited doublet for the symmetric and antisymmetric channels and retain its z field. Test the outgoing frame on this ion. | **DEAD for an on-site unitary frame.** Keeping \(T^x,T^z\) while reversing \(T^y\) violates \(T^z T^x=i T^y\). This includes arbitrary joint unitaries with the switch that have the stated action on the three axes. |
| A251 | Two edge doublets and two centre quartets with signed Ising bonds and transverse fields. Test the 16 boundary assignments of a square for an even flux preference. | **KNOWN.** [Chamon–Green–Yang](refs/phys2_1908.04791.txt), (2)–(9), dual square. The exact selector distinguishes four fields of modulus 2 from one of modulus 4. [Check](results/phys2_check.log). |
| **A252** | **Six** quartets. Use A251, one transverse channel per link, direct symmetric compass exchange and opposite-link doublet exchange. Test one edge and the four faces around a vertex at K=2. | **ALIVE, R2/L1 conditional.** The layer connection fluctuates with an exact gauge symmetry and [dressed loops](results/phys2_loops.log). The generated electric term flips links with no matter swap. [Charge and loop costs](FLAGSHIP_PHYS2.md#81-a-charge-gap-for-the-complete-second-order-hamiltonian) hold at K=2. A uniform gap conjecture on the full path remains. [Integer resolvent](results/phys2_check.log), [signed cover](results/phys2_cover.log), [NFR](results/phys2_verify.log), §§4–9. |
| **A253** | Three to five quartet sheets with one centre, identical on-site and compass scale J, transverse centre scale D=J, weak g or direct U. Can weak interactions destabilize the product? Test the two-mode encoding, one reflected seam and a periodic flux array. | **ALIVE, R1/L1 product.** For sufficiently weak size-independent couplings the order stays Ising to the qth power. The K=2 kernel is retarded for the dynamical centre and K=1 for U. [Proof §3](FLAGSHIP_PHYS2.md), [algebra](results/phys2_primary.log). The theorem does not cover a large intersheet interaction. |

## Round 14 · Charge selection on the chiral double cover

[Prior-art screen](NOVELTY_PHYS.md#round-14--implementing-the-full-exchange-generator). The target throughout is the ordinary exchange gauging of two equal-handed Ising orders. The ion counts refer to physical sites, including all duplicated or frozen bits. P precedes the algebra test.

| Card | Physical guess, smallest test and verdict |
|---|---|
| A254 | **DEAD on P.** Take A252 (10) literally on six quartets. Even undressed, the two matter ions and four distinct link ions of one star exceed three-site support. |
| A255 | **DEAD on P.** Try regrouping four independent flips around a vertex into pairs on ions. Even the best single star uses two link quartets plus the two matter quartets. |
| A256 | **DEAD.** Two quartet ions with SU(4) exchange. Try making their full swap an on-site involution by an arbitrary joint basis change retaining two four-level factors. Its multiplicities 10 and 6 would both have to be multiples of four. |
| A257 | **DEAD on P.** Compile the two-ion swap times the four switch flips by Mølmer–Sørensen conjugation. Its nonzero fully supported Pauli component remains a six-site Hamiltonian term. |
| A258 | **DEAD.** Six A252 ions. Replace both opposite-link forces by on-vertex SU(4) swaps at j. Each Z string is still conserved and every star change gives an orthogonal isospectral sector, by (6) of [Round 13](FLAGSHIP_PHYS2.md). |
| A259 | **DEAD.** Same six ions and magnitudes. Keep only horizontal opposite-link exchange. Every vertical Z remains conserved. The vertical projection of the vertex gradients has binary rank \(L^2-L\), so the symmetry still forces exponential multiplicity. |
| A260 | **DEAD for a second-order star.** Replace the two opposite pairs at t by just the NE incident pair. Its two odd squares uniquely identify the vertex. Only the reverse returns to the slow manifold in two moves. [Incidence test](results/phys3_check.log). |
| A261 | **DEAD for a cocycle change.** Reverse the horizontal drive in the A265 pair magnet. Conjugation by switch Z on a perfect matching of horizontal edges changes exactly these signs without touching any transmission or field. [Matching test](results/phys3_check.log). |
| A262 | **DEAD for a K=2 gauging.** Replace opposite pairs at t with individual resonant F drives at t. The two odd faces determine one edge, so two moves only return. The K=4 model with single flips has not been excluded. [Incidence test](results/phys3_check.log). |
| A263 | **DEAD through K=4.** In A265 address the upper transition \(X(1-T^z)/2\) on both ends of each weak electric pair. It kills the initial doublets. A return with net switch change requires two pair drives, exhausting degree four before any doublet excitation. |
| A264 | **DEAD for equal routing.** Use the A265 list with the controlled target force \(Z T^y\) in place of \(Z T^x\). The ordered two-hop cross amplitudes are opposite imaginary numbers. The sign-dependent channel vanishes. [Ion test](results/phys3_check.log). |
| **A265** | **ALIVE, R1/L1 with the fixed-small-ratio qualification.** Keep both opposite-link forces at j, all other pairs as in (5). Chiral transport starts at K=2. The full fourth coefficient includes a bare star and interacting neutral terms. A charge-preserving flow compares this with an actual Gauss energy. [Model and hypotheses](FLAGSHIP_PHYS3.md) · [Independent free words and face solve](results/phys3_words.log) · [Disk tests](results/phys3_disk.log). |
| A266 | **ALIVE, R1/L1 at K=2 for fixed drive fraction.** Same six ions with sheet field j and opposite pairs at \(\gamma t\). Magnitudes \(D,t,j,\gamma t\). The four single-particle corner values of \(\epsilon^2\) at mass \(1/2\) are \(25/4,1/4,1/4,9/4\). One parity crossing survives. [Uniform parameter region and proof](FLAGSHIP_PHYS3.md#8-a266--second-order-for-a-fixed-drive-fraction) · [Independent tests](results/phys3_half.log). |

A258–A265 use the same six four-level trapped ions, one- and two-ion couplings of magnitudes drawn from \(D,t,j,2j\), and the implementation in [§1](FLAGSHIP_PHYS3.md). For A258 use direct flavor exchange, for A260 change the addressed pair, for A261 change the optical phase, for A262 drive the selected carrier, for A263 change the transition, and for A264 shift the phase by a quarter cycle. The tests rule out the specified reductions. They do not classify alternative phases.

## Round 15 · Compact gauging, A267–A278

The filter is applied to physical sites, including link and auxiliary ions. The cheap tests below address specific proposals. None bounds the minimum size for general S₃ gauging. All ions in the trials are addressed trapped-ion levels as in [§1 of the new model](FLAGSHIP_PHYS4.md). The four sheet ports and positive mass are the square model's. For a failed transport channel the test is local, so granting perfect flatness and projection only strengthens the test.

| Card | Physical guess, smallest test and verdict |
|---|---|
| A267 | **DEAD on P.** Three sheet quartets plus two individual regular S₃ ions would need six levels on each of the latter. |
| A268 | **DEAD on P.** Split each regular ion into a trit and bit, store a copy at each end for Ising locking. This site assignment uses 3 + 2·2·2 = 11. |
| A269 | **DEAD.** Store g(0),g(1) on two three-level ions per edge, plus the three sheets. A pair compass force from the right-hand port 2 to just the first label cannot tell 012 and 021 apart. Using both labels restores the indicator of g(2) by subtraction. An additive readout of the parity still fails, since its signed sum over the six frames would have to be zero instead of six. |
| A270 | **DEAD.** In a six-site trial with three sheets, two sign-controlled link ions and one packed selector, the identity and (012) give exactly the same exchange, already wrong on a single occupied flavor. |
| A271 | **DEAD.** Three sheets, two trit/bit links and one packed doublet per direction (eight ions including both auxiliary bits on one ion). The eighth ion would supply a single real virtual channel on each link. After the direct uniform channel, even identity transport requires rank two on the zero-sum plane. A single outer product has rank at most one. |
| A272 | **DEAD.** On the seven-site trit/bit encoding use just cyclic shifts of the trits as the electric drive. Sign bits then commute separately with the Hamiltonian. The local frame orbit has size three. |
| A273 | **DEAD.** Use only one transposition per local generator in the same encoding. Its group average on a free six-element star has rank three. This fails full projection even granting the desired controlled transport. |
| A274 | **DEAD.** Use two four-level clock ions, two sheets and two qutrits with a sign-only transmission. Using X + X† drives and only Z²-dependent link forces makes X² on each link a separate integral. This does not impose the flatness of Z₄. In the X² = 1 sector the clock reduces to a binary switch. |
| A275 | **DEAD for the twist.** Use the six sites of A278 at electric amplitude t with positive matrix elements in the three electric permutations before their common negative coefficient. Their product is the unsigned gradient, the ordinary exchange gauging of A265. |
| A276 | **DEAD for the twist.** In A275 conjugate the two outer corner drives by the sign (−1) raised to bottom times left on their square, and transform the centre by the same sign on its A ion. This is a product of one-ion diagonal basis changes. It cannot change the extension. |
| A277 | **DEAD.** Send both port forces to the 01 line of the same qutrit in A278. The (1,1) entry of the excited inverse is 2/3 for either sign. No straight/crossed distinction remains. |
| **A278** | **ALIVE, R1/L1, K = 3 at sufficiently small fixed ratio.** Use different lines, enforce a face with the two doublet pairs at diagonally opposite corners, and apply the three signed electric exchanges. [Construction and proof](FLAGSHIP_PHYS4.md) · [independent checker](scripts/phys4_check.py) · [prior art](NOVELTY_PHYS.md). |

The extra seventh site in A269 and A272–273 is the second three-state label or parity bit for each link that cannot share a single four-level ion with the first. A271 adds one ion for the two independent intermediate excitations. The physical controls in the failed trials are level splittings, carrier transitions, copy-locking Ising pairs and signed compass forces. No multisite Gauss penalty counts as a microscopic force. The single-link and single-star idealizations only test necessary conditions on these choices.

## Round 16 · Cyclic permutation of three Ising sheets

The physical filter comes first. The surviving site budget uses three four-level sheet ions, four end trits carrying independent local charges, and a single ion for two internal spins. See [the link bound and physical terms](FLAGSHIP_PHYS5.md). The smaller tests use subsets of these sites and the same trapped-ion platform. The target in each case is ordinary cyclic gauging. Tests only exclude the stated mechanism. Here p and q are end charges, γt is the electric drive, and j = t²/D.

| Card | Guess and smallest test | Verdict |
|---|---|---|
| A279 | Put the two pin spins on separate ions with the three sheets and four end trits. | **DEAD on P**, nine sites. |
| A280 | Give each edge just a regular trit and use first-order pairs. At arbitrary g a sheet–sheet pair is independent of g and must average both indices separately. The routed matrix has rank three. | **DEAD** for direct exchange. |
| A281 | Add one fourth virtual level per edge. One simultaneous eigencharacter of the two endpoint actions can mediate at most one unordered electric transition among three required. | **DEAD** at second order, [bound](FLAGSHIP_PHYS5.md). |
| A282 | Give each edge a trit and a doublet with independent endpoint actions. The second end is missing at least one character on the link's matched subspace. | **DEAD** before perturbation. |
| A283 | Pair two trits per edge with p+q=0 and transmit by cyclic hopping alone. Matching returns at order two but the physical shifts of g are absent to every order. The simultaneous opposite transfer on each edge commutes with the Hamiltonian. | **DEAD** for energetic gauge projection. |
| A284 | Lock p=q instead and keep positive charge convention at both ends. The constant frame acts as ω² on the matched word (1,1), although it must fix each pure link. | **DEAD** for the prescribed action. |
| A285 | Add a single-end transverse drive −t(C+C†) to A283. In the fast kernel one end picks p=0 at order one with cost 3t for either other value. The electric update is present even on a single edge and removes both routed hopping channels from the new low block. | **DEAD** for the order-two route. |
| A286 | Dress the outgoing trits by the two internal spins, using the uncorrected positive cyclic hop of A283. The returning horizontal transfer has phase −ω. Together with the uniform channel the circulant weights are 2,2,−1 in some order. | **DEAD** for literal permutation bonds. |
| A287 | Correct the phase, use the two crossed electric axes, and omit the neutral force. The right rung costs 2j while left and direct cost j. | **DEAD on P** with independently weak drive and generic fixed small ratios, five magnitudes D,t,γt,j,2j. |
| A288 | Couple the incoming trit phases to the transverse fields of their own pinned spins only. Each field already has projected matrix element cos(2π(p+q_in)/3) at first order. The two spin responses separate and their connected second-order cross term vanishes. | **DEAD** for second-order star selection. |
| A289 | Use both crossed axes with the same sign. The double excitation gives +cos(x+y)/4 in the second-order energy. After vacuum projection either nonzero charge beats zero at this order. | **DEAD** for neutral selection. |
| **A290** | Cross the axes with opposite signs and supply a neutral force at each target port. The double excitation now gives −cos(x+y)/4. The linear mixed terms change a pair of binary flux signs. | **ALIVE** subject to the [proof and scope](FLAGSHIP_PHYS5.md), [independent tests](scripts/phys5_check.py) and [prior art](NOVELTY_PHYS.md). |

## Round 17 · Small-cell Fibonacci and the six-ion question

Apply P before the test. Sections refer to [FLAGSHIP_PHYS6.md](FLAGSHIP_PHYS6.md). All honeycomb trials use addressed ions with binary levels or a spin and orbital on one quartet, equal-strength diagonal blockade contacts D and compass contacts −t, unless specified. The trials seek the standard doubled Fibonacci net. The chiral trials seek the spin-3/2 SU(2)₃ droplet. [Prior-art screen](NOVELTY_PHYS.md#round-17--physical-fibonacci-tests). ALIVE below labels a result about the indicated mechanism or bound, never a physical L2 phase.

| Card | Guess and smallest test | Verdict |
|---|---|---|
| A291 | Three edge spins, arbitrary asymmetric pair penalties, one vertex. | **KNOWN obstruction.** The third Boolean difference vanishes for pairs, yet is strictly positive for three positive singletons and zero on the five legal words. Extends the symmetric test in FFNWW (1). |
| A292 | Use the FFNWW §II C spin-3/2 bond encryption directly as an independent-edge net. Test adjacent hexagons. | **DEAD.** Their occupied endpoints induce a graph. Occupy the perimeter and omit the common edge. All vertices on it participate, forcing the missing edge. |
| A293 | Pack independent edge bits in quartets without copying, requiring each honeycomb vertex check on a pair. | **DEAD.** On N faces 2N corners require distinct paired bits, but there are at most floor(3N/2) pairs. |
| A294 | Two quartets per cell, copy only z, put x at A and y at B. Try cyclic SU(4) ring exchange on the six quartets. | **DEAD as dynamics.** The minimal pair layout realizes every vertex. An ordinary cyclic permutation fixes the empty word. |
| A295 | On A294 switch to directed x,y compass flips and z exchange of both copies. Test one z contact in a filled net. | **DEAD as a leading plaquette.** The z flip between two legal states already acts at first order. |
| A296 | Regroup the square self-dual net with two bits per site to implement its vertex penalties as pairs. | **DEAD.** A four-edge vertex consumes two disjoint pairs, exceeding the one available per square. The full FIT model also needs Jones–Wenzl terms. |
| A297 | Use the fourth-order Eck–Fendley Hamiltonian directly. | **DEAD on P.** Seven-label recoupling actions on a constrained input, (39), (E3), are outside the native contact list. |
| A298 | Make all leading hops nonpositive by rephasing legal words. Test a three-state cycle on one face. | **DEAD.** A triangle exclusive to one face has negative cyclic product for W. Compressed heat kernels exclude the literal leading sum for stoquastic drives in these coordinates. §1. |
| A299 | Put independently readable copies of all three half-edges at each vertex, grouping two into a quartet. Allow arbitrary pair exchange through fourth order. | **ALIVE as a bound.** Some vacuum resonance changes at least ten sites, even for nonuniform groupings. §2. |
| A300 | Share each z spin and drive both types of turns through a y mismatch. Test the full hexagon including spectators. | **ALIVE for the order bound.** Four pair moves suffice on empty exterior. A filled environment permits second-order hopping. §§2–4. |
| A301 | Hide the golden matrix in an arbitrary local unitary on the small cells, starting with ordinary arithmetic exchanges. Test two crossing charge cuts. | **ALIVE as an obstruction.** The product of two vacuum support projections has a forbidden conjugate. §5. |
| A302 | Use the full Greiter–Schroeter–Thomale spin-3/2 parent. | **DEAD on P.** Long-range coefficients and a symmetrized three-site product in (20). |
| A303 | Find a finite-range frustration-free parent for the three symmetrized Laughlin layers, starting with a spin pair. | **ALIVE as an exclusion.** Every n-site cut has rank \(4^n\) for \(N\ge 9n\) in the finite open droplet. §6. |
| A304 | Absorb a trit into an A290 sheet by using only its port algebra. | **DEAD.** The ports on one ion already generate the full 4 by 4 matrix algebra. §7. |
| A305 | Replace the two outgoing trits by one total charge, plus two heads. Allow a spare level on each, arbitrary positive pair constraints and superpositions in degenerate characters. | **ALIVE as a conditional six-site exclusion.** Eight product words escape the tests. The desired sum code contains at most three of them. §7. |
| A306 | On the three-site cell allow compass contacts at graph distance two. Reconnect the four moves around the alternating hexagon. | **ALIVE for a sharp range bound.** The full transition survives at fourth order without earlier hops. Equation (10a) isolates an unavoidable second-order potential even after tuning each matrix element on these flips. Uniform couplings give a trivial gapped phase at small fixed ratio. §§3–4. |
| A307 | On A294 or (3), add ordinary cyclic quartet exchange to arbitrary signed pairs. Test the exact vacuum under a copied-occupation rotation. | **ALIVE as an exclusion.** Every pair marginal and the ring energy survive a rotation that changes the vacuum. The conditional plaquette error is \(4/5\). §2 and [exact disk calculation](results/phys6_rotation.log). |
