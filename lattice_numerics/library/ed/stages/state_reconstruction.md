# ED State Reconstruction Stage

Reconstruct selected symmetry-sector vectors into one common deterministic
basis using the archived sector and parent mappings. For a conserved-particle
problem, reconstruct directly in the fixed-particle basis and never embed into
the unconstrained full tensor-product space.

Record source sector, local index, sorted index, energy, residual, basis and
vector hashes, normalization, phase policy, and all mapping identities. Verify
norms, mutual orthogonality, Hamiltonian residuals in the common basis, and
round-trip projection. Store vectors in HDF5, not JSON.
