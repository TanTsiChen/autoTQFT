# Low-energy ED delivery review and execution integration

The reviewed D delivery is integrated as bounded numerical modules and a
standalone producer/reopener through the current C executor. It preserves
physical-only input, exact local action and the distinction between returned
eigenpair quality, empirical stability and lowest-index coverage. The live
study role still uses the complete dense consumer; its partial-spectrum
policy, history and frozen-analysis connection is the next integration unit.

## Reviewed delivery

The independent `research/low-energy-ed` delivery shares base commit
`dc2f13e35ae19b98032b5b710fbae3b2b04922a4` and the inherited source manifest
`cd3a3b0d0e72aab2c3a6294d51f3614303ba73aa2cdd2ce5f70cfc6e7894ceeb`.
Review verified every file and mode in the final numerical snapshot
`a298559a24882af3e216e86e945169838257848660366a556e4120545d37e646`,
the declared delta and the retained C request
`07975c8baff135a777be68be1fcdbdc6fbf3fbda39794589ac1504c62d5d4779`.
Only that delta was imported. C's source inventory and boundary-registry entries
were preserved; D task events through its sequence 1323 were replayed through
the integration ledger writer. D's later perturbation work is outside this
frozen delivery.

The [first D report](low-energy-ed-qualification-2026-09-09.md) documents the
sparse/reference route and review of hu's numerical implementation. The
[matrix-free report](low-energy-matrix-free-qualification-2026-09-09.md) records
the subsequent action, solver and persistence qualification. The action uses
the existing lattice interpreter's local matrices, declared factor order,
graded parity and winding. It makes no translation-symmetry or commuting-term
assumption. Generic local matrices and complex nonuniform fermion couplings
are included in the controls. Exact Hermiticity precedes numeric conversion;
the compiler does not repair a physically non-Hermitian Hamiltonian.

SciPy LOBPCG supplies low-energy block solves. The matrix-free route explicitly
refuses its small-problem dense fallback. The sparse route exposes and budgets
its separate indexed reference calculation. These are bounded implementation
choices, not a new lattice-contract restriction. The method follows the
[SciPy solver interface](https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.sparse.linalg.lobpcg.html).

Repeated starts and expanded windows compare energies, candidate subspaces
and exterior states. They retain competing prefixes without receiving a
category or expected ground-state count. An adversarial control consistently
omits an exact ground state and still passes empirical stability: this is why
`quality.coverage` remains `unresolved`. The default observable path refuses
unqualified prefixes. Explicit empirical local/ordinary EE/ES diagnostics
carry that weaker scope. No bulk gap, topological GSD, TQFT identification or
useful finite-size scaling follows from the executor's successful exit.

## Corrections made during integration

| Finding reproduced on the frozen D source | Correction and control |
| --- | --- |
| A physical parameter written as `2.0000000000000001` becomes exactly `2` after ordinary JSON parsing; duplicate physical keys silently select the last value. | The CLI and archive reopener use the existing strict contract loader. Exact decimal meaning is retained before numerical conversion; duplicate keys are refused before a solve. A bound malformed physical archive is also refused. |
| Reopening an old result reports the currently imported NumPy/SciPy versions as its producer versions. | Results capture producer versions at creation, and reopening restores the retained fields. A later-runtime control verifies identical summaries without an eigensolve or an old-runtime lock. |
| The earlier sparse path cannot serialize a failed native NaN/Inf result as strict JSON. | Both methods retain finite-or-null attempt diagnostics. A failed sparse frame exposes zero usable columns; the attempted count, residual history and failure remain visible. A failed expansion still preserves its preceding checked frame. |

These fixes do not rewrite the D source snapshots or completed numerical
outputs. The archive format is unchanged. Exact physical parsing precedes
floating-point conversion; it does not make floating-point solves exact.

## Validation and retained evidence

The integration work key is `low-energy-integration-3fle5vva`. It retains the
input/source audit, reproduced defects, failed and corrected test attempts,
fresh source manifest, execution controls and final validation logs outside
the checkout. The original D work key is
`low-energy-matrix-free-d-20260909-r_4cx840`.

Development controls pass all 39 D numerical/archive tests and the additional
current-C consumer test. The latter runs four dependent stages for a complex
nonuniform fermion model: a successful solve/reopen and a deliberately
unconverged solve/reopen. Fresh collection binds manifests to C's complete
output inventory; revalidation uses no eigensolver. Physical correspondence,
original summaries, unresolved coverage and the default probe refusal are
checked on both outcomes. An operationally successful failure-recording stage
does not become a successful eigensolve.

The final frozen source manifest is
`f986e10ee7acac5b5dad8c0e625defe8ddc4d76012cc23e7f7f8b2365c3e54db`.
All 123 affected numerical, archive, role, execution-adapter and handoff tests
pass in 17.18 seconds. The current-C four-stage control uses dimension 64,
one native thread and a 512 MiB allocation. The live C/shared consumer source
is byte-identical to its preceding qualified version; this increment adds the
D modules and their bounded execution qualification.

All five original D archives reopen under the integration code, with exact
physical-input correspondence, unchanged original summaries and unchanged
artifact bytes. The 18-qubit case revalidates its eight retained states without
another eigensolve, in about 0.28 seconds. The original nonconvergence remains
a failed attempt. Both complete E research episodes also reopen with their
original `continue` decisions. This combined completed-evidence check takes
1.85 seconds and peaks at 280,363,008 bytes; it grants no new spectral coverage.

Ordinary G0/G1 passes in 265.55 seconds, with 2,951,315,456-byte peak RSS and zero
swaps. It includes source lifecycle, boundary-registry, references and privacy
checks. Qualification ran sequentially from the immutable source in a dedicated
tmux computation window with a passive progress watcher. Subsequent edits only
record completion in this report and the task ledger; numerical source remains
identical to the qualified snapshot. No additional large eigensolve, model
inference, commit or publication was performed for this integration review.

## Next shared consumer boundary

Keep the existing numerical owners. Extend their policy and readers to select
complete pilots or a declared partial-spectrum method, carry retained states
and competing manifold observations, and distinguish indexed numerical checks
from empirical stability. Resource refusals, failed starts, unresolved windows
and original attempts must survive collection, blind history and frozen
analysis. A complete-spectrum validator must never certify a partial archive.

The numerical role owns sizes, windows, convergence and additional allocation
requests. The lattice proposer sees only the exposed feedback. The target
category remains absent from compute and initial analysis, entering only the
separate frozen comparison. C continues to own execution lifetime and granted
resources; the solver owns numerical quality and adaptive blocks. The modules
remain claim-scoped until the shared consumer connection is qualified.

Concurrent theory was reviewed at `ed9e0166`: shared recorded-attempt ownership
changed, while the category-to-realization interfaces used here did not.
The running Z13 verification supplies no new accepted braided category for
this increment. No dirty theory source or unfinished D perturbation source
was imported.
