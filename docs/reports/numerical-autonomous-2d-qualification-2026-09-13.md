# Autonomous finite-system ED: interacting two-dimensional qualification

This dated report records the numerical-methods execution of the six-step
[research qualification plan](../ROADMAP.md). Its subject is useful, reliable
finite-system ED research for questions about 2+1D intrinsic topological order.
It does not identify an infinite-system phase from small tori, release the
category database or activate a product writer.

The actual study and external checks consume immutable full-chain `c7706ff2`.
The Hamiltonian, standard SLEPc eigensolver, adaptive and measurement kernels
retain the numerical implementation qualified on `39559a7d`. Shared input,
history and analysis consumers have their own receiving checks. No new
eigensolver, construction-specific optimization or research manager is added.
Evidence uses private work key `numerical-autonomous-2d-9xb963aq`; each C job
freezes its source, script, inputs and outputs. Machine configuration and
credentials are excluded from this report.

## Physical question and independent references

The role receives an explicit complex Hermitian hopping Hamiltonian on a
honeycomb lattice with two hard-core-boson factors per cell, periodic geometry,
and a question at one particle per two unit cells. The local occupation labels
are 0 and 1. Physical tensor factors follow `2*(x + Lx*y) + sublattice`.
In the convention with a minus sign before each hopping sum, the couplings
are `t=1`, `t'=0.60`, `t''=-0.58` and oriented phase magnitude `0.4*pi`.
Onsite exclusion makes the finite-density many-body problem interacting.
The input contains no predicted degeneracy, category, modular matrix, phase
label or reference solution. The selected packet declares target answers not
supplied. Familiar-Hamiltonian recognition and general physical hypotheses
remain possible.

