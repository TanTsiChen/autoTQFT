# Numerical cluster receiving by the full-chain session

This is numerical receiving of PR #227's ordinary PBS command boundary against
current numerical code. Theory tasks, environments and verdicts are outside
this report. Shared source identities and execution checks are recorded in the
[command-boundary receiving](shared-cluster-receiving-2026-10-11.md).

## Environment and execution

The existing independently configured numerical Python, real/complex SLEPc,
PETSc, TeNPy and native library installation is reused unchanged. This receiving
does not receive unhanded numerical development or install theory settings in
that environment. A separate final PBS command repeats all three stages with no
theory dependency overlay and no Julia environment variables; it passes and its
original result files pass the same independent local cold reads. Per-command
threads, physical inputs and scientific controls belong to the numerical caller. PBS manages the ordinary process lifetime.
The [numerical setup](../INSTALL_AND_OPERATE.md#numerical-environment-setup)
owns deployment instructions; machine values stay in private numerical records.

The controls use an authorized physical numerical compute host after scheduler
and process occupancy observations. Science and repeated state I/O use fresh
verified node-local workspaces; selected outputs transfer once, with byte checks.
Submission returns before computation; fresh clients inspect the same jobs.

## Scientific controls

The original [edge-qubit](../../harness/contracts/examples/lattice-v2/edge-qubits.json)
and [square-fermion](../../harness/contracts/examples/lattice-v2/square-fermion.json)
contracts supply the two physical controls; the fermion study fixes particle
number three and varies the stated density-coupling coefficient.

| Fixed physical control | Actual remote computation | Independent evidence |
| --- | --- | --- |
| Two-dimensional 2 by 2 edge-qubit toric-code control | Real-double matrix-free standard GD, eight returned states in dimension 256 | Exact ordered-operator dense reference; first four-state projector error `3.51e-15`, maximum energy error `1.34e-14`, maximum residual `1.26e-14` |
| Two-dimensional 3 by 2 nonuniform complex spinless-fermion model, fixed particle number three | Complex-double standard GD, three returned states in the 20-dimensional physical sector of dimension 64 | Exact ordered-operator reference; ground-ray projector error `4.24e-15`, maximum energy error `2.14e-14`, maximum residual `2.55e-14` |
| The same fermion model at density-coupling values `0`, `3/7`, `-2/5` | Three native finite-MPS solves with original-state reuse, save/load and regional entropy | Independent dense Jordan-Wigner reference; maximum state residual `2.44e-14`; subsequent local cold-read entropy differs by at most `3.34e-16` |

All three planned numerical stages finish in one ordinary sequential command;
its requirement covers their peak, not the sum of their sequential workspaces.
Twelve original result files (1,445,917 bytes) transfer once and match the remote
retained bytes. A separate local process reads both ED archives and all three
MPS archives with C/ED execution imports forbidden and DMRG solving disabled.
No solver rerun or producer job is needed to measure those saved states.

These are deterministic runtime, physical-input and retained-state controls.
They are not a new live-agent campaign, autonomous cluster-host qualification,
new lattice proposal, thermodynamic phase identification or release acceptance.

## Receiving record

Original inputs, command locators, runtime observations and selected outputs
remain under `WORK/shared-cluster-receiving-20261011-kw9tp11_`. The numerical
handoff is separate from theory's environment and task instructions. This
qualifies the listed remote consumers and their cold local readers, not the
confined agent host's automatic remote access or the numerical release.
