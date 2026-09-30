# Native workspace and complete numerical-job costs

## Follow-through: native dense branches

The strict numerical-release review on `945e11e3` removes two provable
overcounts without changing the contraction-packing reserve below. TeNPy's
combined two-site dense construction contracts the already counted left/right
effective actions directly; it does not form the uncombined pre-right-environment
temporary. For the default solver, earlier dense calls also obey the native
local-dimension threshold, rather than using the eventual larger Lanczos bond
cap for that temporary. Unknown charge populations still use dense upper
dimensions; observed sparse-state savings are not extrapolated to future states.

Four actual native controls cover real/complex arithmetic and combined/uncombined
contractions. Each uses dense and Lanczos local solves and agrees with small
complete ED within 8e-15 in energy. The recorded dense constructions have one
and three contractions respectively, and their native temporaries fit the
estimate. All 216 affected MPS/program/job tests pass.

On the unchanged current compiler, re-estimating the retained charged 6x6,
chi=256 request changes 13,912,677,550 bytes to 13,163,320,840 bytes; its dense
environment allowance remains 7,550,677,504 bytes. No new large solve is needed.
The earlier four-state-local underestimate control is also replayed through
the actual C API with its original retained state and three short native sweeps.
The method estimate is 890,345,800 bytes, complete-job estimate 995,342,840 bytes,
and sampled job peak 736,395,264 bytes. It waits for occupied thread slots,
then runs, is collected and reopens successfully. Changes to the compiler since
the historical experiment mean that its old cost is not a same-version baseline.

Evidence is under `WORK/numerical-strict-release-12e85l9p`: paired retained
estimates, native traces, focused tests and `cost-public-case`. This qualifies
the affected cost paths, not future OS peaks or DMRG convergence. Estimates
remain redundant concurrency requirements, never scientific acceptance or
automatic termination thresholds.

The full-chain receiving found a real non-mixer DMRG underestimate: a
3x3, 18-factor, four-state-local-space job at chi=64 used 1,371,095,040
sampled bytes against a method estimate of 1,118,173,320 bytes. This unit
repairs that observed gap and distinguishes method storage from the complete
C job. It changes no eigensolver, arithmetic precision, native DMRG parameter
or physical result. Broader autonomous numerical qualification continues.

Evidence is retained under `WORK/numerical-stable-capability-5mf2tspl`.
The baseline is `e8700593`; `source-cost` contains the native estimate change,
and `source-01` additionally contains the public complete-job estimate.
All sustained checks use frozen sources, persistent compute sessions and
passive watchers. Numerical jobs use four library threads. The development
pool retains its 32 GB maximum and no automatic memory/time termination.

## Native contraction accounting

Direct inspection of TeNPy 1.1.1's two-site effective Hamiltonian, MPO
environment contractions and compiled `np_conserved` helper identifies
contiguous BLAS operand packing in addition to contraction inputs and outputs.
Released buffers of different shapes can remain resident. The prior
three-intermediate allowance did not cover this observed non-mixer path.
The estimator now records its largest intermediate and a separate reserve for
two packed operands. Existing runtime and 25% allocator margins remain
explicit. Charge-block populations still use conservative dense bond bounds.
This is an empirical upper planning allowance, not a theorem about OS RSS.

The original completed chi=64 state was reused for a workspace control with
`max_sweeps=2` and `min_sweeps=1`; the native stopping convention executed
three sweeps. This short replay is not a convergence qualification.

| Retained native replay | Planned bytes | Process peak bytes | Elapsed seconds |
| --- | ---: | ---: | ---: |
| Original estimator | 1,119,293,640 | 1,265,336,320 | 97.807 |
| Corrected estimator | 1,423,380,680 | 1,154,809,856 | 97.445 |

Both executions make exactly 7,912 tensor contractions, 1,731 local matvecs
and 114 SVD calls. Every final MPS tensor and Schmidt array is bit-identical;
the energy is -39.960042709717946. All physical arrays remain complex128.
The peak variation between processes is not a performance improvement claim.
Applying the corrected estimate to the original full request gives
1,422,260,360 bytes, above its recorded 1,371,095,040-byte job peak.
The original state archive remains unchanged.

The first developer tracer failed while serializing NumPy integer shapes,
before optimization. Its failure is retained; casting trace metadata to plain
integers repaired instrumentation without changing production arithmetic.

## Complete public-job estimate

Connected numerical plans now expose `execution_resource_estimate` alongside
the original method `resource_estimate`. The former adds a 64 MiB allowance
for C's separate driver and sixteen times the serialized supplied task text
for simultaneously retained bytes, decoded objects and catalogue entries.
The method already accounts for its compute interpreter and native workspace;
retained binary MPS inputs are not charged this text expansion factor.
The research agent itself is outside C's measured job process group.

Submission checks the complete estimate when present. Historical plans retain
their original estimates and remain readable and reconnectable. No completed
result is regenerated to adopt today's estimate. Allocation remains distinct
from observed use, and overruns still request inspection rather than termination.
The margins are empirical and should be revised if another representative
execution exposes a discrepancy; a newly chosen size alone needs no cost test.

Two actual jobs through the public numerical/C interfaces qualify this scope:

| Original retained input | Method estimate | Complete estimate | Sampled job peak | Job seconds |
| --- | ---: | ---: | ---: | ---: |
| Hu honeycomb boson 3x2, N=3, chi=16, mixer | 355,626,940 | 458,578,444 | 290,488,320 | 9.161 |
| Full-chain four-state-local model 3x3, chi=64, no mixer | 1,423,380,680 | 1,528,378,200 | 1,193,230,336 | 96.548 |

Both original contexts reopen, native startup/sweep/output events are reviewed,
and the same original jobs are collected. All 80 and 77 original numerical
evidence files respectively remain unchanged. The first wider-job preparation
selected the wrong historical study ordinal and was refused before submission;
the corrected preparation derives that ordinal from the retained history.
This developer setup failure remains separate from production/job results.

All 48 MPS/measurement tests pass on the native-cost source. All 205 affected
public program, history, execution and job tests pass on `source-01`, including
a real job admitted with its complete estimate and refusal of a grant that
covers only method storage. Current TypeScript compilation passes. A package
manager attempted an unnecessary dependency install during initial build;
the direct installed TypeScript compiler builds the current source without
mutating the qualified dependency tree. Full version gates and autonomous
Hu-model qualification remain subsequent acceptance work.
