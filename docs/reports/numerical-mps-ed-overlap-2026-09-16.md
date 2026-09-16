# Retained ED/MPS state comparison and research qualification

This development unit over `6706f015` gives the numerical research role a
public small-system state comparison that previously existed only in developer
evaluators. It qualifies that measurement, not autonomous scientific judgment
or the complete C lifecycle. The existing `measure` tool and MPS method own
the change; no solver, controller, dependency or new module is introduced.

Detailed inputs, source snapshots and logs are retained under
`WORK/numerical-mps-research-_f1246gv`. Original numerical states come from
`WORK/numerical-dmrg-lifecycle-ujfjimor`, described in the
[preceding convergence report](numerical-dmrg-research-receiving-2026-09-16.md).
`source-02` runs the retained-Hu receiving; `source-03` runs the DSH control;
`source-04` contains the final numerical guards. Their source patches remain
with the evidence. Later report and coordination edits do not change numerical
source bytes.

## Scientific comparison

`measure(kind="ed_overlap")` selects one current or historical MPS `plan`,
an original ED `other_plan`, explicit prefix counts `qs`, and a memory allocation.
The physical Hamiltonian, geometry and chain coordinates must agree. The
original ED sector and spectral coverage remain bound to the result.

For each selected prefix, standard double-precision SVD determines its rank
and orthogonal projector. The output retains original-column overlaps, Gram
defect, projected weight and the direct residual distance to that span.
Rank detection does not replace or silently orthogonalize the archived ED
columns. Selected physical coordinates are not renormalized: weight outside
the ED coordinate set contributes to the distance. Membership alone says
nothing about whether a selected span is a physically relevant ground manifold.

The comparison uses native TeNPy full-ket contraction and standard SciPy SVD.
Its separate estimate includes retained states, native intermediate bond
dimensions, the full physical ket, SVD workspaces and runtime/headroom.
The public tool checks load cost before opening states, then contraction cost
before expansion. In particular, a small ED charge sector does not remove
full-ket cost. This is an optional affordable reference measurement; ordinary
DMRG and MPS contractions do not require it. Insufficient allocation leaves
the comparison unavailable without terminating a solve.

## Original Hu states through the public tool

The same periodic hard-core-boson model at 3x2 cells and N=3 has physical
dimension 4096 and charge-sector dimension 220. Its complete retained sector
ED supplies prefixes q=1, 2 and 220. The first two energies differ by
approximately 4.30002e-4. The following are mathematical prefix comparisons,
not a twofold-GSD or bulk-gap determination.

| Retained MPS | Distance to lowest single state | Distance to lowest two-state span | Weight in two-state span |
| --- | ---: | ---: | ---: |
| chi=2, product start | 0.9554580124 | 0.8710688428 | 0.2412390710 |
| chi=16, warm refinement | 0.5801306495 | 1.534346856e-4 | 0.999999976458 |
| chi=16, independent start | 0.6413135439 | 1.993937746e-4 | 0.999999960242 |
| Additional native Lanczos sweeps | 0.5423763149 | 1.537230330e-4 | 0.999999976369 |
| Additional native dense-block sweeps | 0.5423766522 | 1.537271442e-4 | 0.999999976368 |

All full-sector distances are below 1.7e-15. The single-state distances and
two-state weights agree with the preceding developer evaluator within 2e-12.
The control prepares a fresh history-only research context, performs five
public measurements, freezes analysis and reopens the result. All 80 original
files remain unchanged and no new eigenproblem or DMRG run is executed.
This makes a useful convergence distinction accessible to the research role;
it does not demonstrate that a model will interpret it correctly.

Receiving takes 3.183 seconds internally, 3.541 seconds including its wrapper,
with four library threads configured before imports. The whole developer
process peaks at 364,167,168 bytes; the largest per-measurement estimate is
363,740,196 bytes. The wrapper includes preparation, evaluator data and all
five measurements, so these scopes differ. The approximately 0.12% excess
does not qualify a strict whole-process upper bound; it is retained explicitly,
without tuning a margin to this one observation. Both fit the 2 GB allocation.
Actual C receiving and complete worker-cost qualification remain separate.

## Qualification and limitations

All 25 MPS tests pass in 22.034 seconds. Existing full-ED controls now exercise
the comparison for all seven finite local-space families, real/complex actions
and fixed additive/parity/joint sectors. New controls cover omitted coordinate
weight, nonorthogonal and rank-deficient spans, reduced-precision rejection,
physical-model mismatch, pre-load refusal, retained measurement failure,
source/coverage/request tampering, and history reuse. A 64-site product-state
control refuses the inaccessible full ket before contraction despite a
one-coordinate ED reference. Three final focused controls pass on `source-04`
in 1.491 seconds; no additional numerical changes follow them.

Of 135 affected ED/history tests, 133 pass. The same two native partial-ED
controls remain blocked by PETSc's prohibited host query; the batch is not
reported as passing. TypeScript build and all three structural inventory/policy
checks pass. One selected existing DSH history test passes with a real host and
Python worker plus a scripted model (3.222 seconds including wrapper). Its
other 15 tests are unselected. This is execution qualification, not real-model
reasoning evidence or a full ordinary-gate pass.

The actual-role attempt uses the preferred local login and the configured
`gpt-6-astra`/`max` model, with the genuine unfinished four-run study restored.
All four solve slots are already used; original smaller-size evidence remains
available. The separate evaluator criteria are withheld, and no target category
or desired numerical answer is supplied. The host restores the context but
model transport fails after 16.293 seconds, before any scientific tool call or
judgment. The startup policy canary is the only tool event. The failed attempt
is retained; it supplies no autonomous success or scientific model-failure
claim. The error is not a quota signal, so no fallback login is selected.

A fresh process-inspection preflight also confirms the current environment
still blocks actual C admission/collection. There is no process-query bypass,
manual reservation release or replacement scheduler. The next dependent work
remains actual C lifecycle receiving, same-role cost-aware ED/DMRG research
and joint supported-version qualification. Advanced MPS TEE, MES and S/T
remain separate later work; this comparison implements none of them.
