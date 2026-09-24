# Selected-sector coordinates and native DMRG precision controls

This developer report records two finite capability controls on 2026-09-24.
The objective is general numerical tools and useful autonomous judgment under
changed physical assumptions. Hu/Xiao supply reference models, experience and
adverse cases; reproducing their summaries is not the release target.

The ED correction uses base `40b45fc9` plus the retained source patch. The
DMRG control reuses unchanged native source `7ed8ac26` and the qualified
environment from the ongoing general study. Neither control supplies a
model-specific instruction to that study or changes its frozen execution.

## Affordable sectors inside large product spaces

The general research role requested an auxiliary complete one-particle ED
calculation on the 6x6 honeycomb geometry. Its selected dimension is 72, while
the unreduced product dimension is `2^72`. The old compiler rejected the
request before constructing the charge block because full physical labels did
not fit native array indices. This was a representation defect, not physical
memory insufficiency. The auxiliary calculation is not evidence about the
target many-body filling, gap or topological order.

The existing selected-sector path now separates exact physical labels from
allocated matrix row numbers. A small shared `product_indices` owner retains
int64 for ordinary labels and uses exact Python integers beyond that range.
Local digits and allocated rows remain native indices; numerical amplitudes,
Hamiltonians and solvers remain double precision. Large labels persist as
canonical decimal arrays without NumPy object pickles. No full ket is built.
Full-array operations still reject dimensions outside native array addressing.

The correction follows the same coordinates through charge and joint momentum
blocks, compressed entropies and reduced states, graded physical permutations,
product observables, ED/MPS overlaps, saved states and C execution. Requirement
estimates include the larger integer storage. They remain concurrency
estimates, not scientific admission limits. The C source inventory includes
the new helper; no solver, scheduler or binding framework was added.

Qualification covers:

- Small full ED embedded in a much larger product space for spinless/spinful
  fermions, hard-core/finite bosons and spin 1/2, 1 and 3/2. Complete selected
  spectra, Hamiltonian entries, residuals, physical entropies, reduced states,
  products and graded actions agree. Retained states reopen without pickle.
- A 72-dimensional one-particle sector inside `2^72`, including standard
  default and robust iterative solvers against full selected diagonalization.
  A 66-site fermion control compares joint momentum blocks and their union
  with the complete charge block. A native 72-site MPS overlap checks a
  nonzero physical coordinate above uint64 and unsorted reference rows.
- Actual C submission, solving, collection, entropy measurement, reconnection,
  frozen-study reopening and historical-state reuse. This caught and corrected
  the first implementation's missing module in the C source inventory.
- The original refused auxiliary request, read unchanged. An independent
  lattice-interpreter column construction agrees with every entry of the new
  72x72 Hamiltonian exactly. The largest eigenvalue discrepancy is
  `1.38e-14`, and the full returned-frame residual norm is `2.89e-14`.
  Solve, independent construction and archive checks take 11.342 seconds;
  the solve requirement estimate is 138,221,664 bytes. No target-filling claim
  follows from this one-particle control.

The broad affected run executed 533 tests: 532 passed and the new C test
failed on an incorrect test-side lookup of the nested measurement response.
After fixing that fixture and avoiding an unnecessary int64 workspace copy,
all 84 affected matrix/sector/translation and real-C controls passed. The
additional default/robust iterative test then passed. Earlier development
failures and their causes remain in the evidence; they are not concealed by
the successful reruns. No new full autonomous episode is qualified by these
focused controls. The subsequent complete ordinary G0/G1 gate passed in
1,800.262 seconds with the tested source unchanged. The earlier invocation
that stopped at the privacy scan remains separate from the passing run.

## Native stability, observable accuracy and continuation

The matched control reuses the general episode's completed 4x2 honeycomb
Hamiltonian, N=4 sector and all 1,820 ED eigenpairs. It compares physical
energies, overlap with the original ED q=1/q=2 spans, native energy variance
and two region entropies: the first eight physical factors and factors
`[0, 2, 4, 6]`. Original ED states are not recomputed or modified.

A common chi=8 pilot starts the two chi=16 paths. One path runs continuously;
the other saves/reloads its completed MPS between three segments. Both then
complete exactly 20 actual sweeps. Every continuation reports
`retained_mps_copy`, and saved/reloaded state overlaps agree. The continuous
result seeds chi=64 refinement, followed by a longer continuation at the same
chi. This isolates a fixed-bond plateau from further sweep convergence.

