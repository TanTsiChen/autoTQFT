# Interacting subspace transport qualification, 2026-09-12

The public transport kernel at `b871a011` passes two nonconstant interacting
two-dimensional controls: spin-1/2 on an open 3x3 lattice and spin-1 on an
open 3x2 lattice. A new small interacting public-tool regression also checks
scalar and genuinely mixing two-state holonomies. No production solver or
measurement algorithm changes are needed for these controls.

## Independent finite-loop reference

Both larger controls use anisotropic exchange Jx=1, Jy=1/2, Delta=3/2,
single-ion coefficient D=3/4, and fields
hx=(3/5) cos(phi), hy=(3/5) sin(phi), hz=2/5. The generic physical model and
standard Hermitian ED consumer receive the parameters, without a special
model or path dispatch. Hamiltonians and states are float64 at the real
starting point and complex128 at genuinely complex points.

Let G be the sum of the physical Sz operators. The independently assembled
QuSpin Hamiltonian obeys H(phi)=U(phi) H(0) U(phi)*, where
U(phi)=exp(-i phi G). Thus its complete starting spectrum and rotated complete
eigenvectors provide an independent reference for every path point. The
coordinate adapter is checked against all native local Sz diagonals.

For an initial q-column frame V0, the connection in this rotating frame is
-i V0* G V0. Its finite bundle holonomy is therefore

`(-1)^(2 s N) exp(2 pi i V0* G V0)`.

The endpoint factor matters for the nine spin-1/2 sites. This relation tests
the implemented sign, endpoint closure, initial-frame convention and matrix
mixing. It is a developer qualification oracle and is not supplied to a
numerical research role or lattice proposer.

## Complete spectra, states and refinement

All 128 path points pass complete ordered-energy and eigenspace comparisons,
covering **79,424 returned columns**. The unchanged comparison tolerances are
energy 2e-10, subspace 1e-7 and cluster separation 2e-10.

| Quantity | Spin-1/2, 3x3 | Spin-1, 3x2 |
| --- | ---: | ---: |
| Dimension | 512 | 729 |
| Largest Hamiltonian-entry error | 2.71e-15 | 5.35e-15 |
| Largest energy error | 1.51e-14 | 2.85e-14 |
| Largest eigenspace error | 1.23e-11 | 7.16e-11 |
| Ground-state region entropy, nats | 0.256043383 | 1.171912077 |

Native QuSpin partial traces on the same retained states agree with those
entropies within 6.6e-14. These are entangled interacting source states.

The same retained 64-point grids supply nested 16/32/64-point paths. Every
transport reads existing arrays with eigensolvers and compilation disabled.
Errors below are matrix operator norms against the analytic holonomy; they
measure discretization, separately from eigensolver precision.

| Source span | 16 points | 32 points | 64 points |
| --- | ---: | ---: | ---: |
| Spin-1/2, q=1 | 0.003559 | 0.000896 | 0.000224 |
| Spin-1/2, q=3 | 0.030547 | 0.007637 | 0.001909 |
| Spin-1, q=1 | 0.032874 | 0.008171 | 0.002040 |
| Spin-1, q=3 | 0.032874 | 0.008171 | 0.002040 |

All four errors decrease by approximately four when the mesh spacing halves.
The finite-mesh errors are not promoted to 1e-7 transport accuracy. All sampled
subspace estimates are satisfied; the public results continue to mark path
convergence and intervening gaps as unassessed until separately analyzed.
Neither q=3 span is declared a ground-state manifold.

The added two-spin regression uses an entangled source and a non-diagonal
two-state holonomy, independently assembled Kronecker matrices and the same
three refinements. It checks every returned eigenpair, real/complex arithmetic
and immutable reopen. All 56 public-program/topological-observable tests pass.

## Cost, receiving and limits

With four allocated threads, the complete path calculations, independent
comparisons, measurements and reopen take 373.87 seconds and peak at 508 MB.
These are qualification costs on a shared host, not solver-only timings or
parallel scaling evidence. The two studies retain 396 files each, unchanged
on reopen; their fourteen measurements include twelve transport results.

Receiving source `733f3097`, based on current full-chain `3944228c`, passes
155 affected Python tests, TypeScript build, all 55 DSH tests and ordinary
G0/G1. Its reader also reopens the 38-sector C study, the previous actual
spin study and these two path studies with all solvers, compilation and array
loading disabled. All 1,652 files remain unchanged. The 167-file prior-spin
count here includes worker/launch evidence; the preceding 147-file numerical
inventory describes the narrower original scope.

Work key `numerical-ed-release-_jba1xca` retains all calculations and complete
comparisons. The independent path driver hash is
`6eba55fe4dfeb2e88f6c7d55fb42e942db4e0b701476100c467e2c75aee9a954`.

Known global rotations qualify a useful interacting finite path. They do not
qualify arbitrary parameter paths, gaps between samples, thermodynamic
scaling, a physical modular action or TQFT identification. Those questions,
the original difficult forward-precision cases and further useful autonomous
research remain open. General numerical release is not asserted.
