# Covariant physical rotation on an anisotropic interacting model

This bounded developer experiment asks whether an interacting Hamiltonian
without exact microscopic C6 symmetry can retain useful finite rotation-based
modular information through an explicitly identified, gapped parameter path.
It uses the existing ordinary-array transport and MES tools. No production
solver, tolerance, physical gate, research role or execution controller changes.
It is not an autonomous Hamiltonian-to-result study or closure of #293/#136.

The scientific source is `816270195826d71a8cdfb338ba62b710fb16a69a`.
The numerical implementation is unchanged on merged main
`77af3d8753ab34571c2b82c247f990ccd6de6c74`; the intervening numerical difference
is research-help prose. The previously qualified symmetric state is reused,
including an explicit coordinate remapping and a physical residual check.
New experimental scripts and outputs are retained separately from production.

## Physical question and conventions

The input is the interacting honeycomb hard-core-boson lattice contract used
in the existing testset-1 qualification: nearest hopping -1, third-neighbor
hopping 29/50, next-neighbor hopping `-3/5 exp(+-i 2 pi/5)` with the original
oriented bonds. The compact torus has 24 sites, six bosons and period columns
`[[2,-2],[2,4]]`. The fixed-number Hilbert dimension is 134,596.

Let H0 be the symmetric Hamiltonian, D0 the negative hopping sum on the
intracell nearest-neighbor matching, and D2 the corresponding matching displaced
by minus the second primitive vector. With epsilon = 3/20,

```text
A = H0 + epsilon D0
B = H0 + epsilon D2 = R.adjoint A R
direct path: A -> B along the straight coefficient segment
reference path: A -> H0 -> B
endpoint identification: R maps the B coordinates back to A
```

R acts on sites as `A(c) -> B(r c)`, `B(c) -> A(r c + e0)`, with
`r=[[1,1],[-1,0]]`. The physical primitive basis is negatively oriented;
reversing its second period gives the positive oriented cycle action
`[[1,-1],[1,0]]=T*S`, for `S=[[0,-1],[1,0]]` and
`T=[[1,1],[0,1]]`. This is a mixed rotation word, **not a direct Dehn twist**.
The two MES bands have raw-period normals `(0,-1)` and `(-1,0)`, width 1/2
and offset 0.04. The second is the twice-rotated first cut; its full cycle
marking is correspondingly rotated. Since R commutes with R squared, the
same mixed word applies in that marking.

