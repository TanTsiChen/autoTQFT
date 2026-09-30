# Native DMRG contraction and initialization controls

This developer experiment checks TeNPy 1.1.1's existing `combine` option, without
changing the local eigensolver, production defaults or the active scientific
studies. The executable source is `fef095c4`; evidence and replay drivers are
retained in `WORK/numerical-native-contraction-fzapkfdm`. The qualified native
runtime and original Hu-model study states are reused. These are our retained
calculations of Hu's model, not additional results from Hu's branch. Runs use
the same per-job four-library-thread configuration.

## Matched cost and physical output

On the same retained honeycomb 4x4-cell, N=8, chi=256 MPS, separated and
combined two-site effective Hamiltonians act on both the actual local vector
and independent charge-compatible random vectors. At three positions their
relative differences are at most 8.56e-16; Hermiticity pairing differences are
at most 1.82e-16. Alternating repeated matvec batches favor combined contraction
by 1.80--2.64 times. Cache construction is recorded separately; its timings
share the original environment and do not establish independent setup cost.

The complete-path control instead uses the existing smaller **shape [4,3]**,
24-site, N=6, chi=128 MPS. Each route starts from the identical retained state,
uses the same native solver and precision settings, and measures one half-chain
entropy and all seven terms of a microscopic KP subtraction. Order is
separated, combined, combined, separated. No source state is overwritten.

| Native contraction | Complete call including compilation and measurements | Returned energy |
| --- | ---: | ---: |
| Separated, first | 11.914 s | -14.287294682713958 |
| Combined, first | 7.362 s | -14.287294682779900 |
| Combined, repeat | 7.453 s | -14.287294682779900 |
| Separated, repeat | 12.038 s | -14.287294682713958 |

The measured complete-call improvement is 1.62 times. Between routes, energy
differs by 6.59e-11, half-chain S1 by 9.26e-9 nats, S2 by 1.31e-8 nats, and the
finite KP combination by 9.98e-11 nats. Individual KP entropies differ by at
most 6.78e-10 nats. Normalized overlap magnitudes agree with one within
1.6e-15; cancellation in this scalar is not a precise state-distance bound.
The process peak is 322.75 MB. Sequential in-process peaks cannot establish a
per-route memory advantage.

Both runs use `max_sweeps=2`, `min_sweeps=2`, no mixer, chi=128,
`svd_min=1e-13`, `trunc_cut=1e-12`, local `P_tol=1e-12`, `E_tol=1e-13`,
`N_max=N_cache=80`, reorthogonalization and `P_tol_to_trunc=None`.
TeNPy's `sweeps > max_sweeps` stopping convention executes three sweeps here,
as already recorded in the [native cost review](numerical-native-job-cost-2026-09-17.md).
Neither short run qualifies ground-state accuracy or bulk TEE; the subtraction
retains its microscopic-region limitation and unset thermodynamic result.

Twenty existing small full-ED controls additionally pass with `combine=True`
and the unchanged default local solver. They cover the seven finite local
spaces, spin-5/2, real and complex actions, unblocked and fixed-charge states,
joint charges, pairing/parity, physical ground spans and selected independent
Schmidt-SVD checks. Maximum full residual is 2.52e-14. They take 7.17 s after
startup with a 202.15 MB process peak. These are correctness controls, not
general performance evidence.

## Negative local-solver control

Forcing local Lanczos introduced a different question from changing
contraction order. In a three-site spinful-fermion control restricted only by
total N=2, its seeded product start also occupies N_up=0, N_down=2. The
Hamiltonian preserves these additional numbers. Both contraction choices
return energy -1.0223346920328984, while complete ED in the declared total-N
sector gives -1.8822738366227905. Residuals are below 6e-16 and the native
sweep-stable flags are true: these are precise excited eigenstates of the
declared larger sector, not its ground states.

The unchanged default local solver agrees with full ED for both contraction
choices on these small local blocks. With forced Lanczos, an existing
independent product seed also recovers the ground state; a warm continuation
of the original excited state does not. Existing `ed_overlap` reports
distances approximately one, zero, and one for the original, independent
and warm trials. Existing variational comparison identifies the two
higher-energy trials despite all stable flags. This extends the already
maintained stable-excited-state adverse control; it does not warrant a new
eigensolver or a universal independent-start count.

## Decision and evidence lifecycle

The native option is a measured candidate for cheaper state refinement, not a
new default or an automatic policy. The chi=256 full-sweep comparison was not
launched; no large-size or complete S/T speedup is claimed. A future default
change needs evidence at the workloads it would affect. No new optimizer,
initializer, tool, agent instruction or production code is needed for the
current findings. Actual autonomous selection remains separately assessed.

The compact records preserve the failed probe instrumentation as well: NumPy
shape serialization, the incorrect assumption of exactly two native sweeps,
and the forced-Lanczos ED disagreement. The small-state annotation initially
said 3x4; its actual immutable model specifies shape [4,3], as clarified in the
delivery audit. The selected input bytes were always the same. Original MPS
hashes and norms remain unchanged. No new environment, checkout or state
archive is created; necessary original states, source revision, drivers, raw
diagnostics and comparisons remain available for replay.
