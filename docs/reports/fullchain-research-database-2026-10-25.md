# Lattice research database receiving — 25 October 2026

This local increment implements the [thin research DB design](../design/lattice-research-database.md)
on accepted base `9cf315fa391f941d2af201f22a65b7437f24ab0b`.
The design follows the scientific responsibilities rather than minimizing the
diff to the earlier testset inventory. Publication review and campaign adoption
are separate from the local implementation and receiving recorded here.

## Delivered boundaries

The generic core retains immutable `model`, `research`, `evidence` and
`assessment` descriptions, exact original-source bindings, scoped statements
and relations. SQLite owns atomic imports and consistent queries. It contains
no testset keys, model families, solver decisions or scientific scoring.

The receiving layer reads reviewed literature, original lattice products,
explicit documents and previous snapshots. Failed ideas and invalid proposals
can be retained before a valid Hamiltonian exists. Origin is independent of
novelty; description hashes are not physical-equivalence identifiers. Corrections
retain older evidence. Existence, identity, target match and novelty have
separate statement aspects and scopes.

The proposer receives content-named frozen snapshots through ordinary task
resources. Its `catalogue` operation exposes complete pagination and original
read locations. Candidate retention and inherited context preserve the selected
snapshot. Subsequent outputs re-enter the same receiving path. The integration
does not mount a live writable DB, start searches or impose a construction list.
The numerical Host continues to prepare separate physical inputs; recognizable
target-aware catalogue documents cannot be relabeled as numerical references.

