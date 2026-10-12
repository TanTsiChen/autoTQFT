# Local diagonal physical conditions: contract and consumer receiving

Base: `609b608ef6b71979b01dfe86d4c5d47359b58562`.
This is the lattice/full-chain contract unit for
[issue #257](https://github.com/TanTsiChen/autoTQFT/issues/257), for independent
and numerical-owner review. It does not close that issue or qualify the
constrained kagome benchmark.

## Scientific change and boundary

The previous declaration can fix a sum over every site assigned a named local
space. It cannot distinguish that global question from one equation on each
local cluster of sites. On four spins, two separately half-filled pairs have
four product states; global half filling has six. Replacing the local question
by the global one changes the physical Hilbert space.

The extension adds an optional existing `domain` to a charge declaration. Its
`sum` then binds local operators to domain members using the already supported
`[space, operator, member]` syntax. Each retained occurrence imposes its own
equation. Existing global declarations keep their meaning. Both forms use one
exact equation resolver and the existing numerical charge tables.

See [the grammar](../design/lattice-physical-conditions.md) for repeated,
overlapping, periodic-alias and open-boundary semantics. No new geometry
language, projector system, scheduler, scientific decision policy or numerical
algorithm is added. The interpreter does not enumerate a basis. It does not
claim that H conserves the declaration or that the allowed space is nonempty.
Those are numerical questions, and the existing consumer checks remain active.

Blind transport renames domains, members, operators, record values and fields
together with H. Targets retain their occurrence context. Original condition
bytes remain part of the selected candidate. The ordinary-file host can deliver
the neutral declaration without target-category data or a new session protocol.

## Validation and limits

The 133 distinct selected tests pass across:

- `autotqft.lattice.physical_conditions_test`
- `autotqft.lattice.numerical_input_test`
- `autotqft.numerical.physical_conditions_test`
- `autotqft.realization.research_host_test`
- `autotqft.realization.lattice_program_test`

The launcher preflight control initially lacked the required built launcher
and local runtime environment. After building the unchanged TypeScript sources
and supplying `AUTOTQFT_PYTHON`/`AUTOTQFT_WORK`, its three role subcases pass.
Other selected tests passed in the combined run; no assertion was weakened or
skipped. The role's readable-grammar test now executes both global and local
examples against their actual defined models.

New controls cover global versus local support, redundant and overlapping
equations, exact rational spin units, modular charge, empty intersections,
periodic member aliases, open-boundary omissions, an explicitly empty domain,
nonuniform targets, explicit records, fields and neutral cold-JSON transport.
Wrong members/spaces, off-diagonal operators and Boolean targets are rejected.
A submitted candidate reaches the ordinary numerical input with its local
conditions intact; this host test is scripted transport, not a live-agent study.

The actual numerical controls use 2 by 2 and 2 by 3 periodic two-level models,
both spin and spinless fermion. Horizontal hopping and vertical density
coupling preserve one particle per horizontal pair. The constrained dimensions
are four and eight inside ambient spaces of 16 and 64. Independent tensor-product
and Jordan-Wigner matrices agree with the existing matrix-free sector action
and spectrum within `2e-14`; ground-ray residuals in the full physical space
are below `3e-14`. Saved/reloaded states preserve their original product indices;
single-physical-site entropy agrees with a direct dense contraction to 13
decimal places. These are finite input/consumer controls, not topological evidence.

A Hamiltonian that conserves global number but violates the local conditions
is rejected by the existing sector consumer. Mutually incompatible conditions
produce an empty-sector refusal. Neither case silently computes P H P.

## Numerical-owner receiving

Review the declaration semantics and actual resolved tables first. The numerical
implementation files are unchanged; additions under `numerical/` are consumer
tests. Do not adopt a global-sector or unconstrained approximation for an
unsupported local question.

Remaining issue #257 duties are separate: qualify the actual kagome bow-tie and
hexagon instance, test its physical embedding and representative measurements,
and measure basis-construction time/memory for nontrivial overlapping constraints.
The existing simultaneous-charge API alone does not establish scalable basis
construction or constrained-MPS support. Once that receiving is complete, the
benchmark can enter autonomous research with generic instructions and conclusions
limited to its measured evidence.

No live-agent run, full numerical release qualification, large-system experiment,
or new reference-data store was needed for this contract unit. Site/runtime
settings, credentials, state arrays and raw logs remain outside the publication.

## Current-main integration

The independently reviewed contract at `6435b09c3` is integrated with main
`f28bf5630` before receiving the separate numerical deliveries #267 and #271.
Only the task ledger and checkpoint conflicted: main's ledger prefix is kept
and the two original contract events are replayed through the committed writer.
The contract implementation and tests remain identical to the reviewed head;
the already merged geometry, entropy and modular operations remain identical
to main. All 133 selected contract, authoring and numerical-consumer tests pass
without skips on the combined tree, including actual two-dimensional spin and
fermion actions and the ordinary-file host handoff. The unchanged DSH sources
build successfully. This does not rerun the separate live-agent study or qualify
a larger constrained phase calculation.
