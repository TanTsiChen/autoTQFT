# Verification packet C11

```json
{
  "id": "C11",
  "created": "2026-11-14T16:13:18",
  "mode": "contract",
  "inputs": {
    "../RESULTS.md": "3c84e680ed905f4a0f324b95ef3b99ed4d01bb887ab06a6e00fa78ff15586f46",
    "../CONTRACT.md": "1984a54ef6b8bb5e9c4b1e516d250cc63b6f6a35a729db0cfdc5bb7cfb979ae9",
    "../tangent_certificate.py": "9d5bea59b9f7311bec0da526e8d60837a097111eebe41298442e5446125a21cc",
    "../../../../autoTQFT-data/work/runs/fibonacci-full-hermitian-20261114/full-ceiling/receipt.json": "246e5a1860403bf8dadce6116b76a37079ec60afe103b724c9613a5c47660711",
    "../journal/full-hermitian-proof.md": "8eeee0d1252bee30b9c1d202bea25434c1a4ea35c5032752c726868cd0ed5161"
  },
  "focus": "Does the repaired primal family obey the complete Hermitian matrix identities, the scalar redistribution and positivity at all six supports, and does its verified energy exclude the stated total-energy threshold?"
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


Focus: Does the repaired primal family obey the complete Hermitian matrix identities, the scalar redistribution and positivity at all six supports, and does its verified energy exclude the stated total-energy threshold?

## CLAIM: RESULTS.md
`../RESULTS.md`  sha256 3c84e680ed905f4a

```
 1  # Ground energy of the 3 by 3 Fibonacci bilayer
 2
 3  For the periodic 3x3 Fibonacci spin-(3/2,1/2) bilayer at lambda=1, complete Hermitian multipliers on the shared row and both six-spin layer marginals cannot bring the SOS lower bound within 1e-6 of the retained numerical ED total energy. Let L be the best lower bound in this relaxation. The certified interval, rounded outwards in units of J_ref, is
 4
 5      −30.125847052 ≤ L ≤ −29.449761594121.
 6
 7  The ED energy is −29.449753241745466. Subtraction using the exact upper certificate gives ED − L ≥ 0.000008352375606216. The margin beyond the requested tolerance is at least 0.000007352375606216. The certificate bounds L independently of ED. The comparison uses the reported ED value, whose lowest-state residual is 9.3146534380855954e-9.
 8
 9  ## Full Hermitian multipliers
