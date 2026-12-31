# Category construction and verification

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Start with a construction, partial data or a complete presentation. For an initial calculation see the [braided category example](../INSTALL_AND_OPERATE.md#verify-a-category-and-interpret-its-braiding).

<details>
<summary><strong>Construct the data and verify a parameter</strong></summary>

## Mathematical construction research

Theory-category research can call the mathematical tools directly or use the
existing [DSH method-development surface](category-search.md#generated-category-method-research).
DSH is an optional host, not a prerequisite for construction, verification or
reading a result; the separate lattice research role is not the theory entry.
Check the [advertised first-release scope](../ROADMAP.md#first-matrix-research-release)
and [current qualification](../../STATUS.md) before interpreting a successful
command: a scalar test does not qualify matrix research, and a local proof or
report does not establish identity, downstream acceptance or publication.
Use launch-declared resources and existing output readers; do not bypass
confinement to export an undeclared research result.

Use the existing [lattice proposer session](model-search.md#lattice-proposer-session) for
short confined calculations, `algebra_expand`, `algebra_check`, `algebra_solve`
and retained construction programs. A separate `proposal-check` session can
receive a selected mathematical question and its exact source/data references.
Original binary references use `.bin` carriers and retain their bytes; read
arrays in a confined calculation, with the format and decoding assumptions
explicit. See the [research design](../design/symbolic-study.md).

The dedicated `symbolic-study` launcher and fixed-field producer are retired.
Completed archives remain readable without that runtime:

```python
from autotqft.realization.symbolic_evidence import reopen_run, lattice_research_resources

ledger, resources = reopen_run(original_run)
references = lattice_research_resources(original_run, proposal_run=proposal_run,
    revision=revision, category_root=category_root)
```

The receiving index binds original requests, implementations, results and
context, and audits known scope defects. It does not convert historical pass
labels into current mathematical qualification. Use these selected references
with the existing lattice feedback preparation boundary. No numerical input
is enlarged implicitly.

Focused affected controls:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.realization.symbolic_evidence_test \
  autotqft.backends.operator_algebra_test autotqft.realization.lattice_program_test
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.realization.pauli_count_test
```

The numerical counter retains its Python default and explicit
`pauli_backend="julia"` qualification option. That option needs the configured
confined Julia runtime and uses the retained signed Pauli kernel directly;
it does not depend on a symbolic agent or restore the retired research scope.
A selected native failure remains unavailable evidence with no silent fallback.

## Verify a construction parameter

For a supported structured scalar or matrix N/F or N/F/R parameter, resolve,
verify and retain one independent complete proof:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.search.execution \
  "$AUTOTQFT_PROPOSAL_ROOT/parameter.json" "$AUTOTQFT_WORK/category-proof"
```

The input is the parameter itself, not a candidate envelope. The single output
must be fresh, outside the checkout, with an existing parent.
The structured CLI now writes `CATEGORY.json` through the independent verifier
and record owner; it does not create a receipt or compact result.
`autotqft.evidence.category_record.reopen(path / "CATEGORY.json")` reads all
original input/runtime/proof bytes without a process. The public
`autotqft.evidence.category.read(path)` selects this product or a needed original
archive and returns its original member roles/bytes. The explicitly historical
`category.reopen_receipt_archive(path)` reads an original `RECEIPT.json`, including
negative/nonresult evidence; it is not the general current-product reader.
Complete proofs preserve
the requested NF/NFR scope and supplied mathematical witnesses, including the
entire proved N/F parent when the result checks an R child. A bare child receipt
is insufficient. `category_record.retain` saves the already computed record;
storage never repeats verification. The research Worker, raw-input CLI and
known-reference writer use this same record path. Optional scalar attempts and
bounded cohorts now use its serial `CategoryVerificationSession` too, preserving
original parent/occurrence joins and full batches without old object receipts.
Optional
`CONSTRUCTION.json` binds useful group/module/basis information to the exact
presentation reference, not an executor object, without a
second N/F/R copy. An optional-information write failure does not erase a
successfully retained proof. The CLI does not compute identity or claim
discovery, coverage, blindness or DB admission; record actual source exposure
in the study, not in a mandatory category wrapper.
The optional `--seconds` bounds verification and record generation, not the
preceding construction. Expiration is operational failure, not refutation.
Native internal progress is forwarded to stderr as well as outer stage events.

</details>

## Verify a complete presentation

For a complete presentation, pass the specification directly to the
verifier. Select `NF` for fusion data or `NFR` when the file also includes
the braiding. Python callers can use `category.verify` or
`category_execution.verify_record`
as documented under [reconstruction checks](testing.md#theory-reconstruction-development-checks):

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category verify \
  "$AUTOTQFT_PROPOSAL_ROOT/spec.json" "$AUTOTQFT_WORK/category-proof" \
  --scope NF
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category reopen \
  "$AUTOTQFT_WORK/category-proof"
```

Scope is required: `NF` accepts complete N/F with absent or empty R;
`NFR` requires complete N/F/R. The adapter never silently drops supplied R.
For R over a proved NF, use `--scope NFR --fusion-parent ORIGINAL-NF-ROOT`;
the new record includes the whole original positive parent and checks the N/F
binding before R. `reopen` reads an original `CATEGORY.json`, including typed
nonpositive outcomes, without importing a verifier or launching a process.
Both this adapter and the structured construction CLI return the retained
`checks` (stage, outcome and detail) in ordinary escaped stdout JSON alongside scope and
overall outcome. Use these original diagnostics for the next research decision;
the complete inputs, witnesses and proof remain in `CATEGORY.json` for detailed
inspection. This response neither repeats verification nor proves novelty or
nonexistence. Diagnostic text is not a canonical mathematical identity value;
decode it as ordinary JSON without normalization. Operational progress stays on stderr.
Both file adapters keep verification children in the foreground command's
process group so its execution owner can stop that work. Their verification
deadlines also terminate and reap those children before returning. This does
not make a PID-only kill an owned job cancellation, or qualify containment of
arbitrary constructors/research programs that detach; shared containment
remains separately scoped under #519.
Needed older formats use the public selected-format reader, not a second writer.
The old `verification.closed_object` CLI is removed, without a forwarding shim.

<details>
<summary><strong>Check additional category properties</strong></summary>

## Optional category properties

Classification is an explicit optional operation on an already complete positive
category proof. It is never required by `category verify` or `category reopen`.
Supply exact Gram matrices and/or twists only when available; this command does
not search for missing structures or select a physical interpretation:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category_properties assess \
  "$AUTOTQFT_WORK/category-proof" "$AUTOTQFT_WORK/properties.json" \
  --gram "$AUTOTQFT_WORK/gram.json" --twists "$AUTOTQFT_WORK/twists.json"
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category_properties read \
  "$AUTOTQFT_WORK/category-proof" "$AUTOTQFT_WORK/properties.json"
```

Gram input maps each `a|b|c` fusion channel to its complete exact Hermitian
matrix, including the unit channels. Twist input maps each original simple label
to its exact twist. Keep the original basis and exact-value encoding; a changed
gauge requires compatible changed witnesses. `--gram` and `--twists` may be
omitted independently. `--seconds`, if supplied, bounds the native extra-structure
check, not category validity. Unsupported local transparency remains unknown.

The output must be a fresh supplement file. It contains witnesses, exact-check
outcomes and original category/proof references, not another N/F/R copy. `read`
derives properties and `tags` from those original predicates, without a current
verifier or native process. No separately editable summary is stored. False or
unknown optional properties do not reject FC/BFC.
A different category/proof or altered retained bytes is rejected by this optional
reader, while the original category remains independently readable. Further
assessments use new files rather than overwriting completed evidence.

For direct Python use, `evidence.category_properties.assess(...)` returns an
immutable `PropertyRecord`; pass that record to `retain(record, fresh_path)`.
The checker snapshots the supplied witnesses before work and binds them to the
outcomes on completion. `record.document` and the reader's `assessment` are
detached inspection views: modifying them cannot produce a new checked record.
To check different witnesses, call `assess` again. Retention preserves the
original record, never recomputes its binding from an editable dictionary. This
evidence association does not authenticate arbitrary producers or replace review
of their checking mathematics.

See the [property semantics](../design/categorical-refinement-profiles.md#current-optional-property-supplement).
These are mathematical classifications, not lattice realization or spin-TQFT
predictions. The downstream interpreter/view integration is a separate issue/PR
(#538), not an automatic effect of storing this supplement.

</details>
