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
