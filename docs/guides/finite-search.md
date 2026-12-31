# Finite searches and enumeration

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Run the selected finite problem with its original mathematical and resource assumptions.

<details>
<summary><strong>Run a finite study within its original scope</strong></summary>

## Running claim-scoped science

Before invoking a flat `prototype/*.py` or non-live Julia driver:

1. identify its named claim in a test, ADR, task, or dated report;
2. verify its source lifecycle and transitive source closure;
3. freeze exact inputs, output root, commit/tree, runtime, and expected terminal
   artifact;
4. distinguish a control from a real scientific observation; and
5. choose the applicable validation level under the
   [governance contract](../REPOSITORY_GOVERNANCE.md#gate-applicability-contract),
   including the changed proposition's known dependencies.

Claim-selected checks remain directly executable; they do not need another
machine-readable selector. From `prototype/`, use the configured Python for
the applicable test: `db_schema_test.py` for data contracts,
`trace_form_independent_test.py` for independent trace-form qualification,
`negative_test.py` for axiom perturbations, `metamorphic_test.py` for
relabel/gauge/conjugation controls, and `rung0_differential.py` for the
Python/Julia based-ring differential. DSH changes use
`./scripts/dsh_bundle_vitest.sh` from the repository root. These examples are
not an exhaustive dependency list or an instruction to run them all on every
push; the selected claim determines the complete affected checks.

Do not infer a current command from a historical README paragraph. Git and
dated reports preserve old execution recipes; they are not necessarily
supported now.

For a selected AnyonWiki shipped-F/R candidate, use
`prototype/export_spec.py <ring-id> <fresh-spec.json> <cat-id>` with explicit
source identifiers. The exporter refuses existing outputs and guarded repository
scientific state before reading the source. Both N-only and numeric-category
inputs use the same output boundary. Its high-precision recognizer proposes exact algebraic
values; it does not prove equality with the decimal source. An N-only export
or any unrecognized F/R entry is not a complete category. For complete supplied
specs, the native `prototype/jl/verify_batch.jl <spec-dir> <fresh-verdicts.json>
--write-once` checks every input with the existing exact classifier. The input
directory must contain only the selected specs, not manifests or old outputs.
Use the configured Julia project, fresh external outputs and the same
known-long admission rules. A classifier result alone is not current search
retention, category identity or an external-source-error claim.

To compare a finite multiplicity-free based-ring window with the configured
AnyonWiki source, use the current released `rings/` tree and a new external
report:

```sh
"$AUTOTQFT_PYTHON" -B prototype/enum_reconcile.py rings 1 4 \
  --output <fresh-external-report.json>
```

The tool checks the released canon and independently reconstructs the source's
complete canonical keys. The rank interval must be nonempty, positive and
covered by that canon. Source duplicates and both mismatch directions remain
in the report; a mismatch returns exit 1. Invalid inputs and operational failures
do not publish a successful comparison. It never rewrites the historical
`prototype/fixtures/enumerator_reconciliation.json`. Matching N sets is not
complete F/R reproduction or category equivalence.

Current external work uses source-native occurrence accounting and the
claim-selected exact modular-datum comparison. Numerical diagnostics share
`prototype/db_numeric_categories.py`: `run_corpus(root)` accounts for every
source record and S block, while `verlinde_N(S)` only proposes an integer
tensor at its declared tolerance. The duplicate calibration writer and old
S/T-to-`spec@v1`/expected-sidecar CLI are retired; their original results and
producing source remain historical evidence, not current search inputs.
Complete search candidates use
`autotqft.backends.category_execution` and original category records. Do not
substitute a T fingerprint for an exact S/T comparison or category equivalence.

The old automatic corpus export/chunk/retry/aggregate/round-trip campaign and
its historical classification-tag interpreter are retired as one protocol.
Revision `762995f1` preserves that campaign and its qualified controls; old
reports and completed databases are unchanged. Its comparison meant exact
derived T versus admitted rational candidates, not exact decimal-source
identity, S, or category equivalence. Replaying that historical report requires
its producing source, not a permanent compatibility layer on current main.

</details>

<details>
<summary><strong>Enumerate and compare based rings</strong></summary>

## Finite based-ring enumeration and canon

To check the complete retained rank-1--7 canon from the repository root:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -B -m autotqft.search.rings canon-validate
```

This read-only command checks every recorded member and its based-ring
mathematics; it does not launch Julia, enumerate new rings, resume a campaign
or require the historical source/runtime. Its 115-ring result is N-only
finite coverage, not complete categories. `canon-build` and `canon-promote`
are separate writer operations, not alternatives for reading or repairing the
original canon, and require the corresponding publication authority.

The multiplicity-free L0 enumerator uses one Python command,
`python -m autotqft.search.rings` with `PYTHONPATH=prototype` and the configured
exact Julia environment. Set `JULIA_VERIFY_PROJECT` to the running source's
`prototype/jl` directory (keep reusing the qualified package depot); the plan
records that source's Project/Manifest, not another worktree's configuration.
Its `run` action uses the qualified incremental
associativity/partial-canonical kernel. The separate `run-incremental-v3` and
older `run-partial-v2` commands are retired, not compatibility aliases; old
candidate attempts use their producing Git revision (`9fdcc73c` retains the
last dual-profile implementation). `run` takes a positive rank, fresh external
root and `--code-snapshot`, with
optional `--prefix-depth` and `--operational-max-new-subtrees`. A positive
subtree limit leaves all other units pending; zero disables it. Set
`JULIA_NUM_THREADS` for disjoint-subtree concurrency (default one); the selected
runtime is recorded in each new plan. The child excludes external-source inputs
and uses `JULIA_LOAD_PATH=@:@stdlib`. `replay` freshly executes every subtree;
`status` checks saved units without computing new ones. Resuming an attempt
requires its bound source/runtime, while completed canon reads do not require
today's implementation hashes. The same command retains `build`, `validate` and the
`canon-*` release/read actions; no forwarding Julia campaign or separate test
fixture command remains. Apply the heavy-run rules before a real large window.

For a fresh scientific comparison across execution environments, use
`compare-replay <original-complete-campaign-root> --code-snapshot <current-clean-commit>`
from the current frozen source. It reuses the existing partition/subtree
executor and computes the **entire** recorded workload, including empty
subtrees; it does not skip prior results. The mathematical cover must agree,
but source/runtime and execution-envelope identities may differ. The JSON
report on stdout includes the new attempt, complete leaf/counter equality and
any differing subtree IDs. It does not write into the original root, grant
exhaustion/release authority or broaden resume. `plan_id` remains the complete
attempt-document identity; no additional hash protocol is introduced. A
partial campaign or a failed comparison computation remains a nonresult.
Original v1 plans without runtime metadata remain eligible for this full
read-only comparison, not for continuation under the new implementation.

The frozen category cohorts use one current command:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -m autotqft.search.bounded_scalar \
  --rank 2 run --output-dir <fresh-output-outside-repo>
```

`--rank 2` selects all three released rank-one/two rings; `3` all four rank-three
rings and `4` all ten rank-four rings. This selects a frozen target, not an
operational rank cap or census claim. Rank3/rank4 are known-long routes: follow
the [safe-copy, observation and admission rules](execution/transfer.md#safe-copy-rule) before running them.
Use `validate <result-file>` instead of `run --output-dir ...` for a completed
result. Reading checks its recorded evidence, never equality with current code.
For an interrupted run only, add `--prior-dir <unfinished-output>` to a fresh
`run`. Recovery imports complete ring producer closures under the same inputs,
selected producer/control sources and runtime, then freshly verifies them.
Incomplete rings are recomputed; partial algebra and verifier state are not
resumed. New rings share one proposer/verifier process pair. The cohort-v1 and
rank-four-resume-v2 protocols are retired; their producing revisions remain in
Git, and their completed outputs are not rewritten for this command. The older
intent/batch/terminal attempt protocol likewise uses its qualified pre-cut
reader at `ad96207a`. Current attempts retain `request.json` and one original
complete batch; no separate terminal graph is needed. Do not feed old protocol
outputs to the new unfinished-run recovery path or rewrite them to fit it.

For an explicit finite scalar F-domain request, the existing Python entrypoint
`autotqft.search.scalar_attempt.supervise_scalar_fusion(..., full_domain=True)`
defaults to the full-ideal atlas. Select `coverage_method="main_slice"` to
request the witnessed main-slice plus all pivot-zero strata method. Both use
the same archive-before-verification chain. Every returned point is retained;
an unclosed cover returns no coverage certificate and proves neither emptiness
nor exhaustion. A full-atlas fallback is a new explicit request, preserving
the preceding batch, not an invisible retry or a current-code lock on old data.
Actual object verification, C8 replay and any quotient remain separate calls.
The new route's qualification status is recorded in the execution-owner report.

The optional direct R tool takes mathematical input:
`autotqft.completion.scalar.propose_scalar_braiding(nf_reference, nf_bytes, ...)`.
It accepts complete exact scalar N/F, not a proof execution or research record.
Use `prepare_scalar_braiding` with the same two inputs when separating request
preparation from execution. Input bytes remain original; output is an untrusted
complete return, not a validity or coverage claim. Direct callers can verify
complete returned N/F/R with the independent category operation, or reuse a
proved N/F parent through its explicit product boundary.

The optional archived-attempt workflow binds the original positive F proof
separately in its attempt record. Each archived verification exposes
`.category_record`; summaries retain those complete original bytes.
C8 takes `category_records_by_proposal_id` for every counted point and the
original NF record bytes in `domain_evidence_by_id` beside the mathematical
domain. The candidate names that proof as `fusion_parent_record`.
These are proof premises, not additional solver inputs.

`execute_scalar_braiding_global_quotient(coverage_groups)` consumes exactly the
positive pair union in its C8 evidence. `terminal_braiding_partition` takes
explicit `(original_subject_reference, CategoryRecord)` NF pairs, the positive
coverage groups, empty-locus evidence, and any joint quotient. It accounts for
these supplied parents only; neither function needs a second family registry.
Current ordinary returns can be read without proof or research owners.
Older receipt-bearing solver/attempt formats remain at their producing revision;
completed original evidence is not rewritten or admitted into unfinished-run
resume. This is an optional tool migration, not a required agent research path.

</details>
