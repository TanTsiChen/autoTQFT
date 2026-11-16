# Verification packet C13-C14

```json
{
  "id": "C13-C14",
  "created": "2026-11-14T16:53:53",
  "mode": "contract",
  "inputs": {
    "../RESULTS.md": "3c9941b2385727488f9ff55ae14493de30f7061c633d815f8f8fe5777acd5712",
    "../CONTRACT.md": "3a460fee525323c7ddeb40c730fc2dffc5288f9e59d0d0d3c637c3f91ec0102b",
    "../global_spectral.py": "08500271805947b27242b8b62a7009c068e2d7b2dd8bec3cda563a29f3337905",
    "../index_coercivity.py": "2aa2f5d54202c22c9cfe4838fb9b4710d15adf645af1a3f32c66c289eca19599",
    "../validate_operations.py": "8749590bc6082f3b04edcdc0a5b1cc05dcefbea87e00d7f74ed91ed02709f5ae",
    "../band_audit.py": "d9c5454f0fad7d8f523d2ede25a749e15a4d4bff2acfcb256986b2ec2e0af21a",
    "../spectral_residual.py": "d238bc5a7e869458932c9361fe7238f604e7295c155dbca1970991ab9725aea4",
    "../../../../autoTQFT-data/work/runs/fibonacci-accuracy-20261114/global-receipt.json": "ac2c94e3e6f5161ed2e263c3187c2dafd8d91d789194b8f4937566b1dff08c9f",
    "../../../../autoTQFT-data/work/runs/fibonacci-accuracy-20261114/local-ceiling.json": "01a81b7459ac9698f6076dd724aca1db708bb56e1f7f270a0fd495384bef9a32",
    "../journal/global-spectral-proof.md": "cc95842583c1f10abaa17fd974d9db6810d7e01027f0cd49f5455861b4575bbd"
  },
  "focus": "Check that all physical sectors and whole-layer/strip identities are covered, the complete Schur index comparison and its error bounds are valid, and the integer trials identify the absolute ground energy at the requested accuracy."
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


Focus: Check that all physical sectors and whole-layer/strip identities are covered, the complete Schur index comparison and its error bounds are valid, and the integer trials identify the absolute ground energy at the requested accuracy.

## CLAIM: RESULTS.md
`../RESULTS.md`  sha256 3c9941b238572748

```
 1  # Ground energy of the 3 by 3 Fibonacci bilayer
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
```

## CONTEXT: CONTRACT.md
`../CONTRACT.md`  sha256 3a460fee525323c7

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
```

## CONTEXT: global_spectral.py
`../global_spectral.py`  sha256 08500271805947b2

```
  1  """Replay the complete-system SOS lower certificate, including spectral index."""
  2  import argparse,json,time
  3  from pathlib import Path
  4  from fractions import Fraction as F
  5  import numpy as np
  6  from bilayer import MODEL_SHA,ROOT,physical,matrix
  7  from tangent_certificate import digest
  8  from fourier import split
  9  from layer_product import WEIGHTS
 10  from fourier_band import Band
 11  from index_coercivity import ordered_layout,assemble,sub
 12  from band_audit import audit
 13  from validate_operations import reference_and_transfer_errors,schur_error
 14  from spectral_residual import verify as verify_residual
 15
 16  def certificate(folder,problem):
 17      sides=json.loads((folder/'band-audit.json').read_bytes())
 18      if sides['model']!=MODEL_SHA or list(map(F,sides['weights']))!=list(WEIGHTS):raise ValueError('wrong reference')
 19      _,c0=split(WEIGHTS)
 20      frame=[Band(j,folder/'full-band') for j in (0,1)]
 21      for side,result in zip(frame,sides['sides']):
 22          if side.l!=result['side']:raise ValueError('wrong layer')
 23          for key in result['blocks']:
 24              if key['file']!=digest(folder/'full-band'/f'{side.prefix}-{key["m"]}-{key["k"]}.npz'):
 25                  raise ValueError('incorrect reference frame binding')
 26      total=index=0;outputs=[]
 27      z=F(problem['index_level']);cut=F(problem['cut'])
 28      for k in range(9):
 29          file=folder/'index-certificate'/f'weighted-K{k}.npz'
 30          M=np.load(file);layout,n=ordered_layout(frame,k,float(cut))
 31          if int(M['maximum_transfer_row'])>180:raise ValueError('sparse row budget violated')
 32          if not all(np.all(np.isfinite(M[name])) for name in ('H','G','E')):raise ValueError('nonfinite moments')
 33          # z and cut below are interpreted as their binary64 values; rounded
 34          # reference eigenvalues are dyadic. No tolerance is used for membership.
 35          if float(M['cut'])!=float(cut) or F.from_float(float(M['level']))!=z:
 36              raise ValueError('different index thresholds')
 37          if not np.array_equal(M['E'],np.concatenate([s[5] for s in layout])):raise ValueError('incomplete low product space')
 38          dim=sum(len(frame[0].E[m,j])*len(frame[1].E[-m,sub(k,j)]) for m in range(-9,10,2) for j in range(9))
 39          if int(M['physical_dimension'])!=dim:raise ValueError('sector dimension mismatch')
 40          total+=dim
 41          op_err,d0,source=reference_and_transfer_errors(frame,sides,layout,k,sub)
 42          eig,error,details=schur_error(M,op_err,d0,float(z))
 43          count=int(sum(x<=error for x in eig))
 44          if count>=len(eig):raise ValueError('insufficient separated positive eigenvalues')
 45          index+=count
 46          outputs.append(dict(k=k,dimension=dim,finite_update=n,index_upper=count,positive_margin=float(eig[count]-error),
 47                          operator_error=error,first_four=list(map(float,eig)),assembly=source,schur=details,moments_sha256=digest(file)))
 48          print('verified momentum',k,'full dimension',dim,'index upper',count,'safe positive margin',eig[count]-error,flush=True)
 49      expected=sum(len(matrix((4,)*9,{},m).states)*len(matrix((2,)*9,{},-m).states) for m in range(-9,10,2))
 50      if total!=expected or total!=14368844:raise ValueError('incomplete global central representation')
 51      intervals=json.loads((folder/'spectral-intervals.json').read_text())
 52      if intervals['model']!=MODEL_SHA or intervals['conditions']!=digest(ROOT/'input/physical_conditions.json'):raise ValueError('incorrect residual scope')
 53      trials=intervals['trials'];ranges=[]
 54      for i,tr in enumerate(trials):
 55          if digest(folder/f'trial-{i}.npy')!=tr['ket']:raise ValueError('integer residual ket mismatch')
 56          e=F(tr['energy']);var=F(tr['variance']);err=F(tr['residual_upper']);lo,hi=map(F,tr['interval'])
 57          if var<0 or err<0 or err**2<var or lo!=e-err or hi!=e+err:raise ValueError('incorrect spectral inclusion')
 58          ranges.append((lo,hi))
 59      ranges.sort()
 60      if len(ranges)!=2 or index!=2 or any(hi>=z for lo,hi in ranges) or ranges[0][1]>=ranges[1][0]:
 61          raise ValueError('inclusion intervals do not exhaust the validated index')
 62      energy=F(trials[0]['energy']);variance=F(trials[0]['variance'])
 63      if tuple(map(F,trials[0]['interval']))!=ranges[0] or energy>=ranges[1][0]:
 64          raise ValueError('ground trial is not isolated below the second interval')
 65      # Spectral inclusion and the certified count give beta <= lambda_2.
 66      # Temple's inequality follows from positivity of
 67      # (H-lambda_1)(H-beta) on the complete central-weight space.
 68      beta=ranges[1][0]
 69      lower=max(ranges[0][0],energy-variance/(beta-energy))
 70      units=(lower.numerator*10**12)//lower.denominator
 71      published=F(units,10**12)-F(1,10**12)
 72      if not published<lower:raise ValueError('invalid outward lower rounding')
 73      return dict(schema='complete-fourier-index-sos-v1',status='CERTIFIED_LOWER',scope='global-ground-energy',
 74              model_sha256=MODEL_SHA,conditions_sha256=digest(ROOT/'input/physical_conditions.json'),
 75              problem_sha256=digest(folder/'global-problem.json'),energy_kind='total',units='J_ref',
 76              full_dimension=8**9,central_dimension=total,momenta=outputs,index_level=str(z),index_upper=index,
 77              residual_intervals=[[str(lo),str(hi)] for lo,hi in ranges],lower_before_decimal_rounding=str(lower),
 78              temple_separation=str(beta-energy),bound=str(published),decimal=f'{float(published):.12f}',rayleigh_upper=trials[0]['energy'],
 79              band_audit_sha256=digest(folder/'band-audit.json'),residual_sha256=digest(folder/'spectral-intervals.json'))
 80
 81  def verify_energy_lower_bound(folder,rebuild=False):
 82      begin=time.monotonic();problem=json.loads((folder/'global-problem.json').read_text())
 83      if (problem['model']!=MODEL_SHA or problem['conditions']!=digest(ROOT/'input/physical_conditions.json')
 84          or problem['shape']!=[3,3] or problem['family']!='complete-fourier-square-index'
 85          or list(map(F,problem['mode_weights']))!=list(WEIGHTS)):raise ValueError('unsupported global problem')
 86      if rebuild:
 87          for name,d in problem['frame_files'].items():
 88              if not name.startswith('band-') or Path(name).name!=name or digest(folder/'full-band'/name)!=d:raise ValueError('invalid retained basis')
 89          sides=[audit(j,folder/'full-band') for j in (0,1)]
 90          (folder/'band-audit.json').write_text(json.dumps(dict(model=MODEL_SHA,weights=list(map(str,WEIGHTS)),sides=sides),indent=2)+'\n')
 91          bands=[Band(j,folder/'full-band') for j in (0,1)]
 92          for k in range(9):assemble(bands,k,float(F(problem['index_level'])),float(F(problem['cut'])),folder/'index-certificate')
 93          del bands
 94          verify_residual(folder)
 95      proof=certificate(folder,problem)
 96      out=folder/'global-receipt.json'
 97      if out.exists():
 98          retained=json.loads(out.read_bytes())
 99          # Roundoff on different BLAS backends can change auxiliary positive
100          # margins. The integer bound and complete inertia must agree exactly.
101          for key in ('model_sha256','problem_sha256','bound','residual_sha256','index_upper','central_dimension'):
102              if retained[key]!=proof[key]:raise ValueError('replayed global certificate differs')
103          if [u['index_upper'] for u in retained['momenta']]!=[u['index_upper'] for u in proof['momenta']]:raise ValueError('momentum counts differ')
104      if rebuild or not out.exists():out.write_text(json.dumps(proof,indent=2)+'\n')
105      print('CERTIFIED GLOBAL SOS',proof['bound'],proof['decimal'],'elapsed',time.monotonic()-begin,flush=True)
106      return proof
107
108  if __name__=='__main__':
109      p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--rebuild',action='store_true');a=p.parse_args()
110      verify_energy_lower_bound(a.folder,a.rebuild)
```

