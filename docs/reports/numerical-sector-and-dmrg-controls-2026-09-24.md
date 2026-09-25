# Selected-sector coordinates and native DMRG precision controls

This developer report records finite state and measurement controls on 2026-09-24.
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

## Controlled candidate-span error and measurements

Focused controls on the retained Hu 3x2 honeycomb hard-core-boson model use its
complete 220-dimensional charge-sector ED reference. No Hamiltonian is solved
again. For the lowest q columns, a known orthogonal admixture of amplitude
epsilon constructs an input-span error; independent complex rotations within
the original span test coordinate invariance. ED region contractions are
compared with native MPS representing exactly the same constructed vectors.
This qualifies finite measurement behavior, not new DMRG optimization.

For q=2, epsilon is 0, 0.001, 0.003 and 0.01. The seven-term KP subtraction
uses three elementary regions, with all component entropies retained. These
small regions are arithmetic controls and do not establish suitable bulk KP
geometry. Both contractions agree to 1.78e-15 nats in the subtraction; the
conditional state-error allowances cover every observed change. At epsilon
0.001 the energy error is about 3.71e-7 while the largest subtraction change is
1.04e-4 nats. At epsilon 0.01 those errors are 3.71e-5 and 1.04e-3. The
conservative allowance is not a tight empirical uncertainty. This demonstrates
why energy precision alone cannot qualify the intended observable.

Two MES regions are tested at q=2, using 32 starts. A q=4 control uses 64
starts on one region, including an independently rotated frame. Standard
optimization uses tolerance 1e-9, at most 600 iterations and recorded seeds;
these are developer controls, not an agent schedule. ED/native-MPS minimum
entropies agree within 5.78e-15 nats, with matched physical-ray differences
below 2.92e-11. Matching uses measured physical overlaps without a target S.
For q=2 the two-cut raw overlap is invariant under the in-span rotation to
2.49e-13, while the controlled epsilon=0.01 span error changes it by 3.11e-4.
It remains a finite overlap, not identified S or T.

The q=4 searches repeatedly find three isolated minima and no four-column
basis in both representations and rotated controls. This finite search does
not prove there are exactly three minima. It correctly leaves basis selection
unresolved instead of manufacturing a fourth MES or inferring GSD from q.
No optimizer defect or reason for an algorithm rewrite was established.
Region/width applicability, shallow or competing minima and actual S/T state
precision remain separate focused questions.

The initial pilot takes 3.141 seconds including startup and peaks at
190,922,752 resident bytes. The extended seven-control run takes 13.591
seconds. Work key `WORK/numerical-subspace-observables-ha1n7taf` retains the
small drivers, settings, input references, all finite measurement records and
logs; original arrays are unchanged and no duplicate state archive is created.
The general studies and their frozen sources are unaffected.

## Native Schmidt partition reuse

The follow-up audit reuses the already qualified
[Hu entropy refinement and geometry controls](numerical-entropy-judgment-2026-09-22.md)
instead of repeating those solves. It identifies a separate native contraction
cost: moving a suffix to the front makes many swaps even though a canonical
pure MPS already stores the equivalent prefix Schmidt spectrum.

The existing entropy and MES owners now choose the region or complement
requiring fewer stable adjacent swaps, preserving the original physical region,
cycle and candidate coordinates. `schmidt_factor_indices` records the side
actually contracted. The same helper informs pre-load memory estimates.
Native TeNPy still owns all canonicalization, graded swaps, sums and SVDs;
no singular-value cutoff, optimizer, scheduler or per-model rule is added.
The swap-count criterion does not claim optimal runtime for every tensor shape.

Self-review exposes and fixes an important limit before delivery: for a pure
fermionic state with unresolved total parity, the two graded Schmidt
diagnostics need not coincide. An initially unconditional optimization fails
eight adverse cases, including an entropy discrepancy of 0.00939 nats.
These are pure superpositions across parity sectors, not mixed density
matrices. Such diagnostics now retain the original side and their existing
unresolved physical status. Pre-load estimates include this possible route;
they do not load states or assume parity resolution from a model label.
MES still requires its existing resolved common parity before contraction.

Actual retained Hu evidence and affected controls establish:

- On the same 4x2 refined MPS, a right-half-chain request changes from 64
  swaps to zero; another suffix changes from 60 to zero. The respective
  observed small-control speedups are about 20 and 19. A middle interval
  changes from 40 swaps to 20, about 1.6 times faster. Unchanged selected
  partitions have comparable cost. These short timings are not large-bond
  or platform speedup claims. The suffix peak requirement estimate decreases
  from 504,598,090 to 339,379,530 bytes because the executed swaps disappear.
