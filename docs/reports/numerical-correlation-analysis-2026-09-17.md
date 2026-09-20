# Retained finite correlation analysis

## Capability and scientific boundary

This increment answers a concrete tool need from the
[retained entropy evaluation](numerical-entropy-series-2026-09-17.md): the
numerical agent needs correlations, competing-order diagnostics and physical
scale information before interpreting a finite entropy subtraction. It does
not require completing the Hu model's research program.

The existing `measure(kind="products")` accepts a compact
`correlation_operators` selection. It expands to every literal first moment and
upper-triangular pair, including onsite squares. The saved request remains the
ordinary explicit product request; ED/MPS contractions and resource admission
are unchanged. No translation symmetry or omitted zero is inferred.

The new `analyze_correlations` operation consumes those saved scalar moments
without loading states, compiling a Hamiltonian or solving again. For explicitly
selected even Hermitian onsite operators, it computes raw and connected
correlation matrices and finite Fourier structure factors. Physical coordinates
include intracell offsets and the declared lattice vectors. Normalization is
the number of selected factors. One pure state and the normalized measured
projector are different explicit selections. An MPS candidate projector needs
the complete resolved span; an arbitrary nonorthogonal candidate average is
not substituted for it.

Optional periodic second moments use a declared peak, channel, reciprocal
direction and physical assumptions. Their formula and conventions are in the
[numerical design](../design/first-round-numerical-protocol.md). They remain
conditional finite estimators. Constrained zero modes, unresolved positivity,
incomplete repeated support, off-grid peaks and open or too-short directions
do not acquire a length. Open boundaries still support finite Fourier sums.
No clipping, epsilon denominator or unreported symmetry averaging manufactures
a result. The finite-sum roundoff allowance is not a state-error bound.

Original state selection, run, Hamiltonian, sector, geometry, spectral evidence
and variational quality remain bound to the analysis. Text-only historical
receiving works without native tensors. The shared comparison reader refuses
to reinterpret a correlation analysis as spectral evidence for a surface
dimension. The implementation extends the existing observable and numerical
program owners; it adds no solver, controller, physical contract or phase
classifier. General non-Hermitian/odd channels and nonlocal strings retain the
existing literal-product interface rather than acquiring an unsupported
second-moment interpretation.

## Deterministic and native qualification

All 242 affected tests pass without skips on frozen source `9332677c` over
`ad1f3657`: 217 native MPS, MPS-observable, finite-size, numerical-program and
study-handoff tests, plus 25 observable tests. The two drivers take 67.271 and
2.213 seconds; reported child peaks are 337,133,568 and 274,464,768 bytes.
Libraries receive four threads before import. Small contractions need not
occupy the whole thread ceiling.

New semantic controls include:

- Literal full-operator Fourier actions on complex states in spinless and
  spinful fermion, hard-core and finite-cutoff boson, spin-1/2, spin-1,
  spin-3/2 and general spin-2 local spaces. Pure columns and measured
  projectors are checked separately, including an imaginary Hermitian channel.
- An independently enumerated classical Ising-ring covariance and its analytic
  second moment. This is an estimator control, not a quantum ground-state
  benchmark. Its finite second moment is explicitly distinct from the
  exponential decay length.
- The two Neel product states: a selected pure state's connected structure
  factor differs from that of their normalized projector. Fixed total charge,
  missing onsite squares, inconsistent moments, masked regions, open axes,
  off-grid peaks and unsupported odd/non-Hermitian channels retain their
  proper limitations.
- An actual finite DMRG state checked against its independently expanded ket,
  native candidate-span selection, original ED spectral references,
  allocation refusal and two generations of scalar-only historical receiving.
  Shared consumers cannot turn these analyses into a GSD result.

Early development failures remain in the work root. They exposed a rank-two
decoder incorrectly applied to retained scalar/vector moments, and test
fixtures that assumed unneutralized operator names or grouped spinless
fermions with spin. The decoder was corrected locally without weakening the
state-matrix reader; fixtures now resolve the physical operators explicitly.
These were implementation/test errors, not failed physical hypotheses.

## Original Hu MPS receiving

The original honeycomb hard-core-boson 4x2, N=4 coarse and warm-refined MPS
each supply all 152 single/pair words on 16 factors. A private small-system
reference expands the same saved MPS once, computes probabilities in literal
occupation coordinates, and forms moments and Fourier sums independently of
the production correlation kernel. All selected means, joint moments and four
raw/connected structure factors agree within 6.67e-16. This qualifies the
same-state contraction/analysis path, not the ground-state selection.

Both states retain a vanishing connected zero-momentum density mode at fixed
N. Its second-moment ratio remains unresolved; the width-two direction also
does not meet the finite estimator's domain. No artificial positive correlation
length is returned. The two states' small nonzero-momentum differences remain
visible rather than being hidden by a shared energy or convergence label.

