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
`WORK/numerical-mps-candidate-modular-80khh1j7`. The role and independent receiving
are complete. This closes the scoped capability qualification with a measured
precision limitation, not success at the initial uniform 1e-4 goal.
The selected candidate span, finite MES and
physical-action checks below do not certify a complete ground space or a TQFT.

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
| Third independent candidate p0004 | not requested | 0.999988 | 0.000203353 | 0.0000538874 |
| Fourth independent candidate p0005 | not requested | not requested | 0.00000363929 | 0.0000147381 |

The original independent QuSpin Hamiltonian reproduces the five returned
physical energies within 3.74e-14, 8.96e-13, 3.85e-12, 3.32e-12 and 2.53e-12,
respectively. Direct original-coordinate projections reproduce their q4 distances.
This supports the interpretation that the second state's optimization is
incomplete; the current checks do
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
through the public computation reader, whose retained text summary exposes the
same warning norms without loading an MPS. This correction does not retroactively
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
in the original C archives. At that intermediate checkpoint, the long role and
its source remained active.

## Matched finite measurements

The selected candidates p0001, p0003, p0004 and p0005 have rank four, with
Gram eigenvalues within 1.4e-13 of one. Independent comparison with the original
selected ED q4 span gives a bidirectional operator distance of 0.0002038558.
This closes the previously missing reference directions, within measured state
error; it does not close the original ED spectral-coverage obligation.

At the unchanged historical half-torus cut, 512 native MES starts find four
isolated repeated minima. Independent occupation-sector Schmidt SVD reproduces
their same-state Renyi-2 entropies within 2.67e-15 nats. Matching original ED
minima by maximum ray overlap, with only a column permutation and ray phases,
gives entropy differences no larger than 2.153e-5 nats. The original finite
Gram defects remain: 0.05102866 for MPS and 0.05096478 for ED. The minima are
not orthogonalized or fitted to a categorical answer.

The same justified physical quarter-turn is measured first in candidate
coordinates and then in the actual MES frame. Independent occupation-coordinate
permutation reproduces every matrix entry within 4.68e-15 and the two Gram
matrices within 4.78e-15. Direct leakage squared agrees within 2.22e-15, below
the retained binary64 allowances. The measured native leakage is nevertheless
about 0.000397 in candidate coordinates and 0.000394 in MES coordinates;
both results correctly retain `failed_subspace_checks` at the requested
precision. Small raw unitarity error in the orthonormal candidate coordinates
does not remove that leakage.

After the same permutation/phase matching, the native MES action differs from
the original ED action by at most 0.000141990 per entry, with Frobenius difference
0.000313396. Thus the initial 1e-4 entropy comparison goal is met, while the
matched complex-matrix comparison does not meet it. The native contraction is
accurate on its actual states. The maximum entry-magnitude discrepancy is
also 0.000119405, above 1e-4 independently of ray phases; the smaller maximum
diagonal discrepancy, 9.23e-6, is not a full-matrix precision certificate. The
finite states and optimized MES differ from the ED reference. The cycle action
is the original `S^-1` convention. No vacuum,
common topological framing, T matrix or bulk phase is determined by this lone
rotation. Original nonorthogonality and unresolved ED coverage remain visible.

These independent checks are retained in `matched-partial-receiving.json` and
`action-partial-receiving.json`. Final `science-receiving.json` receives all five
actual states and nine measurements through the frozen analysis in 5.66 s.
Its matched quantities reproduce the partial receiving and the original native
archives remain unchanged.

## Progress review scope

A live public-tool snapshot finds 65 progress-page requests for the three
completed measurement jobs: 55 for MES and five for each rotation. The interval
from the first to last request is 1391.61 s, including other agent work between
calls. Actual C computations take 141.87 s, 4.75 s and 4.76 s. This is not an
isolated inference-latency measurement, but it exposes substantial postprocessing
effort spent draining retained iteration logs; the role also enters context
compaction before freezing its analysis.

