# Z14 seed-trial input freeze and bounded feasibility observations

Date: 2026-09-01

## Outcome

The exact source-blind Z14 target, finite numerical plan, and mechanical seed
proposal are frozen and rederived by the Python control owner. The existing
Julia exact branch/seed kernels independently reproduce all 36-by-4 mechanical
directions without owning the plan. Exact implementation commit `0b0e0753`
passed a clean frozen-safe-copy full gate, after which global ordinal 1
completed in visible `tmux` and an identical invocation deeply reopened its
complete checkpoint without a new numerical evaluation. Exact successor
commit `88a08b57` then passed the same gate and completed all four mechanical
directions of that first exact branch: all four reached the frozen coarse
iteration limit, and a final invocation deeply reopened four complete slots
while evaluating zero. These are mechanical feasibility, observability,
conservative-resume, and route-diagnostic observations, not an LLM comparison,
category result, negative result, exhaustive search, or novelty claim.

The exact bindings are:

- target: `cyclic-near-group-equation-target-sha256-4a53ae33fa979b62cdc425f84df8ca9173c92a63460fabd51a8ce4c13883763e`;
- plan: `cyclic-near-group-z14-seed-trial-plan-sha256-f6c3cbb4c4bc34d0a4c5b99601a4c3e4e4eef5b9b7ba01768e4b47ddf0cebcd4`;
- mechanical proposal: `cyclic-near-group-z14-seed-proposals-sha256-e6e5aa56bcc870113b29cc4787749cfc15c6903b015864e507ca0a76648bf2b3`.

The canonical plan is 3,968 bytes with SHA-256
`96aaa69273425080b4366e6102c648a727ead5064eb22b09c684134b95fb5c51`.
The canonical proposal is 40,780 bytes with SHA-256
`484453620b2e7a8cdcf73b0a7c0f0d22d39bbee4920bd1e3575ccd1ca18ecb7c`.
The Python control owner reconstructs both byte strings from the selected
target. The Julia exact target and seed kernels independently enumerate the
same 36 branches and reproduce every encoded mechanical direction; they do not
reconstruct or own the execution plan. The frozen Z5 plan and mechanical
proposal remain byte-identical, and their Julia campaign/generator owner was
not generalized into the Z14 control plane.

## Fixed scientific denominator

The target contains 36 exact base branches. The sole proposal arm is the
deterministic source-blind mechanical control, with four normalized polar
directions per branch and 144 slots in total. There is no LLM arm in this
trial. An LLM share will not be inferred before the separate real-model
calibration and this mechanical feasibility boundary are observed.

Every slot uses one fixed route:

- coarse refinement: 256-bit arithmetic, 72 target bits, at most 80
  iterations and 4,500 residual evaluations;
- fine refinement, only after coarse convergence: 2,048-bit arithmetic, 480
  target bits, at most 30 iterations and 1,800 residual evaluations;
- exact recognition through the frozen degree/height schedule ending at
  `(64, 128)`, with enclosure radius `2^-420`;
- literal-zero verification of every exact `b` residual; and
- complete `F` compilation followed by the general matrix pentagon verifier.

A stopped or unsuccessful slot has no category-nonexistence or other negative
meaning. A reconstructed invariant is not a complete category until the
complete `F` presentation and general verifier both return positively.

## Cost observation and controls

A nonpersistent first-branch/first-mechanical-direction probe used the frozen
coarse precision and target with an 80-iteration, 4,500-evaluation cap. It
returned `ITERATION_LIMIT` after 80 accepted iterations, 80 Jacobian builds,
and 4,241 residual evaluations, with maximum residual about `0.379498`. The
probe took about 20 seconds on the observed workstation. This estimates route
cost only; it is not retained scientific evidence and has no negative meaning.

The measured order-14 finite-difference cost is 53 residual evaluations per
accepted Jacobian iteration after the initial evaluation. The 4,500 coarse cap
therefore contains the intended 80-iteration path without leaving the solver
unbounded. Worst-case serial coarse work over all 144 slots is on the order of
an hour under this one observation, before fine recognition, compilation, or
verification; it is not an ETA.

