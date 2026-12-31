# Reuse a construction

[Agentic category research](../category-search.md) · [Documentation](../../README.md)

## Category-program handoff

Inspect a category program's actual run before explicitly selecting one of its
retained validation ordinals. `AUTOTQFT_CATEGORY_RUN` names that run and
`AUTOTQFT_RESEARCH_BRIEF` names an English proposal brief. Set
`AUTOTQFT_VALIDATION_ORDINAL` to the selected entry reported by inspection.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_handoff inspect \
  "$AUTOTQFT_CATEGORY_RUN"

"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_handoff prepare \
  "$AUTOTQFT_CATEGORY_RUN" --validation "$AUTOTQFT_VALIDATION_ORDINAL" \
  --profile strict-pointed-v4-positive-ribbon@v1 \
  --brief "$AUTOTQFT_RESEARCH_BRIEF" \
  --output "$AUTOTQFT_WORK/lattice-task-01"
```

This explicit-profile example produces a normal lattice-proposer task with
complete category data, a separately checked interpretation and the original
selected category-run feedback. Omit `--profile` to prepare category input
without interpretation; no narrow default is selected. Use `--interpretation`
instead to reuse an existing subject-bound interpretation without recomputing
it; supplying both options is an input error. The direct mathematical Python
APIs also require an explicit `profile` keyword.
For a compatible complete V4 input with nontrivial associator or imaginary
braiding phases, select `--profile pointed-v4-fourth-root-positive-ribbon@v1`.
The strict profile and its historical interpretation remain available.
For general finite abelian pointed input, including non-self-dual objects, use
`--profile pointed-unitary-positive-ribbon@v1`. This requires complete scalar
N/F/R and checks unit-modulus coordinates in the supplied identity metric.
The [profile contract](../../design/category-proposal-input.md#category-evidence-is-not-yet-a-physical-target)
declares its paired S/T convention and nonclaims; it does not search for a new
gauge, select a numerical plan or disclose a target to blind analysis.
The developmental `--profile self-dual-scalar-positive-cups@v1` selects the
bounded self-dual scalar interpretation. It requires the supplied positive-cup
gauge and checked unitary vertex metrics; review its
[qualification and remaining limits](../../reports/self-dual-interpretation-results-2026-09-13.md)
before selecting it for a study. A profile is not inferred from a category name.
`--profile self-dual-scalar-positive-ribbon@v1` additionally admits either
normalized self-dual indicator sign under the reviewed identity-metric unitary
premises. It retains those indicators and the complete category proof binding;
the positive-cup profile and earlier outputs stay unchanged. See the
[optional-profile receiving](../../reports/self-dual-ribbon-receiving-2026-09-16.md).
Use it with the [lattice session](../model-search.md#lattice-proposer-session). Exit 3 returns a structured non-ready
category or unavailable interpretation and creates no task; exit 2 reports an
invalid or inconsistent input. A same-run duplicate remains a usable known
target. This command does not launch category verification, a model or numerics.
Preparation checks only the selected proof and its proposal join. Other ledger
outcomes are reported as unchecked; their products and optional host accounting
cannot block selection. Use `inspect` for all-proof and run-accounting checks,
including checked within-run identity comparisons. Preparation does not repeat
that whole-run audit or claim a new duplicate/first-observed comparison.
The [input design](../../design/category-proposal-input.md#category-program-output-to-a-proposal-task)
specifies the source joins and the interpretation's limited mathematical scope.

For a supplied/generated matrix candidate with a complete retained positive
proof but unresolved identity, select its ordinal from
`complete_category_input_ordinals`. The existing `positive_validation_ordinals`
still lists identity terminals only. Add `--allow-uninterpreted` for construction
research when the selected physical profile returns an explicit nonprediction.
This does not declare the matrix category modular, identify its center, qualify the generating method or
count a new distinct category. Failed or incomplete proofs remain unusable.

The theory producer offers
`interpret_retained_category(root, profile=MATRIX_PROFILE, witness=witness,
seconds=native_wall_seconds)` from `autotqft.realization.tqft_interpretation`.
Supply the original-presentation-bound exact Gram/twist witness and an explicit
positive native-operation budget; [the matrix input contract](../../design/category-proposal-input.md#supplied-matrix-unitaryribbon-interpretation)
defines their shape and scope. An optional `progress` callback receives live
native phases/counts; its failure cannot change the verdict. Runtime failure
retains a bounded stderr diagnostic tail, not a category refutation. This API
does not reverify parent coherence or write the original archive.

To call this producer during ordinary task preparation, supply a JSON witness
file through the existing entry. Set `AUTOTQFT_INTERPRETATION_WITNESS` to that
file and `AUTOTQFT_INTERPRETATION_SECONDS` to the selected positive finite native
wall time:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_handoff prepare \
  "$AUTOTQFT_CATEGORY_RUN" --validation "$AUTOTQFT_VALIDATION_ORDINAL" \
  --profile matrix-supplied-unitary-ribbon@v1 \
  --interpretation-witness "$AUTOTQFT_INTERPRETATION_WITNESS" \
  --interpretation-seconds "$AUTOTQFT_INTERPRETATION_SECONDS" \
  --allow-uninterpreted --brief "$AUTOTQFT_RESEARCH_BRIEF" \
  --output "$AUTOTQFT_WORK/matrix-lattice-task-01"
```

The direct `lattice_task` command uses
`--interpretation-profile` for the profile and the same two new flags. The
operator's `lattice_task` transition accepts `interpretation_profile`,
`interpretation_witness` and `interpretation_seconds`; file inputs must be
inside its configured roots. Explicit `--interpretation` output remains a
separate alternative. Naming the matrix profile alone does not supply its
witness. Nonpredictions and their supplied witnesses remain inspectable in
the prepared research task; a prepared-task continuation does not recompute
them. Native progress is written to stderr. These inputs are never added to
the blind numerical task. See the [receiving scope](../../reports/fullchain-matrix-interpretation-2026-10-01.md).

## Lattice research preference and selected methods

The existing task writer accepts `--preference microscopic`, `--preference exact`
or `--preference neutral`; the Python argument is `preference`, also available
on the operator's `lattice_task` preparation. Omission adds no output preference.
State the scientific purpose in the research brief. The prepared task carries
one `research_preference` text resource; `describe` exposes its value separately
from `research_policy` permissions. The same tools, decisions and evidence
standards apply to all three preferences. For new hosted research, pass the
prepared task to `research_host --proposal-task`; numerical work then uses
ordinary physical files. The retained Study-format `research_loop` has its own
older preparation/recovery interface and is not a fallback for unsupported
physical inputs.

Continuation preserves the active task preference. Importing earlier methods
or history does not activate that earlier task's preference. To change the
research objective, prepare a new task and explicitly select useful original
products. Do not edit an interrupted invocation's original inputs.

For analytical continuation, selecting a calculation record carries that
attempt's original program, inputs, outputs and failure information. The next
context can discover it through `recall(kind="programs")` and run the original
source against new explicit inputs. Renamed resource identifiers are resolved
through their original bindings. No method installation, producer conversation
or numerical implementation is needed. Execution and retention alone do not
qualify a mathematical claim.

---

[Agentic category research](../category-search.md)
