# Scientific packages

The Python packages under `autotqft/` can be used directly. Choose an
entry point by the data you have. The [first calculations](../docs/INSTALL_AND_OPERATE.md#first-calculations)
show how to run a small example in each environment.



| Input | Entry point |
| --- | --- |
| A construction problem or complete category data | [Theory operations](#live-scientific-path) and [exact Julia kernels](jl/README.md) |
| A verified category | [Physical interpretation](#physical-interpretation) |
| A Hamiltonian or family of models | [Lattice specification](../docs/design/lattice-model-v2-release.md) and [physical conditions](../docs/design/lattice-physical-conditions.md) |
| A finite system or retained numerical states | [Numerical operations](autotqft/numerical/README.md) |
| A model proposal and independent assessment | [Model proposals and comparison](../docs/LATTICE_MODELS.md) |
| A command with resource requirements | [Execution](autotqft/execution/README.md) |

The rest of this guide covers theory. The [architecture](../docs/ARCHITECTURE.md)
maps the research systems to the source tree. [Status](../STATUS.md)
records the scope of each calculation.

<details>
<summary><strong>Construction and verification of a category</strong></summary>

## Live scientific path

Current theory-side production ownership is under `autotqft/`; the following
is the complete-category acceptance path, not every possible research call:

```text
complete supplied/generated N/F or N/F/R
  -> autotqft.verification
  -> autotqft.evidence

optional methods: autotqft.search / autotqft.completion
optional claims: autotqft.identity
physical interpretation of a retained proof: autotqft.evidence.tqft
```

`autotqft.backends` supplies selected exact arithmetic, native process adapters
and runtime observation. These do not themselves grant scientific authority.

The [published reconstruction](../docs/reports/theory-p1r-owner-handoff-2026-09-30.md#published-theory-reconstruction-unit-closeout--2026-10-08)
concludes the agreed cutovers at their declared scientific/consumer scope.
The [plan](../docs/design/theory-development-execution-plan.md#framework-mainline-reconstruction-study)
remains design and qualification guidance, not a new implementation queue or
a mandate for a second prototype stack. Complete supplied data need no solver;
identity and conditional interpretation are not validity prerequisites.

| Package | Responsibility |
|---|---|
| `autotqft.search` | candidate execution, method-labelled inputs, structured constructors and confined experimental methods |
| `autotqft.completion` | complete-coordinate accounting and exact materialization |
| `autotqft.verification` | complete-spec validation and exact mathematical checks, including optional bounded-batch callers |
| `autotqft.identity` | exact based-ring/scalar SP2 and scoped matrix witnesses, comparisons and partitions |
| `autotqft.evidence` | canonical bytes, references, atomic retention, reopen |
| `autotqft.backends` | shared exact arithmetic and native execution boundary |

The structured research CLI is
`python -m autotqft.search.execution parameter.json fresh-proof-directory`.
It resolves the parameter through the mathematical operations and retains one
complete `CATEGORY.json` record, including negative or operational outcomes.
Successful construction may add optional original information beside that proof;
there is no candidate envelope, second result archive or required identity step.
Plain complete data uses `verification.category.verify` for mathematics or
`evidence.category verify INPUT OUTPUT --scope NF|NFR` for file IO and retention.
The old `closed_object` CLI is removed, not forwarded. Both scalar
and multiplicity matrix inputs retain their exact N/F or N/F/R proof scope.
Unknown identity does not invalidate a complete positive proof or prove
distinctness. Research provenance and optional identity remain separate.
`evidence.finite_symmetry` only reads needed original compact archives; it
does not write new ones or backfill missing complete-proof attachments. This
is not database migration or resume. See the
[public handoff contract](../docs/design/category-proposal-input.md).

For a supplied complete exact cyclic near-group source,
`autotqft.completion.cyclic_near_group.complete` emits unverified full matrix
N/F. `verification.category` and `backends.category_execution.verify_record`
check and retain it with mathematical `group_orders/pairing/a/b/c` source data;
the constructor's old artifact packaging does not enter the verifier.
`identity.cyclic_near_group` reads the proved source and finite orbit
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
the existing [generated-method interface](../docs/guides/category-search.md#generated-category-method-research).
Its complete N/F and N/F/R profiles both accept scalar or genuine-multiplicity
coordinates. Selected parents expose `spec` and available recorded splitting
bases, coefficient coordinates and near-group sources; absence is not filled
by reconstruction. These auxiliary inputs are not certified just by being
recorded. Authorized experiments can revise methods and return research
reports, but every new category crosses the same complete acceptance path.

</details>

<details>
<summary><strong>Physical interpretation of verified data</strong></summary>

## Physical interpretation

After [verifying a presentation](../docs/guides/categories.md#verify-a-complete-presentation),
use [`autotqft.evidence.tqft`](autotqft/evidence/tqft.py) to read the proof
and request the calculation.

- `qualify(root)` reports mathematical conclusions and a separate
  `physical` decision about the supplied braiding. N/F alone can support
  a state-sum calculation. Direct classification requires R.
- `qualify_spin(root, extension_root, fermion=..., embedding=...)` uses
  an explicitly selected modular extension and its relation to the parent.
  Keep the extension and the spin and parity sectors with the result.

[Qualification](autotqft/verification/qualification.py) and the existing
[profile-based calculations](autotqft/verification/tqft.py) have different
inputs. The [refinement guide](../docs/design/categorical-refinement-profiles.md)
explains when to use each. A proof of coherence stands independently of a
physical interpretation.

</details>

<details>
<summary><strong>Interfacing with Julia</strong></summary>

## Exact Julia boundary

Python owns qualified rational, pointed-phase and common quadratic scalar
verification/identity domains. Other domains, explicit identity deadlines and
selected independent assurance retain native execution. Python prepares the
canonical N/source/Aut(N) context for every native identity and scalar-refinement
call; Julia retains the exact F/R and refinement kernels. The Julia scalar core is:

- `jl/category_verify.jl` (complete NF/NFR or conditional R; scalar/matrix)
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

</details>

<details>
<summary><strong>Evidence for individual claims</strong></summary>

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

</details>

<details>
<summary><strong>Setup and focused checks</strong></summary>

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
AUTOTQFT_TEST_NATIVE_OBJECT_VERIFY=1 "$AUTOTQFT_PYTHON" -B -m unittest autotqft.search.presented_test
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

</details>

<details>
<summary><strong>Development rules and research artifacts</strong></summary>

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

</details>
