# Finite MPS method integration after ED P1

**Scope:** developer qualification of one finite MPS method and its common
physical semantics. ED P1 is delivered independently in `eb85e947`, with its
[release qualification](numerical-ed-p1-release-qualification-2026-09-15.md).
This increment does not reopen the ED solver choice or claim a complete DMRG
research workflow, thermodynamic phase classification or full-chain acceptance.

## Method boundary

`autotqft.realization.mps` consumes the same finite `lattice-model@v2` physical
document as ED. It does not take a category, target ground-state count or
expected modular data. Physical chain ordering, local matrices, graded
placements, Jordan–Wigner strings, repeated-site products and boundary winding
remain owned by the existing lattice interpreter and local-product compiler.

The compiler's full-vector addressability check now belongs to the ED vector
action. A finite MPO does not need an indexable full ket. The new public
`compile_local_products` reuses the same exact Hermiticity/reality evidence
and double conversion as ED. When a whole operator is real but its individual
factors are complex, MPO construction distributes the real part exactly; it
does not discard each factor's imaginary part. No product is sampled or
truncated. The symbolic workspace checks still apply.

The optional backend is pinned **TeNPy 1.1.1**, with h5py 3.16.0. Its public
`Site`, `TermList`, `MPOGraph`, `MPOModel`, `MPS` and `TwoSiteDMRGEngine` supply
the actual representation, optimization and contractions. Trivial native site
charges preserve the existing physical coordinates. Native automatic JW
insertion is disabled because the shared compiler has already supplied it.
This first integration does not implement MPS charge-sector compression.

TeNPy is selected for its maintained Python method interfaces, which accept
the already qualified finite local products without another physical-model
compiler. This is not a performance ranking against ITensor. Xiao's local
`xiao_update` source at `1c09ca95` was reviewed as reference material; no claim
is made that this local ref was newly fetched. Model-specific scripts, a
mandatory S calculation and skipping small ED qualification are not imported.
Neither QuSpin nor a constructor-specific route is a production dependency.

