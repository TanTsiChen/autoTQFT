# Shared ED geometry studies and adaptive coverage P0

## Scope and decision

The bounded numerical P0 is complete. This increment qualifies one ED policy
across declared sizes and boundaries,
repairs an adaptive-window failure found by physical controls, and evaluates
splitting, exterior gaps and local observations together. It adds no research
manager, solver, C scheduling layer or replacement for the retired batch recipe.
The numerical agent still chooses and reviews experiments. A shared scan only
creates ordinary plans through the existing public tool.

The qualification covers ten rectangular physical families and the existing
broader adversarial cohort. Every declared attempt remains in the denominator.
It establishes useful finite numerical evidence and a tested improvement cycle;
it does not prove a universal missed-state probability, autonomous research
quality, a thermodynamic phase or category correspondence. The separate
full-chain `T-FULLCHAIN-F-2D-EVIDENCE` question remains open.

## Implementation and scientific boundaries

- `numerical_program.plan(instances=[...])` shares physical parameters and ED
  options across a size/geometry list. It validates the list before recording
  plans. Each plan remains independently executable, observable and replaceable
  by a later experiment; a failed member does not freeze research.
- `compare_sizes` keeps boundary conditions in separate families. A conditional
  fit selects one boundary family and a declared growth coordinate. Couplings
  and microscopic definitions must agree. Unavailable or uncomputed requested
  shapes remain visible.
- The existing `finite_size` owner now compares both
  δq = E(q−1)−E0 and Δq = Eq−E(q−1), with their numerical interval estimates.
  It supports an explicit `quantity` for the existing conditional fit. It does
  not choose a physical q from a gap ratio. Numerical return count k and
  physical candidate dimension q remain separate.
- Geometry retains oriented aspect families, fixed transverse extents, parity
  and a physical metric. Rank-one/two periodic cycles use exact integer-winding
  reduction, including combinations shorter than the generating vectors. Open
  directions are not winding cycles. Symmetry, commensurability and adequacy
  relative to a correlation length still need scientific review.
- `ed_size_controls` and `ed_size_qualification` extend the existing qualification
  owners. Independent occupation/Pauli actions, free-mode spectra, classical
  energies, exact commuting-generator counts and complete small Hermitian
  references check the ordinary solver. The solver receives physical inputs
  and shared options; the independent oracle is consumed after computation.

All approximate physical arrays use float64 or complex128. Real represented
Hamiltonians retain real solvers, including short periodic examples where
complex hopping terms cancel exactly. Hermitian standard-library backends and
the previously qualified bounded recovery remain in place. Exact reference
relations and rational fit constraints remain exact arithmetic.

## Adversarial discovery, repair and independent validation

The first rectangular campaign attempted all 120 combinations of ten families,
two seeds, two oriented boundary/shape choices and three fault modes: ordinary,
omitted lowest state and biased boundary. It found no false acceptance, but
failed to recover useful q=1 and q=4 subspaces in two 3×2 plaquette-with-field
cylinders.

A coarse exact reference isolated eight states, whereas the small partial
method's allocation could return six. Treating eight plus exterior states as
a mandatory observation floor skipped the smaller-window comparisons and
blocked recoverable finer subspaces. The repair uses a count-derived allocation
hint only when the counted band and its exterior fit the available window.
Otherwise it retains the count evidence and ordinary configured growth ladder.
It changes neither acceptance tolerances nor the user's minimum count. An
eight-state reference band is not evidence of eight-fold ground degeneracy.

| Campaign | Complete denominator | Outcome |
| --- | ---: | --- |
| Discovery, source `2ade0826` | 120 | Two useful-subspace recovery failures; originals retained |
| Identical inputs after repair, `8e773abc` | 120 | All pass; both failures repaired; no previously verified subspace lost |
| Fresh seeds and exchanged geometries, `8e773abc` | 120 | All pass, including injected omissions and boundary bias |
| Existing LOBPCG cohort | 522 | All pass; all 1,747 previously verified prefixes retained |
| Existing PRIMME cohort | 522 | All pass; all 1,774 previously verified prefixes retained |

