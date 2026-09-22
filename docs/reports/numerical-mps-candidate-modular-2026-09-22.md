# Interacting native MPS candidate qualification

## Work-unit question and producing source

This unit follows the [finite entropy qualification](numerical-mps-finite-topology-2026-09-21.md).
It asks whether independently optimized native MPS candidates can support
matched finite MES and a justified physical rotation on the original Hu
checkerboard 4x4, N=4 example. The unchanged original ED reference has 35,960
fixed-particle-number coordinates and 16 retained vectors. Its selected q4
span, spectral-coverage limitations, finite MES metric and physical-action
conventions remain the reference; no new ED solve or category answer is supplied.

The actual numerical role uses frozen source `b1a9fe0e`, the qualified shared
runtime and the previously saved chi192 MPS. It selects its own native settings,
refinement and measurement decisions. Historical data-informed interpretations
remain visible. This is a cross-method capability test, not fresh blind phase
discovery or a causal-learning comparison. The developer independently checks
the actual results and their costs; the role owns the research decisions.

The prospective scope and original evidence are retained in
`WORK/numerical-mps-candidate-modular-80khh1j7`. The role is still running at
this report's current checkpoint; no completed candidate manifold, MES or
physical-action result is claimed by the observations below.

## Completed native states

The role first refines the saved state with mixer disabled and chi192. Its
80 requested sweeps produce 81 native rows, final bond154, zero truncation
and strict native sweep stability false. The physical energy is
`-8.164374757760184`. It compares the actual state with the original ED
prefixes rather than treating the energy or final bond as a precision certificate.

It then starts a separate particle-number-conserving product state, with an
explicit orthogonality constraint against that refined reference. This request
uses chi192, a mixer and 100 requested sweeps; it produces 101 native rows,
final bond154, zero truncation and strict native sweep stability false.
The normalized overlap with its constraint is about 3.29e-13. Orthogonality
does not establish an eigenvalue index, candidate precision or manifold coverage.

| Completed experiment | ED q1 distance | ED q2 distance | ED q4 distance | Independent Hamiltonian residual norm |
| --- | ---: | ---: | ---: | ---: |
| Refined reference p0001 | 2.59339e-6 | 2.59338e-6 | 1.64169e-7 | 1.57975e-7 |
| Projected candidate p0002 | approximately 1 | 0.0986744 | 0.00426759 | 0.000997816 |
| Warm refinement p0003 | approximately 1 | 0.00485054 | 0.000187638 | 0.0000469455 |

The original independent QuSpin Hamiltonian reproduces the three returned
physical energies within 3.74e-14, 8.96e-13 and 3.85e-12, respectively. Direct
original-coordinate projections reproduce their q4 distances. This supports the interpretation
that the second state's optimization is incomplete; the current checks do
not reproduce a Hamiltonian or overlap-measurement implementation defect.

The role declares an initial 1e-4 finite entropy/action comparison goal before
the candidate calculations. Its second-state distance does not justify that
precision. This is a candidate-state assessment, not an already measured MES
or rotation discrepancy. It preserves the result and starts a warm refinement,
without counting that refinement as another independent span direction.

## Local-solver semantics correction

The warm-refinement request explains one possible limitation in terms of a
relative Lanczos energy tolerance and the recorded scalar projection shift
`-1408`. Inspection of the qualified TeNPy 1.1.1 implementation does not
support that explanation. `LanczosGroundState._converged` compares the
previous minus current lowest Ritz energy directly with `E_tol`, without
division by the energy. Its separate `P_tol` criterion uses the squared
Ritz-residual/local-gap estimate, with the native minimum-gap floor.

A scalar shift can affect floating-point resolution, but does not make this
energy criterion relative. A requested tolerance is not a certificate of that
many accurate digits. The current refinement also changes sweep effort,
minimum local iteration count and mixer settings; any improvement cannot be
assigned to one parameter from that combined change alone.

The existing numerical-role skill now states these parameter semantics. The
standard solver and scientific requests are unchanged. The running source is
immutable and retains its original reasoning. The source audit and
its package/method bindings remain in `solver-semantics.json`; this documentation
correction is separate from the frozen role's qualification.

The same source review clarifies `N_cache`: its default is `N_max`; requesting
fewer retained vectors can require reconstruction and limits local
reorthogonalization to that retained window. The actual role requests 100 with
`N_max=200`. The matched short control below separates the diagnostic effect
from final-state accuracy; no general convergence or speedup claim follows.

## Native diagnostic visibility correction

Three actual local Krylov reconstructions in the warm refinement report vector
norms 0.875676, 1.032298 and 0.981550 before native renormalization. The corresponding
sweeps have large energy/canonical diagnostics despite zero discarded weight;
subsequent sweeps resume smaller changes. These are observations, not proof of
their cause or of the final state's accuracy.

