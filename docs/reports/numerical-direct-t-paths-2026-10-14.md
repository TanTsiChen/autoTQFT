# Direct microscopic overlaps and finite rotation controls for T

This bounded method experiment tests alternatives to the previously diagnosed
[seam paths](numerical-seam-path-qualification-2026-10-14.md). All scientific
operations use unchanged source `fe872c283`; no solver tolerance, production
algorithm, physical acceptance gate or agent instruction changes. These are
developer experiments, not new autonomous Hamiltonian-to-result studies.

The result is a clearer physical-method limitation, **not closure of #293**.
Direct overlaps do not yet establish a useful universal T on the tested
interacting geometries. A finite fermion rotation has conditional phase
information on one geometry and an invalid three-state selection on another.
Even the HCB geometry with useful rotation-based S/T does not make the tested
linear seam interpolation suitable. These observations do not refute intrinsic
order of the original models, or invalidate independent MES/S extraction.

## Qualification boundary

T extraction is qualified for stated models, geometries, boundary conditions
and methods. It does not promise a successful T measurement for every
benchmark. For a phase described by a bosonic UMTC, the theoretical twists
exist independently of whether the available finite numerical data and
implemented operations suffice to extract them. Fermionic interpretations
also require the appropriate spin and boundary conventions. A failed tested
path, insufficient state/finite-size evidence and a missing implementation
are different limitations; none alone proves that every T extraction route
is unavailable or that the original model lacks intrinsic order. Conditional
relative spins retain their value without determining the common framing
phase. These distinctions follow the maintained
[research notes](../../prototype/autotqft/numerical/ed-research.md#entanglement-and-modular-observations).

Toric code remains an exact control, not sufficient qualification of a
general interacting-model route. Its relative T in the anyon basis is
`diag(1,1,1,-1)`, the N=2 specialization of
[Moradi and Wen's Z_N result](https://arxiv.org/abs/1401.0518), so T and its
inverse coincide: this control alone cannot expose a reversed twist direction.
An independently constructed logical operation checks its declared arithmetic
and physical action, not automatic construction of a suitable deformation for
another Hamiltonian. The interacting-model experiments below test those
additional premises. Their unsuccessful paths remain method evidence, not
negative phase verdicts or closure of #293; the independently supported
rotation-based and MES/S observations remain available.

## Direct microscopic shear overlap

[Moradi and Wen](https://arxiv.org/abs/1401.0518) propose universal information
in microscopic mapping-class overlaps after separating a common nonuniversal
amplitude. [Mei and Wen](https://arxiv.org/abs/1409.5427) demonstrate this route
on projected parton wavefunctions with finite-size analysis. This differs from
adiabatic parallel transport. In particular, a small raw overlap is not by
itself a failed observable; applicability and common-factor behavior must be
examined. These papers do not qualify every finite lattice permutation.

For the six retained rectangular geometries, the candidate lift is
`other += floor(L_other * axis / L_axis)`, preserving basis labels. The two
marked-cycle column matrices are `[[1,0],[1,1]]` and `[[1,1],[0,1]]`.
The measured quantity is the unchanged `Q† P Q`, with Q the stated retained
orthonormal frame and P the microscopic graded permutation. Independent
binary-occupation maps check bosonic/fermionic signs; inverse-permutation
overlap equals the raw adjoint within 1e-12 in every case. No polar repair,
phase rounding or ideal-matrix replacement is performed.

The following singular-value ratios are observations, **not acceptance
thresholds**. They test a necessary feature of a scalar times a unitary
matrix, but cannot establish universality on their own.

| Model / cells | Dimension | Selected states | Axis 0 singular-value ratio | Axis 1 ratio |
| --- | ---: | ---: | ---: | ---: |
| Honeycomb HCB / 4 by 2 | 1,820 | 2 | 10.5888 | 2.60965 |
| Honeycomb HCB / 4 by 3 | 134,596 | 2 | 1.04246 | 2.43860 |
| Checkerboard HCB / 2 by 4 | 120 | 4 | 3.49035 | 2.39873 |
| Checkerboard HCB / 4 by 4 | 35,960 | 4 | 3.74178 | 3.74178 |
| Honeycomb fermion / 3 by 2 | 66 | 3 | 145.870 | 2.52117 |
| Honeycomb fermion / 3 by 4 | 10,626 | 3 | 1.14644 | 1.94081 |

Three details prevent a simplistic success/failure rule:

- HCB 4 by 3 has nearly equal axis-0 amplitudes, 0.168940 and 0.162059,
  but only 0.0354548 radians of relative eigenphase. Common-factor behavior
  alone has not recovered useful semion-type T information here.
- The small fermion axis-1 overlap has phases approximately `(0,-pi/3,+pi/3)`
  but singular values `(0.240871,0.0955393,0.0955393)`. Attractive fractional
  angles alone do not establish a physical modular operation.
- The larger fermion axis-0 phases, relative to the first eigenvalue, are
  approximately `(0,-1.08398,-0.955075)` radians. This is potentially useful
  finite phase structure and is retained, not rejected by a numerical cutoff.
  However, the other-direction overlap has a different relative pattern near
  `(0,pi,pi)`, with different amplitudes. Boundary/spin-structure conventions,
  finite geometry and universal-factor applicability remain unresolved. This
  experiment does not select the direction closest to a preferred theory.

All twelve raw matrices, complex eigenvalues, singular values, common RMS
amplitudes and inverse checks are retained. The complete measurement command
uses 0.208 seconds and a 0.162 GB observed process peak; it reuses states and
performs no new diagonalization.

## Fermion C6 geometry and selected-space checks

The physical honeycomb contract is placed on periods with columns
`[[3,0],[0,3]]` and `[[2,-2],[2,4]]`: respectively 18 sites / 3 fermions
and 24 sites / 4 fermions. These obey the original one-third band filling.
The actual C6 map is `A(c) -> B(R c)`, `B(c) -> A(R c + e0)`, with
`R=[[1,1],[-1,0]]`. Independent occupation permutations, Hamiltonian-action
commutators and sixth-power identity checks pass. In the positive oriented
period frame the cycle matrix is `[[1,-1],[1,0]]`, the stated `T*S` word.
That cycle relation does not itself justify a bosonic vacuum convention for
the fermionic representation.

| Geometry | Fixed-number dimension | Lowest six energies |
| --- | ---: | --- |
| 18 sites | 816 | -7.183029575, -7.141116180, -7.124549685, -7.099911029, -7.099911029, -7.099911029 |
| 24 sites | 10,626 | -9.571868924, -9.564846146, -9.553744136, -9.553744136, -9.520940695, -9.520940695 |

The 18-site solve uses complete standard LAPACK ED and agrees with the
ordinary 3 by 3 contract matrix. Its lowest three-state width is 0.0584799,
with exterior separation 0.0246387. That span closes under C6 within 4.86e-14,
but closure is not a well-isolated topological-multiplet proof. Three cut
directions and two offsets return three distinct entropy minima per search.
Some offsets select complementary regions and are not independent geometries.
For the two axial cuts, one explicit reference-label branch gives

```text
abs(S) ~ [[0.5477, 0.5851, 0.5851],
          [0.5851, 0.5667, 0.5871],
          [0.5851, 0.5871, 0.5667]]
relative phase candidates ~ (0, -2.32798, -2.32798) radians.
```

The diagonal cut instead gives approximately `(0,-2.72951,-2.72951)`;
Gram defects are about 0.03486 and 0.02046 respectively. All alternative
reference-label decompositions remain recorded. These are conditional action
estimates with finite cut dependence, not an identified fermionic T.

The periodic-fermion example in
[Hu et al., Appendix B.1](https://arxiv.org/abs/2002.05565) explicitly differs
from an unqualified neutral-anyon spin comparison by a boundary-related phase.
Its continuum construction is not an automatic conversion formula for this
lattice. Here microscopic rotation, oriented cycles and numerical overlaps are
checked, while the fermionic interpretation remains a separate physical
obligation. We do not choose a reference label from theoretical proximity.

The 24-site trial deliberately tests the proposed three-state frame against
the returned spectrum. **States three and four are degenerate.** Selecting
three cuts that level and gives rotation leakage 0.992946. The two-, four-
and six-column spaces instead have leakage 5.79e-8, 7.14e-8 and 1.43e-7.
Every three-state entropy search finds only one distinct minimum. No T is
inferred, and the search is not enlarged to force the expected three rays.
This diagnoses that finite geometry/selection; it does not overturn the
useful three-state evidence from other fermion geometries.

Independent complete LAPACK diagonalization of all twelve translation blocks
accounts for every one of the 10,626 fixed-number states. Block dimensions
are 880 or 902; the lowest six energies agree with the native GD solve within
3.38e-14. The lowest-four projector difference is 7.59e-8. Twelve independently
interpreted physical Hamiltonian columns and expansion/action checks pass.
Thus the split level and closure problem are not explained by incorrect
lowest-state selection in this solve. The reference takes 6.28 seconds and
0.357 GB peak. This bounded reference is not production dense ED.

Independent charge-block Schmidt contractions check all 336 entropy attempts
across both geometries within 1.18e-14. Raw rotations and conditional action
reconstruction also pass. These are arithmetic checks, not a qualification of
the chosen three-state physical interpretation.

## Same successful HCB geometry, different physical path

To separate geometry from the interpolation choice, one additional midpoint
uses the already qualified 24-site HCB C6 torus. Its periods can equivalently
be written `(6,0),(2,2)`. Fixed rectangular cell representatives make the
candidate seam shift explicit: `(6,0),(s,2)`, beginning at s=2; a full marked
Dehn cycle would end at s=8. The tested midpoint is
`H(2.5) = (H(2)+H(3))/2`, including the original ordered hopping and interaction
terms. The original state is relabelled and reused, not solved again.

Complete 28-dimensional small controls check the contract, endpoint closure
and interpolation. On the actual 134,596-dimensional support, action checks
verify equivalence to the original C6 Hamiltonian, closure at s=8 and the
independently constructed midpoint contract. The initial pair has width
0.00148015 and exterior separation 0.556532, as previously measured. At the
first midpoint, the three returned energies are

```text
-13.6604420544, -13.3095712089, -13.3052558687.
```

The selected pair width becomes 0.350871, with exterior separation 0.00431534.
The extremal onsite-density spread within the pair rises from about 5.1e-10
to 0.137412. These are actual projected-operator spectra, not loose error bounds.
The conserved transverse-translation content changes from two momentum-zero
states to one at zero and one at pi; initial-to-midpoint overlap singular values
are 0.644872 and 6.75e-10. Thus this selected lowest-pair path encounters a
sector exchange, not merely a larger optimizer or overlap error. The midpoint
command takes 28.87 seconds with a 0.779 GB observed peak; physical residuals
remain below 1e-8. A geometry supporting useful physical-rotation S/T does not
automatically make this lowest-pair interpolation a useful adiabatic T path.
No conclusion about the original phase is reversed.

### Fixed-sector continuation is a separate hypothesis

Cold receiving also checks a possible alternative instead of treating the
lowest-pair exchange as a proof that all continuation fails. Midpoint columns
one and three remain at momentum zero. Their overlap with the initial pair is
full rank, with singular values `(0.684090,0.615106)`; their onsite-density
spread is 0.066687. This motivates one bounded loop following the lowest two
states **within that momentum block**, retaining its third level. The lower
other-sector state is still recorded; the sector restriction does not restore
a global ground-space gap.

The block has dimension 22,480. The half-step loop reuses the initial frame and
the same-Hamiltonian midpoint vectors; changed Hamiltonians use independent
standard GD solves. A quarter-step refinement reuses every completed coarse
point and solves only twelve new points. Both retain the actual matrices.

| Seam step | New command time | Observed peak | Smallest link singular value | Returned relative eigenangle |
| --- | ---: | ---: | ---: | ---: |
| 1/2 | 41.06 s | 0.498 GB | 7.86e-11 | 1.02753 rad |
| 1/4 | 48.02 s | 0.525 GB | 2.74e-11 | 3.10837 rad |

These two angles are recorded failure diagnostics, not candidate T estimates:
near-singular links remain after refinement and are below the scale resolved
by these states. Unit-modulus eigenvalues of their polar product do not repair
that sensitivity. The selected within-block width reaches 0.355186, and its
exterior separation falls to 0.00486620. Independent physical-column controls,
expanded-state residuals and native polar/reversal arithmetic pass. Those
checks do not establish an appropriate physical manifold.

Cold receiving identifies why fixing momentum did not suffice. In these
two-row representatives the microscopic C2 map is
`(x,y,A/B) -> (3-x mod 6,1-y,B/A)`. Direct Hamiltonian-action commutators at
s=2.5 and 2.75 are below 2.37e-15. These two independent linear combinations
also establish the common symmetry of that interpolation segment. The
selected pair has C2 eigenvalues `(+1,+1)` at s=2.5, but `(+1,-1)` at s=2.75
and s=3. Its symmetry multiplicities change inside the fixed momentum block.
Consequently a continuous isolated lowest-pair projector cannot connect
these points while retaining this symmetry. This explains the singular link;
it is not merely a coarse mesh or an observed eigensolver failure.

The separate cold command reopens both meshes' retained arrays and reproduces
every overlap and native-polar product, with independently checked symmetry
content and physical residuals below 9.33e-9 at the two critical points. It
takes 4.72 seconds with a 0.460 GB peak and performs no solve. Following further
fixed-symmetry excited branches would be a different physical hypothesis,
not a repair of the missing global low-energy isolation. No further mesh or
symmetry restriction is automatically added to manufacture T.

## Disposition, retention and next experiment

The next T improvement must establish an appropriate microscopic deformation
or justified endpoint/boundary action. Repeatedly increasing MES starts,
rounding eigenphases, tightening residuals or enlarging the presumed manifold
would not resolve the physical failures observed here. Direct-overlap scaling
and fermionic boundary lifts are possible further method questions, not newly
adopted built-in routes. The successful HCB rotation route remains available.
MES/cut S and conditional three-cut spin calculations do not acquire a
requirement to pass these Dehn experiments.

All substantial new calculations run through PBS on an allocated compute host,
using the qualified shared MKL runtime and node-local scientific scratch.
Eight computation threads and 4 GiB occupation are experiment settings, not
production defaults. Tiny receiving calculations run locally. Two initial
experimental commands fail on complex-scalar JSON encoding and missing parent
output-directory creation; both errors are corrected without discarding or
recomputing the completed 18-site solve. They are not numerical-core failures
or successful scientific runs.

Original contracts, raw matrices, all MES attempts, complete reference spectra,
experimental scripts and private execution receipts are indexed under
`WORK/numerical-direct-t-20261014-*/`. The larger continuation arrays remain in
the recorded shared scientific output locations, rather than another local
copy. Previous scientific arrays and completed path points are reused.
Completed node scratch and transfer bundles are removed only after receiving,
while scientific evidence and exact source/script bindings remain.
No new autonomous-agent or downstream comparison acceptance is claimed.
Issue #293 and integrated release #136 remain open.

## Separating seam weakening, spatial symmetry and physical cycle choice

A further focused experiment uses unchanged numerical source `816270195`.
It changes only the candidate physical path on the same 24-site HCB torus,
not the eigensolver accuracy, selected count, production tools or agent role.
The first question is whether simultaneous bond weakening and exact spatial
symmetries explain the unsuccessful first reconnection. The alternative
would have been another full loop or larger mesh; the midpoint observations
make that less useful before checking these mechanisms.

For each changed hopping term, the original linear profile has old/new
weights `(1-t,t)`. A second profile uses
`(cos(pi*t/2),sin(pi*t/2))`, keeping their squared amplitudes summing to one.
Unchanged physical bonds keep their original coefficient. This does not
claim that the many-body bandwidth or gap is constant. A staggered variant
replaces `t` at anchor `x` by
`t + 0.2*sin(2*pi*(x+1/2)/6)*4*t*(1-t)`, a monotone interpolation with
unchanged endpoints. The fourth profile combines both changes. These fixed
choices diagnose mechanisms; no amplitude is optimized against a desired T.
Hermitian conjugate terms receive the same real weight as their original term.

Twenty independent 12-site, 220-state occupation-matrix controls check all
four profiles at five points, including identical endpoint matrices. Maximum
matrix discrepancy is 2.01e-14. Actual 24-site calculations use the entire
134,596-state fixed-number space and request four lowest eigenpairs. Momentum
and C2 are measured, not imposed to remove lower competing states.

| Point/profile | Lowest-pair width | Gap to third level | Maximum onsite-density spread in the pair |
| --- | ---: | ---: | ---: |
| Original starting Hamiltonian | 0.00148015 | 0.556532 | 5.08e-10 |
| Integer endpoint of the first step | 0.00425253 | 0.512608 | 0.0131726 |
| Original linear midpoint | 0.350871 | 0.00431534 | 0.137412 |
| Staggered linear midpoint | 0.293371 | 0.0135292 | 0.0668673 |
| Constant-quadrature midpoint | 0.293706 | 0.0112250 | 0.0600927 |
| Staggered constant-quadrature midpoint | 0.235796 | 0.0228374 | 0.0680534 |

Starting and original-linear-midpoint values are retained earlier observations,
not new solves. The four new solves take 161.75 seconds together and peak at
0.783 GB. The altered midpoints still have substantial internal splitting
relative to their exterior separation. The density spreads are measured
operator spectra, not continuity bounds or a new numerical acceptance cutoff.
These variants do not provide convincing recovery of the original low-energy
topological manifold; they are not extended to complete loops.

The quadrature path preserves C2 and still selects `(+1,+1)` at its midpoint,
versus `(+1,-1)` at the integer endpoint. Its exact symmetry obstruction
therefore remains. Staggering breaks the tested translation and C2 symmetries
as intended; that removes this particular symmetry argument but does not
restore the observed spectral hierarchy. A successful avoided crossing alone
would not establish modular applicability.

Cold receiving applies an independently assembled occupation Hamiltonian to
all sixteen returned vectors, remeasures density spreads and overlaps, and
compares the combined midpoint with a cold SciPy ARPACK solve. This separates
the path observations from a native solver or matrix-construction error.
Independent physical residuals are below 9.98e-9 and density differences below
1.39e-16. The alternate solver's four energies agree within 1.50e-13 and the
selected projector within 1.16e-7. Receiving takes 11.86 seconds with a 0.405 GB
peak. Detailed records remain with the work-unit evidence described below.

### Short physical cycle and an exactly retraced loop

The initial compact period vectors in cell coordinates are `(2,2)` and
`(-2,4)`. The earlier HNF construction instead used `(6,0)` and `(2,2)`;
these define the same torus but a different marked-cycle basis. In the input's
physical coordinates the first HNF cycle has length `sqrt(108)`, while a
compact primitive cycle has length 6. This motivated a separate geometric
screen, rather than another interpolation-strength adjustment.

Use the exact unimodular cell change with columns `(1,1),(0,1)`. The compact
periods become `(2,0),(-2,6)`; twisting the second marked cycle by the first
changes its shift from -2 to 0. All physical local operators and couplings
are unchanged. Five independent complete 28-state controls pass within
8.44e-15 in energy. Relabelling the actual initial Hamiltonian action agrees
within 2.35e-15; endpoint closure is exact on the tested physical columns.

At the first midpoint the global pair width is 0.119791, the exterior
separation is 0.188966 and the onsite-density spread is 0.0202354. This is
substantially better than the preceding long-cycle midpoints. The screening
solve takes 46.09 seconds. A coarse full loop therefore reuses that solve and
the initial state, with only two additional Hamiltonians. At the integer
midpoint its pair width is 0.000763810; the second half-step repeats the
first half-step spectrum. Four links have minimum singular value 0.698007,
yet the relative loop phase is only 1.79e-10 radians. The two additional
solves and loop contractions take 58.57 seconds.

There is an exact explanation that should have been checked **before** this
coarse loop. The two-cell periodic direction leaves only two integer
Hamiltonians: `H(-2)=H(0)`. Because each connection is linear,
`H(-2+t)=H(-t)` for every `t` between zero and one. The second half exactly
retraces the first. With the identity endpoint identification used here,
projector holonomy is therefore identity, independently of mesh and state
accuracy. The well-conditioned links do not make this a nontrivial T path.
No mesh refinement is launched after recognizing this algebraic obstruction.

Cold receiving checks that equality on actual 134,596-dimensional Hamiltonian
actions at three independent interior coefficients, with discrepancies below
1.12e-15. Independent occupation actions verify seven retained vectors with
residuals below 1e-8. At the integer midpoint a cold ARPACK solve agrees within
2.90e-13 in energy and 6.39e-9 in the selected projector. Reopened arrays
reproduce every link exactly; a Hermitian-eigenvalue inverse-root product,
independent frame gauges and path reversal agree within 1.45e-15.
This receiving takes 17.43 seconds with a 0.405 GB peak. Thus neither an
observed solver disagreement nor a polar-product error explains the trivial
loop; the exact retracing does. This is not a complete large-spectrum proof.

This is a limitation of the attempted finite Hamiltonian construction, not
a result about the initial phase or the previously useful physical rotation.
Marked geometric cycles alone are insufficient: their implementation in the
actual Hamiltonians and endpoint basis must retain the intended operation.
The on-demand ED method notes now state this check before a full loop and
distinguish it from symmetry-protected crossings. No constructor, runtime
gate, solver change or model-specific default is added. This small guidance
change has not been relabeled as a fresh autonomous-agent qualification.
The next useful deformation experiment needs a physically justified,
non-retraced represented path and endpoint action. It should establish those
premises before another full loop; no newly invented bond profile is accepted
merely because it produces a nonzero or suggestive phase.

This experiment is informed by the explicit subgap-mode discussion in
[You and Cheng](https://arxiv.org/html/1502.03192): even their superconducting
example requires a parameter regime in which the reconnected seam remains
gapped. The paper does not establish that an arbitrary interpolation of an
interacting Hamiltonian produces a useful modular path. Its fermion boundary
conditions and common geometric phase also remain separate from relative
topological twists.

The isolated research scripts, original inputs, matrices, per-point states,
diagnostics and native execution receipts are retained under
`WORK/numerical-seam-mechanism-20261014-*/`. No unsuccessful profile is added
as a production constructor or a model-specific agent instruction.
All five scientific commands are terminal. Thirty-two result files are
checked against their retained copies before five duplicate compute workspaces
are retired; five locally received summaries match those same bindings.
The original numerical states, actual experimental source and raw results remain.

## Local reconnection and a translation-reversal obstruction — 2026-10-15

The next bounded experiment changes the seam locally, in anchor order, instead
of interpolating the entire seam simultaneously. Each hopping term and its
Hermitian conjugate retain the same real interpolation weight. The selected
question is whether this avoids the earlier extended weak seam and exact
retracing; it is not an amplitude search against a desired topological spin.
The scientific implementation remains `816270195`, whose lattice/numerical
Python sources match `5accc5bd1`. Only isolated experimental scripts change.

Local dislocation motion motivates this construction. The assumptions in
[Smith, Golan and Ringel, section V](https://arxiv.org/html/2005.05343) include
control of defect-bound topological flux and a suitable local adiabatic path;
their stoquastic construction is not a theorem qualifying the present chiral
HCB interpolation. No polarization field, microscopic anyon projector or
inferred Wilson loop has been supplied here. The general circuit construction
of [Zhu, Lavasani and Barkeshli](https://arxiv.org/html/1806.06078) likewise does
not turn an arbitrary hopping interpolation into a Dehn twist. These references
motivate a test, not an accepted physical operation.

Let `z` count local anchor updates. On the previous two-cell cycle, a first
integer shear has two anchor changes, `D0` and `D1`. Its path is
`H0 -> H0+D0 -> H1=H0+D0+D1`; the next shear removes the changes in the same
anchor order and returns to `H0`. Interpolation is linear within each local
update. Fourteen independent complete-ED matrix controls on 8- and 12-site
systems pass; maximum matrix discrepancy is 5.16e-15. The matrices no longer
literally retrace. Tiny complete-loop arithmetic also passes reversal checks,
but its selected pair has an exterior crossing and is not a physical T control.

Three new native matrix-free solves use the same 24 sites, six particles and
134,596-dimensional number sector as the preceding compact-torus experiment:

| Local progress z | Selected-pair width | Gap to third level | Maximum onsite-density spread |
| --- | ---: | ---: | ---: |
| 0.5 | 0.0658392 | 0.282950 | 0.0419264 |
| 1.0 | 0.0598097 | 0.109823 | 0.101296 |
| 1.5 | 0.0374038 | 0.257741 | 0.0552822 |

All three requested pairs return. The solves take 67.90 seconds together and
peak at 0.757 GB. Independent occupation actions give residuals below 9.92e-9
for all nine vectors, and density-spread differences below 3.61e-16. A cold
SciPy ARPACK calculation at `z=1` agrees within 1.67e-13 in energy and 1.09e-8
in the selected subspace. This receiving takes 12.08 seconds, peaking at
0.930 GB; its sparse reference matrices are temporary verification workspace,
not production Hamiltonians or retained files.

There is nevertheless an algebraic obstruction. If `X` translates by one
cell around the two-cell direction, then `X D0 X†=D1`, and the represented
Hamiltonians satisfy `H(4-z)=X H(z) X†`. Five independent actual-size sparse
operator comparisons give exactly zero discrepancy. Both the initial and
integer-midpoint selected pairs carry `X=I`: the deviations from a scalar
are below 7.14e-16, with leakage below 9.08e-9 at the retained state precision.
These endpoint frames are reused and independently checked, not recomputed.

This gives a direct calculation-level conclusion. If `U` is the geometric
transport of an isolated selected space along the first half, transport along
the second half is `X U† X†`. The full loop restricts to
`X0 U† X1† U`; scalar endpoint representations make its relative holonomy
trivial. If isolation fails, there is instead no qualified ground-space loop.
Thus either possibility prevents this candidate from supplying the desired
nontrivial relative T. A full loop or finer mesh is not run. This conclusion
concerns this path and geometry, not the initial phase or its useful S/action
evidence. Non-retracing alone is not sufficient.

### Three-cell cycle at unchanged Hilbert dimension

The next comparison uses the already studied rectangular 4-by-3 HCB torus.
The determinant-one coordinate change `old(x,y)=(-v,u)` gives marked periods
`(3,0),(0,4)` with the same 24 physical sites and number sector. A twist changes
the second period's first component from zero to three. Complete small ED
checks the exact coordinate covariance and eight path matrices. None of the
three cell translations relates the selected forward/reverse test points as
in the two-cell obstruction.

| Local progress z | Selected-pair width | Gap to third level | Maximum onsite-density spread |
| --- | ---: | ---: | ---: |
| 1.5, local first-step midpoint | 0.0908188 | 0.215433 | 0.112992 |
| 3.0, first integer shear | 0.00209356 | 0.532619 | 0.0150997 |

Both native three-pair solves return, in 70.62 seconds with a 0.722 GB peak.
Independent raw-bond construction and cold ARPACK calculations agree within
3.82e-13 in energy and 7.28e-9 in the selected subspaces. The original initial
frame is reused after the explicit coordinate permutation; its independent
residuals remain below 3.38e-9. Receiving takes 13.68 seconds and 0.726 GB.

This removes the proved two-cell obstruction, without establishing modular
applicability. A complete geometric loop with half-anchor steps reuses those
frames and the initial state. All 17 interior points return the three requested
pairs. The smallest sampled exterior separation is 0.101559 at `z=5`; there the
pair width is 0.0746767, or 73.5% of that separation. The largest sampled onsite
density spread is 0.140017. These are physical limitations of the finite path,
not failed eigensolver residual checks. Sampling does not prove isolation
between points.

An experiment-only coordinate-metadata mistake interrupts the first attempt
before transport: the initial vector entries have been correctly permuted,
but the writer retains the old factor identifiers. The existing basis check
rejects their reuse. The corrected writer uses the destination Hamiltonian's
basis; the vector entries are identical and independent action residuals remain
below 3.38e-9. The corrected archive has a distinct filename. The interrupted
attempt's two completed new spectra are reused without recalculation. This
requires no production compatibility path or relaxed numerical check.

The resumed loop takes 291.58 seconds with a 0.816 GB peak, following a
45.34-second interrupted attempt. Independent raw-occupation receiving checks
all 53 distinct retained columns (55 evaluations with the repeated endpoint)
and their local-density spreads. Its largest residual
is 9.999e-9. A cold four-pair ARPACK solve at the smallest sampled exterior
separation agrees within 4.62e-14 in energy and 8.34e-9 in the selected
subspace. Reopened links match exactly; a Hermitian inverse-root polar product,
independent basis gauges and reversal agree within 1.51e-15. Receiving takes
14.40 seconds and 0.857 GB. Thus the measured loop is a correctly computed
finite geometric transport, not yet qualified modular T.

The same retained frames also supply an integer-step mesh. Relative eigenphase
separation changes from 2.981227 to 2.799827 radians on halving the step; the
matrix Frobenius difference is 0.157590. The half-step mesh's weakest link has
singular value 0.183009. A single quarter-step refinement addresses this
discretization question, reusing every previously computed point. Neither the
phase nor its agreement with a desired spin is used to choose the path.

The pre-existing MES cut winding old `a2` is the one corresponding to the
declared twist. Its coefficients remain unchanged by the passive site
permutation. The finite MES Gram has off-diagonal magnitude 0.0104573; it is
not silently replaced by identity. In those normalized rays the half-step
transport has same-ray absolute overlaps 0.996722 and 0.995155, with orthogonal
ray distances 0.0808981 and 0.0983137. The physical overlaps `C† W C` and
coordinate action `C^-1 W C` are retained separately. These diagnostics show
approximately ray-preserving finite transport; they do not identify its
eigenphases with topological spins or establish a large-size limit.

### Quarter-step result and the remaining physical boundary

Eighteen additional native solves complete the 37-point quarter-step loop;
all 35 interior points, including reused ones, have three returned pairs.
This command takes 410.48 seconds and peaks at 0.912 GB. The relative eigenphase
separation is 2.801169 radians, changing by 0.00134122 from the half-step result.
The full matrix changes by 0.0233967 in Frobenius norm and the weakest link
singular value increases to 0.301966. Two agreeing eigenphase separations do
not establish an extrapolated matrix or the path's physical interpretation.

| Anchor step | Relative eigenphase separation (radians) | Smallest link singular value | How computed |
| --- | ---: | ---: | --- |
| 1 | 2.981227 | not separately recorded | Subsample the half-step frames; no new solve |
| 1/2 | 2.799827 | 0.183009 | Complete coarse loop |
| 1/4 | 2.801169 | 0.301966 | Reuse all preceding frames and add 18 points |

The additional points expose physical information hidden by coarse sampling.
At `z=0.75`, the pair width is 0.154128 and exterior separation 0.102709; the
ratio is 1.50062. The smallest sampled exterior separation becomes 0.0818484
at `z=6.75`. None of these finite positive sampled gaps proves continuous-path
isolation, nor does the large splitting-to-gap ratio alone become a universal
acceptance threshold. It does show that the original well-separated,
locally similar multiplet is substantially distorted along this path.

The quarter-step transport in the original energy coordinates is

```text
[[-0.18409872-0.01591592i,  0.53934535-0.82156006i],
 [ 0.39508031-0.89986993i, -0.11364623-0.14570583i]]
```

In the same preselected MES rays its absolute self-overlaps are 0.995975 and
0.994453, with ray distances 0.0896283 and 0.105177. These are retained finite
results, not orthogonalized or phase-fitted modular data. The remaining
question is whether a deformation implements the topological operation in a
useful low-energy regime; another state-accuracy increase does not answer it.
This candidate is not promoted to a production Dehn-T constructor, and this
bounded experiment does not automatically start a larger size, a finer mesh
or another bond profile. Its limitation neither retracts the initial model's
useful S/physical-action evidence nor refutes intrinsic topological order.

Independent receiving reopens all 107 distinct physical columns (109 evaluations
with the repeated endpoint), checks raw-occupation actions and every recorded
density spread, and repeats a cold four-pair ARPACK solve at `z=6.75`. The
energy discrepancy is 1.03e-13 and selected-subspace discrepancy 8.65e-9; all
physical residuals remain below 1e-8. Reopened links agree exactly, and the
independent transport, frame-gauge and reverse-path checks agree within
2.28e-15. Subsampling exactly recovers the earlier half-step matrix. This
receiving takes 24.63 seconds with a 0.973 GB peak.

No production constructor, numerical tolerance or agent instruction is changed.
The work-unit inputs, experimental source, small references and numerical
receipts are indexed under `WORK/numerical-local-seam-20261015-*/`; arrays stay
on the recorded compute storage. This is developer method research, not an
autonomous-agent qualification or closure of #293/#136.
All nine native commands are terminal, including the preserved metadata-error
attempt and its successful continuation. Eight locally received result records
match their original remote bytes. Original failed/corrected experimental
source revisions match the submitted source hashes. The single retained
compute workspace occupies 0.306 GB; it holds the reviewed states and actual
experimental source for receiving, rather than an output copy per invocation.
No worker or automatic follow-up is left running by this work unit.
