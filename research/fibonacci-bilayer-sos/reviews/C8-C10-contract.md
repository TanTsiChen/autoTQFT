# Verification packet C8-C10

```json
{
  "id": "C8-C10",
  "created": "2026-11-14T15:35:37",
  "mode": "contract",
  "inputs": {
    "../RESULTS.md": "de601f17bda9554c91ab231821a646b7dd001e88e974d755fc555fa6d7f44c59",
    "../CONTRACT.md": "58b33e66d1d09d24afb62e84eedee509fd5c7dd4b1d6eed1cf3a6a9bc6fa38ad",
    "../journal/row-proof.md": "11968ffe2c2d5880834f43eb2ba9d2ec84ef5c93aee9409d467aa1659ba45dde",
    "../journal/proof.md": "63644d158ae2ee616deaf87a8d062738abe478dcc44d35b283de195616faeda2",
    "../journal/layer-proof.md": "2ac52f436798889da21e4f41afe6ee71492df5b09b2dd667d4ce74a380fedd50",
    "../layer_marginal.py": "cf0324604e4b43f9255e7c91246cdc13af768ad057877afc56b7e54185225206",
    "../layer_constraints.py": "b70a1bc44ea8edfc2ba4a17e0e0518b83bc692dabbcf9afdb6f839e15042543c",
    "../layer_trial.py": "427d082019576aa681e226258119e72d989a7a1b6948dd2596e35bf3ac417761",
    "../layer_ceiling.py": "7d174a451ec71dfb309b3778a11a3b9fa3463da4f85c01a341cf575c450d40c3",
    "../comparison.json": "b6afed0846513dc91a8d7ea91ccca8fe1f871e2e87f98294bfa1678c86df8df2"
  },
  "focus": "Distinguish the full six-spin and row identities from partial multiplier searches; check exact cancellation, trial norm, affine bounds, and the scale of the total-energy target."
}
```

## Instructions

You are an independent referee. You have not seen how this result was found and
you have no stake in it. Decide whether the PROOF establishes the CLAIM exactly as
stated, using only the CONTEXT supplied and standard results you can name.

Mode: contract -- The CONTEXT includes the project's CONTRACT. Decide whether the CLAIM answers that contract: same problem class, same access model and counted resources, no added promise, oracle, ancilla, memory or subclass, the comparator matched under the same resources, and every standing correction respected. A correct theorem that answers a different question is FAIL with the mismatch named.

Check in particular:
1. Quantifiers, domains, parameter ranges and the order in which parameters are chosen.
2. Normalization and conditioning: the same object is normalized the same way where it
   is used; conditional, joint and averaged statements are not interchanged.
3. Every imported theorem: its hypotheses hold here (name the theorem and source).
4. Soundness, completeness and cost separately: the procedure is correct when it
   succeeds, it starts and succeeds under the stated promises, and every resource
   (queries, time, samples, gates, memory, failure probability) is accounted for.
5. Edge cases and boundary regimes the claim covers.
Where a computation can be checked mechanically, check it (symbolic algebra, a small
numerical instance, or an exact finite case) and say what you ran.

Return ONLY a JSON object of this form:
{
  "id": "<packet id>",
  "verdict": "PASS | FAIL | GAP | UNSURE",
  "first_issue": {
    "location": "file:line",
    "statement": "the inference that fails",
    "why": "...",
    "counterexample_or_check": "..."
  },
  "other_issues": [
    {
      "location": "...",
      "severity": "major | minor",
      "note": "..."
    }
  ],
  "checked": [
    "parts or interfaces actually verified, with any computation run"
  ],
  "not_checked": [
    "parts not verified and why"
  ],
  "confidence": "high | medium | low",
  "input_sha256": {
    "<file>": "<hash copied from the packet header>"
  }
}

Rules: report the FIRST failing step precisely (file, line, the exact inference). A
missing argument is GAP, a false statement is FAIL with a counterexample or reason.
List what you did not check. Do not soften the verdict to be polite, and do not
reject the claim for style.


Focus: Distinguish the full six-spin and row identities from partial multiplier searches; check exact cancellation, trial norm, affine bounds, and the scale of the total-energy target.

## CLAIM: RESULTS.md
`../RESULTS.md`  sha256 de601f17bda9554c

```
 1  # Ground energy of the 3 by 3 Fibonacci bilayer
 2
 3  The periodic 3x3 spin-(3/2,1/2) bilayer at lambda=1 now has a replayed
 4  global SOS bound with both whole-layer/strip and adjacent-strip consistency.
 5
 6      E0/J_ref >= -46362607191197044547183873/1538964435165511680000000
 7                >= -30.125847052.
 8
 9  The matched inquiry 0020 numerical ED value is -29.449753241745466 with
10  lowest-state residual 9.3146534380855954e-9. The total-energy difference
11  is 0.676093809561386. The new certificate raises the preceding bound by
12  0.141028953311644, reducing the previous difference by 17.2592%.
13
14  **1e-6 target.** The computed lower certificate misses the target. For the
15  optimum with arbitrary Hermitian multipliers the certified interval is
16  [-30.125847052, -29.426093194], rounded outwards. The upper endpoint comes
17  from a common physical trial state and is 0.023660047274978 above ED. The
18  interval still contains the energy needed for 1e-6. Attainability for the
19  full relaxation is unresolved.
20
21  ## Tightening the lower bound
22
23  | SOS decomposition | Global lower bound | Difference from ED |
24  |---|---:|---:|
25  | Four-rung plaquette | -48.017601 | 18.567848 |
26  | Full layers with a common plaquette-square weight | -30.986422 | 1.536668 |
27  | Full layers with three Fourier-star weights | -30.946609 | 1.496855 |
28  | Full layers and a translated six-rung strip | -30.599359 | 1.149605 |
29  | Average of rotated strips with axial couplings | -30.352227 | 0.902473 |
30  | Rotated strips, weights refined by component Rayleigh cuts | -30.299681 | 0.849927 |
31  | Full shared-row consistency, eight chirality multipliers in the lower witness | -30.266877 | 0.817123 |
32  | Added whole-layer/strip consistency, exchange and chirality multipliers | -30.161741 | 0.711987 |
33  | Added six disjoint-exchange product multipliers | **-30.125848** | **0.676094** |
34
35  All table bounds round down. The differences use the exact rationals.
36  The current primal requires agreement of the entire shared row (dimension
37  512), the six A spins (4096) and the six B spins (64), in both directions.
38  The constructive dual search uses a scalar subspace of these full matrix
39  equations, with 29 independent operator directions after reduction.
40  The floating trial at the best retained coefficients was -30.125387116203036.
41  Gram repair and rationalization account for about 0.000460 of the gap.
42
43  A separate exact certificate for the 29-dimensional scalar multiplier space
44  gives an upper limit of -29.641093804086830 (rounded upward). Thirty
45  compatible affine energy inequalities give positive rational weights whose
46  29 slopes cancel. Thus all multipliers in this search space leave a
47  difference from ED of at least 0.19134056234136. The argument imposes
48  29 scalar constraints on the trial mixture. It supplies no upper limit
49  below ED for arbitrary Hermitian multipliers.
50
51  The old -29.640123026717138 ceiling was proved for the parallel-strip
52  relaxation before either whole-layer/strip constraint was added. It
53  remains a historical comparison for that level. The full-matrix formulation,
54  the lower-witness construction and the complete-marginal upper witness are
55  given in the [layer-strip proof](journal/layer-proof.md).
56
57  ## Verification and cost
58
59  SU(2) invariance allows the complete component weight spaces M=1/2 in
60  each layer and M=0 on the strip. Translation characters give nine A-layer
61  blocks of dimension 3364, nine B-layer blocks of dimension 14 and three
62  strip blocks of dimensions 11384, 11370 and 11370. The full 3 by 3
63  Hamiltonian has 207 scalar terms after wrapping and collecting multiplicities.
64  Verification rebuilds the entire coefficient map and checks every saved
65  Gaussian-integer triangular factor. Directed dyadic enclosures of sqrt(3)
66  and the exact residual row bounds make each Gram positive after repair.
67  A focused suite of thirteen tests covers the physical Hamiltonian, complete
68  marginal maps, arbitrary complex coherences, pair-product actions and
69  cancellation, charge reductions and the integer Rayleigh contraction.
70
71  The two searches took 134.76 and 213.53 seconds. The first layer-consistent
72  Gram construction and replay took 198.53 and 134.46 seconds. The four-spin
73  refinement took 211.94 and 143.06 seconds. Peak resident memory of the
74  refinement was 11954782208 bytes in construction and 7145701376 bytes in
75  replay. The exact physical trial replay took 7.58 seconds. The scalar ceiling construction and replay took 66.67 and 19.47 seconds. The physical
76  dimension is 8^9. All witnesses were constructed independently of the ED
77  states and energy. Independent specialist review is pending.
78
79  [Machine-readable comparison](comparison.json) · [Model](input/model.json) ·
80  [Retained ED](input/ed_0020.tsv) · [Reproduction](journal/reproduction.md).
```