## CONTEXT: index_coercivity.py
`../index_coercivity.py`  sha256 2aa2f5d54202c22c

```
  1  """Birman--Schwinger index certificate for the Fourier-square bilayer bridge.
  2
  3  A complete product eigenframe bounds the complement of each explicitly
  4  updated low-energy subspace. All momentum sectors belong to the result.
  5  """
  6  from pathlib import Path
  7  import argparse,time
  8  import numpy as np
  9  from scipy.linalg import eigh,solve
 10  from scipy.sparse import diags
 11  from fourier_band import Band
 12  from bilayer import matrix
 13
 14  def add(k,q):
 15      return (k//3+q//3)%3*3+(k%3+q%3)%3
 16
 17  def sub(k,q):
 18      return (k//3-q//3)%3*3+(k%3-q%3)%3
 19
 20  def ordered_layout(bands,K,cut):
 21      a,b=bands;out=[];start=0
 22      for m in range(-9,10,2):
 23          for k in range(9):
 24              l=sub(K,k);ea=a.E[m,k];eb=b.E[-m,l]
 25              energy=ea[:,None]+eb+a.offset
 26              i,j=np.nonzero(energy<cut)
 27              if len(i):
 28                  sl=slice(start,start+len(i));start=sl.stop
 29                  out.append((m,k,l,i,j,energy[i,j],sl))
 30      return out,start
 31
 32  class Transfers:
 33      def __init__(self,band):
 34          self.band=band;self.store={};self.max_compressed_row=0
 35      def row_bound(self,matrix):
 36          count=int(max(np.diff(matrix.tocsr().indptr),default=0))
 37          if count>180:raise ValueError('sparse transfer error budget exceeded')
 38          self.max_compressed_row=max(self.max_compressed_row,count)
 39      def get(self,m,k,n,l,ids):
 40          key=(m,k,n,l,tuple(ids))
 41          if key in self.store:return self.store[key]
 42          band=self.band;d=band.d;states,fr=band.coords(m);dest,ff=band.coords(n)
 43          V=band.basis[m,k][:,ids]
 44          if not len(dest) or not V.size:return None
 45          if n==m:
 46              digit=(states//d**8)%d
 47              op=ff[l].conj().T @ diags((d-1)/2-digit) @ fr[k]
 48          elif n==m+2:op=band.upone(m,k,l,0)
 49          elif n==m-2:op=band.upone(n,l,k,0).conj().T
 50          else:raise ValueError('invalid spin component')
 51          self.row_bound(op)
 52          out=band.basis[n,l].conj().T @ (op @ V)
 53          self.store[key]=out
 54          return out
 55      def local(self,m,k,ids):
 56          band=self.band;key=('local',m,k,tuple(ids))
 57          if key not in self.store:
 58              s,f=band.coords(m)
 59              mat=matrix(band.ds,band.hh,m).numeric()
 60              self.row_bound(mat)
 61              term=f[k].conj().T @ mat @ f[k]
 62              self.row_bound(term)
 63              V=band.basis[m,k]
 64              self.store[key]=V.conj().T @ (term @ V[:,ids])
 65          return self.store[key]
 66
 67  def transfer(q):
 68      if not q:return 1.
 69      return .25 if q//3==0 or q%3==0 else .0625
 70
 71  def assemble(bands,K,level,cut,outfolder):
 72      a,b=bands
 73      ops=[Transfers(a),Transfers(b)]
 74      layout,size=ordered_layout(bands,K,cut)
 75      if not size:raise ValueError('empty update')
 76      E=np.concatenate([x[5] for x in layout]);H=np.zeros((size,size),complex);G=np.zeros_like(H);raw=np.zeros_like(H)
 77      coords={(m,k): (i,j,sl) for m,k,l,i,j,e,sl in layout}
 78      start=time.monotonic();weighted_frob2=0.;gram_errors=[];output_blocks=0
 79      for n in range(-9,10,2):
 80          if not any(abs(m-n)<=2 for m,*_ in layout):continue
 81          for kp in range(9):
 82              lp=sub(K,kp);ea=a.E[n,kp];eb=b.E[-n,lp];rows=len(ea)*len(eb)
 83              if not rows:continue
 84              B=np.zeros((rows,size),complex,order='F')
 85              for m,k,l,i,j,e,sl in layout:
 86                  if abs(m-n)>2:continue
 87                  ai,ii=np.unique(i,return_inverse=True);bi,jj=np.unique(j,return_inverse=True)
 88                  L=ops[0].get(m,k,n,kp,ai);R=ops[1].get(-m,l,-n,lp,bi)
 89                  if L is None or R is None:continue
 90                  c=9*transfer(sub(kp,k))*(1 if m==n else .5)
 91                  # Keep the temporary tensor for at most eight columns at once.
 92                  for v in range(0,len(i),8):
 93                      s=slice(v,min(len(i),v+8));cols=slice(sl.start+v,sl.start+s.stop)
 94                      B[:,cols]=c*(L[:,None,ii[s]]*R[None,:,jj[s]]).reshape(rows,-1)
 95                  if m==n and k==kp:
 96                      hl=ops[0].local(m,k,ai);hr=ops[1].local(-m,l,bi)
 97                      ll=np.arange(len(ea))[:,None]*len(eb)+j
 98                      rr=np.arange(len(eb))[:,None]+len(eb)*i
 99                      col=np.arange(sl.start,sl.stop)
100                      B[ll,col]+=hl[:,ii];B[rr,col]+=hr[:,jj]
101                      B[i*len(eb)+j,col]-=e
102              ec=(ea[:,None]+eb+a.offset).ravel()
103              high=ec>=cut
104              if (n,kp) in coords:
105                  i,j,sl=coords[n,kp];p=i*len(eb)+j
106                  H[sl]=B[p]
107                  if np.any(high[p]) or sum(~high)!=len(i):raise ValueError('cut consistency')
108              if rows<=100000:
109                  raw+=B.conj().T @ B
110              else:raise ValueError('unexpected large momentum block')
111              # The complete complement contributes to the Schur bound; levels
112              # with zero update amplitude still belong to the verified frame.
113              Q=B[high]/np.sqrt(ec[high,None]-level)
114              G+=Q.conj().T @ Q
115              qnorm=float(np.linalg.norm(Q.ravel()))
116              weighted_frob2+=qnorm*qnorm
117              gram_errors.append((8*Q.shape[0]+40)*2**-53*qnorm*qnorm)
118              output_blocks+=rows
119          print('assembled',K,'magnetic block',n,'seconds',time.monotonic()-start,flush=True)
120      err=np.linalg.norm(H-H.conj().T)
121      if err>1e-7:raise ValueError(('asymmetric D',err))
122      H=(H+H.conj().T)/2;G=(G+G.conj().T)/2
123      of=outfolder/f'weighted-K{K}.npz'
124      np.savez(of,E=E,H=H,G=G,raw=raw,cut=cut,level=level,weighted_frob2=weighted_frob2,gram_error=sum(gram_errors),touched_rows=output_blocks,source_hermiticity_error=err,maximum_transfer_row=max(op.max_compressed_row for op in ops),physical_dimension=sum(len(a.E[m,k])*len(b.E[-m,sub(K,k)]) for m in range(-9,10,2) for k in range(9)))
125      reduced=np.diag(E-level)+H @ solve(H+G,H,assume_a='her')
126      en=eigh(reduced,eigvals_only=True,subset_by_index=[0,min(9,size-1)])
127      print('weighted K',K,'margins',en,'size',size,'seconds',time.monotonic()-start,flush=True)
128      return en
129  if __name__=='__main__':
130      p=argparse.ArgumentParser();p.add_argument('bands',type=Path);p.add_argument('output',type=Path)
131      p.add_argument('--level',type=float,default=-29.445);p.add_argument('--cut',type=float,default=-28.7);p.add_argument('--k',type=int,nargs='+',default=[0,1,4])
132      a=p.parse_args();bands=[Band(i,a.bands) for i in (0,1)]
133      print('loaded complete reference frames',flush=True)
134      for k in a.k:assemble(bands,k,a.level,a.cut,a.output)
```

