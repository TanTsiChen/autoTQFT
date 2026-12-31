# Verification records and reference data

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Read the evidence for constructed categories and compare it with independent sources. Some older studies require their original software revision.

| Category records | Topics |
| --- | --- |
| **[Read a verification record](#native-verification-and-coordinates)** | Coordinates, generated methods and local proposals |
| <a id="reopen-earlier-finite-symmetry-and-pointed-studies"></a><a id="external-source-comparisons"></a>**[Compare previous results](category-records/comparisons.md)** | Reopen earlier studies and compare with external sources |
| <a id="research-inventory-and-subcategory-queries"></a><a id="check-anyonwiki-source-records"></a><a id="original-z14-sample"></a>**[Query the catalogue](category-records/queries.md)** | Subcategories, AnyonWiki checks and the original Z14 sample |

## Native verification and coordinates

Native complete pentagon and both hexagon checks use the job's
`JULIA_NUM_THREADS` default thread pool. Set it before launching the Python
caller (for example `JULIA_NUM_THREADS=4`); `1` selects serial execution.
Keep serial execution as the ordinary baseline; additional threads are an
explicit job configuration supported by measured workload benefit. The verifier
does not choose a thread count from rank or multiplicity, run an automatic
calibration, or require a performance classifier before accepting an input.
The same environment choice works inside an ordinary PBS job; requesting PBS
CPUs alone does not configure Julia. Keep the pool within the actual allocated
CPU capacity. This is within-category equation-block concurrency, not concurrent
category requests, a distributed verifier or an F/R completion solver.
The small Python scalar specialization remains serial and does not gain a Julia
dependency. Existing qualified tensor/splitting/source proofs remain available.
Only arithmetic with reviewed read-only operands is shared across native workers;
relative number fields whose predicates mutate operands retain serial execution.
Progress reports the actual and requested workers for each affected phase;
runtime records report the default-pool capacity, not a promise of core use.
Neither a worker failure nor unfinished coverage produces a positive proof.
Choose concurrency from measured whole-path elapsed time and aggregate memory:
workers share the complete immutable input but own their column indexes, row
caches and progress counters. Small inputs may be slower with more threads.

Optional
`--splitting-basis`, `--coefficient-coordinates` and `--near-group-source`
pass mathematical inputs to their qualified verifier routes, not cached
verdicts. `--seconds` bounds this verification process including native children;
native internal observations pass unchanged to stderr. Verification and reopening
return zero for PROVED and two for a retained nonpositive
outcome. Construction/backend/I/O exceptions propagate; an operational failure
is not refutation. Neither command is automatic resume.

The retired structured `CandidateExecution` and compact-archive writer are
not current APIs. Needed original compact archives remain readable under their
recorded joins; they may lack runtime/implementation bytes required by a full
standalone proof and cannot be converted by relabelling a receipt. Do not
backfill them from today's runtime or rewrite completed DBs. Known-long
constructors/tests still require a frozen safe copy and monitored `tmux` task.

## Results from generated methods

Complete output from `method-development.run_method` / `apply_method` takes a
different, direct route: one `candidates/NNNN-input.json` contains exact
`spec@v3`, or the same spec with optional mathematical witnesses. The run-local
input id is accounting, not category identity. `validate` uses the independent
verifier and retains `CATEGORY.json` under `verification/NNNN`, identified by
`verification_record_id`, without a second `validations/RESULT`
archive. Read `retained_root` from the result; do not synthesize its location.
Method source/version/input provenance remains in the research ledger and
method files. If computed, scalar identity evidence is separately recorded in
the validation row and `identities/NNNN.json`. A bare category/proof export
does not invent that provenance or identity; `category_handoff` can join an
explicit run validation to them. Positive category validity is independent of
identity availability, while failed verification or proof retention remains a
nonresult. Original completed products are not rewritten.

## Local proposals and original observations

For a reviewed development-local proposal, put one local Codex command per
line in the ignored
`.autotqft/local-codex-commands`, in preferred order. Each command owns its own
local Codex home and authentication; autoTQFT never reads either. A candidate
is skipped only when it is absent or returns an explicit credit/quota failure.
All other failures stop the run. Invoke the local contract with the exact model
name shared by those commands and one fresh output root outside the repository.
Use `autotqft.backends.proposal.run_local_contract` from the reviewed experiment
driver. Supply `model`, `prompt`, `response_schema_path`, `response_validator`,
`task_id`, `profile`, `adjudicator` and `artifact_path` (under `proposals/theory/`),
plus the fresh output directory. The separate `run_api_contract` uses `system`
and `task` messages, the same response validator and task identity, and an API
endpoint/model/credential. Neither selects a scientific question automatically.
The old fixed-S1 CLI is retired, not a current smoke test.

Each contract writes `response.json`, the exact raw model output, and
`agent-run.json` last. It uses an ephemeral empty workspace and rejects any
observed tool call. Invocation-only overrides suppress project/global
`AGENTS.md`, memory injection/generation, local skill descriptions, plugins,
hooks, agents and web search; strict configuration rejects unsupported
settings. Ordinary Codex runtime instructions still exist: this is not a bare
API prompt or a claim that no runtime tools exist. Requalify the actual local
prompt-construction diagnostic after a CLI upgrade. No global configuration
or authentication is copied or edited. Credit-only command selection is local execution fallback,
not proposal retry. The fixed S1 aggregate producer is retired; do not launch a
new four-plus-four calibration to test a code refactor. New candidate inputs
use the [finite-symmetry construction and verification route](category-records/comparisons.md#reopen-earlier-finite-symmetry-and-pointed-studies). The closed S1 aggregate reader and
its exclusive accounting layer are also retired from current main. Read an
original completed S1 aggregate with its producing checkout (`e3e5edf3`) and
that checkout's recorded command. Current code continues to construct, verify,
identify and retain every individual V4 candidate; it does not recreate the
old aggregate or fill in missing historical attachments.

An original aggregate is complete only with root-level `OBSERVATION.json` and
all of its publicly checked members. A partial root from a failed attempt is
diagnostic output, not resume input.
The retained compact members use
`finite-symmetry-verified-category@v4-candidate`; new executions instead write
independent complete proofs. v2/v3 use their producing
reader or an explicit one-time conversion, not a current compatibility branch.
See the [receiving boundary](../design/single-construction-retention-review.md)
before shared cutover. v4 records source mode and construction directly; it
does not write generic request/bundle/origin files.
Keep their entire directory, including the content-addressed `.bin` files:
reopen validates the saved proposal bytes, complete spec, receipt and identity
without calling the constructor or native algebra. Removing a `.bin` file is
corruption, not a request to recompute it. Historical v2 members retain their
original constructor-dependent check on the exact producing revision.
Missing original evidence is not filled by a packaging conversion. A change
of current code does not refute their categories. Fresh N/F/R reproduction is a separate check;
no in-place upgrade or completed-database rewrite occurs.

At a later product/release node, configure `AUTOTQFT_AGENT_ENDPOINT`,
`AUTOTQFT_AGENT_MODEL`, and any required `AUTOTQFT_AGENT_API_KEY` only in the
ignored local environment and rerun the same fixed proposal using
`--contract release-api`. Never copy a Codex auth file into these variables or
into the repository.
