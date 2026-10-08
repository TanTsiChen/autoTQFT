# Physical research conditions: full-chain receiving review

## Decision and scope

Accept the proposed scientific separation for the next lattice-to-numerical
handoff. A Hamiltonian and a statement of the physical problem are both needed
when research fixes particle number, filling, component populations,
magnetization or parity. Explicitly declaring such a restriction differs from
choosing a symmetry block as a computational shortcut. The sender's identity
alone does not establish that distinction.

Keep `lattice-model@v2` as the operator definition. Carry physical conditions
alongside it as ordinary data using its existing operator references and scalar
expressions. No new Hamiltonian grammar, universal study object, method mode,
category envelope or execution controller is needed. An analytical calculation
of H need not invent a physical charge restriction to use the model.

This review independently checks the delivered implementation and its use with
the received ED core. It does **not** import the numerical owner's working tree,
install the two new modules on this branch, complete lattice proposer submission,
qualify autonomous joint research, or receive the remaining DMRG reconstruction.
The implementation and actual consumer cutover remain one bounded next unit.

## Reviewed source and actual gap

The numerical owner's `numerical-physical-conditions-handoff-2026-10-07.md`
delivers a working-source increment over `b8d3b43fc`. Its qualification records
40 source hashes; all matched the working source before and after the focused
checks. The report hash is
`5befb4aee2408beb713ce8a36d4cc81c082e0ba654e25649f24d5b605258878b`.
The two proposed public modules are:

| Module | Delivered SHA-256 |
| --- | --- |
| `lattice/physical_conditions.py` | `770ec227098a2da22973280f93f2d1fe55b6a9af4cb89acf7ec64543fcc6d0c1` |
| `lattice/numerical_input.py` | `8dde8f62542e0cda46bccb440097fab4c61d9b477ee9d3af7be0d0c29e0c1c44` |

The full-chain consumer baseline is `594f99c6`. Its actual limitations are:

- `proposal.prepare_proposal`, `lattice.products.read_candidate` and hosted
  `lattice_program.submit` preserve the selected model and source declaration,
  without a separate mechanically defined physical charge condition.
- `study_handoff.selected_proposal` and the retained proposal reader normalize
  only H. Separately supplied prose may still use the original operator or
  parameter names. A source narrative is not additional Hamiltonian semantics.
- The old `study_history` join checks H identity. That is insufficient to
  establish identical physical scope after adding fixed-charge conditions.
  Existing observations remain reusable evidence with their original scope;
  changing a condition must not relabel them as results for the new problem.
- The [ordinary-file host](fullchain-independent-ed-host-2026-10-07.md) can
  deliver selected files without a Study/plan record. Its qualified receiving
  control was unrestricted. It does not establish this new constrained handoff.

The fix belongs at physical input and its actual consumers, not in a numerical
agent's attempt to infer filling from a parameter named N, an initial MPS, or a
model name. Nor should it recreate the old workflow to carry one small value.

## Scientific and implementation boundaries

| Responsibility | Owner and boundary |
| --- | --- |
| H, local spaces, operators, ordering and boundary maps | Existing lattice contract and interpreter. A chemical potential is part of H, not a declaration of fixed particle number. |
| Physical research scope | Lattice research states explicit conditions alongside its selected H. `charges: []` means no imposed charge restriction; omitted historical conditions mean unspecified scope, not fixed zero or automatically unrestricted. |
| Mechanical condition interpretation | The delivered lattice module resolves named local sums and finite targets. It reuses scalar expressions; it does not inspect category data, enumerate a many-body basis, project H or classify phases. |
| Target-free transfer | H and conditions use one identifier substitution. Render explanatory text from the transferred data. General research questions remain separately selected text without target answers. |
| Numerical operations | Hamiltonian sector/MPO operations check conservation; sector/state construction checks existence and actual charge. Additional computational blocks retain their coverage obligations. |
| Numerical research and evidence | Select compatible sizes, methods, parameters within the delegated domain, states and precision. Preserve actual conditions, finite geometry and state support with observations. |
| Comparison and lattice feedback | Compare the scoped original observations with conditional target predictions. Changes of filling or physical scope are explicit research changes; they are not solver tuning or automatic phase rejection. |

The small profile covers finite rational diagonal local charges, simultaneous
sums and modular integer charges. Its sums run over factors assigned the named
local spaces. It does not claim arbitrary support-dependent or non-diagonal
constraints, an infinite local Hilbert space, or a general constraint algebra.
These are explicit representation limits, not proof that a proposed physical
problem is invalid. Extend an operation when actual research requires it.