## CONTEXT: validate_operations.py
`../validate_operations.py`  sha256 8749590bc6082f3b

```
  1  """Arithmetic envelope for complete Fourier product transfers and compressed Gram."""
  2  from math import sqrt
  3  import numpy as np
  4  from band_audit import gamma,up,fro,matrix_bound
  5
  6  def small_norms(matrix):
  7      e,V=np.linalg.eigh((matrix+matrix.conj().T)/2)
  8      orth=up(fro(V.conj().T @ V-np.eye(len(e)))+gamma(8*len(e)+16)*matrix_bound(V)*fro(V))
  9      r=up(fro(matrix @ V-V*e)+gamma(8*len(e)+16)*matrix_bound(matrix)*fro(V))
 10      delta=up((r+2*max(abs(e))*orth)/(1-orth))
 11      return e,delta
 12
 13  def product_transfer_error(op_cap,n,columns):
 14      """Physical-coordinate Fourier compression, then Vout* M Vin[:,columns].
 15
 16      The frame used here is the unpolarized input frame, of norm < 1.001.
 17      The error in moving to its polar factor is counted once for the complete
 18      global transfer. The exact momentum Fourier blocks are orthonormal.
 19      """
 20      # Each point spin is diagonal or a weighted partial permutation. Its
 21      # C3^2 block has at most nine nonzeros per basis column. Local H has at
 22      # most 73 distinct outputs per configuration, independently of terms.
 23      # Combining momentum orbit sums can enlarge |M| by at most nine in norm.
 24      sparse_absolute=9*op_cap
 25      thin_frob=1.001*sqrt(columns)
 26      # Complete frame Vout has entrywise absolute spectral norm <= sqrt(n)*1.001.
 27      # The two factors of sqrt(n) that a naive norm-product bound would assign
 28      # to Vin and Vout are unnecessary: M Vin is bounded in Frobenius norm first.
 29      err_in=up((gamma(8*9*180+160)*sparse_absolute+gamma(8*180+160)*sparse_absolute)*thin_frob)
 30      return up(1.001*err_in+gamma(8*n+16)*sqrt(max(n,1))*1.002*(op_cap*thin_frob+err_in))
 31
 32  def reference_and_transfer_errors(b,audit,layout,K,sub):
 33      # Bound concatenated (H-E)P errors in Frobenius norm without loading B.
 34      from index_coercivity import transfer
 35      oa,ob=[x['orth'] for x in audit['sides']]
 36      # h<=262.35. Tensor polar-frame error is at most (oa+ob+oa*ob).
 37      polar=up((oa+ob+oa*ob)*(2+oa+ob+oa*ob)*262.35)
 38      # Reference-diagonal replacement changes the D operator on P by delta0.
 39      d0=up(sum(z['reference_error'] for z in audit['sides'])+4e-13)
 40      blocks=[]
 41      for n in range(-9,10,2):
 42          for kp in range(9):
 43              lp=sub(K,kp);na=len(b[0].E[n,kp]);nb=len(b[1].E[-n,lp])
 44              if not na or not nb:continue
 45              block=0.
 46              for m,k,l,i,j,e,sl in layout:
 47                  if abs(n-m)>2:continue
 48                  count=len(i);ai=len(np.unique(i));bi=len(np.unique(j))
 49                  aerr=product_transfer_error(2.,na,ai)
 50                  berr=product_transfer_error(1.,nb,bi)
 51                  # Each individual column index is repeated at most the number
 52                  # of opposite-species states in this source block.
 53                  rep_a=int(np.bincount(i).max());rep_b=int(np.bincount(j).max())
 54                  norm=9*transfer(sub(kp,k))*(1 if n==m else .5)
 55                  # Use column 2-norm and the separable exact product; the one-spin
 56                  # bounds 2 and 1 also cover the raising and lowering operators.
 57                  x=norm*(1.004*aerr*sqrt(rep_a)+2.008*berr*sqrt(rep_b)+aerr*berr*sqrt(count)+gamma(25)*2.01*sqrt(count))
 58                  if n==m and k==kp:
 59                      # Intralayer triangle bounds for exchange and chirality.
 60                      hbound=(210.,45.)
 61                      x+=product_transfer_error(hbound[0],na,ai)*sqrt(rep_a)+product_transfer_error(hbound[1],nb,bi)*sqrt(rep_b)
 62                      x+=gamma(32)*350*sqrt(count)
 63                  block+=x*x
 64              if block:blocks.append(block)
 65      ncols=sum(len(s[3]) for s in layout)
 66      arith=up(sqrt(sum(blocks)))
 67      # Use operator rather than Frobenius norm for the two global polar and
 68      # reference errors. Both projectors onto the selected coordinates have norm 1.
 69      return up(arith+polar+d0),d0,dict(arithmetic=arith,polar=polar,reference=d0)
 70
 71  def schur_error(moments,b_error,d0,level):
 72      H,G,E=moments['H'],moments['G'],moments['E']
 73      g=float(moments['cut'])-level-d0
 74      if g<=0:raise ValueError('nonpositive complement')
 75      # In the coordinate representation of the unpolarized frame, the output
 76      # transfers have been compared to exactly polar-orthonormal coordinates.
 77      # A scalar reference shift on the full Hilbert space requires no change
 78      # of the product projections or cut selection.
 79      he,he_error=small_norms(H)
 80      hnorm=up(max(abs(he))+he_error)
 81      hraw=b_error+up(float(moments['source_hermiticity_error']))/2
 82      t_floor=float(he[0])-he_error-hraw
 83      if t_floor<=0:raise ValueError('P*D P is not certified positive')
 84
 85      wt=up(sqrt(float(moments['weighted_frob2']))+1e-8)
 86      gamma_weight=up(1/g**.5*b_error+wt*(d0+2e-12)/(2*g)+2e-10)
 87      gerr=up(2*wt*gamma_weight+gamma_weight**2+2*float(moments['gram_error'])+gamma(2000)*wt**2)
 88      mnorm,mdiff=small_norms(H+G)
 89      mu=up(hraw+gerr+gamma(4)*hnorm)
 90      margin=float(mnorm[0])-mdiff-mu
 91      if margin<=0:raise ValueError('uncertified Schur inverse')
 92      from scipy.linalg import solve
 93      Y=solve(H+G,H,assume_a='her')
 94      resid=up(fro((H+G) @ Y-H)+gamma(8*len(H)+24)*matrix_bound(H+G)*fro(Y))
 95      yn=up(hnorm/(float(mnorm[0])-mdiff)+resid/(float(mnorm[0])-mdiff))
 96      # Exact Y is close to the retained solve. Bound H T^{-1} H by two
 97      # applications of the inverse perturbation identity in operator norm.
 98      solver=up((hnorm+hraw)*(resid+hraw+mu*yn)/margin+hraw*yn)
 99      A=np.diag(E-level)+H @ Y
100      mul=up(gamma(8*len(H)+28)*matrix_bound(H)*fro(Y)+3e-11)
101      e,ediff=small_norms((A+A.conj().T)/2)
102      delta=up(solver+mul+ediff+d0)
103      return list(e[:4]),delta,dict(transfer=b_error,weighted_gram=gerr,normal_matrix=mu,compression_positive_floor=t_floor,normal_positive_floor=margin,solve=solver,roundoff=mul+ediff,reference=d0)
```

