# External validation source pins

**Audience:** validation maintainers and contributors migrating a workspace

**Status:** active pre-release source contract

**Purpose:** define what the repository pins, what remains external, and how a
source snapshot is moved or versioned without rebasing its identity

Current scientific coverage, defects, and the ordered path from these pins to
complete external validation are owned by [ROADMAP section 5](../docs/ROADMAP.md).
The [2026-08-20 repository audit](../docs/reports/repository-science-code-and-documentation-audit-2026-08-20.md)
records the current point-in-time evidence.

## Tracked and external layers

The repository tracks:

- `manifest.json`, the current three-source content pin;
- `kac_query_manifest_v1.json`, the historical finite Kac baseline, and
  `kac_query_manifest_v2.json`, the current explicit 426-point finite query
  contract;
- `ghy_online_query_manifest_v1.json`, the uncapped official-listing query
  contract for the Gannon--Hoehn--Yamauchi source;
- the AnyonWiki online-authentication and source-universe contracts;
- the pre-genesis own-canon source-universe contract and portable release pin;
- source-capture/validation schemas, writers, and hermetic tests; and
- reports that reference source-record and artifact hashes.

The separate external-data workspace holds:

- the AnyonWiki snapshot and the exact Gannon--Hoehn--Yamauchi online response
  capture;
- the official Kac archive and its pristine extracted member; and
- the full Kac source capture and linked validation-derived annex.

Full external content is not committed pending source-specific redistribution
review. The blind product DB never contains any of it.

The own-canon release pin resolves its derived-tree relative path below the
permanent core-environment variable `AUTOTQFT_DATA`. Validators receive that
resolved artifact root at runtime; the host expansion never enters a release
identity or committed record.

## Configure

Follow the [installation and operation runbook](../docs/INSTALL_AND_OPERATE.md),
copy `.autotqft/env.validation.local.example` to its ignored local name, and
set these machine-local paths there:

```text
AUTOTQFT_EXTERNAL_DB_ROOT  # optional convenience parent, not a source identity
ANYONWIKI_DIR
GANNONHOEHN_DIR
KAC_ARCHIVE
KAC_BIN
KAC_SOURCE_CAPTURE
KAC_VALIDATION_DERIVED
```

`KAC_BIN` must be byte-identical to the named member of `KAC_ARCHIVE`.
Runtime codesigning or quarantine repair is applied only to an ephemeral
execution copy.

`GANNONHOEHN_DIR` must name a completed `ghy-online-capture@v1` root, not the
older partial mirror. The capture definition reads all five official listing
pages and the source glossary, retains every distinct listed record, and GETs
each listed record's `.html`, `.m`, and `.std` endpoint. It retains HTTP 404
responses instead of dropping those records. To create a new, separately
versioned observation in an empty external-data path:

```bash
"$AUTOTQFT_PYTHON" prototype/ghy_online_capture.py --capture \
  --output-root <external-ghy-capture-root>
"$AUTOTQFT_PYTHON" prototype/ghy_online_capture.py --replay \
  --output-root <external-ghy-capture-root>
```

Transport parallelism, request timeout, and retry attempts are operational
controls only. Exhausting any attempt aborts the whole capture and leaves no
terminal artifact; none can remove a record or endpoint from the query. A
fresh comparison with the mutable live site is explicit:

```bash
"$AUTOTQFT_PYTHON" prototype/ghy_online_capture.py --reauthenticate-online \
  --output-root <external-ghy-capture-root>
```

A changed live response means only that the live site and frozen capture
differ; it is not an external-error verdict.

## Migrate without changing identity

1. Copy the same external snapshot bytes to the new data workspace.
2. Set the six required source paths for that machine; optionally set the
   convenience `AUTOTQFT_EXTERNAL_DB_ROOT`. All seven variables are forbidden
   in blind production, but only the six source paths are external-profile
   inputs.
3. From the repository revision that owns the manifest, run:

   ```bash
   "$AUTOTQFT_PYTHON" prototype/gen_sources_manifest.py --check
   "$AUTOTQFT_PYTHON" prototype/gen_kac_reference.py --check-derived-v1
   ```

Do not run `--write` to make migration pass. The
`autotqft-tree-sha256-nul@v1` identity excludes absolute paths, mtimes,
permissions, usernames, and host metadata. It hashes records sorted by
NFC-normalized POSIX-relative name and type, encoded as:

