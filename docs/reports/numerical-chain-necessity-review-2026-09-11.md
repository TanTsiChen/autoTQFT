# Numerical-chain responsibility and necessity review

## Conclusion and reviewed source

The numerical chain has a defensible scientific structure after fixed-batch
retirement. Its main kernels and minimal job tools perform real work. It is
not yet a fully connected, continuously operating numerical research system:
unfinished research recovery and unattended scientific review remain open.
Two concrete forms of unnecessary work remain in result consumption. They
should be removed before treating the present memory proxies as qualified
upper estimates.

The reviewed numerical commit is `909131be`. The receiving full-chain commit
is `ea637c94`; it still contains the old `first_round` execution and launcher
instructions. Numerical-side retirement has not yet been received there.
Full-chain changes after `06dd03cb`, the base used by the preceding combined
qualification, affect reports, status, roadmap and task records, not executable
source. This review neither merges its independently owned branch nor changes
any solver implementation.

The source audit traces live imports, public tools, archive readers and their
actual consumers. Bounded new probes use the public worker, ordinary numerical
libraries and one real C job. Retained work key:
`numerical-chain-review-94yr5hat`. The earlier
[retirement qualification](numerical-batch-retirement-2026-09-11.md) supplies
280 Python controls, 47 DSH controls and seven unchanged original collections;
those are prior results, not newly rerun suites. The
[parallel solver qualification](parallel-matrix-free-policy-2026-09-11.md)
supplies the broader numerical and larger-size evidence.

## Scientific mainline

```mermaid
flowchart TD
    H[Checked physical Hamiltonian] --> N[Numerical agent: select a scientific question]
    N --> P[Freeze one instance, method and allocation]
    P --> S[ED and convergence / coverage checks]
    S --> R[Retained spectra, states, uncertainty and failures]
    R --> M[Selected measurements and explicit size / FSS analysis]
    R --> N
    M --> N
    N --> A[Freeze blind evidence and interpretation]
    A --> T[Target comparison and lattice-proposal feedback]
    C[C: execute, observe, control and collect a job] -. executes .-> S
    X[Existing harness: isolated context and continuity] -. supports .-> N
```

These boxes are responsibilities, not proposed modules or separate agents.
The numerical agent can choose several experiments for one Hamiltonian. A
solver call is not a research policy; a job record is not a scientific review;
frozen evidence is not a phase conclusion. The deleted `first_round` stage is
not needed between any two boxes.

## Confirmed unnecessary work

### Dense archives remain in a text resource catalogue

`numerical_program.run` serializes H, energies and states into a binary NPZ
archive and passes it to `Session.store`. That method both writes the file and
keeps the complete bytes in `session.resources`. Subsequent `describe` calls
hash those bytes again. The text `read` tool explicitly refuses NPZ resources,
and retained-state measurements load the arrays from disk instead.

Two actual dimension-256 dense runs leave 1,051,392 and then 2,102,784 binary
bytes resident in the catalogue. Two subsequent `describe` calls hash the two
archives four times, processing 4,205,568 bytes. The complete dense spectrum
agrees with a separate product-spectrum oracle. Thus this is demonstrated
storage and bookkeeping duplication, not a failed eigensolve or a speculative
memory leak.

The extra storage grows predictably with retained archives. A per-solve memory
estimate does not account for accumulation across earlier direct runs.
The C-connected analysis imports text and array references rather than these
binary payloads, so the finding specifically affects the synchronous dense
path and its resource catalogue. Numerical development must not require C just
to avoid it.

Keep array files and their bound references; remove binary payload ownership
from the text catalogue. Preserve exact array bytes, failure records, readers
and source bindings. The existing test that reads NPZ bytes directly from the
catalogue also needs to test the scientific archive instead of requiring this
incidental representation.

### Each partial-state measurement repeats physical revalidation

`numerical_program.retained_frame` calls `low_energy_run.reopen` for a partial
archive. The reopener verifies the archive, compiles H and re-evaluates all
returned-pair residuals. Two independent measurements of the same unchanged
frame therefore invoke Hamiltonian compilation twice and `validate_pairs`
twice; they also run the spectral screen twice. They perform no new eigensolve.

The new dimension-64 control confirms this with a real partial solve followed
by an onsite measurement and an entropy measurement. Both observations are
correct: the ground energy is -9, the selected onsite projector has expectation
1, and the one-factor entropy is approximately 1.05e-22 nats. Instrumentation
wraps actual functions and does not substitute solver results.