## CONTEXT: band_audit.py
`../band_audit.py`  sha256 d9c5454f0fad7d8f

```
 1  """Certified backward-error enclosures for the complete product reference frame.
 2
 3  Binary64 inputs are interpreted exactly. Matrix product error bounds use
 4  absolute sums and the standard gamma_n bound, with outward scalar margins.
 5  """
 6  import argparse,json,time
 7  from pathlib import Path
 8  from fractions import Fraction as F
 9  import numpy as np
10  from scipy.sparse import diags
11  from bilayer import matrix,physical,transform,MODEL_SHA
12  from gram import characters
13  from fourier_band import Band
14  from layer_product import WEIGHTS
15  from fourier import split
16  from tangent_certificate import digest
17
18  def gamma(n):
19      u=2.**-53
20      if n*u>=.01:raise ValueError('dot too long for declared error bound')
21      return n*u/(1-n*u)
22
23  def up(a):
24      # Scalar arithmetic and reductions of nonnegative terms are covered by
25      # the explicit margins in their callers. Include a final outward slack.
26      return float(np.nextafter(float(a)*(1+2e-11)+1e-21,np.inf))
27
28  def fro(a):
29      if not a.size:return 0.
30      return up(float(np.linalg.norm(a.ravel()))*(1+gamma(8*a.size)))
31
32  def matrix_bound(a):
33      if not a.size:return 0.
34      return up(np.sqrt(np.max(abs(a).sum(axis=1))*np.max(abs(a).sum(axis=0)))*(1+gamma(8*max(a.shape))))
35
36  def audit(side,folder):
37      start=time.monotonic();band=Band(side,folder);tot=0;logs=[]
38      for m in range(-9,10,2):
39          act=matrix(band.ds,band.ref,m);states,frames=band.coords(m)
40          pmat=act.numeric()
41          # Act.normalized entries use the exact integer coefficients and
42          # positive square roots of the diagonal metric. The each-entry
43          # relative error is covered by gamma_32 on real and imaginary parts.
44          absrows=np.asarray(abs(pmat).sum(axis=1)).ravel();L=up(max(absrows,default=0.)*(1+gamma(32)))
45          rows=max(np.diff(pmat.indptr),default=0)
46          for k in range(9):
47              V=band.basis[m,k];e=band.E[m,k];n=len(e);f=frames[k]
48              if V.shape!=(n,n) or f.shape[1]!=n or not np.all(np.isfinite(V)) or not np.all(np.isfinite(e)):
49                  raise ValueError('incomplete or nonfinite frame')
50              tot+=n
51              if not n:continue
52              # Momentum frames have disjoint column supports and at most nine
53              # unit phases per column. Check the defining exact labels rather
54              # than trusting trigonometric calls at certificate verification.
55              if max(np.diff(f.indptr),default=0)>9:raise ValueError('orbit too long')
56              h=(f.conj().T @ pmat @ f).tocsr()
57              rown=max(np.diff(h.indptr),default=0)
58              a=matrix_bound(V);normV=fro(V)
59              C=V.conj().T @ V
60              C.flat[::n+1]-=1
61              # gamma times || |V| ||_2 * ||V||_F bounds the Frobenius error
62              # in each full Gram matrix, without summing n^2 absolute errors.
63              orth=up(fro(C)+gamma(8*n+8)*a*normV)
64              # Coefficient and Fourier multiplication error in the complete
65              # compressed operator, then sparse matrix times the dense frame.
66              herr=up(9*max(1,L)*gamma(8*9*max(rows,1)+160))
67              residual=up(fro(h @ V-V*e)+herr*normV+
68                          (9*max(1,L)*gamma(8*rown+20)+max(abs(e))*gamma(12))*normV)
69              if orth>=1e-6 or residual>=.00002:raise ValueError(('reference frame failed',side,m,k,orth,residual))
70              logs.append(dict(m=m,k=k,n=n,orth=orth,residual=residual,max_abs_energy=up(max(abs(e))),
71                               file=digest(folder/f'{band.prefix}-{m}-{k}.npz')))
72          print('verified reference',side,m,'blocks',len(logs),'seconds',time.monotonic()-start,flush=True)
73      expected=sum(len(matrix(band.ds,{},m).states) for m in range(-9,10,2))
74      if tot!=expected:raise ValueError('incomplete magnetic space')
75      # The exact orthonormal polar factor lies within orth of the given V.
76      # Reference diagonalization via HV-VE costs residual + 2 Emax*orth,
77      # with a factor (1-orth)^(-1/2) for V inverse.
78      orth=max(q['orth'] for q in logs);res=max(q['residual'] for q in logs)
79      emax=max(q['max_abs_energy'] for q in logs)
80      dH=up((res+2*emax*orth)/(1-orth))
81      return dict(side=side,coordinates=tot,orth=orth,residual=res,max_abs_energy=emax,
82                  reference_error=dH,blocks=logs)
83
84  if __name__=='__main__':
85      p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
86      result=[audit(j,a.folder) for j in (0,1)]
87      z=dict(model=MODEL_SHA,weights=list(map(str,WEIGHTS)),sides=result)
88      dest=a.output/'band-audit.json'
89      dest.write_text(json.dumps(z,indent=2)+'\n')
90      print('reference operator errors',[q['reference_error'] for q in result],flush=True)
```

