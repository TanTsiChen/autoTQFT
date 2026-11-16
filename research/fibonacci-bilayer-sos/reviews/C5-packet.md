# Verification packet C5

```json
{
  "id": "C5",
  "created": "2026-11-14T14:23:27",
  "mode": "interface",
  "inputs": {
    "../journal/proof.md": "63644d158ae2ee616deaf87a8d062738abe478dcc44d35b283de195616faeda2",
    "../rotated.py": "753c46fcbf9c18df2a598793792fa9d1214be56bb02c53c9fb075e56c27c243c",
    "../CONTRACT.md": "ab5cc3b4ecee15f2a0f3f6b04fc773a0fe2a1847ab72506face70c51b33ef045",
    "../ceiling.py": "9de7733892f55f2ecc02620a7208db9b1d864003b3eb46b71d5f31b5f7cb210b"
  },
  "focus": null
}
```

## Instructions

You are an independent referee. You have not seen how this result was found and
you have no stake in it. Decide whether the PROOF establishes the CLAIM exactly as
stated, using only the CONTEXT supplied and standard results you can name.

Mode: interface -- Check only the stated interfaces between the parts: that each lemma is applied within its hypotheses, that quantities are normalized the same way on both sides, and that costs and error terms are summed over every stage.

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


## CLAIM: proof.md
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

## PROOF: ceiling.py
`../ceiling.py`  sha256 9de7733892f55f2e