10
11  The unrestricted numerical bundle search reached −30.097246605991245 after 17 oracle evaluations. The highest independently replayed SOS lower certificate is −46362607191197044547183873/1538964435165511680000000, or −30.1258470513068516689. The latter gives an ED difference of 0.676093809561386. The numerical proposal has no replayed Gram factor.
12
13  The upper certificate gives a rational bound on the energy of a positive, fully compatible family of local states. A physical trial at −29.449753218389378 supplies the parent marginals. A signed variation changes the interlayer strip energy. Partial traces remove all three marginal defects exactly. A positive physical padding makes each strip positive after the finite variation. The resulting upper bound on L is
14
15      −37606326756482044546411631704732556061811926423457835517
16      /1276965405519249838259344017199178845406021918372886980.
17
18  The 512-dimensional row matrix and both layer matrices of dimensions 4096 and 64 agree entry by entry at every placement. The construction includes both strip directions and the earlier axial transfer. [Full Hermitian ceiling proof](journal/full-hermitian-proof.md).
19
20  ## Tightening the lower bound
21
22  | SOS decomposition | Global lower bound | Difference from ED |
23  |---|---:|---:|
24  | Four-rung plaquette | -48.017601 | 18.567848 |
25  | Full layers with a common plaquette-square weight | -30.986422 | 1.536668 |
26  | Full layers with three Fourier-star weights | -30.946609 | 1.496855 |
27  | Full layers and a translated six-rung strip | -30.599359 | 1.149605 |
28  | Average of rotated strips with axial couplings | -30.352227 | 0.902473 |
29  | Rotated strips, weights refined by component Rayleigh cuts | -30.299681 | 0.849927 |
30  | Full shared-row consistency, eight chirality multipliers in the lower witness | -30.266877 | 0.817123 |
31  | Added whole-layer/strip consistency, exchange and chirality multipliers | -30.161741 | 0.711987 |
32  | Added six disjoint-exchange product multipliers | **-30.125848** | **0.676094** |
33
34  All table bounds round down. The differences use the exact rationals.
35  The current primal requires agreement of the entire shared row (dimension
36  512), the six A spins (4096) and the six B spins (64), in both directions.
37  The previous constructive search used 29 independent scalar directions after reduction.
38  The floating trial at the best retained coefficients was -30.125387116203036.
39  Gram repair and rationalization account for about 0.000460 of the gap.
40
41  A separate exact certificate for the 29-dimensional scalar multiplier space
42  gives an upper limit of -29.641093804086830 (rounded upward). Thirty
43  compatible affine energy inequalities give positive rational weights whose
44  29 slopes cancel. Thus all multipliers in this search space leave a
45  difference from ED of at least 0.19134056234136. The argument imposes
46  29 scalar constraints on the trial mixture. It supplies no upper limit
47  below ED for arbitrary Hermitian multipliers.
48
49  The old -29.640123026717138 ceiling was proved for the parallel-strip
50  relaxation before either whole-layer/strip constraint was added. It
51  remains a historical comparison for that level. The full-matrix formulation,
52  the lower-witness construction and the complete-marginal upper witness are
53  given in the [layer-strip proof](journal/layer-proof.md).
54
55  ## Verification and cost
56
57  SU(2) invariance allows the complete component weight spaces M=1/2 in
58  each layer and M=0 on the strip. Translation characters give nine A-layer
59  blocks of dimension 3364, nine B-layer blocks of dimension 14 and three
60  strip blocks of dimensions 11384, 11370 and 11370. The full 3 by 3
61  Hamiltonian has 207 scalar terms after wrapping and collecting multiplicities.
62  Verification rebuilds the entire coefficient map and checks every saved
63  Gaussian-integer triangular factor. Directed dyadic enclosures of sqrt(3)
64  and the exact residual row bounds make each Gram positive after repair.
65  A focused suite of sixteen tests covers the physical Hamiltonian, complete
66  marginal maps, arbitrary complex coherences, pair-product actions and
67  cancellation, charge reductions and the integer Rayleigh contraction.
68
69  The two searches took 134.76 and 213.53 seconds. The first layer-consistent
70  Gram construction and replay took 198.53 and 134.46 seconds. The four-spin
71  refinement took 211.94 and 143.06 seconds. Peak resident memory of the
72  refinement was 11954782208 bytes in construction and 7145701376 bytes in
73  replay. The exact physical trial replay took 7.58 seconds. The scalar ceiling construction and replay took 66.67 and 19.47 seconds. The physical
74  dimension is 8^9. The 17-evaluation full-matrix bundle took 68.97 seconds. The complete ceiling verification took 97.92 seconds and 2,729,852,928 resident bytes on replay. A fresh independent replay of the earlier lower factors took 134.24 seconds. All witnesses were constructed independently of the ED states and energy. Independent specialist review is pending.
75
76  [Machine-readable comparison](comparison.json) · [Model](input/model.json) ·
77  [Retained ED](input/ed_0020.tsv) · [Reproduction](journal/reproduction.md).
```

## CONTEXT: CONTRACT.md
`../CONTRACT.md`  sha256 1984a54ef6b8bb5e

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
21  - 2026-11-14. Use the full Hermitian multiplier space for all three retained matrix overlap identities. A negative 1e-6 verdict requires an upper certificate on the full relaxation strictly below the target band.
22
23  ## Scope limits
24  The bound concerns finite total energy. No topological-phase or excitation-gap claim is requested.
25
26  ## Amendments
27  - 2026-11-14. The initial request also named 3x4. The follow-up selects 3x3 first and defers 3x4.
28  - 2026-11-14. Continue the matched 3x3 calculation by adding adjacent-strip marginal consistency to the existing relaxation. Determine whether it can reach an absolute total-energy difference of 1e-6 from the retained numerical ED reference.
29  - 2026-11-14. Strengthen the shared-row level by enforcing complete A- and B-layer six-spin marginal consistency in both strip orientations.
30  - 2026-11-14. Run the unrestricted Hermitian relaxation on 3x3 and distinguish a conclusive ceiling for this relaxation from scalar-subspace ceilings.
```

## CONTEXT: tangent_certificate.py
`../tangent_certificate.py`  sha256 9d5bea59b9f7311b

