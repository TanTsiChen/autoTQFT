# Contributing

**Audience:** contributors changing code, data or documentation
**Status:** active working guide
**Purpose:** summarize the ordinary contribution path and link its policy owners

This repository is in an early scientific-development phase. Prefer small,
coherent changes that exercise a real vertical slice over speculative
frameworks for unimplemented capabilities.

## Before changing code or data

Read the [project principles](docs/PROJECT_CONSTITUTION.md), the relevant
scientific or system overview, and only the detailed document that owns your
task. Check [Project Status](STATUS.md) for current ordering and dependencies.
Read [Project Continuity](PROJECT_CONTINUITY.md) for accumulated working guidance
and follow the [documentation guide](docs/DOCUMENTATION.md). Check the working
tree before editing and preserve unrelated work.

Scientific additions should state:

- the proposition or artifact being added;
- whether it is a proposal, exact result, numerical result or human review;
- its provenance and applicable profile; and
- how another implementation can replay or challenge it.

## Validation

Run the focused test for the surface being changed. For the current privacy
check:

```bash
./scripts/test_privacy_scan.sh
```

Before any push, run every check that currently exists:

```bash
git diff --check
bash -n scripts/privacy_scan.sh scripts/test_privacy_scan.sh
./scripts/test_privacy_scan.sh
./scripts/privacy_scan.sh all
```

CI runs the same privacy test and scan. A passing repository check establishes
only that the declared engineering checks passed.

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
Use standard Git; the repository implements no custom push framework.

## Repository layout

- `docs/` — principles, overviews, contracts and design drafts;
  `docs/decisions/` holds ADRs; `docs/README.md` is the map.
- `schema/` — machine-readable schema stubs and examples (draft, not released).
- `scripts/` — the repository privacy lint and its test.
- root — the landing `README.md`, `STATUS.md`, `PROJECT_CONTINUITY.md` and this
  guide.

Scientific code and released contracts get their own top-level directories when
the first slice needs them; the layout is learned from real slices, not fixed up
front.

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
steps belong in runbooks. Current coordination belongs in Project Status and
will become a generated view when a structured task ledger exists. Reconcile a
material task-state, ordering, blocker or completion change there in the same
coherent change when practical. Link to a canonical owner instead of copying
its rules.

Implementation lessons normally update a focused test, design note or ADR.
Only repeated cross-cutting evidence or a fundamental long-term invariant
justifies changing the project principles.
