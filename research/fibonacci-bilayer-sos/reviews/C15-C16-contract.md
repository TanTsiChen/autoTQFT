# Verification packet C15-C16

```json
{
  "id": "C15-C16",
  "created": "2026-11-14T23:30:52",
  "mode": "contract",
  "inputs": {
    "../RESULTS.md": "8adb72a030536329fc0d4a0aac28ffbfe8089e5bda1a56242f45a1ea244da40c",
    "../CONTRACT.md": "3a19f83c06f71c1e85d0dcb1c1c282ff0eee2bb727f3767e66cb1939984d04d9",
    "../rectangular_tori.py": "0b71f098d3dd010b462d513c5b869f51ef96c6bbfc9997f47f7b5fa3a1ff9c4b",
    "../bilayer.py": "11558a4ac0d774662827367e8932b03cd1a7ecc11cf878b777fd982e1c6cc7f7",
    "../gram.py": "5e3010c5da216bcf8c308f5765e2df43f1158e3d51db3fdc1fa768835ad77f1c",
    "../integer_residual.cpp": "a9afe9fb3f036c334323277bc761db61bc4481b1b3fd7cd67ff5fdb124969f49",
    "../../../../autoTQFT-data/work/runs/fibonacci-larger-tori-20261114/short-circumference/3x4/receipt.json": "d3b833a1591762e076bc41e20fcec838ad9e209cfb13f50a086c9516cf724842",
    "../../../../autoTQFT-data/work/runs/fibonacci-larger-tori-20261114/4x4/receipt.json": "5b057c3e67fa4be4dcefdf1bb66aa15634e12c9c6be434d0a76675756ccffa8b"
  },
  "focus": "Assess the larger-torus section of RESULTS.md. Check the physical energy inequalities and arithmetic outside each local block, the twirled variational upper state, and the symmetry dimensions used for feasibility. Decide what follows about total-energy accuracy on each size."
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


Focus: Assess the larger-torus section of RESULTS.md. Check the physical energy inequalities and arithmetic outside each local block, the twirled variational upper state, and the symmetry dimensions used for feasibility. Decide what follows about total-energy accuracy on each size.

## CLAIM: RESULTS.md
`../RESULTS.md`  sha256 8adb72a030536329

```
 1  # Ground energy of the periodic Fibonacci bilayer
 2
 3  For the periodic 3x3 Fibonacci spin-(3/2,1/2) bilayer at lambda=1, the complete-system SOS lower bound is **−29.449753256776** in units of J_ref. The matched numerical ED total energy is −29.449753241745466 (residual 9.3146534380855954e-9). Their absolute difference is **1.5030534 × 10⁻⁸**, meeting both the current 1e-4 target and the earlier 1e-6 target.
 4
 5  An independent physical Rayleigh quotient bounds the other side. The physical ground energy obeys the following interval, rounded outwards.
 6
 7      −29.449753256776 ≤ E₀/J_ref ≤ −29.449753241736711.
 8
 9  The width using the exact Rayleigh quotient is below 1.5040 × 10⁻⁸. The construction reads the Hamiltonian, two integer trial vectors and the reference-layer frames. The ED benchmark enters only the final comparison.
