"""Thin standard Hermitian block solves; physical accuracy/coverage belong to ED.

SLEPc owns iteration, orthogonalization, locking and restart. This adapter only
binds double Hamiltonian actions, initial vectors, documented native parameters,
progress and complete/partial candidate returns. No recovery algorithm lives
here. A PETSc process has one scalar type; select the matching installed build
before its first solve. Independent ED jobs already have separate processes.
"""

import os
from pathlib import Path
import re
import sys

import numpy as np

from autotqft.numerical.precision import require_double_dtype


def runtime(dtype):
    """Load the matching native scalar build without changing physical arithmetic."""
    require_double_dtype(dtype, 'SLEPc Hamiltonian')
    dtype = np.dtype(dtype)
    import petsc4py
    import slepc4py
    loaded = sys.modules.get('petsc4py.PETSc')
    if loaded is None:
        scalar = 'COMPLEX' if dtype.kind == 'c' else 'REAL'
        arch = os.environ.get(f'AUTOTQFT_PETSC_{scalar}_ARCH')
        if arch is None:
            # Multi-architecture petsc4py/slepc4py is a standard installation
            # layout. Read its declared native build metadata before loading
            # either extension; C need not understand native scalar types.
            config = petsc4py.get_config()
            available = slepc4py.get_config().get('PETSC_ARCH', '').split(os.pathsep)
            for candidate in config.get('PETSC_ARCH', '').split(os.pathsep):
                header = Path(config['PETSC_DIR'])/candidate/'include/petscconf.h'
                if candidate not in available or not header.is_file():
                    continue
                definitions = header.read_text()
                complex_build = bool(re.search(r'^#define PETSC_USE_COMPLEX 1$', definitions, re.M))
                double_build = bool(re.search(r'^#define PETSC_USE_REAL_DOUBLE 1$', definitions, re.M))
                if double_build and complex_build == (dtype.kind == 'c'):
                    arch = candidate
                    break
        petsc4py.init(args=[], arch=arch)
        slepc4py.init(args=[], arch=arch)
    from petsc4py import PETSc
    from slepc4py import SLEPc
    if np.dtype(PETSc.ScalarType) != dtype or PETSc.RealType != np.float64:
        raise ValueError('SLEPc requires a matching real-double or complex-double PETSc build. '
                         'Select it before process initialization; do not cast the Hamiltonian '
                         'to fit the runtime. Separate scalar types use independent ED jobs.')
    return PETSc, SLEPc


def basis_size(dimension, count, *, method='lobpcg'):
    """Standard block search workspace, independent of a physical multiplicity."""
    if (type(dimension) is not int or type(count) is not int or not 1 <= count < dimension
            or method not in {'lobpcg', 'gd'}):
        raise ValueError('Invalid finite Hermitian eigenpair count.')
    # Recovery uses more standard Ritz workspace; neither choice changes k.
    return min(dimension, max(64, 16*count) if method == 'gd' else max(40, 4*count))


def workspace_bytes(dimension, count, dtype, *, method='lobpcg'):
    """Workspace for the selected standard double Hermitian solve, in O(1).

    This follows the adapter's native basis configuration, with no generalized
    metric or deflation space. Operator/preconditioner storage and callbacks, retained
    input arrays and process runtime are caller-owned and excluded. See the
    native-memory qualification report for allocation lifetimes and RSS checks.
    """
    require_double_dtype(dtype, 'SLEPc workspace')
    dtype = np.dtype(dtype)
    basis = basis_size(dimension, count, method=method)
    if method == 'lobpcg' and dimension < 5*count:
        raise ValueError('SLEPc block LOBPCG requires dimension >= 5*block_size.')
    # LOBPCG: EPS basis, Z(3k), X/R/P/AX (4k), optional Y(k),
    # preconditioned residual W(k) and temporary projected A*Z (3k).
    # Standard GD has V/AX/auxBV (3*basis), correction vectors and returned
    # columns. Complex GD uses native VECS/VecMDot and columnwise H actions;
    # real GD keeps native MAT without the observed complex packing cost.
    if method == 'lobpcg':
        columns = basis+12*count+4
    else:
        columns = 3*basis+8*count+8
    live = dtype.itemsize*dimension*columns+128*max(3*count, basis)**2
    # Freed native/BLAS allocations can remain in the process RSS. This spare
    # capacity is separate from simultaneously live arrays; it is not another
    # solve or the sum of sequential phase peaks. Output/accuracy workspace is
    # smaller than the native peak for this adapter's admissible dimensions.
    spare = live//2 if dtype.kind == 'f' else live
    return live+spare


