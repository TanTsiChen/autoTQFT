# Independent ED delivery for full-chain receiving

## Delivery and provenance

This branch delivers a coherent ED computation and ordinary-command execution
node from common base `c23e371bc5b94e2b4a6b0c1bfbaf5fa5b65eb526`. Its branch is
`feature/independent-ed-delivery-20261006`; the accepting receiver should record
the actual commit selected with `git rev-parse HEAD`, not a mutable directory.
The node can be cherry-picked independently of numerical-development ancestry
and the full-chain reconstruction commits. It leaves existing consumers intact
until their receiver qualifies a replacement.

The numerical source is the working implementation previously independently
reviewed over `b8d3b43fc`. Computation bodies and numerical defaults are retained.
Only the entropy-subtraction example is changed from MPS to ED. Mixed test
modules are separated to retain the ED assertions without importing or testing
the unfinished MPS implementation. DMRG code, legacy `realization` edits, old
task history and unrelated theory/full-chain increments are not included.
The shared physical interpreter receives the qualified torus-band helper and
its two geometry controls. The lazy native-MPO constructor in `Hamiltonian`
is unchanged shared lowering, not an ED dependency or DMRG delivery.

The tree's executable source is classified in the lifecycle inventory. Local
qualification evidence is `WORK/numerical-ed-delivery-20261006-3ca3b25o`:
origin bindings, native test logs, the independent receiver probe, original
scientific-file bindings and final commit/gate records. This report documents
scope; those records identify the final tested source. No local credentials,
account-selection policy, runtime directory or host capacity is a repository
default.

## Receiving boundary

Use the [operation guide](../../prototype/autotqft/numerical/README.md) and
[reproduction commands](../INSTALL_AND_OPERATE.md#independent-ed-operations).

| Owner | Input and output |
| --- | --- |
| Full-chain research launch | Supply an anonymous physical Hamiltonian/conditions, a general physical question, eligible original evidence and the host's allocation. Target answers and answer-bearing model names remain outside the numerical role. |
| Numerical research agent | Choose useful ED requests and measurements, supervise computations, interpret finite-size/geometry evidence and explain next work or stopping. Read method help when needed. |
| ED operations | Explicit Hamiltonian action, standard solve, physical array retention, entropy/TEE arithmetic, MES candidates, physical projection and conditional modular formulas. Return values and diagnostics; infer no phase from thresholds. |
| Command runner C | Run a ready ordinary command with declared memory/thread occupation; expose logs, process facts and explicit stop. Own no scientific files, method choices, dependency graph or result collection. |
| Full-chain comparison/feedback | Consume the original numerical observations and assessment, compare against targets separately, and return both to the lattice proposer for a consequential decision. |

"Use ED only" versus "ED and finite DMRG are allowed" belongs in the calling
task's research instruction. Neither is a parameter of the numerical functions,
state files or C. This node supplies ED; it does not silently choose or start
DMRG. The host's protocol is not a numerical data contract.

Results are ordinary vectors/support/basis files and small observations with
the actual model, geometry, selected states, numerical quality, conventions and
applicability stated. A physical assessment may use the existing lightweight
`intrinsic_order_assessment` field in `assessment.md`: `supported`,
`contrary_evidence` or `inconclusive`, with reasons and scope in the report.
It is the agent's judgment, not a tool verdict or a property assigned forever
to a model. An operationally unfinished study is not contrary evidence.
Missing T or unresolved TQFT identity does not erase positive finite support.

No selected solve, state or measured matrix needs a producer session, plan,
Worker ledger or execution archive. Reuse original scientific files directly.
If the host needs to bind a selected file, it does so at its own transport
boundary; do not wrap scientific operations in the former numerical workflow.

## Qualification and remaining claims

The isolated delivery passes **152 focused test executions**: 130 with the
real-double native runtime and 22 with the complex-double runtime, with no
skips. This includes all 47 real command-process controls and the physical
geometry tests. Some solver controls intentionally run in both scalar builds;
the number is not a count of distinct scientific propositions.

The checked runtime is Python 3.12.13, NumPy 2.5.1, SciPy 1.18.0, SymPy 1.14.0,
psutil 7.2.2, PETSc/petsc4py 3.25.4 and SLEPc/slepc4py 3.25.1, consistent with
the repository requirement files. The guide's exact solve/save/load/entropy
example also runs: its small developer control returns four energies at -8
and the next at -4, and retains readable state, spectrum and entropy files.
This is a reproducible composition check, not an instruction for model research.

Tests cover small complete-spectrum references, returned residuals/projectors,
partial returns, explicit fixed-H expansion and selected recovery, eight finite
local spaces including general spin, charge/momentum actions, graded cuts,
entropy subtraction, native SVD recovery, stable MES coordinates, physical
projection and applicable modular formulas. No many-body matrix is used for
iterative solving. Independent complete matrices are developer references.

The receiving side's actual complex-fermion probe is rerun against this isolated
source with old realization/Worker, C, MPS, TeNPy and QuSpin imports denied.
Its six-site inhomogeneous hopping/pairing Hamiltonian agrees with an independent
occupation/JW matrix within `1.12e-16`; full and parity-block low energies within
`4.89e-15`. Forty-one cuts agree with independent graded Schmidt calculations
within `6.67e-16`, and reconstructed MES entropy within `1.23e-15`. Saved arrays
remain measurable after their temporary producer directory is removed.

The same probe reopens the original small toric-code campaign states in place:
256 recomputed residuals are at most `4.13e-14`; physical rotation projection
and the originally selected conditional S are reproduced exactly. Five source
file bindings remain unchanged. This is original-data receiving, not repetition
of the original research campaign or an independent phase proof.

Earlier evidence remains available at its actual scope: the six-model ED-only
campaign and the later focused fermion geometry continuation are retained under
`WORK/numerical-ed-only-qualification-20261006-j4afjjwx` and
`WORK/numerical-ed-geometry-20261006-mf6t6vjs`. The original fermion campaign was
inconclusive; the later finite support followed a development-corrected
continuation. It is not uninterrupted autonomous modular identification.
Stronger from-Hamiltonian fermion ED autonomy remains optional improvement,
not a blocker for receiving this core.

Full-chain owns the next minimal actual host/comparison/feedback integration and
its E2E on a fixed accepted source. Review the complete reasoning and next
decision, preserve original assessments and alternatives, and test original-file
reuse. Repeating the entire six-model campaign is not automatically required by
this interface change. DMRG qualification and whole numerical release remain
separate obligations. This delivery starts no model-driven E2E, large solve or
new performance campaign.
