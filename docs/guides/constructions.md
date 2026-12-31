# Families of fusion categories

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Construct representation categories from groups, refine scalar data or study cyclic near-group examples. Check the assumptions for each family before reusing a construction.

| Construction | Topics |
| --- | --- |
| **[Representation categories and scalar refinements](#representation-categories)** | Group inputs and refinements |
| <a id="cyclic-near-group-constructions"></a>**[Cyclic near-group examples](constructions/cyclic.md)** | Construct the category data and verify the result |

## Representation categories

The closed three-group GAP trial replays at the preserved qualification source
named in the [control-owner report](../reports/theory-control-owner-contraction-2026-09-11.md).
From that checkout, its historical
`prototype/gap_rep_character_fusion_trial_candidate_test.py RETAINED_TRIAL.json`
checks the complete character/full-N record without GAP or a new producer.
This is not a command in the current checkout and never rewrites the record.
Current complete representation-category construction uses the shared Python
owner. For example, after loading the local environment, write a **fresh**
untrusted output outside the checkout:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.completion.representations dicyclic OUTPUT.json --parameter 5
"$AUTOTQFT_PYTHON" -B -m autotqft.completion.representations affine OUTPUT.json --parameter 5
"$AUTOTQFT_PYTHON" -B -m autotqft.completion.representations a4 OUTPUT.json
```

Use a distinct new output for each command. `dihedral` also accepts an integer
parameter; `--name` changes only descriptive metadata. Each result still needs
the ordinary closed-object verifier and applicable identity owner. Construction
does not invoke a verifier or admit a category. Full native verification and
known-minute-scale regression run from a fixed copy with the configured Julia
runtime; broader parameter costs require their own preflight. The consolidated
native consumer is `prototype/jl/finite_group_matrix_rep_category_test.jl`,
including the original scalar and matrix equations, negatives and progress
controls. The old native producer and thin generation/replay commands are
retired; their completed records and producing sources remain unchanged.
No replacement GAP exporter is added, and A4 matrix identity remains separate.

The same Python owner exposes `quantum_double(group="S3", cyclic_cocycle=1)`
and `quantum_double(group="A4", cyclic_cocycle=p)` for `p` equal to 1 or 2.
These are selected cyclic-quotient twists, not arbitrary cocycles or gauging.
The default zero parameter preserves untwisted outputs. Nonzero values refuse
the ordinary `with_construction_data` and `orthonormal` exports: projective
actions and a nontrivial ambient associator need their own compatible data.
Pass the complete returned spec to `evidence.category verify` with
`--scope NFR`; no proposal parameter or runtime-family
choice is needed. The qualified rank-14
cases take about 15 seconds to construct and 102--114 seconds to verify/retain,
before actual receiving. Reuse their recorded qualification; new scientific
work uses a fixed source, fresh output and meaningful internal progress.

The scoped `gauging` program is a different, parent-bound operation. Use its
`list_retained` verb to select a complete original-gauge D(A4) with cyclic
cocycle power zero (untwisted) or the selected power one, then:

```json
{"parent_id":"<retained result or receipt id>","section":[0,1,3,2]}
```

For the original power-one parent, add `"cyclic_cocycle":1`; omission selects
power zero. The parameter must match the complete retained parent tables, not
only its fusion rules or display name. Other powers are not supported.

Pass that object to `gauging.propose` and the returned `candidate_record_id`
to `gauging.validate`. Optional `slots` is exactly 1. The section must be a
transposition on 0,1,2,3; conjugation supplies the action. Other parent gauges,
arbitrary actions and cocycles remain unsupported. Validation binds every
parent coordinate, constructs crossed/equivariant module lineage and complete
rank-21/multiplicity-two N/F/R, then uses the ordinary exact proof/retention
path. It is known-long work: use frozen source and a fresh durable run root.
The existing matrix splitting basis supplies a checked mathematical reduction,
not verifier authority. Power one uses projective graded modules and an
explicit associator; its graded splitting basis is not ordinary group
representation metadata. Its qualified public path took about 616 seconds,
including exact proof and final retained-result checks. A complete result may
remain identity-uncomputed.

## Scalar refinements

For an exact scalar braided `spec@v3`, the public Python operation
`autotqft.identity.complete_scalar.compute_scalar_refinements(spec_raw)` prepares
the canonical N context and invokes complete native parent verification.
It returns both complete child sets, Smith counts, classifications,
full canonical parent/child identities, stabilizer quotients and Drinfeld
lineage as exact data. For example, with the configured environment and
`PYTHONPATH=prototype`:

```python
from pathlib import Path
from autotqft.identity.complete_scalar import compute_scalar_refinements

result = compute_scalar_refinements(Path("parent.spec.json").read_bytes())
```

The native function is an internal kernel receiving the qualified owner's
canonical layout, not an alternate public context-admission path. Preparation
and native execution share `AUTOTQFT_IDENTITY_WALL_SECONDS` when declared;
ordinary identity's subsequent Python structural/lattice checks retain their
documented separate boundary. Run the focused refinement qualification with:

```sh
"$JULIA_BIN" --startup-file=no --history-file=no \
  --project="$JULIA_VERIFY_PROJECT" prototype/jl/scalar_refinements_test.jl
```

Direct refinement predicates use `Verify`'s matrix `*_v2` entries, including
one-dimensional blocks for scalar data and exact Gram matrices for metrics.
The scalar consumer performs that lift once after complete parent verification;
the eight old scalar predicate wrappers are no longer entrypoints.

It does not write a category database or release child profiles. The retired
scalar-refinement bundle writer/replayer is available with its original tests
at Git revision `38cc20a6`; use that source for a specifically required old
protocol replay. Do not recreate compatibility wrappers or rewrite old bundles.