## CONTEXT: spectral_residual.py
`../spectral_residual.py`  sha256 d238bc5a7e869458

```
 1  """Exact spectral-inclusion intervals from integral complete-system trial kets."""
 2  from pathlib import Path
 3  from fractions import Fraction as F
 4  from math import lcm
 5  import argparse,json,time
 6  import numpy as np
 7  from bilayer import MODEL_SHA,ROOT
 8  from tangent_certificate import Space,digest,root_up,isum
 9
10  def action_row_cap(s):
11      den=lcm(1,*(4*z.denominator for z in s.hcross.values()),*(v[1].scale for v in s.layers))
12      bound=sum(max(int(np.max(np.asarray((abs(a.kr)+abs(a.ki)).sum(axis=1))))*(den//a.scale) for a in v.values()) for v in s.layers)
13      return bound+sum(abs(int(den*q/4))*19 for q in s.hcross.values())
14  def metric_norm_squared(metric,values):
15      # Both operands can have more than 40 significant bits after H acts.
16      # Split before squaring. Each limb dot is summed by checked chunks.
17      base=1<<18
18      total=0
19      for d in np.unique(metric):
20          a=values[metric==d].ravel();limbs=[]
21          while np.any(a):
22              b=a%base
23              a=(a-b)//base
24              if np.any(a<0):
25                  # Signed quotient with a finite representation for negatives.
26                  neg=(a<0)&(b!=0);b[neg]-=base;a[neg]+=1
27              limbs.append(b)
28          for i,x in enumerate(limbs):
29              for j in range(i+1):
30                  total+=int(d)*(1 if i==j else 2)*base**(i+j)*isum(x*limbs[j])
31      return total
32
33  def verify(folder):
34      start=time.monotonic();s=Space();out=[];cap=action_row_cap(s)
35      for j in range(2):
36          file=folder/f'trial-{j}.npy';q=np.load(file,allow_pickle=False)
37          if q.shape!=(s.size,2) or q.dtype!=np.int32 or cap*max(abs(int(q.min())),abs(int(q.max())))>=2**61:raise ValueError('invalid integer witness')
38          h,den=s.action(q,s.hcross,True)
39          nn,ni=s.inner(q,q);e,im=s.inner(q,h);second=metric_norm_squared(s.metric,h)
40          if not nn or ni or im:raise ValueError('invalid real expectation')
41          en=F(e,den*nn);variance=F(second,den**2*nn)-en**2
42          res=root_up(variance)
43          out.append(dict(ket=digest(file),energy=str(en),variance=str(variance),residual_upper=str(res),interval=[str(en-res),str(en+res)]))
44          print(j,'energy',float(en),'residual',float(res),'interval',float(en-res),float(en+res),'seconds',time.monotonic()-start,flush=True)
45      result=dict(model=MODEL_SHA,conditions=digest(ROOT/'input/physical_conditions.json'),scope='full finite Hamiltonian, central integer magnetic weight',trials=out)
46      file=folder/'spectral-intervals.json'
47      if file.exists() and json.loads(file.read_bytes())!=result:raise ValueError('integer spectral replay differs')
48      if not file.exists():file.write_text(json.dumps(result,indent=2)+'\n')
49      return result
50  if __name__=='__main__':
51      p=argparse.ArgumentParser();p.add_argument('folder',type=Path);verify(p.parse_args().folder)
```

## CONTEXT: global-receipt.json
`../../../../autoTQFT-data/work/runs/fibonacci-accuracy-20261114/global-receipt.json`  sha256 ac2c94e3e6f5161e