## CONTEXT: CONTRACT.md
`../CONTRACT.md`  sha256 58b33e66d1d09d24

```
 1  # Fibonacci spin bilayer SOS contract
 2
 3  ## Problem
 4  Compute independently certified ground-energy lower bounds for the identity-periodic Fibonacci spin-(3/2,1/2) plaquette bilayer, with all eight states per rung, no imposed physical charges and the retained coupling lambda=1. The current calculation is for 3x3.
 5
 6  ## Access and resources
 7  Read the exact model from the autoTQFT example. Construct certificates from the Hamiltonian alone. Count construction and replay work and state the actual operator support or sector dimensions. Any symmetry restriction must cover the full physical ground energy.
 8
 9  ## Comparator
10  Use the retained same-instance ED ground energy in units of J_ref after certificate construction. The current target is 1e-6 in absolute total energy. The earlier 1e-4 benchmark is historical.
11
12  ## What the user values
13  Tighter independently replayable SOS bounds for the discovered model and a quantitative comparison to ED.
14
15  ## Standing corrections
16  - 2026-11-14. Prioritize only 3x3 in the current calculation.
17  - 2026-11-14. Enforce equality of the full reduced density matrices on the overlap of adjacent strips and test the 1e-6 total-energy target. Treat a selected list of observables as a restricted dual search, never as the full constraint.
18
19  - 2026-11-14. Keep the existing shared-row constraints and require each entire layer to agree with the strip on the full corresponding six-spin density matrix. Evaluate 1e-6 in total energy on the same 3x3 instance.
20
21  ## Scope limits
22  The bound concerns finite total energy. No topological-phase or excitation-gap claim is requested.
23
24  ## Amendments
25  - 2026-11-14. The initial request also named 3x4. The follow-up selects 3x3 first and defers 3x4.
26  - 2026-11-14. Continue the matched 3x3 calculation by adding adjacent-strip marginal consistency to the existing relaxation. Determine whether it can reach an absolute total-energy difference of 1e-6 from the retained numerical ED reference.
27  - 2026-11-14. Strengthen the shared-row level by enforcing complete A- and B-layer six-spin marginal consistency in both strip orientations.
```

## CONTEXT: row-proof.md
`../journal/row-proof.md`  sha256 11968ffe2c2d5880

```
 1  # Adjacent-row consistency on the periodic three by three bilayer
 2
 3  Write T for a strip of two adjacent rows of three complete rungs. Each row
 4  has dimension 8^3 = 512. After translation averaging, let rho be the
 5  normalized positive strip density. The full consistency condition for
 6  adjacent parallel strips in each lattice direction is
 7
 8      Tr_second(rho) = Tr_first(rho).
 9
10  The coordinates of the shared rungs have the same order on both sides.
11  The trace agrees by normalization. There are 512^2-1 independent real
12  coordinates in the traceless Hermitian matrix before exploiting symmetries.
13  The two whole layers and the eight scalar coefficient redistributions are
14  the ones specified in the previous [strip proof](proof.md). Perpendicular
15  strip intersections and the overlaps between a whole layer and a strip
16  are outside this relaxation.
17
18  ## Lower bound
19
20  Let X be any Hermitian operator on one row. Adding X tensor I minus I
21  tensor X to the strip leaves the sum over strip translations unchanged.
22  Every physical row occurs once on each side, with the same multiplicity.
23  Rotation averaging preserves this cancellation. Together with the two
24  layer remainders this is an exact decomposition of the physical Hamiltonian.
25
26  For a constructive lower witness, choose X in the span of all eight cyclic
27  translation orbits of scalar chiralities on triples of spins in one row.
28  Their rational weights and the eight redistribution weights are retained
29  in the problem manifest. All the added chiralities commute with total spin
30  and longitudinal translations. The original complete magnetic-weight and
31  momentum reductions therefore apply. Checking all 21 shifted Gram blocks
32  as in the strip proof gives the exact global bound in C6. This construction
33  only selects one dual witness. A ceiling on the unrestricted X requires a
34  separate argument.
35
36  ## Upper bound for the full relaxation
37
38  For one triple of positive trace-one densities on the two whole layers and
39  the strip, take the expectation of both layer remainders and nine times
40  the expectation of the strip Hamiltonian. For redistribution vector g
41  this expression is a_i + b_i dot g. When the two row marginals agree,
42  the expectation of X tensor I minus I tensor X vanishes for every X.
43  This affine expression bounds each corresponding sum of component minima
44  from above by the variational principle.
45
46  The certificate uses nine such triples. Five strip densities are mixtures
47  of permutations of an integer-coordinate two-row ket. Average the three
48  simultaneous cyclic translations and their products with the exchange
49  (a,b) -> (t^k b,a), where t translates a row by one rung. This exchange
50  squares to simultaneous translation by k. In the averaged density the two
51  row marginals are invariant under t, and exchanging them, with the extra
52  shift on one row, leaves the strip density invariant. They therefore
53  agree in the common coordinate frame, including all off-diagonal entries.
54
55  The other four strip densities are products between the two spin species.
56  For three of them take the A strip marginal from a translation-averaged
57  nine-spin A state. For one take the A strip from a row-exchange average.
58  For all four take the B marginal of a translation-averaged auxiliary
59  periodic B state on four rows of three spins. Choosing two consecutive
60  rows gives the same single-row density on either end. This placement
61  defines a density on the original six B spins. Its contribution to nine
62  strip terms is 9/12 times the sum over the twelve auxiliary placements.
63  The four-row construction uses twelve B spins to generate a local feasible
64  density for the three-by-three relaxation. The physical Hamiltonian and the
65  ED comparator both have three rows. A spin-rotation average on each factor
66  sets its vector polarization to zero without changing its scalar terms or
67  row equality. Thus the interlayer exchange expectation in these products
68  vanishes. On the complete rungs, the two marginals are tensor products
69  of equal A- and B-layer marginals, with identical reordering.
70
71  The trial strip and layer densities can be translated and rotated to every
72  copy used in the decomposition. If the same oriented support is identified
73  under a half-turn, average also with that half-turn. The strip basis
74  Hamiltonians, including the axial differences, are half-turn invariant, and
75  the reversal transforms both equal row marginals by the same permutation.
76  All the displayed affine expectations are therefore unchanged. Parallel
77  overlaps in both orientations satisfy the equality simultaneously.
78
79  Each Rayleigh quotient is rational in the integral spin basis. Exact
80  elimination gives nine positive rational weights p_i with sum p_i = 1
81  and sum p_i b_i = 0 in all eight coordinates. Their mixture is feasible
82  for all the weight constraints, and has constant energy U = sum p_i a_i.
83  In particular the variational bound applies to every real g and every
84  Hermitian X, including choices outside the dual search space. It gives
85  U = -29.640123026717138406... as an upper bound on the optimum of this
86  SOS relaxation. The plateau of a numerical solver and strong SDP duality
87  are unnecessary for this implication.
88
89  The verifier independently constructs both row Gram matrices in the integral
90  basis, factoring out their common diagonal row-metric congruence. A fixed
91  magnetic weight makes unequal row-charge blocks zero. Every surviving real
92  and imaginary difference is exactly zero, including after tensoring the
93  species. Energy expectations, positivity of the mixture, unit normalization
94  and all eight slope cancellations are recomputed on the saved integer kets.
95  The comparison with the separately retained numerical ED energy then gives
96  a minimum difference of 0.190369784971672406... in total energy.
```

