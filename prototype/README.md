# Theory prototype guide

`prototype/` contains the stage-owned scientific path and claim-specific
mathematics, independent checks and research controls. Lifecycle describes
integration scope, not scientific importance or a deletion list. Physical
location alone does not establish ownership or whether a source is obsolete.

Current status and priorities are owned by [STATUS.md](../STATUS.md) and the
[roadmap](../docs/ROADMAP.md). This page owns only the source map and local
development entrypoints.

## Live scientific path

All new theory-side production ownership is under `autotqft/`:

```text
autotqft.search
  -> autotqft.completion
  -> autotqft.verification
  -> autotqft.identity
  -> autotqft.evidence
```

`autotqft.backends` supplies selected exact arithmetic, native process adapters
and runtime observation. These do not themselves grant scientific authority.

| Package | Responsibility |
|---|---|
| `autotqft.search` | method-labelled candidates, structured constructors and confined experimental methods |
| `autotqft.completion` | complete-coordinate accounting and exact materialization |
| `autotqft.verification` | complete-spec validation, exact verification, receipts |
| `autotqft.identity` | exact based-ring/scalar SP2 and scoped matrix witnesses, comparisons and partitions |
| `autotqft.evidence` | canonical bytes, references, atomic retention, reopen |
| `autotqft.backends` | shared exact arithmetic and native execution boundary |

The shared structured-construction entrypoint is
`autotqft.evidence.finite_symmetry.run_real`; `reopen` validates its public
result. A method-labelled candidate contributes only proposal provenance. The
retained category requires complete exact N/F or N/F/R at its requested profile,
qualified verification, root-last retention and public reopen. Unknown identity
does not invalidate a complete proof, but cannot count as proved distinctness.
The current owner supports scalar and multiplicity matrix inputs; the selected
braided distinct-identity terminal additionally needs complete N/F/R and its
qualified identity result.
Its optional `verification_output_directory` retains the whole exact proof
through the same closed-object writer, independently of later identity
success. The worker supplies that destination by default. A complete positive
proof can supply category input independently of identity, but cannot establish
distinctness or recreate a missing candidate/construction join. This is not
general resume. See the [public handoff contract](../docs/design/category-proposal-input.md).

For a supplied complete exact cyclic near-group source,
`autotqft.completion.cyclic_near_group.complete` emits unverified full matrix
N/F. Ordinary `verification.closed_object` verifies and retains it with the
source; `identity.cyclic_near_group` reads the proved source and finite orbit
or partitions an explicit selection. There is no second near-group archive.
Its fusion-only scoped identity is not scalar SP2 or unrestricted GL. See the
[operator commands](../docs/INSTALL_AND_OPERATE.md) and
[consumer qualification](../docs/reports/cyclic-matrix-public-consumer-2026-09-08.md).
This is also the fresh Z5 route. Old near-group archives supply their original
`verification` child; obsolete outer/Z5 workflow readers use their producing
Git revision, not a second current verification module. General C7
and selected partitions remain distinct from the Corollary-5 source identity.

`autotqft.search.pointed_quadratic` shares one exact finite-abelian
implementation across the V4, `Z/2 x Z/4` and `Z/3 x Z/3` profiles. All 123
complete parameter outputs are qualified; selected nontrivial inputs traverse
the ordinary verification/identity/retention vertical. Parameter-orbit and SP2
coverage remain separate claims; see [status](../STATUS.md) for each scope.

The closed two-family terminal campaign is retired without a replacement
aggregate or continuation wrapper. Its complete V4 and TY-V4 results remain
at their original data/producing-source boundary. Current selection uses the
common finite-symmetry worker, constructors and retained-category bridge.

`autotqft.search.quantum_group` owns the A1 and fixed odd-metaplectic
`so(5)_2` parameter routes. `autotqft.completion.quantum_group` materializes
their exact formulas through the shared Julia process adapter, returning the
complete `spec@v3` directly. Completion checks its shape and selected fusion
domain once; producer flags and duplicate coverage reports are not proof.
The fixed SO(5) point is not a general metaplectic solver. Both use ordinary complete
verification, identity and retained reads; no family label supplies validity.

