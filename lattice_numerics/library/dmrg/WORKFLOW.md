# DMRG Workflow Contract

## Purpose

This contract governs generated finite-system DMRG calculations implemented
with Julia, ITensors.jl, and ITensorMPS.jl. A model specification supplies the
physics. An optional model-owned DMRG binding supplies only the
model-to-MPS representation map. A run configuration supplies numerical
choices. A selected resource profile supplies execution commands, an ignored
local Julia Project reference, and capacity.

The workflow produces numerical candidate states. It does not turn a
finite-bond-dimension search into a proof of spectral completeness.

## Inputs and authority

Resolve conflicting information in this order:

1. the current user request;
2. the selected model specification under `lattice_numerics/models/`;
3. the selected model's indexed DMRG binding, when present;
4. the run configuration and this method contract;
5. the explicitly selected compute-resource profile;
6. portable method defaults.

Never infer model parameters from a directory name or an expected analytic
answer. Never infer resource availability from a static profile alone.

The run configuration must declare:

- model identifier and model parameters;
- lattice sizes and boundary conditions when they are not fixed by the model;
- requested candidate count `E_cut`;
- maximum bond dimension `Dmax`;
- sweep schedule, SVD cutoff, and observer settings;
- excited-state orthogonality penalty;
- numerical energy-clustering tolerance;
- deterministic or recorded random-seed policy;
- output schema version; and
- selected resource profile.

Values whose suitability depends on the Hamiltonian energy scale, especially
the orthogonality penalty and energy-clustering tolerance, require explicit
review. They must not be hidden in a submission wrapper.

The convergence observer is mandatory for a completed result. It records the
solver-reported objective energy after every completed sweep. A candidate
passes the declared operational convergence criterion only after at least
`minimum_completed_sweeps` and when the absolute objective-energy change
between its final two completed sweeps is no greater than
`energy_change_tolerance`. Reaching the maximum sweep count or returning
normally from the solver does not by itself establish convergence.
Configuration validation must confirm that the total scheduled sweep count is
at least `minimum_completed_sweeps`.

After TOML parsing, the configuration must validate against
`lattice_numerics/library/dmrg/schemas/dmrg-run-config-v1.schema.json`.

## Repository and run paths

Find the Git repository root at runtime. Persist all project paths as POSIX
paths relative to that root. A generated run uses:

```text
lattice_numerics/work/<model>/dmrg/<run_id>/
├── run.toml
├── generated/
│   ├── main.jl
│   └── submit.slurm
├── inputs/
├── checkpoints/
├── outputs/
├── logs/
└── scratch/
```

The scheduler file is optional and is generated only when the selected
resource requires a scheduler. Source code must resolve the run directory from
an explicit argument or repository-root-relative configuration. It must not
depend on the shell's current directory.

Generated metadata must not contain user names, host names, credentials,
personal directory names, or absolute filesystem paths.
Generated programs must not emit environment dumps or machine identity. If an
external scheduler or runtime produces raw diagnostics containing such data,
keep those diagnostics under
`lattice_numerics/resources/local/<profile-id>/diagnostics/<run_id>/` and
write only a sanitized structured event and repository-relative diagnostic
reference into the run log.

## Code generation gate

Generate one parameterized Julia entry point for the run. Before execution,
check that it:

- imports only packages it directly uses;
- constructs the lattice, site indices, Hamiltonian terms, and MPO from the
  selected model specification;
- constructs the physical-degree-of-freedom to MPS-position map from the
  selected model's indexed DMRG binding when present, and records the explicit
  validated map;
- obtains numerical settings from `run.toml`;
- keeps model construction visibly separated from the reusable solver flow;
- writes only below its run directory; and
- has no analytic spectrum, degeneracy, sector, or topology encoded as an
  acceptance condition.

Compare the generated Hamiltonian term count and support table with independent
counts derived from the model geometry. A mismatch blocks execution.

## Sequential state search

Let the requested candidate count be `E_cut`.

1. Solve the first state with the package-standard ground-state DMRG call.
2. For candidate `n > 1`, call the package-standard excited-state DMRG
   interface with all `n - 1` previously returned MPS objects. Passing only the
   most recent state is incorrect.
3. Use an independent initial MPS and observer for every candidate. Use the
   same reviewed sweep settings for all candidates unless the run
   configuration explicitly defines a candidate-dependent schedule. Record
   completed sweep count, final absolute objective-energy change, declared
   tolerance, and whether the convergence criterion passed.
4. Retain both energies:
   - the solver's penalty-objective energy; and
   - the physical energy recomputed as the expectation value of the original
     Hamiltonian.
5. Sort and interpret the spectrum using physical energy only. The objective
   energy is diagnostic and must never be labelled as a Hamiltonian
   eigenenergy.
6. Record overlaps with earlier states as diagnostics. Do not silently reject
   or retry a returned state using an undeclared overlap threshold.
7. Complete all `E_cut` requested candidates before producing a successful
   final artifact.

