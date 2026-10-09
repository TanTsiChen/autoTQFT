# Independent physical-condition contract publication

The publication starts at main `0499f0a964` and qualifies implementation
`9e38cf3c6`. It separates the lattice definition/input responsibility from
unpublished numerical and full-chain reconstruction. No solver, execution
policy, category semantics or phase-admission rule is received by this change.

## Scientific and implementation boundary

A Hamiltonian alone does not say whether a proposed physical question imposes
a filling, magnetization, component population or parity. The candidate now
retains an optional structured declaration beside H. Absence remains
unspecified; `charges: []` explicitly imposes no restriction. A solver's chosen
symmetry block does not supply the missing physical premise.

One operation, `autotqft.lattice.numerical_input.prepare_numerical_study`,
transports the original H and its conditions through one identifier mapping.
It returns ordinary `model` and `physical_conditions` values, without a solver
plan, target category or research-session identity. The existing H-only
normalizer moves to this lattice owner; its callers are migrated, with no
compatibility wrapper. The numerical frozen-source manifest follows the move.

The condition interpreter resolves sums of explicitly named finite diagonal
local operators, exact rational targets and supported modular charges. Local
charges use zero winding; boundary transport still acts on H. A fractional
finite target is not rounded. Cell filling and factor filling must be expressed
explicitly. This finite interpreter neither enumerates a many-body basis nor
establishes conservation, nonempty support, a gap or a phase. Its supported
profile does not restrict the general lattice proposal language.

The existing proposal writer, Worker and retained reader preserve the supplied
declaration, including recovery and its original artifact binding. Numerical
input preparation resolves a selected finite instance; an incompatible seed
size does not invalidate a model-family declaration. An old H-only Study join
refuses a restricted candidate before numerical submission or comparison,
instead of silently dropping the physical question. A capable numerical
consumer must use the joint operation. Receiving the reconstructed numerical
operations and ordinary-file research host remains a separate publication.

## Validation on the independent publication head

| Check | Result and scope |
| --- | --- |
| Physical conditions, existing input normalization, proposal authoring/feedback, study handoffs and numerical execution | 236 tests pass, no skips; 64.0 seconds in the selected environment. |
| Existing low-energy and reference-study consumers | 42 tests pass, no skips; 4.6 seconds. These exercise callers of the moved normalizer. |
| Actual retained category inputs | Both complete pointed fermionic inputs from the prior receiving study pass public task preparation, Worker proposal, original-category reopening and recovery. No mocked category reader, new proof or LLM invocation. |
| Complete two-dimensional action/control spectrum | A 2-by-2 spinless hopping control has 16 full-space states and four states at explicit particle number one. All 16 exact action columns are unchanged by transport. The ground energies are -16 and -8 respectively; losing the restriction would answer a different question. |
| Excluded-layer control | Joint preparation and charge resolution work with theory, numerical, execution and research-host imports unavailable. Reapplying the neutral mapping is unchanged. |

The physical-condition regressions include 3-by-3, 3-by-4 and 4-by-3 spin
geometries, equivalent magnetization/occupation definitions, incompatible
finite targets, component fermions, truncated bosons, fixed zero versus parity,
operator-reference errors and a boundary action that does not conserve the
declared charge. That last input retains its full H action; the interpreter
does not silently replace it by a projection.

Recovery retains the complete original proposal bytes. Changed physical
conditions fail the existing evidence binding. The two original category
directories are unchanged. Temporary control tasks are removed after checks;
no retained numerical state archive, environment or producer database is copied.

These are actual operation/consumer controls, not an autonomous agent E2E or
evidence for realizing either supplied category. Prior live research retains
its own source and scientific scope. The separate PR requires independent
review; publication alone does not complete the lattice reconstruction or
numerical release.

## Review repair and live authoring qualification

PR #165's independent review found two actual gaps in the original qualification:
definition-invalid submissions did not retain their physical conditions, and
the isolated role could not read the condition grammar linked by its skill.
The separate six-model numerical campaign begins with already structured H and
conditions. It does not exercise upstream authoring, failed-submission repair
or isolated grammar discovery. Its passes cannot establish those properties.

The shared cause was incomplete treatment of the supplied physical question
across the candidate's lifetime. Retaining conditions only inside a successful
`proposal.json` omitted failed versions and made draft replacement consequential.
Following the consumers also exposed a selected-history omission: model/source
context alone did not include the physical conditions of cited versions or
their failed predecessors. Directly citing the newly retained condition resource
also failed in that importer until its dependency handling was updated.
Malformed condition documents, including the JSON literal `null`, now retain an
explicit failed attempt rather than becoming absent scope or disappearing before
version creation.