Each backend replay preserves its own exact physical inputs, matrices and solver
options. Previously accepted prefixes become explicit recovery obligations;
there is no cross-backend substitution of the acceptance set. New seeds do not
make every commuting/free control a different Hamiltonian. These are bounded,
fully accounted tests, not a statistical estimate of universal reliability.
The same-case rectangular elapsed times were 29.1 and 30.0 seconds; fresh
validation took 28.5 seconds. Concurrent host work prevents interpreting these
as a hardware-normalized performance comparison.

## Actual size and geometry studies

The ordinary public tool path ran 104 declared experiments, including local
projections, connected correlations, column-cut EE/ES, separate geometry
comparisons and explicitly selected FSS. Shared initial options used four
threads, a 6 GiB memory allocation, dense pilots through dimension 128,
initial/minimum/maximum partial counts 4/8/64 and relative pair tolerance 1e−8.
These are this experiment's allocations, not production restrictions.

| Physical family | Experiments | Largest dimension | Sum of `run` times, seconds |
| --- | ---: | ---: | ---: |
| Critical free fermion | 18 | 65,536 | 188.1 |
| Massive free fermion | 18 | 65,536 | 186.5 |
| Complex hopping/boundary twist | 15 | 65,536 | 297.8 |
| Ordered transverse-field Ising | 8 | 4,096 | 1.9 |
| Paramagnetic transverse-field Ising | 7 | 512 | 0.5 |
| Frustrated classical Ising | 7 | 512 | 0.7 |
| Commuting plaquette | 11 | 65,536 | 78.3 |
| Plaquette with transverse field | 8 | 4,096 | 4.1 |
| Ordered three-state model | 7 | 19,683 | 45.2 |
| Complex three-state model | 5 | 729 | 6.0 |

Each family keeps its microscopic couplings fixed. The complex fermion family
uses uniform hopping phase with cosine 3/5; it tests a periodic twist, not
nonzero magnetic flux through each plaquette. Noncommuting complete reference
diagonalizations extend through dimension 4,096. Larger free, diagonal and
commuting cases have separate complete spectral references.

The 104-experiment driver finished in 829.6 seconds, including its measurements
and independent checks. The longest `run` took 135.6 seconds. Observed process
RSS peaked at 2.08 GiB, below its 6 GiB planning allocation. Large matrix actions
actually used four threads. Small kernels may use fewer; no single-core or
idle-host prerequisite was imposed. These measurements include contemporary
competing work and are not a backend speed ranking.

### A large genuine degeneracy requires another allocation

103 of the original experiments recovered a qualified complete low manifold.
The remaining 3×3 frustrated torus has 102 exact ground states. Its partial
method could return only 51 states and correctly accepted no complete prefix.
The ordinary reference-count evidence already reported 102; independent checks
confirmed the deficit. The original report remains failed for this recovery
requirement, rather than being relabelled as a successful ground-space solve.

A subsequent ordinary study raised the shared dense-pilot allocation to 1,024
and repeated all seven geometries of that family. All seven pass. The 3×3
complete dimension-512 spectrum has δ102=0 and Δ102=4. The follow-up driver took
0.82 seconds. A regression now exercises both the honest partial nonresult and
the complete follow-up. Thus 111 computations are retained for 104 distinct
physical instances; the extra seven do not inflate model coverage.

### Finite gap, internal splitting and geometry give different information

For the critical free model on a cylinder periodic in x and open in y,
fixed open width Ly=2 gives Δ1=1 as Lx grows. Increasing the open width instead
gives Δ1=2[1−cos(π/(Ly+1))], which closes. The massive control adds one to
these gaps. A declared inverse-square/inverse-fourth model with remainder
3/(Ly+1)^6 retains the analytic limit in both selected fit ranges.

| Declared series/quantity | Conditional limit envelope |
| --- | --- |
| Critical, grow open width, q=1 exterior gap | [0, 0.000841] |
| Critical, fixed open width two, q=1 exterior gap | 1 within 1.3×10−12 |
| Massive, grow open width, q=1 exterior gap | [0.999345, 1.000841] |
| Massive, fixed open width two, q=1 exterior gap | 2 within 1.5×10−12 |
| Twisted hopping, fixed circumference two, grow open width | [0.799345, 0.800841] |
| Critical square tori, q=2 internal splitting | [0, 2.06×10−9] |
| Massive square tori, q=2 internal splitting | 1 within 1.2×10−9 |

