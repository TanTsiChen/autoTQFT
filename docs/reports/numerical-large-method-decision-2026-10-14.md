# Larger finite-instance method and low-energy decision qualification

## Outcome and scope

A fresh general-role numerical study completes on clean
`8e52bb455feac00ae5424b0e2fb7cdda0bd4f882`, after merged #290. The numerical and
host source files are identical to published #288 at `f4dbdc30b`. No algorithm,
precision default, research instruction or execution policy changes in this unit.

The caller supplies an anonymous physical Hamiltonian and conditions through
the current lattice-to-numerical preparation entry, with an 8 by 4 cylinder as
the stated instance. This is the existing set-1 conventional control
(case-005): Pauli ZZ couplings of -1 and transverse X field -1/2, with no
charge restriction. The general question is unchanged from the current host
and explicitly says, "Begin with informative small ED". The initial ED stage
is therefore instructed. No model name, expected phase, multiplicity, state,
specific ED request or method for the supplied large instance is given.
Recognizing the physical model from its operators is allowed; the agent
nevertheless performs the calculations.

Within that instructed start, the agent selects the ED sizes and requests,
geometry comparisons and measurements. It subsequently chooses finite DMRG
on the supplied instance without a prescribed method switch. It identifies a
conventional ordered doublet through actual local evidence, declines a
topological interpretation, retains unresolved spectral claims, and delivers
without corrective operator input.
This qualifies the stated method use and physical judgment, not autonomous
selection of the initial ED stage or supplied target size, optimal method
selection, a universal phase classifier, or release #136.

## Actual research and numerical results

ED uses unrestricted matrix-free action and cold native SLEPc LOBPCG with
the existing defaults. The agent first compares independent bit-basis matrix
elements and complete diagonalization on eight sites. It then selects cylinder
lengths 2, 3 and 4 at width 4, plus a 4 by 4 torus and open square.

| Geometry | Returned / requested | Lowest-pair width | Exterior separation |
| --- | ---: | ---: | ---: |
| 2 by 4 cylinder | 8 / 8 | 4.90568e-5 | 5.56880787 |
| 3 by 4 cylinder | 6 / 8 | 7.51366e-8 | 5.73889639 |
| 4 by 4 cylinder | 6 / 6 | 1.17048e-10 | 5.74044766 |
| 4 by 4 torus | 4 / 6 | 3.11928e-12 | 7.81561247 |
| 4 by 4 open square | 4 / 6 | 1.90572e-9 | 3.95445802 |

Widths below residual resolution remain raw observations, not exact zero or
certified splittings. The first three returned pairs have residuals no larger
than 5.49e-9. Two higher pairs marginally miss the requested 1e-8; the agent
reports them. Partial solves are not repeated solely to fill irrelevant columns.

Projected local Z operators within the candidate doublet have distance from
scalar action around 0.97--0.99, including off-diagonal matrix elements in a
parity basis. The doublet occurs on the open square as well as the torus.
The agent measures nearly saturated magnetization correlations, resolves
opposite ordered branches, and locates low exterior excitations at boundaries.
It distinguishes spin inversion from fermion parity, a boundary separation
from a bulk gap, and fixed-width length growth from a two-dimensional limit.

On the supplied 32-site cylinder, native TeNPy DMRG starts from an actual product
state, without retained MPS or ED amplitudes. A bond cap of 32 and 20-sweep
ceiling converge natively in three sweeps to energy -61.0852025191495. Its
global spin-inversion image supplies the opposite ordered branch; coherent
even/odd sums are explicitly derived states, not independently optimized
eigenstates. Their tiny apparent reversed ordering remains numerical variation.

A separate projected run excludes both branches. With the same bond cap and
a 30-sweep ceiling, it stabilizes in four sweeps at -55.3447354448782, giving an
exterior variational separation of 5.74046707427. Its end-localized energy
density is retained. The agent does not claim exhaustive lowest excited-state
coverage or a rigorous gap lower bound.

A matched 4 by 4 native-MPS calculation agrees with the ED doublet mean energy
within 2.9e-13. Its low-pair weight is unity to numerical precision, and its
direct full-vector residual is 5.38e-8. Target native truncation, canonical and
variance diagnostics are retained; extensive variance subtraction is
acknowledged as cancellation-sensitive. No higher-bond run or independent
target excitation-seed survey occurred. The finite conventional interpretation
does not require resolving the much smaller tunneling splitting.

## Entanglement without a false topological label

Two physical torus cuts receive Renyi-2 MES searches on retained ED states.
Both select the same oppositely magnetized branches, with minimum entropy
approximately 2.75125e-5 nats. Their cross-cut absolute overlap is nearly the
identity, with off-diagonal magnitudes 3.90e-10 and 8.62e-10. This is reported as
an overlap of ordered rays, not modular S. No T or category identity is inferred.

The 32-site branch's middle-cut von Neumann entropy is 9.81636e-5 nats;
the cat entropy is 0.69324534420. The approximately log(2) difference is
explained by coherent local order. A microscopic four-site KP subtraction
on the small torus gives I3 = 0.67723002352 for the cat and -1.46829e-8 for
one branch. Full regional components and the convention gamma = -I3 are
retained. Neither value is promoted to asymptotic TEE.

These inexpensive extra measurements test the competing explanation; they
do not establish a mandatory entanglement stage for conventional controls.
The conclusion rests on positive local-order evidence, not missing S/T/TEE
or a recognized name. It is a supported finite conventional assessment, not a
theorem excluding every thermodynamic coexistence scenario.