## CONTEXT: proof.md
`../journal/proof.md`  sha256 63644d158ae2ee61

```
  1  # Proof of the finite global SOS lower bound
  2
  3  The input is the identity-periodic 3 by 3 plaquette-coupled spin-(3/2,1/2)
  4  bilayer of the autoTQFT example at unit interlayer coupling. All energies
  5  are divided by the positive unit J_ref. The physical ensemble includes
  6  every rung state and all total spins and momenta. The model bytes, the empty
  7  charge conditions and the translated Cartesian operator coefficients are
  8  checked in the verifier. Exact recomposition includes all ordered clockwise
  9  triangles and all 16 interlayer pairs on each square.
 10
 11  ## Operator identities for the strip certificates
 12
 13  Let T be a 3 by 2 strip of complete rungs, periodic along its length.
 14  Separate the Hamiltonian into five intralayer families in the order
 15  A nearest neighbour, A diagonal, A chirality, B nearest neighbour, B
 16  chirality. Give each family a rational fraction g_j in the strip, retaining
 17  the fraction 1-g_j in its entire nine-spin layer. Put the entire interlayer
 18  interaction in the strip terms. For each scalar product or ordered chirality
 19  that lies in T, divide its assigned coefficient by the number of lattice
 20  translations whose strip contains this same term. The code enumerates all
 21  nine translations, including the copies mapping each strip to itself.
 22  Recomposing the exact coefficient map confirms
 23
 24      H = H_A^rem + H_B^rem + sum_{t in Z3 x Z3} U_t h_T U_t^*.
 25
 26  Chirality acquires the parity of a site reordering. Keeping this sign is
 27  essential on the torus. For the rotation-averaged refinement, add an axial bond operator to the
 28  strip. Its horizontal and vertical coefficients have equal magnitudes and
 29  opposite signs. Use one freely chosen rational coefficient in layer A, one
 30  in layer B and one in the cross-layer axial bonds. Each operator changes
 31  sign under a quarter turn. Averaging the rotated translated strips over
 32  0, 90, 180 and 270 degrees removes these additions exactly and reconstructs
 33  the physical Hamiltonian. Each rotated strip is unitarily equivalent to the
 34  original one. The sum of the strip weights is still nine. The independent
 35  Cartesian term-map control also verifies all 36 copies.
 36
 37  All three component Hamiltonians commute with the
 38  total spin on their support. A lower bound on each component holds in the
 39  full physical Hilbert space after tensoring with the identity. In particular
 40
 41      L = l_A + l_B + 9 l_T
 42
 43  is a global lower bound. Each shifted component has a positive Gram matrix.
 44  The translated sum above gives a joint SOS representation for H-L. The
 45  certificate allows the nine strips and the two layers to attain independent
 46  minima, which need not be compatible with a single physical state.
 47
 48  ## Complete symmetry reduction and the exact Gram
 49
 50  For spin s, let e_b be sqrt(binomial(2s,b)) times the normalized basis vector
 51  of magnetic quantum number s-b. The diagonal metric is D_b=binomial(2s,b).
 52  In these coordinates J^+e_b=(2s-b+1)e_(b-1) and J^-e_b=(b+1)e_(b+1),
 53  with zero beyond an endpoint. J^z is diagonal. Thus the product-basis action
 54  K has Gaussian rational entries and G=DK is Hermitian. The verifier checks
 55  that equality exactly. With the pinned Cartesian conventions the exchange
 56  flip coefficient is 1/2. The chirality contributes the cyclic sum
 57  (i/2)(J_i^+J_j^- - J_i^-J_j^+)J_k^z. Direct Cartesian tensor products of
 58  two- and three-spin inputs independently check the sign and normalisation.
 59
 60  Each irreducible SU(2) multiplet contains M=0 for integer total spin, or
 61  M=1/2 for half-integer total spin. Since these are scalar Hamiltonians, the
 62  minimum on that one weight equals the minimum over the complete component.
 63  The layer weight spaces have dimensions 30276 and 126. The strip has
 64  dimension 34124 at M=0. In every orbit of the translation group the verifier
 65  forms all compatible character sums and checks exact invariance, composition
 66  of translations and total rank. In each entire layer all nine momenta occur.
 67  For the strip all three longitudinal momenta occur. The character zeta_3
 68  is (-1+i sqrt(3))/2. Its real and imaginary parts yield the exact compressed
 69  Gram G and positive diagonal metric W in Q(i,sqrt(3)). The verification
 70  includes every momentum regardless of the momentum of the reference state.
 71
 72  ## Why the integer witness implies an SOS
 73
 74  In a character block, choose a trial shift e and positive dyadic diagonal
 75  congruence C. Write T=C(G-eW)C and W'=CWC. Let B/2^(2b) be an
 76  entrywise dyadic approximation to T and let R/2^b be the saved Gaussian
 77  integer triangular factor. Complex arithmetic in the replay is fixed-width
 78  integer arithmetic with checked operand and accumulation bounds. The real
 79  square root of 3 is enclosed between adjacent dyadics at 80 fractional bits,
 80  by the integer square root of 3 times 2^160. Entrywise outward rounding gives
 81  a rational upper bound delta_0 on the maximum absolute row sum of the
 82  enclosure error. Compute the maximum absolute row sum delta_1 of
 83  (B-RR*)/2^(2b) using |Re|+|Im| as an upper bound on each complex magnitude.
 84
 85  Let mu be the smallest exact diagonal entry of W'. For
 86  l=e-(delta_0+delta_1)/mu, diagonal dominance gives
 87
 88      C(G-lW)C = RR*/2^(2b) + D_res,   D_res >= 0.
 89
 90  Indeed D_res is Hermitian and its diagonal exceeds the sum of the moduli
 91  of the off-diagonal entries in its row. This yields an SOS using a sum of
 92  positive 2-by-2 edge forms and nonnegative single-site diagonal remainders.
 93  Equivalently its Hermitian square root supplies a completion. Thus neither
 94  floating Cholesky nor a Ritz value has acceptance authority. The certificate
 95  uses the smallest repaired l across all required characters. Computational
 96  weight reduction lifts back to every copy of each multiplet by SU(2)
 97  intertwining. This finite-matrix SOS uses nonlocal operators on nine-spin
 98  layers and six-rung strips.
 99
100  ## Earlier certificates
101
102  The plaquette partition uses the same exact translated occurrence counting
103  on four complete rungs. For the layer-square certificates write the interlayer
104  kernel in momentum space as f(q) S(q)^* s(q)/9, summed over the nine
105  momenta and three Cartesian components. With the unnormalized Fourier
106  convention, f(q) equals 1, 1/4 and 1/16 respectively on the origin, axial
107  and diagonal momentum stars. Exact inverse Fourier transformation of these
108  weights reproduces the 81 physical cross-bond coefficients. For any positive
109  a(q)=a(-q), complete the square with
110  sqrt(a(q)) S(q) + f(q) s(q)/(2 sqrt(a(q))). The terms that must be
111  subtracted within the layers have coefficients a(q) and f(q)^2/(4a(q)).
112  Their diagonal self-pair constants are retained. A single plaquette
113  completion makes a(q) proportional to f(q). The second layer certificate
114  chooses an independent weight for each star. Both retain all layer momenta.
115
116  ## Upper certificates for the relaxations
117
118  Let F(g) be the sum of the two layer minima and nine times the strip
119  minimum for a given weight vector g. For each triple of independently
120  chosen component states, its Rayleigh sum is affine in g and dominates
121  F(g) for every real g. The states can be unrelated to one another: the
122  claim concerns the optimum of this relaxation. Six integer-coordinate
123  triples suffice for the five-weight family when their affine slopes have
124  a positive combination equal to zero. The corresponding criterion uses
125  nine triples in the eight-weight family. All Rayleigh quotients, mix
126  weights, normalization and slope cancellations are recomputed over Q.
127  Their weighted constant term upper-bounds the best SOS objective in
128  that entire family. It gives no variational upper bound on the physical
129  ground-state energy. No ED reference or vector enters the construction.
130
131  ## Arithmetic and provenance checks
132
133  The full Cartesian scalar map has 207 exchange and signed chirality terms.
134  For the five-weight strip certificate the action integer denominators for
135  A, B and T are 800000, 40000 and 2400000. In the refined rotation-averaged
136  certificate they are 1600000, 400000 and 4800000. The maximum product
137  basis metric is 19683, 1 and 729, respectively. Multiplying the peak action
138  entry by the largest metric and twice the square of the maximum orbit size
139  bounds every compressed numerator. The bounds for the rotation-averaged
140  certificate are 54637538492088, 66929004 and 12874624056. The five-weight
141  bounds are 27217006797600, 7204464 and 6387264720. The dense residuals are
142  accumulated in signed 128 bits. Independent checks compare with Python
143  arbitrary-precision integers and cover both the fast kernel and adverse
144  inputs. The saved problem binds the exact input and physical conditions,
145  the certificate binds the problem and every factor, and a fresh verifier
146  process reconstructs the exact bound.
```

