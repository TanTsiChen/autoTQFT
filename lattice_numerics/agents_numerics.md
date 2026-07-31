# `lattice_numerics` Agent Entry Point and Execution Contract

> Before analyzing, modifying, or running a calculation in
> `lattice_numerics/`, an agent must read this file in full. This file is both
> the sole entry point and the end-to-end execution contract. If the agent
> cannot read or comply with it, the agent must stop and report the blocker.

## 1. Scope and core principles

- This contract governs only `lattice_numerics/`. Unless the user explicitly
  authorizes a broader scope, the agent must not modify any other repository
  directory.
- After receiving an explicit calculation request, the agent is responsible
  for model resolution, code generation, validation, smoke execution,
  production execution, monitoring, result verification, and reporting. It
  must not stop after generating code or a submission script and hand the
  remaining work back to the user.
- The agent may pause for user action only when a missing physical or numerical
  choice would materially change the physical problem, numerical claim, or
  evidentiary scope; credentials or external authority are missing; dependency
  installation has not been authorized; a resource remains unavailable; or
  continuing would create an external effect outside the request's scope.
- Scientific correctness takes priority over speed and resource consumption.
  Timeout, resource exhaustion, scheduler failure, dependency failure, and
  implementation failure are execution states, not physical conclusions.
- Never predetermine a numerical result from the model name, an expected
  answer, or an analytic solution. Never silently remove states, momentum
  sectors, scan points, or accuracy requirements.
- Generated programs, inputs, intermediate files, checkpoints, logs, and
  results belong entirely to the run workspace and must not enter Git.

## 2. Sources of authority and read order

Interpret requirements in the following order:

1. the current user request;
2. the authoritative specification and selected indexed method binding of the
   model under `lattice_numerics/models/`;
3. the selected method's workflow, configuration conventions, and output
   schemas under `lattice_numerics/library/`;
4. the compute-resource profile explicitly selected for the current run; and
5. portable conservative defaults.

If two layers conflict, do not choose silently. State the conflict and its
scientific or operational effect. The agent may fill in only defaults that do
not change the meaning of the problem.

Use demand-driven routing at startup; do not load the entire knowledge base:

1. read `lattice_numerics/models/INDEX.md`, then the target model
   specification; if that model's `methods/INDEX.md` registers a binding for
   the selected method, read only that binding;
2. read `lattice_numerics/library/INDEX.md`;
3. read `lattice_numerics/library/dmrg/INDEX.md` or
   `lattice_numerics/library/ed/INDEX.md`, according to the selected method;
4. load only the workflow, example, configuration guidance, and schema needed
   for the current task; and
5. inspect `lattice_numerics/resources/INDEX.md` and resolve the selected
   resource.

Each model's `model.md` defines only the physical problem, lattice, local
degrees of freedom, boundary conditions, parameters, and canonical indexing.
The model directory's `methods/` tree contains only the bindings required to
map that model into a numerical representation, such as an MPS ordering or a
basis map. A binding must not duplicate the Hamiltonian or contain solver
parameters. Generic solver controls, parallelization, output formats, and
resource selection belong to the method library or run configuration.
`lattice_numerics/library/<method>/` must not own authoritative bindings for a
concrete model. Files under `examples/` may use a small model to demonstrate a
generic solver API, but they are not authoritative sources of model knowledge.

## 3. Path and privacy contract

- Every filesystem path stored in a project file must be a POSIX path relative
  to the Git repository root and must begin with `lattice_numerics/`.
- Do not store absolute paths, personal home directories, drive-letter paths,
  `..` paths, a fixed repository location, or a fixed remote working
  directory.
- At runtime, programs must discover the repository root through Git and
  resolve absolute paths only in memory. They must not depend on the launch
  directory.
- Remote execution must likewise discover the repository root through Git on
  the remote system. Do not write a remote absolute path into configuration or
  run metadata.
- HDF5-internal dataset names and mathematical object paths are not filesystem
  paths and are exempt from the repository-path format above.
- Except for unsynchronized resource files under
  `lattice_numerics/resources/local/`, no project file may contain user or
  computer information. This includes names, email addresses, usernames,
  hostnames, personal aliases, local paths, operating-system snapshots,
  hardware or node models, total capacity, connection details, and snapshots
  of locally installed packages.
