# Larger-instance numerical research: full-chain receiving

## Decision and scope

The finite scientific evidence originally delivered in PR #291 at
`54f1a992b594d61ba8a7b05771dcce35cc8a19bc` is received. Its
[corrected qualification report](https://github.com/TanTsiChen/autoTQFT/blob/79ec4f5b323fce444c601712159e08b7b231b1ed/docs/reports/numerical-large-method-decision-2026-10-14.md)
and this receiving statement distinguish the instructed initial ED stage from
subsequent agent choices. Independent review identified the earlier overstatement
of method autonomy; the original inputs, calculations and scientific results
are unchanged. Publication review and merge remain separate.

This is an actual general-role numerical study on source
`8e52bb455feac00ae5424b0e2fb7cdda0bd4f882`: anonymous physical input, real ED and
DMRG, saved states, measurements and a delivered research assessment. It is
not a mocked solver or a retained-data-only substitute for that run. Receiving
reads its original trajectory and independently calculates from its original
states; it does not repeat the large solves. PR #291 changes reports and
coordination records, with no new scientific algorithm, interface or runtime
policy. Current receiving source differs from the executed numerical source
only in numerical help and a vector-entropy docstring, not executable behavior.

The caller supplied the 8 by 4 cylinder, and the recorded question explicitly
instructs, "Begin with informative small ED". The agent selects the ED sizes
and requests, geometry comparisons, measurements and subsequent DMRG without a
prescribed method switch. The result qualifies those choices and the finite
physical interpretation, not autonomous selection of the initial ED stage or
supplied size, optimal method-cost reasoning or a universal phase classifier.
It adds no new full-chain comparison or lattice-feedback episode; those
unchanged consumers retain their separate qualifications. Release #136
remains open.

The distinct larger-square inquiry selected below has subsequently completed;
its [final receiving](lattice-family-size-receiving-2026-10-14.md) keeps that
candidate's measured accuracy limits separate from this conventional control.

## Original study and independent checks

The Hamiltonian is an unrestricted spin-half Pauli model,
`H = -sum_<ij> Z_i Z_j - (1/2) sum_i X_i`, on the supplied cylinder and
selected smaller geometries. Spin inversion is not fermion parity, and no
magnetization sector is imposed. The actual question contains no expected
phase or target degeneracy and does not prescribe DMRG.

The single scientific-role invocation makes 64 tool calls and submits eleven
completed commands. Original receipts and all 35 report links reopen. The
reported 32 text bindings and three unchanged input files pass receiving.
The original numerical report SHA256 is
`15a72eb9a3424a83040a46bd468c2d94f6a7708b7ab82e76947021b6bb1e118e`.

New full-chain calculations independently check:

- All 28 saved ED eigenpairs across five geometries, with an occupation-bit
  Hamiltonian action and orthogonality checks. The complete eight-site spectrum
  is also recalculated. Returned higher-state residuals that marginally exceed
  the solver request remain visible; receiving does not relabel partial solves.
- All 68 projected local Z matrices in the selected two-state frames. These
  include off-diagonal matrix elements; vanishing cat-state mean Z does not
  imply locally indistinguishable states.
- Six native MPS energies through explicit NumPy transfer contractions of
  their tensors and independently enumerated physical terms. This path uses
  neither the compiled MPO nor native expectation, overlap or entropy calls.
  The maximum energy difference is below 2.7e-13. No 32-site dense vector is
  formed.
- Twenty-one prefix entropies of the branch and even/odd cat states through
  independently contracted left/right Gram matrices, with maximum difference
  below 6.7e-15 nats. Thirty-two off-diagonal local Z matrix elements between
  the cat states also agree.
- Four selected torus MES ray entropies through explicit reduced matrices,
  and their raw cross-cut overlap. The selected coordinates, rather than the
  arbitrary saved frame alone, define the compared physical rays.

These checks reproduce the finite conventional-order explanation. They do not
identify the raw overlap as modular S, the microscopic subtraction as an
asymptotic TEE, or the variational excited-state separation as a rigorous gap.
The owner already records the absent bond extrapolation, independent excitation
seed survey and two-dimensional thermodynamic limit. No new blocking condition
or mandatory measurement bundle is added.

## Relevance to the current lattice-family inquiry

The [completed capped-boson feedback](lattice-family-numerical-receiving-2026-10-14.md)
selects a different Hamiltonian and scientific question: larger-square endpoint
low-energy structure, distinguished from shear-interior behavior. The Ising
control demonstrates usable fresh MPS preparation, projected native DMRG,
local-subspace evidence and useful scientific stopping. It cannot predict the
cost, convergence or phase of the capped-boson family. Its spectrum, states,
physical conclusion and target-aware context are not supplied as answers to
the new numerical role.

The justified next work unit consumes the lattice proposer's original
larger-square question, unchanged Hamiltonian and physical conditions, and its
own previous numerical observations. Numerical research chooses feasible sizes,
methods, state counts and accuracy. A substantive outcome may be finite evidence,
a measured practical method obstacle, or an operational nonresult; none is an
automatic candidate acceptance or rejection. Complete one numerical/comparison/
feedback episode, then reconsider the value of further work against another
candidate or a demonstrated shared capability gap. Do not default to more
small-size geometric-transport digits or an unbounded parameter search.

## Retention

Original scientific files remain in `numerical-large-method-20261014-pk5maqv5`.
Full-chain scripts, compact receipts and logs are under
`WORK/fullchain-large-method-receiving-20261014-*/`, including
`receive-physical.local.py`, `physical-receiving.local.json` and
`trajectory-receiving.local.json`. No state arrays, credentials or runtime
configuration are copied into this report or the repository.
