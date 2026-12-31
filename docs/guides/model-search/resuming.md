# Resume a model search

[Proposing lattice models](../model-search.md) · [Documentation](../../README.md)

## Resuming an interrupted study

For a lattice proposer or independent-check invocation interrupted by an
inference/connection failure, use `--program lattice-proposal` or
`--program proposal-check` with `--resume-run <interrupted-run> --run-root <fresh-run>`
and the original role, model, effort and route. Do not supply a new task message. The
launcher uses the original task, checks retained records, restores drafts and
the original ordered resource catalogue, and loads the native DSH session with
its complete conversation
and original session ID into a fresh private home. It preserves the failed run
and records the continuation separately. For native PDF views, recovery checks
the transcript's retained renderer and normalized image bytes, restores the
original attachment references through the native attachment service's exact-byte
committer before
inference, and retains those bytes in the successor run. Repeated continuation
therefore does not depend on an earlier private home or invocation directory.
Missing or changed bound images refuse recovery; unreferenced partial files
are not imported. Already admitted images are neither normalized again nor
required to meet a soft compression target that the native store could not meet
originally. The PDF is not rendered again. Recovery checks and selects the
checkpoint's registered proposal revisions, responses and research units before
creating the new scientific store. Their checked bytes are restored directly;
directory discovery does not decide which work was committed. Unregistered
partial files remain in the original attempt, while editable drafts remain
available without acquiring evidence authority. Missing or changed registered
files still refuse recovery. The worker's ordered catalogue binds every complete
payload, including the entire proposal explanation and assembly notes; the same
binding reader serves downstream proposal/comparison consumers. Restoring the
original catalogue order preserves outstanding `describe` cursors. Failed
publication does not expose unregistered files in the live catalogue.

The invocation manifest binds its final worker checkpoint as well as its native
transcript. A substituted older checkpoint is refused before restoring the
scientific store. An accepted tool call whose network acknowledgement was lost
remains committed work: acknowledgement counts do not replace the checkpoint.
This recovery path requires those recorded bindings; older interrupted runs
without them use their producing revision, rather than having missing bindings
invented during recovery. Ordinary historical completed-result readers retain
their original evidence checks and do not rewrite those results.

The resumed researcher can publish the next unit at the next registered ordinal;
completed-run readers retain their strict inventory checks. Completed calculations are reused as
retained research; no partial verifier or solver state is resumed and no new
scientific authority follows. Changed inputs, corrupt evidence, a different
role/model or a completed run cannot use this recovery path. A deliberate new
scientific question still uses the existing research/feedback handoff instead.
For independent checks, the existing Worker checkpoint retains editable text
drafts and the ordered bindings of completed calculations. Recovery checks the
original request and committed material before creating the successor store;
uncommitted partial files remain in the failed invocation. A committed report
needs delivery only, so recovery does not ask the model to write another report.
Calculations, reports, lattice proposals and research decisions each commit
their completion and resource bindings together. A stopped publication therefore
restores either the preceding state or the complete new unit, including after
lost acknowledgement. Recovery includes the originally advertised input
manifest when a report cites it; its recorded scientific request is unchanged.
This does not turn a generated checker into a qualified method. Interrupted
check runs without these checkpoint fields require explicit selection of their
available material for a fresh inquiry; native recovery does not reconstruct
missing commitments from a transcript. Numerical jobs retain their independent
execution and continuation lifecycle.

### Study files and permissions

