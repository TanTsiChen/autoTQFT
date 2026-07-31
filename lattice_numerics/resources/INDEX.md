# Compute Resource Profiles

This directory defines how numerical workflows describe available compute
resources without embedding collaborator or workstation details in tracked
project files.

## Default behavior

Local execution is the default. From the Git repository root, initialize the
local profile with:

```bash
julia lattice_numerics/tools/init_resources.jl
```

If initialization is required but Julia is not callable, report the missing
dependency and obtain authorization for the proposed installation action. Do
not fabricate a profile or report successful discovery.

The initializer creates
`lattice_numerics/resources/local/default/profile.toml` and a local copy of
`lattice_numerics/environments/dmrg/Project.toml` under
`lattice_numerics/resources/local/default/environments/dmrg/` when they are
missing. Use `--force` to refresh both deliberately:

```bash
julia lattice_numerics/tools/init_resources.jl --force
```

The generated profile is a capability snapshot, and the copied Project file is
the local target for any later package resolution. Initialization does not
install packages, connect to a remote system, or submit work.

The local probe reports a Julia package as `available` when it is discoverable
on the active Julia load path. It reports `cuda_cli` from the presence of
`nvidia-smi`, and reports `slurm_cli` as available only when `sbatch`, `squeue`,
`sacct`, and `scancel` are all present. A production run must still load its
packages and perform a method-specific smoke test.

Resource schema `1.1` adds the ignored local Julia Project reference. An older
preserved profile can be refreshed explicitly with `--force`; the initializer
never overwrites it silently.

## Directory contract

- `lattice_numerics/resources/schemas/resource-profile.schema.json` defines the
  logical profile shape.
- `lattice_numerics/resources/examples/local.profile.toml` is a generic local
  profile example.
- `lattice_numerics/resources/examples/slurm.profile.toml` is a disabled,
  generic remote Slurm example.
- `lattice_numerics/resources/local/` contains collaborator-specific profiles
  and is ignored by Git.

All paths stored in profiles must be POSIX paths relative to the Git repository
root. Command fields contain executable names or repository-relative
executables, never personal absolute paths.

Profile identifiers are opaque role labels. Do not encode a collaborator,
account, host, cluster, institution, or device name in an identifier. When a
run records a resource reference, it uses this non-identifying identifier and
backend only.

Concrete Julia resolution state, including a generated `Manifest.toml`, stays
beside the copied Project file under `lattice_numerics/resources/local/`.
Tracked environment declarations remain machine-independent and are never
instantiated in place.

## Remote resources

Remote execution is opt-in. To configure it, copy the Slurm example to
`lattice_numerics/resources/local/<profile-id>/profile.toml`, replace the
placeholder values, copy the tracked DMRG Project declaration to
`lattice_numerics/resources/local/<profile-id>/environments/dmrg/Project.toml`,
and select that profile explicitly for a run. Resolve packages only in this
ignored local copy.

A saved profile is not evidence that a remote resource is currently reachable.
Before each remote run, verify the connection, scheduler commands, requested
partition, package environment, and requested capacity. A failed probe is an
operational state and must not be interpreted as a scientific result.

Profiles must never contain passwords, tokens, private keys, credential paths,
personal email addresses, or personal filesystem paths. Authentication remains
the responsibility of external SSH and credential tooling.

## Selection order

1. Use `lattice_numerics/resources/local/default/profile.toml` unless the run
   explicitly selects another profile.
2. Resolve every selected profile under `lattice_numerics/resources/local/`.
3. Probe the selected resource immediately before execution.
4. Fall back to local execution only when that fallback is scientifically valid
   and the user has not required the selected remote resource.
