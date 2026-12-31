# Lattice research records

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Inspect the evidence associated with a proposal and the scope of an interpretation before reusing it in another investigation.

**On this page**

- [Shared lattice research database](#shared-lattice-research-database)
  - [Importing model records](#importing-model-records)
  - [Selecting an individual numerical study](#selecting-an-individual-numerical-study)
  - [Querying the database](#querying-the-database)
  - [Reusing a model in a proposal](#reusing-a-model-in-a-proposal)

## Shared lattice research database

The [research database contract](../design/lattice-research-database.md) separates
original scientific evidence, indexed descriptions and scoped interpretation.
The [reviewed testset inventory](../../harness/benchmarks/numerical/literature-assets/README.md)
is one source; project proposals, unsuccessful attempts and independent reports
use the same record core. Neither import nor a query establishes a phase or
novelty. Numerical solvers and publication admission do not depend on this DB.

### Importing model records

From the repository root, prepare a private import manifest, for example:

```json
{
  "sources": [
    {
      "kind": "literature",
      "source": "reviewed-testsets-2026-10-25",
      "path": "harness/benchmarks/numerical/literature-assets/catalogue.json"
    }
  ]
}
```

Paths resolve from the calling directory. Keep operational paths in this local
manifest, not in source labels. A `lattice_run` entry instead names an original
Worker run root and a stable research-source label; its owning reader checks
committed outputs, including failures and unselected revisions. A `document`
entry selects `path`, `source`, `resource`, `record_kind` and `title`, with optional
descriptive `scope`/`authority`, `relations` and `statements`. Do not supply
placeholder scope or qualification text merely to index a report. File entries can require
an exact `binding` containing `sha256` and `byte_count`. A `snapshot` entry
reopens an earlier export. Other producers use the common `record`/`ingest`
interfaces without adding model-specific tables or acceptance rules.

### Selecting an individual numerical study

For one ordinary-file numerical inquiry, an `inquiry` source selects `program`
(the existing Program directory), `request` and a stable `source` label.
`research_catalogue.inquiry_records(program, request, source=...)` is the same
Python receiving operation. `Program.read_episode_reports` resolves the original
request and checks its registered episode against the retained Host investment
and selected owner inputs before reading role receipts. A shared directory or
matching physical inputs does not establish that association. Its frozen
physical inputs, question, committed numerical/comparison reports and owner
decisions produce existing model/research/evidence/assessment records. Only
declared report attachments are read. Conversations, scratch, unrelated peers
and input catalogues are not imported. Numerical assertions and comparison
interpretations remain producer statements; no phase, target match or novelty
status is inferred from their text. Ambiguous JSON (including nested duplicate
keys) remains complete original text instead of silently losing assertions.
Missing reports are listed in coverage.

This read does not dispatch, acknowledge, renew or stop an inquiry. Run indexing
after a useful original delivery or decision, independently of its publication.
If indexing is unavailable, retain the original and retry that import; do not
repeat research or make an optional DB a receiving prerequisite. Damaged selected
originals stop that import with their error, leaving earlier committed records
intact. `research_host.read_investment` supplies the shared read-only association
check; it creates no missing binding and requires no active investment. The
public `research_host.read_file_report` checks a receipt and its selected bytes;
Program supplies inquiry association when indexing, while standalone original
documents remain readable without adopting them as a new inquiry's results.
Its `materialize=False` option validates one original at a time without retaining
all payloads; Host uses this option for receipt-only cold receiving. Catalogue
imports explicitly retain the selected contents they need. Both paths check
every selected file, without adding an attachment-size limit.
To hand over an inquiry with its received reports and owner dispositions,
select its research question record (`origin.resource = episode.json#question`)
as the export root, with `--related answers concerns corrects`. Selecting only
a report does not implicitly include every later owner decision. These explicit
relations receive the inquiry context without traversing all other studies of
the same physical model. Retained but not yet Host-received native deliveries
remain with their original caller; this import does not enter recovery for them.
Accepting an already indexed pending request preserves that question root, so
the same explicit export receives its later reports and decisions. Parsed
numerical descriptions keep ordinary floating-point semantics; import does not
require exact decimal arithmetic. An unencodable optional JSON view falls back
to the original UTF-8 report text.

### Querying the database

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -m autotqft.realization.research_catalogue \
  --database "$AUTOTQFT_WORK/lattice-research.sqlite" import \
  --manifest "$AUTOTQFT_WORK/research-sources.local.json"
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -m autotqft.realization.research_catalogue \
  --database "$AUTOTQFT_WORK/lattice-research.sqlite" query \
  --kind model --query "chiral" --count 20
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -m autotqft.realization.research_catalogue \
  --database "$AUTOTQFT_WORK/lattice-research.sqlite" export \
  --output "$AUTOTQFT_WORK/research-snapshot.json"
```

Imports are atomic and repeatable. Queries expose `total` and `next_offset`;
use the latter as `--offset` to read remaining matches. Export refuses an
existing destination. Repeat `--record ID` to export selected records and their
declared dependency closure; omission exports the complete indexed selection.
Coverage describes supplied sources, not all literature or all project history.
For a selected export it contains the original imports contributing to the
selected records and dependencies; a shared import keeps its original omissions.
A live query page carries coverage for that page's records. Use a full export
when inspecting whole-catalogue coverage, rather than expecting it on every
small query or handoff. Selected export does not decode unrelated record bodies.

To receive new descriptions starting from an older subject, select its exact
record ID and the relevant incoming relation names. Subject statements are also
included. For example, after importing the selected later reports or corrections:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -m autotqft.realization.research_catalogue \
  --database "$AUTOTQFT_WORK/lattice-research.sqlite" export \
  --record "$AUTOTQFT_SUBJECT_RECORD" --related studies subject corrects \
  --previous "$AUTOTQFT_WORK/research-snapshot.json" \
  --output "$AUTOTQFT_WORK/research-current.json"
```

`--related` follows only the named incoming relations and subject statements
recursively, before adding outgoing dependencies. Shared dependencies do not
expand the receiving roots. With no names it receives subject statements only;
without this option export keeps its dependency-only behavior. A nonempty
`--record` selection is required. `--previous` returns `added_records`,
`omitted_records` and the previous byte binding; neither file is overwritten.
These are description changes, not resolved conflicts or scientific verdicts.
Choose relation names from the producer's descriptions: lattice responses use
`responds_to`, and research notes can use `references`. The example is a caller
selection, not an exhaustive relation vocabulary.
The Python equivalent is `snapshot(database, selected=ids, related=relations)`.
Use the same exported bytes for the report view and the selected successor task.
Select bound originals and necessary attachments separately through the existing
material reader and task owner; a catalogue entry adds no read grant.

### Reusing a model in a proposal

For a new proposer task, add the exported snapshot through the existing task
owner. This example uses ordinary Python APIs and explicit caller paths:

```python
from autotqft.lattice.catalogue import snapshot
from autotqft.realization.research_catalogue import task_resource
from autotqft.realization.lattice_task import read_task, freeze_task

manifest, inputs, _ = read_task(base_task)
files = {entry['name']: (entry['kind'], inputs.selected(entry['name']))
         for entry in manifest['files']}
name, kind, raw = task_resource(snapshot(database))
files[name] = kind, raw
freeze_task(new_task, role='lattice_proposer', files=files)
```

`describe` advertises these resources. The proposer's `catalogue` verb supplies
matching records and `json_path` values for ordinary `read`. Candidate retention
and inherited context preserve their exact snapshot, even when the live DB is
unavailable. Receive a completed or checkpointed run through `lattice_run`, then
explicitly select a fresh snapshot for a subsequent task. This is not a live
database mount or an automatic campaign backfill. Target-aware catalogues stay
outside blind numerical inputs. Source scope and citations remain necessary
when independently selecting eligible physical evidence for a numerical task.

Keep original research history and materials independently available. A
`lattice_run` import receives committed outputs, not every entry in its input
catalogues; use an explicit `snapshot` source to import a prior index selection.
The proposer can read supplied unindexed materials and work without a catalogue.
Parsing is deferred until `catalogue` is called: an invalid index produces a
lookup error without disabling other research operations. This does not bypass
the original input binding checks or make an unavailable lookup an empty result.