Sort final candidates by `(physical_energy, discovery_index)`. Preserve a
bijective mapping among discovery index, sorted position, objective energy,
physical energy, and stored MPS object.

## Numerical interpretation

The set returned by sequential excited-state DMRG at finite `Dmax`, finite
sweep count, and finite `E_cut` is a set of discovered numerical candidates.
It does not certify that no lower state was missed in the full Hilbert space.

A suspected numerical ground-state group may be summarized by comparing sorted
physical energies with the configured clustering tolerance. The summary must:

- retain every returned state in the canonical output;
- report its criterion and observed energy spread;
- be labelled as a finite-parameter numerical grouping; and
- avoid importing a known degeneracy from the model's analytic solution.

An operational timeout, scheduler failure, missing dependency, or
non-convergence is not a scientific negative result.

Passing the sweep-energy criterion is necessary for a `COMPLETED` result, but
it is only evidence of operational DMRG stability at the declared settings. It
does not prove an exact eigenstate, a global variational optimum, or spectral
completeness.

## Smoke gate

Before a production run, execute a valid small calculation using:

- the same generated Julia source;
- the same environment and package set;
- the same solver-setting semantics; and
- the same execution path selected for production.

The smoke configuration may reduce physical sizes, `Dmax`, `E_cut`, or
resources, but every reduction must be explicit in its own configuration. A
smoke run passes only when:

- the process reaches a terminal success state;
- all requested candidates complete;
- every candidate passes the declared sweep-energy convergence criterion and
  records its evidence;
- every reported energy is finite;
- stored states can be read back;
- the state count and ordering map are consistent; and
- the metadata and artifact schemas validate.

If generated source, the environment, or solver semantics change, repeat the
smoke run.

## Production execution and monitoring

After the smoke gate passes:

1. launch production on the selected resource;
2. monitor until the local process or scheduler job reaches a terminal state;
3. inspect stdout, stderr, workflow events, sweep progress, bond dimensions,
   truncation information, elapsed time, warnings, and errors;
4. if execution fails, preserve evidence, repair the single generated source or
   configuration, and repeat the smoke gate; and
5. never change scientific parameters or silently resubmit merely to obtain a
   successful scheduler status.

Scheduler completion and a zero exit code are necessary but insufficient.
Scientific completion additionally requires artifact validation.

## Output contract

Write output first to temporary files in
`lattice_numerics/work/<model>/dmrg/<run_id>/outputs/`, read them back fully,
and replace canonical run artifacts only after validation.

The JSON sidecar must validate against
`lattice_numerics/library/dmrg/schemas/dmrg-result-v1.schema.json`.

The output validator must independently confirm for every candidate that
`completed_sweeps >= minimum_completed_sweeps`,
`final_absolute_energy_change <= tolerance`, and the recorded tolerance and
minimum sweep count equal the active run configuration. JSON Schema validation
alone cannot establish these cross-field comparisons.

The canonical HDF5 root contains:

- `state_count`, equal to `E_cut`;
- `physical_energies`, ordered by sorted position; and
- `states/state_0001` through `states/state_NNNN`, each holding the
  corresponding MPS.

Keep objective energies, discovery-order energies, sorting maps, solver
settings, per-candidate convergence evidence, state diagnostics, timings,
validation results, and the numerical ground-group summary in a compact JSON
sidecar. Record the tracked environment declaration path, not the local
Manifest or installed-package snapshot. Do not duplicate MPS, MPO, or large
tensor data in JSON.

The JSON sidecar must also contain one `mps_lattice_specification` object
constructed from the same in-memory records used to build the sites and MPO.
At minimum it records:

- schema version and explicit periodic/open geometry;
- coordinate and winding conventions;
- local degree-of-freedom types;
- deterministic MPS ordering;
- a complete MPS-position-to-physical-site table;
- sparse physical adjacency;
- the resolved Hamiltonian operator-factor table; and
- named validation checks.

Geometry metadata must scale with the site, adjacency, and operator-factor
counts. It must not contain tensor copies, wavefunction amplitudes, user or
machine identity, or absolute filesystem paths.

## Completion gate

Report a DMRG run as completed only after all of the following hold:

- the requested `E_cut` candidates were returned;
- every candidate passed the configured sweep-energy convergence criterion,
  and its recorded tolerance and minimum sweep count agree with `run.toml`;
- physical and objective energies remain distinguishable;
- physical energies and stored states share the same deterministic order;
- every stored MPS reads back with the expected site count and local spaces;
- discovery, sorting, and ground-group mappings are bijective and consistent;
- the lattice/MPO geometry object passes its named validations;
- the final HDF5 and JSON agree; and
- terminal execution evidence contains no unresolved error.

The final report must state the numerical scope (`Dmax`, `E_cut`, sweep
settings, tolerances), the resource profile and backend actually used, output
paths relative to the repository root, and the finite-parameter completeness
limitation.
