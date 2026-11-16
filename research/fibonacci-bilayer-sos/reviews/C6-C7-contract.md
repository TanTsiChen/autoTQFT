# Verification packet C6-C7

```json
{
  "id": "C6-C7",
  "created": "2026-11-14T14:59:11",
  "mode": "contract",
  "inputs": {
    "../RESULTS.md": "e4b3e4abaf44bbcfa1f28a3d180b8f958d78816038b3dfb110fdcb8b4b027b8e",
    "../CONTRACT.md": "ca8e77d61baf9c7da78a910e0644066cb9a2bfb3c49ab3752ee4deb674ea0a16",
    "../rotated.py": "753c46fcbf9c18df2a598793792fa9d1214be56bb02c53c9fb075e56c27c243c",
    "../input/ed_0020.tsv": "9b3fa04277c5ec6240f2f3372847648b4b42cbc06af65268e0654cd84e95abdf",
    "../journal/row-proof.md": "11968ffe2c2d5880834f43eb2ba9d2ec84ef5c93aee9409d467aa1659ba45dde",
    "../journal/proof.md": "63644d158ae2ee616deaf87a8d062738abe478dcc44d35b283de195616faeda2",
    "../overlap.py": "9cfd20ea57667f161121de7596b0fb532bcfe6305ed02c5d901fad15e25c3607",
    "../overlap_ceiling.py": "a2e622c3eb527000eea64127e4581403a433fdb3d467827d402daaef36ae0cba",
    "../row_check.py": "b37897edc3727db99b92de3046ae2c704692515582945b5c481a1b4604401ca7",
    "../comparison.json": "a5cf93b48afa965cefb1d247c01d51def2f5e8fa5e8805aab26e1a83fb2b7e4a"
  },
  "focus": "Scope of the target exclusion under full adjacent-parallel-strip matrix consistency and correct orientation, positive mixture and total-energy normalization."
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


Focus: Scope of the target exclusion under full adjacent-parallel-strip matrix consistency and correct orientation, positive mixture and total-energy normalization.

## CLAIM: RESULTS.md
`../RESULTS.md`  sha256 e4b3e4abaf44bbcf

```
 1  # Ground energy of the 3 by 3 Fibonacci bilayer
 2
 3  In the SOS relaxation for the periodic spin-(3/2,1/2) bilayer at lambda=1,
 4  adjacent parallel strips now agree on the entire density matrix of their shared row. The
 5  replayed finite-matrix SOS proves
 6
 7      E0/J_ref >= -838433623224101068719604697/27701359832979210240000000
 8                >= -30.266876005.
 9
10  The matched inquiry 0020 numerical ED value is -29.449753241745466, with
11  lowest-state residual 9.3146534380855954e-9. The total-energy difference
12  is 0.817122762873029. Adding the shared-row condition raises the retained
13  bound by 0.032804594735113 and reduces its difference from ED by 3.8597%.
14
15  **Target verdict.** An independent exact witness bounds the optimum of the
16  entire shared-row relaxation from above by -29.640123026717138406 (rounded upward).
17  Even with all eight redistribution weights and an arbitrary Hermitian
18  shared-row multiplier, the difference from the retained ED value is at least
19  0.1903697849716724. The requested absolute total-energy accuracy of 1e-6
20  is excluded for this level. The exact optimum within those two bounds is undetermined.
21
22  ## Tightening the lower bound
23
24  | SOS decomposition | Global lower bound | Difference from ED |
25  |---|---:|---:|
26  | Four-rung plaquette | -48.017601 | 18.567848 |
27  | Full layers with a common plaquette-square weight | -30.986422 | 1.536668 |
28  | Full layers with three Fourier-star weights | -30.946609 | 1.496855 |
29  | Full layers and a translated six-rung strip | -30.599359 | 1.149605 |
30  | Average of rotated strips with axial couplings | -30.352227 | 0.902473 |
31  | Rotated strips, weights refined by component Rayleigh cuts | -30.299681 | 0.849927 |
32  | Full shared-row consistency, eight chirality multipliers in the lower witness | **-30.266877** | **0.817123** |
33
34  Lower bounds in the table round down. The differences use the exact rationals
35  in the receipts. Each three-rung row has 512 basis states. Its complete
36  marginal equality has 262143 traceless real Hermitian coordinates before
37  symmetry reduction. The constructive lower witness uses eight row-chirality
38  operators. Its numerical proposal was -30.266409457391017. Rounding and
39  Gram repair lower the final certified value by about 0.00046655.
40
41  ## Why additional shared-row multipliers cannot reach the target
42
43  Nine feasible triples of whole-layer and strip densities have equal shared-row
44  marginals. Their positive rational mixture satisfies all eight inherited
45  coefficient constraints exactly. Its constant objective upper-bounds every
46  choice of the weights and every full shared-row multiplier. The replay checks
47  zero integer difference for the entire marginal and the eight exact slope
48  cancellations. The ceiling refers to this SOS optimum. The ED comparison
49  uses the physical three-by-three Hamiltonian. A stronger relaxation can also
50  couple the six same-layer spins of a strip to the corresponding reduced state
51  of its nine-spin layer. That additional condition has not been evaluated here.
52
53  The previous eight-weight calculation had a ceiling of -30.277112223082238
54  before row consistency was imposed. The new lower witness exceeds that
55  previous ceiling. Full details of the new upper witness and the scope of
56  each direction of the bound are in the [shared-row proof](journal/row-proof.md).
57
58  ## Verification and cost
59
60  SU(2) invariance allows the complete component weight spaces M=1/2 in
61  each layer and M=0 on the strip. Translation characters give nine A-layer
62  blocks of dimension 3364, nine B-layer blocks of dimension 14 and three
63  strip blocks of dimensions 11384, 11370 and 11370. The full 3 by 3
64  Hamiltonian has 207 scalar terms after wrapping and collecting multiplicities.
65  Verification rebuilds the entire coefficient map and checks every saved
66  Gaussian-integer triangular factor. Directed dyadic enclosures of sqrt(3)
67  and the exact residual row bounds make each Gram positive after repair.
68  This uses a research verifier written for mixed-spin clusters. Ten focused tests cover spin normalization, chirality, wrapped bonds,
69  symmetry reductions, native integer arithmetic, malformed witnesses,
70  full row consistency, orientation, integer capacity and auxiliary strip normalization.
71
72  The row-multiplier search took 54.59 seconds. Final lower-bound construction
73  took 196.12 seconds and a fresh process replayed the 21 blocks in 123.35
74  seconds. Peak resident memory was 11377180672 bytes in construction and
75  7361937408 bytes in replay. The exact ceiling took 98.94 seconds to
76  construct and 7.96 seconds to replay. Every physical rung retains all eight
77  states, giving a physical dimension of 8^9. Neither search reads ED vectors.
78  Independent specialist review is pending.
79
80  [Machine-readable comparison](comparison.json) · [Model](input/model.json) ·
81  [Retained ED](input/ed_0020.tsv) · [Reproduction](journal/reproduction.md).
```

## CONTEXT: CONTRACT.md
`../CONTRACT.md`  sha256 ca8e77d61baf9c7d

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
19  ## Scope limits
20  The bound concerns finite total energy. No topological-phase or excitation-gap claim is requested.
21
22  ## Amendments
23  - 2026-11-14. The initial request also named 3x4. The follow-up selects 3x3 first and defers 3x4.
24  - 2026-11-14. Continue the matched 3x3 calculation by adding adjacent-strip marginal consistency to the existing relaxation. Determine whether it can reach an absolute total-energy difference of 1e-6 from the retained numerical ED reference.
```

