# Numerical symmetry consumers and PR53 follow-up

The reviewed public PR53 head is `cd240642`; its numerical implementation
matches the owner baseline used here. The consumer fixes are in `c3f19340`;
the native summary clarification and compressed-state control are in
`0ecea99c`. This review
asks whether the reported issues change numbers, misstate their physical
meaning, lose useful evidence, or only expose an unsupported operation.
It covers ED, native finite MPS and their shared retained-result consumers.
This is development qualification, not a new model study or an LLM research
episode. No new phase identification or universal solver guarantee is claimed.

## Findings and scientific impact

| Path | Observed behavior and impact |
| --- | --- |
| ED/MPS entropy comparison | **Confirmed shared consumer defect.** A parity-unresolved pure state's nonzero Schmidt diagnostic is saved by measurement but lost in `compare_measurements`. The original state, energy and Schmidt calculation are unchanged; physical entropy stays null. This can hide evidence from the agent, but does not promote the diagnostic into physical entropy or demonstrate an incorrect phase conclusion. |
| DMRG solver-summary prefix entropy | **Missing output qualification.** The native summary exposes Schmidt diagnostics without stating that this path does not check physical fermion parity. The same controlled pure MPS gives a nonzero summary diagnostic while the physical measurement correctly leaves entropy null. A scope statement now travels with the summary. No entropy formula, state or solver is changed; a false interpretation was possible but no actual LLM misjudgment is claimed. |
| Correlation memory estimate | **Confirmed missing allocation.** Decoded source matrices, Python objects and containers were omitted. The old 9,369,155-byte estimate was below 14,699,902 bytes of newly traced Python allocations alone. This affects requirements used for concurrent execution; no changed correlation value was found. It is repaired by accounting for source storage, not by refusing a request whose prior estimate was too small. |
| ED sector spectra and state restoration | No automatic coherent combination or density-matrix average was found. `compare_sectors` orders saved energies with original run/column bindings and retains missing-sector coverage. Measurement restoration aligns coordinates and preserves separate orthonormal columns. Full and partial sector controls compare energies and complete degenerate projectors with full diagonalization. |
| Ordinary N/Sz/momentum labels | Unresolved ordinary symmetry labels do not imply a statistical mixed state or the fermionic parity obstruction. Full ED, compressed ED and native MPS pure-state controls agree; the compressed Schmidt calculation uses actual physical support, without silently dephasing distinct charge components. Joint charge/translation controls cover all seven finite local-space families. |
| Native charged DMRG | Additive, product-parity and joint-charge controls check physical states, energies and products against small full ED. Multiple native candidates, warm starts and orthogonality references currently require a common native sector. Cross-sector MPS combinations and translation-sector MPS are unsupported capabilities, not silently completed operations or evidence of absence of topological order. |
| Explicit coefficients and MES | These deliberately choose coherent vectors in a retained span. They are separate from energy collection and require no implicit change to the original archive. MES parity checks, candidate normalization, physical factor permutations and Gram coordinates retain their existing controls. Ordinary labels alone are not given fermionic superselection semantics. |
| Optional projector averages | Correlation `state: {q: ...}` explicitly selects a prefix/span average; `state_index` selects a pure column/candidate. These are different observables. The average is not substituted for a pure-state entropy, GSD count or MES state. |
| Physical S/T routes | The physical action is applied before projection; outside-span leakage and the supplied geometry/framing interpretation remain explicit. Matrix elements may connect ordinary symmetry labels without first superposing their states. Native MPS actions retain their stated charge-preserving limitations. No new general modular-extraction capability is inferred from this audit. |

“Parity-unresolved” here describes a **pure vector with both parity
components**, not a statistical mixed density matrix. Degenerate eigensolvers
can legitimately return a rotated pure basis. That fact alone is neither a
wrong lowest-k spectrum nor incomplete ground-space coverage. A basis-dependent
entropy needs its actual state and physical applicability; it is not determined
by the energy list alone.