10
11  ## Complete-system SOS
12
13  A single density on all nine rungs gives all of the previous shared-row and six-spin marginal equalities by partial trace. Completing the interlayer Fourier spin squares supplies two reference layer Hamiltonians and a positive remainder. A verified finite-rank lower comparison limits the number of levels below −29.425 to two across all nine momenta. Two disjoint, entirely lower spectral-inclusion intervals exhaust that count. Temple's inequality applied to the lower trial gives the certified rational shift −3681219157097/125000000000. The certificate represents positivity at the complete finite operator-algebra SOS level. Its square root acts on the entire lattice. [Proof and arithmetic enclosures](journal/global-spectral-proof.md).
14
15  ## Ceiling for the preceding local relaxation
16
17  With arbitrary Hermitian multipliers on the 512-dimensional shared row, the 4096-dimensional A marginal and the 64-dimensional B marginal, the preceding local level has optimum at most −29.45013730815144, rounded up. Its total-energy difference to the ED benchmark is at least 0.00038406640597596. The exact physical energy of the positive quadratic correction improves the earlier ceiling of −29.449761594121. This proves that the original local level cannot reach the current 1e-4 target. [Local feasible-family construction](journal/full-hermitian-proof.md) and [sharper local ceiling](journal/global-spectral-proof.md#ceiling-on-the-preceding-local-relaxation).
18
19  The best independently replayed SOS lower certificate at the preceding local level was −30.1258470513068516689. A 17-evaluation unrestricted numerical search attained −30.097246605991245 at that level.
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
33  | Added six disjoint-exchange product multipliers | -30.125848 | 0.676094 |
34  | Complete global state, all nine momenta and the certified spectral count | **-29.449753256776** | **1.5030534 × 10⁻⁸** |
35
36  All table bounds round down. The differences use the exact rationals.
37  The preceding local primal requires agreement of the entire shared row (dimension
38  512), the six A spins (4096) and the six B spins (64), in both directions.
39  The previous constructive search used 29 independent scalar directions after reduction.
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
67  The previous suite of sixteen tests covers the physical Hamiltonian, complete
68  marginal maps, arbitrary complex coherences, pair-product actions and
69  cancellation, charge reductions and the integer Rayleigh contraction.
70
71  The two searches took 134.76 and 213.53 seconds. The first layer-consistent
72  Gram construction and replay took 198.53 and 134.46 seconds. The four-spin
73  refinement took 211.94 and 143.06 seconds. Peak resident memory of the
74  refinement was 11954782208 bytes in construction and 7145701376 bytes in
75  replay. The exact physical trial replay took 7.58 seconds. The scalar ceiling construction and replay took 66.67 and 19.47 seconds. The physical
76  dimension is 8^9. The 17-evaluation full-matrix bundle took 68.97 seconds. The complete ceiling verification took 97.92 seconds and 2,729,852,928 resident bytes on replay. A fresh independent replay of the earlier lower factors took 134.24 seconds. All witnesses were constructed independently of the ED states and energy. Independent specialist review is pending.
77
78  The complete magnetic space has 14,368,844 states. The largest momentum contains 1,596,620. The finite Schur comparison uses 302 to 308 columns per momentum with the entire complement included. Construction of the single-layer frames took about 27 seconds, the first nine-sector assembly about 149 seconds, the integer trial preparation 99 seconds and the first exact residual pass 102 seconds. The final input-to-bound replay took 300.94 seconds, with a peak resident set of 14,492,827,648 bytes. The expanded twenty-test suite also checks finite-rank shorting, Schur inertia, the spectral variance sum, polar error bounds and a direct lattice translation transfer.
79
80  [Machine-readable comparison](comparison.json) · [Model](input/model.json) ·
81  [Retained ED](input/ed_0020.tsv) · [Reproduction](journal/reproduction.md).
82
83  ## Certified physical intervals on 3x4 and 4x4
84
85  Both instances differ from the pinned Hamiltonian only in the two periods. All energies below are total energies in units of J_ref. Endpoints are rounded outwards. The interval width uses the exact rational endpoints.
86
87  | Torus | SOS lower bound | Variational upper bound | Width to six decimals |
88  |---|---:|---:|---:|
89  | 3x4 | −52.993011925 | −45.842265259 | 7.150747 |
90  | 4x4 | −73.013704758 | −61.526274019 | 11.487431 |
91
92  On each plaquette let S and s denote the sums of its four A and B spins. Removing the positive square of √α S + s/(32√α) accounts for the interlayer term S·s/16. The remaining Hamiltonian is a sum of A strips, the entire B layer and a scalar. On 3x4 the four A strips each contain three consecutive rows and wrap around the three-site circumference, with α = 3/176. The bound improves on −54.792148138 obtained with two-column strips. On 4x4 the four A strips each contain two columns and wrap around the four-site circumference, with α = 33/1024. An exact term-by-term sum checks every chirality sign and periodic multiplicity. Integer Gram residuals cover every strip and B-layer momentum block. The physical upper witness is a product of states on disjoint A pieces and all of B. Averaging independently over joint rotations on each piece preserves its internal energy and gives zero expectation for every crossing term.
93
94  The interlayer Fourier coefficient at momentum (2πp/Lx, 2πq/Ly) is cos²(πp/Lx) cos²(πq/Ly). Nine momenta have nonzero coefficients on each torus. For the complete A layer, resolving total spin and both translation momenta gives maximum multiplicities of 21,554 on 3x4 and 3,165,696 on 4x4. One dense complex128 eigenvector matrix for these largest blocks occupies 6.92 GiB and 145.83 TiB respectively. The memory figures concern the reference layer alone. Extending the 3x3 spectral-count proof requires a bound on the number of bilayer levels below a near-ground threshold on each larger torus. The larger-size ED differences are unverified. [Certificate construction, dimension counts and replay](rectangular_tori.py).
```

## CONTEXT: CONTRACT.md
`../CONTRACT.md`  sha256 3a19f83c06f71c1e

```
 1  # Fibonacci spin bilayer SOS contract
 2
 3  ## Problem
 4  Compute independently certified ground-energy lower bounds for the identity-periodic Fibonacci spin-(3/2,1/2) plaquette bilayer, with all eight states per rung, no imposed physical charges and the retained coupling lambda=1. After the completed 3x3 calculation, assess extending the same total-energy accuracy to 3x4 and 4x4.
 5
 6  ## Access and resources
 7  Read the exact model from the autoTQFT example. Construct certificates from the Hamiltonian alone. Count construction and replay work and state the actual operator support or sector dimensions. Any symmetry restriction must cover the full physical ground energy.
 8
 9  ## Comparator
10  Use the retained same-instance ED ground energy in units of J_ref after certificate construction. The active minimum accuracy is 1e-4 in absolute total energy. The stricter 1e-6 benchmark remains recorded for the previous hierarchy.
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
21  - 2026-11-14. Use the full Hermitian multiplier space for all three retained matrix overlap identities. A negative 1e-6 verdict requires an upper certificate on the full relaxation strictly below the target band.
22
23  - 2026-11-14. Continue improving the actual 3x3 SOS lower bound to an absolute total-energy difference of at most 1e-4. Preserve the existing local consistencies on any strengthened level and report any change of hierarchy.
24
25  ## Scope limits
26  The bound concerns finite total energy. No topological-phase or excitation-gap claim is requested.
27
28  ## Amendments
29  - 2026-11-14. The initial request also named 3x4. The follow-up selects 3x3 first and defers 3x4.
30  - 2026-11-14. Continue the matched 3x3 calculation by adding adjacent-strip marginal consistency to the existing relaxation. Determine whether it can reach an absolute total-energy difference of 1e-6 from the retained numerical ED reference.
31  - 2026-11-14. Strengthen the shared-row level by enforcing complete A- and B-layer six-spin marginal consistency in both strip orientations.
32  - 2026-11-14. Run the unrestricted Hermitian relaxation on 3x3 and distinguish a conclusive ceiling for this relaxation from scalar-subspace ceilings.
33  - 2026-11-14. Assess both 3x4 and 4x4 at the same coupling, boundaries and absolute total-energy benchmark. Distinguish a replayable starting bound from evidence of 1e-4 accuracy.
```

## PROOF: rectangular_tori.py
`../rectangular_tori.py`  sha256 0b71f098d3dd010b

```
  1  """Energy certificates for the 3x4 and 4x4 periodic Fibonacci spin bilayers."""
  2  import argparse
  3  from collections import Counter
  4  from fractions import Fraction as F
  5  from functools import cache
  6  from itertools import combinations, product
  7  import json
  8  import math
  9  from pathlib import Path
 10  import time
 11
 12  import numpy as np
 13  from scipy.sparse import coo_matrix
 14  from scipy.sparse.linalg import eigsh
 15
 16  from bilayer import MODEL_SHA, ROOT, clean, matrix, periodic_terms, scalar
 17  from certificate import save, sha
 18  from gram import center, load_kernel, propose_factor, verify_factor
 19
 20
 21   @ cache
 22  def weight_count(weights, n, down):
 23      if down < 0 or down > (len(weights)-1)*n:
 24          return 0
 25      if n == 0:
 26          return 1
 27      return sum(m*weight_count(weights, n-1, down-j) for j,m in enumerate(weights))
 28
 29
 30  def dimensions(lx, ly):
 31      n = lx*ly
 32      group = list(product(range(lx),range(ly)))
 33      orders = [math.lcm(lx//math.gcd(x,lx), ly//math.gcd(y,ly)) for x,y in group]
 34      report = {}
 35      for name, weights in [('bilayer',(1,2,2,2,1)), ('layer_A',(1,1,1,1))]:
 36          down = n*(len(weights)-1)//2
 37          fixed = [[weight_count(weights,n//d,j//d) if j%d==0 else 0 for d in orders]
 38                   for j in range(down+1)]
 39          largest = 0
 40          reconstructed = 0
 41          for kx,ky in group:
 42              phases = [(kx*x*(12//lx)+ky*y*(12//ly))%12 for x,y in group]
 43              prev = 0
 44              for j,row in enumerate(fixed):
 45                  trace = [sum(a*int(tab[t]) for a,t in zip(row,phases))
 46                           for tab in (_COS_R,_COS_S,_SIN_R,_SIN_S)]
 47                  if trace[1:]!=[0,0,0] or trace[0]%(2*n):
 48                      raise ValueError('noninteger multiplicity')
 49                  m = trace[0]//(2*n)
 50                  mult = m-prev
 51                  if mult<0:
 52                      raise ValueError('negative total-spin multiplicity')
 53                  largest = max(largest,mult)
 54                  reconstructed += mult*(n*(len(weights)-1)-2*j+1)
 55                  prev = m
 56          if reconstructed!=sum(weights)**n:
 57              raise ValueError('total-spin components do not exhaust the physical space')
 58          report[name] = dict(full=reconstructed,central=weight_count(weights,n,down),
 59                              largest_momentum=sum(fixed[-1])//n,
 60                              lowest_spin_zero_momentum=(sum(fixed[-1])-sum(fixed[-2]))//n,
 61                              largest_total_spin_momentum=largest)
 62      return report
 63
 64
 65  def instance(lx):
 66      if lx not in (3,4) or sha(ROOT/'input/model.json') != MODEL_SHA:
 67          raise ValueError('unrecognized torus or unpinned template')
 68      model = json.loads((ROOT/'input/model.json').read_bytes())
 69      if (model['instance'] != dict(shape=[3,3],periodic=[True,True],parameters={'p0':1})
 70          or json.loads((ROOT/'input/physical_conditions.json').read_bytes()) != {'charges':[]}):
 71          raise ValueError('unexpected template instance or physical scope')
 72      model['instance']['shape'] = [lx,4]
 73      return model
 74
 75
 76  def remap(terms, mapping):
 77      result = Counter()
 78      for key, value in terms.items():
 79          mapped, sign = scalar(tuple(mapping[i] for i in key))
 80          result[mapped] += sign*value
 81      return clean(result)
 82
 83
 84  def restrict(terms, support):
 85      index = {s:j for j,s in enumerate(support)}
 86      inside = {k:v for k,v in terms.items() if all(i in index for i in k)}
 87      return remap(inside,index)
 88
 89
 90  def supports(lx):
 91      return [tuple((x+dx)%lx+lx*y for dx in (0,1) for y in range(4)) for x in range(lx)]
 92
 93
 94  def lower_supports(lx, patch):
 95      if patch=='2x4':
 96          return supports(lx)
 97      if patch=='3x3' and lx==3:
 98          return [tuple(x+3*((y+j)%4) for j in range(3) for x in range(3)) for y in range(4)]
 99      raise ValueError('unsupported A-layer cluster')
100
101
102  def layer_split(lx, alpha, patch='2x4'):
103      if alpha <= 0:
104          raise ValueError('square coefficient must be positive')
105      h = periodic_terms(instance(lx))
106      bare = [{tuple(i//2 for i in k):v for k,v in h.items() if all(i%2==l for i in k)}
107              for l in (0,1)]
108      corrected = [Counter(terms) for terms in bare]
109      mixed = {k:v for k,v in h.items() if len({i%2 for i in k})==2}
110      cross = Counter()
111      offset = F(0)
112      for x,y in product(range(lx),range(4)):
113          corners = [(x+dx)%lx+lx*((y+dy)%4) for dx,dy in ((0,0),(1,0),(1,1),(0,1))]
114          for i,j in product(corners,repeat=2):
115              cross[tuple(sorted((2*i,2*j+1)))] += F(1,16)
116          for l,(g,s) in enumerate(((alpha,F(3,2)),(1/(1024*alpha),F(1,2)))):
117              for i,j in combinations(corners,2):
118                  corrected[l][tuple(sorted((i,j)))] -= 2*g
119              offset -= 4*g*s*(s+1)
120      if cross != mixed:
121          raise ValueError('plaquette squares do not reconstruct all interlayer terms')
122
123      strips = lower_supports(lx,patch)
124      a = clean(corrected[0])
125      counts = {k:sum(all(i in support for i in k) for support in strips) for k in a}
126      local = restrict({k:v/counts[k] for k,v in a.items()},strips[0])
127      rebuilt = Counter()
128      for support in strips:
129          rebuilt.update(remap(local,support))
130      if clean(rebuilt) != a:
131          raise ValueError('A strips fail to recompose the full corrected layer')
132      # Positivity on the odd/even spin weight nearest zero covers every SU(2) irrep.
133      return bare, (local, clean(corrected[1])), offset, len(h)
134
135
136  # 2 cos(t*pi/6), 2 sin(t*pi/6) in the basis (1,sqrt(3)).
137  _COS_R = np.array([2,0,1,0,-1,0,-2,0,-1,0,1,0])
138  _COS_S = np.array([0,1,0,0,0,-1,0,-1,0,0,0,1])
139  _SIN_R = np.roll(_COS_R,3)
140  _SIN_S = np.roll(_COS_S,3)
141
142
143  def momentum_blocks(act, nx, ny, site_maps):
144      group = list(product(range(nx),range(ny)))
145      strides = np.array([math.prod(act.dims[i+1:]) for i in range(len(act.dims))])
146      digits = act.states[:,None]//strides%np.array(act.dims)
147      perm = []
148      for dst in site_maps:
149          moved = digits @ strides[dst]
150          p = np.searchsorted(act.states,moved)
151          if not np.array_equal(act.states[p],moved):
152              raise ValueError('translation leaves the selected magnetic space')
153          perm.append(p)
154      perm = np.array(perm)
155      if not np.array_equal(perm[0],np.arange(len(digits))):
156          raise ValueError('incorrect identity action')
157      for a,(x,y) in enumerate(group):
158          for b,(u,v) in enumerate(group):
159              c = ((x+u)%nx)*ny+(y+v)%ny
160              if not np.array_equal(perm[a,perm[b]],perm[c]):
161                  raise ValueError('incorrect translation group law')
162      generators = ([ny] if nx>1 else [])+([1] if ny>1 else [])
163      for p in perm[generators]:
164          if (act.kr[p][:,p]-act.kr).nnz or (act.ki[p][:,p]-act.ki).nnz:
165              raise ValueError('inexact translation symmetry')
166      reps = np.flatnonzero(perm.min(axis=0)==np.arange(len(digits)))
167      orbit = np.empty(len(digits),int)
168      shift = np.empty(len(digits),int)
169      sizes = []
170      for o,s in enumerate(reps):
171          members, who = np.unique(perm[:,s],return_index=True)
172          orbit[members],shift[members] = o,who
173          sizes.append(len(members))
174      sizes = np.array(sizes)
175      gs = [op.multiply(act.norm[:,None]).tocoo() for op in (act.kr,act.ki)]
176      covered = 0
177      for kx,ky in group:
178          phase = np.array([(kx*x*(12//nx)+ky*y*(12//ny))%12 for x,y in group])
179          keep = ~np.any((perm[:,reps]==reps)&(phase[:,None]!=0),axis=0)
180          m = int(keep.sum())
181          by_orbit = np.full(len(reps),-1)
182          by_orbit[keep] = np.arange(m)
183          idx, angle = by_orbit[orbit], phase[shift]
184          pieces = []
185          for g in gs:
186              use = (idx[g.row]>=0)&(idx[g.col]>=0)
187              rows,cols = g.row[use],g.col[use]
188              delta = (angle[cols]-angle[rows])%12
189              ij = (idx[rows],idx[cols])
190              pieces.append([coo_matrix((g.data[use]*table[delta],ij),shape=(m,m)).tocsr()
191                             for table in (_COS_R,_COS_S,_SIN_R,_SIN_S)])
192          r,i = pieces
193          parts = (r[0]-i[2],r[1]-i[3],i[0]+r[2],i[1]+r[3])
194          covered += m
195          yield f'{kx}{ky}',parts,2*act.scale,act.norm[reps[keep]]*sizes[keep]
196      if covered != len(digits):
197          raise ValueError('incomplete momentum decomposition')
198
199
200  def component(lx, layer, terms, patch='2x4'):
201      if layer=='A':
202          if patch=='3x3' and lx==3:
203              act = matrix((4,)*9,terms)
204              maps = [[3*(j//3)+(j%3+t)%3 for j in range(9)] for t in range(3)]
205              return act,(3,1,maps)
206          act = matrix((4,)*8,terms)
207          maps = [[4*(j//4)+(j%4+t)%4 for j in range(8)] for t in range(4)]
208          return act,(1,4,maps)
209      act = matrix((2,)*(4*lx),terms)
210      maps = [[(j%lx+x)%lx+lx*((j//lx+y)%4) for j in range(4*lx)]
211              for x,y in product(range(lx),range(4))]
212      return act,(lx,4,maps)
213
214
215  def product_trial(lx, bare):
216      # Each piece is twirled over SU(2) independently. Every omitted pair or
217      # triangle has a one-spin factor with zero mean on one of these pieces.
218      strips = supports(lx)
219      a = [strips[x] for x in range(0,lx-1,2)]
220      if lx%2:
221          a.append(tuple(lx-1+lx*y for y in range(4)))
222      pieces = [(0,s) for s in a]+[(1,tuple(range(4*lx)))]
223      by_site = {2*i+l:p for p,(l,s) in enumerate(pieces) for i in s}
224      h = periodic_terms(instance(lx))
225      if len(by_site)!=8*lx or any(len(set(k))!=len(k) for k in h):
226          raise ValueError('invalid trial partition or repeated spin in a scalar term')
227      for k in h:
228          counts = Counter(by_site[i] for i in k)
229          if len(counts)>1 and 1 not in counts.values():
230              raise ValueError('a crossing product has no zero one-spin factor')
231      for p,(l,s) in enumerate(pieces):
232          if l==0 and p==1 and lx==4:
233              # Both disjoint A strips are translations of the same trial.
234              if restrict(bare[l],s)!=restrict(bare[l],a[0]):
235                  raise ValueError('trial strips differ')
236              continue
237          copies = 2 if lx==4 and l==0 else 1
238          yield f'{"B" if l else "A"}{len(s)}',matrix(((2 if l else 4),)*len(s),restrict(bare[l],s)),copies
239
240
241  def integer_trial(act):
242      h = act.numeric()
243      v0 = np.random.default_rng(3551).standard_normal(h.shape[0])
244      _,v = eigsh(h,k=1,which='SA',v0=v0,tol=1e-10)
245      v = v[:,0]/np.sqrt(act.norm)
246      v *= (1<<20)/np.max(abs(v))
247      return np.rint(np.column_stack((v.real,v.imag))).astype(np.int32)
248
249
250  def rayleigh(act,q):
251      if q.dtype!=np.int32 or q.shape!=(len(act.norm),2):
252          raise ValueError('wrong trial witness')
253      r,i = q[:,0].astype(np.int64),q[:,1].astype(np.int64)
254      row_norm = max(np.asarray((abs(act.kr)+abs(act.ki)).sum(axis=1)).ravel())
255      if int(np.max(np.abs(q.astype(np.int64))))*int(row_norm) >= 2**62:
256          raise ValueError('unsafe integer sparse product')
257      hr,hi = act.kr @ r-act.ki @ i,act.kr @ i+act.ki @ r
258      den,num = 0,0
259      for a,b,c,d,w in zip(r,i,hr,hi,act.norm):
260          den += (int(a)**2+int(b)**2)*int(w)
261          num += (int(a)*int(c)+int(b)*int(d))*int(w)
262      return F(num,den*act.scale)
263
264
265  def run(lx,folder,library,build,alpha=None,patch='2x4'):
266      start = time.monotonic()
267      conditions = ROOT/'input/physical_conditions.json'
268      findings = {}
269      if build:
270          folder.mkdir(exist_ok=False)
271          save(folder/'model.json',instance(lx))
272          problem = dict(template=MODEL_SHA,model=sha(folder/'model.json'),
273               conditions=sha(conditions),energy='total/J_ref',scope='global-ground-energy',
274               shape=[lx,4],alpha=str(alpha))
275          if patch!='2x4':
276              problem['A_patch'] = patch
277          save(folder/'problem.json',problem)
278      problem = json.loads((folder/'problem.json').read_bytes())
279      alpha = F(problem['alpha'])
280      patch = problem.get('A_patch','2x4')
281      expected = dict(template=MODEL_SHA,model=sha(folder/'model.json'),conditions=sha(conditions),
282                      energy='total/J_ref',scope='global-ground-energy',shape=[lx,4],alpha=str(alpha))
283      if patch!='2x4':
284          expected['A_patch'] = patch
285      if (problem!=expected
286          or json.loads((folder/'model.json').read_bytes()) != instance(lx)):
287          raise ValueError('problem does not match independent model and scope')
288      key = sha(folder/'problem.json')
289      cert = ({'problem':key,'lower':{},'upper':{}} if build
290              else json.loads((folder/'certificate.json').read_bytes()))
291      if cert['problem']!=key:
292          raise ValueError('certificate binding mismatch')
293      bare,corrected,offset,term_count = layer_split(lx,alpha,patch)
294      lower,upper = offset,F(0)
295      for layer,terms,copies in zip(('A','B'),corrected,(len(lower_supports(lx,patch)),1)):
296          act,group = component(lx,layer,terms,patch)
297          if build:
298              trial = F(math.floor(float(center(act))*10**7)-4,10**7)
299              cert['lower'][layer] = dict(trial=str(trial),bits=27,factors={})
300          record = cert['lower'][layer]
301          trial,bits = F(record['trial']),record['bits']
302          if bits!=27:
303              raise ValueError('unsupported witness precision')
304          values = []
305          blocks = {}
306          for k,parts,den,w in momentum_blocks(act,*group):
307              print(f'  {layer} momentum {k}, dimension {len(w)}',flush=True)
308              path = folder/f'{layer}-{k}.npz'
309              if build:
310                  np.savez_compressed(path,q=propose_factor(parts,den,w,trial,bits))
311                  record['factors'][k] = sha(path)
312              if sha(path)!=record['factors'][k]:
313                  raise ValueError('changed factor')
314              with np.load(path,allow_pickle=False) as data:
315                  e,details = verify_factor(parts,den,w,trial,bits,library,data['q'])
316              values.append(e)
317              blocks[k] = details
318          if set(record['factors'])!=set(blocks):
319              raise ValueError('incorrect set of block witnesses')
320          findings[layer] = dict(copies=copies,bound=str(min(values)),blocks=blocks)
321          lower += copies*min(values)
322          print(f'{lx}x4 {layer}: {len(blocks)} blocks verified, local lower {float(min(values)):.10f}',flush=True)
323      bounds = {}
324      for tag,act,copies in product_trial(lx,bare):
325          path = folder/f'trial-{tag}.npy'
326          if build:
327              np.save(path,integer_trial(act))
328              cert['upper'][tag] = sha(path)
329          if sha(path)!=cert['upper'][tag]:
330              raise ValueError('changed product trial vector')
331          bound = rayleigh(act,np.load(path,allow_pickle=False))
332          bounds[tag] = dict(copies=copies,energy=str(bound))
333          upper += copies*bound
334      if lower>upper:
335          raise ValueError('inverted physical energy interval')
336      if build:
337          save(folder/'certificate.json',cert)
338      receipt = dict(problem=key,certificate=sha(folder/'certificate.json'),shape=[lx,4],
339                     scope='global-ground-energy',units='total/J_ref',physical_scalar_terms=term_count,
340                     alpha=str(alpha),constant=str(offset),lower=str(lower),upper=str(upper),
341                     lower_components=findings,upper_components=bounds,dimensions=dimensions(lx,4),
342                     transfer_spectrum={str(v):m for v,m in Counter(
343                         a*b for a,b in product(
344                             ((1,F(1,4),F(1,4)) if lx==3 else (1,F(1,2),0,F(1,2))),
345                             (1,F(1,2),0,F(1,2)))).items()})
346      if build:
347          save(folder/'construction.json',receipt)
348      else:
349          if json.loads((folder/'construction.json').read_bytes())!=receipt:
350              raise ValueError('independent replay disagrees with construction')
351          save(folder/'receipt.json',receipt)
352      print(f'{lx}x4 [{float(lower):.10f}, {float(upper):.10f}], {time.monotonic()-start:.2f}s',flush=True)
353
354
355  if __name__=='__main__':
356      p = argparse.ArgumentParser(description=__doc__)
357      p.add_argument('mode',choices=('build','verify'))
358      p.add_argument('lx',type=int,choices=(3,4))
359      p.add_argument('directory',type=Path)
360      p.add_argument('kernel',type=Path)
361      p.add_argument('--alpha',type=F,default=F(33,1024))
362      p.add_argument('--patch',choices=('2x4','3x3'),default='2x4')
363      args = p.parse_args()
364      run(args.lx,args.directory,load_kernel(args.kernel),args.mode=='build',args.alpha,args.patch)
```

## PROOF: bilayer.py
`../bilayer.py`  sha256 11558a4ac0d77466

```
  1  """Exact term and translated-cluster accounting for the pinned 3x3 spin bilayer."""
  2  from collections import Counter
  3  from dataclasses import dataclass
  4  from fractions import Fraction as F
  5  from functools import lru_cache
  6  from hashlib import sha256
  7  from itertools import permutations, product
  8  import json
  9  import math
 10  from pathlib import Path
 11  import numpy as np
 12  from scipy.sparse import coo_matrix, csr_matrix, diags
 13
 14  ROOT = Path(__file__).resolve().parent
 15  MODEL_SHA = '7830f41caddc81d02c7a04516e739e525ec387e6b9a02e334f63984de943ed97'
 16
 17  def number(x):
 18      if type(x) is int:
 19          return F(x)
 20      if set(x) == {'rational'}:
 21          return F(*x['rational'])
 22      if set(x) == {'multiply'}:
 23          return math.prod(map(number, x['multiply']))
 24      if x == {'parameter': 'p0'}:
 25          return F(1)
 26      raise ValueError(x)
 27
 28  def scalar(sites):
 29      """Exchange has two sites. Chirality has three, in antisymmetric order."""
 30      if len(set(sites)) != len(sites):
 31          raise ValueError('a lifted term collapses onto one physical spin')
 32      inversions=sum(a>b for j,a in enumerate(sites) for b in sites[j+1:])
 33      return tuple(sorted(sites)), (-1)**inversions if len(sites)==3 else 1
 34
 35  def site(x, y, layer):
 36      return 2*(x%3+3*(y%3)) + layer
 37
 38  def transform(i, t=(0, 0), rotate=0):
 39      y,x = divmod(i//2, 3)
 40      for _ in range(rotate):
 41          x,y = -y,x
 42      return site(x+t[0], y+t[1], i%2)
 43
 44  def clean(c):
 45      return {k:v for k,v in c.items() if v}
 46
 47  def moved(terms, t=(0, 0), rotate=0):
 48      out=Counter()
 49      for sites,c in terms.items():
 50          key,sign=scalar(tuple(transform(i,t,rotate) for i in sites))
 51          out[key]+=sign*c
 52      return clean(out)
 53
 54  def components(k):
 55      if k==2:
 56          return [(('o'+str(i),)*2, 1) for i in (2,3,4)]
 57      return [(tuple('o'+str(i) for i in order), scalar(order)[1])
 58              for order in permutations((2,3,4))]
 59
 60   @ lru_cache
 61  def physical():
 62      source=(ROOT/'input/model.json').read_bytes()
 63      model=json.loads(source)
 64      if sha256(source).hexdigest()!=MODEL_SHA:
 65          raise ValueError('model bytes differ from the selected git blob')
 66      if (model['instance']!=dict(shape=[3,3],periodic=[True,True],parameters={'p0':1})
 67              or json.loads((ROOT/'input/physical_conditions.json').read_bytes())!={'charges':[]}
 68              or model['reference_order']!={'axes':[1,0],'basis':['b0','b1']}):
 69          raise ValueError('unsupported physical input')
 70      terms=periodic_terms(model)
 71      if any(moved(terms,t)!=terms for t in [(1,0),(0,1)]) or moved(terms,rotate=1)!=terms:
 72          raise ValueError('inexact spatial symmetry')
 73      return terms
 74
 75  def periodic_terms(model):
 76      """Fold the pinned Cartesian templates on the periodic instance's own shape."""
 77      lx,ly=model['instance']['shape']
 78      cart=Counter()
 79      for term in model['terms']:
 80          if term.get('hc',False):
 81              raise ValueError('unexpected generated adjoint')
 82          for p in model['domains'][term['domain']]['patterns']:
 83              for x,y in product(range(lx),range(ly)):
 84                  entries=[]
 85                  for h,op,slot in term['operators']:
 86                      mem=p['members'][slot]
 87                      b=mem['basis']
 88                      if model['assignment'][b]!=h:
 89                          raise ValueError('wrong operator species')
 90                      dx,dy=mem['offset']
 91                      i=2*((x+dx)%lx+lx*((y+dy)%ly))+int(b[1])
 92                      entries.append((i,op))
 93                  cart[tuple(sorted(entries))]+=number(term['coefficient'])
 94      terms={}
 95      recomposed=Counter()
 96      for key in sorted({tuple(i for i,_ in m) for m in cart}):
 97          comp=components(len(key))
 98          c=cart[tuple(zip(key,comp[0][0]))]
 99          if c:
100              terms[key]=c
101          for operators,sign in comp:
102              recomposed[tuple(zip(key,operators))]+=sign*c
103      if clean(cart)!=clean(recomposed):
104          raise ValueError('Cartesian and spin-scalar term maps differ')
105      return terms
106
107  def cluster(support, target, translations=True):
108      """Distribute each coefficient over all translated copies containing it."""
109      support=tuple(sorted(support))
110      shifts=list(product(range(3),repeat=2)) if translations else [(0,0)]
111      local={k:c for k,c in target.items() if set(k)<=set(support)}
112      counts=Counter()
113      rebuilt=Counter()
114      for t in shifts:
115          for k in local:
116              key,_=scalar(tuple(transform(i,t) for i in k))
117              counts[key]+=1
118      local={k:c/counts[k] for k,c in local.items()}
119      for t in shifts:
120          rebuilt.update(moved(local,t))
121      if clean(rebuilt)!=clean(target):
122          raise ValueError('translated clusters fail to reconstruct the target')
123      lookup={i:j for j,i in enumerate(support)}
124      return tuple(2 if i%2 else 4 for i in support), {tuple(lookup[i] for i in k):c for k,c in local.items()}, len(shifts)
125
126  def partition(kind, weight=F(0)):
127      h=physical()
128      if kind in ('plaquette','strip','mixed'):
129          shapes={'plaquette':[(2,2)],'strip':[(3,3)],'mixed':[(3,2),(2,3)]}[kind]
130          parts=[]
131          for widths in shapes:
132              support=[site(x,y,l) for l,n in enumerate(widths)
133                       for x,y in product(range(n),range(2))]
134              parts.append(cluster(support,{k:v/len(shapes) for k,v in h.items()}))
135          return parts,F(0)
136      if kind=='completed-squares':
137          if weight<=0:
138              raise ValueError('square completion requires a positive weight')
139          parts=[]
140          shift=F(0)
141          for l,a in ((0,weight),(1,1/(1024*weight))):
142              s=F(3,2) if l==0 else F(1,2)
143              target=Counter({k:c for k,c in h.items() if all(i%2==l for i in k)})
144              for x,y in product(range(3),repeat=2):
145                  corners=[site(x+dx,y+dy,l) for dx,dy in ((0,0),(1,0),(1,1),(0,1))]
146                  for j,i in enumerate(corners):
147                      for k in corners[j+1:]:
148                          target[tuple(sorted((i,k)))]-=2*a
149                  shift-=4*a*s*(s+1)
150              parts.append(cluster(range(l,18,2),clean(target),False))
151          return parts,shift
152      raise ValueError(kind)
153
154   @ dataclass
155  class Action:
156      # H in an unnormalized basis. Physical H = sqrt(D) K invsqrt(D).
157      kr: csr_matrix
158      ki: csr_matrix
159      norm: np.ndarray
160      scale: int
161      states: np.ndarray
162      dims: tuple
163
164      def numeric(self):
165          d=np.sqrt(self.norm)
166          return ((diags(d) @ (self.kr+1j*self.ki) @ diags(1/d))/self.scale).tocsr()
167
168  def matrix(dims, terms, twice_m=None):
169      max_down=sum(d-1 for d in dims)
170      if twice_m is None:
171          twice_m=max_down%2
172      if (max_down-twice_m)%2:
173          raise ValueError('invalid magnetic weight')
174      down=(max_down-twice_m)//2
175      strides=np.array([math.prod(dims[i+1:]) for i in range(len(dims))])
176      states=np.arange(math.prod(dims))
177      digits=(states[:,None]//strides)%np.array(dims)
178      select=digits.sum(axis=1)==down
179      states=states[select]
180      digits=digits[select].astype(np.int64)
181      norms=np.prod(np.column_stack([[math.comb(d-1,j) for j in col]
182                                    for d,col in zip(dims,digits.T)]),axis=1)
183      n=len(states)
184      scale=4*math.lcm(*(v.denominator for v in terms.values()))
185      rows,cols,real,imag=[],[],[],[]
186      def add(r,c,re,im):
187          rows.append(r)
188          cols.append(c)
189          real.append(re)
190          imag.append(im)
191      index=np.arange(n)
192      diag=np.zeros(n,dtype=np.int64)
193      for sites,coef in terms.items():
194          if len(sites)==4: continue
195          u=int(coef*scale/4)
196          if len(sites)==2:
197              i,j=sites
198              diag+=u*(dims[i]-1-2*digits[:,i])*(dims[j]-1-2*digits[:,j])
199              pairs=[(i,j,None)]
200          else:
201              i,j,k=sites
202              pairs=[(i,j,k),(j,k,i),(k,i,j)]
203          for i,j,k in pairs:
204              for left,right,sign in ((i,j,1),(j,i,-1)):
205                  # J+ e_b=(d-b)e_(b-1), J- e_b=(b+1)e_(b+1).
206                  mask=(digits[:,left]>0)&(digits[:,right]<dims[right]-1)
207                  src=index[mask]
208                  amp=u*(dims[left]-digits[src,left])*(digits[src,right]+1)
209                  dest=np.searchsorted(states,states[src]-strides[left]+strides[right])
210                  zeros=np.zeros_like(amp)
211                  if k is None:
212                      add(dest,src,2*amp,zeros)
213                  else:
214                      add(dest,src,zeros,sign*amp*(dims[k]-1-2*digits[src,k]))
215      add(index,index,diag,np.zeros_like(diag))
216      rc=(np.concatenate(rows),np.concatenate(cols))
217      def sparse(vals):
218          a=coo_matrix((np.concatenate(vals),rc),shape=(n,n)).tocsr()
219          a.eliminate_zeros()
220          return a
221      kr,ki=sparse(real),sparse(imag)
222      four=[k for k in terms if len(k)==4]
223      if four:
224          # Each four-spin term is the product of two commuting disjoint pair
225          # exchanges. Their integral-basis actions at unit coefficient have scale 4.
226          # Rebase all terms to denominator 16 times the common coefficient multiple.
227          kr=kr*4;ki=ki*4;scale*=4
228          pairs={}
229          for i,j,k,l in four:
230              a,b=(i,j),(k,l)
231              if len({i,j,k,l})!=4: raise ValueError('pair factors must be disjoint')
232              for key in (a,b):
233                  if key not in pairs:
234                      act=matrix(dims,{key:F(1)},twice_m)
235                      if act.scale!=4 or act.ki.nnz: raise ValueError('unexpected pair action')
236                      pairs[key]=act.kr
237              coef=terms[(i,j,k,l)]*scale/16
238              if coef.denominator!=1: raise ValueError('noninteger product-action coefficient')
239              kr=kr+(pairs[a] @ pairs[b])*int(coef)
240          kr.eliminate_zeros()
241      gramr=kr.multiply(norms[:,None]).tocsr()
242      grami=ki.multiply(norms[:,None]).tocsr()
243      if (gramr-gramr.T).nnz or (grami+grami.T).nnz:
244          raise ValueError('exact Hermiticity failed')
245      return Action(kr,ki,norms,scale,states,tuple(dims))
246
```

## PROOF: gram.py
`../gram.py`  sha256 5e3010c5da216bcf

```
  1  """Rigorous block PSD by integer Cholesky residual, with layer translation characters."""
  2  import ctypes
  3  import math
  4  from fractions import Fraction as F
  5  from itertools import product
  6  from pathlib import Path
  7  import numpy as np
  8  from scipy.linalg import cholesky
  9  from scipy.sparse import coo_matrix, diags
 10  from scipy.sparse.linalg import eigsh
 11  from bilayer import transform, ROOT
 12
 13  def characters(act):
 14      """Represent momentum by an unnormalised orbit sum in Q(zeta_3).
 15      Each configuration is stored once, with its exact translation and stabilizer.
 16      """
 17      states=act.states
 18      n=len(states)
 19      dims=act.dims
 20      strip=dims==(4,2)*6
 21      if not strip and (len(dims)!=9 or len(set(dims))!=1):
 22          raise ValueError('unrecognized translational cluster')
 23      powers=np.array([math.prod(dims[j+1:]) for j in range(len(dims))],dtype=np.int64)
 24      digits=states[:,None]//powers%np.array(dims)
 25      trans=[(dx,0) for dx in range(3)] if strip else list(product(range(3),repeat=2))
 26      perm=[]
 27      for t in trans:
 28          if strip:
 29              dst=[6*(j//6)+2*((j//2+t[0])%3)+j%2 for j in range(12)]
 30          else:
 31              dst=[transform(2*j,t)//2 for j in range(9)]
 32          moved=digits @ powers[dst]
 33          indices=np.searchsorted(states,moved)
 34          if not np.array_equal(states[indices],moved):
 35              raise ValueError('translation leaves the selected weight space')
 36          perm.append(indices)
 37      perm=np.array(perm)
 38      if not np.all(perm[0]==np.arange(n)):
 39          raise ValueError('identity permutation')
 40      for a,t in enumerate(trans):
 41          for b,u in enumerate(trans):
 42              c=trans.index(tuple((i+j)%3 for i,j in zip(t,u)))
 43              if not np.array_equal(perm[a,perm[b]],perm[c]):
 44                  raise ValueError('incorrect permutation action')
 45      for p in ([perm[1]] if strip else [perm[1],perm[3]]):
 46          if (act.kr[p][:,p]-act.kr).nnz or (act.ki[p][:,p]-act.ki).nnz:
 47              raise ValueError('layer translations do not commute with the exact operator')
 48      reps=np.flatnonzero(perm.min(axis=0)==np.arange(n))
 49      orbit=np.empty(n,dtype=int)
 50      arg=np.empty(n,dtype=int)
 51      sizes=[]
 52      for o,rep in enumerate(reps):
 53          members,indices=np.unique(perm[:,rep],return_index=True)
 54          sizes.append(len(members))
 55          orbit[members]=o
 56          arg[members]=indices
 57      sizes=np.array(sizes)
 58      counts=0
 59      for kx,ky in trans:
 60          phases=np.array([(kx*x+ky*y)%3 for x,y in trans])
 61          keep=~np.any((perm[:,reps]==reps[None,:])&(phases[:,None]!=0),axis=0)
 62          lookup=np.full(len(reps),-1)
 63          lookup[keep]=np.arange(sum(keep))
 64          idx=lookup[orbit]
 65          selected=reps[keep]
 66          m=len(selected)
 67          counts+=m
 68          re,im=[],[]
 69          # U has entries omega^phase, with D giving the product-basis metric.
 70          # Store a+b*sqrt(3) for each real/imaginary component, with scale 2.
 71          phase=phases[arg]
 72          for mat in (act.kr,act.ki):
 73              g=mat.multiply(act.norm[:,None]).tocoo()
 74              use=(idx[g.row]>=0)&(idx[g.col]>=0)
 75              rr,cc=g.row[use],g.col[use]
 76              pq=(idx[rr],idx[cc])
 77              z=g.data[use]
 78              dp=(phase[cc]-phase[rr])%3
 79              re.append(coo_matrix((z*np.where(dp==0,2,-1),pq),shape=(m,m)).tocsr())
 80              im.append(coo_matrix((z*np.where(dp==0,0,np.where(dp==1,1,-1)),pq),shape=(m,m)).tocsr())
 81          yield (kx,ky), (re[0],-im[1],re[1],im[0]), 2*act.scale,act.norm[selected]*sizes[keep]
 82      if counts!=n:
 83          raise ValueError('translation characters are incomplete')
 84
 85  def blocks(act,layer):
 86      if layer:
 87          yield from characters(act)
 88      else:
 89          yield (0,0),(act.kr.multiply(act.norm[:,None]).tocsr(),None,
 90                       act.ki.multiply(act.norm[:,None]).tocsr(),None),act.scale,act.norm
 91
 92  def center(act):
 93      h=act.numeric()
 94      v0=np.random.default_rng(433).standard_normal(h.shape[0])
 95      return eigsh(h,k=1,which='SA',return_eigenvectors=False,tol=1e-11,v0=v0)[0]
 96
 97  def approx(parts):
 98      a,b,c,d=parts
 99      out=(a+1j*c).astype(complex)
100      if b is not None:
101          out+=(b+1j*d)*np.sqrt(3.)
102      return out
103
104  def dyadic(parts,den,w,e,bits):
105      """Exact floors of scaled entries; input and eigenvalue shift remain rational."""
106      m=len(w)
107      q=1<<bits
108      # Positive rational diagonal congruence normalizes the unnormalized orbit Gram.
109      div=np.array([1<<((int(n).bit_length()-1)//2) for n in w])
110      # Gershgorin budget for directed rounding of both complex components.
111      # We only round lower-triangle entries and reflect them.
112      out=np.zeros((m,m,2),np.int64)
113      counts=np.zeros(m,np.int64)
114      root=math.isqrt(3<<160)
115      a,b,c,d=parts
116      for j,(u,v) in enumerate([(a,b),(c,d)]):
117          if v is not None and (v-((-1)**j)*v.T).nnz:
118              raise ValueError('radical part violates Hermiticity')
119          if (u-((-1)**j)*u.T).nnz:
120              raise ValueError('rational part violates Hermiticity')
121          u=u.tocoo()
122          vv={}
123          if v is not None:
124              co=v.tocoo()
125              vv={(int(i),int(k)):int(z) for i,k,z in zip(co.row,co.col,co.data) if i>=k and z}
126          uu={(int(i),int(k)):int(z) for i,k,z in zip(u.row,u.col,u.data) if i>=k and z}
127          keys=set(uu)|set(vv)
128          if j==0:
129              keys.update((i,i) for i in range(m))
130          for i,k in keys:
131              p,r=uu.get((i,k),0),vv.get((i,k),0)
132              # sqrt(3) in [root,root+1]/2^80. Include the lower endpoint.
133              divik=int(div[i])*int(div[k])
134              low=(p*(1<<80)+r*(root+(r<0)))*e.denominator
135              high=low+abs(r)*e.denominator
136              if i==k and j==0:
137                  low-=int(w[i])*e.numerator*den*(1<<80)
138                  high-=int(w[i])*e.numerator*den*(1<<80)
139              base=den*divik*e.denominator*(1<<80)
140              z=(low*q)//base
141              spread=(high*q-z*base+base-1)//base
142              if abs(z)>=2**62:
143                  raise ValueError('dyadic target exceeds integer capacity')
144              out[i,k,j]=z
145              out[k,i,j]=z*((-1)**j)
146              counts[i]+=spread
147              if i!=k:
148                  counts[k]+=spread
149      return out,counts,div
150
151  def verify_factor(parts,den,w,trial,b,library,packed):
152      target,unc,div=dyadic(parts,den,w,trial,2*b)
153      n=len(w)
154      if packed.dtype not in [np.dtype('int32'),np.dtype('int64')] or packed.shape!=(n*(n+1)//2,2):
155          raise ValueError('incomplete Gaussian integer triangular witness')
156      lower=np.zeros((n,n,2),dtype=np.int64)
157      lower[np.tril_indices(n)]=packed
158      res=library(n,target.ctypes.data,lower.ctypes.data)
159      if res<0:
160          raise ValueError('integer residual exceeds checked range')
161      residual=F(int(res)+int(np.max(unc)),1<<(2*b))
162      metric=min(F(int(n),int(f)**2) for n,f in zip(w,div))
163      eff=trial-residual/metric
164      return eff,dict(dimension=n,bits=b,integer_residual=int(res),
165                      enclosure_units=int(np.max(unc)),norm_floor=str(metric),
166                      trial=str(trial),effective=str(eff))
167
168  def propose_factor(parts,den,w,trial,b=27):
169      target,_,_=dyadic(parts,den,w,trial,2*b)
170      numeric=(target[:,:,0]+1j*target[:,:,1])/(1<<(2*b))
171      factor=cholesky(numeric,lower=True,check_finite=False)[np.tril_indices(len(w))]
172      values=np.stack([np.rint(factor.real*(1<<b)),np.rint(factor.imag*(1<<b))],axis=1)
173      if np.max(np.abs(values))>=2**46:
174          raise ValueError('proposed witness exceeds available integer range')
175      return values.astype(np.int32 if np.max(np.abs(values))<2**31 else np.int64)
176
177  def load_kernel(path):
178      lib=ctypes.CDLL(str(Path(path).resolve()))
179      f=lib.exact_residual
180      f.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
181      f.restype=ctypes.c_double
182      return f
183
```

## PROOF: integer_residual.cpp
`../integer_residual.cpp`  sha256 a9afe9fb3f036c33

```
 1  // Exact residual of a dyadic triangular Gram. Both computational paths
 2  // perform identical signed Gaussian-integer dot products.
 3  #include <algorithm>
 4  #include <cstdint>
 5  #include <vector>
 6  #include <thread>
 7  #include <atomic>
 8
 9  using wide=__int128_t;
10  struct gaussian { int64_t re, im; };
11  static wide mag(wide a) { return a<0 ? -a : a; }
12  static constexpr int workers=5;
13
14  extern "C" double exact_residual(int n, const gaussian* target, const gaussian* lower) {
15      if(n<1 || n>12000) return -1;
16      wide maximum=0;
17      for(size_t k=0;k<size_t(n)*n;++k){
18          maximum=std::max(maximum,std::max(mag(lower[k].re),mag(lower[k].im)));
19      }
20      // For the wide branch all row accumulators fit: 4 n² 2^92 + 2 n 2^63 < 2^124.
21      if(maximum >= (wide(1)<<46)) return -1;
22      const bool fast=maximum < (wide(1)<<30);
23      // Each length-four chunk of one real-real dot fits signed int64.
24      std::atomic<int> next{0};
25      std::vector<std::vector<wide>> sums(workers,std::vector<wide>(n));
26      auto scan=[&](int worker){
27          for(int i=next.fetch_add(1);i<n;i=next.fetch_add(1)){
28              const gaussian* a=lower+size_t(i)*n;
29              for(int j=0;j<=i;++j){
30                  const gaussian* b=lower+size_t(j)*n;
31                  wide re=target[size_t(i)*n+j].re,im=target[size_t(i)*n+j].im;
32                  int k=0;
33                  if(fast){
34                      for(;k+3<=j;k+=4){
35                          int64_t rr=0,ii=0,ir=0,ri=0;
36                          for(int t=0;t<4;++t){
37                              rr+=a[k+t].re*b[k+t].re; ii+=a[k+t].im*b[k+t].im;
38                              ir+=a[k+t].im*b[k+t].re; ri+=a[k+t].re*b[k+t].im;
39                          }
40                          re-=wide(rr)+ii;im-=wide(ir)-ri;
41                      }
42                  }
43                  for(;k<=j;++k){
44                      re-=wide(a[k].re)*b[k].re+wide(a[k].im)*b[k].im;
45                      im-=wide(a[k].im)*b[k].re-wide(a[k].re)*b[k].im;
46                  }
47                  wide err=mag(re)+mag(im);
48                  sums[worker][i]+=err;
49                  if(i!=j) sums[worker][j]+=err;
50              }
51          }
52      };
53      std::vector<std::thread> pool;
54      for(int w=1;w<workers;++w) pool.emplace_back(scan,w);
55      scan(0);
56      for(auto& t:pool) t.join();
57      wide worst=0;
58      for(int i=0;i<n;++i){
59          wide s=0;for(int w=0;w<workers;++w) s+=sums[w][i];
60          worst=std::max(worst,s);
61      }
62      return worst <= (wide(1)<<52) ? static_cast<double>(worst) : -1;
63  }
```

## PROOF: receipt.json
`../../../../autoTQFT-data/work/runs/fibonacci-larger-tori-20261114/short-circumference/3x4/receipt.json`  sha256 d3b833a1591762e0

```
  1  {
  2    "alpha": "3/176",
  3    "certificate": "13d4a886e33475e6021fb06af62dea9611b3ff05e5f5657bff71c241e4b6e94b",
  4    "constant": "-903/176",
  5    "dimensions": {
  6      "bilayer": {
  7        "central": 6394017436,
  8        "full": 68719476736,
  9        "largest_momentum": 532837756,
 10        "largest_total_spin_momentum": 74982620,
 11        "lowest_spin_zero_momentum": 14011136
 12      },
 13      "layer_A": {
 14        "central": 1703636,
 15        "full": 16777216,
 16        "largest_momentum": 142026,
 17        "largest_total_spin_momentum": 21554,
 18        "lowest_spin_zero_momentum": 4460
 19      }
 20    },
 21    "lower": "-897097967304645062372866931/16928608786820628480000000",
 22    "lower_components": {
 23      "A": {
 24        "blocks": {
 25          "00": {
 26            "bits": 27,
 27            "dimension": 10092,
 28            "effective": "-16771950915743508288539/1690756825743360000000",
 29            "enclosure_units": 91,
 30            "integer_residual": 2739249583884,
 31            "norm_floor": "19683/16384",
 32            "trial": "-6199789/625000"
 33          },
 34          "10": {
 35            "bits": 27,
 36            "dimension": 10092,
 37            "effective": "-931775108929699501273/93930934763520000000",
 38            "enclosure_units": 96,
 39            "integer_residual": 2752625469738,
 40            "norm_floor": "19683/16384",
 41            "trial": "-6199789/625000"
 42          },
 43          "20": {
 44            "bits": 27,
 45            "dimension": 10092,
 46            "effective": "-4192987075134112794791/422689206435840000000",
 47            "enclosure_units": 96,
 48            "integer_residual": 2705774933548,
 49            "norm_floor": "19683/16384",
 50            "trial": "-6199789/625000"
 51          }
 52        },
 53        "bound": "-931775108929699501273/93930934763520000000",
 54        "copies": 4
 55      },
 56      "B": {
 57        "blocks": {
 58          "00": {
 59            "bits": 27,
 60            "dimension": 80,
 61            "effective": "-1439598777609966815991/175921860444160000000",
 62            "enclosure_units": 1,
 63            "integer_residual": 27574983063,
 64            "norm_floor": "1",
 65            "trial": "-81831701/10000000"
 66          },
 67          "01": {
 68            "bits": 27,
 69            "dimension": 76,
 70            "effective": "-11516790189741137262303/1407374883553280000000",
 71            "enclosure_units": 1,
 72            "integer_residual": 27176409018,
 73            "norm_floor": "1",
 74            "trial": "-81831701/10000000"
 75          },
 76          "02": {
 77            "bits": 27,
 78            "dimension": 80,
 79            "effective": "-5758395189259128123339/703687441776640000000",
 80            "enclosure_units": 1,
 81            "integer_residual": 29592756141,
 82            "norm_floor": "1",
 83            "trial": "-81831701/10000000"
 84          },
 85          "03": {
 86            "bits": 27,
 87            "dimension": 76,
 88            "effective": "-11516790198087510231053/1407374883553280000000",
 89            "enclosure_units": 1,
 90            "integer_residual": 27283242592,
 91            "norm_floor": "1",
 92            "trial": "-81831701/10000000"
 93          },
 94          "10": {
 95            "bits": 27,
 96            "dimension": 78,
 97            "effective": "-17275184212371303432517/2111062325329920000000",
 98            "enclosure_units": 31,
 99            "integer_residual": 27039936346,
100            "norm_floor": "3/2",
101            "trial": "-81831701/10000000"
102          },
103          "11": {
104            "bits": 27,
105            "dimension": 75,
106            "effective": "-34550366423245860068159/4222124650659840000000",
107            "enclosure_units": 32,
108            "integer_residual": 28460714363,
109            "norm_floor": "3",
110            "trial": "-81831701/10000000"
111          },
112          "12": {
113            "bits": 27,
114            "dimension": 78,
115            "effective": "-5758394783292062967089/703687441776640000000",
116            "enclosure_units": 32,
117            "integer_residual": 28799998879,
118            "norm_floor": "3/2",
119            "trial": "-81831701/10000000"
120          },
121          "13": {
122            "bits": 27,
123            "dimension": 75,
124            "effective": "-269924736535747640303/32985348833280000000",
125            "enclosure_units": 32,
126            "integer_residual": 26583336288,
127            "norm_floor": "3",
128            "trial": "-81831701/10000000"
129          },
130          "20": {
131            "bits": 27,
132            "dimension": 78,
133            "effective": "-8637592144707033005321/1055531162664960000000",
134            "enclosure_units": 31,
135            "integer_residual": 28026083707,
136            "norm_floor": "3/2",
137            "trial": "-81831701/10000000"
138          },
139          "21": {
140            "bits": 27,
141            "dimension": 75,
142            "effective": "-34550366331436170068159/4222124650659840000000",
143            "enclosure_units": 32,
144            "integer_residual": 27285550331,
145            "norm_floor": "3",
146            "trial": "-81831701/10000000"
147          },
148          "22": {
149            "bits": 27,
150            "dimension": 78,
151            "effective": "-5758394793559288592089/703687441776640000000",
152            "enclosure_units": 32,
153            "integer_residual": 29194260343,
154            "norm_floor": "3/2",
155            "trial": "-81831701/10000000"
156          },
157          "23": {
158            "bits": 27,
159            "dimension": 75,
160            "effective": "-5758394407885743748339/703687441776640000000",
161            "enclosure_units": 32,
162            "integer_residual": 28768792474,
163            "norm_floor": "3",
164            "trial": "-81831701/10000000"
165          }
166        },
167        "bound": "-5758395189259128123339/703687441776640000000",
168        "copies": 1
169      }
170    },
171    "physical_scalar_terms": 276,
172    "problem": "77603a228e9cfbb3214cba62ca92d6827a26e80d923f9ca197b1786cfb201aa7",
173    "scope": "global-ground-energy",
174    "shape": [
175      3,
176      4
177    ],
178    "transfer_spectrum": {
179      "0": 3,
180      "1": 1,
181      "1/2": 2,
182      "1/4": 2,
183      "1/8": 4
184    },
185    "units": "total/J_ref",
186    "upper": "-1089916476420444856308393416849294483438/23775362544722327874384498485624385193",
187    "upper_components": {
188      "A4": {
189        "copies": 1,
190        "energy": "-15393187954671/1282765662895"
191      },
192      "A8": {
193        "copies": 1,
194        "energy": "-362499092790221/14757741218905"
195      },
196      "B12": {
197        "copies": 1,
198        "energy": "-291339009279576/31397852143207"
199      }
200    }
201  }
```

## PROOF: receipt.json
`../../../../autoTQFT-data/work/runs/fibonacci-larger-tori-20261114/4x4/receipt.json`  sha256 5b057c3e67fa4be4

```
  1  {
  2    "alpha": "33/1024",
  3    "certificate": "32fbb6e31308c91d7c124555c9bcc420a71114a3d16a159676c122a1ce8fa626",
  4    "constant": "-6469/704",
  5    "dimensions": {
  6      "bilayer": {
  7        "central": 22741538394694,
  8        "full": 281474976710656,
  9        "largest_momentum": 1421346506710,
 10        "largest_total_spin_momentum": 172391838847,
 11        "lowest_spin_zero_momentum": 28411357776
 12      },
 13      "layer_A": {
 14        "central": 379061020,
 15        "full": 4294967296,
 16        "largest_momentum": 23692864,
 17        "largest_total_spin_momentum": 3165696,
 18        "lowest_spin_zero_momentum": 562562
 19      }
 20    },
 21    "lower": "-1130334196546607427687299/15481123719086080000000",
 22    "lower_components": {
 23      "A": {
 24        "blocks": {
 25          "00": {
 26            "bits": 27,
 27            "dimension": 2036,
 28            "effective": "-1149620431390798500431/87960930222080000000",
 29            "enclosure_units": 32,
 30            "integer_residual": 683511279248,
 31            "norm_floor": "1",
 32            "trial": "-32674083/2500000"
 33          },
 34          "01": {
 35            "bits": 27,
 36            "dimension": 2012,
 37            "effective": "-18393926840143502335021/1407374883553280000000",
 38            "enclosure_units": 32,
 39            "integer_residual": 682716280545,
 40            "norm_floor": "1",
 41            "trial": "-32674083/2500000"
 42          },
 43          "02": {
 44            "bits": 27,
 45            "dimension": 2032,
 46            "effective": "-9196963182670716362823/703687441776640000000",
 47            "enclosure_units": 32,
 48            "integer_residual": 676638814054,
 49            "norm_floor": "1",
 50            "trial": "-32674083/2500000"
 51          },
 52          "03": {
 53            "bits": 27,
 54            "dimension": 2012,
 55            "effective": "-18393926335666517178771/1407374883553280000000",
 56            "enclosure_units": 32,
 57            "integer_residual": 676258975135,
 58            "norm_floor": "1",
 59            "trial": "-32674083/2500000"
 60          }
 61        },
 62        "bound": "-1149620431390798500431/87960930222080000000",
 63        "copies": 4
 64      },
 65      "B": {
 66        "blocks": {
 67          "00": {
 68            "bits": 27,
 69            "dimension": 822,
 70            "effective": "-129997523208997312461/11258999068426240000",
 71            "enclosure_units": 41,
 72            "integer_residual": 215684047092,
 73            "norm_floor": "1",
 74            "trial": "-923687/80000"
 75          },
 76          "01": {
 77            "bits": 27,
 78            "dimension": 800,
 79            "effective": "-16249688586137607417/1407374883553280000",
 80            "enclosure_units": 41,
 81            "integer_residual": 192452212767,
 82            "norm_floor": "1",
 83            "trial": "-923687/80000"
 84          },
 85          "02": {
 86            "bits": 27,
 87            "dimension": 816,
 88            "effective": "-129997522832490817461/11258999068426240000",
 89            "enclosure_units": 41,
 90            "integer_residual": 215081636700,
 91            "norm_floor": "1",
 92            "trial": "-923687/80000"
 93          },
 94          "03": {
 95            "bits": 27,
 96            "dimension": 800,
 97            "effective": "-32499378040293481709/2814749767106560000",
 98            "enclosure_units": 41,
 99            "integer_residual": 198007529675,
100            "norm_floor": "1",
101            "trial": "-923687/80000"
102          },
103          "10": {
104            "bits": 27,
105            "dimension": 800,
106            "effective": "-129997520179416698711/11258999068426240000",
107            "enclosure_units": 41,
108            "integer_residual": 210836718110,
109            "norm_floor": "1",
110            "trial": "-923687/80000"
111          },
112          "11": {
113            "bits": 27,
114            "dimension": 800,
115            "effective": "-129997520335630024961/11258999068426240000",
116            "enclosure_units": 41,
117            "integer_residual": 211086659432,
118            "norm_floor": "1",
119            "trial": "-923687/80000"
120          },
121          "12": {
122            "bits": 27,
123            "dimension": 800,
124            "effective": "-129997523575444922461/11258999068426240000",
125            "enclosure_units": 41,
126            "integer_residual": 216270363268,
127            "norm_floor": "1",
128            "trial": "-923687/80000"
129          },
130          "13": {
131            "bits": 27,
132            "dimension": 800,
133            "effective": "-8124844825294186521/703687441776640000",
134            "enclosure_units": 41,
135            "integer_residual": 206077182567,
136            "norm_floor": "1",
137            "trial": "-923687/80000"
138          },
139          "20": {
140            "bits": 27,
141            "dimension": 816,
142            "effective": "-64998761168146865293/5629499534213120000",
143            "enclosure_units": 41,
144            "integer_residual": 214287721361,
145            "norm_floor": "1",
146            "trial": "-923687/80000"
147          },
148          "21": {
149            "bits": 27,
150            "dimension": 800,
151            "effective": "-129997513612988766211/11258999068426240000",
152            "enclosure_units": 41,
153            "integer_residual": 200330433418,
154            "norm_floor": "1",
155            "trial": "-923687/80000"
156          },
157          "22": {
158            "bits": 27,
159            "dimension": 816,
160            "effective": "-129997526142419202461/11258999068426240000",
161            "enclosure_units": 41,
162            "integer_residual": 220377522116,
163            "norm_floor": "1",
164            "trial": "-923687/80000"
165          },
166          "23": {
167            "bits": 27,
168            "dimension": 800,
169            "effective": "-64998756994717099043/5629499534213120000",
170            "enclosure_units": 41,
171            "integer_residual": 200932746109,
172            "norm_floor": "1",
173            "trial": "-923687/80000"
174          },
175          "30": {
176            "bits": 27,
177            "dimension": 800,
178            "effective": "-16249690253863497417/1407374883553280000",
179            "enclosure_units": 41,
180            "integer_residual": 213799104159,
181            "norm_floor": "1",
182            "trial": "-923687/80000"
183          },
184          "31": {
185            "bits": 27,
186            "dimension": 800,
187            "effective": "-8124844848438620271/703687441776640000",
188            "enclosure_units": 41,
189            "integer_residual": 206669680071,
190            "norm_floor": "1",
191            "trial": "-923687/80000"
192          },
193          "32": {
194            "bits": 27,
195            "dimension": 800,
196            "effective": "-129997521733257224961/11258999068426240000",
197            "enclosure_units": 41,
198            "integer_residual": 213322862952,
199            "norm_floor": "1",
200            "trial": "-923687/80000"
201          },
202          "33": {
203            "bits": 27,
204            "dimension": 800,
205            "effective": "-129997518962299702461/11258999068426240000",
206            "enclosure_units": 41,
207            "integer_residual": 208889330916,
208            "norm_floor": "1",
209            "trial": "-923687/80000"
210          }
211        },
212        "bound": "-129997526142419202461/11258999068426240000",
213        "copies": 1
214      }
215    },
216    "physical_scalar_terms": 368,
217    "problem": "e1cf81c754d4b7d166a70bb157e525bed5b60a48314d1a5e84b00759de55e797",
218    "scope": "global-ground-energy",
219    "shape": [
220      4,
221      4
222    ],
223    "transfer_spectrum": {
224      "0": 7,
225      "1": 1,
226      "1/2": 4,
227      "1/4": 4
228    },
229    "units": "total/J_ref",
230    "upper": "-22314117683421036217982369558/362676239364946273688282795",
231    "upper_components": {
232      "A8": {
233        "copies": 2,
234        "energy": "-362499092790221/14757741218905"
235      },
236      "B16": {
237        "copies": 1,
238        "energy": "-304725086860104/24575321791139"
239      }
240    }
241  }
```
