# Inspect or reproduce the example

Run commands from the repository root in a qualified Python environment.
The producing framework source is pinned in [EXPORT-NOTES.md](EXPORT-NOTES.md).
Use the repository's maintained environment and shared remote execution route
for the heavy stages; this example contains no cluster or account settings.

## Small local checks

NumPy is sufficient to inspect the published scalar evidence:

```sh
python3 examples/fibonacci-spin-bilayer/inspect_results.py
```

The model/operator check additionally needs the repository's normal scientific
Python dependencies. It constructs only local matrices and model metadata:

```sh
PYTHONPATH=prototype python3 examples/fibonacci-spin-bilayer/reproduce.py model-check
```

These commands neither generate the 134-million-dimensional physical basis
nor solve a spectrum. They do not classify the phase.

## Full computation, staged explicitly

Use Python with NumPy, SciPy, SymPy, Numba, petsc4py and slepc4py, and the
repository's qualified native mathematical libraries. Real/complex numerical
data use float64/complex128. Choose thread and memory resources through the
shared executor for each command. The original six ED jobs used 16 threads
each and approximately **113.5 CPU-slot hours** in total; M=0 jobs took
roughly 1.8–2.0 hours each. This is a historical cost, not a runtime promise.
The observed peak RSS was about 8.50 GB, with incomplete sampling. Leave
headroom for coordinates, solver workspaces and native allocations.

Set `FIBONACCI_OUTPUT` to your writable results directory. With no override,
the scripts use the ignored `examples/fibonacci-spin-bilayer/run-output/`.
Keep this output separate from `evidence/`. All stages use the same output
directory and the same qualified source/environment. The commands below are
payloads to execute on the chosen compute resource, not commands to launch
blindly on a workstation or login host.

First generate complete computational supports and maps; no physical sector
is removed from the question:

```sh
PYTHONPATH=prototype python3 examples/fibonacci-spin-bilayer/reproduce.py coordinates 0
PYTHONPATH=prototype python3 examples/fibonacci-spin-bilayer/reproduce.py coordinates 1
```

Solve each of K=00,10,11 in M=0 and M=1. For example:

```sh
PYTHONPATH=prototype python3 examples/fibonacci-spin-bilayer/reproduce.py solve 0 00
PYTHONPATH=prototype python3 examples/fibonacci-spin-bilayer/reproduce.py measure 0 00
```

Repeat those explicit stages for `(0,10)`, `(0,11)`, `(1,00)`, `(1,10)`,
and `(1,11)`. Independent blocks can run concurrently when aggregate resources
permit; measurement of a block follows its completed solve. Original requests
were six roots in each M=0 block and two in each M=1 block, with seeds recorded
in the driver and deliveries. Original M=0 returns were 5/4/4, not six each.
Inspect returned counts, residuals and coverage rather than treating a changed
number of converged roots as either a phase change or automatic failure.

After receiving and inspecting the new spectrum, the following explicit
command studies columns 0 and 1 of the saved M=0,K=00 block. It reproduces the
original fixed-span measurement; it is not a generic rule to choose two states
for an arbitrary model:

```sh
PYTHONPATH=prototype python3 examples/fibonacci-spin-bilayer/reproduce.py mes
PYTHONPATH=prototype python3 examples/fibonacci-spin-bilayer/reproduce.py landscape
```

`mes` performs the substantial physical contractions and entropy search.
`landscape` uses only resulting small tensors and coefficients. Its conclusions
must be associated with the newly generated state accuracy. Source gauges,
optimizer basins and floating-point trajectories can differ from the original;
compare the corresponding physical quantities and conventions, not byte
identity. Do not replace the original evidence with a new run.

## Replay the published small-array analysis

To replay the landscape without any physical-state arrays, copy the shipped
`evidence/0021/*.json` to a fresh output directory's `mes/` subdirectory,
set `FIBONACCI_OUTPUT` to that output directory, and run `landscape` above.
This reruns the complete Bloch-purity stationary analysis and raw-overlap
construction from delivered coefficients. It checks their arithmetic,
not the original eigensolves or independent physical contractions.