## CONTEXT: rotated.py
`../rotated.py`  sha256 753c46fcbf9c18df

```
 1  """Rotation-averaged strips with independent horizontal/vertical correlations."""
 2  from collections import Counter
 3  from fractions import Fraction as F
 4  from itertools import product
 5  import numpy as np
 6  from scipy.optimize import minimize
 7  from scipy.sparse.linalg import eigsh
 8  from bilayer import clean,cluster, matrix, moved, physical,site
 9  from redistribute import family
10
11  def shape_part(k):
12      if len(k)!=2:
13          return None,0
14      i,j=k
15      ya,xa=divmod(i//2,3);yb,xb=divmod(j//2,3)
16      horizontal=ya==yb and xa!=xb
17      vertical=xa==xb and ya!=yb
18      if not (horizontal or vertical):
19          return None,0
20      group=2 if i%2!=j%2 else i%2
21      return group,1 if horizontal else -1
22
23  def split(params):
24      if len(params)!=8 or any(not isinstance(v,F) for v in params):
25          raise ValueError('need five isotropic fractions and three signed axial weights')
26      h=physical()
27      fraction=[*params[:5],F(1)]
28      iso={k:c*fraction[family(k)] for k,c in h.items()}
29      extra=Counter()
30      for k in h:
31          j,sgn=shape_part(k)
32          if j is not None: extra[k]=params[5+j]*sgn
33      anti=clean(extra)
34      acc=Counter()
35      for angle in range(4):
36          acc.update(moved(anti,rotate=angle))
37      if clean(acc):
38          raise ValueError('axial perturbation does not cancel in the rotation average')
39      hrem=clean({k:c-iso[k] for k,c in h.items()})
40      parts=[cluster(range(l,18,2),{k:c for k,c in hrem.items() if all(i%2==l for i in k)},False)
41             for l in (0,1)]
42      oriented=Counter(iso)
43      oriented.update(extra)
44      sup=[site(x,y,l) for x,y,l in product(range(3),range(2),range(2))]
45      parts.append(cluster(sup,clean(oriented)))
46      # Average four rotations of every translated strip. Each rotation has
47      # the same ground energy, and the average contains nine strips in total.
48      return parts,F(0)
49
50  def opt():
51      zero=[F(0)]*8
52      def make(xs):
53          parts,_=split(xs)
54          return [matrix(d,t).numeric() for d,t,_ in parts]
55      base=make(zero)
56      ds=[]
57      for i in range(8):
58          x=zero.copy();x[i]=F(1)
59          ds.append([u-v for u,v in zip(make(x),base)])
60      v0=[np.random.default_rng(792).normal(size=h.shape[0]) for h in base]
61      def f(x):
62          val=0.;g=np.zeros(8)
63          for j,(h,n) in enumerate(zip(base,(1,1,9))):
64              op=h+sum(x[i]*m[j] for i,m in enumerate(ds) if m[j].nnz)
65              e,v=eigsh(op,k=1,which='SA',tol=8e-10,v0=v0[j]);v=v[:,0]
66              val+=n*e[0];g+=n*np.array([np.vdot(v,m[j] @ v).real for m in ds])
67          print(f'{val:.10f}  '+' '.join(f'{z:.8f}' for z in x),flush=True)
68          return -val,-g
69      seed=np.array([.0513,.0498,.0217,.2588,.2031,0.,0.,0.])
70      res=minimize(f,seed,method='L-BFGS-B',jac=True,
71                   bounds=[(-.25,1)]*5+[(-.3,.3)]*3,
72                   options=dict(maxiter=38,maxls=12,ftol=1e-8))
73      print(res.message,res.fun,res.x,flush=True)
74
75  if __name__=='__main__': opt()
76
```

## CONTEXT: ed_0020.tsv
`../input/ed_0020.tsv`  sha256 9b3fa04277c5ec62