```
  1  {
  2    "schema": "complete-fourier-index-sos-v1",
  3    "status": "CERTIFIED_LOWER",
  4    "scope": "global-ground-energy",
  5    "model_sha256": "7830f41caddc81d02c7a04516e739e525ec387e6b9a02e334f63984de943ed97",
  6    "conditions_sha256": "982d94f5263dab27ed1b22ccdc94386cb1c9a6177cf83e1e55666e7421160d47",
  7    "problem_sha256": "7c8d19d78b4ba185dde6d90a5c738d55289189602b410df3a6dee0107c3cec4e",
  8    "energy_kind": "total",
  9    "units": "J_ref",
 10    "full_dimension": 134217728,
 11    "central_dimension": 14368844,
 12    "momenta": [
 13      {
 14        "k": 0,
 15        "dimension": 1596620,
 16        "finite_update": 302,
 17        "index_upper": 2,
 18        "positive_margin": 0.15615827436639645,
 19        "operator_error": 0.00041196573599396004,
 20        "first_four": [
 21          -0.059845744268792446,
 22          -0.030129762091883817,
 23          0.1565702401023904,
 24          0.17717298569980325
 25        ],
 26        "assembly": {
 27          "arithmetic": 1.029864111773697e-06,
 28          "polar": 6.384625373799161e-06,
 29          "reference": 1.3063824704361204e-06
 30        },
 31        "schur": {
 32          "transfer": 8.720871956183399e-06,
 33          "weighted_gram": 0.00013111866985983476,
 34          "normal_matrix": 0.00013983954188522064,
 35          "compression_positive_floor": 1.419584893325849,
 36          "normal_positive_floor": 1.4833835200661294,
 37          "solve": 0.0004106589932910905,
 38          "roundoff": 3.6022419397574784e-10,
 39          "reference": 1.3063824704361204e-06
 40        },
 41        "moments_sha256": "2912cb12f924eb78d054fc01687db30b8f2130ef83b66708ca6cb47848852512"
 42      },
 43      {
 44        "k": 1,
 45        "dimension": 1596528,
 46        "finite_update": 306,
 47        "index_upper": 0,
 48        "positive_margin": 0.06426727058175215,
 49        "operator_error": 0.0004150527375354957,
 50        "first_four": [
 51          0.06468232331928764,
 52          0.08373217800910494,
 53          0.20457934633701752,
 54          0.21799622684982736
 55        ],
 56        "assembly": {
 57          "arithmetic": 1.048924724209333e-06,
 58          "polar": 6.384625373799161e-06,
 59          "reference": 1.3063824704361204e-06
 60        },
 61        "schur": {
 62          "transfer": 8.739932568619416e-06,
 63          "weighted_gram": 0.00013243383312752047,
 64          "normal_matrix": 0.00014117376576743915,
 65          "compression_positive_floor": 1.4728860625938724,
 66          "normal_positive_floor": 1.5274114975483286,
 67          "solve": 0.00041374598235550665,
 68          "roundoff": 3.727012518419215e-10,
 69          "reference": 1.3063824704361204e-06
 70        },
 71        "moments_sha256": "7546bf7662d02678a460af913c9d9505771e15f809fd9c587c420ab3f898d664"
 72      },
 73      {
 74        "k": 2,
 75        "dimension": 1596528,
 76        "finite_update": 306,
 77        "index_upper": 0,
 78        "positive_margin": 0.06426727058171658,
 79        "operator_error": 0.0004150527375444983,
 80        "first_four": [
 81          0.06468232331926108,
 82          0.08373217800907634,
 83          0.20457934633698485,
 84          0.2179962268497934
 85        ],
 86        "assembly": {
 87          "arithmetic": 1.048924724209333e-06,
 88          "polar": 6.384625373799161e-06,
 89          "reference": 1.3063824704361204e-06
 90        },
 91        "schur": {
 92          "transfer": 8.739932568619416e-06,
 93          "weighted_gram": 0.00013243383312752,
 94          "normal_matrix": 0.0001411737657683747,
 95          "compression_positive_floor": 1.4728860625938658,
 96          "normal_positive_floor": 1.5274114975483144,
 97          "solve": 0.0004137459823625729,
 98          "roundoff": 3.727031882213344e-10,
 99          "reference": 1.3063824704361204e-06
100        },
101        "moments_sha256": "0f2a5a4769c9acd97f20dbd4a3c81a50ec80ff83558ab7fbcbe1e28fa882843e"
102      },
103      {
104        "k": 3,
105        "dimension": 1596528,
106        "finite_update": 306,
107        "index_upper": 0,
108        "positive_margin": 0.06426727058172685,
109        "operator_error": 0.00041505273753759145,
110        "first_four": [
111          0.06468232331926443,
112          0.08373217800907976,
113          0.20457934633698885,
114          0.2179962268497981
115        ],
116        "assembly": {
117          "arithmetic": 1.048924724209333e-06,
118          "polar": 6.384625373799161e-06,
119          "reference": 1.3063824704361204e-06
120        },
121        "schur": {
122          "transfer": 8.739932568619416e-06,
123          "weighted_gram": 0.0001324338331275208,
124          "normal_matrix": 0.0001411737657669051,
125          "compression_positive_floor": 1.4728860625938685,
126          "normal_positive_floor": 1.527411497548329,
127          "solve": 0.00041374598235117266,
128          "roundoff": 3.7270768160600616e-10,
129          "reference": 1.3063824704361204e-06
130        },
131        "moments_sha256": "d0bceeae4953f602fc84f52da7896a9a2b5131af7410e71640c24262a2a6488a"
132      },
133      {
134        "k": 4,
135        "dimension": 1596528,
136        "finite_update": 308,
137        "index_upper": 0,
138        "positive_margin": 0.0965114670369337,
139        "operator_error": 0.00039283826140422515,
140        "first_four": [
141          0.09690430529833792,
142          0.20153912899764417,
143          0.25622453162231523,
144          0.3523844553796277
145        ],
146        "assembly": {
147          "arithmetic": 9.913804266718683e-07,
148          "polar": 6.384625373799161e-06,
149          "reference": 1.3063824704361204e-06
150        },
151        "schur": {
152          "transfer": 8.682388271080801e-06,
153          "weighted_gram": 0.0001315577575243525,
154          "normal_matrix": 0.00014024014586677582,
155          "compression_positive_floor": 1.488664512074112,
156          "normal_positive_floor": 1.5511029651066297,
157          "solve": 0.0003915314901868496,
158          "roundoff": 3.8873908257938115e-10,
159          "reference": 1.3063824704361204e-06
160        },
161        "moments_sha256": "c4c577ff91926ab340c31e76d97b259905b11ad2e8a44b22bd55f505d420268c"
162      },
163      {
164        "k": 5,
165        "dimension": 1596528,
166        "finite_update": 308,
167        "index_upper": 0,
168        "positive_margin": 0.09651146703692881,
169        "operator_error": 0.0003928382614058095,
170        "first_four": [
171          0.09690430529833462,
172          0.20153912899764165,
173          0.25622453162228354,
174          0.3523844553795968
175        ],
176        "assembly": {
177          "arithmetic": 9.913804266718683e-07,
178          "polar": 6.384625373799161e-06,
179          "reference": 1.3063824704361204e-06
180        },
181        "schur": {
182          "transfer": 8.682388271080801e-06,
183          "weighted_gram": 0.0001315577575243523,
184          "normal_matrix": 0.00014024014586752604,
185          "compression_positive_floor": 1.4886645120741089,
186          "normal_positive_floor": 1.551102965106632,
187          "solve": 0.0003915314901864601,
188          "roundoff": 3.8874105646614826e-10,
189          "reference": 1.3063824704361204e-06
190        },
191        "moments_sha256": "9fbc98024fc2db4b78f7ec7074316afdd7088500ca0d6a348f03f3bcdf53beb5"
192      },
193      {
194        "k": 6,
195        "dimension": 1596528,
196        "finite_update": 306,
197        "index_upper": 0,
198        "positive_margin": 0.06426727058175631,
199        "operator_error": 0.0004150527375289746,
200        "first_four": [
201          0.06468232331928529,
202          0.08373217800910208,
203          0.20457934633701333,
204          0.21799622684982356
205        ],
206        "assembly": {
207          "arithmetic": 1.048924724209333e-06,
208          "polar": 6.384625373799161e-06,
209          "reference": 1.3063824704361204e-06
210        },
211        "schur": {
212          "transfer": 8.739932568619416e-06,
213          "weighted_gram": 0.00013243383312752072,
214          "normal_matrix": 0.00014117376576775395,
215          "compression_positive_floor": 1.4728860625938711,
216          "normal_positive_floor": 1.5274114975483328,
217          "solve": 0.0004137459823526667,
218          "roundoff": 3.7269757068942655e-10,
219          "reference": 1.3063824704361204e-06
220        },
221        "moments_sha256": "e0e2d3155b9f68b09150ca1b7d7419ae4e93c3e14bbe5c7fc88217d679622d93"
222      },
223      {
224        "k": 7,
225        "dimension": 1596528,
226        "finite_update": 308,
227        "index_upper": 0,
228        "positive_margin": 0.09651146703698922,
229        "operator_error": 0.0003928382614003118,
230        "first_four": [
231          0.09690430529838953,
232          0.20153912899769566,
233          0.2562245316222887,
234          0.3523844553796021
235        ],
236        "assembly": {
237          "arithmetic": 9.913804266718683e-07,
238          "polar": 6.384625373799161e-06,
239          "reference": 1.3063824704361204e-06
240        },
241        "schur": {
242          "transfer": 8.682388271080801e-06,
243          "weighted_gram": 0.00013155775752435265,
244          "normal_matrix": 0.00014024014586692309,
245          "compression_positive_floor": 1.488664512074123,
246          "normal_positive_floor": 1.5511029651066417,
247          "solve": 0.0003915314901833483,
248          "roundoff": 3.887386705059338e-10,
249          "reference": 1.3063824704361204e-06
250        },
251        "moments_sha256": "e632c40a60161951dfdfe506c133604faf0be61ded1c0ccf2523a8299907bd66"
252      },
253      {
254        "k": 8,
255        "dimension": 1596528,
256        "finite_update": 308,
257        "index_upper": 0,
258        "positive_margin": 0.09651146703693449,
259        "operator_error": 0.0003928382613970982,
260        "first_four": [
261          0.09690430529833159,
262          0.20153912899763696,
263          0.25622453162231296,
264          0.35238445537962565
265        ],
266        "assembly": {
267          "arithmetic": 9.913804266718683e-07,
268          "polar": 6.384625373799161e-06,
269          "reference": 1.3063824704361204e-06
270        },
271        "schur": {
272          "transfer": 8.682388271080801e-06,
273          "weighted_gram": 0.00013155775752435268,
274          "normal_matrix": 0.00014024014586772849,
275          "compression_positive_floor": 1.4886645120741144,
276          "normal_positive_floor": 1.5511029651066366,
277          "solve": 0.0003915314901825663,
278          "roundoff": 3.887362389740464e-10,
279          "reference": 1.3063824704361204e-06
280        },
281        "moments_sha256": "054fee2bcf8039c293a216aa1e2a688b84addff61fcd3cefd9f58c8bdf245e7e"
282      }
283    ],
284    "index_level": "-8282401189711053/281474976710656",
285    "index_upper": 2,
286    "residual_intervals": [
287      [
288        "-306068529786258652698542217814421530355944863735171/10392900546726245392577784842415493444658507284480",
289        "-306068183347738319495439117406256335203995547951741/10392900546726245392577784842415493444658507284480"
290      ],
291      [
292        "-917629101266230714943544205070171048793853859767383/31178701558701224946374376048901225334369186480128",
293        "-917627981841172358894390201801782632045171039755177/31178701558701224946374376048901225334369186480128"
294      ]
295    ],
296    "lower_before_decimal_rounding": "-18541910303720473913704903212345337540390419880287364174521094951984706/629611737050980437188640197993344946587618349654220298101402902923525",
297    "temple_separation": "75553408446117652462636823759201393590514201958506435772168348350823/4089923761860567533401664444160414641535105315125082296669130761175040",
298    "bound": "-3681219157097/125000000000",
299    "decimal": "-29.449753256776",
300    "rayleigh_upper": "-3863125773135197423046/131176846930598631055",
301    "band_audit_sha256": "c7d141271a0a985f774868ae98151302985ccde716969537b8bf5f40389aeff0",
302    "residual_sha256": "5a0853b25e6a3ec31a93495ebd2e1c9ce25b56cde4f59a3f81f0e1bf467df39c"
303  }
```