## PROOF: layer-proof.md
`../journal/layer-proof.md`  sha256 2ac52f436798889d

```
  1  # Compatibility between the whole layers and the strip
  2
  3  The instance and energy units are those of the preceding strip calculation.
  4  The grid has nine complete rungs, with a spin 3/2 in layer A and a spin 1/2
  5  in layer B. The ground-energy scope includes all spin and momentum sectors.
  6
  7  ## Complete primal formulation
  8
  9  Let R_A and R_B be positive trace-one operators on the two nine-spin layers,
 10  and T the density on a two-row strip of six complete rungs. For each placed
 11  strip the following equalities are matrix identities in the physical basis.
 12
 13      Tr_second_row T = Tr_first_row T
 14      Tr_other_three_A R_A = Tr_all_six_B T
 15      Tr_other_three_B R_B = Tr_all_six_A T
 16
 17  The first equation uses the two neighbouring translated strips in the same
 18  lattice frame. The displayed end-row form uses translation reduction. Impose
 19  the layer equalities on every translated or rotated strip, including vertical
 20  strips, and keep all the preceding scalar redistributions. Translation and
 21  quarter-turn averaging give equivalent reduced coordinates because they
 22  preserve the physical operator and permute the constraints. The shared row
 23  has dimension 512. The six-spin A and B matrices have dimensions 4096 and
 24  64. Their two equality maps therefore have 16777215 and 4095 traceless
 25  Hermitian real coordinates per representative before symmetry reduction.
 26  The numerical check of the three maps includes coherences in the chosen
 27  basis. A separate exact transfer check sums all 36 placements.
 28
 29  ## Lower certificates
 30
 31  For Hermitian Y on six A spins, add Y on the A factor of T and subtract
 32
 33      (1/4) sum_{t,r} U_{t,r} Y U_{t,r}^*
 34
 35  from the nine-spin A component of the physical decomposition. Here t runs
 36  over nine translations, and r runs over four quarter-turns. The same
 37  identity holds independently on B. The factor 1/4 gives total strip weight
 38  nine. The original row multiplier contributes X on the first row minus X
 39  on the second. Both layer transfers cancel on the physical Hamiltonian
 40  for every multiplier, irrespective of any symmetry of Y itself.
 41
 42  The constructed witnesses use longitudinally translation-invariant, SU(2)
 43  scalar multipliers. The first trial adds 16 cyclic and half-turn orbits
 44  of same-layer exchanges and chiralities to the 16 pre-existing coefficients.
 45  The refined trial also includes six products of two disjoint exchanges
 46  on a plaquette. The two pair factors commute. These terms probe both
 47  intralayer correlations and vanish identically in the global transfer sum.
 48  The latest coefficient list has 38 entries and exact coefficient elimination
 49  gives 29 independent directions in the three component operator maps.
 50
 51  Each cluster minimum lifts from the full central magnetic-weight space by
 52  SU(2) invariance. All nine momentum blocks of each whole layer and all three
 53  longitudinal blocks of the strip are retained. The dyadic Gram construction
 54  and integer residual argument are those of the earlier strip proof. A
 55  disjoint-pair action is the product of the two integral exchange actions
 56  with denominator 16 before applying the rational coupling. Independent
 57  Cartesian tensor-product checks cover the mixed normalization. The exact
 58  certificate gives the physical lower bound
 59
 60      L = -46362607191197044547183873/1538964435165511680000000.
 61
 62  The energy interval and the target comparison are stated in RESULTS.md.
 63
 64  ## Ceiling for the retained scalar subspace
 65
 66  Choose any three trace-one positive trial densities on the two complete layers
 67  and the strip. For given scalar dual coefficients, the exact sum of their
 68  component Rayleigh energies dominates the sum of component minima. It is
 69  affine in the independent dual coordinates. Exact elimination over rational
 70  operator coefficients reduces 38 input coefficients to 29 independent
 71  directions on all three components at once, including all row and layer
 72  multipliers used in this run. The verifier rebuilds that map. The physical
 73  base is the zero-coordinate decomposition.
 74
 75  Thirty triples of normalized Gaussian-integer layer and strip kets supply
 76  thirty affine forms. Exact Gaussian elimination gives nonnegative weights
 77  of total mass one (all are strictly positive in this artifact). The weighted
 78  slope is exactly zero in each of the 29 independent directions. The constant
 79  sum upper-bounds the optimum over the entire scalar space. Its value is
 80  -29.641093804086830066... and its difference from the numerical ED value
 81  is 0.191340562341364066... . The mixed trial densities need only match
 82  the scalar observables that pair with these 29 directions.
 83
 84  ## Full-consistency upper witness
 85
 86  Choose a physical vector represented as a finite sum of tensor products
 87  of nine-spin A and B kets. The construction uses isolated-layer eigenspaces
 88  and their single-spin excitations. It optimizes the physical Rayleigh
 89  quotient in their singlet span before rationalizing. The verifier uses the
 90  retained Gaussian integers for the ket components and the coupling matrix.
 91  It evaluates the norm, the two intralayer energies and all physical cross
 92  bonds with integer dot products. After rounding, no spin label or numerical
 93  orthonormality of these kets is required for the bound.
 94
 95  The normalized parent defines all the requested densities by partial trace.
 96  Twirl over translations and quarter-turns for the reduced formulation.
 97  Partial traces commute over disjoint factors, so all three matrix equalities
 98  hold entrywise. The parent's exact physical energy upper-bounds the complete
 99  relaxation optimum and the physical ground energy. It equals
100
101      U = -960484857969938601877166249687366619917106028277441
102          /32640583703120504850589645012967209154265109543440.
103
104  It lies 0.023660047274978 above the numerical ED energy. Thus this feasible
105  witness and the SOS lower witness leave the 1e-6 question open for arbitrary
106  Hermitian layer and row multipliers. The earlier C7 example only satisfied
107  parallel-strip equalities and cannot supply a ceiling on this stronger level.
```

## PROOF: layer_marginal.py
`../layer_marginal.py`  sha256 cf0324604e4b43f9

