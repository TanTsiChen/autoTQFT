# Native finite-MPS continuation: local accuracy and fixed-bond controls

## Question and scope

This focused development experiment tests whether local eigensolve settings
explain useful remaining improvement of a retained interacting-fermion MPS.
It compares the same Hamiltonian, source ray, bond ceiling and completed sweep
count. It does not choose a phase, complete a ground manifold, or qualify
autonomous research. No production solver or numerical default is changed.

The physical inputs are the unprojected honeycomb spinless-fermion contract
and its explicit filling condition, N = number of cells / 3. The small
3 by 3 torus has 18 modes, N = 3 and fixed-charge dimension 816.
The larger 4 by 6 torus has 48 modes and N = 8. The original large state is
one retained, unprojected variational ray at maximum bond 1536. Its physical
energy is -19.1118523393700. The other historical candidate rays have different
preparation histories; this experiment does not refine or combine them.
The contract's oriented creation-annihilation coefficients are -1 on nearest
neighbors, +0.58 on third neighbors and -0.6 exp(plus/minus 2 pi i / 5) on
the two sublattices' directed second-neighbor bonds, with explicit Hermitian
conjugates. Nearest-neighbor density repulsion is +1. Both directions are
periodic; physical-coordinate order is axes `[1, 0]`, then the two basis sites.

Scientific source is `ce8c52df81cc1380313b73d0606d5cf1db2e20d8`, with native
TeNPy 1.1.1 and double-precision arrays. The numerical and lattice Python
implementations remain identical on accepted main `04a170e8a`, which includes
the separately received #312/#313 deliveries.
Substantive continuations run sequentially through PBS on one qualified
compute host, with eight library threads and independent output roots.
Original inputs and state files are reused on compute-local storage.
The memory declaration is 40 GiB per command, not a scientific cutoff.

## Controlled settings and native implementation

All three arms use the same explicit truncation settings:
`chi_max=1536`, `svd_min=1e-14`, `trunc_cut=1e-14`, with mixer disabled.
The small controls request `chi_max=32`; their actual maximum bond is 20.

| Arm | Local native settings at the start of the measured sweep |
| --- | --- |
| A: fresh native settings | `N_max=N_cache=20`, omitted `P_tol` and `E_tol`, native reorthogonalization setting |
| B: refined local solve | `N_max=N_cache=80`, `reortho=True`, `P_tol=1e-12`, `E_tol=1e-13`, `P_tol_to_trunc=None` |
| C: original effective tolerance | Same as A, with the original retained solve's effective `P_tol=9.393287160120586e-8` explicitly supplied |

B is a grouped-settings control; it cannot attribute an effect to iteration
count alone. C isolates the effective probability-tolerance setting relative
to A. No arm changes the Hamiltonian, source amplitudes or requested bond.

Source inspection matters here. In native `krylov_based.LanczosGroundState`,
`P_tol` controls the estimated squared error `(RitzRes / estimated_gap)**2`,
not a global Hamiltonian residual. It defaults to `1e-14`.
Native `DMRGEngine.run_iteration` updates that tolerance after an optimizing
sweep, by default using `0.05 * max_trunc_err` with native bounds.
A new engine does not inherit the previous engine's effective tolerance merely
because its initial MPS is retained. The original large solve's final three
sweeps used median two and maximum three local iterations, without reaching
the cap of twenty.

The first two large arms therefore also expose a restart effect. A starts
with a stricter probability tolerance than B, while B additionally uses a
finite energy-change criterion and a larger iteration allowance. Neither
the nominal cap nor the word “refined” establishes local or global accuracy.

After identifying this distinction, both large arms were stopped through the
existing caller-requested native checkpoint after one complete sweep.
Their requested `max_sweeps=2` is retained alongside the actual one-sweep
count and `stopped_by_request=True`. C uses the same complete-sweep endpoint.
This was an explicit controlled-experiment decision, not a time limit.
All completed MPS are saved before formatting reports.

## Small complete-ED reference

