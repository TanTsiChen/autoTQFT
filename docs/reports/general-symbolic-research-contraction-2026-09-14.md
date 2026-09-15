# General symbolic research: design and first contraction

## Scope and decision

The selected scientific role is an optional collection of mathematical tools
for lattice construction research. Keep derivation, representation changes,
independent checks and learned-method reuse. Stop treating the separate
fixed-field symbolic program and its complete-spectrum roadmap as a necessary
research architecture. The [maintained design](../design/symbolic-study.md)
defines the resulting boundaries.

This work starts from main `5d24b312`, which already contains PR #39. Integration
head `689b1784` is a read-only compatibility reference. The branch does not
include the rest of the pending integration or modify theory/numerical worktrees.
The original PR #37 and #39 author contributions remain in Git ancestry; this
is not an attribution-erasing rewrite or an automatic revert of either PR.

The broad symbolic audit and this small implementation have different scopes.
The audit examined the integration head and real research artifacts; this
increment qualifies one reusable operator operation. It does not complete the
producer retirement listed below or supply a fresh LLM/full-chain episode.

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
   of the false relation. This increment corrects that producer boundary;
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

| Source / surface | Decision | Consumer condition before physical removal or migration |
| --- | --- | --- |
| `backends/operator_algebra.py` | Keep the existing general finite tensor mechanism; remove artificial size whitelists and expose expansion. Implemented in this increment. | Preserve relation/linear-span semantics, residuals, exact scalar parsing and confined lattice research calls. |
| `lattice/model.py`, `lattice/operators.py` | Keep physical matrix/action and parity semantics. No change here. | Independent column action remains the physical reference; do not insert another JW string into an already graded input. |
| `realization/lattice_program.py`, `lattice_research.py`, construction-principle/program retention | Reuse research selection, calculation, records and feedback; add no parallel symbolic history. | Qualify actual retained output and subsequent reads, then actual lattice proposer use. |
| `realization/symbolic_input.py` | Retire as universal research ingress. A finite-Hamiltonian conversion is at most an optional adapter for a calculation needing it. | Preserve candidate association, physical coefficient conditions and any historical-reader dependency; do not port its fixed field into the physical contract. |
| `realization/symbolic_program.py` | Retire duplicate live orchestration and the symbolic-owned numerical entry. Keep necessary completed-result reading until its consumers are cut over. | Request fidelity is fixed here; binary receiving remains open. Trace `read_check`, `reopen_run`, `lattice_research_resources`, `read_decomposition` and all retained tool references. Replacement reuses existing research/check owners. |
| `backends/symbolic.py` | Retire fixed-field research production/encoding, preserving genuinely shared consumers and required old-result decoding. | `pauli_count` still calls `pauli_reference`; `dense_reference` and symbolic result readers call `read_scalar`. Do not delete this file wholesale. |
| `SymbolicScalars.jl` | Do not extend a public fixed-field universe by adding more special fields. Retire that producer with its dependent symbolic kernels. | Recover useful domain/restriction reasoning through established general mathematical tools; completed source-bound results retain their original bytes and meaning. |
| `SymbolicParameters.jl` | Affine elimination/feasibility is valid mathematics; no automatic promotion into a new framework. | Prefer existing libraries. Keep code only while a named continuing consumer justifies it; retire exclusive ordering machinery with its producer. |
| `SymbolicOperators.jl` | Keep useful mathematical ideas; contract the duplicate public finite algebra, full-matrix transformations and narrowly encoded checks. | General expansion/checking already has an owner. New parameter solving or transformations need a real construction question and their own assumption/residual qualification. |
| `SymbolicPaulis.jl` | Stop developing complete character spectra as a default construction objective. | Preserve any actual numerical consumer through the shared Pauli primitive. Integration-only `projected_paths` requires separate mathematical disposition and must not be silently labelled a general effective-Hamiltonian tool. |
| `SymbolicQuadratics.jl` | Retire the dedicated full quadratic-spectrum feature from the research roadmap and live producer when its consumers close. | JW applies to interacting models and does not justify retaining this specialized solver. A future genuinely quadratic calculation can use an established library when needed. |
| `PauliAlgebra.jl`, `pauli_reference_driver.jl`, `backends.symbolic.pauli_reference` | Keep the existing explicitly selected numerical qualification consumer. | Preserve Pauli phases, signed dependencies and interval-counter controls. This is not permission to make complete spectral enumeration compulsory. |
| `dense_reference.py`, numerical precision controls | Numerical ownership remains separate. Review removal of its symbolic-specific `decomposition` coupling with that owner. | Preserve complete physical reconstruction, double precision and Hermiticity improvements; do not revert numerical fixes along with symbolic features. |
| DSH `symbolic-study` manifest/profile, `dshworker.py`, bundle launch/worker/policy and exclusive tests | Retire the duplicate live program surface after the reader/consumer cut. | Remove flags, schema entries and exclusive tests together; keep normal lattice/numerical launch, context separation and completed evidence readable. |
| Phase PRDs, ADR and qualification reports | Preserve historical decisions and original results; remove their active-roadmap authority. | The maintained design and roadmap state the current direction. Historical tests are not evidence of general construction yield. |

Paths in this table are relative to `prototype/autotqft/`, `prototype/jl/src/`
or the named integration surface as appropriate. This is a semantic disposition,
not a claim that every listed deletion is already qualified. In particular,
remaining native-code removal must not absorb unrelated integration changes.

## Implemented and tested increment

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

This confirms finite expression semantics and actual confined tool access.
It does not yet provide a reverse fermion-word interface, family-size theorem,
microscopic TQFT conclusion, autonomous tool-selection result, measured research
yield, a new full-chain E2E result or full symbolic-program retirement.

The remaining native producer now refuses unconsumed request fields and extra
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
rewritten. Historical-reader contraction must expose that scope defect rather
than transfer the label as a current complete-request guarantee. The three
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
inventories and scientific-reference checks pass. The complete native G0/G1
and real role qualification remain the next accepting-source checks.

A further audit fixes generic symbolic pivot overclaiming in the public Python
linear kernel. Equivalent parameterized local matrices and coefficient spellings
expand identically. A parameterized linear solve needing rank strata remains
unresolved; independent specializations demonstrate the different nullities at
the degenerate and ordinary points. This is not a fixed coefficient-field
restriction, nor a general parameter solver. General derivations use established
libraries through confined calculations with explicit conditions.

The physical coupling-condition lesson from integration is preserved in the
research design: formal algebra, physical domains and chosen specializations
remain distinct. Removing its narrow adapter does not remove physical model
conditions or make incomplete substitutions valid. No category interface,
lattice contract, numerical exposure policy or scientific-admission rule changes.

## Remaining execution order

1. Qualify the combined cut through the ordinary development gate and real
   role composition; formally receive it in the full-chain closeout branch.
2. Exercise actual lattice-selected mathematical construction and later method
   reuse, including exact and interacting mechanisms. Retain useful failures
   and measure actual construction progress, not tool inventory growth.
3. Run the complete category/candidate/check/numerical/comparison/feedback chain
   at the qualified source. If open research ends before a candidate, retain
   that outcome and separately exercise the remaining boundaries with an
   honestly labelled calibration.
4. Update the maintained design from actual obstacles and qualified results;
   prepare a scoped publication after those accepting-source checks.
