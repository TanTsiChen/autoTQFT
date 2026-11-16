# Verification packet C19

```json
{
  "id": "C19",
  "created": "2026-11-15T01:24:28",
  "mode": "contract",
  "inputs": {
    "../RESULTS.md": "adaa0d6cea24fa34bce97e698f85f82ad4acf35a297b7322f931508ada45187b",
    "../CONTRACT.md": "1788708cbaca32381854ad4b268151fcd97ad26b306ed9de41d5ba26a8069f91",
    "../physical_reference_space.py": "f490893ad736f779df1fd1878871a6ae20b4cfecea9d8b8a4e4994c74d96d3a3",
    "../b_singlet_space.py": "677330d5697bb8794e400a216db09fd76511a05a158af5a1320aa9bb6f403dac",
    "../vector_inverse.py": "e11fcc0d359653e81f8694f177cbd458eee00cb28afd5967961ae729dec3357d",
    "../singlet_extension.py": "3c9f19e8b5b7edf9108edc7c0f42bba127d46a333f8697ecceb8a056b8decae4",
    "../spin_deficit.py": "e986be52b0e9ae2b6daadebd25d9f761b52ec3093a11bb65149a82039917f229",
    "../scalar_krylov.py": "3ba31550a9de431b30251f184e526140d2758b7693fa836a7bfcb690c41b05af",
    "../fourier_trial.py": "db3b6ea4fc3229cfc57d5ab224c0b63afb57e17be85535f0330fbbd4c2facb4c",
    "../journal/rectangular-coupled-proof.md": "17cd69ea615dedaf12386ed801bc9bdae4af1d4d0260c64c9ede7847f12bb684"
  },
  "focus": "Check full physical sector coverage, outward energy inequalities, operator and inverse errors, and the independently witnessed zero-momentum singlet conclusion for 3x4."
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


Focus: Check full physical sector coverage, outward energy inequalities, operator and inverse errors, and the independently witnessed zero-momentum singlet conclusion for 3x4.

## CLAIM: RESULTS.md
`../RESULTS.md`  sha256 adaa0d6cea24fa34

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
 89  | 3x4 | −47.902143790 | −47.8753812883 | 0.026763 |
 90  | 4x4 | −73.013704758 | −61.526274019 | 11.487431 |
 91
 92  On each plaquette let S and s denote the sums of its four A and B spins. Writing the square of √α S + s/(32√α) gives the interlayer term S·s/16. Subtracting the sum D of these squares leaves a reference operator H₀ that is a sum of A strips, the entire B layer and a scalar. On 3x4 the four A strips each contain three consecutive rows and wrap around the three-site circumference, with α = 3/176. Bounding each strip separately gave −52.993011925 and a trial product of disjoint pieces gave −45.842265259. On 4x4 the four A strips each contain two columns and wrap around the four-site circumference, with α = 33/1024. Exact coefficient accounting and integer Gram residuals give the corresponding 4x4 entries above.
 93
 94  The interlayer Fourier coefficient at momentum (2πp/Lx, 2πq/Ly) is cos²(πp/Lx) cos²(πq/Ly). Nine momenta have nonzero coefficients on each torus. For the complete A layer, resolving total spin and both translation momenta gives maximum multiplicities of 21,554 on 3x4 and 3,165,696 on 4x4. One dense complex128 eigenvector matrix for these largest blocks occupies 6.92 GiB and 145.83 TiB respectively. The memory figures concern the reference layer alone. No external 3x4 ED result exists for this comparison. The difference between the independent physical bounds measures the certified total-energy accuracy. [Certificate construction and dimension counts](rectangular_tori.py).
 95
 96  ### Four overlapping strips and a positive interlayer remainder on 3x4
 97
 98  For a translated A strip h, the spectral theorem gives h ≥ tI − (tI−h)₊. At t = −8.45 the strip spectrum below the threshold consists of 82 spin multiplets, counted separately in the three momenta. All other levels are bounded through complete spectral frames of dimension 10,092. Adding the missing row lifts the low strip space into the complete A layer. The sum of the four translated positive parts has the same nonzero spectrum as the Gram matrix of their weighted columns. This Gram includes the contractions between adjacent strips and between opposite strips. Vertical translations split it into four blocks of dimension 3,322. Its largest eigenvalue, including arithmetic and eigenvector errors, is at most 2.919677031. Hence the full A contribution is at least 4t − 2.919677031. With the complete B layer and the scalar shift this gives H₀ ≥ −50.033528495 I. [Four-strip verifier](four_row_bound.py).
 99
100  Each plaquette p and its diagonal translate q share exactly one rung. In their two squares, the other three spins of each species enter only through their collective spin. For species A these spins can have total spin 1/2, 3/2, 5/2, 7/2 or 9/2. For B the possibilities are 1/2 and 3/2. Interchanging p and q leaves 55 unordered pairs of sectors. Their complete spectral audit gives Dₚ + D_q ≥ 0.04563094898 I. Each plaquette occurs twice in the twelve translated inequalities, giving D ≥ 0.27378569389 I. Adding this to the four-strip reference bound gives the earlier physical endpoint −49.759742802, rounded down. [Interlayer square verifier](plaquette_pair.py).
101
102  The upper witness starts with the product density ρ of two independently spin-averaged complete-layer trial vectors. Its energy is −47.85317678508 to the displayed precision. The interacting trial is (I+aV)ρ(I+aV), normalized by its trace, where V is the physical interlayer coupling and a is a saved rational number. The layer correlation functions determine Tr(ρV²) and Tr(ρV³) exactly, including all repeated-site commutators. The layer double commutator and the measured layer residuals bound the remaining term Tr(ρV H₀ᵇ V), where H₀ᵇ denotes the sum of the two bare layer Hamiltonians. The resulting variational upper endpoint is −47.873550116, rounded upwards. [Layer commutator and residuals](whole_layer_upper.py) and [cubic moment contraction](strong_residual.py).
103
104  At the fixed α = 3/176, separate minimization can yield at most −49.144599386, rounded upwards. A full-layer product bounds the minimum of H₀ from above by −49.70526325134, while a product over three independently spin-averaged columns bounds the minimum of D from above by 0.560663864762. These trials refer to two different operators and can be used simultaneously to cap the sum of their separate minima. This ceiling measures the limitation of that decomposition. It leaves the jointly coupled spectrum and the 1e-4 target open. [Two variational ceilings](four_row_cap.py).
105
106  ### Joint physical comparison on 3x4
107
108  The certified interval in the table includes all twelve momenta and all physical total spins. Complete A-strip counts identify the low multiplets of the reference layers. Retaining their coupling to the positive square remainder gives a sectorwise Schur inequality. In the zero-momentum singlet sector, keeping two low A singlets together with all fourteen B singlets gives the lower bound −47.902143790. Scalar transfers preserve the separate layer spins. Interlayer exchange instead creates a triplet in each layer, so its complementary inverse can be bounded separately in the corresponding momentum channels. The competing (0,π) singlet sector is bounded below by −47.696223797 using one additional A singlet at (0,π). Every sector outside zero momentum and total spin zero has energy at least −47.78995093. The variational upper bound therefore places the entire ground eigenspace in the zero-momentum singlet sector. These bounds establish positivity on the complete finite Hilbert space. The corresponding SOS squares can have support on all twelve rungs. [Proof, sector coverage and arithmetic verification](journal/rectangular-coupled-proof.md).
109
110  Three independently weighted transfer operators lower the certified physical Rayleigh upper bound to −47.8753812883, rounded up. The resulting interval has width at most 0.026762501674 in total-energy units. This does not achieve 1e-4. A separate DMRG calculation produced −47.83317835 at bond dimension 512. Its energy is above the certified variational endpoint and does not enter the interval. [Variational certificate](fourier_trial.py) and [finite-MPS calculation](bilayer_dmrg.py).
```

