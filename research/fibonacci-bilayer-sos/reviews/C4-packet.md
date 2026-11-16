# Verification packet C4

```json
{
  "id": "C4",
  "created": "2026-11-14T14:25:14",
  "mode": "adversarial",
  "inputs": {
    "../RESULTS.md": "4dd6f656a82ab3a43b05bca827787e4d980efc3e26cd5e24e17ffc0b47217059",
    "../CONTRACT.md": "ab5cc3b4ecee15f2a0f3f6b04fc773a0fe2a1847ab72506face70c51b33ef045",
    "../rotated.py": "753c46fcbf9c18df2a598793792fa9d1214be56bb02c53c9fb075e56c27c243c",
    "../gram.py": "5e3010c5da216bcf8c308f5765e2df43f1158e3d51db3fdc1fa768835ad77f1c",
    "../integer_residual.cpp": "a9afe9fb3f036c334323277bc761db61bc4481b1b3fd7cd67ff5fdb124969f49",
    "../journal/proof.md": "63644d158ae2ee616deaf87a8d062738abe478dcc44d35b283de195616faeda2"
  },
  "focus": null
}
```

## Instructions

You are an independent referee. You have not seen how this result was found and
you have no stake in it. Decide whether the PROOF establishes the CLAIM exactly as
stated, using only the CONTEXT supplied and standard results you can name.

Mode: adversarial -- Try to break the claim. Look first for a counterexample, a false intermediate statement, or a hidden assumption. A proof that is merely incomplete is a GAP.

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


## CLAIM: RESULTS.md
`../RESULTS.md`  sha256 4dd6f656a82ab3a4

```
 1  # Ground energy of the 3 by 3 Fibonacci bilayer
 2
 3  The finite-matrix SOS proves that the ground energy of the full periodic
 4  spin-(3/2,1/2) bilayer at lambda=1 obeys
 5
 6      E0/J_ref >= -279780785035677825582101189/9233786610993070080000000
 7                >= -30.299680600.
 8
 9  The matched inquiry 0020 ED value is -29.449753241745466, with Hamiltonian
10  residual 9.3146534380855954e-9 for its lowest state. The difference from the
11  exact SOS bound is 0.849927357608142 in total energy, or 2.8860254% of the
12  magnitude of the ED energy. The historical absolute target of 1e-4 is unmet.
13  The ED number is the retained numerical reference. The lower bound uses all
14  8^9 physical states, with every rung retaining its four times two states.
15  The archived ED data and wavefunctions never enter the SOS search.
16
17  ## Tightening the lower bound
18
19  | SOS decomposition | Global lower bound | Difference from ED |
20  |---|---:|---:|
21  | Four-rung plaquette | -48.017601 | 18.567848 |
22  | Full layers with a common plaquette-square weight | -30.986422 | 1.536668 |
23  | Full layers with three Fourier-star weights | -30.946609 | 1.496855 |
24  | Full layers and a translated six-rung strip | -30.599359 | 1.149605 |
25  | Average of rotated strips with axial couplings | -30.352227 | 0.902473 |
26  | Rotated strips, weights refined by component Rayleigh cuts | **-30.299681** | **0.849927** |
27
28  The bound column rounds down. The comparison uses the unrounded exact
29  rational in each receipt. The last level raises the plaquette lower bound by
30  17.7179203325 and reduces the original total-energy difference by a factor
31  of 21.85. The two entire layers and the six-rung strip are the three PSD
32  components. The longitudinal and transverse couplings within a strip may
33  differ. Averaging all four orientations recovers every physical coefficient.
34
35  ## How much room remains in this relaxation
36
37  The refined strip family has five intralayer distribution fractions and
38  three axial differences. An independent certificate upper-bounds its best
39  attainable lower bound over **all real choices of these eight weights**.
40  The ceiling is -30.277112223082238 to the displayed precision. Nine triples
41  of component trial states and their positive rational mixture give a constant
42  affine upper bound after exact cancellation of all eight slopes. This
43  limits any further weight-only gain over the reported certificate to
44  0.0225683763. The family lies at least 0.8273589813 below the retained
45  ED value. This ceiling concerns the specified relaxation.
46
47  At the retained weights the unrounded component eigenvalue proposal was
48  -30.299272925292073. Rounding, positive-Gram repair and proposal slack
49  together account for approximately 0.0004076741 of the achieved bound.
50  To close the much larger relaxation gap, a subsequent SOS would need
51  additional correlations, for example constraints tying the common reduced
52  state on the overlap of two adjacent strips.
53
54  ## Verification and cost
55
56  SU(2) invariance allows the complete component weight spaces M=1/2 in
57  each layer and M=0 on the strip. Translation characters give nine A-layer
58  blocks of dimension 3364, nine B-layer blocks of dimension 14 and three
59  strip blocks of dimensions 11384, 11370 and 11370. The full 3 by 3
60  Hamiltonian has 207 scalar terms after wrapping and collecting multiplicities.
61  Verification rebuilds the entire coefficient map and checks every saved
62  Gaussian-integer triangular factor. Directed dyadic enclosures of sqrt(3)
63  and the exact residual row bounds make each Gram positive after repair.
64  This uses a research verifier written for mixed-spin clusters. Seven
65  focused controls cover local spin normalization, chirality, wrapped
66  bonds, rotations, translation spectra, native integer arithmetic, dual
67  slope cancellation and rejection of malformed or overstated witnesses.
68
69  The final construction took 245.96 seconds. A fresh process replayed all
70  21 blocks from disk in 129.76 seconds. Process peak resident memory was
71  10,552,344,576 bytes in construction and 6,643,580,928 bytes in replay. The fixed run used four
72  BLAS threads for proposals and five native threads for the integer residual
73  at separate stages. Numerical weight search and the preceding certificates
74  have separate costs. The final model binding and the exact lower bounds
75  are collected in [the machine-readable comparison](comparison.json).
76  The eight-weight ceiling construction took 53.68 seconds and passed a
77  separate exact replay. The CPU calculations used
78  NumPy 2.5.2 and SciPy 1.18.1 on Python 3.13.3. Independent specialist
79  review of the proof is pending.
80
81  [Model](input/model.json) · [Retained ED](input/ed_0020.tsv) ·
82  [Proof and assumptions](journal/proof.md) · [Reproduction](journal/reproduction.md).
83
```

## CONTEXT: CONTRACT.md
`../CONTRACT.md`  sha256 ab5cc3b4ecee15f2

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
10  Use the retained same-instance ED ground energy in units of J_ref after certificate construction. The earlier autoTQFT SOS comparisons used 1e-4 absolute total energy as their precision benchmark. Report the actual difference even when it exceeds that benchmark.
11
12  ## What the user values
13  Tighter independently replayable SOS bounds for the discovered model and a quantitative comparison to ED.
14
15  ## Standing corrections
16  - 2026-11-14. Prioritize only 3x3 in the current calculation.
17
18  ## Scope limits
19  The bound concerns finite total energy. No topological-phase or excitation-gap claim is requested.
20
21  ## Amendments
22  - 2026-11-14. The initial request also named 3x4. The follow-up selects 3x3 first and defers 3x4.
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

## CONTEXT: gram.py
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

## CONTEXT: integer_residual.cpp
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