The existing numerical-role skill now clarifies the intended review: inspect
completed quality, diagnostics and measurement records first, then use paged
progress to investigate relevant intervals or anomalies. Retaining complete
logs is separate from reading every page into the agent context. Startup and
periodic scientific review remain required. No event is dropped, no scientific
input or coverage requirement is shortened, and no new summary or monitoring
module is introduced. `progress-consumption-snapshot.json` retains the actual
public calls. The completed role used its original immutable instructions;
this clarification has no demonstrated effect on that behavior.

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

Ordinary G0/G1 also passes on clean `f646eec4` in 489.93 s with peak child
RSS 2.83 GB. The numerical checkout is reused unchanged for the gate; its
computation and observer finish without another source/environment copy.

The third independent candidate completes 201 native sweeps in 3596.80 s,
with an 848.4 MB peak. Its physical energy is `-8.14363653419832`; the
independent Hamiltonian gives `-8.14363653419501`. The role explicitly notes
that an approximate excluded reference permits an energy slightly below the
third ED level without a variational contradiction. Its measured ED-q4 distance
is 0.0002033535, reproduced independently; strict native stability remains false.
Neither that energy nor the overlap promotes this candidate to a certified
third eigenstate or closes the four-dimensional reference span.

The fourth independent candidate uses a new product start and excludes the
three selected candidates. Its 100 requested sweeps produce 101 native rows
in 790.82 s, with an 865.5 MB peak. The role's expectation of faster optimization
at the larger returned fourth-to-fifth ED separation is supported by this run,
without an isolated parameter or generic speedup claim. Strict native stability
remains false; the independent ED-q4 distance is 3.63929e-6. All jobs allow four
standard-library threads, while sampled CPU time for these fixed-sector solves
is approximately their elapsed time. This is not a four-core speedup benchmark.

## Role judgment, receiving and lifecycle closure

The actual role ends with five of eight solve slots used. It independently
identifies a phase-invariant action discrepancy of 1.13899e-4 in entry [0,3],
confirmed by direct evaluation and unchanged by interchanging the nearly equal
historical entropy pair. It retains the failed uniform precision target,
native sweep flags, transient anomalies, finite Gram defects and original
spectral-coverage limitations. Its final interpretation distinguishes raw
unitarity in nonorthogonal coordinates, microscopic Gram preservation and
projection leakage. None becomes an exact S/T, ground-space or phase claim.

Its proposed next scientific step is a controlled refinement of the two slower
candidate directions, with unchanged model and comparison precision and with
constraints refreshed when references change. It derives the fixed-N4 maximum
Schmidt rank of 154, so increasing chi alone is not the indicated remedy. This
proposal uses existing tools and belongs to a subsequent selected numerical
question; the developer has not performed that follow-up or declared it solved.

The role completes in 13807.94 s on the original account, recovering from an
observed provider retry. Eight actual C jobs succeed and are collected, with summed
elapsed time 10930.05 s. The role records 244 tool calls, including 86 progress
requests and 78 resource reads. There are five recoverable numerical request
errors: three absent JSON selections, one collection before all processes
stopped, and one incomplete product request. The expected policy-canary refusal
is a separate sixth tool error. All original failures, the plain transcript
and token/cost accounting remain retained; none is relabelled scientific evidence.

Final lifecycle receiving reopens 171, 129 and 100 public files from the current
study, the prior finite-entropy study and original Hu ED/MPS study, with numerical
solves and state deserialization patched to fail. All 552 on-disk scientific
files remain unchanged. Thirteen byte-matched input-staging copies totaling
102731095 bytes and the disposable role home are removed after their consumers
exit. The now-unused clean frozen checkout is then retired after checking
processes and Git recoverability. Current readers at `f646eec4` reopen the same
three studies after source retirement, and the shared runtime remains available.
Original native states, ED references, two diagnostic controls, source receipts,
costs, failures and C archives are retained. `closeout.json` and
`source-closeout.json` record the checks and remaining evidence locations.

The scoped development result is a qualified native candidate/MES/action path,
accurate on its actual states, plus the demonstrated diagnostic visibility fix.
The remaining measured discrepancy is finite candidate/MES precision, which
the agent correctly recognizes. The progress-reading clarification addresses
observed operational overhead without another framework; its effect should be
observed in the next useful role qualification, not claimed from this old run.
No new eigensolver, larger lattice campaign, forced positive phase conclusion
or general native-MPS T-extraction capability follows from this work unit.