Complete double-precision diagonalization gives
E0 = -7.183029574623271. Both local settings start from the same bond-12 pilot.
Their production requests retain the native sweep-count convention: requests
of two and twenty produce three and twenty-one recorded sweeps, respectively.

| Actual sweeps | Local setting | Energy error | Full-H residual norm |
| --- | --- | ---: | ---: |
| 3 | A | 0.0114565881502 | 0.0788352681908 |
| 3 | B | 0.0114504036994 | 0.0788540404124 |
| 21 | A | 0.0000322212793 | 0.00308439213735 |
| 21 | B | 0.0000321634109 | 0.00308045054821 |

All four native stability flags remain false. The actual maximum bond is 20,
the complete fixed-charge Schmidt bound here. Increasing the requested bond
cannot address this particular small problem. More sweeps substantially improve
both settings; the grouped local refinement makes a much smaller difference.
This does not establish that increasing local iterations is useless on other
inputs or that a cap hit certifies a bad returned state.

The actual PBS three-sweep controls take 4.59 and 8.27 seconds, with peaks
256.05 and 255.93 MiB. The earlier twenty-one-sweep controls run on the
development host and take 11.24 and 20.05 seconds; these are not a cross-host
speed comparison. Their raw RSS field used Linux units on a different platform
and is excluded from memory evidence.

Independent receiving of the actual PBS saved states compares complete-ED
energies, full-H residuals and all seventeen Schmidt cuts per state. Maximum
record differences are 5.33e-15 in energy, 6.38e-16 in residual and 1.56e-15
nats in entropy, across 34 entropy checks. These check computation of the
same approximate ray, not adequacy of that ray as an eigenstate.

## Large one-sweep observations

The three arms have identical initial physical energy, densities and prefix
entropies. These are matched continuations of one ray, not a three-state
low-energy frame.

| Arm | Returned physical energy | Maximum prefix-entropy change from source | Script elapsed time | Peak RSS | Estimated peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | -19.1119447618752 | 0.0742448255 nats | 1806.35 s | 15.03 GiB | 31.26 GiB |
| B | -19.1119495747416 | 0.0797678163 nats | 5700.39 s | 16.84 GiB | 36.54 GiB |
| C | -19.1118613410607 | 0.0040605683 nats | 417.78 s | 14.49 GiB | 31.26 GiB |

Elapsed time includes model construction, loading, estimation, solving, saving
and the selected measurements, beginning after interpreter imports; it is not
just a local eigensolve timing. PBS and external process-time records are also
retained. Readback is a separate command and is not included in these rows.

B takes 3.156 times A's measured time and lowers its energy by 4.81287e-6.
Their maximum site-density and prefix-entropy differences are 4.69880e-5 and
0.00552299 nats. A reaches the local iteration cap on 56 of 92 local updates;
B does so on 29 of 92. The native cap count alone does not decide whether the
global state or a later measurement is adequate. All three retain a false native
stability flag.

C reproduces the original final-sweep iteration pattern: median two, maximum
three and no cap hits in 92 updates. It lowers the source energy by 9.00169e-6,
close to the original last sweep's decrease of 9.48511e-6. A instead lowers the
same source energy by 9.24225e-5. The single-factor A/C comparison establishes
that resetting the initial native `P_tol` materially changes both work and
the finite state update; this is not evidence that loading discarded the MPS.
Although C is 4.32 times faster than A, their maximum prefix-entropy difference
is 0.0701843 nats and their energy difference is 8.34208e-5. C's smaller update
must not be interpreted as greater accuracy or used to justify a default
precision reduction. Conversely, B's larger iteration allowance alone does
not establish a useful advantage over A.

The post-solve canonical defects are at floating-point scale, whereas native
sweep diagnostics record larger pre-preparation defects. The existing
canonicalization prepares the returned representation without additional
optimization. It must not be confused with variational convergence.

The current estimates exceed the A/B/C measured peaks by factors
2.080/2.169/2.157, respectively.
The declared capacity admitted both jobs and did not determine a scientific
stop. This comparison supplies another measured case; it does not recalibrate
charge-distribution bounds or change the estimator.

