# Contributing

**Audience:** contributors changing code, data or documentation
**Status:** active working guide
**Purpose:** summarize the ordinary contribution path and link its policy owners

This repository is in active scientific development; the current stage map is
owned by [docs/ROADMAP.md](docs/ROADMAP.md). Prefer small,
coherent changes that exercise a real vertical slice over speculative
frameworks for unimplemented capabilities.

## Non-negotiable scientific priority

Scientific correctness strictly dominates runtime, peak memory, throughput,
and implementation convenience. This is an ordering, not a weighted trade-off.
No optimization may narrow the stated mathematical claim, omit required
equations, ideals, charts, or strata, weaken exact arithmetic or any
claim-required independent evidence, turn an operational failure into a
scientific verdict, or relax a fail-closed admission rule.

When the required proof or verification exceeds the available resources, keep
the scientific contract and report `TIMEOUT`, `UNRESOLVED`, or incomplete work;
then change the algorithm, budget, or hardware. Never change the proposition or
evidence threshold to make a run finish. Before accepting a performance change,
exercise the relevant exact checker and the qualification or independent path
selected by its assurance profile, and show that the scientific contract is
unchanged or stronger. Faster or smaller execution is not scientific evidence.
If the complexity remains feasible, a resource stop delays the obligation; it
does not retire it. A whole-set or database-completion claim requires zero
resource-stopped residual.

The solver/verifier trust boundary and a second verifier implementation are
not the same requirement. Every proposal is checked by a separately declared
exact verifier. A verifier becomes canonical only after versioned,
domain-scoped qualification; the ordinary production hot path then runs that
canonical verifier once per candidate. Differential implementations are
development/release qualification evidence and remain per-result only where a
claim-specific policy requires them. Fresh replay protects persisted bytes and
causality but is not automatically algorithmic independence. See
[ADR 0046](docs/decisions/0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md).

Under accepted [ADR 0012](docs/decisions/0012-exact-core-julia-oscar-and-structured-cross-stack-contracts.md)
as narrowed by accepted
[ADR 0052](docs/decisions/0052-python-first-control-plane-and-native-exact-backend-boundaries.md),
Python is the default for new scientific control, search, accounting,
orchestration, and reporting. Julia is retained where a selected proposition
still needs a current exact Nemo/Singular/Hecke kernel, a measured threaded
kernel, or independent/historical replay. The
[2026-08-28 architecture audit](docs/reports/python-julia-native-backend-architecture-audit-2026-08-28.md)
records the static inventory and ordered migration. Cross-language or control-
selected native exact processes use narrow adapters, and solver migration is
reviewed before the canonical verifier. Migrate one audited consumer at a
time, include the new dependency in its source closure, and remove displaced
launch mechanics rather than retain parallel frameworks. Run a cross-route
differential when it qualifies a changed production route or the selected
claim requires that evidence. Do not require routine double execution for
every candidate, and do not delete an owned language-specific capability under
the label of deduplication.

Current mainline code belongs in coherent packages rather than the flat
`prototype/` root: the active finite-symmetry proposal-to-retained-outcome
vertical is in `prototype/search/`, and selected exact process boundaries are
in `prototype/backends/`. Do not add import shims for deleted, unreleased
historical modules. Historical and released artifacts remain bound to their
original source bytes and are not migrated in place.

Scientific priority also governs task selection. State the current scientific
claim, build its required proof and data-integrity path, and optimize that path
before expanding optional defense, generic infrastructure, or compatibility
for unreleased candidates. Necessary science is done even when it is costly;
optional software-engineering completeness does not displace it. “Focused”
means complete for the selected proposition, not a smaller proposition chosen
to make validation cheap and not an unbounded expansion into unrelated future
science.

The theory-side 8 GiB reference machine is a soft diagnostic for avoidable
algorithmic time/space complexity, representation waste and object-lifetime
quality—not an optimization target or admission threshold. Numerical
realization work declares its own resource profiles. The canonical
project-wide decision order is in the
[project principles](docs/PROJECT_CONSTITUTION.md); the exact theory execution policy is in the
[ring-pipeline design](docs/design/ring-pipeline.md).

## Before changing code or data

Install and select the intended run profile through the
[installation and operation runbook](docs/INSTALL_AND_OPERATE.md). Read the
[project principles](docs/PROJECT_CONSTITUTION.md), the relevant
scientific or system overview, and only the detailed document that owns your
task. Check the [roadmap](docs/ROADMAP.md) for current ordering and
dependencies ([Project Status](STATUS.md) retains finer phase history).
Read [Project Continuity](PROJECT_CONTINUITY.md) for accumulated working guidance
and follow the [documentation guide](docs/DOCUMENTATION.md). Check the working
tree before editing and preserve unrelated work.