```
 1  label	index	M	kx	ky	E	relative_E	S	H_residual	S2_residual	C4_real	C4_imag	C4_residual	HA	HB	V	V0	Vperp	V_axis	V_diagonal	SA2	SB2
 2  M0_k00	0	0	0	0	-29.449753241745466	0	0	9.3146534380855954e-09	1.8160387219937114e-08	0	1	4.361548491173937e-09	-23.353285783940191	-5.7723629310151789	-0.32410452679247514	-0.085860168750798618	-0.23824435804166261	-0.066296853929671412	-0.1719475041119912	0.77274151875726638	0.77274151875725927
 3  M0_k00	1	0	0	0	-29.431262229652411	0.018491012093054593	0	9.7758776271160194e-09	1.8880885915327254e-08	-0	-1	4.4200577333515801e-09	-23.363801314458509	-5.7797961166934391	-0.28766479850163429	-0.084763373363459599	-0.20290142513815121	-0.053021881612058612	-0.14987954352609259	0.76287036027126454	0.7628703602712722
 4  M0_k10	0	0	1	0	-29.33599091804027	0.11376232370519546	0	9.310227675127541e-09	1.8522935485747255e-08				-23.35238192910365	-5.758227223680386	-0.22538176525693995	-0.08488328087037271	-0.14049848438656065	-0.067687554514623952	-0.072810929871936714	0.76394952783335024	0.7639495278333599
 5  M0_k10	1	0	1	0	-29.321212393891052	0.12854084785441344	0	7.5612599342253696e-09	1.4921740446696297e-08				-23.354358098033828	-5.7648676996594919	-0.20198659619666662	-0.084432402476735252	-0.11755419371994205	-0.059627412219315445	-0.057926781500626613	0.75989162229056251	0.75989162229059193
 6  M0_k11	0	0	1	1	-29.307291262149064	0.14246197959640128	0	9.1339988278033988e-09	1.816990057839989e-08				-23.358506039068683	-5.7749183470256371	-0.17386687605517581	-0.08484742449173785	-0.089019451563443652	-0.063231022836781864	-0.025788428726661781	0.76362682042561236	0.76362682042564023
 7  M0_k00	2	0	0	0	-29.244700483379411	0.20505275836605463	1	8.1603749539040538e-09	1.5160010936433077e-08	-1	0	3.9036862718825575e-09	-23.354789047204317	-5.7767649067617031	-0.11314652941441301	0.023889760462291618	-0.1370362898766902	-0.05737280979939198	-0.079663480077298232	0.79973647518668811	0.77024783649210593
 8  M0_k00	3	0	0	0	-29.225700084511626	0.22405315723383978	1	9.6298713420091528e-09	1.8944424179849245e-08	1	0	5.5671954941810406e-09	-23.366944795847722	-5.7775514422845449	-0.081203846377584446	0.025443099879372016	-0.1066469462569434	-0.037311241849120463	-0.06933570440782294	0.77146672762531565	0.77055747454619317
 9  M0_k11	1	0	1	1	-29.200890181370848	0.24886306037461736	1	9.7677063883701144e-09	1.8362521443932158e-08				-23.355668119238452	-5.7724941762588653	-0.07272788587500989	0.023426747910830902	-0.096154633785840077	-0.045700276523689486	-0.050454357262150598	0.79826034349794839	0.78005819410722843
10  M0_k10	2	0	1	0	-29.19902356393813	0.25072967780733535	1	8.5623684138382097e-09	1.6598582963160209e-08				-23.358631915228919	-5.7743351703260748	-0.066056478382288161	0.024651719991061763	-0.090708198373348481	-0.050702841746676497	-0.040005356626671991	0.78731345748365844	0.76895558267723352
11  M0_k10	3	0	1	0	-29.186265201582742	0.26348804016272354	1	9.2149789224302927e-09	1.7948853230391453e-08				-23.367032550696127	-5.7776907094709671	-0.041541941416904087	0.025727089985372032	-0.067269031402275595	-0.040504376504540654	-0.026764654897734937	0.77162623169278555	0.76528614857056854
12  M0_k00	4	0	0	0	-29.185110671468355	0.26464257027711113	0	8.762792170376646e-09	1.623506511161872e-08	1	0	3.8233022555487111e-09	-23.363084458252576	-5.7790359446523496	-0.042990268568026395	-0.085135809761637135	0.042145541193654865	-0.06013513698195222	0.10228067817560708	0.76622228785491997	0.76622228785490765
13  M0_k11	2	0	1	1	-29.137456371739113	0.31229687000635309	0	9.276852509195251e-09	1.7870079118360065e-08				-23.342990366387621	-5.5489447744019964	-0.24552123095109479	-0.08501562956865033	-0.16050560138245909	-0.09872245866775177	-0.061783142714707327	0.76514066611781439	0.76514066611780163
14  M0_k11	3	0	1	1	-29.054020962586488	0.39573227915897746	0	8.4924631510117714e-09	1.6357438447327837e-08				-23.326938916103856	-5.5595681738547569	-0.16751387262933223	-0.084853270083301527	-0.082660602546037784	-0.095947951316872171	0.013287348770834385	0.76367943074979805	0.76367943074985123
15  M1_k00	0	1	0	0	-29.244700483379223	0.20505275836624293	1	9.1109866512762697e-09	1.7474560776690188e-08	-1	0	3.360859378423383e-09	-23.354789047152753	-5.7767649067452354	-0.11314652948256286	0.023889760460966469	-0.1370362899435264	-0.057372809852364072	-0.079663480091162323	0.79973647517871072	0.77024783652384654
16  M1_k00	1	1	0	0	-29.225700084511654	0.22405315723381136	1	9.8204491838159355e-09	1.9009453189453977e-08	1	0	3.8037324136655643e-09	-23.366944795901055	-5.7775514423076544	-0.08120384630464092	0.025443099882228641	-0.10664694618686635	-0.037311241791364157	-0.069335704395502185	0.77146672761701796	0.77055747450304357
17  M1_k11	0	1	1	1	-29.20089018137087	0.24886306037459605	1	9.52741089335727e-09	1.8645172585235588e-08				-23.355668119247294	-5.7724941762367585	-0.072727885887673441	0.023426747912166868	-0.096154633799842737	-0.045700276551619304	-0.050454357248223426	0.79826034337975427	0.78005819420130429
18  M1_k10	0	1	1	0	-29.199023563938045	0.25072967780742061	1	9.8742133513548745e-09	1.9906875582762523e-08				-23.358631915219384	-5.7743351702923142	-0.066056478426612344	0.024651719991219352	-0.090708198417829219	-0.050702841731612464	-0.040005356686216756	0.78731345746914783	0.76895558268906139
19  M1_k10	1	1	1	0	-29.186265201582724	0.2634880401627413	1	9.9262397852108785e-09	1.9834789306900952e-08				-23.367032550725003	-5.7776907094737044	-0.041541941383445621	0.025727089985641653	-0.067269031369088322	-0.040504376510456713	-0.026764654858631602	0.77162623167945599	0.76528614857916322
20  M1_k11	1	1	1	1	-28.98665111570207	0.4631021260433954	1	9.9458792751121915e-09	2.005765774978259e-08				-23.350326715235092	-5.5485340664710368	-0.087790333996473652	0.024208492337182981	-0.11199882633365205	-0.07262466832009204	-0.03937415801356	0.79313802297981562	0.77110911495108891
```

