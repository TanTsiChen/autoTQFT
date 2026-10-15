# Arithmetic privacy findings and historical numerical remediation

Scope: issue [#304](https://github.com/TanTsiChen/autoTQFT/issues/304), following
merged CI repair #306. The scanner correction and historical replacements are
separate deliverables. The scanner correction is submitted in PR #307. The
separately authorized historical replacement was published on 2026-10-15.
Review then found truncated summaries in its two HDF5 replacements. The
corrected files are published at `9af4a293e4917c04bbb4c3684e8282a6c509e618`
through an ordinary fast-forward commit. Main was not rewritten and original
scientific evidence remains retained.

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

## Initial historical replacement and review finding

All 20 path-bearing objects originate in the independent root commit
`c3289e9be458a7bcd3a836fe3160255cfc825485` and its one descendant,
`1c09ca95023bf9ad6776cba8b36c165e2d3fe541`, on `xiao_update`.
The initial replacement changes those objects and the resulting two commit
IDs; other refs and original objects are retained.

- Four stderr objects redact home-directory prefixes.
- Fourteen submission templates read the case and Julia paths from explicit
  local configuration. Site selection and log destinations become caller
  submission options. Numerical command arguments and CPU/memory/time
  declarations are unchanged. These are historical templates requiring local
  configuration, not newly qualified cluster jobs.
- Two HDF5 objects require redaction of the live JSON field
  `settings/environment/active_project`. The files also contain deleted older
  summary storage, so overwriting the active dataset alone leaves a disclosure.
  Native HDF5 object copying removes that unreachable storage. The initial
  copies passed privacy checks but truncated their live summaries, as described
  below.

| Original commit | Initial published replacement |
| --- | --- |
| `c3289e9be458a7bcd3a836fe3160255cfc825485` | `22125fed78e091b7c9cb61889d47c28c2e191d8b` |
| `1c09ca95023bf9ad6776cba8b36c165e2d3fe541` | `68ad2ded0089f794c6340e3c3b208ef754ad0b4d` |

Author/committer records, dates and commit messages remain unchanged. The
authorized publication used an exact original-tip lease for
`refs/heads/xiao_update`. The remote tip was verified immediately afterward;
the before/after remote snapshot changed only that branch. Main remained
`8309c55bb4e2d29aba72cc2ae6a513b0c55d61d7`.

The privacy audit of that local replacement passes over all 182 frozen refs.
Both histories contain 61,608 reachable objects; only 20 blobs, 18 ancestor
trees and two commits differ. The audit reports 81,409 items rather than
89,081 because the draft bare repository has no 7,672-entry worktree index;
every original index object remains covered in its reachable history. This
is a local privacy result, not evidence that the saved summaries remain usable.

Review of the actual published HDF5 blobs found that both `summary_json`
datasets fail `json.loads` after reopening. Their fixed string capacities are
511,134 and 567,058 bytes. The initial redaction marker made the intended JSON
four bytes longer than each capacity; the saved values are five bytes shorter
than the intended values. Other datasets, including numerical arrays, remain
unchanged. The former claim that every remaining summary value was preserved
was therefore incorrect.

The producing check compared parsed JSON before writing. The subsequent
payload comparison excluded `summary_json`, so neither check tested the saved
summary. A privacy pass and unchanged numerical arrays cannot establish that
the complete scientific record can be read.

## Corrected saved-file boundary

Both files were regenerated from the retained originals, using the shorter
`<HOME>` marker and keeping the original HDF5 string types. Each candidate is
written to a staging file, closed, and reopened by a fresh reader before it is
accepted. The check parses the saved JSON, compares its complete document and
exact bytes with the intended redaction, and checks all other datasets,
attributes, types, shapes, layout properties and object-link structure. The
only changed JSON leaf is `settings/environment/active_project`. The whole
saved file is also checked for residual home prefixes, including unreachable
storage.

| Original case | Non-summary datasets preserved | Numerical datasets bitwise identical | Attributes preserved | Saved summary bytes |
| --- | ---: | ---: | ---: | ---: |
| Checkerboard hard-core boson | 2,919 | 2,211 | 2,448 | 511,129 |
| Honeycomb spinless fermion | 3,511 | 2,659 | 2,944 | 567,053 |

The acceptance check rejects both previously published truncated summaries.
It also rejects a changed numerical payload and a changed non-redaction JSON
leaf for each file: six adverse controls in total. All 6,430 non-summary
datasets and 4,870 numerical datasets are preserved. No state solve or physical
measurement was repeated, and no new scientific result is claimed.

The corrected commit `9af4a293e4917c04bbb4c3684e8282a6c509e618` changes only
these two files and is a direct child of `68ad2ded0089f794c6340e3c3b208ef754ad0b4d`.
It was published by ordinary fast-forward push, without another history rewrite.
Before/after remote snapshots show only `refs/heads/xiao_update` changing.

| Case | Corrected HDF5 blob |
| --- | --- |
| Checkerboard hard-core boson | `7280143d5708a2491e50b6c13b97028cceb68c7d` |
| Honeycomb spinless fermion | `2ffb12cc7a292c5dc5c8a88149e9a9ecabb39375` |

GitHub resolves both files at the corrected commit to these verified blob IDs.
The initial sanitized commits remain historical records; their truncated HDF5
summaries must not be used as complete results. Original files, the initial
failed preparation and its evidence, the corrected preparation source, and
saved-file validation records remain retained with the work unit.

## Publication verification and remaining boundary

Existing reports and ledger events cite the original contribution. Preserve
those historical facts and record the old-to-new mapping. The three functional
source hyperlinks in the honeycomb MPS T report now use the corrected commit;
their linked scientific source/result objects are unchanged.

The historical privacy replacement is separate from the normal scanner PR:
the latter passed the native clean-HEAD development gate; the historical
branch was checked by its history scan, exact payload and reopened HDF5
comparisons, and all fourteen submission-script syntax checks. No new
scientific computation or modern-runtime qualification of the historical
branch is claimed.

The initial post-publication privacy audit used a snapshot of all 184 remote
branch/tag refs and the corrected scanner at `ab75357594cae994b3be1c9362444cbf5053b9a9`.
It passed: `privacy_scan=PASS items=81427`, in 277 seconds. The snapshot digest
is `b41313c65bc33b174fd688eadbf5ac16163342e3b405ed03d1f047d38a7223e8`.
That audit did not check JSON semantics. After the HDF5 repair, a fresh frozen
snapshot of 185 actual remote branch/tag refs passes:
`privacy_scan=PASS items=82396`, in 284 seconds. Its snapshot digest is
`855471fec0723b6cf6a3d398ac5db80af895f2b68b967a8649928bf4332a7187`;
the scanner bytes are unchanged from the reviewed #307 scanner. This snapshot
includes the corrected historical tip and precedes publication of this PR's
receiving update. The scanner reads reachable Git objects, including historical
blobs and commit messages; its empty worktree has no additional index entries.
GitHub also resolves all three updated source links to the verified unchanged
blob IDs.

Keep #304 open until scanner review/merge is complete. The scanner's first PR
head passed both remote CI jobs; main still needs that lexical correction.
Provider-retained copies and stale clones remain outside the
reachable-ref claim; no original scientific evidence was deleted and no other
clone was modified.