The heavy reopener has a valid purpose when explicitly revalidating a physical
archive. It should not be the only way to consume already qualified states
for each separate measurement. Reuse the existing data/metadata readers for
ordinary measurement while keeping byte binding, dtype, shape and original
quality/coverage checks. Explicit revalidation remains available. Do not weaken
the original eigensystem checks or add a new cache service to solve this issue.
These small probes establish repeated calls, not their large-size time cost.

## Confirmed missing behavior

### Job reconnection does not recover unfinished research

`numerical_jobs.connect` restores only entries in the submitted-job connection
index. `numerical_program.Session` requires a fresh numerical directory; it
does not restore an unfinished session ledger. This is compatible with C's
minimal responsibility but insufficient as a research-continuity mechanism.

One real two-thread C job transitions through submission, running and success.
The original context then contains two plans, one collected run, one local
measurement and one size analysis with an uncomputed size. A fresh context
using the same C connection restores one submitted plan and its job. Explicit
collection correctly recovers the run; it does not restore the other plan,
measurement or size analysis. Reopening the original directory as a new
session is refused. All 24 original research files remain unchanged.

Requiring explicit collection is correct. The missing behavior is recovery of
the unfinished research record, not automatic import of a completed job. Keep
that responsibility in the existing numerical context/harness. Extending C
with a scientific database, research manager or new per-job LLM would put it
in the wrong owner.

### Due-review records do not wake a numerical agent

C supplies startup/periodic review state, process/resource observations and
numerical log access. Its driver is independent of the submitting agent, as
required. The current launcher/worker path supplies no timer that resumes a
numerical context when a review becomes due after its agent has exited.

The preceding retained
[execution review](minimal-numerical-execution-review-2026-09-11.md) and task
notes already identify this boundary. The new short C control does not claim
to qualify a periodic interval or an unattended review. Connect due reviews
only after unfinished context can be reopened, using the existing harness and
the current inspect/progress/review operations. A review must inspect numerical
output and its interpretation, not merely process liveness.

### Memory upper estimates remain incompletely qualified

The intended estimate is a reasonable conservative upper bound for the declared
configuration, including simultaneously live data, solver workspaces, necessary
copies, parallel buffers and runtime headroom. It need not predict exact RSS.
Current dense/sparse, block-solver and observation estimates still include
empirical factors. The catalogue duplication above also crosses the per-solve
accounting boundary.

First make storage ownership and data lifetime economical and explicit. Then
check the upper estimates for both omitted allocations and excessive
conservatism across representations, working widths and thread grants. State
count or bond-dimension growth requires updating the bound before allocation.
This is numerical-backend work; it does not require a more elaborate C system
or turn an observed deviation into an automatic termination condition.

## Module-by-module disposition

The table covers the numerical owners and their immediate delivery consumers.
Upstream category algorithms and the active lattice-construction research are
outside this mathematical requalification.

