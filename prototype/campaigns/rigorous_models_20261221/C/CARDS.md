# Thread C cards

### C01 · KNOWN · A qutrit endpoint of Haagerup condensation
Guess that the intermediate lattice theory gives the ordinary qutrit toric code anyons. On the two Dynkin trees, the endpoint columns of the inverse Gram matrices have order 3 and half squared lengths 2/3 and 1/3. Their determinants are each 3. The invertible map (i,j) ↦ (j−i,j+i) takes q to charge times flux divided by three. The pointed braided classification (Joyal–Street, or DGNO §2.11) upgrades this to equivalence, including the positive ribbon structure. This compares anyons, losing the absolute c=8 invertible layer. See scripts/discriminant.py, results/discriminant.txt. Arhancet 2611.03560 §2.4 gives precisely these lattice and branching data. Riesen 2610.13933 is an announcement.

### C02 · DEAD · Obtain the inverse by a finite gauging of qutrits
Try adding a finite gauge register per link to D(Z3). Already the total dimension test fails. Put d=(3+√13)/2, D=1+d². The dimension changes from 9 to 9D², whereas an ordinary faithful G-crossed extension followed by equivariantization multiplies by |G|². See results/discriminant.txt. This excludes the specified mechanism for every finite G.

### C03 · KNOWN · A two-channel condensate, target Z(H3) in reverse
Guess that a two-state flag attached to qutrit links could select the condensate. First test its algebra on a single bbb tree. In the convention of the MTV repository let s=F[1,1] in the bbb→b block, and set m(bb→b)=1, m(bb→1)=(12−s)/13. All channels, including the ten unwanted ones at output b, pass. The categorical wall is known, see Arhancet 2611.03560 Prop. 2.2 and §2.4, and the proof below. A two-summand object does not supply a two-dimensional microscopic register with those fusion operations.

The argument is independent of the status of any proposed VOA. The pointed subcategory P of H3 is Vec(Z3) with trivial associator (2611.03560 §6.5 and references therein). Apply DMNO Thm. 4.10 and its relative-center argument, made explicit in Arhancet Prop. 2.2(5), to P ⊂ H3. One gets a connected étale A ⊂ I(1) of dimension dim(H3)/3 = D with local modules Z(P). Among nontrivial twist-one simples the dimensions are d²,D,D. Connectedness and the dimension therefore force A = 1 ⊕ b with dim b = d². The pairing to 1 is nondegenerate. Because b⊗b contains each simple once, a nonzero bb→b coefficient can be set to one by a change of object coordinates. If zero, the F equation into the third channel forces bb→1 zero as well (F[1,3] is a unit in the calculation). The same equation fixes the normalized ratio uniquely. Thus the checked multiplication in the physical embedding represents this étale algebra. We do not deduce separability just from modular branching.

scripts/get_symbols.py pins the authors' Git tree and authenticates each CSV by blob id. scripts/haagerup.py uses the entire R file and every F block with four labels in {1,2}, working modulo the degree-48 polynomial. See results/get_symbols.txt and results/haagerup.txt. CSV columns five and eight are the right and left channels respectively per the repository README, using MTV (2.2) to transport the left tree. Transposing changes the ratio. The archive's algebraic part alone totals 1,669,389,795 bytes. No whole-center pentagon rerun or unitary-gauge assumption.

### C04 · ALIVE · Exchange-gauged decorated bilayer
Put a transverse-field Ising spin on each strong bond of two overlaid honeycombs, gauge their exchange, and pack one weak and one half-strong link bit per ququart. The minimal loop uses four weak links and two through-trimer paths. The target is the untwisted double of the dihedral group of order eight. See [the flagship](FLAGSHIP_C04.md), [the independent test](scripts/check_c04.py), [the center certificate](results/r3/d4_verify.txt) and [the earlier walk calculation](scripts/cover.py).

### C05 · DEAD · Iterate finite gauging and condensation to get Fibonacci
Guess that alternating two operations on Ising or abelian layers can evade the integer obstruction. Test a single connected étale A in a weakly integral nondegenerate braided C. Write N=FPdim(C), a=FPdim(A). For every number-field embedding, |σa|≤a, by the spectral radius of fusion matrices. But FPdim(C_A)=N/a is a fusion-category dimension, also maximal in absolute value among conjugates (apply the same bound termwise to its sum of squares). Hence |σa|=a. The summand 1 forces the common phase to be +1, so a is a rational algebraic integer. In fact every simple summand has integer dimension by equality in the triangle inequality. Thus FPdim(C_A^0)=N/a² is integral. This uses DMNO, “The Witt group of non-degenerate braided fusion categories”, §§3–4. A fusion subcategory is weakly integral by ENO, “On fusion categories”, Prop. 8.27 (each squared simple dimension is an integer). Products and finite extensions/equivariantizations multiply dimensions by integers. Induction proves the claim for this closure class. No classification of arbitrary static-field Hamiltonians or of reverse condensations follows.

### C06 · DEAD · Bare exchange-gauged honeycomb
Keep the two layers at a vertex in one ququart, store each independent link bit in one site packing at most two bits, and minimally couple the bonds. A trivalent vertex needs a pair of incident bits co-located if its swap Gauss term is to be at most three-body. A pair can serve only one vertex on a simple graph, hence V disjoint pairs would require 2V bits but there are 3V/2. This kills that packing. C04 changes the graph.

### C07 · DEAD · Hermitian Jones rails on ordinary spins
Try to force Fibonacci amplitudes on each rail by a rank-one orthogonal two-qubit Jones projector P=|ψ⟩⟨ψ| and the TL relation P12 P23 P12=φ⁻² P12, with φ=(1+√5)/2. Write M for the normalized two-by-two coefficient matrix of ψ. The overlap map between the two embedding isometries ψ⊗I and I⊗ψ is an M times a conjugate matrix up to transpose. Its determinant has modulus |det M|²=t(1−t), with t a squared Schmidt coefficient. The relation requires modulus φ⁻²>1/4, impossible. Even for two different adjacent projectors the product of the two determinants has the same upper bound. This excludes that positive-metric tensor-product realization at q=exp(iπ/5). It leaves path-space and non-Hermitian XXZ constructions untouched. See results/cards.txt.

### C08 · DEAD · Pure blockade flips as a golden-chain bond
Try the blockade Hamiltonian −ΣPXP on rows, identifying 1 with a Rydberg excitation. The paths do have the correct adjacency. For external labels τ,τ the vacuum-channel projector is the outer product of (φ⁻¹, φ⁻¹ᐟ²), so has unequal diagonal entries. A flip plus scalar cannot equal it. This rules out the bare identification. Feiguin et al. 2007 and Lesanovsky–Katsura 1204.0903 describe the golden chain and the additional couplings. scripts/cards.py uses the checked Fibonacci fixture. The complete N/F/R check appears in results/fib_native.txt and the small scalar replay in results/cards.txt.

### C09 · DEAD · Gauge a single diagonal Fibonacci line between adjacent chains
Try to repeat the diagonal layer construction with just the two line types 1 and X=τ⊠τ*. On two lines X²=1+X+1⊠τ*+τ⊠1. The proposed two-object fusion subcategory does not exist. This obstruction does not forbid the diagonal algebra, which uses a multiplication projecting out channels. Compare Liu 2604.27363 §IX, around (72)–(74), which treats Rep(G) by cutting the lines open. The Fib fusion table is in results/fibonacci.spec.json.

### C10 · DEAD · Exact trivalent Fib branching by pairwise blockade alone
On three independent bits accept 000,011,101,110,111 with common minimum energy zero and penalize the other three states. Any diagonal energy of degree ≤2 has zero alternating cube sum. The three forbidden strings all have the same parity, a contradiction. The argument also applies to diagonal expectations if a quantum two-body operator has exactly this coordinate ground space. See scripts/cards.py. Ancillas and a genuine three-spin penalty are outside the test.

### C11 · DEAD · Bare split-link τ corner in perturbation theory
Put one label bit and one flag bit on each honeycomb half-link. Penalize each edge by Δ times the complement of matched labels and a flag Bell pair. Impose branching at each vertex. Use the Hermitian part of the bare corner kernel F^{τ a c}_{b′}[a′,b] for (a,b)→(a′,b′) with spectator c. Toggle both participating flags by X or Z according to the two faces along each link. Both disturbed links cost Δ each. Through second order only two hits at the same corner can restore both flags. For unit spectator the kernel on bit pairs 00,11 is [[0,1],[1,1]]. Its squared diagonal is (1,2). For spectator τ the 01 and 10 return weights are u=((1+1/φ)/2)²+((1+1/√φ)/2)²>1. Thus the total vertex energy in units −g²/(2Δ) changes from 3 on 000 to 2+2u on 011. A single filled hexagon splits from the vacuum before a face can flip. See scripts/cards.py. C12 tests a proposed unitary repair.

### C12 · DEAD · Replace a corner by a reversible 2-channel scatterer
Try to make C11 exactly solvable via a walker moving around a face with a unitary scattering matrix at each vertex. On the unit-spectator corner preserve the three nonzero transitions required by τ fusion. The matrix [[0,a],[b,c]] has column inner product b* c (star denotes conjugation), nonzero in every such gauge. Additional channels are essential for this precise walker ansatz. See results/cards.txt.

### C13 · DEAD · Use a Z₂ flag string to extend the Z₃ honeycomb code
Split the six H3 labels as a qutrit and an invertible/noninvertible flag. Assume that a closed Ising string toggles the flag at two edges per vertex, so starting with all flags zero leaves even parity. Already ρ²=1+ρ+αρ+α²ρ allows an all-odd vertex. Of the 63 allowed oriented triples, 27 have three odd legs. scripts/cards.py checks this fusion ring and its associativity. The flag cannot be a conserved string parity. This does not rule out interacting flags with branching.

### C14 · DEAD · Generate the Jones–Wenzl relation by packing loop spins
Place one smoothing bit per node of a four-valent woven graph and use disk-kernel projectors. On a connected patch the map sends a word to its boundary pairing times φ per closed circle. Its Gram form in Fib glues the boundary pairings with the same weight per circle. For two triangles on opposite sides of a square the three facial kernels already reduce the patch to 13 dimensions. They produce no root-specific relation because only 13 matchings occur. Moving the triangles to adjacent sides gives 14 distinct matchings of rank 13, a genuine Jones–Wenzl relation. See scripts/planar.py and results/planar.txt.

The intended translation-invariant packing requires every ordinary facial test supported on at most three sites and the six-bit adjacent patch supported on three sites. Take a simple four-valent cellular torus graph with simple facial boundaries, any two faces meeting in at most one edge or one vertex. Packing disjoint pairs, a face of length l needs at least l−3 internal pairs. Summing gives exactly V (E=2V and F=V). At most V/2 pairs are available and each can serve at most two faces. Thus every pair must lie on a graph edge and no triangle may contain a pair. The two triangle apices then have no eligible partners in the six-node induced patch, assumed to have only its eight diagram edges. This rules out that simultaneous packing. Compare Fendley–Isakov–Troyer 1210.5527 Eqs. (8)–(13).

### C15 · ALIVE · Dynamical Fibonacci charges on a subdivided honeycomb
Two four-level sites store a trivalent node with a mobile τ tail. A four-level link is empty or remembers the three allowed ordered labels of a τ insertion. Allow pair sources only at A ends of z links, and hopping elsewhere. A shortest circuit has two sources and ten hops. scripts/ribbon.py checks the 13-state encoding, local energy, all time orderings and coefficient. Treating four of the six incidence types as strong, disjoint tree hopping reduces this to fourth order. scripts/transition.py and scripts/cells.py verify the full operator and exact coefficient. For each of the six physical couplings, scripts/arcs.py certifies a one-dimensional space of allowed matrices under the stated symmetry. See MODEL.md for the local ribbon prescription, forest reduction and gap analysis. Compare Eck–Fendley 2408.04006 §§III,VI.

### C16 · DEAD · Lift the C15 charge construction directly to the Haagerup qutrit code
Try the same two vertex registers and one midpoint, reversing C03 by moving the boson b. For H3, ρ alone cannot have a half-braiding since ρα≠αρ. For b, the underlying object has dimension 1+3d. It contains the unit once by adjunction since b occurs once in I(1) (Arhancet 2611.03560 Lemma 3.2). Centrality under conjugation by α makes all three noninvertible multiplicities equal. Thus it is 1+ρ+αρ+α²ρ. An active midpoint in the literal C15 encoding would store each ordered before/after pair and fusion channel of tensoring by this object. The count is 6+15+15+15=51, plus one empty state. Even the dormant oriented vertex has 63 triples. See scripts/cards.py and results/cards.txt. Both registers exceed their capacities even with ququarts. This rejects the specific encoding. A few-body qutrit inverse would need a different local representation of the symmetry, and I have no such R0, R1 or single-gap R2 result.

## Round 2

### C17 · DEAD · Freeze the dormant flux during pair creation

Try to keep C15's fourth-order vacuum-face test conserved microscopically, so that one can raise its coefficient in a stability proof. On a hexagon with unit exterior the two dormant basis states are the empty and full rings. Their loop matrix is the Fibonacci fusion matrix, with entries (0,1) and (1,1) in its rows. Take its −1/d eigenstate, extended by empty exterior. The uncharged test of §4 has value one. A source incident to that face is isometric on this state and its output fails the occupancy mask, hence the commutator has norm at least one. The test works for the reference code but fails as this conservation law.

### C18 · ALIVE · Raise a conserved flux for the C15 stability proof

Use the lower loop even at occupied vertices and midpoints. Guard the perimeter and outward edges by the conserved consistency flags. The smallest common patch of adjacent faces is A–midpoint–B. [scripts/charged_faces.py](scripts/charged_faces.py) tests the two orders on all 233 local inputs per direction and checks the twelve-turn polynomial by exact cyclic traces. See [the output](results/r2/charged_faces.txt), [the proof](GAP.md) and [the literature comparison](NOVELTY.md). This is a proof device for the same microscopic C15.

### C19 · DEAD · Add a non-invertible face term on the original qutrits

Embed a flat $\mathbb Z_3$ labeling into H3 by the three pointed labels and compress a single non-invertible loop back. Every crossed edge switches to the other orbit, so the compression vanishes. On the code the entire vacuum projector compresses to $1/(1+d^2)$ times identity. This rules out one-face dynamics within the unextended space. See [the inverse](HAAGERUP.md).

### C20 · ALIVE as a constraint · Allow one flag and a vertex register

Reverse the condensation kinematically by adding one qubit to each qutrit and a ququart per vertex. A signed sum test with a fourth wildcard value realizes the H3 branching energy. All 864 assignments per orientation have been checked, with exactly 63 zero states and no auxiliary degeneracy. See [haagerup_sweep.py](scripts/haagerup_sweep.py), [the output](results/r2/haagerup_sweep.txt) and [the limitations](HAAGERUP.md). This part meets the body bound. Plaquette dynamics is separate.

### C21 · DEAD as an embedding of nine states · Project all faces

Try to inject the entire pointed torus code using the new vacuum tests. In the all-noninvertible term, orientation gives a factor $1/d$ on precisely half the triangles. [All 1,458 local histories](results/r2/haagerup_sweep.txt) pass. The torus Gram matrix is $(1+C)/(1+d^2)^F$ for $F$ faces and charge conjugation $C$. Its rank is five. The four odd states are lost. See [the proof](HAAGERUP.md) and [inverse_logic.py](scripts/inverse_logic.py).

### C22 · ALIVE as a sequential map · Sweep the non-invertible inverse

Use a still-pointed edge to rotate a face into its new vacuum. The two-channel matrix of the averaged noninvertible insertion has rows $(0,1),(1,3)$. The last face succeeds with probability $2/(1+d^2)$ on even torus inputs and admits exact coherent amplification. [The operator construction](HAAGERUP.md) gives depth $O(L)$ and the rank-five normalized map. [Exact values](results/r2/inverse_logic.txt). This is a circuit, with a many-site fixed-point target outside P.

### C23 · DEAD · Make it a finite-depth deterministic local channel

Test even one input, allowing product ancillas, locally dilatable channels and discarding. Compress the conjugated input checks in 256 boxes to the locally indistinguishable rank-12 target. Input rank nine bounds the output success by $1-1/1024$ at propagation radius at most $L/64$ for large tori. [Proof](HAAGERUP.md). This does not cover postselection or unbounded classical communication.

### C24 · DEAD · A static low-body parent of the exact encoded vacuum

The empty product configuration has nonzero projection onto the H3 torus code. Every other legal configuration differs on a cycle of at least six edge registers. A sum of terms touching fewer than six edges isolates the empty configuration in the legal compression. Equality of its diagonal energy with the minimum would force it into the ground space. [Proof and hypotheses](HAAGERUP.md). Perturbative dressing is left open.

### C25 · KNOWN · Supply torus sectors by a minimal seed