## PROOF: row-proof.md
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

## PROOF: proof.md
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

## PROOF: overlap.py
`../overlap.py`  sha256 9cfd20ea57667f16

```
 1  """Complete adjacent-strip marginal equality and a scalar SOS search within its dual."""
 2  from collections import Counter
 3  from fractions import Fraction as F
 4  from functools import lru_cache
 5  from itertools import combinations
 6  import numpy as np
 7  from bilayer import clean,scalar
 8  from rotated import split
 9
10  ROW_DIMENSION=512
11  ROW_MATRIX_COORDINATES=ROW_DIMENSION**2
12
13   @ lru_cache
14  def row_chiralities():
15      """C3 averages of scalar chiralities on triples of the six spins in one row."""
16      forms=[]
17      for triple in combinations(range(6),3):
18          coeff=Counter()
19          for dx in range(3):
20              key,sign=scalar(tuple(2*((i//2+dx)%3)+i%2 for i in triple))
21              coeff[key]+=sign
22          orbit=tuple(sorted(clean(coeff).items()))
23          if orbit and orbit not in forms and tuple((k,-c) for k,c in orbit) not in forms:
24              forms.append(orbit)
25      return tuple(forms)
26
27  def shape(params):
28      """Add X on the first physical row and -X on the second, with zero torus sum."""
29      m=len(row_chiralities())
30      if len(params)!=8+m or any(not isinstance(t,F) for t in params):
31          raise ValueError('eight distribution weights and complete row-chirality weights required')
32      parts,shift=split(params[:8])
33      dims,terms,copies=parts[2]
34      amended=Counter(terms)
35      for orb,x in zip(row_chiralities(),params[8:]):
36          for k,s in orb:
37              amended[k]+=x*s
38              amended[tuple(i+6 for i in k)]-=x*s
39      return [*parts[:2],(dims,clean(amended),copies)],shift
40
41  def partials(states, coord, local_norm):
42      """Full row density matrices of a product-basis vector in orthogonal coordinates."""
43      v=np.asarray(coord)
44      vals=v if np.iscomplexobj(v) else v[:,0]+1j*v[:,1]
45      vals=vals*np.sqrt(local_norm); vals/=np.linalg.norm(vals)
46      phi=np.zeros(ROW_DIMENSION**2,complex)
47      phi[states]=vals
48      phi=phi.reshape((ROW_DIMENSION,)*2)
49      return phi @ phi.conj().T,phi.T @ phi.conj()
50
51  def conjugate_rows(state_codes,kind):
52      """T:(a,b)->(t^l b,a); repeated T and simultaneous cyclic shifts form a group.
53      Orbit averaging gives equal matrix-valued row marginals in a common lattice frame.
54      """
55      if kind not in (0,1,2):
56          raise ValueError('unknown relative translation')
57      a,b=np.divmod(state_codes,ROW_DIMENSION)
58      digits=np.array(np.unravel_index(np.arange(512),(8,8,8))).T
59      tx=np.ravel_multi_index(digits[:,[1,2,0]].T,(8,8,8))
60      move=np.arange(512)
61      for _ in range(kind): move=tx[move]
62      def index(row,col):
63          dest=512*row+col; p=np.searchsorted(state_codes,dest)
64          if not np.array_equal(state_codes[p],dest):
65              raise ValueError('unsupported state permutation')
66          return p
67      return index(move[b],a),index(tx[a],tx[b])
68
```

## PROOF: overlap_ceiling.py
`../overlap_ceiling.py`  sha256 a2e622c3eb527000

