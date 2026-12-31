# Reference studies

[Lattice models and physical inputs](../lattice-models.md) · [Documentation](../../README.md)

## Known-category realization reference study

This bounded control reuses the normal category writer, the existing pointed
interpretation and lattice v2 example, NumPy's complete dense eigensolver, and
hu's original spectrum diagnostics. It does not require a production ED worker
or modify the physical contract. See the
[design and measured results](../../reports/full-chain-reference-study-2026-09-08.md).

The source repository `liangdonghu/autoTQFT` requires access from its owner.
Without it, read the linked results or try the
[Testset 1 example](../../../examples/testset-1/README.md), which needs no
additional source.

Use the configured Python/Julia environment, including the existing Julia
`JSON` dependency. Ensure the pinned hu object is available; this fetch adds
objects without checking out or modifying hu's branch:

```sh
git fetch --no-tags https://github.com/liangdonghu/autoTQFT.git \
  refs/heads/hu/lattice-numerics-architecture
AUTOTQFT_EXECUTION_THREADS="$AUTOTQFT_JOB_THREADS" \
OMP_NUM_THREADS="$AUTOTQFT_JOB_THREADS" \
OPENBLAS_NUM_THREADS="$AUTOTQFT_JOB_THREADS" \
MKL_NUM_THREADS="$AUTOTQFT_JOB_THREADS" \
VECLIB_MAXIMUM_THREADS="$AUTOTQFT_JOB_THREADS" \
NUMEXPR_NUM_THREADS="$AUTOTQFT_JOB_THREADS" \
BLIS_NUM_THREADS="$AUTOTQFT_JOB_THREADS" \
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.reference_study \
  --output "$AUTOTQFT_WORK/known-category-reference" \
  --hu-git-repo . --max-dimension 256
```

The runner binds source commit `7c6329ed45817c318da4cd6b2d04760374198028`
and checks the module bytes; it does not silently follow a moved branch tip.
Output must be a fresh directory outside the checkout. This particular 2 by 2
control has eight qubits and dimension 256; the command's budget covers that
control only and establishes no typical production size or hard test limit.
No implicit boson cutoff, sector restriction or production dimension cap is
introduced by the reference solver.

Set `AUTOTQFT_JOB_THREADS` to the selected local allocation before this bounded
command. The assignments above apply only to this invocation and its descendants;
they do not change the terminal's subsequent commands. The Julia bridge preserves
the supplied thread environment. This
short reference command does not create a shared C reservation; use the
persistent numerical executor for unattended ED. Do not use its small matrix
timing to rank large or concurrent solvers.

To consume the two already completed category roots from an earlier run, add
`--retained-controls "$AUTOTQFT_WORK/earlier-reference"` and choose a fresh
output directory. The public reader checks those roots without rerunning
category computation. This is downstream use of complete inputs, not partial
solver resume. Output inside either retained category is rejected, including
through a symlink. A failed study keeps completed inputs and diagnostics and
writes `incomplete.json`; it does not become a physical refutation.

Review `report.md` and `report.json`, then `targets.json`, construction choices,
the precomputed study request and each point's proposal, model, conformance,
numerics and local-probe files. `states.npz` retains H, all energies and all
state columns in the declared full product basis; read it with
`numpy.load(path, allow_pickle=False)`. The original hu source, bridge, spectrum
inputs, complete prefix outputs and process log are retained separately.

Focused semantics and failure controls need no native runtime:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.realization.reference_study_test
```

## Cyclic-double construction review

The [construction review](../../design/examples/cyclic-double-proposal-review.md)
provides a claim-scoped generator and an independent finite-action oracle.
With the configured Python environment and `PYTHONPATH=prototype`:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.realization.cyclic_double_example_test
```

The sample's Python entry `model_definition(3)` in
`autotqft.realization.cyclic_double_example` returns the complete physical
document without loading a model template. Interpret or render it through the
existing lattice API. `check_all_columns(document, 3, (2, 2))` compares all
6561 columns against the independent integer-group formula; it builds no dense
matrix and performs no eigensolve. These extents and dimension describe the
selected control, not a default size or production limit.

`match_output(spec, coordinates, 3)` requires an explicit label-to-(flux,charge)
witness and complete scalar data. It checks the declared construction relation,
not category validity or physical realization. Read a completed category through
`category_input.export_category_input` first and retain its evidence root.
The tested known parameter is `pointed_quadratic.Z3_Z3.build_parameter([0,0],1)`;
the existing category writer owns its verification and retention. Use fresh
external output directories for generated views and proposal files. This sample
has no live proposer CLI, discovery campaign or selected new numerical study.

---

[Lattice models and physical inputs](../lattice-models.md)
