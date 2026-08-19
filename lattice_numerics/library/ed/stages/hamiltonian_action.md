# ED Matrix-Free Hamiltonian Action Stage

The backend-neutral interface is conceptually:

```text
basis
resolved_terms
apply!(y, x, basis, resolved_terms)
validate_hermiticity(...)
estimate_memory(...)
```

Resolve and aggregate model terms after preserving periodic-channel
multiplicity. Apply the coefficient map directly without constructing the full
Hamiltonian. A dense matrix is allowed only for an independently checked small
test.

Adapters may implement Pauli strings or number-conserving occupation actions.
CPU and optional GPU implementations obey the same state and term mappings. A
GPU path verifies availability and forbids silent CPU fallback; a CPU path has
no CUDA requirement. Validate support bounds, term counts, Hermiticity, small
reference actions, and memory estimates before eigensolving.