## Formal one-slot result

The formal preflight fixed the following portable bindings:

- implementation commit: `0b0e0753`;
- request: `cyclic-near-group-z14-seed-slot-request-sha256-216fccc2ae4a2c1cabba20d78354c042a2972d5b90ed053c2b2cd699fc593049`;
- outcome: `cyclic-near-group-z14-seed-slot-outcome-sha256-153e90acd9d92d8350658e10564e2937b72e8c5d0ed430ea676fd0dee42f462a`;
- arm and ordinal: `mechanical_control`, global ordinal 1;
- branch and seed: `z14-plus-14-p1-q13-c1`, slot ordinal 1,
  `uniform-linear-grid`; and
- terminal state: `COARSE_NUMERICAL_MISS` with coarse status
  `ITERATION_LIMIT`.

The coarse call used 256-bit arithmetic and returned after 80 accepted steps,
80 Jacobian builds, and 4,241 residual evaluations. Its numerical progress
clock recorded 19,038,551,250 nanoseconds. The maximum residual was
approximately `0.3794979892503668761`, the residual norm approximately
`0.6322022272575632131`, and the last step norm approximately
`1.098822175027797e-10`. Fine refinement is absent; exactification is
`NOT_RUN`; no complete F-symbol presentation or verifier input was produced.
Every authority flag is false, and no partial numerical state was persisted.

The subsequent identical invocation emitted a deep-reopen start and return,
validated the whole checkpoint with the current Julia implementation, reused
the one complete slot, and evaluated zero new slots. It emitted no second
numerical-refinement event. This is the intended narrow resume result: only a
complete local slot under identical request and implementation bindings was
reused.

The persistent input controls prove:

- exact Python plan/proposal construction, schema binding, canonical bytes,
  and equality of every proposal direction with the Julia exact seed kernel;
- rejection of budget, seed, identity, and same-content-ID target mutations;
- an order-14 fake resource-limit return before any Jacobian is built; and
- unchanged Z5 artifact bytes and focused Z5 execution behavior.

## Executable boundary and remaining scope

The frozen plan declares serial execution, at most one fresh slot, at most four
new slots in an identical resumed invocation, and a five-minute first
periodic in-slot report with intervals increasing to at most thirty minutes;
start/return/failure events remain immediate. The Python owner now consumes
the exact frozen bytes through the shared Julia-process adapter and binds the
backend profile, source closure, project, manifest, executable, optional
sysimage, and platform before the solver call. It atomically publishes only a
complete slot checkpoint and requires identical request bytes plus current
Julia deep validation before reuse. Partial numerical state, interrupted
compilation, complete categories, and published databases remain outside this
resume boundary. The legacy Julia Z5 campaign CLI is not a Z14 execution path.

Focused controls cover fake process failure, launch failure, missing output,
malformed progress, exact request mutation, rebound checkpoint mutation,
source firewalling, and the complete 1--144 ordinal range. The shared
seed-evaluation success path also proves that Z14-specific provenance is used
by both generation and validation. A real Julia validate-mode control
independently rederived all 36-by-4 directions and deeply reopened a synthetic
complete coarse-miss outcome. That control did not execute a numerical slot
and does not establish convergence or any scientific result.

The formal numerical phase finished before the first five-minute periodic
interval, so its immediate start and terminal events were sufficient; this
run did not exercise periodic or increasing-interval progress. At that
preflight the other 143 mechanical slots remained unopened, and the owner
deliberately handled one exact ordinal despite the plan's four-new-slot resumed
maximum. Expansion therefore required a separate science decision and a
minimal serial plan-level owner rather than a generic campaign framework or
an unattended full denominator. The LLM proposal arm remained unopened.

## Same-day fixed first-branch successor

The one-slot miss did not distinguish a weakness of that seed direction from
a broader weakness of the frozen numerical route. The selected next
denominator is therefore exactly the four mechanical directions of the same
first branch, global ordinals 1--4. It is a route-feasibility sample, not a
branch-completeness, target-completeness, or method-comparison denominator.