| Owner | Necessary role and actual use | Disposition |
| --- | --- | --- |
| `numerical_input` and the shared lattice interpreter | Normalize physical H, local spaces, geometry and fields without importing target predictions; every worker and archive uses this boundary | Keep; normalization and physical-instance checks are distinct from residual checks |
| `numerical_program` | Expose independent plan/run/measure/compare/analyze operations and freeze their records | Working; remove binary catalogue retention and the forced heavy measurement reopener |
| `dshworker`, DSH launcher and numerical skill | Isolate the numerical role and expose typed operations | Interface/isolation controls pass; unfinished recovery, due-review wakeup and autonomous scientific-choice qualification remain open |
| `numerical_jobs` | Translate a selected experiment into one trusted C job and collect its original result | Working in actual controls; correctly restores jobs, not all research state |
| `numerical_execution` | Own local computation lifetime, explicit resources, observation, controls and collection | Keep minimal; actual small and retained larger/concurrent jobs demonstrate its role |
| `dense_reference` | Assemble small exact H, use a Hermitian dense solver and validate the complete eigensystem | Keep as a small physical reference and ordinary bounded solve; not the large-size ED route |
| `matrix_free` | Apply the supplied local H without materializing global H, with qualified real/complex double arithmetic and parallel row action | Keep; actual larger-size cost improvements establish its value |
| `low_energy` | Choose/grow working windows, call qualified solvers, retain failures and join convergence, coverage and subspace precision | Keep the qualified main policy; the explicit-CSR path has a separate legacy scope discussed below |
| `primme_solver` | Small adapter to the optional standard Hermitian native solver with precise requested-count and work semantics | Keep as an explicit option; existing all-prefix comparisons reject a universal default cutover |
| `block_ritz` | Bounded residual-expansion fallback using standard BLAS/LAPACK operations | Keep its demonstrated recovery scope; its existence is not permission for a new general eigensolver |
| `numerical_precision` | Enforce float64/complex128 at array and native boundaries | Keep; shared invariant used throughout the numerical owners |
| `spectral_window` | Separate pair accuracy, indexed/count evidence, subspace precision, gap support and adaptive stopping | Keep; these are different scientific propositions, not duplicate success flags |
| `spectral_guard` | Challenge missing directions in the complementary space | Keep; small residuals alone cannot establish that lowest states were found; its probability scope remains conditional |
| `pauli_count` | Count complete commuting-reference bands with a perturbation bound and a separate physical-subspace join | Keep as an applicable mathematical reduction, not a universal Pauli-only input restriction |
| `pauli_reference` | Build optional reference coordinates/inverse action for preconditioning and candidate block structure | Keep; neither its eigenvectors nor preconditioning alone certifies coverage |
| `pauli_block_counts` | Independently check reference-block threshold counts using exact arithmetic | Keep; it checks a different claim from convergence of native eigenvectors |
| `majorana_reference` | Supply an applicable quadratic-fermion reference and complete counting | Keep; it serves a distinct physical/algebraic domain and is called by the adaptive path |
| `low_energy_run` | Produce/reopen the original partial-state archive and support standalone numerical experiments | Keep; standalone numerical work should not require an agent or C; separate explicit revalidation from ordinary measurement reuse |
| `observables` | Compute parity-even onsite/pair projections and ordinary EE/ES on selected retained prefixes/supports | Working on analytic and prior controls; it is a scoped diagnostic set, not a general arbitrary-observable or TEE/modular implementation |
| `finite_size` | Keep geometric families, missing sizes and errors distinct; perform an explicitly requested conditional fit | Working under its declared model/range assumptions; does not select scientific sizes or infer a phase |
| `study_handoff` | Reopen producer/experiment/analysis correspondence and prepare blind history or target comparison | Keep; bindings establish correspondence, not a second numerical/physical verdict; historical readers are required |
| `comparison_program` | Freeze target-aware interpretation of the already frozen numerical evidence | Keep separate from numerical planning; it is an interpretation interface, not an implemented universal phase discriminator |
| `ed_qualification`, `ed_local_controls`, `ed_size_controls`, `ed_size_qualification`, `ed_bond_qualification` | Generate/adjudicate declared scientific controls and retained comparisons | Keep claim-scoped; these are development/qualification instruments, not compulsory production stages or an autonomous self-improvement agent |

No new live module was introduced by this review. A large module is not
automatically overdesigned, and distinct scientific checks must not be merged
merely because they consume the same eigenvectors.

## Secondary contraction candidates

The served production methods are complete dense and matrix-free low energy.
The explicit CSR `low_energy.solve` and dense indexed `index_coverage` path
are not selected by either current public execution entrypoint; inspected
repository calls are in tests. `reference_study` is already claim-scoped and
has no live importer. Clarify any continuing reference/benchmark role before
maintaining or deleting a second adaptive policy. An absence of a live importer
does not establish that old archives or explicit external callers are disposable.

`guide` now returns a small read-only operation/pending-plan view with
`next=None`. It imposes no research sequence. Folding this view into `describe`
is optional API cleanup, not a scientific priority or a reason to invent
another planner. Current `first_round` occurrences in numerical execution
owners are fresh-policy refusal or historical reading, not executable recipe
dispatch.

## Follow-up order and acceptance

1. The full-chain owner receives the already qualified numerical delivery;
   keep its active lattice-construction work separate. Check the joined
   consumers rather than assuming a commit in another worktree is active.
2. Remove demonstrated binary retention and repeated physical revalidation
   from ordinary result consumption. Require unchanged arrays, requested
   observations, uncertainty, history and corruption detection.
3. Qualify reasonable ED memory upper estimates after those lifetimes are
   clear. Include multiple direct experiments and observations, not only an
   isolated native solver call. Avoid both significant underestimation and
   wasteful overestimation.
4. Restore unfinished numerical context, then connect startup, periodic and
   terminal reviews in the existing harness. Qualify interruption and provider
   failure without stopping accepted computation or creating a new C service.
5. Validate actual autonomous experiment selection on scientifically useful
   model/size families. The new ownership probes use one analytically solvable
   family; they do not replace the existing diverse solver campaigns or qualify
   autonomous FSS policy. Revisit the secondary API/legacy-path candidates only
   when their continuing scientific use is decided.

The present review establishes these findings and priorities. It supplies no
new solver policy, numerical error bound, bulk-gap result, DMRG implementation
or completed unattended numerical-agent loop.