```text
directory: ASCII("D") + NUL + UTF-8(path) + LF
file:      ASCII("F") + NUL + UTF-8(path) + NUL
           + lowercase-ASCII(file-SHA-256) + LF
```

The final LF is included. Directory records make empty source directories part
of identity. Symlinks, special files, and Unicode-normalization collisions fail
closed.

“Relative” means relative to the source entry's declared logical root, never
relative to the autoTQFT repository or the external-data workspace:

- `anyonwiki-data-root@v1` resolves `ANYONWIKI_DIR` to the checkout root (or
  its named child when the configured path is the package parent), then hashes
  exactly the AnyonWiki checkout's own `data/`; and
- `gannon-hoehn-online-capture-root@v1` first replays the capture manifest,
  listing projection, every response binding, and complete file accounting,
  then hashes exactly the directory named by `GANNONHOEHN_DIR`.

There is no autoTQFT-repo-level `data/` implied by this contract. The repo's
`sources/` directory contains only pins and query contracts.

Kac inputs are individually named file/canonical-document hashes, so no Kac
tree root participates in their identity. Repo-relative generator/backend paths
are only stable labels for Git-tracked implementation files; their bytes are
hashed separately.

If bytes differ, the contributor has a different source snapshot. Preserve the
old manifest in Git history, assign the new source acquisition and query
contract a versioned identity, regenerate its evidence, and review the change
explicitly. Never “refresh” hashes merely because a path, user, machine, or
filesystem changed.

## Missing data and platform limits

A contributor without the external package can run the hermetic test suite and
the union-blind production machinery. External validation reports
`UNAVAILABLE` until the package is configured; it does not rewrite the source
pin or become a product failure.

The captured JSON and validation-derived replay are portable. Re-executing the
currently pinned Kac archive member requires a compatible host or VM. Another
official platform binary is useful as an independently versioned corroboration
path, not as a replacement for the pinned member.

## What a matching pin proves

A match proves byte identity with the configured snapshots and named capture
artifacts. The current independently implemented source replayers additionally
establish the declared source-local universes for all three external databases:

- AnyonWiki: 5,393 source items and 2,745 source-local records, including all
  353 based-ring detail pages, with terminal exact rank and integer-fusion-
  tensor source adaptations;
- Gannon--Hoehn--Yamauchi: 2,038 source items and 677 listing records, of which
  655 have exact necessary-invariant adaptations while 21 field-absent records and
  one parse conflict remain explicit nonterminal obligations; and
- Kac v2: all 426 explicit query points, with 130 full-fusion and 296
  metadata-only records retained and adapted at their declared exact-invariant
  depth.

A source-universe replay alone is not native-profile closure. Separately, the
2026-08-17 candidate source-local adapter checkpoint establishes:

- the GHY candidate streams all 677 legacy records through independently
  implemented native-profile construction and replay. It also handles one
  current global and 656 current membership profiles from a separately pinned
  validation-support annex. Those 657 profiles are not external-union
  membership and do not rewrite the legacy records. The annex's 7,940 HTML
  sections are rendering evidence only; translation, correlation, semantic
  completeness, source correctness, reproduction, and mapping authority remain
  false;
- the AnyonWiki candidate streams all 2,745 records through primary construction
  and a separately implemented replay: 353 based-ring, 989 listed-category,
  410 modular-data, and 993 aggregate F/pivotal/optional-R occurrences. Each raw
  occurrence belongs to exactly one terminal item. An absent optional R remains
  `SOURCE_FIELD_ABSENT`, and a nested packaged copy remains metadata rather than
  a second scientific assertion; and
- the Kac candidate streams all 426 pinned query records through primary and
  independent source/transcript replay. Every retained source observation
  accounts for its five logical field states, and every present raw field is
  assigned exactly once, while
  the query manifest, generator, backend, and capture schema are exact
  construction links rather than scientific assertions. The observed 130
  full-fusion and 296 metadata-only split is a property of this finite query,
  not a Kac capability or source-membership boundary.

