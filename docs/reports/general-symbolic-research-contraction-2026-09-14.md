# General symbolic research: design, contraction and receiving

## Scope and decision

The selected scientific role is an optional collection of mathematical tools
for lattice construction research. Keep derivation, representation changes,
independent checks and learned-method reuse. Stop treating the separate
fixed-field symbolic program and its complete-spectrum roadmap as a necessary
research architecture. The [maintained design](../design/symbolic-study.md)
defines the resulting boundaries.

This work started from main `5d24b312`, which already contains PR #39. The
compatibility review first used integration `689b1784`, then received its
reviewed successor `0cbcaa02`. The complete consumer cut at `0593ada5` is now
received into the integration branch. Theory and numerical worktrees remain
independently owned and are inspected without modification.
The original PR #37 and #39 author contributions remain in Git ancestry; this
is not an attribution-erasing rewrite or an automatic revert of either PR.

The audit examined the integration implementation and real research artifacts.
The completed P0 work qualifies general finite operator expansion, binary
research receiving and physical retirement of the duplicate producer. Actual
LLM construction, later reuse and the full-chain experiment are separate P1
work; their results must not be inferred from those software qualifications.

## Scientific findings governing the cut

1. **The public field restriction is structural.** Native scalar arithmetic and
   interchange assume four coordinates in `Q(zeta8)`. Even `sqrt(3)` and an
   ordinary order-three clock coefficient cannot pass that conversion. Local
   matrices and geometry are fixed before research; only selected coupling
   coefficients become parameters. The older Python checker also imposed
   unrelated dimension/factor/span whitelists. These are not a general research
   design merely because unsupported inputs are labelled honestly.
2. **The old request receipt can overclaim.** Nonrelation operations can receive
   `relations` or `unknown` fields that are not evaluated, while the host labels
   the whole request passed. The audited `I=0` control fails under `check` and
   is ignored under `stabilizers`. This is a request-fidelity defect, not a proof
   of the false relation. The cut first corrected that producer boundary;
   historical receipts retain their original scope and require the audit's
   qualification, not retroactive claims about the corrected implementation.
3. **Binary feedback is a real consumer gap.** `lattice_research_resources`
   decodes every retained artifact as UTF-8, but the symbolic numerical verb
   writes an NPZ eigensystem. The audited actual numerical/reopen attempt fails
   there. Preserve original artifacts and represent readable/binary resources
   explicitly during the receiving cut; do not silently discard results.
4. **Complete finite spectral solving has not justified its priority.** Exact
   free-fermion spectra or all stabilizer characters can be legitimate selected
   calculations. They do not generally solve interacting construction problems.
   In the integration pilot, lattice research had already derived the proposed
   toric-field coefficients before symbolic checking. Independent confirmation
   was useful, but was not discovery of a new construction or demonstrated
   fresh-session reuse of the symbolic tool.
5. **A virtual-path sum needs its exact claim.** The integration-only
   `projected_paths` computes specified path contributions. It does not include
   every term of a general effective Hamiltonian. For `H0=diag(0,1)` and `V=X`,
   the lower eigenvalue is `-lambda^2 + lambda^4 + ...`; the corresponding simple
   repeated-resolvent paths alone miss the fourth-order term. Global resolvent
   existence and a controlled low-energy approximation are separate obligations.

These findings do not revoke unrelated numerical dtype/Hermiticity fixes,
valid finite mathematical controls, or original author credit.

## File and consumer disposition

