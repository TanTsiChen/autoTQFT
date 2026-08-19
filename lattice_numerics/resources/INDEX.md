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