The no-dedup record-union selector separately passes adversarial coverage and a
real ordered replay of all 3,848 pinned memberships, checked by an independent
membership oracle. A real process-local stream now also consumes that exact
ordered selection and dispatches each record once through its source-specific
primary and independent adapter. It passes 2,745 AnyonWiki, 677 GHY legacy,
and 426 Kac records; preserves every source occurrence and selector locator;
and mechanically excludes the separate 657-profile GHY current-support annex.
It writes no persistent artifact. This closes a candidate selector-to-source-
local-adapter composition check, not the record assembler, blind-product
native-profile reproduction, assertion dispositions, exact or precision-
certified comparisons, source correctness, external-error adjudication,
stronger mappings, release, writer, product, or union closure.

The AnyonWiki scientific successor separately partitions all 3,531 detail-page
field-family occurrences and checks each page fusion table against its exact
`multtab.csv` tensor. Two source-blind implementations agree for all 353 rings
on based-ring validity, exhaustive basis-subset fusion subrings, adjoint and
upper-central structure, and universal grading. Exact comparison closes 723
displayed N-automorphisms, 1,145 proper subrings, 1,242 linked subring/adjoint
claims, every adjoint subset, and every grading partition. Eleven displayed
upper-series steps were rejected as spurious global-label comparisons: all 353
upper-central rank sequences agree. The 284 ring-display tokens are retained,
and primary plus independent implementations construct complete factorized
coordinate fibres for all 172 transitions. Fifty-three fibres are non-unique,
but all compatible maps have the same exact original-presentation subring
image. This closes all 47 multi-transition chains at the
presentation-independent level, without reconstructing a unique generator
presentation or validating display-name truth.
The three displayed grading-table candidates now have primary and separately
implemented exact replay across all 353 rings, exhaustive relabeling exclusion,
exact named-group/Cayley-table checks, and strictly `PENDING` dossier
candidates. They are still not external-error
verdicts; human review and record assembly remain open. Frobenius--Perron
dimensions now have separate primary and independent source-bound replay for
all 353 pages. Both bind the page fusion table to exact `multtab.csv` N, derive
the exact Perron values, agree on 3,061 symbolic equalities, and accept all
3,071 page plus 3,071 CSV decimals only under strict unique-nearest half-ULP
comparison. They retain the same ten exact symbolic conflict candidates; no
source correctness, external-error, disposition, reproduction, release,
writer, or product authority follows. Two source-bound candidate certificates
retain the complete 353-record projections, and fresh replay composes the ten
conflicts into strictly `PENDING` dossiers while preserving all passing
symbolic and decimal controls. A separate
[human scientific review](../docs/reports/anyonwiki-fp-symbolic-assertion-human-review-2026-08-18.md)
confirms the ten equality contradictions at assertion scope only; no complete
record or database is rejected. Historical dossier bytes remain `PENDING`
as immutable predecessors. Ten distinct successors now bind each predecessor
and the exact report, derive content-bound review events, and pass the real
353-record fresh-child route into ten `OPEN` candidate receipts. Released
admission and record-level assembly remain open. A full 353-page science-inventory candidate now passes
primary and independent replay. It accounts 1,500 assertion and 5,071
nonassertion items; 353 symbolic and 353 numeric page character-token sections;
346 standard `chars.csv` tables and seven unique lossless multiline token grids
with zero lexical residual and unresolved numeric/character semantics; and 307 source SL2-
unavailable states. A separate 46-record lossless source-occurrence replay
passes for 97 physical S blocks and 410 S+h ordinal pairings. Corrected Python/
SymPy and separate Julia/Nemo implementations now exact-join every supported
source-value projection, retaining 361 typed-unresolved S coordinates. The separate
[accepted semantics decision](../docs/reports/anyonwiki-sl2-source-semantics-decision-2026-08-18.md)
freezes the dual-first-index convention and comparison proposition, but grants
no source-value, comparison-result, or release authority. The versioned
`anyonwiki_sl2_source_semantics_v1_candidate.json` contract now binds that
decision, the separate
[fourteen-condition source-datum equation audit](../docs/reports/anyonwiki-sl2-source-datum-validity-equation-audit-2026-08-18.md),
the full equation and comparison policy, six exact source-evidence
files, and the all-false authority boundary; its focused and configured pinned-
source binding checks pass. It is not an exact parser or a value result. It also records 214 absent, 134
source criterion-negative, and five manual/positive categorification states.
The separate
[exact source-parser and independent-replay design](../docs/design/anyonwiki-sl2-exact-source-parser-and-replay.md)
defines the closed source language and two independent implementations without
promoting CSV decimals, guessed aliases, ambiguous branches, or computer-
algebra root ordering into source semantics. Both parser implementations and
the current process-local complete-domain join pass. A complete exact primary
PARI/GP-or-SymPy validity candidate and separate Julia/Nemo replay agree on the
targeted `FR_6_1_0_14` fourteen-equation result and produce an assertion-level
refutation candidate. The complete frozen 410-pair primary/independent
validity campaign now passes over all 46 records and 97 physical `S` blocks,
retaining 382 proved self-consistency candidates, eight exact refutation
candidates, and 20 typed-unresolved data. The source-blind side now has exact
Julia/Nemo and separate Python/SymPy modular projections, two complete unit/
dual-preserving based-ring-isomorphism enumerators, and an exact two-path
`S+h` comparator. The first real sentinel covers the two `FR_2_1_0_1` rows by
the anti-semion (`h=-1/4`, `c=7`) and semion (`h=1/4`, `c=1`) product subjects
respectively and returns exact nonmatches for the crossed pairs. This is
process-local assertion evidence only. The join now also passes against the
actual live causal product projection and live primary/independent source
parses after the source-blind product freeze. Durable comparison closure, the
current four-assurance product denominator now passes a complete 46-record/
410-assertion process-local campaign: 780 exact comparisons over 41 complete
fibres return 2 covered, 388 with no isomorphic based ring in that denominator,
and 20 typed source-exact-datum unavailable. The source denominator remains
complete; the product denominator must expand and the 20 source residuals must
close. Persistent comparison closure, source correctness, database-error
review, record disposition, and all released scientific receipts remain open.
The raw attachment partition is exact: 351 records have five occurrences and
two have six. This is source-local token/availability/polarity inventory, not
character or SL2 truth, source correctness, reproduction, or disposition. The
S/h validity/reproduction/comparison results, five manual claims, seven multiline grids' numeric semantics, remaining profile
science, and complete post-freeze comparison remain open.

