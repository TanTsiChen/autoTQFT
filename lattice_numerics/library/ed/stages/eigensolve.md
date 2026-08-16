# ED Sector Eigensolve Stage

Run a matrix-free iterative Hermitian eigensolver independently in each
sector. Record requested state count, subspace/restart controls, iteration
state, Ritz values, residual norms, convergence, and incomplete states. Lock a
state only under the declared residual rule and preserve deterministic
sector-local ordering `(energy, discovery_index)`.

An iteration bound, restart bound, timeout, or resource stop is operational;
it cannot establish absence of an eigenstate. Optional acceleration is an
implementation/resource choice. Transfer only compact final data and
explicitly requested eigenvectors from an accelerator.