All seven analyses retain both declared ranges; all 14 fits contain the known
analytic limit. The positive 0.8 limit in the twisted example is another finite
circumference effect. The q=2 massive example includes an excitation: its finite
splitting rules out interpreting that chosen pair as a degenerate ground band.
Exact rational constraint solving does not upgrade numerical input intervals
into rigorous spectral enclosures or validate the chosen asymptotic model.

The interacting observations provide further distinctions:

- On the ordered Ising 3×3 torus, q=2 splitting is approximately
  1.11×10−6 and the exterior gap is 7.807. Yet the projected onsite Z differs
  from a scalar by operator norm 0.992. This low doublet is locally
  distinguishable. A small splitting/gap ratio alone would miss that fact.
  Cylinder splitting decreases from 6.10×10−6 at 3×3 to 5.24×10−8 at 3×4,
  while the exterior gap stays near 5.4; no universal power-law fit is imposed.
- The commuting plaquette torus has q=2 at 3×3 and q=4 at 4×4, both with
  exterior gap four. The respective cylinders have q=8 and q=16 with exterior
  gap two. Selected onsite deviations are around 1e−10 or less. Parity and
  boundary contributions therefore remain explicit even when these onsite
  tests cannot distinguish them.
- With transverse field, the 3×3 plaquette torus has a supported q=2 band
  with splitting 0.002243 and exterior gap 3.6. On the cylinder, q=2 cuts a
  degenerate boundary and is refused; the supported q=8 band has splitting
  0.005940 and exterior gap 1.908. A torus-selected q cannot simply be reused.
- The three-state ordered model has a complete q=3 ground manifold on the
  3×3 torus, but onsite scalar deviation 2/3. Multiple low states and a gap
  do not establish topological degeneracy.

Local probes select boundary/interior sites and boundary/interior/distant pairs.
The current pair API supplies connected correlations, not pair-support
projected-operator indistinguishability. EE/ES use a declared physical column
cut; individual eigenvectors are not MES, and rotations within a degenerate
space can change their entropies. No TEE, edge CFT, correlation length or phase
classification is inferred from these measurements.

## Reopening, integration and retained evidence

The frozen 11-study collection reopens all 111 bound frames, including explicit
returned-pair revalidation of 59 partial frames. The text handoff is tested with
array loading disabled; eigensolving and new count proofs are disabled during
the review. All 1,123 original files are unchanged, and all 14 analytic FSS
checks pass. The first audit invocation incorrectly supplied the pre-export
model presentation; using the ordinary numerical-input exporter corrected the
audit without changing any scientific artifact.

Real DSH testing found that the new FSS quantity enum omitted its explicit
string type. Python calls accepted it, but the native tool registry refused
agent startup. `7594cfde` repairs that interface and retains the 102-state
regression. The initial DSH invocation also omitted the required local work
directory setting; both unsuccessful test launches retain their logs. Neither
submitted or terminated numerical jobs. The corrected DSH suite passes all
48 controls, including actual local C composition with scripted model traffic.

The receiving owner had independently reached `fc9e0c2c` and accepted the prior
numerical-chain delivery. This branch also carries its `ca1edc6e` request-error
continuation repair in the four affected numerical consumer files, without
changing that owner's worktree or copying its task ledger. The final joined
runtime source is `820a92ee`. Its 360 Python tests, 48 actual DSH controls and
ordinary G0/G1 all pass. The final source also reopens the eleven text
catalogues with array loading and solving disabled, preserving all 111 attempts
and 1,123 original files. Lifecycle, theory-boundary, ledger and documentation
link checks pass. These checks qualify this delivery's stated boundaries.

Evidence remains under work key `numerical-p0-geometry-fcb9uvce`:
`discovery-v1`, `regression-v2`, `holdout-v2`, both `legacy-*-v2` collections,
`physical-v2`, and `physical-followup-v2`. Their plans, frozen source commits,
native progress, reference failures and summaries remain retained. The
`recovery-comparison.json`, `legacy-preservation.json`, `physical-analysis.json`
and `archive-review-normalized.json` records bind the comparisons above;
`final-catalogue-rejoin.json` checks the receiving-compatible source.
Reproduction commands belong in [Install and operate](../INSTALL_AND_OPERATE.md).

Subsequent numerical work should extend useful physical questions and measured
complete-path cost while preserving this cohort and adding fresh adversarial
cases. Broader agent judgment, larger interacting studies and later DMRG or
larger-support observables retain their own scientific requirements.