Implementation `ed18b1576` freezes original condition bytes with the other
revision inputs before interpretation. The existing record/resource bindings
carry them through original reads, checkpoint recovery, independent-check and
numerical-comparison feedback, and selected construction-history reuse. Feedback
exposes the exact predecessor resource for explicit reuse. Later omission still
means unspecified scope; it does not silently inherit an earlier restriction.
Existing archives are not rewritten, and an old failed record cannot recover
an unretained question from an overwritten draft.

The [short physical-condition definition](../design/lattice-physical-conditions.md)
is the grammar owner and is supplied as `inputs/physical-conditions.md` in
prepared lattice tasks. The numerical design links that definition rather than
duplicating it. No complete numerical manual, numerical policy or category
acceptance responsibility is added to the lattice role. This repair adds no
new workflow, artifact registry or implicit condition inference.

### Validation

All following executable checks used `ed18b1576`; the report/status follow-up
does not change their source.

| Check | Result and limitation |
| --- | --- |
| Physical conditions, normalization, proposal/feedback/recovery, construction history, execution, low-energy and reference-study modules | 324 tests pass, no skips, about 70 seconds. Includes seven new regression methods and an extended interrupted-publication control. |
| Independent-check role and actual category-to-task consumers | 40 additional tests pass in their qualified environments. The numerical environment lacks the optional exact based-ring identity runtime; five identity assertions there correctly encountered `not_computed`. The complete 23-test category consumer module passes in the configured theory environment. No producer change was needed. |
| Native DSH role composition and recovery | Seven selected checks pass, about 37 seconds: original session/cursor and lost-acknowledgement recovery, interrupted proposal/response recovery, independent-check repair, comparison feedback and isolated lattice authoring. Unselected PDF and unrelated controls were not rerun. |
| TypeScript build | Passes against the existing qualified dependency installation. |
| Live isolated lattice authoring | `gpt-6-astra`, reasoning effort `max`; completed in about 317 seconds, 46 tool calls, two revisions and two responses. Original category input is read without construction or verification replay. |
| Original live-result consumers | Public proposal reopening, checkpoint recovery and construction-history import pass without changing the original run. All 64 action columns match an independent formula implementation exactly after binary64 conversion. |

The live role receives a 3-by-2 periodic square spinless-fermion model with
nonuniform complex hopping, onsite terms and a density interaction on one
explicit pair. Each local space is `|0>, |1>`, with explicit grading. The input
contains a deliberate undefined creation-operator reference. The physical
question is one particle per three cells, expressed through the extents.
The prompt supplies the scientific question and a bounded repair exercise,
not the condition JSON grammar or a claimed TQFT realization.

The retained tool sequence establishes that the agent:

1. Reads the exposed condition definition and authors the size-dependent scope.
2. Submits the unchanged defective H, retains `definition_invalid` and records
   a revise decision against its actual feedback.
3. Replaces the editable condition draft with an unrestricted scratch question,
   then repairs only the undefined operator reference.
4. Submits a direct successor using the original failed version's condition
   resource. The two versions have identical condition and source bindings.
5. Reads the retained result and ends the bounded episode, explicitly leaving
   phase and unperformed physical checks unestablished.

The agent makes two recoverable navigation mistakes: `keys_only` on a text
resource and a nonexistent nested JSON key. Both remain in the original error
history; the supplied tool diagnostics let it continue without intervention.
These do not become proposal or phase rejections.

Independent post-run checks resolve total number two on the six-site instance
and verify the same declared expression at shapes 3-by-3 and 4-by-3, yielding
three and four respectively. This is expression evaluation, not computation
of larger disordered instances. The full six-site space has dimension 64;
the declared number-two sector has dimension 15 and is invariant under the
actual H action. The full-space and restricted ground energies are approximately
`-12.044503902852057` and `-9.785006983855187`. This difference illustrates why
losing the physical question would change the answer. The action comparison
uses an independent source-formula implementation, not another call to the
normalizer.

This is a targeted live authoring/repair and consumer qualification, not an
unconstrained discovery episode, six-model numerical rerun, phase determination
or numerical reconstruction release. Further independent PR review remains
separate from these implementation checks.