- Entropy, Renyi-2 entropy and purity agree with independently contracted
  explicit finite-state Schmidt matrices within 3.78e-15. Four KP/LW
  checks on two region selections agree in every component within 2.00e-15
  nats and in their combinations within 1.34e-15. The regions do not establish
  bulk geometry or a thermodynamic constant.
- Original 3x2 Hu ED/native-MPS MES controls on a suffix agree in physical
  rays within 2.60e-13 and minimum entropies within 4.00e-15. No new state
  solve is performed; the original requested cut remains unchanged.
- All seven finite local-space entropy controls pass, including fermionic
  complements. Complex candidate purity/gradient controls and near-parity
  controls cover the alternative partitions. Actual C TEE and MES jobs
  preserve pre-load estimation, measurements, collection and reopening.
  The full affected suite passes 306 tests in 135.926 seconds.

Work key `WORK/numerical-entropy-contractions-f30wx6pd` retains the prospective
question, baseline pilot, failed parity probe, corrected Hu measurements,
affected-test logs and recoverable producing source. The baseline pilot takes
2.304 seconds including startup; the final Hu qualification takes 3.052
seconds and peaks at 219,348,992 resident bytes. Existing state archives and
runtime are reused and unchanged; only small diagnostic records are retained.
Ordinary test owners remove their temporary states and C staging. No running
research source or instruction is changed.

## Actual shallow-MES direction controls

The next focused audit checks the standard optimizer itself, supplementing the
existing mocked-scatter and retained Hu controls. It uses the analytically
known product rays `|00>` and
`(cos(theta)|0> + sin(theta)|1>)` tensor-squared, expresses their two-dimensional
span in rotated complex coordinates, and runs ordinary SciPy BFGS from twelve
starts. The exact rays supply an independent direction reference; direct
Schmidt SVD supplies the entropy reference. Identical columns are also
represented as native TeNPy MPS. No Hamiltonian is solved and this is not a
topological model or evidence about the number of ground states.

For angles 0.1 and 0.01, both representations find the two nonorthogonal
minima without basis repair. With optimizer tolerance 1e-11, their largest
physical-ray error is respectively 3.93e-12 and 1.13e-9. In the ED control,
tightening tolerance from 1e-8 to 1e-11 reduces the error at angle 0.01 from
7.03e-7 to 1.13e-9. These are observed errors against this finite reference,
not an optimizer accuracy guarantee.

At angles 0.0025 and 0.0005 with tolerance 1e-8, entropy and direct SVD agree
within 2.23e-15 nats, while candidate directions differ from the exact rays by
roughly 1e-4 to 1e-3. Both ED and native MPS retain
`unresolved_basis_direction_precision` and return no MES basis. Tightening the
ED tolerance alone can instead leave no accepted stationary minima. Small
entropy differences therefore do not establish usable MES directions, and
more stringent optimizer settings need not resolve an ill-conditioned
landscape. The existing local direction estimates remain conditional rather
than certified bounds. These controls find no new defect requiring an
optimizer change; they support keeping the uncertainty visible to final S/T
analysis and research judgment.

The eight ED tolerance controls take 1.220 seconds including startup; the
eight matched ED/native-MPS controls take 1.767 seconds including startup.
`WORK/numerical-mes-direction-audit-5qeck744` retains the small drivers, complete
attempts, independent errors and logs. The producing numerical source is
`dd667d12`; no runtime, state archive or source checkout is duplicated.

The accompanying static size/geometry review finds no new missing owner:
the current consumers distinguish numerical refinement, physical-region
contrast and size comparison, preserve oriented growth/strip/shape families,
and retain unknown errors and conditional fit assumptions. Existing dynamic
area-law, spectral-interval and public-consumer controls are reused. This is
not new finite-size evidence or autonomous-use qualification. A different
fit, optimizer or geometry policy still needs a demonstrated scientific
question, rather than being introduced merely to fill a roadmap row.

## Focused MES stationarity refinement experiment

