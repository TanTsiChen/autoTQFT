# ED convergence and interval-count qualification

**Audience:** numerical-methods and receiving full-chain developers  
**Status:** qualified numerical-methods delivery, ready for receiving integration  
**Scope:** fixed physical F input, finite unreduced ED, adaptive windows, spectral
coverage, gap uncertainty and measured cost  
**Base:** merged `c082fc8f75a2c94ec53dd6764b1550bde47a73af`  
**Evidence work key:** `numerical-ed-qualification-4fmnltj3`

The retained F 3×3 Hamiltonian now has a converged 32-state numerical frame and
an independently verified exact count of 18 physical eigenvalues below a named
low-energy threshold. Their numerical subspace join passes. This closes the
previous absence of a useful converged F 3×3 result on this allocation. It
does not identify an exact or topological ground-state degeneracy, establish a
thermodynamic gap, or complete the original blind scientific study.

This continues the [adaptive-window qualification](adaptive-window-qualification-2026-09-10.md).
That earlier work replaced ratio-based stopping and qualified independent
complement probes. Its 192 probe-oracle cases, old D regressions, historical
archives and receiving handoff remain immutable earlier evidence. The present
work adds actual iterative ED controls, real arithmetic, complete-reference
preconditioning, exact block counts and coverage-limited gap assessment.

## Fixed input and separate claims

The physical input has two qubits per cell, periodic boundary conditions in
both directions, bond strengths `p0=p1=1/4`, `p2=1`, and field `p3=1/262144`.
The 2×2, 2×4 and 3×3 tensor-product dimensions are 256, 65,536 and 262,144.
The solver receives the physical document and numerical allocation only.
Neither a category label nor a desired ground-state count selects its states.

The qualification distinguishes:

1. residual and orthogonality checks on **every requested state**;
2. whole-subspace agreement across independent starts and allocations;
3. exact numbers of physical eigenvalues below specified thresholds;
4. the numerical association of returned vectors with a counted subspace;
5. a finite-size exterior-gap interval conditional on that evidence; and
6. resource cost and unavailable or failed attempts.

A successful executor result means its declared stages completed. The
baseline and diagonal-preconditioner jobs both completed while returning zero
qualified states. The wider-basis control timed out and supplied no completed
3×3 archive. None of these outcomes is a physical negative.

## What the 3×3 test exposed

The complete reference spectrum has an 18-fold lowest eigenvalue. The fixed
16-state diagnostic converged, but its incomplete low-energy subspace was
correctly left unresolved. A small residual and apparently convincing gap
therefore cannot substitute for multiplicity accounting.

The adaptive controls return 32 checked states. The independent
count and frame join identify its entire lowest 18-dimensional subspace. The
remaining 14 returned states do not acquire ordered-index coverage. In
particular, the first returned exterior level need not be the nearest physical
excitation; the gap report preserves that limitation.

The initial count implementation used the exact count only as a stopping
floor, still spending iterations on 8 and 16 states. A direct initial width
of 20 also proved inefficient: it spent 593 seconds converging two pair frames
whose counted-subspace precision was insufficient, then grew to 32 anyway.
The final allocation policy advances along the existing doubling ladder to
cover the counted interval, exterior observations and study minimum. For this
input, configured initial count 8 prefers 32. The complete workspace must fit;
otherwise the exact floor and configured diagnostic start remain alternatives.
State, method and memory limits remain enforced.

The stricter-tolerance control exposed a distinct issue: native termination
and relative pair accuracy do not guarantee the requested subspace accuracy.
It returned 32 checked pairs but its 18-state residual/separation leakage
estimate was `1.58e-5`, above the declared `1e-5`; the window remained unresolved.
The final solver refines that same complete working block before expanding,
using the exact separating interval to derive a stricter numerical target.
Only the actual physical residual/count join decides success. A qualified
counted prefix and independent-start agreement can then stop without requiring
a redundant expansion. Unperformed expansion evidence remains unavailable.

