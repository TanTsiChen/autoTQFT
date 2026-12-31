# ED research notes

Use these notes for low-energy and topological questions. They explain physical
choices, not a required experiment list or a phase classifier. The supplied
question determines the study's scope. Numerical defaults live with operations;
their accuracy checks do not decide a phase.

<details>
<summary><strong>Select states, symmetry sectors and sizes</strong></summary>

## Low-energy information and requested states

Iterative ED uses the qualified matrix-free action and standard eigensolver.
Here matrix-free means evaluating the many-body action from local terms and
symmetry coordinates, without assembling or caching a many-body CSR/dense
matrix and wrapping it as an operator. A measured speed opportunity can justify
improving that action; it does not change this representation boundary.
Small complete diagonalization and independent matrix elements qualify a new
implementation or resolve a concrete doubt; every production size does not need
another benchmark. Cold solving is the ordinary ED choice. Explicit expansion
at fixed Hamiltonian can reuse columns; use a fresh cold solve for changed H.

Keep the requested count k, returned count and candidate manifold dimension q
distinct. Check the symmetry sectors relevant to the physical question. Fixed
filling, a charge gap and a neutral excitation gap are different questions.
Residuals check returned pairs, not by themselves the lowest-k energy indices.
Report partial returns and unresolved coverage before interpreting a spectrum.

For levels numbered from zero, retain the candidate width E[q-1]-E[0] and the
exterior separation E[q]-E[q-1]. Consider their errors and size/geometry trends;
one ratio does not select q. Choose an expansion to resolve a window boundary or
a specific competing q, not by automatic doubling. Earlier sizes can motivate
q and a small number of additional levels on the next instance. If only q states
are available, useful conditional measurements remain possible, but that instance
has no measured exterior gap. A later recovery or expansion is a separately
chosen calculation, not an automatic reservation of its cost.

Judge a partial return against the scientific window: an unreturned high level
need not be recovered if the relevant manifold and exterior levels are already
resolved. Conversely, several converged members of a candidate manifold do not
measure its exterior separation. In symmetry-resolved work, compare global
energy ordering and the relevant unexamined sectors, not just each block's
requested count. Do not rerun an irrelevant final level solely to make a native
completion flag positive.

## Symmetry labels of retained states

A solver can return arbitrary combinations inside a degenerate eigenspace. A
retained window may contain only part of that space. The phase of an expectation
value or projected translation is then not necessarily a momentum: rounding it
to the nearest allowed phase does not establish a quantum number. Check the
actual symmetry action, using the [retained-vector operations](ed-operations.md#translation-analysis-of-retained-columns).
Subspace closure and each proposed eigenray's residual answer different questions;
a closed frame need not consist of symmetry eigenrays.

Leave unsupported labels unresolved. Existing symmetry projections can sometimes
extract useful partners from retained vectors without a new eigensolve. Check
their weights, norms and Hamiltonian residuals after normalization. They recover
only components present in those vectors, not all missing low states. A symmetry
label, orthogonality or equal variational mean energies does not establish
eigenstate degeneracy or low-energy coverage.

## Sizes, topology and boundaries

Preserve the bulk interactions, local spaces and intended density when changing
a finite instance. Review small-cell bond identifications. Compare physical
period vectors and shortest noncontractible lengths, including basis offsets;
cell labels alone do not describe a cut or a sample's narrow direction. A
compact or tilted sample can improve information at comparable Hilbert dimension.
Growth at fixed short circumference is not a two-dimensional bulk extrapolation.

Separate changes of shape within one topology from torus (g=1, no boundary),
cylinder (g=0, two boundaries) and disk (g=0, one boundary). Such comparisons
are useful when the boundary Hamiltonian has a justified physical meaning.
Boundary conditions affect degeneracy; a gapless edge can coexist with a bulk
gap. Do not identify an open sample's first excitation with the bulk gap without
examining its origin. Neither sphere construction nor every boundary type is
required for a useful finite assessment.

</details>

<details>
<summary><strong>Interpret the low-energy spectrum</strong></summary>

## Origin of the low-energy structure

A stable exterior gap and shrinking manifold width support a gapped manifold;
they alone do not distinguish topological from symmetry-breaking multiplicity.
Compare topology/boundary behavior and plausible local explanations. For an
orthonormal candidate frame V, inspect the full V† O V for relevant local O,
including off-diagonal entries. Approximate scalar action supports local
indistinguishability; testing a few operators is not a proof for all operators.
This uses numerical states and does not require a commuting-projector model.

Compare the actual observables: ordered local operators, physical factors,
coefficients and normalization. Two-site support or a display label does not
make a probe a Hamiltonian bond. Additional probes are useful; describe their
scope separately, and distinguish repeated measurements from distinct
operators. For refinement or size comparisons, explain which physical terms
correspond; chain indices need their saved physical factor order. Changes in
probe sets or normalization must not masquerade as changes in local
distinguishability. This applies to both ED and MPS observations.

The interpreted lattice already retains this information: `model.terms`
provides each term's `source`, `coefficient` and ordered `operators` (including
adjoints and boundary winding); `model.geometry.factors` maps factor indices to
physical sites, and `model.spaces` defines the local operators. A term's source
locates its definition; it does not prove two differently defined operators
equal. Retain the corresponding definitions with independently chosen probes
and their measured matrices; ordinary scientific records suffice.