```
 1  """Exact cancellation of the layer-strip marginal multipliers in the 3 by 3 SOS."""
 2  from collections import Counter
 3  from fractions import Fraction as F
 4  from functools import lru_cache
 5  from itertools import combinations, product
 6
 7  from bilayer import clean, moved, transform
 8  from overlap import shape as shared_row_shape
 9
10
11  def move_pairs(term,shift,angle):
12      i,j,k,l=map(lambda v:transform(v,shift,angle),term)
13      a=tuple(sorted((i,j)));b=tuple(sorted((k,l)))
14      return tuple(x for pair in sorted((a,b)) for x in pair)
15
16
17   @ lru_cache
18  def pair_orbits():
19      # Two disjoint exchanges on a physical square, including diagonal factors.
20      result=[]
21      for layer in (0,1):
22          sites=[2*i+layer for i in (0,1,3,4)]
23          for p in ((0,1,2,3),(0,2,1,3),(0,3,1,2)):
24              t=tuple(sites[j] for j in p)
25              local=Counter()
26              for dx in range(3):
27                  local[move_pairs(t,(dx,0),0)]+=1
28                  local[move_pairs(t,(dx,1),2)]+=1
29              local={k:F(v,min(local.values())) for k,v in local.items()}
30              whole=Counter()
31              for dx,dy,rot in product(range(3),range(3),range(4)):
32                  for k,c in local.items():
33                      j=move_pairs(k,(dx,dy),rot)
34                      whole[tuple(i//2 for i in j)]-=c/4
35              result.append((layer,tuple(sorted(local.items())),tuple(sorted(whole.items()))))
36      return tuple(result)
37
38
39   @ lru_cache
40  def multiplier_orbits():
41      """Same-layer cyclic and half-turn orbits of exchanges, chiralities and pair products."""
42      result=[]
43      for layer in (0,1):
44          support=range(layer,12,2)
45          seen=set()
46          for order in (2,3):
47              for sites in combinations(support,order):
48                  coeff=Counter()
49                  for dx in range(3):
50                      for x in (moved({sites:F(1)},(dx,0)),moved({sites:F(1)},(dx,1),2)):
51                          coeff.update(x)
52                  terms=clean(coeff)
53                  if not terms: continue
54                  first=terms[min(terms)]
55                  orbit=tuple(sorted((k,v/first) for k,v in terms.items()))
56                  if orbit in seen: continue
57                  seen.add(orbit)
58                  averaged=Counter()
59                  for dx,dy,rot in product(range(3),range(3),range(4)):
60                      for k,c in moved(dict(orbit),(dx,dy),rot).items():
61                          averaged[tuple(j//2 for j in k)]-=c/4
62                  result.append((layer,orbit,tuple(sorted(clean(averaged).items()))))
63      return tuple(result)+pair_orbits()
64
65
66  def shape(weights):
67      """h_T += Y_L and H_L -= (1/4) sum_{t,r} U_{t,r} Y_L U*_{t,r}."""
68      forms=multiplier_orbits()
69      if len(weights)==16+len(forms)-len(pair_orbits()):
70          forms=forms[:-len(pair_orbits())]
71      if len(weights)!=16+len(forms) or any(not isinstance(v,F) for v in weights):
72          raise ValueError('incomplete layer-strip multiplier specification')
73      parts,offset=shared_row_shape(weights[:16])
74      terms=[Counter(t) for _,t,_ in parts]
75      for (l,strip,whole),q in zip(forms,weights[16:]):
76          if not q: continue
77          for k,c in strip: terms[2][k]+=q*c
78          for k,c in whole: terms[l][k]+=q*c
79      return [(dims,clean(h),n) for (dims,_,n),h in zip(parts,terms)],offset
```

## PROOF: layer_constraints.py
`../layer_constraints.py`  sha256 b70a1bc44ea8edfc

```
 1  """All overlap equalities as matrix maps on positive whole-layer and strip densities.
 2
 3  Small examples can use explicit matrices. The actual 3x3 certificates use
 4  the adjoints or compatible partial traces from a shared parent.
 5  """
 6  from math import prod
 7  import numpy as np
 8
 9
10  def reduce_density(rho,dims,keep):
11      """Partial trace onto the ordered physical sites in keep."""
12      n=len(dims)
13      if len(set(keep))!=len(keep) or any(k<0 or k>=n for k in keep):
14          raise ValueError('invalid partial trace coordinates')
15      if rho.shape!=(prod(dims),prod(dims)): raise ValueError('invalid density shape')
16      rest=[j for j in range(n) if j not in keep]
17      axes=list(keep)+rest
18      kept=prod(dims[i] for i in keep);traced=prod(dims[i] for i in rest)
19      arr=rho.reshape(tuple(dims)*2).transpose(axes+[j+n for j in axes])
20      return np.trace(arr.reshape(kept,traced,kept,traced),axis1=1,axis2=3)
21
22
23  def marginal_differences(layer_a,layer_b,strip,dimensions,strip_sites,row_length):
24      """Return all three matrix differences for one oriented strip in its local coordinates.
25
26      layers are translation/quarter-turn averaged, strip_sites is in row order.
27      Call for each translated/rotated placement when densities are unaveraged.
28      In translation-reduced coordinates the two parallel-strip marginals are
29      the two end rows of the same strip.
30      """
31      da,db=dimensions
32      if len(strip_sites)!=2*row_length or len(set(strip_sites))!=len(strip_sites):
33          raise ValueError('one strip consists of two disjoint rows')
34      def full_sites(rho,d):
35          if d<2: raise ValueError('local dimension must be at least two')
36          n=0;dim=1
37          while dim<rho.shape[0]:
38              dim*=d;n+=1
39          if dim!=rho.shape[0]:raise ValueError('invalid full layer dimension')
40          return (d,)*n
41      dims=(da,db)*len(strip_sites)
42      end=2*row_length
43      aa=reduce_density(layer_a,full_sites(layer_a,da),strip_sites)
44      bb=reduce_density(layer_b,full_sites(layer_b,db),strip_sites)
45      return (reduce_density(strip,dims,range(end))-reduce_density(strip,dims,range(end,2*end)),
46              aa-reduce_density(strip,dims,range(0,len(dims),2)),
47              bb-reduce_density(strip,dims,range(1,len(dims),2)))
```

## PROOF: layer_trial.py
`../layer_trial.py`  sha256 427d082019576aa6

