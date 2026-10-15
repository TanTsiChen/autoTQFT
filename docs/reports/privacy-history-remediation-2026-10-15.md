# Arithmetic privacy findings and historical numerical remediation

Scope: issue [#304](https://github.com/TanTsiChen/autoTQFT/issues/304), following
merged CI repair #306. The scanner correction and historical replacements are
separate deliverables. The scanner correction is submitted in PR #307. The
separately authorized historical replacement was published on 2026-10-15;
main was not rewritten and original scientific evidence remains retained.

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

## Historical replacement

All 20 path-bearing objects originate in the independent root commit
`c3289e9be458a7bcd3a836fe3160255cfc825485` and its one descendant,
`1c09ca95023bf9ad6776cba8b36c165e2d3fe541`, on `xiao_update`.
The replacement changes only those objects and the resulting two commit IDs;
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

The replacement tip is
`68ad2ded0089f794c6340e3c3b208ef754ad0b4d`. Its commit/blob mappings,
sanitized payloads, reproduction scripts and verification results are retained
with the work unit.

| Original commit | Published replacement |
| --- | --- |
| `c3289e9be458a7bcd3a836fe3160255cfc825485` | `22125fed78e091b7c9cb61889d47c28c2e191d8b` |
| `1c09ca95023bf9ad6776cba8b36c165e2d3fe541` | `68ad2ded0089f794c6340e3c3b208ef754ad0b4d` |

Author/committer records, dates and commit messages remain unchanged. The
authorized publication used an exact original-tip lease for
`refs/heads/xiao_update`. The remote tip was verified immediately afterward;
the before/after remote snapshot changed only that branch. Main remained
`8309c55bb4e2d29aba72cc2ae6a513b0c55d61d7`.

The full audit of that local replacement passes over all 182 frozen refs.
Both histories contain 61,608 reachable objects; only 20 blobs, 18 ancestor
trees and two commits differ. The audit reports 81,409 items rather than
89,081 because the draft bare repository has no 7,672-entry worktree index;
every original index object remains covered in its reachable history. This
is a local replacement qualification, not a clean remote-history claim.

## Publication verification and remaining boundary

Existing reports and ledger events cite the original contribution. Preserve
those historical facts and record the old-to-new mapping. The three functional
source hyperlinks in the honeycomb MPS T report now use the replacement;
their linked scientific source/result objects are unchanged.

The historical privacy replacement is separate from the normal scanner PR:
the latter passed the native clean-HEAD development gate; the historical
branch was qualified by its full replacement-history scan, exact payload and
HDF5 comparisons, and all fourteen submission-script syntax checks. No new
scientific computation or modern-runtime qualification of the historical
branch is claimed.

The post-publication audit uses a fresh snapshot of all 184 actual remote
branch/tag refs and the corrected scanner at `ab75357594cae994b3be1c9362444cbf5053b9a9`.
It passes: `privacy_scan=PASS items=81427`, in 277 seconds. The snapshot digest
is `b41313c65bc33b174fd688eadbf5ac16163342e3b405ed03d1f047d38a7223e8`.
This audit reads reachable Git objects, including historical blobs and commit
messages; its empty worktree has no additional index entries. GitHub also
resolves all three updated source links to the verified unchanged blob IDs.

Keep #304 open until scanner review/merge is complete. The scanner's first PR
head passed both remote CI jobs; main still needs that lexical correction.
Provider-retained copies and stale clones remain outside the
reachable-ref claim; no original scientific evidence was deleted and no other
clone was modified.
