# Independent numerical operations

These functions consume an interpreted lattice Hamiltonian or ordinary physical
arrays. They do not require an agent, Study, Worker, command runner or producing
session. The lattice contract owns physical coordinates, local spaces and imposed
conditions; use its existing numerical-input preparation rather than dropping a
fixed filling or other declared charge condition.

- `hamiltonian.Hamiltonian` constructs the matrix-free Hermitian action in the
  declared quasi-1D factor order. Charge and momentum coordinates remain explicit.
- `ed.solve` performs one requested standard SLEPc Hermitian solve. Cold solving
  is the default; fixed-H expansion can supply retained columns. Another method,
  count or precision request is an explicit new operation.
- `vectors` saves and loads ordinary physical arrays and their basis/sector
  coordinates, computes overlaps, permutations, projections and regional entropy.
- `entanglement.entropy_subtraction` combines selected regional entropies without
  deciding their physical interpretation or replacing finite results by a target.
- `mes` searches a supplied ED subspace for entropy minima and reports
  stationarity, curvature and independent-ray diagnostics. It does not choose
  the physical ground-state subspace or classify the resulting phase.
- `modular` computes overlaps and projections of specified physical operations.
  Applicability, orientation and the physical meaning of S or T remain explicit;
  an overlap matrix alone is not a modular transformation.
- `Hamiltonian.mpo` constructs a native TeNPy MPO in the same physical factor
  order. `mps.solve` runs finite DMRG with explicit native options and an initial
  state. It neither determines the correct sector nor requests a larger bond.
- `mps` retains native states, prepares canonical measurement inputs, and exposes
  overlaps, regional entropy and explicit reordering with native truncation
  controls. A new solve and later measurements remain independent operations.
- `mps_mes` prepares native-MPS entropy objectives and searches the supplied
  candidate span. Native overlaps and explicitly selected physical permutations
  feed the modular tools without converting a large MPS into a dense ket.

`lattice.geometry.torus_band` constructs primitive torus cuts in the declared
physical coordinates. The same factor order is used for solving and measuring.

Double precision is mandatory. Real and complex PETSc builds run in separate
fresh Python processes. Native convergence, returned-pair residuals and Gram
error are reported separately; none alone proves lowest-k coverage, a global
ground sector, a thermodynamic gap or intrinsic topological order. Research
compares relevant sectors, sizes and geometries and chooses useful next work.

The solver workspace estimate covers the selected method, dimension and count.
The caller also counts resident state/action data, runtime and other operations
actually included in that command. Undecided expansion, robust recovery and
later measurements are not silently reserved or executed.

Function help owns arguments and numerical defaults. Standard algorithms remain
in SLEPc/SciPy/LAPACK. The matrix-free actions and fermionic signs are checked
against small explicit references; large Hamiltonians are not materialized by
the production solver. ED and native MPS have distinct state representations
and measurement implementations. These tools do not replace main's existing
hosted numerical route.
