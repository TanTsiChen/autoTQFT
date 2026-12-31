# Interpret the results

[Agentic category research](../category-search.md) · [Documentation](../../README.md)

## Interpreting results

For category output choose `complete-exact-nf-presentation@v1` or
`complete-exact-nfr-presentation@v1`, scalar or matrix. Supply every required
coordinate, including zeros and multiplicity indices. Complete data are
verified, not solved again. Optional matrix inputs expose only their
[qualified mathematical reductions](../../design/multiplicity.md#complete-splitting-basis-certificates);
they do not omit F/R or grant acceptance. For analysis alone use
`untrusted-research-report`, without `max_rank`; read a selected body through
`feedback(report_reference=...)`. It has no category verdict.
For `feedback` or `read_method`, select the returned short experiment `reference`
within the named method/version, such as `v0001/0002`. For `input_files`, use the
full returned experiment `path` and authorized root [selected for the search](inputs.md#selecting-input-files). These
selectors have different scopes and are not interchangeable.
Empty optional `method_root`/`report_reference` strings in `feedback` and
`read_method` mean absent; an empty `selected_partition.candidate_record_ids`
selects no partition. Supplied profile/method names must still be valid;
nonempty selections must belong to their authorized method/version.

`read_method(report_reference=...)` reads the selected report and its history
without opening or returning source/helpers by default. Set `include_source=true`
to retrieve those execution inputs too. Without a report selection, the default
remains source inspection; `include_source=false` requests history alone.
`source_included` records the choice, and omitted source/helper keys mean not
requested, not missing. Unavailable code cannot block an intact report, but
source inspection and actual execution/reuse still require the recorded inputs.

`feedback`, `read_method` and `list_methods` accept `start` (one-based, default
1) and `limit` (default 16, maximum 32). Each returned collection has a
`<collection>_page` with `start`, `returned_count`, `total_count` and `next_start`.
The same request pages each collection independently: feedback has experiments
and matrix comparisons; the method index has local methods, prior versions and
`unavailable_methods`. An unreadable index is reported with its permitted root
selector, name and error type; it does not block unrelated methods or confer
availability on the damaged one. Reading or applying a selected method still
requires that method's actual inputs.
A position beyond a collection's end returns an empty page. These are row
positions, not experiment ordinals, which can have gaps. Follow the required
pages; outcome counts and selected-partition membership always cover the full
method/version. `report_reference` takes the experiment's short `reference`
(for example, `v0001/0002`), overrides only experiment paging and returns that
one experiment with its selected report. This differs from `input_files` or
witness selection, whose `report_path` takes the full experiment `path` within
the authorized root. Failure diagnostics are read only
for experiments in the response. Paging does not bound an explicitly selected
report body or source text, impose an experiment quota or alter saved records.

Read complete verification and identity separately. Category-program
`validate` returns the complete proof without computing identity. To identify a
scalar braided result, call that program's `identify` with the returned
`validation_ordinal` and optional positive `seconds`. It reads the original
proof, including on retry, and never repeats completion or verification.
The existing validation-call budget covers both operations; validation-row costs
include its subsequent identity work. A stopped identity calculation leaves the
complete category usable. A complete matrix proof
with unresolved identity remains usable category evidence; the method-yield
report calls it `complete_verified_identity_unresolved`, not distinctness or
novelty. Missing-coordinate feedback identifies incomplete data, not a
nonexistence theorem. Only the original bound `DISPROVED` verification
supplies a mathematical counterexample; contract or resource failure does not.
Feedback reads original retained failures, including nonresults, without
another algebra run. Its `diagnosis.first_failure` may describe an unbound
auxiliary premise or an operational failure, not a failed coherence equation.
Coefficient-coordinate loader failures carry the bounded cause in the retained
kernel, `validate.reason` and feedback, without host paths or a traceback.
The category was not evaluated: correct the optional coordinates, or omit them
when default arithmetic supports the exact values. Native failures still
terminate the verifier process; no later request or completed batch prefix is
accepted from it. `read_method` includes recorded diagnostics, not new algebra.
Use [category handoff](handoff.md#category-program-handoff) for the complete output and
its actual physical-interpretation status.

The final `autotqft-dsh-run.json` accounts for a one-shot session; it does not
prove a category. Its absence means accounting is unavailable: check whether
the launch is live, interrupted or web-mode (which writes no such manifest).
Do not discard original proofs or infer a mathematical failure from this.
Agent source, assertions and reports remain untrusted. Qualified verification
and evidence owners retain their own scientific authority; neither host
completion nor a positive proof grants product/database release.

---

[Agentic category research](../category-search.md) · [Next · Reuse a construction](handoff.md)