Evaluator-side literature identifies this parameter choice with the honeycomb
flat-band model studied by Zhu, Sheng and Haldane. Their principal hard-core
boson MES example has 4x4 cells and eight particles. Our smaller, differently
shaped tori do not reproduce that published modular-matrix calculation.
The paper itself reports finite differences between MES entropies and a small
nonzero overlap, supporting the need to retain finite-size qualifications.
See [the original study](https://arxiv.org/html/1305.2255v1).

The evaluator constructs the hopping bonds independently with QuSpin, without
the production lattice expansion, matrix action or measurement implementation.
Small selected sectors are fully diagonalized with standard Hermitian LAPACK.
For 5x2, every translation block is fully diagonalized and all 15,504 energies
are retained. The larger 24-site references resolve all twelve commuting
translation sectors, retain independent starts and check the physical
projections, invariance, sector dimensions and coverage of the compared energy
range. These larger partial references are not a full-spectrum certificate.
No expected degeneracy enters their construction.

All physical arrays and numerical work use `float64` or `complex128`.
The qualified runtime uses NumPy 2.5.1, SciPy 1.18.0, QuSpin 1.0.1,
PETSc 3.25.4 and SLEPc 3.25.1. The scientific role uses `gpt-6-astra` with
effort `max`; no model or effort substitution is made after the initial
environment failures.
QuSpin's native descending product labels are explicitly mapped to the
physical factor convention. Projectors and degenerate-cluster containment are
compared, rather than gauge-dependent individual eigenvector entries.

## Autonomous experiment choices

The actual role chooses small 3x2 and 4x2 complete sectors, then 4x3 versus
equal-area 6x2, a held-out 5x2 thin geometry, and adjacent particle sectors on
3x2. It selects the windows, solver option, allocations and observables through
the existing numerical program. The study allocation permits eight solves,
at most twelve cells and selected-sector dimension 200,000; it is not an
ED implementation limit. The local C pool has four available threads and
22 decimal GB within the shared 32 GB numerical allocation.

The initial 9 GB large requests fail preflight before submission. The role
uses their complete adaptive-path estimates to prepare adequately allocated
requests. The 4x3 request starts directly with robust GD. Its 8-to-16 expansion
passes eight retained columns through the standard initial-space interface;
the other comparison starts remain independent. After observing its cost,
the role chooses the default LOBPCG/GD path for subsequent thin geometries.
Unacceptable solver candidates remain in the attempts and do not become
accepted frames, including candidates whose native solver reported convergence.

The role tests the full local transition-density map, hopping and connected
density correlations, inequivalent entanglement cuts and finite MES minima.
It also requests the neighboring particle sectors to test finite charging
curvature while explicitly retaining the other unsolved sectors. A requested
measurement whose allocation is insufficient remains unavailable; its absence
does not count as a negative physical result.

## Finite spectrum and geometry

For the nominated density, let the splitting be `E2-E1` and the exterior gap
be `E3-E2`. All values below refer to the selected conserved particle sector.
The two lowest energies are split at these sizes; calling this a two-state
candidate band does not assert exact ground-state degeneracy.

| Cells | Sites / particles | Sector dimension | Splitting | Exterior gap |
| --- | --- | ---: | ---: | ---: |
| 3x2 | 12 / 3 | 220 | 0.000430001854 | 0.370221337494 |
| 4x2 | 16 / 4 | 1,820 | 0.014520678916 | 0.404797795894 |
| 5x2 | 20 / 5 | 15,504 | 0.020671372411 | 0.397444858244 |
| 4x3 | 24 / 6 | 134,596 | 0.002093556204 | 0.532618985708 |
| 6x2 | 24 / 6 | 134,596 | 0.025007218583 | 0.394665614584 |

The first three width-two sizes already show why an isolated pair is
insufficient for topological identification. Its splitting grows along the
thin series. At 4x2, single-site projected operators are scalar within numerical
precision, while a two-site intracell operator distinguishes the pair with a
measured norm-one witness deviation about 0.139. Equal onsite densities alone
would miss that distinction. On 4x3 the corresponding witness is about 0.02595;
the full-map upper estimate also decreases. These are bounded-support finite
observations. One wider torus does not determine a two-dimensional limit.
Witnesses are lower bounds selected from each frame, not a unique
gauge-independent maximizing operator.

The role's column/row entropy comparison tests a weakly coupled-column
alternative on the thin tori. A row entropy near `Lx*log(2)` is a finite
observation, not a topological entropy. The physical supports and boundary
lengths change between cuts, so these data cannot be fitted as interchangeable
area-law samples.

The actual public size analysis retains q = 1, 2, 3, 4 and 6 across all five
geometries, with the fixed-density sector sequence stated explicitly. All
50 serialized splitting/exterior-gap values agree exactly with the retained
energies. It performs no thermodynamic fit. The adjacent-sector comparison
accounts for all 4,096 product states on 3x2, of which 781 are supplied in
N = 2, 3 and 4 and 3,315 remain unsolved. The finite charging curvature
`E(N-1)+E(N+1)-2*E(N)` at N = 3 is approximately 0.9250702893. N = 4 has
lower energy than N = 3 at zero chemical potential; a fixed-density result
does not assert the unrestricted ground sector.

## Reference counterexample and correction

On 6x2 the evaluator's original two complex SciPy ARPACK requests, each with
`k=24`, `which='SA'`, `tol=1e-12` and `ncv=100`, agree in all returned energies.
Each returns only three independent directions at the excited energy about
`-13.71748148319044`. Their combined columns contain four independent
directions, with residuals below `4.5e-12`. Fourteen lower directions plus
this quartet prove that the returned eighteenth energy, about
`-13.70370790747`, is too high. The ground pair is unaffected by this particular
counterexample.

The same invocation on the independently saved CSR matrix, directly through
`scipy.sparse.linalg.eigsh` without the project action or logging wrapper,
reproduces the ordered energies exactly. Thus this is a demonstrated
lowest-k error of that installed package invocation on that matrix, not a
production-SLEPc defect, insufficient requested ground-band size or evidence
that all ARPACK uses fail. Small residuals and agreeing partial references
alone did not check multiplicity.

The replacement uses independently constructed QuSpin translation projections.
A complete 3x2 control reproduces all 220 eigenvalues before the larger
references are used. The 6x2 quartet resolves across momentum sectors and all
sector search endpoints lie above the retained comparison window. The same
check is applied to 4x3; its production frame agrees with the resolved reference.
The 5x2 full-block calculation provides a further complete-spectrum check of
this reference construction. Original defective reference outputs and the
direct-call reproduction remain immutable; acceptance uses separate resolved
assessment records.

## Measurement qualification and applicability

Independent QuSpin operator and partial-trace checks first assess reference
frames on 3x2, 4x2 and 4x3: local transition matrices, noncontractible parity
strings, two cuts with repeated MES starts, and a seven-term finite
Kitaev-Preskill subtraction. Density matrices are fully diagonalized within
all their particle-number blocks. Maximum discrepancies are approximately
`2.1e-14` for local matrices, zero for the tested strings, `3.2e-15` for MES
entropy and `1.1e-13` for finite entropy-subtraction terms.

These checks retain nonorthogonal finite MES minima; they do not force an
expected number or orthogonalize minima to manufacture modular data. Two cut
bases alone do not establish S/T. The finite subtraction leaves thermodynamic
gamma unset. The existing physical toric-code action controls, perturbed
TEE/MES controls and qualified transport paths remain the positive and adverse
modular-method evidence for this release; their applicability assumptions are
unchanged. Re-encodings across local spaces are implementation coverage, not
additional physical phases.

The independent evaluator also checks the numerical agent's actual states,
supports and MES coefficients, rather than only a convenient reference basis.
All thirteen completed measurements pass 396 value comparisons with maximum
error `2.1e-14`. The first allocation-refused measurement is retained separately;
the role repeats the same 4x3 cuts successfully with a 5 GB allocation after
collecting the long jobs. The independent check includes that replacement and
the subsequent 6x2 local maps and entropies. Scientific interpretation is
assessed separately from equality of the measured values.

## Complete numerical cost

GB here is decimal GB. Times and memory are complete C job observations on a
shared host. They include compilation, adaptive attempts and diagnostics;
they do not rank algorithms using different geometries or thread allocations.

| Cells / particles | Numerical path | Threads | Planned peak GB | C peak GB | C seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| 3x2 / 3 | Complete selected sector | 1 | 0.149 | 0.155 | 7.671 |
| 4x2 / 4 | Complete selected sector | 2 | 0.827 | 0.470 | 13.742 |
| 4x3 / 6 | Robust GD, 8 to 16 | 4 | 19.353 | 7.630 | 763.273 |
| 3x2 / 2 | Complete selected sector | 1 | 0.136 | 0.148 | 8.389 |
| 3x2 / 4 | Complete selected sector | 1 | 0.193 | 0.175 | 8.898 |
| 5x2 / 5 | Default with GD recovery, 8 to 16 | 1 | 2.135 | 1.179 | 80.758 |
| 6x2 / 6 | Default with GD recovery/refinement, 8 to 16 | 2 | 18.113 | 8.157 | 957.802 |

The small N = 2 and N = 3 observations exceed the numerical planning estimate
by about 12 MB and 6 MB respectively, within their explicit 0.5 GB and 1 GB
job allocations. Planning estimates include allowances, not a guarantee about
process startup or sampling. The larger production paths remain below their
complete-path estimates. An evaluator's initial 4 GB reference allocation was
too small: C sampled about 4.97 GB and its process observation reached about
5.20 GB. That overrun is retained; subsequent comparable reference jobs receive
6 GB. No running solve is killed for its elapsed time or estimated memory.

On 6x2, an expanded LOBPCG call reports native convergence but fails the
physical returned-frame check. The independent expanded call passes pair
checks but needs tighter frame accuracy. GD recovery and refinement supply
the final accepted comparisons without relaxing the original requirements.
This distinguishes native return, accepted physical accuracy and lowest-index
assessment. All sixteen final energies and their appropriate eigenspaces
agree with the translation-resolved reference; maximum energy error is
`5.2e-13`. The corresponding 4x3 error is below `7.1e-13`, and 5x2 agrees
with its complete spectrum within `1.4e-13`.

Per-job environments set standard-library threads before numerical imports.
The role deliberately partitions its four-thread allocation among concurrent
requests. Small kernels and standard serial sparse actions need not occupy
every allocated core. No chip-specific tuning, artificial one-thread gate or
multicore speedup claim is introduced. The representative long jobs retain
startup observations and repeated scientific reviews of convergence, residuals
and phase changes, with revised next-review intervals. C retains execution
and resource observations; the numerical role owns interpretation and follow-up.

## Receiving and completion

The role exits normally after 2,855.185 seconds and freezes its analysis after
collecting all seven submitted jobs. The public receiving reader reopens its
fourteen measurement attempts, sector analysis and five-geometry analysis;
one refused measurement and its successful replacement both remain. All
2,649 returned eigenpairs, including the complete small-sector frames, have
independent spectrum/span comparisons. The analysis binding begins
`8216d41f4edb88b7`; `scientific-assessment.json` retains the separate review.

The frozen interpretation passes review for its stated finite claims. It
distinguishes exact finite GSD from the candidate pair, retains the
nonmonotone onsite result, tests its thin-column explanation on subsequent
geometries, and treats ordering and bulk-gapless alternatives as unresolved.
It proposes stronger ordering and charge tests and a properly defined twist
family. These are useful research decisions, not merely a list of unknowns.
The stronger evaluator references remain outside the original role and do not
rewrite its honest original coverage qualifications.

Its proposed 4x4 extension is a scientific question, not an admitted next job.
For this HCB model, 32 sites with eight particles have dimension 10,518,300.
The current 256-column complex GD basis alone needs 43.083 GB before other
workspace. A new request must respect the shared 32 GB allowance and assess
the complete generic method, a justified reduction or another numerical
method. Feasible retained-state ordering tests can proceed without that solve.
This remaining cost qualification does not invalidate the completed study or
make maximum possible dimension a release gate.

The received executable `c7706ff2` already passes 156 focused shared Python
controls, 59 DSH integration controls and ordinary G0/G1, as recorded by
full-chain report commit `0d3786cb`. This numerical receiving additionally
passes ten real/complex native controls, all fifteen current finite-size
controls and the actual studies above. Numerical-worktree G0/G1 also passes.
The first gate invocation used an unconfigured system Python without
`tomllib`; rerunning with the established project environment passes, without
changing source or dependency requirements. Initial scientific-launch
dependency/PATH failures produced no ED jobs and remain distinct from the
successful qualified launch. External measurement-harness setup errors were
corrected before their successful reference runs; no acceptance criterion was
weakened.

The selected six-step delivery closes as follows:

| Step | Disposition and evidence |
| --- | --- |
| 1. Autonomous study cycle | Complete for this physical-input-to-frozen-analysis study: autonomous plans, C execution/review, recovery, observations and independently assessed finite conclusions. |
| 2. Physical reasoning and larger geometries | Qualified across the retained perturbed edge-spin torus review, full-chain's independent honeycomb-spin study and this new interacting HCB family. The new 4x3/6x2 requests extend useful geometry, rather than only Hilbert-space dimension. These are three physical families, not multiple encodings counted as phases. |
| 3. Demonstrated defects | The current production standard calls and recovery pass. The newly disproved partial reference is preserved, directly reproduced and replaced with qualified symmetry-resolved evidence; earlier numerical fixes retain their original tests. |
| 4. Physical measurements | New local/global, finite entropy and MES comparisons supplement existing physical toric-action S/T, perturbed TEE/MES and transport qualifications. Unsupported cycles, endpoint actions, asymptotic TEE and unresolved directions remain explicit boundaries. |
| 5. Research-lesson transfer | Existing instructions transfer full-local-algebra, geometry, sector and precision reasoning to this held-out interacting family. The role forms a column hypothesis from smaller cases and tests subsequent 5x2/6x2 observations; the wider geometry limits that explanation. There is no new eigensolver or measured improvement in inference efficiency. |
| 6. Scoped ED release qualification | Complete on the declared received source, combining actual research, independent references, current shared consumers, retained finite-space controls and complete local costs. This is numerical-module qualification, not a product or universal TQFT-classifier release. |

The supported implementation floor remains the independently qualified
spinless fermion, spinful fermion, hard-core boson, finite-cutoff boson,
spin-1/2, spin-1 and spin-3/2 families, plus the declared general-spin cases.
All 72 ordinary-measurement controls on the unchanged corrected kernels remain
valid; their [per-family accounting](../../STATUS.md) is not repeated as a new
campaign. Fermionic ordering, physical tensor maps, inner products, local and
global words, entropies and complete-cluster comparisons retain their tested
conventions. Arbitrary new local algebras need their own independent examples.

Further scientific studies can now use this ED module. They should select
informative geometries, parameters and observables from actual lattice
questions, preserve adverse outcomes, and repair demonstrated defects in the
existing owners. The present evidence gives no reason to default to supplied
target answers, add a mandatory disclosure study or start another framework.