Receiving performs zero new solves and checks that all 83 original files,
totaling 10,312,746 bytes, remain unchanged. It takes 7.009 seconds with a
reported 315,539,456-byte child peak. Those costs include the independent
small-system reference and are not a universal memory upper bound.

## Actual role and closure

An actual `gpt-6-astra`/`max` numerical role receives the original Hu fermion
Hamiltonian, retained states and prior analyses, with no new expected
correlation values, mandatory tool calls or physical-cut recipe. It has an
8 GB observation allocation and no new Hamiltonian solves. Historical exposure
remains explicit; this is not a cold blind or matched causal-learning test.
The first attempt ends at a provider WebSocket interruption after thirty
calls. Continuation restores its original numerical context on unchanged
source, model and effort, then completes normally. The failed attempt remains
retained; no numerical failure or provider-allocation exhaustion is inferred
from that transport error.

The role autonomously chooses four complete density-product measurements on
the retained 3x2, 3x3, 4x3 and 6x2 instances, followed by sixteen scalar-only
analyses. It uses the original complete momentum union for 4x3 and retains
empirical coverage on 6x2. It neither submits a job nor solves again. The
actual trace and final analysis satisfy the scoped judgment criteria:

- The role tests the earlier period-three suggestion using complete momentum
  surveys. A longitudinal feature survives changing the selected thin-torus
  prefix from q=3 to q=2, but competes with a broad transverse ridge. Neither
  feature becomes an automatic density-order explanation.
- It separates full-site physical Fourier phases from the repeated-sublattice
  channel. It explains the difference between a pure column and P/2 through
  covariance of their opposing one-point profiles, while retaining ambiguity
  of individual basis vectors in the low doublet.
- It identifies the fixed-N zero mode and distinguishes it from sublattice
  imbalance fluctuations. Zero total-density fluctuation is not interpreted
  as incompressibility, absent competing order or a usable length denominator.
- Conditional longitudinal second moments near 1.01725 and 0.09179 position
  units arise from different peaks of the same thin-torus data. The role
  retains this sensitivity and unresolved transverse lengths. Wider-torus
  values near 0.52--0.78 are reported as finite channel-dependent descriptors,
  not a universal bound on all correlations or a TEE scale hierarchy.
- It distinguishes fixed-width growth, changed shape, state selection and
  all-direction scaling; preserves spectral and conversion uncertainty; and
  stops with useful finite observations and a prioritized next question.
  It does not assign bulk GSD, gap, thermodynamic TEE or a TQFT phase.

Independent occupation-coordinate contractions check 1,854 projected-product
records, 48 first/joint/connected arrays and 175 Fourier points, including the
second-moment neighbors. Maximum errors are 5.56e-16, 6.94e-16 and 2.34e-15,
respectively. These reuse qualified state/geometry reconstruction but do not
call the production product or correlation kernels. They are same-state
measurement references, not independent eigensolvers or thermodynamic data.
Ordinary receiving reopens every result and final analysis. All 110 original
context files, totaling 1,873,336,422 bytes, remain unchanged. Receiving takes
3.986 seconds with a reported 2,125,774,848-byte child peak.

Complete feedback cost remains substantial: the interrupted and completed
drivers take 148.775 and 998.976 seconds, about 19.13 minutes in total. Their
119 calls consume 10.396 seconds of tool time and include 92 evidence reads.
The completed role's reported child peak is 1,466,679,296 bytes. This is useful
scoped autonomous judgment with preserved interruption recovery, not evidence
of lower latency or causal learning. The actual trace is an input to the next
matched cost/experience evaluation rather than a reason to add instructions
or optimize an already cheap numerical kernel.

The ordinary G0/G1 gate passes on `9332677c` in 324.633 seconds with a reported
2,656,518,144-byte child peak. The DSH TypeScript build also passes. All nine
changed executable/test/runtime-interface files match this frozen source;
subsequent changes reconcile documentation and task state only. Source,
changed-link, ledger and privacy reviews pass. This closes the local finite
correlation capability increment. Full-chain acceptance and publication are
separate; its observed worktree remains at `9da60b48` at this review boundary.

The next development priority is complete decision cost and consequential
experience use under matched information/budget controls, with demonstrated
correctness defects taking precedence. The runtime role's proposed bond/current
and wider-geometry studies are research choices, not developer obligations to
complete this model's phase diagram. Further correlation-channel tools need an
actual unsupported consumer; existing literal products already admit general
operator words. Controlled compression, general adiabatic MPS transport and
disk-assisted sweeping remain demand-driven.

Detailed scripts, frozen source, original failures and outputs are retained at
`WORK/numerical-correlation-analysis-ze50v1ag`.