All controls use the standard two-site native engine, mixer disabled,
`max_E_err=1e-11`, `max_S_err=1e-8`, `svd_min=1e-13`, `trunc_cut=1e-12`, and
the same local Lanczos settings (`E_tol=1e-13`, `P_tol=1e-12`, `N_max=80`,
reorthogonalization enabled, `P_tol_to_trunc=None`). These are explicit
developer control settings, not recommended defaults or an agent ladder.
Actual sweep counts are retained rather than inferred from `max_sweeps`.

| Control | Actual sweeps | Native sweep stable | Energy error against ED | Region entropy errors, nats | Distance to ED ground ray |
| --- | ---: | --- | ---: | --- | ---: |
| chi=8 pilot | 7 | false | 0.58078 | -2.2443, -0.70171 | 0.91739 |
| chi=16 continuous | 20 | true | 0.0293554 | -0.0166596, +0.0108322 | 0.17938 |
| chi=16 segmented | 7+7+6 | true | 0.0293554 | -0.0166596, +0.0108322 | 0.17938 |
| chi=64 from continuous | 21 | false | 2.06455e-6 | -8.78954e-4, -6.55394e-5 | 0.011812 |
| chi=64 continued | 161 additional | false | 1.44045e-11 | -2.50988e-6, -1.28433e-7 | 3.14572e-5 |

The two chi=16 final energies agree within `2.8e-13`, and their region
entropies within `6.4e-12`. Native stability is nevertheless a false positive
for ground-state/observable accuracy at that bond: the variance is about
0.10154 and significant state error remains. More sweeps at the same plateau
are not a substitute for enlarging the variational space.

After raising the cap, the actual maximum bond is 46. At 21 sweeps the distance
to the two-state ED span is only `1.84e-4`, whereas the distance to the ground
ray is `1.18e-2`. The first excitation is only about 0.01452 above the ground
energy. This separates one state's membership in a low-energy span from its
precision as an individual eigenvector. A single MPS does not establish
coverage of both ED directions or ground degeneracy. Required precision must
follow the selected observable; these controls do not require accurate
individual eigenvectors when an accurately covered span would suffice.
Further sweeps at
the same bond reduce both errors and the measured entropy errors. The final
native stable flag is still false because its entropy-change requirement has
not been met. That flag is not an accuracy verdict in either direction.
Small variances near the contraction's roundoff indicator retain their
unresolved numerical interpretation; ED overlaps provide the independent
reference in this control.

Continuous chi=16 solving takes 14.761 seconds; the three warm segments take
27.932 seconds in total, excluding measurements and HDF5 I/O. Repeated MPO
compilation is the dominant observed extra cost here (about 6.7--7.0 seconds
per solve); the exposed native initialization interval is below 1 ms. The
small control does not establish environment-rebuild cost at large bonds,
parallel speedup or a universal preference for a particular sweep cap.
All six initial controls plus measurements take 107.784 seconds and peak at
309,280,768 resident bytes. The final continuation and measurements take
42.703 seconds and peak at 305,414,144 bytes. Four library threads were
configured before imports; these small contractions need not use four cores.

No sweep policy, default bond or backend choice changes on this evidence.
It supplies a concrete adverse case for subsequent general-task qualification:
the agent must distinguish fixed-bond stability, state/subspace precision and
accuracy of its actual target observable, then choose informative refinement
or justified stopping. The current role/tool contract already exposes that
distinction. Copying these model parameters into its instruction would not
test the intended capability. Accurate TEE or S/T extraction, useful transfer
and complete autonomous research remain separate open qualifications.

## Evidence and lifecycle

Work key `numerical-selected-coordinates-soqtvr0r` retains the original refusal,
development failures, affected-test logs, actual C/history evidence, original
auxiliary input binding and full selected output, and recoverable source patch
including the new module. Work key `numerical-dmrg-continuation-qfkvfqj4`
retains both control drivers, exact settings, progress, raw sweep statistics,
all seven completed MPS states and their measurements. They reuse the existing
qualified runtime and the original completed ED reference. The long general
episode's source and states remain independently owned and retained. Its
invocation and observer have stopped following provider usage exhaustion;
continuation is recorded in the [interruption audit](numerical-autonomy-e2e-closeout-2026-09-24.md).
These short controls are complete. No environment or full checkout was copied
for them.

The owning [status](../../STATUS.md#numerical-capability-and-qualification)
and [roadmap](../ROADMAP.md#numerical-topological-extraction-release) retain the
release limitations and next work. Test and storage closeout details are
recorded with the local evidence and task checkpoint.
