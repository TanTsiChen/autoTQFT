# Magnetic-shear numerical research receiving

Status: the numerical research, independent target-aware comparison and
lattice-proposer feedback episode completes as `feedback_ready`. Original
deliveries and the next physical-input preparation pass independent receiving.
This report ends before the next larger-size study. Its subsequent execution
and final receiving are recorded in the [larger-square report](lattice-family-size-receiving-2026-10-14.md).
No phase identification or general release qualification is claimed here.

## Original question and boundaries

This unit consumes the original `study` decision from the
[checked executable-family research](lattice-family-followthrough-2026-10-14.md).
Its SHA256 is
`518a6a1b48e0d4f5eb04d474a71e510b57938d777c3912c98073b692bbd4222e`.
The question is whether a complete isolated low-energy space persists along
the specified shear, and, conditionally, what closed geometric transport it
supports. The numerical role chooses sizes, parameter points, state counts,
methods and accuracy. Its inputs contain the Hamiltonian, separate physical
condition and physical question, without target category, expected rank,
transport eigenvalues or earlier spectra.

Execution uses frozen source `5889c75ddec043ecd0b0e7a26fed98bc78df15e9`
with the existing host and numerical interfaces. Scientific roles use
`gpt-6-astra` with `max` reasoning. The completed original numerical work,
research-generated method source, local execution receipts and independent
receiving controls remain under `WORK/lattice-family-study-20261014-*/`.
Local credentials and runtime settings are not publication artifacts.

The model has ordinary boson occupations 0, 1 and 2 per site, a physical
occupation cap, and fixed total occupation N=L squared / 2 on even square
tori. Cell shape is `(L/2,L)` with two sites per cell. The embedding is
`(x+s*y,y)` and the marked periods are `(L,0)` and `(s*L,L)`. All 420 directed
rows, exact rational amplitudes and lifted occurrences remain in the model.
Changing a rational shear point updates the coupling parameter, literal
geometry and its consistency condition together. This is the original
diagnostic family, not a new microscopic construction or phase claim.

## Numerical work and research-generated methods

For L=2, the agent computes the complete ten-dimensional N=2 spectrum at
513 shear points. For L=4, the full N=8 dimension is 258570. Four anchor
points cover all eight ordinary-translation blocks with six returned states
per block. Five further anchors cover the two relevant blocks with six
states each. Continuous spectral envelopes supply the explicitly conditional
exclusion of the other blocks. After that isolation assessment, 25 additional
single-block points, with four states each, refine geometric transport.
The L=4 record contains 34 points, 67 block solves and 352 saved states,
excluding its separate same-Hamiltonian endpoint multiplicity control.

The agent develops a matrix-free Hamiltonian action and checks it against the
public physical action. It detects and rejects an early unintended float16
square-root operation before using L=4 production spectra. The retained
corrected implementation uses complex128. Standard SciPy ARPACK supplies
the iterative eigenpairs; same-Hamiltonian QR/Rayleigh-Ritz repairs returned
span nonorthogonality without introducing a project eigensolver. The maximum
reported returned-pair residual is approximately 1.45e-10 and the maximum
postprocessed Gram defect is 3.03e-14. No production return is partial.

The agent also constructs conditional spectral lower envelopes from anchor
eigenpairs and variational upper bounds in their joint span. Reduced-matrix
sampling plus derivative bounds covers intervals between samples. Negative
coarse bounds trigger refinement, not a claim of physical gap closure.
These methods and their checks are experimental research products. This unit
does not adopt them as universal trusted tools or add a compulsory research
route to the framework.

## Scientific outcome of numerical research

The observed endpoint cluster selects rank three. At L=4, the conditional
whole-path lower bound on its exterior fixed-charge separation is
7.9100e-5 in the declared energy unit; a sampled value supplies an upper bound
of 2.3706944e-4 on that minimum. This relies on the lowest-index coverage of the
iterative solves and small floating-point errors. It is not an exact
eigenvalue-count or interval-arithmetic certificate.

