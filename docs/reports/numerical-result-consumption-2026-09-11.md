# Bound numerical result consumption

The ordinary numerical measurement path now reuses qualified producer evidence
without retaining binary archives in the text catalogue or repeating physical
eigenpair validation. This addresses the two reproduced costs in the
[chain review](numerical-chain-necessity-review-2026-09-11.md).

## Implementation and scope

`numerical_program.Session.store_arrays` streams the original double-precision
arrays to an exclusive NPZ file and returns its binding. `describe` lists that
binding without reading the archive. The catalogue holds text only, including
when several direct experiments share one worker. The C job path remains
optional and retains its existing producer/collection correspondence.

`low_energy_run.load_frame` checks the original manifest and file inventory,
file bindings, normalized physical input, basis, array precision, dimensions,
energies, finite state entries and retained quality/coverage metadata. It
returns the bound producer frame without compiling H or recomputing residuals.
Its result explicitly has no matrix and its receipt says the producer frame
was loaded. The existing `reopen` function and CLI retain explicit physical
revalidation, including returned-pair residual and orthogonality checks. A
binding is correspondence to original evidence, not independent validation of
a newly forged eigensystem.

New dense producers retain the full spectral diagnostic view once. Ordinary
measurements reuse the original dense or partial view, including the original
declared ratio policy and partial-state uncertainty. Older dense prefix tables
remain readable and receive the existing deterministic metadata screen when
needed. No eigensolver, adaptive state-selection, coverage or FSS arithmetic
changed. Archive layouts and original array bytes are preserved.

## Retained checks

Work key: `numerical-consumption-bw6rw944`. The original review work key remains
`numerical-chain-review-94yr5hat`; its results were not rewritten.

The focused numerical program, archive, C job and study-handoff suites pass:
78 tests in 38.015 seconds, with a four-thread numerical environment and actual
two-thread C job controls. Tests include real and complex double frames,
unchanged producer summaries, failed attempts, complete collection/history,
explicit revalidation, and changed, missing, linked, unbound or unexpected
archive files. Bound float32, complex64, integer, nonfinite, wrong-shape and
changed-energy arrays are rejected by ordinary loading. Patching compilation,
pair validation and eigensolves to fail does not prevent ordinary measurements;
explicit reopening still calls pair validation.

The same analytic probes that reproduced the costs now give:

| Check | Reviewed predecessor | Corrected consumer |
| --- | --- | --- |
| Resident NPZ bytes after two dimension-256 dense solves | 1,051,392 then 2,102,784 | 0 then 0 |
| NPZ bytes hashed by two `describe` calls | 4,205,568 | 0 |
| H compilations for local and entropy measurements of one dimension-64 partial frame | 2 | 0 |
| Repeated pair validations / spectral screens | 2 / 2 | 0 / 0 |
| Eigensolves during those measurements | 0 | 0 |

All 512 complete dense levels match the independent onsite-product spectrum.
Both NPZ files match the original in-memory writer byte for byte. The partial
control retains ground energy -9, onsite projector expectation 1 and entropy
approximately 1.05e-22. Both studies reopen through the frozen study reader.
The first new dtype test mistakenly treated an already complex, anonymized
fermion input as real; correcting the test to use the actual real binary-cell
and complex fermion controls produced the passing result above.

## Remaining work

This change removes unnecessary lifetimes and repeated calculation. It does
not qualify the existing memory upper estimates: observation preflight still
counts the archived dense H that it does not load, and Python output/storage
lifetimes deserve explicit accounting. Unfinished research-context recovery,
periodic scientific review and autonomous experiment-selection qualification
remain separate follow-ups in the existing numerical role and harness.