```
  1  """Replay a Gaussian-integer bipartite parent for the full local compatibility problem."""
  2  import argparse
  3  from fractions import Fraction as F
  4  from itertools import product
  5  import json
  6  from pathlib import Path
  7  import time
  8
  9  import numpy as np
 10  from bilayer import MODEL_SHA,ROOT,cluster,matrix,physical
 11  from certificate import sha,save
 12
 13
 14  def exact_pair_matrix(x,y,m):
 15      """x* diag(m) y, avoiding any overflowing sum in native products."""
 16      x=x.astype(np.int64);y=y.astype(np.int64)
 17      if len(x)!=len(y) or len(x)!=len(m): raise ValueError('wrong contraction shape')
 18      n=x.shape[1];k=y.shape[1]
 19      re=np.zeros((n,k),object);im=np.zeros_like(re)
 20      # Bin rows by a rigorous bound derived from their actual amplitudes. This
 21      # avoids conflating the largest metric with a peak in a different row.
 22      xmax=np.max(np.abs(x),axis=(1,2))
 23      ymax=np.max(np.abs(y),axis=(1,2))
 24      costs=[2*int(a)*int(b)*abs(int(t)) for a,b,t in zip(xmax,ymax,m)]
 25      groups={}
 26      for i,cost in enumerate(costs):
 27          if cost: groups.setdefault(cost.bit_length(),[]).append(i)
 28      for bits,idx in groups.items():
 29          width=max(1,(2**62-1)//(1<<bits))
 30          for start in range(0,len(idx),width):
 31              ix=idx[start:start+width]
 32              xx=x[ix]
 33              if bits>=62 or max(int(ymax[j])*abs(int(m[j])) for j in ix)>=2**62:
 34                  xx=xx.astype(object)
 35                  yy=y[ix].astype(object)*m[ix,None,None]
 36              else:
 37                  yy=y[ix]*m[ix,None,None]
 38              r,s=xx[:,:,0].T,xx[:,:,1].T
 39              u,v=yy[:,:,0],yy[:,:,1]
 40              re+=(r @ u+s @ v).astype(object);im+=(r @ v-s @ u).astype(object)
 41      return re,im
 42
 43
 44  def opdata(d,local,occ):
 45      """Integral actions, S_z doubled and H multiplied by its exact scale."""
 46      ng=sum(v['co'].shape[1] for v in occ)
 47      shape=(ng,ng)
 48      def new(): return (np.zeros(shape,object),np.zeros(shape,object))
 49      gram,energy=new(),new()
 50      sz=[new() for _ in range(9)];plus=[new() for _ in range(9)]
 51      groups={}
 52      pos=0
 53      for block in occ:
 54          t=block['twice_m'];n=block['co'].shape[1]
 55          groups.setdefault(t,[]).append((np.arange(pos,pos+n),block['co']));pos+=n
 56      basis={}
 57      for t,items in groups.items():
 58          ids=np.concatenate([v[0] for v in items]);q=np.concatenate([v[1] for v in items],axis=1)
 59          act=matrix((d,)*9,local,t);q=q.astype(np.int64)
 60          dg=np.array(np.unravel_index(act.states,(d,)*9)).T
 61          basis[t]=(ids,q,act,dg)
 62          span=int(max(np.asarray((abs(act.kr)+abs(act.ki)).sum(axis=1)).ravel()))
 63          if span*int(abs(q).max())>=2**62: raise ValueError('Hamiltonian action overflow')
 64          hx=act.kr @ q[:,:,0]-act.ki @ q[:,:,1];hy=act.ki @ q[:,:,0]+act.kr @ q[:,:,1]
 65          for out,val in ((gram,exact_pair_matrix(q,q,act.norm)),(energy,exact_pair_matrix(q,np.stack((hx,hy),axis=-1),act.norm))):
 66              for o,v in zip(out,val):o[np.ix_(ids,ids)]=v
 67          for j in range(9):
 68              z=(d-1-2*dg[:,j]);val=exact_pair_matrix(q,q,act.norm*z)
 69              for o,v in zip(sz[j],val):o[np.ix_(ids,ids)]=v
 70      for t,(ids,q,act,dg) in basis.items():
 71          if t+2 not in basis:continue
 72          higher,p,up,_=basis[t+2]
 73          for j in range(9):
 74              support=dg[:,j]>0
 75              dest=act.states[support]-d**(8-j)
 76              k=np.searchsorted(up.states,dest)
 77              if not np.array_equal(up.states[k],dest):raise ValueError('wrong raising destinations')
 78              val=exact_pair_matrix(p[k],q[support],up.norm[k]*(d-dg[support,j]))
 79              for o,v in zip(plus[j],val):o[np.ix_(higher,ids)]=v
 80      return gram,energy,sz,plus,act.scale
 81
 82
 83  def expectation(left,right,c):
 84      # Tr(C* L C R^T), all operands are exact Python integer arrays.
 85      yr=left[0] @ c[0]-left[1] @ c[1];yi=left[0] @ c[1]+left[1] @ c[0]
 86      re=yr @ right[0].T-yi @ right[1].T
 87      im=yr @ right[1].T+yi @ right[0].T
 88      return int(np.sum(c[0]*re+c[1]*im))
 89
 90
 91  def verify(folder):
 92      now=time.monotonic()
 93      manifest=json.loads((folder/'parent.json').read_bytes())
 94      if manifest['schema']!='integral-bipartite-parent-v1' or manifest['model']!=MODEL_SHA or manifest['conditions']!=sha(ROOT/'input/physical_conditions.json'):
 95          raise ValueError('model or energy scope mismatch')
 96      sides=[]
 97      for l,d in enumerate((4,2)):
 98          items=[]
 99          for entry in manifest['layers'][l]:
100              f=folder/entry['file']
101              if f.parent!=folder or sha(f)!=entry['sha256']: raise ValueError('invalid ket binding')
102              with np.load(f,allow_pickle=False) as ds:
103                  q=ds['co'];t=int(ds['twice_m'])
104              act=matrix((d,)*9,{},t)
105              if q.dtype!=np.int32 or q.ndim!=3 or q.shape[0]!=len(act.states) or q.shape[-1]!=2 or not q.shape[1]:
106                  raise ValueError('invalid integer layer ket')
107              items.append(dict(co=q,twice_m=t))
108          dims,h,_=cluster(range(l,18,2),{k:v for k,v in physical().items() if all(i%2==l for i in k)},False)
109          sides.append(opdata(d,h,items))
110      fa=folder/'coefficients.npz'
111      if sha(fa)!=manifest['coefficients']:raise ValueError('invalid bipartite coefficient binding')
112      with np.load(fa,allow_pickle=False) as source:q=source['co']
113      ga,ha,za,pa,da=sides[0];gb,hb,zb,pb,db=sides[1]
114      if q.dtype!=np.int32 or q.shape!=(len(ga[0]),len(gb[0]),2):raise ValueError('wrong bipartite coordinates')
115      c=q[:,:,0].astype(object),q[:,:,1].astype(object)
116      norm=expectation(ga,gb,c)
117      if norm<=0:raise ValueError('zero or invalid parent norm')
118      value=F(expectation(ha,gb,c),da)+F(expectation(ga,hb,c),db)
119      # S_+^A S_-^B and its adjoint contribute identical real parts.
120      def accumulate(left,right):
121          yr=left[0] @ c[0]-left[1] @ c[1];yi=left[0] @ c[1]+left[1] @ c[0]
122          # Contract C* L C once; the final sum contains the real part of R elementwise.
123          re=c[0].T @ yr+c[1].T @ yi;im=c[0].T @ yi-c[1].T @ yr
124          return int(np.sum(re*right[0]-im*right[1]))
125      cross={}
126      for k,coef in physical().items():
127          if len(k)!=2 or k[0]%2==k[1]%2:continue
128          a,b=sorted(k,key=lambda j:j%2);i,j=a//2,b//2
129          cross[i,j]=coef
130      for i in range(9):
131          # All coupling coefficients are exact and may be accumulated on the smaller B side.
132          from math import lcm
133          den=lcm(*(x.denominator for (a,b),x in cross.items() if a==i))
134          zz=tuple(sum(int(den*coef)*zb[j][k] for (a,j),coef in cross.items() if a==i) for k in (0,1))
135          low=tuple(sum(int(den*coef)*pb[j][k].T*(1 if k==0 else -1)
136                        for (a,j),coef in cross.items() if a==i) for k in (0,1))
137          value+=F(accumulate(za[i],zz),4*den)+F(accumulate(pa[i],low),den)
138      upper=value/norm
139      receipt=dict(status='CERTIFIED_PHYSICAL_TRIAL',model_sha256=MODEL_SHA,parent_manifest_sha256=sha(folder/'parent.json'),
140                   scope='global-ground-energy',value=str(upper),decimal=float(upper),
141                   local_marginal_feasibility='partial traces of the same normalized physical parent',
142                   gram_norm=str(norm))
143      file=folder/'receipt.json'
144      if file.exists() and json.loads(file.read_bytes())!=receipt:raise ValueError('physical trial replay differs')
145      if not file.exists():save(file,receipt)
146      print('EXACT PARENT',float(upper),'seconds',time.monotonic()-now,flush=True)
147      return upper
148
149
150  if __name__=='__main__':
151      p=argparse.ArgumentParser();p.add_argument('folder',type=Path)
152      verify(p.parse_args().folder)
```