The rank-three spectral space is not a narrow, locally indistinguishable
ground-state multiplet throughout the path. At shear 3/8, its width is about
69 times its exterior separation. At L=4 and shear 1/2 the ground state is
nondegenerate. Compressed local operators have nonzero scalar defects even
where local densities agree. L=2 has a separate elementary explanation: the
occupation cap is inactive at N=2, and the symmetric square of a two-dimensional
one-particle ground space has dimension three. This small-size degeneracy
therefore supplies no topological-order identification.

The agent computes projector parallel transport, excluding dynamical phases,
and closes the path with the original `C=P Dg` endpoint map. At L=2 the
eigenangles are stable from 16 through 512 links. At L=4, uniform 16- and
32-link paths are followed by adaptively refined 52- and 64-link paths;
the latter uses selected steps of 1/128 and is not a uniform 64-link grid.
The last raw eigenangle change is about 0.013 radians. Separately labelled
Richardson diagnostics change by at most 0.000271 radians in the last
refinement. The report gives only the modest approximate geometric angles
`(-2.31,-0.035,2.91)`, preserving raw values and convergence differences.
Neither unitarity nor extrapolation is presented as a certified error bar.

No modular T, vacuum assignment, anyon identity or thermodynamic topological
phase is inferred from that geometric matrix. Only L=2 and L=4 were computed;
larger-size scaling and charge-addition/removal gaps remain open. The cost of
larger ED coordinates is an operational limitation, not a scientific rejection.

## Independent target comparison

The comparison role reads the actual complete category and its separately
bound conditional interpretation. In the supplied label order the twists are
`(1,exp(3*pi*i/8),-1)`. It does not substitute the more familiar sigma twist
`exp(pi*i/8)` on the basis of the fusion rules alone. The conditional torus
dimension is three; that agreement with the numerical projector rank is
explicitly weak and nondiscriminating.

The role compares the circular eigenangle spacings, which remove an arbitrary
common phase and label order. The recorded finite geometric spectra disagree
with the supplied topological T spectrum, including after conjugation. This
excludes a direct identification of these recorded matrices under those
adjustments. It does not exclude realization of the category: the selected
path has not been qualified as a pure modular protocol, and its finite-size
subspace is split and locally distinguishable. Other intrinsic or conventional
phases also remain unresolved. The role neither invents a correction to fit
the target nor converts absent S/TEE measurements into negative evidence.

This comparison performs no Hamiltonian construction, eigenproblem, state
loading or new lattice measurement. Its arithmetic uses original reported
angles and the supplied exact twist encoding. Thirty-five source bindings
and four circular-spacing comparisons pass independent receiving. The final
report and its four selected files also cold-read correctly. Its report SHA256
is `e1f074ec90390bb11a2f5d44af815fd8ba23441c7eea96608ecc20eb9b0eb43b`.

## Consequential lattice-proposer feedback

The lattice proposer selects `study` on the unchanged candidate. Its decision
has SHA256
`c032c0dd099e0acdebc56ce3a56c925ea15453f6ed795af3a80bf9ba97fd21ef`;
all sixteen selected sources reopen through the current public reader. The
candidate reference remains
`f27ba81ad534025ad7dbe7381e1285ea61a2a6aa59f60d6bedb993c397117e06`.
There is no revised Hamiltonian, phase verdict, candidate abandonment or DB
admission. The feedback invocation records no failed Worker request.

The next question prioritizes the size dependence of the undeformed endpoint
and distinguishes it from the shear interior. It asks whether internal
low-energy splitting and local distinguishability decrease relative to
exterior separation as both torus directions grow. Full compressed local
operators, including off-diagonal entries and their normalization, matter;
equal local densities alone are insufficient. It asks the numerical role to
determine the cluster rank, feasible sizes, shear points, methods and precision
from evidence. It does not prescribe a rank, a topological interpretation,
DMRG, a bond dimension or more small-size holonomy refinement.

This is a consequential response to the delivered evidence: the L=2
degeneracy has an elementary explanation, while the L=4 endpoint and interior
have materially different splitting and local-operator behavior. The next
physical question therefore concerns larger-size low-energy structure rather
than fitting the geometric matrix to target twists. The selected charge
sector still cannot establish charge-changing or unrestricted gaps, and an
interior-path failure does not by itself refute endpoint physics.

