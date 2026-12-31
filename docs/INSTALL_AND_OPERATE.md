# Getting started

<a id="installing-autotqft"></a>

[autoTQFT](../README.md) · [Contents](README.md)

The [agentic framework](SCIENCE_OVERVIEW.md) brings together category construction, exact verification and numerical assessment. Start by running the scientific tools locally. Both examples below work without a language model. To run a research agent, add the [agent environment](#running-agents) for the role you want.

[Install](#first-installation) · [Verify and interpret the semion](#verify-a-category-and-interpret-its-braiding) · [Compare six lattice models](#numerical-testset-1) · [Run an agent](#first-agent-session) · [Operation index](#operation-index)

## Prerequisites

Start with **Git and CPython 3.12**. The [core requirements](../requirements.txt) pin NumPy, SciPy, python-flint, SymPy and the other Python dependencies. Select additional packages by calculation. The scientific examples run without an inference service.

| Task | Install after the core packages | First check |
| --- | --- | --- |
| Small dense ED and entanglement cuts | No additional packages | [Six Testset 1 models](#numerical-testset-1) |
| Exact category and braid calculations | [Julia 1.12.6 and the project dependencies](#exact-category-calculations) | [Semion category](../examples/semion/README.md) |
| Iterative ED | [MPI, PETSc, SLEPc and their Python bindings](#iterative-ed) | [Check the scalar type](guides/environments/numerics.md#iterative-exact-diagonalization) |
| Finite DMRG and MPS measurements | [TeNPy and h5py](#dmrg-with-tenpy) | [Six-site chain](numerics/dmrg.md#run-a-six-site-heisenberg-chain) |
| Agent sessions | [DeepSeek Harness and the autoTQFT integration](#running-agents) plus the scientific tools for the role | [Launch a category search](agents/running.md#start-a-category-search) |

## Supported layout

The default configuration stores generated data next to the checkout.

```text
parent/
  autoTQFT/       Git checkout
  autoTQFT-data/  calculations and retained results
```

Keep `AUTOTQFT_DATA`, `AUTOTQFT_WORK` and the Julia depot outside the
checkout. For large calculations see the [execution guide](guides/execution.md).

## First installation

For a new checkout, run

```sh
git clone https://github.com/TanTsiChen/autoTQFT.git
cd autoTQFT
```

Run the following commands at the repository root. They create a virtual environment and leave any existing local configuration in place.

```sh
python3.12 -m venv .autotqft/venv
.autotqft/venv/bin/python -m pip install -r requirements.txt
test -e .autotqft/env.local || cp .autotqft/env.local.example .autotqft/env.local
```

Review `.autotqft/env.local` and keep this file local to your machine.
The template selects this checkout's `prototype` package through
`PYTHONPATH`, so the documented `python -m autotqft...` commands need no editable
installation. If reusing an older local copy, add
`export PYTHONPATH="${AUTOTQFT_REPO_ROOT}/prototype"` to that ignored file.

Initialize the external data directories and check the core installation.

```sh
source .autotqft/env.local
mkdir -p "$AUTOTQFT_DATA" "$AUTOTQFT_WORK"
"$AUTOTQFT_PYTHON" -B scripts/check_environment.py core
```

After `ENVIRONMENT CORE: PASS`, the [small-lattice example](#numerical-testset-1) is ready to run. In a new shell, run `source .autotqft/env.local` at the repository root. This resets `AUTOTQFT_PYTHON` to the interpreter selected in that file.

### Exact category calculations

Install Julia 1.12.6 as recorded in the [manifest](../prototype/jl/Manifest.toml). The template uses `julia` on your path. For another location, set `JULIA_BIN` to the executable in `.autotqft/env.local` and reload the file. The verifier uses its own [Julia project](../prototype/jl/Project.toml) and a single external depot.

```sh
mkdir -p "$JULIA_DEPOT_PATH" "$AUTOTQFT_WORK/sysimages"
"$JULIA_BIN" --project="$JULIA_VERIFY_PROJECT" \
  -e 'using Pkg; Pkg.instantiate()'
"$AUTOTQFT_PYTHON" -m pip install -r requirements-sat-evidence.txt
"$AUTOTQFT_PYTHON" -B scripts/check_environment.py theory
```

After `ENVIRONMENT THEORY: PASS`, try [exact verification](#verify-a-category-and-interpret-its-braiding) or [derive a braid action](category/quantum-computation.md#derive-an-action-from-a-category). See [theory environments](guides/environments.md#theory-environment-setup) for deployment and optional acceleration.

### DMRG with TeNPy

The [MPS requirements](../requirements-mps.txt) include the core packages, `physics-tenpy==1.1.1` and `h5py==3.16.0`. The distribution `physics-tenpy` provides the Python module `tenpy`. Install it in the interpreter that will run DMRG.

```sh
"$AUTOTQFT_PYTHON" -m pip install -r requirements-mps.txt
"$AUTOTQFT_PYTHON" -c 'import tenpy, h5py; from autotqft.numerical import mps; print(tenpy.__version__, h5py.__version__)'
```

[Run a two-site DMRG sweep on a spin chain](numerics/dmrg.md#run-a-six-site-heisenberg-chain). This example uses TeNPy's finite MPS implementation independently of SLEPc.

### Iterative ED

For larger Hamiltonians, `ed.solve` uses native double-precision PETSc and SLEPc. Choose the scalar type of the Hamiltonian. Real symmetric and complex Hermitian problems use **separate builds and processes**. The [Python binding pins](../requirements-numerical.txt) must match the native libraries.

[Install a compatible solver environment and check MPI](guides/environments/numerics.md#iterative-exact-diagonalization) before running [iterative ED](numerics/solvers.md).

### Running agents

A research session also needs Node.js `^22.19 || >=24`, Corepack, pnpm 11.7.0 on the path, `tmux` and the [pinned DeepSeek Harness CLI](../integrations/dsh/docs/running.md#operate). Install the CLI in its own directory and select its executable.

```sh
npm install --prefix "$AUTOTQFT_WORK/dsh-cli" @deepseek-ai/dsh@0.1.2-rc.1
export AUTOTQFT_DSH_BIN="$AUTOTQFT_WORK/dsh-cli/node_modules/.bin/dsh"
"$AUTOTQFT_DSH_BIN" --version
```

[Build the integration](agents/running.md#build-the-integration), select a [research role](agents/harness.md#choosing-a-role) and configure its model route and credentials locally. A numerical session also needs an execution environment with access to the selected scientific Python interpreter. [Numerical workspace setup](guides/numerical-research.md#ordinary-file-numerical-research) describes the files and compute resources to provide.

## First calculations

Run the examples from the repository root with the local environment loaded.

### Verify a category and interpret its braiding

Two semions fuse to the vacuum. Does the supplied braiding agree with the fusion data, and what would this theory predict on a torus? After [setting up Julia](#exact-category-calculations), verify the data and pass the resulting proof to the TQFT interpreter.

<p align="center">
  <a href="assets/fusion-braiding.png"><img src="assets/fusion-braiding.png" width="455" alt="Fusion, reassociation and braiding of anyons."></a>
</p>

```sh
example=$(mktemp -d "$AUTOTQFT_WORK/semion.XXXXXXXX")
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category verify \
  prototype/fixtures/braid_capability/a1-level-1.json "$example/category" --scope NFR
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.tqft "$example/category" \
  > "$example/report.json" 2> "$example/progress.log"
"$AUTOTQFT_PYTHON" - "$example/report.json" <<'PYTHON'
import json, sys

with open(sys.argv[1]) as source:
    report = json.load(source)
physical = report["physical"]
if physical["status"] != "interpreted":
    raise SystemExit(physical)
data = report["interpretations"][physical["branch"]]["data"]
print(physical["status"], physical["type"])
print("topological spins mod 1:", data["topological_spins_mod_1"])
print("torus ground states:", data["closed_surface_dimensions"][1])
print("central charge mod 8:", data["chiral_central_charge_mod_8"])
PYTHON
```

The verifier reports `PROVED` for the submitted data. The last command prints the interpreter’s physical decision and selected predictions.

```text
interpreted bosonic_unitary_modular
topological spins mod 1: [{'rat': [0, 1]}, {'rat': [1, 4]}]
torus ground states: {'rat': [2, 1]}
central charge mod 8: {'rat': [1, 1]}
```

The entry `[1, 4]` is *h* = 1/4, defined modulo 1. The topological spin of the semion is the phase θ = exp(2π<i>i</i> <i>h</i>) = *i*, acquired under a full 2π rotation. The theory has two ground states on a torus and chiral central charge 1 modulo 8.

[Read the semion matrices](../examples/semion/README.md) · [See how one wrong sign breaks a pentagon](category/verifier.md#worked-example-with-one-wrong-sign) · [Interpret other outcomes](category/interpreter.md#read-the-decision)

<a id="inspect-and-solve-a-small-hamiltonian"></a>

### Numerical Testset 1

Diagonalize six small Hamiltonians on a laptop. Compare the low-energy states of the toric code and Ising model, then use entanglement cuts to extract the toric code modular *S* matrix.

```sh
"$AUTOTQFT_PYTHON" -B examples/testset-1/run.py
```

<p align="center">
  <a href="assets/testset-levels.svg"><img src="assets/testset-levels.svg" width="605" alt="First five relative energies of the toric code and the Ising ferromagnet and paramagnet."></a>
</p>

The toric code and Ising ferromagnet both have several states at or very near the ground-state energy. Can a local spin measurement tell them apart? The script computes the range of the expectation value of *Z* at one site over all normalized states in each low-energy subspace.

```text
Range of the local Z expectation
Toric code         [0.0000000, 0.0000000]
Ising ferromagnet  [-0.9921009, 0.9921009]
```

The spin takes nearly opposite values in two superpositions of the Ising states. In the toric code it has the same expectation value throughout the four-dimensional ground space. The script then estimates the toric code modular *S* matrix from overlaps of minimally entangled states.

[**Read the spectra and modular data**](../examples/testset-1/README.md) · [Compare ED and DMRG on the same lattice](reference/numerics.md#build-the-operator)

## First agent session

With [DeepSeek Harness installed](#running-agents) and a model route configured, [start a small category search](agents/running.md#start-a-category-search). The agent chooses candidates, so the output can differ across runs. Check the verifier’s result for each submission in `validations/`.

To start from a Hamiltonian, [prepare a numerical study](agents/running.md#study-a-hamiltonian). To start from a target, [prepare a model proposal](lattice/search.md#prepare-a-proposal) using the semion proof saved in `$example/category` above.

## Operation index

For a list of functions and commands, see [Reference](REFERENCE.md). Expand a topic below for setup and operating instructions.

<details>
<summary><strong>Installation and testing</strong></summary>

<a id="installation-and-testing"></a>

- [Scientific environments](guides/environments.md)
  <a id="theory-environment-setup"></a>
  <a id="numerical-environment-setup"></a>
  <a id="reuse-and-binary-installation-before-compilation"></a>
  <a id="native-runtime-qualification"></a>
  <a id="environment-profiles"></a>
- [Development checks](guides/testing.md)
  <a id="choosing-test-execution"></a>
  <a id="ordinary-development"></a>
  <a id="environment-and-focused-checks"></a>
  <a id="development-gate-and-domain-checks"></a>
  <a id="theory-reconstruction-development-checks"></a>

</details>

<details>
<summary><strong>Category research</strong></summary>

<a id="category-research"></a>

- [Category construction and verification](guides/categories.md)
  <a id="mathematical-construction-research"></a>
  <a id="verify-a-construction-parameter"></a>
  <a id="verify-a-complete-presentation"></a>
  <a id="optional-category-properties"></a>
- [Interpreting braided categories](guides/interpretation.md)
  <a id="category-level-topological-qualification"></a>
  <a id="spin-sectors-for-a-selected-extension"></a>
- [Verification records and reference data](guides/category-records.md)
  <a id="native-verification-and-coordinates"></a>
  <a id="results-from-generated-methods"></a>
  <a id="local-proposals-and-original-observations"></a>
  <a id="reopen-earlier-finite-symmetry-and-pointed-studies"></a>
  <a id="external-source-comparisons"></a>
  <a id="research-inventory-and-subcategory-queries"></a>
  <a id="check-anyonwiki-source-records"></a>
  <a id="original-z14-sample"></a>
- [Families of fusion categories](guides/constructions.md)
  <a id="scalar-refinements"></a>
  <a id="cyclic-near-group-constructions"></a>
- [Category equivalence](guides/equivalence.md)
  <a id="compare-matrix-presentations"></a>
  <a id="compare-scalar-presentations"></a>
  <a id="partition-a-finite-selection"></a>
  <a id="original-identity-records-and-cyclic-proofs"></a>
  <a id="compare-fusion-presentations-without-a-braiding"></a>
- [Finite searches and enumeration](guides/finite-search.md)
  <a id="running-claim-scoped-science"></a>
  <a id="finite-based-ring-enumeration-and-canon"></a>
- [External checks and research proofs](guides/proofs.md)
  <a id="external-and-formal-lanes"></a>
  <a id="checking-research-proofs"></a>

</details>

<details>
<summary><strong>Lattice models and numerical results</strong></summary>

<a id="lattice-models-and-numerical-results"></a>

- [Lattice models and physical inputs](guides/lattice-models.md)
  <a id="lattice-definition-interpretation"></a>
  <a id="category-input-for-realization-proposals"></a>
  <a id="physical-input-for-numerical-consumers"></a>
  <a id="known-category-realization-reference-study"></a>
  <a id="cyclic-double-construction-review"></a>
- [Proposing lattice models](guides/model-search.md)
  <a id="lattice-proposer-session"></a>
  <a id="research-assignment-preparation"></a>
  <a id="lattice-research-storage-layout"></a>
  <a id="independent-proposal-check-feedback"></a>
  <a id="construction-research-catalogue"></a>
- [Lattice research records](guides/model-records.md)
  <a id="shared-lattice-research-database"></a>
- [Numerical assessment, comparison and feedback](guides/numerical-research/proposals.md)
- [Recover a study or compare frozen results](guides/comparison.md)
  <a id="independent-numerical-session"></a>
  <a id="optional-finite-mps-method"></a>
  <a id="bounded-low-energy-numerical-producer"></a>
  <a id="preview-a-numerical-allocation"></a>
  <a id="persistent-numerical-execution"></a>
  <a id="frozen-target-comparison-and-proposer-feedback"></a>
  <a id="research-episode-inspection-and-numerical-continuation"></a>

</details>

<details>
<summary><strong>Running research agents</strong></summary>

<a id="running-research-agents"></a>

- [Agent setup and model selection](guides/agents.md)
  <a id="deepseek-harness-surface"></a>
  <a id="operator-surface"></a>
  <a id="local-codex-login-for-model-tests"></a>
- [Agentic category research](guides/category-search.md)
  <a id="generated-category-method-research"></a>
  <a id="category-program-handoff"></a>
  <a id="lattice-research-preference-and-selected-methods"></a>
- [Numerical research sessions](guides/numerical-research.md)
  <a id="ordinary-file-numerical-research"></a>
- [Controlling a research session](guides/research-control.md)
  <a id="external-investment-control"></a>
  <a id="deploying-the-next-controlled-inquiry"></a>
  <a id="research-time-allocation"></a>
- [Reviewing and continuing studies](guides/continuation.md)
  <a id="original-inquiry-owner-receiving"></a>
  <a id="continuing-search-receiving"></a>

</details>

<details>
<summary><strong>Computing resources</strong></summary>

<a id="computing-resources"></a>

- [Running and resuming large calculations](guides/execution.md)
  <a id="heavy-computations"></a>
  <a id="direct-theory-research-execution"></a>
  <a id="remote-execution-handoff-for-theory-research"></a>
  <a id="safe-copy-rule"></a>
  <a id="close-completed-work-without-retaining-every-working-copy"></a>
  <a id="export-a-numerical-study-with-selected-states"></a>
  <a id="memory-estimates-and-host-capacity"></a>
  <a id="visible-process-durability"></a>
  <a id="observability-before-launch"></a>
  <a id="minimal-resume-boundary"></a>
  <a id="controlled-concurrency"></a>
  <a id="memory-budget-and-host-safety"></a>

</details>

## Moving or repairing an installation

<details>
<summary>Update the environment after a move</summary>

1. Update `.autotqft/env.local` and recreate external directories.
2. Instantiate and precompile the pinned Julia project again.
3. Discard or rebuild machine-specific sysimages and caches.
4. Rerun `core`, `theory` and the checks for the affected tools.

For a failed check, keep diagnostic output local. See [testing and troubleshooting](guides/testing.md) before making changes to an existing environment.

</details>
