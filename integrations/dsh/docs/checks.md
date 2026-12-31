# Test the integration

[autoTQFT on DeepSeek Harness](../README.md) · [Documentation](../../../docs/README.md)

## Interactive end-to-end test

`e2e/dsh_e2e.py` exercises selected category programs through the browser.
The executable `PLAN` defines each request and its expected outcome, including
method research, revision and reuse controls. For each selected entry it:

1. starts the web surface in its own tmux session `autotqft-dsh-e2e-<program>-<unique suffix>` with
   `compute` and `progress` windows;
2. opens the printed URL in Chromium through Playwright and behaves like an
   operator: checks the workspace, preset, and model labels, types the
   request into the composer, sends it, and clicks `Allow once` whenever the
   approval panel asks for a validation;
3. waits for the worker ledger to show the expected typed outcome
   (`verifier_positive_identity_terminal` for `finite-symmetry`, `extension`,
   and the corresponding free-exploration controls; complete verification for
   `stacking` and `gauging`, with identity reported separately; `unsupported`
   for the proposal-only programs), for
   the model to stop, and for the typed outcome to be visible in the
   assistant transcript; a model that goes idle without the outcome fails
   the program fast;
4. reopens the actual evidence through the public category-input reader,
   requiring an identity only for entries that claim one; keeps screenshots,
   the worker ledger and the outputs needed by subsequent entries, and
5. closes the browser and its own tmux/worker processes. Stopped original runs
   remain readable by later entries; the driver removes its `runs/` directory
   after the complete chain unless `--keep` was selected.

For a live check of two programs, start at the repository root after
[building the integration](running.md#operate). Use a Python environment
with Playwright and Chromium installed.

```sh
source .autotqft/env.local
test -x "${AUTOTQFT_DSH_BIN:?Set AUTOTQFT_DSH_BIN to the pinned dsh executable}"
python integrations/dsh/e2e/dsh_e2e.py --model "${MODEL_ID:?Set MODEL_ID}" --effort high --route relay-openai \
  --programs finite-symmetry,stacking
```

Use `--headed --slow-ms 50` to watch the browser and `--report-root DIR`
to select a fresh report directory. Omitting `--programs` runs the default
plan and spends additional model calls.

The `gauging` entry needs an original-gauge D(A4) parent and is opt-in:
select `--programs gauging --retained-roots <parent-directory>`, where that
directory contains the original retained roots. Supplied roots
are read in place and are never removed by the driver. The scoped operation
checks the selected parent's complete data; a name or matching fusion ring
does not establish eligibility. Other research can use supplied categories
or method-development without this construction. A positive complete proof
with unknown identity remains usable input, without proving novelty or a
physical TQFT realization.

The report root must be fresh and separate from every supplied input. Its
default is `$AUTOTQFT_WORK/dsh-runs/e2e-reports/<timestamp>-<unique suffix>`.
It holds `e2e-report.json`, `screenshots/<ordinal>-<program>/*.png`, and
`ledgers/<ordinal>-<program>.json`. Original run outputs and server logs are
under `runs/`; no retained-proof copies or method transfers are made. To reuse
an earlier kept report, supply its parent directories as inputs and choose a
new report output. The test is claim-scoped and runs outside the
ordinary gate because it spends real model calls and verifier CPU.

## Checks

Start at the repository root after [building the bundle](running.md#operate).
The Vitest suite uses scripted models and real local processes, including a
matrix-free solve when recovering an interrupted Study. Select an
environment with real double-precision PETSc and SLEPc for
`AUTOTQFT_PYTHON`. Run the [solver check without `HOME`](../../../docs/guides/environments/numerics.md#iterative-exact-diagonalization)
to test MPI initialization under the Worker's environment restrictions.

The proposal review and recovery tests skip PDF images if `PyMuPDF` is
unavailable. To include these tests, install the [PDF dependencies](../../../docs/guides/model-search/resuming.md#calculation-environment)
in a dedicated environment with `-c requirements.txt` to preserve the
project's version pins.

```sh
source .autotqft/env.local
test -x "${AUTOTQFT_DSH_BIN:?Set AUTOTQFT_DSH_BIN to the pinned dsh executable}"
"$AUTOTQFT_DSH_BIN" --version
(cd integrations/dsh && pnpm --version)
./scripts/dsh_bundle_vitest.sh
```

[Development checks](../../../docs/guides/testing.md#development-gate-and-domain-checks)
select different suites. The default check exercises a subset of the Worker
tests. Use `--theory-regressions` for the full Worker suite. The
`--fullchain` selection includes the operator, yield and allocation tests.
Vitest is a separate integration check. See the
[test selection script](../../../scripts/prepush_suites.sh) for the exact commands.

To exercise these components individually, choose the relevant command below.

```sh
(cd prototype && "$AUTOTQFT_PYTHON" -B -m unittest autotqft.dshworker_test)
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -B -m autotqft.backends.proposal_test
(cd prototype && "$AUTOTQFT_PYTHON" -B autotqft/search/presented_test.py)
(cd prototype && "$AUTOTQFT_PYTHON" -B -m unittest autotqft.search.programs.method_development_test)
(cd prototype && "$AUTOTQFT_PYTHON" -B autotqft/evidence/finite_symmetry_test.py)
(cd prototype && "$AUTOTQFT_PYTHON" -B autotqft/realization/operator_program_test.py)
"$AUTOTQFT_PYTHON" -B scripts/dsh_yield_report_test.py
"$AUTOTQFT_PYTHON" -B scripts/dsh_allocation_controller_test.py
```

To inspect existing research runs, use the reporting tools.

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" scripts/dsh_yield_report.py "$AUTOTQFT_WORK/dsh-runs"    # yield by the whole method label
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" scripts/dsh_allocation_controller.py --program finite-symmetry "$AUTOTQFT_WORK/dsh-runs"   # allocation per ADR 0051 D3
```

The host and agent do not decide validity or grant release authority. They
invoke the qualified scientific owners and report their original evidence;
host completion, complete verification, identity and product release remain
separate claims.

---

[autoTQFT on DeepSeek Harness](../README.md)
