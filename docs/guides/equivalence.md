# Category equivalence

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

For two verified `spec@v3` presentations, check the `indexing` field in both inputs. Choose whether to compare the underlying fusion categories or include the braiding.

| Category equivalence | Topics |
| --- | --- |
| **[Compare scalar presentations](#compare-scalar-presentations)** | `scalar@v1` · [Semion and anti-semion example](../reference/equivalence.md#scalar-presentations) |
| **[Compare matrix presentations](#compare-matrix-presentations)** | `multiplicity@v2` · [Matrix API](../reference/equivalence.md#matrix-presentations) |
| <a id="partition-a-finite-selection"></a>**[Compare a collection](equivalence/partition.md)** | Partition a finite selection of categories |
| <a id="original-identity-records-and-cyclic-proofs"></a><a id="compare-fusion-presentations-without-a-braiding"></a>**[Read equivalence records](equivalence/records.md)** | Cyclic proofs and comparisons without braiding |

## Compare matrix presentations

For a fresh matrix comparison, use
`autotqft.identity.presentation_pair.compare_inputs(left_bytes, right_bytes,
braided=..., seconds=..., supplied_witness=...)`. It runs conditional exact
mathematics over complete inputs, not category verification or research
accounting. One native lifetime decides the pair and replays its serialized
certificate under the caller's optional total wall budget. Only a complete
terminal replay gives `EQUIVALENT` or `DISTINCT`; backend failure, timeout or
incomplete replay gives `UNRESOLVED`, never category rejection.

A consumer first reads both complete positive products with
`autotqft.evidence.category.read`, then joins the comparison to those checked
views with `comparison_record(check, parents, supplied_witness=...)`.
`read_comparison(raw, parents)` checks the retained comparison and original
parent joins without another native run or current-code lock. NF and NFR are
explicit scopes: an NFR proof can supply the premises for a requested NF
comparison, but NF alone cannot supply NFR premises. A comparison does not
mint validity, global identity or novelty.

An optional direct `supplied_witness` names `target_side` (`candidate` or
`reference`), `target_to_source_labels` and `target_basis_gauge`. Every nonzero
target fusion channel, including unit channels, has a complete square exact
matrix. The native owner checks the unit-fixing based-ring map, invertibility
and every F/R equation. It does not enumerate label maps, build a coefficient
home or solve for an already supplied witness. Failure is nonterminal, never
`DISTINCT`, and does not silently fall back to search. Its positive result
records no exhaustive map count; the exact witness is replayed normally.

Without a supplied witness, a braided pair first checks the complete exact
self-braiding trace multiset. A mismatch returns
`DISTINCT /EXACT_SELF_BRAIDING_TRACE_EXCLUSION`; persisted replay recomputes
the count witness, with a null map count because no maps were enumerated.
Matching traces are inconclusive. This route neither discards R to decide
fusion-only equivalence nor computes global identity or novelty.

The method-development worker exposes this existing owner as `compare_matrix`:
select two `presentation_ids`: `candidate_record_id` values with complete
positive matrix proofs in this run (including different proposal programs),
or original `result_id` values from permitted retained proof roots.
`stacking.list_retained` exposes those product IDs on rows with
`complete_proof_only=true`. Configure their enclosing directory through
`AUTOTQFT_RETAINED_ROOTS`; neither the tool nor its ledger accepts arbitrary
host paths. A full `RESULT` summary alone cannot replace a missing original
proof closure. Both parents are read in place without re-proposing, copying
their archives or repeating category verification. Supply an explicit `categorical_profile`
(`fusion_category` for N/F or `braided_fusion_category` for N/F/R), and a
positive `seconds` budget for C7 plus certificate replay. Optional
`supplied_witness` uses `target_presentation_id` (one of the selected IDs) instead of the direct mathematical
`target_side` above. Pass that object directly, or pass the `path` returned by
`run_method`/`apply_method` for a `research_report` experiment containing it.
This lets a confined method compute a large gauge from selected `input_files`
without copying matrices through the model. For an authorized prior run, pass
`{"method_root": "listed-root-name", "report_path": "recorded-experiment-path"}`;
use the root name from `list_methods` and the experiment `path` from
`read_method`, not a host path or the short experiment reference alone.
The same selector works in `input_files`. The report reader preserves size/privacy bounds,
and the resolved witness must use exact JSON. The comparison's elapsed budget
includes reading that input. No report verdict substitutes for parent proofs,
full witness checking or certificate replay. A budget stop, unavailable runtime, unsupported
profile or failed certificate gives `unresolved`, not distinctness. Complete
identical presentations need no new algebra when no witness is supplied.
To check a particular tensor autoequivalence, select the same original proof
twice and supply its full gauge and object map. This checks the witness and
replays its certificate; equality with itself is not substituted for that
calculation. No copied/relabelled category or new parent verification is needed.
The requested profile selects the claim, not a replacement parent: an explicit
fusion-only comparison may use braided parents, preserving their original
complete data and proofs. No R data are dropped, no NF copy is created, and no
braided equivalence follows from the fusion-only result.
Completed comparisons still need their original proof dependencies available
when reopened. Missing, damaged or no-longer-authorized inputs give no new
mathematical conclusion; restored complete inputs can be read again. Retained
endpoints do not become new candidates or enlarge a method's selected partition.

Every attempt is in `worker/ledger.json` under `matrix_comparisons`, with
its exact endpoints, stage and measured Python/native CPU and wall time.
Fresh comparisons retain one `comparison.json` joining original parent
references to the mathematical result and serialized-certificate replay.
The native comparison never takes a Worker ledger or synthetic parent receipt.
Comparison, feedback and ledger tool responses keep outcomes and proof
references without repeating the full supplied gauge; the on-disk ledger
retains the actual exact input. This is a response projection, not loss of
proof data or a new historical format.
Admitted comparisons, including failed witnesses, remain recorded; malformed
or unavailable witness inputs are refused before attempt registration.
Feedback exposes the comparisons
involving the selected method. Only new
pair/kernel/runtime/result/replay bytes are written in `matrix-comparisons/`;
complete parent proofs remain at their original paths. The public
`autotqft.search.programs.validate.read_matrix_comparison(run_root, entry)`
checks terminal original evidence without another native run. An interrupted
attempt is not automatically resumed. These selected profile-specific pair facts do not
create a permanent category identity, global partition,
new category terminal or novelty claim. The yield report accounts pair cost
once per run, separately from candidate-validation CPU and method-version
yield; the run manifest's historical validation-request summary still concerns
single candidates. The DSH policy charges this tool against its shared
validation-request allowance. Keep the original worker ledger with the run.

## Compare scalar presentations

Pass a list of verified input bytes to
[`compute_complete_scalar_identity_batch`](../reference/equivalence.md#scalar-presentations),
the function used in category search. It returns one result per input in the same order.
For two complete N/F/R inputs, one call gives both comparisons. Compare the
full `fusion_semantic_parent` values for fusion equivalence and the full
`semantic_subject` values for braided equivalence.

For N/F inputs with an explicit empty R table, pass `fusion_only=True` and
compare the two returned identities directly. To compare an N/F input with
the fusion category underlying an N/F/R input, set R to `{}` in a temporary
copy of the latter. Keep the original input and proof unchanged.
Missing data, a malformed identity or a failed calculation gives no verdict.

## Reproducing earlier comparisons

For records from the retired scalar pair protocol, use commit `dc8e779f`.

Keep the producing Git source and exact environment recoverable with a run;
known-long comparisons use an immutable qualified checkout, not a per-pair
source copy. Original receipt-based pair/result/replay evidence remains readable
with `read_matrix_pair_evidence(record, artifacts)`, which resolves both complete
original parent proofs. Its old fresh Python executor and native process driver
are retired; no current CategoryRecord is converted into that historical format.
Older generic C7 receipts use qualified `7d122cf1`; completed data is not rewritten.
