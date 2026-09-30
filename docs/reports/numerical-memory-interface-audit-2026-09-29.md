# Numerical memory interfaces and capacity receiving

## Conclusion and scope

Omitting a connection ceiling is supported; making every `memory_bytes` nullable
is not. PR #108's optional-ceiling correction remains valid after tracing the
CLI, operator, research launcher, policy validation, method planning, persistent
submission, native computation, retained measurement and review paths. The
[resource contract](../design/numerical-input.md#local-resource-planning) now
records each interface's meaning and omission rules.

This audit starts from PR #108 `dd0777c7`, the isolated CLI/operator supplement
`aee8938d`, and full-chain combined `d2efdaad`. Its additional implementation is
`396e1419`, received into the combined consumer as `f075cc39`. No numerical-owner
source, running campaign, live pool, scientific request or remote PR is changed.

## Historical cause and current responsibilities

The earlier resource preflight used memory as a study ceiling and copied pool
capacity into numerical policy. The subsequent requirements-versus-capacity
change, received at `ec00a578`, separated numerical priors, optional connection
ceilings and actual job requirements. The old CLI/operator requirements and
part of preview's allocation logic remained. This was an incomplete migration
of responsibilities, not evidence that native solvers accept arbitrary nulls.

The current connected execution chain is:

1. The operator authorizes positive aggregate pool capacity and may supply an
   additional positive connection ceiling. An omitted ceiling remains absent
   through preparation and reconnection; it does not freeze observed capacity.
2. Numerical policy and the selected experiment determine H, geometry, size,
   method and solver settings. An optional top-level memory prior may be omitted;
   a supplied JSON `null` is invalid. Iterative ED still requires a positive
   `low_energy.memory_bytes`. That value can select equivalent CSR/matrix-free
   representations and cache use; it cannot reject a physical candidate.
3. The numerical method estimates its complete configured workspace. Submission
   adds the driver and text context, then records a positive job requirement.
   An explicit estimate revision is distinct from permission to use more memory.
   The existing unknown-estimate fallback uses the connection ceiling or pool
   capacity; it is not a newly qualified cost estimate.
4. C alone checks the selected job against current authorized capacity,
   additional restrictions, outstanding reservations and host availability.
   Temporary occupation leaves the original request prepared. The existing
   harness retries such waits; requirements needing review reach the agent.
5. The detached job receives numeric memory/thread metadata. Estimate overruns
   are observations, not kill instructions. Collection and measurements retain
   the original science. Native MPS and ordinary measurement priors may be
   absent; that does not make C reservations optional.

The existing `low_energy_run reopen/assess --memory-bytes` interface remains
required. This receiving changes neither its reconstruction contract nor
archived solver settings. No new manager, default host quota or global variable
is introduced.

## Confirmed defects and repairs

The already tested `aee8938d` removes the CLI's mandatory connection flag and
the operator's mandatory environment setting. Both now use the optional ceiling
already supported by `numerical_jobs.prepare` and the research launcher.
Explicit restrictions are preserved.

The deeper audit reproduced a separate pre-existing false preview verdict.
With a 512 MiB pool and 384 MiB available, preview reported
`waiting_for_resources` for a four-state job requiring 201,367,712 bytes.
The actual submission, computation and collection succeeded under that same
resource observation. Preview was comparing the whole pool or explicit ceiling
with free memory, instead of a selected job requirement. A ceiling above free
memory does not imply that an affordable calculation must wait.

The repair removes that duplicate `admission` verdict. Preview retains caller
ceilings, unchanged policy, numeric resource observations and supplied-instance
preflight. `LocalExecution.submit` remains the single admission owner. Existing
views and instructions are updated; historical reports are not rewritten.
This avoids implementing a second admission classifier or changing solver
parameters to satisfy an incorrect preview result.

## Independent validation

At clean combined implementation `f075cc39`, all **31** selected tests pass
without skips in 18.269 s of process time. They cover CLI/operator omissions and
explicit limits, invalid null numerical priors, mandatory numeric job requests,
real submission/collection, temporary pressure, pool growth, frozen requests,
thread resolution and reconnection. The new preview regression also executes
and reopens the affordable control with both omitted and explicit ceilings.

Independent public Worker/C controls run six actual dimension-64 calculations
with omitted connection ceilings, then collect, measure one-region entropy and
reopen the original results:

| Requested method | Numerical prior | Selected representation | Outcome |
| --- | --- | --- | --- |
| Complete ED | Omitted | Dense | Computed, measured, reopened |
| Sparse iterative ED | 512 MiB | Sparse | Computed, measured, reopened |
| Matrix-free iterative ED | 512 MiB | Matrix-free | Computed, measured, reopened |
| Native finite DMRG | Omitted | MPS/MPO, bond cap 8 | Computed, measured, reopened |
| Automatic iterative ED | 1 byte | Matrix-free | Computed, measured, reopened |
| Automatic iterative ED | 512 MiB | Sparse | Computed, measured, reopened |

The extreme one-byte prior is a semantics control, not an operating
recommendation: its actual C requirement is 203,677,952 bytes. All six jobs
retain positive numeric requirements and null additional ceilings. Original
task bytes remain unchanged. These six controls, the four-state preview probe
and five policy-validation cases complete in 10.229 s. The initial invocation
used a Python environment without the optional native ED dependency; it
reported an operational nonresult. The configured joint numerical runtime
passes the corrected invocation without a package or production-code change.

Source-lifecycle, changed-file privacy and whitespace checks pass. Work key
`fullchain-capacity-receiving-0cvhldan` retains small drivers and text results;
disposable job/state directories are removed by their fixtures. This is bounded
native and public-interface receiving, not a new live-agent E2E, full release
gate, estimator calibration or topological-phase qualification. Remote
publication and the numerical owner's separate six-case campaign remain
outside this acceptance.
