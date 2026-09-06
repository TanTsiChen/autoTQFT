# Theory prototype guide

`prototype/` contains both the small live scientific vertical and a much larger
claim-scoped research corpus. This distinction is essential: physical location
under `prototype/` does not make a file part of the current architecture.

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

`autotqft.backends` supplies exact-runtime observation. It does not own a
scientific proposition or a generic process framework.

| Package | Responsibility |
|---|---|
| `autotqft.search` | method-labelled candidates and finite-symmetry constructors |
| `autotqft.completion` | complete-coordinate accounting and exact materialization |
| `autotqft.verification` | complete-spec validation, exact verification, receipts |
| `autotqft.identity` | exact based-ring/gauge/SP2 identity |
| `autotqft.evidence` | canonical bytes, references, atomic retention, reopen |
| `autotqft.backends` | exact-runtime observation boundary |

The current complete finite-symmetry entrypoint is
`autotqft.evidence.finite_symmetry.run_real`; `reopen` validates its public
result. A method-labelled candidate contributes only proposal provenance. The
retained output is accepted only after complete exact `N/F/R`, qualified exact
verification, identity computation, root-last publication, and public reopen.

`autotqft.search.pointed_quadratic` shares one exact finite-abelian
implementation between the frozen V4 controls and a 64-point `Z/2 x Z/4`
pre-S2 constructor domain. One designated `Z/2 x Z/4` development control and
one nontrivial automorphism-orbit mate are qualified through the common
vertical; the exact parameter audit finds 30 orbits, but the profile is not a
supported campaign family and no full SP2 partition has run.

`autotqft.search.finite_symmetry_campaign` is the single claim-scoped owner for
a fixed supported family denominator. It delegates every member to the public
entrypoint above and adds only a frozen plan, conservative whole-member
continuation inside the identical incomplete campaign, and a root-last SP2
partition.

## Exact Julia boundary

The live scalar closure is intentionally small:

- `jl/scalar_closed_driver.jl`
- `jl/scalar_identity_driver.jl`
- `jl/src/ScalarSpec.jl`
- `jl/src/ClosedScalar.jl`
- `jl/src/ScalarIdentity.jl`
- the selected shared exact/identity substrate listed in
  [the architecture](../docs/ARCHITECTURE.md)

Other Julia files in this directory are claim-scoped experiments,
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

### Exact SDP ground-energy evidence candidate

An authority-free claim-scoped candidate lane for exact sum-of-Hermitian-squares
lower bounds on finite lattice Hamiltonians: `exact_real_field_candidate.py`
supplies exact ordered real fields (`QQ` and real quadratic towers);
`pauli_hamiltonian_candidate.py` defines one exact finite Hamiltonian subject
over a declared field with an optional `lattice_numerics` model binding;
`fermion_hamiltonian_candidate.py` compiles spinless fermions losslessly by
Jordan--Wigner; `sdp_ground_energy_candidate.py` compiles a solver-neutral
Hermitian Pauli SOHS relaxation in a declared scope (global or fixed U(1)
particle number) and independently replays exact certificates;
`sdp_numerical_backend_candidate.py` is the optional untrusted numerical
proposer (`requirements-sdp-solver.txt`); and
`lattice_numerics_energy_bound_bridge_candidate.py` consumes the shared
model/run configuration and emits the result in the `lattice_numerics`
`artifact-base-v1` envelope, with an ED-style timing/result sidecar.
Use the [common run command](../docs/INSTALL_AND_OPERATE.md#sos-common-stage)
and [SOS skill](../.claude/skills/sos-lattice-energy/SKILL.md) for new models.
`sos_dmrg_comparison_candidate.py` is the experiment comparing the certified
bounds with TeNPy DMRG on the example lattice models; it needs the solver and
TeNPy environment, while `sos_dmrg_comparison_models_test.py` reconstructs the
example operators from the `lattice_numerics` contract tables in the pinned
environment alone. All carry false authorities, and their suites are G2 focused
suites outside the static G0/G1 push inventory. See
[the design note](../docs/design/sdp-ground-energy-evidence-candidate.md) and
replay with:

```sh
"$AUTOTQFT_PYTHON" prototype/exact_real_field_candidate_test.py
"$AUTOTQFT_PYTHON" prototype/pauli_hamiltonian_candidate_test.py
"$AUTOTQFT_PYTHON" prototype/fermion_hamiltonian_candidate_test.py
"$AUTOTQFT_PYTHON" prototype/sdp_ground_energy_candidate_test.py
"$AUTOTQFT_PYTHON" prototype/lattice_numerics_energy_bound_bridge_candidate_test.py
"$AUTOTQFT_PYTHON" prototype/sos_dmrg_comparison_models_test.py
```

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

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.backends.julia_process_test
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.finite_symmetry_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.braided_ty_v4_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_quadratic_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_proposer_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_calibration_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_experiment_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.finite_symmetry_campaign_test
```

Run the structural gates from the repository root:

```sh
"$AUTOTQFT_PYTHON" -B scripts/source_lifecycle_inventory.py --check
"$AUTOTQFT_PYTHON" -B scripts/development_gate_entry_inventory.py --check
"$AUTOTQFT_PYTHON" -B scripts/validation_gate_policy.py --check
./scripts/prepush_suites.sh
```

Use the exact Julia project for a focused kernel test:

```sh
julia --project=prototype/jl prototype/jl/scalar_identity_test.jl
```

The command that proves a particular claim is named by its owning test,
report, or gate; there is no implicit “run every prototype file” contract.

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

Generated and retained scientific artifacts are content-addressed evidence,
not source files. Do not edit them to match refactored code. A changed
implementation must either reproduce the same exact bytes under its claim or
produce a new scoped result with explicit lineage.

Likewise, an interrupted prefix, progress event, model response, solver log,
or resume checkpoint has no standalone scientific authority. Only the owning
claim validator can promote a terminal artifact.
