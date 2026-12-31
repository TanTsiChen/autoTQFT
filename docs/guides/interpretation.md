# Interpreting braided categories

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Use a verified presentation to study the given braiding. Keep the category proof available when a physical interpretation remains unresolved.

**On this page**

- [Category-level topological qualification](#category-level-topological-qualification)
- [Comparing frozen observations](#comparing-frozen-observations)
- [Spin sectors for a selected extension](#spin-sectors-for-a-selected-extension)

## Category-level topological qualification

Run this command on the directory produced by verification. An NF proof
can support a state sum. To classify the supplied braiding, use a proof
produced with `--scope NFR`.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.tqft "$AUTOTQFT_WORK/category-proof"
```

No profile, Gram matrix or twist input is required. The optional `--seconds`
allowance bounds the extra operation; it is not a mathematical decision rule.
Python callers use `autotqft.evidence.tqft.qualify(root, properties=None, seconds=None, progress=None)`.
The original complete proof stays read-only, and pentagons/hexagons are not
repeated. Exact extra-structure progress goes to stderr; stdout is escaped JSON.
Exit 0 means the operation was evaluated, not that every interpretation is proved;
inspect the separately scoped `PROVED`/`DISPROVED`/`UNRESOLVED` branches. Exit 2 is
an operational nonresult. No new retained proof or category DB is written.

Read `physical.status` for the direct interpretation of the given braiding.
When it is `interpreted`, `physical.type` is `bosonic_unitary_modular` or
`fermionic_super_modular`, and `physical.branch` selects the matching result
under `interpretations`. A proved obstruction gives `inapplicable`. A missing
braiding gives `unsupported`. An unfinished decision gives `unresolved` with
the cause in `physical.reason`. The independent mathematical branches retain
their own conclusions, including nonunitary modular data.

If the same category already has a checked Gram supplement, pass its original
`PropertyRecord` as `properties`, or use `--properties <original-property-file>`.
The existing property reader checks the exact category, presentation and NF/NFR
association once. A proved compatible metric is reused without repeating its
positivity or F/R isometries. The report records the source in
`metric_property_reference`. A rejected or unfinished candidate is recorded
separately in `supplied_metric`. Independent unitarity checks still run.
For a recovered metric, the corresponding `checks.diagonal_metric` or
`checks.full_metric` entry includes the verified Gram matrices.
The supplement's selected twists are **not**
automatically selected here. An editable summary, different original subject or
changed witness is not accepted as original property evidence.

The report distinguishes original anyon data from a state-sum theory with bulk
Z(C), and separates nonunitary mathematical TQFT from physical realization.
Fermionic data do not select a spin extension. See the
[exact decisions and remaining limits](../design/categorical-refinement-profiles.md#category-level-topological-qualification).
Lattice preparation can explicitly run this operation and retain its original
report as `qualification.json` with kind `topological_qualification`:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.lattice_task \
  --category-root "$AUTOTQFT_WORK/category-proof" \
  --brief "$AUTOTQFT_WORK/brief.md" --output "$AUTOTQFT_WORK/lattice-task" \
  --qualify --qualification-seconds 120
```

The allowance above is an example, not a scientific stopping rule. The
`category_handoff prepare` entry accepts the same two options. Omitting
`--qualify` performs no qualification. An operational nonresult or unresolved
branch remains available research context and does not reject the category.
Already produced reports can be supplied through the existing typed `resources`
argument; their original category/presentation association is checked without
native work. Continuation, candidate reopening and comparison preserve the
original bytes. Neither receipt nor a matching binding is a new mathematical
proof or a physical realization claim.

## Comparing frozen observations

For a [new study](numerical-research/proposals.md), the comparison agent
reads the assessment and the relevant theory. For an existing
[frozen comparison task](comparison.md#frozen-target-comparison-and-proposer-feedback),
`target-comparison.compare_quantity` compares a selected prediction
with observations in that task.

> [!IMPORTANT]
> `status="compared"` alone does not establish that a spectrum tests the
> prediction. For a proposed degeneracy *q*, inspect `hypothesis_analysis.status`
> and the ordered levels through *q* + 1 in the physical sectors being tested.
> `prefix_not_returned` leaves the required levels unobserved.
> `global_sector_ordering_unavailable` leaves their ordering across sectors unknown.
> In either case, retain the prediction and report the limitation. The
> comparison cannot exclude another theory on that evidence.

A parity-resolved prediction requires a spectrum in that parity sector.
A total count requires coverage across all allowed sectors. For modular
data, check the quality of the projected subspace and the full complex
matrix before interpreting a discrepancy. See the
[finite comparison limitations](../../STATUS.md#numerical-capability-and-qualification).

For a category qualification report, select
`prediction="inputs/qualification.json"` and an explicit
`qualification_branch`. The proved unitary `bosonic_modular` branch supports
closed-surface dimensions and extracted modular-data comparison under the
existing finite-size and correspondence conditions. Its conditional vacuum-disk
TEE descriptor also supports `tee_gamma` comparison under the existing entropy
and geometry conditions. The `state_sum` subject is Z(C), not the given category.
`fermionic_anyon` retains full premodular S and twists, reduced orbit S/T² and,
for proved unitary inputs, conditional disk TEE, without selecting a spin
extension. Its original data now support `fermion_orbit_data`, spin-residue and
conditional disk-TEE comparisons. The explicitly selected unitary `state_sum`
branch also supports its supplied disk TEE without relabeling the given category.
Nonunitary data remain readable/citable; an unsupported quantity returns
`prediction_unavailable`, not a physical negative. Target reports stay outside
the blind numerical research input.

`fermion_orbit_data`, `topological_spins`, `chiral_central_charge` and
`spin_mapping_class` compare already extracted quantities. Use
`observation_path` to select the exact value in the original frozen numerical
JSON. For orbit data, `observation_paths.s` and/or
`observation_paths.twist_squares` select original arrays in that one resource;
no replacement observation is supplied in the request. A whole-resource binding,
the selected paths and the original numerical analysis survive cold receiving.
This does not qualify the extraction or correspondence. The target-aware role
must justify physical meanings, labels, cycles, orientation and normalization
from the original evidence. It cannot fit a basis or replace raw values.
Spin residues use period one or one half; central charge explicitly selects
`congruence_mod_8` or `absolute`. The comparison never fills a missing absolute
lift from a congruence. Missing measured quantities remain missing.

Base the assessment on the predictions actually tested in the stated
conventions. Equal predictions, including congruent residues, cannot
distinguish alternatives. A difference is useful only when the observation
is applicable and sufficiently accurate.
Congruence identity uses the original exact theory prediction; the measured
discrepancy and its tolerance remain binary64. Hypothesized sector, parity and
operation labels do not add measurements. Compatible cited views of the same
quantity and original observation are combined, so splitting S and squared
twists across calls cannot create a distinction. Conflicting joint predictions
remain separate; this guard does not search correspondence assignments or mix
different hypotheses into an artificial match.

## Spin sectors for a selected extension

For an explicitly selected fermionic modular extension, the separate Python
operation is `autotqft.evidence.tqft.qualify_spin(parent_root, extension_root,
fermion=extension_label, embedding=parent_to_extension_labels,
extension_properties=None, seconds=None, progress=None)`. Both roots must hold
original positive complete N/F/R proofs. The injection uses the same fusion
bases; it is checked against the actual coordinates, not category names.
This operation derives only torus spin sectors, with parity dimensions and
explicit source/target S/T maps. Fixed vortices use the complete F data for
their odd RR S, in the reported `Hom(b,f tensor b)` splitting coordinates. Read each
block's status; a failed exact replay stays unresolved and a supplied
nonorthonormal basis is not silently normalized. It does not choose an extension,
supply an absolute central charge or write a new DB. The existing qualification
CLI and lattice preparation do not automatically invoke it. Supply its original
report as a `topological_qualification` resource and select the `spin_torus`
branch. Receiving checks the parent binding and retains the extension proof
references and supplied embedding without rerunning either proof. Each map
comparison selects operation, direction, source/target spin sector, parity and
both original index orders. Justify the original producer coordinates; raw odd
splitting bases are not assumed orthonormal and inverse maps use an inverse,
not an adjoint. Per-block nonresults remain separate from available maps and
state counts. `spin_surface` selects the spin sector and even/odd/total parity
for a genus-one closed-surface dimension comparison. Apply the
[spectral and parity checks](#comparing-frozen-observations) to the chosen
sector. The [comparison roadmap](../ROADMAP.md#topological-predictions-and-comparison)
describes the remaining integration work.