```
  1  """Dual upper certificate on the entire five-weight strip SOS relaxation.
  2
  3  Each row is the affine Rayleigh energy of a product of three independent
  4  component trial states, here stored as Gaussian integers in the integral basis.
  5  A positive combination with zero slope bounds the relaxation for all weights.
  6  """
  7  import argparse
  8  from fractions import Fraction as F
  9  import json
 10  from pathlib import Path
 11  import time
 12  import numpy as np
 13  from scipy.optimize import linprog
 14  from scipy.sparse.linalg import eigsh
 15  from bilayer import matrix
 16  from certificate import save,sha
 17  from redistribute import partition
 18
 19  def prepare(family):
 20      count=5 if family=='strip-layers' else 8
 21      from rotated import split
 22      h=[]
 23      for j in range(count+1):
 24          x=[F(0)]*count
 25          if j: x[j-1]=F(1)
 26          parts,_=partition(x,3) if family=='strip-layers' else split(x)
 27          h.append([matrix(d,t) for d,t,n in parts])
 28      return h
 29
 30  def rq(act,coord):
 31      x,y=coord.T.astype(np.int64)
 32      # Integer matvecs use signed int64 only after an explicit per-row bound.
 33      size=max(1,int(np.abs(coord).max()))
 34      s=int(max((abs(act.kr)+abs(act.ki)).sum(axis=1).A.ravel()))
 35      if s*size>=2**63 or size*size*int(max(act.norm))*2>=2**63:
 36          raise ValueError('coordinate exceeds finite integer action bounds')
 37      hx=act.kr @ x-act.ki @ y
 38      hy=act.ki @ x+act.kr @ y
 39      denom=sum(map(int,(x*x+y*y)*act.norm))
 40      # Final reductions are arbitrary-precision Python integers.
 41      num=sum(int(n)*(int(a)*int(u)+int(b)*int(v))
 42              for n,a,b,u,v in zip(act.norm,x,y,hx,hy))
 43      return F(num,int(act.scale)*denom)
 44
 45  def coefficients(acts, trial):
 46      values=[]
 47      for row in acts:
 48          values.append(sum(n*rq(a,coord) for n,a,coord in zip((1,1,9),row,trial)))
 49      return [values[0],*(v-values[0] for v in values[1:])]
 50
 51  def combine(rows):
 52      # Exactly solve [one; five slopes] weights = [one; zero].
 53      n=len(rows)
 54      if not rows or n!=len(rows[0]): raise ValueError('incomplete basic solution')
 55      mat=[[F(1)]*n+[F(1)]]+[[r[j] for r in rows]+[F(0)] for j in range(1,n)]
 56      for col in range(n):
 57          pivot=next((i for i in range(col,n) if mat[i][col]),None)
 58          if pivot is None: raise ValueError('dependent affine cuts')
 59          mat[pivot],mat[col]=mat[col],mat[pivot]
 60          v=mat[col][col]
 61          mat[col]=[w/v for w in mat[col]]
 62          for i in range(n):
 63              if i==col: continue
 64              t=mat[i][col];mat[i]=[a-t*b for a,b in zip(mat[i],mat[col])]
 65      weights=[x[-1] for x in mat]
 66      if min(weights)<0 or sum(weights)!=1 or any(sum(q*r[j] for q,r in zip(weights,rows)) for j in range(1,n)):
 67          raise ValueError('the exact mixture fails to cancel every slope')
 68      return weights,sum(q*r[0] for q,r in zip(weights,rows))
 69
 70  def integer_state(a,v):
 71      z=v/np.sqrt(a.norm)  # physical coordinates -> integral basis
 72      s=1e6/np.max(np.abs(z))
 73      return np.rint(np.stack((z.real,z.imag),axis=1)*s).astype(np.int32)
 74
 75  def build(folder,family,seed,ceiling_tolerance=.045):
 76      start=time.monotonic();folder.mkdir(parents=True,exist_ok=False)
 77      nvar=len(seed)
 78      acts=prepare(family)
 79      hs=[[a.numeric() for a in row] for row in acts]
 80      deltas=[[hs[j][p]-hs[0][p] for p in range(3)] for j in range(1,nvar+1)]
 81      states=[];numeric_rows=[];points=[];best=-np.inf
 82      x=seed.copy();c0=np.array([0.]*nvar+[-1.])
 83      rng=np.random.default_rng(155)
 84      v0=[rng.normal(size=h.shape[0]) for h in hs[0]]
 85      best_point=None
 86      for it in range(98):
 87          trial=[];row=np.zeros(nvar+1);current=0.
 88          for p,(base,n) in enumerate(zip(hs[0],(1,1,9))):
 89              h=base+sum(x[j]*deltas[j][p] for j in range(nvar) if deltas[j][p].nnz)
 90              e,v=eigsh(h,k=1,which='SA',v0=v0[p],tol=1e-9)
 91              v=v[:,0];current+=n*e[0]
 92              coord=integer_state(acts[0][p],v);trial.append(coord)
 93              v=(coord[:,0]+1j*coord[:,1])*np.sqrt(acts[0][p].norm);v/=np.linalg.norm(v)
 94              row+=n*np.array([np.vdot(v,m @ v).real for m in [base,*(ds[p] for ds in deltas)]])
 95          if current>best:
 96              best_point=x.copy()
 97          best=max(best,current)
 98          numeric_rows.append(row);points.append(x.tolist());states.append(trial)
 99          ary=np.array(numeric_rows)
100          # This bounded primal only proposes the next weights. Final acceptance always
101          # requires an exactly feasible dual for the unbounded family.
102          lp=linprog(c0,A_ub=np.c_[-ary[:,1:],np.ones(len(ary))],b_ub=ary[:,0],
103                     bounds=[(v-.07,v+.07) for v in seed]+[(None,None)],method='highs')
104          if not lp.success: raise ValueError(lp.message)
105          dual=linprog(ary[:,0],A_eq=np.vstack([np.ones(len(ary)),ary[:,1:].T]),
106                       b_eq=[1]+[0]*nvar,method='highs')
107          print(it,'value',current,'best',best,'master',lp.x[-1],'dual',dual.fun if dual.success else None,flush=True)
108          if dual.success and (dual.fun-best<ceiling_tolerance or it==97):
109              keep=np.flatnonzero(dual.x>1e-9)
110              if len(keep)==nvar+1:
111                  rows=[coefficients(acts,states[j]) for j in keep]
112                  try:
113                      weights,ub=combine(rows)
114                  except ValueError:
115                      pass
116                  else:
117                      out=[]
118                      for j,r,q in zip(keep,rows,weights):
119                          name=f'cut-{j:02d}.npz'
120                          np.savez_compressed(folder/name,**dict(zip(('A','B','T'),states[j])))
121                          out.append(dict(file=name,sha256=sha(folder/name),weight=str(q),
122                                          affine=[str(y) for y in r],point=points[j]))
123                      save(folder/'ceiling.json',dict(ceiling=str(ub),decimal=float(ub),cuts=out,family=family,
124                           model=sha(Path(__file__).resolve().parent/'input/model.json'),
125                           seconds=time.monotonic()-start,best_proposal=best,best_point=best_point.tolist()))
126                      print('EXACT CEILING',float(ub),flush=True)
127                      return
128          x=lp.x[:nvar]
129          if not dual.success and it>=12 and it%3!=0:
130              # Independent, bounded moment witnesses already dominate F(g) globally.
131              # Extreme support directions supply missing dual slopes from outside
132              # the local search box without using a physical reference energy.
133              q=linprog(np.r_[np.zeros(nvar),-1.],
134                        A_ub=np.c_[-ary[:,1:],np.ones(len(ary))],b_ub=np.zeros(len(ary)),
135                        bounds=[(-1.,1.)]*nvar+[(None,None)],method='highs')
136              if q.success and q.x[-1]>1e-7:
137                  x=seed+0.8*q.x[:nvar]
138      raise ValueError('no sufficient exact relaxation ceiling found')
139
140  def replay(folder):
141      from bilayer import MODEL_SHA
142      data=json.loads((folder/'ceiling.json').read_bytes())
143      if data['model']!=MODEL_SHA: raise ValueError('wrong model')
144      acts=prepare(data.get('family','strip-layers'));rows=[]
145      for cut in data['cuts']:
146          file=folder/cut['file']
147          if sha(file)!=cut['sha256']: raise ValueError('wrong cut binding')
148          with np.load(file,allow_pickle=False) as src:
149              cs=[src[k] for k in ('A','B','T')]
150          for a,c in zip(acts[0],cs):
151              if c.dtype!=np.int32 or c.shape!=(len(a.norm),2):
152                  raise ValueError('invalid trial-state coordinates')
153          r=coefficients(acts,cs);rows.append(r)
154          if r!=list(map(F,cut['affine'])): raise ValueError('incorrect affine coefficients')
155      weights,ub=combine(rows)
156      if weights!=[F(c['weight']) for c in data['cuts']] or F(data['ceiling'])!=ub:
157          raise ValueError('incorrect dual certificate')
158      print('REPLAYED RELAXATION CEILING',float(ub),flush=True)
159
160  if __name__=='__main__':
161      p=argparse.ArgumentParser();p.add_argument('action',choices=['build','verify']);p.add_argument('folder',type=Path)
162      p.add_argument('--family',choices=['strip-layers','rotation-strips'],default='strip-layers')
163      p.add_argument('--ceiling-tolerance',type=float,default=.045)
164      p.add_argument('--seed',type=lambda s:np.array([float(x) for x in s.split(',')]))
165      a=p.parse_args()
166      if a.action=='build':
167          if a.seed is None or len(a.seed)!=(5 if a.family=='strip-layers' else 8):
168              p.error('supply one starting weight per free direction')
169          build(a.folder,a.family,a.seed,a.ceiling_tolerance)
170      else:
171          replay(a.folder)
172
```