The existing Python slot owner now has a minimal serial consumer for this
selection. `sample-start` creates only ordinal 1 under the frozen fresh cap.
`sample-resume` requires a contiguous slot-directory prefix, deeply reopens
each complete checkpoint with the current Julia checker, and evaluates the
missing suffix through ordinal 4 under the frozen resumed cap. If a slot was
interrupted before its atomic checkpoint, that whole slot is recomputed. No
partial numerical state, aggregate checkpoint, new schema file, generic
campaign, or concurrent scheduler was added.

Focused fake-backend controls establish one-new fresh execution, one-reused
plus three-new resumed execution, four-reused plus zero-new deep reopen,
noncontiguous-prefix rejection, and stop-before-next-slot behavior on backend
failure. All authorities remain false.

Exact implementation commit `88a08b57` passed the clean frozen-safe-copy full
gate before the real serial sample. The fresh invocation evaluated ordinal 1.
The resumed invocation deeply reopened ordinal 1 and evaluated ordinals 2--4.
The resulting complete-slot observations are:

| Global ordinal | Mechanical seed | Numerical seconds | Maximum residual | Residual norm |
| --- | --- | ---: | ---: | ---: |
| 1 | `uniform-linear-grid` | 18.869 | 0.3794979892503669 | 0.6322022272575632 |
| 2 | `uniform-cyclic-grid` | 19.113 | 0.3670824110058910 | 0.6159075114422893 |
| 3 | `branch-linear-ramp` | 18.744 | 0.3670824110058910 | 0.6159075114422893 |
| 4 | `branch-quadratic-alternating` | 18.897 | 0.3794979892511976 | 0.6322022272575632 |

Every slot returned `COARSE_NUMERICAL_MISS` with status `ITERATION_LIMIT`
after 80 accepted steps, 80 Jacobian builds, and 4,241 residual evaluations.
The numerical phases totaled 75.623 seconds. Fine refinement is absent,
exactification is `NOT_RUN`, no complete F-symbol presentation or verifier
input exists, and every authority remains false. The content-bound request and
outcome pairs are, in ordinal order:

1. request `cyclic-near-group-z14-seed-slot-request-sha256-fb1cbb4231c3d2d55b4c4145814ce824cbb0697ca15d54056c411c62d383c36f`;
   outcome `cyclic-near-group-z14-seed-slot-outcome-sha256-dcc071581c2d2e71865368233e2b4b1179904fe9d50d85a1d8942732256dc53c`;
2. request `cyclic-near-group-z14-seed-slot-request-sha256-f5cef1a5193b3a08681ddcc556a4920c425a5df21e5ecc7fe0fd10017c37756e`;
   outcome `cyclic-near-group-z14-seed-slot-outcome-sha256-f65aa32aeabc80f8ffae8684b28fa297cdc16fca58c4f70dc6af6fa66f78e4e5`;
3. request `cyclic-near-group-z14-seed-slot-request-sha256-2a41f8ed159eae9fae34dea9b4a4c1a9cf31b15277e85d325ce76f0b45b8c037`;
   outcome `cyclic-near-group-z14-seed-slot-outcome-sha256-de458de0b86d1f8bdd0e1d9bdc0e43563fe16729e0e0edd764beb414f46a2860`;
4. request `cyclic-near-group-z14-seed-slot-request-sha256-e4acc50790c005f3436f0cc6493943eaa1e04c0d79fe6cd213d5e73f13a178b5`;
   outcome `cyclic-near-group-z14-seed-slot-outcome-sha256-7f3745447e4605d1ee31fcd9fc3daaf30da3fd93c5c17329be55236beb12a464`.

A final identical `sample-resume` deeply reopened all four checkpoints with
the current Julia implementation, reused four complete slots, evaluated zero
new slots, and emitted no numerical-refinement event. This closes the fixed
four-direction mechanism and observation. It shows that all four selected
starting directions did not reach the coarse target on this branch under the
current route and frozen budget; it does not show that the branch has no
solution, that Z14 is not categorifiable, or that the other 140 mechanical
slots or an LLM proposal would fail. The next Z14 step is route analysis on
this bounded evidence, not automatic denominator expansion. The other 140
mechanical slots and every LLM slot remain closed.
