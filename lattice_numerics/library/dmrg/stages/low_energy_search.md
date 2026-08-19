# DMRG Low-Energy Candidate Search Stage

Use multiple independent initial states and retain each candidate's discovery
provenance. For a sequential excited-state path, solve the first state with the
standard ground-state interface; for candidate `n > 1`, pass all `n - 1`
previously returned states to the orthogonality/penalty interface. Passing only
the latest state is invalid.

Use an independent initial MPS and observer for every attempt. Retain both the
solver objective energy and physical expectation value of the original
Hamiltonian; only physical energy orders the spectrum. Record overlaps and
loop/sector diagnostics without silently rejecting a state under an undeclared
threshold.

Do not stop because an expected degeneracy was reached. A production topology
search needs candidates above every proposed ground group, and ambiguous
coverage remains explicit. Sort by `(physical_energy, discovery_index)` while
preserving the complete bijection to stored MPS objects and objective energies.
