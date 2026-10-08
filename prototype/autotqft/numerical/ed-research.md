# ED research notes

Use these notes for low-energy and topological questions. They explain physical
choices, not a required experiment list or a phase classifier. The supplied
question determines the study's scope. Numerical defaults live with operations;
their accuracy checks do not decide a phase.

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

## Origin of the low-energy structure

A stable exterior gap and shrinking manifold width support a gapped manifold;
they alone do not distinguish topological from symmetry-breaking multiplicity.
Compare topology/boundary behavior and plausible local explanations. For an
orthonormal candidate frame V, inspect the full V† O V for relevant local O,
including off-diagonal entries. Approximate scalar action supports local
indistinguishability; testing a few operators is not a proof for all operators.
This uses numerical states and does not require a commuting-projector model.

Local order can explain a multiplet without explaining all remaining low-energy
structure. Investigate possible coexistence when actual evidence motivates it,
not as an obligatory extra programme. A perturbation or a path toward a simple
limit can distinguish competing explanations when useful. One unique finite
ground state, one changing degeneracy, or absent modular data is not a general
phase verdict. Several consistent finite observations can nevertheless justify
a useful positive or negative physical judgment without a thermodynamic theorem.

## Entanglement and modular observations

Choose an observation for the information it adds and its actual incremental
cost. TEE is not a prerequisite for MES/S. A cheap measurement on retained states
can help an unresolved existence question before classification is established.

For TEE, retain the regions, component entropies and signed KP/LW subtraction.
Review contractibility and boundary/region-size dependence. Microscopic regions
can supply a labelled finite diagnostic even without an asymptotic plateau;
do not silently call it a universal constant or automatically refuse to measure.
Additional regions or sizes are useful when they can resolve that uncertainty.

For MES/S, state the candidate span, physical cuts/cycles and extraction
assumptions. Separate optimizer convergence from finite nonorthogonality or
cut dependence. Preserve raw complex overlaps and alternative label/gauge
branches. Finite unitarity or symmetry defects are observations, not automatic
phase rejection or permission to fit an ideal answer.

For T, justify the operation and its action on cycles and on the selected states.
A microscopic rotation is not automatically S or T, and an arbitrary shear is
not a demonstrated Dehn twist. Use an applicable qualified extraction relation;
missing T can leave identity unresolved while intrinsic order remains supported.

## Next calculation and stopping

Identify which material uncertainty the next size, geometry, state, precision
refinement or measurement can resolve. Keep computational accuracy separate
from finite-size corrections and from the physical discrimination needed by the
question. Do not pursue more digits or high excited levels that cannot change
that answer. Inspect and explicitly stop superseded active work when it has no
remaining purpose; elapsed time alone is not a kill condition.

Report existence evidence separately from available topological data and TQFT
identity. A requested characterization still needs the useful applicable
measurements after positive existence evidence. State a concrete reason for
each unresolved requested quantity. If further ED is uninformative or physically
unaffordable, preserve the supported conclusions and identify the remaining
uncertainty; neither resource limits nor omitted measurements are physical
counterevidence.
