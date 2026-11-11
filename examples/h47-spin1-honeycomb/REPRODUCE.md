# Inspecting and reproducing the packaged results

## Lightweight result replay

Use the repository's configured Python environment with NumPy and SciPy, from
the repository root:

```sh
export PYTHONPATH=prototype
python3 examples/h47-spin1-honeycomb/inspect_results.py
```

The script reads the actual source records, derives the three spectral rows,
replays **every** stored 24-site three-cut branch from its raw complex overlaps,
and summarizes all five 32-site cuts. It checks that the ordinary current
small-matrix operation reproduces the stored branch matrices to 1e-12 absolute
error. That tolerance checks replay arithmetic; it is not a topological
acceptance threshold. No overlap is orthogonalized or fitted.

`three_cut_replay` reports the complete coverage separately from the two
displayed principal matrices: 16 initial branches, 16 compact principal
branches and 8 compact narrow-cut alternatives, for a total of 40. A missing
record or inconsistent stored matrix makes the command fail before it writes
derived output.

The checked-in `results.json` can be regenerated with:

```sh
python3 examples/h47-spin1-honeycomb/inspect_results.py \
  --output examples/h47-spin1-honeycomb/results.json
```

With Matplotlib available, regenerate the figure:

```sh
python3 examples/h47-spin1-honeycomb/plot_results.py
```

These commands do not submit jobs, contact remote systems, contract large
wavefunctions or choose new research. They use only this package and the
repository's ordinary small-matrix code. See `VALIDATION.md` for the performed
checks and their limits.

The public-command regression controls run on temporary copies of the evidence:

```sh
python3 examples/h47-spin1-honeycomb/inspect_results_test.py
```

They check complete coverage and unchanged displayed matrices, then remove or
alter the narrow-cut record and require failure without publishing bad output.

## Definition and source review

`model.json` is an ordinary `lattice-model@v2` input. Its starting geometry is
3x3; `MODEL.md` specifies the other periodic quotients and the exact parameter
mapping. The independent literal action and its original numerical comparisons
are in `evidence/01-initial/honeycomb_tools.py` and `validation.json`.
The compact quotient is in study 02's `geometry_tools.py` and
`compact12/instance_physical.json`. All finite cases retain the full local
spin-1 space and use double-precision real/complex numerical arrays.

The original solver/method records document SLEPc GD, complete dense small
blocks, translation reduction, residual checks, independent searches, charge
bounds, and entropy contractions. The initial record includes package versions
in `evidence/01-initial/final_evidence_tables.json`. No full backend is vendored
or modified by this publication.

## What requires additional data or new computation

New contraction of MES entropies from wavefunctions requires the original
state arrays, corresponding basis/column ordering, physical cuts and compatible
contraction routines. Those arrays are not in Git. `array-availability.json`
and the state-audit records identify the referenced objects. Original private
storage locations are deliberately not published.

A new independent ED/DMRG reproduction instead needs an explicitly resourced
calculation using the complete Hamiltonian and literal finite quotient. The
32-site N=8 full support alone contains 49,721,892 configurations; a 16-byte
complex vector on that support occupies about 0.80 GB before any work arrays.
Do not treat the lightweight replay above as a fresh many-body calculation.

The archived method scripts may need original data layout, omitted helper
source and matching numerical interfaces. They are inspectable research source,
not qualified current-main execution entrypoints. No such heavy replay was
started for this export, and the package does not authorize size growth.
