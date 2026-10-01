# Local evidence, correlations, entropy and TEE

Use `measure` on a computed, retained experiment. Choose the source selector appropriate to the method, `kind`
(`local`, `local_regions`, `products`, `entanglement`, `tee`, `mes`, `modular_s`,
`mapping_class`, `transport` or `chern`), an optional memory estimate and a numerical reason.
Local probes accept `factor_indices` and `pairs`; entanglement accepts physical
`regions` as sets, canonicalized in chain order while preserving the outer region
order (including A/B/C for TEE). Products require an explicit ordered list of local operator IDs and
physical factor indices. Repeated factors, odd-odd fermion correlators, string
and loop supports are allowed; the rightmost operand acts first. An optional
`connected_split` separates the word into A and B for the connected correlation.
The tool acts with AB in the full Hilbert space before projecting into the
retained frame. Never substitute the product of two projected matrices.
Distinguish pure-state connected correlations from those of the normalized
subspace projector P/q. Mixing can cancel opposite pure-state correlations or
add classical covariance of the individual one-point expectations. Retain both
before interpreting an apparent long-range signal as physical order.

`local_regions` tests the complete parity-even Hermitian algebra on explicitly
declared `regions`, using all transition density matrices between states. It
reports a Hermitian witness, its scalar deviation, and an upper estimate over
all norm-one local operators. Equal diagonal density matrices of individual
states can hide off-diagonal transitions; inspect the whole span. The induced
Hilbert-Schmidt norm is invariant under a unitary change of frame. A q=1 test
is vacuous. These are finite-frame observations; source subspace precision,
other supports and size scaling still need separate evidence.
Defaults cover the existing full local/pair or standard-cut set;
select narrower supports when the scientific question only needs those.
These tools reuse the original arrays without diagonalization. They observe
the requested numerical prefixes even when ground-manifold coverage is
unresolved, and retain the source's spectral/subspace error scope. Read the
returned resource; a computed observation does not certify its prefix as a
complete ground space. Pair/onsite probes use the qualified parity-even local operator basis;
q=1 scalar projection is vacuous. Ordinary EE/ES include fermionic grading;
an entanglement spectrum alone does not establish an edge CFT. Ordered products preserve complex and parity-changing
matrix elements, without making a parity-breaking expectation physically
applicable. A string or loop expectation alone is not phase identification.

`tee` takes three disjoint `regions` and `construction` (`kitaev_preskill` or
`levin_wen`). It computes finite entropy combinations. The KP disk and LW thick
annulus require an independently justified geometry, nonempty exterior and
regions large relative to the correlation length. Inspect shape and size
dependence; the tool leaves thermodynamic gamma unset.
Even a positive finite KP combination can occur in a short-range entangled
state. It is not by itself evidence of topological order. Torus MES entropy
differences also do not replace a disk or annulus TEE construction.

`analyze_correlations` is lightweight postprocessing of one saved `products`
measurement; execute it directly without a separate resource allocation or
admission step. Select onsite `operators` (one `{factor_index, operator}` per
site), `state: {state_index: 1}`
for a pure column/candidate or `{q: 2}` for an actually measured ED prefix or
resolved complete MPS span. Supply `momenta` as reciprocal-lattice fractions
and `reason`. Optional `memory_bytes` is a prior memory-requirement estimate;
omit it when no prior estimate is useful. It is not an execution limit.
The returned estimate includes decoded source records, outputs and spare
capacity for arranging concurrent tasks. A smaller prior estimate does not
change the requested science. It retains raw and connected matrices, mean-field
contributions and finite structure factors normalized by the selected site
count. Missing first moments or pairs, including onsite squares, remain missing.
To measure a complete selected support economically, `measure(kind="products")`
accepts `correlation_operators` instead of a manually enumerated `products`
list; the saved request contains every literal single and pair word.
Analysis currently supports parity-even Hermitian onsite channels. Optional
`second_moment: {peak: [...], axes: [...], channel: "connected", assumptions: "..."}`
(or `channel: "raw"`) estimates finite directional second moments from the peak
and both neighboring momenta. It requires repeated channel support and a valid
periodic momentum grid. Zero/constrained modes, nonpositive ratios, masked
supports or open axes leave the length unresolved. A computed conditional
length does not establish exponential decay, transverse/bond convergence,
absence of competing order or the scale hierarchy required for TEE.
Prioritize cross-size gap, internal-splitting and candidate-manifold analysis
over correlation-length estimation. Use the latter only for a specific useful
diagnostic question; it is not a default measurement or a prerequisite for
spectral scaling or TEE region/size assessment.
