---
name: sos-lattice-energy
description: Run and improve exact SOS ground-energy lower bounds for finite spin, hard-core-boson, and fermion lattice models, with ED or DMRG comparisons. Use for model/run.toml workflows, accuracy targets, hierarchy selection, and diagnosing costly SOS searches.
---

# SOS lattice energy

Produce a replayed lower bound for one exact finite Hamiltonian and scope,
with measured cost and a separately graded comparison to ED/DMRG. In autoTQFT,
read [the run interface](references/run-interface.md) for commands; inspect the
current implementation and scientific contract before extending a method.

## Choose structure before expensive search

Estimate the complete dimensions before allocating matrices: full Pauli
algebra `4^n`, fixed-number space `binomial(n,N)`, weight-k Pauli basis
`sum(3^j binomial(n,j), j=0..k)`, charge blocks and PSD cone sizes. Include the
exact coefficient field and coefficient-equation counts. A small lattice can
have a cheap complete sector and an expensive local SDP.

Use the default structural selector as a starting point, then inspect why it
selected that route. Its limits select a complete method; they are neither
runtime guarantees nor permission to clip equations.

- Small rational, spin-invariant Hamiltonians: exact spectral algebra with a
  positive SOS multiplier can avoid numerical SDP conditioning. The current
  implementation still enumerates all `4^n` Pauli words. Symmetry compression
  does not remove that initial exponential cost.
- Hard-core bosons in a small complete number sector: complete particle SOS
  can be both faster and stronger than a lower-degree hierarchy. It is
  equivalent to the full fixed-number space. At fixed filling that space
  grows exponentially; do not advertise it as a scalable local method.
- Fermions: preserve CAR/Jordan--Wigner strings and signed mode permutations.
  Degree-two CAR with exact translation blocks and sparse multiplier encoding
  is the established interacting small-model route. A bosonic replacement
  changes the operator.
- Larger spaces: use a complete affordable local/charge-graded hierarchy,
  then add justified local correlations or constraints. Report the actual
  relaxation gap; a larger lattice has no inherited `1e-4` guarantee.

Check symmetries on exact operator terms and on the requested scope. Spatial
`Jx != Jy` can preserve SU(2) while breaking a 90-degree lattice rotation.
Global SU(2) averaging does not preserve a fixed-Sz sector by itself. Respect
small-torus bond multiplicities, boundary conditions, spin normalization,
constant shifts, site order, and flux orientation.

## Diagnose the loss before increasing a hierarchy

Separate three quantities: numerical solver residuals, the relaxation gap to
a trustworthy numerical reference, and loss in rounding/PSD repair. More
iterations do not remove a mathematical relaxation gap. If repair dominates,
inspect exact coefficients, denominator precision, conditioning and repair
structure before expanding the basis. If the relaxation dominates, try a
stronger structural representation or a targeted complete enrichment.

Before another costly launch, identify what new information it will provide
and choose a natural review point. Reuse already retained, matching ED/DMRG
results; do not repeat a finished benchmark merely to rediscover its failure.
Keep reference energies and eigenvectors out of SOS construction. Open them
for comparison after retaining the independently constructed certificate.

Expand exact algebra economically: cancel zero quadratures and commutators
before expansion; use lossless symmetry, sparse coefficient maps and exact
elimination suited to the field. A sample, top-k basis or clipped equality
set is a different proposition, not an acceleration of the original one.
For known-long work follow the repository's frozen-copy, progress and tmux
rules; exercise the real progress path and failure path before launching.

## Budget one SOS run

Use `[solver.sos_budget]` in the common run configuration or the corresponding
CLI flags; read the [run reference](references/run-interface.md) for the exact
fields. Set a finite wall budget before expensive execution, with a deliberate
per-attempt allowance, memory stop threshold, thread count and attempt count.
Inspect the no-write plan. Dimension caps choose complete methods; execution
budgets stop attempts. Neither forecasts runtime or guarantees target accuracy.

Budgeted auto runs serially, retaining a cheap bound before the selected
structural method when the attempt count allows it. It can make one numerical
refinement from solver residuals or repair loss. Use `schedule` to see the
actual controls, measured cost, stop reason and recommended next action. A
hierarchy diagnostic needs a deliberate next method/size budget; the controller
does not automatically expand the hierarchy. Do not spend another attempt on
the same mathematical relaxation merely because the reference gap is large.

An exhausted or failed run can still contain a valid earlier exact lower
bound. Report both facts. Memory is observed process-group RSS, with sampling
overshoot and no reservation; thread limits are native pool controls. Read
per-attempt logs for expensive phase progress and retain the whole selected
attempt with its hashed payloads. Start a fresh run for further work; partial
numerical or exact-algebra state cannot be resumed. Existing frozen-worktree
and tmux rules still apply to known-long runs.

## Finish with evidence of the right claim

Replay through `verify_energy_lower_bound`, retain and reopen exact problem,
certificate and receipt, and bind the artifact to the model bundle, exact
Hamiltonian ID and energy scope. A solver objective is not a lower bound.
Solver failure, unsupported input and exhausted resources stay unresolved.

Use absolute **total-energy** error when the target says `1e-4`; convert
per-site values explicitly. A numerical ED/DMRG energy with a small residual
remains an estimate unless an upper-bound witness is separately certified.
Report the bound, reference grade, difference, target status, selected method,
complete dimensions and construction/verification/total times. Energy
agreement alone implies no gap, phase or topological conclusion.

Commit coherent tested improvements at useful checkpoints. Request an
independent or external review when a concrete mathematical/implementation
uncertainty warrants it, within existing authorization; this skill does not
require repeated approval or automatically send source to an external model.