The agent could inspect the sweep scalars, but the native warning itself was
not a registered numerical event and was hidden with arbitrary raw logs. The
existing MPS solve owner now captures this specific qualified TeNPy diagnostic,
emits `dmrg_krylov_warning` with its numeric norm and count, and retains the
norms in `diagnostics.krylov_reconstruction_norms`. Other raw text remains outside
the research interface. The handler is scoped to the current solving thread
and is removed on both success and failure. It does not alter solver options,
retry, cancel or reinterpret the physical result. Existing archives remain
readable. Absence of a recorded warning is not a state-accuracy certificate.

All 286 affected MPS, observable, numerical-program, job and handoff tests pass
in 170.28 s with the qualified runtime and four threads. They include an actual
small native solve with injected diagnostics, unchanged scientific results
under failed observation, persistence, and public progress pagination. A
matched actual-warning replay on clean `3429c9b1` then reproduces the first nine
native sweeps of the original refinement. Its actual 0.8756758431 warning
appears in public paged progress and retained HDF5 diagnostics. All nine sweep
energies equal the original prefix exactly. The completed result reopens
through the public computation reader. This correction does not retroactively
change what the frozen role could observe.

A second nine-sweep control changes only `N_cache` from 100 to 200, with the
same warm state, excluded reference, Hamiltonian, sector, tolerances, bond and
four-thread allocation. The warning is absent in that control. Its maximum
sweep canonical defect is 8.33e-5 instead of 0.267; the native energy-truncation
diagnostic stays below 4.78e-12 instead of reaching 3.49. Nevertheless, the
original independent QuSpin Hamiltonian gives essentially identical final
physical states: phase-aligned distance 4.47e-9, energy difference 1.25e-14,
residual norm 8.66369e-4 and selected-ED-q4 distance 0.00363295 in both runs.
Thus removing this warning does not resolve the measured slow optimization
in this matched short sequence. Neither absence of warnings nor smoother
sweep diagnostics certifies candidate accuracy.

The two actual C controls take 221.46 s / 208.83 s with sampled peaks
557.4 MB / 568.9 MB. These are observed costs, not an isolated performance
claim. Independent receiving, actual source/state bindings and public
reopening are retained in `warning-replay.json`, `cache-control.json` and
`cache-control-receiving.json`. Two developer-receiver mistakes (using the
expanded experiment instead of the task model, and serializing a collection
path) are retained with their corrected read-only retry; neither changes or
reruns numerical results. The completed diagnostic checkout is removed after
both consumers exit; all 116 bound input/source/output files remain unchanged
in the original C archives. The long role and its source remain active.

## Receiving and cost scope

Independent receiving uses the already qualified QuSpin Hamiltonian, original
physical-coordinate ordering and native product-state overlaps. Whole-span
checks use the actual candidate Gram metric and compare both directions of
projection to the selected ED reference. If MES or a physical action is
performed, same-state occupation-block Schmidt calculations and explicit
physical-coordinate permutations check the native result. Only phase and
column-order conventions may be aligned for a matched comparison; original
nonorthogonal minima and raw matrices remain unchanged.

The two completed C solves take 125.88 s and 2317.94 s, with sampled peaks
504 MB and 840 MB. Their actual submitted time estimates are 800 s and
1200 s. The latter completes beyond its estimate under unchanged scientific
parameters. Startup and subsequent semantic reviews read initialization and
sweep output. Estimates arrange concurrent execution and progress review;
they do not terminate the calculation or decide its scientific result.

The warm refinement completes 201 native sweeps in 3947.23 s with a 589.6 MB
peak; its actual time estimate was 3600 s. Strict native stability remains false.
The role retains the initial 1e-4 comparison goal and the larger measured state
distance, and starts a third independent direction with two explicit excluded
references. It will assess matched measurements rather than equating one
state-distance threshold with a measured entropy/action error.

Partial independent receiving confirms that p0001 and p0003 have a rank-two
Gram matrix with eigenvalues within 5e-15 of one. Their span-to-ED-q4 operator
distance is 0.0001876381; the reverse distance is exactly one because two
reference directions are absent. Warm ancestor p0002 is not another selected
candidate. These checks prevent accurate individual projections from being
misreported as complete reference-span coverage.

The actual role also correctly treats its mutual-energy comparison as a
comparison of differently constrained candidates. The public result's scope
and the existing contract now make that assumption explicit: a lower energy
challenges a higher estimate only for the same variational target. Numerical
comparison values and original records are unchanged; no target-matching
algorithm or new verdict is introduced.

The third independent candidate is still active. Final role receiving,
complete cost/failure accounting, original-result reopening and owned staging
cleanup remain before this work unit is closed. Original states, references
and C archives remain available, and no active source or input is removed.