```
  1  """Matrix-valued adjacent-row consistency. Produce exact upper witnesses for its SOS optimum."""
  2  import argparse
  3  from collections import Counter
  4  from itertools import product
  5  from fractions import Fraction as F
  6  import json
  7  from pathlib import Path
  8  import time
  9
 10  import numpy as np
 11  from scipy.optimize import linprog
 12  from scipy.sparse.linalg import eigsh
 13  from bilayer import MODEL_SHA, clean, cluster, matrix, moved, scalar
 14  from certificate import save,sha
 15  from ceiling import combine,integer_state,prepare,rq
 16  from overlap import conjugate_rows
 17  from rotated import split
 18  from row_check import check_strip_trial
 19
 20
 21  def glide_maps(act):
 22      groups=[]
 23      for shift in range(3):
 24          generator,translation=conjugate_rows(act.states,shift)
 25          ident=np.arange(len(act.states))
 26          p=ident
 27          trans_powers=[]
 28          for _ in range(3):
 29              trans_powers.append(p);p=translation[p]
 30          if not np.array_equal(p,ident): raise ValueError('incorrect translation order')
 31          if not np.array_equal(generator[translation],translation[generator]):
 32              raise ValueError('glide does not commute with row translation')
 33          if not np.array_equal(generator[generator],trans_powers[shift]):
 34              raise ValueError('square of glide does not translate both rows')
 35          group=trans_powers+[generator[q] for q in trans_powers]
 36          if any(not np.array_equal(act.norm[p],act.norm) for p in group):
 37              raise ValueError('an orbit member changes the product metric')
 38          groups.append(group)
 39      return groups
 40
 41
 42  def layer_strip_operators():
 43      # Translate the oriented strip on the torus before separating the two layers.
 44      # The physical labels on its six rungs are 0,...,11 in the input convention.
 45      actions=[]
 46      for i in range(9):
 47          g=[F(int(i==j+1)) for j in range(8)]
 48          local=split(g)[0][2][1]
 49          full=Counter()
 50          for t in product(range(3),repeat=2):
 51              full.update(moved(local,t))
 52          cross={k:v for k,v in full.items() if v and len({j%2 for j in k})==2}
 53          if sum(cross.values())!=9 or any(len(k)!=2 for k in cross):
 54              raise ValueError('cross term incompatible with the polarized product')
 55          layers=[]
 56          for l in (0,1):
 57              terms={k:v for k,v in full.items() if all(j%2==l for j in k) and v}
 58              d,h,_=cluster(range(l,18,2),terms,False)
 59              layers.append(matrix(d,h))
 60          actions.append(layers)
 61      return actions
 62
 63
 64  def separate_strip_operators():
 65      actions=[]
 66      for i in range(9):
 67          g=[F(int(i==j+1)) for j in range(8)]
 68          local=split(g)[0][2][1]
 69          row=[]
 70          for l,d in enumerate((4,2)):
 71              terms={tuple(j//2 for j in k):c for k,c in local.items() if all(j%2==l for j in k)}
 72              row.append(matrix((d,)*6,terms))
 73          actions.append(row)
 74      groups=[]
 75      for a in actions[0]:
 76          d=a.dims[0];n=d**3
 77          aa,bb=np.divmod(a.states,n)
 78          def move(i):
 79              return (i%d**2)*d+i//d**2
 80          def indices(left,right):
 81              dest=left*n+right
 82              p=np.searchsorted(a.states,dest)
 83              if not np.array_equal(a.states[p],dest) or not np.array_equal(a.norm[p],a.norm):
 84                  raise ValueError('layer permutation does not preserve the selected metric')
 85              return p
 86          trans=indices(move(aa),move(bb))
 87          gs=[]
 88          for m in range(3):
 89              row=bb.copy()
 90              for _ in range(m): row=move(row)
 91              ex=indices(row,aa)
 92              if not np.array_equal(ex[ex],(np.arange(len(trans)),trans,trans[trans])[m]):
 93                  raise ValueError('wrong single-layer glide')
 94              gs.append(ex)
 95          for basis in actions:
 96              op=basis[len(groups)]
 97              if (op.kr[trans][:,trans]-op.kr).nnz or (op.ki[trans][:,trans]-op.ki).nnz:
 98                  raise ValueError('single-layer strip is not translation invariant')
 99          groups.append(gs)
100      return actions,groups
101
102
103  def four_row_B_operators():
104      # A strip cut from a translation-averaged auxiliary four-row B layer has
105      # identical end marginals. Only its two-row reduced state enters the SDP.
106      matrices=[]
107      for i in range(9):
108          g=[F(int(i==j+1)) for j in range(8)]
109          local=split(g)[0][2][1]
110          terms={tuple(j//2 for j in k):c for k,c in local.items() if all(j%2 for j in k)}
111          torus=Counter()
112          for x,y in product(range(3),range(4)):
113              def xy(site):
114                  return 3*((y+site//3)%4)+(x+site%3)%3
115              for k,z in terms.items():
116                  key,sign=scalar(tuple(xy(j) for j in k))
117                  torus[key]+=F(3,4)*z*sign
118          matrices.append([matrix((2,)*12,clean(torus))])
119      return matrices
120
121
122  def separate_kinds(kind):
123      if len(kind)==8 and kind.startswith('split-') and kind[-2] in 't012' and kind[-1] in 'tc012':
124          return kind[-2:]
125      return None
126
127
128  def trial_line(acts,top,small,cover,states,kind,groups,small_groups):
129      vals=[]
130      separate=separate_kinds(kind)
131      for row,tr,sr,cr in zip(acts,top,small,cover):
132          en=rq(row[0],states[0])+rq(row[1],states[1])
133          if separate:
134              for l,k in enumerate(separate):
135                  v=states[2+l]
136                  if k=='t': en+=rq(tr[l],v)
137                  elif k=='c': en+=rq(cr[0],v)
138                  else:
139                      perm=small_groups[l][int(k)]
140                      en+=F(9,2)*(rq(sr[l],v)+rq(sr[l],v[perm]))
141              if separate=='tt': en-=F(1,36)
142          else:
143              g=groups[int(kind)][3]
144              en+=F(9,2)*(rq(row[2],states[2])+rq(row[2],states[2][g]))
145          vals.append(en)
146      return [vals[0],*(j-vals[0] for j in vals[1:])]
147
148
149  def basis_operators(acts):
150      hs=[[a.numeric() for a in row] for row in acts]
151      return [[hs[0][j],*(hs[k][j]-hs[0][j] for k in range(1,9))] for j in range(len(hs[0]))]
152
153
154  def prepare_operators():
155      acts=prepare('rotation-strips')
156      groups=glide_maps(acts[0][2])
157      ops=basis_operators(acts)
158      twirled=[]
159      for group in groups:
160          p=group[3]
161          twirled.append([((g+g[p][:,p])*.5).tocsr() for g in ops[2]])
162      trans=groups[0][1]
163      for row in acts:
164          a=row[2]
165          if (a.kr[trans][:,trans]-a.kr).nnz or (a.ki[trans][:,trans]-a.ki).nnz:
166              raise ValueError('some strip observable is not invariant under translation')
167      return acts,groups,ops,twirled
168
169
170  def low_state(x,actions,start,act):
171      h=actions[0]+sum(float(u)*curr for u,curr in zip(x,actions[1:]) if u and curr.nnz)
172      if h.nnz and np.max(np.abs(h.data))>1e-11:
173          _,v=eigsh(h,k=1,which='SA',v0=start,tol=2e-9)
174          v=v[:,0]
175      else:
176          v=start
177      coord=integer_state(act,v)
178      v=(coord[:,0]+1j*coord[:,1])*np.sqrt(act.norm)
179      v/=np.linalg.norm(v)
180      return np.array([np.vdot(v,m @ v).real for m in actions]),coord
181
182
183  def sample(x,acts,ops,twirled,top,top_ops,small,small_ops,cover,cover_ops,starts):
184      common=[low_state(x,ops[j],starts[j],acts[0][j]) for j in (0,1)]
185      choices=[]
186      for i,actions in enumerate(twirled):
187          line,coord=low_state(x,actions,starts[2],acts[0][2])
188          choices.append((9*line,[coord],str(i)))
189      layer_options=[]
190      for l in (0,1):
191          line,coord=low_state(x,top_ops[l],starts[l],top[0][l])
192          options=[(line,coord,'t')]
193          for k,actions in enumerate(small_ops[l]):
194              line,coord=low_state(x,actions,starts[3+l],small[0][l])
195              options.append((9*line,coord,str(k)))
196          if l==1:
197              line,coord=low_state(x,cover_ops,starts[5],cover[0][0])
198              options.append((line,coord,'c'))
199          layer_options.append(options)
200      for a,b in product(*layer_options):
201          line=a[0]+b[0]
202          if a[2]==b[2]=='t': line[0]-=1/36
203          choices.append((line,[a[1],b[1]],'split-'+a[2]+b[2]))
204      line,coords,kind=min(choices,key=lambda v:v[0][0]+x @ v[0][1:])
205      return line+common[0][0]+common[1][0],[s[1] for s in common]+coords,kind
206
207
208  def state_names(kind):
209      if separate_kinds(kind):
210          return ('A','B','strip_A','strip_B')
211      if kind in ('0','1','2'):
212          return ('A','B','T')
213      raise ValueError('unrecognized strip trial')
214
215
216  def construct(folder,cap=-29.6,iterations=140):
217      start=time.monotonic();folder.mkdir(parents=True,exist_ok=False)
218      acts,groups,ops,twirled=prepare_operators()
219      top=layer_strip_operators();top_ops=basis_operators(top)
220      small,sg=separate_strip_operators()
221      small_ops=[[[((g+g[p][:,p])*.5).tocsr() for g in actions] for p in group]
222                 for group,actions in zip(sg,basis_operators(small))]
223      cover=four_row_B_operators();cover_ops=basis_operators(cover)[0]
224      seed=np.array([.04793,.04731,.01955,.31143,.15867,.01837,.12508,.04069])
225      rng=np.random.default_rng(825);starts=[rng.normal(size=g[0].shape[0]) for g in ops]+[rng.normal(size=len(g.states)) for g in small[0]]+[rng.normal(size=len(cover[0][0].states))]
226      x=seed.copy();rows=[];states=[];shifts=[]
227      for it in range(iterations):
228          line,st,glide=sample(x,acts,ops,twirled,top,top_ops,small,small_ops,cover,cover_ops,starts)
229          rows.append(line);states.append(st);shifts.append(glide)
230          a=np.array(rows);A=a[:,1:];b=a[:,0];ax=np.c_[-A,np.ones(len(A))]
231          dual=linprog(b,A_eq=np.vstack([np.ones(len(a)),A.T]),b_eq=[1]+[0]*8,method='highs')
232          print(it,'value',line[0]+np.dot(x,line[1:]),'kind',glide,'upper',dual.fun if dual.success else None,'weights',x.tolist(),flush=True)
233          if dual.success and dual.fun<cap:
234              active=np.flatnonzero(dual.x>1e-10)
235              if len(active)==9:
236                  affine=[trial_line(acts,top,small,cover,states[j],shifts[j],groups,sg) for j in active]
237                  try: weights,U=combine(affine)
238                  except ValueError: pass
239                  else:
240                      cuts=[]
241                      for j,w in zip(active,weights):
242                          name=f'cut-{j:03}.npz'
243                          np.savez_compressed(folder/name,**dict(zip(state_names(shifts[j]),states[j])))
244                          cuts.append(dict(file=name,sha256=sha(folder/name),kind=shifts[j],weight=str(w)))
245                      save(folder/'overlap_ceiling.json',dict(schema='adjacent-row-consistent-ceiling-v2',
246                          model=MODEL_SHA,cuts=cuts,ceiling=str(U),decimal=float(U),
247                          row_dimension=512,geometry='3x2 translate-sharing-one-row, both orientations',
248                          seconds=time.monotonic()-start))
249                      print('CERTIFIED ROW-CONSISTENT CEILING',float(U),flush=True);return
250          if dual.success:
251              # Solve the unrestricted dual master with its correct sign.
252              # c_i + a_i.g >= t, so g = -y_slope.
253              x=-dual.eqlin.marginals[1:]
254              if np.max(abs(x))>4:
255                  x=np.clip(x,-4,4)
256              if it%4==0:
257                  master=linprog([0.]*8+[-1.],A_ub=ax,b_ub=b,
258                        bounds=[(-1.,1.)]*8+[(None,None)],method='highs')
259                  if master.success: x=master.x[:8]
260          else:
261              sep=linprog([0.]*8+[-1.],A_ub=ax,b_ub=np.zeros(len(A)),
262                          bounds=[(-1.,1.)]*8+[(None,None)],method='highs')
263              if it>=8 and sep.success and sep.x[-1]>1e-9:
264                  x=seed+2.0*sep.x[:8]
265              else:
266                  master=linprog([0.]*8+[-1.],A_ub=ax,b_ub=b,
267                           bounds=[(-.6,.8)]*8+[(None,None)],method='highs')
268                  x=master.x[:8]
269      raise RuntimeError('no sufficient exact upper certificate in this construction')
270
271
272  def replay(folder):
273      start=time.monotonic(); data=json.loads((folder/'overlap_ceiling.json').read_bytes())
274      if data['schema']!='adjacent-row-consistent-ceiling-v2' or data['model']!=MODEL_SHA or len(data['cuts'])!=9 or data['row_dimension']!=512:
275          raise ValueError('invalid overlap ceiling')
276      acts,groups,_,_=prepare_operators()
277      top=layer_strip_operators()
278      small,sg=separate_strip_operators()
279      cover=four_row_B_operators()
280      rows=[];seen=set()
281      for c in data['cuts']:
282          f=folder/c['file']
283          if f.parent!=folder or f.name in seen or sha(f)!=c['sha256']:
284              raise ValueError('invalid trial binding')
285          seen.add(f.name)
286          names=state_names(c['kind'])
287          sk=separate_kinds(c['kind'])
288          dims=acts[0][:2]+[cover[0][0] if j=='c' else (top if j=='t' else small)[0][l] for l,j in enumerate(sk)] if sk else acts[0]
289          with np.load(f,allow_pickle=False) as store:
290              st=[store[k] for k in names]
291          if any(x.dtype!=np.int32 or x.shape!=(len(a.states),2) for x,a in zip(st,dims)):
292              raise ValueError('invalid Gaussian integer state')
293          if check_strip_trial(c['kind'],st,acts,top,small,cover)!=0:
294              raise ValueError('nonzero entry in the full row marginal difference')
295          rows.append(trial_line(acts,top,small,cover,st,c['kind'],groups,sg))
296      weights,ub=combine(rows)
297      if list(map(F,[c['weight'] for c in data['cuts']]))!=weights or F(data['ceiling'])!=ub:
298          raise ValueError('unbalanced slopes or wrong ceiling')
299      if any(q<=0 for q in weights):
300          raise ValueError('expected a strictly positive nine-cut mixture')
301      receipt=dict(schema='adjacent-row-ceiling-replay-v1',status='VERIFIED_RELAXATION_CEILING',
302                   model_sha256=MODEL_SHA,ceiling_manifest_sha256=sha(folder/'overlap_ceiling.json'),
303                   ceiling=str(ub),target_scope='three by three; eight weights and full shared row',
304                   row_dimension=512,independent_traceless_real_coordinates=512**2-1,
305                   max_integer_row_difference=0,cancelled_weight_slopes=8,cut_count=len(rows))
306      dest=folder/'receipt.json'
307      if dest.exists() and json.loads(dest.read_bytes())!=receipt:
308          raise ValueError('ceiling replay differs from the earlier receipt')
309      if not dest.exists(): save(dest,receipt)
310      print('REPLAYED ROW-CONSISTENT CEILING',float(ub),'seconds',time.monotonic()-start,flush=True)
311      return ub
312
313  if __name__=='__main__':
314      p=argparse.ArgumentParser();p.add_argument('action',choices=['build','verify']);p.add_argument('dir',type=Path)
315      p.add_argument('--cap',type=float,default=-29.6);a=p.parse_args()
316      if a.action=='verify': replay(a.dir)
317      else: construct(a.dir,a.cap)
318
```