## CONTEXT: local-ceiling.json
`../../../../autoTQFT-data/work/runs/fibonacci-accuracy-20261114/local-ceiling.json`  sha256 01a81b7459ac9698

```
 1  {
 2    "schema": "complete-tangent-energy-ceiling-v1",
 3    "status": "CERTIFIED_COMPLETE_RELAXATION_CEILING",
 4    "model_sha256": "7830f41caddc81d02c7a04516e739e525ec387e6b9a02e334f63984de943ed97",
 5    "predecessor": "246e5a1860403bf8dadce6116b76a37079ec60afe103b724c9613a5c47660711",
 6    "manifest": "2dc0ffa1f8832f2c36d31bd472bfc14e0105325379a10e3723aa37de8cec3651",
 7    "tangent_energy": "-27324445131649712798341613/1208484396348905847204800",
 8    "step": "229585/536870912",
 9    "exact_upper": "-308092257141485801430444442833627501895784467094603558481199/10461487969232985183575431274711155682466292067058907794860",
10    "upper_display": -29.450137308151444,
11    "quadratic_padding": "199057290708810232441287682895875/3544290922126670780112021148145811456",
12    "linear_padding": "2284525758825417252589088335168358965361728614575/523045020505941808956982574394702941459492289681888903168"
13  }
```

## PROOF: global-spectral-proof.md
`../journal/global-spectral-proof.md`  sha256 cc95842583c1f10a

