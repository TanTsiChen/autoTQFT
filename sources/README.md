# External validation source pins

`sources/` contains versioned manifests and query contracts for external
scientific inputs and validation. The external validation profiles read
snapshots from a separate data workspace. Source-blind category searches
do not receive these inputs. A source pin identifies the data and confers
no product-database authority.



The [realization design](../docs/design/realization-protocol.md#verified-external-inputs-for-development)
also permits an explicitly external development target collection. Complete
supplied category data or outputs of applicable known constructions must meet
the required exact category and target profiles. Source-datum self-consistency
is a separate, narrower result. Preserve external origin and verification
evidence; this collection is neither source-blind discovery nor a public
database release. Concrete collection packaging remains a design task.

Current benchmark progress is in [Status](../STATUS.md); its execution order is
in the [Roadmap](../docs/ROADMAP.md). Dated external-source results remain in
`docs/reports/` rather than this operating guide.

## Tracked contracts

The repository tracks:

- `manifest.json`, the selected AnyonWiki, Gannon--Hoehn--Yamauchi, and Kac
  source identities;
- the finite Kac query manifests;
- the GHY official-listing/capture manifest;
- AnyonWiki source-universe and authentication contracts;
- source-capture and validation schemas; and
- tests and reports that bind source/artifact hashes.

## AnyonWiki data and attribution

The [AnyonWiki audit](../docs/reports/anyonwiki-current-complete-data-audit-2026-11-05.md)
uses two sources for different purposes. For the database and its authors,
see [Delaney, Razzouk, Slingerland and Vercleyen, *AnyonWiki.org*](https://arxiv.org/abs/2610.30081).

- The [evidence archive](../docs/reports/evidence/anyonwiki-current-2026-11-05/README.md)
  includes the 989 individual downloads linked from the
  [catalogue snapshot](https://github.com/anyonwiki/anyonwiki.github.io/blob/a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc/pages/Lists/losmffc.md).
  The audit checked the coordinates in these downloads.
  The [site repository's license file](notices/anyonwiki-site.txt)
  accompanies that snapshot.
- The [AnyonWikiDatabase snapshot](https://github.com/anyonwiki/AnyonWikiDatabase/tree/b106858d88b3ff29b01ebc859bafbd04ab736bc1)
  provided candidate exact values for some numerical coordinates.
  The audit checked these values against the original entries.
  See the [database license](notices/anyonwiki-database.txt) and the
  [upstream software notices](https://github.com/anyonwiki/AnyonWikiDatabase/tree/b106858d88b3ff29b01ebc859bafbd04ab736bc1/LICENSES).

Check each source's terms before redistributing its data. Verification
alone establishes no redistribution rights.

<details>
<summary><strong>Configure and record an external data source</strong></summary>

## Configure an external profile

Follow [Install and operate](../docs/INSTALL_AND_OPERATE.md). Copy the external
environment example to its ignored local file and set:

```text
ANYONWIKI_DIR
GANNONHOEHN_DIR
KAC_ARCHIVE
KAC_BIN
KAC_SOURCE_CAPTURE
```

`AUTOTQFT_EXTERNAL_DB_ROOT` is an optional convenience parent and is not a
source identity. All external variables are forbidden in blind production.

Check the configured profile with:

```sh
source .autotqft/env.validation.local
"$AUTOTQFT_PYTHON" scripts/check_environment.py external
```

The check authenticates configured source bytes. Missing inputs produce an
unavailable environment, not a source or category verdict. The source-byte
check reads the existing registry: it
does not regenerate three source universes, compare recorded producer hashes
with current code, or rewrite a completed source pin. Full occurrence/mapping
replay and independent scientific checks remain separately available through
the source-specific universe consumers.

The Kac consumer derives its exact comparison fields directly from the pinned
capture; it does not require a separately generated validation database.
Original derived caches, decimal diagnostics and mixed-layer legacy records
remain historical evidence with their producing Git revision, not live inputs
or exact category proofs. Their old environment variable remains forbidden in
blind production because it still reveals external information.

## Capture boundary

`GANNONHOEHN_DIR` names a complete replayable official-listing capture. A new
live observation is written to a fresh external root:

```sh
"$AUTOTQFT_PYTHON" prototype/ghy_online_capture.py --capture \
  --output-root <fresh-external-capture-root>
"$AUTOTQFT_PYTHON" prototype/ghy_online_capture.py --replay \
  --output-root <fresh-external-capture-root>
```

Timeout/retry settings are operational only. Exhausting them leaves the
capture nonterminal and cannot remove a listed record. Reauthentication
against a mutable website establishes only whether the live response differs
from the frozen capture; it is not an external-error verdict.

The local Kac capture entry is
`prototype/gen_kac_reference.py --write-source-v1 --output <new-capture.json>`.
`KAC_SOURCE_CAPTURE` may supply the selected path; there is no implicit fixture
destination. Write mode refuses existing files and guarded repository state
before invoking Kac. `--check-source-v1` compares a fresh observation with the
selected existing capture without modifying it; `--dry-run-source-v1` needs no
output. Both retain source observations, not category-validity authority.
The new-file rule also applies to selected AnyonWiki exact-candidate exports
and bounded ring-comparison reports; see the [operating commands](../docs/INSTALL_AND_OPERATE.md).

</details>

<details>
<summary><strong>Move data and preserve source identity</strong></summary>

## Move a workspace without changing identity

1. Copy the exact external bytes to the new data workspace.
2. Set the five source paths for that machine.
3. With the recorded pin and its retained contracts, run:

   ```sh
   "$AUTOTQFT_PYTHON" prototype/source_universe.py --check-sources
   ```

Do not run a write command to make migration pass. If bytes differ, create a
new versioned acquisition/query identity and review it explicitly.
The old whole-registry generator is retired from current main; its producing
revisions remain recoverable in Git. A new acquisition is an explicitly
reviewed scientific work unit, not an environment-repair command. Historical
producer identities and replay summaries in the original manifest remain
unchanged; checking its bytes does not reauthorize those scientific claims.

## Portable tree identity

The `autotqft-tree-sha256-nul@v1` identity excludes absolute paths, mtimes,
permissions, usernames, and host metadata. It hashes NFC-normalized
POSIX-relative entries in sorted order:

```text
directory: "D" + NUL + UTF-8(path) + LF
file:      "F" + NUL + UTF-8(path) + NUL + lowercase SHA-256 + LF
```

The final line feed and empty-directory records are included. Symlinks,
special files, and Unicode-normalization collisions fail closed.

Paths are relative to the source's declared logical root, not to the repository
or the external workspace. Kac inputs use individually named file/document
hashes rather than a Kac tree root.

</details>

<details>
<summary><strong>Interpret and compare source records</strong></summary>

## What a matching pin proves

A match proves byte identity with the named snapshot/capture contract. A
source-universe replay may additionally prove complete occurrence accounting
or exact parsing for its declared finite source scope.

It does not by itself prove:

- source correctness;
- category validity or equivalence;
- native-profile reproduction by autoTQFT;
- exact mapping into a product category;
- external union closure or global novelty;
- a complete external-record disposition;
- product admission/release; or
- permission to redistribute source bytes.

Those claims require their own exact subjects, comparisons, evidence, and
review. The stable completeness layers are specified in
[External benchmark design](../docs/design/external-database-scientific-benchmark-completeness.md).

## Targeted FP scientific comparison

The retained Python/SymPy and independent Julia/Nemo implementations can check
an explicit record selection without solving pentagon equations or enumerating
categories. With the local core environment and `ANYONWIKI_DIR` configured,
run from the selected frozen checkout:

```sh
"$AUTOTQFT_PYTHON" -B prototype/anyonwiki_fp_dimensions_integration_test.py \
  --record FR_2_1_0_1 --record FR_2_1_0_2 --record FR_3_1_0_3 \
  --record FR_5_1_0_10 --record FR_6_1_0_14 --record FR_8_1_0_36 \
  --output <fresh-external-result.json>
```

Bind `JULIA_VERIFY_PROJECT` to that checkout's `prototype/jl`. The test assumes
the snapshot in `manifest.json`; confirm the selected raw files against that
source revision before interpreting a historical-error regression. It reports
record-boundary progress and compares all selected scientific results, not
just residual counts. Its optional JSON output refuses to overwrite a file.
Without `--record`, the existing full-snapshot regression remains available;
it is not required for every edit. Neither mode grants whole-category validity.

## Source assertion semantics

Keep occurrence inventory, exact parse, source-datum consistency, product
comparison, source correctness, and record disposition separate. Blank or
absent content is not a negative assertion. A source `false` token is an
assertion to be interpreted and checked, not a theorem.

A proposed external error requires authenticated source bytes, a precise
source-level proposition, convention/entity review, independent exact
evidence and human review where selected. Record-level disposition is a
separate claim; a complete proof about one field cannot decide a whole record.

The fixed seven-page GHY support-capture protocol and legacy WZW fixture
writer are retired. Their original query, semantic declarations, source
observations and numerical fixtures are not rewritten. Historical operation
uses producing revision `22dac31a`; current listing/universe and exact
comparison consumers do not depend on those producers. In particular, the
old twist/quantum-dimension fingerprint match is not exact category identity
or admission evidence. A new source-level question must select its actual
input and comparison, not silently enrich an older observation.

</details>

<details>
<summary><strong>Platform limits</strong></summary>

## Platform limits

Hermetic source tests and blind production can run without external data.
Re-executing a pinned platform-specific binary may require a compatible host or
VM. A different official binary is a separately versioned corroboration route,
not a replacement for the pinned input.

</details>