Try adding the seven missing directions by changing the handle data. On a one-face torus the theta graph has 45 legal labelings, and the vacuum has rank twelve by the string-net theorem. Growth from a minimal torus is standard, e.g. Chen et al. [2307.01267](https://arxiv.org/abs/2307.01267), Fig. 8 and App. B. See [the seed test](HAAGERUP.md). Extra input is essential for the complement of C22.


### C26 · DEAD · Keep the unrestricted vacuum on every cover

In C04 swap one x bond only, with every weak Majorana sign positive. On an even torus the swap creates a branch pair. The product of the two translation permutation signs is negative. The required parity is odd and the vacuum has positive parity. See [parity.py](scripts/parity.py), [results](results/r2/parity.txt) and [COVER.md](COVER.md). The old comparison used only a lower bound, so the counterexample does not invalidate it.

### C27 · ALIVE · Fix the physical sector by the ordered bond product

In each connected component take the z, x and y products in that order. [The phase test](results/r2/parity.txt) gives the required parity $(-1)^m\operatorname{sgn}X\operatorname{sgn}Y\prod u^x u^y$. Flatness on even tori forces this to be positive. The global swap separately projects the 28 good vacua to 22. [Proof](COVER.md), [previous gauged bilayers](NOVELTY.md).

### C28 · ALIVE · Audit the C04 coefficient and count sign runs

Recompute the endpoint moments by integration by parts, and count balanced sign skeletons with a marked positive run. Circular cancellation on closed words of lengths through ten reproduces both scalar shifts and all three original adverse costs, without the old partial fractions. The original interval passes. [walk_audit.py](scripts/walk_audit.py), [output](results/r2/walk_audit.txt), [proof](COVER.md) and [comparison](NOVELTY.md).

### C29 · ALIVE · Sum signed excursions at fixed reduced transport

At sixth order the two kinds of single-square decorations have counts 48 and 96 and opposite signs. Mark last crossings on the free-group axis to sum these and all higher decorations through degree 62. [The recurrence](scripts/reduced_walks.py) exactly recovers every sign-run histogram. [The bounds](results/r2/reduced_walks.txt) extend C04 to $1/3$ on even $L\ge32$ and $3/8$ on even $L\ge64$. See [COVER.md](COVER.md) and [NOVELTY.md](NOVELTY.md).


### C30 · ALIVE as a basis calculation · Complete the pointed image with seven concrete theta classes

Take the cylinder trace quotient in the verified H3 gauge. On the minimal torus the 1,323 ordered-pair relations have rank 33 on the 45 diagonal tubes. [The exact elimination](scripts/torus.py) checks all conjugate pairs and produces five independent pointed classes and [seven explicit additional diagrams](results/r2/torus.txt). This computes an actual basis supplement to the wall of C22. See [HAAGERUP.md](HAAGERUP.md) and [prior art](NOVELTY.md). No identification of individual missing simple idempotents by these seven diagrams is implied.

### C31 · DEAD · Evade C23 by perturbatively dressing both codes

Try a shallow deterministic channel between bands connected to the two fixed points by separate uniformly gapped local paths. The smallest test is one of C23's 256 boxes. Truncating each spectral flow at radius $L/64$ keeps the box inside a contractible square with an error smaller than any inverse power of $L$. The exact conjugates retain rank nine in their intersection. Failure is still at least $1/1024-o(1)$ even on a single input. See [the proof and path assumptions](HAAGERUP.md). This leaves phase transitions and postselection open.


## Round 3

### C32 · DEAD · Direct two-plane reflection on the square torus

Try to bound the determinant for H of C04 by reflecting a half along two diagonal cuts. A square with L=4 already fails the required pointwise boundary identification. The map $(x,y)\mapsto(-y,-x)$ fixes the first cut but sends $(0,2)$ to $(2,0)$ on the second. Matching the two boundary Green matrices by the identity would change the seam. C33 uses a double cover.

### C33 · ALIVE · Diagonal reflection on an auxiliary torus

Give the torus periods $(L,-L),(L,L)$. A cut now crosses only unit central bonds. On two halves the Schur determinant has the form $\det(I+X^*Y)$ after the separate factors are removed. Its absolute square is bounded by the two reflected determinants. Each seam erases the adjacent square fluxes even with matrix transport. See [the proof](FLAGSHIP_C04.md) and [comparison](NOVELTY.md).

### C34 · ALIVE · Bound the energy cost of a bad square

At the first off-diagonal matrix block along a cut, opposite paths through one weak slab disagree by two different signed permutations. Two interior strong paths suffice to bound the remaining Green function. The exact [lower rectangles](scripts/reflect.py) give a frequency-integrated cost above $\lambda^4/1000$ per bad square. [Output](results/r3/reflect.txt), [hypotheses](FLAGSHIP_C04.md) and [reflection references](NOVELTY.md).

### C35 · ALIVE · Independent C04 reconstruction

Try the five-register terms as written with no incidence data supplied. On a single star and its bonds, [check_c04.py](scripts/check_c04.py) rebuilds the matrices, checks 8,192 endpoint actions and verifies the transported loop phases. The same check recovers parity and the deck sums on small covers, 65,536 local group-law checks, the fourth-order coefficient and four strict determinant comparisons. [Output](results/r3/check_c04.txt). Compare [NOVELTY.md](NOVELTY.md).

### C36 · KNOWN · Verify the untwisted center in an explicit fusion basis

Use the group multiplication obtained in the local circuit of [§5](FLAGSHIP_C04.md). On a single tensor product the graded Hom space decomposes by equivariance. The [public verifier](results/r3/d4_verify.txt) admits all 22 objects and binds all 37,088 scalar coordinates. Untwisted finite-group doubles are standard, see Kitaev [quant-ph/9707021](https://arxiv.org/abs/quant-ph/9707021) and Bulmash–Barkeshli [1905.05771](https://arxiv.org/abs/1905.05771).

### C37 · ALIVE outside P · Gauge all three layers

Try the standard permutation action on three trimer sheets. On the smallest non-Abelian instance $S_3$, [the centralizer calculation](results/r3/wreath.txt) gives 84 sectors of the double of $B_3=C_2\times S_4$ and a flux with self-fusion multiplicity two. [PERMUTATIONS.md](PERMUTATIONS.md) gives the arbitrary-curvature spectrum, uniform gap, stabilizer projection and exact endpoint. A six-valued link already fails the literal packing.

### C38 · ALIVE outside P · Increase the symmetric group

Try the same mechanism on four sheets, then on any k. In $B_4$ a pair of classes gives multiplicity four with trivial charges. [Direct orbit count](scripts/wreath.py). The rank formula from covering tori agrees with the centralizers through four, and staircase electric charges prove unbounded multiplicities. See [the proof](PERMUTATIONS.md) and [search](NOVELTY.md).

### C39 · DEAD · Split a transitive non-Abelian link into little registers

Keep independent link registers and the literal minimal transports. The coefficient between two endpoint Pauli operators is a selector projection, hence supported on one site under the three-body limit. Orthogonality propagates this site across all rows and columns of a transitive action. The six different $S_3$ permutations cannot fit. [Scope](PERMUTATIONS.md).

### C40 · DEAD · Keep just a simultaneous swap on four layers

Try a diagonal exchange of two pairs with one common gauge bit per edge. At a trivalent star at least two gauge sites must change. The matter involution would have to be a one-site involution, yet its normalized trace is 1/4. Dimensions at most four fail. See [exact trace test](results/r3/wreath.txt) and [hypotheses](PERMUTATIONS.md).

### C41 · DEAD · Introduce a square root of three in one finite gauging of sixteenfold layers

Try a group with a factor of three acting on a two-primary neutral stack. An individual homogeneous component has its module dimension already normalized. ENO [0809.3031](https://arxiv.org/abs/0809.3031), Thm. 1.5, forces its squared simple dimensions to divide the square of the **neutral** dimension. Stabilizer factors are integral. The [proof](PERMUTATIONS.md) also handles iteration for the weaker L2 obstruction.

### C42 · KNOWN · Reach an irrational particle by electric-magnetic exchange

Gauge e–m exchange of one toric code to get doubled Ising. The graded input has an odd object of dimension $\sqrt2$. See [1606.07816](https://arxiv.org/abs/1606.07816), §§II–III. The k-fold Ising crossed product example and the contrasting $C_3$ test follow from [0905.3117](https://arxiv.org/abs/0905.3117), Thm. 3.5. [Details](PERMUTATIONS.md). The commuting references use whole plaquettes.

### C43 · ALIVE as a pinned spectral model outside P · Odd sheets, x mass

Keep the bare z,x,y honeycomb of [PERMUTATIONS.md](PERMUTATIONS.md). Add $-i D_x D_z/2$ on lifts meeting at B, $+iD_z D_x/2$ at A. The mass is $-\sin x$ instead of C44's diagonal mass. The gap test is the same polynomial, now in $|\cos(x/2)|$ by minimizing over y. Add $900k$ per bad square, a large high-body term. To check sufficiency expand $\sqrt{1-u}=1-\sum_{n\ge1}a_n u^n$ on $A=I-M^2/16$, a positive contraction. Relative to any flat reference, dropping the curved diagonal in $\operatorname{Tr}A^n$ bounds the loss from above by the flat diagonal $\le q^n$, $q=35/36$. Through $2n<L$ at most $4n^2$ roots per defect can differ because a closed walk fits within n of its root in each coordinate. Each root has $2k$ components and the energy prefactor is two. The loss per defect is at most $16k\sum n^2 a_n q^n=2590k/3$, from twice differentiating the generating function. The winding width estimate costs $4k L^2 q^{L/2}$ on a square torus. [Exact check](results/r3/chiral.txt). With the x mass, $\sin x=0$ gives the same sole crossing in the parity interpolation. The target is permutation-gauged Ising subject to the same category qualification as C44. See [prior work](NOVELTY.md).

### C44 · ALIVE as a spectral model outside P · Remove the pin by changing the turn

Choose the x,y turn about each single spin with opposite signs at the two sublattices. The smallest strip has two adjacent sites joined through one shared neighbor. [Direct matrix check](results/r3/chiral_reflect.txt) gives the opposite sign under reflection and strict determinant cost. The [all-sector proof](PERMUTATIONS.md) gives a gap ≥1/200000 at even tilted L≥3072 and ranks 15,49 for two,three sheets. The chiral permutation category is conditional on defect identification. The gauged turns exceed three sites. [Literature](NOVELTY.md).

### C45 · ALIVE as a proof improvement · Charge the fifth order to massive trees

Test a five-link weak monomial of C15. It has odd incidence on at least one strong tree since no odd closed circuit fits. The degree-five retained operator preserves the local zero space and reverses that tree's parity, so annihilates the space. [GAP §7](GAP.md) and [rational bounds](results/r3/c15_loss.txt) improve the interval to $10^{-73}$. The localization estimate still gives no useful threshold. [Comparison](NOVELTY.md).

### C46 · ALIVE · Unequal weak bonds by exchanging their strengths strip by strip

Try to retain the determinant argument for C04 at $\lambda_x\ne\lambda_y$. A single back-and-forth crossing has Laurent weight $(\lambda_x z+\lambda_y)(\lambda_x z^{-1}+\lambda_y)$, invariant under the exchange. This extends to every unwound flat trace. A scalar recursion bounds each boundary error proportionally to $\lambda_x\lambda_y$. [The exact rectangles](results/r3/anisotropic.txt) give cost $(\lambda_x\lambda_y)^2/800$ throughout the positive region $\lambda_x+\lambda_y<1$. See [§8](FLAGSHIP_C04.md) and [prior work](NOVELTY.md).

### C47 · ALIVE · Change the strong pair

Try the same gauged model with $\lambda_x>1+\lambda_y$ or vice versa. One x dimer gives both corner operators $-Y$ in the X basis, so the signs cancel on the sheared square. [The exact checks](scripts/anisotropic.py) include both spin bases, the frame changes and the high-frequency bound. A uniform inverse on all exchanged strips allows a separate winding estimate. [Section 8](FLAGSHIP_C04.md) gives the gap, deck action and untwisted double. See [comparison](NOVELTY.md).

### C48 · ALIVE · Control winding without a matter gap

Try a positive polynomial dominated by inverse distance squared in energy, with degree set by distance to the nearest curved square. The smallest test with curvature exchanges the sheets on one link and changes the first closed plaquette moment at degree ten. The [rooted walk checks](results/r3/gapless.txt) verify the unaffected moments at every root. [Flagship §9](FLAGSHIP_C04.md) controls the log determinant by a sum of local spectral weights. The error vanishes even after dividing the defect-dependent part by the number of defects. The argument includes the merger of the two band zeros. See [prior work](NOVELTY.md).

### C49 · ALIVE · Physical gaplessness after the two projections

Try to excite four distinct positive modes with the same eigenvalue of the signed deck translation. Its square can be either sign. A product of four creations always preserves the physical parity and the deck character. [Exact tests](scripts/gapless.py) include all four flat sign classes of a connected cover and all 16,384 two-phase assignments on the first sufficient set of modes. [Flagship §9](FLAGSHIP_C04.md) proves arbitrarily many distinct physical levels within $O(J/L)$ of the actual minimum throughout $|\lambda_x-\lambda_y|\le1\le\lambda_x+\lambda_y$ for positive couplings. See [prior work](NOVELTY.md).

### C50 · DEAD · Treat the dimension tests as sufficient for whole phases

Try to generate Ising times the metric plane $q(x,y)=\exp(2\pi i(x^2+y^2)/3)$ on $C_3^2$ by stacking, gauging and taking local modules of sixteenfold layers. Its dimension is 36 and its particles have dimensions 1 and $\sqrt2$. The plane has no nonzero isotropic element, so its Witt class cannot come from a two-power stack. [Exact metric test](results/r3/witt.txt) and [proof](PERMUTATIONS.md). The category can be obtained if one allows extracting a factor.

### C51 · KNOWN · Bound the number of categorical gaugings

Try to generate every weakly group-theoretical nondegenerate category of admissible Witt class with at most two finite gaugings, products and local modules. This follows by applying [Natale's core theorem](https://arxiv.org/abs/1704.03523), Thm. 1.1, and [DMNO](https://arxiv.org/abs/1009.2117), Prop. 5.15, to its pointed factor. The graph for $C_{36}$ is [checked exactly](scripts/witt.py). The $C_3$ Tambara–Yamagami center needs both gaugings. [Proof, hypotheses and scope](PERMUTATIONS.md). This statement allows arbitrary consistent junction data and entails no physical realization of arbitrary gaugings.

## Round 4

### C52 · Pack just the two swap controls — DEAD

Try the unmodified odd-Chern C44 pair, gauged by exchange, on one x,y turn at A. Project the operator onto central $Z_0$, outer $X_0,Y_0$ by normalized Pauli trace. The coefficient is proportional to $(1+Z_x)(1+Z_y)/4$ on the links. It has a nonzero connected two-bit component. Both links can share a ququart but the three specified spin sites still have to be present. This excludes separate site packing with these spin registers, even if the other stars could be packed.

### C53 · Mass inside one decorated link — DEAD

Try $iD_{AT}X_T$ on a C04 split link, a two-spin chiral term with one swap bit, to gap the Dirac point. The smallest check is the skew Schur complement through an invertible two-terminal decoration. At zero frequency the correction is real antisymmetric on the two ends. There is no diagonal mass. If all decorations are independent between opposite colors with nonsingular internal blocks, homotoping the block elimination to a congruence splits off flat local bands and a bipartite two-band block. Any gapped such block has zero Chern number. This excludes the link-only mechanism with those hypotheses.

### C54 · Pin the product on a gauged triangle — ALIVE

On a Yao–Kivelson triangle with two spins per vertex use the product over all three vertices of the two outgoing-axis Paulis at that vertex. Each internal transport anticommutes at two ends, each departing edge commutes, and all swaps preserve the product. When the three internal exchange bits have even parity this measures the product of the two triangle chiralities. A separate projection onto even parity of the exchange bits costs only the three link sites. This leaves an Ising sign at the triangle. See the C57 construction and the Round 4 literature comparison in NOVELTY.md.

### C55 · Read walls from one neighboring pair — DEAD

Test the nearest boundary matrix element of a reflected star-lattice strip. Its first subleading coefficient after division by the leading transport is the sum of the three signs along the arc. The reflected triples $(+,+,-)$ and $(-,+,+)$ therefore agree even when both end signs disagree. The one-neighbor certificate fails. See FLAGSHIP_C57.md §4.

### C56 · Use a second neighbor — ALIVE

Take two adjacent arcs. Their concatenation omits one passage through a z port when shortened. At the middle triangle the direct turn has opposite orientation, and each of the other turns is unchanged. The two first-neighbor ratios minus the second-neighbor ratio is three times the central sign, which tests every edge across the cut. See FLAGSHIP_C57.md §4 and the independent path check.

### C57 · Gauged, split star lattice — ALIVE

Replace each vertex by a C54 triangle. Split each external bond once so that star, transport, parity and alignment terms all fit on three ququarts. The elementary spectrum test is the zero-energy Schur complement through one split path, which restores the unsplit star hopping. The all-cover proof and the distinction between a spectral theorem and its topological interpretation are in FLAGSHIP_C57.md.

### C58 · One unsplit star sheet — ALIVE theorem for a known model

On the isotropic Yao–Kivelson geometry try the C56 test without any middle sites or layer gauge. Formal shortest lengths become 5 and 9 and give the very same two ratios. The single-particle determinant and projection then give three physical colors per chirality. See FLAGSHIP_C57.md §6, [the exact coefficients](results/r4/c57_paths.txt) and NOVELTY.md for the status of previous flux selections.

### C59 · Read the gauging from the rank — DEAD

Try to infer the extension from 15 torus vacua. Twisting by the nontrivial normalized three-cocycle on the exchange group multiplies the odd associator by −1 and permits multiplication of the odd-odd braiding by i. Each three-odd hexagon changes by exactly the compensating sign. This preserves rank and fusion while changing the squared twists of the exchange fluxes. See §§7–9 of FLAGSHIP_C57.md.

### C60 · Exchange the two reflection classes — ALIVE

Test the layer rotation by π/4 on a pair of Majorana doublets with signed-permutation connection. It normalizes the eight matrices and exchanges the off-diagonal character with the product of row signs. A local enlargement has to respect the physical swap phase and both sign Gauss laws. The construction and the use of the two distinct bosons are in FLAGSHIP_C57.md §§7–9. The [two-end test](results/r4/c57_open.txt) checks a unitary extension on the entire spin and spectator space, including open lines.

### C61 · Reflection orbifold of 4ℤ — KNOWN

Try the rank-one lattice orbifold instead of computing exchange F matrices by sewing higher genera. Galindo–Lentner–Möller [2411.12251](https://arxiv.org/abs/2411.12251) §5 supplies the crossed data and [2409.16357](https://arxiv.org/abs/2409.16357) Thm. 8.1 the VOA sign. The [full output](results/r4/c57_nfr.json) passed [unconditional braided verification](results/r4/c57_verify.txt). Condensing the indicated boson identifies the exchange action. See FLAGSHIP_C57.md §§8–9 for the proof and scope.

### C62 · Recover the neutral sector before postulating the flux list — ALIVE

On one torus the electric Wilson operator has signs of multiplicities 9 and 6, so it fixes three simples in the fusion basis. Condensing it leaves exactly nine local simples. The rooted flat-disk lift retains odd operations as morphisms with one electric endpoint. [FLAGSHIP_C57.md §10](FLAGSHIP_C57.md) gives the reconstruction under the stated topological-sector axioms. The [joint Wilson traces](results/r4/c57_local.txt) are computed from physical sign characters. A second reconstruction uses a rotated single-vortex orbit to generate every odd object under a planar localization premise. [Two-face and generator tests](results/r4/c57_ribbon.txt).

### C63 · Vary the internal triangle strength — ALIVE

The split and unsplit stars have the same zero-energy determinant. The formal walks show that a direction test still works for every fixed positive internal strength. The smallest discrepancy among the two rescaled rows is bounded below by min(1,t⁶). [FLAGSHIP_C57.md §11](FLAGSHIP_C57.md) gives the gapped intervals, size condition and counts. In the chiral interval this is the same candidate as C57. In the unsplit case it is a theorem about an existing Hamiltonian.

### C64 · Pack three sheets by factoring the permutation action — DEAD for literal transport

Factor the three spins into the total computational parity bit and the relative labels orthogonal to it over 𝔽₂. The permutation acts on four labels alone. A tempting C37 variant puts that action on a ququart and multiplies its transport by a common Pauli on the spare qubit. However each individual Z becomes parity times a nonconstant character of the relative labels, and each X flips the parity and translates the relative labels. Even the identity matching has a genuine four-site term between the two pairs of sites. [Exact test](results/r4/c57_scope.txt). The regular transitive-link test in PERMUTATIONS.md still applies to independent links. This is a failed attempt at the multiplicity alternative, not a general exclusion.

### C65 · Gauge fermion parity first and then the quotient — KNOWN theorem, specialized bound

Test the static-gauge class by requiring the full super-Tannakian charge embedding to be self-centralizing. De-equivariantization by the even charges gives dimension four. The converse is gauging with that marked fermion action. The extension and splitting results use Galindo–Venegas-Ramírez [1712.07097](https://arxiv.org/abs/1712.07097). The [charge check](results/r4/c57_scope.txt) verifies C57 and excludes a half-odd-integer index for the nonsplit order-eight extension in the sense of chiral central charge. See [the theorem](PERMUTATIONS.md).

### C66 · Evade C41 by repeated literal permutations — DEAD

Try to make a square-root-three particle by permuting already gauged systems of odd group order. The symmetric charges survive if preserved by the action. Their equivariantization remains self-centralizing. For two parity factors the missing sign in the tensorator is $(-1)^{a_2 b_1}$, and its k-factor version gives the ordinary wreath group. [Check through four factors](results/r4/c57_scope.txt) and [proof](PERMUTATIONS.md). This does not exclude a second gauge operation that exchanges charge and flux.

### C67 · Pin arbitrary finite-group free hopping — ALIVE outside P

Take a gapped translation-invariant class-D band with an on-site orbital representation and regular group links. Give a bad elementary square a finite fixed price. In the binomial trace at order n, drop spoiled roots by positivity, losing at most the *flat* weight times a quadratic box count. On central antiperiodic twists the vacuum characters of all momentum pairs agree and their product is trivial at the stated sizes. [Spectral theorem](PERMUTATIONS.md) and [series check](results/r4/c57_scope.txt). No small-register claim.


## Round 5

### C68 · S₃ electric doublet test — DEAD

Try to force a repeated channel merely by gauging a faithful S₃ symmetry. In the identity-flux electric sector the standard character on identity, transpositions and three-cycles is (2,0,−1). Its square (4,0,1) is exactly the sum of the trivial, sign and standard characters. Products with either line add no repetition. The C37 example uses the much larger signed group. The target here is the *cyclic* signed subgroup, which exploits the even sign changes.

### C69 · A cyclic frame on decorated honeycomb bonds — ALIVE with scope specified in the flagship

Use three spins, three correlated binary arm offsets, a single independent ternary rotation per bond, and two transverse ports per bond. The group of lifted signed cycles is C₂ × A₄. Its electric triplet has character (3,−1,0,0) and self-multiplicity (27−3)/12 = 2. See [FLAGSHIP_C69.md](FLAGSHIP_C69.md) for the microscopic test, gap and scope of the solution.

### C70 · Keep the ordinary trivalent Gauss projector after reducing S₃ to C₃ — DEAD

A shift at the center moves all three adjacent independent trits. Holding the three input and three output labels fixed isolates the matter cycle as a non-scalar coefficient. No pair of the independent trits fits on a ququart. This is the cyclic case of C39 even if a one-site permutation of matter were available. C72 instead reduces the local set of triples.

### C71 · Compress a bivalent three-spin permutation into a single ququart — DEAD for additive port observables

Suppose the order-three permutation acts only on one ququart and each Z signal is a sum of one-site terms. Then its nontrivial Fourier component Z₀+ωZ₁+ω²Z₂ lives on that one ququart. The eight spin assignments give 0 and all six numbers ±2ωʲ. Seven distinct eigenvalues exceed four. This rules out a full-product realization with that support, including a spectator which holds the invariant total. It is stronger than just testing the parity basis in C64.

### C72 · Replace independent half-link rotations by a common four-level register — ALIVE

Try the cycle 000→111→011→001→000. The first step rotates the central triple. Each following step changes just one arm and exports a cyclic shift to the adjacent link. The product is an ordinary Gauss transformation. On a character ωʲ the four-cycle Laplacian has eigenvalues 2−2 cos((2πm+2πj/3)/4). Its isolated zero is exactly the trivial character and its gap is 2−√3. See [FLAGSHIP_C69.md](FLAGSHIP_C69.md).

### C73 · Encode a transverse port by a majority and a mark — ALIVE on the legal space

Give each sign its own four-state register with an empty state and three possible locations for an exception to the majority. Of 32 inputs eight are legal. Their Z values are sums of single-site signals and the cyclic rotation is additive too. A transverse flip may change the majority and transfer the mark. It uses all three sites at most. See [the microscopic definition](FLAGSHIP_C69.md).

### C74 · Extrapolate the additive port rotation to the whole product — DEAD

Two simultaneous marks require a matrix element moving both registers. A sum of one-site operators has zero there. In particular (0,0)→(1,1) is absent. Violations cannot mix with the legal block. A finite energetic exclusion can still suffice for the low band. It cannot turn the additive operator into the exact permutation on the whole tensor product.

### C75 · Extract the tetrahedral double — KNOWN

Take the neutral diagonal sign out of the cyclic permutation group. The four even words transform by the affine action of the remaining group on the four points. All its generators are even permutations and the order is 12. The frozen package already implements this double. [Constructor](scripts/c69_symbols.py) and [output](results/r5/c69_symbols.txt) give 497 positive fusion rows, 62,317 F entries and 539 R entries with multiplicity indices.

### C76 · Eliminate every four-node interior — ALIVE

Try to transfer the C04 reflection proof to the two-port subdivision by Schur elimination. On a single path at frequency w the determinant is $(1+w^2)^2+b^2w^2$ and the off-diagonal inverse cofactor is $ib$. The factors are scalar after straightening the path. [Exact symbolic check](results/r5/c69_independent.txt), [derivation](FLAGSHIP_C69.md).

### C77 · Use a single frequency window to detect every bad square — ALIVE

On adjacent columns of the z cut the two-step signed maps disagree by at least √2 on one vector. On $[3/4,1]$ the comparison error after multiplying by s is at most $4/9$. [Proof of (4)–(6)](FLAGSHIP_C69.md) and [rational bounds](scripts/c69_independent.py) give a physical band gap at least $2^{-30}J\lambda^4$ on the stated interval and sizes.

### C78 · Changing the higher junctions creates irrational particles in a permutation of integral doubles — DEAD

Even an alternative lift of an ordinary permutation has the same module type for each component. The orbit and stabilizer factors are integers. For three toric sheets a three-cycle has one free label and defect dimension four, so this cannot generate √3. See [the cycle formula](PERMUTATIONS.md).

### C79 · Test the criterion on iterated permutations — ALIVE as a scope test with known ingredients

Permute two copies of the rank-56 result. A transposition has 56 defect species before equivariantization of dimensions $24 d_a$, of squared norm $576^2$. Conversely an irrational seed always survives via a neutral orbit. [Theorem and proof](PERMUTATIONS.md), with the Picard and induction background in Passegger [1808.06574](https://arxiv.org/abs/1808.06574) §2. No such second microscopic gauging is claimed under P.

### C80 · Obtain odd square classes by adjoining arbitrary finite bosonic gauge sectors before permuting — DEAD

A bosonic Lagrangian charge subcategory produces a twisted double. Its global dimension is a square and its simples are integral. The cycle formula keeps that property for arbitrary towers of these and preserves the integer/√2 restriction with marked fermionic inputs. The electric-magnetic involution on the double of C₃ in C41 lies outside this hypothesis. See [the scope distinctions](PERMUTATIONS.md).

### C81 · Obtain full covariance by changing the additive port extension — DEAD

Allow arbitrary off-code matrix elements. The traceless two-site components of $WA=\omega^{-1}AW$ force W to commute with A whenever A has traceless support on more than one site. On the code this is impossible. One site then needs seven eigenvalues. This proves a lower bound even for singular W off the code. See [C69 §7](FLAGSHIP_C69.md).

### C82 · Reach the additive bound with one seven-level orbital — ALIVE outside P

Merge the two signed minority slots into a shared empty level and six location states, keeping the sign bit. All six bad words have classical signals and zero transverse fields. They cut auxiliary paths into open components whose spectra follow from the same incidence algebra. [Proof](FLAGSHIP_C69.md) and [1,728 one-cell checks](results/r5/c69_sharp.txt). This saturates C81's maximum-site lower bound within its hypotheses.

## Round 6 · Chiral order and a repeated fusion channel

All microscopic survivors and the scope of their literature checks are in [NOVELTY.md](NOVELTY.md) under Round 6. Sections below refer to [the joint flagship](FLAGSHIP_C8x.md). DEAD means the specified proposal fails its stated test. It carries no implication for a less restricted model.

### C83 · ALIVE with incomplete braided verification · Three chiral triangle sheets

Gauge cyclic permutation of three identical Ising sheets. Start with one oriented triangle per sheet in a fixed-sign four-dimensional space. Its three complex on-site flips have ordered product $-i$, and all external Z's act there. The [clock tables](results/r6/c8x_frames.json) and [one-cell check](results/r6/c8x_independent.txt) implement the lift for all 27 connection assignments. The physical gap and rank 35 follow in §§4–6. The ordinary permutation theory has $c_-=3/2$, $N_{VV}^V=2$ and [verified modular data](results/r6/c83_independent.txt). Full F and R are missing.

### C84 · ALIVE · One clock for the sign of a spin–orbital triangle and a cyclic gauge charge

Use three chiral flavors with one common binary field, and couple them to three cyclically gauged gapped Kitaev sheets through the same vertex update. On one star the seam has order six. Its trivial eigenvalue requires both $\Omega=+1$ and $G=1$. Two different costs for reversing chirality at neutral and charged vertices demonstrate a nonadditive excitation spectrum, §3. The bulk order factors after the gapped comparison. The [reader](results/r6/c84_stream.txt) verifies $c_-=3/2$ and 3,680 repeated triples. This is the strongest result with complete certified coordinates.

### C85 · DEAD · Keep the C69 four-state frame for fixed-sign triangle columns

Try the old cycle with three ququarts at its center. A three-cycle on their labels cannot be a single two-site gate since it changes the location of every one-site observable. Two swaps suffice. With a changed frame and a separate link and port on each transfer, no such transfer also has space for a central swap. At least five moves are necessary under this serial gate set. See §1.

### C86 · ALIVE · Distribute a single clock excitation

In a one-excitation clock give each register a vacancy and at most three occupied levels. To provide five internal-register moves along one simple cycle, each participating register contributes at most two, since at least one edge must leave it. Three registers suffice and require at least eight positions in this architecture. Occupied counts $(3,3,2)$ attain both bounds. [All 48 words](results/r6/c8x_independent.txt) give maximum degrees $0,2,4,5$ by particle number. The same registers carry both (1) and (2).

### C87 · DEAD · Select the positive chirality with an unmodified permutation clock

Use a direct spin–orbital triangle in C84 but delete the three orbital turns and undo the corresponding bond signs. Then the eight-step seam is just G. Both triangle signs attain zero clock energy at $G=1$. Flipping all chiral signs preserves the matter spectrum by spin and orbital time reversal, and both flat chiralities admit vacua on even tori. This cannot produce the single selected band of (11).

### C88 · KNOWN · Three index-one flavors sharing only fermion parity

Try the bare spin–orbital part for multiplicity. With a common u the three matter parities have one product constraint. On a torus only the fully periodic twist loses its vacuum. This is the index-three sixteenfold category studied in [Yao–Lee](https://arxiv.org/abs/1010.3724) and [Chulliparambil et al.](https://arxiv.org/abs/2005.13683). The [ten N rows](results/r6/so3_nfr.json) all have multiplicity one. The known ingredient alone misses the target.

### C89 · DEAD · Factor the ordinary cyclic Ising cube for the package

Look for a nontrivial modular summand in a braided Deligne decomposition. The [independent closure test](results/r6/c83_independent.txt) exhausts the 11 fusion subcategories. Every proper nontrivial one has nontrivial Müger center by the channel twists. Section 7 proves the exclusion under these fusion and ribbon data.

### C90 · ALIVE as a consequence · Bind an electric triplet to a spinor

Test whether the new chiral factor of C84 has a channel with a nontrivial spin and multiplicity together. For $X=sV$ the dimensions give $d_X^2=18$. The square contains $2V+2pV$ and six lines. The exchange matrices on the two repeated outputs are the two spinor phases times a transposition, §§7–8. [Binary maps](results/r6/a4_independent.txt) and [product check](results/r6/c84_stream.txt). This uses known product-category mathematics.

### C91 · DEAD · Project the neutral cube and discard all permutation fluxes

Keep just the 17 neutral sectors. A nonidentity electric one-dimensional character has trivial monodromy on every one of them. Its S row then coincides with the vacuum row on that restriction. [Direct transparency test](scripts/c83_independent.py). The restriction is degenerate.

### C92 · DEAD · Use the invariant subspace of three seed torus representations as the entire gauging

The trace of a three-cycle on three copies of a three-dimensional state space is 3. Thus the invariant tensor cube has dimension $(27+3+3)/3=11$. The eight connected bundles each admit three more states by [the physical projection](results/r6/c8x_independent.txt). The proposed construction omits 24 states, including the nontrivial spatial holonomies.

### C93 · DEAD · Permute opposite chiralities with a unitary internal rotation

Take two positive and one negative sheet. The single-spinor object transported across the change of sign would acquire spin $e^{-\pi i/8}$ instead of $e^{\pi i/8}$. A unitary orientation-preserving permutation preserving the ribbon structure must preserve the spin. Even attaching seed fermions in the other sheets multiplies by at most a sign. No exclusion of an orientation-reversing or antiunitary transformation is intended.

### C94 · DEAD · Use equal link shifts at both ends

For transport $j\mapsto j+g$ a turn on the target advances the input j by one. Advancing g too changes the output by two modulo three. The [two-end check](results/r6/c8x_independent.txt) counts 1,944 mismatches per model on the one-cell instance. Opposite powers in §1 correct it.

### C95 · ALIVE · Control accidental low modes by local inverse columns

Try to pay for sign errors with the clock even if a curved matrix has exact zero modes. At unit coupling the direct six-node flat inverse has nine Laurent offsets and absolute row and column sums $11/2$ by [exact cofactors](results/r6/c8x_gap.txt). Near a single wrong triangle on a zero-bad-face background at most 294 columns must be omitted. The min-max and trace argument of §5 yields the two tilted-torus bounds. This is a proof device for C83 and C84.

### C96 · ALIVE · Keep frozen single marks in the solvable block

Take one frozen port with a majority-sign exception in the wrong slot. Its X terms vanish. The two surviving contact operators attach to different Majorana nodes when that field edge is removed. [C83 masks](results/r6/c83_frozen.txt) and [C84 masks](results/r6/c69_frozen.txt) verify all 64 deletion masks on all 27 one-cell connections separately. Section 9 extends the incidence argument to general volumes. The underlying freezing principle already appears in C69.

### C97 · DEAD · Change the cyclic junction class to eliminate the repeated neutral channel

Twist by a normalized three-cocycle. The ordered pairs of distinct terms of the three-element orbit of $(I,p,p)$ still form two free cyclic orbits over the same output. This forces two copies of V in every such extension, independently of the flux associators. The [cubed spin test](results/r6/c83_independent.txt) distinguishes the three choices on the dimension-four fluxes. The twists cannot be used to identify a junction from the neutral multiplicity alone.

## Round 7 · Short-period chiral multiplicity and the integrality barrier

[The flagship](FLAGSHIP_C9x.md) contains the physical rule and proofs. [Round 7 in the literature record](NOVELTY.md) gives scope and precedents for every survivor. DEAD below applies only to the stated guess.

### C98 · ALIVE · Gauge one dimer at a time

Try to realize the ordinary cyclic Ising cube by straightening the color-zero matching before building the clock. The two lifted triangles now share a single update and the intracell link is a direct spin exchange. On the smallest periodic cell the [independent Pauli test](results/r7/c98_local_reader.txt) gives (bond rank, commutation rank) of (42,36) once and (44,40) eight times. The count is exactly that of one parity per connected cover component. Sections 1–6 prove the 24-site, $L\ge12$ and $J/240$ results. The many-body gap applies to the full tensor product.

### C99 · ALIVE · Terminate the first strip with unit loads

Try to bound the cost of a signed permutation mismatch at neighboring cut bonds even in the presence of zero modes behind the first strip. On the one-strip symbol the cross cofactor is $-qe(1+z)$ with $e=w^2(w^2+1)(w^2+3)/(1+3w^2+w^4)$. The skew response stays finite as the transmission vanishes quadratically. The [independent polynomial check](results/r7/c98_spectral_reader.txt) and §5 give gain greater than $1/230$ per bad cut face. This calculation motivated the direct link in C98.

### C100 · ALIVE · Use the exact flat determinant at all frequencies

Try to replace the old size estimate for C98 by a short Laurent series in the log determinant. On the six endpoints the zero Fourier mode dominates the sum of the other coefficients by at least four to one. [Integer test](scripts/c98_certificate.py) and §4 give $8L4^{1-L}$ per vacuum and require no polynomial approximation of a potentially gapless curved band.

### C101 · ALIVE · Use a fermion in the binary tetrahedral double

The candidate is (12), with the binary lift of the tetrahedral group and a fermionic central flux. At the central sign the projective multiplier is exactly the coboundary of its sign-bit function, permitting the diagonal boson. The [module reader](results/r7/c98_reader.txt) checks the full local category, including fixed-point splitting. The [separate trace test](results/r7/c98_ribbon.txt) recovers the old normalized S, the twists and the two by two swap braid on $V^2\to V$. This supplies concrete coordinates for C83 and C98.

### C102 · DEAD · Use signs only for the invariant shadow cochain

Fix the cyclic quaternion section and take the cochain on the four-group normalized and invariant under triality. A common rotation makes the nine values at first argument 1 exhaustive. The [finite cochain search](results/r7/c98_cocycle.txt) finds zero sign solutions and 32 fourth-root solutions. This is a gauge-restricted exclusion.

### C103 · ALIVE · Resolve the three-cycle gauging class by undoing its charges

Condense the regular $C_3$ electric algebra in C101. The smallest decisive [fusion test](results/r7/c98_identify.txt) is $OIIs^2=1+\chi+\chi^2+OIIp+2OIss$. The three descended spinors square into distinct fermions and centralize one another. Their twists and the two cubed dimension-four flux spins select the ordinary cyclic cover among all compatible extensions, §9. The modular data alone were insufficient.

### C104 · ALIVE · Hopping between eight occupied addresses

Implement a transverse port by a vacancy on each register and occupied dimensions 3,3,2. At one excitation the cube of binary sign triples is exact. On all 48 words the absolute signal sums for 0,1,2,3 particles are bounded by 0,3,4,5. This gives a two-site transverse field and pair-only occupancy penalty. The [repair test](results/r7/c98_local_reader.txt) verifies at least J of savings at every bad cell in C98 after including clock correlations.

### C105 · DEAD · Extend the exact clock by simply allowing arbitrary port number

At a doubly occupied port choose the cyclically invariant vector on each occupied register. The additive W has eigenvalue two. At zero occupation it vanishes. The corresponding clock hop fails the unitary-intertwiner condition outside single occupancy. Equation (2) is still a variational exclusion, with no conclusion of general unsolvability.

### C106 · DEAD · Compress this clock to three excitation registers

Demand a simple cycle, one excitation, separate central transpositions and separate port-link transfers. Each of these eight moves needs an edge within one register for support at most three. A visited four-level register with a vacancy contributes at most two internal edges, since one departure is required. Three registers provide at most six. The [twelve-position table](results/r7/c98_cell.json) attains the bound with four registers. This says nothing about parallel gates or a different encoding.

### C107 · KNOWN · Detect the static-gauge output by its charges

At one nonidentity holonomy the regular character vanishes. Under electric completeness the charge category equals its centralizer, of dimension $|F|$. Thus the modular extension has dimension $|F|^2$. [Round 7 theorem](PERMUTATIONS.md) derives closure including condensation, with the precise physics hypotheses. See [Galindo–Venegas-Ramírez](https://arxiv.org/abs/1712.07097) and [DMNO](https://arxiv.org/abs/1009.2117).

### C108 · ALIVE conditional · Test the interacting qutrit honeycomb on a genus-two surface

Use two trivalent torus graphs with a branch cut of direct links. At $L=4$ there are 64 sites, 28 hexagons and two 12-gons. The [flow-algebra test](results/r7/c108_handles.txt) has commutator rank four over the ternary field. A stable rank-45 band would leave a residual genus-two count of five, enforcing a Fibonacci factor. See [G45](PERMUTATIONS.md) for the single unproved spectral estimate, the unpunctured UMTC convention, possible endpoint qualifications and the comparison to wire proposals. The two-body Hamiltonian is known.

### C109 · DEAD · Infer the same answer from a six-state torus and an order-three Weyl pair

Both a semion and a Fibonacci complement have rank two. Tensor either with the same anomalous three-line theory. They give the same exact loop commutation and torus count, with genus-two counts 36 and 45. The distinction is [algebraic](scripts/c108_handles.py).

### C110 · KNOWN · Separate the two coset gapping directions

Try the three-flavor bosonic Read–Rezayi wire construction. Three $SU(2)_1$ currents have total $c=3$. The diagonal level-three algebra has $c=9/5$, leaving $6/5$ in the quotient. This is the mechanism of [Teo–Kane](https://arxiv.org/abs/1111.2617) §IV. Current decomposition alone supplies no microscopic uniform gap here.

### C111 · DEAD · Suppress the competing field by one fixed inter-row offset

In the Potts expansion one row contributes a sign $(-1)^j$, the next $(-1)^{j+k}$. Their product $(-1)^k$ does not oscillate. The unwanted dimension $14/15$ is below $4/3$, so this argument for discarding it fails. See [Eck–Fendley](https://arxiv.org/abs/2408.04006) Eqs. (34)–(36). This does not disprove G45.

### C112 · KNOWN · Test the anomaly even after extraction

For integral squared dimensions the Galois permutation preserves $S_{0a}^2$. Galois squares then fix the square of a cube root of the multiplicative central charge, restricting that charge to order dividing 16. Ising attains the bound. [Proof and hypotheses](PERMUTATIONS.md), [Dong–Lin–Ng](https://arxiv.org/abs/1201.6644) Thm 6.10.


## Round 8 · Nonabelian frames, crossed phases and a spectral test

### C113 · ALIVE · Two generators on a shared dimer

Take three C98 sheets. Attach an S3 register to each outgoing link and two elementary clock cycles to each dimer, one for a rotation and one for a reflection. On one shared link the actions are left and inverse right multiplication, which commute even for different generators. A parallel clock section must be fixed by both generators, hence by the whole group. [The C116 implementation](FLAGSHIP_C11x.md) reduces all sites to dimension at most four. The [clock test](results/r8/c113_local_reader.txt) has one negative pivot at the gap threshold on the regular cover.

### C114 · DEAD · Replace the two clock cycles by a single ordinary ring

In a single-cell ring of unitary permutation moves a spanning tree leaves one holonomy. Every cyclic subgroup of S3 has order at most three. On the regular representation at least two invariant vectors survive. A single ring of this kind cannot project to the one-dimensional invariant.

### C115 · DEAD · Use the unchanged C98 port hop on a split link

Put the six labels on two registers of three occupied levels each. Left multiplication acts transitively, hence a generating set has a move crossing registers. That matrix element changes two registers, one clock and one nonconstant port word. A sum of three-site operators has zero matrix element there. This only kills the simultaneous literal hop.

### C116 · ALIVE · Store a hop stage locally

Replace the offending hop by entering an active port, hopping conditionally on its internal state and leaving it. At a single transposition s, the source active level labelled q and target active level labelled sq can occupy the same register. Thus the link transfer needs just two link sites and one port. A pair penalty tests the active stage against the clock. The [repair proof](FLAGSHIP_C11x.md) and [budget test](results/r8/c113_local_reader.txt) exclude all illegal sectors below the legal ground energy plus J.

### C117 · DEAD · Use only the elementary face classes for the matter reduction

Take a based pair of loops on two neighboring faces. Put (12) on both, or put (12) and (23) on them, using links off a tree. The two classes on the generators are the same, but the concatenation is identity versus a three-cycle. Face classes alone lose the relative frames.

### C118 · ALIVE · Resolve the connection orbit before the spin projection

Gauge a spanning tree. The remaining based holonomies are a simultaneous conjugacy tuple. For a single transposition the stabilizer has order two, for two different transpositions it is trivial. In each case a fixed matter energy space induces from the stabilizer to the product of local groups. Frobenius reciprocity replaces the abelian character rule. See [C113 §3](FLAGSHIP_C11x.md) for the induced matter multiplicity and the commuting projectors.

### C119 · ALIVE · Use signed permutations in the loaded boundary strip

A transposition moves two rows and has squared Frobenius distance four from identity. A single sign flip also costs four. The strip estimate in [C98 §5](FLAGSHIP_C9x.md) needs only orthogonal transport and this integer separation. [Exact strip check](results/r8/c113_bounds.txt) and [extension to signed permutations](FLAGSHIP_C11x.md) give the same one-face lower bound for the enlarged group.

### C120 · KNOWN · Count the three commuting-pair types

One unbranched torus has the trivial pair, three nonzero binary pairs up to conjugation, and four nonzero ternary pairs up to inversion. The trial numbers of invariant spin vacua are 10, 9 and 3, giving 49. [Bantay](https://arxiv.org/abs/hep-th/9910079) Appendix 3 Eq. (36) already gives this rank. The [physical projection](FLAGSHIP_C11x.md) and [84-to-49 count](results/r8/c113_local_reader.txt) verify all three numbers.

### C121 · ALIVE · Use the spin cover of the octahedron

Replace the binary tetrahedral group in C101 by the binary octahedral group and condense the diagonal boson with index-three Ising. The dimension is exactly 4 times 48 squared divided by four, matching the S3 gauging. The transposition sector requires twists of order 32, which can come from quarter turns with a nontrivial multiplier. [The cochain](results/r8/c113_shadow.txt), [modules](results/r8/c113_modules.json), [full F reader](scripts/c113_reader.py) and [cover match](results/r8/c113_bantay.txt) complete the construction. See C123 for selection.

### C122 · DEAD · Select the lift of S3 by restriction to triality

For the permuted three fermions the coefficient module is induced from the trivial binary module of a point stabilizer. Shapiro gives H²(S3, F₂³) = H²(C₂,F₂) = F₂. Both choices restrict trivially to C₃. The argument that fixed the lift at C98 is insufficient here.

### C123 · ALIVE · Test a transposition square

In the nontrivial fractionalization class the product of two equal transposition defects is shifted on the fixed sheet by its fermion. A minimal dimension-two defect has an invertible fixed label, whose square is the unit. The shift forbids the vacuum in its square. Thus a self-dual dimension-six gauged simple in this flux can detect the lift. [Object 37](results/r8/c113_prime.txt) is such a simple. [The two Sylow tests](FLAGSHIP_C11x.md) fix the remaining three-cocycle.

### C124 · ALIVE conditional · Reduce C108 to five residual states

On the genus-two graph two independent ternary Weyl pairs split off a full matrix algebra of size nine, also for a single local probe after moving the loops. Thus a residual five-state isolated band would produce exactly 45 states. The genus-two argument of [C108](PERMUTATIONS.md) then tests Fibonacci in the vacuum UMTC framework. The residual estimate is open.

The [all-center witnesses](results/r8/c124_local.txt) work on the finite test surfaces even with a local probe. [C124 and H5](PERMUTATIONS.md) give the proof at arbitrary size and the exact open heat-trace estimate. [Round 8 literature](NOVELTY.md) covers all the survivors above.

## Round 9 · C125–C137

### C125 · ALIVE conditional · A chiral residual band in the Eck–Fendley magnet

Test Eq. (29) on the branched pair of tori. Two crossing walks per handle avoid any single fixed disk, even at an exceptional face. The smallest admissible \(L=6\) has 144 sites and 69 independent faces. [Dart and incidence check](results/r9/c125_independent.txt). [Flagship `1–4](FLAGSHIP_C12x.md) prove the one-estimate implication. The microscopic pair Hamiltonian is known. Both residual chiralities gave full braided [positive](results/r9/c125_plus.txt) and [negative](results/r9/c125_minus.txt) verification. H5 is unproved.

### C126 · ALIVE conditional · Remove the face-sector choice

A single hexagon or 12-gon is a conserved cubic unitary. Local compression from H5 makes its eigenvalue unique on the band, and on-site charge conjugation inverts it. Only +1 survives. At one three-arm junction the products carrying the two exchanging tips differ by \(\omega\). [Proof and microscopic moves](FLAGSHIP_C12x.md) `2–3, [phase check](results/r9/c136_cubic.txt).

### C127 · ALIVE · Try to fake five residual states with nonconjugate pinned anyons

Allow a product of arbitrary simple punctures. With no trace against the handle object, the symmetric three-leg counts of total five have at most one aab orbit. Duality of the two-leg marginal excludes that orbit as well as isolated diagonals. [Proof](FLAGSHIP_C12x.md) §4 and [small integer check](results/r9/c125_independent.txt). The surviving test forces Fibonacci even in this setting.

### C128 · DEAD · Pointed or higher-multiplicity impostors

Use a rank-two pointed complement to retain the apparent six torus labels. A product of its simple charges gives zero or four in genus two. At multiplicity \(m=2\) the two coefficients are already 8 and 16 and both increase. [Rank-two polynomial](FLAGSHIP_C12x.md) §4. This rules out these completions under the stated modular interpretation.

### C129 · DEAD · Saturate translated star lower bounds

Try a frustration-free regrouping on three bonds about each A. Two such stars share one leaf on seven sites. The [27-dimensional Gram certificates](results/r9/c129_minors.json) in all six orientations imply \(h_a+h_{a'}>-34/5\), whereas each isolated minimum is below \(-17/5\). [Independent realification](results/r9/c125_independent.txt). The obstruction is extensive.

### C130 · DEAD · Exact rational energy shifts in a local-probe proof

Use zero probe and one negative single-level shift of strength \(1/q\). A qutrit frozen to one Z value cannot be an eigenvector because the two off-diagonal paths have a sum of two cube roots, never zero. The strict energy difference lies inside a single forbidden rational mesh interval by algebraic integrality. [Proof](FLAGSHIP_C12x.md) §6, [test](results/r9/c129_gram.txt).

### C131 · DEAD · A direct positive heat majorant of bounded support

Even the zero-probe heat operator has norm one. Positivity and Weyl orthogonality force exponential trace for an upper majorant of weight at most \(N/4\). The same obstruction at \(N/10\) holds after face selection. [Bounds and truncated-moment witness](FLAGSHIP_C12x.md) §6 and [exact inequalities](results/r9/c129_gram.txt). This leaves growing products and indirect criteria open.

### C132 · ALIVE · Track the sign of the empty matched state

For one contact use four Majoranas. Store its b-pair sign and combine its c pair into a complex mode. Both endpoint parity flips preserve the positive reference amplitude between sign sectors. This fixes the permutation lift on the physical band. [Local phases and covariance](results/r9/c132_local.txt), [torus proof](TORUS_R9.md) `1–2.

### C133 · ALIVE · Measure a band inversion by shearing its momenta

Deform the folded gapped projector to one compact inversion. On a single even spin structure the area-subtracted Berry correction is the phase derivative of a Fourier product, giving exponents \(-6,-6,12\) modulo 288 for a shear. [Derivation](TORUS_R9.md) `2–4. The single-sheet multipliers are known from Read. The comparison controls curvature by a smooth trace majorant.

### C134 · ALIVE · Lift the re-marking to signed periods

The first nontrivial covering components have degree two and three. Using actual stabilizer periods gives [full torus operators](results/r9/c134_torus.txt) equal entrywise to the earlier modular matrices in a specified basis. The [second checker](results/r9/c134_independent.txt) starts with all signed commuting pairs. This is a thermodynamic band calculation without imported Ising amplitudes.

### C135 · ALIVE conditional · Resolve extension choices without labelling degenerate eigenspaces

For one sheet use the [edge branch](results/r9/c132_local.txt) to fix the anomaly convention. The electric centralizer rank saturates at 17 or 22. All S₃ labels must be self-dual. [Projective spectrum check](results/r9/c134_independent.txt) separates all three or six remaining cohomology choices. [Torus proof](TORUS_R9.md) `6–7 gives the ribbon and bulk-edge assumptions. Full microscopic completeness remains open.

### C136 · ALIVE conditional · Cubic qutrit star with a triangular charge projector

Add the cost J for trivial total Weyl charge on each triangle of B neighbors. The four-site star cubed collapses to a pair sum and this single three-site term. The [word and trace test](results/r9/c136_cubic.txt) at \(3\times3\) and on the smallest test surface distinguishes the deformed interaction from the parent up to any affine spectral rescaling. [Flagship §7](FLAGSHIP_C12x.md). Its own H5 is open.

### C137 · ALIVE · Remove the unknown ground energy

Replace the exponential by a positive degree-\(64NL\) Taylor filter and test the cubic normalized defect. Five equal bins solve it, and six do not. The [identity check](results/r9/c137_filter.txt) and [uniform proof](FLAGSHIP_C12x.md) §5 turn H5 into an equivalent family of rational inequalities. No fixed-size propagation to all L is proved.

[Round 9 literature](NOVELTY.md) covers every survivor including the two proposed interactions, the certificate limits and the independent torus calculation.


## Round 10 · C138 onward

[Prior-art screen](NOVELTY.md#round-10--solvable-mechanisms-beyond-static-majoranas). The microscopic TL candidate and its independent checks are in [FLAGSHIP_C13x.md](FLAGSHIP_C13x.md). The tests below were used to select it and the secondary trace problem.

### C138 · ALIVE · A real two-sided golden-chain magnet

Guess independent, interacting finite golden chains round the faces of a decorated honeycomb will enforce doubled Fibonacci. On one edge place six fixed τ labels alternating between the two sides. At either end the first two steps of the Fibonacci path have two states ending in 0 and three ending in 1. A qutrit and ququart with one occupied slot suffice. The middle three labels g,h,k obey gh,hk ≠ 00. Encode them by h=0, or by h=1 and g XOR k. Either end and this single qutrit recover the other end. Thus moving an end uses its two slots and the center, and a corner needs only one selected slot per arm. See the flagship for the matrices and full test.

### C139 · DEAD · Unrestricted Hermitian free parafermions

Try a real spin spectrum for a ternary Baxter–Fendley mode in a fixed background, targeting chiral parafermion order. Already one independent nonzero mode gives a translated regular N-gon with N>2, which cannot lie on the real line. A positive similarity metric cannot alter this. This only tests a linear, freely occupiable mode. A common sector shift, a finite collection of such backgrounds, and the same independent rule for a six-vertex charge do not help. Constrained occupations or nonlinear conserved functions are different.

### C140 · DEAD · Restore adjoints and reuse the indifference criterion

Add adjoints to the directed ternary bond sum and apply Mann et al. Thm. 2 for a putative Fibonacci liquid. Two noncommuting words U,V together with their inverses induce exactly K₂,₂. Indeed each commutes with its inverse, and all four cross commutators are nontrivial. The four words are distinct. An induced square precludes a chordal, hence an indifference graph, even after switching. This works for every primitive ±1 commutator at N>2 in the theorem's setting. No claim about all other solutions.

### C141 · DEAD · Hermitian part with the original conserved charges

Try the open three-generator path at N=3 as a wire. Take U=X₁, V=Z₁ X₂ and W=Z₂ so UV=ωVU, VW=ωWV. The second independent-set charge is UW. It commutes with V and V†, also with both end terms. This shortest example actually passes. Extend to four generators by adding Y=X₂† Z₃. The path has WY=ωYW. Now Q₂=UW+UY+VY. In [U†+V†+W†+Y†,Q₂] the word U†VY has a nonzero coefficient since U and V fail to commute. No other pair produces its exponent by independence over the ternary field. [U+V+W+Y,Q₂]=0 by the dipath rule. Thus retaining that family after Hermitian completion fails on the next open wire.

### C142 · KNOWN · Disguise on the decorated square

Test for beyond-Ising order via the Chapman–Elman–Mann example. The c,d anticommuting pair in each half cell rotates to a single generator with squared coefficient c²+d². This is the two-term identity exp(θCD) C exp(−θCD)=C cos(2θ)−D sin(2θ) for involutions C,D. The paper [2305.15625 §VIII, Fig. 7](https://arxiv.org/abs/2305.15625) gives the subsequent rotations and the resulting line graph. A barrier conclusion still needs locality and the physical gauge hypotheses of C107. A line-graph diagnosis alone does not supply electric completeness.

### C143 · ALIVE · Detect the obstruction from genus growth

Guess a uniformly complete hidden CAR solution could reach doubled Fibonacci without a local fermion map. For one irreducible collection of r mode pairs on n qubits with nonzero mode energies, all simultaneous sign choices have multiplicity 2^(n−r), by matrix units of the CAR algebra. Allow zero modes by omitting them. More generally suppose the exact protected **vacuum** counts b_g at all sufficiently large genera are powers of two times integers in a fixed finite list. This allows a bounded odd factor. The modular dimension formula gives b_g=Σᵢ(D²/dᵢ²)^(g−1), so b_(g+1)/b_g tends to D². In any compact subinterval of (0,∞) these ratios lie in a finite set. The limit is rational and is a fusion-ring algebraic integer, hence integral. In fact the ratios must eventually be constant, and strict Cauchy–Schwarz then forces every dᵢ=1. At genus two doubled Fibonacci already gives 25. Thus only pointed orders pass this stronger hypothesis. Growing sector sums, parity projections, near-zero splittings, punctures or a mere list of distinct energies need not satisfy it. This is independent of the static-gauge theorem.

### C144 · DEAD · Leave a full original Fendley block on each row

Try a finite topological band from free open disguise paths on an L×L strip. Take M generators hⱼ=Xⱼ Zⱼ₊₁ Zⱼ₊₂ on M+2 spins. The first three anticommute in pairs, the independence number of the squared path is ⌈M/3⌉, and the next available generator after h₁ is h₄. The open free solution has at most this many independent nonzero CAR energies. Even one full row has at least 2^(M+2−⌈M/3⌉) ground states under this complete CAR rule. Couplings or constraints resolving the spectator algebra can change the answer. See [Fendley](https://arxiv.org/abs/1901.08078) and [Pozsgay](https://arxiv.org/abs/2606.09462).

### C145 · DEAD · Cross ordinary Bethe wires in a static gauge

Take XXZ horizontal and vertical spin-half rings at a root of unity with static U(1) bond phases. Ask for a product solution by commuting ring Hamiltonians, targeting SU(2)₃. At one intersection the coefficient of σ⁺_left Z_center σ⁻_up in their commutator is a signed product of two nonzero exchange amplitudes with unit phases. No other pair produces that support and ladder weight. This obstruction holds within each fixed classical background before additional projections. It says nothing about coupled transfer-matrix methods.

### C146 · KNOWN · Baxterize the legal face

Try root-of-unity integrability on a single C138 face. At γ=π/5 let eᵢ be φ times the normalized singlet. On three consecutive marks, eᵢ²=φeᵢ and eᵢ eⱼ eᵢ=eᵢ for adjacent marks. Putting x(u)=sin u/sin(γ−u) gives x(u+v)(1−x(u)x(v))=x(u)+x(v)+φ x(u)x(v). Expanding the two three-factor braid words for 1+x(u)eᵢ gives the additive Yang–Baxter equation. This is the standard RSOS solution, see [Feiguin et al.](https://arxiv.org/abs/cond-mat/0612341). It does not establish the two-dimensional ground sector.

### C147 · DEAD · Omit the middle pair in C138

Put only two marks per edge side and duplicate the shared path height on the two facing slot pairs. A change of this height necessarily switches both occupations, hence all four spins. For the edge word with all adjacent labels 1, the middle flip 0↔1 is nonzero in a same-side pair projector spanning one opposite mark. See the explicit witness in the checker. This rules out the individual exchange in this literal encoding, including a sum of three-site terms.

### C148 · DEAD · Store just one bit in the middle

At left height g=1 the three allowed (h,k) are 01,10,11. Require injective recovery of h,k from the two left slots and this central symbol. Even arbitrary orthogonal quantum codewords for this readout need dimension three. C138 attains it. This does not lower-bound all encodings.

### C149 · ALIVE · Local witnesses for C136 trace data

Try to control a truncated moment matrix in a fixed flux background. One triangle word has a nontrivial commutator on six outward bonds. A bond sees only four. Separated triangles give a product which no shorter Hamiltonian word can match even modulo the face stabilizers. See [the trace proof](H5_R10.md).

### C150 · ALIVE · Require integer spectral weights in a moment certificate

Try to distinguish five from more than five residual low states by adding integrality to the C131 data. The smallest change moves one energy to the minimum, using the other levels to cancel each induced polynomial moment. The derivative of the moment map is a weighted Gram matrix. C149 controls its inverse uniformly. See [the equal-weight obstruction](H5_R10.md) for the exact hypotheses.

### C151 · ALIVE · Fix a coupling by the other conserved face energies

Try to vary a single height-preserving exchange on an entire legal vertex, with arbitrary spectator dependence, and still preserve the *two other* face energies. On the 89-state star there are 1,165 unknown matrix elements. The neighboring-energy commutators have rank at least 1,163 modulo 101 at √φ=15. At a whole edge end both analogous tests give 45 out of 47. The identity and the specified singlet lift and are independent. Thus each permitted real Hermitian choice is an affine rescaling. [Checker](scripts/c138_symmetry.py), [output](results/r10/c138_symmetry.txt) and [scope](FLAGSHIP_C13x.md). This tests individual variations under fixed symmetries.

### C152 · ALIVE · An open stable region around the real magnet

Guess the clean gap can be made local enough for stability. Split each vertex and all its slot checks equally among three faces, each edge check equally among two. On one hexagon the largest deficit from a bad arm is bounded by \(4\cdot47/200\) against a share of one. [All 262,143 nonempty masks](results/r10/c152_stability.txt) pass. The [stability argument](FLAGSHIP_C13x.md#8-c152--stability) gives a gap for any subset of shifted face terms, an explicit independent-strength window, and an existence theorem for general small errors.

## Round 11 · Native magnets

[Prior art before development](NOVELTY.md#round-11--physical-sun-exchange-and-multipolar-magnets) and [detailed solution](FLAGSHIP_PHYS.md). Physical conventions for the cards below are one atom per site, N internal levels, fundamental unless indicated, on a triangular (one), kagome (three), square (one) or honeycomb (two) lattice. The counts in parentheses are physical sites per primitive cell. The platform is nuclear-spin exchange in a Mott lattice of alkaline-earth(-like) atoms. For three-level spin-one implementations the ordinary swap is \(X+X^2-1\) with \(X=\mathbf S_i\cdot\mathbf S_j\). A cycle and its adjoint have a single complex amplitude generated by virtual loops enclosing flux. The flagged qudit simulator alternative is in the flagship. In all surviving physical tests the strengths can be taken rational in common units. A failed ansatz below rules out only what the test addresses.

### C153 · DEAD · Pair-only SU(N) liquid

Try a honeycomb lattice with two or three bond classes of signed permutations, N=3 or 4, targeting a non-Abelian singlet liquid by minimizing each pair. One two-edge path generates the endpoint swap by either order of conjugation. A simultaneous eigenvector thus requires the same sign on incident edges. A connected component of more than N sites must be symmetric, since its full exterior power vanishes. The symmetric component contains a ferromagnet. This applies on arbitrary graphs, including spin one at the permutation point.

### C154 · DEAD · Alternating fundamental and conjugate

Try a honeycomb SU(3) singlet liquid from attractive invariant bonds. A fundamental particle and a hole transforming as the conjugate in a two-sublattice Mott array have one singlet and one adjoint. On the three-site path the two singlet projectors obey \(pqp=p/N^2\) by contracting normalized deltas. They cannot both be one. At the uniformly repulsive sign, an alternating product of distinct colors costs zero. This also eliminates the pure spin-one attractive biquadratic bond parent, since \(X^2=1+3p_0\).

### C155 · DEAD · Favor the trimer on every kagome triangle

Try a resonating SU(3) parent from minus the alternating projector \(A=(1-\sum P+C+C^{-1})/6\), C the oriented cycle. At two triangles meeting at a point all four star swaps would have sign minus. This would require the fifth exterior power of a qutrit. Keeping only disjoint up triangles instead gives a unique product of normalized epsilon tensors and a gap of one in projector units.

### C156 · KNOWN · Penalize the trimer on all triangular faces

Reverse C155 to let loops resonate without a preferred singlet. Every tensor in a fixed two-color subspace has zero cost on every face. This gives at least \(2^{|V|}\) ground states with locally readable colors. See [Boos et al. (13)](https://arxiv.org/abs/1802.03179) at the ferromagnetic boundary.

### C157 · DEAD · Lock a handed octet

Favor just one eigenvalue \(\omega=e^{2\pi i/3}\) of the SU(3) cyclic permutation on kagome by oriented imaginary ring exchange, targeting SU(3)₂. Two oriented triangles meeting in one site give 3-cycles whose product is a 5-cycle. The proposed eigenvalue of the product would be \(\omega^2\), impossible. More generally a connected family of triples generates the alternating group on its union. For at least five sites this group has no nontrivial character.

### C158 · KNOWN · Keep both octets

Use positive real cyclic exchange on kagome at N=3. The minimum is the two mixed channels. On a single triangle contract a virtual epsilon with three on-site alternating maps. For this map M from three conjugate inputs to three fundamental outputs, \(MM^\dagger=2I-C-C^{-1}\) using unnormalized epsilons. Its image is precisely the two octets. [All 729 entries](results/r11/c168_fan.txt). This is the local construction of the Penc AKLT-like state in [Xu et al., §III B](https://arxiv.org/abs/2306.16192). No new uniqueness or gap claim from this check.

### C159 · ALIVE as an obstruction · Allow the singlet together with both octets

Try the positive fully symmetric projector on each kagome triangle as an SU(3) RVB parent. Identify sites with x,y,z edges of honeycomb. Attach to each z edge its x neighbor at the A end and y neighbor at B. These disjoint triples give an epsilon product killing every symmetric projector, because each star has two antisymmetrized legs. Interchange x and y for a second ground state with a different local swap expectation. [Flagship](FLAGSHIP_PHYS.md) develops this test.

### C160 · DEAD · Use native trimer cups at the Fibonacci weight

Use a qutrit in each of three parallel kagome sublattices, with one alternating projector per triangle, and ask for the overlapping corner identity of C138. On the five-site bow tie, \(A_{123} A_{345} A_{123}= A_{123}\otimes(1-P_{45})/18\). This follows by tracing one spin of the normalized epsilon and using its one-spin density. Even on the nonzero compression the eigenvalue is \(1/9\). With two shared sites it is \(1/9\) on the whole first image. Neither gives \(\varphi^{-2}\). SU(3) does not require any golden ratio.

### C161 · DEAD on P · Direct SU(3)₂ null-vector parent

The one-row two-box spin in [Liu et al. §III](https://arxiv.org/abs/2501.09567) has dimension six, and the spatial coefficients are long-ranged.

### C162 · DEAD on P · Restore the full spin-one chiral parent

The position-dependent coefficients of [Quella–Roy](https://arxiv.org/abs/1911.01505) require unboundedly many strengths. [Jaworowski–Nielsen](https://arxiv.org/abs/2202.09193) study an approximate truncation.

### C163 · DEAD · Split the SU(4) quartet into two static spin-liquid sheets

Try a single SU(4) swap on every honeycomb bond with independent spin and orbital Kitaev fluxes. On a bond leaving one hexagon the permutation conjugates a nonconstant flux factor to the other site. The conjugated difference on this support is nonzero. Equivalently the only operator at a single end commuting with the swap is scalar, and different outside sites cannot cancel the individual commutators by partial trace. Compare [A229](../A/CARDS.md). This tests one choice of integrals.

### C164 · ALIVE as a theorem · Frustration-free triangular exchange

Use real pair exchange plus one oriented ring amplitude on both types of elementary triangle. Look for a topological ground space at an irrep crossing. On one triangle the symmetric channel is either allowed, giving a polarized product on the entire lattice, or the local kernel lies in the complement of that channel. The latter case is impossible at N≤4 by the [19-site upper bound](results/r11/order.txt), [independent calculation](results/r11/c164_independent.txt) and [proof](FLAGSHIP_PHYS.md). The disk is a test patch of the one-site-cell lattice.

### C165 · ALIVE · A chiral exchange magnet at the limit of ferromagnetism

Four sites per cell on the square grid, two strengths J and gJ, one cyclic interaction. Use the diagonal joining the two odd sites of each square. Order every resulting right triangle by the same three site classes. Try to soften a nonuniform wave at rational coupling and test whether multiple copies survive at zero energy. At g=1 the local Hamiltonian is four times a projector. Two triangles force the repeated class symmetric. At six sites with two of each class the common kernel dimensions are 12, 63 and 224 for N=2,3,4, exactly the symmetric space and one extra standard representation counted with their spin multiplicities. [Integer and modular tests](results/r11/c165_local.txt). [Full derivation](FLAGSHIP_PHYS.md). The result is an interacting gapless threshold. The topological target fails because the ferromagnetic product is a ground state.

### C166 · ALIVE as a theorem · Choose the handed channel on a colored lattice

Allow three different real bonds and one purely imaginary cycle on the same colored triangles, or two equal bonds and one complex cycle. The nonzero imaginary part forces the two mixed eigenvalues apart. Test two triangles sharing an edge using the five irreducible representations on four letters. At the symmetric and mixed crossing the two repeated sites must have a symmetric pair state. This propagates to all members of each class. [Colored-complex theorem](FLAGSHIP_PHYS.md). This classifies frustration-free ground spaces under a fixed ordering of the site classes. It includes the real-ratio C165.

### C167 · ALIVE · Two delocalized flips below the first positive spin wave

Keep C165 at g=1. Put one soft wave on each of two distinct sites and cut off their collision by a relative-coordinate logarithm. The minimal collision test is the local two-pair difference in [the independent check](results/r11/c165_local.txt). In two dimensions this gives a positive-energy excitation with Rayleigh quotient of order at most \(J/(L^2\log L)\) after projection. The [gap proof](FLAGSHIP_PHYS.md) uses the moving particle inequality and a complete-graph comparison to prove a matching lower bound across all spin sectors. A further reduction to two marked positions proves that the first positive level consists of exactly one \((n-2,2)\) multiplet for sufficiently large even L. [Ordered-position tests](results/r11/c167_reduction.txt).

### C168 · ALIVE as a theorem · Uniform orientation at the ferromagnetic boundary

Use uniform, counterclockwise rings and equal swap strengths in C164. Ask whether a tie allowing only one handed mixed channel can produce an extra exact multiplet as on the square grid. A fan of four triangles admits one affine spatial coordinate in addition to the constant, with [physical ranks checked for all 16 sign choices](results/r11/c168_fan.txt). Growth through shared edges preserves at most one such direction. On a closed coherently oriented triangulation the sum of signed image areas vanishes, so the direction must disappear. [Flagship §7](FLAGSHIP_PHYS.md). The channel test treats the full parameter space mathematically. It proposes no unforced irrational setting as a physical advantage.

### C169 · ALIVE as a theorem · A column of alternating sites along a kagome path

Take three sublattices of fundamental atoms on kagome with antiferromagnetic exchange on two leg types and an imaginary cycle, \(4-h(1)\) per triangle. Seek an exact chiral singlet liquid at the local alternating/mixed tie. A chain of r corner-sharing triangles instead forces an exterior power of degree \(r+1\), with r free spins after a reversible change of variables. At SU(3) the two-triangle space has dimension 9 and the three-triangle space vanishes. At SU(4) the corresponding last dimensions are 64 and zero at three and four triangles. [Theorem and generalization to nonuniform chiral terms](FLAGSHIP_PHYS.md) · [exact identity and direct word tests](results/r11/c169_wedge.txt). No extension to an arbitrary pattern of edge overlaps is assumed.

## Round 12 · Physical clusters and the diagonal perturbation

[Derivations and Hamiltonians](FLAGSHIP_PHYS2.md) · [Literature and limitations](NOVELTY.md#round-12--exchange-between-small-sun-clusters) · [Exact replay](scripts/r12_replay.sh)

For C170–C175 use one fundamental per alkaline-earth well with SU(N) exchange, a trimer or plaquette per cell or two trimers on the two sublattices. The strong bonds are equal and the weak bonds use a second exchange pulse. The other cluster tests concern the two inequivalent four-site blocks of §§1 and 7. Each needs four spin halves per spin factor for a singlet multiplicity of two. The resulting eight-site exception uses at most four programmed amplitudes. C183–C185 instead have the four-site C165 cell. The physical counts and the limits of digital exchange are in §§1, 6, 7 and 10. Each verdict applies to the specific mechanism tested.

### C170 · DEAD · Local qutrit trimer doublet

Try to encode an orbital at each strong triangle of SU(3) fundamentals. The alternating tensor accounts for the entire singlet space. The [rectangle multiplicity test](results/r12/clusters.txt) gives one, ruling out an internal doublet.

### C171 · DEAD · A local orbital in an SU(4) plaquette solid

Try to use the two plaquette coverings of an alkaline-earth ladder as two states of each four-site block. The height-four column has multiplicity one. The two translated coverings overlap different sets of sites. [§2](FLAGSHIP_PHYS2.md) and [Van den Bossche et al.](https://arxiv.org/abs/cond-mat/0006485).

### C172 · DEAD · Uniform positive exchange on an N-color trimer

Keep the two copies of the mixed irrep for chirality. The swap class sum on three distinct colors has eigenvalues \(3,0,-3\), with the alternating channel present at N = 3,4. The mixed states are excited. [Group-algebra test](scripts/c170_clusters.py).

### C173 · DEAD · First-order exchange of two singlet orbitals

Try to generate a compass bond with one weak SU(N) swap. Between any two singlet states each one-site traceless generator has zero matrix element, by SU(N) covariance. A fundamental swap therefore compresses to \(1/N\) on a pair of singlet blocks. For spin halves the dot product compresses to zero. [§2 and direct test](results/r12/words.txt).

### C174 · KNOWN · Breathing trimer exchange

Use the two spin-half multiplets of a strong equilateral triangle. For port a opposite the pair bc, \(p\mathbf s_a p=\mathbf S(1-2P_{bc})/3\), with \(\mathbf S\) the physical spin of the block. The pair bc has spin zero or one, giving factors 1 or \(-1/3\). Multiply these at the two ends of a single weak bond. This is [Mila, Eq. (2)](https://arxiv.org/abs/cond-mat/9805078) in a real frame. [All nine projected components](results/r12/clusters.txt).

### C175 · DEAD · Three orbital axes at first order on two trimers

Try linear combinations of the nine pair contacts to obtain Yao–Lee bonds in three directions. On either triangle the opposite swaps sum to zero and distinct swaps anticommute to \(-1\) on the mixed block. Their traceless span has rank two. A common change of orbital basis preserves this rank. [Independent spin matrices](scripts/c170_clusters.py). This leaves higher orders open.

### C176 · KNOWN · Magnetic Kitaev exchange from singlet tetrahedra

One tetrahedron has two singlets with three pair axes and an independent scalar chirality. A one-link projection with interblock chirality can produce a magnetic Kitaev bond already in second order. [Wang, §IV Eq. (16)](https://arxiv.org/abs/1001.0266) includes compensating terms. This is the literature benchmark. No claim that every coupling choice in that paper satisfies P.

### C177 · DEAD · A Heisenberg-only second-order imaginary axis

Try an arbitrary real contact matrix on two regular spin-half tetrahedra. The singlet tensor for two vectors is proportional to the identity in vector indices, with orbital part a real symmetric pair contraction. Equation (5) in [§2](FLAGSHIP_PHYS2.md) uses only \(1,X,Z\) at either end. It cannot produce the missing third axis at this order.

### C178 · ALIVE as an identity · The cubic determinant

Try two scalar chiralities generated by real exchanges. On a pair of tetrahedra, the symmetric and alternating parts of the compressed triple-vector tensor separate. In the normalized Hadamard basis the YY coefficient is \(3\det C/16\) for the nonuniform three-row block. [Equations (4)–(6)](FLAGSHIP_PHYS2.md) · [64 moments and two matrix sets](results/r12/tensor.txt).

### C179 · DEAD · Sparse exchange between regular tetrahedra

Try one physical contact as the y bond. Its matrix has rank one before projection and rank at most one after projection, so (6) vanishes. In fact the square and cube of a spin-half exchange are both affine in the same exchange. [Single-contact returns](results/r12/orbital.txt).

### C180 · ALIVE · Three positive strengths

Try the four contacts (2), including a direction that should disappear from the leading orbital lattice. Test the four two-block returns. The A fields cancel at orders two and three, leaving \(ZZ-XX-12YY\) on the three different directions in units \(g^3/(16J^2)\). [Direct calculation](results/r12/words.txt) and [independent tensor calculation](results/r12/tensor.txt).

### C181 · ALIVE · A gapped toric-code phase for C180

Does a local fourth-order error preserve the order? The shortest sign-sensitive matter walk around a contracted square costs \(t^4/8\) per negative square. At \(t=1/12\) all adverse contractible walks of higher degree together cost at most \(t^4/16\) per defect. The polar rotation, physical dimer checks and two spectral-flow estimates in [§§3–5](FLAGSHIP_PHYS2.md) give R1, L0, for sufficiently small fixed \(g/J\).

### C182 · ALIVE at cubic order · A tunable starting point for a mass

Try the second positive exchange pattern (17) with no chirality. The [two-block table](results/r12/triangle.txt) gives \(a=3/4,b=9/16\). The flat-sign cubic symbol vanishes simply at \(p=-q,\cos q=-2/3\). [§7](FLAGSHIP_PHYS2.md). No proof of a stable microscopic gapless phase is claimed.

### C183 · ALIVE · Perturb the C165 chiral threshold

Add an antiferromagnetic swap on each unused A diagonal at strength \(\alpha J\). The four-site identity \(B^2=6B\) at \(\alpha=1\) implies comparison with C165 at every fixed \(\alpha<1\). Its full gap remains \(\Theta_\alpha(J/(L^2\log L))\). The small perturbation therefore cannot produce a gapped chiral or non-Abelian liquid. [§6](FLAGSHIP_PHYS2.md) · [exact group algebra](results/r12/diagonal.txt).

### C184 · ALIVE · Two lines of zero modes

At equal diagonal and ring strength test the four one-flip square equations. In (16) the determinant vanishes on both momentum axes. The exact nullity is \(2L-1\) per flipped color, and the first positive **one-flip** energy is \(\Theta(J/L^4)\). It is an upper bound for the many-body gap. [Symbol and independent position-space ranks](scripts/c184_diagonal.py).

### C185 · ALIVE · Column waves and the loss of polarization

Place waves of arbitrary second colors on nonadjacent columns. A square sees at most one occupied column. All [local fragments](results/r12/diagonal.txt) obey the zero equation. The weighted count of independent sets on a cycle is exponential in L. Above \(\alpha=1\) the quadratic energy per square of the tilted product in [§6](FLAGSHIP_PHYS2.md) is \(J(1-\alpha)\) times the squared tilt. The subsequent phase is open.

### C186 · ALIVE · A chiral honeycomb from one type of scalar triple

Supplement C182 with the two arrays of arrows (18). On a pair, the second-order arrow field telescopes and the cubic self-return vanishes. On the smallest closed three-block path the sum over all six orders is \(9YXZ/4\) in cubic units, for **both** sublattices. [Twelve-spin calculation](results/r12/triangle.txt) · [rank-two tensors](results/r12/tensor.txt).

### C187 · ALIVE · Select a chiral vacuum in every sign background

Cut only the x bonds. At the two boundaries of a half torus the \(w^{-2}\) resolvent entries detect every wrong sign on the cut. Reflection in the enlarged column family and flat Fourier averaging give (26). Exactly one parity crossing removes the doubly periodic vacuum. The remaining three are separated uniformly and the band has \(|\nu|=1\). [§8](FLAGSHIP_PHYS2.md) · [exact Pfaffians and reflected determinants](results/r12/flux.txt).

### C188 · ALIVE · Stability against changes of flux

Test an arbitrary disk probe in a flux-free patch, even in backgrounds carrying zero modes elsewhere. The two-copy CAR rotation in [§9.3](FLAGSHIP_PHYS2.md) compares the entire local algebra to a flat vacuum in norm. [Finite rotation test](scripts/c187_flux.py). Nested mode tests and (28) allow the gap argument of §5. C186 gives R1 chiral Ising, L0. [Braided coordinates](results/r12/ising.txt).

### C189 · DEAD · Uniform spin–orbital coupling

Try two singlet qubits on four four-level atoms with identical on-site exchange at every site. The return is \(-1/2-(XX+ZZ)/4\) in degree two. It preempts the independent cubic Ising Hamiltonians. [Direct return](results/r12/orbital.txt).

### C190 · ALIVE · One contacted atom in each four-level tetrahedron

Choose just atom 0 for the on-site exchange, of the same strength g as the smallest intersite contact. Its [two returns](results/r12/orbital.txt) are \(-3/32,-3/128\). There is no mixed triangle. The cubic model is two equal-handed copies of (21) with **separate** physical parity constraints. [Hamiltonian, platform and compression (33)–(35)](FLAGSHIP_PHYS2.md).

### C191 · ALIVE · Interaction between the two systems

Use the two y links of one A/B cell and its two contacted atoms. All 24 orderings on eight four-level sites give the [compressed operator](results/r12/orbital.txt) of (36), including a nonzero \(-5/96\) on XXXX at order four. This is a diagnostic for the coupled Hamiltonian. No order-four term needs to be tuned.

### C192 · ALIVE · Chiral Ising product

Apply the disk tests in both factors to a joint, possibly entangling spin perturbation. The independent exterior parities and the simultaneous local exchange with two auxiliary vacua give the same norm estimate. The resulting [§10 theorem](FLAGSHIP_PHYS2.md) has a rank-nine band with a uniform gap of order at least \(g^3/J^2\). One dimension-two simple distinguishes the product from any single sixteenfold theory times pointed data. [Full braided verifier](results/r12/pair.txt). R1 and L1 as a Deligne product, with no claim of an indecomposable theory or an escape from weak integrality.

## Round 13 · Interchange by atomic permutations

[Hamiltonian, costs and proofs](FLAGSHIP_PHYS3.md) · [prior work](NOVELTY.md#round-13--native-exchange-as-a-local-symmetry) · [independent local calculation](results/r13/independent.txt)

**Physical screen first.** These are strontium-87 nuclear quartets with permutation exchange in selected local frames. C193 uses the two tetrahedra of C190. C194–C196 use two matter atoms on a square vertex and, when needed, two per positive edge. C197–C198 use that six-site cell. C199–C203 and C209 require eight because four distinct incident drives need two separately excitable atoms in addition to the six. C204 uses three atoms. C205–C208 allow seven because a regular permutation link has six states and each of two edge directions needs at least two atoms in addition to three independent sheets. C210–C211 use at most eight because the test allows spare atoms after assigning a matter pair and two disjoint link registers. The two-body exchange table, its optical frame control and four shared pulse areas are specified in §§1–2. Smaller trials may omit rows. The three-sheet trial uses the same exchange principle and one real triangular cycle. A bare SU(4) magnet with a single common frame is a stricter question. Verdicts refer only to the mechanism indicated.

| Card | Trial and smallest test | Verdict |
|---|---|---|
| C193 | Use site permutations of one C190 tetrahedron as the microscopic interchange. A word with all atoms in level 01 is fixed by every site permutation, but is sent to all 10 by the required map. Even on the two singlet factors a common permutation acts as a tensor square. | **DEAD** for this generator. |
| C194 | Take a single native rung swap as a gauge constraint on two bare square sheets. Swapping the source alone sends one ordinary straight edge to a crossed edge. The even projection has dimension ten at a vertex but supplies no independently transportable edge bit. | **DEAD** for independent local frames. |
| C195 | Use bare, identical rail transpositions at both ends of an edge in a pair-only Hamiltonian. The odd matter observable at v has character v. A single rail site carries the trivial or the v+w character. No invariant cross term is possible. See §1. | **DEAD** for this pair geometry. |
| C196 | Pin the link to two symmetric colors and use the physical exchange as electric action. Its restriction is the identity, so a switch anticommuting with it vanishes. | **DEAD**. |
| C197 | Try a full swap and a linear color splitting with eigenvalues 0,2,4,6 on each rail atom. The target return is diag(1/2,3/8) on the symmetric and alternating pair, already biasing the switch. [Calculation](results/r13/local.txt). | **DEAD** for the proposed routing. |
| C198 | Modify the two-atom energies and give the two ends different frames. The odd and even contacts now return I/2 each, with cross term Z/2. The direct exchange supplies the other channel. [All 32 port cases](scripts/c198_local.py). | **ALIVE** as a link identity. |
| C199 | Use four separate drives at their common vertex with independent excitations and no coupling in the doubly excited sector. With the two transitions on each atom a return must undo each excitation on its own atom. The four distinct drive labels cannot return. | **DEAD** for the star. |
| C200 | Couple just transitions 1↔2 of the polarized pair. Its double-excitation inverse has off-diagonal entry 1/15. At degree four the coefficient is −4/135 on the four-link flip. [All 256 ordered words](results/r13/independent.txt). | **ALIVE**. |
| C201 | Activate both families at the same strength. The one-link, adjacent-link and mixed four-letter coefficients have switch support at most two. A nonempty change on those links has nonzero plaquette syndrome. [Matrix table](results/r13/words.json), §3. | **ALIVE** as a separation of the fourth-order terms. |
| C202 | Require a swap-only representation of the contact table in programmable frames. Dephase one full permutation by the four diagonal sign frames and solve the integer matching problem per contact. [Expansion](results/r13/frames.txt), §2. | **ALIVE** with the stated control requirement. |
| C203 | Put the charged and uncharged comparison on the full cell. A one-site swap on two equal passing sheets has expectation at least 1/4. The two-link terms have to be bounded before charging the negative exchange sectors. [Proof](FLAGSHIP_PHYS3.md), §§4–6. | **ALIVE**, R1 at K=4 in programmed exchange, prime L1. |
| C204 | Generate the whole local S3 with either sense of a native three-atom cycle. Both are even. On the six link labels the invariant subspace has dimension two. | **DEAD** for S3. |
| C205 | Preserve actual bare site permutations for both ends of a two-atom regular link. Even one endpoint cannot inject S3 into the two site permutations. | **DEAD** in this geometry. |
| C206 | Use distinct atomic frames for the two end reflections. On one edge the six low states split into trivial–trivial, sign–sign and standard–standard. Combine them with three atomic sheets and the real cyclic exchange. [Exact tests](results/r13/three.txt), §7. | **ALIVE** as an exact local nonabelian gauge symmetry. |
| C207 | Route a standard port from either end by one virtual contact each. On the regular link this pair has zero standard-to-standard block. A matrix element of the desired transport has a nonzero block. | **DEAD** for the second-order orbifold mechanism. |
| C208 | Change the relative frames while keeping two four-level atoms and each endpoint reflection a framed transposition. Requiring two visible standard ports and a sign–sign line leaves only the four weights (±1,±1), with the C207 obstruction. [Proof](FLAGSHIP_PHYS3.md), §7. | **ALIVE** as a scoped obstruction. |
| C209 | Use the same eight atoms with drive gain γ=4, merging the two linear pulse weights. Check the sixteen sign assignments and transport at a variable direct gain. [Reader](results/r13/reader.txt), [§6](FLAGSHIP_PHYS3.md#c209-a-three-strength-version-and-a-calibration-interval). | **ALIVE** at K=4 with three primitive swap strengths and an open interval for the direct gain. |
| C210 | Allow arbitrary disjoint square link registers and spare atoms in the eight-site limit, with two sheets and both ends acting by bare site permutations. Test one edge in the cheaper direction. An extra symmetry conserves its individual electric X for any invariant two-body model with the stated product code. | **DEAD** for the literal transport, [§1](FLAGSHIP_PHYS3.md#how-far-does-the-common-frame-obstruction-extend). |
| C211 | On the same layout add common-frame SU(4) cycles to try to isolate a link doublet. On up to four fundamentals the singlet multiplicities are 0,0,1 for two, three and four sites. An invariant two-plane needs two singlets. | **DEAD** for a factorized fast space, [exact color weights](results/r13/plain.txt). |

## Round 14 · Atomic S₃

[Hamiltonian and proofs](FLAGSHIP_PHYS4.md) · [prior work](NOVELTY.md#round-14--local-s₃-and-static-exchange) · [fourth-order words](results/r14/words.txt) · [independent reader](results/r14/independent.txt)

The physical screen precedes the mechanism tests. For the primary try three matter quartets at each square vertex, with independent links on the two positive directions unless specified. For the secondary use only the two triples per cell, four levels per atom. Use exchange on alkaline-earth atoms for the common-frame tests and level-selective exchange and density shifts on dressed atoms in §§2–3 of the flagship for the anisotropic tests. Every test below is static. No clock, long gadget or pulse synthesis.

| Card | Guess and smallest exact test | Verdict |
|---|---|---|
| C212 | Use a local bare sheet tripod and invariant two-site exchanges to transport chiral matter. Average a single bond over the two independent position permutations. Its coefficient becomes constant in the two indices, annihilating the standard plane. With no transforming link the bare tripod remains conserved at every order. | **DEAD** for sheet-resolved transport. |
| C213 | Give each regular link two commuting faithful ends, both bare permutations of atomic positions. The centralizer test needs at least six positions per edge, hence at least twelve per square cell even without matter. | **DEAD (P)**. |
| C214 | Share one outgoing tripod between the two directions. Six quartets including the sheets. The sign space on the tripod has dimension four. Simultaneous change of source on two independent group labels needs six signs. | **DEAD** even allowing arbitrary actions at the far ends. |
| C215 | Pin a six-state link by antiferromagnetic SU(4) exchange on one pair in each direction. Seven quartets since a link exceeds dimension four. The low wedge is irreducible, so color-commuting site permutations cannot act on it as the regular group. | **DEAD** for this pin and action. |
| C216 | Use seven quartets with separate endpoint levels 1+sign+2, a density cost for unequal sectors and a weak single-atom contact per end. In the diagonal sector (2,2) the off-code intermediates of a left and a right contact are disjoint. The standard-to-standard part of the required centered multiplier has squared norm four. | **DEAD** at second order with this pin. |
| C217 | Use three positions and three colors, penalize repeats and a fourth level. Six atoms for two links. On all 64 words the site and color permutations commute. The six zero words give both regular actions. | **ALIVE** as an electric and magnetic link, §2. |
| C218 | Add just a ferromagnetic full exchange to C217 on each triple to select the gauge vacuum. On a single link the sum of transpositions has eigenvalues 3, 0, −3. Each link separately freezes into the constant line. | **DEAD** for D(S₃). |
| C219 | Use the C217 triples with the three full atomic sheets. Six plus three sites exceed the exception. | **DEAD (P)**. |
| C220 | Couple C217 by number-conserving vacancy hops on the corners. Every low word is fully occupied, so the first matrix element out vanishes identically. | **DEAD** at every order. |
| C221 | Put pair terms on the two mixed corners and position and color hopping on the other two. The four-link square gives minus half the permutation character in units of the product of its four strengths over the cube of the pin. A four-link turn around a vertex gives only a scalar. | **ALIVE** for magnetic selection, §3. |
| C222 | Make only the pair terms weak to expose the magnetic interaction first. Test two uses each of a mixed source and a color hop meeting its color end. A single transposition survives at −1/6 in units of the corresponding monomial. | **DEAD** for the proposed separation. The equal-hop phase is open. |
| C223 | Make both color hopping and pair terms weak by a fixed fraction ρ. All position-hop backtracks are scalar. The full fourth-order interaction is a class flux cost plus smaller single and paired electric terms. | **ALIVE**, §3. |
| C224 | Use complementary adjacent pairs to project the vertex. On four outward transports a first pair breaks two flatness conditions. A matching pair on the other two links restores flatness as a full reflection. The charge coefficient is 1/8 in §4's units. | **ALIVE**, §4. |
| C225 | Keep finite color and vacancy costs, including all sectors in the spectral comparison. The guarded quantum-double disk identities and three local flow estimates give an isolated eight-state band. | **ALIVE**, R1 at microscopic K=4 for fixed sufficiently small anisotropy fraction, prime integral L1. Anisotropic exchange, §§4–6. |
| C226 | Keep the six-atom incidence and exact position and color law, but use any common-frame SU(4)-invariant pair and ring terms. Commutators force separate SU(4) on each incoming block, which splits all terms of support ≤3. [Rank test](results/r14/isotropy.txt) and [§1](FLAGSHIP_PHYS4.md). | **DEAD** for this isotropic implementation. |

## Round 15 · Global symmetry and physical color exchange

Physical screen first, [record](results/r15/plan.txt). For C227–C236 and C243 take a Mott array of selected nuclear levels of ⁸⁷Sr, one fundamental per site, two to four levels and at most six sites per square cell. Use one or two tunnel barriers for swap exchange, optionally one common real triangular cycle from virtual hopping. A test with a field uses differential light shifts. A test with a density anisotropy uses color-selective repulsion. Tests of whole families allow arbitrary strengths in the proof and include the few-strength physical subclass. C237–C242 use six four-state ions or the six dressed atoms of C225, with onsite vacancy cost, equal-color repulsion and at most two exchange strengths. Details and proof scopes are in [FLAGSHIP_PHYS5](FLAGSHIP_PHYS5.md). No enlargements of the laboratory cell.

| Card | Trial and smallest exact test | Verdict |
|---|---|---|
| C227 | Use two antiferromagnetic SU(4) pairs per cell as independent regular \(S_3\) links. The six-dimensional wedge has nonzero variance of an infinitesimal rotation, while two-link reductions of the fixed point factorize. | **DEAD** for that vacuum, §1. |
| C228 | Use two SU(3) triangles and a real ring. On one triangle the symmetric, mixed and alternating pieces have dimensions \(10,8+8,1\). A six-dimensional invariant low plane is absent. | **DEAD** for a product of regular links. |
| C229 | Jointly encode two non-Abelian links on six SU(2) spins, allowing any invariant pin. Even though \(64\ge36\), only five singlets occur. | **DEAD** at the fixed point, [counts](results/r15/native.txt). |
| C230 | Extend the test to a cocycle and arbitrary on-cell isometries. The one- and two-cell reduced densities use only absolute orbit amplitudes, forests and a connected complement. The total color variance forces the complete image to consist of singlets. | **ALIVE** as Theorem 1 in [§1](FLAGSHIP_PHYS5.md). |
| C231 | Allow flux fluctuations in a gauge singlet. On three cells require full support within the one-star invariant space. A symmetry generator has to commute with two separate left and one common right action. The \(S_3,D_4,Q_8\) convolution algebras are abelian of dimensions 11, 28 and 28. Even one nonlinear irrep forces at least nine singlets. | **ALIVE** as Theorem 2, [direct product tables](scripts/r15_native.py). |
| C232 | Drop exact gauge symmetry and test approximate two-cell marginals. Bound a square's charge variance from below by its area and the double commutator from above by its boundary. | **ALIVE** as the conditional exclusion (4) at fixed strength over gap. |
| C233 | Try six fundamentals of SU(4) with symmetry fractionalization of the ordinary double. Abelian braidings are trivial for all three groups, so the nonzero cell class cannot be matched under the standard nonpermuting hypotheses. | **KNOWN** matching input, [Cheng et al.](references/1511.02263.txt) and §1. |
| C234 | Detune one nuclear color in each quartet. The residual SU(3) has at most 26 singlets on six sites. | **DEAD** for Theorem 1 and the commutative cases of Theorem 2. |
| C235 | Use arbitrary common-axis one-site splittings plus swaps and real rings to pin separate links. Only all-distinct triples have the required weight multiplicity. The conditional three-atom energy of the six pinned permutations is matched by an average over three monochromes. | **DEAD** for this pin, §2. |
| C236 | Add same-color repulsion on qutrit triples. It gives the six-state pin, but the same-sign weak permutation and ring problem leaks from the flat orbit sum by order two. The [support check](results/r15/native.txt) tests 33 matrices and 11,775 tensors with no neighbors along a line. | **DEAD** for that extension. The density is a minimal escape from the common-axis pin obstruction. |
| C237 | Retain just the invariant bright mode at the color port. The rank-one transport erases the permutation dependence of the loop trace. | **DEAD** for the flux measurement, §3. |
| C238 | Keep the position hopper, and take \(XX\) on every weak contact. On one square eight orders survive. At \(u=1\) the single, mixed and incoming swap magnitudes are \(3,5/12,5/6\). | **ALIVE**, [full coefficient (9)](FLAGSHIP_PHYS5.md), [independent physical words](results/r15/direct.txt). |
| C239 | Test all pairs of partial moves in (9) on a flat patch. Only the complementary mixed pair makes a full star. At equal penalties its transposition coefficient has magnitude \(25/288\) in units \(D\lambda^4\rho^5\). | **ALIVE**, [5,625 ordered tests](results/r15/charge.txt). |
| C240 | Include the strong hopping in the fast sum. Two six-state one-hole blocks give the exact magnetic coefficient. For \(0<\lambda\le1/4\), \(1/2\le u\le2\), it lies in \([1,8/5)\) for (5) and \([1/2,4/5)\) for (6). | **ALIVE**, [inverse](results/r15/fast.txt) and [separate hop expansion](results/r15/bounds.txt). |
| C241 | Ask whether a direct higher microscopic return can dominate the small-\(\rho\) star. Four or five weak contacts change at most two source cells by the matched-position conservation law. A nontrivial flat change needs at least three. Two fourth-degree moves have room only for a single star transposition. | **ALIVE** as the uniform separation (14)–(17), §5. |
| C242 | Compare both full six-site Hamiltonians to an ordinary double on a torus. A based commuting pair \((s,1)\) carries a standard plane, giving a matching upper bound after both positive restorations. | **ALIVE**, R1 at microscopic \(K=4\), prime L1. See [Theorem 3](FLAGSHIP_PHYS5.md), [braided check](results/r15/charge.txt) and [prior art](NOVELTY.md#round-15--native-exchange-small-cells-and-the-role-of-color-symmetry). |
| C243 | Return to the six-fundamental strontium cell of C230 and add one arbitrary uniform differential light shift. Pick a highest-weight ground vector even at a degeneracy. Each cell image must fit within a single highest-weight multiplicity space, of size at most 16. | **ALIVE** as a uniform-field extension of the fixed-point obstruction, [§2](FLAGSHIP_PHYS5.md#2-how-to-evade-the-symmetry-test), [tableaux by two methods](results/r15/native.txt). |

The positive result is for the anisotropic single-species spin model and the sharper estimate for C225. No fully native alkaline-earth double or unconditional obstruction to its phase is claimed.

## Round 16 · Twisted vacancy processes

The target throughout is a nonzero class of the S₃ double, preferably order three. Start with the [six-atom physical screen](FLAGSHIP_PHYS6.md#1-physical-scope) on the C225 Rydberg or C238 ion array. Each trial keeps the vacancy and color density shifts, position hopping and the indicated weak arrows unless specified. Use three strengths at equal costs, with at most one added phase, repulsion or ring control. The exclusion proofs allow larger phase tables than a device needs. ALIVE here denotes a proved obstruction. [Prior work](NOVELTY.md#round-16--twisting-the-vacancy-magnet) precedes development.

| Card | Guess, smallest test and verdict |
|---|---|
| C244 | **DEAD.** A uniform Peierls flux might twist the electric return. The [four face histories](results/r16/vacancy.txt) give a cosine times the fixed-point count. Each repeated mixed corner loses its uniform phase. |
| C245 | **DEAD.** Resolve the mixed Raman flip by position and color with a common phase and a fixed address mask. On two triples the four-hole return leaves the cross ratio in [§4 (5)](FLAGSHIP_PHYS6.md), depending only on those two labels. C248 excludes it as a twisted generator. |
| C246 | **DEAD.** Use signs on XX to cancel the paired transposition in favor of another process. The two extra histories have one duplicate. The [exact coefficient](results/r16/vacancy.txt) has modulus at least \(u/[4(2+u)]\). |
| C247 | **DEAD.** A direct fourth-order electric star would avoid the complementary return. A changed permutation costs four single-atom visits per link. Four links need sixteen, versus eight available. [§4](FLAGSHIP_PHYS6.md). |
| C248 | **ALIVE.** Test arbitrary normalized flat star amplitudes obtainable from two complementary corners and class flux costs. The two adjacent stars form a tree. Their phase ratios factor by link and all projective S₃ factors lift. [Theorem 3](FLAGSHIP_PHYS6.md#4-what-the-fourth-order-paths-can-see), [nonaxial controls](results/r16/gauss.txt). |
| C249 | **DEAD on P.** Replacing the internal vacancy by a physical fermion hole needs three odd transitions to independent colors. Two modes supply only two states of opposite parity. |
| C250 | **DEAD.** Add one imaginary three-atom cyclic exchange. On a single filled triangle a reflection reverses the loop product \((iJ)^3\) and diagonal phases cancel. [§8](FLAGSHIP_PHYS6.md), [test](results/r16/vacancy.txt). |
| C251 | **DEAD.** Penalize simultaneous vacancies by a finite pair blockade to hide the blank. All [216 erasure paths](results/r16/vacancy.txt) still have nonzero arrows, so the diagonal relation defect still propagates. |
| C252 | **ALIVE.** Allow Gauss phases to read arbitrary bounded neighborhoods. Blanking any subset of links respects the action. Inclusion–exclusion and a root in each component reduce the flat law to a circuit and characters. [Theorem 1](FLAGSHIP_PHYS6.md#2-a-fixed-vacancy-and-local-gauss-phases). |
| C253 | **ALIVE.** Permit the D204 possibility of failures of the group law at curvature. For monomial symmetries the defect commutes through pair erasures on alternating chains, fixing all bounded blank patterns. [Theorem 2](FLAGSHIP_PHYS6.md#3-group-laws-imposed-only-on-flat-words), [periods 3–9](results/r16/vacancy.txt). |
| C254 | **ALIVE.** Allow arbitrary mixing within good and defective sectors. The product of two fourth powers with the good projector between them has a nonzero star entry bounded below by 32 or 8 in stripped units. [Theorem 4](FLAGSHIP_PHYS6.md#5-exact-symmetries-with-arbitrary-action-on-defects), [check](results/r16/moment.txt). |
| C255 | **ALIVE.** Even without preserving the good subspace the exact eighth moment is quadratic in \(1/\rho\) with nonzero constant. [§6](FLAGSHIP_PHYS6.md#6-removing-the-preservation-assumption) excludes all but two possible ratios at fixed phases and gives explicit arithmetic bounds. |
| C256 | **ALIVE.** Remove all exceptions for C225. Inserting one diagonal energy gives a second identity. The [seven monomials](results/r16/weights.txt) and the three overlapping pairs of indices forbid joint vanishing for arbitrary arrow phases and all positive ratios. |
| C257 | **ALIVE.** Test the same two moments on C238. [Two enumerations](results/r16/weights.txt) agree on 119 monomials. None of 32,768 independent real sign assignments has a common root at equal, half or double repulsion. |
| C258 | **KNOWN.** The earlier rectangle permits a single weak strength at strong hopping \(D/4\), or \(\lambda=\rho\). [§8 (12)](FLAGSHIP_PHYS6.md) gives both thresholds. This is a specialization for the two existing ordinary magnets. |

No new physical twisted model. See [the six reference laws and frozen braided tests](FLAGSHIP_PHYS6.md#7-what-was-excluded). The eighth and ninth powers are exact matrix identities used to test a symmetry. No perturbative Hamiltonian above fourth order is proposed.

## Round 17 · Quartet rings

The physical screen is [§1](FLAGSHIP_PHYS7.md#1-physical-screen-and-reference-hamiltonian). The target throughout is the ordinary prime L1 exchange gauging of two positive Ising layers. Try four \(^{173}\mathrm{Yb}\) quartet wells, up to six sites for repacking, with a doublet shift, compass exchanges, a midpoint pair and one invariant cycle or Γ projection. The trial couplings can be comparable. The negative tests allow more freedom in the couplings. ALIVE here denotes a proved obstruction for that physical search. There is no passing positive card. [Starting literature and follow-up](NOVELTY.md#round-17--su4-cycles-and-exchange-of-ising-sheets).

| Card | Guess, smallest instance and verdict |
|---|---|
| C259 | **KNOWN.** Take the two itinerant flavors on one four-link quartet as sheets. The local six-Majorana parity reverses both. [Yao–Zhang–Kivelson (5)–(9)](../NOV/refs/0810.5347.txt), [§1](FLAGSHIP_PHYS7.md). |
| C260 | **DEAD.** Try an actual reflection at that quartet. Conjugation by the first b times the difference axis exchanges c,d and reverses the mass. [Clifford words](results/r17/cover.txt), also A310. |
| C261 | **DEAD.** Keep only the split transport product as the ring and use midpoints for the charge. On one edge the midpoint flips only the redundant coordinate. On a connected torus this leaves every gradient copy. [§7](FLAGSHIP_PHYS7.md#7-sharpness-gauss-law-and-the-gap-of-the-reference). |
| C262 | **DEAD.** Substitute one real SU(4) cycle on the requisite four sites. The all-traceless ranks on a plaquette are 15,31,120. [Tensor calculation](results/r17/ring.txt), C269. |
| C263 | **DEAD.** Try a chiral phase or a unitary color rotation around the loop. Four distinct matrix units isolate one oriented coefficient and at least six weights across every cut. [§2](FLAGSHIP_PHYS7.md#2-what-the-fourth-order-cycle-supplies). |
| C264 | **DEAD.** Keep the time-even five-vector projection. On four ions the Clifford trace gives ranks 5,11,15, still too high. The four-axis projection also fails. [Rank test](results/r17/ring.txt). |
| C265 | **DEAD.** Use three Γ directions so one leg has rank three. The other cuts have ranks four and six. Across a 3+1 split the A319 plane bound allows only two. [§3](FLAGSHIP_PHYS7.md#3-joint-vertex-encodings). |
| C266 | **DEAD on P.** The half-filled square SU(4) Mott ring of [Zhou–Wu–Wang](references/r17_1712.08365.txt) has six on-site states. |
| C267 | **KNOWN.** Use one product template for the transport and charge with separate matter and classical switches. [D189](../D/FLAGSHIP_PHYS4.md#d189-what-a-stricter-operator-test-would-exclude) already gives different maximum leg ranks, even allowing classical repacking. |
| C268 | **DEAD.** Reverse the roles of the terminals by using a single connected quartet swap F as the quantum switch. Its square retains \(-F/2\). [Two-site test](results/r17/mott.txt). |
| C269 | **ALIVE.** Test collective vertex encodings including a two-Γ projection. On a single bond the possible images reduce to two-axis pair planes. Sixteen signs on a triangle pass the involution test and none admits the required odd axis. [Theorem 1](FLAGSHIP_PHYS7.md#3-joint-vertex-encodings), [exact systems](results/r17/local.txt). |
| C270 | **ALIVE.** Allow unspecified charge terms commuting with each routed bond. The exterior test on three or four legs forces a scalar or swap. The four-vertex residue would need a common square Wilson word in all switch sectors. Its kernel is zero. [Theorem 2a](FLAGSHIP_PHYS7.md#5-deriving-the-electric-swap), [matrix tests](results/r17/local.txt). |
| C271 | **ALIVE.** Allow an entangled encoding of every read. The four-site matching and the phase-sensitive triangle identity exclude a balanced involution with rotated connected swaps and arbitrary singles. [Theorem 2b](FLAGSHIP_PHYS7.md#6-why-entangled-switch-registers-still-need-two-tensors), [words](results/r17/mott.txt). |
| C272 | **DEAD on P.** The sharp comparison with [D202](../D/FLAGSHIP_PHYS5.md) requires two inequivalent Γ projections. |
| C273 | **ALIVE.** Restrict the joint vertex changes to Clifford encodings with a field of weight at most two. The commuting swap coset eliminates all crossing stars and restored flips and forces one six-site support pattern up to relabeling. [Theorem 3](FLAGSHIP_PHYS7.md#8-a-single-axis-ring-after-joint-clifford-encoding), [binary check](results/r17/packing.txt). |
| C274 | **DEAD.** Use that six-site Clifford pattern to realize both channels with product rings. All fifteen distinguished-pair choices leave only three independent binary labels, while the four directions require four. [Pauli masks](results/r17/packing.txt). |

## Round 18 · Charge–flux exchange on C225 and C238

[Physical screen](results/r18/plan.txt), [prior work](NOVELTY.md#round-18--chargeflux-symmetry-of-the-six-atom-double) and [proofs](FLAGSHIP_PHYS8.md). Unless rejected on P, the trials use (1) of FLAGSHIP_PHYS8, the original square array of six \(^{87}\mathrm{Rb}\) or \(^{171}\mathrm{Yb}^+\) four-level sites. Three strengths suffice at equal penalties. The optional fourth separates the repulsion from the detuning. The comparison unitaries and probes are tests of these pair Hamiltonians. No extra hardware terms. All cards target the nontrivial \(C\leftrightarrow F\) symmetry of \(D(S_3)\) or its gauging. Both ALIVE results are obstructions.

| Card | Guess, smallest instance, exact test and verdict |
|---|---|
| C275 | **KNOWN.** Apply an automorphism of the six group words on every link. All six are inner and fix every character. [Enumeration](results/r18/action.txt), [Nikshych–Riepel §8.1](references/r18_1309.5026.txt). |
| C276 | **DEAD.** Use the diagonal mirror on the two outgoing links. Inversion of the measured flux of one commuting pair swaps \(G,H\), fixing \(C,F\). Adding complex conjugation acts trivially. [Characters](results/r18/action.txt). |
| C277 | **DEAD on P.** The [Lu–Wang–Vishwanath model (1)–(3)](references/2608.05294.txt) has a suitable six-site count but its controlled plaquette and charge-conjugation checks exceed the interaction filter. |
| C278 | **DEAD on P.** Directly gauge with the \(SU(2)_4\) string-net. One edge already has five levels. |
| C279 | **DEAD.** Rotate the three colors by a Fourier matrix on each atom. One centered repulsion bond fixes the diagonal algebra and the vacancy line, excluding that rotation. [Leg test](results/r18/ports.txt). |
| C280 | **DEAD.** Translate the link centers by half a diagonal with arbitrary atomic frames. A matched outgoing pair of triples lands on a nine-contact incoming pair. [Geometry](results/r18/masks.txt). |
| C281 | **DEAD.** Reverse the links by inverting each permutation in an entangled triple. The Lie dimensions of a weak position end and color end are \(9,15\) or \(3,6\) on the full words. [Exact spans](results/r18/ports.txt). |
| C282 | **DEAD.** Twist by vacancy phase rotations. One strong match and an adjacent mixed corner force a common staggered phase, reduced to parity by the real quadrature. This acts trivially on the filled code. [Signed constraints](results/r18/masks.txt). |
| C283 | **DEAD.** Sew by independent bijections of the six link words, preserving flat squares. Only 36 of 720 common path maps work. All 1,296 square assignments are vertex frames. The automorphism graphs tunnel identically. [Path test](results/r18/masks.txt), [wall test](results/r18/action.txt). |
| C284 | **DEAD.** Try interpreting a cut with only parity matched as the exchange, without the relative phase. The order-18 subgroup then tunnels vacuum into \(A+F\), incompatible with invertibility. [Wall test](results/r18/action.txt). |
| C285 | **ALIVE obstruction.** Classify all independent unitary frames on atoms, links or whole source cells, with permutations of the blocks. A cell and its six contacts expose separate full link algebras. The internal hop restores the three simple one-atom ideals on each. The only residual maps are (4), gauge frames, translations and the diagonal mirror. [Theorem 1](FLAGSHIP_PHYS8.md#3-c285--full-symmetry-group-of-the-two-arrays), [leg](results/r18/ports.txt) and [mask](results/r18/masks.txt) tests. |
| C286 | **ALIVE obstruction.** Test even local circuits commuting with the Hamiltonian. An open standard-charge arc is cheap. Two transverse probes agree on every flat state. Cutting a winding loop forces any circuit exchanging the two bosons on the band to raise some arc to the magnetic scale. [Two-end and torus checks](results/r18/strips.txt), FLAGSHIP_PHYS8 §§4–6. |

The [explicit involution](results/r18/tensorator.json) is checked on [all C225 F,R coefficients](results/r18/lift.txt). The [independent wall and fusion calculation](results/r18/action.txt) gives the known four \(\sqrt3\) and two \(2\sqrt3\) species. No physical defect realization is claimed.

## Round 19 · Windows for the six-atom double

[Full proof](FLAGSHIP_PHYS9.md) · [Prior art and search depth](NOVELTY_PHYS.md) · [Replay](scripts/r19_replay.sh)

**Physical filter first.** Every trial targets ordinary \(D(S_3)\) on the two original triples of four-level atoms per square. The unmodified option uses the C225 detuning, same-color repulsion and bright, incoming and mixed XY contacts on \(^{87}\mathrm{Rb}\). The extended option keeps these pair processes, adds SU(4) exchange on existing density pairs, and admits one circulating four-atom exchange on \(^{171}\mathrm{Yb}^+\). Each leg flips a pair of doublets. Equal-amplitude internal forces supply the bright contacts, matched polarization forces the incoming contractions, dispersive shifts the costs, full matched flip-flops plus diagonal densities the swap, and a pump with two intermediate mode conversions the ring. There are three strengths on each stated slice. The ring option requires simultaneous selective interactions on 81 routes. It uses the parity-flip interpretation of ring exchange specified in [§2](FLAGSHIP_PHYS9.md#2-physical-screen-and-hamiltonians). No charge projector or gap-comparison term is added to either physical Hamiltonian. Negative diagnostics test the same sites or a subset of their couplings.

| Card | Verdict | Guess, smallest test and result |
|---|---|---|
| C287 | **DEAD** | Apply the connected-graph Perron argument on C225 unchanged. One mixed pair changes the vacancy number by two and either hop by zero. Even and odd words never communicate. [§4](FLAGSHIP_PHYS9.md#4-reflection-odd-states-and-a-local-heat-kernel). |
| C288 | **DEAD** | Use a fixed two-atom arrow as the hopping-graph involution for the amplitude ratio test. Its square is the projection onto the two participating words, leaving 14 of the 16 local levels outside. [Pair masks](scripts/r19_local.py). |
| C289 | **ALIVE** | Use the odd eigenspace of one transposition and a positive part of the heat kernel. [Four paths on each of 108 inputs](results/r19/local_final.txt) and the [two-corner bound](results/r19/tail.txt) give \(D w^8/500\) for the bare charge cost up to \(w=10^{-3}\), conditional only on \(0\le\lambda\le1/4\). |
| C290 | **DEAD** | Add a direct magnetic pin but keep only vacancy contacts. Four incidences per changed permutation require at least eight events for a star. [§3](FLAGSHIP_PHYS9.md#exact-microscopic-returns). |
| C291 | **DEAD** | Try the same unresolved bright axis for each color on a ring. On good triples the symmetric read is constant and the three-cycle has the identity response. [Face algebra](FLAGSHIP_PHYS9.md#3-full-face-and-star-algebra). |
| C292 | **DEAD** | Try the balanced sign ring at \(D/8\). On four empty triples \(F=81,j=12\) and the [unshifted cost difference](results/r19/faces_final.txt) vanishes. The good-only zero-space test fails. |
| C293 | **DEAD** | Try the 42-per-cell residual budget of (4) in the plain column norm. Each of two [empty mixed contacts](results/r19/local_final.txt) has 27 outputs, already exceeding 42 in total. |
| C294 | **DEAD** | Count only occupied faces of a tag. The eight faces around a missing center admit a field flat on all eight with nontrivial inner Wilson loop. Change the two edges crossed by a dual transposition string from the center through the north face to the exterior. [§6](FLAGSHIP_PHYS9.md#tags-disks-and-norms). |
| C295 | **KNOWN** | Eliminate only the creations on a locally flat orbit. For a single link the split is the one in [D248/D250 §5](../D/FLAGSHIP_PHYS8.md#5-uniform-control-inside-the-singlets), an unrefereed internal precedent. Its link alphabet is invariant. The mixed atomic deletion leaves that alphabet immediately. |
| C296 | **ALIVE** | Weight the multi-hole columns, bound actual fills and combine the Lie remainder before taking norms. [Two-link counts](results/r19/weights.txt), [finite series](results/r19/series_final.txt) and [second certificate](results/r19/independent.txt) close the singlet estimate at \(1/900\). |
| C297 | **ALIVE** | Retain the sign ring at \(D/10\) and include permutation exchange on the density bonds. The [whole face table](results/r19/faces_final.txt) is positive off the desired words and [all six flat star columns](results/r19/cluster.txt) give \(-625/8192\) per transposition at fourth order. |
| C298 | **ALIVE** | Combine C296–297 with the four-swap heat kernel. [Theorem (1)](FLAGSHIP_PHYS9.md#1-the-two-claims) gives \(E_9-E_8>D x^4/64\) with every microscopic ratio at least \(10^{-3}\) on the top portion of the interval. R1, K=4, prime L1. |
| C299 | **ALIVE** | On unchanged C225 first invert the fast cells, keep the magnetic term fixed on the comparison path and separate the fast residuals. [Connected returns](results/r19/bound4.txt), [full recursion](results/r19/origtest.txt), [independent test](results/r19/pair_check.txt) and [Theorem (2)](FLAGSHIP_PHYS9.md#1-the-two-claims) give \(D w^8/600\) at \(0<w\le1/1500000\), \(\lambda=1/18\). R1, K=4, prime L1. |

## Round 20 · Quadratic dihedral flux in a multipolar magnet

[Physical screen](results/r20/screen.txt) · [Prior art](NOVELTY_PHYS.md#round-20--quadratic-flux-in-a-multipolar-magnet) · [Model and proofs](FLAGSHIP_PHYS10.md) · [Reproduction](scripts/r20_replay.sh)

All new trials target the type-III three-colour order. The reference tests C300 and C306 are precedents. C301–305 and C307–314 use the two even triangle quartets per translation or their on-site truncation. On ions the longitudinal bonds are state-selective forces, the transverse bonds are matched transitions, and one kind of circulating exchange has a binary moment at each passage. The permutation alternatives use four nuclear-spin states of alkaline-earth atoms with state-independent hopping for exchange and diagonal penalties for matching. Tests which need no references omit those doublets. Unless rejected at the screen there are at most six sites and at most four signed strengths. [§§1–3](FLAGSHIP_PHYS10.md) give the actual axes, including how to generate the loop. X denotes a transverse binary translation. The failed tests concern a specified construction of the flux operator.

| Card | Guess, smallest test and verdict |
|---|---|
| C300 | **KNOWN.** Two parallel XX bonds excite and remove the same defects on one square. Their products are unsigned. [Wu et al. §II C, Fig. 3](../NOV/refs/2103.16625.txt). |
| C301 | **DEAD.** Get a full matched hexagon from pair quadrupoles. Even completely general pair matrices change at most four of the six required quartet words in two insertions. The intermediate inverse is diagonal. |
| C302 | **DEAD.** Two triangle permutations can cover six sites. On the matched all-zero word every permutation acts by one. The reduced inverse then kills the intermediate vector. |
| C303 | **DEAD.** Add phase-biased four-site cycles and uniform-frame SU(4) exchange, or Heisenberg exchange on polarized ions. The all-highest-weight state is a common eigenvector, including under the conjugate cycles. The required signed return on that word is nonzero. This obstruction needs the common product eigenvector. |
| C304 | **DEAD.** Drop word 11 and try three-level ions. The central toggle at one of the three corners sends 00 to 11, so a complete radial resonance on even words is lost. |
| C305 | **DEAD.** Use a bare transverse pair and four-site X exchange on the complement. Its flip has the same amplitude for zero neighbours and for exactly two adjacent nonzero neighbours. The target signs differ. |
| C306 | **KNOWN.** Keep three adjacent double-corner moves. Their signatures are the three nonzero even three-bit words. Two steps return only by repetition. [D137–144 §3](../D/FLAGSHIP_PHYS.md). |
| C307 | **DEAD.** Take the opposite pair 0,3 and the complementary four-site exchange. Rays 0 and 3 both change. A translate therefore changes one of the same bonds. [All pairs](results/r20/contacts.txt). |
| C308 | **DEAD.** Use pair 0,2 to isolate the two-level systems. Rays 2 and 5 still overlap with translates. Only the adjacent pairs have disjoint translated signatures. [Cut enumeration](results/r20/contacts.txt). |
| C309 | **DEAD on P.** A bare three-corner loop plus sixteen fully decorated complementary loops requires seventeen instances. |
| C310 | **DEAD.** Read both central quartets only, using one of four parity choices per quartet with a reference for identity. The cost is 16 six-ion products. Moving the adjacent pair at \(v-d_1\) changes the sign by \((-1)^{x_{e_4}}\). [Commutator](results/r20/arity.txt). This tests exact reset. |
| C311 | **DEAD.** Reduce the decorated complement to fifteen parity products with the first pair bare. On the sixteen independent flat inputs all Fourier numerators are ±4. [Coefficients](results/r20/contacts.txt). |
| C312 | **ALIVE.** Read only opposite edges untouched by every bare pair. Two quartets, four pinned doublets and 16 octagonal exchanges. [Contacts](results/r20/contacts.json), [return and holonomies](results/r20/independent.txt). Exact gap for \(K=J\) through \(J/U=1/2\). |
| C313 | **ALIVE.** Use two real \(j=3/2\) ions and one shared reference per translation. The transverse pair is quadrupolar. [Physical table](results/r20/calcium.json), [exact return](results/r20/calcium_check.txt), [energies](results/r20/energy.txt), [mode network](results/r20/bus.txt). R1 with exact ground band, integral L1 at second order. |
| C314 | **DEAD.** Shorten the complement to a hexagon while keeping the pair invisible. Even seven-site terms miss the product of two missing-direction parities. [Endpoint check](results/r20/arity.txt) and FLAGSHIP_PHYS10 §7. The bound concerns that split. |

## Round 21 · Short exchange and independent defects

[Proofs and scope](FLAGSHIP_PHYS11.md) · [Prior art](NOVELTY_PHYS.md#round-21--short-exchanges-and-exact-defect-coordinates) · [Local tests](results/r21/cards.txt) · [Graph tests](results/r21/graphs.txt) · [Independent physical check](results/r21/independent.txt)

**Physical screen applied before the tests.** C315–318 start with four addressed ions per square translation, two spin-one sites per link or a spin-one site and a doublet. C319–328 start with the two matched \(j=3/2\) quartets on the triangular lattice. A repeat over three positions would still fit six sites. C329 uses one quartet and two doublets in the D262 island geometry. Take equal-strength density or compass tests and one or two transverse gains, with at most one pin or extra sign setting. The cyclic option uses a single plaquette exchange type. [Platforms, origin of the couplings and the superset tested](FLAGSHIP_PHYS11.md#physical-screen). For a negative test I allow even arbitrary matrices on up to four sites. Wider operators occur only as mathematical lower bounds and saturation proofs. No model passing P survived. ALIVE in this round denotes a proved obstruction.

| Card | Verdict | Guess and smallest decisive test |
|---|---|---|
| C315 | **DEAD** | Try an \(S_3\) reflection star from direct four-ion exchange on the two distinct image labels of each link. Acting on the identity with \((01)\) changes all eight spin-one sites. The trace itself separates by image. [§7](FLAGSHIP_PHYS11.md#7-the-spin-one-alternative). |
| C316 | **DEAD** | Move to the bit and trit encoding to put the faithful \(S_3\) magnetic energy on a short ring. All four bit signs and four equal nonzero trit frequencies give a nonzero coefficient \(81/1296\) on one plaquette. [Fourier sum](results/r21/cards.txt). |
| C317 | **DEAD** | Use one binary reset per star to impose invariance under a reflection. Its six-word orbit splits into three two-cycles, so three lines survive. [Permutation test](results/r21/cards.txt). |
| C318 | **KNOWN** | Replace the fixed reflection by any family of commuting monomial involutions after reset. A six-letter vacuum has at least two orbits. [Van den Nest, Theorems 1–2](references/r21_1108.0531.txt), [all 3,496 commuting subsets with identity omitted](results/r21/cards.txt), [full torus version](FLAGSHIP_PHYS11.md#7-the-spin-one-alternative). |
| C319 | **DEAD** | In the matched type-III geometry, spend an on-site flip to expose a private syndrome. Its partner must move five distinct quartets. [Cut enumeration](results/r21/graphs.txt). |
| C320 | **DEAD** | Try two equal three-corner rings with the same private mismatch pair. The consecutive split cuts opposite rays shared with translates. The other three-plus-three partitions also fail privacy. [All cyclic cuts](results/r21/cards.txt). |
| C321 | **DEAD** | Let both \(2+4\) moves acquire phases from their own changed words and extra spectators. At width four the large move has no external read. Commutation leaves the small amplitude additive in the two other colours, of rank at most two instead of four for the required local sign. [§3](FLAGSHIP_PHYS11.md#3-the-two-site-reset-bond). |
| C322 | **DEAD** | Within the fixed local sign try to read two slopes from one foreign quartet via a different copy of a parity. Choose the shifted small-corner potential in (3). A single site sees only one slope for each of the six bond orientations. [Tilt test](results/r21/graphs.txt). |
| C323 | **ALIVE** | Allow the signed star itself to change, preserving only the uniform colour product and a true reset bond. Its mixed Fourier coefficient on odd tori is \(1/4\). Four compulsory changes plus four spectators force **eight**, attained by the old unpadded construction. [Proof](FLAGSHIP_PHYS11.md#3-the-two-site-reset-bond). |
| C324 | **KNOWN** | Use three unsigned adjacent exchanges with exact motion, hoping for a twist from constraints. The period product is one on crossed jumps. [D142](../D/FLAGSHIP_PHYS.md#7-a-precise-all-ratio-exclusion-with-the-rings-removed) already gives the three toric orders. |
| C325 | **DEAD** | Keep the D137 paired signs to try to make its order-three selection exact at finite gain. The vacuum and adjacent moves 0 and 1 give ordered amplitudes \(-2,0\). [30 mismatches in 54 order tests](results/r21/cards.txt). The known perturbative return survives. |
| C326 | **ALIVE** | Try arbitrary external signs on those three pairs. Exact commutation yields a mixed tensor. Each rank-two frequency plane belongs to a single kagome triangle and admits linear two-spoke representatives. The mixed period product must vanish. [§4](FLAGSHIP_PHYS11.md#4-dressing-every-move). |
| C327 | **ALIVE** | Move two signed individual corners and the remaining four. Only one singleton is visible on each foreign triangle. A rank-two slice needs at least four spectators and there are three. Rank-one slices have trivial mixed response. [§4](FLAGSHIP_PHYS11.md#4-dressing-every-move). |
| C328 | **ALIVE** | Permit arbitrary signs of both other colours on either of two independent changes. Five sites still force every slice to have rank at most one. **Six is sharp** for the two-move class. [Optimality proof](FLAGSHIP_PHYS11.md#4-dressing-every-move), [algebraic witness outside P](results/r21/witness.json), [exact gap](results/r21/energy.txt). |
| C329 | **ALIVE** | Repack as the single-copy D262 triples and replace every sign, keeping the flips. At four sites, any rank-two slice has only one choice of extra quartet. The split honeycomb gives unique short representatives and zero mixed winding action. [§4](FLAGSHIP_PHYS11.md#4-dressing-every-move), [actual port test](results/r21/graphs.txt). |
| C330 | **ALIVE** | Vary the whole six-state basis on each bit–trit link to shorten an \(S_3\) Wilson square. Joint diagonalization of the additive kernel reduces every unitary case to a grid test. The trace needs exactly eight sites. Only \(256\chi-\epsilon\) up to scale and shift can drop to seven on one square. [§7](FLAGSHIP_PHYS11.md#c330-the-sharp-bound-for-a-qubit-and-a-qutrit), [integer spans](results/r21/wilson.txt), [independent all-grid calculation](results/r21/wilson_check.txt). |
| C331 | **ALIVE** | With C330's four data ions, add one or two polarized spectator spins per square to mediate the cost at order two. Both returning terms have to touch the auxiliary system. They leave at most six data sites. [§7](FLAGSHIP_PHYS11.md#c331-two-short-interactions-through-a-separate-spin). This permits a general gapped auxiliary Hamiltonian decoupled from the unrestricted links at order zero. |

<a id="round-22"></a>

## Round 22 · Four-ion magnets and the transported S₃ condition

[Screen, model and proofs](FLAGSHIP_PHYS12.md) · [Prior art before development](NOVELTY_PHYS.md#round-22--transport-by-multipolar-exchange) · [Literal cell](results/r22/cell.json) · [Independent checks](results/r22/independent.txt)

**Screen.** The target is the integral L1 \(D(S_3)\). Use hyperfine ions, with a spin-one trit, four spin-orbital quartets and, where needed, one auxiliary of at most four levels. A translated cell of the concrete trial has six sites, six single-ion energies, 15 longitudinal pair terms, four two-ion compass exchanges (eight products) and two staggered transfers of the same ring type on the same four sites. Magnitudes \(U,2U,4U,t\). Removing the counting spin leaves five sites, the four exchanges and two rings. In C340–345 the detector is allowed any forces of the indicated support to give necessary conditions, including interactions more general than the physical list. C347–351 use a three-ion cell (trit, sign quartet, sensor) with up to six sensor bonds, a detuning and drive, optionally a pair correction on each of 15 data pairs. The two tests ask about necessary local processes. No independent physical electric penalty is assumed for a successful model. The five-site equality tests are mathematical sharpness comparisons outside P. There is no positive microscopic card this round.

| Card | Verdict | Guess and smallest exact test |
|---|---|---|
| C332 | DEAD on P | Import B378 with every blocker counted. One square reads 16 external occupations. [B §1](../B/FLAGSHIP_PHYS12.md#array). |
| C333 | DEAD | Use a single SU(3) triplet swap or SU(4) exchange on a corner. Its transition block on the partner is an outer product, of rank at most one against three for a fixed-sign clock. [Block test](results/r22/spins.txt). |
| C334 | DEAD | Use one scalar reversal of a uniform trit exchange. The two possible shifts take zero to orthogonal states. [§1](FLAGSHIP_PHYS12.md#1-physical-screen-and-target). |
| C335 | DEAD | A bare alternating ring on the four q spins fixes the symmetric pair but leaves both orbital products in its minimum. [Characters](results/r22/spins.txt). |
| C336 | DEAD | Flip the orbitals on every transfer. The negative orbital product now has an antisymmetric state at the minimum. [Characters](results/r22/spins.txt). |
| C337 | ALIVE locally | Permit both doublet pairings. The only minimizing character is \((+,+)\), and every broken word costs \(2U\), even at wrong orbital product. [§4](FLAGSHIP_PHYS12.md#4-a-four-arm-multipolar-magnet--c335c339). |
| C338 | KNOWN | Select five-sign parity by a single spin one with \(U(n-2M)^2\). All 16 accepted words have unique zero. [Classical comparison](https://arxiv.org/abs/1901.04405), [exact count](results/r22/spins.txt). |
| C339 | DEAD | Combine C337–338 with \(X_q c+Y_q Z_s s\). The two costs \(2U,6U\) split the even trit by \(t^2/(\sqrt3 U)\). Odd trits are absent from the second-order minimum. [Independent return](results/r22/independent.txt). |
| C340 | ALIVE as a bound | Try an arbitrary doublet with pair interactions to detect the five signs. A degree-four determinant cannot be zero only on good parity and positive elsewhere. Three levels are sharp by C338. [§5](FLAGSHIP_PHYS12.md#5-how-small-can-a-charge-detector-be--c340c343). |
| C341 | ALIVE as a bound | Use all Zeeman and quadrupolar axes of one central quartet with no direct data pairs. An additive positive matrix pencil needs dimension five, attained algebraically by a signed Laplacian. [All 32 words](results/r22/spins.txt). |
| C342 | ALIVE as a bound | Let the auxiliary change only in some directions. Averaging over coherent pair flips leaves at most \(k-2\) completely unchanged directions at support \(2\le k\le4\). The bound is sharp in the support class. [Mask test](results/r22/spins.txt). |
| C343 | ALIVE as a bound | Use arbitrary charge ground-state overlaps with literal shifts. A four-cube inequality forces a second-order splitting at least (9), for every detector with maximum support four and the stated sector structure. [§5](FLAGSHIP_PHYS12.md#5-how-small-can-a-charge-detector-be--c340c343). |
| C344 | ALIVE as a bound | Retune even and odd compass exchange independently. Matching the three- and four-trit matrix elements restores the projected amplitude but overcompensates the two-visit return. [§6](FLAGSHIP_PHYS12.md#6-can-stronger-odd-exchange-repair-it--c344), [probes](results/r22/transport.txt). |
| C345 | ALIVE as a bound | Permit a shared, interacting detector independent of q, with kernel (13). Scalar literal returns force a common auxiliary ray. No four-site marginal then sees a reversed central C. [13 varying sites](results/r22/transport.txt), [§7](FLAGSHIP_PHYS12.md#7-a-shared-charge-detector--c345). |
| C346 | ALIVE as sharpness only | Does the four-arm transport itself work at the lower bound? The algebraic five-site charge projector gives \(-2I-24\Re\mathcal W_p\) per cell in units \(t^4/\Delta^3\). [§8](FLAGSHIP_PHYS12.md#8-where-the-support-bound-is-attained--c346), [two independent expansions](results/r22/independent.txt). |
| C347 | ALIVE as a bound | Replace the four arms with one resonant singlet and triplet in arbitrary additive fields. A strict decision would have degree at most four, contradicted by a pair of sign frames. [§2](FLAGSHIP_PHYS12.md#2-one-resonant-ion--c347c351). |
| C348 | ALIVE as a bound | Test whether every separator needs all six data sites. An integer separator of degree five has margin one. Five is optimal. [648 inputs](results/r22/degree.txt). |
| C349 | ALIVE as a bound | Add direct pair corrections to the singlet–triplet measurement. The gain has numerator degree at most five. A contrast of zero five-site marginals still sees the good projector with a fixed sign. [Certificate](results/r22/margin_cert.json). |
| C350 | ALIVE as a sharp bound | Approximate the target with a nonuniform positive denominator of ratio \(\kappa\). The exact optimal error at numerator degree five is \(3/(3+4\kappa)\) over tables. [§3](FLAGSHIP_PHYS12.md#3-exact-cost-of-the-ternary-decision), [independent verification](results/r22/independent.txt). |
| C351 | ALIVE as a bound | Postpone the first nonscalar local energy to orders three or four on a simple isolated branch. The leading determinant coefficient gives the same obstruction with arbitrary additive analytic fields. [§2](FLAGSHIP_PHYS12.md#2-one-resonant-ion--c347c351). |
| C352 | ALIVE as a bound | Allow actual color motion with a conserved rotation, using four SU(3) corner exchanges, two density contacts and one field in a three-site cell. The target coefficient gives squared commutator at least \(4/3\) per unit squared local generator for unit Q gain, attained on diagonal generators. [§9](FLAGSHIP_PHYS12.md#9-what-if-the-exchange-moves-the-colors--c352c353), [Weyl test](results/r22/symmetry.txt). |
| C353 | ALIVE as a bound | Test whether the same rotations become harmless after imposing binary flatness and charge, even granting the projection. In a flat orbit the remaining total trit parity cannot hide a nonzero four-local commutator at \(N>8\). [§9](FLAGSHIP_PHYS12.md#9-what-if-the-exchange-moves-the-colors--c352c353), [matrix-unit and parity check](results/r22/independent.txt). |

## Round 23

The [physical screen and derivation](FLAGSHIP_PHYS13.md) and [prior comparison](NOVELTY_PHYS.md#round-23--fourth-order-small-cell-magnets) apply before the individual tests. C354–356 use the trit and four spin–orbital ions of C346. The remaining proposals use at most six sites of the Rb/Cs cell below. A scalar shift does not count as an independent coupling. The tests of a magnetic component use no free electric constraint.

| Card | Verdict | Guess and smallest test |
|---|---|---|
| C354 | DEAD on P | Reuse C346 with a direct charge exchange. Four orbital sites and a trit exceed the ring limit. |
| C355 | DEAD on P | Couple the trit and the four-orbital product to the same cat phase. The transverse vertex product would be a second ring type alongside staggered square transfer. |
| C356 | DEAD | Replace that product with four pair contacts to the same cat phase. The cost of a phase fault is twice the broken-square cost. The square of a sum contains partial charges. |
| C357 | DEAD | Detune the four spin exchanges, selecting their orientations by bare blockade. Without conversion each atom’s level records all its trit action. One square is unitarily independent of the trits. |
| C358 | DEAD | Give every excited pair a density interaction. On a single square the diagonal energy commutes with the change of basis of C357, including at resonance. |
| C359 | DEAD | Bridge two trit arms with a resonant one-particle hop. The single-particle inverse has off-diagonal element 1/3 in J units and reads two trits at order two. |
| C360 | DEAD on P | Store the four independent arm transitions in two ions and scatter both at once. The empty levels, three doublets and one fixed transition require nine levels in total. |
| C361 | DEAD | Let the third atom exchange with the empty relay level on the second, no conversion. The relay can copy the same trit action. A single square remains independent of the data. |
| C362 | DEAD | Retain just the two-particle conversion. Without exchange from the relay, one trit factors out. |
| C363 | ALIVE locally | A collision and a hop on three atoms. The first return that knows a ternary phase needs all four weak contacts. |
| C364 | ALIVE locally | Use linear polarizations into a singlet–triplet atom with perpendicular fields. The first nonconstant response is the product of the four electric factors at order four. |
| C365 | DEAD for this proof | Drop exclusion of neighboring square centers and strip the contacts independently. The four-step excursion at a shared trit has phase ω or its inverse. |
| C366 | ALIVE | Six sites with no intra-square marker exclusions. Use one disk for all distinct centers and three sign selections. The common second-order term is −19/6 per cell in exchange units. At fourth order the costs are 15/112 per wrong ternary check and 1/2 per wrong vertex. [Exact cluster](results/r23/collision.txt) and [gas bounds](results/r23/bounds.txt). |
| C367 | ALIVE | Remove all vertex–vertex exclusions. At fourth order only the bulk scalar changes, by −2 per cell. Both neighborhood estimates decrease. [Counts](results/r23/collision.txt). |
| C368 | ALIVE | Vary the pair-conversion amplitude to κJ. For 1/2 ≤ κ ≤ 1 the two-sided gap bounds are proportional to κt⁴/J³. At zero conversion the ground dimension is 6ᴺ+2ᴺ. [Response](results/r23/collision.txt) and [comparison](results/r23/bounds.txt). |
| C369 | DEAD for this fourth-order mechanism | Replace the bare blockers by finite positive density costs in C366. Both orientations feed the same level. The trit splits at second order by 3/(4+3V/J) in units t²/J. [Finite inverse](results/r23/relax.txt). |
| C370 | ALIVE | Use a fourth level on C, and a field and two-site exchange on the parity of the two outgoing signs. Both orientations are driven, only one reaches the resonant collision. Two single-edge selectors and the disk blockade remain. [36 local words](results/r23/relax.txt). |
| C371 | DEAD for an exact Q coefficient | Keep the coherent selector and soften either remaining single-edge selection with density shifts. A nonzero wrong four-trit harmonic is unavoidable. [Positive path argument](FLAGSHIP_PHYS13.md#relax). |
| C372 | ALIVE as a bound | Remove all hard orientation tests using arbitrary coherent fields on the seven drives of (22) and at most two spare levels. With nonnegative path weights the possible sets of varying edges have width at most four. Eight incomparable sets are needed. [§10](FLAGSHIP_PHYS13.md#selectors). |
| C373 | ALIVE as a bound | Keep one selector, using the same physical atoms. A four-frame antichain requires the layout with two drives on each atom after deletion. Without a spare-to-spare hop all possible full harmonics have the same exponent product. [4,320 placements](results/r23/selectors.txt). |
| C374 | ALIVE as a sharp bound | Permit that hop and attach just one spare at a time. A fixed connection from a spare pair to a driven pair gives an unwanted partial harmonic in some frame. Two selectors are necessary in this family and C370 attains the bound. [Independent check](results/r23/independent.txt). |

<a id="round-24"></a>
## Round 24

**P first.** All trials target a bulk untwisted S₃ double. Use six Rb/Cs atoms with C366's two-site contacts, dimensions 3,4,4,4,4,3 (last at most 4), bare hopping and conversion, no kinetic tests or rings. All finite costs are diagonal pair shifts, with the field and exchange changes shown below. In units J the base strengths are 2,1,x and v = V/J. C376–377 and C379–383 take v = 2. C377 and its descendants also use 1/2. C378 uses 3,1,1/2,x with v = 3. A radial law counts one scale shared with v, including every distance in the specified channel. [Physical assumptions and counts](FLAGSHIP_PHYS14.md#cell) · [prior art](NOVELTY_PHYS.md#r24). A failure of one coefficient by itself kills only the indicated mechanism.

| Card | Verdict | Guess and smallest test |
|---|---|---|
| C375 | DEAD for cancellation | Phase one transfer to remove C369. At either end of the three-state inverse the cross magnitude is still 1/(4+3v). A π phase changes the ground space to a doublet. [Relay](FLAGSHIP_PHYS14.md#interference). |
| C376 | ALIVE locally | Put the spare level h on C at the energy of f, with opposite transition signs. The relay vectors are orthogonal. The square gain is 10/3, with scalar folded norm. [Square](results/r24/square.txt). |
| C377 | ALIVE locally | Keep C a trit. A +J/2 field between the two orientations cancels their induced mixing exactly. Gain 62/21, norm cross term 1/21. [Inverse](FLAGSHIP_PHYS14.md#interference). |
| C378 | DEAD for exact Q | Use the coherent product-bit selection of C370, price every other forbidden pair at 3J. The wrong four-trit harmonic has coefficient −8/8337. [All inputs](results/r24/squares.json). |
| C379 | DEAD for isolated-center addition | Keep C377 and allow simultaneous vertex and trit excitation. The inversion on corner 0 produces −11/192 per direction on the single-trit clock from that pair. [Crossed paths](results/r24/pairs.txt). |
| C380 | DEAD for isolated cancellation | Retiming F with the two incoming flips first avoids early inversion. A corner-2 spectator of C377 gives 142/11487 per entrance on X₃. [Mixed inverse](results/r24/square.txt). |
| C381 | DEAD for arbitrary spectator shifts | Try C376 instead. Equal shifts cancel the cross term, unequal shifts on f and C give −13/1720 at (1,2). [Mixed inverse](results/r24/square.txt). |
| C382 | DEAD | Make A's two lower states orthogonal records of a. A pure vertex circuit changes the sign and leaves the record untouched. The charge vanishes on projection. [Lower states](FLAGSHIP_PHYS14.md#records). |
| C383 | DEAD for scalar return | Select overlapping lower states by one phase-dependent compass bond on A. A virtual return to the unused lower state has interference 1−ω. [Clock algebra](results/r24/square.txt). |
| C384 | DEAD for movable signs | Spread just the x orientation read by one translation. Strict loss for a sensor seeing two signs destroys every four-step star. [Equality test](FLAGSHIP_PHYS14.md#tails). |
| C385 | ALIVE as exclusion | Allow all finite penalties and arbitrary marker density tails with local sign reads. Test for emergent binary flux after trit selection. The entire fourth order is scalar plus electric stars with 2^(N+1) vacua. [Mixed returns](FLAGSHIP_PHYS14.md#pairs). |
| C386 | ALIVE as exclusion | Put all three sign reads on full translated tails as well. Four locally distinguishable minima remain already at order two and no star connects them. [Wall energy](FLAGSHIP_PHYS14.md#tails). |
| C387 | ALIVE as sharp bound | Retune the four A,B conversions, allowing interference anywhere in the last arm. Worst single-error four-trit amplitude relative to target is at least D/(D+v) for either sign read. Equal magnitudes attain it. [Ratio](FLAGSHIP_PHYS14.md#ratio). |
| C388 | ALIVE as exclusion | Give either C376 or C377 full tails. Even with scalar trit gain the sign planes order at second order. A corrected local sign tests any narrow low band. C378 gives the same test. [Sign test](FLAGSHIP_PHYS14.md#spectral). |
| C389 | ALIVE as exclusion | Try mixing the unsplit binary fluxes with excited trits in the unprojected C385 magnet. Four local Pauli pairs force a uniform O(Jx⁶) upper bound on E₉−E₁. [Variational bound](FLAGSHIP_PHYS14.md#spectral). |
| C390 | ALIVE as exclusion | Look for a later splitting of the homogeneous signs of C386. An antiunitary symmetry and local rotations give an upper bound of every fixed power in the drive on a locally indistinguishable band gap. [Proof](FLAGSHIP_PHYS14.md#powers). |

<a id="round-25"></a>
## Round 25 · Can a finite hierarchy protect the pair collision?

All trials target the untwisted S₃ double. The [physical screen and notation](FLAGSHIP_PHYS15.md#cell) are common. Six Rb/Cs tweezer sites, respective dimensions 3,4,4,4,4,3 (the last becomes 4 with h), pair contacts and detunings, no ring, at most four strengths. Use \(v=2\) and \(x=1/5\) as fixed-ratio screens. Variable v is tested as an explicit boundary requested for this round. Each ALIVE verdict below concerns the stated test or bound. None is a positive finite-drive phase verdict.

| Card | Verdict | Guess and first exact test |
|---|---|---|
| C391 | DEAD | Apply C377 with both signs identical to **every** marker, including the contact. After relabelling F, the sole sign operator is a star. Each energy has multiplicity at least \(2^{N+1}\). [Cycles](FLAGSHIP_PHYS15.md#symmetry). |
| C392 | DEAD | Resolve the product sign only, keeping A,B blind. Local simultaneous flips commute with the Hamiltonian and toggle dressed fluxes with rank \(N-\gcd(L_x,L_y)\). [Ranks](FLAGSHIP_PHYS15.md#symmetry). |
| C393 | DEAD | Resolve just the horizontal spin and its translates. Independent vertical flips give rank \(N-L_y\) on plaquettes. [Ranks](FLAGSHIP_PHYS15.md#symmetry). |
| C394 | DEAD | Use an angular zero of one continuous inverse-sixth-power contrast to isolate the intended pair. Directions of arbitrarily distant copies are dense in the plane. [Geometry](FLAGSHIP_PHYS15.md#symmetry). |
| C395 | DEAD | Cancel the tail by combining two radial contrast channels of the same power. Vanishing at one exterior radius also cancels the addressed contact on that ray. [Geometry](FLAGSHIP_PHYS15.md#symmetry). |
| C396 | DEAD for an exact node | Try a polarized P level whose leading channel has a node. The full quoted Glaetzle diagonal curve has axial to transverse ratio \(17/655\). [Pair data](FLAGSHIP_PHYS15.md#symmetry). |
| C397 | DEAD for cancellation | Retain local selectors, add a common sign-blind shift of J to excited levels and keep C377. At \(v=2\) the relay inverse has cross entry \(-2/149\). [Relay](FLAGSHIP_PHYS15.md#symmetry). |
| C398 | DEAD for an exact fourth-order projector | Reset the common-shift field to J/3. Mixing at order two vanishes but the wrong-A ratio is 3/5 and the cross entry of the squared inverse is 1/112. [Relay](FLAGSHIP_PHYS15.md#symmetry). |
| C399 | DEAD for the isolated resonance | Let even the three atoms on one square repel at strength V. The directed gain on the correct local frame decays as \(1/(3v^2)\), since the transfer now connects two expensive pairs. [Pair](FLAGSHIP_PHYS15.md#symmetry). |
| C400 | ALIVE as an order test | Keep an independent addressed core, use the entire marker tail and ask when the anisotropy is below fourth order. A trit costs \(3x^2/(4+3v)\) at second order. [Boundary](FLAGSHIP_PHYS15.md#addressed). |
| C401 | ALIVE as an upper bound | Try arbitrarily large V at fixed drive. Two occupied centers inside a box of side m cost at least a constant times \(v/m^6\). The vertex gap bound vanishes at least as fast as \(v^{-2/7}\) at fixed drive. [Packing](FLAGSHIP_PHYS15.md#packing). |
| C402 | ALIVE as a variational test | In the full-tail magnet, multiply a sign by vertex-level phases so only one transition changes it. At one F the remaining edge joins heights one and two. [Commutator](FLAGSHIP_PHYS15.md#star). |
| C403 | ALIVE as a gap bound | Keep all positive tails with \(v x^6\) small. Measure five consecutive signs by majority. A two-flip transition changing the result requires a wall at **both** ends. [Dilute estimate](FLAGSHIP_PHYS15.md#dilute). |
| C404 | ALIVE as a density theorem | Try avoiding sign order at \(v x^6\) of order one or larger by using only sign-independent excitations. A coherent insertion into a vacant square gains energy linear in the insertion amplitude. [Comparison](FLAGSHIP_PHYS15.md#insert). |
| C405 | ALIVE as a uniform exclusion | Test all positive hierarchies in the literal six-site magnet and the two cancellation variants. The two patch bounds give a common \(O(Jx^7)\) upper gap bound. [Scope](FLAGSHIP_PHYS15.md#result). |
| C406 | ALIVE as a microscopic exclusion | Leave the core sign-selective, retain the full nominal marker repulsion. Eliminate the markers of a fixed neighborhood at the actual bottom energy. Four disjoint flux and edge Pauli pairs give \(E_9-E_1\le CJx^6v\) below \(x^{-2}\). [Local inverse](FLAGSHIP_PHYS15.md#addressed). |
| C407 | ALIVE as a coefficient | Keep those interactions and choose \(v=c/x^2\), or use C377 at \(v=x^{-1}\). The limiting fourth-order data operator is the ideal one plus trit pin \(1/c\), respectively the ideal one. [Response and stability](FLAGSHIP_PHYS15.md#addressed). The microscopic lower gap remains open. |
| C408 | ALIVE as a finite-v data phase | Give C the orthogonal fourth level, address the core, and impose identical exterior costs across each center. Every disjoint-center spectral response is scalar. The exact fourth-order Hamiltonian has a stable double for sufficiently large fixed v. [Derivation](FLAGSHIP_PHYS15.md#fourlevel). |
| C409 | ALIVE for local convergence | At \(v=1/x\) use C408, or the three-level C377 version. Replacement of an arbitrary fixed data box tests the exact microscopic ground state. Its translation-averaged local marginals converge to the double vacuum. [Limit](FLAGSHIP_PHYS15.md#fourlevel). |
| C410 | ALIVE as an effective symmetry | Test the finite-v C408 magnet for broken binary gauge invariance from simultaneous occupations. The complete mixed operator adds fields but respects all stars. [Proof and two independent sums](FLAGSHIP_PHYS15.md#gauge). |
| C411 | ALIVE for local convergence | Move the atoms into different layers, allow unequal exterior shifts and give every internal pair a residual J. Even with noncommuting exterior inverses the four-level design at \(v=1/x\) has the same disk limit with Q penalty \(60/551\). [Proof](FLAGSHIP_PHYS15.md#offset). |
| C412 | ALIVE as a precision bound | Test C408 and C411 for a positive exterior sign error with prefactor \(Jy\), for instance \(y=x\) using the drive scale. Subtract the two height-one responses before estimating the exterior. For \(vx^6\to0\), \(y/x^2\to\infty\) forces \(g_r=o(x^4)\). [Estimate](FLAGSHIP_PHYS15.md#precision). |
| C413 | ALIVE as a local limit | Make the same error \(y=\mu x^2\) and take \(v=1/x\). One sign comparison has limiting coefficient \(\mu/d_\ell^2\) times its geometrical weight. An error \(o(x^2)\) preserves disk convergence. [Operator](FLAGSHIP_PHYS15.md#precision). |
| C414 | ALIVE as a coefficient bound | Keep every translated comparison of C413 at \(\mu=1/256\). A read uses at most two horizontal and two vertical edges. In the limiting coefficient the eight-state width is at most \(L^2 2^{-L/2}/2\) and the gap exceeds \(1/40\) on even square tori from \(L=36\). [Proof](FLAGSHIP_PHYS15.md#band) and [independent algebra](results/r25/precision.txt). The [microscopic transfer](FLAGSHIP_PHYS15.md#transfer) costs a size-dependent hierarchy. Its illustrative parameter point is DEAD on P. |

<a id="round-26"></a>
## Round 26 · Exchange selection rules

**P first.** [Screen and Hamiltonians](FLAGSHIP_PHYS16.md#screen) · [prior art](NOVELTY_PHYS.md#r26). Target the magnetic and inversion contacts of the ordinary \(S_3\) or order-eight dihedral double. One to six \(^{173}\mathrm{Yb}\) atoms per translation with \(n=2,3,4\) nuclear colors, real swaps of strength \(J,J/5,2J/5\) as needed and at most one circulation. Each failure concerns the stated mechanism. The extensions to more general contacts below are bounds.

| Card | Verdict | Guess and smallest test |
|---|---|---|
| C415 | DEAD | Forbid different excited rays in a globally invariant trit magnet. The pair orbit contains the symmetric six and the alternating three. [Color test](FLAGSHIP_PHYS16.md#colors). |
| C416 | DEAD | Use a reference and a whole excited triplet at each SU(4) site. Even one independent pair of forbidden directions spans both irreducibles under rotations. [Pair](FLAGSHIP_PHYS16.md#colors). |
| C417 | DEAD | Give all markers the same single forbidden ray and overlap their neighborhoods. The first five connected quartets already require a zero exterior power. [Alternation](FLAGSHIP_PHYS16.md#colors). |
| C418 | DEAD | Share one conserved trit color among sites of every translated cross. On the first edge crossing its boundary the exchange changes its count by one. [Counts](FLAGSHIP_PHYS16.md#colors). |
| C419 | DEAD | Add a chiral triangle to disconnect selected color words coherently. Its imaginary matrix element leaves the nonzero real part of every unlike-color swap. [Connectivity](FLAGSHIP_PHYS16.md#colors). |
| C420 | KNOWN | Connect both dimer spins equally to a third spin. A singlet cuts off the entire contact, as in the [frustrated ladder](references/r26_2104.00692.txt). |
| C421 | DEAD | Open one leg of a trimer to obtain a single selected clock axis. The squared outgoing norm on one trit is \(8/9\), distributed over an adjoint multiplet. [Eq. (1)](FLAGSHIP_PHYS16.md#colors). |
| C422 | DEAD | Add a circulating two-port triangle at the quartet simplex. With one fundamental data atom the nonscalar coefficients still contain a full adjoint or vanish. [Covariance](FLAGSHIP_PHYS16.md#contacts). |
| C423 | DEAD | Use two singlet dimers with ports on the same spin and cancel the two time orders. The simultaneous column has squared norm \(3/4\) in units of \(t^4\). [Five spins](FLAGSHIP_PHYS16.md#strength). |
| C424 | ALIVE as a bound | Spread a simplex contact over translated spins and use interference. On unrestricted data the two-order strength relative to the product is at least \(2(n^2-2)/(n^2-1)\). [Bound](FLAGSHIP_PHYS16.md#strength). |
| C425 | DEAD | Hide a uniform contact on a singlet of two data spins, with the other port acting on one member. Opening the second port turns the singlet into a triplet and activates the supposedly dark contact. [Kernel](FLAGSHIP_PHYS16.md#kernel). |
| C426 | DEAD | Put two uniform contacts on consecutive pairs of a three-spin code. Simultaneous creation cannot vanish on any nonzero vector because the overlap is one spin. [Coherent test](FLAGSHIP_PHYS16.md#coherent). |
| C427 | ALIVE as an exclusion | Make one of the two adjacent contacts unequal, e.g. \(t,2t\). Even cancellation between time orders forces ordered exclusion if the other profile is uniform on its support. [Lie identity](FLAGSHIP_PHYS16.md#coherent). |
| C428 | ALIVE as a local exclusion only | Couple each dimer port to two consecutive data pairs. A shared singlet and a triplet on either outer pair give mutually exclusive branches. Only disjoint spins respond. [Example](FLAGSHIP_PHYS16.md#example). |
| C429 | ALIVE as an obstruction | Allow nonuniform ports on both sides, arbitrary encoded data and private marker irreps. Exact ordered exclusion forces all shared-spin contributions to vanish and splits the remaining inputs into sectors dark to at least one arm. [Theorem](FLAGSHIP_PHYS16.md#kernel). |
| C430 | ALIVE as a stronger obstruction | Couple a simplex to three sites at strengths \(t,2t,t\) and translate by one leg. Even the coherent kernel is zero on the single overlap for SU(3) and SU(4). [Theorem 3](FLAGSHIP_PHYS16.md#higher) treats arbitrary complex profiles and overlaps. |
| C431 | KNOWN | Tune a real four-spin cyclic exchange equal to each leg swap on two spin-half dimers. Singlet-pair creation vanishes and transfer has amplitude \(2t\). [Eq. (11) and precedents](FLAGSHIP_PHYS16.md#ring). |
| C432 | ALIVE for exact exclusion | Join two such rectangles at one ferromagnetic dimer. In the one-triplet sector either side can be occupied, never both. The third dimer gives six sites. The isolated lower energy in \(J\) units is \(1+x-\sqrt{(1+x)^2+8x^2}\). [Cell](FLAGSHIP_PHYS16.md#coefficient). |
| C433 | DEAD for a double | Couple the exterior spin totals along their two axes with ferromagnetic sign. At \(g=J/5\) the fourth-order pair coefficient is \(4/11,4/21,-4/19\) in spin order \(0,1,2\). Its minimum is aligned. [Two-cell calculation](FLAGSHIP_PHYS16.md#coefficient). |
| C434 | ALIVE as a gapless magnet | Keep all six spins, cyclic and pair exchange only, and test whether the mobile triplets order at finite coupling. One spin-\(L^2\) ground multiplet, charge gap at least \(J/20\), and a two-sided \(J(t/J)^4/L^2\) spin gap. [Theorem 4](FLAGSHIP_PHYS16.md#ring) and [uniform proof](FLAGSHIP_PHYS16.md#gap). |
| C435 | ALIVE as a two-color obstruction | Use the translated C430 triangle with a dimer instead of a simplex. With one shared spin a transverse Pauli test has determinant \(-1\) at either required weight. [Extreme overlap](FLAGSHIP_PHYS16.md#half). |
| C436 | ALIVE as a kernel test | Make both contacts unequal outside their common pair. The overlap still has to be a singlet by the two ladder equations. [Repeated weights](FLAGSHIP_PHYS16.md#half). |

<a id="round-27"></a>
## Round 27 · Fivefold geometry and nonintegral commuting checks

[Physical screen and platforms](FLAGSHIP_PHYS17.md#physical) · [Prior art before selection](NOVELTY_PHYS.md#round-27--small-cells-and-the-l2-test) · [Local tests](FLAGSHIP_PHYS17.md#cells) · [Exact output C437–450](results/r27/cells.txt)

| Card | Verdict | Guess, smallest test and result |
|---|---|---|
| C437 | DEAD | Use the bottom momentum pair of a five-transmon XY loop as two Fibonacci port tests. The two possible squared overlaps are \((3\pm\sqrt5)/8\). |
| C438 | DEAD | Give that loop flux π to rotate its doublet. Only one mode remains at the bottom. |
| C439 | DEAD | Match the golden-chain interaction with equal flip, detuning and next-neighbor density in Rydberg rows. The three-site block requires a flip/density ratio \(f^{-5/2}\) in magnitude. |
| C440 | DEAD | Use two sides of a regular dipolar pentagon for the missing ratio. The norm of its required square is −1. |
| C441 | DEAD | Use pure spin-one biquadratic exchange as the singlet selector. Two adjacent selectors sandwich to 1/9 of the first. |
| C442 | DEAD | Start spin-3/2 wires with the integrable isotropic bond using two powers of the dot product. The two-site interpolation determinant is 20. |
| C443 | DEAD | Rotate a j=3/2 quadrupolar compass between two icosahedral axes. The doublet overlap probability is 2/5. |
| C444 | DEAD | Ask the full icosahedral crystal field to mix the quartet. Two fivefold rotations force scalar action. |
| C445 | DEAD | Try the two SU(3) octets of one trimer for golden recoupling. Neighboring antisymmetrizers give 1/4 in that sector. |
| C446 | DEAD | Use a single imaginary cycle to select a chiral octet. At equal exchange and circulation the singlet lies lower by \((3-\sqrt3)J\). |
| C447 | DEAD | Put a fifth-root hopping phase in the transverse part of a spin-half exchange. The singlet overlap on three sites stays 1/4. |
| C448 | DEAD | Seek a single recoupling on consecutive antisymmetric SU(4) pairs. The probabilities 1 and 1/4 occur with ranks 4 and 20. |
| C449 | DEAD | Make a golden flip with flux \(2\pi/5\) on four transmons. A square and a bridge give a [transverse-field Ising model](FLAGSHIP_PHYS17.md#square) at K=2. Its [gap stays at least \(4ft^2/(3J)\)](FLAGSHIP_PHYS17.md#ising) along the path to a product. |
| C450 | DEAD | Cancel that flip at π to defer selection. The same bridge selects the two Néel patterns on even tori. |
| C451 | ALIVE as an obstruction | Try to hide a free boundary degeneracy in the selected exchange array. One [annular separator](FLAGSHIP_PHYS17.md#split) splits the two sides exactly. Any surviving extra matrix would be visible in the local algebra. |
| C452 | ALIVE as an obstruction | Allow exactly orthogonal ways to move a charge past a middle hole. Identical exterior marginals give a nonzero matrix element on a [corridor](FLAGSHIP_PHYS17.md#transport). Commutativity admits a ground projection between its two halves. |
| C453 | ALIVE as a rigidity theorem | Allow arbitrary multiplicity matrices and independent local frames in a proposed commuting parent. Three positive reduced matrices on [one three-boundary space](FLAGSHIP_PHYS17.md#vertex) have scalar pair products. Five boundary circles fix the probabilities, including multiplicity. |
| C454 | ALIVE as an obstruction | Hide the amplitudes of that parent in a nonarithmetic decomposition into checks. [Local disk supports](FLAGSHIP_PHYS17.md#arithmetic) recover all the measurement projections up to Hermitian spectral operations. Every real continuation fixes each squared dimension. |
| C455 | ALIVE as an obstruction | Generate the missing couplings by virtual states, ordinary multipoles or a regular polyhedral frame. [Field closure](FLAGSHIP_PHYS17.md#sw) includes finite-order selection with arbitrary degeneracies. Fibonacci requires at least degree four in a real number field of parts. |
| C456 | ALIVE as the stronger theorem | Admit unknown fusion counts on a homogeneous patch. An extra hole forces the vacuum partner to be unique with multiplicity one. Rectangular ranks then force dual symmetry. [Only disk and annulus tests](FLAGSHIP_PHYS17.md#annuli) are needed on the specified family. |
| C457 | ALIVE as an extension | Dress the selected space by an unknown strictly local unitary. An inner detector and outer disk tests still recover [the same charge probabilities](FLAGSHIP_PHYS17.md#dressing). No field assumption on the circuit. |
| C458 | ALIVE as a corollary | Force an exceptional coupling by a finite unitary site group on a quartet. [Splitting the regular representation](FLAGSHIP_PHYS17.md#symmetry) gives a totally real gauge of entry parts for linear invariance, subject to the stated common-basis condition. |