The physical motivation combines the finite rotation/MES extraction of
[Zhu, Sheng and Haldane](https://arxiv.org/abs/1305.2255) with the need for an
explicit deformation, endpoint identification and separation of nonuniversal
contributions in [You and Cheng](https://arxiv.org/abs/1502.03192).
The particular anisotropic interpolation tested here is our experiment;
neither citation independently qualifies it. The reference route carries an
existing symmetric action through a change of Hamiltonian. Agreement with it
is useful, but is not an independent discovery of new modular data.

## Calculations and independent checks

New physical path points request three eigenpairs through the standard native
GD route, with the maintained absolute residual target 1e-8. The selected
transport space contains the lowest two returned columns; the third is exterior
spectral evidence. All computations use complex128/float64. The endpoint B
frame is obtained by the exact physical inverse rotation of A, not counted as
another independent solve. Four-interval and eight-interval paths reuse all
common point states and the unchanged MES calculations.

Chronological links are `Q[j+1].adjoint Q[j]`; the endpoint overlap is
`Q[0].adjoint R Q[-1]`. The existing transport tool takes their polar factors
and leaves endpoint loss untouched. It accumulates no dynamical phase and
does not repair the final matrix. Each MES search uses 24 starts and a fixed
recorded seed. Both vacuum-column hypotheses are retained without choosing
the result nearest the evaluator's theoretical expectation.

Small full-ED controls independently assemble the eight-site, two-boson
Hamiltonians, compare all matrix elements at five path points, and test
endpoint covariance, frame-gauge changes and reverse transport. The largest
matrix difference is 1.539e-15; gauge and reverse-path differences are below
1.4e-15. Ten independent full-tensor partial-trace controls check the local
two-site channel calculation within 4.45e-16. An integer cycle calculation
checks the oriented word and the relation between the two cuts.

Large-state receiving separately reconstructs physical sparse actions from
bit occupations and the finite lattice contract, checks saved residuals and
local observables, compares one cold standard ARPACK solve, and reconstructs
transport through an independent small-matrix eigendecomposition. Direct
charge-block reduced density matrices check MES entropies, tangent gradients
and curvatures. Complete nearest-neighbor two-site channels supplement the
single-site density check: equal single-site densities alone are insufficient.

## Finite results

The experiment and independent receiving are complete. The selected physical
deformation supplies useful **conditional finite rotation-based S/T** even
though A itself lacks the microscopic symmetry. This is a positive method
control beyond merely passing transport arithmetic. It remains a mixed-word
route, not the direct Dehn-twist capability requested by #293.

| Observation | Result |
| --- | ---: |
| Largest sampled low-pair width | 0.047889107 |
| Smallest sampled separation above the pair | 0.519034496 |
| Largest width / exterior-separation ratio | 0.092265749 |
| Direct-path smallest adjacent overlap singular value, 8 intervals | 0.998325277 |
| Reference-path smallest adjacent overlap singular value | 0.999180796 |
| Direct matrix change, 4 to 8 intervals, Frobenius norm | 9.98343e-5 |
| Reference matrix change, 4 to 8 intervals | 8.15384e-6 |
| Direct versus reference matrix difference, 8 intervals | 0.014312015 |
| Raw microscopic rotation leakage from the A low pair | 0.476118646 |

The direct geometric eigenangles are `(-2.10470451, 0.00312074)` radians;
the reference angles are `(-2.09439510, approximately 0)`. The reference
eigenangles inherit the symmetric action by construction, not a second
independent discovery. The residual path dependence is much larger than
the measured mesh change. Further mesh refinement is not the next useful
scientific step.

There is also a simple between-sample isolation check. Each perturbing matching
has norm at most six in this six-particle sector, hence
`norm(D0-D2) <= 12`. Weyl's eigenvalue bound and distance to the nearest
eight-interval sample give an exterior-gap lower estimate
`0.519034496 - 12*(3/20)/8 = 0.294034496` on the direct segment. This is
conditional on the numerically sampled lowest-state ordering, not an exact
spectral certificate or a proof of topological order. It addresses an
unsampled gap closing, separately from small link errors. The radial route
has the smaller one-matching coefficient bound.

Single-site projected densities are scalar within roughly 6e-10. The complete
two-site channels are **not** exactly scalar. Their largest trace-distance
upper bound is 0.0130984 at H0, 0.0277773 at A and 0.0370064 at the direct
midpoint. At that midpoint the tested extremizing ray pair attains 0.0302019.
Thus the local finite distinction is real, modest on this control, and
preserved. These are two-site observations, not all-region indistinguishability
or a new physical acceptance cutoff.

The independent two-cut overlap of A, after row/column-zero phase fixing, is

```text
[[ 0.69544366,  0.68389951],
 [ 0.71084374, -0.73646017 + 0.03483948 i]].
```

The first-cut, direct-path mixed-word extraction with vacuum column zero gives

```text
S = [[ 0.70959013,  0.69666451],
     [ 0.69666451, -0.72460821 - 0.03103666 i]]
relative_T = diag(1, 0.00797008 - 0.99996824 i).
```

The ordered two-cut overlap and an active physical action have their respective
bra/ket and cycle conventions; their small imaginary defects are not silently
conjugated to improve agreement. Neither overlap matrix is unitarized.
The finite two-cut magnitudes retain the familiar near-1/sqrt(2) structure.
All vacuum and cut branches of the anisotropic mixed-word extraction are:

| Cut normal | Path | Non-vacuum spin, vacuum column 0 | Non-vacuum spin, vacuum column 1 |
| --- | --- | --- | --- |
| (0,-1) | direct | 0.00797008 - 0.99996824 i | 0.09344596 + 0.99562435 i |
| (0,-1) | through H0 | -0.01852499 - 0.99982840 i | 0.06818494 + 0.99767270 i |
| (-1,0) | direct | -0.08139076 - 0.99668227 i | 0.16251359 + 0.98670631 i |
| (-1,0) | through H0 | -0.09173376 - 0.99578357 i | 0.15253292 + 0.98829839 i |

The unperturbed first-cut branches are respectively
`-0.06462509 - 0.99790961 i` and `0.05438909 + 0.99851982 i`.
These observations support semion-type conditional relative-spin information
under the stated rotation/MES interpretation; they do not select a unique
vacuum/chirality branch, framing phase, central charge or complete TQFT.
The phase estimator has unit modulus by definition, not because a unit-modulus
test establishes the physical premise. Its S magnitudes and original raw
action remain available. In particular, the **leaky raw rotation** also gives
an attractive value `-0.04692945 - 0.99889821 i` on the first branch;
proximity to a theoretical spin cannot replace the physical action checks.

## Receiving, cost and disposition

All 47 distinct physical columns in 16 frames pass independent sparse-action
residual checks; the maximum residual is 9.956052e-9. At the smallest sampled
gap, an independent cold ARPACK calculation of four lowest states agrees in
the three returned energies within 4.832e-13, and in the two-state span within
5.969e-9. The independently reconstructed endpoint covariance error is zero
for the represented sparse matrices. The transport matrix differs by
8.618e-16 from the producer.

Direct reduced-density-matrix calculations receive all eight selected MES
rays within 1.333e-15 in Renyi-2 entropy. Finite-difference tangent gradients
are below 6.2e-9 in norm; tangent curvatures range from 3.5140 to 3.8129 at
step 2e-4. The finite MES Gram off-diagonal magnitudes remain approximately
0.0210 at H0 and 0.0155/0.0505 on the two anisotropic cuts. They are recorded,
not whitened away or treated as an automatic physical rejection.

| Sequential command | Observed program time | Observed process peak, decimal GB |
| --- | ---: | ---: |
| Initial path points and MES | 318.091 s | 0.831 |
| Added half-step points; reuse previous points and MES | 379.517 s | 0.841 |
| Independent large-state receiving | 25.560 s | 1.014 |

All three actual PBS commands are terminal with exit zero. Heavy calculations
ran on a compute node with per-job native-library thread configuration; only
the tiny complete-ED/channel controls and small-matrix summaries ran locally.
The independent receiver's temporary sparse matrices are references, not a
replacement for the production matrix-free Hamiltonian. No native algorithm
or numerical target was relaxed and no new controller was introduced.

The bounded outcome is therefore a useful physical-action extension and its
remaining finite uncertainty, not a claim that #293 or release #136 is done.
A direct Dehn path still requires a different justified construction and
its boundary/finite-geometry qualifications. General-role use and actual
downstream receiving of this new example also remain distinct from these
developer controls. Existing independent S and previously qualified intrinsic
order judgments are not retracted because this experiment has those limits.

## Retention

The local work unit is `WORK/numerical-covariant-action-20261015-9fg1wo2c`.
Original scientific states remain in one compute workspace; local receiving
copies contain small JSON results. Private submission records are not public
scientific interfaces. The exact first producer, refined producer, independent
receiver, lattice input, original result and refinement result are retained
with their content hashes in `bindings.json`. The 34 retained result/state
files occupy 120,635,820 bytes in one scientific owner. The receiver does not
persist its temporary sparse Hamiltonians. No new agent campaign is launched.