```
  1  """Verified primal ceiling for arbitrary Hermitian layer and shared-row multipliers.
  2
  3  The stored integral trial vectors use the divided-power spin basis. All
  4  objectives and Frobenius residuals are recovered by exact integer contractions.
  5  """
  6  from fractions import Fraction as F
  7  from hashlib import sha256
  8  from math import isqrt,lcm,prod
  9  from itertools import product
 10  from pathlib import Path
 11  import argparse,json,time
 12  import numpy as np
 13
 14  from bilayer import matrix,physical,cluster,transform,MODEL_SHA,ROOT
 15  from rotated import split
 16  from tangent import spatial_codes
 17
 18  def digest(path):
 19      with path.open('rb') as stream:return sha256(stream.read()).hexdigest()
 20
 21  def root_up(x,bits=96):
 22      if x<0:raise ValueError('negative squared norm')
 23      den=1<<bits
 24      n=isqrt((x.numerator*den**2)//x.denominator)
 25      return F(n+(n*n*x.denominator!=x.numerator*den**2),den)
 26
 27  def isum(x):
 28      """Sum int64 entries with a per-chunk overflow proof."""
 29      if x.dtype!=np.int64:raise TypeError('expected int64 summands')
 30      a=x.ravel()
 31      if not a.size:return 0
 32      bound=max(abs(int(a.min())),abs(int(a.max())))
 33      width=min(65536,(2**62-1)//max(1,bound))
 34      if not width:raise ValueError('oversize summand')
 35      mult=len(a)//width
 36      parts=a[:mult*width].reshape(mult,width).sum(axis=1,dtype=np.int64)
 37      return sum(map(int,parts))+int(a[mult*width:].sum(dtype=np.int64))
 38
 39  class Space:
 40      def __init__(self):
 41          self.blocks={};self.maps=[{},{}];start=0
 42          self.layers=[]
 43          for l,d in enumerate((4,2)):
 44              dims,h,_=cluster(range(l,18,2),{k:c for k,c in physical().items() if all(i%2==l for i in k)},False)
 45              self.layers.append({m:matrix(dims,h,m) for m in range(-9,10,2)})
 46          for m in range(-9,10,2):
 47              a,b=self.layers[0][m],self.layers[1][-m]
 48              ds=[np.array(np.unravel_index(s.states,s.dims)).T for s in (a,b)]
 49              sh=(len(a.states),len(b.states));sl=slice(start,start+prod(sh));start=sl.stop
 50              self.blocks[m]=(sl,sh,a,b,ds)
 51          self.size=start
 52          self.metric=np.empty(start,np.int64)
 53          self.lookup=np.full(4**9*512,-1,np.int32)
 54          for sl,sh,a,b,ds in self.blocks.values():
 55              self.metric[sl]=np.broadcast_to(a.norm[:,None]*b.norm,sh).ravel()
 56              self.lookup[a.states.astype(np.int32)[:,None]*512+b.states]=np.arange(sl.start,sl.stop,dtype=np.int32).reshape(sh)
 57          self.sqrt=np.sqrt(self.metric)
 58          self.hcross={}
 59          for k,v in physical().items():
 60              if len(k)==2 and k[0]%2!=k[1]%2:
 61                  i,j=sorted(k,key=lambda s:s%2);self.hcross[i//2,j//2]=v
 62      def cross_map(self,theta):
 63          loc=split([F(0)]*7+[F(theta)])[0][2][1];c={}
 64          for k,v in loc.items():
 65              if len(k)==2 and k[0]%2!=k[1]%2:
 66                  i,j=sorted(k,key=lambda s:s%2);c[i//2,j//2]=v
 67          return c
 68      def inner(self,v,w):
 69          # Both arrays have a common dyadic scale implicit in their integer coordinates.
 70          rr=ii=0;lim=32768
 71          for d in np.unique(self.metric):
 72              a=v[self.metric==d].astype(np.int64);b=w[self.metric==d]
 73              top=int(abs(a).max())*int(abs(b).max())*2
 74              def terms(B):
 75                  return (isum(a[:,0]*B[:,0])+isum(a[:,1]*B[:,1]),
 76                          isum(a[:,0]*B[:,1])-isum(a[:,1]*B[:,0]))
 77              if top<2**61:
 78                  re,im=terms(b)
 79              else:
 80                  low=b%lim;high=(b-low)//lim
 81                  if int(abs(a).max())*max(int(abs(low).max()),int(abs(high).max()))>=2**61:raise ValueError('limb dot overflow')
 82                  l,k=terms(low);h,j=terms(high);re,im=l+lim*h,k+lim*j
 83              rr+=int(d)*re;ii+=int(d)*im
 84          return rr,ii
 85      def action(self,v,c,intra):
 86          den=lcm(1,*(4*z.denominator for z in c.values()),
 87                  *(self.layers[l][1].scale for l in range(2)) if intra else ())
 88          y=np.zeros(v.shape,np.int64)
 89          for m,(sl,sh,a,b,ds) in self.blocks.items():
 90              A,B=ds;x=v[sl].reshape(sh+(2,)).astype(np.int64);u=y[sl].reshape(sh+(2,))
 91              if intra:
 92                  for axis,d in enumerate((a,b)):
 93                      multi=den//d.scale
 94                      for k in (0,1):
 95                          xk=x[:,:,k];xj=x[:,:,1-k]
 96                          val=(d.kr @ xk+(1 if k else -1)*(d.ki @ xj)) if axis==0 else (
 97                               d.kr @ xk.T+(1 if k else -1)*(d.ki @ xj.T)).T
 98                          u[:,:,k]+=multi*val
 99              for (i,j),z in c.items():
100                  v0=int(den*z/4)
101                  diag=(3-2*A[:,i])[:,None]*(1-2*B[:,j])
102                  u+=v0*diag[:,:,None]*x
103                  if m==9:continue
104                  ns,nsz,aa,bb,_=self.blocks[m+2]
105                  hi=y[ns].reshape(nsz+(2,));xh=v[ns].reshape(nsz+(2,))
106                  ia=np.flatnonzero(A[:,i]>0);ib=np.flatnonzero(B[:,j]<1)
107                  ha=np.searchsorted(aa.states,a.states[ia]-4**(8-i))
108                  hb=np.searchsorted(bb.states,b.states[ib]+2**(8-j))
109                  if not np.array_equal(aa.states[ha],a.states[ia]-4**(8-i)) or not np.array_equal(bb.states[hb],b.states[ib]+2**(8-j)):
110                      raise ValueError('invalid ladder placement')
111                  ix=np.ix_(ia,ib);dest=np.ix_(ha,hb)
112                  hi[dest]+=(2*v0*(4-A[ia,i]))[:,None,None]*x[ix]
113                  u[ix]+=(2*v0*A[ia,i])[:,None,None]*xh[dest]
114          return y,den
115      def orbit_average(self,c):
116          ans={}
117          for t in product(range(3),repeat=2):
118              for a in range(4):
119                  for (i,j),z in c.items():
120                      k=(transform(2*i,t,a)//2,transform(2*j+1,t,a)//2)
121                      ans[k]=ans.get(k,F(0))+z/36
122          return {k:z for k,z in ans.items() if z}
123
124  def integer_product(x,v):
125      """Recover X V^T exactly with binary limbs and proved binary64 exact dots."""
126      lim=8192;cap=2**42
127      n,k=x.shape
128      def limbs(a):
129          lo=np.remainder(a,lim).astype(np.int64)
130          hi=(a.astype(np.int64)-lo)//lim
131          return lo,hi
132      def dot(a,b):
133          p=int(abs(a).max(initial=0))*int(abs(b).max(initial=0))
134          if p*k>=2**60:raise ValueError('partial limb product overflows int64')
135          width=min(k,cap//max(1,p))
136          if width<1:raise ValueError('dot cannot be recovered exactly')
137          out=np.zeros((n,n),dtype=np.int64)
138          for l in range(0,k,width):
139              prod0=a[:,l:l+width].astype(np.float64) @ b[:,l:l+width].astype(np.float64).T
140              if np.any(prod0!=np.rint(prod0)):raise ValueError('nonintegral partial dot')
141              out+=prod0.astype(np.int64)
142          return out
143      # Use only one GEMM if the absolute dot bound is already exact.
144      mag=int(abs(x).max(initial=0))*int(abs(v).max(initial=0))*k
145      if mag<2**52:return (x.astype(float) @ v.astype(float).T).astype(np.int64)
146      a,b=limbs(x);c,d=limbs(v)
147      ac=dot(a,c);mid=dot(a,d)+dot(b,c);hi=dot(b,d)
148      if int(abs(ac).max(initial=0))+lim*int(abs(mid).max(initial=0))+lim**2*int(abs(hi).max(initial=0))>=2**60:
149          return ac.astype(object)+lim*mid.astype(object)+lim**2*hi.astype(object)
150      return ac+lim*mid+lim**2*hi
151
152  def marginal_frob(s,ids,v,w):
153      dims=[4]*9+[2]*9
154      rest=[j for j in range(18) if j not in ids]
155      lc,m=spatial_codes(dims,ids);ec,n=spatial_codes(dims,rest)
156      local_dims=tuple(dims[i] for i in ids);env_dims=tuple(dims[i] for i in rest)
157      def weights(dd):
158          factors=[np.array((1,3,3,1) if d==4 else (1,1),np.int64) for d in dd]
159          return np.prod(np.array(np.broadcast_arrays(*np.ix_(*factors))),axis=0).ravel()
160      lm=weights(local_dims);em=weights(env_dims);out=0
161      for z in np.unique(m):
162          sel=m==z;keep=n==-z;idx=s.lookup[lc[sel,None]+ec[keep]]
163          if np.any(idx<0):raise ValueError('bad full Schmidt coordinates')
164          p=v[idx].astype(np.int64);q=w[idx].astype(np.int64);me=em[keep]
165          pp=p*me[None,:,None]
166          r=integer_product(q[:,:,0],pp[:,:,0])+integer_product(q[:,:,1],pp[:,:,1])
167          j=integer_product(q[:,:,1],pp[:,:,0])-integer_product(q[:,:,0],pp[:,:,1])
168          r=r+r.T;j=j-j.T
169          # These are exact transition entries multiplied on both sides by sqrt(local metric).
170          # Python-integer squares on surviving entries avoid a squaring overflow.
171          mask=(r!=0)|(j!=0)
172          z0,z1=np.nonzero(mask);weight=lm[sel][z0]*lm[sel][z1]
173          out+=sum((int(x)**2+int(y)**2)*int(weight0) for x,y,weight0 in zip(r[mask],j[mask],weight))
174      return out
175
176  def check_symmetry(s,v):
177      """Check both primitive translations and a quarter turn on the integer ket."""
178      grid=np.arange(9).reshape(3,3)
179      permutations=[np.roll(grid,1,axis=a).ravel() for a in (0,1)]+[np.rot90(grid).ravel()]
180      for sl,sh,a,b,digits in s.blocks.values():
181          x=v[sl].reshape(sh+(2,))
182          for k,p in enumerate(permutations):
183              ia=np.searchsorted(a.states,digits[0][:,p] @ (4**np.arange(8,-1,-1)))
184              ib=np.searchsorted(b.states,digits[1][:,p] @ (2**np.arange(8,-1,-1)))
185              target=x if k<2 else np.stack((-x[:,:,1],x[:,:,0]),axis=-1)
186              if not np.array_equal(x[np.ix_(ia,ib)],target):raise ValueError('parent density lacks exact space-group invariance')
187
188  def operator_caps():
189      """Triangle bound from the physical site spins, and the chosen axial neutralizer."""
190      H=F(0)
191      for sites,c in physical().items():
192          spins=[F(3 if i%2==0 else 1,2) for i in sites]
193          if len(sites)==2:
194              small,large=sorted(spins);bound=small*(large+1)
195          elif len(sites)==3:bound=6*prod(spins)
196          else:raise ValueError('cannot bound physical term')
197          H+=abs(c)*bound
198      return H
199
200  def finish(folder,meta,EH,cross,axial,trace,ratio,step,f):
201      # Linear maps correct the four full matrices before positivity is repaired.
202      # See journal/full-hermitian-proof.md for the signed decomposition and its
203      # physical product-state domination, including the scalar axial repair.
204      sizes=(4096,64,512,512)
205      err=[root_up(d*z) for d,z in zip(sizes,f)]
206      layer=err[0]+err[1]+abs(trace)
207      row=err[2]+err[3]
208      # Layer correction has zero cross expectation. The shared-row correction
209      # also has zero cross and axial expectations because the two end blocks
210      # have identical intrarow coupling. We verify that symmetry below.
211      # The axial neutralizer is a signed difference of two density matrices,
212      # with expectation magnitude at least 1/4 per unit trace norm.
213      fix=layer+row+4*abs(axial)
214      # On the representative strip the repair is a sum of signed Hermitians.
215      # Directly pinching a general Q on the entire strip costs trace <=
216      # ||Q||_1; embedding |Q| into a global parent always gives positive padding.
217      # To attain the correction everywhere, translate and C4-average the
218      # positive repair, paying at most 36 times its trace per representative.
219      mu=36*step*fix
220      pad=6*step**2*ratio
221      cap=operator_caps();crosscap=F(5,4)
222      # Corrections to the raw strip are trace-neutral as a sum. Only the
223      # separated axial adjustment can change its energy (use a norm bound).
224      repair_energy=9*crosscap*4*abs(axial)
225      U=(EH-9*step*cross+step*repair_energy+cap*(pad+mu))/(1+pad+mu)
226      units=-((-U.numerator*10**12)//U.denominator)
227      decimal_up=f"{'-' if units<0 else ''}{abs(units)//10**12}.{abs(units)%10**12:012d}"
228      proof=dict(schema='full-hermitian-consensus-ceiling-receipt-v1',
229              status='CERTIFIED_COMPLETE_RELAXATION_CEILING',scope='total-energy, lambda=1, periodic 3x3, full spin bilayer',
230              model_sha256=MODEL_SHA,manifest_sha256=digest(folder/'manifest.json'),
231              dimensions=[512,4096,64],matrix_constraints='All entries, all placements, both strip orientations',
232              exact_upper=str(U),upper_rounded_up=decimal_up,
233              physical_trial=str(EH),oriented_transition=str(cross),axial_transition=str(axial),
234              trace_transition=str(trace),tangent_norm_ratio=str(ratio),step=str(step),
235              marginal_frobenius_squared=list(map(str,f)),trace_norm_upper=list(map(str,err)),
236              signed_repair_trace_norm_upper=str(fix),quadratic_padding=str(pad),linear_padding=str(mu),
237              physical_hamiltonian_norm_upper=str(cap))
238      return proof
239
240  def verify(folder):
241      started=time.monotonic();s=Space();print('integral global space',s.size,flush=True)
242      meta=json.loads((folder/'manifest.json').read_text())
243      if (meta['schema']!='full-hermitian-tangent-v1' or meta['model']!=MODEL_SHA or meta['conditions']!=digest(ROOT/'input/physical_conditions.json')
244          or meta['placements']!=36):raise ValueError('certificate scope mismatch')
245      v,w=[np.load(folder/f'{p}-integer.npy',allow_pickle=False) for p in ('parent','tangent')]
246      for p,u in zip(('parent','tangent'),(v,w)):
247          if digest(folder/f'{p}-integer.npy')!=meta['vectors'][p] or u.dtype!=np.int32 or u.shape!=(s.size,2) or max(abs(int(u.min())),abs(int(u.max())))>=2**30:raise ValueError('invalid integer factor')
248      check_symmetry(s,v)
249      nv,z=s.inner(v,v);nw,_=s.inner(w,w)
250      if z or nv<=0 or nw<=0:raise ValueError('invalid norm')
251      step=F(meta['step'])
252      if not 0<step<=1:raise ValueError('invalid step')
253      # The layer and cross coefficients have small denominator and row sums.
254      # Generic bound on the integral action uses the induced absolute row norm.
255      def check_action(c,intra):
256          den=lcm(1,*(4*z.denominator for z in c.values()),*(s.layers[l][1].scale for l in range(2)) if intra else ())
257          rows=sum((int(np.max(np.asarray((abs(s.layers[l][m].kr)+abs(s.layers[l][m].ki)).sum(axis=1))))*den//s.layers[l][m].scale
258                    for l in range(2) for m in s.layers[l]),0) if intra else 0
259          rows+=sum(abs(int(den*z/4))*19 for z in c.values())
260          if rows*int(np.max(abs(v)))>=2**61:raise ValueError('action overflows')
261      check_action(s.hcross,True)
262      hv,den=s.action(v,s.hcross,True);EH=F(s.inner(v,hv)[0],den*nv);del hv
263      local=s.cross_map(0);turn=s.cross_map(1);ax={k:turn.get(k,0)-local.get(k,0) for k in set(turn)|set(local)};ax={k:c for k,c in ax.items() if c}
264      # Paired rows have identical same-row coefficients. Lifting a row
265      # correction with opposite signs on the two endpoints therefore cancels.
266      for c in (local,ax):
267          if any(c.get((i,j),0)!=c.get((i+3,j+3),0) for i,j in product(range(3),repeat=2)):
268              raise ValueError('intrarow coefficients differ')
269      neutral=F(3,4)*ax.get((0,3),0)
270      if abs(neutral)<F(1,4):raise ValueError('axial neutralizer too small')
271      av=s.orbit_average(ax)
272      if av:raise ValueError('axial twirl of physical parent does not vanish')
273      if sum(map(abs,local.values()))!=1:raise ValueError('incorrect strip cross norm bound')
274      if s.orbit_average(local)!={k:z/9 for k,z in s.hcross.items()}:raise ValueError('cross distribution differs from the physical model')
275      def transition(c):
276          check_action(c,False)
277          h,scale=s.action(v,c,False)
278          return F(2*s.inner(w,h)[0],nv*scale)
279      cross=transition(local);axial=transition(ax)
280      trace=F(2*s.inner(v,w)[0],nv)
281      print('physical and oriented matrix elements',float(EH),float(cross),float(axial),'seconds',time.monotonic()-started,flush=True)
282      ids=(list(range(6)),list(range(9,15)),[0,1,2,9,10,11],[3,4,5,12,13,14])
283      f=[]
284      for coord in ids:
285          f.append(F(marginal_frob(s,coord,v,w),nv**2))
286          print('squared marginal residual',len(f),float(f[-1]),'seconds',time.monotonic()-started,flush=True)
287      proof=finish(folder,meta,EH,cross,axial,trace,F(nw,nv),step,f)
288      file=folder/'receipt.json'
289      if file.exists():
290          if json.loads(file.read_bytes())!=proof:raise ValueError('retained certificate replay differs')
291      else:file.write_text(json.dumps(proof,indent=2)+'\n')
292      print('CERTIFIED FULL HERMITIAN CEILING',proof['upper_rounded_up'],'seconds',time.monotonic()-started,flush=True)
293      return proof
294
295  if __name__=='__main__':
296      cli=argparse.ArgumentParser();cli.add_argument('folder',type=Path)
297      verify(cli.parse_args().folder)
```