Licensing: layered decision (engine GPL-forced / trust-face MIT / DB CC-BY)
executes at its triggers — repo-public or the FIRST external contribution; see
`docs/ROADMAP.md` §3.

Scientific additions should state:

- the proposition or artifact being added;
- whether it is a proposal, exact result, numerical result or human review;
- its provenance and applicable profile; and
- how another implementation can replay or challenge it; and
- every external scientific dependency under the
  [scientific reference policy](docs/SCIENTIFIC_REFERENCE_POLICY.md): inspected
  primary source where possible, stable version, precise theorem/equation/
  section/page locator, repository role, hypotheses, and convention mapping.

A citation is not a proof. Review both the source attribution and the exact
checker or theorem-hypothesis bridge that gives the result authority. If either
is unresolved, keep the affected scientific claim nonterminal. The structural
reference check catches missing or dangling declared bindings; it cannot infer
semantic coverage or source fitness.

## Validation

Run the focused test for the surface being changed. For the current privacy
check:

```bash
./scripts/test_privacy_scan.sh
"$AUTOTQFT_PYTHON" scripts/scientific_reference_check.py
```

Agent harnesses of ANY vendor start at [AGENTS.md](AGENTS.md) (CLAUDE.md is a pointer to
it) and run `./scripts/install_githooks.sh` once (vendor-neutral commit/push gates).
Environment availability is checked independently:

```bash
"$AUTOTQFT_PYTHON" scripts/check_environment.py core
"$AUTOTQFT_PYTHON" scripts/check_environment.py theory
```

Before any push, the shared development proposition must pass. The native Git
hook owns direct and harness-triggered pushes on the exact checked-out commit;
`ops.py ship` runs the same proposition once before its exact-object push:

```bash
./scripts/prepush_suites.sh   # repository checks -> conservative current
                              # scientific kernel -> explicit nonclaim
```

The first check in that suite validates the canonical applicability contract,
[`scripts/validation_gate_policy.json`](scripts/validation_gate_policy.json).
Only G0/G1 is automatic for an ordinary push. G2 focused checks require an
explicit statement of the changed mathematical or implementation proposition;
G3/G4 require an explicit provenance or support/archive claim; G5/G6 are never
implicitly promoted by pre-push; G5 is `claim_selected_active` and G6 is
`not_implemented`. Path hints and learned selectors have no authority to omit a
dependency, and an unknown change requires explicit conservative review.
The policy checker prevents layer misuse; it does not decide whether a
contributor's scientific dependency analysis is adequate.
The exact active shell sequence is separately bound by
[`scripts/development_gate_entry_inventory.json`](scripts/development_gate_entry_inventory.json):
51 ordered G0/G1 entries (22 G0, 29 G1), including 48 Python commands, two
shell commands, and one Julia aggregate over four fixed bodies. Fourteen
entries retain explicit transition blockers and destinations. The inventory
has no semantic impact-selection authority; coordinated changes to it and the
shell are human-reviewed rule evolution. The current G1 discovery vertical is
the compact source-blind known-match sentinel. The predecessor proposal-
adapter differential remains callable at G2, while the full own-canon
qualification is never ordinary pre-push.

Before closing a scientific milestone, its gate must pass:

```bash
./scripts/scientific_milestone_suites.sh \
  --archive-directory ARCHIVE_DIRECTORY \
  --package-id MILESTONE_PACKAGE_ID \
  --output ABSENT_RECEIPT_PATH
```

The entrypoint is active and accepts no implicit archive, package, or output.
The finite 2026-08-15 scalar/A1 returned-batch package passed its independent
claim-selected replay. That recorded pass is scoped to its exact package and
does not establish broader fresh-end-to-end, release, external-union, genesis,
writer, or product claims. A later milestone must supply new exact evidence;
historical or unrelated receipts cannot satisfy it.

Unreleased `@candidate` schemas, Runtime observations, and registry overlays
have no default compatibility promise. Run the focused tests for the changed
scientific or implementation proposition before committing. Preserve an old
reader or migration only when an explicit supported consumer or frozen archive
requires it; do not remint whole-repository provenance merely to permit a push.

The content scan is incremental against a verified frontier; a scanner-rule
change or a missing frontier forces the cold full rescan automatically, and CI
re-runs the full `privacy_scan.sh all` audit weekly.