| Original source / surface | Final disposition | Preserved obligation |
| --- | --- | --- |
| `backends/operator_algebra.py` | Keep the existing general finite tensor mechanism; remove artificial size whitelists and expose expansion. Implemented in this increment. | Preserve relation/linear-span semantics, residuals, exact scalar parsing and confined lattice research calls. |
| `lattice/model.py`, `lattice/operators.py` | Keep physical matrix/action and parity semantics. No change here. | Independent column action remains the physical reference; do not insert another JW string into an already graded input. |
| `realization/lattice_program.py`, `lattice_research.py`, construction-principle/program retention | Reuse research selection, calculation, records and feedback; add no parallel symbolic history. | Qualify actual retained output and subsequent reads, then actual lattice proposer use. |
| `realization/symbolic_input.py` | Removed. A finite-Hamiltonian conversion is at most an optional adapter for a calculation needing it. | Physical coefficient conditions remain in the physical model; no fixed field is added to its contract. |
| `realization/symbolic_program.py` | Removed with duplicate orchestration and its numerical entry. | `realization.symbolic_evidence` preserves historical reading and scope audits. Existing lattice research and check owners receive original binary evidence. |
| `backends/symbolic.py` | Removed after cutting over its continuing consumer. | The native Pauli reference call moves to `realization.pauli_count.native_reference`. The symbolic-only dense decomposition route retires; general numerical solving remains. |
| `SymbolicScalars.jl` | Fixed-field producer removed with its dependent symbolic kernels. | Domain/restriction reasoning remains useful through established mathematical libraries; completed source-bound results retain their original bytes and meaning. |
| `SymbolicParameters.jl` | Removed with its exclusive ordering machinery. Affine elimination and feasibility remain valid mathematical ideas. | A future selected calculation can use established libraries and must preserve exceptional cases; no new parameter framework is introduced. |
| `SymbolicOperators.jl` | Duplicate finite algebra and narrowly encoded transformations removed. | General expansion/checking retains its existing owner. Additional transformations need a real construction question and assumption/residual qualification. |
| `SymbolicPaulis.jl` | Dedicated complete-spectrum and projected-path producers removed. | The shared numerical Pauli primitive remains. Historical path sums are readable without becoming complete effective-Hamiltonian results. |
| `SymbolicQuadratics.jl` | Dedicated full quadratic-spectrum feature and live producer removed. | JW applies to interacting models and does not justify retaining this specialized solver. A future quadratic calculation can use an established library when needed. |
| `PauliAlgebra.jl`, `pauli_reference_driver.jl`, former `backends.symbolic.pauli_reference` | Native sources unchanged; Python invocation received by the existing numerical owner. | Pauli phases, signed dependencies and interval-counter controls agree on eleven complete native/Python cases. Complete spectral enumeration is not compulsory. |
| `dense_reference.py`, numerical precision controls | Symbolic-only decomposition coupling and its exclusive fixture removed. Numerical ownership remains separate. | Complete physical reconstruction, double precision and Hermiticity improvements remain; affected controls pass. |
| DSH `symbolic-study` manifest/profile, `dshworker.py`, bundle launch/worker/policy and exclusive tests | Duplicate live role, flags, schema entries and exclusive tests removed together. | Normal lattice/numerical launch, context separation and historical evidence reading pass affected consumer checks. |
| Phase PRDs, ADR and qualification reports | Preserve historical decisions and original results; remove their active-roadmap authority. | The maintained design and roadmap state the current direction. Historical tests are not evidence of general construction yield. |

Paths in this table are relative to `prototype/autotqft/`, `prototype/jl/src/`
or the named integration surface as appropriate. The dedicated native
scalar, parameter, operator, Pauli and quadratic symbolic producers, their
driver and exclusive tests are removed. The shared numerical Pauli sources
are distinct and remain. Historical reports retain their then-current paths.

## Initial operation qualification before the consumer cut

`algebra_expand` returns named ordinary tensor expressions with explicit basis
matrices and support. It reuses the existing kernel and confined research
writer, and refuses relations/unknowns instead of ignoring them. This exposes
graded-to-ungraded conversion without a new JW-specific language or dependency.
The previous limits of local dimension 8, 32 factors and 64 real coefficients
are removed; the existing visible work budgets remain.

All 13 focused tests pass in 1.633 seconds (whole invocation 2.032 seconds):