```
 1  # Complete 3 by 3 SOS and the ground energy
 2
 3  The result concerns the original periodic Fibonacci bilayer at unit coupling. Let H be its Hamiltonian in units of J_ref. The complete positive-density relaxation adds one common physical density operator whose partial traces are the existing whole-layer and strip variables. All shared-row and six-spin constraints still hold. Its dual asks for H−L I to be positive on the complete finite Hilbert space. The following calculation certifies
 4
 5      H ≥ −(3681219157097/125000000000) I.
 6
 7  The nine rungs have dimension 8 each. Every total-spin representation contains magnetic weight zero, since the sum of the eighteen site spins is an integer. H commutes with joint SU(2) rotations by its verified exchange and scalar-chirality decomposition. Consequently its full spectrum occurs in the weight-zero representation, of dimension 14,368,844. All nine translation momenta in this space are included.
 8
 9  ## A reference operator with a positive remainder
10
11  For each Cartesian spin component, the physical interlayer coupling matrix has the three Fourier-star eigenvalues 1, 1/4 and 1/16. They follow by exact Fourier inversion of its nine-by-nine periodic coefficients. For each star with transfer f choose weight w, respectively 1/2, 9/130 and 4/313. Completing the square of the two layer spin operators with coefficients √w and f/(2√w) gives H = H₀ + D with D ≥ 0. Conjugate pairs of momenta are taken together. H₀ is the sum of two single-layer operators and a scalar. The on-site spin-square contribution to the scalar is included.
12
13  Let F be the tensor product of exact unitary polar factors of the stored single-layer frames in their translation and magnetic blocks. Diagonal E consists of sums of the two stored layer energies and the scalar. The reference audit bounds ||F† H₀ F − E|| by δ. Thus in these coordinates
14
15      H ≥ E − δ I + D,       D = F† (H−H₀) F ≥ 0.
16
17  Here and below H on the left is in F coordinates. The upper bound δ is less than 0.000002. All product energies, including the ones outside the following finite correction, are retained.
18
19  ## Bounding the number of eigenvalues below a fixed level
20
21  Work in one total momentum. Fix z at the stored binary64 representation of −29.425 and select the columns P of the coordinate basis with stored E below the −28.7 cutoff. Let Q project onto the other coordinates. Let B = DP and T = P†DP. Interval estimates give T > 0 in each sector. Projection onto the range of D^(1/2)P gives D ≥ B T⁻¹ B†. This gives the operator lower comparison
22
23      H − z I ≥ E − (z+δ)I + B T⁻¹ B†.
24
25  The Q diagonal block of E−(z+δ)I has positive lower bound about 0.725. Eliminate Q by a Schur complement and the finite-rank inverse identity. The negative index of the lower comparison equals that of
26
27      P† E P − (z+δ)I + T [T + B† Q (E−z−δ)⁻¹ Q B]⁻¹ T.
28
29  Only Q coordinates occur inside the inverse of E−z−δ. This formula requires both T and the bracketed matrix to be positive. Their positive spectral margins are checked. By eigenvalue monotonicity, any upper bound on this negative index bounds the number of eigenvalues of the physical H below z. There are 302 to 308 selected product columns per momentum. Every omitted column contributes through the complete complement. Comparison of the unweighted compressed first and second moments with an independent physical-space contraction agreed to within 5 × 10⁻¹³ in their spectra for the three inequivalent momenta.
30
31  The sector (0,0) has at most two eigenvalues below z. Its third finite eigenvalue has verified positive margin greater than 0.15. Every other momentum has no eigenvalues below z. Its lowest verified margin exceeds 0.064. The full count is at most two.
32
33  ## Arithmetic bounds
34
35  Each complex binary64 number in a saved frame is a specific dyadic rational. The computed Fourier entries are square roots of the positive integer orbit lengths and the three explicit cube roots of unity. The single-spin and reference Hamiltonian coefficients are rebuilt from rational physical coefficients and the divided-power metric. All errors discussed here are deterministic norm bounds for binary64 arithmetic with unit roundoff 2⁻⁵³.
36
37  For a complex dot of length n use γ₈ₙ₊₁₆, where γ_j = ju/(1−ju). The componentwise matrix-product estimate is γ |A| |B|, with entrywise absolute values. The Frobenius bound uses || |A| ||₂ ≤ √(|| |A| ||₁ || |A| ||∞) and ||B||_F. The verifier also inflates each nonnegative norm reduction, including the final scalar operations. The added absolute allowances also dominate a possible subnormal rounding error accumulated over these finite matrix sizes. The sparse row counts cover coefficient assembly and the disjoint Fourier supports, which have at most nine entries each.
38
39  For every stored square frame V with energy vector e, the verifier bounds ||V†V−I|| by ε and ||H_layer V−V diag(e)|| by ρ. The exact unitary polar factor is within ε of V. Its reference diagonalization error is at most (ρ + 2 max|e_i| ε)/(1−ε). Summing the two layer errors and enclosing the scalar gives δ. All the single-layer coordinates that can occur at total weight zero are accounted for directly, including negative magnetic weights.
40
41  A spin matrix element between momentum eigenstates acquires a translation phase. Combining the two phases in each physical exchange gives nine times the exact Fourier transfer at their momentum difference. A raising/lowering contribution carries a further factor 1/2. The verifier computes all target magnetic blocks and full output coordinates of the selected columns of D, with exact zero elsewhere from spin and momentum selection. For each single-site compressed transfer it bounds sparse-assembly error and two matrix-product errors. The one-spin norms are bounded by 2 and 1 on the two species. The absolute physical intralayer term sums are below 210 and 45. The tensor polar-coordinate error is bounded once on the whole operator. This gives an operator bound b on the error of the computed columns of B. The same b bounds the error of their P block T before symmetrization.
42
43  For the Q block put A = Q B / √(E−z−δ), interpreted row by row. If a bounds the Frobenius norm of the computed weighted matrix, the weight error is bounded by b/√g + a(δ+2 × 10⁻¹²)/(2g), up to the explicitly added division-roundoff allowance, where g is the positive complement margin. A perturbation η of A changes its Gram matrix by at most 2aη+η². The verifier adds the sum of the separate finite-block Gram multiplication and accumulation errors. The solve is checked by its full residual and a certified positive lower bound for its coefficient matrix. The finite Hermitian eigenvalues are enclosed from the complete eigensolver residual and Gram error via the same polar-factor argument. These bounds appear separately in every sector of the receipt. The total perturbation of each finite index matrix is less than 0.001.
44
45  ## Locating the two eigenvalues and obtaining the SOS shift
46
47  For each of two independent Gaussian-integer trial vectors the verifier computes its norm, its Rayleigh energy e and the variance v = ⟨H²⟩−e² as exact rational numbers in the divided-power basis. The positive square root of v is rounded upwards. The spectral theorem places an eigenvalue in [e−√v,e+√v]. Both intervals are strictly below z and they are disjoint. The count just proved therefore identifies the lowest two eigenvalues, including multiplicity. No hypothesis about the ground state's momentum or a numerical ED gap enters the count.
48
49  Let β be the lower endpoint of the upper interval. For the lower trial, e < β ≤ λ₂. On the physical spectrum, (H−λ₁)(H−β) is positive semidefinite. Taking the trial expectation yields Temple's lower bound
50
51      λ₁ ≥ e − v/(β−e).
52
53  The verifier rounds this rational down and adds 10⁻¹² of strict slack. The reported lower endpoint is −29.449753256776. The same trial gives a physical upper bound, and their interval width is below 1.5040 × 10⁻⁸.
54
55  The complete finite operator algebra represents the shift as S†S for S = √(H−L I). The positive shift and an operator norm bound also fully specify S by a convergent binomial series. For example, set A=H−L I and S = √512 [I − Σ_{j≥1} c_j (I−A/512)^j], with c_j = (−1)^(j+1) binomial(1/2,j). The bounds 0 < A < 512 I ensure convergence in norm. The stored certificate verifies positivity by spectral count, residuals and square completion, avoiding a dense square-root matrix. This operator can use all nine rungs.
56
57  ## Ceiling on the preceding local relaxation
58
59  For the C11 local feasible family, use the exact physical Rayleigh energy of the quadratic padding ket w instead of the absolute Hamiltonian norm bound. It equals −22.61050718917249 to the displayed precision. The orbit sum of the linear repair can be divided by the size-six stabilizer, since its six stabilizer terms already dominate the representative averaged correction. With the notation of the C11 proof the global trace masses now are p=6t²r and m=6tq. The bound becomes
60
61      [E − 9t Tr(h Z) + 45t |Tr(a Z)| + p E_w + m Hcap]/(1+p+m).
62
63  The positive family and all complete consistency equations are unchanged in scope. At the retained rational step the ceiling is −29.45013730815144, rounded upwards. Its minimum difference to numerical ED exceeds 0.00038406640597.
```
