# Arithmetic privacy findings and historical numerical remediation

Scope: issue [#304](https://github.com/TanTsiChen/autoTQFT/issues/304), following
merged CI repair #306. The scanner correction and historical replacements are
separate deliverables. This change does not resolve the genuine historical
findings or authorize a remote history rewrite.

## Scanner correction

The original matcher treats matrix expressions such as `A@A-np.eye(n)` as
mailboxes. Recognize the demonstrated expression shape: identifier/attribute
operands followed by an explicitly called NumPy array constructor. The bounded
spellings are `np`/`numpy` with `array`, `eye`, `identity`, `zeros`,
`ones` or `diag`. This is a lexical exception, not a Python parser or a
general guarantee that arbitrary arithmetic is recognized.

A following parenthesis alone is insufficient. Actual addresses with a
parenthesized note, quoted addresses, non-call tokens and an address beside a
permitted expression remain findings. No branch, file, line, commit or content
hash is exempted. Existing named historical debt is unchanged.

Validation:

- The new residual fixture fails against the base scanner.
- All 124 privacy controls pass, including 21 new expression/address and
  historical-commit controls. Shell syntax and diff checks pass.
- Rescanning the same frozen 182-ref snapshot examines 89,081 items. Findings
  decrease from 29 to 20: eight historical-blob false positives and one
  commit-message false positive disappear; the 20 genuine local-path objects
  remain findings. This is the previously recorded snapshot, not a claim to
  reconstruct the unavailable original weekly ref snapshot.

## Local replacement preparation

All 20 path-bearing objects originate in the independent root commit
`c3289e9be458a7bcd3a836fe3160255cfc825485` and its one descendant,
`1c09ca95023bf9ad6776cba8b36c165e2d3fe541`, on `xiao_update`.
The local draft changes only those objects and the resulting two commit IDs;
other refs and original objects are retained.

- Four stderr objects redact home-directory prefixes.
- Fourteen submission templates read the case and Julia paths from explicit
  local configuration. Site selection and log destinations become caller
  submission options. Numerical command arguments and CPU/memory/time
  declarations are unchanged. These are historical templates requiring local
  configuration, not newly qualified cluster jobs.
- Two HDF5 objects change only the live JSON field
  `settings/environment/active_project`. The files also contain deleted older
  summary storage, so overwriting the active dataset alone leaves a disclosure.
  Native HDF5 object copying produces compact replacement files without that
  unreachable storage.

For the two HDF5 copies, respectively, 2,919 and 3,511 non-summary datasets
remain equal; all 2,211 and 2,659 numerical datasets are bitwise identical.
Dataset names, types, shapes, layout properties, attributes and object-link
structure were checked. All remaining JSON leaves are unchanged. Original
files remain available privately. No state solve or physical measurement was
repeated, and no new scientific result is claimed.

The unpublished replacement tip is
`68ad2ded0089f794c6340e3c3b208ef754ad0b4d`. Its commit/blob mappings,
sanitized payloads, reproduction scripts and verification results are retained
with the work unit. This ID is a review candidate, not an available remote
replacement.

The full audit of that local replacement passes over all 182 frozen refs.
Both histories contain 61,608 reachable objects; only 20 blobs, 18 ancestor
trees and two commits differ. The audit reports 81,409 items rather than
89,081 because the draft bare repository has no 7,672-entry worktree index;
every original index object remains covered in its reachable history. This
is a local replacement qualification, not a clean remote-history claim.

## Remaining publication boundary

Existing reports and ledger events cite the original contribution. Preserve
those historical facts and record the old-to-new mapping. After an authorized
replacement, update functional source hyperlinks to the sanitized equivalent;
the linked scientific source/result objects are unchanged.

Remote replacement requires explicit authorization for the one branch, an
unchanged-tip lease and post-publication verification. It does not authorize
rewriting main, deleting original scientific evidence or automatically
modifying other clones. Provider-retained copies require separate assessment.
Keep #304 open until the actual published refs have their recorded disposition
and the corresponding all-ref audit succeeds.