- Run metadata under `lattice_numerics/work/` records only a resource-profile
  identifier with no identity-bearing meaning. It must not copy a username,
  hostname, cluster name, institution name, connection detail, or hardware
  identity. If an existing local profile name contains such information, the
  run record must use a neutral alias; the alias mapping remains only under
  `lattice_numerics/resources/local/`.
- Generated programs must not proactively print user identity, host identity,
  environment variables, depot paths, absolute executable locations, or
  system information. If an external scheduler or runtime emits raw
  diagnostics containing machine information, store those diagnostics only
  under
  `lattice_numerics/resources/local/<profile-id>/diagnostics/<run_id>/`.
  `lattice_numerics/work/` may retain only structured events and diagnostic
  summaries with those fields removed.
- Credentials, tokens, private keys, and passwords must not be written to any
  file under `lattice_numerics/`. Connections must use system credential
  management and secret-free profile identifiers.

## 4. Compute-resource discovery

The local machine is the default resource. When a calculation is started for
the first time:

1. check `lattice_numerics/resources/local/default/profile.toml`;
2. if it does not exist and Julia is callable, run
   `julia lattice_numerics/tools/init_resources.jl`;
3. the initializer also copies the current tracked DMRG environment
   declaration into
   `lattice_numerics/resources/local/default/environments/`; treat package
   status in the profile only as a capability hint for the load path used
   during probing, then activate the local Project referenced by the profile
   and probe the core dependencies again; and
4. load a remote profile only when the current task explicitly selects that
   remote resource.

If initialization is required but Julia is not callable, report
`DEPENDENCY_MISSING`, describe the proposed Julia installation action, and
request the required authorization. Do not fabricate a resource profile or
claim that discovery succeeded.

`lattice_numerics/resources/local/` must remain ignored by Git. Initial
discovery records capabilities only; it does not install software, connect to
a remote system, or commit files.

A resource profile is configuration, not proof of current availability. Probe
the capabilities actually required by every run:

- a local run checks Julia, core packages, CPU, memory, and any requested
  optional acceleration;
- a remote run checks connectivity, the remote Git worktree, the Julia
  environment, scheduler, queue, and requested hardware;
- a run that does not need a GPU must not fail because a GPU is unavailable;
- a run that does not need a remote resource must not initiate SSH; and
- an optional capability becomes a launch requirement only when the active
  workflow explicitly requires it.

When a dependency is missing, do not silently switch environments or install
it automatically. Explain the missing dependency, the corresponding
declaration under `lattice_numerics/environments/`, the local Project
referenced by the profile, and the proposed installation action. Continue
after obtaining the required authorization.

## 5. Run workspace

Create the following tree for every calculation:

```text
lattice_numerics/work/<model>/<method>/<run_id>/
├── run.toml
├── generated/
├── inputs/
├── checkpoints/
├── outputs/
├── logs/
└── scratch/
```

Directory responsibilities are:

- `lattice_numerics/work/<model>/<method>/<run_id>/run.toml`: model, method,
  inputs, solver configuration, resource-profile identifier, and execution
  stage (`smoke` or `production`);
- `lattice_numerics/work/<model>/<method>/<run_id>/generated/`: the generated
  Julia program and optional scheduler script for this run;
- `lattice_numerics/work/<model>/<method>/<run_id>/inputs/`: normalized inputs
  and any required small input data;
- `lattice_numerics/work/<model>/<method>/<run_id>/checkpoints/`: recoverable
  execution state;
- `lattice_numerics/work/<model>/<method>/<run_id>/outputs/`: final structured
  results;
- `lattice_numerics/work/<model>/<method>/<run_id>/logs/`: structured program
  logs, scheduler status, and diagnostic summaries without machine
  information; and
- `lattice_numerics/work/<model>/<method>/<run_id>/scratch/`: regenerable
  temporary files.

Create directories only when needed; do not commit placeholders merely to
preserve empty directories. Code, configuration, logs, results, and
intermediate data must not be written back into `lattice_numerics/models/` or
`lattice_numerics/library/`.

## 6. Automatic end-to-end execution

After receiving a calculation request, the agent must proceed continuously
through this state machine:

1. **resolve**: determine the model, method, physical inputs, solver inputs,
   output requirements, and resource profile;
2. **prepare**: create the run directory and `run.toml`, recording every
   automatically supplied non-scientific default;
3. **generate**: generate the single implementation for this run and an
   optional submission script from the model specification, any selected
   model-owned method binding, and the method contract;