## CONTEXT: receipt.json
`../../../../autoTQFT-data/work/runs/fibonacci-full-hermitian-20261114/full-ceiling/receipt.json`  sha256 246e5a1860403bf8

```
 1  {
 2    "schema": "full-hermitian-consensus-ceiling-receipt-v1",
 3    "status": "CERTIFIED_COMPLETE_RELAXATION_CEILING",
 4    "scope": "total-energy, lambda=1, periodic 3x3, full spin bilayer",
 5    "model_sha256": "7830f41caddc81d02c7a04516e739e525ec387e6b9a02e334f63984de943ed97",
 6    "manifest_sha256": "2dc0ffa1f8832f2c36d31bd472bfc14e0105325379a10e3723aa37de8cec3651",
 7    "dimensions": [
 8      512,
 9      4096,
10      64
11    ],
12    "matrix_constraints": "All entries, all placements, both strip orientations",
13    "exact_upper": "-37606326756482044546411631704732556061811926423457835517/1276965405519249838259344017199178845406021918372886980",
14    "upper_rounded_up": "-29.449761594121",
15    "physical_trial": "-19313901032345126358027/655825564619159599280",
16    "oriented_transition": "26224616884969828551/131165112923831919856",
17    "axial_transition": "-55069598491/42160214868374545668",
18    "trace_transition": "11453600911/13414613821755537258",
19    "tangent_norm_ratio": "3776513738590330772515/73780376019655454919",
20    "step": "1/131072",
21    "marginal_frobenius_squared": [
22      "182748849786791097105257/444370929436877527276414367026354391556",
23      "114290048621002383835729/5443543885601749709136075996072841296561",
24      "1390568716751521974484777/21774175542406998836544303984291365186244",
25      "2781680164803540746712853/43548351084813997673088607968582730372488"
26    ],
27    "trace_norm_upper": [
28      "102828633370748467042245/79228162514264337593543950336",
29      "2904242758849656628959/79228162514264337593543950336",
30      "7163247157362650653343/39614081257132168796771975168",
31      "14327892134461854180775/79228162514264337593543950336"
32    ],
33    "signed_repair_trace_norm_upper": "9950675169655758227188572141770407323482495/5845483621648793767656936210334706397274422902784",
34    "quadratic_padding": "3776513738590330772515/211256201394001888043404886016",
35    "linear_padding": "9950675169655758227188572141770407323482495/21282756368243074908731387304471962136209809964269568",
36    "physical_hamiltonian_norm_upper": "5247/20"
37  }
```

