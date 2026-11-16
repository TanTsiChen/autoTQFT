# Verification packet C17-C18

```json
{
  "id": "C17-C18",
  "created": "2026-11-15T00:02:11",
  "mode": "contract",
  "inputs": {
    "../RESULTS.md": "6eea8488a544a67c4912819b26f6b835557f722511656ff054f2aadeeb9f2f70",
    "../CONTRACT.md": "7b2e8b36b213fbea63114b088160e36ea4c4863377de6e102f921cfd3ceb9950",
    "../four_row_bound.py": "ff3b6ff04f1638d2c6c7de224ee0d442f36f7ad3db33a68b45c76ed67ce94de7",
    "../strip_index.py": "79bd221c9a211bd1b65f144ffced8bcc3982f181b18e710ed331cbb67143f855",
    "../full_layer_trial.py": "a780035a3f57e7db6fb469985188db88b7ebb17045654cee34833feaa889d2d7",
    "../whole_layer_upper.py": "fc908c40ccf45ed62f387337803d4b61c569e2a7124d3616b832a1f25760f928",
    "../strong_residual.py": "57b9147bfe6a1ebedcc61f92558c56b74cd37da09f1f0322ab7ef5a180313854",
    "../plaquette_pair.py": "95aa69ed3cf37366ae5acfa60037fbd929d878038fb087e72db77dbc81e9937f",
    "../four_row_cap.py": "2d453ccdc277508ee11d7745941c50d76aa18755d72a905e7100150ca1d50ca0",
    "../../../../autoTQFT-data/work/runs/fibonacci-3x4-full-layers-20261114/enriched-verify.json": "b3f6f3f859f9fe8814f287e4768087dba9f76c2291e3d7c59a340be0fa95137d",
    "../../../../autoTQFT-data/work/runs/fibonacci-3x4-full-layers-20261114/interlayer-pairs/receipt.json": "e908578d8c16b8e64ff8761649431773c9a10e9457069307230ca44a478b2f0e",
    "../../../../autoTQFT-data/work/runs/fibonacci-3x4-full-layers-20261114/cubic-upper/receipt.json": "46225f6165eca7492f7dcc6c50ad783f0595dd6c0998d685d29c6f20f36bc150",
    "../../../../autoTQFT-data/work/runs/fibonacci-3x4-full-layers-20261114/separate-cap/receipt.json": "8f2674c380b8bda1d1d277df3f596aebb3f9e8b4353a1f6dce8137d0dba0f2ec"
  },
  "focus": "Review the physical energy interval on 3x4 and the separate upper ceiling. Check coverage of the strip irreps, character normalization, pair reduction, moment and rounding bounds. Distinguish the fixed decomposition from the requested 1e-4 physical comparison."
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


Focus: Review the physical energy interval on 3x4 and the separate upper ceiling. Check coverage of the strip irreps, character normalization, pair reduction, moment and rounding bounds. Distinguish the fixed decomposition from the requested 1e-4 physical comparison.

## CLAIM: RESULTS.md
`../RESULTS.md`  sha256 6eea8488a544a67c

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
 89  | 3x4 | −49.759742802 | −47.873550116 | 1.886193 |
 90  | 4x4 | −73.013704758 | −61.526274019 | 11.487431 |
 91
 92  On each plaquette let S and s denote the sums of its four A and B spins. Writing the square of √α S + s/(32√α) gives the interlayer term S·s/16. Subtracting the sum D of these squares leaves a reference operator H₀ that is a sum of A strips, the entire B layer and a scalar. On 3x4 the four A strips each contain three consecutive rows and wrap around the three-site circumference, with α = 3/176. Bounding each strip separately gave −52.993011925 and a trial product of disjoint pieces gave −45.842265259. On 4x4 the four A strips each contain two columns and wrap around the four-site circumference, with α = 33/1024. Exact coefficient accounting and integer Gram residuals give the corresponding 4x4 entries above.
 93
 94  The interlayer Fourier coefficient at momentum (2πp/Lx, 2πq/Ly) is cos²(πp/Lx) cos²(πq/Ly). Nine momenta have nonzero coefficients on each torus. For the complete A layer, resolving total spin and both translation momenta gives maximum multiplicities of 21,554 on 3x4 and 3,165,696 on 4x4. One dense complex128 eigenvector matrix for these largest blocks occupies 6.92 GiB and 145.83 TiB respectively. The memory figures concern the reference layer alone. Extending the 3x3 spectral-count proof requires a bound on the number of bilayer levels below a near-ground threshold on each larger torus. The larger-size ED differences are unverified. [Certificate construction, dimension counts and replay](rectangular_tori.py).
 95
 96  ### Four overlapping strips and a positive interlayer remainder on 3x4
 97
 98  For a translated A strip h, the spectral theorem gives h ≥ tI − (tI−h)₊. At t = −8.45 the strip spectrum below the threshold consists of 82 spin multiplets, counted separately in the three momenta. All other levels are bounded through complete spectral frames of dimension 10,092. Adding the missing row lifts the low strip space into the complete A layer. The sum of the four translated positive parts has the same nonzero spectrum as the Gram matrix of their weighted columns. This Gram includes the contractions between adjacent strips and between opposite strips. Vertical translations split it into four blocks of dimension 3,322. Its largest eigenvalue, including arithmetic and eigenvector errors, is at most 2.919677031. Hence the full A contribution is at least 4t − 2.919677031. With the complete B layer and the scalar shift this gives H₀ ≥ −50.033528495 I. [Four-strip verifier](four_row_bound.py).
 99
100  Each plaquette p and its diagonal translate q share exactly one rung. In their two squares, the other three spins of each species enter only through their collective spin. For species A these spins can have total spin 1/2, 3/2, 5/2, 7/2 or 9/2. For B the possibilities are 1/2 and 3/2. Interchanging p and q leaves 55 unordered pairs of sectors. Their complete spectral audit gives Dₚ + D_q ≥ 0.04563094898 I. Each plaquette occurs twice in the twelve translated inequalities, giving D ≥ 0.27378569389 I. Adding this to the exact four-strip bound gives the lower endpoint in the table. [Interlayer square verifier](plaquette_pair.py).
101
102  The upper witness starts with the product density ρ of two independently spin-averaged complete-layer trial vectors. Its energy is −47.85317678508 to the displayed precision. The interacting trial is (I+aV)ρ(I+aV), normalized by its trace, where V is the physical interlayer coupling and a is a saved rational number. The layer correlation functions determine Tr(ρV²) and Tr(ρV³) exactly, including all repeated-site commutators. The layer double commutator and the measured layer residuals bound the remaining term Tr(ρV H₀ᵇ V), where H₀ᵇ denotes the sum of the two bare layer Hamiltonians. The resulting variational upper endpoint is −47.873550116, rounded upwards. [Layer commutator and residuals](whole_layer_upper.py) and [cubic moment contraction](strong_residual.py).
103
104  At the fixed α = 3/176, separate minimization can yield at most −49.144599386, rounded upwards. A full-layer product bounds the minimum of H₀ from above by −49.70526325134, while a product over three independently spin-averaged columns bounds the minimum of D from above by 0.560663864762. These trials refer to two different operators and can be used simultaneously to cap the sum of their separate minima. This ceiling measures the limitation of that decomposition. It leaves the jointly coupled spectrum and the 1e-4 target open. [Two variational ceilings](four_row_cap.py).
```

## CONTEXT: CONTRACT.md
`../CONTRACT.md`  sha256 7b2e8b36b213fbea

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
34  - 2026-11-14. Prioritize the periodic 3x4 calculation, with the same 1e-4 target in absolute total energy. Defer further 4x4 runs.
```

## PROOF: four_row_bound.py
`../four_row_bound.py`  sha256 ff3b6ff04f1638d2

```
  1  """A certified lower bound on the complete A layer from four overlapping strip spectra."""
  2  import argparse
  3  from fractions import Fraction as F
  4  import json
  5  import math
  6  from pathlib import Path
  7  import numpy as np
  8  from scipy.linalg import eigh
  9
 10  from bilayer import ROOT
 11  from certificate import sha,save
 12  from rectangular_tori import instance,layer_split,component,momentum_blocks
 13  from strip_index import orbit_frame,local_spectrum,ladder,orthogonal
 14
 15
 16  def downward(x,places=10):
 17      return F(math.floor(x*10**places)-1,10**places)
 18
 19
 20  def component_rows(states,records,act,cut):
 21      """Lift the certified central-weight bands by the SU(2) ladder.
 22
 23      The levels used here are simple within their own momentum sector. The
 24      upper cut selects entire representations even when several momenta agree.
 25      """
 26      slots=[]
 27      for k,(vals,low,eps,err) in enumerate(records):
 28          selected=np.flatnonzero(vals<cut)
 29          if len(selected)>low.shape[1]:
 30              raise ValueError('more eigenvectors needed at this cut')
 31          for i in selected:
 32              v=low[:,i:i+1]
 33              _,up=ladder(4,9,states,v,True)
 34              casimir=np.linalg.norm(up)**2+.75
 35              spin2=int(round(np.sqrt(4*casimir+1)-1))
 36              S=spin2/2
 37              if spin2<1 or spin2%2!=1 or abs(casimir-S*(S+1))>.02:
 38                  raise ValueError('undetermined local spin')
 39              dist=min((abs(vals[i]-vals[j]) for j in range(len(vals)) if j!=i),default=100.)
 40              if dist<8*err:
 41                  raise ValueError('degenerate in a single momentum')
 42              # Check this particular vector in the full magnetic coordinates.
 43              # For an isolated level, its residual controls its angle to that level.
 44              G=orbit_frame(states,4,9,3,1)
 45              phases=[(-.5+1j*math.sqrt(3)/2)**(j*k) for j in range(3)]
 46              proj=sum(phases[j]*v[np.argsort(G[1][j])] for j in range(3))/3
 47              leakage=np.linalg.norm(v-proj)+1e-10
 48              residual=np.linalg.norm(act @ v-vals[i]*v)+1e-9
 49              delta=4*(residual+120*leakage)/(dist-2*err)+4*leakage
 50              # The same eigenvector has definite S by joint SU(2) invariance.
 51              # Bound the error in its measured S^2 (operator norm 195.75).
 52              if abs(casimir-S*(S+1)) + 410*delta +1e-6 >= 1:
 53                  raise ValueError('spin purity is not certified')
 54              slots.append((k,int(i),float(vals[i]),S,v,delta))
 55      return slots
 56
 57
 58  def all_weights(states,slots):
 59      vectors=[]
 60      for k,i,e,S,v,delta in slots:
 61          start=v
 62          vectors.append((k,i,e,1,states,start[:,0],delta))
 63          for sign in (-1,1):
 64              m=.5;s=states;u=start;err=delta
 65              while (m<S if sign>0 else m>-S):
 66                  amp=math.sqrt(S*(S+1)-m*(m+sign))
 67                  t,w=ladder(4,9,s,u,sign>0)
 68                  # Project out all other total spins via commuting H rather than
 69                  # propagating the full-space ladder norm on a contaminated seed.
 70                  # Normalize the computed column, and use its direct local
 71                  # residual for a fresh, weight-independent angle bound below.
 72                  w=w/amp
 73                  m+=sign
 74                  vectors.append((k,i,e,int(2*m),t,w[:,0],err))
 75                  s,u=t,w
 76      return vectors
 77
 78
 79  def audit_weight_vectors(cols,terms,records):
 80      """Every local weight spectrum is contained in the central-weight spectrum."""
 81      from bilayer import matrix
 82      output=[]
 83      for m in sorted(set(v[3] for v in cols)):
 84          subset=[v for v in cols if v[3]==m]
 85          act=matrix((4,)*9,terms,m)
 86          h=act.numeric()
 87          for k,i,e,twice,states,vec,original in subset:
 88              if not np.array_equal(states,act.states):
 89                  raise ValueError('incompatible magnetic basis')
 90              vec=vec/np.linalg.norm(vec)
 91              # Reduce any floating translation contamination by comparison to
 92              # its exact character projector (disjoint three-site orbits).
 93              geo=orbit_frame(states,4,9,3,1)
 94              omega=(-1+np.sqrt(3)*1j)/2
 95              phase=np.array([1,omega**k,omega**(2*k)])
 96              projected=sum(phase[j]*vec[np.argsort(geo[1][j])] for j in range(3))/3
 97              leakage=np.linalg.norm(projected-vec)+1e-10
 98              resid=np.linalg.norm(h @ vec-e*vec)+1e-9
 99              # Distance to every other eigenvalue in this k is bounded from the
