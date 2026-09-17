# Deterministic first numerical round qualification

The initial numerical study now has an executable fixed order, selected
measurements, resource routing and explicit missing-method outcomes. It runs
without an LLM through the existing numerical worker. The
[protocol](../design/first-round-numerical-protocol.md) specifies the rules and
their scientific limits; [operating instructions](../INSTALL_AND_OPERATE.md#independent-numerical-session)
give the commands. The physical lattice contract and target interpretation
remain separate from the numerical policy.

## Implemented and exercised boundary

`first_round` resolves the prescribed size sequence, screens every spectral
prefix, allocates probes, compares sizes and checks TEE/modular/chiral
prerequisites. `first_round_observables` measures complete parity-even onsite
projected matrices, all pairs of those operators, and ordinary total EE/ES on
explicit physical regions. It handles graded fermionic region permutations.
Both use the existing full finite dense eigensolver; no replacement ED kernel,
DMRG adapter or new physical-model grammar is introduced.

The worker enforces the next `guide` command. Ready baseline skipping,
coupling changes, premature freezing and execution after freezing are refused.
Policies and compiled rules are retained before execution. All actual attempts
are bound in the frozen analysis; all proposed sizes remain in the report,
including preflight refusals and unexecuted ready sizes. Numerical errors and
unavailable measurements remain distinct from physical counterevidence.

The handoff reader carries the compiled rules, final report and per-run
observations into the separate target-aware catalogue. A first-round study
cannot silently omit those artifacts. Changed bytes and a deliberately omitted
report with recomputed parent bindings are both rejected. These are integrity
and completeness checks, not a proof of the numerical methods or a DB decision.

## Controls

All 61 focused Python tests pass across the first-round, numerical-program,
study-handoff, reference-study and physical-input modules. The 17 first-round
cases include the following independent scientific and routing controls:

- A two-spin ferromagnet has locally distinguishable q=2 states. After a GHZ
  basis rotation, equal diagonal expectations do not hide the off-diagonal
  onsite projections or the unchanged scalar-deviation norm 0.5.
- A Bell ground state has ordinary total entropy ln(2) and Schmidt probabilities
  (1/2, 1/2). Its record contains neither a TEE estimate nor a chiral estimate.
- A four-factor fermionic pure state gives the explicit sign from permuting
  the middle occupied modes. The graded Schmidt matrix has rank 2 while the
  ungraded permutation in this control has rank 1.
- A toric-code reference selects q=4 without target data and is onsite-scalar
  to numerical precision; no thermodynamic or phase conclusion is assigned.
- Ordered complete spectra retain competing q values, diagnostic error margins,
  broad prefixes and missing exterior levels. Partial/unqualified spectra and
  invalid allocation ratios are rejected.
- Physical cut membership uses coordinates and factor identities. Unknown
  conditional-method facts are refused; ordinary spectra/entropy do not enable
  TEE, S/T or chiral extraction.
- Solver quality failure stops dependent measurements and growth. A local
  estimator failure or probe-budget deferral preserves the spectrum and an
  independently feasible ordinary entropy measurement.
- Unaffordable size proposals are recorded without eigensolver calls. Infinite
  unprojected boson inputs produce no execution. A standalone driver performs
  two actual finite sizes and freezes the resulting study without inference.

The TypeScript build and all 33 DSH integration tests pass. The actual pinned
CLI now exercises both manual and first-round numerical modes with a scripted
model and real worker. The first-round control follows `guide`, executes the
new observations and freezes a conforming manifest containing the compiled
input binding. It also checks forbidden tools/resources, exclusion of ambient
target context, post-freeze refusal and worker disposal. The intentionally
unsafe ambient-loader overlay exposes its synthetic canary in both modes,
qualifying the negative detector. The scripted caller was corrected to consume
the worker's actual `status: frozen` response before probing a forbidden late
plan. No actual LLM or real authentication file was used in this increment.

Lifecycle, development-entry and validation-policy checks pass. The focused
suite is the qualification scope here; this report does not claim a new whole
theory gate, an OS sandbox or arbitrary-code execution isolation.

## Retained standalone executions

The external work key `deterministic-first-round-l3_5o3y3` contains the three
studies, their raw arrays and complete reports, a qualification summary, and
copies/bindings of the five changed or reused numerical/handoff source modules.
These are executions of the integration working tree based on `dc2f13e3`, not
a claim that the base commit alone contains this implementation or that five
source bindings inventory the entire environment.

The trial selected dimension/cell/run limits 256/4/3, quality tolerance 1e-9,
allocation ratio 0.1 and probe-element limit 1,000,000. These are this test's
settings, not production defaults or a recommended system-size ceiling.
Each task contained only its normalized physical model and numerical policy.
No category or desired multiplicity was available to the driver.

| Physical input | Actual executions | Allocated finite q | Additional observations |
| --- | --- | --- | --- |
| Binary-cell size control | 1-by-1, dimension 4; 2-by-2, dimension 256 | q=1 at both sizes | Ordinary EE zero on the chosen cuts; q=1 local scalarity explicitly vacuous |
| Released edge-qubit reference | 2-by-2, dimension 256 | q=4 | Maximum onsite scalar deviation about 7.24e-16; the measured eigenvector cut entropies are about 2.07944 nats |
| Original retained honeycomb proposal, unchanged | 2-by-2, dimension 256 | q=1 and q=2 | q=2 maximum onsite scalar deviation about 2.83e-6; individual cut entropies about 0.83513–0.84122 nats |

All four executions pass finite eigensystem quality, compute local and ordinary
entanglement diagnostics and freeze successfully. Each subsequent proposed
size beyond the trial's cell budget is recorded before matrix assembly. The
binary control has two-size comparison data; the other cases explicitly have
insufficient sizes. All three numerical archives reopen successfully, including
their new report and raw-array bindings. The original proposal and previous
numerical studies are unchanged.

These are measured finite-prefix and eigenvector properties. In particular,
the honeycomb result does not select a target quartet, identify a topological
phase or disprove its thermodynamic hypothesis. Small onsite deviations do not
establish indistinguishability on all local supports. The edge-qubit entropy is
an ordinary cut entropy, not a TEE extraction. Every trial leaves gamma, bulk
gap extrapolation, topological GSD and chiral attribution unassigned; all
TEE/modular/chiral requests retain their missing prerequisites.

## Remaining numerical capabilities

The deterministic sequence is a usable initial guide. Controlled scaling,
geometry/genus comparisons, perturbation stability, larger-support and odd-odd
fermionic probes, TEE estimators, ES interpretation, modular actions/paths and
chiral/dynamical responses require separately qualified numerical methods and
study policies. A later adapter may improve allocation or measurement cost;
it must preserve the target-blind boundary, original observations and explicit
nonresults. The lattice proposer receives the frozen numerical analysis and
separate target-aware assessment through the existing feedback path.
