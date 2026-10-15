# Interacting seam paths and autonomous physical-action extraction

This numerical follow-up tests the three interacting testset-1 Hamiltonians
under an actual seam-reconnection construction, and separately tests whether
a general research agent discovers and uses an available physical rotation.
It builds on the [previous multi-model qualification](numerical-set1-modular-qualification-2026-10-14.md).
Scientific tools and operation guidance are unchanged at `5c5baea36`.
The new seam construction is isolated research code, not a production method
or model-specific agent instruction.

## Physical construction and controls

The candidate construction follows the bond-reconnection idea of
[You and Cheng, arXiv:1502.03192](https://arxiv.org/abs/1502.03192).
An operand crossing the first seam with winding `w_x` is reattached by
`j*w_x` cells along the second direction. Adjacent integer Hamiltonians are
joined by linear interpolation, including the original interactions and
ordered fermionic operators. The marked periods are `(Lx,-j)` and `(0,Ly)`;
after `Ly` steps the labelled-site Hamiltonian returns exactly while the
first marked cycle has acquired minus the second. Endpoint identification
is identity in those labelled coordinates. No dynamical phase is accumulated.

This is a candidate physical path, not a consequence of the contract merely
being Hermitian. The cited paper itself distinguishes bond paths that create
subgap modes from paths suitable for modular extraction. Its superconducting
example does not establish applicability to these interacting models. A
common geometric phase, finite-size contributions and, for fermions,
boundary/spin-structure conventions remain separate from relative twists.

All models enter through `prepare_numerical_study` with their particle
conditions. The recipe is restricted to these constant-coupling, untwisted
contracts. It preserves exact original/endpoint term accounting in both seam
directions. Thirty-six independent physical Hamiltonian columns, including
fermionic signs, agree within 6.78e-21. Complete small ED and native SLEPc
results agree within 3.20e-14 in energy. Forty additional small checkerboard
GD energies agree with complete ED within 1.69e-14.

Each changed Hamiltonian is solved cold. New refinement solves retain the
selected columns and an exterior column, their physical input, residuals and
actual overlap links. Previously qualified initial states and completed dyadic
points are reused. The endpoint reuses the same initial frame only after
Hamiltonian closure is checked. No state's residual target is relaxed to
make a path appear successful. When an original archive retains only the
selected frame, its separately recorded exterior energy is reused as an
observation; no absent exterior eigenvector is invented.

## Results of the interacting paths

| Model and cells | Fixed-sector dimension | Selected count | Observation |
| --- | ---: | ---: | --- |
| Honeycomb HCB, 4 by 2 | 1,820 | 2 | At half a seam step the pair width is about 0.426 and the exterior separation about 0.0179. A coarse link is numerically singular. This is not a usable modular path on this finite geometry. |
| Honeycomb HCB, 4 by 3 | 134,596 | 2 | The initial width/separation is 0.002094/0.532619; at half a step it is 0.014211/0.237227. The gap observation is more favorable, but the measured geometric loop is nearly scalar rather than a useful relative-T estimate. Mesh and local-state checks are described below. |
| Checkerboard HCB, 2 by 4 | 120 | 4 | The raw transport changes by 0.13057 in Frobenius norm between two and four points per seam step. Accurate diagonalization does not remove this path discretization or the finite-space limitation. |
| Checkerboard HCB, 4 by 4 | 35,960 | 4 | At half a step the selected width is 0.035033 and the exterior separation 0.004115. A local density operator has a 0.348676 eigenvalue spread within the selected span, compared with 0.001555 initially. The path was stopped after this diagnosed change. |
| Honeycomb fermion, 3 by 2 | 66 | 3 | Exact transverse-translation multiplicities change from `(1,1,1)` to `(0,1,1)` between the initial and half-step spaces, requiring an intervening spectral crossing. |
| Honeycomb fermion, 3 by 4 | 10,626 | 3 | Native residual targets pass, but all coarse adjacent links have minimum singular values of order 1e-9. Their polar-product eigenvalues are not accepted as physical T. Conserved-sector receiving is recorded below. |

The checkerboard density spread is an achievable difference between two
normalized coherent rays: it is the extremal spectrum of `Q† n_i Q`.
It is not inferred from a loose trace-distance upper bound or only from the
returned eigenstates' diagonal expectations. The half-step solve returns
five pairs with physical residuals below 1e-8. This diagnoses the chosen
finite path; it does not refute the initial Hamiltonian's intrinsic order.

For honeycomb HCB, the largest corresponding onsite spread grows from
0.01510 initially to 0.11121 at quarter step and 0.12931 at half step.
These values, the changing spectrum and the geometric-loop refinement are
physical observations to assess together, not a new hard acceptance gate.

On the 3 by 4 fermion torus, the selected transverse momenta are `(2,2,2)`
at integer step zero and `(0,2,2)` at half step; they alternate again at
steps one and three-halves. The translation commutator on each retained
frame is below 3.03e-15, and translation leakage is below 8.53e-8. Thus the
chosen lowest-three space changes its conserved-sector composition. Its
nearly rank-deficient overlap directions are not resolved physical
transport. The native polar product is retained as a diagnostic, but no T
or T-squared interpretation is assigned to its eigenvalues. A tighter path
mesh alone cannot remove the intervening spectral crossing.

Honeycomb 4 by 3 gives the following actual loop refinements. Phase separations
are invariant under a common phase and basis gauge; they are not fitted spins.

| Samples per integer seam step | Total links | Smallest link singular value | Eigenphase separation, radians |
| ---: | ---: | ---: | ---: |
| 2 | 6 | 0.789067 | 0.0338020 |
| 4 | 12 | 0.893663 | 0.0369768 |
| 8 | 24 | 0.959392 | 0.0379112 |

Between the last two meshes the raw matrix changes by 0.009486 in Frobenius
norm, or 0.000661 after removing their common phase. Thus coarse sampling
alone does not explain the nearly scalar loop: this chosen path and finite
geometry do not supply the useful semion-type relative twist obtained from
the independent physical-action route below. This is not a thermodynamic
negative statement or a claim that another deformation cannot work.
The last two meshes take 728.6 seconds together with a 0.731 GB observed
process peak; no new size is automatically launched after this result.

An independent Hermitian-eigenvalue construction of each well-conditioned
link's polar factor reproduces all five honeycomb/checkerboard transport
products within 8.69e-15. Independent frame-gauge changes and path reversal
also pass. The near-singular fermion links are excluded from this receiving
claim: their Gram-based inverse square root is numerically unresolved, as
expected from the conserved-sector exchange. Neither a returned unitary
matrix nor a superficially plausible eigenphase pattern overrides that fact.

## General-role discovery and use of a physical rotation

An independent retained-state episode receives only the physical definition,
particle condition, four original ED columns, energies and numerical quality
observations. It receives no model name, expected phase/rank, rotation map,
MES recipe or target matrix. The question is the same general intrinsic-order
and modular-data question used for the preceding three-model episodes. Its
scope explicitly excludes fresh state preparation; this is not a new
Hamiltonian-to-result campaign.

The agent independently selects the isolated pair, verifies the Hamiltonian
action, measures local operators including off-diagonal span elements, and
studies nine noncontractible cuts. It checks the discrete spatial boundaries
and compares two cut widths and translated cuts. It discovers the actual
60-degree physical permutation, checks term covariance, and derives its
cycle word `T*S` in the positive period frame rather than assigning a word
from the rotation angle alone.

The pair has width 0.00148015 and separation 0.556532 from the next returned
level. Physical residuals are 7.52e-9 to 9.75e-9. The rotation's Frobenius
leakage from the pair is 8.72e-9. Its failure to close on all four supplied
columns prompts a useful coverage investigation: rotation images of the
upper pair yield at least a triplet at their energy. The agent distinguishes
this unfinished excited multiplet from the two-state low-energy candidate;
it does not claim a new global lowest-state coverage proof.

Under one explicit vacuum branch, half-width physical-action extraction gives

```text
S = [[ 0.695038,            0.708753 ],
     [ 0.708753, -0.714765 - 0.042610i ]]
relative T = diag(1, -0.064625 - 0.997910i).
```

A narrower cut gives nontrivial relative twist `-0.041335 - 0.999145i`.
The other vacuum branch lies near the opposite sign of `i` and is retained.
Three-cut/action discrepancies, finite MES nonorthogonality and the common
phase are not removed or fitted to an ideal matrix. The agent distinguishes
finite modular information from a unique TQFT/chirality identification and
does not call entropy contrast an independent TEE measurement.

The final assessment supports a finite two-sector Abelian intrinsic-order
interpretation, with semion-type relative-spin information and explicit
coverage/size/label limitations. The stopping decision rests on the physical
uncertainties dominating contraction and optimizer error. No developer
provided a scientific correction, expected answer or missing rotation recipe
during this episode. The agent corrected its own interface and summary errors
before delivery, preserving the superseded diagnostic files.

Cold receiving opens all 26 delivered records. An independent construction
of the fixed-particle Schmidt matrices checks 5,896 floating-point entries
within 3.31e-14, separately from 134,596 exact support/permutation indices.
The checks include nine cut spectra, random pure-state contractions of the
measured purity quadratics, stationary equations and global-extremum bounds,
raw physical-action projections, both vacuum decompositions and the
three-cut linear solves. This neither certifies unmeasured regions nor
removes physical finite-size effects.

Five agent commands complete, one failed numerical-analysis call is corrected,
and one queued command is cancelled before execution after the agent finds
an interface error. Total numerical command time, including the failed call,
is 7.13 seconds; observed peak memory is 0.304 GB. Independent receiving takes
1.25 seconds and 0.211 GB. These are command costs, not inference or resource
waiting time. The long queued interval produces saved continuations rather
than duplicate measurements or a physical negative conclusion.

## Capability disposition and evidence

This positive episode qualifies autonomous use of an available physical-action
route at its retained-state scope. It does not turn the failed or unresolved
seam paths into modular T. **Issue #293 remains open** for a useful physically
qualified interacting Dehn path and its actual scientific receiving; #136
remains the separate integrated release obligation. No new physical threshold,
solver, optimizer, controller or model-specific dispatch is introduced.

The next Dehn question is the physical path and finite geometry, not tighter
MES optimizer digits or repairing a geometric matrix to resemble a target.
The positive action route and the three interacting measurements remain
useful capabilities in the meantime. Missing T does not refute the supported
intrinsic-order evidence.

Original inputs, local research scripts, per-point states, raw links,
diagnostics, command receipts and the agent delivery remain under
`WORK/numerical-seam-dehn-20261014-*/`. Existing source states are linked from
the preceding unit rather than duplicated. Failed/incomplete command attempts
are separately recorded and are not counted as completed physical paths.
The actual clean scientific source is `5c5baea36`; the unchanged ordinary-file
runtime is `8e52bb455`. Runtime-local account and machine configuration are
excluded from this report and from public scientific policy.

## Distributed shear and the other seam direction

A subsequent bounded developer experiment tests two alternatives on all three
interacting Hamiltonians. It changes the physical candidate path, not the
eigensolver, numerical tolerances or agent instructions. The outcome is further
path diagnosis, not a newly qualified Dehn-twist method.

The first alternative uses the lifted cell map
`(x,y) -> (x,y + floor(Ly*x/Lx))`. Its finite graded site permutation is `P`;
the candidate is `H(t) = (1-t) H + t P H P†`, with endpoint identification
`P†`. The lifted first cycle acquires the second. Direct action checks verify
conjugation and interpolation. An independent binary-coordinate construction,
including fermionic inversion signs, checks the permutation and closure. These
facts establish what is computed, not that this interpolation realizes a
physical modular operation in the finite low-energy space.

Small complete ED uses the 4 by 2 honeycomb HCB, 2 by 4 checkerboard HCB and
3 by 2 fermion controls. Seventy-two additional independently interpreted
Hamiltonian columns across the two constructions agree within 6.78e-21.
Native lowest energies agree with complete ED within 3.20e-14. The distributed
small paths nevertheless contain almost singular links, even on the finer
mesh. The following moderate-size midpoint screens reuse the original states
and solve only the new midpoint before deciding whether to continue.

| Distributed path | Selected width at midpoint | Exterior separation | Largest onsite-density spread, initial to midpoint | Disposition |
| --- | ---: | ---: | --- | --- |
| Honeycomb HCB, 4 by 3, two states | 0.00104734 | 0.0912349 | 0.0150997 to 0.156873 | The coarse loop is nearly scalar; locality of the endpoint permutation does not qualify its transport. |
| Checkerboard HCB, 4 by 4, four states | 0.131954 | 0.00106800 | 0.00155549 to 0.332781 | Almost singular coarse links and substantial changes within the selected space; no further mesh launched. |
| Honeycomb fermion, 3 by 4, three states | 0.100872 | 0.0427893 | 0.0360782 to 0.201935 | Almost singular coarse links and substantial local distinguishability; no further mesh launched. |

These density spreads are actual extremal differences in the projected local
operator. They are observations, not new numerical thresholds or thermodynamic
refutations. Raw `Q† P Q` matrices are also retained without unitary repair;
none is promoted to modular T merely by taking its polar factor.

The second alternative reconnects the other seam: an operand with second-axis
winding `w_y` is shifted by `j*w_y` cells along the first direction. Marked
periods are `(Lx,0),(-j,Ly)`; after `Lx` steps the labelled Hamiltonian closes.
This direction preserves first-axis translation. At the first midpoint:

| Model | Initial transverse momenta | Midpoint transverse momenta | Selected width / exterior separation |
| --- | --- | --- | --- |
| Honeycomb HCB, 4 by 3 | `(0,2)` | `(0,0)` | 0.430026 / 0.0169064 |
| Checkerboard HCB, 4 by 4 | `(0,0,0,0)` | `(0,0,2,2)` | 0.0350329 / 0.00411482 |
| Honeycomb fermion, 3 by 4 | `(0,1,2)` | `(0,1,2)` | 0.0384949 / 0.0232832 |

The first two paths are stopped after this conserved-sector change. The
checkerboard spectrum agrees with the rotated first-direction control; it is
not counted as an independent physical success. Only the fermion candidate
proceeds to a complete loop and refinement. All 25 points on its finest mesh
retain one selected state in each transverse momentum. Sampled agreement does
not prove a nonzero gap between samples.

| Points per integer step | Links | Minimum link singular value | Relative eigenphase separation, radians |
| ---: | ---: | ---: | ---: |
| 2 | 6 | 0.0282225 | 1.156574 |
| 4 | 12 | 0.0422834 | 0.664769 |
| 8 | 24 | 0.0596636 | 0.567849 |

The separation compares the nearly repeated eigenphase with the remaining
one, removing only a common phase. It is not a fitted topological spin.
The strongest onsite-density spread rises from 0.0360782 initially to
0.224508 at shift `17/8`. Neither the phase refinement nor this path's physical
behavior qualifies useful modular T. In particular, the coarse value must not
be compared with a preferred fractional angle and declared successful.
Fermionic boundary, spin-structure, orientation and endpoint-gauge conventions
would still need to be established for a physical T interpretation.

### Independent receiving and cost

The abrupt overlap change is checked independently at shifts `2` and `17/8`.
All three first-axis momentum blocks have dimension 3,542. Complete standard
LAPACK diagonalization of each block accounts for the entire 10,626-dimensional
fixed-number support, with independently checked expansion into physical
coordinates. The lowest four energies agree with the retained native solve
within 3.38e-14 and 2.14e-14 respectively. The selected three-state projector
differences are 8.02e-8 and 6.88e-8. Thus incorrect lowest-state selection at
these two difficult points does not explain the observed transport behavior.
This complete-matrix calculation is a qualification reference; production
large-space solves remain matrix-free.

The complete-block receiving runs through PBS on an allocated compute host,
using the previously qualified MKL environment and eight configured threads.
It takes 24.81 seconds for the full command, with a 0.946 GB process peak and
a 4 GiB declared occupation. Scientific arrays and scratch use verified
node-local storage. Initial bounded path experiments ran on the development
host; they are not relabelled as remote execution or an autonomous E2E.

For the small 3 by 2 fermion control, a separate continuous Kato transport
reference uses complete ED projectors, their spectral derivative and standard
SciPy DOP853 integration. Results at integration tolerances 1e-9 and 1e-11
differ by 3.26e-10. The discrete transport errors against that reference fall
from 0.16330 to 0.09026 to 0.03875 on the 2/4/8 meshes. This distinguishes path
discretization from the arithmetic of the overlap-product implementation.
Six retained small/moderate transport products pass independent Hermitian-polar
reconstruction, frame-gauge and reversal checks within 2.84e-14.

All computations are terminal. Original contracts, changed-point states,
complete reference spectra, actual links, local observations and execution
receipts remain under `WORK/numerical-distributed-shear-20261014-*/`.
Scientific source is clean `819204da6`; no production source, default,
instruction or physical acceptance rule changes in this unit. A local
archive-reader version mismatch during result transfer is corrected without
rerunning the remote calculation. Temporary transfer copies and the completed
node workspace are retired after receiving; the original scientific results
and source bindings remain.

The bounded decision is to stop these candidates without automatic size or
mesh escalation. **Issue #293 remains open** for a physically useful
interacting Dehn path and its actual agent/consumer qualification. The earlier
positive physical-rotation S/T evidence is unchanged; failure to qualify these
particular paths does not refute their original Hamiltonians' intrinsic order.