Local order can explain a multiplet without explaining all remaining low-energy
structure. Investigate possible coexistence when actual evidence motivates it,
not as an obligatory extra programme. A perturbation or a path toward a simple
limit can distinguish competing explanations when useful. One unique finite
ground state, one changing degeneracy, or absent modular data is not a general
phase verdict. Several consistent finite observations can nevertheless justify
a useful positive or negative physical judgment without a thermodynamic theorem.

</details>

<details>
<summary><strong>Estimate entanglement and modular data</strong></summary>

## Entanglement and modular observations

Choose an observation for the information it adds and its actual incremental
cost. Once low-energy evidence supports a candidate, normally prioritize
reliable MES bases and modular S for characterization. This is not a claim
that S is always cheaper or better conditioned. Independent entropy can be
the more informative practical observation, including for an unresolved
existence question. Neither is a prerequisite for the other.

For MES/S, state the candidate span, physical cuts/cycles and extraction
assumptions. Separate optimizer convergence from finite nonorthogonality or
cut dependence. Preserve raw complex overlaps and alternative label/gauge
branches. Finite unitarity or symmetry defects are observations, not automatic
phase rejection or permission to fit an ideal answer.
Two suitable noncontractible cuts and justified conventions can support an
MES-overlap route without a microscopic rotation symmetry. Use another cut
when it resolves a real ambiguity, not as a mandatory extra calculation.

For an identified S in the usual bosonic UMTC convention, the vacuum row gives
D=1/S[0,0] and d_a=S[0,a]/S[0,0]. Its log(D) predicts a disk entropy constant;
it does not measure one independently. Retain conditional vacuum, orientation
and fermionic/spin conventions where applicable. A finite approximate matrix
still needs a physical interpretation; these formulas are not a classifier.

Choose TEE as independent support or a cross-check when its information
justifies the calculation. Retain the regions, component entropies and signed
KP/LW subtraction. Review contractibility and boundary/region-size dependence.
Microscopic regions can supply a labelled finite diagnostic without an
asymptotic plateau; do not silently call it a universal constant. Further
regions or sizes need a material question they can resolve. Consult the
[entanglement notes](entanglement.md) for disk/annulus subtractions, cylinder
width studies and conditional torus entropy contrasts. They have different
premises and do not measure the same constant. Stop an uninformative refinement
without treating it as negative evidence; investigate a reliable contradiction.

Retain oriented integer cycles in one physical period basis. For the three-cut
relation, check the oriented first pair and the stated third-cycle sum before
combining overlaps; a band and its opposite normal select the same unoriented
direction but do not by themselves fix this convention. Width, displacement
and the number/positions of factors on either side are finite-cut information,
not an automatic quality score. Review them before attributing a large change
in an overlap matrix to state accuracy or ordering more eigenstates.