100              # complete M=1/2 frame; restricting to other weights can only remove levels.
101              vals,_,_,err=records[k]
102              gap=min(np.delete(np.abs(vals-e),i))-err
103              if gap<=0:
104                  raise ValueError('uncertified local level spacing')
105              delta=3*(resid+120*leakage)/gap+3*leakage+1e-9
106              if delta>=.01:
107                  raise ValueError('lifted space is not certified')
108              output.append((k,i,e,twice,states,vec,delta))
109      return output
110
111
112  def grams(cols,all_four=False):
113      """Lift each local column with the missing row to the full central weight.
114
115      The two common rows contribute an index of length 4096. Compact row end
116      labels permit the complete overlap Gram to be assembled in weight blocks.
117      """
118      entries=[];raw=[]
119      row=np.arange(64)
120      row_weight=9-2*sum((row//4**j)%4 for j in range(3))
121      for k,i,e,m,states,v,delta in cols:
122          omitted=row[row_weight==-m]
123          if not len(omitted):
124              continue
125          full=np.zeros(4**9,complex);full[states]=v
126          raw.append(full.reshape(64,64,64))
127          entries.append((k,i,e,omitted,delta))
128      offsets=np.cumsum([0]+[len(t[3]) for t in entries])
129      n=int(offsets[-1])
130      gram=np.zeros((n,n),complex)
131      opposite=np.zeros((n,n),complex) if all_four else None
132      for i,(a,ta) in enumerate(zip(raw,entries)):
133          for j,(b,tb) in enumerate(zip(raw,entries)):
134              aend=a[tb[3]].reshape(len(tb[3]),4096)
135              bend=b[:,:,ta[3]].reshape(4096,len(ta[3]))
136              gram[offsets[i]:offsets[i+1],offsets[j]:offsets[j+1]]=(aend.conj() @ bend).T
137              if all_four:
138                  amid=a[:,tb[3],:].transpose(1,0,2).reshape(len(tb[3]),4096)
139                  # For the opposite columns, their two retained rows occur in
140                  # opposite cyclic order: (b,d) for one and (d,b) for the other.
141                  bmid=b[:,ta[3],:].transpose(2,0,1).reshape(4096,len(ta[3]))
142                  opposite[offsets[i]:offsets[i+1],offsets[j]:offsets[j+1]]=(amid.conj() @ bmid).T
143      errors=np.sqrt(sum((offsets[i+1]-offsets[i])*x[4]**2 for i,x in enumerate(entries)))
144      return gram,opposite,entries,offsets,float(errors)
145
146
147  def hermitian_upper(h):
148      n=len(h)
149      v,x=eigh(h,check_finite=False)
150      eps=np.linalg.norm(x.conj().T @ x-np.eye(n),'fro')+20*n*n*2**-53
151      rho=np.linalg.norm(h @ x-x*v,'fro')+64*n*n*2**-53*(1+np.max(np.abs(v)))
152      if eps>.01:
153          raise ValueError('unresolved norm of finite moment Gram')
154      return v[-1]+(rho+2*max(abs(v))*eps)/(1-eps)+1e-10
155
156
157  def compute(folder,records,states,alpha,old,cut=-8.795,threshold=-8.8):
158      _,terms,shift,_=layer_split(3,alpha,'3x3')
159      if not math.isfinite(cut) or not math.isfinite(threshold) or threshold>=cut:
160          raise ValueError('threshold is outside the selected strip-band coverage')
161      from bilayer import matrix
162      act=matrix((4,)*9,terms[0]).numeric()
163      slots=component_rows(states,records,act,cut)
164      cols=audit_weight_vectors(all_weights(states,slots),terms[0],records)
165      ov,opp,entries,offsets,basis_err=grams(cols,True)
166      if np.max(abs(opp-opp.conj().T))>1e-8:
167          raise ValueError('opposite-strip contraction violates Hermiticity')
168      maxerr=max(s[3] for s in records)
169      levels=np.concatenate([np.full(len(j[3]),j[2]) for j in entries])
170      t=threshold
171      take=np.flatnonzero(levels<t+maxerr+1e-9)
172      if not len(take): raise ValueError('empty strip deficit')
173      w=np.maximum(t-levels[take]+maxerr+1e-9,0)
174      # A cutoff above the last computed band is not permitted.
175      if min(min(e[e>=cut])-t for e,_,_,_ in records)<maxerr+1e-9:
176          raise ValueError('unresolved spectral coverage above the threshold')
177      # Vertical translations of the embedded frame yield a block-circulant
178      # four-column Gram. Its characters reduce the calculation to four
179      # blocks of the same size as the one-strip deficit.
180      p=ov[np.ix_(take,take)]*np.sqrt(w[:,None]*w[None,:])
181      pp=opp[np.ix_(take,take)]*np.sqrt(w[:,None]*w[None,:])
182      diag=np.diag(w)
183      # Entrywise complex dots of length 4096 on two unit vectors.
184      # Projection and ladder errors are column norms with an operator
185      # bound from the Frobenius norm of the entire lifted frame.
186      loss=4*max(w)*(2*basis_err+basis_err*basis_err + len(w)*4e-11)+1e-8
187      values=[]
188      for phase in (1,1j,-1,-1j):
189          h=diag+phase*p+phase.conjugate()*p.conj().T+(phase**2).real*(pp+pp.conj().T)/2
190          values.append(hermitian_upper(h))
191      lam=max(values)+loss
192      a_lower=downward(4*(t-1e-10)-lam)
193      print(f'four-strip cut {t} d={len(w)} lower_A={float(a_lower):.8f}',flush=True)
194      oldrec=json.loads(old.read_bytes())
195      problem=json.loads((old.parent/'problem.json').read_bytes())
196      lowerproof=json.loads((old.parent/'certificate.json').read_bytes())
197      if (oldrec['shape']!=[3,4] or F(oldrec['alpha'])!=alpha or oldrec['scope']!='global-ground-energy'
198              or F(oldrec['constant'])!=shift or problem['model']!=sha(folder/'model.json')
199              or problem['conditions']!=sha(ROOT/'input/physical_conditions.json')
200              or lowerproof['problem']!=sha(old.parent/'problem.json') or F(problem['alpha'])!=alpha):
201          raise ValueError('different local lower witness')
202      # Re-open and directly re-evaluate the small whole-layer B matrices. A
203      # complete orthonormal eigenframe plus its backward error independently
204      # authorizes the B lower endpoint, even without the older Gram factors.
205      act,g=component(3,'B',terms[1])
206      bb=[]
207      from strip_index import polar_audit
208      for tag,p,d,w in momentum_blocks(act,*g):
209          h,rounding=orthogonal(p,d,w)
210          vals,x=eigh(h.toarray(),check_finite=False)
211          _,err=polar_audit(h,vals,x)
212          bb.append(downward(vals[0]-err-rounding-1e-9))
213      lower=a_lower+min(bb)+shift
214      return dict(model=sha(folder/'model.json'),conditions=sha(ROOT/'input/physical_conditions.json'),
215          baseline_receipt=sha(old),shape=[3,4],scope='global-ground-energy',energy='total/J_ref',
216          alpha=str(alpha),cut=float(t),deficit_dimension=len(take),deficit_norm_bound=lam,
217          overlap_loss=loss,layer_A_lower=str(a_lower),layer_B_lower=str(min(bb)),lower=str(lower),local_frame_error=maxerr,
218          local_levels=[dict(momentum=k,level=i,energy=e,spin=S) for k,i,e,S,v,d in slots],
219          frame_sha256={str(k):sha(folder/'local-bands'/f'local-{k}0.npz') for k in range(3)})
220
221
222  if __name__=='__main__':
223      p=argparse.ArgumentParser(description=__doc__)
224      p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path)
225      p.add_argument('local_receipt',type=Path)
226      p.add_argument('--cut',type=float,default=-8.795)
227      p.add_argument('--threshold',type=float,default=-8.8)
228      p.add_argument('--result-name',default='four-row')
229      a=p.parse_args()
230      if a.mode=='build': save(a.folder/'model.json',instance(3))
231      if json.loads((a.folder/'model.json').read_bytes())!=instance(3):
232          raise ValueError('model mismatch')
233      # local_spectrum verifies every full eigenframe before any count is used.
234      states,records=local_spectrum(a.folder/'local-bands',F(3,176),'verify')
235      receipt=compute(a.folder,records,states,F(3,176),a.local_receipt,a.cut,a.threshold)
236      if not a.mode=='build':
237          first=json.loads((a.folder/f'{a.result_name}-build.json').read_bytes())
238          if (first['lower']!=receipt['lower'] or first['frame_sha256']!=receipt['frame_sha256']
239              or first['baseline_receipt']!=receipt['baseline_receipt']):
240              raise ValueError('lower and dependencies differ on replay')
241      save(a.folder/f'{a.result_name}-{a.mode}.json',receipt)
242      print('four rows',receipt['cut'],receipt['deficit_dimension'],float(F(receipt['lower'])),flush=True)
```

## PROOF: strip_index.py
`../strip_index.py`  sha256 79bd221c9a211bd1

```
  1  """Complete three-row strip spectra and magnetic-weight coordinates on the 3x4 torus."""
  2  from itertools import product
  3  import math
  4  import time
  5
  6  import numpy as np
  7  from scipy.linalg import eigh
  8  from scipy.sparse import diags
  9
 10  from bilayer import matrix
 11  from gram import approx
 12  from rectangular_tori import (layer_split, momentum_blocks,
 13                                _COS_R, _COS_S, _SIN_R, _SIN_S)
 14
 15
 16  def polar_audit(ham, values, vec):
 17      """Backward errors for the complete frame of an orthonormal sparse block."""
 18      n=len(values)
 19      vmax=float(np.max(abs(values)))
 20      u=2**-53
 21      # Classical componentwise complex dot bound; Frobenius dominates the spectral norm.
 22      # || |V|^T |V| ||_F <= ||V||_F^2.
 23      gamma=(8*n+32)*u/(1-(8*n+32)*u)
 24      gg=vec.conj().T @ vec
 25      gg.flat[::n+1]-=1
 26      vn=np.linalg.norm(vec,'fro')*(1+gamma)
 27      eps=(np.linalg.norm(gg,'fro')+gamma*vn**2+8*u*n)*(1+gamma)
 28      if eps>=1.e-3:
 29          raise ValueError('poor layer eigenframe')
 30      rows=max(np.diff(ham.indptr),default=0)
 31      dg=(8*rows+32)*u/(1-(8*rows+32)*u)
 32      hmax=float(np.max(np.asarray(abs(ham).sum(axis=1))))
 33      resid=ham @ vec-vec*values
 34      # The normalized Fourier entries use at most 16 binary64 operations after
 35      # exact integer coalescing. This also covers cancellation between Q(sqrt(3)) terms.
 36      rho=(np.linalg.norm(resid,'fro')+dg*(hmax+vmax)*vn)*(1+gamma)
 37      return eps,(rho+2*vmax*eps)/(1-eps)
 38
 39
 40  def orthogonal(parts,den,w):
 41      # Exact rational/integer coefficients in a+b sqrt(3). Bound assembly in
 42      # a cancellation-safe absolute row sum before using Hermitian norms.
 43      a,b,c,d=parts
 44      norm=diags(1/np.sqrt(w))
 45      cap=norm @ (abs(a)+2*abs(b)+abs(c)+2*abs(d)) @ norm/den
 46      error=64*2**-53*float(np.max(np.asarray(cap.sum(axis=1))))+1e-13
 47      return (norm @ approx(parts) @ norm/den).tocsr(),error
 48
 49
 50  def orbit_frame(states,d,nsites,nx,ny):
 51      # Site maps act on the positions of digits, with the most significant site first.
 52      dims=(d,)*nsites
 53      strides=np.array([math.prod(dims[j+1:]) for j in range(nsites)],dtype=np.int64)
 54      digits=states[:,None]//strides%np.array(dims)
 55      g=list(product(range(nx),range(ny)))
 56      perm=[]
 57      for x,y in g:
 58          dst=[(j%3+x)%3+3*((j//3+y)%(nsites//3)) for j in range(nsites)]
 59          dest=digits @ strides[dst]
 60          ix=np.searchsorted(states,dest)
 61          if np.any(ix>=len(states)) or not np.array_equal(states[ix],dest):
 62              raise ValueError('invalid translation in the chosen weight')
 63          perm.append(ix)
 64      perm=np.array(perm)
 65      reps=np.flatnonzero(perm.min(axis=0)==np.arange(len(states)))
 66      orbit=np.empty(len(states),int);shift=np.empty(len(states),int)
 67      size=[]
 68      for o,rep in enumerate(reps):
 69          members,phase=np.unique(perm[:,rep],return_index=True)
 70          size.append(len(members));orbit[members]=o;shift[members]=phase
 71      return g,perm,reps,orbit,shift,np.array(size)
 72
 73
 74  def expand_frame(data,k,v):
 75      g,perm,reps,orbit,shift,size=data
 76      nx,ny=max(t[0] for t in g)+1,max(t[1] for t in g)+1
 77      p=np.array([(k[0]*x*(12//nx)+k[1]*y*(12//ny))%12 for x,y in g])
 78      keep=~np.any((perm[:,reps]==reps)&(p[:,None]!=0),axis=0)
 79      lookup=np.full(len(reps),-1);lookup[keep]=np.arange(sum(keep))
 80      idx=lookup[orbit]; use=idx>=0
 81      if sum(keep)!=v.shape[0]:
 82          raise ValueError('different momentum basis')
 83      t=p[shift[use]]
 84      ph=(_COS_R[t]+np.sqrt(3.)*_COS_S[t]+1j*(_SIN_R[t]+np.sqrt(3.)*_SIN_S[t]))/2
 85      out=np.zeros((len(orbit),v.shape[1]),complex)
 86      out[use]=ph[:,None]*v[idx[use]]/np.sqrt(size[orbit[use]])[:,None]
 87      return out
 88
 89
 90  def next_weight(d,nsites,m2):
 91      total=d**nsites
 92      codes=np.arange(total,dtype=np.int32)
 93      strides=np.array([d**j for j in range(nsites-1,-1,-1)],dtype=np.int64)
 94      return codes[sum((codes//p)%d for p in strides)==(nsites*(d-1)-m2)//2]
 95
 96
 97  def ladder(d,nsites,states,vec,up):
 98      destm=1 if up else -1
 99      strides=np.array([d**j for j in range(nsites-1,-1,-1)])
100      digits=(states[:,None]//strides)%d
101      m2=int(nsites*(d-1)-2*sum(digits[0]))
102      dst=next_weight(d,nsites,m2+2*destm)
103      out=np.zeros((len(dst),vec.shape[1]),complex)
104      for j,a in enumerate(strides):
105          z=digits[:,j]
106          use=(z>0) if up else (z<d-1)
107          target=states[use]-destm*a
108          ix=np.searchsorted(dst,target)
109          if not np.array_equal(dst[ix],target):
110              raise ValueError('invalid spin ladder destination')
111          amp=np.sqrt(z[use]*(d-z[use]) if up else (z[use]+1)*(d-1-z[use]))
112          out[ix]+=amp[:,None]*vec[use]
113      return dst,out
114
115
116  def local_spectrum(folder,alpha,mode):
117      _,terms,_,_=layer_split(3,alpha,'3x3')
118      act=matrix((4,)*9,terms[0])
119      maps=[[3*(j//3)+(j%3+t)%3 for j in range(9)] for t in range(3)]
120      orbit=orbit_frame(act.states,4,9,3,1)
121      records=[]
122      for tag,parts,den,w in momentum_blocks(act,3,1,maps):
123          path=folder/f'local-{tag}.npz'
124          ham,assembly=orthogonal(parts,den,w)
125          if mode=='build':
126              tick=time.monotonic()
127              print(f'diagonalizing strip k={tag}, d={len(w)}',flush=True)
128              e,v=eigh(ham.toarray(order='F'),driver='evd',overwrite_a=True,check_finite=False)
129              print(f'strip diagonalization k={tag} returned in {time.monotonic()-tick:.1f}s',flush=True)
130              # A complete frame is audited before selecting its first bands.
131              eps,err=polar_audit(ham,e,v)
132              np.savez(path,values=e,frame=v,eps=eps,err=err+assembly)
133          else:
134              with np.load(path) as data:
135                  e=data['values'];v=data['frame']
136              if (e.shape!=(len(w),) or v.shape!=(len(w),len(w)) or
137                      not np.all(np.isfinite(e)) or not np.all(np.isfinite(v)) or np.any(np.diff(e)<0)):
138                  raise ValueError('incomplete or unsorted spectral frame')
139              eps,err=polar_audit(ham,e,v);err+=assembly
140              with np.load(path) as data:
141                  if eps>float(data['eps'])*(1+1e-6)+1e-12 or err>float(data['err'])*(1+1e-6)+1e-12:
142                      raise ValueError('replay of the frame failed')
143          if mode=='build':
144              err+=assembly
145          k=(int(tag[0]),int(tag[1]))
146          records.append((e,expand_frame(orbit,k,v[:,:40]),eps,err))
147          del v, ham
148      return act.states,records
```

## PROOF: full_layer_trial.py
`../full_layer_trial.py`  sha256 a780035a3f57e7db

```
  1  """Variational Rayleigh energies on the complete A and B layers of the 3x4 torus."""
  2  import argparse
  3  from fractions import Fraction as F
  4  from itertools import product
  5  import json
  6  import math
  7  from pathlib import Path
  8  import time
  9
 10  import numpy as np
 11  from scipy.sparse import coo_matrix,diags
 12  from scipy.sparse.linalg import eigsh
 13
 14  from bilayer import ROOT, periodic_terms
 15  from certificate import sha,save
 16  from rectangular_tori import instance,remap,_COS_R,_COS_S,_SIN_R,_SIN_S
 17
 18
 19  def orbit(d):
 20      """Every M=0 configuration is generated as a pair of six-site halves."""
 21      n=12
 22      powers=np.array([d**j for j in range(n-1,-1,-1)],dtype=np.int32)
 23      half=np.arange(d**6,dtype=np.int32)
 24      weight=sum((half//(d**j))%d for j in range(6))
 25      sets=[half[weight==j] for j in range(6*(d-1)+1)]
 26      states=np.sort(np.concatenate([(a[:,None]*d**6+b).ravel()
 27                      for a,b in zip(sets,reversed(sets))]))
 28      digits=np.column_stack([(states//p)%d for p in powers]).astype(np.int8)
 29      group=list(product(range(3),range(4)))
 30      moved=[]
 31      for x,y in group:
 32          dst=[(j%3+x)%3+3*((j//3+y)%4) for j in range(n)]
 33          moved.append(digits @ powers[dst])
 34      moved=np.array(moved)
 35      reps=np.flatnonzero(moved.min(axis=0)==states)
 36      pos=np.full(d**12,-1,np.int32)
 37      arg=np.full(d**12,-1,np.int8)
 38      for t in reversed(range(12)):
 39          dest=moved[t,reps]
 40          pos[dest]=np.arange(len(reps),dtype=np.int32)
 41          arg[dest]=t
 42      if np.any(pos[states]<0) or not np.array_equal(moved[arg[states],reps[pos[states]]],states):
 43          raise ValueError('incomplete translation orbits')
 44      stabilizer=moved[:,reps]==states[reps]
 45      size=12//stabilizer.sum(axis=0)
 46      if sum(size)!=len(states):
 47          raise ValueError('incorrect orbit normalization')
 48      return states[reps],digits[reps].astype(np.int64),powers,pos,arg,stabilizer,size
 49
 50
 51  def integer_action(d, terms, basis, k):
 52      """Compute H from one representative per orbit in the divided-power basis.
 53
 54      For a transition from r to g(t), the orbit normalization contributes
 55      |orbit(r)| D(t) to the Gram entry, and its phase is the conjugate character of g.
 56      """
 57      reps,ds,powers,pos,arg,stab,size=basis
 58      group=list(product(range(3),range(4)))
 59      maps=[[(j%3+x)%3+3*((j//3+y)%4) for j in range(12)] for x,y in group]
 60      if any(remap(terms,t)!=terms for t in (maps[1],maps[4])):
 61          raise ValueError('Hamiltonian violates translation symmetry')
 62      phases=np.array([(k[0]*x*4+k[1]*y*3)%12 for x,y in group])
 63      keep=~np.any(stab&(phases[:,None]!=0),axis=0)
 64      lookup=np.full(len(reps),-1,np.int32)
 65      lookup[keep]=np.arange(sum(keep),dtype=np.int32)
 66      reps,ds=reps[keep],ds[keep]
 67      size=size[keep]
 68      dim=len(reps)
 69      norms=np.prod(np.array([[math.comb(d-1,int(a)) for a in row] for row in ds]),axis=1)
 70      metric=norms*size
 71      den=4*math.lcm(*(c.denominator for c in terms.values()))
 72      pair={}; signed={}
 73      diag=np.zeros(dim,np.int64)
 74      for key,coef in terms.items():
 75          u=int(coef*den/4)
 76          if len(key)==2:
 77              i,j=key
 78              pair[i,j]=u
 79              diag+=u*(d-1-2*ds[:,i])*(d-1-2*ds[:,j])
 80          else:
 81              i,j,l=key
 82              for a,b,c in ((i,j,l),(j,l,i),(l,i,j)):
 83                  q=(min(a,b),max(a,b))
 84                  signed.setdefault(q,[]).append((c,u if a<b else -u))
 85      cols=np.arange(dim,dtype=np.int32)
 86      rr=[cols]; cc=[cols];real=[diag*metric];imag=[np.zeros_like(diag)];angle=[np.zeros(dim,np.int8)]
 87      for i,j in sorted(set(pair)|set(signed)):
 88          chi=sum((u*(d-1-2*ds[:,l]) for l,u in signed.get((i,j),[])),np.zeros(dim,np.int64))
 89          for a,b,sgn in ((i,j,1),(j,i,-1)):
 90              use=(ds[:,a]>0)&(ds[:,b]<d-1)
 91              source=cols[use]
 92              dest=reps[use]-powers[a]+powers[b]
 93              tg=lookup[pos[dest]]
 94              if np.any(pos[dest]<0):
 95                  raise ValueError('outside M=0')
 96              allowed=tg>=0
 97              source=source[allowed]; dest=dest[allowed]; tg=tg[allowed]
 98              # D(dest) (d-m_a)(m_b+1) = D(src) m_a(d-1-m_b).
 99              amp=ds[source,a]*(d-1-ds[source,b])*metric[source]
100              rr.append(tg);cc.append(source);real.append(amp*(2*pair.get((i,j),0)))
101              imag.append(amp*sgn*chi[source]);angle.append((-phases[arg[dest]]%12).astype(np.int8))
102      ij=(np.concatenate(rr),np.concatenate(cc))
103      re,im,t=np.concatenate(real),np.concatenate(imag),np.concatenate(angle)
104      del rr,cc,real,imag,angle
105      def csr(values):
106          m=coo_matrix((values,ij),shape=(dim,dim)).tocsr()
107          m.eliminate_zeros()
108          return m
109      parts=[csr(re*_COS_R[t]-im*_SIN_R[t]),csr(re*_COS_S[t]-im*_SIN_S[t]),
110             csr(im*_COS_R[t]+re*_SIN_R[t]),csr(im*_COS_S[t]+re*_SIN_S[t])]
111      for j,m in enumerate(parts):
112          if (m-((1 if j<2 else -1)*m.T)).nnz:
113              raise ValueError('unnormalized orbit Gram violates exact Hermiticity')
114      return parts,2*den,metric
115
116
117  def integer_matvec(parts, q):
118      """Apply the two integral quadratures, splitting the ket when a product exceeds int64."""
119      a,b=parts
120      r,i=q[:,0].astype(np.int64),q[:,1].astype(np.int64)
121      cap=max(int(np.max(abs(r))),int(np.max(abs(i))))
122      rows=np.asarray((abs(a)+abs(b)).sum(axis=1)).ravel()
123      normrow=int(max(rows))
124      if normrow*cap<2**62:
125          return a @ r-b @ i,a @ i+b @ r
126      base=(1<<60)//max(1,normrow)
127      if base<2 or cap//base*normrow>=2**62:
128          raise ValueError('integer witness exceeds two-limb range')
129      rh,rl=np.divmod(r,base); ih,il=np.divmod(i,base)
130      return ((a @ rh-b @ ih).astype(object)*base+(a @ rl-b @ il),
131              (a @ ih+b @ rh).astype(object)*base+(a @ il+b @ rl))
132
133
134  def exact_energy(parts,den,metric,q):
135      if q.dtype!=np.int32 or q.shape!=(len(metric),2):
136          raise ValueError('incorrect integral trial')
137      r,i=q[:,0].astype(np.int64),q[:,1].astype(np.int64)
138      out=[]
139      for a,b in ((parts[0],parts[2]),(parts[1],parts[3])):
140          hr,hi=integer_matvec((a,b),q)
141          out.append(sum(int(x)*int(u)+int(y)*int(v) for x,y,u,v in zip(r,i,hr,hi)))
142      norm=sum((int(a)**2+int(b)**2)*int(w) for a,b,w in zip(r,i,metric))
143      root=math.isqrt(3<<160)
144      if norm<=0:
145          raise ValueError('zero trial')
146      upper=F(out[0]*(1<<80)+out[1]*(root+(out[1]>0)),den*norm*(1<<80))
147      return upper,dict(norm=str(norm),rational=str(out[0]),radical=str(out[1]),denominator=den)
148
149
150  def numeric(parts,den,metric):
151      d=diags(1/np.sqrt(metric))
152      return (d @ ((parts[0]+1j*parts[2])+np.sqrt(3.)*(parts[1]+1j*parts[3])) @ d/den).tocsr()
153
154
155  def bare_layers():
156      h=periodic_terms(instance(3))
157      return [{tuple(j//2 for j in k):v for k,v in h.items() if all(j%2==l for j in k)}
158              for l in (0,1)]
159
160
161  def run(folder,build,tag):
162      folder.mkdir(parents=True,exist_ok=True)
163      model=folder/'model.json'
164      if build and not model.exists():
165          save(model,instance(3))
166      if json.loads(model.read_bytes())!=instance(3):
167          raise ValueError('different model')
168      k=tuple(map(int,tag))
169      if k not in list(product(range(3),range(4))):
170          raise ValueError('wrong momentum')
171      rec=dict(model=sha(model),conditions=sha(ROOT/'input/physical_conditions.json'),
172               shape=[3,4],scope='global-ground-energy',energy='total/J_ref',trial={})
173      upper=F(0)
174      for name,d,terms,sector in zip(('A','B'),(4,2),bare_layers(),(k,(0,0))):
175          begin=time.monotonic()
176          basis=orbit(d)
177          print(f'{name}: complete weight, {len(basis[0])} orbits',flush=True)
178          parts,den,metric=integer_action(d,terms,basis,sector)
179          del basis
180          key=f'{name}-{sector[0]}{sector[1]}'
181          path=folder/f'{key}.npy'
182          if build and (name=='A' or not path.exists()):
183              h=numeric(parts,den,metric)
184              init=np.random.default_rng(20261114).standard_normal(len(metric))
185              e,v=eigsh(h,k=1,which='SA',v0=init,tol=5e-11,return_eigenvectors=True)
186              print(f'{key} Rayleigh proposal {e[0]:.12f}, residual {np.linalg.norm(h @ v[:,0]-e[0]*v[:,0]):.3g}',flush=True)
187              v=v[:,0]/np.sqrt(metric)
188              v=v/np.max(abs(v))*(1<<22)
189              np.save(path,np.rint(np.column_stack((v.real,v.imag))).astype(np.int32))
190          q=np.load(path,allow_pickle=False)
191          e,record=exact_energy(parts,den,metric,q)
192          upper+=e
193          rec['trial'][name]=dict(momentum=sector,vector=sha(path),upper=str(e),**record)
194          print(f'{key} d={len(metric)}, upper {float(e):.12f}, {time.monotonic()-begin:.1f}s',flush=True)
195      rec['upper']=str(upper)
196      f=folder/f'product-{tag}.json'
197      if build: save(f,rec)
198      else:
199          if json.loads(f.read_bytes())!=json.loads(json.dumps(rec)):
200              raise ValueError('trial replay mismatch')
201          save(folder/f'product-{tag}-replay.json',rec)
202      print('product upper',float(upper),flush=True)
203
204
205  if __name__=='__main__':
206      p=argparse.ArgumentParser(description=__doc__)
207      p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path)
208      p.add_argument('--momentum',default='00')
209      a=p.parse_args();run(a.folder,a.mode=='build',a.momentum)
```

## PROOF: whole_layer_upper.py
`../whole_layer_upper.py`  sha256 fc908c40ccf45ed6

```
  1  """Exact variational energy of a translation-invariant two-layer state and its first Krylov correction."""
  2  import argparse
  3  from fractions import Fraction as F
  4  import json
  5  import math
  6  from pathlib import Path
  7  import numpy as np
  8  from scipy.sparse.linalg import eigsh
  9
 10  from bilayer import ROOT,periodic_terms
 11  from certificate import sha,save
 12  from full_layer_trial import orbit,integer_action,numeric,bare_layers,integer_matvec
 13  from rectangular_tori import instance
 14
 15
 16  def product_quotient(parts,den,metric,q):
 17      if parts[1].nnz or parts[3].nnz:
 18          raise ValueError('trial momenta must have real characters')
 19      x,y=q[:,0],q[:,1]
 20      h,i=integer_matvec((parts[0],parts[2]),q)
 21      z=sum((int(a)**2+int(b)**2)*int(w) for a,b,w in zip(x,y,metric))
 22      e=sum(int(a)*int(b)+int(c)*int(d) for a,b,c,d in zip(x,h,y,i))
 23      return F(e,den*z),z
 24
 25
 26  def prepare(d,h,basis):
 27      parts,den,metric=integer_action(d,h,basis,(0,0))
 28      hh=numeric(parts,den,metric)
 29      rng=np.random.default_rng(903)
 30      e,v=eigsh(hh,k=1,v0=rng.standard_normal(len(metric)),which='SA',tol=4e-13)
 31      v=v[:,0]/np.sqrt(metric)
 32      q=np.rint(np.column_stack((v.real,v.imag))*(2**29/np.max(abs(v)))).astype(np.int32)
 33      return q
 34
 35
 36  def spin_correlators(d,basis,q,scale):
 37      """Exact translation-averaged spin correlations in a central-weight trial.
 38
 39      Correlator matrices use <u|J_i^mu J_j^nu|u>. Independent global rotation
 40      averages make them isotropic: delta(mu,nu) times <J_i . J_j>/3.
 41      """
 42      vals=[]
 43      for z in range(12):
 44          dx,dy=z%3,z//3
 45          if z==0:
 46              vals.append(F(d*d-1,4))
 47              continue
 48          h={}
 49          for x in range(3):
 50              for y in range(4):
 51                  a=x+3*y;b=(x+dx)%3+3*((y+dy)%4)
 52                  key=tuple(sorted((a,b)))
 53                  h[key]=h.get(key,F(0))+F(1,12)
 54          parts,den,w=integer_action(d,h,basis,(0,0))
 55          e,zq=product_quotient(parts,den,w,q)
 56          if zq!=scale: raise ValueError('different norm in a spin correlation')
 57          vals.append(e)
 58      return vals
 59
 60
 61  def interaction_energy(d,basis,q,h0,correlations,c,side):
 62      """Half the expectation of [V,[H_layer,V]] on the twirled product trial."""
 63      def weight(i,j):
 64          ci,cj=(c[i],c[j]) if side==0 else ([v[i] for v in c],[v[j] for v in c])
 65          v=[a-b for a,b in zip(ci,cj)]
 66          return sum(v[u]*v[w]*correlations[relative(u,w)] for u in range(12)
 67                     for w in range(12))/3
 68      pairs={tuple(sorted((i,j))):weight(i,j) for i in range(12) for j in range(i+1,12)}
 69      # Correlations are large rational quotients. Keep these coefficients
 70      # outside the integer matrix builder by taking each translation orbit
 71      # separately and combining its rational expectation afterwards.
 72      terms={}
 73      for key,a in h0.items():
 74          diff=sum(pairs[i,j] for idx,i in enumerate(key) for j in key[idx+1:])
 75          terms[key]=-a*diff*(1 if len(key)==2 else F(1,2))
 76      from rectangular_tori import remap
 77      maps=[[(j%3+x)%3+3*((j//3+y)%4) for j in range(12)] for x in range(3) for y in range(4)]
 78      value=F(0)
 79      while terms:
 80          k=next(iter(terms));coef=terms[k]
 81          orbit_terms={}
 82          for mapping in maps:
 83              part=remap({k:F(1)},mapping)
 84              for pair,sgn in part.items():
 85                  if pair in orbit_terms and orbit_terms[pair]!=sgn:
 86                      raise ValueError('inconsistent orientation under translations')
 87                  orbit_terms[pair]=sgn
 88          for key,sgn in orbit_terms.items():
 89              if terms.pop(key)!=sgn*coef: raise ValueError('noninvariant double commutator')
 90          if coef:
 91              parts,den,w=integer_action(d,orbit_terms,basis,(0,0))
 92              expectation,_=product_quotient(parts,den,w,q)
 93              value+=coef*expectation
 94      return value
 95
 96
 97  def layer_residual(d,h,basis,q):
 98      parts,den,w=integer_action(d,h,basis,(0,0))
 99      e,z=product_quotient(parts,den,w,q)
100      hr,hi=integer_matvec((parts[0],parts[2]),q)
101      # Every metric is a product of 2, 3 and orbit factors, so the common
102      # integer multiple permits an exact norm of the residual without per-site Fractions.
103      cm=math.lcm(*map(int,np.unique(w)))
104      sum2=sum((int(a)**2+int(b)**2)*(cm//int(s)) for a,b,s in zip(hr,hi,w))
105      variance=F(sum2,den**2*z*cm)-e**2
106      if variance<0: raise ValueError('negative exact variance')
107      up=math.isqrt((variance.numerator<<120)//variance.denominator)+1
108      return F(up,1<<60)
109
110
111  def transfer():
112      h=periodic_terms(instance(3))
113      mat=[[F(h.get(tuple(sorted((2*i,2*j+1))),0)) for j in range(12)] for i in range(12)]
114      if any(sum(row)!=1 or min(row)<0 for row in mat):
115          raise ValueError('wrong interlayer transfer')
116      return mat
117
118
119  def relative(i,j):
120      return (j%3-i%3)%3+3*((j//3-i//3)%4)
121
122
123  def energy_upper(folder,build):
124      # The variational state rho in the product algebra is the tensor product of
125      # independently twirled layer kets. The second trial direction V rho^(1/2)
126      # has norm squared Tr(rho V^2) and overlaps H rho^(1/2) by precisely that
127      # amount. Terms from H_A and H_B contain one spin expectation on the other layer.
128      if build:
129          folder.mkdir(exist_ok=False)
130          save(folder/'model.json',instance(3))
131      if json.loads((folder/'model.json').read_bytes())!=instance(3):
132          raise ValueError('wrong Hamiltonian')
133      cert={} if build else json.loads((folder/'witness.json').read_bytes())
134      corr=[];total=F(0)
135      details={}
136      for name,d,h in zip(('A','B'),(4,2),bare_layers()):
137          basis=orbit(d)
138          path=folder/f'{name}.npy'
139          if build:
140              np.save(path,prepare(d,h,basis));cert[name]=sha(path)
141          if sha(path)!=cert[name]: raise ValueError('changed trial')
142          q=np.load(path,allow_pickle=False)
143          if q.dtype!=np.int32 or q.shape!=(len(basis[0]),2): raise ValueError('bad trial')
144          parts,den,metric=integer_action(d,h,basis,(0,0))
145          e,n=product_quotient(parts,den,metric,q)
146          v=spin_correlators(d,basis,q,n)
147          details[name]=dict(energy=str(e),norm=str(n),correlations=list(map(str,v)))
148          corr.append(v);total+=e
149          print(f'{name} exact Rayleigh {float(e):.12f}',flush=True)
150      c=transfer()
151      v2=sum(c[i][j]*c[p][q]*corr[0][relative(i,p)]*corr[1][relative(j,q)]
152             for i in range(12) for j in range(12) for p in range(12) for q in range(12))/3
153      if v2<=0: raise ValueError('vanishing interlayer correction')
154      # For an exchange of spin 3/2 with spin 1/2 the endpoints are -5/4 and
155      # 3/4. The nonnegative coefficients of V sum to 12. Thus V^3 <= 9 V^2
156      # and ||V|| <= 15. Twirling leaves H_A,H_B and their residual norms invariant.
157      comm=F(0);res=F(0)
158      for idx,(d,name,h) in enumerate(zip((4,2),('A','B'),bare_layers())):
159          basis=orbit(d);q=np.load(folder/f'{name}.npy',allow_pickle=False)
160          comm+=interaction_energy(d,basis,q,h,corr[1-idx],c,idx)
161          res+=layer_residual(d,h,basis,q)
162      # Tr(rho V H0 V) = e <V²> + <[V,[H0,V]]>/2 + Re <V² (H0-e)>.
163      # Cauchy-Schwarz bounds the last term by 15 sqrt(<V²>) res.
164      sqrt_v=F(math.isqrt((v2.numerator<<120)//v2.denominator)+1,1<<60)
165      cap=total+9+(comm+15*sqrt_v*res)/v2
166      # rho^(1/2) and V rho^(1/2) are orthogonal. Minimize the Rayleigh form
167      # on rho^(1/2)+a V rho^(1/2) with an explicit rational a for replay.
168      guess=-(2/(float(cap-total)+math.sqrt(float(cap-total)**2+4*float(v2))))
169      a=F(guess).limit_denominator(10**9)
170      upper=(total+2*a*v2+a*a*v2*cap)/(1+a*a*v2)
171      rec=dict(model=sha(folder/'model.json'),conditions=sha(ROOT/'input/physical_conditions.json'),
172               scope='global-ground-energy',shape=[3,4],units='total/J_ref',
173               layers=details,product=str(total),v_squared=str(v2),second_upper=str(cap),
174               half_double_commutator=str(comm),product_residual_upper=str(res),
175               coefficient=str(a),upper=str(upper))
176      if build:
177          save(folder/'witness.json',cert);save(folder/'proposal.json',rec)
178      else:
179          if rec!=json.loads((folder/'proposal.json').read_bytes()): raise ValueError('replay mismatch')
180          save(folder/'receipt.json',rec)
181      print('product',float(total),'variance of V',float(v2),'corrected upper',float(upper),flush=True)
182
183
184  if __name__=='__main__':
185      p=argparse.ArgumentParser(description=__doc__)
186      p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path)
187      a=p.parse_args();energy_upper(a.folder,a.mode=='build')
```

## PROOF: strong_residual.py
`../strong_residual.py`  sha256 57b9147bfe6a1ebe

```
  1  """Replay a two-moment variational upper bound using commutators and scalar chiralities."""
  2  from collections import Counter
  3  import argparse
  4  from fractions import Fraction as F
  5  from itertools import product
  6  import json
  7  import math
  8  from pathlib import Path
  9  import numpy as np
 10  from bilayer import ROOT,scalar
 11  from certificate import save,sha
 12  from full_layer_trial import orbit,integer_action,bare_layers
 13  from rectangular_tori import remap,instance
 14  from whole_layer_upper import product_quotient,transfer,relative
 15
 16
 17  def cubic_trace(folder,source,build):
 18      """Only the invariant rank-three spin tensor survives the local SU(2) twirl.
 19
 20      For ordered distinct sites its Cartesian tensor is epsilon times the
 21      scalar chirality divided by six. Repeated indices are treated via the
 22      exact spin commutator. A product of the two tensors gives a factor 1/6.
 23      """
 24      base=json.loads((source/'receipt.json').read_bytes())
 25      if json.loads((source/'model.json').read_bytes())!=instance(3) or base['conditions']!=sha(ROOT/'input/physical_conditions.json'):
 26          raise ValueError('model binding mismatch')
 27      if build:
 28          folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
 29      if sha(folder/'model.json')!=base['model']:
 30          raise ValueError('different physical instance')
 31      c=transfer()
 32      maps=[[(j%3+x)%3+3*((j//3+y)%4) for j in range(12)] for x,y in product(range(3),range(4))]
 33      traces=[]
 34      for name,d in (('A',4),('B',2)):
 35          q=np.load(source/f'{name}.npy',allow_pickle=False)
 36          cert=json.loads((source/'witness.json').read_bytes())
 37          if sha(source/f'{name}.npy')!=cert[name]:
 38              raise ValueError('invalid source ket')
 39          basis=orbit(d);corr=list(map(F,base['layers'][name]['correlations']))
 40          chir={}
 41          for i in range(12):
 42              for j in range(i+1,12):
 43                  for k in range(j+1,12):
 44                      key=(i,j,k)
 45                      if key in chir: continue
 46                      signed=Counter()
 47                      for mp in maps: signed.update(remap({key:F(1)},mp))
 48                      # Stabilizers can reverse a triple. In that case its
 49                      # translation-invariant expectation vanishes.
 50                      sub={q:v/12 for q,v in signed.items() if v}
 51                      val=F(0)
 52                      if sub:
 53                          parts,den,w=integer_action(d,sub,basis,(0,0))
 54                          val,_=product_quotient(parts,den,w,q)
 55                      for mp in maps:
 56                          tri,sgn=scalar(tuple(mp[t] for t in key))
 57                          if tri in chir and chir[tri]!=val*sgn:
 58                              raise ValueError('incompatible chirality under translation')
 59                          chir[tri]=val*sgn
 60          # Use two rational quadratures for ordered repeated-site chiralities.
 61          tt={}
 62          for i,j,k in product(range(12),repeat=3):
 63              if i==j: tt[i,j,k]=(F(0),corr[relative(i,k)])
 64              elif j==k: tt[i,j,k]=(F(0),corr[relative(i,j)])
 65              elif i==k: tt[i,j,k]=(F(0),-corr[relative(i,j)])
 66              else:
 67                  key,s=scalar((i,j,k));tt[i,j,k]=(s*chir[key],F(0))
 68          common=math.lcm(*(x.denominator for pair in tt.values() for x in pair))
 69          re=np.empty((12,12,12),dtype=object);im=np.empty_like(re)
 70          for k,(a,b) in tt.items(): re[k]=int(a*common);im[k]=int(b*common)
 71          traces.append((re,im,common))
 72          print(f'{name} ordered three-spin tensor complete',flush=True)
 73      # Multiply the three translation transfer matrices with integral numerators.
 74      ci=np.array([[int(z*16) for z in row] for row in c],dtype=object)
 75      ar,ai,da=traces[0];br,bi,db=traces[1]
 76      def convolve(x):
 77          for _ in range(3):
 78              x=np.tensordot(ci,x,axes=(1,0)).transpose(1,2,0)
 79          return x
 80      cr,si=convolve(br),convolve(bi)
 81      re=int((ar*cr-ai*si).sum());im=int((ar*si+ai*cr).sum())
 82      if im: raise ValueError('nonreal exact cubic energy')
 83      triple=F(re,6*16**3*da*db)
 84      v2=F(base['v_squared']);e=F(base['product']);r=F(base['product_residual_upper'])
 85      if abs(triple)>15*v2: raise ValueError('cubic moment violates its spectral cap')
 86      root=F(math.isqrt((v2.numerator<<120)//v2.denominator)+1,1<<60)
 87      cap=e+(F(base['half_double_commutator'])+15*root*r+triple)/v2
 88      guess=-2/(float(cap-e)+math.sqrt(float(cap-e)**2+4*float(v2)))
 89      a=F(guess).limit_denominator(10**9)
 90      upper=(e+2*a*v2+a*a*v2*cap)/(1+a*a*v2)
 91      receipt=dict(model=sha(folder/'model.json'),conditions=base['conditions'],seed_receipt=sha(source/'receipt.json'),
 92                   scope='global-ground-energy',shape=[3,4],units='total/J_ref',v_cubed=str(triple),
 93                   second_upper=str(cap),coefficient=str(a),upper=str(upper))
 94      if build: save(folder/'construction.json',receipt)
 95      else:
 96          if receipt!=json.loads((folder/'construction.json').read_bytes()): raise ValueError('cubic replay mismatch')
 97          save(folder/'receipt.json',receipt)
 98      print('cubic moment',float(triple),'second upper',float(cap),'coupled upper',float(upper),flush=True)
 99
100
101  if __name__=='__main__':
102      p=argparse.ArgumentParser(description=__doc__)
103      p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path);p.add_argument('source',type=Path)
104      a=p.parse_args();cubic_trace(a.folder,a.source,a.mode=='build')
```

## PROOF: plaquette_pair.py
`../plaquette_pair.py`  sha256 95aa69ed3cf37366

```
  1  """Lower bound for the positive interlayer remainder on the 3x4 Fibonacci torus."""
  2  import argparse
  3  from collections import Counter
  4  from fractions import Fraction as F
  5  from itertools import combinations_with_replacement,product
  6  import json
  7  from pathlib import Path
  8  import numpy as np
  9  from scipy.linalg import eigh
 10  from bilayer import ROOT,matrix
 11  from certificate import sha,save
 12  from rectangular_tori import instance
 13  from strip_index import polar_audit
 14  from four_row_bound import downward
 15
 16
 17  def dimension_pairs():
 18      # Three independent SU(2) spins, coupling their first two before the third.
 19      def triple(twice_s):
 20          return sorted({j+1 for two in range(0,2*twice_s+1,2)
 21                         for j in range(abs(two-twice_s),two+twice_s+1,2)})
 22      return list(product(triple(3),triple(1)))
 23
 24
 25  def local_action(left,right,alpha):
 26      dims=(4,2,*left,*right); terms=Counter();offset=F(0)
 27      beta=1/(1024*alpha)
 28      for a,b in ((2,3),(4,5)):
 29          for i,j,g in ((0,a,alpha),(1,b,beta)):
 30              terms[i,j]+=2*g
 31              offset+=g*sum(F(dims[k]**2-1,4) for k in (i,j))
 32          for i,j in product((0,a),(1,b)):
 33              terms[tuple(sorted((i,j)))]+=F(1,16)
 34      return matrix(dims,terms),offset
 35
 36
 37  def geometry():
 38      plaquettes=[]
 39      for y in range(4):
 40          for x in range(3):
 41              plaquettes.append({(x+i)%3+3*((y+j)%4) for i,j in product((0,1),repeat=2)})
 42      count=Counter()
 43      for i,p in enumerate(plaquettes):
 44          j=(i%3+1)%3+3*((i//3+1)%4)
 45          if len(p&plaquettes[j])!=1: raise ValueError('plaquettes must share exactly one rung')
 46          count.update((i,j))
 47      if count!=dict.fromkeys(range(12),2): raise ValueError('wrong plaquette multiplicities')
 48      return F(len(plaquettes),2)
 49
 50
 51  def run(folder,build,reference_path):
 52      if build:
 53          folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
 54      reference=json.loads(reference_path.read_bytes())
 55      if (json.loads((folder/'model.json').read_bytes())!=instance(3) or reference['model']!=sha(folder/'model.json')
 56           or reference['conditions']!=sha(ROOT/'input/physical_conditions.json') or reference['shape']!=[3,4]
 57           or reference['scope']!='global-ground-energy' or reference['units' if 'units' in reference else 'energy']!='total/J_ref'
 58           or reference['alpha']!='3/176'):
 59          raise ValueError('incorrect independent reference bound')
 60      coefficient=geometry();alpha=F(3,176)
 61      witness={} if build else json.loads((folder/'witness.json').read_bytes())
 62      sectors={};bounds=[]
 63      for count,(left,right) in enumerate(combinations_with_replacement(dimension_pairs(),2),1):
 64          tag='-'.join(map(str,(*left,*right)));path=folder/f'frame-{tag}.npz'
 65          act,offset=local_action(left,right,alpha)
 66          if act.ki.nnz: raise ValueError('two-plaquette operator must be real')
 67          h=act.numeric().real.tocsr()
 68          if build:
 69              energies,frame=eigh(h.toarray(order='F'),driver='evd',check_finite=False,overwrite_a=True)
 70              np.savez(path,energy=energies,frame=frame);witness[tag]=sha(path)
 71          if sha(path)!=witness[tag]: raise ValueError('changed pair spectral frame')
 72          with np.load(path,allow_pickle=False) as data:
 73              e=data['energy'];v=data['frame']
 74          n=h.shape[0]
 75          if (e.shape!=(n,) or v.shape!=(n,n) or not np.all(np.isfinite(e))
 76              or not np.all(np.isfinite(v)) or np.any(np.diff(e)<0)):
 77              raise ValueError('incomplete pair spectral frame')
 78          _,err=polar_audit(h,e,v)
 79          # Each physical sparse entry involves a single exact integer and a
 80          # positive square root of its diagonal metric ratio; the absolute
 81          # row sum bounds assembly in spectral norm for the Hermitian operator.
 82          err+=128*2**-53*max(np.asarray(abs(h).sum(axis=1)).ravel())+1e-10
 83          lo=downward(float(e[0])-err)+offset
 84          sectors[tag]=dict(dimension=n,lower=str(lo),scale=act.scale,offset=str(offset))
 85          bounds.append(lo)
 86          if count%10==0:
 87              print('verified two-plaquette sectors',count,flush=True)
 88      if set(witness)!=set(sectors): raise ValueError('wrong pair sector set')
 89      pair=min(bounds)
 90      lower=F(reference['lower'])+coefficient*pair
 91      receipt=dict(model=sha(folder/'model.json'),conditions=reference['conditions'],shape=[3,4],
 92                   scope='global-ground-energy',units='total/J_ref',alpha=str(alpha),
 93                   reference=sha(reference_path),reference_lower=reference['lower'],pair_lower=str(pair),
 94                   global_remainder=str(coefficient*pair),sectors=sectors,lower=str(lower))
 95      if build:
 96          save(folder/'witness.json',witness);save(folder/'construction.json',receipt)
 97      else:
 98          if json.loads((folder/'construction.json').read_bytes())!=receipt: raise ValueError('pair replay mismatch')
 99          save(folder/'receipt.json',receipt)
100      print('pair',float(pair),'global correction',float(coefficient*pair),'lower',float(lower),flush=True)
101
102
103  if __name__=='__main__':
104      p=argparse.ArgumentParser(description=__doc__)
105      p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path);p.add_argument('reference',type=Path)
106      a=p.parse_args();run(a.folder,a.mode=='build',a.reference)
```

## PROOF: four_row_cap.py
`../four_row_cap.py`  sha256 2d453ccdc277508e

```
 1  """Exact physical ceiling on the single-weight Fourier-square reference energy."""
 2  import argparse
 3  from collections import Counter
 4  from fractions import Fraction as F
 5  import json
 6  from pathlib import Path
 7  import numpy as np
 8  from scipy.sparse.linalg import eigsh
 9
10  from bilayer import ROOT,clean,matrix
11  from certificate import save,sha
12  from full_layer_trial import orbit,integer_action,numeric
13  from rectangular_tori import layer_split,lower_supports,remap,instance,integer_trial,rayleigh
14  from whole_layer_upper import product_quotient
15
16
17  def verify(folder,build):
18      alpha=F(3,176)
19      if build:
20          folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
21      if json.loads((folder/'model.json').read_bytes())!=instance(3):
22          raise ValueError('different physical model')
23      _,terms,constant,_=layer_split(3,alpha,'3x3')
24      A=Counter()
25      for s in lower_supports(3,'3x3'):
26          A.update(remap(terms[0],s))
27      total=constant;result={}
28      for side,d,term in zip(('A','B'),(4,2),(clean(A),terms[1])):
29          basis=orbit(d)
30          parts,den,w=integer_action(d,term,basis,(0,0))
31          path=folder/f'{side}.npy'
32          if build:
33              hh=numeric(parts,den,w)
34              e,v=eigsh(hh,k=1,v0=np.random.default_rng(3114).normal(size=len(w)),
35                         which='SA',tol=8e-13)
36              v=v[:,0]/np.sqrt(w)
37              v*=2**29/np.max(abs(v))
38              np.save(path,np.rint(np.column_stack((v.real,v.imag))).astype(np.int32))
39          q=np.load(path,allow_pickle=False)
40          if q.dtype!=np.int32 or q.shape!=(len(w),2): raise ValueError('invalid trial')
41          energy,n=product_quotient(parts,den,w,q)
42          total+=energy
43          result[side]=dict(state=sha(path),energy=str(energy),norm=str(n))
44      receipt=dict(model=sha(folder/'model.json'),conditions=sha(ROOT/'input/physical_conditions.json'),
45          alpha=str(alpha),shape=[3,4],units='total/J_ref',scope='reference-operator-ground-energy',
46          constant=str(constant),layers=result,reference_upper=str(total))
47      if build: save(folder/'construction.json',receipt)
48      else:
49          if receipt!=json.loads((folder/'construction.json').read_bytes()):
50              raise ValueError('reference ceiling replay failed')
51          save(folder/'receipt.json',receipt)
52      print('reference ceiling',float(total),flush=True)
53
54
55  def separated_ceiling(folder,reference,build):
56      """Three equal twirled column states bound the minimum of D from above."""
57      r=json.loads((reference/'receipt.json').read_bytes())
58      if build:
59          folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
60      if (json.loads((folder/'model.json').read_bytes())!=instance(3) or r['model']!=sha(folder/'model.json') or
61          r['conditions']!=sha(ROOT/'input/physical_conditions.json') or r['shape']!=[3,4] or
62          r['scope']!='reference-operator-ground-energy' or r['alpha']!='3/176'):
63          raise ValueError('wrong reference ceiling')
64      alpha=F(r['alpha']);terms=Counter();shift=F(0)
65      for y in range(4):
66          yy=(y+1)%4
67          for d,g,s in ((0,alpha,F(3,2)),(1,1/(1024*alpha),F(1,2))):
68              terms[tuple(sorted((2*y+d,2*yy+d)))]+=2*g
69              shift+=2*g*s*(s+1)
70          for i in (y,yy):
71              for j in (y,yy):
72                  terms[tuple(sorted((2*i,2*j+1)))]+=F(1,16)
73      act=matrix((4,2)*4,terms)
74      path=folder/'column.npy'
75      if build: np.save(path,integer_trial(act))
76      # Each plaquette is the union of two vertical adjacent-site segments.
77      # Different columns are independent SU(2) twirls, so their cross terms vanish.
78      d_upper=6*(shift+rayleigh(act,np.load(path,allow_pickle=False)))
79      cap=F(r['reference_upper'])+d_upper
80      res=dict(model=r['model'],conditions=r['conditions'],shape=[3,4],units='total/J_ref',
81               scope='separately-minimized-reference-and-remainder',alpha=r['alpha'],
82               vector=sha(path),reference_upper=r['reference_upper'],reference_receipt=sha(reference/'receipt.json'),
83               remainder_upper=str(d_upper),ceiling=str(cap))
84      if build: save(folder/'construction.json',res)
85      else:
86          if res!=json.loads((folder/'construction.json').read_bytes()): raise ValueError('separate ceiling replay mismatch')
87          save(folder/'receipt.json',res)
88      print('remainder ceiling',float(d_upper),'separately minimized ceiling',float(cap),flush=True)
89
90
91  if __name__=='__main__':
92      p=argparse.ArgumentParser(description=__doc__)
93      p.add_argument('mode',choices=('build','verify'));p.add_argument('folder',type=Path)
94      p.add_argument('--separated',type=Path)
95      a=p.parse_args()
96      if a.separated: separated_ceiling(a.folder,a.separated,a.mode=='build')
97      else: verify(a.folder,a.mode=='build')
```

## PROOF: enriched-verify.json
`../../../../autoTQFT-data/work/runs/fibonacci-3x4-full-layers-20261114/enriched-verify.json`  sha256 b3f6f3f859f9fe88

```
  1  {
  2    "alpha": "3/176",
  3    "baseline_receipt": "d3b833a1591762e076bc41e20fcec838ad9e209cfb13f50a086c9516cf724842",
  4    "conditions": "982d94f5263dab27ed1b22ccdc94386cb1c9a6177cf83e1e55666e7421160d47",
  5    "cut": -8.45,
  6    "deficit_dimension": 3322,
  7    "deficit_norm_bound": 2.919677030028361,
  8    "energy": "total/J_ref",
  9    "frame_sha256": {
 10      "0": "2a90867d93598af4c0ae8edacf1706854309effb1311aa295bfa97cef8682ca3",
 11      "1": "a366e9d23c710c0626d795894e0715de9c0d7a0ab94cebce8cae6b202a040fa5",
 12      "2": "c1e3de40c77f7819a3d06145469bd7c2dee406dd7d3cbf4c60207001cc862323"
 13    },
 14    "layer_A_lower": "-183598385153/5000000000",
 15    "layer_B_lower": "-40915848231/5000000000",
 16    "local_frame_error": 3.4158168580253063e-06,
 17    "local_levels": [
 18      {
 19        "energy": -9.919661961563756,
 20        "level": 0,
 21        "momentum": 0,
 22        "spin": 0.5
 23      },
 24      {
 25        "energy": -9.805973062562323,
 26        "level": 1,
 27        "momentum": 0,
 28        "spin": 2.5
 29      },
 30      {
 31        "energy": -9.434046242091155,
 32        "level": 2,
 33        "momentum": 0,
 34        "spin": 1.5
 35      },
 36      {
 37        "energy": -9.253754884433834,
 38        "level": 3,
 39        "momentum": 0,
 40        "spin": 1.5
 41      },
 42      {
 43        "energy": -9.145138340715876,
 44        "level": 4,
 45        "momentum": 0,
 46        "spin": 1.5
 47      },
 48      {
 49        "energy": -9.131910547315641,
 50        "level": 5,
 51        "momentum": 0,
 52        "spin": 1.5
 53      },
 54      {
 55        "energy": -9.123148905263847,
 56        "level": 6,
 57        "momentum": 0,
 58        "spin": 1.5
 59      },
 60      {
 61        "energy": -8.960791909358313,
 62        "level": 7,
 63        "momentum": 0,
 64        "spin": 0.5
 65      },
 66      {
 67        "energy": -8.932678116742876,
 68        "level": 8,
 69        "momentum": 0,
 70        "spin": 1.5
 71      },
 72      {
 73        "energy": -8.910866170880778,
 74        "level": 9,
 75        "momentum": 0,
 76        "spin": 1.5
 77      },
 78      {
 79        "energy": -8.878380816914497,
 80        "level": 10,
 81        "momentum": 0,
 82        "spin": 0.5
 83      },
 84      {
 85        "energy": -8.838911028826816,
 86        "level": 11,
 87        "momentum": 0,
 88        "spin": 2.5
 89      },
 90      {
 91        "energy": -8.831586081944408,
 92        "level": 12,
 93        "momentum": 0,
 94        "spin": 4.5
 95      },
 96      {
 97        "energy": -8.817894007001485,
 98        "level": 13,
 99        "momentum": 0,
100        "spin": 2.5
101      },
102      {
103        "energy": -8.790305069569254,
104        "level": 14,
105        "momentum": 0,
106        "spin": 0.5
107      },
108      {
109        "energy": -8.774567552852792,
110        "level": 15,
111        "momentum": 0,
112        "spin": 2.5
113      },
114      {
115        "energy": -8.759054221949906,
116        "level": 16,
117        "momentum": 0,
118        "spin": 0.5
119      },
120      {
121        "energy": -8.757454418737515,
122        "level": 17,
123        "momentum": 0,
124        "spin": 1.5
125      },
126      {
127        "energy": -8.73017043272399,
128        "level": 18,
129        "momentum": 0,
130        "spin": 2.5
131      },
132      {
133        "energy": -8.676121500876087,
134        "level": 19,
135        "momentum": 0,
136        "spin": 0.5
137      },
138      {
139        "energy": -8.655344950091768,
140        "level": 20,
141        "momentum": 0,
142        "spin": 1.5
143      },
144      {
145        "energy": -8.635505995522891,
146        "level": 21,
147        "momentum": 0,
148        "spin": 1.5
149      },
150      {
151        "energy": -8.625605287488511,
152        "level": 22,
153        "momentum": 0,
154        "spin": 0.5
155      },
156      {
157        "energy": -8.624218711049117,
158        "level": 23,
159        "momentum": 0,
160        "spin": 2.5
161      },
162      {
163        "energy": -8.596798634000416,
164        "level": 24,
165        "momentum": 0,
166        "spin": 0.5
167      },
168      {
169        "energy": -8.580446828694395,
170        "level": 25,
171        "momentum": 0,
172        "spin": 1.5
173      },
174      {
175        "energy": -8.57530870238774,
176        "level": 26,
177        "momentum": 0,
178        "spin": 1.5
179      },
180      {
181        "energy": -8.543490597673928,
182        "level": 27,
183        "momentum": 0,
184        "spin": 3.5
185      },
186      {
187        "energy": -8.51288824107583,
188        "level": 28,
189        "momentum": 0,
190        "spin": 0.5
191      },
192      {
193        "energy": -8.479231525980017,
194        "level": 29,
195        "momentum": 0,
196        "spin": 0.5
197      },
198      {
199        "energy": -9.8729840743743,
200        "level": 0,
201        "momentum": 1,
202        "spin": 1.5
203      },
204      {
205        "energy": -9.51119651648735,
206        "level": 1,
207        "momentum": 1,
208        "spin": 0.5
209      },
210      {
211        "energy": -9.438196130013456,
212        "level": 2,
213        "momentum": 1,
214        "spin": 2.5
215      },
216      {
217        "energy": -9.38894417424023,
218        "level": 3,
219        "momentum": 1,
220        "spin": 0.5
221      },
222      {
223        "energy": -9.336036671724655,
224        "level": 4,
225        "momentum": 1,
226        "spin": 3.5
227      },
228      {
229        "energy": -9.215954939805318,
230        "level": 5,
231        "momentum": 1,
232        "spin": 1.5
233      },
234      {
235        "energy": -9.182342944147509,
236        "level": 6,
237        "momentum": 1,
238        "spin": 0.5
239      },
240      {
241        "energy": -9.157716415854807,
242        "level": 7,
243        "momentum": 1,
244        "spin": 2.5
245      },
246      {
247        "energy": -9.13964989947238,
248        "level": 8,
249        "momentum": 1,
250        "spin": 1.5
251      },
252      {
253        "energy": -9.081989364276541,
254        "level": 9,
255        "momentum": 1,
256        "spin": 0.5
257      },
258      {
259        "energy": -9.011047405201369,
260        "level": 10,
261        "momentum": 1,
262        "spin": 0.5
263      },
264      {
265        "energy": -8.938415958407614,
266        "level": 11,
267        "momentum": 1,
268        "spin": 1.5
269      },
270      {
271        "energy": -8.880553233372519,
272        "level": 12,
273        "momentum": 1,
274        "spin": 2.5
275      },
276      {
277        "energy": -8.86793238519566,
278        "level": 13,
279        "momentum": 1,
280        "spin": 2.5
281      },
282      {
283        "energy": -8.818437308615206,
284        "level": 14,
285        "momentum": 1,
286        "spin": 1.5
287      },
288      {
289        "energy": -8.81718869133202,
290        "level": 15,
291        "momentum": 1,
292        "spin": 0.5
293      },
294      {
295        "energy": -8.815761143571116,
296        "level": 16,
297        "momentum": 1,
298        "spin": 1.5
299      },
300      {
301        "energy": -8.739100001681226,
302        "level": 17,
303        "momentum": 1,
304        "spin": 0.5
305      },
306      {
307        "energy": -8.67424132212786,
308        "level": 18,
309        "momentum": 1,
310        "spin": 1.5
311      },
312      {
313        "energy": -8.63984615533576,
314        "level": 19,
315        "momentum": 1,
316        "spin": 3.5
317      },
318      {
319        "energy": -8.601148256848889,
320        "level": 20,
321        "momentum": 1,
322        "spin": 0.5
323      },
324      {
325        "energy": -8.592079341268168,
326        "level": 21,
327        "momentum": 1,
328        "spin": 1.5
329      },
330      {
331        "energy": -8.577495062914819,
332        "level": 22,
333        "momentum": 1,
334        "spin": 0.5
335      },
336      {
337        "energy": -8.530118747639792,
338        "level": 23,
339        "momentum": 1,
340        "spin": 3.5
341      },
342      {
343        "energy": -8.496240544547312,
344        "level": 24,
345        "momentum": 1,
346        "spin": 0.5
347      },
348      {
349        "energy": -8.494736530963237,
350        "level": 25,
351        "momentum": 1,
352        "spin": 1.5
353      },
354      {
355        "energy": -9.872984074374306,
356        "level": 0,
357        "momentum": 2,
358        "spin": 1.5
359      },
360      {
361        "energy": -9.511196516487342,
362        "level": 1,
363        "momentum": 2,
364        "spin": 0.5
365      },
366      {
367        "energy": -9.43819613001345,
368        "level": 2,
369        "momentum": 2,
370        "spin": 2.5
371      },
372      {
373        "energy": -9.388944174240224,
374        "level": 3,
375        "momentum": 2,
376        "spin": 0.5
377      },
378      {
379        "energy": -9.33603667172465,
380        "level": 4,
381        "momentum": 2,
382        "spin": 3.5
383      },
384      {
385        "energy": -9.215954939805318,
386        "level": 5,
387        "momentum": 2,
388        "spin": 1.5
389      },
390      {
391        "energy": -9.182342944147507,
392        "level": 6,
393        "momentum": 2,
394        "spin": 0.5
395      },
396      {
397        "energy": -9.157716415854805,
398        "level": 7,
399        "momentum": 2,
400        "spin": 2.5
401      },
402      {
403        "energy": -9.139649899472372,
404        "level": 8,
405        "momentum": 2,
406        "spin": 1.5
407      },
408      {
409        "energy": -9.081989364276538,
410        "level": 9,
411        "momentum": 2,
412        "spin": 0.5
413      },
414      {
415        "energy": -9.011047405201362,
416        "level": 10,
417        "momentum": 2,
418        "spin": 0.5
419      },
420      {
421        "energy": -8.938415958407614,
422        "level": 11,
423        "momentum": 2,
424        "spin": 1.5
425      },
426      {
427        "energy": -8.880553233372522,
428        "level": 12,
429        "momentum": 2,
430        "spin": 2.5
431      },
432      {
433        "energy": -8.867932385195658,
434        "level": 13,
435        "momentum": 2,
436        "spin": 2.5
437      },
438      {
439        "energy": -8.8184373086152,
440        "level": 14,
441        "momentum": 2,
442        "spin": 1.5
443      },
444      {
445        "energy": -8.817188691332017,
446        "level": 15,
447        "momentum": 2,
448        "spin": 0.5
449      },
450      {
451        "energy": -8.815761143571113,
452        "level": 16,
453        "momentum": 2,
454        "spin": 1.5
455      },
456      {
457        "energy": -8.739100001681217,
458        "level": 17,
459        "momentum": 2,
460        "spin": 0.5
461      },
462      {
463        "energy": -8.674241322127859,
464        "level": 18,
465        "momentum": 2,
466        "spin": 1.5
467      },
468      {
469        "energy": -8.63984615533576,
470        "level": 19,
471        "momentum": 2,
472        "spin": 3.5
473      },
474      {
475        "energy": -8.601148256848889,
476        "level": 20,
477        "momentum": 2,
478        "spin": 0.5
479      },
480      {
481        "energy": -8.592079341268162,
482        "level": 21,
483        "momentum": 2,
484        "spin": 1.5
485      },
486      {
487        "energy": -8.577495062914815,
488        "level": 22,
489        "momentum": 2,
490        "spin": 0.5
491      },
492      {
493        "energy": -8.53011874763979,
494        "level": 23,
495        "momentum": 2,
496        "spin": 3.5
497      },
498      {
499        "energy": -8.496240544547305,
500        "level": 24,
501        "momentum": 2,
502        "spin": 0.5
503      },
504      {
505        "energy": -8.494736530963232,
506        "level": 25,
507        "momentum": 2,
508        "spin": 1.5
509      }
510    ],
511    "lower": "-343980508403/6875000000",
512    "model": "7e6bc6090f49e14c0029fc7a58c9b888233c3ea4cf3cd204d8a238bc83998656",
513    "overlap_loss": 0.007582325054529835,
514    "scope": "global-ground-energy",
515    "shape": [
516      3,
517      4
518    ]
519  }
```

## PROOF: receipt.json
`../../../../autoTQFT-data/work/runs/fibonacci-3x4-full-layers-20261114/interlayer-pairs/receipt.json`  sha256 e908578d8c16b8e6

```
  1  {
  2    "alpha": "3/176",
  3    "conditions": "982d94f5263dab27ed1b22ccdc94386cb1c9a6177cf83e1e55666e7421160d47",
  4    "global_remainder": "3764553291/13750000000",
  5    "lower": "-136839292703/2750000000",
  6    "model": "7e6bc6090f49e14c0029fc7a58c9b888233c3ea4cf3cd204d8a238bc83998656",
  7    "pair_lower": "1254851097/27500000000",
  8    "reference": "b3f6f3f859f9fe8814f287e4768087dba9f76c2291e3d7c59a340be0fa95137d",
  9    "reference_lower": "-343980508403/6875000000",
 10    "scope": "global-ground-energy",
 11    "sectors": {
 12      "10-2-10-2": {
 13        "dimension": 284,
 14        "lower": "23294281559/110000000000",
 15        "offset": "805/704",
 16        "scale": 4224
 17      },
 18      "10-2-10-4": {
 19        "dimension": 552,
 20        "lower": "3763093479/22000000000",
 21        "offset": "463/352",
 22        "scale": 4224
 23      },
 24      "10-4-10-4": {
 25        "dimension": 1076,
 26        "lower": "120773419/880000000",
 27        "offset": "1047/704",
 28        "scale": 4224
 29      },
 30      "2-2-10-2": {
 31        "dimension": 64,
 32        "lower": "1643359031/10000000000",
 33        "offset": "47/64",
 34        "scale": 4224
 35      },
 36      "2-2-10-4": {
 37        "dimension": 128,
 38        "lower": "1029433793/10000000000",
 39        "offset": "29/32",
 40        "scale": 4224
 41      },
 42      "2-2-2-2": {
 43        "dimension": 30,
 44        "lower": "2973548353/55000000000",
 45        "offset": "229/704",
 46        "scale": 4224
 47      },
 48      "2-2-2-4": {
 49        "dimension": 52,
 50        "lower": "75944701/859375000",
 51        "offset": "175/352",
 52        "scale": 4224
 53      },
 54      "2-2-4-2": {
 55        "dimension": 52,
 56        "lower": "2519690863/55000000000",
 57        "offset": "265/704",
 58        "scale": 4224
 59      },
 60      "2-2-4-4": {
 61        "dimension": 92,
 62        "lower": "1949282273/27500000000",
 63        "offset": "193/352",
 64        "scale": 4224
 65      },
 66      "2-2-6-2": {
 67        "dimension": 62,
 68        "lower": "1563711397/22000000000",
 69        "offset": "325/704",
 70        "scale": 4224
 71      },
 72      "2-2-6-4": {
 73        "dimension": 116,
 74        "lower": "7648760083/110000000000",
 75        "offset": "223/352",
 76        "scale": 4224
 77      },
 78      "2-2-8-2": {
 79        "dimension": 64,
 80        "lower": "6590530677/55000000000",
 81        "offset": "409/704",
 82        "scale": 4224
 83      },
 84      "2-2-8-4": {
 85        "dimension": 126,
 86        "lower": "7887013001/110000000000",
 87        "offset": "265/352",
 88        "scale": 4224
 89      },
 90      "2-4-10-2": {
 91        "dimension": 128,
 92        "lower": "425478921/2500000000",
 93        "offset": "29/32",
 94        "scale": 4224
 95      },
 96      "2-4-10-4": {
 97        "dimension": 254,
 98        "lower": "1278192393/10000000000",
 99        "offset": "69/64",
100        "scale": 4224
101      },
102      "2-4-2-4": {
103        "dimension": 92,
104        "lower": "10511537719/110000000000",
105        "offset": "471/704",
106        "scale": 4224
107      },
108      "2-4-4-2": {
109        "dimension": 92,
110        "lower": "697185831/6875000000",
111        "offset": "193/352",
112        "scale": 4224
113      },
114      "2-4-4-4": {
115        "dimension": 168,
116        "lower": "5506673587/55000000000",
117        "offset": "507/704",
118        "scale": 4224
119      },
120      "2-4-6-2": {
121        "dimension": 116,
122        "lower": "149154059/1375000000",
123        "offset": "223/352",
124        "scale": 4224
125      },
126      "2-4-6-4": {
127        "dimension": 218,
128        "lower": "5840456461/55000000000",
129        "offset": "567/704",
130        "scale": 4224
131      },
132      "2-4-8-2": {
133        "dimension": 126,
134        "lower": "1708989583/13750000000",
135        "offset": "265/352",
136        "scale": 4224
137      },
138      "2-4-8-4": {
139        "dimension": 244,
140        "lower": "13834057841/110000000000",
141        "offset": "651/704",
142        "scale": 4224
143      },
144      "4-2-10-2": {
145        "dimension": 128,
146        "lower": "4501881583/27500000000",
147        "offset": "553/704",
148        "scale": 4224
149      },
150      "4-2-10-4": {
151        "dimension": 254,
152        "lower": "10968535681/110000000000",
153        "offset": "337/352",
154        "scale": 4224
155      },
156      "4-2-4-2": {
157        "dimension": 92,
158        "lower": "1254851097/27500000000",
159        "offset": "301/704",
160        "scale": 4224
161      },
162      "4-2-4-4": {
163        "dimension": 168,
164        "lower": "3489419009/55000000000",
165        "offset": "211/352",
166        "scale": 4224
167      },
168      "4-2-6-2": {
169        "dimension": 116,
170        "lower": "1917670549/27500000000",
171        "offset": "361/704",
172        "scale": 4224
173      },
174      "4-2-6-4": {
175        "dimension": 218,
176        "lower": "6849973637/110000000000",
177        "offset": "241/352",
178        "scale": 4224
179      },
180      "4-2-8-2": {
181        "dimension": 126,
182        "lower": "6560047303/55000000000",
183        "offset": "445/704",
184        "scale": 4224
185      },
186      "4-2-8-4": {
187        "dimension": 244,
188        "lower": "7547126557/110000000000",
189        "offset": "283/352",
190        "scale": 4224
191      },
192      "4-4-10-2": {
193        "dimension": 254,
194        "lower": "18754197389/110000000000",
195        "offset": "337/352",
196        "scale": 4224
197      },
198      "4-4-10-4": {
199        "dimension": 500,
200        "lower": "3265418971/27500000000",
201        "offset": "795/704",
202        "scale": 4224
203      },
204      "4-4-4-4": {
205        "dimension": 310,
206        "lower": "483367479/5500000000",
207        "offset": "543/704",
208        "scale": 4224
209      },
210      "4-4-6-2": {
211        "dimension": 218,
212        "lower": "9660890163/110000000000",
213        "offset": "241/352",
214        "scale": 4224
215      },
216      "4-4-6-4": {
217        "dimension": 412,
218        "lower": "4704173931/55000000000",
219        "offset": "603/704",
220        "scale": 4224
221      },
222      "4-4-8-2": {
223        "dimension": 244,
224        "lower": "6898363567/55000000000",
225        "offset": "283/352",
226        "scale": 4224
227      },
228      "4-4-8-4": {
229        "dimension": 472,
230        "lower": "9809331139/110000000000",
231        "offset": "687/704",
232        "scale": 4224
233      },
234      "6-2-10-2": {
235        "dimension": 190,
236        "lower": "17624918659/110000000000",
237        "offset": "613/704",
238        "scale": 4224
239      },
240      "6-2-10-4": {
241        "dimension": 372,
242        "lower": "3340077597/27500000000",
243        "offset": "367/352",
244        "scale": 4224
245      },
246      "6-2-6-2": {
247        "dimension": 156,
248        "lower": "10186104713/110000000000",
249        "offset": "421/704",
250        "scale": 4224
251      },
252      "6-2-6-4": {
253        "dimension": 296,
254        "lower": "9271821541/110000000000",
255        "offset": "271/352",
256        "scale": 4224
257      },
258      "6-2-8-2": {
259        "dimension": 180,
260        "lower": "1643475843/13750000000",
261        "offset": "505/704",
262        "scale": 4224
263      },
264      "6-2-8-4": {
265        "dimension": 346,
266        "lower": "10038660297/110000000000",
267        "offset": "313/352",
268        "scale": 4224
269      },
270      "6-4-10-2": {
271        "dimension": 372,
272        "lower": "5983157/34375000",
273        "offset": "367/352",
274        "scale": 4224
275      },
276      "6-4-10-4": {
277        "dimension": 728,
278        "lower": "12551322329/110000000000",
279        "offset": "855/704",
280        "scale": 4224
281      },
282      "6-4-6-4": {
283        "dimension": 564,
284        "lower": "9163405893/110000000000",
285        "offset": "663/704",
286        "scale": 4224
287      },
288      "6-4-8-2": {
289        "dimension": 346,
290        "lower": "14147668739/110000000000",
291        "offset": "313/352",
292        "scale": 4224
293      },
294      "6-4-8-4": {
295        "dimension": 668,
296        "lower": "9378330781/110000000000",
297        "offset": "747/704",
298        "scale": 4224
299      },
300      "8-2-10-2": {
301        "dimension": 244,
302        "lower": "4681022857/27500000000",
303        "offset": "697/704",
304        "scale": 4224
305      },
306      "8-2-10-4": {
307        "dimension": 474,
308        "lower": "2897959431/22000000000",
309        "offset": "409/352",
310        "scale": 4224
311      },
312      "8-2-8-2": {
313        "dimension": 220,
314        "lower": "1419494101/11000000000",
315        "offset": "589/704",
316        "scale": 4224
317      },
318      "8-2-8-4": {
319        "dimension": 424,
320        "lower": "458425663/3437500000",
321        "offset": "355/352",
322        "scale": 4224
323      },
324      "8-4-10-2": {
325        "dimension": 474,
326        "lower": "9501251583/55000000000",
327        "offset": "409/352",
328        "scale": 4224
329      },
330      "8-4-10-4": {
331        "dimension": 924,
332        "lower": "13255501499/110000000000",
333        "offset": "939/704",
334        "scale": 4224
335      },
336      "8-4-8-4": {
337        "dimension": 820,
338        "lower": "4961488437/55000000000",
339        "offset": "831/704",
340        "scale": 4224
341      }
342    },
343    "shape": [
344      3,
345      4
346    ],
347    "units": "total/J_ref"
348  }
```

## PROOF: receipt.json
`../../../../autoTQFT-data/work/runs/fibonacci-3x4-full-layers-20261114/cubic-upper/receipt.json`  sha256 46225f6165eca749

```
 1  {
 2    "coefficient": "-134094579/998873203",
 3    "conditions": "982d94f5263dab27ed1b22ccdc94386cb1c9a6177cf83e1e55666e7421160d47",
 4    "model": "7e6bc6090f49e14c0029fc7a58c9b888233c3ea4cf3cd204d8a238bc83998656",
 5    "scope": "global-ground-energy",
 6    "second_upper": "-291635305305799555038404920908803144225884668438729425240105086566325107126259623352237924524567159869090306803/7214315282847603606048026219464788963561428749116884713939811999377293301104368305381779504579161002491248640",
 7    "seed_receipt": "60af2ef68cf3eeaab29a8eb52db5088e3b92919ef1fafc65f9ced795ba7536d0",
 8    "shape": [
 9      3,
10      4
11    ],
12    "units": "total/J_ref",
13    "upper": "-6830582351012071482975220412978431459113685492558391355490388784834759690783770545651664481151806153243968928245691057717145971009/142679670390056189230495899410110534532007933972761271130141931088062622052010918019400001820992493903790264393013982918942392320",
14    "v_cubed": "-1263087331562726093315754234287028795129/42426558025037544054621863581594970501120"
15  }
```

## PROOF: receipt.json
`../../../../autoTQFT-data/work/runs/fibonacci-3x4-full-layers-20261114/separate-cap/receipt.json`  sha256 8f2674c380b8bda1

```
 1  {
 2    "alpha": "3/176",
 3    "ceiling": "-10603011380020340271825499788783103578012152113631239/215751303548422789879193677059153910296966001403100",
 4    "conditions": "982d94f5263dab27ed1b22ccdc94386cb1c9a6177cf83e1e55666e7421160d47",
 5    "model": "7e6bc6090f49e14c0029fc7a58c9b888233c3ea4cf3cd204d8a238bc83998656",
 6    "reference_receipt": "acdd6fe64d5dff22d104af8a5cc805a3883071d5cc2d934dfd503f3745eb80b7",
 7    "reference_upper": "-946860265787489656435154322948950012981/19049497052243848898133156590744334840",
 8    "remainder_upper": "507998544394037/906066141092200",
 9    "scope": "separately-minimized-reference-and-remainder",
10    "shape": [
11      3,
12      4
13    ],
14    "units": "total/J_ref",
15    "vector": "00832f211f42c9561dfb81bc01107098be78e2913f497df640c915dedd9f61a7"
16  }
```