A separate adversarial test makes every start and expanded block reproduce the
same biased subspace: pair checks pass, while its actual projector error and
counted-subspace leakage exceed the declared tolerance. That test caught an
empirical fallback overriding the unresolved precision check. The final policy
keeps this outcome unresolved, even when the repeated frames agree exactly.
The retained failing control and passing regression document this correction.

## Mathematics and implementation

`matrix_free` uses real native arithmetic only when exact local products prove
that it is valid. Complex inputs remain supported, and original state archives
retain complex columns. The full physical Hamiltonian is never assembled for
3×3 and no physical sector is removed.

`pauli_reference` chooses a completely enumerable rational Pauli reference.
Its exact Clifford transformation gives 1,024 blocks of dimension 256 for F
3×3, covering all 262,144 reference states. The 18 omitted field terms have
exact norm bound `9/131072`. They remain in every physical Hamiltonian action.
All block eigenbases enter a positive inverse used solely for preconditioning;
its shift is an iterative choice and supplies no physical spectral bound.
The eigenbasis and weight storage is 1,075,838,976 bytes. Preparation took about
13.5 seconds in the main control. The diagonal-only attempt is retained as an
unsuccessful cost control.

`pauli_block_counts` separately verifies exact inertia in every reference
block. Floating eigenvectors propose quantized integer coordinates, whose
invertibility and strict congruence dominance are then checked using exact
integer numerators. Floating eigenvalues propose thresholds only. The
range-checked binary64 limb kernel is exact on its declared integer domain;
it is compared with Python integer products, including cancellation and range
refusals. Complex block signs are checked against independently assembled
finite matrices. Overflow, an incomplete denominator, a zero dominance margin
or an invalid coordinate basis supplies no positive count.

Counts at both reference thresholds, shifted by the exact perturbation norm,
prove the corresponding physical interval. The all-block 3×3 checker takes
about 9.8 seconds. Together with reference preparation, the isolated count job
takes 23.357 seconds and peaks at 1,227,161,600 bytes. Coarser integer
coordinates did not prove separation and were retained as an inconclusive
control; increasing coordinate precision changes the proposal, while the same
strict exact verifier decides acceptance.

The proved physical separating interval has width at least
`64555235267/1125899906842624` (approximately `5.73e-5`). It has exactly 18
states below it and no state inside it. This statement concerns a finite
isolated band and is independent of physical Ritz convergence. The subsequent
returned-subspace join remains numerical: the final main run's leakage estimate
is `5.041247538e-6`, and the stricter repeat gives `8.994448688e-6`, both below
the declared `1e-5` threshold. A stricter requested pair tolerance does not
guarantee a smaller actual subspace error across different random starts.

