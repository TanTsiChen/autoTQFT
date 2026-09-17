# Retained MPS load memory accounting — 2026-09-17

This report qualifies the repair for [issue #47](https://github.com/TanTsiChen/autoTQFT/issues/47),
based on post-PR #43 main `ea95998b478feed9ca7227c5ea922d4b92db22e4`.
The proposition is sufficient pre-load accounting for native site-operator
storage in supported retained MPS archives. It does not certify a process RSS
bound or change the scientific qualification of a variational state.

## Defect and repair

`numerical_program.mps_source` previously reserved three times the MPS,
Schmidt and native-statistics estimates. Native `state.sites` also retains
local operators, which `mps.state_bytes` counts but this pre-load sum omitted.
A small bond dimension does not bound those operator matrices.

`mps.retained_site_operator_bytes` reads the existing HDF5 operator names,
block shapes and dtypes before native deserialization. It counts logical
array storage and the same per-block metadata allowance as `state_bytes`,
including per-site/operator aliases. Compression does not reduce the RAM
estimate. No tensor payload or native object is loaded to obtain this count.

The existing shared estimate now includes that storage before applying its
three-copy allowance. Its consumers remain the single-state loader,
warm-start/orthogonality planning and retained-state measurement planning.
The caller still supplies the runtime allowance and any resident-session
reserve. No new archive fields, migration, solver, scheduler or measurement
policy are introduced. Existing compact-JSON and native-dictionary diagnostic
archives have the same site layout and remain readable.

## Reproduction and qualification

The unchanged three-site diagonal model, local dimension 128 and bond cap one,
reproduces the review finding:

| Quantity | Bytes |
| --- | ---: |
| Former load estimate | 83,040 |
| Native state storage reported by `state_bytes` | 1,185,816 |
| Retained site operators, including block metadata | 1,181,952 |
| Corrected load estimate, including existing copy allowance | 3,628,896 |

These are storage-accounting quantities, not observed process RSS.
The new public regression fails on the original estimator
(`83,040 < 1,185,816`). Its bounded DMRG fixtures explicitly select the
native Lanczos local method; the public allocation includes the existing
retained solve-workspace reserve.

The regressions check:

- single-state and multi-state measurement admission before any native load;
- warm starts, orthogonality references and their simultaneous sum;
- a budget that fits either individual state but not both;
- sufficient-budget energy, local expectation and state-overlap preservation;
- real and complex operator blocks, additive charges, shared native references
  and compressed HDF5 datasets, with numeric-payload reads forbidden during
  preflight; and
- compact and historical native-dictionary diagnostics, with original archive
  bytes unchanged.

Detailed local evidence is under
`WORK/numerical-retained-mps-load-smgqne_x`: the original reproduction,
the valid failing regression, frozen `source-01` and focused test logs.
All 215 affected MPS, MPS-observable, numerical-program, numerical-job and
study-handoff tests pass without skips: 86.272 seconds of tests, 87.052 seconds
including the driver and 334,938,112 bytes of reported child-process peak RSS.
The run uses TeNPy 1.1.1 and four-thread standard-library environment ceilings.
The ordinary native pre-push gate validates the final outbound commit;
its publication result is recorded on the follow-up PR.

## Scientific and ownership review

This is an existing consumer's missing representation cost. The repair
preserves double precision, the physical model and native solver choices,
completed evidence and minimal C. It adds no scientific agent instructions
or research prerequisite. Issue #21 changes the Julia proposer stdout
boundary independently; shared coordination records are reconciled at merge.
