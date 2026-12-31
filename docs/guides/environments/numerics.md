# Numerical calculations

[Scientific environments](../environments.md) · [Documentation](../../README.md)

## Numerical environment setup

Numerical research owns its ED/DMRG interpreters, native solvers, math-library
linkage, per-command threading and scientific controls. A remote
[PBS command](../../../prototype/autotqft/execution/PBS.md) selects that qualified
environment explicitly; it does not load theory's Julia or verifier settings.
Models and physical conditions, retained states and their numerical readers keep
their existing interfaces. No category target or new scientific result format
is introduced by selecting a remote execution destination.

### Iterative exact diagonalization

The [small dense examples](../../../examples/testset-1/README.md) use NumPy.
Matrix-free ED uses a native PETSc/SLEPc build together with the
[Python bindings](../../../requirements-numerical.txt). Select the scalar
type of the represented Hamiltonian. A real symmetric action needs real
double precision and a complex Hermitian action needs complex double
precision. Use separate processes for the two builds.

For a new environment, the following micromamba example selects the real build and MPICH. Run it in a separate shell with the [core configuration](../../INSTALL_AND_OPERATE.md#first-installation) loaded. Binary packages depend on the platform. Inspect the resolved builds before accepting the installation.

```sh
ed_prefix="$AUTOTQFT_WORK/ed-real"
micromamba create -p "$ed_prefix" -c conda-forge \
  'python=3.12' 'mpi=*=mpich' 'petsc=3.25.4=real*' 'slepc=3.25.1=real*' \
  'petsc4py=3.25.4' 'slepc4py=3.25.1' 'numpy=2.5.1' 'scipy=1.18.0' \
  'libblas=*=*openblas' pip
export AUTOTQFT_PYTHON="$ed_prefix/bin/python"
"$AUTOTQFT_PYTHON" -m pip install -r requirements.txt
```

For a complex build, change `ed-real` to `ed-complex` above. Replace `real*` with `complex*` in **both** native library specifications and use `np.dtype("complex128")` in the probe below. Use a fresh process when switching builds. The [2 × 3 honeycomb example](../../reference/numerics.md#solve-for-low-energy-states) uses this complex build.

The [DSH recovery test](../../../integrations/dsh/docs/checks.md#checks)
uses the real build. The Worker starts with a restricted environment that
omits `HOME`. From the repository root, check that MPI can initialize under
this condition and that both libraries load.

```sh
env -u HOME PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -B - <<'PY'
import numpy as np
from autotqft.realization.slepc_solver import runtime

petsc, slepc = runtime(np.dtype("float64"))
print(petsc.ScalarType, petsc.Sys.getVersion(), slepc.Sys.getVersion())
PY
```

If MPI reports `Unable to get the user home directory`, select a build
that can initialize without the user's home directory. A real-double
PETSc/SLEPc environment linked against MPICH passed this check and the
recovery test on macOS.

### Reuse and binary installation before compilation

The default is to reuse a suitable installed environment. If a change is needed,
prefer a maintained binary distribution that supplies a compatible Python,
NumPy, SciPy and native math stack together, such as a suitable Conda/Anaconda
environment. Source compilation is a fallback for an identified missing build
or capability, not the first response to a missing command or an unexpected
BLAS backend.

1. Inspect the compute platform, site instructions, shared software, environment
   modules and existing Conda prefixes. `conda env list` describes environments
   known to that installation; it is not a complete inventory of site software.
   Check package/build metadata before creating another environment.
2. Distinguish an unloaded environment from an absent installation. A compiler
   missing from `PATH` does not show that it is uninstalled. Inspect the site's
   initialization script/module and compiler installation; for example, Intel
   Fortran may be available as `ifx` even when `ifort` is absent. Load the selected
   environment in the job rather than modifying global shell configuration.
3. If the installed versions do not meet the scientific code's requirements,
   use the existing package manager to inspect a binary installation plan in a
   new prefix. Select the math backend as part of that plan. Do not overwrite
   an active environment, silently replace Conda's math stack with pip wheels,
   or change numerical algorithms to accommodate an unsuitable old package.
   A separately qualified dependency update is preferable to rebuilding solely
   to preserve incidental versions from an earlier experiment; record the new
   resolved versions and do not claim the original environment is unchanged.
4. Compile only the component for which the available binaries lack a required
   feature or compatible build. Record that concrete gap, the source version,
   build options and resulting libraries. Check the upstream build instructions
   and the already installed compiler/runtime before installing another toolchain.

For compatible compute nodes with a shared software filesystem, install once
in a shared prefix and reuse it. Different jobs and agent sessions do not need
separate package installations. Node-local working directories hold scratch,
wavefunctions and MPS data; they are not a reason to replicate environments.
Separate environments are justified by actual OS/architecture/ABI or dependency
differences, not by the number of nodes. Keep package installation and scientific
computation off login nodes where the site requires compute allocations.

After qualification, retain the resolved package/build list, actual library
observations and the command needed to select the environment. Reuse this record;
do not rebuild or rerun the full qualification for every job. Concrete prefixes,
hosts, accounts and activation paths belong in private deployment configuration.
See Conda's [environment management](https://docs.conda.io/projects/conda/en/stable/user-guide/tasks/manage-environments.html)
for prefix selection and exports. This is an installation workflow, not a new
runtime controller or scientific admission gate.

### Native runtime qualification

The person or agent creating or changing a numerical environment owns its
runtime configuration and verification. A **qualified numerical environment**
means that the selected package builds, actual native math libraries and
numerical controls have been checked for the intended compute host. Successful
imports, matching package versions or correct small numerical results alone do
not establish that the intended backend and thread configuration are in use.
The core installation checker does not perform this native-runtime qualification.

Select the backend for the **actual compute host**, independently of the
agent/submission host. CPU vendor and OS matter; `x86_64` alone does not identify
Intel hardware.

| Compute platform | Deployment choice | Per-job library settings |
| --- | --- | --- |
| Intel CPU on an OS supported by the selected MKL release | MKL-backed BLAS/LAPACK | `MKL_NUM_THREADS`, `OMP_NUM_THREADS` |
| Apple Silicon/macOS | A qualified supported build, such as Accelerate or OpenBLAS | `VECLIB_MAXIMUM_THREADS` or `OPENBLAS_NUM_THREADS`, according to the actual linkage |
| Other platforms | A supported, maintained native backend qualified with the numerical operations | Corresponding library settings; for example, `OPENBLAS_NUM_THREADS` for OpenBLAS |

Use compatible package builds, following the upstream
[NumPy](https://numpy.org/doc/stable/building/blas_lapack.html) and
[SciPy](https://docs.scipy.org/doc/scipy/building/blas_lapack.html) instructions
where a build is needed. Installing MKL, setting `MKL_NUM_THREADS`, or adding a
library search path does not convert a package linked to another backend.
Keep the BLAS integer ABI compatible with downstream extensions such as TeNPy;
integer ABI is distinct from floating-point precision.

Check `numpy.show_config()`, `scipy.show_config()` and the actual native
libraries used by TeNPy and the selected eigensolver in the intended execution
environment. Confirm applicable thread settings before numerical imports, and
retain the observations with the selected ED/DMRG numerical controls. Resolve
backend/configuration mismatches before describing the environment as qualified.
`threadpoolctl` supplies observations for supported runtimes; an empty result
does not establish absent BLAS or serial execution, in particular for Accelerate.
Thread configuration is distinct from an enforced job-wide CPU limit; see the
[execution semantics](../../../prototype/autotqft/execution/README.md#cpu-and-thread-semantics).

Qualify changed native builds in independent cold processes as well as repeated
calls, using representative operation shapes and real/complex inputs. For an
MPS runtime, include retained-state loading, unchanged-ray canonicalization and
the affected measurement consumer. After a native factorization failure, retain
the failing input and check reconstruction independently; a successful later
call does not repair the earlier result. Package version equality does not imply
equal native builds. Where possible, compare builds at the same versions to
separate backend changes from package upgrades. Correct the environment rather
than bypassing canonicalization, relaxing accuracy or retrying until an answer
agrees. These checks belong to environment qualification, not every measurement;
see the reproduced boundary in [#611](https://github.com/TanTsiChen/autoTQFT/issues/611).

Research agents normally reuse the supplied qualified environment. Revisit its
configuration when changing dependencies or investigating contrary execution
evidence; do not reinstall or repeat qualification for each experiment. C starts
the selected command and sets its per-job thread environment; it neither selects
nor qualifies the math library. Qualify replacements separately before using
them for new commands, preserving environments used by active jobs. Keep concrete
host settings and environment paths in ignored local configuration.

---

[Scientific environments](../environments.md) · [Next · Environment profiles](profiles.md)
