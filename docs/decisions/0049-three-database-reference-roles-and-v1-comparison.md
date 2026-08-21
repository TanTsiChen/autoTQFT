# 0049 — Three-database reference roles and v1 exact comparison

**Status:** accepted implementation policy 2026-08-20; the complete candidate
policy artifact is committed and independently audited; live source-native
selector derivation, persistent reference-scope construction, pair execution,
and status assembly remain implementation work

**Refines:** ADR 0047 D1 by fixing the first occurrence-preserving role and
comparison-capability partition for the frozen 3,848-record AnyonWiki,
Gannon--Hoehn--Yamauchi, and finite-Kac union

**Does not weaken:** exact category equivalence; complete source-universe and
occurrence accounting; the full external scientific benchmark; or the rule
that an unresolved applicable reference blocks `THREE_DATABASE_UNMATCHED`

## Context

The three external sources do not expose one uniform kind of record. Some
rows name category occurrences, some assert existence of at least one category
over an underdetermined fusion-ring fibre, some contain associated invariants
without identifying a category, and some have a role that the current source
semantics do not yet justify. Independently, the rows expose different exact
comparison data: complete fusion tensors, rank only, or no exact comparison
field.

Conflating those two questions creates opposite scientific errors. Treating
every mathematical row as a category reference invents a novelty denominator;
treating every incomplete row as metadata silently removes a real reference
obligation. Treating exact rank or fusion-ring agreement as category identity
would be still worse. The first production comparison policy therefore keeps
reference role, comparison capability, and novelty applicability orthogonal.

## Decisions

### D1 — The denominator is occurrence preserving

The external union contains exactly 3,848 source-record occurrences and is not
deduplicated before accounting:

- 2,745 AnyonWiki occurrences;
- 677 Gannon--Hoehn--Yamauchi occurrences; and
- 426 finite-Kac occurrences.

Every source record identity appears exactly once in the role policy. The 657
GHY validation-support profiles are a separately typed annex and are not union
members. Own-canon records and open literature are outside this denominator.

### D2 — Role, capability, and applicability are separate axes

Each occurrence receives one reference role:

- `CATEGORY_REFERENCE_OCCURRENCE`;
- `EXISTENTIAL_CATEGORY_REFERENCE_FIBRE`;
- `NONCATEGORY_ASSOCIATED_RECORD`; or
- `UNRESOLVED_REFERENCE_ROLE`.

It independently receives one v1 comparison capability:

- `EXACT_RANK_AND_N_NECESSARY_ONLY`;
- `EXACT_RANK_NECESSARY_ONLY`; or
- `NO_EXACT_COMPARISON`.

The reserved `EXACT_PRESENTATION_IDENTITY` capability has count zero in v1.
Novelty applicability is separately `REQUIRED`, `NOT_APPLICABLE`, or
`UNRESOLVED_BLOCKING`. A capability describes available evidence, never the
scientific role of the source row and never an equivalence verdict.

### D3 — The first role partition is source native

The accepted v1 partition is:

- AnyonWiki listed and aggregate categorifications: all 1,982 occurrences are
  required category references;
- AnyonWiki based rings with source-native `FC=T`: all 110 are required
  existential category-reference fibres;
- the other 243 AnyonWiki based rings and all 410 AnyonWiki modular-data rows:
  653 accounted non-category associated records;
- all 677 GHY listing occurrences: required category references, including 22
  rows whose exact comparison data is absent or unresolved; and
- all 426 finite-Kac query occurrences: unresolved reference role and blocking
  until a reviewed affine-WZW-query-to-category-reference bridge, or an
  item-specific successor decision, establishes their role.

The resulting role totals are 2,659 category-reference occurrences, 110
existential reference fibres, 653 non-category associated records, and 426
unresolved roles. Generic `record_kind` values cannot derive these roles;
source-specific semantics and channel rules are required.

### D4 — V1 enables only theorem-sufficient necessary exclusions

The v1 capability totals are 2,875 exact-rank-plus-complete-`N`, 951 exact-rank
only, and 22 with no exact comparison. Exact twist and central-charge fields
may be retained as available source data, but they are verdict-disabled in
this first comparison route because candidate refinement applicability and
convention joins are not yet closed.

V1 has no exact positive external-category match route. It permits only:

1. exact categorical-rank inequality; and
2. an exhaustive unit-fixing label-bijection search proving that the complete
   source and candidate based rings have an empty isomorphism fibre.

Either result is a terminal necessary-invariant exclusion for that occurrence
when all theorem hypotheses are exact. Equal rank, equal fusion tensors, a
nonempty based-ring fibre, matching twist data, matching central charge, or a
name match is never category equivalence. Those cases remain typed unresolved
until an applicable exact-presentation or theorem bridge is added.

### D5 — Frozen policy is not source authentication

The committed candidate artifact binds all 3,848 identities, source-universe
identities, native-semantics bytes, union-selector bytes, the three source-
specific selector sets, all counts, and the complete assignment digest. That
is sufficient to review and implement the policy, but it is not a production
source replay receipt.

Before a persistent reference scope is written, its builder must:

1. replay the exact three-source union;
2. join every policy identity to that replay without omission, duplication, or
   reorder;
3. rederive AnyonWiki `FC=T`, GHY exact-comparison availability, and finite-Kac
   full-`N` membership from the live authenticated source-native evidence; and
4. require exact equality with the frozen selector sets.

Failure is operational or policy rejection, not a database match or
nonmatch. Only the resulting source-bound scope may feed candidate pair
actions.

### D6 — Comparison work is factorized but results remain per occurrence

The source scope is built once per frozen source snapshot and provides
content-bound rank and `N` routing keys. A routing-key mismatch alone has no
scientific authority. Candidate work may cache exact rank decisions and
complete based-ring fibre computations by exact mathematical input, but every
applicable source occurrence retains its own disposition and source binding.

This makes the finite comparison executable without weakening it: source
parsing is approximately linear in 3,848 occurrences; exact relabelling work
runs only for rank-compatible records with complete `N`; and accounting still
expands back to every required occurrence. There is no timeout, RAM, rank,
pair-count, or first-positive cutoff that can manufacture a terminal
nonmatch.

### D7 — Assembly remains strict

Each database receives `MATCHED`, `UNMATCHED`, or `UNRESOLVED`. Only three
`UNMATCHED` results may assemble `THREE_DATABASE_UNMATCHED`. Any required
compatible fibre, missing exact comparison, unresolved role, source conflict,
or operational stop leaves the relevant database unresolved.

This external status remains separate from local category validity,
own-canon identity, retention, admission, and search scheduling. In
particular, the unresolved finite-Kac role blocks the status but does not block
continued exact search or preservation of valid candidate identities.

## Consequences

- The first real rank-at-most-two comparison can immediately produce many
  exact rank exclusions and honest unresolved close fibres without waiting for
  the complete 3,848-record scientific benchmark.
- Exact external positives require a later exact-presentation or theorem
  bridge; v1 cannot manufacture them from invariants.
- High-rank external replay remains a parallel source of scientific and
  performance improvements, especially for canonicalization and complete
  fibre enumeration.
- Search remains database-answer blind. Source roles and comparison evidence
  are consumed only after candidate identity freezes.

## Nonclaims

This decision and its candidate artifact do not authenticate a source replay,
identify an external category, establish category equivalence, disposition a
candidate, mint `THREE_DATABASE_UNMATCHED`, reproduce any database, or grant
admission, release, writer, product, census, or genesis authority.