4. **validate**: check syntax, dependencies, parameter ranges, agreement
   among the model, any selected binding, and the code, paths, and the expected
   output schema;
5. **smoke**: execute the smallest valid calculation with the same code and
   environment;
6. **production**: after the smoke run passes, start the production
   calculation with the requested parameters; do not make an unrecorded change
   to code or solver semantics between the two stages;
7. **monitor**: after launching a local process or scheduler job, continue
   checking until it reaches a terminal state while reviewing its exit code,
   standard output, and standard error;
8. **verify**: mechanically read back the output and check its schema, counts,
   shapes, ordering, finite values, input mappings, and method-required
   scientific invariants; and
9. **report**: report the terminal state, verification result,
   repository-relative result paths, the resource-profile identifier actually
   used, important numerical warnings, and a reproducible command.

The agent must not treat "job submitted," a zero process exit code, or the
existence of an output file as sufficient evidence of completion. A run is
`COMPLETED` only after production terminates successfully and output
verification passes.

The following run states are recommended; their meanings must not be
collapsed:

- `PREPARING`
- `SMOKE_RUNNING`
- `PRODUCTION_RUNNING`
- `COMPLETED`
- `FAILED`
- `TIMEOUT`
- `RESOURCE_UNAVAILABLE`
- `DEPENDENCY_MISSING`
- `OUTPUT_INVALID`
- `UNRESOLVED`

After a failure, preserve diagnostic evidence first. Then fix any
determinable implementation or configuration problem and resume from the
earliest affected stage. Never obtain a green status by weakening scientific
requirements, reducing required outputs, or hiding a failure.

## 7. Common requirements for generated code

- Import only packages directly used by the implementation. Optional
  dependencies must not become global prerequisites for every method.
- Use English in file headers and reference the authoritative model file, any
  selected model-owned method binding, the method workflow, and current
  `run.toml` with repository-relative paths.
- The model, lattice, boundary conditions, parameter parsing, and actual
  construction must agree.
- Obtain run parameters from `run.toml` or an explicit command-line interface.
  Do not duplicate the main program for different parameter values.
- Record a fixed random seed or the policy used to generate it. Randomness must
  not prevent reproduction or reconstruction of state mappings.
- Give every numerical bound an explicit semantic role. Do not conflate
  physical problem scope, lossless-transformation limits, search controls, and
  execution stopping conditions into one kind of "threshold."
- Do not construct unnecessary dense objects or save large debugging data that
  can be reconstructed from canonical outputs.
- Use English for keys, statuses, and value descriptions in structured output.
- Write final canonical structured results through temporary files, mechanical
  readback, and controlled replacement; preserve or restore the preceding
  valid result on failure. Append and promptly flush incremental logs. Use
  independent recoverable transactions for checkpoints. Do not mechanically
  apply final-result replacement rules to logs.

## 8. DMRG routing

A DMRG task must read:

- `lattice_numerics/library/dmrg/INDEX.md`;
- `lattice_numerics/library/dmrg/WORKFLOW.md`;
- the target model specification;
- the DMRG binding registered in the target model's `methods/INDEX.md`, when
  present; and
- the applicable configuration and output schemas, plus any configuration
  guidance or example selected for the current run.

Core constraints include:

- use Julia, `ITensors.jl`, and `ITensorMPS.jl`;
- the current production-artifact contract also uses `HDF5.jl` and `JSON3.jl`;
  they belong to the selected output workflow and are not machine-wide
  baseline requirements;
- solve the ground-state and excited candidate states sequentially, using all
  `n - 1` previously returned states to construct the orthogonality or penalty
  constraint for candidate `n`;
- distinguish the solver's objective energy from the physical energy of the
  original Hamiltonian;
- return every requested candidate state and construct reconstructible
  discovery-order and sorted-order mappings based on physical energy;
- `E_cut` is the requested number of candidate states to retain and must not be
  interpreted as an energy threshold;
- a result obtained at finite `Dmax` must not claim to provide a complete
  spectrum;
- every candidate must pass the configured sweep-energy convergence criterion
  and record the completed sweep count, final energy change, tolerance, and
  pass result; a normal solver return alone is insufficient;
- run the smallest valid smoke calculation first, then use the same
  implementation for production; and
- read back and validate every state, energy, index mapping, and output schema.