The [operating instructions](../INSTALL_AND_OPERATE.md#shared-lattice-research-database)
describe import, query, export, task preparation and subsequent receiving.
The proposer skill describes scope, unsuccessful work, novelty and role isolation.

## Initial assets and actual historical receiving

The reviewed seed contains 22 testset entries describing 20 model families.
Twenty entries from eighteen families are initial topological assets; the two
Ising controls remain controls. Eighteen physical-input pairs are prepared;
two initial-asset entries have explicit pending preparation. These preparation
counts and literature claims do not establish project numerical reproduction.
The [seed inventory](../../harness/benchmarks/numerical/literature-assets/README.md)
retains all five testsets' coverage, versioned papers and measurement locators.

One selected real receiving unit imports that seed, the original rung-width
feedback run, a positive-pair-parent proposal and its original feedback run.
It additionally binds the rung's original physical model/conditions, numerical
report and independent comparison. The current derived database contains:

| Record kind | Count |
| --- | ---: |
| Model description | 24 |
| Research attempt or decision | 13 |
| Evidence/source/study description | 103 |
| Assessment | 1 |
| Total | 141 |

Origins account for 122 literature descriptions and 19 project descriptions.
The twenty-four model descriptions include controls and independent producing
representations; they are not twenty-four distinct physical models, discoveries
or established topological phases. Original report text and assertions remain
attributed. This import emits no normalized scientific statements from text;
cross-aspect query controls use explicitly synthetic assessments. Literature
order identifications remain the reviewed source's claims in the model records.

The first source import adds 138 records; its exact repeat adds zero. The
separate report/model join adds three. The exported snapshot has 2,558,037 bytes
and SHA-256 `afc745fe303687b14e94210fc3830aaf8392f67e35d2d2c117410365a23bd233`.
An actual public Worker queries its twenty-four model records in pages of twenty
and four and reads an original record through its returned JSON path. Choices
are scripted; this is receiving qualification, not live-agent autonomy evidence.
The import selections and unindexed report attachments are declared in coverage.
This is not a complete backfill of historical proposer activity.

## Validation

- Thirteen new core/receiving tests pass. Controls cover unresolved identity,
  pre-Hamiltonian failure, separate parameter regions, independent judgment
  axes, corrections, shared evidence, distinct origins, transaction failure,
  concurrent imports, literal queries and complete pagination.
- Public Worker controls exercise query/read, proposal retention, original-run
  import, writeback and a second consumer. Cold continuation works after removing
  the live DB. The actual Host preparation/receiving path exposes only physical
  inputs and the numerical question despite catalogue-bearing candidate context.
- The initial combined catalogue, lattice-program, construction-research and Host
  selection passes 182 tests. The final five receiving controls pass after the
  additional actual Host-isolation assertion. Common and full-chain development
  selections pass, as does the TypeScript build.
- Initial broader validation exposed a stale fixture expecting the old category
  reader call without `properties=None`; the assertion now matches the existing
  production signature. Native preflight tests initially lacked the built DSH
  launcher and required local environment variables. After building from the
  existing lockfile and setting those variables, the original assertions pass.
  No Host implementation or dependency pin was changed for these failures.

The active theory worktree at `2eb98b4d6` and its ongoing qualification notes
were inspected at the integration boundary. This increment imports no pending
mathematical implementation and changes no category meaning or theory proof.
Numerical algorithms, scientific acceptance and the first-release measurement
requirements remain with their existing owners.

## Next receiving boundary

Review and publish the finite code/data increment, then explicitly supply a
snapshot to new research inquiries. Observe actual retrieval, attribution,
mechanism selection and consequential reuse before claiming improved search.
Broaden original-history coverage according to useful research questions;
preserve incomplete identification and unsuccessful attempts. A normalized
scientific assessment needs an explicit author, source and scope, not a text
classifier or a DB-derived phase verdict. These next steps do not gate unrelated
construction research or add a first-release measurement.

## History/material/index boundary refinement

The subsequent review separates research history, original materials and the
derived index explicitly. A retained inquiry is richer than its indexed
descriptions, and useful materials need not have DB entries. The design and
proposer skill now address coverage, vocabulary and first-page bias, repeated
origins, unindexed ideas and the need to read original context. They impose no
DB-use requirement, novelty quota or restriction to known mechanisms.

Two implementation couplings were corrected. An invalid but byte-bound optional
catalogue previously prevented Worker startup. Parsing now happens on an explicit
lookup, whose error does not disable other research operations. Also, receiving
a lattice run previously reimported every item in its input catalogue and linked
all of them as available context to each new model. The adapter now receives only
committed outputs and retains the original input binding; separate snapshot
imports remain explicit. Original proposal context and material access survive.

The final six receiving tests pass, including absent, empty and unreadable
indexes with direct reading of unindexed materials, proposal creation, original
output receiving and cold continuation. The other 109 core/program/construction
controls passed in the affected selection. The initial new failure-path assertion
expected a raw ValueError, while the actual verb correctly returned WorkerRefused;
the assertion was corrected to test that public boundary. Existing source-binding
checks, scientific decisions and the numerical role boundary are preserved.
The common and full-chain selections, lifecycle, diff and worktree privacy
checks also pass after this refinement.

A fresh selected-history receiving retains the same 141 original descriptions,
including unchanged IDs and bodies. Only indexed-coverage metadata differs:
input materials, drafts and native conversation history are explicitly outside
the run-output import. Its snapshot has 2,558,812 bytes and SHA-256
`b3af2cdcfcda0e4e19218c4395dd59bc96cd2dad662eaa02f3c07171cc83e38b`.
The earlier completed receiving database and package remain unchanged.
These controls qualify independent access paths, not an absence of behavioral
bias or an improvement in actual autonomous search.

## Publication review for issue 557

[#557](https://github.com/TanTsiChen/autoTQFT/issues/557) tracks this finite
implementation and its acceptance. Author review additionally reproduced two
snapshot errors: an iterable selection was consumed twice, losing its selection
metadata, and non-finite envelope metadata passed the reader but could break a
strict JSON consumer. The selection is now materialized once; explicit snapshot
lookup checks finite JSON values throughout the envelope. A Worker control
checks lookup refusal followed by direct unindexed material use, proposal
creation and output receiving.

All 187 tests in the final combined selection pass:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -m unittest \
  autotqft.lattice.catalogue_test \
  autotqft.realization.research_catalogue_test \
  autotqft.realization.lattice_program_test \
  autotqft.realization.construction_research_test \
  autotqft.realization.research_host_test \
  harness.benchmarks.numerical.literature_assets_test -q
```

The native Host controls use the configured Python/work root and the built DSH
launcher described in the operating instructions. No live provider, PBS job,
new scientific measurement or campaign migration is part of this qualification.
The final full-chain development selection passes. A current-code public Worker
also reopens the retained 141-record snapshot, paginates its 24 model descriptions
as 20 plus 4 and reads an original record without modifying the completed data.
Author code review and prior literature inspection do not substitute for
independent review of the published implementation. That review remains pending;
actual-agent adoption remains under #553 and historical coverage under #333.

## Independent review repair

The [independent review](https://github.com/TanTsiChen/autoTQFT/pull/558#pullrequestreview-5645145643)
and its subsequent confirmation identify one P2 regression on `922716378`.
An ordinary numerical reference can contain a structured `schema` value.
Testing that object or array directly against catalogue tag strings raises
TypeError before recording a valid study decision, even without a catalogue.

The added public-Worker regression reproduces both errors before the repair.
Catalogue schema recognition now first requires a string. The same Worker
control succeeds for object, array, null, numeric, Boolean and unrelated string
schema values, and the original reference text survives the retained numerical
question. Existing controls still refuse all three recognized catalogue formats.
This changes input transport only, not scientific acceptance or numerical methods.

The repair is composed with accepted main `594d09223` after #551. Only the
checkpoint and ledger conflicted: the canonical ledger writer preserves the
complete first-parent byte prefix and replays the two incoming events. The
accepted theory implementation, tests and execution report remain unchanged.
All 188 tests in the six-module selection above pass on the composition.
Independent follow-up review of the repaired submission remains separate;
these checks do not establish actual-agent retrieval behavior or new science.

The additional full-chain selection exposed an existing transport-test fixture
race, tracked in [#559](https://github.com/TanTsiChen/autoTQFT/issues/559): a reader
could observe `child.pid` after creation but before its buffered contents were
written. The fixture now writes a temporary file and atomically publishes it.
Production transport, timing limits and stop/retry assertions are unchanged.
The final full-chain selection passes, including all 21 transport controls.

## Pre-candidate continuation repair

The [follow-up report](https://github.com/TanTsiChen/autoTQFT/pull/558#pullrequestreview-5645299552)
on `bede581f2` confirms the schema repair but reproduces a separate P2 under
#557. Before a valid candidate exists, the research router selected the next
task using a second input-kind list. It omitted `research_catalogue`; explicitly
citing the snapshot kept its bytes only as an ordinary reference. Candidate
cold-reopening controls did not cover this earlier research path. A separate
no-finding report on the same head does not override the reproduced failure.

The added public-Worker/router control fails before repair in all four
combinations of absent/invalid candidate and uncited/cited catalogue. The
continuation builder now uses the task owner's existing `STANDING_CONTEXT`,
also used for candidate retention and inheritance, instead of duplicating it.
The brief, installed reference tools and selected research evidence retain their
existing rules. No new context registry, eager catalogue parsing or DB requirement
is introduced.

Two consecutive continuations now advertise the same catalogue and preserve its
kind, byte binding and original material owner. Public queries and record reads
succeed with the SQLite DB removed; an explicit citation also retains its
feedback reference. A second router control covers absent and unreadable
catalogues: reading cited unindexed material and creating a valid proposal still
work after a lookup refusal. Existing numerical-input refusal and Host-isolation
controls remain in the affected selection.

All 190 tests in the six-module selection pass, as does the full-chain selection,
including all 21 Worker transport controls. Author review traced candidate,
construction-check and numerical-feedback task preparation through their existing
owners; no additional actionable defect was found in this repair. The active
theory worktree at `0086deaa1` contains local receiving after accepted #551/#552;
this repair adopts none of its unpublished changes and alters no category meaning.
Independent follow-up review of the new repair remains pending. These scripted
engineering controls do not qualify actual-agent retrieval, search yield or
scientific results. Running campaigns and completed research products are unchanged.
