# Lattice models and physical inputs

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Inspect a Hamiltonian, specify a target or prepare a model and physical constraints for a numerical study. For a direct calculation, try [Testset 1](../../examples/testset-1/README.md).

| Lattice models | Topics |
| --- | --- |
| **[Inspect a Hamiltonian](#lattice-definition-interpretation)** | Lattice geometry, bases and interactions |
| <a id="category-input-for-realization-proposals"></a><a id="physical-input-for-numerical-consumers"></a>**[Prepare a study](lattice-models/inputs.md)** | Category inputs, physical conditions and numerical inputs |
| <a id="known-category-realization-reference-study"></a><a id="cyclic-double-construction-review"></a>**[Reference studies](lattice-models/reference-studies.md)** | Known categories and cyclic doubles |

## Lattice definition interpretation

The v2 format and public functions are documented in the
[lattice contract](../design/lattice-model-contract-draft.md). With the [core environment](../INSTALL_AND_OPERATE.md#first-installation) loaded, inspect the same input through the individual components or
the unified entry point:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice validate harness/contracts/examples/lattice-v2/square-fermion.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice geometry harness/contracts/examples/lattice-v2/square-fermion.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice local harness/contracts/examples/lattice-v2/square-fermion.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice couplings harness/contracts/examples/lattice-v2/square-fermion.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice model harness/contracts/examples/lattice-v2/square-fermion.json --render --resolved
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.lattice.interpretation_test autotqft.lattice.release_test
```

`geometry` and `local` can inspect their own definitions without interpreting
H. `couplings` resolves their dependencies and prints contribution placements;
its `coefficient_display` strings are for inspection. Python consumers use
the exact scalar objects returned by `resolve_terms` or `interpret`.
`model` without `--render` prints counts. Definition errors exit with status 2.
The entry point constructs no eigenproblem and does not assess a phase.
Runtime uses SymPy 1.14.0 with Python 3.12; the v2 grammar checks in
`release_test` additionally use jsonschema 4.26.0. The
[release guide](../design/lattice-model-v2-release.md) describes the accepted
profile and consumer obligations. The [earlier candidate inputs](lattice-models/reference-studies.md) remain
readable under their own marker; their historical views are not regenerated.

Regenerate a checked view by redirecting `model INPUT.json --render` to the
corresponding Markdown file. The independent source-action tests, not the
renderer, check fidelity to the selected formulas. Package-specific numerical
adapters and their qualification remain separate work.

The claim-scoped hu handoff probe executes a pinned existing Julia worker.
The source repository `liangdonghu/autoTQFT` requires access from its owner. External readers can use the
[scoped result](../reports/lattice-ed-input-conformance-2026-09-07.md) without rerunning the probe.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice.hu_worker_conformance \
  --hu-repository "$AUTOTQFT_HU_SOURCE" \
  --output "$AUTOTQFT_WORK/hu-worker-conformance"
```

Set `AUTOTQFT_HU_SOURCE` to a local repository containing commit
`7c6329ed45817c318da4cd6b2d04760374198028` from
`https://github.com/liangdonghu/autoTQFT`; the probe reads that Git object and
does not fetch or alter its checkout. It uses `JULIA_BIN` and
`JULIA_VERIFY_PROJECT` from the local environment, or explicit `--julia` and
`--project` arguments. The existing Julia project must have a readable manifest;
no package installation is performed. The output directory must be new and
outside this checkout.

Three cases of dimension 4 or 16 run with diagonal/dense representations and
original/diagnostic workers, for 12 executions, each with one thread. This is a
fixed conformance workload, not an ED size limit. `summary.json` binds source,
candidate, derived input, basis map and runtime hashes; its sibling files keep
raw results, matrix observations and logs. See the
[scoped result](../reports/lattice-ed-input-conformance-2026-09-07.md) before treating
the command as evidence for a broader numerical claim.

Check the saved category-to-proposal/request example and its retained exact
pointed interpretation and independent Pauli-action controls:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.lattice.target_handoff_example_test
```

The fixed two-record S1/v2 exporter is retired from current main; its writer
and then-supported reader remain at `61c51c30` and the historical producing
revisions. The generated files under `docs/design/examples/` stay unchanged.
These controls remain in use by the reference study; this is not a deletion
of physical mathematics or independent Hamiltonian checks. For a current
category export use the [public command](lattice-models/inputs.md#category-input-for-realization-proposals), without a fixed S1 member or
hash allowlist. The example tests perform no eigensolve or category search. See the
[handoff review](../reports/category-target-lattice-handoff-2026-09-07.md) for the
selected data, assumptions and missing observations.
