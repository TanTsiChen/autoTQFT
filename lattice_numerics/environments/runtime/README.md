# Runtime Environment Contract

This stable declaration supplies the structured-record and hashing capabilities
used to describe a dynamically prepared Julia or Python environment. It does
not declare that any numerical package is installed, and it is never changed
or instantiated by a calculation.

A scientific artifact keeps its opaque local `environment_id` and references
`lattice_numerics/environments/runtime/Project.toml` as its `declaration_path`.
The selected numerical software is resolved separately under ignored
`lattice_numerics/resources/local/<profile-id>/runtime_envs/<environment-id>/`.
Do not create a tracked environment directory for each local resolution or
copy a generated Project, Manifest, or requirements lock into this directory.

Pass the complete `prepare_runtime_environment` result to the planner. The
existing run-local workflow plan retains the local environment ID, this stable
declaration path, language, actual interpreter version, package version map,
lock filename and SHA-256, requested capabilities, and import and independent
functional check outcomes. Only a matching available resolution with passing
checks admits the selected implementation. Raw commands, logs, caches, and
lock contents remain in local resources; a lock hash is portable evidence of
their exact bytes, not a substitute for retaining those bytes locally.

Julia runtime resolutions use only their local `Project.toml` and
`Manifest.toml`. Alternate or versioned manifests, `JuliaProject.toml`, and
Project-level manifest or workspace overrides are rejected before execution.
Before any package installation or repair, Julia's native environment reader
must confirm those canonical locations. Version capture repeats that check,
and a final native-reader check hashes the actual active Manifest. A file
named `Manifest.toml` is insufficient if Julia would select another lock.

Julia package installation must produce a native `Manifest.toml`. A stdlib-only
environment may instead capture an observed empty resolution after the actual
child reports its Julia version, `Pkg.dependencies()` is empty, and the parsed
local Project has no dependencies. That path writes an empty versioned Manifest
without installation or registry access. A nonempty package request cannot use
it. Python resolutions retain the version-pinned `requirements.lock` obtained
from the local environment. Both paths require real import and numerical
functional checks before reporting availability.
