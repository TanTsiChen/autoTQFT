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
equations, ideals, charts, or strata, weaken exact arithmetic or independent
replay, turn an operational failure into a scientific verdict, or relax a
fail-closed admission rule.

When the required proof or verification exceeds the available resources, keep
the scientific contract and report `TIMEOUT`, `UNRESOLVED`, or incomplete work;
then change the algorithm, budget, or hardware. Never change the proposition or
evidence threshold to make a run finish. Before accepting a performance change,
exercise the relevant exact checker and independent replay path and show that
the scientific contract is unchanged or stronger. Faster or smaller execution
is not scientific evidence. If the complexity remains feasible, a resource stop
delays the obligation; it does not retire it. A whole-set or database-completion
claim requires zero resource-stopped residual.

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

Before any push, run the shared development gate (every push entrance — the
native git pre-push hook, the agent-harness hook and `ops.py ship` — runs this
same proposition mechanically):

```bash
./scripts/prepush_suites.sh   # repository checks -> conservative current
                              # scientific kernel -> explicit nonclaim
```

Before closing a scientific milestone, also run:

```bash
./scripts/scientific_milestone_suites.sh
```

The milestone command includes the development gate and the tests explicitly
selected for the current scalar/A1 claim, including its provenance and
independent-replay verticals. It is not an automatic all-history compatibility
suite, and a pass is not immutable release or production activation.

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
An accounting-green audit is likewise not a scientific-completion result while
its deferred count is nonzero.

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
identified reliably.

## Push policy

The [repository governance policy](docs/REPOSITORY_GOVERNANCE.md) owns the push
rules — milestone- or commit-count-triggered, with the unpushed-commit ceiling.
Use standard Git; the committed development-push gate
(`scripts/prepush_suites.sh`, run by the harness hook and by `ops.py ship`) is
the only machinery in the push path. Stronger scientific gates remain explicit
commands under ADR 0044 rather than implicit compatibility with every older
candidate.

## Repository layout

- `docs/` — principles, overviews, contracts and design drafts;
  `docs/decisions/` holds ADRs; `docs/README.md` is the map.
- `kb/` — the dynamic knowledge base: canonical entries + event log.
- `rings/` — the self-enumerated fusion-ring lists (committed writer output).
- `prototype/` — the scientific system: Julia exact core, drivers, contracts,
  fixtures.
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