The example N = density times the product of extents means density per unit
cell. It must not silently become density per site, orbital, or flux quantum.
The expression is reevaluated for each finite instance. An incompatible size
does not authorize rounding, changing the filling, or rejecting the phase.
The supplied `validate_conditions` checks a finite instance; do not promote its
finite-size refusal into a claim that the Hamiltonian family is invalid.

Conservation is a premise of this sector profile. A number condition applied to
a pairing Hamiltonian must not silently replace H by P H P. Conversely, parity
may still be conserved. The existing numerical operation owns that check.

E1(N) - E0(N) is a separation inside the declared physical charge sector.
Identifying a low-energy manifold may require more states in that sector.
Charge-addition/removal comparisons and the unrestricted ground state require
different evidence. Neither a ground-space count nor a gap changes its
denominator merely because it is returned to target comparison.

## Independent validation

The delivered `lattice.numerical_input_test` and
`lattice.physical_conditions_test` pass all **21 tests** in the existing
qualified numerical runtime. They cover identifier transport, exact filling,
simultaneous and half-integer charges, fixed zero versus no restriction,
nonconserving pairing versus parity, independent persisted input and actual
native ED/TeNPy consumers. This is a focused consumer check, not DMRG release
qualification or a fresh agent campaign.

Four additional controls load **only the two delivered lattice modules** against
the full-chain baseline's interpreter and received numerical core. Imports of
the old realization workflow, Worker, C, TeNPy and QuSpin are forbidden in these
controls. An interacting spinless-fermion chain has hopping, onsite coefficient
3 and nearest-neighbor density interaction 1/11. Physical filling is one third
per cell. Ordinary JSON round-tripping and repeated transport preserve it.

| H | Sites / N | Full / fixed-N dimension | Fixed-N ground energy | Unrestricted ground energy |
| --- | --- | --- | --- | --- |
| Real hopping -3/5 | 3 / 1 | 8 / 3 | 2.1514718625761455 | 0 |
| Real hopping -3/5 | 6 / 2 | 64 / 15 | 4.181485023373466 | 0 |
| Complex hopping -3/5 + i/7 | 3 / 1 | 8 / 3 | 2.12775214157293 | 0 |
| Complex hopping -3/5 + i/7 | 6 / 2 | 64 / 15 | 4.130361755437007 | 0 |

Native SLEPc results agree with the independently interpreted dense reference
within 4.45e-15 in energy; residual norms are below 6.90e-11. The final controls
request one state at three sites and two at six sites. An initial probe requested
two in the three-dimensional block and received one; its assertion incorrectly
assumed a complete return. Those failed logs are retained. No solver behavior,
tolerance or coverage claim was changed to pass this input-boundary check.
The final request/return counts are explicit, and no topology or gap is claimed.
An unused N parameter never creates a restriction in the empty-charge control.

Evidence is under `WORK/fullchain-physical-conditions-review-20261007-slb8j4q1`:
source hashes, focused logs, the independent probe, four small physical inputs
and numerical summaries. No runtime, proof archive or state arrays were copied.

## Next receiving unit

1. Receive the two lattice-owned operations and their actual callers as a
   coherent change. Retarget the existing H-only normalizer rather than keeping
   duplicate implementations. The H-only operation remains useful for operator
   consumers; it is not the complete constrained-research handoff.
2. Let lattice proposer deliver explicit physical conditions with the selected
   candidate/problem. Preserve their original association through selection,
   interruption, continuation and feedback using ordinary existing file
   ownership. Do not insert conditions into category data, solver mode or C.
3. Pass H and conditions through the joint transport once. Give numerical
   research only that physical input and selected general guidance. Keep
   original-name prose and target predictions on their appropriate sides.
4. Preserve the actual finite conditions and computational coverage in returned
   observations. Reuse original results without confusing fixed-N, another N,
   and unrestricted research. A legacy record without conditions remains usable
   at its recorded scope; it is not silently upgraded.
5. Qualify a small actual lattice proposer -> numerical research -> comparison
   -> lattice feedback run. Include a fixed-filling problem whose unrestricted
   ground differs, a subsequent compatible size and an unrestricted control.
   Inspect actual input, selected sector, report and consequential feedback.
   This completes the missing agent handoff; another large topology campaign
   or DMRG acceptance is not its prerequisite.

The review accepts the semantic direction and finds no blocking defect in the
tested delivered operations. Runtime receiving and the autonomous control
remain explicitly outstanding. The shared design change belongs to full-chain
and lattice input; numerical methods retains solver and measurement ownership.
