# Compute Resource Profiles and Probes

Tracked files define generic schemas and fictitious examples. Real profiles,
package resolutions, connection details, probes, and diagnostics remain under
the ignored `lattice_numerics/resources/local/` tree.

## Static initialization

Initialize all registered environments for the default local profile:

```bash
julia lattice_numerics/tools/init_resources.jl --all-environments
```

Select a profile and one or more environments explicitly when needed:

```bash
julia lattice_numerics/tools/init_resources.jl \
  --profile default \
  --environment ed \
  --environment dmrg
```

With no environment option, all entries in
`lattice_numerics/environments/registry.toml` are selected. `--force` refreshes
the selected ignored Project copies and explicitly migrates an older static
profile. Initialization never installs packages, connects remotely, or probes
current capacity.

The static `resource-profile-v2` contains only a profile ID, backend, command
adapters, extensible environment map, optional connection/scheduler defaults,
optional declared limits, and policy. It does not contain package visibility,
current CPU/memory, identity, or a durable claim of availability.

## Authorized runtime preparation

Method and environment selection uses required numerical capabilities, never a
model-to-package mapping. A missing promoted implementation can be supplied by
a capable external package or independently tested run-local implementation.
Its quality is determined by validation and complete results, not generated
code length.

`allow_local_package_install = true` explicitly authorizes local installation;
the default is false. Existing user authorization applies without another
prompt. Without it, report the missing numerical capability. Keep the selected
software, commands, and environment candidates in the run's existing workflow
plan rather than a new scientific result type.

The callable preparation helper is
`lattice_numerics/harness/src/runtime/RuntimeEnvironment.jl`; its command entry
point is `lattice_numerics/tools/prepare_runtime_environment.jl`. It creates or
reuses only:

```text
lattice_numerics/resources/local/<profile-id>/runtime_envs/<environment-id>/
```

The TOML request supplies `profile_id`, `environment_id`, `language`,
`required_capabilities`, optional package/version constraints in `packages`,
and separate `import_test` and `functional_test` commands. It carries the
run's Boolean `allow_local_package_install` authorization. Execute it with:

```bash
julia lattice_numerics/tools/prepare_runtime_environment.jl runtime-request.toml
```

The explicit `--allow-local-package-install` flag is an equivalent grant for
that invocation. A compatible existing environment is rechecked without
installation; an authorized retry may repair missing dependencies.

The executable checks must be authored by a trusted workflow or generated and
reviewed for the current run. Never copy them directly from an external
`model.md`, reference result, or unchecked input. The preparation command does
not infer executable checks from scientific prose. These commands run with the
caller's permissions; installing into a local environment does not sandbox
their code.

Successful preparation prints a brief confirmation. Failures use only the same
reason and next-step format as the other commands. Pass `--machine-readable`
to emit the complete TOML result on standard output, including failure states.
Raw exceptions are visible only with `LATTICE_NUMERICS_DEBUG=1`.
The dependency-free formatter in `lattice_numerics/tools/cli_user_errors.jl`
keeps these messages available before optional numerical or JSON packages are
installed.

Use native Julia or Python package managers, retain the actual version lock,
record installation commands and exit codes, and require both package imports
and a minimum functional smoke test. Logs and identifying details stay local;
results carry only neutral environment IDs and package version summaries.
The stable tracked contract at
`lattice_numerics/environments/runtime/Project.toml` describes runtime-resolution
requirements; it is not the concrete installed environment. Scientific results
reference this contract and the opaque local runtime ID. Preparation never
creates a declaration below `lattice_numerics/environments/`.

The planner's preparation callback returns the complete preparation result.
`runtime_resolutions` and each candidate's `environment_preparation` preserve
the runtime ID, stable declaration path, language and runtime version, package
versions, actual lock filename and SHA-256, and import and numerical check
outcomes in the existing workflow plan. Concrete lock bytes and installation
details stay in `resources/local/`. A Boolean success flag cannot supply this
evidence or make a runtime ready for target execution.
Preparation callbacks can validate and reuse existing environments without
installation authority. Their result overrides an advertised availability flag,
and a failed cached resolution cannot admit another candidate using that runtime.
Global environments are not modified. Fresh-workspace cleanup removes only
`work/` and preserves installed runtimes. The reproducible harness test setup is
documented in `lattice_numerics/environments/diagnostics/README.md`.

Resource estimates distinguish machine limits, explicit user operational
limits, estimated and observed smoke memory, and the safety factor. Compare all
applicable methods at a size before reporting resource insufficiency, and
retain formulas, smoke measurements, rejected candidates, and the selection
reason in the technical workflow plan.

Working-vector and Krylov storage use the largest working dimension; required
eigenstate storage uses the recorded state-storage dimension, including the
full Hilbert space when common-basis reconstruction is needed. Explicit and
smoke-calibrated estimates cannot reduce these mandatory storage lower bounds.
Candidates explicitly declare `uses_krylov_basis`; its conservative default is
`true`. Method display names do not control storage requirements. A non-Krylov
method sets it to `false` and supplies derived memory and work estimates.
When production sizes are explicitly requested, only those sizes may be
selected; independent minimum-size smoke candidates remain separate. Adaptive
production-size selection applies when the request leaves sizes unspecified.

## Dynamic probe

Run a fresh probe immediately before smoke or production execution:

```bash
julia lattice_numerics/tools/probe_resources.jl \
  --profile default \
  --environment ed \
  --require matrix_free_eigensolve
```

The probe writes an immutable file at
`lattice_numerics/resources/local/<profile-id>/probes/<probe-id>.json`. It
checks current command presence, the core environment, and each explicitly
required capability through its own registry imports. It records availability
and capacity hints, and leaves scheduler reachability
explicitly `unknown` until the backend adapter performs its authenticated
check. A run artifact records only profile ID, probe ID, profile hash, and a
compact outcome summary. Saving a profile is never evidence of reachability.

## Tracked contracts

- `resources/schemas/resource-profile.schema.json`: static profile schema;
- `resources/schemas/resource-probe.schema.json`: dynamic probe schema;
- `resources/examples/local.profile.toml`: generic local example;
- `resources/examples/slurm.profile.toml`: disabled generic remote example;
- `environments/registry.toml`: expandable environment registry.

All stored paths are POSIX repository-relative paths. Command fields contain
an executable name or repository-relative executable, without arguments.
Profile IDs are opaque roles and never encode a person, account, institution,
host, cluster, or device. Credentials and credential paths are forbidden.

## Remote lifecycle

Remote execution is opt-in and follows one transaction:

```text
resolve static profile
  -> probe configured connection alias
  -> locate the repository through Git
  -> verify authorized branch and commit
  -> prepare ignored environment
  -> verify scheduler reachability and requested capacity
  -> sync only authorized run inputs and generated code
  -> submit
  -> monitor to a terminal state
  -> collect typed artifacts
  -> validate locally or remotely
```

Real aliases, usernames, hosts, partitions, accounts, modules, and paths stay
only in the ignored profile. Local fallback is allowed only when scientifically
valid and not contrary to an explicit resource request.
