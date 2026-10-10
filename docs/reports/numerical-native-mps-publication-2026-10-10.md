# Independent finite-MPS operations

This increment adds the native finite-MPS boundary to the independent numerical
package. It follows the ED-action increment; MES search and memory forecasts
are separate deliveries. Scientific implementation is selected from the
qualified numerical source `462eb7b83`.

The input is an interpreted physical model and an actual native MPS, not a
study/session identifier. `hamiltonian.mpo` constructs the native TeNPy MPO
without constructing an ED Hamiltonian. Physical chain coordinates, Hermiticity,
double precision and declared charge conservation retain their shared input
meaning. The artificial native lattice carries ordered sites, not the physical
geometry or ring width. Every caller and construction test moves to this entry
in the same increment; no old-MPO compatibility wrapper is introduced.

`mps.solve` runs the native finite algorithm with explicit initial tensors,
options and optional orthogonality references. It exposes native progress and
an explicit sweep-boundary stop request. Neither native sweep stability nor a
successful process establishes the lowest variational energy, multiplicity or
topological order. Reference compatibility and physical sectors remain distinct.

Native state storage/load, one-time canonical preparation, overlap, regional
entropy and graded rearrangement compose without a producer session. Shared
swap controls are visible in help and results. Regional entropy uses native
bond/segment contractions where applicable; rearrangement is an explicit
operation with its actual truncation diagnostics. Physical sufficiency and
further refinement remain research decisions.

The operation guide and function help describe these boundaries. All 136
focused controls passed, covering real/complex physical construction, dense ED references,
cold/warm native DMRG, reference constraints, progress/stop, retained-state
composition, entropy subtraction and cut primitives. Publication commands and
logs are retained in `WORK/numerical-split-delivery-20261010-K9fMU0`.
This is operation qualification, not completion of the six-model autonomous
finite-DMRG study or a numerical release.