## Reproducibility and qualification limits

All three saved native MPS reopen on the compute host with the original ordered
basis and physical charge eight. Recontracting their energies, 48 site densities
and 47 prefix entropies gives maximum record differences of 8.89e-14,
8.33e-16 and 4.45e-15, respectively. The readback takes 101.02 seconds.
Normalized pair-overlap magnitudes are 0.9999924028 for A/B, 0.9987299210 for
A/C and 0.9985296837 for B/C. These are native retention/measurement checks,
not independent large-Hamiltonian accuracy certificates. Both large-run PBS
commands finish with exit zero; the last includes C followed by readback.

The original submission completed the two small controls, then failed before
large-state solving because the experimental loader omitted the explicit basis
for an original native file without embedded basis metadata. The original
embedded model and external ordered basis were checked. The corrected call
uses the supported `mps.load(path, basis=basis)` interface and reruns only the
previously unstarted large arms. Production code and original files are unchanged.

The first independent small entropy reference also exposed zero-probability
underflow in its own explicit `p*log(p)` calculation. Using SciPy
`special.entr` resolves that reference calculation; it is not a failure in
the production entropy operation. Original failure logs remain with the unit.

No large full-H variance, complete ground multiplet, exterior gap, new MES/S/T,
or integrated release is established here. The relevant scientific result is
the matched effect of native continuation settings on a retained state's
energy, measured entropies and complete-path cost. Lower cost alone does not
authorize relaxing state precision; a useful physical measurement must retain
its required accuracy.

This ends the matched continuation experiment. It rules out treating the old
cap of twenty as the sole explanation and identifies a real native restart
distinction. It does not select a universal local tolerance, restore old engine
options automatically, or introduce another convergence manager. The small
on-demand MPS help clarification explains the distinction without changing the
common research instruction or numerical implementation.

The next #148/#155 decision is whether a targeted retained-state refinement or
measurement resolves a material physical uncertainty. Compared with another
unchanged Dehn-path mesh or an automatic bond increase, this preparation
question now has direct state and cost evidence. A general-role inquiry should
use the physical inputs and observed errors to select its next operation; it
must not receive a target phase, prescribed iteration count or instruction to
choose the fastest arm. No full 48-site manifold or extra geometry is made a
release prerequisite by this experiment. The completed finite evidence in
the [earlier preparation study](numerical-fresh-preparation-2026-10-14.md) and
[manifold inquiry](numerical-manifold-decision-2026-10-15.md) remains valid.

## Retained material and delivery

The external work unit `numerical-scientific-followup-20261015-x2gn6kj_`
retains physical-input bindings, the original requested settings and diagnostics,
experimental scripts, small controls, PBS receipts and failed attempts.
`comparison-three-arms.local.json` is recomputed from the three large original
result records; it verifies identical source observations and the single-factor
A/C request difference. `large-native-readback.json` records the independent
reload observations, pair overlaps and actual state-file digests.
`scientific-record-bindings.local.json` identifies the retained scripts/results
and the inspected native DMRG/Krylov source. Local runtime and host configuration
stay outside the repository.

The large input model SHA-256 is
`0b0f50fb7fd855784ceac0fc3ad7a3443623a8187317f89756aacf8e9d06d536`;
the original large MPS is
`dc0ac7abf0d1b838310574e5e38177d581ad5b711440bc531a34a342412bae92`.
The 19 recorded script/result bindings, 588 relative file links and accepted
ledger prefix pass publication receiving. Other-owner checkpoint records and
all numerical/lattice Python implementations remain unchanged.

The three new MPS total 1.38 GiB and remain on compute-local storage for the
selected scientific follow-up. They are not copied into Git or onto the
development host. Original input states are reused without modification.
The frozen scientific source remains recoverable from Git; all numerical
commands are terminal. Publication changes only this report, scoped status/task
records and the on-demand MPS explanation. No new agent episode has yet tested
the explanatory change, and #148/#155/#136 remain open.