The installed native implementation was inspected, including
[`DMRGEngine.diag` and `full_diag_effH`](https://github.com/tenpy/tenpy/blob/f08212bc972e0a08d123209288a0941379119963/tenpy/algorithms/dmrg.py)
and the [sweep loop](https://github.com/tenpy/tenpy/blob/f08212bc972e0a08d123209288a0941379119963/tenpy/algorithms/mps_common.py).
Its default local solve uses NumPy's Hermitian full diagonalization below the
native effective-dimension threshold and TeNPy's Lanczos above it. The adapter
does not replace either algorithm. Explicit native Lanczos is also tested in
both real and complex arithmetic. All Hamiltonian, MPS, search and measurement
arithmetic remains `float64` or `complex128`; reduced-precision initial arrays
are rejected before conversion.

## Executable behavior

`compile_mpo` preserves every interaction, including physical periodic-boundary
terms, in a finite open-MPS representation. An open MPS does not turn a torus
Hamiltonian into an open-boundary Hamiltonian. The backend's two-site sweep
requires at least three factors; smaller systems use the existing ED method.

`solve` requires explicit `trunc_params.chi_max` and `max_sweeps`. The remaining
configuration uses native TeNPy options rather than a second parameter schema.
The deterministic product start and its seed, effective options, native sweep
and update statistics, achieved bonds, energy expectation and canonical norm
defect are retained. Native RAM prediction is recorded as an estimate, not a
qualified upper envelope. `memory_bytes` currently bounds the shared symbolic
compilation; it is not a DMRG RSS limit or a complete-path estimate.

Initialization, solve, sweep, failure and return events support a passive
observer. The default checks every sweep; JSON events preserve unavailable
first-sweep changes as null. Observer failure does not affect numerical output.
Walltime is not an automatic stop threshold. A sweep allocation is a numerical
iteration choice, and exhausting it is not evidence of physical convergence.

`native_sweep_stable` records only the backend's energy/entropy-change criterion.
An inaccurate finite-bond state is retained with its discarded-weight and
energy-truncation diagnostics. Final energy is contracted from the returned
MPS rather than silently substituting the last untruncated local Ritz energy.
No global-ground-state or observable-accuracy flag is manufactured.

An earlier `MPSResult` can initialize a new experiment on the identical model
with different numerical parameters. Its state is copied; the original result
is preserved. This is a new variational experiment, not a claim to resume
interrupted internal solver state. Native HDF5 persistence retains the MPS,
physical input, parameters and diagnostics without materializing a full ket.
Files are created exclusively; reopening performs no solve.

Measurements currently provide:

- Normalized ordered local, repeated-site, string and loop products through
  the same operand format and graded compiler as ED.
- Schmidt probabilities and ordinary von Neumann entropies for every prefix
  of the declared physical chain, using natural logarithms.

Disconnected regions, TEE, MPS MES and S/T measurements require their own
method applicability and contraction work. A single variational MPS neither
counts the full ground space nor certifies a gap.

## Qualification

Persistent work key: `numerical-mps-qualification-iopx368k`. `source-02` retains
the exact patch over `eb85e947` and its source/build manifest. The compute and
passive progress windows are owned by `numerical-mps-integration-qualification-02`.
Each process sets four standard-library threads before numerical imports;
there is no hardware-specific tuning or requirement that tiny kernels use
four cores.

Ten focused test groups include:

| Proposition | Reference and coverage |
| --- | --- |
| Seven local spaces | Spinless/spinful fermions, hard-core and finitely truncated bosons, spin 1/2, 1 and 3/2; fourteen real/complex controls with a declared two-dimensional chain order |
| Generic finite local dimensions | Spin 5/2 and a mixed 2×3×4 local-space chain |
| Actual Hamiltonian | Full native MPO matrices compared to the independent exact column interpreter, before comparing energies |
| States | Full small Hermitian spectra, residuals and projection into the entire degenerate ground span; no matching of arbitrary eigenvector phases |
| Observations | Local and nonlocal ordered products, repeated fermion factors and parity strings; each measured MPS is expanded only in the small reference test |
| Entanglement | Every prefix Schmidt probability and entropy checked with dense SVD of that same state |
| Geometry and interactions | Nonuniform complex 3×2 periodic/open Hamiltonians and a four-body Hamiltonian with a four-dimensional ground space |
| Numerical judgment | Insufficient bond dimension retains a wrong-energy state and truncation evidence; increasing the cap from that MPS recovers the small ED ground state. A separate stable exact excited state demonstrates that zero residual and stable sweeps do not certify the global minimum; an alternative initial state reaches the ED ground state. |
| Operation | Real/complex native Lanczos, JSON observations, failing observer, native exception, reduced-precision/non-Hermitian refusal, native HDF5 reopening and no-overwrite behavior |
| Representation scale | A 64-factor MPO compiles without any full ket; the corresponding ED action still refuses unaddressable vector indexing. This is not a large-DMRG solve benchmark. |

Comparison assertions are at most `2e-14` absolute/relative for MPO matrices,
`2e-9` absolute energy, `3e-6` residual and ground-span defect, `2e-12` product
expectations and `3e-12` Schmidt probabilities. These are test tolerances, not
default accuracy promises for arbitrary DMRG experiments. The existing ED
and seven-space external qualifications supply the independently tested
physical reference; this increment does not require QuSpin at runtime.

Initial probes preserved two setup findings: the native sweep asserts a chain
longer than its two-site update, and an empty-member scalar fixture is not a
valid lattice document. The adapter now states the native small-chain boundary;
scalar/zero tests use a valid explicit identity. No upstream eigensolver-error
claim follows from either finding. Native warnings about unused Lanczos
options in tiny dense local solves are preserved in the logs.

The first combined ED test process retained 180 passes and one scalar-runtime
initialization error: an earlier test had loaded complex PETSc before a later
real test. The driver is corrected to use a fresh process per test module,
consistent with the existing per-job scalar-runtime boundary. The original
failed batch and its unchanged source remain retained; no native solver change
follows from this test-orchestration error.

The persistent `retained-control` compares the same Hamiltonian at bond caps
1 and 32. Energy error falls from 0.9072 to 1.33e-15, and the latter residual
is 2.03e-15. Both original native HDF5 states reopen unchanged. The low-cap
run exhausts its sweep allocation without claiming native stability. The
separate metastable-state test is the stability false-positive control.
There the local two-site diagonalizations are correct, while the global
variational optimization remains in an excited-state local minimum. This is
a DMRG initialization/optimization issue; the ED lowest-k correctness claim
and terminology are unchanged.

Final qualification **passes**, recorded in
`checks/qualification-02-terminal.json`:

| Check | Result | Whole elapsed time |
| --- | --- | ---: |
| MPS method | 10 groups pass | 10.49 s |
| Affected ED consumers | 181 tests pass in separate module processes | 83.90 s |
| Base-only public dense execution | Pass with TeNPy/HDF5/PETSc/SLEPc excluded | 0.73 s |
| Ordinary G0/G1 | Pass | 255.53 s |

The MPS tests peak at 217,300,992 bytes RSS; the ordinary gate peaks at
2,648,899,584 bytes. These are measured small qualification costs, not an MPS
scaling forecast or general memory envelope. All 7,727 frozen source/build
files remain unchanged. The working executable sources and dependency pins
match the tested copy; final status/report/ledger edits only record the outcome.
Both compute and passive watcher have ended. Full-chain acceptance and
publication are separate from this local method delivery.

## Next DMRG development order

1. Qualify a usable convergence/parameter policy with small ED references:
   multiple starts, bond/truncation/sweep changes, energy versus state and
   observable convergence, and meaningful intermediate review. Do not turn
   `native_sweep_stable` into acceptance or demand ED at every new large size.
2. Supply a conservative complete-path MPS/MPO/workspace memory plan to the
   existing minimal C interface; qualify durable execution and retained
   intermediate results. The current MPS is fully memory-resident, with HDF5
   persistence. It does not claim disk-backed tensors or environments.
3. Connect the same numerical research role to method selection and retained
   ED→DMRG comparisons, then distinguish finite-size effects from finite-bond
   effects. Judge actual interpretation/revision capability in bounded
   evaluations; avoid adding instructions to simulate experience.
4. Extend only selected useful MPS measurements after separate qualification.
   TEE, MES and S/T keep distinct prerequisites and costs. Complete torus
   multiplicity and generic modular-data extraction are not default promises.