For complete supplied data or constructions beyond the built-in menu, use
the existing [generated-method interface](../docs/INSTALL_AND_OPERATE.md#generated-category-method-research).
Its complete N/F and N/F/R profiles both accept scalar or genuine-multiplicity
coordinates. Selected parents expose `spec` and available recorded splitting
bases, coefficient coordinates and near-group sources; absence is not filled
by reconstruction. These auxiliary inputs are not certified just by being
recorded. Authorized experiments can revise methods and return research
reports, but every new category crosses the same complete acceptance path.

## Exact Julia boundary

Python owns qualified rational, pointed-phase and common quadratic scalar
verification/identity domains. Other domains, explicit identity deadlines and
selected independent assurance retain native execution. Python prepares the
canonical N/source/Aut(N) context for every native identity and scalar-refinement
call; Julia retains the exact F/R and refinement kernels. The Julia scalar core is:

- `jl/scientific_local_verification_driver.jl` (selected scalar mode)
- `jl/scalar_identity_driver.jl`
- `jl/src/SpecIO.jl` (shared scalar/matrix bytes, exact values and proposal writers)
- `jl/src/ClosedScalar.jl`
- `jl/src/ScalarIdentity.jl`
- the selected shared exact/identity substrate listed in
  [the architecture](../docs/ARCHITECTURE.md)

The shared quantum-group materializer uses:

- `jl/quantum_group_generate.jl` (A1 and fixed SO(5)2 entry modes)
- `jl/src/A1WZW.jl`
- `jl/src/OddMetaplecticSO5.jl`

The shared closed-object executor also owns the general/matrix `Verify.jl`
kernel and its coefficient-field substrate; see the architecture for that
complete closure. The near-group generator uses checked complete normal-gauge
formulas, not the retired literal Cuntz expansion, for supplied finite-abelian
sources. Other Julia files in this directory are claim-scoped experiments,
qualification/replay implementations, or historical scientific surfaces. They
must not be imported into the live closure merely because they already exist.
See [the Julia guide](jl/README.md).

## Claim-scoped corpus

The flat `prototype/*.py` tree and most `prototype/jl/*.jl` files preserve
bounded experiments, mutation controls, independent replays, and milestone
claims. They are not a second live framework and are not compatibility APIs.

Every executable source is classified in
`../scripts/source_lifecycle_inventory.csv` as one of:

- `live-core`
- `claim-scoped`
- `historical`
- `retire`

The inventory check rejects unclassified sources, flat live owners, live
dependencies on non-live source, live `sys.path` mutation, and cross-stage
private calls. Retirement still requires scientific/source-binding review;
classification is not permission for bulk deletion.

## Local environment

From the repository root, load the machine-local environment before running
project commands:

```sh
source .autotqft/env.local
export PYTHONPATH=prototype
```

The environment file is local configuration and must not be committed. See
[Install and operate](../docs/INSTALL_AND_OPERATE.md) for setup.

## Focused checks

Run active Python tests as modules so package imports match real use:

These tests cover finite mathematics and shared transport/complete-category
consumers. Fixed aggregate launchers and closed S1 accounting/readers are
retired; the original experiment remains readable at its producing source.
These tests do not launch a model or establish new-category yield.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.backends.julia_process_test
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.finite_symmetry_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.quantum_group_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.braided_ty_v4_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_quadratic_test
"$AUTOTQFT_PYTHON" -B -m autotqft.backends.proposal_test
```

Run the structural gates from the repository root:

```sh
"$AUTOTQFT_PYTHON" -B scripts/source_lifecycle_inventory.py --check
./scripts/prepush_suites.sh
```

Use the exact Julia project for a focused kernel test:

```sh
julia --project=prototype/jl prototype/jl/scalar_identity_test.jl
```

These are test entrypoints, not a quick-start command bundle. Some run complete
native construction/proof controls and have known-long histories; choose the
affected test and follow the frozen-source/monitoring policy before launch.
The command that proves a claim is named by its owner; there is no implicit
“run every prototype file” contract.

## Scientific development rules

1. Add a new live responsibility to the existing stage that owns it. Create a
   new stage only for a genuinely different scientific boundary.
2. Keep public stage interfaces small. Do not call another stage's private
   helper or add a predecessor wrapper.
3. Keep proposal, completion, verification, identity/equivalence, evidence,
   admission, release, and novelty as separate claims.
4. Require complete exact data for every claimed profile. Partial data remain
   proposal or diagnostic material.
5. Compare performance changes on a frozen workload and require an unchanged
   exact scientific projection.
6. Put progress inside the expensive phase. A process watcher cannot make an
   opaque symbolic call scientifically observable.
7. Keep resume local to independently closed work units under identical
   inputs and code/runtime bindings. Never apply attempt resume to a completed
   database or retained result.
8. Run known long tests from frozen safe copies, normally in visible `tmux`
   sessions, so the main worktree remains available for development.

## Artifact boundary

Completed scientific results and their bound evidence are not source files.
Do not edit or remint them to match refactored code. Maintained readers check
the original declared evidence, not equality with today's implementation.
Qualify a replacement on complete mathematical outputs, claim scope and actual
consumers; require byte equality where bytes are the contract, not for every
implementation change. Needed packaging conversions are explicit and one-time,
preserving original data and their scientific mapping.

Likewise, an interrupted prefix, progress event, model response, solver log,
or resume checkpoint has no standalone scientific authority. Only the owning
claim validator can promote a terminal artifact.