`"$AUTOTQFT_PYTHON" prototype/ops.py conformance` is the broader repository
conformance audit and includes
the NO-LEAK coverage audit. It may therefore remain red during a named,
honestly incomplete theory stage; it is not an installation-health command.
The red list blocks only a claim whose declared complete denominator contains
those records; it does not globally block disjoint discovery or family work.
An accounting-green audit is likewise not a scientific-completion result while
the selected claim still contains a deferred obligation.

CI runs the same privacy test and scan. It does not install or exercise the
scientific Python/Julia stack. A passing repository check establishes only
that the declared engineering checks passed.

## Commit policy

The [repository governance policy](docs/REPOSITORY_GOVERNANCE.md) owns commit
and push rules; this section is its operational summary.

Commits may be created automatically when a coherent change is complete.
Before committing:

- run the relevant focused tests;
- inspect the diff and staged paths;
- do not mix unrelated work; and
- use a message describing the completed outcome.

A commit does not require the full suite unless its focused scope cannot be
identified reliably. Prefer a local commit whenever one coherent increment is
focused-tested and its authority boundary is truthful, especially before a
work-stream switch, risky refactor, long exact run, or session handoff. This
keeps computations and reviews bound to recoverable source states. Candidate
status is not a reason to accumulate unrelated completed work in one dirty
tree; the commit must simply state that release/product authority remains
absent.

## Push policy

The [repository governance policy](docs/REPOSITORY_GOVERNANCE.md) owns the push
rules. Push at a declared scientific/engineering checkpoint or when an
intentional shared/backup checkpoint is required, not after every local commit
and not at an arbitrary commit count.
Use standard Git; the committed development-push gate
(`scripts/prepush_suites.sh`) is owned by the native Git hook on the clean final
outbound tip snapshot and by the exact-tip `ops.py ship` path. One push may
batch several reviewed local commits; the gate runs once for the final tip
OID/tree. The harness only
verifies and delegates to the native hook. Stronger scientific gates remain
explicit commands under ADR 0044 rather than implicit compatibility with every
older candidate.

## Repository layout

- `docs/` — principles, overviews, contracts and design drafts;
  `docs/decisions/` holds ADRs; `docs/README.md` is the map.
- `kb/` — the dynamic knowledge base: canonical entries + event log.
- `rings/` — the self-enumerated fusion-ring lists (committed writer output).
- `prototype/` — the scientific system: Python control and contracts, the
  current Julia exact core and compatibility drivers, and fixtures.
- `harness/` — agent profiles (single source), generated adapters, contracts,
  the agent-system loop.
- `tasks/` — the append-only task ledger + resumable checkpoint.
- `proposals/` — the agent inbox (non-canonical by design).
- `schema/` — machine-readable schema stubs and examples (draft, not released).
- `scripts/` — the privacy lint + its test, the task-ledger CLI, the dashboard,
  the environment checker, the native git hooks and the pre-push gate.
- root — the landing `README.md`, `AGENTS.md` (router; `CLAUDE.md` points to
  it), `STATUS.md`, `PROJECT_CONTINUITY.md` and this guide.

## Privacy

The [privacy and information policy](docs/PRIVACY_AND_INFORMATION_POLICY.md)
owns the scanner's claim and remediation boundary.

Repository and CI privacy lint is a lightweight deterministic defense against
common accidental disclosures such as literal credentials, personal paths,
private endpoints and unsafe diagnostic dumps. It is not a general DLP system.

Never commit real secrets as test fixtures. Use synthetic placeholders and
reserved example domains or addresses. Diagnostics must identify the rule and
logical location without reproducing the sensitive value.

If private information enters Git history, deleting it in a later commit is
not remediation. Rewrite the earliest affected commit and every descendant,
revalidate the replacement history, rotate any exposed credential where
applicable, and coordinate any remote cleanup separately.

## Documentation

High-level documents explain the scientific map in plain language. Precise
definitions belong in executable contracts, schemas and tests; operational
steps belong in runbooks. Current stage and ordering belong in
`docs/ROADMAP.md`; Project Status retains finer phase history; execution state
lives in the tasks/ ledger and the dashboard is its generated view. Reconcile a
material task-state, ordering, blocker or completion change there in the same
coherent change when practical. Link to a canonical owner instead of copying
its rules.

Implementation lessons normally update a focused test, design note or ADR.
Only repeated cross-cutting evidence or a fundamental long-term invariant
justifies changing the project principles.
