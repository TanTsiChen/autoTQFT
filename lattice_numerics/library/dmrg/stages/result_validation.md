# DMRG Result Validation Stage

Require all requested candidates, passed configured convergence gates,
distinct objective and physical energies, deterministic discovery/sorted/HDF5
mappings, readable MPS with expected sites and local spaces, validated lattice
and MPO metadata, finite values, and JSON/HDF5 equality.

Emit `low-energy-spectrum-v1` with finite-parameter coverage limitations and a
`validation-report-v1`. Large MPS/MPO/tensor data stays in HDF5. The legacy
`dmrg-result-v1` sidecar remains readable for historical runs, but new
compositions use typed stage artifacts.
