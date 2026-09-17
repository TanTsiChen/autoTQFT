# Numerical resource preflight

The existing numerical owners now connect read-only compute-resource
observations to an executable size/method preflight. This is the first bounded
F planning increment. It does not complete scientifically useful finite-size
scaling or choose a thermodynamic phase.

## Implementation and boundaries

The baseline is published main `4575bb44` plus the qualified excited-window
integration `c5ccedfc`. No physical contract, category input or proposal role
changes. No new module or scheduler is introduced.

- `LocalExecution.resources` returns numeric pool capacity, outstanding
  reservations and current host observations. It never releases a reservation,
  including when job status is unknown. It follows C's existing conservative
  admission arithmetic, charging reservations in full; this can underestimate
  headroom rather than claiming exact resident-memory accounting.
- `numerical_jobs.preview` combines those observations with explicit caller
  ceilings and proposes a policy for a fresh task. The original task, its blind
  history and its complete shape/role list stay unchanged. No job is prepared
  or submitted. Submission checks current capacity again.
- The optional study `memory_bytes` ceiling covers dense and low-energy
  preflight. A solver suballocation must fit it. `first_round` retains every
  requested shape, method-specific estimate and unavailable result. A preferred
  dense pilot can use an explicitly enabled partial method when its dense
  estimate exceeds memory; the reason remains in the request.
- Dense estimates cover exact-column assembly, full eigenvectors and numerical
  validation work. Matrix-free estimates include the requested initial block
  and auxiliary columns. Compiled local storage, growth and observable costs
  remain separately checked. These are representation-specific planning
  proxies, not measured peaks or rigorous upper bounds.

The wall ceiling is retained without inventing a runtime forecast. There is
no automatic choice of scientific shape family, scaling fit, solver retuning
or DMRG parameter selection. A resource-ready initial request may still fail
later compilation, convergence, growth or current-host admission.

## Controls

All 142 affected numerical tests pass in 33.20 seconds. They cover unchanged
solver/archive behavior, padded blocks, invalid allocations, dense-to-partial
selection, memory refusals before matrix allocation, requested-size retention,
and a resource-preview policy executed through the actual C backend. Fresh
collection and separate blind analysis retain the original outputs. A lost
compute-driver control confirms that resource observation cannot release its
reservation. Zero or unavailable observations never invent a positive budget.

The boundary registry classifies the study-level memory option with numerical
resource allocation. Its scope explicitly separates initial readiness from
scientifically adequate size coverage. Registry discovery and phase-gate
controls pass after adding the initially omitted CLI entry.

These controls use small physical spaces; large dimensions in the preflight
control are evaluated without constructing H or solving. No actual-model
inference is used for this engineering qualification.

## Retained-candidate preview

A separate preview consumes only the anonymous physical input retained by the
previous honeycomb partial-study episode. Its numeric request includes five
shapes and a small full-spectrum pilot, with initial returned count two,
optional two auxiliary working columns and a maximum returned count of 24.
These are local experimental allocations, not defaults or target multiplicity.
Current observations reduce the requested 32-GiB ceiling to about 22.3 GiB.

| Requested shape | Hilbert dimension | Initial method | Preflight outcome |
| --- | ---: | --- | --- |
| 2 by 2 | 256 | Complete dense pilot | Ready |
| 2 by 3 | 4,096 | Matrix-free partial spectrum | Initial block ready |
| 3 by 3 | 262,144 | Matrix-free partial spectrum | Initial block ready |
| 3 by 4 | 16,777,216 | Matrix-free partial spectrum | Initial estimate exceeds allocation |
| 4 by 4 | 4,294,967,296 | Matrix-free partial spectrum | Initial estimate exceeds allocation |

Every original shape remains in the proposed policy and report. No solver or
job is launched. The 3-by-3 estimate is about 0.66 GiB for this initial working
block; larger pilot-informed windows and later block expansion cost more.
It is not the peak measured by D's wider-window experiment.

The preview exposes a scientific planning limitation: two accessible square
sizes plus one rectangle do not by themselves establish robust two-dimensional
scaling. Aspect ratio, parity, spectral coverage and candidate-manifold choices
need separate analysis. The next numerical work should compare useful shape
families and qualified representations within the allocation, then run and
assess a stated study. It must preserve excluded sizes and competing physical
explanations. Nothing here supplies a positive bulk-gap extrapolation or an
exact finite-size ground-state count.

Local inputs, preview, tests and qualification logs are retained under work key
`fullchain-ed-study-tgofrydz`. Earlier numerical archives remain immutable.
The separate theory worktree and its Z13 computations remain untouched.
