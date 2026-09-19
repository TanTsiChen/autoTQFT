# Numerical topological-data method audit

This review traces the currently exposed ED/MPS measurements from their
mathematical definitions to contractions, public outputs and interpretation.
The central distinction is between a correctly evaluated finite-state quantity
and evidence that this quantity represents a thermodynamic topological datum.
The former alone does not establish the latter.

The reviewed development head is `41b247cd`, with numerical implementation
unchanged from PR53 head `e5383be0`. Dynamic probes reuse the clean persistent
`b4a6445e` source: the difference to `41b247cd` contains documentation and task
records only. Evidence is retained under
`WORK/numerical-topo-data-audit-tzf16cl7`. No production algorithm, scientific
result archive, proposer input or agent instruction is changed by this audit.
PR53 was still open at `e5383be0` when checked during the review.

## Findings that require correction

### A1. MPS parity admission uses a different error quantity from ED

[`mps_observables.parity`](../../prototype/autotqft/realization/mps_observables.py)
tests `min(abs(<P>-1), abs(<P>+1)) <= tolerance`. ED instead measures the norm
of the minority parity component and compares that **amplitude** with the
state tolerance. For minority amplitude `a`, the expectation defect is
`2*a*a`; these are not interchangeable error criteria.

A four-site spinless-fermion pure state with minority amplitude `5e-5`, in
both representations and at the same `1e-8` tolerance, produces:

| Observation | ED | MPS |
| --- | --- | --- |
| Physical total-parity assessment | mixed | resolved |
| Physical region entropy | unavailable; mathematical diagnostic retained | `5.201743774436196e-8` nats |
| Two-candidate MES objective with that minority amplitude throughout the span | refused | admitted |

This is not an eigensolver or entropy-contraction error. It is inconsistent
physical-state admission feeding both TEE and MES. The two-column probe is
orthonormal and every normalized vector in its span has the same minority
amplitude, so a different candidate basis does not resolve the problem.
Evidence: `results/parity.json`, `results/parity-mes.json` and their scripts
under `probes/`.

The repair should give ED and MPS a consistent, explicitly stated physical
criterion. Merely subtracting a rounded `<P>` from one and taking a square root
would retain cancellation near a pure sector. Use native charge evidence or a
numerically justified native minority-component calculation; account for its
work without expanding a full ket or silently projecting the source state.
This is a required correction, not a new eigensolver or research framework.

### A2. Raw MPS entropy fields remain physical for a parity-mixed pure state

For an equal superposition of `|0000>` and `|1110>`, both implementations
identify mixed total parity. ED returns null physical entropy fields and
retains a labelled mathematical Schmidt diagnostic. MPS
[`entanglement`](../../prototype/autotqft/realization/mps_observables.py)
still returns `entropy_nats = log(2)` in its ordinary region row, with only a
separate top-level parity record. This disagrees with the physical/diagnostic
distinction in the shared measurement contract.

There is an existing downstream safeguard:
[`_entropy_sample`](../../prototype/autotqft/realization/numerical_program.py)
refuses a recorded MPS entropy comparison when parity is explicitly mixed.
MPS TEE also leaves its gamma value null in that case. Neither safeguard
corrects the raw entropy output, and neither catches A1's incorrectly resolved
classification. Preserve the original mathematical spectrum but label it
consistently at the measurement boundary. Do not reinterpret old records as
new measurements.

### Four existing PR53 findings remain separate open work

These were reported before this audit; the new independent contractions below
do not close them:

| Defect | Trigger and consequence | Required correction |
| --- | --- | --- |
| Origin-dependent structure factor | A common exact origin shift `0 -> 10^16` changes a three-site GHZ value at reciprocal fraction `1/3` from approximately zero to `0.79514`. Absolute coordinates were rounded before origin cancellation. | Form exact relative positions before binary64 conversion; check translation invariance. |
| Operator-rescaling rejection | Rescaling a legitimate Hermitian operator to `1e-6 * sigma_y` can make a valid complex-state correlation return `inconsistent_even_hermitian_moments`. | Separate the linear first-moment and quadratic second-moment roundoff scales. |
| Many-momentum memory admission | A one-site 20,000-momentum request fits the reported approximately 1.07 MB estimate under 2 MiB, while saved JSON alone occupies about 7.07 MB. | Count requested outputs, copied requests and serialization before admission. |
| Broken text-only history links | A valid historical correlation result refers to a virtual measurement resource backed by `inputs/history.json`; report rendering treats it as a standalone file. | Resolve the link to the actual retained container while preserving the resource identity. |

