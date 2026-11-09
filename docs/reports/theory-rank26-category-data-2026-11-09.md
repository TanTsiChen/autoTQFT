# Exact coordinates for the rank-26 bosonic and rank-16 fermionic categories

This packet preserves the completed author-directed coordinate calculation for
the sectors of the previously certified unitary rank-six category. The import
base is `8ddd02f7d61fad34a717e0a5d294d8b9d37526e2`, which retains the
[parent and centre certificate](theory-rprime4-unitary-centre-2026-11-04.md).
All 103 files bound by the original package inventory, plus the inventory
itself, are imported without byte changes. The packet's directory takes the
place of the original `nature-draft` root in its relative-path layout.

## Result and verification scope

| Sector | Rank | Maximum fusion multiplicity | Stored R blocks | Dense R scalar slots |
| --- | ---: | ---: | ---: | ---: |
| Bosonic UMTC B | 26 | 9 | 5,336 | 20,912 |
| Fermion centralizer F | 16 | 8 | 1,952 | 5,480 |

The data contain all 26 central half-braidings and complete inclusion bases for
all 676 ordered tensor products, covering 5,336 nonzero fusion spaces. Complete
N and R data are stored explicitly. Every F block is determined and can be
generated exactly from the stored inclusions and the parent associator. The
191,574,272 dense F scalar slots of the bosonic category have not been exported
as a flat table. The rank-16 sector inherits the same basis choices and retains
the local fermion and its specified rank-26 minimal modular extension.

The [original technical report](evidence/rank26-category-data-2026-11-09/rank26-category-data-20261108.md)
gives the construction, field, basis conventions and resource observations.
The retained exact checks cover all half-braiding coherence conditions, complete
fusion decompositions, balancing in every R block, and recovery of all 676
oriented bosonic S entries. Selected explicit F blocks, both hexagons for each,
a pentagon and braid invariants were checked separately. All three corruption
controls were rejected. Full derived coherence follows from the centre
construction and complete verified decompositions, rather than exhaustive
enumeration of every derived pentagon and hexagon equation.

The bases are not asserted orthonormal. Positive fusion-space Gram matrices
have not been exported for these sectors; categorical unitarity is inherited
from the certified unitary parent and its centre. This is a retained research
certificate and coordinate package, not an admission through the maintained
complete-NFR database interface or a new maintained verifier. The increment
does not establish a new novelty, equivalence or microscopic-realization claim.

## Reuse and import checks

The [original inventory](evidence/rank26-category-data-2026-11-09/source-data/rank26-category-data-20261108/coordinate-package-manifest.json)
binds the actual source and data. The
[mathematical check receipt](evidence/rank26-category-data-2026-11-09/source-data/rank26-category-data-20261108/coordinate-checks.json)
and [sanitized execution record](evidence/rank26-category-data-2026-11-09/source-data/rank26-category-data-20261108/execution.json)
are preserved. Private cluster configuration, scheduler logs, transfer archives
and temporary files are excluded. The earlier parent certificate is included
unchanged in the packet so its relative-path programs remain portable.

Using Python 3.12 or later with `python-flint==0.9.0`, from the repository root:

```sh
python -B -O docs/reports/evidence/rank26-category-data-2026-11-09/check_import.py
python -B docs/reports/evidence/rank26-category-data-2026-11-09/analysis/export_rank26_category_data.py --sector bosonic --F 5 5 5 6 --output /tmp/F5556.json
python -B docs/reports/evidence/rank26-category-data-2026-11-09/analysis/export_rank26_category_data.py --sector fermionic --R 30 30 7 --output /tmp/Rhh1.json
```

The [import receipt](evidence/rank26-category-data-2026-11-09/import-checks.json)
records unchanged file hashes and fresh optimized exports from an unrelated
working directory: complete bosonic and fermionic N, a four-dimensional F
block, and fermion self-exchange. These outputs match the retained originals,
including the remote F check and R_hh^1 = -1. The complete stored R inventory
was also reopened. This tests portability and retention; the unchanged remote
mathematical qualification is reused rather than represented as a new
independent implementation or a repeated full construction.

The initial staged privacy lint reported one `personal_email` match inside
compressed bytes of `fusion-bases/a19.json.xz`. Its decoded JSON contains no
`@` character; the [original finding review](evidence/rank26-category-data-2026-11-09/privacy-review.json)
retains both hashes and that result. The publication correction scans decoded
XZ content with the existing rules and explicitly rejects invalid or over-limit
streams. Eleven added controls cover genuine compressed contact data, renamed
files, concatenation, padding, corruption, staged input and deleted historical
content. The old scanner misses the synthetic compressed contact; the corrected
scanner rejects it and accepts the unchanged scientific basis file. The full
privacy self-test passes. No scientific evidence bytes are changed, and remote
publication uses the ordinary native pre-push gate.