## PROOF: layer_ceiling.py
`../layer_ceiling.py`  sha256 7d174a451ec71dfb

```
  1  """Upper certificate for the specified scalar-multiplier subspace, including quartics."""
  2  import argparse
  3  from fractions import Fraction as F
  4  import json
  5  from pathlib import Path
  6  import time
  7  import numpy as np
  8  from scipy.optimize import linprog
  9  from scipy.sparse.linalg import eigsh
 10
 11  from bilayer import MODEL_SHA,matrix
 12  from certificate import sha,save
 13  from ceiling import combine,integer_state,rq
 14  from layer_marginal import shape,multiplier_orbits
 15
 16
 17  def affine_actions():
 18      n=16+len(multiplier_orbits());zero=[F(0)]*n
 19      base,_=shape(zero);pivots={};indices=[];acts=[]
 20      for j in range(n):
 21          w=zero.copy();w[j]=F(1);basis,_=shape(w)
 22          col={(i,k):v for i,((_,s,_),(_,z,_)) in enumerate(zip(basis,base))
 23               for k in set(s)|set(z) if (v:=s.get(k,0)-z.get(k,0))}
 24          reduced=dict(col)
 25          for p in sorted(pivots):
 26              if p in reduced:
 27                  v=reduced[p]
 28                  for i,b in pivots[p].items():
 29                      reduced[i]=reduced.get(i,0)-v*b
 30                      if not reduced[i]:del reduced[i]
 31          if not reduced:continue
 32          pivot=min(reduced);pivots[pivot]={i:b/reduced[pivot] for i,b in reduced.items()}
 33          indices.append(j);terms=[{k:v for (ii,k),v in col.items() if ii==i} for i in range(3)]
 34          acts.append([matrix(d,t) if t else None for (d,_,_),t in zip(base,terms)])
 35      return indices,[[matrix(d,t) for d,t,_ in base],*acts]
 36
 37
 38  def line(acts,st):
 39      return [sum(mult*rq(a,s) for a,s,mult in zip(row,st,(1,1,9)) if a is not None) for row in acts]
 40
 41
 42  def build(folder,weights):
 43      folder.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 44      indices,acts=affine_actions();n=len(indices)
 45      # Work in independent coordinates shifted at the given 38-weight certificate.
 46      raw=list(map(F,weights.read_text().strip().split(',')));parts,_=shape(raw)
 47      centers=[matrix(d,h).numeric() for d,h,_ in parts]
 48      ops=[[row[j].numeric() if row[j] else None for row in acts[1:]] for j in range(3)]
 49      norms=np.array([1/max(1,sum(mult*np.max(np.asarray(abs(qs[k]).sum(axis=1))) for mult,qs in zip((1,1,9),ops) if qs[k] is not None)) for k in range(n)])
 50      rng=np.random.default_rng(675);initial=[rng.normal(size=h.shape[0])+1j*rng.normal(size=h.shape[0]) for h in centers]
 51      x=np.zeros(n);rows=[];trials=[];best=-np.inf;anchor=x.copy()
 52      for it in range(230):
 53          en=0;g=np.zeros(n);st=[]
 54          for H,D,v0,act,mult in zip(centers,ops,initial,acts[0],(1,1,9)):
 55              q=H.copy()
 56              for u,dd in zip(x*norms,D):
 57                  if dd is not None and u:q+=u*dd
 58              _,u=eigsh(q,k=1,which='SA',v0=v0,tol=8e-9);c=integer_state(act,u[:,0]);st.append(c)
 59              v=(c[:,0]+1j*c[:,1])*np.sqrt(act.norm);v/=np.linalg.norm(v)
 60              en+=mult*np.vdot(v,q @ v).real
 61              g+=mult*norms*np.array([0. if dd is None else np.vdot(v,dd @ v).real for dd in D])
 62          trials.append(st);rows.append(np.r_[en-g @ x,g])
 63          if en>best:best=en;anchor=x.copy()
 64          a=np.array(rows);A=a[:,1:];b=a[:,0]
 65          dual=linprog(b,A_eq=np.vstack((np.ones(len(rows)),A.T)),b_eq=np.r_[1.,np.zeros(n)],method='highs')
 66          if it%5==0:print('trial',it,'best',best,'upper',dual.fun if dual.success else None,flush=True)
 67          if dual.success and (dual.fun-best<.49 or it==229):
 68              ids=np.flatnonzero(dual.x>1e-11)
 69              if len(ids)==n+1:
 70                  exact=[line(acts,trials[j]) for j in ids]
 71                  try: w,upper=combine(exact)
 72                  except ValueError:pass
 73                  else:
 74                      rec=[]
 75                      for i,weight in zip(ids,w):
 76                          p=folder/f'trial-{i:03}.npz';np.savez_compressed(p,**dict(zip(('A','B','T'),trials[i])))
 77                          rec.append(dict(file=p.name,sha256=sha(p),weight=str(weight)))
 78                      save(folder/'ceiling.json',dict(schema='layer-scalar-slope-certificate-v1',model=MODEL_SHA,
 79                           coordinates=indices,cuts=rec,value=str(upper),decimal=float(upper),seconds=time.monotonic()-start))
 80                      print('EXACT SCALAR CEILING',float(upper),flush=True);return
 81          if dual.success:
 82              if it%3==0:
 83                  x=-dual.eqlin.marginals[1:]
 84              else:
 85                  local=linprog(np.r_[np.zeros(n),-1],A_ub=np.c_[-A,np.ones(len(rows))],
 86                      b_ub=b+A @ anchor,bounds=[(-2,2)]*n+[(None,None)],method='highs')
 87                  x=anchor+local.x[:-1]
 88          else:
 89              sep=linprog(np.r_[np.zeros(n),-1],A_ub=np.c_[-A,np.ones(len(rows))],b_ub=np.zeros(len(rows)),
 90                          bounds=[(-1,1)]*n+[(None,None)],method='highs')
 91              if sep.success and sep.x[-1]>1e-10 and it>=n//2:
 92                  x=anchor+(6 if it%4 else 25)*sep.x[:-1]
 93              else:
 94                  lp=linprog(np.r_[np.zeros(n),-1],A_ub=np.c_[-A,np.ones(len(rows))],
 95                        b_ub=b+A @ anchor,bounds=[(-1,1)]*n+[(None,None)],method='highs')
 96                  x=anchor+lp.x[:-1]
 97      raise RuntimeError('no balanced upper certificate within the trial budget')
 98
 99
100  def verify(folder):
101      start=time.monotonic();rec=json.loads((folder/'ceiling.json').read_bytes())
102      ix,acts=affine_actions()
103      if rec['model']!=MODEL_SHA or rec['schema']!='layer-scalar-slope-certificate-v1' or rec['coordinates']!=ix or len(rec['cuts'])!=len(ix)+1:raise ValueError('wrong scalar scope')
104      rows=[];weights=[]
105      for cut in rec['cuts']:
106          f=folder/cut['file']
107          if f.parent!=folder or sha(f)!=cut['sha256']:raise ValueError('cut binding mismatch')
108          with np.load(f,allow_pickle=False) as src: st=[src[k] for k in ('A','B','T')]
109          if any(c.dtype!=np.int32 or c.shape!=(len(a.states),2) for c,a in zip(st,acts[0])):raise ValueError('invalid trial')
110          rows.append(line(acts,st));weights.append(F(cut['weight']))
111      w,ub=combine(rows)
112      if w!=weights or F(rec['value'])!=ub:raise ValueError('unbalanced scalar slopes')
113      receipt=dict(status='CERTIFIED_SCALAR_FAMILY_CEILING',model=MODEL_SHA,manifest=sha(folder/'ceiling.json'),
114                   count=len(ix),value=str(ub),decimal=float(ub))
115      dest=folder/'receipt.json'
116      if dest.exists() and json.loads(dest.read_bytes())!=receipt:raise ValueError('receipt mismatch')
117      if not dest.exists():save(dest,receipt)
118      print('REPLAYED SCALAR CEILING',float(ub),'seconds',time.monotonic()-start,flush=True)
119
120  if __name__=='__main__':
121      p=argparse.ArgumentParser();p.add_argument('action',choices=('build','verify'));p.add_argument('folder',type=Path);p.add_argument('--weights',type=Path)
122      a=p.parse_args()
123      if a.action=='build': build(a.folder,a.weights)
124      else: verify(a.folder)
```

