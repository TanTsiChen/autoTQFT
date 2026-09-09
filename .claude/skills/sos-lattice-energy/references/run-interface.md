# Common model/run interface

These paths are relative to the autoTQFT SOS checkout. The maintained command
and example are in `docs/INSTALL_AND_OPERATE.md`, section “SOS common stage”.
The scientific contract is `docs/design/sdp-ground-energy-evidence-candidate.md`.
The original four-model measurements are in
`docs/reports/sos-four-model-precision-2026-09-06.md`; later integration
measurements are in `docs/reports/sos-common-run-integration-2026-09-07.md`.
Read measurements as instance-specific evidence, not universal runtimes.

The existing `lattice_numerics` resolver owns Markdown source normalization.
SOS consumes its unchanged common run-config v2 under an external storage
root, with normalized paths `lattice_numerics/work/<model>/<ed|dmrg>/<run>/`.
It verifies the model.md plus directly cited lattice_contract/*.md bundle
hash. Prepare one explicit exact operator and scope for all solvers:

- `<run>/inputs/exact_hamiltonian.json`: `exact-pauli-hamiltonian@v2-candidate`;
  build with `pauli_hamiltonian_candidate.make_hamiltonian`, or a reviewed
  model constructor. Use exact rationals/declared fields, not JSON floats.
  Fermions first use the existing lossless Jordan--Wigner compiler.
- `<run>/inputs/energy_scope.json`: `sdp_ground_energy_candidate.global_scope()`
  or `u1_sector_scope(h, N)`. Do not silently substitute a global scope.
- Existing `model_source` and `run.toml` are inputs, not rewritten by SOS.
  Snapshot binding records provenance; it does not validate prose-to-operator
  translation. Review that translation and compare independent term assembly
  when adapting a new model.

```sh
PYTHONPATH=prototype "$SOS_PYTHON" -B -m lattice_numerics_energy_bound_bridge_candidate \
  --root "$SOS_STORAGE_ROOT" --config "$LATTICE_RUN/run.toml" --plan-only
PYTHONPATH=prototype "$SOS_PYTHON" -B -m lattice_numerics_energy_bound_bridge_candidate \
  --root "$SOS_STORAGE_ROOT" --config "$LATTICE_RUN/run.toml" \
  --reference "$LATTICE_RUN/outputs/low_energy_spectrum.json"
```

`--levels auto` is the default. `--plan-only` checks inputs and reports method
selection without constructing a relaxation or creating outputs. Selection
budgets default to complete particle dimension 256, complete Pauli words
262144 and distinct basis words 512. Override deliberately after estimating
cost; never confuse those thresholds with a timeout or accuracy theorem.
`--operator-algebra auto` recognizes the Jordan--Wigner image profile;
explicit `qubit`/`fermion` is available for custom documents.
`--translation-shape LxxLy[xcell]` uses site order
`cell*(x + Lx*y) + sublattice`; exact symmetry checks still apply.
`--levels`, `--solver`, `--solver-tolerance`, `--solver-max-iterations` and
`--denominator-limit` support deliberate experiments. Spectral/complete-particle
methods have no numerical SDP solver; their tolerance means candidate search
width. Do not pass incompatible SDP controls to those methods.

Enable SOS-only execution controls in a fresh configuration:

```toml
[solver.sos_budget]
wall_seconds = 300
attempt_seconds = 120
memory_mib = 2048
threads = 1
max_attempts = 3
```

The same entry accepts `--wall-seconds`, `--attempt-seconds`, `--memory-mib`,
`--threads` and `--max-attempts`; CLI values override TOML without rewriting it.
Pass the same controls to `--plan-only`. These control one sequential SOS
invocation. They do not start ED/DMRG. Defaults and observed-RSS limitations
are documented in the operating instructions. No execution budget is implied
by method-size selection alone.

Budgeted output adds `plan.json` and immutable `attempts/001/`, etc. The common
artifact points to the best attempt's payloads. `result.json` adds `budget`
and `schedule` with cost, retry diagnostics, pending attempts and stop reason.
`BUDGET_EXHAUSTED` and `FAILED` describe the run; previously verified bounds
remain available and keep their own validity. These states exit 1. Preserve
all referenced payloads when retaining a selected artifact.

The reference must be a successful `low-energy-spectrum-v1` artifact with the
same model bundle hash and exactly one each of the `hamiltonian_id` and
`energy_scope` numerical controls, marked `physical_scope`. The minimum
listed energy is an untrusted estimate. Existing artifacts without those
bindings need an explicitly reviewed successor, not in-place edits or an
assumed sector. Reference contents never select or improve the SOS method.

Outputs are `<run>/outputs/sos/energy_bound.json`, four hashed exact payloads,
per-level exact evidence and `result.json`. The envelope is the common
`artifact-base-v1`; `certified-energy-bound-v1` is an experimental SOS type.
The sidecar uses `sos-result-v1` and ED-style timing fields. It records solver
runtime versions, complete method dimensions and explicit overrides.

CLI exit 0 means a certified lower bound was produced and, when a reference
was requested, its difference met the target. Without a reference it does
**not** assert target accuracy. Exit 1 denotes failure/unresolved execution;
exit 2 denotes an unmet or unresolved requested comparison. Read the status
and limitations in the result, not just the exit code. Outputs are fresh and
never overwrite an existing SOS stage; partial attempts are not resumed.

A minimal focused validation after changing the consumer is
`prototype/lattice_numerics_energy_bound_bridge_candidate_test.py`. Execution
control changes also require `prototype/sos_budget_candidate_test.py`, which
checks real process cleanup and the complete small-model retention path.
Method changes also need the automatic-route and actual small-operator
controls in `prototype/sos_dmrg_comparison_candidate_test.py`; its full suite
requires optional TeNPy. Changes to proof acceptance require the complete
exact verifier controls. Do not use the expensive benchmark as the first
syntax or interface test.