Read `lattice_numerics/library/dmrg/workflows/modular_s.md` only after the user
explicitly requests Modular S. That post-processing workflow must use
validated input states, preserve the basis mapping, and validate geometric
cuts, orthonormalization, matrix shapes, and final complex-matrix output. Do
not attach it automatically to an ordinary DMRG request.

## 9. ED routing

An ED task must read:

- `lattice_numerics/library/ed/INDEX.md`;
- `lattice_numerics/library/ed/WORKFLOW.md`;
- the target model specification; and
- the applicable configuration and output schemas, plus any configuration
  guidance or example selected for the current run.

`lattice_numerics/library/ed/INDEX.md` currently marks ED as
specification-only: there is no promoted implementation and no independent
tracked environment declaration. Therefore the current entry point must not
create an ED production run, borrow the DMRG environment, or present
unvalidated generated code as a completed result. It must report the missing
implementation and environment as `UNRESOLVED`. Continue with the ED contract
below only after that index explicitly records that the implementation,
environment, and smoke validation have all been promoted.

Core constraints include:

- prefer a matrix-free Hamiltonian action and do not construct the full
  Hamiltonian when the problem size does not permit it;
- detect translation or other symmetries direction by direction from the
  actual Hamiltonian terms and index mappings of the current run, never from
  the model name;
- construct auditable mappings for every allowed symmetry sector and never
  silently discard a sector;
- make the globally merged low-energy states deterministically reconstructible
  from the per-sector output;
- CPU or GPU is an implementation and resource choice, not part of an ED model
  definition; check CUDA only when the selected implementation explicitly
  requires it; and
- record convergence, residuals, sector mappings, and incomplete states.
  Resource exhaustion must not be interpreted as evidence that an eigenstate
  does not exist.

## 10. Results, completion, and reporting

The final report must include at least:

- the model, method, and normalized inputs;
- run status and exit information;
- smoke and production results;
- the resource-profile identifier actually used;
- repository-relative paths to generated code, logs, and final results;
- mechanical output-verification results;
- limitations from convergence, truncation, finite size, finite bond
  dimension, or Krylov incompleteness; and
- when incomplete, the next executable recovery action.

A scientific summary may rely only on validated output. Any interpretation of
numerical near-degeneracy, topological sectors, phase transitions, or other
physics must state its criterion and the source of its tolerance. It must not
be inferred from a filename or an expected answer.

## 11. Git and knowledge promotion

- `lattice_numerics/work/` and `lattice_numerics/resources/local/` must remain
  ignored by Git.
- A calculation must not automatically commit or push.
- An ordinary calculation does not modify the tracked knowledge base. Only
  when the user requests library development or maintenance may a validated,
  reusable item with no run-identity information be promoted into
  `lattice_numerics/models/`, `lattice_numerics/library/`, or
  `lattice_numerics/environments/`. The resource layer may promote only a
  generic schema or fictitious example. Real local and remote profiles always
  remain under `lattice_numerics/resources/local/`.
- Add every promoted file to its nearest `INDEX.md`, then verify again that the
  model, method, resource, and work layers remain separated.
- Never promote a run-specific code copy, log, result, checkpoint, or personal
  resource profile into tracked content.

## 12. Mandatory acceptance checks after modification

After modifying tracked content under `lattice_numerics/`, run at least:

```bash
git diff --check
git diff HEAD --check
git diff --cached --check
git status --short
git diff --name-only HEAD
git ls-files --others --exclude-standard lattice_numerics
rg -n '[\p{Han}]' lattice_numerics
rg --hidden --no-ignore --files lattice_numerics
git check-ignore lattice_numerics/work/probe
git check-ignore lattice_numerics/resources/local/probe
```

Acceptance requires:

- no modified path falls outside the user-authorized scope;
- the Han-character scan reports no tracked project file;
- a separate scan of the complete project file set, excluding
  `lattice_numerics/resources/local/`, confirms that it contains no absolute
  filesystem path or personal or machine information;
- the complete file listing contains no machine-generated metadata file, and
  ignore rules do not conceal such a file;
- every new knowledge item is reachable from the appropriate `INDEX.md`;
- probe paths under both `lattice_numerics/work/` and
  `lattice_numerics/resources/local/` are ignored;
- Julia sources and configuration files pass syntax or parse checks;
- the smallest tests relevant to the change pass; and
- the complete diff has been reviewed, with no generated artifact or personal
  resource file in the pending change set.