The original reports and reproductions are linked from
[PR53](https://github.com/TanTsiChen/autoTQFT/pull/53) and the
[numerical review comment](https://github.com/TanTsiChen/autoTQFT/pull/53#issuecomment-5737446694).
The first two are scientific numerical defects; the latter two affect resource
admission and inspectable evidence. None establishes a defect in the ED solver.

## Calculation paths and their scientific limits

### Low-energy candidates, splitting and exterior gap

For ordered energies `E_1,...`, a candidate prefix of dimension `q` has
internal splitting `delta_q = E_q - E_1` and exterior gap
`Delta_q = E_(q+1) - E_q`. The
[`spectral_window`](../../prototype/autotqft/realization/spectral_window.py)
owner keeps these differences separate from uncertainty and evidence that the
levels have the claimed lowest-energy indices. Residuals alone cannot provide
that index evidence. A returned next Ritz value without exterior coverage does
not establish a positive lower gap; a window ending at `q` needs separate
exterior information.

Adaptive window expansion allocates and checks more states. It does not decide
physical GSD by equating the requested count with a degeneracy or by taking a
single largest relative gap. State/subspace precision remains separate from
energy/index precision. Multiple DMRG variational candidates are not an
ordered complete spectrum, even if their individual energies and variances
are well converged.

[`finite_size`](../../prototype/autotqft/realization/finite_size.py) retains
geometry/sector distinctions and supports an explicitly declared interval
model `gap(L) = a0 + sum(a_p/L^p) + r(L)`, with a supplied remainder bound.
Its coefficient constraints are exact rational arithmetic on the supplied
numerical estimates. Model changes and removal of small sizes are retained;
the output does not choose a universal asymptotic law, physical GSD or
unconditional bulk gap. Thin cylinders and two-dimensional growth are different
limits. This audit checks the estimator, not the completeness of every prior
eigensolver campaign or the validity of a user's chosen scaling law.

### Local observables, strings, loops and correlations

[`observables.product_diagnostics`](../../prototype/autotqft/realization/observables.py)
and its native MPS counterpart compute complete matrix elements
`M_ab = <psi_a|O_1 ... O_r|psi_b>` in the declared physical chain order.
The rightmost operand acts first. Grading supplies the fermionic signs;
an explicitly requested physical string remains part of the operator. The
implementation acts with the complete word before projecting. It does not
replace `V† A B V` by `(V† A V)(V† B V)`.

Connected quantities specify the state: an individual pure column, or the
normalized projector onto a resolved span. These differ from an unweighted
mixture of nonorthogonal MPS candidates. Native Gram whitening is used for
span averages while original candidate matrix elements are retained.

Local indistinguishability uses full transition density matrices, including
off-diagonal transitions. The ED bounded-region tool tests the parity-even
operator algebra through `D(O) = V† O V - tr(V† O V) I/q`, with a measured
witness and a Hilbert-Schmidt upper estimate. Its value is basis invariant;
`q=1` is vacuous. MPS offers explicit selected-probe matrices, not the same
complete arbitrary-region algebra enumeration.

The new correlation analyzer forms `C_ij = <O_i O_j> - <O_i><O_j>` and
`S(k) = sum(exp(i*k*(r_j-r_i))*C_ij)/N`, with a separately retained raw
channel. Its optional periodic second-moment length uses the peak-to-neighbor
ratio and a declared reciprocal direction. It is not a general exponential
decay fit, and A1/A2 above are unrelated to its two PR53 arithmetic defects.
Neither a long string nor a structure factor is automatically an identified
anyon/Wilson operator or TQFT invariant.

### Entanglement entropy and spectrum

After the physical region is gathered before its complement with the proper
fermionic signs, ED obtains the Schmidt values from a coefficient-matrix SVD.
For `p_i = s_i^2`, it reports `S = -sum(p_i log(p_i))`,
`S_2 = -log(sum(p_i^2))`, and entanglement energies `-log(p_i)` in natural
logarithms. Exactly zero probabilities represent infinite entanglement
energy. Compressed ED uses the same state on its explicit physical support.

MPS uses native canonical Schmidt values. Non-prefix regions are brought to a
prefix by graded adjacent swaps, retaining every nonzero singular value; no
full state vector is formed. This can increase bond dimensions and is planned
before contraction. Exact contraction of a finite-bond state does not prove
that it approximates the desired ground state. A1/A2 must be repaired for the
fermionic physical interpretation. Ordinary ES does not identify an edge CFT,
and a single chain-prefix entropy is not TEE.

### TEE: finite KP and LW subtraction

The implemented finite combinations are

```text
gamma_KP = -S(A)-S(B)-S(C)+S(AB)+S(AC)+S(BC)-S(ABC)
gamma_LW = [S(AB)+S(BC)-S(B)-S(ABC)]/2
```

ED and MPS share
[`entropy_subtraction`](../../prototype/autotqft/realization/topological_observables.py),
using their own region contractions. Disjoint supports and a nonempty exterior
are checked. These set conditions do not prove a KP disk construction or an LW
thick annulus with the required separated connecting pieces, nor that the
region lengths exceed the correlation length. Those physical requirements
come from [Kitaev–Preskill](https://arxiv.org/abs/hep-th/0510092) and
[Levin–Wen](https://arxiv.org/abs/cond-mat/0510613).

The output leaves `thermodynamic_gamma` null. A supplied trace-distance upper
estimate can give an entropy-continuity allowance; the public measurement does
not manufacture such an estimate from a DMRG stopping flag. The target-aware
comparison preserves missing error estimates and finite-size uncertainty.
A passing negative control gives `gamma_KP = log(2)` for a four-site
short-range entangled cluster state. Matching a familiar number is therefore
insufficient evidence of intrinsic topological order.

### MES: an optimization inside a supplied candidate span

For `psi(c) = sum(c_a psi_a)`, the objective is **Rényi-2** entropy,
not von Neumann entropy: minimize `-log Tr(rho_A(c)^2)`. ED caches a `q^4`
purity tensor. MPS builds it from native left/right Schmidt cross-overlap
environments, using the actual candidate Gram metric. A standard SciPy BFGS
multistart search operates in an orthonormal coordinate frame for that span.
Native uncompressed MPS sums/direct Schmidt calculations check retained
objective values independently of the cache.

The search retains stationary points, gradient and tangent-curvature evidence,
repeat discoveries, direction uncertainty and all candidate bases admitted by
the allocated assembly. Finite MES nonorthogonality is not repaired after the
search. Search tolerances, finite-difference curvature and finite starts are
numerical choices; they do not certify a global minimum or all MES directions.
The choice of span, its ground-state accuracy and coverage, and whether the cut
is the intended noncontractible cylinder remain separate physical questions.
The MPS parity admission defect affects this route before optimization.

### S/T: three distinct conditional routes

**Two cuts.** The implementation returns raw MES overlaps and Gram matrices,
with an optional first-row/column phase convention, but leaves `S` null.
Independent label permutations and the Abelian/vacuum anchor are unresolved.

**Three cuts.** With `M_ij = V_i† V_j` and `R` fixing first-row/column phases,
it evaluates `S_candidate = R(M_21)^(-1) R(M_23) R(M_31)` using a standard
linear solve. The first two oriented winding cycles must intersect once and
the third must be their sum. This agrees with the entanglement-interferometry
construction of [Zhang, Grover and Vishwanath](https://arxiv.org/html/1412.0677v2#S3).
Its first MES in each cut must be Abelian. The code records this assumption;
nonzero anchors, unitary-looking overlaps and valid integer cycles do not
establish it or the actual region-to-cycle correspondence.

**Physical operation.** The implementation computes `V† A V` for supplied
graded permutations/unitary gates or an appropriately identified transported
frame. It measures norm/Gram preservation, subspace leakage and the raw matrix
defects. ED uses a direct SVD span; MPS uses contracted Gram matrices with a
conditioning-dependent cancellation allowance. An invariant span does not
prove that `A` is a Dehn twist or rotation with the declared mapping-class
meaning. Translation alone is not S or T.

An explicitly justified `U*S^-1` word can be decomposed under a positive
vacuum row for S and diagonal U. All possible vacuum anchors are retained,
including ambiguity; relative twist candidates remove a common phase but
do not determine its framing or an absolute central charge. This physical
application is illustrated by
[Zhu, Sheng and Haldane](https://arxiv.org/html/1305.2255), with a specified
rotation and bra/ket convention. The implementation does not generate a valid
operation for an arbitrary Hamiltonian by assigning it the label `S` or `T`.

These routes are shared by ED and native MPS overlap analysis where supported.
The known toric action controls are positive physical benchmarks. The previous
interacting Hu controls qualify contractions, candidates and conditional
interpretation; their translations and raw two-cut overlaps are not successful
S/T extractions on all Hu models. Arbitrary orthonormal matrices or arrays
built from analytic modular data qualify algebra/conventions only.

### Optional Berry transport and Chern response

ED transport composes adjoint polar overlaps of neighboring orthonormal frames
and closes the path with an explicit endpoint identification. Singular links,
endpoint leakage, sampled spectral evidence and missing path/gap convergence
remain visible. A declared endpoint unitary does not automatically prove
Hamiltonian intertwining.

The Chern route uses normalized determinant links and principal plaquette
phases on a periodic two-parameter grid, following
[Fukui, Hatsugai and Suzuki](https://arxiv.org/abs/cond-mat/0503172).
Exact sampled seam checks establish the currently supported identity boundary
identification. The output is a discrete integer, with continuum Chern number,
Hall conductance and central charge unset. A tested coarse grid returns zero
where refinement resolves magnitude nine: discrete integrality is not mesh
convergence. General native MPS path/grid transport is not implemented. These
optional response tools are not a universal intrinsic-TQFT identifier.

### Data that are not numerical extraction capabilities

`tqft_interpretation.py` derives conditional expectations from supplied exact
category/ribbon data. It is not a measurement of the Hamiltonian. In particular,
its quantum dimensions, surface dimensions, S/twists and central-charge class
must not be counted as numerical recovery of those quantities.

There is no advertised universal microscopic F/R extractor, automatic edge-CFT
identifier, absolute chiral-central-charge measurement, generic momentum
polarization, or general MPS adiabatic S/T path. Conditional S and relative
twists also do not by themselves establish complete category identity.

## New dynamic evidence

The worker ran sequentially with four native threads configured before
imports. All approximate arithmetic in the probes was float64/complex128;
exact coordinate and interval arithmetic stayed exact. Existing tests perform
their bounded small ED/DMRG fixture solves. No new large Hamiltonian or
scientific LLM research study was launched, and no retained Hu reference was
recomputed.

`probes/contractions.py` independently enumerates physical occupations and
graded inversions, builds full Kronecker JW words, and obtains region entropies
from reduced-density-matrix eigenvalues. It tests spinless/spinful fermions,
hard-core bosons, cutoff-2 bosons, spin-1/2, spin-1 and spin-3/2. Each has four
sites, dimension 16, 81 or 256 and three complex candidate columns; fermionic
positive controls occupy one total-parity sector. Nonorthogonal MPS input
candidates also exercise the native metric.

| Independent comparison | Maximum absolute difference |
| --- | ---: |
| Region von Neumann entropy | 3.74e-14 nats |
| Purity | 1.12e-15 |
| Cached MES purity versus direct physical combination | 1.34e-15 |
| MES gradient versus centered finite differences | 3.01e-10 |
| Ordered string/product matrix elements | 2.67e-15 |
| Connected per-state products | 2.67e-15 |
| KP/LW combinations | 3.85e-14 nats |
| Region-contrast invariance under complex frame rotation | 5.56e-16 |

The new contraction driver completed in 3.23 s. The existing shared
topological and native MPS suites passed all 41 tests in 7.89 s (8.41 s whole
process), including actual small toric physical actions, basis/gauge changes,
finite-overlap and leakage controls, Berry/Chern examples, negative finite-TEE
cases and public/history MPS measurements. The worker's maximum child RSS was
216,399,872 bytes. These passing tests do not cover A1/A2; the added adversarial
probes above reproduce both defects despite the pass.

Additional bounded checks:

- `probes/gap_scaling.py`: 24 declared interval problems agree with independent
  SciPy/HiGHS linear programs, including six incompatible inputs. The maximum
  endpoint difference for the 18 compatible problems is 6.67e-16. A separate
  low-prefix example confirms that removing index/exterior coverage removes a
  positive lower-gap conclusion.
- `probes/complex_modular.py`: six D(Z3) algebra controls with complex S,
  independent phases, arbitrary common frame rotations and independently
  permuted Abelian anchors agree to 2.09e-15. This checks complex conjugation,
  orientation and label conventions beyond real-S examples. It is not a new
  model-specific production path or a lattice phase-identification experiment.
- `probes/parity.py` and `probes/parity_mes.py`: actual native MPS evaluation
  reproduces A1/A2 on the same explicit states as ED.

Previously retained Hu optimized-state and QuSpin comparisons remain scoped
evidence under the
[Hu qualification report](numerical-hu-mps-topology-2026-09-18.md); they are not
counted as fresh independent reproductions in this audit. Original scientific
archives were not altered or recalculated.

## Result and next work

This audit supports the core finite-state contraction formulas in the tested
domain. It does not support treating every `computed` result as extracted
topological data. The conditional S/T assumptions and finite-region/scaling
limits are substantive scientific requirements, not bookkeeping warnings.

Correct the two PR53 scientific arithmetic defects and A1/A2 first, with
same-state/invariance tests at the numerical boundary and its public consumers.
Close the PR53 memory and history-link defects before publication. Retain both
passing and failing audit evidence. Review the resulting combined source and
affected historical readers; do not rerun every model size or add an instruction
layer in place of correcting the numerical semantics. The formula/contract
audit is complete at this scope; these corrections remain open implementation
work, and this report is not a new release approval.
