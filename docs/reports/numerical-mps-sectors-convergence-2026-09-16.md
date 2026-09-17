# Finite MPS sectors and convergence comparisons

This numerical development increment follows representative ED closure
`14cc1d2f`. It implements and qualifies matched fixed-sector DMRG and comparison
of explicit starts/refinements. It does not connect the numerical research
role to DMRG, qualify complete-path RAM bounds or complete a joint release.
Those are the next dependencies. Evidence uses work key
`numerical-mps-sectors-IZboZ9hx`.

## Implementation and scope

`mps.solve` accepts the same diagonal-charge selection as ED: integer additive
charges, product parity gradings and their intersections, with explicit labels
in the physical local basis. The existing exact tensor conservation check is
shared with the vector-free local-product compiler; no full Hilbert-space
indexing or Hamiltonian matrix is needed. The check remains bound to the exact
Hamiltonian and charge, including after a changed expression.

Native TeNPy sites keep the original physical ordering. Local matrices are
split into definite-charge components without a floating cutoff. After proving
conservation of the whole Hamiltonian, its neutral components reproduce it;
the test includes cancellation between XX and YY. This does not assume that
each original tensor product conserves charge. In a charge eigenstate,
nonneutral expectation-value components vanish; neutral ordered words retain
all shared JW strings and repeated-site products.

Exact suffix counts select a seeded product initialization without enumerating
the sector. The same count logic handles 80 binary factors, beyond ED index
addressability. Native charge blocks enforce the requested sector during the
actual solve. Wrong initial charge, incompatible Hamiltonians, empty sectors,
different-sector warm starts and charge-changing native `ED_all` are refused.
Warm starts copy a completed MPS; HDF5 preserves the original. Translation
eigenstate MPS requests remain unsupported.

The standard backend remains TeNPy 1.1.1. Its installed local diagonalization,
charge-array construction, physical-charge query and Krylov implementation
were read directly. Default small local Hermitian diagonalization and native
real/complex Lanczos are checked. There is no project eigensolver or new
parameter-selection controller. All physical floating arrays remain double.

`compare_results` compares energies, normalized physical overlaps and requested
local/string observables across explicit starts or refinements of the identical
finite problem. It retains native sweep stability separately, reports lower
trial energies and exposes state-dependent disagreements. No agreement flag
certifies a complete ground space or gap. Stable exact excited states and
equal-energy states with distinct observables remain adverse controls.

Schmidt probabilities are returned in descending order. Native charge-block
ordering need not be globally descending; the Hu receiving experiment exposed
that convention mismatch. Tensor finiteness uses native block norms instead
of allocating dense copies of every charge-sparse MPS tensor.

## Small physical qualification

The fixed-sector controls cover the seven finite local spaces already qualified
for ED, general spin-5/2, both real and complex Hamiltonians, joint spinful
charges and fermionic pairing with parity conservation. Complete physical MPO
matrices are compared after undoing native combined-leg sorting. Fixed-sector
energies and ground spans are compared with full LAPACK references. Local and
string contractions, charge persistence/refusal, HDF5 reopening and unchanged
warm-start originals are checked. Short native local solves and inadequate
bond caps improve under a separately allocated refinement.

All 51 selected affected groups pass: MPS and diagonal-sector controls plus
shared compiler and charge/translation consumers. The additional native-Lanczos
controls follow correction of an experiment's invalid one-step request to the
library's minimum two steps. An earlier external timing wrapper failed on a
restricted host query after its tests passed; subsequent checks use ordinary
process timing. The first development gate also flags an email-shaped matrix
expression in a test; adding ordinary operator spacing resolves that false
positive without changing the check or the calculation. Its successor gate
result is retained separately. The final initial-charge edge control also passes: even a tiny nonzero amplitude in a different charge block is refused instead of being silently projected by the native constructor.

Two Hu models then use their original independently qualified small ED frames,
without repeating ED. Each compares chi=2 with chi=16 refinement and a separate
chi=16 start, using four allocated library threads and explicit native Lanczos.

| Physical problem | chi=2 energy error | Refined/fresh energy error | Refined/fresh distance from ED ground span |
| --- | ---: | ---: | ---: |
| Honeycomb HCB 2x2, N=2 | 0.00164139 | below 2.8e-13 | below 7.6e-6 |
| Honeycomb fermion 3x2, N=2 | 0.205410 | below 3.6e-15 | below 3.8e-7 |

These meet the declared experiment limits of 1e-8 in energy and 2e-5 in state
distance. Independent bit/JW contractions agree for local density and a string
word below 1.4e-16; complete small coefficient-tensor SVDs agree for every
prefix Schmidt spectrum to the stated 2e-12 tolerance. The successful receiving
attempt takes 58.142 seconds, reusing one completed earlier coarse MPS. Source
archives and failed comparison attempts remain unchanged.

The coarse boson state reports native sweep stability despite its incorrect
energy/state. Conversely, the refined states meet these ED accuracy limits
while stricter native sweep criteria remain unmet within the allocated run.
This illustrates why native stopping, state accuracy and observable accuracy
must remain separate, and why no universal parameter bundle or single flag is
introduced. It is a developer qualification, not an autonomous research-role
experiment or a large-size convergence guarantee.

## Execution-environment limitation

A broader ED regression attempt cannot initialize PETSc: the current sandbox
denies its `getdomainname()` system call, producing error 88 before a solve.
That failed test process is interrupted through its execution session; the
standard library and permissions are not bypassed. The previous unchanged
native-solver qualification remains historical evidence; this attempted rerun
is not reported as passing. The ordinary G0/G1 attempt on frozen source-03 completes the Python and structural entries, but its Julia C4 process-inspection control is denied `ps` (EPERM). Its 220.058-second attempt is not a complete gate pass. This unchanged environment restriction remains a version-qualification follow-up; no test or standard-library behavior is weakened. Independently runnable checks pass. The earlier
completed ED job's C collection also still needs permitted process inspection.

The next implementation unit is complete MPS/MPO/environment/local-solve and
measurement planning, followed by the existing minimal C and shared numerical
research consumers. Native `estimate_RAM` is an approximate diagnostic, not
yet the required complete upper estimate. Advanced MPS TEE, MES and S/T remain
separate later scopes; none is inferred from prefix entropy or these small tests.