- eleven finite-algebra tests, including exact comparison of interacting
  four-mode expressions against independent occupation-basis action;
- the actual confined lattice-program expansion and incompatible-request
  control; and
- the existing confined check/linear-solve and retained-source consumer.

The interaction controls include density-density, four-operator pair transfer
and six-operator density products. Adjacent and periodic-closing hopping keep
their correct support; removing the middle string changes the actual matrix.
An exact `sqrt(3)` coefficient, a 9-dimensional local operator, 33 ordered
factors without a many-body matrix, and a redundant 65-coefficient span exercise
the former restrictions. The largest allocated Hilbert matrix is 16 by 16.

These initial tests confirmed finite expression semantics and confined tool
access. They did not establish family-size theorems, microscopic TQFT claims,
autonomous research yield or full producer retirement; the later consumer
qualification below covers that retirement. A reverse fermion-word interface
is not implemented by this work.

Before retirement, the native producer was corrected to refuse unconsumed request fields and extra
relations/unknowns in nonrelation operations before entering algebra. The host
retains this as an unsupported request, not a failed physical assertion.
All 129 native operator assertions pass in 20.235 seconds. One actual confined
worker query with `I=0` under `stabilizers` returns `invalid_input`; its frozen
receipt reopens as unsupported. That test passes in 25.165 seconds. The first
native rerun exposed an old transformation fixture carrying unrelated solve
fields. The corrected fixture selects the transformation alone and keeps the
original transformation checks plus an explicit rejection of the old request.

Structural lifecycle, development-entry, validation-policy and ledger checks
pass. The 20-case privacy scanner self-test and changed-file privacy/link
checks pass. The affected-consumer follow-through also passes:

| Consumer | Result | Whole invocation |
| --- | --- | --- |
| Lattice program | 18 tests, including the new expansion and existing authoring/feedback consumers | 3.467 s |
| Native sector decomposition | 38 assertions | 12.444 s |
| Native quadratic representative controls | 48 assertions; the larger optional quadratic suite was not selected | 15.280 s |
| Native stabilizers | 486 assertions, including the existing complete 256-state reference | 16.656 s |

Together with the finite-algebra and rejected-receipt checks above, this is
30 distinct Python tests and 701 native assertions. Repeated focused calls
are not counted twice. These old-consumer checks preserve behavior during the
cut; they do not restore the retired feature roadmap's scientific priority.

Concurrent theory work advanced to `6ce99d3b` with a further staged
coverage refactor; it was inspected without editing or importing its private
code. This increment changes no category interface or interpretation.

## Binary receiving

The binary receiving increment now preserves arbitrary reference bytes as
opaque `.bin` inputs while category, brief and checker contracts remain text.
Confined lattice calculations can consume those bytes; construction-history
preparation retains them without treating them as executable programs.
Forty focused Python tests pass in 3.603 seconds. An actual old four-state
numerical artifact reopens with its original `float64` energies and states;
the receiving probe substitutes only a controlled matching physical-candidate
association and performs no new eigensolve. Evidence is retained under
`WORK/symbolic-rebuild-w2yij8lu`.

The same receiving probe reopens all 13 original research records and four
projected-path records from the earlier lattice pilot. None of those ten
checks carries the ignored extra `relations`/`unknown` fields. The separate
old adversarial probe does: its stabilizer report retains the historical
`passed` label despite an unconsumed false relation. Original bytes are not
rewritten. The historical reader exposes that scope defect rather
than transferring the label as a current complete-request guarantee. The three
path checks remain formal path sums, not complete effective Hamiltonians.

## Consumer cut and current receiving

The implementation now receives the current full-chain consumers from
`0cbcaa02` at `23b5d6ef`, retaining both histories and every task event through
the committed ledger writer. The dedicated symbolic DSH role, manifest,
profile, launcher/worker/policy branches, fixed-field scalar/parameter/operator/
quadratic/stabilizer producers and exclusive tests are physically removed.
The integration-only projected-path producer retires with them. Its completed
source-bound results remain readable; it is not relabelled as a full effective
Hamiltonian method.