## Repairs and dynamic evidence

The common entropy consumer now reads `schmidt_diagnostic` while retaining
null physical `value_nats` and `diagnostic_only_parity_mixed`. It does not
include those diagnostics in physical entropy spreads or convergence agreement.
The source marker preserves completed comparisons from the older consumer,
including their original null diagnostic. A new analysis can recover the value
from the unchanged original measurement and text-only history.

Public ED and MPS controls use nonzero binary entropy
`-0.64 log(0.64) - 0.36 log(0.36) = 0.6534181948...`, so accidentally returning
zero or null is observable. ED supplies a valid rotated full eigenbasis of
`H=0` at the solver boundary. The MPS consumer control runs actual DMRG, then
injects a controlled native pure state at the load boundary; it does **not**
claim that DMRG produced that state. The ordinary-charge controls independently
construct known pure states, and check both a cut with that binary entropy and
a region containing the whole nontrivial state, whose entropy is zero. An
implicit sector average would give a nonzero entropy in the latter case.

The agent's public `read` interface exposes the recovered diagnostic and the
native summary's explicit diagnostic scope. The latter needs no new parity
calculation: physical measurement already owns that check.
Original measurement bytes, saved state arrays and completed historical
comparisons remain unchanged. This checks the evidence an agent can consume;
it does not establish how a live LLM would interpret it. The role reference
now states the pure-state distinction and corrected correlation argument
semantics, without adding a new agent or decision framework.

Correlation analysis accounts for each bound source before decoding it and
includes output records, copies and spare capacity. Optional `memory_bytes`
records a prior estimate, not a grant or execution threshold. The same public
request computes identical moments with a 10 MiB estimate, a one-byte estimate,
or no estimate in text-only history. The 20,000-momentum control retains all
outputs. The measured follow-up estimate is 112,921,692 bytes versus about
14.7 MB of newly traced allocations; it also includes existing source storage
and conservative representation allowances. This is not an exact RSS bound
or a calibration requirement for another size.

## Qualification and handoff

Frozen `c3f19340` passes **341 affected tests** in 111.397 seconds
(112.08 seconds including process startup). This includes actual standard
eigensolves and native DMRG/contractions, conserved and translation sectors,
observables, topological measurements, public tools, input/history and jobs.
The child RSS maximum for that stage is 458,702,848 bytes. Ordinary G0/G1
passes on that source in 322.30 seconds. The final `0ecea99c` source passes
all **220 MPS, public-tool and history consumer tests** in 69.615 seconds,
including the summary clarification and the compressed ED pure-state control.
Its consumer-stage child RSS maximum is 440,041,472 bytes.
Four threads are configured through each process environment; small kernels
need not use every thread. Final-source G0/G1 passes in **311.07 seconds**;
the driver's cumulative child RSS maximum is 2,570,895,360 bytes. This is a
process maximum, not the concurrent sum or an isolated cost for every check.

Evidence is under `WORK/numerical-source-estimate-i7jm1kln`: the initial
reproductions, focused logs, memory probe, frozen-run driver and terminal
records. The verified runtime is reused in place. Disposable test inputs use
temporary directories; the task-only frozen checkout is removed after
the worker and passive watcher finish. Both tested source commits remain
reachable from the numerical branch. Scientific archives from prior studies
are not duplicated or rewritten.
The completed task retains 26 driver/log/result files totaling 3,797,999 bytes;
the test checkout has been removed after checking worker exit and a clean tree.

Remaining boundary: other solver/measurement paths still contain legacy
estimate-based refusal gates. They are explicitly recorded as implementation
debt against the corrected resource-estimation contract, not endorsed design.
Actual physical capacity and explicit user restrictions remain separate from
an estimate. Their repair requires tracing the affected callers, not relabeling
an estimate as a physical limit. Shared receiving/publication of this follow-up
remains with the full-chain owner.
