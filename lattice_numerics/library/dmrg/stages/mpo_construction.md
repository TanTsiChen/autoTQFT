# MPO Construction Stage

Resolve Hamiltonian terms from the model snapshot, preserve geometry-channel
multiplicity, map every canonical operator factor through the validated MPS
mapping, and construct the MPO. Keep model construction visibly separate from
the solver flow.

Independently check term counts, supports, coefficients, Hermiticity, boundary
wrapping, and a small-system expectation or dense reference. Record a sparse
physical adjacency and operator-factor table that scales with the model, not
with wavefunction size. Expected energies, sectors, degeneracy, or topology
must not appear in construction or acceptance.