The [numerical protocol](../design/first-round-numerical-protocol.md#adaptive-solver-and-candidate-evidence)
contains the local dominance/congruence argument, arithmetic range conditions,
complete denominator and allocation rules. The [scientific reference index](../SCIENTIFIC_REFERENCES.md)
binds the Clifford, Hermitian perturbation and inertia conventions.

## Gap and finite-size assessment

The separate `low_energy_run assess` command reopens the bound original
archive before computing its assessment. It neither solves again nor adds
missing coverage to old evidence. Its collective residual radius accounts
for the complete returned frame and polar orthonormalization; a two-column
residual estimate alone is insufficient. Complementary evidence limits the
lower gap to the actually covered energy region. Counted subspaces supply
their own independently established exterior bound.

For the main 3×3 control, the 18-state splitting estimate is
`2.330924787e-8`. The adjacent returned Ritz difference is `2.371606303e-4`,
but the supported conditional gap interval is
`[1.550007817e-4, 2.371647506e-4]`. This interval is a numerical estimate; the
separate exact band-gap lower bound above has a different evidence basis.

The report distinguishes ordered spectral-prefix support from the accuracy of
the corresponding state subspace. An independently counted complete band can
support its interior energy gaps while a smaller subspace's vectors remain
unresolved. A dedicated control checks this distinction; no positive interior
gap automatically authorizes those vectors for observables or chooses a GSD.

A counted terminal subspace can retain a one-sided gap lower estimate when
no exterior state was returned. It has no finite upper gap estimate. This
applies to q=16 in the new 2×4 result, whose complete counted-subspace join now
passes. The original returned 16-state archive is retained without adding
uncomputed excited states.

`spectral_window.interval_change` resolves a sampled increase or decrease only
for disjoint intervals on already justified comparable inputs. Overlap is
unresolved change, not a plateau. Splitting and exterior gaps are separate
quantities. The present 2×2, 2×4 and 3×3 collection mixes aspect ratios and
parities and is not a two-dimensional thermodynamic scaling series. Its
different candidate dimensions cannot be forced into a fixed GSD fit. Bulk
gap and phase fields remain unset.

## Cost controls and retained outcomes

All real solves use the qualified C local executor with frozen code, inputs,
options and runtime; compute and one passive progress window survive client
loss. Only complete reopened units are eligible for subsequent reuse. No
running source was patched and no partial iterative state was resumed.

| Control | 3×3 outcome | Elapsed time | Peak RSS |
|---|---|---:|---:|
| Prior adaptive baseline, 8 GiB planning budget | Zero qualified states; growth exceeds allocation | 1,046.384 s for four stages | 4,189,372,416 bytes |
| Real arithmetic and wider basis, 20 GiB allocation | Timeout; no completed 3×3 archive | 3,600.358 s | 8,748,023,808 bytes |
| Positive diagonal preconditioner, fixed 16-state diagnostic | Zero qualified states | 245.434 s for solve and assessment | 2,851,028,992 bytes |
| Complete reference inverse, fixed 16-state diagnostic | 16 returned pairs, subspace unresolved | 407.605 s for solve and assessment | 3,523,362,816 bytes |
| Complete inverse plus exact counts, adaptive control | 32 returned pairs; counted lowest 18-state subspace passes | 912.385 s for 3×3 solve; 1,035.499 s for all six stages | 5,875,843,072 bytes |
| Direct count-floor initial width 20 | Grows to 32; counted lowest 18-state subspace passes | 1,058.306 s numerical total | 6,147,112,960 bytes |
| Stricter tolerance, old pair-only continuation trigger | 32 returned pairs; counted-subspace precision unresolved | 2,795.307 s numerical total | 5,686,214,656 bytes |
| Final count-informed allocation, pair tolerance `1e-8`, seeds 0 and 1 | 32 returned pairs; counted lowest 18-state subspace passes | 430.482 s solve stage; 429.860 s numerical total | Shared batch; peak reported below |
| Final refinement policy, pair tolerance `1e-9`, seeds 17 and 18 | 32 returned pairs; counted lowest 18-state subspace passes after continuation and fallback | 2,327.983 s solve stage; 2,327.296 s numerical total | 7,938,392,064 bytes for the complete eight-stage batch |

These are complete-path observations under the recorded allocations, not
normalized kernel speedup estimates. The final eight-stage batch takes
2,873.184 seconds; its 2×4 solve takes 110.300 seconds. The ordinary 3×3 solve
is about half the elapsed cost of the first successful adaptive control under
their recorded conditions. Tight native tolerances remain substantially more
expensive and merit further optimization.

The stricter repeat exercises both recovery paths on the actual physical
Hamiltonian. Seed 17 first passes pair checks but fails counted-subspace
precision (`8.96e-5` leakage estimate); 40 continuation iterations reduce that
estimate below `1e-5`. Seed 18 fails its native solve and continuation. The
bounded residual-search fallback then succeeds in three iterations and
31.340 seconds, with a counted-subspace leakage estimate `2.56e-7`.
The final archive retains the qualified complete frame from the first
independent start; the second frame supplies comparison evidence. Failed attempts remain
visible and contribute no accepted states.

## Qualification and remaining boundary

The affected qualification covers 231 distinct tests, including the final
54-test gap/adaptation/oracle rerun after the last assessment correction.
The tests include 28 actual iterative ED cases across
seven full-spectrum families and four seeds, with real and complex rotations.
The cases include 20-fold ground degeneracy, degeneracy beyond the allocated
window, nested manifolds, a misleading large first gap, a difficult exterior
multiplet, tiny energy units and a large scalar energy origin. Useful recovery
is required on resolved cases; returning everything unresolved is not a pass.
No accepted boundary cuts a true degenerate cluster, no accepted subspace
misses an oracle state, and every supported gap interval contains the known
finite gap. This finite cohort estimates no universal missed-state probability.

Additional controls verify hidden nearest excitations whose `1/L` gap is
obscured by an apparently constant returned gap, collective frame errors,
one-sided bounds, invalid exact-count metadata and observer failure. On the
actual 3×3 physical input, 30 named basis columns agree exactly with the public
original symbolic action, including all physical rows; an independent complete
2×2 dense spectrum is retained for comparison. The named column check is not
a full 3×3 matrix comparison.

The current reader reopens completed old and new archives without solving,
counting or probing again. It preserves every original file and summary,
including zero-state failures. This caught and fixed a legacy-format assumption
in gap assessment: old whole-window records lack per-prefix evidence and keep
unresolved prefix support. The final 38-archive audit passes in 8.079 seconds,
peaking at 1,300,004,864 bytes. It compares all ten pairs of five 3×3 frames,
including the old unresolved strict control without upgrading it. The maximum
energy difference is `3.41e-13`, and the maximum symmetric subspace leakage is
`4.92e-8`. For the final main versus stricter repeat, these are `2.38e-13` and
`3.61e-8`; their supported gap intervals overlap. The distance uses direct
full-space projection residuals, without cancellation-prone differences of
nearly equal projector norms.

The source delivery is also exercised in an isolated copy of the receiving
full-chain commit `6ebcb9d0fffc741fdba67fda93f6295ef1e0c60a`: 94 integration
tests pass, followed by 42 final reader/consumer checks after the assessment
changes. The final frozen G0/G1 gate passes in 258.86 seconds with a
2,865,758,208-byte RSS peak. These checks cover the ordinary development gate,
not a scientific release or thermodynamic result.

## Retained delivery bindings

All paths below are relative to the evidence work key given above. The
execution collections bind the frozen requests, complete outputs and runtime.

| Evidence | Retained execution or artifact |
|---|---|
| Eight-stage physical qualification | `nexec-2d92cdc06b04418db826cf6cc4bf44ff`; `refined-cohort-collected.json` |
| Final 38-archive and subspace comparison | `nexec-af6a357a947b4272948f3618684add16`; `final-reader-collected.json` |
| Independent full-block exact count | `nexec-ac874e1cdada41478ad206046f9cb344`; `block-count-refined-collected.json` |
| Original physical columns and complete small oracle | `nexec-fc9db7171a9f4726bdc2307f41885f9d`; `physical-controls-collected.json` |
| Final G0/G1 | `gate-delivery-source.manifest.json`; `gate-delivery-run/` |
| Reviewed source and receiving delta | `handoff/source.json`; `handoff/numerical-source.patch` |

The physical batch was frozen before the last conservative rejection and
assessment refinements. Its qualified frames pass the added count-precision
predicate, so that rejection branch does not change their retained decisions.
The current reader checks the original archives unchanged; the adversarial
tests exercise the changed failure branch. Assessment now also handles legacy
records and distinguishes interior energies from state-subspace accuracy.
`qualified-reader-source-delta.json` retains the exact source differences.
No running source or original numerical archive was changed.

The receiving branch has already integrated the preceding adaptive-window
delivery. The primary handoff patch therefore contains only this increment;
the cumulative patch against `c082fc8f` is retained separately and must not be
applied on top of that earlier integration. Shared documentation is supplied
for integration review, and task events remain subject to the receiving task
writer. Existing development worktrees were preserved.

The general non-Pauli route still uses explicitly conditional complement
diagnostics. It does not gain a certified floating-point miss probability from
the exact Pauli-block result. Complete physical finite-size families, reliable
thermodynamic extrapolation and broader solver domains remain separate work,
with physical series selection and shared-consumer integration owned by the
receiving full-chain session.