The read-only `realization.symbolic_evidence` owner preserves completed ledgers,
requests, implementations, outputs, original checked reports and context.
Receiving audits expose known unconsumed obligations and separately state that
old mathematical labels have not been requalified. No compatibility wrapper or
new symbolic research scheduler remains. Existing lattice calculation,
independent check, principle/program retention and continuation are the live
research path. Binary references now traverse both roles and their continued
research, with typed briefs/subjects still textual.

The shared `PauliAlgebra.jl` source and native driver are unchanged. Their one
live invocation moves to `realization.pauli_count.native_reference`. All eleven
native/Python complete numerical comparison cases agree, including signed
relations, zero/negative couplings, complete-count refusal and binary local
spaces: Python 0.108 seconds, Julia 49.450 seconds including process startup,
447,709,184 bytes peak sampled native RSS. No runtime-default change is made.
The old symbolic-only dense sector-export consumer and its exclusive precision
fixture retire. General dense solving, exact Hermiticity, full reconstruction,
real/complex binary64 validation and the separate numerical sector facilities
remain in numerical ownership; the affected precision tests pass.

The final focused Python invocation passes 89 tests in 5.926 seconds, including
both-role binary calculation, original-resource check routing, exact interacting
JW expansion, arbitrary dimensions, historical scope-defect receiving and
explicit native failure without fallback. TypeScript build and eleven selected
policy tests pass. Source lifecycle, development-entry and validation-policy
inventories and scientific-reference checks pass. Frozen source `0593ada5` subsequently passes complete native G0/G1 in
237.652 seconds, the four selected real DSH/bundle/worker compositions in
35.048 seconds, and actual runtime preflight in 0.807 seconds. The four
scripted-model cases cover changed-candidate checks, numerical execution,
comparison/continuation and lattice authoring/feedback; they are not actual
LLM construction evidence. The exact source is fast-forward received into
`integration/session-closeout-20260914`. No remote publication is performed.

A further audit fixes generic symbolic pivot overclaiming in the public Python
linear kernel. Equivalent parameterized local matrices and coefficient spellings
expand identically. A parameterized linear solve needing rank strata remains
unresolved; independent specializations demonstrate the different nullities at
the degenerate and ordinary points. The follow-through also checks the operator
image rank after solving coefficients: `Q=c a X` with `[Q,X]=0` has one free
coefficient for every `a`, but its operator space has dimension zero at `a=0`
and one otherwise. Constant constraint rank does not settle that second rank.
Both ranks now refuse unsupported parameter coverage. Internal coefficient
coordinates use fresh symbolic identities so a physical parameter named `c0`
cannot collide with the first search coordinate. The two new controls reproduce
the former overclaim/internal error before the fix; all 90 affected Python
tests then pass in 6.030 seconds. This is not a fixed coefficient-field
restriction or a general parameter solver. General derivations use established
libraries through confined calculations with explicit conditions.

The physical coupling-condition lesson from integration is preserved in the
research design: formal algebra, physical domains and chosen specializations
remain distinct. Removing its narrow adapter does not remove physical model
conditions or make incomplete substitutions valid. No category interface,
lattice contract, numerical exposure policy or scientific-admission rule changes.

## Remaining execution order

1. Exercise actual lattice-selected mathematical construction and later method
   reuse, including exact and interacting mechanisms. Retain useful failures
   and measure actual construction progress, not tool inventory growth.
2. Run the complete category/candidate/check/numerical/comparison/feedback chain
   at the qualified source. If open research ends before a candidate, retain
   that outcome and separately exercise the remaining boundaries with an
   honestly labelled calibration.
3. Update the maintained design from actual obstacles and qualified results;
   prepare a scoped publication after those accepting-source checks.
