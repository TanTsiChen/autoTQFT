# Larger two-dimensional ED and real workspace planning, 2026-09-12

The ordinary numerical tools now have a same-input 4x4 periodic spin-1/2
control at full physical dimension 65,536. Both adaptive native options pass
independent complete-spectrum assessment. This qualifies a larger interacting
two-dimensional input; it does not close general numerical release.

## Frozen scientific comparison

Source `17eb8742` uses the generic finite-spin operators and geometry-owned
factor ordering. The Hamiltonian has nearest-neighbor Heisenberg exchange
Jx=1, Jy=1/2, zero magnetic fields and D=3/4 times each site's Sz squared.
The latter is a constant for spin-1/2. Each periodic bond occurrence is
explicit; neither direction has the length-two duplication of earlier thin
tori. Production solves the unrestricted physical space using CSR action.
Hamiltonians, native states and real search arrays are float64. Complex
observables and the separately labelled complex Gaussian coverage probes use
complex128; they do not make the Hermitian eigensolve complex.

Both experiments use the same 4/12/32 initial/minimum/maximum window, seed,
two independent starts, four-thread allocation, 360-iteration parameter,
128-vector residual/native basis limit and 1e-9 pair tolerance. The original
reference tests use energy 2e-10, subspace 1e-7 and cluster separation 2e-10.
No reference states, sector counts or expected multiplicities enter either
production solve.

The developer reference constructs H independently with native QuSpin spin
operators. An adapter derived from native Sz entries verifies every physical
coordinate. Exact total-Sz labels divide the complete space into seventeen
blocks, with largest dimension 12,870. Standard real Hermitian `eigh(evd)`
computes every block's complete spectrum. All energies are retained; saved
vectors include every reference cluster intersecting the requested prefix.
The two implementations' Hamiltonian entries agree exactly in this double
representation. The reference takes 380.91 seconds and peaks at 5.87 GB.

All **64 returned columns across the two requests** pass the fixed comparisons.
Maximum energy errors are 1.89e-13 and 1.84e-13; maximum subspace errors are
3.05e-9 and 4.17e-11 for the LOBPCG-based and PRIMME paths respectively.
Every fully included eigenspace is compared as a subspace. The last returned
column lies in a six-dimensional reference cluster beginning at zero-based
index 31. Its containment passes; the returned q=32 span is not called the
complete cluster. Production retains unresolved global index certification
and does not invent an exterior gap at that cutoff.

Both ground-state measurements also pass independent QuSpin evaluation on
the actual retained states. A contiguous half-system cut has entropy
0.9476547392 nats; the checkerboard half has 3.7134664933 nats. Maximum entropy
disagreement is 7.07e-13. Ordered nearest-neighbor Sz and raising/lowering
products, their connected values, and the sixteen-site product of Rz(pi)
agree within 1.12e-15. These are ordinary entropy and operator observations,
not TEE, MES or modular measurements.

## Complete cost and actual C behavior

The initial four-GiB requests stop at preflight: PRIMME's conservative sparse
and retained-native-workspace upper estimate is about 6.18 GB. No numerical
job starts in that attempt. A successor grants both methods eight GiB within
a sixteen-GiB pool. C observes less available host memory and defers the
second request until the first completes. Both four-thread jobs run normally.

| Adaptive path | C job elapsed (s) | Sampled peak RSS (GB) | Mean sampled CPU cores | Peak sampled CPU cores |
| --- | ---: | ---: | ---: | ---: |
| LOBPCG with existing bounded residual recovery | 32.84 | 1.740 | 1.66 | 2.45 |
| PRIMME | 15.14 | 1.001 | 1.05 | 1.24 |

The whole planning, execution, collection, measurement and reopen batch takes
49.81 seconds. The LOBPCG-based path retains its failed short native attempts
and four successful existing residual-recovery calls; it is not a pure single
LOBPCG invocation. PRIMME uses six successful requested-count calls. Their
maximum executed memory estimates are 3.33 and 5.16 GB. These estimates
include conservative allocator/native retention and are not measured RSS.
Four allocated threads do not imply four busy cores. One observation on a
shared host does not establish a universal timing ranking or thread policy.
Earlier cases with worse PRIMME coverage remain part of the decision against
a universal default cutover.

## Correcting unused complex-workspace admission

The experiment exposes an inaccurate preflight description: an already
proved real action still reports the initial default complex-vector estimate.
Further inspection finds that execution can refuse that complex allowance
before compiling the local action, even when the actual real workspace fits.

Commit `34013445` uses the compiler-proved dtype and local-storage amount in
both planning and the initial execution estimate. Local compilation precedes
the large-array memory check; no state block or global Hamiltonian is
allocated to discover the dtype. Representation assembly, configured sparse
window growth and later native work retain their existing upper estimates.
Real and complex Hermitian controls pass. A boundary test now runs the real
calculation within its allocation while refusing the corresponding complex
workspace. Native allocation remains guarded. All 132 affected Python tests
pass in 36.36 seconds, with the original failing tests retained outside Git.

A fresh C control on `34013445` uses the existing per-plan memory interface:
the same LOBPCG study receives four GiB and PRIMME six GiB, within a ten-GiB
pool and the unchanged four-thread grants. The jobs actually overlap for
17.00 seconds. They take 36.47/16.99 seconds and peak at 1.813/0.985 GB;
the whole batch takes 37.97 seconds. All 64 returned columns and all four
measurements again pass against the already complete reference, with no
reference rediagonalization. All 31 reported gap intervals per job contain
the reference gap. The q=32 exterior remains unavailable, and degenerate
cuts remain unsupported as complete subspaces. Original research and
reference files stay unchanged.

## Receiving and remaining work

Isolated receiving commit `1c5c9dc2` starts from current full-chain `639b59f6`
and receives the per-experiment memory and proved-arithmetic increments.
It passes 91 affected Python tests, the TypeScript build, all 55 actual
DSH controls and ordinary G0/G1. Its current evidence reader also
reopens eight studies containing 1,933 unchanged files, with compilation,
solvers and array loading disabled. Those include complete-sector unions,
interacting transport, the blind research continuation and the new 4x4 runs.
The independently owned full-chain worktree is unchanged by this receiving
qualification.

Work key `numerical-ed-release-_jba1xca` retains the original preflight refusal,
both C batches, reviews, complete QuSpin reference, gap audit, receiving
assessments and frozen source worktrees. The reference driver hash is
`aa33e218a7e880c4c2889aabe8cf3e727ee21b9df9f70ffc6ff6b5e6c16f11b4`; its complete report and saved cluster vectors
remain separate from scientific agent inputs.

Next address the original fine-direction accuracy/reference-conditioning
obligations and physical paths beyond known rotations. Broader cost evidence,
physical modular qualification and general numerical-agent research yield
remain open. The new successes do not remove earlier strict failures,
relax their tolerances or establish thermodynamic physics.