The worker snapshots task resources under
`lattice/inputs`, edits only `lattice/drafts`, and freezes submissions under
`lattice/revisions`. The catalogue reader also exposes submitted versions and
lattice proposer responses. `search` retrieves public arXiv metadata with explicit
pagination; `fetch` retains article HTML/PDF and available extracted text.
The API request syntax follows the [arXiv manual](https://info.arxiv.org/help/api/user-manual.html).
These tools use no API key, cookies or inherited proxy credentials. The initial
provider is arXiv-only; it does not establish complete literature coverage.

The shared DSH tool projection includes worker range, length and collection
limits in parameter descriptions when its schema DSL cannot represent them.
The worker still validates the original schema. A rejected check-production
argument reports the actual validation reason so the agent can correct it;
rejection creates no scientific result. Follow `next_offset` through complete
resource pages. Page sizes are interface limits, not scientific selection rules.

`calculate` executes a `.txt` Python draft with explicitly copied input
resources and declared output files. The first backend requires macOS
`sandbox-exec`; other hosts return unavailable, never unconfined execution.

### Calculation environment

The selected interpreter and installed packages are trusted, read-only runtime
inputs. Use a dedicated local environment when adding optional packages; do not
modify another worktree's running numerical/theory environment. Optional
`pypdf` enables confined PDF text extraction; `PyMuPDF` enables original PDF
page viewing in the lattice proposer and check role. Install optional packages
only in the selected dedicated environment, for example
`"$AUTOTQFT_PYTHON" -m pip install pypdf PyMuPDF`. The
[PyMuPDF page renderer](https://pymupdf.readthedocs.io/en/latest/page.html#Page.get_pixmap)
runs inside the same confinement. `read(resource=..., pdf_page=0, dpi=150)`
returns a native image and its source/page metadata, with zero-based page
indices. Supported resolution is 72–300 dpi; ten million raster pixels and
the existing per-file output budget are explicit diagnostic limits. A refusal
does not reduce or crop the page automatically. DSH retains both renderer and
normalized attachment bytes under the run's `session/images`; provider request
projection may rescale again. No numerical allocation changes.

Both roles' `describe` results expose `pdf_dependencies` for the selected
interpreter: `pypdf` for text extraction and `pymupdf` for page rendering. These
booleans report module discovery only. When the task uses original PDFs, qualify
the existing confined text and image paths in that deployment, including page
receiving by its host. On the supported macOS backend, the focused controls are
run with:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -B -m unittest \
  autotqft.realization.lattice_research_test.PdfViewTest
```

A skipped optional test does not qualify the reader. Exercise a selected
scientific source as well when its diagrams or notation matter. Missing optional
software remains an explicit tool nonresult and does not block unrelated research. For matched experiments,
record any symmetric environment adoption and preserve original inputs,
allocations and previous failure records.

NumPy/SymPy serve proposal
diagnostics when installed. Each process has a clean environment and no network,
child-process, other-session or login-file access. It can write only declared
files under `RESEARCH_OUTPUT`; ordinary relative inputs are read-only.
CPU/wall time (at most 60 seconds), per-file output limits and a sampled 2 GiB
RSS threshold bound short diagnostics; transient RSS overshoot is possible.
These are diagnostic budgets, not production numerical budgets or scientific
coverage limits. The retained result reports its limits and nonresults.

### Results and numerical handoff

Original source bytes, code, inputs and results are under `lattice/research`.
`write(name=..., text=..., freeze=true)` also retains a draft there without
requiring a proposal or calculation. Use it for an outcome before submission,
including a scoped stop; freeze referenced trial definitions separately.
Read result resources using the ordinary paginated `read` tool. Research
records are bound into subsequent proposal records and checked on reopen;
they have no independent-check or numerical-evidence authority. A numerical consumer
receives the [physical-only export](../lattice-models/inputs.md#physical-input-for-numerical-consumers) of a
submitted model plus explicitly prepared research hypotheses. It cannot access
an ambient run root or an unregistered proposal/feedback log.

`autotqft-dsh-run.json` records definition-invalid and definition-valid proposals
and response counts separately from category validation. All original bytes,
notes and feedback bindings remain in the run. Session completion is not a
scientific verdict. Inspect the formula/model fidelity and unresolved physical
claims before making any realization claim; a successful definition check does
not establish them.

### Focused checks

```sh
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.realization.lattice_program_test autotqft.realization.lattice_research_test autotqft.dshworker_test
cd integrations/dsh
./node_modules/.bin/tsc -b
./node_modules/.bin/vitest run
```

These commands use the already installed dependencies. In a frozen source copy
with linked dependencies, do not run installation or rebuild the shared dependency
tree while any experiment uses it. Prepare and qualify a separate runtime when
dependencies need to change; completed and running experiments keep theirs.

The composition test uses the actual pinned DSH and worker with a scripted
model; it exercises a bad submission, correction, feedback and denied access.
It is not an actual LLM or numerical result. `AUTOTQFT_LATTICE_SMOKE_INPUT` may
select a prepared real-category task containing the named square-fermion
control and feedback fixtures required by the smoke. With the default fixture,
the category value is transport-only, never a synthetic verifier receipt.

---

[Proposing lattice models](../model-search.md) · [Next · Review a proposal](feedback.md)