A subsequent developer experiment tests whether a standard-library call can
resolve the shallow directions that BFGS leaves uncertain. It reuses retained
BFGS endpoints and applies SciPy 1.18.0 `optimize.root(method="lm")` to the
objective gradient. The installed implementation delegates to MINPACK through
`leastsq`; the [SciPy documentation](https://docs.scipy.org/doc/scipy/reference/optimize.root-lm.html)
defines its `maxiter` in function calls, not BFGS iterations. This is an
experimental comparison, not a new production optimizer or a proposed shared
iteration contract. The existing normalized-gradient, tangent-curvature,
independent direct-purity and basis-independence checks remain unchanged.
Native success alone is never acceptance evidence.

The corrected comparison includes three analytic spans in both ED and native
MPS, one flat-entropy adverse control, and the four original Hu checkerboard
4x4, N=4 candidate MPS. It makes no Hamiltonian solve. Native coefficients are
mapped from the objective's whitened frame to the original physical columns
before comparison to the analytic rays.

- At angle 0.0005, both representations recover two accurate directions from
  the retained uncertain endpoints: largest ray error 8.99e-10, compared with
  errors of order 1e-3 before refinement. Their measured finite overlap remains;
  neither the input ground-space coverage nor global MES completeness follows.
- At angle 0.0025, ED recovers both directions within 2.14e-11, while native
  MPS finds only one distinct direction within 1.61e-10 in these twelve starts.
  The latter remains unresolved. A stationary-point solver can also return a
  saddle; the existing curvature checks reject those returns. The flat-entropy
  control produces no qualified basis with either route.
- On the original Hu span, BFGS already supplies four minima and one basis.
  Refinement changes the measured rays by at most 1.30e-11. It increases direct
  native checks from five to 32 and adds 9.402 seconds after the 1.636-second
  baseline search, with common preparation measured separately at 1.367 seconds.
  This is additional cost, not a speedup. The corrected eight comparisons take
  13.669 seconds in total and peak at 319,275,008 resident bytes. These are short
  finite-control timings, not a large-bond or platform performance claim.

The evidence supports further focused investigation of selective refinement
when the requested direction precision is unresolved. It does not justify
unconditional polishing, replacing BFGS, or treating an LM return as a minimum.
A production change would need demonstrated recovery without losing valid
minima, honest separate work accounting, and unchanged accuracy/cost for cases
already resolved. No production code or general research instruction changes
in this work unit, and no complete E2E is needed for this experimental question.

`WORK/numerical-mes-stationarity-xjhwfth_` retains the 96-endpoint pilot,
installed implementation excerpt, and the original and corrected comparisons.
The first comparison driver omitted the native whitening map in its analytic
ray audit and mislabelled the Hu region metadata; its affected audit values are
invalid and explicitly superseded by the corrected independent run. The
optimization functional itself used the intended region. Original files are
retained unchanged, as are all four original Hu state archives. The experiments
reuse the qualified runtime, create no expanded checkout or state copy, and
leave no compute process running.

## Selective MES refinement qualification

The subsequent implementation reuses the existing measurement owner and its
physical checks. BFGS remains the default. If its complete set of starts gives
no usable basis, an eligible unresolved direction can undergo one standard LM
call from its retained endpoint. Already resolved directions, failed direct
contractions and exhausted BFGS calls are not restarted. A saddle, invalid
coordinate, failed independent contraction or less accurate return cannot
replace the original candidate. Native status is evidence about the call,
not a scientific acceptance condition. The contract records the distinct
BFGS-iteration and LM-function-call units and the extra work explicitly.

Six actual production controls use the same three analytic spans as above in
ED and native MPS. At angle 0.0005, both recover a two-ray basis, with largest
physical-ray error 8.99e-10. Search and preparation together take 0.134 seconds
for ED and 0.194 seconds for native MPS in this small control. At angle 0.0025,
ED retains two accurate rays and an uncertain old candidate; only the accurate
pair enters its qualified basis. The native search still finds only one
distinct ray and correctly returns no basis. At angle 0.1, the original usable
bases trigger no extra LM call. All six controls take 1.119 seconds and peak
at 180,895,744 resident bytes; they are finite precision controls, not
topological models or global-minimum proofs.

The original Hu checkerboard MPS control returns the same four minima, one
basis and five independent direct checks. Every scientific output field is
exactly equal to the pre-change measurement; only the storage estimate grows
to include possible refinement records. There are no LM calls, new solves or
copied state archives. Search takes 1.772 seconds and common preparation 1.822
seconds, with a 314,441,728-byte peak. The unconditional-refinement cost from
the preceding experiment is avoided without weakening acceptance.

All 317 affected tests pass in 143.814 seconds. They include native ED/MPS,
preservation of an already resolved ray, successful and failed refinement,
saddles, invalid coordinates, direct-purity disagreement, actual C execution,
progress pagination, collection, reopening and retained comparison consumers.
The actual C control constructs an independent two-spin projector Hamiltonian,
solves it through the public ED path and compares the measured physical rays
with its analytic product rays within 2e-8. This tests the selected finite
integration proposition; it is not an autonomous research episode.

`WORK/numerical-mes-refinement-_08503f0` retains baseline failures, actual
measurements, attained-error records and test logs. The first new test had a
missing reference import; the first refactor used a matrix-only decoder for
vector coefficients; the first C assertion read only one progress page; and
one broader invocation named a nonexistent test module. These development
failures are retained separately from the corrected passing run. Ordinary
test roots and their small synthetic states are cleaned by their existing
owners. Original Hu archives and running research sources remain unchanged.
No new schema, agent instruction, optimizer algorithm or physical observable
is introduced. Later-source ordinary repository checks and general research
acceptance remain separate from this focused increment.

## Finite MES entropy-definition control

The next focused question concerns physical applicability rather than an
optimizer defect. The maintained method minimizes Renyi-2 entropy. Does a
stationary direction also minimize von Neumann entropy on the same finite Hu
candidate span? This does not require a complete autonomous study, a new
Hamiltonian solve, or a new production optimizer.

At `c849ae6e`, the control reuses the complete 220-state charge-sector ED
reference for the Hu 3x2 honeycomb hard-core-boson model and its retained q=2
MES measurements. Physical Schmidt matrices are independently formed by dense
tensor reshaping. Their Renyi-2 entropies reproduce the saved values within
1e-12 nats. Standard SciPy BFGS then searches von Neumann entropy in the two
projective coordinates, starting at each retained Renyi-2 direction. The
result is a lower-entropy witness where found, not a global-minimum proof.
An independent reduced-density-matrix eigendecomposition and native TeNPy
Schmidt contractions check the resulting entropies. The native controls use
exact small-reference MPS conversions, not new converged DMRG states.

For region `[0, 1, 2, 3, 4, 5]`, each retained direction has von Neumann entropy
about 2.0207655712 nats. A trial direction lowers it to 2.0185984129 nats while
increasing Renyi-2 entropy from about 1.7192357418 to 1.7236160353 nats. The
phase-independent physical-ray distance is about 0.0655943. The initial
von Neumann angular gradient is visibly nonzero; the native optimizer reaches
a gradient below 8e-9. For region `[0, 1, 6, 7]`, no corresponding change is
found from the retained endpoints. Replacing the directions changes the raw
two-cut overlap magnitudes by 0.0922528 in Frobenius norm. These raw overlaps
are not identified modular S matrices. Agreement between dense and native
entropies is within 1.34e-15 nats, so the observed difference is not explained
by contraction roundoff.

The experiment shows that finite-state entropy-definition sensitivity can
remain after successful optimization. It neither establishes the selected
q=2 span as the complete ground manifold nor favors von Neumann entropy as a
universal replacement. The original MES construction also explicitly uses
Renyi entropies and distinguishes the entropy index from universal information
in its stated regime; see Section II of
[Zhang et al., Phys. Rev. B 85, 235151 (2012)](https://arxiv.org/abs/1111.2342).
The developer follow-up is to assess consequential span/cut/definition
sensitivity against appropriate retained references, without interpreting
tighter optimizer tolerance as a remedy for a different objective. A second
public optimizer is not justified by this single control.

The follow-up uses the previously qualified Hu checkerboard 4x4, N=4 control,
with 32 physical sites and 35,960 charge-sector coordinates. It reuses the
first four columns of the retained 16-column ED archive, keeping its original
spectral-coverage limitations. This is the existing finite control, not the
paper's larger reference geometry. Independent number-resolved Schmidt
blocks require 2,301,440 bytes; no full 2^32-component ket is expanded. The
current Renyi-2 search returns four minima and one finite-overlap basis in
0.449 seconds, with the original Gram defect about 0.0509648.

Standard SciPy BFGS, starting from each Renyi-2 endpoint, also finds lower
von Neumann entropies in this q=4 span: decreases range from 0.00102067 to
0.00195440 nats and physical-ray distances from 0.0164929 to 0.0235312.
Independent Schmidt SVD reproduces each original Renyi-2 value within
1e-11 nats. In the phase-aligned before/after frames, the same original bare
quarter-turn changes by 0.0839913 in complex Frobenius norm; its entry
magnitudes change by 0.0619190. No phase fitting, orthogonalization or expected
category matrix is used. These are raw finite physical-action matrices;
neither is promoted to a vacuum-qualified S or T. The complete process takes
2.039 seconds and peaks at 172,441,600 resident bytes, with no new solve or
native-state load.

The Hu reference inspected at `8b42e385` explicitly selects spatial Renyi-2
MES. Its written common workflow also proposes sequential orthogonal-complement
search, but labels that optimizer contract specification-only. Neither that
orthogonality prescription nor an unimplemented workflow is adopted as
numerical evidence. Our measured nonorthogonal minima remain unchanged.
The existing public outputs already label their entropy definition,
finite-overlap status, local direction-error scope and unresolved physical
assumptions. This focused review finds no need to change their status or add
another optimizer. It closes the finite definition-sensitivity question on
these two controls; it does not settle their thermodynamic interpretation.

The honeycomb control takes 0.597 seconds after source loading and peaks at
185,106,432 resident bytes. `WORK/numerical-release-evidence-3j24wk4h` retains
the driver, source hashes, complete before/after coefficients and entropies,
raw overlap comparison, passing output and the first native-probe field-name
error. Original archives remain unchanged; no new source checkout, environment
or retained state copy is created. Only local evidence and this applicability
assessment change. This is focused method evidence, separately from general
research qualification and the later-source ordinary repository gate.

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
