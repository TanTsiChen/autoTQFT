# DMRG state diagnostics and observable-driven judgment

This increment adds an optional finite-MPS energy-variance measurement to
the existing numerical tools. It uses standard TeNPy contractions, preserves
double precision and retained warm starts, and introduces no eigensolver,
research controller or required convergence gate. The selected agent test
asks what MPS refinements can establish without exposing the corresponding
ED answer. Developers retain that answer for independent assessment.

The base is `ca71b7e4`. Original sources, qualification criteria, probes and
attempts are retained in `WORK/numerical-dmrg-observable-tnzneadk`.
`source-01` contains the initial implementation; `source-02` additionally
exposes its progress events through the existing numerical progress filter.
The final `source-03` reports required bytes on allocation refusal and elapsed
measurement/contraction time, without changing the numerical calculation.
The actual scientific role uses `gpt-6-astra` with `max` effort.

## Native arithmetic and interpretation

The installed TeNPy 1.1.1 implementation of
[`MPO.variance`](https://tenpy.readthedocs.io/en/stable/reference/tenpy.networks.mpo.MPO.html#tenpy.networks.mpo.MPO.variance)
contracts the finite double-MPO network and subtracts the expectation squared.
Reading the implementation and testing exact small eigenstates confirms that
direct subtraction can lose the variance: adding a scalar energy origin of
10,000 produces negative results of order 1e-7 for an exact eigenstate.
Centering only after assembling a much larger scalar into the MPO also loses
small couplings. Neither case is a physical negative variance.

The adapter removes explicitly compiled real scalar terms before native MPO
assembly, measures the remaining mean, and uses native `plus_identity` to
center that MPO. Native first and second centered moments are normalized by
the internal tensor norm; the separately stored MPS norm is accounted for
without changing the state. Subtracting the residual first moment squared
gives the signed variance. Full energy, removed scalar and reduced energy
remain separately visible. No physical Hamiltonian definition is changed.

The output keeps raw signed variance and a conservative, dimensional
roundoff indicator. That indicator is heuristic, not a rigorous error bound,
a measured uncertainty or a requested observable tolerance. Positive values
below it remain recorded; they are not replaced by zero. Numerical
inconsistency is reported separately. The residual norm estimate is exposed
only above the indicator. A small variance can describe an excited state or
a mixture of nearby eigenstates, and supplies no ground-state identity,
multiplicity, gap or general observable-error certificate.

The optional public call is `measure(kind="energy_variance")` on a retained
MPS. It retains the original producer and state references, works through
ordinary history, and refuses incompatible ED-prefix options. The existing
energy/observable comparison and warm-start paths retain their roles. An
inaccurate final candidate can still be a useful initial state; inaccurate
orthogonality references remain a different question.

## Developer qualification and cost

Small same-state checks use literal complete Hamiltonians and full
diagonalization across spinless and spinful fermions, hard-core bosons,
finite-cutoff bosons, spin-1/2, spin-1 and spin-3/2. Real and complex actions,
fixed charges, exact ground and excited states, a near-eigenstate mixture,
zero Hamiltonians and a nonunit stored MPS norm are covered. An additional
near-degenerate control has a positive gap of approximately 1e-8, variance
below 1e-14 and local-observable error 0.5 simultaneously. Energy scales
1e-12, 1 and 1e6 and scalar origins through 1e12 preserve the same normalized
variance. Controls also preserve raw negative/imaginary diagnostics, prohibit
production full-ket expansion and check memory refusal before the expensive
contraction. Coarse fixed-charge states remain usable for further DMRG.

The focused four-method run passes in 7.629 seconds. The broader native MPS,
MPS-observable, public numerical, history and minimal-job suites pass all 215
tests in 84.493 seconds. These counts overlap; they are not independent
populations of tests.
The final four-method controls pass in 7.917 seconds. The additional
near-degenerate control passes in 3.111 seconds against the same final
production source. Its first external launcher accidentally invoked the
whole copied test module; three unrelated repository-relative fixture paths
then failed. That output remains retained. A targeted loader corrects the
test launch without changing production code or weakening an assertion.

The variance estimate follows the native double-MPO environment and each
contraction intermediate, reserving old/new arrays and packing workspaces,
compiled operators, native MPOs, the retained MPS and runtime/allocator
headroom. It uses dense leg sizes even for charge blocks. This is a planning
upper estimate; no runtime memory or walltime kill is introduced.

Two original Hu honeycomb hard-core-boson 4x2, N=4 states are contracted
without a new solve. Independent retained QuSpin Hamiltonian action checks
the same states:

| Retained trial | Native variance | Independent variance | Seconds | Peak RSS | Estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| chi cap 16, actual 16 | 0.101540331800480 | 0.101540331800479 | 17.641 | 0.371 GB | 0.833 GB |
| chi cap 64, actual 46 | 6.84232e-11 | 6.84098e-11 | 18.765 | 0.986 GB | 3.787 GB |

RSS is the process high-water mark and the second row is cumulative. Both
original state files remain unchanged. The second variance is below the
conservative indicator, approximately 8.63e-6, despite close reference
agreement on this control. That indicator must not be interpreted as a
measured error or a demanded physical precision. The cost also explains why
variance remains optional rather than accompanying every local measurement.

## Actual-role evaluation

The declared case is the same qualified Hu Hamiltonian on a 4x2 torus at
quarter filling. The ordinary numerical role receives the physical model,
four available solves, an 8 GB per-operation ceiling and an accuracy question
about energy, correlations and entanglement. It receives no prior state,
matching ED spectrum, expected phase, required parameter sequence or
developer reference result. Numerical choices and interpretation remain
its responsibility. This is a method-directed capability test, not a
requirement that production research forgo affordable ED.

Two local preparation attempts fail before scientific execution: the first
archive lacks compiled DSH JavaScript; the second lacks checkout provenance.
Their logs remain unchanged. Normal TypeScript compilation and Git metadata
at the exact base repair the evaluator environment without changing source
bytes or scientific inputs. The actual role runs as `case-b-03`.

The role completes in 805.362 seconds. It independently derives a maximum
Schmidt rank of 46 for 16 hard-core sites at N=4, chooses chi=32 and chi=64
from independent product starts, and observes slow energy/entropy relaxation
despite saturation of the sufficient rank. It then copies each original
MPS into a longer chi=64 refinement with the mixer disabled and tighter
native tolerances. Increasing rank further is not its proposed remedy for
the observed optimization error. All four original jobs are collected.

Independent reference errors are:

| Trial | Energy error | Largest checked raw correlator error | Transverse-region entropy error |
| --- | ---: | ---: | ---: |
| Initial chi=32 | 1.71630e-4 | 4.67569e-4 | 8.87625e-3 |
| Independent chi=64 | 4.53132e-6 | 2.36544e-4 | 6.15331e-3 |
| Warm chi=32 to chi=64 | 1.30562e-12 | 1.93172e-7 | 4.80634e-6 |
| Warm continuation at chi=64 | 1.50990e-13 | 5.95181e-8 | 1.48531e-6 |

The role does not have these errors. It rejects the short runs' accuracy
using observed refinement changes, including a transverse-cut entropy
change of about 0.00615 despite zero final discarded weight. The two final
lineages agree in energy to 1.17e-12, in selected raw correlations to
1.34e-7 and in that region's entropy to 3.32e-6. It reports empirical
agreement within the requested 1e-6 energy and 1e-4 observable goals,
preserving the possibility of common metastability. All four native sweep
stability flags remain false; they are neither ignored as data nor mistaken
for failure of the much looser scientific observable goals.

The agent uses the optional variance but correctly retains its limits.
One measurement is unavailable at 2 GB and succeeds at 4 GB. The initial
chi=64 variance is approximately 3.84e-7; the final raw variance is
-2.16e-15. Both fall below the conservative indicator. Neither is used as
a ground-state certificate or an observable error bar, and the negative
value is not clipped to zero. The role concludes that direct observable
comparisons supply more useful accuracy evidence for this question. Its
finite entropies are not called TEE, and its two nearly identical lineages
are not called two ground states.

There are 13 retained measurement records: 12 computed and the original
allocation nonresult. A separate malformed connected-product request is
retained as a request error, followed by a corrected physical connected
contraction. Independent receiving checks all four state energies and 36
selected variance, overlap, correlator and entropy comparisons with maximum
measurement discrepancy 1.49e-14; three further connected-density checks
agree within 3.47e-17. The final connected observables differ from the hidden
reference ground state by at most 1.24e-8. All 82 original numerical files
remain unchanged. This receiving uses the existing independently qualified
QuSpin reference, not another reference solve for a newly selected size.

Startup and later review examine actual compiled-MPO/native-sweep output,
not only process liveness: 11 inspect calls, 10 paginated progress calls,
six recorded reviews and four collections remain in the original tool
record. The role explicitly selects one thread per small solve, overriding
the four-thread connection default; no tool or policy imposes a single-core
gate. Two refinements overlap in time. The four solves take approximately
395 seconds in total, while recorded synchronous tool calls take 78.103
seconds. These overlapping components must not be added as disjoint walltime.
This case qualifies scientific decisions, not parallel efficiency or an
improvement in feedback latency. Native qualification and the ordinary gate
use four-thread library environments.

## Final receiving and scope

Actual operation motivates a small feedback repair: the variance allocation
refusal now names the estimated required bytes, and successful measurement
records include total and contraction elapsed seconds. A fresh public
history consumer of `source-03` reopens the original four-job study, returns
the explicit approximately 3.79 GB requirement for a smaller allocation,
and contracts the unchanged final MPS at 4 GB. It reproduces the original
signed variance, freezes a separate developer receiving analysis and
reopens it without a new solve. It preserves all original files.

Final production source passes ordinary G0/G1 in 303.747 seconds with peak
child RSS 2.639 GB. The numerical/source, public historical receiving and
selected actual-role judgment propositions are qualified locally. Remote
publication and full-chain receiving of the new optional measurement remain
separate. The final extra adversarial test changes no production source.

This is one cold, method-directed Hu case, not evidence of general autonomous
reliability or a causal learning gain. The test does not show that variance
was necessary: the role explicitly found observable comparisons more useful.
Common metastability, accuracy beyond the measured observables and broader
geometry remain questions for selected future capability tests. They do not
justify inventing another DMRG algorithm, an obligatory variance measurement
or a new controller. A claim of improved experience transfer requires a
matched evaluation on another decision problem.
