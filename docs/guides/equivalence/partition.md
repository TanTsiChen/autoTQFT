# Compare a collection

[Category equivalence](../equivalence.md) · [Documentation](../../README.md)

## Partition a finite selection

Finite selection is a research-consumer responsibility. It checks every selected
positive proof and recorded comparison before using the existing
`identity.selected_partition` graph mathematics. A view is not a portable proof
archive; keep its original evidence. Nonterminal attempts do not prove
distinctness. There is no second receipt-based fresh partition entry.

For generated matrix candidates, use the existing
`autotqft_method_development_feedback` tool with `name` and optionally:

```json
{"selected_partition": {"candidate_record_ids": ["<candidate-a>", "<candidate-b>"],
                         "categorical_profile": "braided_fusion_category"}}
```

The selected IDs must be distinct occurrences of the reported method/version,
each with a complete original positive matrix proof. Use `fusion_category` for
explicit N/F with empty R; N/F/R is never silently projected to N/F. The returned
`selected_partition` has `status`, `classes`, `required_pairs`, `next_pair`,
original `proof_parents` and terminal/nonterminal comparison ordinals. A
`PAIR_REQUIRED` result does not mean distinctness; the returned `next_pair`
can be supplied to `compare_matrix` with the explicit profile and budget.
Exact duplicate subjects and already proved equivalence paths can make another
solve unnecessary. All terminal scoped attempts are checked, even if they are
not needed in the final spanning proof. This read starts no algebra, creates no
archive or permanent identity, and does not alter the full experiment/cost
accounting returned by feedback. `COMPLETE` means only the selected finite set
is partitioned, not that the method domain or scientific search is exhausted.

`feedback` can record diagnostics and checkpoints the current worker ledger;
it is not a read-only command for an archived run. Use `read_method` with an
authorized `method_root` for historical method inspection. The existing
`autotqft.search.programs.validate.read_matrix_partition` reads a recorded
finite selection directly without modifying that run or launching algebra.

For complete near-group source-theorem parents, select the existing alternate
identity method explicitly in that same feedback request:

```json
{"selected_partition": {"candidate_record_ids": ["<candidate-a>", "<candidate-b>"],
                         "categorical_profile": "fusion_category",
                         "identity_method": "near_group_source"}}
```

The default is `recorded_comparisons`. The alternate method requires the
original canonical source/F proof for each distinct representative on the
same finite abelian group. It uses the [source consumer](records.md#original-identity-records-and-cyclic-proofs) to add finite
theorem facts, then checks all existing scoped C7 facts as usual. Missing
premises or a contradiction refuse the view; they do not refute a category or
trigger another solver. The returned `source_theorem_partition` keeps its
selected subjects, original parents, ruleset and assurance scope. It is null
when all selected complete subjects are identical and no theorem is needed.
No `matrix_comparisons` row, permanent identity or modified category outcome
is created. The exact finite automorphism cost depends on the group.

`autotqft.identity.selected_partition.plan(subject_keys, terminal_edges)` is the
pure graph owner, not a proof reader. It uses all equivalence paths, including
later-ordered members, and actual separating edges between any members of two
components. `processed_member_count` counts whole components, not a subject
prefix. Missing separation requests another pair; any contradictory supplied
edge rejects. `check` additionally checks an entire claimed class partition.
Neither function proves category validity, domain coverage or a census.

For complete normal forms on the same finite abelian group, call
`autotqft.identity.cyclic_near_group.selected_category_partition(parents)`,
fixing the entire selection. Supply each original complete product through
`evidence.category.read(root, include_construction=False)`. Each positive proof must bind its
exact source and complete normal-gauge F; an ordinary pentagon proof without
that binding is insufficient. Read the source from the proof itself, not a
separately supplied tuple. All source/C*-premises belong to that qualified proof;
the consumer checks its evidence and computes only finite exact orbits and the
partition graph. No constructor, solver or metric replay runs on this read.
The same function recomputes a saved selection without a separate report-reader
protocol. Its complex-linear theorem scope is distinct from matrix C7, braiding,
Galois equivalence and unrestricted input classification. See the
[scientific boundary](../../design/multiplicity.md#complete-near-group-source-proof).

The CLI fixes the selected denominator by the complete list of proof roots:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.identity.cyclic_near_group \
  partition FIRST-COMPLETE-SOURCE-PROOF SECOND-COMPLETE-SOURCE-PROOF
```

Retain that selection and its original proof roots. The output is a selected
theorem partition, not a portable proof archive or a new identity written into
the original categories. Missing, repeated or unqualified parents reject.

Complete scalar identity controls run with
`"$AUTOTQFT_PYTHON" -B -m autotqft.identity.complete_scalar_test`. The separate
`--native-double-identity` option also forces the generic Julia HNF identity
algorithm on D(S3). That comparison has a known-long character-lattice stage;
review its recorded diagnostics and use a frozen safe copy before selecting it.
Without the option, D(S3)'s complete verification and default identity/gauge
checks still run, but do not claim agreement with that forced identity route.
The category-verifier and identity-algorithm comparisons are separate controls.

Graph controls run with `python -m autotqft.identity.selected_partition_test`.
Real parent/C7/replay/selected-scope controls run with
`python -m autotqft.identity.presentation_pair_test --selected-partition`
in the configured exact environment. Use a frozen safe copy and tmux for the
known-long native controls; an unavailable runtime is not a skipped pass.

---

[Category equivalence](../equivalence.md) · [Next · Read equivalence records](records.md)