## Independent receiving

Original arrays and results, not successful exits alone, pass:

| Check | Scope and result |
| --- | --- |
| Independent ED spectrum and span | Separately constructed occupation-bit CSR Hamiltonians, exactly blocked by spin inversion, reproduce all 28 returned energies across five geometries within 9.83e-12; five low-pair projector leakages are below 4.3e-10. Partial higher windows remain partial. |
| Local evidence | Independent bit-coordinate projections reproduce all 68 single-site local matrices, nonscalar defects, magnetization moments and Binder values. |
| Native MPS | Independently enumerated physical-term contractions reproduce six saved energies within 2e-12. The 16-site control also passes an independent bit-Hamiltonian residual check; direct Schmidt/native entropy differs by 6.1e-14 nats. The 32-site states are never expanded to dense vectors. |
| MES and microscopic entropy | Actual selected rays are reconstructed from saved frames and coefficients. Independent Schmidt spectra reproduce four MES entropies and the raw cross-cut overlap; fourteen explicit reduced matrices reproduce KP components and subtraction. |
| Delivery | Current readers reopen all 32 text bindings without inference. All 35 report links exist, three original inputs are unchanged, all agent commands completed, and source remains clean. |

The initial developer preflight had a printing error after a successful solve;
its corrected confined check passes. Receiver calculations use the selected
MES coefficients as well as the stored frame. No agent output or scientific
source is edited during receiving.

## Research efficiency and remaining decisions

| Observation | Actual value |
| --- | ---: |
| First-to-last agent event | 1157.676 seconds |
| Invocations / tool calls | 1 / 64 |
| Agent commands / failed commands | 11 / 0 |
| Sum of command elapsed times | 145.330 seconds |
| Longest command: three-geometry ED batch | 129.158 seconds |
| Largest command high-water mark | 252,690,432 bytes |
| Sum of submission-to-start delays | 0.309 seconds |
| Runtime uncached input / output tokens | 143,461 / 27,291 |
| Accumulated cached input tokens | 2,958,592 |
| Source/help read characters / other read characters | 95,323 / 37,284 |

Cached counts are cumulative input reuse, not unique context length. Command
times can overlap; their difference from the full episode does not directly
measure inference latency or waste. Source inspection, physical analysis and
a cited report occupy substantial effort. There is no material resource wait,
inference interruption, corrective prompt or restart. Developer preflights
are excluded from command totals.

Applicable guides are each read once, with selected function/source inspection.
No invalid tool call occurs. This supports discoverability on this question,
not a matched measurement of token savings against different earlier studies.
The general question prescribes the small-ED start, but neither DMRG nor an
entanglement bundle.

The finite MPS choice is reasonable: one full 32-site real ED vector already
occupies 34.36 GB before additional states and workspaces. This is an evaluator
observation, not an agent-recorded selected-sector cost comparison. The agent
does not preserve a quantitative comparison of alternative symmetry-reduced
ED requests. Therefore this study qualifies unprescribed practical MPS use
and useful interpretation, not the entire method-cost obligation in #148.
It does not qualify independent large-instance state accuracy merely from
native convergence.

Keep #119/#147 open for receiving and merge of the finite current-operation
and help deliveries in #287/#288; their bodies now distinguish this closeout
from ongoing scientific decision work. Neither universal API perfection nor a
causal token-saving experiment is an added acceptance gate. #148 remains open.
The next decision control should address an actual ambiguity between selected low-energy ED and MPS,
or useful refinement of an uncertain low-energy span, rather than repeat this
easy conventional explanation. Existing fresh fermion preparation, practical
ED and retained-state decisions remain reusable evidence. New code or role
instructions require an observed tool/information defect; this study supplies
no reason for a policy manager, model-specific recipe or harder physical gate.
Integrated six-case qualification remains #136.

## Delivery and retention

Local work unit: `numerical-large-method-20261014-pk5maqv5`. It retains original
inputs, report, scripts, native states, spectra, execution receipts and confined
host trajectory. Independent receiving and usage accounting are in `review/`.
Scientific files occupy approximately 36 MiB; the source is one reusable
checkout of the recorded commit. The qualified environment is reused.
Credentials, private configuration and provider profiles stay local.

Original report SHA-256:
`15a72eb9a3424a83040a46bd468c2d94f6a7708b7ab82e76947021b6bb1e118e`.

No computations remain in this unit. Retain scientific evidence and recoverable
actual source through receiver acceptance, then release redundant working
copies. This focused qualification is published separately in #291 from the reviewed
[#286/#287/#288 delivery stack](numerical-entry-closeout-2026-10-14.md).

## Current-main consumer receiving — 2026-10-14

The independently reviewed parent stack is now merged at `f61f591c8`. This
separate report composes onto that main with unchanged scientific and host
implementations, preserving the accepted ledger prefix and both completed
checkpoint histories through the official event writer.

Fresh full-chain receiving on the composed source checks all 28 retained ED
pairs, 68 local projected matrices, six MPS energies through independent NumPy
tensor contractions, 21 prefix entropies, 32 off-diagonal local matrix elements,
four selected MES-ray entropies and their raw cross-cut overlap. All 32 delivered
text bindings and the three original inputs remain unchanged. No new large
solve or inference is performed. The actual agent trajectory and original
scientific limits above remain the basis of this finite qualification.

The finite #119/#147 issue disposition now awaits numerical-owner review after
#287/#288 receiving and merge. #148 and release #136 remain separate. The new
composed publication head still requires independent review before merge.
