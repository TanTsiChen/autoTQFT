# Prepare a study

[Lattice models and physical inputs](../lattice-models.md) · [Documentation](../../README.md)

## Category input for realization proposals

Export one supported immutable retained category, using the configured
environment and `PYTHONPATH=prototype`:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_input \
  "$AUTOTQFT_RETAINED_CATEGORY" --output "$AUTOTQFT_WORK/category-input.json"
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_input \
  "$AUTOTQFT_RETAINED_CATEGORY" --format markdown \
  --output "$AUTOTQFT_WORK/category-input.md"
```

Set `AUTOTQFT_RETAINED_CATEGORY` to one finite-symmetry retained-result
directory or a complete positive primary-verification directory containing
`RECEIPT.json`, not a campaign parent, arbitrary N/F/R file or unqualified
external record. The primary-proof route supports scalar/matrix N/F and N/F/R
without claiming identity or inventing construction provenance. Output parents must already exist and
output files must be fresh. The CLI rejects output inside the retained root,
including through a directory symlink. Omitting `--output` writes to stdout.
Keep outputs outside the checkout and retain the original evidence root. Both
views carry the full category input; the exporter does not perform a physical TQFT
interpretation or eigensolve. See the
[input boundary](../../design/category-proposal-input.md) for scope and next consumers.

The focused test generates small complete categories through the real
writer/verifier, so it requires the configured native exact runtime:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.realization.category_input_test
```

This test also checks read-only export, preserved origin and algebraic-root
values, corrupt/missing evidence, matching human/JSON views and fresh-output
behavior. It also checks V4 and recorded Z/2 x Z/4 maps against complete N,
wrong/duplicate/missing coordinates, explicit rejection of retired v2 storage, original
construction reads and explicit task-resource transport. Current Worker
complete-proof retention is checked against one real verification call and
a later identity failure. The presented-input suite checks the direct CLI,
fresh output and optional-information failure boundaries. Exporting an already
retained v4 archive starts no native process or constructor.
For needed older data, perform a one-time conversion using its producing Git
revision and compare complete scientific data and the actual consumer. Current
main has no v2/v3 reader and never migrates implicitly on read. Preserve original
files; unsupported storage is not a negative category verdict. See the
[conversion qualification](../../reports/theory-contract-redundancy-audit-2026-09-23.md#one-current-storage-format).
Complete primary-proof reads also start no native process or constructor.
Matrix navigation exposes the full ordered multiplicity bases and exact blocks;
missing unit coordinates are Kronecker identities. Fusion-only input carries no R.

For retained constructions, `export_category_input(root)["construction_context"]`
supplies the small index. `category_input.read_category_input(root)` returns the
checked view and advertised original artifact bytes for either supported product.
The old `finite_symmetry.read_retained_artifact` operation is scoped to original
compact archives, not the new proof product. The existing lattice-task `resources` argument
accepts `(flat_name, "reference", raw_bytes)`; full-chain owns automatic staging.
Never promise task access to unstaged files or use provenance-only code
references as current-source fallbacks. The index alone is not an archive.

The N-only controls require no native runtime:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v \
  autotqft.realization.category_input_test.FusionGroupMapTest
```

For a frozen test copy, load machine-local environment configuration from its
own checkout before changing directories if it derives paths from the current
directory. A snapshot nested under work storage must explicitly retain the
real external data/depot root in its ignored local environment; a path derived
as the checkout's sibling can instead select an empty depot. Then select the
frozen source/project and run the pinned runtime probe before complete-category
tests. Do not change dependency pins to repair
a launch-path error.

## Physical input for numerical consumers

Prepare the v2 consumer view on the trusted proposal/handoff side:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice.numerical_input \
  harness/contracts/examples/lattice-v2/square-fermion.json \
  --output "$AUTOTQFT_WORK/numerical-model.json"
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice.numerical_input \
  harness/contracts/examples/lattice-v2/square-fermion.json --render \
  --output "$AUTOTQFT_WORK/numerical-model.md"
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.lattice.numerical_input_test
```

Output files must be fresh and their parent must exist. The JSON remains
`lattice-model@v2`; the Markdown renders the transferred definition, including
resolved supports. Retain the source privately for identifier/unit correspondence.
Only the generated view belongs in numerical input. This command neither runs
numerics nor creates an isolated agent session. The focused tests check model
semantics and information transfer without an eigensolver. See the
[input boundary](../../design/numerical-input.md) for scope and limitations.

The [independent numerical operations](../../../prototype/autotqft/numerical/README.md)
consume this contract and joint physical conditions directly. The
[retained numerical benchmarks](../../../harness/benchmarks/numerical/README.md) use
`prepare_numerical_study(model, physical_conditions)`; their developer identities
and expected physics must stay outside the numerical agent's input. Focused
receiving uses `autotqft.lattice.numerical_input_test`, the framework-free
`autotqft.lattice.physical_conditions_test` and the actual native consumers in
`autotqft.numerical.physical_conditions_test`.

---

[Lattice models and physical inputs](../lattice-models.md) · [Next · Reference studies](reference-studies.md)
