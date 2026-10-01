# Hermitian ED, low-energy coverage and symmetry sectors

For ED, `method` is `auto`, `dense`, `sparse` or `matrix_free`. A `low_energy` object selects the
initial/max counts, solver and memory options for this experiment; otherwise
the policy defaults apply. Iterative execution requires explicit low-energy
allocations. After any complete small pilot, `auto` chooses CSR when its
assembly and native workspace upper estimates fit; otherwise it retains tensor
action. Explicit `sparse` and `matrix_free` select the full-space representation.
Both use the same adaptive algorithm and physical ordering. Inspect the actual
representation and full costs in the result. The complete dense reference checks exact Hermiticity, residuals
and the full eigenbasis. The low-energy consumer retains returned pairs,
independent starts, expanded-block and spectral-count evidence. All physical
floating work uses float64/complex128 and the Hermitian solver appropriate to
H. A partial frame never becomes complete by relabelling it.

When count evidence is absent, inspect the effective `count_max_sectors` and
the retained count attempts before choosing another solve. Zero disables the
check; an enabled but inapplicable or unresolved check is a different outcome.
A new experiment can change these check settings within the authorized study. Applicable
interval counts constrain spectral coverage; they do not choose physical GSD.

For a convergence study, `create_experiment.quality_tolerance` can request a stricter
positive threshold than the study requirement. It applies to that experiment's
dense or iterative quality checks and survives ordinary C submission and
reconnection. The original study requirement remains unchanged; a looser
experiment threshold is refused. This changes convergence checks, never the
float64/complex128 arithmetic. Keep original forward-error/reference criteria
when comparing stricter reruns, and retain unresolved subspace precision.

An explicit `create_experiment.sector` selects exactly conserved diagonal charges in the
same physical factor order. Supply `charges: [{kind, local_values}, ...]` and
`label: [integer, ...]`; `kind` is an integer `sum` or a `product` of local
parities ±1. Each `local_values` lists one value for every local basis state
of every expanded factor. The compiler verifies conservation before restricting
H. State coordinates remain original physical product indices, including JW
signs. Dense ED may complete a small sector while partial ED uses the same
adaptive solver on larger sectors. Memory and dimension planning use the actual
selected block. All other sectors remain unsolved: a fixed-filling ground state
and its gap do not establish the unrestricted ground state or charge gap.
Optional `translation: {axes, momenta}` selects ordinary characters on periodic
axes, jointly with the diagonal charges; empty `charges`/`label` are permitted
for translation alone. Exact Hamiltonian and charge invariance is checked.
The archive separately records the solver dimension and restored physical
charge-support coordinates. Open axes and unproved magnetic translations are
not ordinary momentum generators.
Local/product/entropy/TEE/MES measurements consume these compressed coordinates
directly. Physical factor permutations also consume compressed coordinates,
retaining transformed indices and aligning frames before overlaps. General
local-unitary gate expansion on compressed coordinates remains unavailable;
do not project such a gate into the original sector and discard leakage.

`compare_sectors(experiment_ids, qs, memory_bytes, reason)` combines retained spectra of
one identical Hamiltonian using one common charge definition. It counts every
nonempty sector exactly and retains omitted, failed and incomplete sectors.
Complete checked spectra establish full finite index coverage. Qualified partial
prefixes can establish a smaller union prefix when every required nonempty
sector's retained exterior bounds exclude uncomputed lower levels. Inspect
`lowest_indices_checked_through_count`, `empirically_supported_through_count`
and omitted or unresolved sectors separately; sorted supplied levels alone do
not establish either claim. Requested
prefix gap and state-precision estimates remain separate, including degeneracy
across sectors. The operation loads no states, runs no solver and chooses no
ground-manifold dimension. Optional `charge_label` compares all momenta within
explicit fixed charges. Its result can be selected with `measure.sector_analysis`
for local/products, entropy, TEE, MES and physical-action measurements. The
measurement restores the selected columns from their original archives, without
superposing or averaging them. Explicit coefficient selection and MES are
separate basis operations; spectral comparisons alone do not require either.
No combined eigensolve or stronger coverage assertion is implied. Ordered
parameter paths/grids currently require individual retained frames.

Compatible complete dense spectra can inform the initial low-energy count,
including through bound history. Keep every pilot prefix and competing
cluster. This is an allocation heuristic, not proof of later multiplicity or
commensurability. The solver can expand within its frozen maximum. Inspect
failed starts and expansions even when earlier returned pairs passed checks.
An unresolved window, failed experiment or resource deferral does not prevent
a separately justified next experiment. The agent chooses that follow-up;
`guide` lists operations and attempts without choosing a research strategy.
`describe.experiment_budget` and `guide.experiment_budget` distinguish committed
solve slots from recorded preflight nonresults. A ready run or submitted job
commits one slot, including while it waits for resources; runtime failures
still count. An unavailable preflight consumes no solve slot. Reconnection,
resubmission and collection of the same job never consume another slot.

Read each run's summary, quality, costs and all relevant `prefixes.json` pages.
Distinguish pair convergence, subspace accuracy, lowest-index/multiplicity
coverage, finite splitting/exterior gap, asymptotic assumptions and phase.
A stable Ritz frame can still have unresolved coverage. Never borrow coverage
from a smaller full pilot. Keep all competing candidate dimensions visible.

Report requested k, returned m and selected q separately. Use the
[spectral terminology](../../../../docs/design/first-round-numerical-protocol.md#spectral-failure-terminology):
window truncation, manifold-selection error, lowest-k spectrum error, partial
return/nonconvergence, state/subspace precision failure or unverified lowest-k
correctness. A correct request with k smaller than a ground manifold differs
from replacing a required ground state by an excited state at the same k.
Do not diagnose either from a generic unresolved coverage field, or describe
near-degenerate vector inaccuracy as evidence of a missing eigenvalue.
