# Entanglement evidence

[Contents](../../../docs/README.md) · [Topological signatures](../../../docs/NUMERICAL_SIMULATIONS.md#topological-signatures)

**An entropy measurement depends on both the state and the partition.** A topological interpretation also requires the right geometry and a check that the low-energy states resolve the relevant sectors.

> [!NOTE]
> An independent measurement of topological entanglement entropy can support a phase assignment. A value inferred from the modular *S* matrix shares the evidence behind *S*.

[Modular data from MES](../../../docs/numerics/modular-data.md) · [Disk partitions on a lattice](../../../docs/numerics/entropy.md)

<details>
<summary><strong>Specify a region and check its winding</strong></summary>

## Regions and state coordinates

**Choose the physical region.** Use the lattice contract's physical geometry and the basis saved with each
state. `Geometry.window(bounds)` samples a half-open box in **cell coordinates**
including basis offsets. The intervals are in cell units, not fractions of
the full torus. For skew primitive vectors the physical box is a parallelogram.
The returned lifted cells permit inspection of the actual positions.
A coordinate seam is harmless; an interval spanning a full periodic direction
is different and appears in `periodic_full_axes`. On an open direction,
`open_cell_boundary_axes` describes contact with the reference-cell box,
not a proof about the model's microscopic edge termination.

**Check connectivity.** Inspect sparse or
pinched samples and the relevant unions at the physical scale. Do not silently
use arbitrary interaction bonds as a spatial mesh. A valid small continuum
region may contain too few factors for the intended subtraction.

<a id="check-winding"></a>

**Check winding.** When a justified spatial graph is available,
`geometry.support_components(physical_factors, lifted_edges)` reports its induced
connected components and the exact integer windings of closed graph walks.
Each edge is a pair of physical `(cell, basis_name)` endpoints **before** periodic
reduction; retaining those images distinguishes a seam-crossing edge from a
closed winding cycle. Pass the region, complement or relevant union explicitly.
The returned winding basis is unoriented. A graph with no periodic winding can
still surround a local hole or have a pinch, so these facts are not a disk/annulus
certificate or a physical-width criterion. The operation neither constructs a
mesh from H nor accepts/refuses an entropy measurement. See its function help
for endpoint conventions. The [winding check report](../../../docs/reports/numerical-support-winding-2026-10-18.md) describes the implementation and tests.

**Map sites to the current state order.** The basis determines the indices for the selected sites.

```python
window = geometry.window(bounds)
physical = [geometry.factors[i] for i in window["factor_indices"]]
region = basis.indices(physical)
```

Region and factor-permutation arguments accept Python and NumPy integer
scalars. Convert a Boolean selection mask to indices (for example with
`np.flatnonzero`); masks and floating-point coordinates are not factor indices.
Regions denote sets; permutation arguments retain their supplied order.

Keep the bounds, physical factors and relevant unions with the measurement.
For example a rectangle split into lower-left A, lower-right B and upper C
has the KP boundary arrangement before sampling. Translate or enlarge it
within the sample when that tests a material finite-region uncertainty.
A rectangular LW annulus instead has opposing A/C pieces and two separated
connecting B pieces; its hole and all components must survive sampling.
A torus band supplied by `geometry.torus_band` has two winding boundaries.
Neither an ordinary interval along a tensor chain nor every torus band is
a contractible physical disk.

</details>

<details>
<summary><strong>Select an entropy measure</strong></summary>

## What each method measures

| Construction | Required information | Conditional interpretation |
| --- | --- | --- |
| KP disk partition | von Neumann entropies of A, B, C and their unions with the disk boundary arrangement | Signed finite subtraction; a controlled bulk-region regime can approach log(D). |
| LW annulus | AB, BC, disconnected B and ABC, with separated connecting pieces and an actual hole | Half the signed entropy combination approaches log(D) in its applicable bulk regime. |
| Cylinder intercept | Matched bulk state/sector, several circumferences and justified boundary contribution | For one entanglement boundary, S_a(L) = alpha L - log(D/d_a) plus finite corrections. Changing only cylinder length is not this width fit. |
| Torus entropy contrast | Renyi-2 minimum **and maximum** in the same candidate span on the same noncontractible cut | For a complete Abelian topological MES space with the appropriate common boundary contribution, the contrast approaches log(q). It is not the single-disk log(D). |

KP and LW can use a bulk patch on a torus or in a finite cylinder's interior.
A physical open edge and its boundary condition are separate contributions.
Record signed finite values, component entropies, state choice, region size
and boundary count. Do not force a microscopic value to be positive or to
equal a theoretical constant. These premises follow the constructions of
[Kitaev–Preskill](https://arxiv.org/abs/hep-th/0510092) and
[Levin–Wen](https://arxiv.org/abs/cond-mat/0510613).

[Illustrated disk construction and entropy formula](../../../docs/numerics/entropy.md)

The torus Rényi-2 contrast used by
[Zhu–Sheng–Haldane](https://arxiv.org/abs/1305.2255) compares coherent
superpositions, not the classical entropy of an equal mixture. Finding MES
minima alone does not find the maximum. Keep the measured extrema and their
search/cut sensitivity; no universal formula converts arbitrary non-Abelian
or incomplete-subspace contrasts to D. Even two locally distinguishable
ferromagnetic product rays span a space with contrast log(2). Thus the contrast
needs independent evidence about the low-energy manifold and its origin.
D inferred from S is also useful, but is not independent entropy evidence.

</details>

<details>
<summary><strong>Evaluate entropy and choose the MES objective</strong></summary>

## ED and native MPS calculations

For **ED**, `vectors.entropy` gives von Neumann and Renyi-2 entropies of explicit
graded cuts. `vectors.schmidt_blocks` can supply coefficients for a scoped
observable calculation with standard numerical routines; no new state solve
is needed to form a coherent ray in the supplied span. Optimization returns
candidates and diagnostics, not a proof of a global extremum or MES completeness.

For **MPS**, `mps.entropy(..., n=1)` and `n=2` are distinct native measurements.
Keep states canonically prepared and use the documented segment/segment2/bond
or swap path. Inspect the actual swap truncation and refine it when needed.
**Check convergence again after reordering the sites for a new cut.**
Check constituent entropies as well as their subtraction: errors can cancel
in the final number. Reuse an existing suitable state; changing a region
alone does not require rerunning DMRG.

Useful finite evidence need not reach a thermodynamic theorem. Decide whether
another region, width, state refinement or method could distinguish the
remaining physical explanations. An unresolved entropy constant does not
erase other positive evidence of intrinsic order, and agreement with an
entropy constant does not establish order by itself.

## Choosing the MES entropy objective

Both `mes.minimize_entropy` and `mps_mes.minimize_entropy` support two objectives.

| Parameter | Entropy |
| --- | --- |
| `n=2` (default) | **Second Rényi entropy** |
| `n=1` | **von Neumann entropy** |

Fixed-state entropy measurements
do not change the objective of a completed search. An entropy-order comparison
can be useful when finite candidate rays remain consequentially ambiguous or
when reproducing a stated method. It is not a mandatory second search or an
automatic response to a nonzero S1 slope at an S2 minimum.

Hold the physical span, cuts and state precision fixed to isolate entropy
order; reuse selected starting rays through `initial` when useful. Compare
actual independent rays, native numerical diagnostics and downstream raw
overlaps. Lower entropy or a more unitary overlap alone does not establish
better modular physics. Distinct starts can converge to one ray; that is not
a complete MES basis or evidence that another minimum cannot exist.
Search in an orthogonal complement is a separately chosen constraint, not a
consequence of selecting S1 and not a post-processing repair of measured rays.

For independent nonorthogonal frames A and B spanning the same space, their raw overlap
X = B†A obeys X†G_B⁻¹X = G_A, with G_A = A†A and G_B = B†B. Ordinary
X†X−I is therefore not a separate subspace-leakage measurement. Retain the raw
Grams and overlaps; this coordinate identity neither orthogonalizes physical
MES nor establishes modular applicability. Use direct projection residuals
when available to distinguish actual loss from nonorthogonal coordinates.

Regions related by an exact state/subspace symmetry and region complement can
give equivalent entropy and MES information. Such comparisons can check the
implementation without independently testing another physical width or
inequivalent cut. Establish the relevant symmetry on the selected states before
claiming this equivalence; a lattice symmetry alone does not settle it.

Decide whether more starts, another cut, better states or a targeted S1
comparison can resolve the remaining question. If current evidence already
supports the scoped physical conclusion, or the uncertainty lies elsewhere,
further entropy-order comparison may be uninformative. Greater physical value
can justify greater computation. S1 MPS searches prepare charge-resolved Schmidt
coefficient blocks once and perform SVDs at each evaluation; S2 reuses a smaller
quartic purity cache. Compare complete preparation and search cost, amortizing
preparation only when actually reused. These
observations supply research choices, not a time limit, physical threshold
or automatic method selector.

</details>

<details>
<summary><strong>Map the cuts to the numerical basis</strong></summary>

## Physical coordinates in numerical calls

Select a physical region using the contract's positions and boundaries; then
use `region = basis.indices(physical_factors)`, where each factor is
`(cell_coordinates, basis_site_name)`. ED and MPS use this same lookup. The
basis saved with a state defines its current chain order. After a measurement
rearrangement, use `ordered_basis.indices(physical_factors)` instead of reusing
the old integers. For a contract `geometry.torus_band(...)` result, retain
`[geometry.factors[i] for i in band['factor_indices']]` as the physical selection.
This lookup does not decide whether the region is suitable for TEE or MES.
For lifted rectangular patches, `geometry.window(bounds)` includes basis
offsets and reports full-period identifications and open-cell-box contact.
Choose a [region](#regions-and-state-coordinates) and an [entropy measure](#what-each-method-measures) appropriate to the physical question.

</details>

<details>
<summary><strong>Interpret overlaps and compare cuts</strong></summary>

## Conditional modular routes

See the [MES overlap diagram and the two- and three-cut methods](../../../docs/numerics/modular-data.md#mes-overlaps) for the overlap conventions.

- **Two cuts.** The phase-fixed overlap depends on the cut orientations, label assignments and choice of Abelian reference states.
- **Three cuts.** With three suitable cycles and their explicit assumptions, `modular.s_from_three_cuts` combines the three measured cross-overlap matrices.

See `help(modular)` and the extraction functions for conventions and limitations.
These built-in formulas are not an exhaustive list of extraction methods. MES
is required by these cut-based formulas, not by every possible S/T route. Choose
a method for its physical assumptions and feasible measurements. An unavailable
rotation or an unqualified cut excludes that route, not the observable in
principle; report which route was examined and what remains unmeasured.
**Two-cut overlaps alone cannot determine *T*.** For the physical-action route, the
operation and its applicability are a separate measurement, not a guessed site
permutation.

## Comparing cuts and physical rays

For a cut-width comparison at one physical instance, first distinguish the
same physical operation from a different action or oriented cycle. Use actual
cross-overlaps after aligning physical coordinates; equal array shapes and
coefficient labels do not identify rays. If `A` and `B` are two full frames of
the same span, `G = A.conj().T @ A`, `K = A.conj().T @ B`, and the standard
linear solve `P = scipy.linalg.solve(G, K)` expresses `B = A @ P`. Raw action
matrices then transform as `M_B = P.conj().T @ M_A @ P`. Check the actual span
residual and conditioning before using that equality; for native MPS the
Gram-based squared residual has the cancellation limit described above.
This is a coordinate-consistency check, **not** evidence that the individual
MES rays are stable under changing the cut. For that question inspect normalized
physical ray overlaps, phase/permutation correspondences, ambiguities, and the
remaining complex action differences. Keep the original finite rays and Gram
matrices. Neither a full basis change nor an arbitrary best label match establishes
anyon identification or turns a supplied action into a modular operation.
These are compositions of the existing overlaps and standard linear algebra;
no separate comparison mode or state-solver record is needed.

</details>
