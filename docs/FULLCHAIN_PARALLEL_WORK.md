# Full-chain working agreement

This is the current coordination entrypoint for full-chain development. It
assigns development ownership and explains how to deliver and close a change.
[Status](../STATUS.md) owns implemented facts; the
[roadmap](ROADMAP.md#parallel-category-to-lattice-development) owns priority;
[architecture](ARCHITECTURE.md) and the scientific designs own module boundaries.
The earlier C implementation instructions remain in this file's Git history
and its [qualification report](reports/numerical-execution-backend-qualification-2026-09-09.md).

## Objective and active owners

The scientific objective is to propose a lattice Hamiltonian whose low-energy
theory realizes a rigorously verified category's qualified TQFT interpretation,
then obtain finite-size evidence that supports, challenges or leaves that
interpretation unresolved, including evidence for another admissible theory.
Known verified categories suffice. Complete rank/ring enumeration and
new-category discovery do not block this work.

| Work | Current development branch | Ownership |
| --- | --- | --- |
| Full-chain integration and F studies | `research/fullchain-ed-studies` | The integration session owns shared numerical/proposal consumers, reconciliation, integrated qualification and the next reviewable publication. It preserves E's completed research episodes while advancing F. |
| D numerical methods | `research/low-energy-manifolds` | The D session owns solver, candidate-subspace and spectral-coverage changes, their bounded controls and a source-bound delivery. Shared policy/history/execution changes are proposed for integration. |
| C compatibility review | `review/c-df-execution` | A temporary review task checks the delivered D increment against F resource planning and C execution/collection. It separates inherited D code from its own controls and findings. It does not become another integration branch. |
| G proposer capability | Assigned by the integration session when a concrete task is selected | Continue from reviewed integrated source. The old proposer checkout is a retained delivery source, not the current integration owner. A separate branch is warranted only for an independently assigned task. |

Concurrent category/TQFT development stays separately owned. Locate its active
checkout through Git metadata and follow the
[tracking rule](../PROJECT_CONTINUITY.md#track-concurrent-theory-development).
Use public interfaces and complete compatible evidence; preserve its working
source and computations. Complete N/F does not supply missing braiding or
establish a modular physical TQFT.

The branch names above identify responsibilities, not interchangeable source
versions. Read each owner's task and exact source baseline before making a
change. A review checkout containing copied D code is not evidence that D has
been committed or accepted into the shared branch.

## Starting and closing work

Follow the [development-source discipline](../PROJECT_CONTINUITY.md#keep-development-branches-and-run-snapshots-distinct).
Start new shared-consumer work from a selected reviewed commit of the active
integration branch. New theory work follows its own owner. Do not start another
full-chain task by copying an old checkout's entire dirty tree.

Each handoff supplies the information needed to review the actual change:

- the exact base commit and any inherited dependency patch or source manifest;
- the task's own changed files and proposed shared-consumer edits;
- focused checks, retained failure cases, limitations and evidence locations;
- any live worker or runtime dependency that still needs the source path; and
- the receiving branch and task events that need replay through the ledger writer.

Prefer focused commits on the declared baseline. For the existing uncommitted
handoffs, compare against their supplied baseline and preserve the original
source while integrating only the owned delta. `git diff HEAD` includes copied
inherited work and must not be mistaken for that delta. Shared-file conflicts
are resolved on the integration branch, retaining already reviewed behavior.

The receiving session reviews the delivered bytes and checks affected consumers.
Record the accepting commit and qualification in the existing task/report.
Then close that development delivery: subsequent work uses the accepted
baseline, rather than continuing to accumulate changes in its old source copy.
Do not merge independent ledger files verbatim; replay relevant event bodies
through the existing writer without duplicating already represented events.
A source handoff, integrated qualification and publication are distinct states.

## Current handoff boundaries

C's [execution-provenance correction](reports/numerical-execution-provenance-2026-09-09.md)
is already connected to the F branch. Preserve original request/job/result
attribution, historical-read limits and the private raw-request boundary when
reviewing D. The old `fix/numerical-execution-provenance` source is a completed
delivery; its branch head alone does not contain that uncommitted correction.

The pending D delivery and C compatibility review share numerical files.
Compare C's review changes against its declared D baseline, then review the
combined result on the active integration branch. Do not transfer the D patch
twice or accept C's entire dirty tree as a separate implementation. D method
qualification and C execution compatibility have separate completion evidence.

F retains its qualified resource preflight, working-column accounting,
geometry/size requests, original failures and frozen blind analyses. Further
D integration must preserve these consumers. The
[finite-size study report](reports/finite-size-geometry-study-2026-09-10.md)
records the current scientific limitations. A successful C job or a converged
returned frame does not establish complete spectral coverage or a phase.

## Retained source copies and computational dependencies

The following earlier branches no longer select new full-chain development:

| Retained branches | Role |
| --- | --- |
| `integration/category-realization-loop`, `research/proposer-algebra-ablation` | Earlier full-chain/E/G delivery sources. Their inherited dirty files require comparison with the accepted publication snapshots, not a new wholesale merge. |
| `research/numerical-execution`, `research/low-energy-ed` | Original C and D delivery sources, superseded for development by the current owners above. |
| `fix/numerical-execution-provenance` | Original source of the correction already accepted by the active integration branch. |
| `integration/fullchain-checkpoint-20260909`, `integration/theory-publication-20260909`, `integration/lattice-contract-main`, `integration/category-lattice-ed` | Historical publication/review checkpoints already included in local main. |

Retiring a development role does not make its directory disposable. An old
checkout can host a Python environment or DSH dependencies used by newer
runs. Inspect those references and active processes before moving or removing
it. Keep local dependency locations and the physical worktree inventory in
ignored local coordination records; they are not portable repository settings.
No directory removal is part of this working agreement.

Detached worktrees under persistent work storage are calculation, validation
or review snapshots. They are not additional development owners. Preserve
sources needed by running tasks, retained evidence, archive readers or runtime
links. Commit ancestry, a clean working tree and an ended terminal session do
not by themselves establish that a snapshot is removable. Long work follows
the existing [safe-copy rule](INSTALL_AND_OPERATE.md#safe-copy-rule).

## Scientific and execution boundaries

The [numerical input design](design/numerical-input.md) and
[first-round protocol](design/first-round-numerical-protocol.md) remain the
contracts. C owns accepted-job lifetime, resource admission, inspection,
controls and collection. D and the numerical policy own solver choices,
convergence and coverage. Numerical agents choose and assess studies under
those contracts. Lattice proposal does not acquire those responsibilities.
Reuse the reviewed implementation, including hu's qualified source where
applicable, before adding another mechanism.

Development sessions may know the scientific target. The numerical planning
and initial-analysis roles must run in fresh isolated contexts with only
physical inputs and permitted blind history. Target-aware comparison follows
frozen blind evidence. Proposer feedback cannot rewrite that evidence or
control database admission. Neither DSH nor an integrator acquires scientific
acceptance authority from its operational role.

The compute-side scheduler owns admitted work independently of agents,
provider access and network connections. No observer may silently resubmit,
retune or cancel it. Use the existing execution controls and preserve failed,
unknown, refused and unresolved outcomes. Tests use reasonable bounded sizes;
scientific studies have separately justified allocations.

All repository text is English. Local credentials and provider configuration
stay outside Git and delivered source. Any authorized development subagent
must use `gpt-6-astra` with `reasoning_effort: "max"`; follow
[AGENTS.md](../AGENTS.md#delegation) for whether delegation is appropriate.
This agreement neither requires subagents nor creates another agent hierarchy.