## CONTEXT: CONTRACT.md
`../CONTRACT.md`  sha256 1788708cbaca3238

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
10  Use the retained same-instance ED value for 3x3. For 3x4 there is no external ED result. Compute from the Hamiltonian and compare the independent lower and variational upper bounds in units of J_ref. The active minimum accuracy is 1e-4 in absolute total energy. The stricter 1e-6 benchmark remains recorded for the previous hierarchy.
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
35  - 2026-11-15. The user confirms that no 3x4 ED file or energy is available. Calculate the 3x4 result independently and judge certification by the width of the physical total-energy interval.
```

## CONTEXT: physical_reference_space.py
`../physical_reference_space.py`  sha256 f490893ad736f779

```
  1  """Positive-remainder comparison on coupled 3x4 reference multiplets in the physical singlet sector."""
  2  import argparse
  3  from collections import Counter
  4  from fractions import Fraction as F
  5  import json
  6  import math
  7  from pathlib import Path
  8  import numpy as np
  9  from bilayer import ROOT,clean
 10  from certificate import save,sha
 11  from full_layer_trial import orbit,integer_action,numeric,bare_layers
 12  from four_row_bound import downward
 13  from rectangular_tori import instance,layer_split,lower_supports,remap,component
 14  from sector_schur import bblocks,spin_parts
 15  from strip_schur_count import audit_dense
 16  from whole_layer_upper import relative,transfer
 17  import scalar_krylov
 18  from vector_inverse import TransferBlock
 19
 20
 21  def pair_sums(z):
 22      dx,dy=z%3,z//3;terms=Counter()
 23      for x in range(3):
 24          for y in range(4):
 25              a=x+3*y;b=(x+dx)%3+3*((y+dy)%4)
 26              terms[tuple(sorted((a,b)))]+=F(1,12)
 27      return terms
 28
 29
 30  def transferred_square(k):
 31      weights=transfer()[0];dx,dy=map(int,k)
 32      val=sum(float(w)*np.exp(-2j*np.pi*(dx*(i%3)/3+dy*(i//3)/4)) for i,w in enumerate(weights))
 33      return 0. if abs(val)<1e-13 else abs(val)**2
 34
 35
 36  def layer_compressions(d,tag,basis,delta,vectors):
 37      k=tuple(map(int,tag));p,den,w=integer_action(d,delta,basis,k)
 38      from strip_index import orthogonal
 39      op,err=orthogonal(p,den,w)
 40      x=vectors;dx=op @ x
 41      delta1=x.conj().T @ dx;delta2=dx.conj().T @ dx
 42      ans=[np.eye(x.shape[1])*((d*d-1)/4)]
 43      for z in range(1,12):
 44          pp,dd,ww=integer_action(d,pair_sums(z),basis,k)
 45          if not np.array_equal(ww,w):raise ValueError('different matrix-element metric')
 46          hh,err=orthogonal(pp,dd,ww)
 47          if err>1e-9:raise ValueError('unresolved correlation assembly')
 48          val=x.conj().T @ (hh @ x)
 49          ans.append((val+val.conj().T)/2)
 50      # A reference subspace contains only singlets with the same momentum.
 51      # Each transition density is translation invariant. In particular every
 52      # scalar pair expectation is the translation average used above.
 53      return delta1,delta2,ans,dx
 54
 55
 56  def scalar_resolvent_moments(h,x,dx,eps):
 57      # The exact A-layer complement commutes with its Hamiltonian. Its first
 58      # three transfer moments can all be formed with one sparse multiplication.
 59      trial_q=dx-x @ (x.conj().T @ dx)
 60      hr=h @ trial_q
 61      result=[trial_q.conj().T @ trial_q,trial_q.conj().T @ hr,hr.conj().T @ hr]
 62      norms=[np.linalg.norm(trial_q,'fro'),np.linalg.norm(hr,'fro')]
 63      # ||Delta_A|| <= 12 alpha * 42 < 9. Moving its ket and orthogonal
 64      # projection costs at most 4 ||Delta_A|| times the frame displacement.
 65      aq=36*eps+2e-7
 66      hcap=float(np.max(np.asarray(abs(h).sum(axis=1))))+1e-7
 67      ah=hcap*aq+2e-7
 68      errors=[(2*norms[0]+aq)*aq,aq*norms[1]+ah*norms[0]+aq*ah,(2*norms[1]+ah)*ah]
 69      return [(g+g.conj().T)/2 for g in result],np.array(errors)+2e-7
 70
 71
 72  def scalar_upper(z,offset,floor,moments,errors):
 73      # A^-1 = 2s I - s^2 A + (I-sA) A^-1 (I-sA), with A >= gI.
 74      # Each chosen scalar s gives an upper bound through the last residual.
 75      g=floor-z-2e-9;c=offset-z
 76      if g<=0:raise ValueError('outside positive scalar resolvent')
 77      m0,m1,m2=moments
 78      zm1=m1+c*m0;zm2=m2+2*c*m1+c*c*m0
 79      den=np.trace(zm2-g*zm1).real
 80      s=max(0.,min(5.,np.trace(zm1-g*m0).real/den)) if den>1e-12 else 0.
 81      a0=(2*s-s*s*c)+(1-s*c)**2/g
 82      a1=-s*s-2*s*(1-s*c)/g
 83      a2=s*s/g
 84      error=abs(a0)*errors[0]+abs(a1)*errors[1]+abs(a2)*errors[2]+1e-7
 85      return a0*m0+a1*m1+a2*m2+error*np.eye(len(m0))
 86
 87
 88  def b_scalar_weight(z,levels,shift,ket,ham,delta,ket_error,second,rb):
 89      # A does not change and the two A columns stay orthogonal. The true
 90      # scalar fluctuations in B have separate complementary inverse weights.
 91      source=delta @ ket
 92      source-=ket*np.vdot(ket,source)
 93      results=[];hs=np.eye(len(ket))
 94      dist=4*rb*ket_error+1e-8
 95      for ea in levels:
 96          c=float(ea+shift)-z;gap=float(ea+shift+second)-z-1e-9
 97          a=ham+c*hs
 98          dest=np.linalg.solve(a+15*np.outer(ket,ket.conj()),source)
 99          dest-=ket*np.vdot(ket,dest)
100          # Use v=Q_true dest as an approximate solution of A v=w.
101          nd=np.linalg.norm(dest);vd=2*ket_error*nd+1e-9
102          cap=np.linalg.norm(ham,'fro')+abs(c)+1
103          res=np.linalg.norm(source-a @ dest)+dist+cap*vd+2e-8
104          linear=(2*np.vdot(source,dest).real-np.vdot(dest,a @ dest).real
105                  +2*(dist*(nd+vd)+np.linalg.norm(source)*vd)+cap*(2*nd+vd)*vd+2e-8)
106          results.append(linear+res**2/gap)
107      return np.diag(results)
108
109
110  def all_b_vector_channels(act,basis,ground,total,layer_blocks,spins):
111      from strip_index import orbit_frame,expand_frame
112      from scipy.linalg import eigh
113      geo=orbit_frame(act.states,2,12,3,4)
114      ktotal=tuple(map(int,total))
115      fb=expand_frame(geo,ktotal,ground[:,None])[:,0]
116      digits=(act.states[:,None]//(2**np.arange(11,-1,-1)))%2
117      mag=.5-digits
118      output={}
119      for tag in layer_blocks:
120          if tag=='00' or not transferred_square(tag):continue
121          x,y=map(int,tag);kb=((ktotal[0]-x)%3,(ktotal[1]-y)%4);bk=f'{kb[0]}{kb[1]}'
122          h,he=layer_blocks[bk]
123          frame=expand_frame(geo,kb,np.eye(len(h)))
124          # The coefficient-phase convention in expand_frame is positive.
125          # F(-q) multiplies a translated coordinate by exp(-iq.r).
126          ph=np.exp(-2j*np.pi*np.array([x*(j%3)/3+y*(j//3)/4 for j in range(12)]))
127          z=fb*(mag @ ph)/np.sqrt(12)
128          zz=frame.conj().T @ z
129          if np.linalg.norm(frame @ zz-z)>2e-8:raise ValueError('B spin transfer lands in different momentum')
130          u,angle,_=spins[bk][1];zs=u.conj().T @ zz
131          hv=u.conj().T @ h @ u;ev,vec=eigh((hv+hv.conj().T)/2)
132          ortho=np.linalg.norm(vec.conj().T @ vec-np.eye(len(ev)),'fro')+1e-9
133          er=np.linalg.norm(hv @ vec-vec*ev,'fro')+4*max(abs(ev))*ortho+2*angle*np.linalg.norm(h,'fro')+he+1e-8
134          if er>9e-7:raise ValueError('unresolved complete B transfer spectrum')
135          output[tag]=(ev,np.abs(vec.conj().T @ zs)**2)
136      return output
137
138
139  def run(folder,previous,sc,spin,band,old,build,focused=None,total_momentum='00',all_b=False,additional=None):
140      if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
141      prev=json.loads(previous.read_bytes());spec=json.loads(sc.read_bytes());rc=json.loads((spin/'receipt.json').read_bytes())
142      bdata=json.loads(band.read_bytes());rem=json.loads((old/'interlayer-pairs/receipt.json').read_bytes())
143      if (json.loads((folder/'model.json').read_bytes())!=instance(3) or prev['model']!=sha(folder/'model.json')
144          or prev['spin_count']!=sha(spin/'receipt.json') or rc['base']!=sha(sc)
145          or bdata['count']!=sha(sc) or prev['conditions']!=sha(ROOT/'input/physical_conditions.json')
146          or rc['source']!=rem['reference']):raise ValueError('different reference states or physical instance')
147      alpha=F(3,176);_,ref,shift,_=layer_split(3,alpha,'3x3');d=F(rem['global_remainder'])
148      # Keep the two lowest singlets of A(00) times the lowest B singlet
149      # at the required total momentum.
150      # All other reference products stay in Q with their spin and momenta.
151      from itertools import combinations
152      from triplet_schur import b_singlet
153      bc=orbit(2);db=Counter(bare_layers()[1]);db.subtract(ref[1]);db=clean(db)
154      parts=spin_parts(bblocks(ref[1]),bblocks({p:F(2) for p in combinations(range(12),2)}))
155      ktotal=tuple(map(int,total_momentum))
156      b=b_singlet(folder,total_momentum,bc,ref[1],db,build,parts[total_momentum][0]);ba=float(b['angle'])
157      bp,dd,bw=integer_action(2,ref[1],bc,ktotal);bh=numeric(bp,dd,bw).toarray()
158      bq=np.load(folder/f'B-{total_momentum}.npy',allow_pickle=False);bu=(bq[:,0]+1j*bq[:,1])*np.sqrt(bw)
159      bu/=np.linalg.norm(bu)
160      bp,dd,_=integer_action(2,db,bc,ktotal);bd=numeric(bp,dd,bw).toarray()
161      detail=rc['states']['00'];fi=rc['block_lowers']
162      if focused:
163          deep=json.loads(focused.read_bytes())
164          if deep['source']!=rc['source'] or deep['model']!=rc['model'] or deep['alpha']!=rc['alpha']:
165              raise ValueError('different focused strip operator')
166          for tag,data in deep['block_lowers'].items():
167              for s,lower in data.items():
168                  fi[tag][s]=[str(max(F(a),F(b))) for a,b in zip(fi[tag][s],lower)]
169      if additional:
170          ext=json.loads(additional.read_bytes())
171          if ext['parent']!=sha(spin/'receipt.json') or ext['focused_count']!=sha(focused):
172              raise ValueError('selective Ritz floor has different inputs')
173          fi['00']['1']=[str(max(F(a),F(b))) for a,b in zip(fi['00']['1'],ext['levels'])]
174      s0=[(j,F(z[1]),F(z[2])) for j,z in enumerate(detail['intervals']) if z[0]==0]
175      if len(s0)<2:raise ValueError('two certified A(00) singlets required')
176      if sha(spin.parent/'phase'/'receipt.json')!=rc['spin_deficit']:raise ValueError('changed spin deficit')
177      if s0[1][2]>=F(fi['00']['0'][2]):raise ValueError('two singlets not isolated from higher singlets')
178      path=spin/'ritz-00.npz'
179      if sha(path)!=detail['state']:raise ValueError('wrong A frame')
180      aa=orbit(4);terms=Counter()
181      for ss in lower_supports(3,'3x3'):terms.update(remap(ref[0],ss))
182      pp,den,w=integer_action(4,clean(terms),aa,(0,0));h=numeric(pp,den,w);del pp
183      cj,dd,ww=integer_action(4,{p:F(2) for p in combinations(range(12),2)},aa,(0,0))
184      j2=numeric(cj,dd,ww);del cj
185      with np.load(path,allow_pickle=False) as dat: ev=dat['values'];xx=dat['frame']
186      xs=[];angles=[];levels=[]
187      for ii,(idx,lower,upper) in enumerate(s0[:2]):
188          x=xx[:,idx]/np.linalg.norm(xx[:,idx]);e=ev[idx]
189          leakage=(np.linalg.norm(j2 @ x+45*x)+3e-8)/2
190          gap=min([abs(e-float(s0[1-ii][1])),abs(e-float(s0[1-ii][2])),float(F(fi['00']['0'][2]))-e])
191          if gap<=0:raise ValueError('A singlet line unresolved')
192          ang=2*leakage+2*(np.linalg.norm(h @ x-e*x)+3e-8)/gap
193          xs.append(x);angles.append(ang);levels.append(max(F(fi['00']['0'][ii]),lower))
194      del j2
195      da=Counter(bare_layers()[0]);da.subtract(terms);da=clean(da)
196      xframe=np.column_stack(xs)
197      a1,a2,ac,dx=layer_compressions(4,'00',aa,da,xframe)
198      ma,errors=scalar_resolvent_moments(h,xframe,dx,np.linalg.norm(angles))
199      trial=scalar_krylov.prepare(h,xframe,dx,np.linalg.norm(angles))
200      del h,dx
201      # On products of exact singlets V has zero compression. V maps both
202      # species to spin one. Scalar self-energy deviations are orthogonal to
203      # that output. Only scalar correlations of A and B enter P V^2 P.
204      c=transfer();cb=b['correlations'];gram=np.zeros_like(a1)
205      for i in range(12):
206          for k in range(12):
207              coef=sum(c[i][j]*c[k][l]*cb[relative(j,l)] for j in range(12) for l in range(12))/3
208              gram+=float(coef)*ac[relative(i,k)]
209      n=len(xs);identity=np.eye(n,dtype=complex);t=a1+(float(b['delta']-shift-d))*identity
210      # Nonconstant part of Delta_A outside P. The trial frame is effectively
211      # orthonormal, but use the entire Delta_A^2 gram and subtract T_A^2.
212      scalar_a=a2-a1 @ a1
213      # Bound operator assembly and moving each column of our frame to the
214      # normalized reference eigenvector (phase chosen by its overlap).
215      ra=float(12*alpha*42);rb=float(12*6/(1024*alpha));eps=math.sqrt(sum(a*a for a in angles))+ba
216      # Delta_A differs from its positive self-energy by a constant. Taking
217      # ra as a norm bound includes this shift; the same applies to B.
218      terr=2*(ra+rb)*eps+5e-7
219      werr=(8*ra*ra+8*rb*rb+2*225)*eps+2e-5
220      q=scalar_a+float(b['variance'])*identity+gram+werr*identity
221      # The A-scalar output retains zero lattice momentum and spin, orthogonal
222      # to both selected A states. The B-scalar output excites B only. The
223      # remaining V output has spin one in each layer and opposite momenta.
224      sf=rc['block_lowers'];scalar_floor=float(F(sf['00']['0'][2])+b['lower']+shift+d)
225      b_floor=float(levels[0]+b['second']+shift+d)
226      # Put B's vector transfer through its full spin-one resolvent at each
227      # momentum. The A spectrum enters only through its certified spin-one
228      # floor. For two singlets <F_A,z^dag F_A,z> is one third of the spin
229      # structure factor; the three diagonal Cartesian contributions coincide.
230      # F_z^{ortho}(q)=sum_j exp(iq.j) s_j^z/sqrt(12). For B the exact
231      # magnetic weight is represented explicitly in 924 coordinates.
232      cbact,_=component(3,'B',ref[1])
233      full_b=all_b_vector_channels(cbact,basis=bc,ground=bu,total=total_momentum,
234                                   layer_blocks=bblocks(ref[1]),spins=parts)
235      channels=[]
236      b_resolved=[];vc=[]
237      for tag in sf:
238          if tag=='00' or not transferred_square(tag):continue
239          kx,ky=map(int,tag);bk=f'{(ktotal[0]-kx)%3}{(ktotal[1]-ky)%4}'
240          phase=np.exp(2j*np.pi*np.array([kx*(i%3)/3+ky*(i//3)/4 for i in range(12)]))
241          av=sum(f*v for f,v in zip(phase,ac));bv=sum(f*float(v) for f,v in zip(phase,cb))
242          norm=transferred_square(tag)*bv.conjugate()*av/3
243          channels.append((float(F(sf[tag]['1'][0])+parts[bk][1][2]+shift+d),(norm+norm.conj().T)/2))
244          energyB,weightsB=full_b[tag]
245          if abs(weightsB.sum()-bv.real/3)>3e-6:
246              raise ValueError('B vector norm differs from the independent scalar correlation')
247          eA=float(F(sf[tag]['1'][0])+shift+d)
248          b_resolved.append((eA,energyB,weightsB,(av+av.conj().T)*transferred_square(tag)/2))
249          global_a=min(F(v[0]) for v in sf[tag].values())
250          sec=TransferBlock(tag,aa,clean(terms),xframe,energyB,weightsB,float(global_a)-1e-8)
251          # In a singlet, the Sz transfer Gram equals one third of the
252          # scalar structure factor. The known non-singlet trial displacement
253          # and its operator bound also cover transition matrix elements.
254          if np.linalg.norm(3*sec.initial-av,'fro')>2e-5:
255              raise ValueError('A vector-transfer amplitudes disagree with the scalar contraction')
256          vc.append((tag,transferred_square(tag),sec))
257      if np.linalg.norm(sum(m for _,m in channels)-gram,'fro')>1e-5:
258          raise ValueError('unmatched transfer-channel Gram')
259      # Replacing both factors of the product frame costs eps in operator norm.
260      # For V channels the positive sum of unweighted norm errors is bounded
261      # by (1+1/eta)(15 eps)^2 I. A 1e-7 term covers Gram assembly and Fourier phases.
262      eta=.002
263      weighted_cap=8*ra**2*eps+2e-5
264      complement=[]
265      for ka,sub in fi.items():
266          kx,ky=map(int,ka);kb=f'{(ktotal[0]-kx)%3}{(ktotal[1]-ky)%4}'
267          for sb,(_,_,eb) in parts[kb].items():
268              if ka=='00' and sb==0:
269                  complement.extend((F(sub['0'][2])+b['lower'],levels[0]+b['second']))
270              else:complement.append(F(sub[str(sb)][0])+eb)
271      ef=min(complement)+shift+d;e=np.diag([float(z+b['lower']+shift+d) for z in levels])
272      if all_b:
273          from b_singlet_space import calculate
274          dest=folder/'full-B'
275          binding=dict(prior=sha(previous),spin=sha(spin/'receipt.json'),focused=sha(focused) if focused else None,
276                       band=sha(band),remainder=sha(old/'interlayer-pairs/receipt.json'),
277                       selective=sha(additional) if additional else None)
278          return calculate(dest,prev,sf,trial,vc,a1,angles,levels,bh,bd,parts[total_momentum][0][0],
279                           parts,bblocks(ref[1]),cbact,shift,d,instance(3),build,binding,ktotal)
280      lo=float(levels[0]+b['lower']+shift+d)-1e-6;hi=float(ef)
281      for _ in range(44):
282          z=(lo+hi)/2;g=float(ef)-z-1e-10
283          if g<=0:hi=z;continue
284          gw=min(f-z-1e-9 for f,_ in channels)
285          bgap=b_floor-z-1e-9;agap=scalar_floor-z-1e-9
286          variants=[q/g]
287          if min(gw,bgap,agap)>0:
288              weight=(1+eta)*sum(m/(f-z-1e-9) for f,m in channels)
289              weight+=((1+1/eta)*(15*eps)**2+1e-7)*identity/gw
290              wa=scalar_upper(z,float(b['lower']+shift+d),scalar_floor,ma,errors)
291              wb=(float(b['variance'])+8*rb**2*ba+2e-7)*identity/bgap
292              variants.append(weight+wb+(scalar_a+weighted_cap*identity)/agap)
293              variants.append(weight+wb+wa)
294              # Work in the certified B singlet frame. Its polar displacement
295              # is included in the error of the singlet ground line.
296              bf=parts[total_momentum][0][0];bb=bf.conj().T @ bu;bb/=np.linalg.norm(bb)
297              be=ba+2*parts[total_momentum][0][1]+1e-8
298              wb2=b_scalar_weight(z,levels,shift+d,bb,bf.conj().T @ bh @ bf,bf.conj().T @ bd @ bf,be,b['second'],rb)
299              variants.append(weight+wa+wb2)
300              variants.append(weight+scalar_krylov.upper(z,float(b['lower']+shift+d),scalar_floor,trial)+wb2)
301              bw=sum((wB/(eA+eB-z-1e-6)).sum()*matrix for eA,eB,wB,matrix in b_resolved)
302              # The spectral representation of the complete B transfer uses
303              # a polar frame, the exact normalized-singlet ket and the same
304              # vector error inequality as the unweighted channels.
305              bw=(1+eta)*bw+((1+1/eta)*(15*eps)**2+2e-6)*identity/gw
306              variants.append(bw+scalar_krylov.upper(z,float(b['lower']+shift+d),scalar_floor,trial)+wb2)
307              # Rotational invariance of each exact A singlet multiplies the
308              # one Cartesian A transfer by three. Exact B isotropy supplies
309              # its independently verified distribution over the B spectrum.
310              direct=3*sum(mult*sec.evaluate(z,float(shift+d)) for _,mult,sec in vc)
311              floor_all=min(sec.floor+min(sec.bvals)+float(shift+d)-z-1e-6 for _,_,sec in vc)
312              if floor_all>0:
313                  direct=(1+eta)*direct+((1+1/eta)*(45*eps)**2+3e-6)*identity/min(floor_all,gw)
314                  variants.append(direct+scalar_krylov.upper(z,float(b['lower']+shift+d),scalar_floor,trial)+wb2)
315          passed=False
316          for var in variants:
317              bb=t+var
318              try:x=np.linalg.solve(bb,t)
319              except np.linalg.LinAlgError:x=np.zeros_like(t)
320              a=e-z*identity+t @ x+x.conj().T @ t-x.conj().T @ bb @ x
321              vals,er=audit_dense((a+a.conj().T)/2);nx=np.linalg.norm(x,'fro')
322              margin=er+terr*(2*nx+nx**2)+2e-7*(1+nx**2/g)+1e-9
323              passed|=vals[0]>=margin
324          if passed:lo=z
325          else:hi=z
326      val=downward(lo,9);cl=dict(prev['sectors']);key=total_momentum+':0';cl[key]=str(max(F(cl[key]),val))
327      rec=dict(model=prev['model'],conditions=prev['conditions'],units='total/J_ref',shape=[3,4],scope='global-ground-energy',
328               lower=str(min(map(F,cl.values()))),sectors=cl,prior=sha(previous),spin_count=sha(spin/'receipt.json'),
329               trial_complement=str(ef),A_ket_errors=angles,B_ket_error=ba,sector=key,sector_lower=str(val))
330      if focused:rec['focused_count']=sha(focused)
331      print('two A singlets in coupled physical sector',float(val),'complement',float(ef),'global',float(F(rec['lower'])),flush=True)
332      if build:save(folder/'construction.json',rec)
333      else:
334          if rec!=json.loads((folder/'construction.json').read_bytes()):raise ValueError('two-singlet compression changed')
335          save(folder/'receipt.json',rec)
336
337
338  if __name__=='__main__':
339      p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
340      for f in ('folder','previous','count','spin','band','old'):p.add_argument(f,type=Path)
341      p.add_argument('--focused',type=Path);p.add_argument('--momentum',choices=('00','02'),default='00')
342      p.add_argument('--all-b-singlets',action='store_true');p.add_argument('--selective',type=Path)
343      a=p.parse_args();run(a.folder,a.previous,a.count,a.spin,a.band,a.old,a.mode=='build',a.focused,a.momentum,a.all_b_singlets,a.selective)
```

## CONTEXT: b_singlet_space.py
`../b_singlet_space.py`  sha256 677330d5697bb879

```
 1  """Physical singlet comparison with both low reference singlets of A and the full B(00) singlet space."""
 2  from fractions import Fraction as F
 3  import json
 4  import numpy as np
 5  from bilayer import ROOT
 6  from certificate import save,sha
 7  from four_row_bound import downward
 8  from strip_index import orbit_frame,expand_frame
 9  from strip_schur_count import audit_dense
10
11
12  def b_transition(act,parts,ham,tag,initial,total):
13      geo=orbit_frame(act.states,2,12,3,4);x,y=map(int,tag)
14      dst=((total[0]-x)%3,(total[1]-y)%4);kid=f'{dst[0]}{dst[1]}'
15      frames=expand_frame(geo,total,initial);q=parts[kid][1][0]
16      h=ham[kid][0];v,u=np.linalg.eigh(q.conj().T @ h @ q);f=expand_frame(geo,dst,q @ u)
17      digits=(act.states[:,None]//(2**np.arange(11,-1,-1)))%2
18      ph=np.exp(-2j*np.pi*np.array([x*(i%3)/3+y*(i//3)/4 for i in range(12)]))
19      z=frames*(((.5-digits) @ ph)/np.sqrt(12))[:,None]
20      return v,f.conj().T @ z
21
22
23  def calculate(folder,base,rc,trial,vc,matA,angles,ea,bh,bd,bf,parts,ham,act,shift,d,model,build,bindings,total):
24      import scalar_krylov
25      if build:folder.mkdir(exist_ok=False);save(folder/'model.json',model)
26      if base['model']!=sha(folder/'model.json') or base['conditions']!=sha(ROOT/'input/physical_conditions.json'):
27          raise ValueError('different product-space model')
28      n=bf.shape[1];I=np.eye(n);eye=np.eye(2*n);bvals,bu=np.linalg.eigh(bf.conj().T @ bh @ bf)
29      tx=bf @ bu;bb=tx.conj().T @ bd @ tx
30      # Every B(00) singlet is retained. Its scalar self-energy stays in P.
31      t=np.kron(matA,I)+np.kron(np.eye(2),bb)-float(shift+d)*eye
32      p0=np.diag(np.repeat(np.array(list(map(float,ea))),n)+np.tile(bvals,2)+float(shift+d)-1e-6)
33      hq=[]
34      for ka,byspin in rc.items():
35          kx,ky=map(int,ka);kb=f'{(total[0]-kx)%3}{(total[1]-ky)%4}'
36          for s,(_,_,eb) in parts[kb].items():
37              af=F(byspin[str(s)][2 if (ka=='00' and s==0) else 0])
38              hq.append(af+eb+shift+d)
39      ef=float(min(hq));scalar_floor=F(rc['00']['0'][2])
40      ch=[]
41      for tag,mult,sec in vc:
42          ener,bmat=b_transition(act,parts,ham,tag,tx,total)
43          if max(abs(ener-sec.bvals))>1e-7:raise ValueError('different B vector output ordering')
44          ch.append((tag,mult,sec,bmat))
45      tag_total=''.join(map(str,total));eta=.0004;eps=np.linalg.norm(angles)+2*parts[tag_total][0][1]+3e-8
46      terr=2*(9+5)*eps+3e-6
47      lo=min(base['sectors'].values(),key=lambda u:F(u));lo=float(F(lo))-1e-5;hi=ef
48      for _ in range(40):
49          z=(lo+hi)/2
50          if z>=ef-1e-7:hi=z;continue
51          weight=np.zeros_like(t,dtype=complex)
52          for j,eb in enumerate(bvals):
53              off=float(shift+d)+eb-1e-6;floor=float(scalar_floor)+off
54              ids=[j,j+n]
55              weight[np.ix_(ids,ids)]+=scalar_krylov.upper(z,off,floor,trial)
56          gap=ef-z-1e-7
57          for tag,mult,sec,bmat in ch:
58              # Evaluate the two-column A resolvent once for each outgoing B
59              # eigenline. The positive outer product acts in the retained B
60              # space. Keeping the full B bra and ket retains coherent mixing.
61              g=sec.unweighted(z,float(shift+d))
62              for gram,row in zip(g,bmat):
63                  weight+=(1+eta)*3*mult*np.kron(gram,np.outer(row.conj(),row))
64          weight+=((1+1/eta)*(45*eps)**2+2e-5)*eye/gap
65          pred=t+weight
66          x=np.linalg.solve(pred,t)
67          val=p0-z*eye+t @ x+x.conj().T @ t-x.conj().T @ pred @ x
68          ev,er=audit_dense((val+val.conj().T)/2)
69          # The input error multiplies the operator norm of X. A complete
70          # audited Gram spectrum gives a small certified norm even when
71          # the number of retained columns is large.
72          xx=x.conj().T @ x;vv,xe=audit_dense((xx+xx.conj().T)/2)
73          nx=np.sqrt(max(0.,vv[-1]+xe+1e-9))
74          slack=terr*(2*nx+nx**2)+3e-6*(1+nx**2/gap)+er
75          if ev[0]>=slack:lo=z
76          else:hi=z
77      lower=downward(lo,9);sectors=dict(base['sectors']);key=tag_total+':0';sectors[key]=str(max(F(sectors[key]),lower))
78      rec=dict(model=base['model'],conditions=base['conditions'],scope='global-ground-energy',units='total/J_ref',shape=[3,4],
79               lower=str(min(map(F,sectors.values()))),sectors=sectors,singlet=str(lower),B_dimension=n,complement=ef,
80               bindings=bindings,spin_count=bindings['spin'],sector=key)
81      if build:save(folder/'construction.json',rec)
82      else:
83          if rec!=json.loads((folder/'construction.json').read_bytes()):raise ValueError('full B-singlet shorting changed')
84          save(folder/'receipt.json',rec)
85      print('full B singlets with two low A singlets',n,'physical singlet',float(lower),'global',float(F(rec['lower'])),flush=True)
```

## CONTEXT: vector_inverse.py
`../vector_inverse.py`  sha256 e11fcc0d359653e8

```
 1  """Full corrected A-layer spin-vector transfer blocks and residual-controlled inverses."""
 2  import numpy as np
 3  from full_layer_trial import integer_action,numeric
 4
 5
 6  class TransferBlock:
 7      def __init__(self,q,basis,terms,frame,energies,weights,threshold):
 8          k=tuple(map(int,q));p,den,w=integer_action(4,terms,basis,k)
 9          h=numeric(p,den,w);del p
10          reps,digits,powers,pos,arg,stabilizer,size=basis
11          phase=np.array([(4*k[0]*i+3*k[1]*j)%12 for i in range(3) for j in range(4)])
12          keep=~np.any(stabilizer&(phase[:,None]!=0),axis=0)
13          if keep.sum()!=len(w):raise ValueError('invalid vector-transfer orbit')
14          site=np.exp(2j*np.pi*np.array([k[0]*(j%3)/3+k[1]*(j//3)/4 for j in range(12)]))
15          diag=((1.5-digits) @ site)/np.sqrt(12)
16          source=frame[keep]*diag[keep,None]
17          self.initial=source.conj().T @ source
18          ublocks=[np.linalg.qr(source)[0]];hblocks=[]
19          for _ in range(10):
20              b=ublocks[-1];hb=h @ b;hblocks.append(hb)
21              for prior in ublocks[:-1]:hb=hb-prior @ (prior.conj().T @ hb)
22              hb=hb-b @ (b.conj().T @ hb)
23              for prior in ublocks:hb=hb-prior @ (prior.conj().T @ hb)
24              v,s,_=np.linalg.svd(hb,full_matrices=False)
25              if min(s)<1e-10:break
26              ublocks.append(v)
27          U=np.column_stack(ublocks[:len(hblocks)]);HU=np.column_stack(hblocks)
28          data=np.column_stack((source,U,HU))
29          self.gram=data.conj().T @ data
30          g=8*len(w)*2**-53/(1-8*len(w)*2**-53)
31          self.err=g*np.linalg.norm(data,'fro')**2+1e-8
32          self.m=U.shape[1];self.n=source.shape[1]
33          self.bvals=energies;self.bweights=weights;self.floor=threshold
34          self.orth=np.linalg.norm(U.conj().T @ U-np.eye(self.m),'fro')+g*self.m
35          if self.orth>1e-5:raise ValueError('nonorthogonal vector transfer space')
36
37      def evaluate(self,z,offset):
38          return sum(w*g for w,g in zip(self.bweights,self.unweighted(z,offset)))
39
40      def unweighted(self,z,offset):
41          p=self.n;m=self.m;G=self.gram;source=slice(0,p);basis=slice(p,p+m);hh=slice(p+m,p+2*m)
42          out=[]
43          for eb,wt in zip(self.bvals,self.bweights):
44              c=eb+offset-z-1e-6;gap=self.floor+c
45              if gap<=0:raise ValueError('nonpositive vector inverse')
46              a=G[basis,hh]+c*G[basis,basis];a=(a+a.conj().T)/2
47              y=np.linalg.solve(a,G[basis,source]);ny=np.linalg.norm(y,'fro')
48              v=np.vstack((np.eye(p),-c*y,-y));res=v.conj().T @ G @ v
49              res=(res+res.conj().T)/2
50              mod=G[source,basis] @ y
51              f=mod+mod.conj().T-y.conj().T @ a @ y
52              # The input can have small spin leakage. Use the A-layer
53              # minimum over every spin in this momentum for the residual.
54              re=self.err*np.linalg.norm(v,'fro')**2+1e-8*(1+ny)**2
55              err=self.err*(2*ny+(1+abs(c))*ny**2)+re/gap+2e-7*(1+ny)**2
56              out.append((f+f.conj().T)/2+res/gap+err*np.eye(p))
57          return out
```

## CONTEXT: singlet_extension.py
`../singlet_extension.py`  sha256 3c9f19e8b5b7edf9

```
  1  """Add the A(02) singlet times B(00) to two A(00) singlets times the full B(02) singlet sector."""
  2  import argparse
  3  from collections import Counter
  4  from fractions import Fraction as F
  5  from itertools import combinations
  6  import json
  7  from pathlib import Path
  8  import numpy as np
  9  from bilayer import ROOT,clean
 10  from certificate import sha,save
 11  from full_layer_trial import orbit,integer_action,bare_layers,numeric
 12  from rectangular_tori import instance,layer_split,lower_supports,remap
 13  from sector_schur import bblocks,spin_parts
 14  from resolvent_singlet import modes
 15  from triplet_schur import b_singlet
 16  from low_product_lift import sqrt_upper,variance_from_action
 17  from whole_layer_upper import transfer,spin_correlators
 18  from four_row_bound import downward
 19  from physical_reference_space import layer_compressions,transferred_square
 20
 21
 22  def run(folder,prior,spin,count,deep,band,rem,build):
 23      if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
 24      old=json.loads(prior.read_bytes());rc=json.loads(spin.read_bytes());cs=json.loads((count/'receipt.json').read_bytes())
 25      ds=json.loads(deep.read_bytes());rr=json.loads(rem.read_bytes());mom=json.loads(band.read_bytes())
 26      if (json.loads((folder/'model.json').read_bytes())!=instance(3) or rc['model']!=sha(folder/'model.json')
 27          or old['model']!=rc['model'] or rc['source']!=rr['reference'] or cs['model']!=rc['model']
 28          or old['conditions']!=sha(ROOT/'input/physical_conditions.json') or mom['count']!=sha(count/'receipt.json')):
 29          raise ValueError('different joint physical operator')
 30      alpha=F(3,176);_,h,shift,_=layer_split(3,alpha,'3x3');d=F(rr['global_remainder']);off=shift+d
 31      f=rc['block_lowers'];ra=12*alpha*42;rb=12*6/(1024*alpha)
 32      for key,by in ds['block_lowers'].items():
 33          for s,v in by.items():f[key][s]=[str(max(F(a),F(b))) for a,b in zip(f[key][s],v)]
 34      term=Counter()
 35      for ss in lower_supports(3,'3x3'):term.update(remap(h[0],ss))
 36      da=Counter(bare_layers()[0]);da.subtract(term);db=Counter(bare_layers()[1]);db.subtract(h[1])
 37      aa=orbit(4);bb=orbit(2);db=clean(db);da=clean(da)
 38      from strip_index import orthogonal
 39      hh,q,w=integer_action(4,clean(term),aa,(0,0));ham,he=orthogonal(hh,q,w);del hh
 40      cas,q,_=integer_action(4,{s:F(2) for s in combinations(range(12),2)},aa,(0,0));j2,je=orthogonal(cas,q,w);del cas
 41      xf=spin.parent/'ritz-00.npz'
 42      if sha(xf)!=rc['states']['00']['state']:raise ValueError('incorrect A(00) lines')
 43      with np.load(xf,allow_pickle=False) as z: e=z['values'][:2];x=z['frame'][:,:2]
 44      x=x/np.linalg.norm(x,axis=0);angles=[]
 45      for ii in range(2):
 46          gap=min(abs(e[ii]-e[1-ii])-1e-6,float(F(f['00']['0'][2]))-e[ii])
 47          angles.append(2*(np.linalg.norm(j2 @ x[:,ii]+45*x[:,ii])+je+2e-8)/2+
 48                        2*(np.linalg.norm(ham @ x[:,ii]-e[ii]*x[:,ii])+he+2e-8)/gap)
 49      del ham,j2
 50      a1,a2,ac,dx=layer_compressions(4,'00',aa,da,x)
 51      Ablur=np.linalg.norm(angles);aq=cs['trials']['02'];ket=count/'A-02.npy'
 52      if sha(ket)!=aq['state']:raise ValueError('different A(02) state')
 53      q=np.load(ket,allow_pickle=False)[:,1,:];hp,den,w=integer_action(4,da,aa,(0,2))
 54      delta_a,var_a,n=variance_from_action(hp,den,w,q);ca=spin_correlators(4,aa,q,n,(0,2))
 55      angle2=2*sqrt_upper(12*sum(ca)/2)+2*sqrt_upper(F(aq['variance'][1]))/(F(f['02']['0'][1])-F(aq['energy'][1]))
 56      bp=spin_parts(bblocks(h[1]),bblocks({s:F(2) for s in combinations(range(12),2)}))
 57      b=b_singlet(folder,'00',bb,h[1],db,build,bp['00'][0])
 58      p,de,jw=integer_action(2,h[1],bb,(0,2));hb=numeric(p,de,jw).toarray()
 59      p,de,_=integer_action(2,db,bb,(0,2));bd=numeric(p,de,jw).toarray()
 60      bf=bp['02'][0][0];be,bu=np.linalg.eigh(bf.conj().T @ hb @ bf);bf=bf @ bu;m=len(be)
 61      destdim=2*m;I=np.eye(m);ident=np.eye(destdim);t=np.kron(a1,I)+np.kron(np.eye(2),bf.conj().T @ bd @ bf)-float(off)*ident
 62      E=np.repeat(np.array([float(F(v)) for v in f['00']['0'][:2]]),m)+np.tile(be,2)+float(off)-1e-6
 63      cf=np.zeros((destdim,destdim),complex);from b_singlet_space import b_transition
 64      from rectangular_tori import component
 65      act,_=component(3,'B',h[1]);bham=bblocks(h[1]);total=(0,2)
 66      channel=[]
 67      for tag in f:
 68          mult=transferred_square(tag)
 69          if tag=='00' or not mult:continue
 70          qx,qy=map(int,tag);ph=np.exp(2j*np.pi*np.array([qx*(i%3)/3+qy*(i//3)/4 for i in range(12)]))
 71          av=sum(phase*mt for phase,mt in zip(ph,ac));av=(av+av.conj().T)/2
 72          eb,bt=b_transition(act,bp,bham,tag,bf,total)
 73          af=float(F(f[tag]['1'][0])+off)
 74          channel.append((mult,av,af,eb,bt))
 75      ca=modes(ca);cb=modes(b['correlations']);kernel=modes(transfer()[0]);singlet=[]
 76      import math
 77      for tag,(u,v) in kernel.items():
 78          if tag=='00' or not u:continue
 79          kx,ky=map(int,tag);ak=f'{kx}{(2+ky)%4}';bk=f'{(-kx)%3}{(-ky)%4}'
 80          g=F(f[ak]['1'][0])+bp[bk][1][2]+off
 81          a,b1=ca[tag];c,d1=cb[tag];rad=a*d1+b1*c;rt=F(math.isqrt(3*(1<<128))+int(rad>0),1<<64)
 82          singlet.append((float(g),float(u*u*(a*c+3*b1*d1+rad*rt)/3)))
 83      k2=delta_a+b['delta']-shift-d-2*(ra*angle2+rb*b['angle'])
 84      e2=F(f['02']['0'][0])+b['lower']+off
 85      comp=[]
 86      for ka,sub in f.items():
 87          kx,ky=map(int,ka);kb=f'{(-kx)%3}{(2-ky)%4}'
 88          for s,(_,_,bl) in bp[kb].items():
 89              if ka=='00' and s==0:comp.append(F(sub['0'][2])+bl)
 90              elif ka=='02' and s==0:comp.extend((F(sub['0'][1])+bl,F(sub['0'][0])+b['second']))
 91              else:comp.append(F(sub[str(s)][0])+bl)
 92      ef=float(min(comp)+off);lo=float(F(old['sectors']['02:0']))-1e-7;hi=ef
 93      eps=Ablur+2*bp['02'][0][1]+3e-8;et=2*(9+5)*eps+3e-6
 94      for _ in range(40):
 95          z=(lo+hi)/2;g=ef-z-2e-8
 96          if g<=0:hi=z;continue
 97          va=np.zeros_like(cf);scalarA=a2-a1 @ a1
 98          for j,eb in enumerate(be):
 99              vec=[j,j+m];va[np.ix_(vec,vec)]+=(scalarA+(8*9**2*eps+1e-5)*np.eye(2))/(float(F(f['00']['0'][2])+off)+eb-z-1e-6)
100          vw=np.zeros_like(cf)
101          for mult,av,af,eb,bt in channel:
102              for j,ee in enumerate(eb):vw+=mult*np.kron(av,np.outer(bt[j].conj(),bt[j]))/(af+ee-z-1e-6)
103          vw=1.001*vw+(1001*(45*eps)**2+1e-5)*ident/g
104          # Cauchy--Schwarz for the shared vector output of the two momentum
105          # groups. A single positive scalar balances the two diagonal costs.
106          w2=(np.sqrt(sum(w/(fl-z) for fl,w in singlet))+15*float(angle2+b['angle'])/np.sqrt(g))**2
107          scalar2=float((sqrt_upper(var_a)+ra*angle2)**2)/(float(F(f['02']['0'][1])+b['lower']+off)-z)
108          scalar2+=float((sqrt_upper(b['variance'])+rb*b['angle'])**2)/(float(F(f['02']['0'][0])+b['second']+off)-z)
109          ok=False
110          for tau in (.02,.04,.08,.16,.32,.64,1.,2.,4.):
111              mat=t+va+(1+tau)*vw
112              xx=np.linalg.solve(mat,t);nx=np.linalg.norm(xx,'fro')
113              hred=np.diag(E-z)+t @ xx+xx.conj().T @ t-xx.conj().T @ mat @ xx
114              smin=np.linalg.eigvalsh((hred+hred.conj().T)/2)[0]
115              one=float(e2)-z+float(k2)**2/(float(k2)+scalar2+(1+1/tau)*w2)
116              if min(one-2e-7,smin-et*(2*nx+nx**2)-4e-6*(1+nx**2/g))>=0:ok=True;break
117          if ok:lo=z
118          else:hi=z
119      ll=downward(lo,9);floors=dict(old['sectors']);floors['02:0']=str(max(ll,F(floors['02:0'])))
120      rec=dict(model=rc['model'],conditions=rc['conditions'],shape=[3,4],scope='global-ground-energy',units='total/J_ref',
121               prior=sha(prior),spin_count=sha(spin),sectors=floors,lower=str(min(map(F,floors.values()))),
122               sector_lower=str(ll),columns=destdim+1,complement=ef)
123      if build:save(folder/'construction.json',rec)
124      else:
125          if rec!=json.loads((folder/'construction.json').read_bytes()):raise ValueError('singlet extension replay failed')
126          save(folder/'receipt.json',rec)
127      print('joint opposite A singlet and full B singlets',float(ll),'complement',ef,'global',float(F(rec['lower'])),flush=True)
128
129
130  if __name__=='__main__':
131      p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
132      for f in ('folder','prior','spin','count','deep','band','rem'):p.add_argument(f,type=Path)
133      a=p.parse_args();run(a.folder,a.prior,a.spin,a.count,a.deep,a.band,a.rem,a.mode=='build')
```

## CONTEXT: spin_deficit.py
`../spin_deficit.py`  sha256 e986be52b0e9ae2b

```
  1  """Certified spin-resolved spectrum of the full corrected A layer from three-row deficits."""
  2  import argparse
  3  from fractions import Fraction as F
  4  import json
  5  import math
  6  from pathlib import Path
  7  import numpy as np
  8  from scipy.linalg import eigh
  9  from scipy.sparse import coo_matrix
 10  from bilayer import ROOT,matrix
 11  from certificate import save,sha
 12  from character_deficit import overlap
 13  from four_row_bound import component_rows,all_weights,audit_weight_vectors,downward
 14  from rectangular_tori import instance,layer_split
 15  from strip_index import local_spectrum,ladder
 16  from strip_schur_count import audit_dense
 17
 18
 19  def row_plus():
 20      q=np.arange(64);dest=np.zeros((64,64))
 21      for stride in (1,4,16):
 22          bit=(q//stride)%4;use=bit>0
 23          dest[q[use]-stride,q[use]]=np.sqrt(bit[use]*(4-bit[use]))
 24      return dest
 25
 26
 27  def ladder_phase_error(cols):
 28      # Angles to individual local lines do not by themselves fix relative
 29      # phases along a multiplet. Check the normalized ladder step on each
 30      # branch starting at M=1/2. Projection onto the exact eigenline commutes
 31      # with the ladder, whose reduced matrix element is real and positive.
 32      data={(k,i,m):(states,v) for k,i,e,m,states,v,delta in cols}
 33      longest=max(abs(m-1)//2 for k,i,m in data)
 34      largest=0.
 35      for m in sorted({a[2] for a in data}):
 36          signs=(1,-1) if m==1 else ((1,) if m>1 else (-1,))
 37          for sign in signs:
 38              ids=[(k,i) for k,i,j in data if j==m and (k,i,m+2*sign) in data]
 39              for start in range(0,len(ids),24):
 40                  group=ids[start:start+24];k,i=group[0]
 41                  states=data[k,i,m][0]
 42                  vv=np.column_stack([data[k,i,m][1] for k,i in group])
 43                  dst,raised=ladder(4,9,states,vv,sign>0)
 44                  expected=np.column_stack([data[k,i,m+2*sign][1] for k,i in group])
 45                  norms=np.linalg.norm(raised,axis=0)
 46                  if np.min(norms)<.5 or not np.array_equal(dst,data[k,i,m+2*sign][0]):
 47                      raise ValueError('incorrect normalized multiplet step')
 48                  err=np.max(np.linalg.norm(raised/norms-expected,axis=0))+2e-10
 49                  largest=max(largest,err)
 50      # All individual projections have modulus above .99 (weight audit).
 51      # Normalizing their scalar coefficients costs less than 3 per step.
 52      return 3*longest*largest
 53
 54
 55  def coupled_frame(entries,off,cols):
 56      # Each exact strip irrep has the ladder phases inherited from its single
 57      # M=1/2 seed. Leaving its free row in the product basis fixes all phases.
 58      spins={}
 59      for k,i,e,m,*_ in cols:spins[k,i]=max(spins.get((k,i),0),abs(m))
 60      groups={}
 61      for j,((k,i,m),e,u,d) in enumerate(entries):groups.setdefault((k,i),[]).append(j)
 62      row=row_plus();rows={};start={};error=0.
 63      for tag,ix in groups.items():
 64          s2=spins[tag];s=s2/2
 65          ids=np.concatenate([np.arange(off[j],off[j+1]) for j in ix])
 66          plus=np.zeros(((s2+1)*64,len(ids)),complex)
 67          cc=0
 68          for j in ix:
 69              m=entries[j][0][2];u=entries[j][2];dim=u.shape[1];n=(m+s2)//2
 70              pos=slice(cc,cc+dim)
 71              plus[n*64:(n+1)*64,pos]=row @ u
 72              if m<s2:
 73                  plus[(n+1)*64:(n+2)*64,pos]=math.sqrt(s*(s+1)-m/2*(m/2+1))*u
 74              cc+=dim
 75          cas=plus.conj().T @ plus;ev,x=eigh(cas)
 76          label=np.rint((np.sqrt(np.maximum(0,4*ev+1))-1)/2).astype(int)
 77          if np.max(abs(ev-label*(label+1)))>1e-8:raise ValueError('incomplete Casimir representation')
 78          for t in np.unique(label):
 79              u=x[:,label==t];n,m=u.shape;t=int(t);j=t*(t+1)
 80              den=min(abs(j-f*(f+1)) for f in range(19) if f!=t)
 81              # Building J_+ uses at most three row additions and each column
 82              # has at most three row Fourier coefficients per orbit. Bound its
 83              # Casimir product error in Frobenius norm with the standard dot bound.
 84              cap=(8*plus.shape[0]+32)*2**-53*np.linalg.norm(plus,'fro')**2+2e-10
 85              leakage=(np.linalg.norm(cas @ u-j*u,'fro')+cap*np.sqrt(m)+2e-10)/den
 86              orth=np.linalg.norm(u.conj().T @ u-np.eye(m),'fro')+1e-11
 87              error=max(error,leakage+2*(orth+leakage**2))
 88              cc=start.get(t,0);start[t]=cc+m
 89              rr,ss=np.indices(u.shape)
 90              rows.setdefault(t,[]).append((ids[rr.ravel()],cc+ss.ravel(),u.ravel()))
 91      frame={t:coo_matrix((np.concatenate([a[2] for a in rr]),
 92                           (np.concatenate([a[0] for a in rr]),np.concatenate([a[1] for a in rr]))),
 93                           shape=(int(off[-1]),start[t])).tocsr() for t,rr in rows.items()}
 94      if sum(q.shape[1] for q in frame.values())!=off[-1] or error>1e-5:
 95          raise ValueError('incomplete spin/momentum deficit basis')
 96      return frame,error
 97
 98
 99  def run(folder,source,base,build,threshold=None,only_k=None):
100      if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
101      existing=json.loads(base.read_bytes());seed=json.loads((source/'enriched-verify.json').read_bytes())
102      if (json.loads((folder/'model.json').read_bytes())!=instance(3) or existing['model']!=sha(folder/'model.json')
103          or existing['conditions']!=sha(ROOT/'input/physical_conditions.json') or existing['source']!=sha(source/'enriched-verify.json')
104          or existing['alpha']!='3/176' or existing['threshold']!=-7.9):raise ValueError('different deficit model')
105      for k in range(3):
106          if sha(source/'local-bands'/f'local-{k}0.npz')!=seed['frame_sha256'][str(k)]:raise ValueError('changed strip frames')
107      alpha=F(3,176);_,terms,_,_=layer_split(3,alpha,'3x3');t=existing['threshold'] if threshold is None else threshold
108      if not -8.5<t<-7.0:raise ValueError('cutoff outside the retained local-frame range')
109      states,recs=local_spectrum(source/'local-bands',alpha,'verify',columns=300 if threshold is not None else 135)
110      err=max(p[3] for p in recs)
111      if min(np.min(abs(p[0]-t)) for p in recs)<=err+1e-9:raise ValueError('unclear deficit cutoff')
112      slots=component_rows(states,recs,matrix((4,)*9,terms[0]).numeric(),t+err+1e-9)
113      cols=audit_weight_vectors(all_weights(states,slots),terms[0],recs)
114      phase_error=ladder_phase_error(cols)
115      blocks={};sizes={};losses={}
116      for kx in range(3):
117          if only_k is not None and kx!=int(only_k[0]):continue
118          w,o,p,loss,entries,off=overlap(cols,kx,t,err,True)
119          extra=math.sqrt(len(w))*phase_error
120          if math.sqrt(sum(u.shape[1]*d*d for _,_,u,d in entries))>=1:
121              raise ValueError('large individual strip-frame displacement')
122          loss+=4*max(w)*(4*extra+extra**2)
123          frame,angle=coupled_frame(entries,off,cols);cap=4*max(w)+loss
124          for ky,phase in enumerate((1,1j,-1,-1j)):
125              if only_k is not None and ky!=int(only_k[1]):continue
126              h=np.diag(w)+phase*o+phase.conjugate()*o.conj().T+(phase**2).real*p
127              tag=f'{kx}{ky}';floors={};sizes[tag]={}
128              for spin in range(19):
129                  u=frame.get(spin);ff=[downward(4*(t-1e-10))]*24
130                  if u is not None:
131                      # U has block supports of at most 64 orbit columns. Both
132                      # sparse contractions use this inner length. The operator
133                      # error is bounded using entrywise matrix norms.
134                      n=max(np.diff(u.tocsc().indptr).max(),np.diff(u.indptr).max())
135                      gn=(8*n+32)*2**-53;norm_u=np.sqrt(float(abs(u).sum(axis=0).max())*float(abs(u).sum(axis=1).max()))
136                      norm_h=float(np.max(np.sum(abs(h),axis=1)))
137                      arith=4*gn*norm_u**2*norm_h+1e-8
138                      z=(u.conj().T @ h) @ u;vals,audit=audit_dense((z+z.conj().T)/2)
139                      er=loss+(2*angle+angle**2)*cap+arith+audit
140                      for i,v in enumerate(vals[::-1][:24]):ff[i]=downward(4*(t-1e-10)-max(v+er,0))
141                      sizes[tag][str(spin)]=u.shape[1]
142                  floors[str(spin)]=list(map(str,ff))
143              blocks[tag]=floors;losses[tag]=angle
144              print('A spin floors',tag,[(s,round(float(F(floors[str(s)][0])),8)) for s in (0,1,2)],flush=True)
145      rec=dict(model=existing['model'],conditions=existing['conditions'],shape=[3,4],alpha=existing['alpha'],
146               source=existing['source'],base=sha(base),threshold=t,block_lowers=blocks,block_sizes=sizes,
147               frame_error=losses,coherent_column_error=phase_error)
148      if build:save(folder/'construction.json',rec)
149      else:
150          if rec!=json.loads((folder/'construction.json').read_bytes()):raise ValueError('spin deficit replay failed')
151          save(folder/'receipt.json',rec)
152
153
154  if __name__=='__main__':
155      p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
156      for f in ('folder','source','base'):p.add_argument(f,type=Path)
157      p.add_argument('--threshold',type=float);p.add_argument('--momentum',choices=[f'{x}{y}' for x in range(3) for y in range(4)])
158      a=p.parse_args();run(a.folder,a.source,a.base,a.mode=='build',a.threshold,a.momentum)
```

## CONTEXT: scalar_krylov.py
`../scalar_krylov.py`  sha256 3ba31550a9de431b

```
 1  """Variational Krylov inverse on a scalar A-layer transfer, with a posteriori residual bounds."""
 2  import numpy as np
 3
 4
 5  def prepare(h,x,dx,angle,degree=12):
 6      def project(q):
 7          return q-x @ (x.conj().T @ q)
 8      source=project(dx)
 9      u,_,_=np.linalg.svd(source,full_matrices=False)
10      blocks=[u]
11      for _ in range(1,degree):
12          old=np.column_stack(blocks)
13          y=project(h @ blocks[-1])
14          for _ in range(2):y-=old @ (old.conj().T @ y)
15          v,s,_=np.linalg.svd(y,full_matrices=False)
16          use=s>1e-9
17          if not np.any(use):break
18          blocks.append(v[:,use])
19      basis=np.column_stack(blocks);hb=h @ basis
20      X=np.column_stack((source,basis,hb))
21      gram=X.conj().T @ X
22      n,m=basis.shape;p=x.shape[1];cap=float(np.max(np.asarray(abs(h).sum(axis=1))))+1e-7
23      # A Gram formed in the working physical orthonormal coordinates. Only
24      # this low-dimensional Gram is used in the subsequent energy searches.
25      gamma=(8*n+64)*2**-53/(1-(8*n+64)*2**-53)
26      gramerr=gamma*np.linalg.norm(X,'fro')**2+1e-8
27      leak=np.linalg.norm(x.conj().T @ basis,'fro')+gamma*np.linalg.norm(x,'fro')*np.linalg.norm(basis,'fro')+1e-9
28      isometry=np.linalg.norm(basis.conj().T @ basis-np.eye(m),'fro')+gamma*m
29      if isometry>.001 or leak>1e-4:raise ValueError('invalid scalar Krylov basis')
30      return dict(gram=(gram+gram.conj().T)/2,n=m,p=p,hcap=cap,gram_error=gramerr,
31                  leakage=leak,ket_error=angle,source_norm=np.linalg.norm(source,'fro'))
32
33
34  def upper(z,offset,floor,trial):
35      m,p=trial['n'],trial['p'];g=floor-z-2e-9;c=offset-z;cap=trial['hcap']+abs(c)+1
36      gram=trial['gram'];W=slice(0,p);U=slice(p,p+m);H=slice(p+m,p+2*m)
37      a=gram[U,H]+c*gram[U,U];a=(a+a.conj().T)/2
38      y=np.linalg.solve(a,gram[U,W])
39      ny=np.linalg.norm(y,'fro');margin=trial['gram_error']
40      residual=np.vstack((np.eye(p),-c*y,-y));r=residual.conj().T @ gram @ residual
41      r=(r+r.conj().T)/2
42      # The test vector is Q_true U y, so its error from the computed U y
43      # is controlled by the ground-line angle and measured column overlap.
44      nd=1.001*ny
45      vd=(3*trial['ket_error']+trial['leakage'])*nd+1e-10
46      wd=36*trial['ket_error']+2e-7
47      rv=wd+cap*vd+2e-7*(1+ny)
48      res_error=margin*np.linalg.norm(residual,'fro')**2+2e-8
49      nr=np.sqrt(max(0.,np.max(np.linalg.eigvalsh(r)))+res_error)
50      ru=r+(res_error+(2*nr+rv)*rv)*np.eye(p)
51      b=gram[W,U] @ y
52      linear=b+b.conj().T-y.conj().T @ a @ y
53      linear_error=margin*(2*ny+(1+abs(c))*ny*ny)+2*(wd*(nd+vd)+trial['source_norm']*vd)
54      linear_error+=cap*(2*nd+vd)*vd+2e-7*(1+ny**2)
55      return linear+linear_error*np.eye(p)+ru/g
```

## CONTEXT: fourier_trial.py
`../fourier_trial.py`  sha256 db3b6ea4fc3229cf

```
  1  """Exact variational moments of independent translation-transfer directions on the physical 3 x 4 torus."""
  2  import argparse
  3  from fractions import Fraction as F
  4  import json
  5  from pathlib import Path
  6  import numpy as np
  7  from scipy.linalg import eigh
  8  from bilayer import ROOT
  9  from certificate import save,sha
 10  from full_layer_trial import bare_layers,orbit
 11  from whole_layer_upper import interaction_energy,transfer,relative
 12  from strong_residual import ordered_tensor
 13  from low_product_lift import twirled_fluctuation,sqrt_upper
 14  from rectangular_tori import instance
 15
 16
 17  def directions():
 18      output=[]
 19      for axis in ('x','y','xy'):
 20          out=[]
 21          for i in range(12):
 22              row=[]
 23              for j in range(12):
 24                  dx,dy=relative(i,j)%3,relative(i,j)//3
 25                  sx=(2,-1,-1)[dx];sy=(2,0,-2,0)[dy]
 26                  row.append(F({'x':sx,'y':sy,'xy':sx*sy}[axis],12))
 27              out.append(row)
 28          output.append(out)
 29      return output
 30
 31
 32  def cubic(left,mid,right,ta,tb):
 33      ar,ai,da=ta;br,bi,db=tb
 34      def contract(x):
 35          for mat in (left,mid,right):
 36              x=np.tensordot(mat,x,axes=(1,0)).transpose(1,2,0)
 37          return x
 38      cr,ci=contract(br),contract(bi)
 39      # The off-diagonal cubic expectation can be complex. Real coefficients
 40      # in the trial use only the real part of the Hermitian quadratic form.
 41      return F(((ar*cr-ai*ci).sum()),6*da*db)
 42
 43
 44  def run(folder,source,build):
 45      if build:folder.mkdir(exist_ok=False);save(folder/'model.json',instance(3))
 46      base=json.loads((source/'receipt.json').read_bytes())
 47      if (json.loads((folder/'model.json').read_bytes())!=instance(3) or base['model']!=sha(folder/'model.json')
 48          or base['conditions']!=sha(ROOT/'input/physical_conditions.json') or base['scope']!='global-ground-energy'):
 49          raise ValueError('different physical instance')
 50      c=transfer();mats=directions();e=F(base['product']);res=F(base['product_residual_upper'])
 51      corr=[list(map(F,base['layers'][s]['correlations'])) for s in 'AB']
 52      # All directions carry nonzero disjoint layer translation characters.
 53      # Verify their Gram and the couplings by polarization in the exact spin correlations.
 54      def covariance(x,y):
 55          z=[[a+b for a,b in zip(u,v)] for u,v in zip(x,y)]
 56          return (twirled_fluctuation(z,*corr)-twirled_fluctuation(x,*corr)-twirled_fluctuation(y,*corr))/2
 57      norms=[twirled_fluctuation(m,*corr) for m in mats];linear=[covariance(m,c) for m in mats]
 58      if min(norms)<=0 or any(covariance(m,n) for i,m in enumerate(mats) for n in mats[:i]):
 59          raise ValueError('translation directions are not orthogonal')
 60      # The translation-invariant layer Hamiltonians also give vanishing mixed
 61      # double commutators between distinct transfer momenta.
 62      comm=[F(0)]*len(mats);tt=[]
 63      witness=json.loads((source/'witness.json').read_bytes())
 64      for i,(tag,d,h) in enumerate(zip('AB',(4,2),bare_layers())):
 65          p=source/f'{tag}.npy'
 66          if sha(p)!=witness[tag]:raise ValueError('different variational ket')
 67          q=np.load(p,allow_pickle=False);basis=orbit(d)
 68          for j,m in enumerate(mats):comm[j]+=interaction_energy(d,basis,q,h,corr[1-i],m,i)
 69          tt.append(ordered_tensor(d,q,corr[i]))
 70          print('exact Fourier transfer moments',tag,flush=True)
 71      def asint(mat,den):
 72          if any((t*den).denominator!=1 for row in mat for t in row):raise ValueError('nonintegral transfer scale')
 73          return np.array([[int(x*den) for x in row] for row in mat],dtype=object)
 74      ms=[asint(m,12) for m in mats];mc=asint(c,16)
 75      h=[[cubic(u,mc,v,*tt)/(12**2*16) for v in ms] for u in ms]
 76      if any(h[i][j]!=h[j][i] for i in range(3) for j in range(3)):raise ValueError('non-Hermitian cubic')
 77      mat=np.zeros((4,4));mat[0,1:]=mat[1:,0]=list(map(float,linear))
 78      mat[1:,1:]=np.array(h,float)+np.diag(list(map(float,comm)))
 79      _,v=eigh(mat,np.diag([1]+list(map(float,norms))))
 80      coeff=[F(float(x/v[0,0])).limit_denominator(10**7) for x in v[1:,0]]
 81      norm=sum(a*a*b for a,b in zip(coeff,norms))
 82      linear_energy=sum(a*b for a,b in zip(coeff,linear))
 83      double=sum(a*a*b for a,b in zip(coeff,comm))
 84      cubic_term=sum(a*b*h[i][j] for i,a in enumerate(coeff) for j,b in enumerate(coeff))
 85      op=F(5,4)*sum(abs(sum(coeff[k]*mats[k][i][j] for k in range(3))) for i in range(12) for j in range(12))
 86      resid=op*sqrt_upper(norm)*res
 87      upper=e+(2*linear_energy+double+cubic_term+resid)/(1+norm)
 88      rec=dict(model=base['model'],conditions=base['conditions'],source=sha(source/'receipt.json'),
 89               shape=[3,4],units='total/J_ref',scope='global-ground-energy',upper=str(upper),
 90               trial_coefficients=list(map(str,coeff)),norms=list(map(str,norms)),couplings=list(map(str,linear)),
 91               double_commutators=list(map(str,comm)),cubic=[[str(t) for t in row] for row in h],
 92               residual_allowance=str(resid))
 93      if build:save(folder/'construction.json',rec)
 94      else:
 95          if json.loads((folder/'construction.json').read_bytes())!=rec:raise ValueError('variational Fourier replay failed')
 96          save(folder/'receipt.json',rec)
 97      print('physical Fourier upper',float(upper),'coefficients',list(map(float,coeff)),flush=True)
 98
 99
100  if __name__=='__main__':
101      p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('build','verify'))
102      p.add_argument('folder',type=Path);p.add_argument('source',type=Path)
103      a=p.parse_args();run(a.folder,a.source,a.mode=='build')
```

## PROOF: rectangular-coupled-proof.md
`../journal/rectangular-coupled-proof.md`  sha256 17cd69ea615dedaf

```
 1  # Coupled lower bounds on the 3 by 4 torus
 2
 3  All operators act on the pinned, doubly periodic bilayer at lambda = 1. Energies use the total Hamiltonian divided by J_ref. Write the reference as A + B + c and the physical Hamiltonian as H = A + B + c + d + K. Here c = −903/176, d = 0.273785693890909… is the verified lower bound on the sum of the plaquette squares, and K is positive. The proof works at the complete finite operator-algebra SOS level. Spatial and spin labels partition the physical Hilbert space and impose no charge on its ground state.
 4
 5  ## Counting the reference levels
 6
 7  For each translated A-layer strip h, use h ≥ tI − (tI−h)₊ at t = −7.9. Lift its deficient eigenvectors to the complete layer by adjoining the unused row. The four-strip Gram on these columns bounds each ordered A-layer eigenvalue by the min–max principle. Two lattice translations give twelve momentum sectors. The operator that maps the strip columns to physical vectors intertwines simultaneous spin rotations. On a strip spin s times the free row it suffices to diagonalize J₋J₊ at M = 0, where it equals J². Orthogonality and direct Casimir residuals enclose the spin frames. A normalized ladder-step check ties all magnetic components of each strip multiplet to its central-weight phase. The largest momentum block before this spin decomposition has dimension 3,198 and the largest spin and momentum block has dimension 753. [Spin-resolved deficit](../spin_deficit.py) and [overlap contraction](../character_deficit.py).
 8
 9  The complete central A-layer weight has dimension 1,703,636. A second calculation applies its translated integer Hamiltonian to low Ritz vectors. A spin projection commutes with the Hamiltonian, so the Ritz energy error after projection is bounded by the full residual divided by a lower bound on the projected norm. When n disjoint inclusions lie below the lower bound on the (n+1)st eigenvalue in the same spin and momentum, these inclusions exhaust the first n levels. In particular the first two A singlets at zero momentum are near −36.39141179 and −35.02583693. The A ground multiplet at momentum (0,π) has spin one and energy near −35.69425631. The complete B central weight has dimension 924. [A inclusions](../spin_inclusion.py) and [complete B-spin decomposition](../sector_schur.py).
10
11  A second strip calculation at t = −7.4 refines zero momentum. Its largest spin block has dimension 1,488. In spin one, the second reference level is at least −33.889951. A trial residual encloses an eigenvalue near −34.213753. The two facts identify the lowest spin-one multiplet in this sector. This removes a low unresolved reference level from the physical triplet comparison. [Selective spin inclusion](../sector_krylov_count.py).
12
13  ## Retaining the coupling
14
15  Choose a reference spectral subspace P in one physical spin and momentum sector, with Q its orthogonal complement. Let T = PKP and V = QKP. For z below the certified complement of A+B+c+d, put G = [Q(A+B+c+d−z)Q]⁻¹ on Q. Positivity of K gives K ≥ KP T⁺ PK, with the inverse interpreted on the support of T. Eliminating Q from this positive update gives the lower Schur form
16
17      P(A+B+c+d−z)P + T (T + V†GV)⁺ T.
18
19  For any matrix X, the second term is bounded below by TX + X†T − X†(T+V†GV)X. This inequality also holds when T is singular. Each tested z therefore gives a physical lower bound once the reduced matrix is positive and the complementary reference bound exceeds z. The arithmetic verifier uses explicit matrix errors and a downward-directed endpoint. [Full B-layer comparison](../sector_schur.py).
20
21  In total spin zero, keep the two low A singlets at zero momentum times the complete B singlet space at the selected momentum. The latter has dimension 14 at both (0,0) and (0,π). The separate scalar self-energies preserve spin and momentum in each layer. The interlayer spin exchange sends the two singlets to spin one in both layers. Its nonzero momentum transfers go to orthogonal reference channels, and the uniform mode annihilates the singlets. The scalar A transfer uses a 12-step block Krylov space with residual correction. For a positive complementary operator M ≥ gI, a target vector w and an approximate solution y, the exact inverse quadratic form is 2 Re⟨w,y⟩−⟨y,My⟩+⟨w−My,M⁻¹(w−My)⟩. The residual term is at most ‖w−My‖²/g. The same identity applies to the vector transfers, using a separate ten-step two-column Krylov space at each transfer momentum and the complete B triplet spectrum. The B transition matrices retain off-diagonal entries between distinct B singlets. [Full B-singlet comparison](../b_singlet_space.py), [A vector inverse](../vector_inverse.py) and [scalar residual Gram](../scalar_krylov.py).
22
23  For the low physical triplets at momenta (0,0) and (0,π), retain the A(0,π) triplet times the corresponding B singlet. Exchange sends B into spin one and A into spins zero, one and two. The B singlet contracts the two vector operators isotropically, so all transfer norms again follow from scalar correlations. The other momenta and all higher physical spins retain their certified sector bounds, including the sectors with no retained low product. [Triplet transfer verifier](../transfer_triplets.py).
24
25  In the physical (0,π) singlet sector an unretained reference product lies at −47.92862 to the displayed precision. Enlarge the 28-dimensional retained space by its A(0,π) singlet times the B(0,0) ground singlet. The mean interlayer exchange vanishes between the two families because its transfer coefficient is zero at (0,π). Their scalar fluctuation vectors have different layer momenta. Cauchy–Schwarz bounds the cross term of the remaining vector fluctuations in the complementary inverse. The resulting 29-column comparison gives a physical lower bound of −47.696223797 in this sector. [Extended singlet comparison](../singlet_extension.py).
26
27  Taking the minimum over all physical sector certificates gives −47.902143790. The lowest competing spin or momentum sector has energy at least −47.78995093. Since the global upper witness lies below this value, every ground state is a zero-momentum singlet. Multiplicity within that sector remains undetermined.
28
29  ## Independent physical upper witness
30
31  Start with the product of two independently spin-averaged layer trial vectors for the bare Hamiltonian. At finite volume this is an admissible physical density matrix. Apply I + Σ aᵢVᵢ on both sides, then normalize. The three Vᵢ transfer momenta along x, along y, or along both directions. Translation invariance makes their norm Gram and their bare-layer energy cross terms diagonal. Their mixed physical interlayer energies use the ordered three-spin tensors of each layer. Repeated sites contribute the spin commutators. The three numerical optimizer coefficients are converted to rationals before the independent replay evaluates the quotient and its residual allowance. [Fourier variational verifier](../fourier_trial.py).
32
33  ## Reproduction
34
35  The immutable run directory is `autoTQFT-data/work/runs/fibonacci-3x4-coupled-20261115`. Its three complete nine-site strip frames and the positive-remainder input are in the sibling run `fibonacci-3x4-full-layers-20261114`. With these two paths as the first and second positional arguments, the consolidated verifier reads the frozen implementation, checks its digests, replays the selected lower and upper receipts, and checks that the endpoints share the same Hamiltonian and energy units. [Replay command](../replay_rectangular.py).
```