T extraction depends on the model, finite geometry, boundary conditions and
method; it is not a mandatory successful measurement on every model. For an
operation-based S/T extraction, justify the operation and its action on cycles
and on the selected states. A microscopic rotation is not automatically S or T,
and an arbitrary shear is not a demonstrated Dehn twist. Other methods have
their own assumptions and required data, and need not use MES. Explain whether
the tested route is inapplicable, the available numerical/finite-size evidence
is insufficient, or a needed method is not yet implemented. None establishes
that T is inaccessible by every method. Distinguish conditional relative spins
from a full T with a specified common-phase convention. Missing T can leave
identity unresolved while intrinsic order remains supported; it is not physical
counterevidence.

For a physically justified deforming-Hamiltonian route,
`modular.subspace_parallel_transport` composes chronological overlaps of
orthonormal frames. An open path returns transport between the two endpoint
frames; a closed operation additionally requires its actual endpoint
identification. Its help specifies the bra/ket order. Refine path steps separately from state accuracy and selected-space
coverage; inspect the along-path spectrum and endpoint preservation. Before
solving a full loop, check the represented Hamiltonians as well as marked
cycles: a retraced Hamiltonian path with identity endpoint identification has
trivial holonomy. Refinement cannot repair that construction or a
symmetry-protected crossing of the selected space. The polar
link is part of discrete projector parallel transport, not permission to repair
a raw MES overlap or the endpoint matrix. Matrix convergence alone does not
establish modular T: local gap closures, finite splitting, common nonuniversal
phases and the physical mapping of cycles remain relevant. This modular extraction is
within the intrinsic-order question, unlike a separate response study.

Three-cut overlaps contain phase information beyond S. When their physical
premises hold, `modular.spins_from_three_cuts` uses the retained X21/X31 right
phases to obtain conditional relative spins for explicit Abelian-attachment
and vacuum hypotheses. Consult its help for conventions; assess the supported
branches and cut/refinement dependence without choosing by target agreement.
This does not require a microscopic twist, nor determine its framing phase.

Compare extraction routes in the same frame and orientation. If an active
operation maps `M1` to `M2 = A M1`, the cut overlap `M2† M1` is the adjoint of
`M1† A M1`, not that active projection itself. Match measured ray labels and
phases, and declare the period basis's orientation, before treating conjugate
answers as physical ambiguity. Keep remaining finite defects and unresolved
vacuum hypotheses; this is no permission to conjugate a matrix to match theory.

</details>

<details>
<summary><strong>Decide on further calculations</strong></summary>

## Next calculation and stopping

Identify which material uncertainty the next size, geometry, state, precision
refinement or measurement can resolve. Keep computational accuracy separate
from finite-size corrections and from the physical discrimination needed by the
question. Do not pursue more digits or high excited levels that cannot change
that answer. Inspect and explicitly stop superseded active work when it has no
remaining purpose; elapsed time alone is not a kill condition.
For a running ED solve, `ed.solve(..., stop_requested=Path('stop').exists)`
lets the caller request a return at a native iteration checkpoint. Use a stop
file specific to that command, and create it only after reviewing progress.
The original command can then save and measure its native-converged columns;
an OS kill cannot provide that return. Requested and returned counts remain
distinct, including an empty return before any pair converges. No automatic
window reduction or scientific stop criterion is applied by this option.

Report existence evidence separately from available topological data and TQFT
identity. A requested characterization still needs the useful applicable
measurements after positive existence evidence. State a concrete reason for
each unresolved requested quantity. If further ED is uninformative or physically
unaffordable, distinguish that method's limit from the physical inquiry's end.
Compare a useful change of geometry or an applicable finite-DMRG preparation
using the [native MPS notes](mps-operations.md), considering the accuracy, coverage
and physical length scales it can actually add. Choose and carry out a useful
feasible step, or explain why the alternatives do not justify continuation.
Preserve supported conclusions and remaining uncertainty; neither resource
limits nor omitted measurements are physical counterevidence. Using a different
solver on the same already-converged finite instance does not remove its
finite-size effects.

</details>
