# Export and provenance

This is a publication derivative of completed scientific deliveries. Original
workspaces and raw receipts are unchanged. No conversations, native session
archives, credentials, provider-account selection, private execution
configuration, scheduler records or third-party paper PDFs are included.

## Included evidence

| Package directory | Original scientific delivery | Scope |
|---|---|---|
| `evidence/0020` | inquiry 0020, numerical role | Full lambda=1 spectrum, observables, coverage and model checks |
| `evidence/0021` | inquiry 0021, numerical role | Two-cut contractions, all optimization attempts, landscape and overlaps |
| `evidence/comparison-0020` | inquiry 0020, comparison role | Independent interpretation of the spectrum |
| `evidence/comparison-0021` | inquiry 0021, comparison role | Independent interpretation and scalar target comparison |
| `theory` | inquiry 0021, original lattice context | Unchanged complete N/F/R target and its retained interpretation |

Text, JSON and TSV scientific deliveries are included. Infrastructure paths
in them are replaced by logical locators such as
`retained/inquiry-0020/workspace` and `autotqft-source`. These identify an
original inquiry and role, not a path the recipient must recreate. References
to earlier inquiries are historical context outside this selected package.
Embedded original-file digests describe the original files, not sanitized
export bytes. Numeric values and scientific assertions have not been changed
to make the reports agree with the README's investment judgment.

`model.json` is the unchanged actual solved instance from 0020. The producing
framework commit was `fc6f9542f85bef655f90a1d77af6c633a6b2e91f` (tree
`053f6e511fdb2c3ee2717d3e5528fb356ea3d122`, identical to main commit
`38ff80aa63417f8e4fd2f0f947079715e67aa62c`). The example branch is based on
`8dd2b3382`. The completed evidence uses the producing source; packaging on
a newer main is not a rerun of that scientific computation.

## Large arrays

The original six state-vector files plus six energy arrays occupy about
480 MB. Conserved-support and translation-coordinate arrays add about 2 GB;
Schmidt and cross-RDM scratch are additional. These are retained with the
original research, but are not committed to Git. No Git LFS placeholders or
unavailable download links pretend otherwise. Array dimensions, coordinate
conventions, original locators and original bindings are recorded in the
numerical deliveries. The included methods regenerate the coordinates and
states; their full cost is separate from reading this package.

The recorded completed spectra and small-array contraction results are
sufficient to inspect the conclusions and replay the reported overlap
arithmetic. They are not sufficient to independently rerun the physical
contractions without regenerating or separately obtaining the wavefunctions.

## Method adaptations

Five methods are copied from the producing numerical deliveries:
`bilinear_common.py`, `measure_states.py`, `contract_two_cuts.py`,
`analyze_two_cuts.py`, and `summarize_observations.py`.
`case_paths.py` replaces their machine-specific directory constants.
The contraction script's original transport-manifest admission assertion is
omitted: the reproduction driver records its own input arrays rather than
claiming an original grant. Scientific contractions, solver calls, seeds,
geometry, local algebra, entropy objectives and postprocessing are retained.
Matrix-product expressions have whitespace added around `@` to avoid
an email-pattern lint false positive; their parsed Python AST is unchanged.

`reproduce.py` supplies explicit stage entrypoints and regenerates complete
magnetization/translation coordinates through the maintained generic API.
It is case-specific research code, not another shared solver, launcher,
resource policy or scientific acceptance rule. It does not update original
results. `inspect_results.py` only recomputes small summaries from the
published evidence. See `VALIDATION.md` for checks actually performed.