An explicit source `false` remains a source-negative scientific assertion with
no theorem or source-correctness authority. Blank or absent content is not
false. A terminal mathematical negative requires the separate exact-
certificate path in [ADR 0045](../docs/decisions/0045-source-negative-assertions-and-exact-negative-certificates.md).
A v2 candidate theorem-obstruction route now proves that one supplied
complete exact noncommutative fusion tensor cannot be the Grothendieck
multiplication of a complex braided fusion category. Its real AnyonWiki
applicability independently binds the unique raw `F` token and exact N tensor.
The item is `OPEN` and carries no record disposition; it neither treats the
source token as proof nor grants source correctness, external-error, blind-
product reproduction, or union authority. A separately typed, content-bound
external-error admission candidate passes its synthetic route and the real FP
assertion-scoped successor route. No dossier has released admission: grading
remains `PENDING`; the FP historical predecessors remain `PENDING`, while ten
different-ID review-confirmed successors yield only `OPEN` receipts. Released
human authentication, external-error admission, primary/independent
execution, route/runtime closure, source inventory/profile, and five-
disposition assembly are still blockers. Candidate receipts cannot be used by
the assembler.

The AnyonWiki pin also binds the recorded-time official-ref authentication;
the GHY pin proves that the frozen listing query and all configured responses
replay exactly. These are source-local claims. They do not by themselves
prove:

- equality with a mutable online source after the recorded observation;
- resolution of the 22 GHY mapping/adjudication residuals or the complete
  role-aware three-database comparison required for
  `THREE_DATABASE_UNMATCHED`; open literature is proposal and interpretation
  knowledge, not a source-universe or admission-completeness gate;
- source correctness, category validity, or category equivalence;
- that the finite Kac query manifest exhausts Kac's capabilities;
- exact Kac S reconstruction, native-profile reproduction from the blind
  product, the record assembler and five dispositions, or any stronger exact
  category mapping and cross-source join;
- correctness of an external claim; or
- permission to redistribute the source content.

Those are separate I.b obligations in
[the ROADMAP](../docs/ROADMAP.md). Their final semantics are fixed by
[ADR 0031](../docs/decisions/0031-native-profile-external-record-reproduction-and-union-closure.md)
and [ADR 0045](../docs/decisions/0045-source-negative-assertions-and-exact-negative-certificates.md):
source-record reproduction, exact category mapping, compatibility-fiber
coverage, scientific error, and source integrity remain distinct claims, while
the product itself contains each category exactly once under its released
equivalence.