## PROOF: row_check.py
`../row_check.py`  sha256 b37897edc3727db9

```
 1  """Check both full shared-row matrices exactly, stripping off the common basis metric."""
 2  from itertools import product
 3  from math import comb, prod
 4  import numpy as np
 5
 6  from overlap import conjugate_rows
 7
 8
 9  def row_norm(dims):
10      weights=np.array([prod(comb(d-1,j) for d,j in zip(dims,indices))
11                        for indices in product(*(range(d) for d in dims))],dtype=np.int64)
12      return weights
13
14
15  def exact_row_match(act,coord,rows,shift=None,raw_pair=False):
16      """Check Tr_right rho == Tr_left rho for a glide orbit or a periodic layer.
17
18      Split the product weight D as D_row times D_environment. Both marginals
19      have the same diagonal congruence sqrt(D_row) and the same normalization.
20      For a periodic layer average each row's two adjacent-strip positions.
21      """
22      if coord.dtype!=np.int32 or coord.shape!=(len(act.states),2) or not coord.any():
23          raise ValueError('invalid integer amplitudes')
24      width=len(act.dims)//rows
25      dims=act.dims[:width]
26      if dims*rows!=act.dims: raise ValueError('nonuniform rows')
27      n=prod(dims)
28      index=np.arange(n)
29      row_down=np.unravel_index(index, dims)
30      charges=np.sum(row_down,axis=0)
31      groups=[index[charges==j] for j in range(int(charges.max())+1)]
32      norms=row_norm(dims*(rows-1))
33      size=int(abs(coord.astype(np.int64)).max())
34      copies=6 if shift is not None else rows
35      def gram(c,site):
36          shape=(n,)*rows+(2,)
37          z=np.zeros((n**rows,2),np.int64)
38          z[act.states]=c
39          z=np.moveaxis(z.reshape(shape),site,0).reshape(n,-1,2)
40          xr,xi=z[:,:,0].copy(),z[:,:,1].copy()
41          result=np.zeros((2,n,n),np.int64)
42          for indices in groups:
43              # Distinct conserved row weights cannot share an environment ket.
44              keep=np.any((xr[indices]!=0)|(xi[indices]!=0),axis=0)
45              # Each component of a partial product is at most twice this weighted
46              # sum. Include both endpoints and all copies in the accumulation.
47              if 4*copies*sum(map(int,norms[keep]))*size**2>=2**63:
48                  raise ValueError('row Gram exceeds signed integer bounds')
49              rc=xr[indices][:,keep];ic=xi[indices][:,keep]
50              er=rc*norms[keep];ei=ic*norms[keep]
51              pos=np.ix_(indices,indices)
52              result[0][pos]=er @ rc.T+ei @ ic.T
53              result[1][pos]=ei @ rc.T-er @ ic.T
54          return result
55      difference=np.zeros((2,n,n),np.int64)
56      if raw_pair:
57          if rows!=2: raise ValueError('an unaveraged strip has two rows')
58          difference=gram(coord,0)-gram(coord,1)
59      elif shift is None:
60          # Summing y on each endpoint is the simultaneous y-translation average.
61          # Simultaneous x averaging preserves the resulting matrix identity.
62          for y in range(rows):
63              difference+=gram(coord,y)-gram(coord,(y+1)%rows)
64      else:
65          if rows!=2: raise ValueError('a glide must act on two rows')
66          if n==512:
67              ex,tx=conjugate_rows(act.states,shift)
68          else:
69              d=dims[0]
70              if dims!=(d,)*3 or d not in (2,4): raise ValueError('unsupported row')
71              a,b=np.divmod(act.states,n)
72              tx1=lambda z:(z%d**2)*d+z//d**2
73              v=b
74              for _ in range(shift): v=tx1(v)
75              ex=np.searchsorted(act.states,n*v+a)
76              tx=np.searchsorted(act.states,n*tx1(a)+tx1(b))
77          for p in (np.arange(len(ex)),tx,tx[tx],ex,ex[tx],ex[tx[tx]]):
78              difference+=gram(coord[p],0)-gram(coord[p],1)
79      return int(np.max(np.abs(difference)))
80
81
82  def check_strip_trial(kind,states,acts,top,small,cover):
83      if kind in ('0','1','2'):
84          return exact_row_match(acts[0][2],states[2],2,int(kind))
85      results=[]
86      for l,k in enumerate(kind[-2:]):
87          if k=='t': results.append(exact_row_match(top[0][l],states[2+l],3))
88          elif k=='c': results.append(exact_row_match(cover[0][0],states[2+l],4))
89          else: results.append(exact_row_match(small[0][l],states[2+l],2,int(k)))
90      # A tensor product of equal marginal pairs remains equal after the common
91      # B polarisation flip or independent spin-rotation averages.
92      return max(results)
```

