# Numerical research sessions

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Set up a scientific workspace and run an independent study from a Hamiltonian and physical constraints. For direct Python calculations see [numerical operations](../../prototype/autotqft/numerical/README.md).

| Numerical study | Topics |
| --- | --- |
| **[Start a session](#ordinary-file-numerical-research)** | Hamiltonian, physical constraints, files and permissions |
| <a id="python-environments-and-shared-storage"></a><a id="remote-workspaces"></a>**[Prepare the workspace](numerical-research/workspaces.md)** | Python environments, storage and remote workspaces |
| <a id="transport-and-recovery"></a><a id="monitoring-scientific-progress"></a>**[Monitor a calculation](numerical-research/monitoring.md)** | Transport, recovery and scientific progress |
| <a id="resuming-a-session"></a><a id="job-discovery-and-diagnostics"></a>**[Resume a calculation](numerical-research/resuming.md)** | Checkpoints, job discovery and diagnostics |
| <a id="connecting-the-proposal-and-the-numerical-study"></a>**[Connect a study to a proposal](numerical-research/proposals.md)** | Prepare physical inputs and compare the independent assessment with theory |

## Ordinary-file numerical research

The optional `research-files` host gives an agent ordinary scientific files,
an explicitly selected Python environment and the independent command runner.
It does not require a numerical Study or Worker.

**Session configuration.** The local JSON grants
name `workspace`, `read_paths`, `runtime_paths`, `python`, either `pool` or an
explicit `pbs` profile, and the selected job `environment`.

**File access.** These `read_paths` authorize the role's historical access. An individual
`research_run` may select a narrower `read_paths` list for its command, including
`[]` when only the workspace and runtime are needed. Omission keeps all original
grants. Other history remains readable through `research_read`; this selection
does not transfer data or change the invocation's grants. Follow the
[command-input locality boundary](../../prototype/autotqft/execution/PBS.md#project-wide-submission-boundary)
when preparing shared workspaces and eligible destinations for retained-state work.

### Storage on Linux

For Linux numerical commands, add an absolute `working_root` storage base on
verified compute-node-local storage. The adapter derives disjoint data namespaces
from the research workspaces, including default Host roles and separate episodes.
Each new command receives a separate directory within its workspace namespace
as its initial working directory and `AUTOTQFT_WORKDIR`, with
local `HOME`/`TMPDIR`. Keep large arrays and useful retained states there;
write compact progress and final text reports to `AUTOTQFT_WORKSPACE`, the
unchanged shared workspace. Job details expose `working_directory`; record
the actual execution host with it.

**Reusing a state.** Select its path through
the next command's `read_paths` and restrict `eligible_destinations` to nodes
where it is available. `research_read` cannot inspect an unmounted compute-local
directory. Data from other workspaces require explicit read grants; a shared
storage base does not authorize reading all roles' results. Selected data are
validated on the execution node and mounted through retained file descriptors,
including explicitly granted producer data outside the consumer's own namespace.

Use a qualified bubblewrap runtime supporting `--ro-bind-fd` and `--bind-fd` for
fresh commands with selected data or local working directories. Pinning an object
does not freeze concurrent in-place writes; consume ready producer outputs.
Other commands' data are not mounted by default, and no automatic
transfer or deletion is performed. See the
[storage boundary](../../prototype/autotqft/execution/PBS.md#shared-storage-and-numerical-workspaces).

Omitting `working_root` preserves existing workspace behavior. Adding, changing
or removing it for future commands does not relocate or relaunch an already
recorded original. Re-entry retains that original's bootstrap and storage while
still matching command arguments and requirements. It grants no old data access
to new commands; use explicit input grants when receiving historical data from
another namespace. Existing job inspection remains available with an older
confinement runtime.
Keep these grants outside Git; paths and host capacity are
installation choices. Configure the pool with `autotqft.execution.local.configure`
and keep the writable scientific workspace separate from host invocation roots.
Relative grant paths are resolved against the caller's working directory when
the host reads the configuration, before DSH changes directories. Frozen grants
contain absolute locations; the selected Python executable keeps its virtual
environment entry rather than being replaced by its symlink target. On Linux,
the optional `bubblewrap` setting selects the confinement executable. Its
relative path or PATH-selected name (default `bwrap`) is resolved to an absolute
physical location outside the writable workspace before a directory change.
Frozen grants preserve that selection, including `null` when lookup failed;
new execution cannot discover a replacement in the research directory. Missing
confinement still permits existing-file, report and job inspection. For
`research_host` continuation from another directory, use the episode's saved
`runtime.json` as `--runtime`. Its resolved locations preserve the original
workspace, inputs and execution pool. If the episode selected a separate
comparison runtime, also pass its saved `comparison-runtime.json` as
`--comparison-runtime`; both selections are checked before continuing work.
