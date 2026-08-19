# ED Result Validation Stage

Validate schemas, parent/model hashes, state and sector counts, finite values,
deterministic ordering, residuals, symmetry decisions, sector-dimension sum,
global coverage, reconstruction, and JSON/HDF5 dataset equality. Optional MAT
output must be a genuine requested MAT-v7.3 artifact; changing a suffix does
not change a container format.

Do not store full basis lists, Hamiltonian matrices, iterative subspaces, or
unbounded histories in JSON. Emit `validation-report-v1`. Any required failed
cross-field or payload check prevents completion.
