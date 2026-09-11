# Physical open-chain controls for adaptive ED and finite-size assessment

Twenty actual first-round ED studies, across four fixed-coupling families and
five lengths, pass independent complete-spectrum and state-action checks.
The same public size-comparison consumer distinguishes a positive conditional
limit from a closing gap. The controls are one-dimensional; they qualify the
numerical machinery without replacing a two-dimensional physical study.

Evidence uses work key `numerical-local-control-xa0bkrwz`, with compute source
`source-action-v3` and independent reopening source `source-numerical-v1`.
The reusable generators and free-mode oracles live in `ed_size_controls`.

## Physical inputs and independent references

All chains are open, at lengths 4,6,8,10,12. Couplings and boundaries stay
fixed as length changes. All particle numbers, parities and microscopic
states are retained. Physical export removes family labels and reference
answers before computation.

| Family | Hamiltonian | Independent complete spectrum |
| --- | --- | --- |
| Massive fermion | 3 sum n_j - sum(c†_j c_(j+1)+hc) | All occupations of epsilon_k=3-2 cos(k pi/(L+1)) |
| Critical fermion | 2 sum n_j - sum(c†_j c_(j+1)+hc) | All occupations of epsilon_k=2-2 cos(k pi/(L+1)) |
| Ordered Ising | -sum Z_j Z_(j+1) -(1/2) sum X_j | All occupations of the open-chain Majorana modes |
| Critical Ising | -sum Z_j Z_(j+1) -sum X_j | All occupations of the open-chain Majorana modes |

For Ising, the real auxiliary coupling matrix has diagonal -h and lower
subdiagonal 1. Its singular values s give all energies
`-sum(s)+2 sum(occupied s)`. This small auxiliary SVD does not apply a general
eigenproblem solver to the Hermitian physical Hamiltonian. All 2^L many-body
energies are enumerated, including both parities. Complete independent dense
occupation matrices at lengths 2 through 6 qualify the formulas and the
translated physical action before the larger runs.

## Actual execution and checks

The first three lengths use complete dense spectra; lengths 10 and 12 use
adaptive matrix-free LOBPCG. Policy declares initial count 4, minimum 8,
maximum 16, two independent starts, 160 iterations and basis limit 128.
Quality tolerance is 1e-8 and the partial subspace tolerance is 1e-5. The
Hamiltonian actions, solver states and energies use `float64`; the actions
are real symmetric. Complex onsite-operator probes use `complex128` where
needed, without changing the real eigensolve.

Each family runs through C with four allocated threads and 1 GiB, including
automatic numerical review. The four observed wall times are 5.77, 5.47,
3.24 and 3.27 seconds respectively for critical fermion, massive fermion,
ordered Ising and critical Ising. Small action blocks may use one worker;
the allocation and actual action parallelism are recorded separately.

Independent reopening disables eigensolves. Direct occupation/bit-flip action
rechecks all returned vectors, and the complete free-mode spectra check every
returned energy with its index and multiplicity. Fermion q=1 and q=2 also
match explicit vacuum/one-particle sine-wave subspaces. Every previously
accepted partial prefix passes its independent residual/gap leakage check.
The complete-spectrum adapter retains its original statement that it has not
itself assessed per-prefix state leakage; this independent audit is separate
evidence, not a rewrite of producer quality.

All twenty runs pass. Maximum indexed energy difference is 6.22e-14, maximum
independent residual is 8.94e-9, and maximum checked leakage estimate is
6.75e-7. All 180 original computation files remain unchanged.

A separate direct-bit-action audit checks all available q=1,2 local records:
12,440 onsite and even-correlation entries across the twenty runs. Independent
reduced density matrices check the available first two states' Schmidt
probabilities and entropies. The maximum comparison error is 4.55e-13;
forty bound array/probe files remain unchanged. The fermion vacuum has zero
entropy and occupation, while the retained first sine-wave excitation has
half-chain entropy log(2). Some dense plans measured only q=1; the audit does
not invent q=2 observations there.

## Finite-size behavior and assumptions

For the two fermion chains, use ell=L+1 and powers 2,4. The exact gap has
limit mu-2 and Taylor remainder bounded by `3/ell^6`. For critical Ising,
use ell=2L+1 and powers 1,3, with remainder bounded by `1/ell^5`.
These are analytic assumptions justified for q=1 in the declared models;
finite observations do not establish the assumptions, and this derivation
does not justify extrapolating every other retained prefix.

The existing exact rational interval assessment uses all five sizes and also
checks the range after dropping the smallest. Both ranges are complete and
compatible. The massive fermion's intervals contain limit 1 and exclude zero;
both critical families retain zero-limit compatibility. The consumer still
sets neither an unconditional bulk gap nor a selected physical manifold.

The ordered Ising chain deliberately receives no inverse-power ansatz for
its exponentially shrinking doublet splitting:

| L | First gap / doublet splitting | Gap above the doublet |
| --- | ---: | ---: |
| 4 | 0.09478759 | 1.50540811 |
| 6 | 0.02346189 | 1.27827082 |
| 8 | 0.00585989 | 1.16856318 |
| 10 | 0.00146485 | 1.11020266 |
| 12 | 0.00036621 | 1.07662305 |

The adaptive runs retain the useful q=2 subspace while preserving the smaller
q=1 splitting. No single relative-gap threshold decides a ground-state count.
The ordered Ising q=2 manifold is locally distinguishable: the largest onsite
scalar deviation ranges from 0.47569 to 0.48231. Its small internal splitting
therefore does not supply topological local indistinguishability.
The two fermion chains also share the same vacuum ground state despite their
different gap limits; ground-state observables alone cannot settle that gap.

The combined chain/count tests pass 37 cases in 2.21 s. The frozen numerical
source passes G0/G1. These controls complement the generated multi-family,
fresh-seed, omitted-state and biased-boundary campaigns. They do not supply a
universal miss-probability certificate or a two-dimensional scaling law.