An independent preparation probe consumes the actual decision through the
existing host. Model and physical-condition input bytes are unchanged. The
next question retains the exact family and no target answers. The actual
numerical grant selection comprises its three physical input files, the
previous three numerical input files and the original numerical workspace.
It excludes category, comparison and lattice-feedback resources. Historical
numerical observations remain usable without copying their arrays. This probe
starts no scientific role or compute job; the prepared successor is a local
receiving artifact, not a completed second study.

## Independent receiving

Receiving uses the original physical data and saved states, with no repeated
large eigensolve:

- Complete L=2 physical matrices, all 513 spectra and saved low-energy frames
  agree with independently reconstructed public actions. Maximum spectral
  error is 3.56e-15; the endpoint closure holds to the tested precision.
- At three full-block L=4 anchors, 144 saved states agree with the original
  public Hamiltonian and its coordinates. Two newly refined points add eight
  native-action checks, with maximum residual 1.17e-11.
- An independent Kato-projector ODE integration at L=2 agrees with the agent's
  overlap-product transport to 3.74e-14. This is a different numerical method,
  not another invocation of the same transport implementation.
- Independent physical-coordinate endpoint maps and inverse-square-root
  frame/link calculations reproduce the L=4 16-, 32- and final adaptive
  64-link matrices to 3.68e-13. These checks do not certify the continuum
  limit or turn the geometric matrix into modular data.
- The numerical report and all 44 selected file bindings cold-read correctly.
  Its three original physical input files remain byte-identical.

The delivered numerical report has SHA256
`5d8a279fd174d62d6b3060271555777e6434ce2336d23b20089e23c61766346d`.
Receiving scripts and receipts include `receive-small-study.local.py`,
`receive-l4-point.local.py`, `receive-refined-states.local.py`,
`receive-l2-transport.local.py`, `receive-l4-transport.local.py` and
`numerical-delivery-receiving.local.json` in the original work unit. Comparison
and final feedback receiving are retained in
`comparison-arithmetic-receiving.local.json`,
`comparison-delivery-receiving.local.json` and
`feedback-delivery-receiving.local.json`; the last is produced by
`receive-feedback.local.py`.

## Invocation recovery and retention

The fourth numerical invocation ends with an inference-service error before
delivery. Its completed and admitted numerical commands remain in their
original execution pool. Explicit reentry resumes the same research episode,
reads the saved handoff and original jobs, and continues without a duplicate
solve. The error does not establish a network or quota cause, and this unit
does not qualify unattended recovery from every provider failure.

There are six numerical invocations, followed by one independent comparison
and one lattice-feedback invocation. Successful attention pauses and the
failed inference invocation are not additional scientific models. The resumed
episode exits successfully after final feedback; no numerical command remains
running in this work unit.

State arrays, instantiated definitions, source and original measurements stay
in the numerical workspace; receiving does not copy them into another
experiment. That workspace is approximately 299 MiB at numerical delivery.
Small derived receiving records live beside it. Scientific receiving and
publication remain separate, and this case does not close integrated release
qualification #136.

## Work-unit closeout and next receiving

The planned unit was one numerical episode, its independent comparison and
actual lattice-proposer response. That unit is complete. No source or role
instruction was changed to obtain the result, and no agent-generated method
was silently promoted to a trusted shared tool. The previous independently
published receiving heads are not changed by this report.

At this boundary the theory owner remains at `d0963cca45d6102ed81d55cce816f1960a1ae216`.
The numerical owner has advanced to `54f1a992b594d61ba8a7b05771dcce35cc8a19bc`,
including a separately reported fresh 32-site conventional-control ED/MPS
study and interface closeout. Its report is inspected for coordination only;
this unit does not claim independent acceptance of that new delivery.

Before launching the selected larger-square inquiry, receive the relevant
numerical delivery and assess practical method access for this unchanged
Hamiltonian. The numerical role retains the method decision. Compare the
scientific value of that inquiry with a different candidate or a demonstrated
shared capability gap; a further `study` choice does not authorize an
unbounded sequence of near-identical refinements. Preserve the completed
finite findings and experimental methods even if the next inquiry is deferred.