## PROOF: comparison.json
`../comparison.json`  sha256 a5cf93b48afa965c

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
23      }
24    ],
25    "certificates": [
26      {
27        "ED_difference": "18.5678476901260443934380294958828017115592956543",
28        "bound": "-48.0176009318715103934380294958828017115592956543",
29        "exact_bound": "-8447345690000067019323/175921860444160000000",
30        "level": "plaquette",
31        "receipt_sha256": "96073bbc856013dc2b7c9428ba2693ec640cc45991b650e01744392833696113"
32      },
33      {
34        "ED_difference": "1.53666840191836054409925322580222565244866454346",
35        "bound": "-30.9864216436638265440992532258022256524486645435",
36        "exact_bound": "-2682393799648583635357999/86566749478060032000000",
37        "level": "layer-squares",
38        "receipt_sha256": "b801d1f18af6e8af96739b7750de8a2d116f3f5b4314333069f8000336f97d3a"
39      },
40      {
41        "ED_difference": "1.49685526943864758061501347432129322653563089184",
42        "bound": "-30.9466085111841135806150134743212932265356308918",
43        "exact_bound": "-872050927108779843451640516057/28179208290098101616640000000",
44        "level": "mode-squares",
45        "receipt_sha256": "15b9ccf0ae2113034474e1ec35d799ed5ef552126f48b49ede70eca1bb81e7eb"
46      },
47      {
48        "ED_difference": "1.14960529985925411372791581852275548090301187204",
49        "bound": "-30.5993585416047201137279158185227554809030118720",
50        "exact_bound": "-282547947206446099933798589/9233786610993070080000000",
51        "level": "strip-layers",
52        "receipt_sha256": "d9fa594e910e0b0633a128f239f8026ff1e57da94d3b3a54b4f6692bf80f861f"
53      },
54      {
55        "ED_difference": "0.902472908836909397915643921333288531683251751527",
56        "bound": "-30.3522261505823753979156439213332885316832517515",
57        "exact_bound": "-840797938329243807908411479/27701359832979210240000000",
58        "level": "rotation-strips",
59        "receipt_sha256": "04f8ef72256a7886694c59a7737a60541a80d311b7efbfedc2054e2040be0fbf"
60      },
61      {
62        "ED_difference": "0.849927357608141906835379385886670089122535360784",
63        "bound": "-30.2996805993536079068353793858866700891225353608",
64        "exact_bound": "-279780785035677825582101189/9233786610993070080000000",
65        "level": "refined-strips",
66        "receipt_sha256": "5c26b5a0948548cf782c0b4d6dc00cc97a118f618e7c8d9229acb811b714f8c7"
67      },
68      {
69        "ED_difference": "0.817122762873029358313786732798059084757640885912",
70        "bound": "-30.2668760046184953583137867327980590847576408859",
71        "exact_bound": "-838433623224101068719604697/27701359832979210240000000",
72        "level": "adjacent-row-consistency",
73        "receipt_sha256": "40fe6cbbc82d38b662e6809adb0facc3b4d1190da4e91a632aa14ea636f6f498"
74      }
75    ],
76    "complete_shared_row_dimension": 512,
77    "delta_from_previous_bound": "0.0328045947351125485215926530886110043648944748724",
78    "difference": "0.817122762873029358313786732798059084757640885912",
79    "energy_kind": "total",
80    "energy_unit": "J_ref",
81    "full_relaxation_ceiling": "-29.6401230267171384060410131779446863517081922767",
82    "gain_over_plaquette": "17.7507249272530150351242427630847426268016547684",
83    "lambda_value": 1,
84    "minimum_difference_to_ED": "0.190369784971672406041013177944686351708192276708",
85    "model_sha256": "7830f41caddc81d02c7a04516e739e525ec387e6b9a02e334f63984de943ed97",
86    "relative_percent": "2.77463364859283646531850972432909494155334663035",
87    "scope": "global-ground-energy",
88    "shape": [
89      3,
90      3
91    ],
92    "target_excluded_for_this_relaxation": true,
93    "target_met": false,
94    "total_error_goal": "0.000001"
95  }
```
