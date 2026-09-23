# Measured modular data and conditional TQFT comparison

This numerical work starts from merged PR #65, `6426df9b`. It extends the
existing target-aware comparison owner to consume measured S, relative twists
and S-derived dimensions together. It introduces no eigensolver, physical
operation, scheduler or evidence-binding layer. Full autonomous extraction and
consequential numerical refinement remain separate release obligations.

## Contributor review and scope

Remote branch inspection confirms Hu's origin contribution `56a64531`, his
fork's numerical branch `8b42e385`, and Xiao's origin contribution `1c09ca95`.
The fork's default main is a different, older project branch, not a numerical
update. The selected sources are unchanged from the previous numerical review.

Hu's `ModularAlignment.jl` distinguishes original overlaps, phase/label
alignment, Lowdin and polar outputs. His honeycomb reference retains both
vacuum branches and prohibits choosing a twist by theory proximity. Xiao's
`dmrg_calculateT.jl` distinguishes the physical ket action, its inverse-twist
word, full matrix and diagonal fit; his executed partial T result does not
become a completed benchmark. These distinctions are adopted. The consumer
does not import their model-specific schedules, permissive conjugation search,
matrix repair or walltime stopping policies.

`compare_quantity(quantity="modular_data")` reads an existing extracted S or
`U*S^-1` decomposition. One explicit target-index correspondence applies to
S, relative twists and dimensions. Generator directions are supplied physical
interpretation hypotheses, not selected by matching the target. The consumer
keeps every vacuum branch, all source diagnostics and complete complex
discrepancies. It transforms the exact target for an inverse convention;
measured finite matrices are unchanged. Missing correspondence/directions,
wrong rank and unextracted two-cut S remain unresolved. Supported exact public
encodings include retained strict-V4 rationals and current algebraic data.

An optional discrepancy tolerance is not a state or observable error estimate.
The conditional ratios `d_a=S_va/S_vv` and `D=1/S_vv` retain complex finite
errors and share the S measurement's uncertainty. They are not additional
independent measurements. A close conditional branch does not identify the
vacuum, chirality, complete ground span, physical operation or thermodynamic
phase. This increment has no target input on the numerical measurement side.

## Qualification evidence

The initial ten focused tests pass. Algebra/convention controls use actual
public predictions for toric, Fibonacci, Ising and non-self-dual C4 data, with
candidate counts two, three and four, joint label changes, arbitrary state
phases, forward/inverse generators and a non-first target vacuum. Negative
controls cover identical magnitudes with wrong chirality, wrong label order,
missing directions, finite nonorthogonality/leakage, complex dimension errors,
zero/tiny denominators, mismatched rank and unsupported physical interpretation.

Actual small ED and native TeNPy MPS controls measure MES/three-cut S and a
generator projection, then pass through text-only numerical history, target
comparison, reopening and proposer feedback. The later consumers prohibit new
solves and state loads. These rank-one controls qualify composition, not a
topological phase; nontrivial data are tested separately.

Original Hu honeycomb MPS measurements `m0011` and `m0016` are compared through
a real retained category's public interpretation and the public comparison and
feedback writers. All four label-hypothesis comparisons reopen. Independent
direct-entry phase arithmetic agrees within `2e-14`, and 32 original numerical
and category files remain unchanged. No state is loaded or solved. For `m0016`,
the two twist discrepancies are about `0.0046422` and `1.9997267`; original
leakage and unresolved modular interpretation remain. This is a developer
consumer qualification, not a new autonomous research result.

Two initial test failures are retained: the first exposed the missing legacy
public rational decoder, now fixed; the second used an unsupported two-factor
MPS control, corrected to four factors without changing production DMRG.
Broader affected checks and an actual comparison role are the next validation
stages, not results asserted by this initial record.

## Scientific review and lifecycle

The production increment stays in one existing comparison owner. Its purpose
is to make existing measurements usable in the category-to-lattice feedback
chain, not to obtain a favorable answer for this model. Generalization tests
vary the mathematical assumptions; actual ED/MPS and original Hu readers test
the runtime chain. A successful source-model replay alone would not qualify
the wider scope. Existing extraction, precision and research evidence is reused.

Evidence and scripts are under `WORK/numerical-modular-consumer-u9l6dke2`.
The existing qualified numerical environment is reused with four threads.
Original scientific states, source studies and exact category remain read-only;
no new retained state archives or expanded source copies are created. Final
receiving, temporary-input disposition and outstanding dependencies will be
recorded here when this work unit closes. Publication is separate.