## PROOF: comparison.json
`../comparison.json`  sha256 b6afed0846513dc9

```
  1  {
  2    "ED": "-29.449753241745466",
  3    "ED_ground_residual": "9.3146534380855954e-09",
  4    "ceilings": [
  5      {
  6        "SHA256": "fc4fe078f63023fef9e997b70b582f2d9278abf7f7f1b44841cf4efe2e4693c2",
  7        "artifact": "strip-ceiling",
  8        "decimal": "-30.5553095385395587362481228258904768370904608223",
  9        "residual_gap_to_ED": "1.10555629679409273624812282589047683709046082231"
 10      },
 11      {
 12        "SHA256": "93cf4688663895d9f3a36c61b1a1b8868ba7c9740ae35b26696799bf43cc8aa6",
 13        "artifact": "weight-refinement",
 14        "decimal": "-30.2771122230822371857606028952203994561285053727",
 15        "residual_gap_to_ED": "0.827358981336771185760602895220399456128505372652"
 16      },
 17      {
 18        "SHA256": "091ee2cfcdfb8adc7bb1b9d8af272ec8984da92371b19b9c866d59a8ef8b35f3",
 19        "artifact": "adjacent-row-consistency",
 20        "decimal": "-29.6401230267171384060410131779446863517081922767",
 21        "receipt_sha256": "6f15e254823b431aa90db7c9b0ce1cb462e4ff1f9588610022db5fefb00af3f6",
 22        "residual_gap_to_ED": "0.190369784971672406041013177944686351708192276708"
 23      },
 24      {
 25        "artifact": "layer-strip-restricted-scalar-multipliers",
 26        "decimal": "-29.6410938040868300662379600611364569917970113977",
 27        "receipt_sha256": "08d38ee29d6afae3a1ef71bc9d1af4bd53fb7e0bd455a076eb662e052d25a07e",
 28        "residual_gap_to_ED": "0.191340562341364066237960061136456991797011397742",
 29        "scope": "29 independent scalar directions"
 30      }
 31    ],
 32    "certificates": [
 33      {
 34        "ED_difference": "18.5678476901260443934380294958828017115592956543",
 35        "bound": "-48.0176009318715103934380294958828017115592956543",
 36        "exact_bound": "-8447345690000067019323/175921860444160000000",
 37        "level": "plaquette",
 38        "receipt_sha256": "96073bbc856013dc2b7c9428ba2693ec640cc45991b650e01744392833696113"
 39      },
 40      {
 41        "ED_difference": "1.53666840191836054409925322580222565244866454346",
 42        "bound": "-30.9864216436638265440992532258022256524486645435",
 43        "exact_bound": "-2682393799648583635357999/86566749478060032000000",
 44        "level": "layer-squares",
 45        "receipt_sha256": "b801d1f18af6e8af96739b7750de8a2d116f3f5b4314333069f8000336f97d3a"
 46      },
 47      {
 48        "ED_difference": "1.49685526943864758061501347432129322653563089184",
 49        "bound": "-30.9466085111841135806150134743212932265356308918",
 50        "exact_bound": "-872050927108779843451640516057/28179208290098101616640000000",
 51        "level": "mode-squares",
 52        "receipt_sha256": "15b9ccf0ae2113034474e1ec35d799ed5ef552126f48b49ede70eca1bb81e7eb"
 53      },
 54      {
 55        "ED_difference": "1.14960529985925411372791581852275548090301187204",
 56        "bound": "-30.5993585416047201137279158185227554809030118720",
 57        "exact_bound": "-282547947206446099933798589/9233786610993070080000000",
 58        "level": "strip-layers",
 59        "receipt_sha256": "d9fa594e910e0b0633a128f239f8026ff1e57da94d3b3a54b4f6692bf80f861f"
 60      },
 61      {
 62        "ED_difference": "0.902472908836909397915643921333288531683251751527",
 63        "bound": "-30.3522261505823753979156439213332885316832517515",
 64        "exact_bound": "-840797938329243807908411479/27701359832979210240000000",
 65        "level": "rotation-strips",
 66        "receipt_sha256": "04f8ef72256a7886694c59a7737a60541a80d311b7efbfedc2054e2040be0fbf"
 67      },
 68      {
 69        "ED_difference": "0.849927357608141906835379385886670089122535360784",
 70        "bound": "-30.2996805993536079068353793858866700891225353608",
 71        "exact_bound": "-279780785035677825582101189/9233786610993070080000000",
 72        "level": "refined-strips",
 73        "receipt_sha256": "5c26b5a0948548cf782c0b4d6dc00cc97a118f618e7c8d9229acb811b714f8c7"
 74      },
 75      {
 76        "ED_difference": "0.817122762873029358313786732798059084757640885912",
 77        "bound": "-30.2668760046184953583137867327980590847576408859",
 78        "exact_bound": "-838433623224101068719604697/27701359832979210240000000",
 79        "level": "adjacent-row-consistency",
 80        "receipt_sha256": "40fe6cbbc82d38b662e6809adb0facc3b4d1190da4e91a632aa14ea636f6f498"
 81      },
 82      {
 83        "ED_difference": "0.711987120776816067358729191914782049096993954754",
 84        "bound": "-30.1617403625222820673587291919147820490969939548",
 85        "exact_bound": "-16710424459422450953698163/554027196659584204800000",
 86        "level": "layer-strip-bilinear-chiral",
 87        "receipt_sha256": "655733c72662753f53788e3e10932a0a39065b33bab61292bfe98527ab835684"
 88      },
 89      {
 90        "ED_difference": "0.676093809561385668926988416574480715554819076531",
 91        "bound": "-30.1258470513068516689269884165744807155548190765",
 92        "exact_bound": "-46362607191197044547183873/1538964435165511680000000",
 93        "level": "layer-strip-quartic",
 94        "receipt_sha256": "c6bd2affe079886d7a102af9c34e92ddfb2c8f236d8731563f2b6ec12b807688"
 95      }
 96    ],
 97    "complete_layer_marginal_dimensions": [
 98      4096,
 99      64
100    ],
101    "complete_shared_row_dimension": 512,
102    "delta_from_previous_bound": "0.141028953311643689386798316223578369202821809381",
103    "difference": "0.676093809561385668926988416574480715554819076531",
104    "energy_kind": "total",
105    "energy_unit": "J_ref",
106    "full_relaxation_optimum": "unresolved",
107    "full_relaxation_upper_bound": "-29.4260931944704878341350908536557272873930914184",
108    "gain_over_plaquette": "17.8917538805646587245110410793083209960044765778",
109    "lambda_value": 1,
110    "model_sha256": "7830f41caddc81d02c7a04516e739e525ec387e6b9a02e334f63984de943ed97",
111    "physical_parent_minus_ED": "0.0236600472749781658649091463442727126069085816379",
112    "physical_parent_receipt_sha256": "1305c581af4f669d27d19d2141acb3c7fac405d14be889be36558e8c2aa5a7a4",
113    "relative_percent": "2.29575373352538850700594922477789920476446501593",
114    "scalar_subspace_ceiling": "-29.6410938040868300662379600611364569917970113977",
115    "scalar_subspace_minimum_ED_difference": "0.191340562341364066237960061136456991797011397742",
116    "scope": "global-ground-energy",
117    "shape": [
118      3,
119      3
120    ],
121    "target_excluded_for_this_relaxation": null,
122    "target_met": false,
123    "total_error_goal": "0.000001"
124  }
```