def _numerical_failure(error, petsc):
    """Distinguish native numerical breakdown from input, binding and code errors."""
    seen = set()
    while error is not None and id(error) not in seen:
        seen.add(id(error))
        if isinstance(error, petsc.Error):
            code = error.ierr
            message = str(error)
            lapack_info = re.search(r'LAPACK[^\n]*?info[ =]+([1-9][0-9]*)', message)
            if code in {72, 82, 91} or (code == 76 and lapack_info):
                return {'error_code': code, 'message': message}
        error = error.__cause__ if error.__cause__ is not None else error.__context__
    return None


def solve(operator, initial, count, *, method, absolute_tolerance, max_iterations, seed,
          preconditioner=None, observer=None, stop_requested=None):
    """Return native candidates from block LOBPCG or block generalized Davidson.

    Both methods solve the original standard Hermitian problem for its smallest
    algebraic eigenvalues. No projected state is removed from the Hilbert space.
    ``initial`` is None or zero through k physical columns. Native initialization
    orthogonalizes them, drops dependent directions and fills missing directions
    using the native random generator; do not prepare a second full block here.
    Native convergence is a diagnostic: the consumer must independently check
    every requested pair, and must not infer lowest-index coverage from residuals.
    """
    require_double_dtype(operator.dtype, 'SLEPc Hamiltonian')
    n = operator.shape[0]
    basis = basis_size(n, count, method=method)
    if (operator.shape != (n, n)
            or type(max_iterations) is not int or max_iterations < 1
            or type(seed) is not int or seed < 0
            or not np.isfinite(absolute_tolerance) or absolute_tolerance <= 0):
        raise ValueError('Invalid standard Hermitian block-solver input.')
    if initial is not None:
        require_double_dtype(initial.dtype, 'SLEPc initial block', real=operator.dtype.kind == 'f')
        if (initial.ndim != 2 or initial.shape[0] != n or initial.shape[1] > count
                or not np.all(np.isfinite(initial))):
            raise ValueError('Initial vectors must be finite columns in the action coordinates, at most k.')
    # GD's expansion block is distinct from nev and the initial subspace.
    # EPSSetUp_XD requires nev + blocksize <= ncv. Close to a full spectrum,
    # shrink only that documented expansion parameter, never the request.
    block_size = min(count, basis-count) if method == 'gd' else count
    restart_size = min(basis-block_size, max(6, count)) if method == 'gd' else None
    if method == 'lobpcg' and n < 5*count:
        raise ValueError('SLEPc block LOBPCG requires dimension >= 5*block_size.')
    PETSc, SLEPc = runtime(operator.dtype)
    calls, block_calls, observation_failures = 0, 0, 0

    def observe(**event):
        nonlocal observation_failures
        if observer is not None:
            try:
                observer({'phase': 'native_solver_progress', 'kernel': 'slepc_'+method,
                          'requested': count, 'matvecs': calls, 'block_actions': block_calls,
                          **event})
            except Exception:
                observation_failures += 1

    def apply(vectors):
        nonlocal calls, block_calls
        require_double_dtype(vectors.dtype, 'SLEPc action input', real=operator.dtype.kind == 'f')
        values = operator @ vectors
        require_double_dtype(values.dtype, 'SLEPc action output', real=operator.dtype.kind == 'f')
        if values.shape != vectors.shape or not np.all(np.isfinite(values)):
            raise ValueError('Hamiltonian action returned invalid values.')
        width = vectors.shape[1] if vectors.ndim == 2 else 1
        calls += width
        block_calls += int(vectors.ndim == 2)
        if calls == width or calls//128 != (calls-width)//128:
            observe(basis_limit=basis)
        return values

    class Action:
        def mult(self, mat, x, y):
            y.array[:] = apply(x.array_r)

        def productSetFromOptions(self, mat, producttype, a, b, c):
            return producttype == 'AB' and mat == a and b.getType() in {'dense', 'seqdense'}

        def productSymbolic(self, mat, product, producttype, a, b, c):
            product.setType(PETSc.Mat.Type.DENSE)
            product.setSizes((a.getSizes()[0], b.getSizes()[1]))
            product.setUp()

        def productNumeric(self, mat, product, producttype, a, b, c):
            product.getDenseArray()[:] = apply(b.getDenseArray())

    class Preconditioner:
        def apply(self, pc, x, y):
            values = preconditioner @ x.array_r
            require_double_dtype(values.dtype, 'SLEPc preconditioner output',
                                 real=operator.dtype.kind == 'f')
            if values.shape != x.array_r.shape or not np.all(np.isfinite(values)):
                raise ValueError('Preconditioner returned invalid values.')
            y.array[:] = values

    a = PETSc.Mat().createPython([n, n], context=Action(), comm=PETSc.COMM_SELF)
    a.setUp()
    eps = SLEPc.EPS().create(comm=PETSc.COMM_SELF)
    initial_vectors = []
    output = None
    try:
        eps.setOperators(a)
        eps.setProblemType(SLEPc.EPS.ProblemType.HEP)
        eps.setType(method)
        eps.setWhichEigenpairs(SLEPc.EPS.Which.SMALLEST_REAL)
        eps.setDimensions(nev=count, ncv=basis)
        eps.setTolerances(tol=absolute_tolerance, max_it=max_iterations)
        eps.setConvergenceTest(SLEPc.EPS.Conv.ABS)
        # GD grows/restarts a basis. Native VECS avoids dense complex basis
        # products whose changing-width workspaces can dominate process RSS.
        # Keep the block LOBPCG path on native MAT; this changes storage and
        # contraction calls, not either eigensolver's algorithm or accuracy.
        vector_storage = method == 'gd' and operator.dtype.kind == 'c'
        eps.getBV().setType(SLEPc.BV.Type.VECS if vector_storage else SLEPc.BV.Type.MAT)
        native_seed = int(np.random.SeedSequence([seed, 0x534C4550, count]).generate_state(1)[0])
        random = eps.getBV().getRandomContext()
        random.setSeed(native_seed)
        random.destroy()
        if method == 'lobpcg':
            eps.setTrueResidual(True)
            eps.setLOBPCGBlockSize(count)
        else:
            # GD rejects the true-residual flag. ED recomputes physical H V-E V
            # after either native method; this flag never replaces that check.
            eps.setGDBlockSize(block_size)
            eps.setGDInitialSize(count)
            # Retain the requested Ritz window across standard GD restarts.
            # Its tiny-space default can retain only one vector; with a
            # narrowed expansion block that loses a degenerate partner.
            # This documented native setting changes no iteration algorithm.
            eps.setGDRestart(restart_size, 1)
        st = eps.getST()
        st.setType(SLEPc.ST.Type.PRECOND)
        ksp = st.getKSP()
        ksp.setType(PETSc.KSP.Type.PREONLY)
        pc = ksp.getPC()
        if preconditioner is None:
            pc.setType(PETSc.PC.Type.NONE)
        else:
            pc.setType(PETSc.PC.Type.PYTHON)
            pc.setPythonContext(Preconditioner())
        for column in (() if initial is None else initial.T):
            vector = a.createVecRight()
            vector.array[:] = column
            initial_vectors.append(vector)
        eps.setInitialSpace(initial_vectors)
        # EPS takes native references and releases them after inserting the
        # initial space into its basis. Release our temporary references now,
        # so these extra full-length vectors do not survive the entire solve.
        while initial_vectors:
            initial_vectors.pop().destroy()

        def monitor(eps, iteration, converged, energies, errors):
            if iteration == 1 or iteration % 10 == 0:
                # Native methods may leave zero/one placeholders after their
                # first unconverged column unless track-all is enabled. Report
                # only the evaluated leading prefix, not those placeholders.
                # GD may test only its current improvement block. Even the
                # next unconverged entry can still be the initialized 1.0.
                evaluated = min(len(errors), converged+(method == 'lobpcg'))
                observe(iteration=iteration, native_converged=converged,
                        candidate_energies=[float(complex(x).real) for x in energies],
                        residual_prefix_count=evaluated,
                        estimated_residuals=[float(x) for x in errors[:evaluated]])
        eps.setMonitor(monitor)
        requested_stop = False
        control_error = None
        if stop_requested is not None:
            def stopping(eps, iteration, limit, converged, requested):
                nonlocal requested_stop, control_error
                reason = SLEPc.EPS.ConvergedReason
                # Preserve EPSStoppingBasic's ordinary completion and limit.
                if converged >= requested:
                    return reason.CONVERGED_TOL
                if iteration >= limit:
                    return reason.DIVERGED_ITS
                try:
                    stop = bool(stop_requested())
                except BaseException as exc:
                    # Unwinding through a native callback bypasses LOBPCG's
                    # solver-local workspace cleanup. Return through its normal
                    # stopping path, then propagate the original control error
                    # before extracting any scientific result.
                    control_error = exc
                    return reason.CONVERGED_USER
                if stop:
                    requested_stop = True
                    return reason.CONVERGED_USER
                return reason.ITERATING
            eps.setStoppingTest(stopping)
        failure = None
        try:
            eps.solve()
        except Exception as exc:
            if control_error is not None:
                raise control_error from None
            failure = _numerical_failure(exc, PETSc)
            if failure is None:
                raise
        if control_error is not None:
            raise control_error from None
        returned = min(count, eps.getConverged())
        energies = np.empty(returned, dtype=np.float64)
        states = np.empty((n, returned), dtype=operator.dtype)
        output = a.createVecRight()
        for j in range(returned):
            value = complex(eps.getEigenpair(j, output))
            if value.imag != 0:
                raise ValueError('Native Hermitian eigensolver returned a nonreal eigenvalue.')
            energies[j] = value.real
            states[:, j] = output.array_r
        # EPSGetEigenpair already follows EPSSetWhichEigenpairs. Preserve that
        # native order without an advanced-index copy of every returned vector.
        reason = int(eps.getConvergedReason())
        status = ('native_numerical_failure' if failure else
                  'stopped_by_caller' if requested_stop else 'returned'
                  if reason > 0 and returned == count else 'native_partial_return')
        native = {'library': 'slepc', 'version': '.'.join(map(str, SLEPc.Sys.getVersion())),
                  'petsc_version': '.'.join(map(str, PETSc.Sys.getVersion())),
                  'algorithm': 'block_LOBPCG' if method == 'lobpcg' else 'block_generalized_Davidson',
                  'scalar_dtype': np.dtype(PETSc.ScalarType).name,
                  'basis_storage': eps.getBV().getType(),
                  'status': status, 'reason': reason, 'failure': failure,
                  'requested_count': count, 'returned_count': returned,
                  'block_size': block_size, 'basis_limit': basis,
                  'restart_size': restart_size, 'native_converged_count': eps.getConverged(),
                  'max_iterations': max_iterations, 'iterations': eps.getIterationNumber(),
                  'native_tolerance': absolute_tolerance, 'numMatvecs': calls,
                  # Stored estimates can differ from the residuals of the
                  # final vectors. Reading them performs no extra H action.
                  'residual_estimates': [float(eps.getErrorEstimate(j)) for j in range(returned)],
                  'native_rng_seed': native_seed,
                  'block_actions': block_calls, 'observation_failures': observation_failures,
                  'scope': 'native candidates; physical accuracy and spectral coverage remain consumer checks'}
        observe(iteration=eps.getIterationNumber(), native_converged=returned, status=status)
        return energies, states, native
    finally:
        if output is not None:
            output.destroy()
        for vector in initial_vectors:
            vector.destroy()
        eps.destroy()
        a.destroy()