## PROOF: full-hermitian-proof.md
`../journal/full-hermitian-proof.md`  sha256 8eeee0d1252bee30

```
 1  # A feasible ceiling for the complete 3 by 3 relaxation
 2
 3  Let L be the supremum of the SOS lower objective over all Hermitian matrices on the shared row and the A- and B-layer parts of a strip. Their dimensions are 512, 4096 and 64. Each normalized positive feasible primal family bounds L from above by weak duality. The following construction gives such a family in both lattice directions.
 4
 5  ## Geometry and parent
 6
 7  The spatial group G consists of nine translations and four rotations. Its 36 elements take the horizontal two-row strip S to six distinct supports. Each support has a stabilizer of size six. The strip contribution to the total energy has weight nine. With both intralayer Hamiltonians assigned to the nine-spin layers, the strip operator h is a sum of cross-layer exchanges. Write a for the inherited horizontal-minus-vertical cross-layer redistribution. The base strip has ||h|| ≤ 5/4 since its nonnegative exchange coefficients sum to one. The verifier reconstructs h and a from the exact periodic Hamiltonian. Their spatial averages are the physical interlayer interaction divided by nine and zero, respectively.
 8
 9  Write x and w for the retained physical kets, with the positive divided-power metric on each spin. Set n = ⟨x,x⟩ and let P = |x⟩⟨x|/n. The verifier checks both primitive translations and a quarter turn on x as identities of Gaussian integers. The projector P is invariant. Its energy E is the exact physical Rayleigh quotient. Let
10
11      Z = Tr_outside_S (|w⟩⟨x| + |x⟩⟨w|)/n,
12      W = |w⟩⟨w|/n,        r = Tr W.
13
14  The uncorrected change of the representative strip is −t Z. The complete-layer densities initially use the marginals of P. A group-equivariant assignment embeds each stabilizer-averaged strip change into all six supports.
15
16  ## Exact correction of the matrix equalities
17
18  Let A and B be the two same-layer marginals of Z and let z = Tr Z. Use I_A and I_B to denote the **normalized** identities on the two six-spin factors. The operator
19
20      C = A ⊗ I_B + I_A ⊗ B − z I_A ⊗ I_B
21
22  has the same two layer marginals as Z. Hence Z−C has both layer marginals zero. Its two end-row reductions differ by a Hermitian matrix D. Each single-species reduction of D vanishes. With I the normalized identity on a whole row, define
23
24      J(D) = (D ⊗ I − I ⊗ D)/2.
25
26  Its two end reductions differ by exactly D, and both single-species six-spin marginals vanish. The operators h and a have the same exchange coefficients within the two ends. Their expectations on J(D) vanish since the cross-row terms trace against a traceless spin on the other end. Their expectations on C vanish since every cross exchange traces against a normalized identity on one species.
27
28  The norm of D has a sharper bound than the triangle inequality on Z−C. Identify the two ends in the same lattice frame. If D₀ is the difference of the raw row marginals of Z, then
29
30      D = (Id − E_A)(Id − E_B) D₀,
31
32  where E_A replaces the A part of a row by its normalized identity and E_B replaces its B part. These maps are commuting orthogonal projectors for the Hilbert–Schmidt inner product. Thus ||D||₁ ≤ √512 (||Z_left||₂ + ||Z_right||₂). This argument also handles the trace term in C. The verifier computes all four squared Hilbert–Schmidt norms as exact rationals, including their imaginary entries.
33
34  To cancel the remaining scalar a, place a polarized A spin at site 0 of the first row and a polarized B spin at site 3 of the second. Use a sign variable ± with equal probabilities at each site. Let N be half the difference between the joint states with equal and opposite signs, keeping the other spins maximally mixed. Then ||N||₁ = 1, both species marginals and both row marginals of N vanish, and |Tr a N| = |(3/4) a₀₃| = 1/4. Put
35
36      Q = C + J(D) + N (Tr a Z)/(Tr a N),       K = Z − Q.
37
38  The two single-species reductions of K vanish, its trace vanishes, its two end reductions agree, and Tr a K = 0. The signed variation −t K consequently preserves all complete matrix equalities, including the separate previously retained scalar redistributions. The layer-only redistributions cancel against the matching layer reductions. Averaging over the strip stabilizer preserves these identities. Reversing a strip interchanges the two end reductions and applies the same coordinate permutation to both.
39
40  An upper bound q on ||Q||₁ is the sum of √4096 ||A||₂, √64 ||B||₂, |z|, √512 (||Z_left||₂ + ||Z_right||₂), and 4 |Tr a Z|. The contribution of Q to Tr h K costs at most (5/4) 4 |Tr a Z|.
41
42  ## Positivity at finite t
43
44  Add to the global parent P the positive operator
45
46      F = t²/6 ∑_{g∈G} g W g†.
47
48  It has trace p = 6t²r. In the reduction to S, its six stabilizer terms cover the averaged perturbation −t Z. Indeed, P − t(|w⟩⟨x| + |x⟩⟨w|)/n + t²W is the positive rank-one operator |x−tw⟩⟨x−tw|/n. The other group terms are positive. The spatial invariance of P gives the same argument on every strip.
49
50  Extend |Q| to a positive global operator by tensoring it with the normalized identity on the third row. Add t times the sum of its 36 translated and rotated copies to the parent. On any one strip, the stabilizer terms dominate the magnitude of its averaged t Q correction, because |Q| ± Q are positive. The added global trace is at most m = 36tq. Fill any unused mass up to m with a global maximally mixed state. The two full-layer densities are the reductions of this padded global parent. Each strip also gets its local −t K correction. Dividing all densities by 1+p+m gives positive trace-one matrices with the three required equalities in every placement. The row correction leaves a common end marginal for consecutive parallel strips. The shared-row equations here pair adjacent parallel strips in each of the two lattice directions.
51
52  ## Energy and verification
53
54  The exchange norm for spins s ≤ S is s(S+1). Each scalar-chirality term has norm at most six times the product of its three spins. Summing the absolute physical coefficients with these factors gives Hcap = 262.35. The constructed family has total energy at most
55
56      U = [E − 9t Tr(h Z) + 45t |Tr(a Z)| + Hcap (p+m)]/(1+p+m).
57
58  All quantities on the right are rational or are bounded above by explicitly rounded dyadic square roots. The denominator is exact because the padding was filled to the stated mass. The verifier recomputes E, the two transition energies, the norms and the four squared marginal residuals using the integer arrays and the physical Hamiltonian. The sign of the target comparison uses the exact fraction U. The local family need not have a global positive extension. Its energy bounds the optimum of the stated relaxation.
```
