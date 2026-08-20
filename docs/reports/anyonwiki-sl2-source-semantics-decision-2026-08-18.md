# AnyonWiki normalized `S` and twist-exponent semantics decision — 2026-08-18

**Audience:** scientific reviewers and external-validation implementers

**Status:** accepted rule-evolution decision after scientific audit and project-
lead authorization on 2026-08-18; implementation is authorized, but no source-
datum result, product-comparison result, release, or record authority exists
until its separately named mechanical gates pass

**Implementation successor (2026-08-18):** authorized step 2 and the streamed
source-side part of step 6 now pass for the complete current 46-record domain
through distinct Python/SymPy and Julia/Nemo implementations. The replay also
found and corrected a primary canonical-root-order defect; see the
[separate correction report](anyonwiki-sl2-canonical-root-order-correction-and-independent-replay-2026-08-18.md).
The pre-implementation scientific audit of the source-datum equations also
found an ambiguous shape token and one omitted source-stated condition. The
[separate equation audit](anyonwiki-sl2-source-datum-validity-equation-audit-2026-08-18.md)
supersedes the provisional equation names below with a fourteen-condition
profile, including an explicit all-fusion-matrix simultaneous-diagonalization
check and an explicitly positive Gauss anomaly.
Steps 3--5, the product-side part of step 6, and step 7 remain open, so no
source-datum-validity, reproduction, mapping, disposition, or release authority
follows.

**Purpose:** define the exact proposition exposed by the 46 AnyonWiki
data-present `S`/twist occurrences, without treating source data as truth or
modular data as category identity

## Outcome of the pre-implementation audit

The existing 46-record lane is scientifically correct at its stated boundary.
It losslessly binds 97 physical page `S` blocks, 410 physically associated
`S+h` rows, and their linked finite-decimal CSV occurrences, then replays that
inventory independently. It intentionally does not interpret `S`, identify
`h` with a twist, compare a product category, or grant source-correctness,
reproduction, mapping, error, disposition, admission, writer, or product
authority.

The next implementation cannot be scientifically meaningful until one source-
semantic rule is frozen. AnyonWiki defines its fusion-ring `S` convention, but
its global `TwistFactors` concept page contains only a heading. Some family
pages explicitly use

\[
  \theta_X = \exp(2\pi i h_X),
\]

while the 46 detail pages display rational `h`-like rows under the heading
"Twist factors". Treating that interpretation as already source-defined would
therefore overstate the pinned source. Conversely, comparing the tokens
without fixing their mathematical meaning would be exact byte processing, not
scientific validation.

This document records the complete evidence, accepted rule, rejected shortcuts,
implementation boundary, and one-fault tests. Acceptance fixes the comparison
language; it does not accept an AnyonWiki value, prove a category exists, close
an external record, or authorize a writer.

## Pinned source evidence

The evidence is the public AnyonWiki snapshot at commit
`a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc`:

- the [fusion-ring `S` concept](https://github.com/anyonwiki/anyonwiki.github.io/blob/a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc/pages/Concepts/S-Matrix.md)
  defines a square symmetric unitary simultaneous diagonalizer of the fusion
  matrices, requires `S^2` to equal charge conjugation, and fixes the positive
  first row to `FPdim(X)/sqrt(FPdim(R))`;
- the [`TwistFactors` concept page](https://github.com/anyonwiki/anyonwiki.github.io/blob/a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc/pages/Concepts/TwistFactors.md)
  contains no definition;
- the [`SO(2r)_2` family page](https://github.com/anyonwiki/anyonwiki.github.io/blob/a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc/pages/FRPagesLists/FR_series_so_even_2.md)
  explicitly calls the displayed values scaling dimensions and states
  `theta_X = exp(2*pi*i*h_X)`;
- the [`Root[p,i]` concept](https://github.com/anyonwiki/anyonwiki.github.io/blob/a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc/pages/Concepts/RootObjects.md)
  defines the exact root ordering used by many displayed `S` entries;
- the [page generator](https://github.com/anyonwiki/anyonwiki.github.io/blob/a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc/code/Mathematica/GenerateRingPage.wl)
  renders the stored `SMatrix` and twist rows and factors the page matrix with
  `qdim = sqrt(FPDim[ring])`; and
- the [CSV generator](https://github.com/anyonwiki/anyonwiki.github.io/blob/a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc/code/Mathematica/GenerateFusionRingList.wl)
  exports `N[...,16]` for both fields but does not specify a comparison interval
  or certify an exact decimal-rounding contract.

The `S` concept's later prose sentence about scaling the categorical trace
matrix uses a factor inconsistent with both its own positive-first-row
definition and the page generator's square-root normalization. The
implementation must not silently repair that sentence. Under the accepted
rule, the explicit fusion-ring definition and generator normalization determine
the compared page matrix, while the conflicting prose is retained as a
source-semantic integrity residual with no external-error verdict.

The source inventory also contains three known syntax residuals that must not be
guessed away: `FR_5_1_0_10` uses an undefined `d2` token where nearby prose
defines `D_i`, and `FR_6_1_0_6` declares five LaTeX columns while presenting
six coordinates per matrix row. In addition, the first `FR_6_1_4_5` row has an
extra Markdown `$$` token after the closing matrix wrapper. Its prefactor,
cells, and associated `h` coordinates remain separately recoverable, but the
complete block layout is unresolved; the implementation must preserve rather
than silently remove that delimiter. Other source tokens remain source values
even when they look suspicious. A parser may resolve them only through a
separately reviewed exact rule or source correction.

## Convention differential that forced the decision

A complete diagnostic over the current 46 data-present records, 97 physical
`S` blocks, and 410 associated `h` rows compared four convention translations.
The diagnostic used the source's finite-precision displays only to distinguish
the conventions; it is not an exact-value certificate and grants no source-
correctness or comparison authority.

| Phase and balancing convention | Matching current rows |
|---|---:|
| `theta=exp(+2*pi*i*h)` with `N[a,b,c]` | 359/410 |
| `theta=exp(+2*pi*i*h)` with `N[dual(a),b,c]` | **410/410** |
| `theta=exp(-2*pi*i*h)` with `N[a,b,c]` | **410/410** |
| `theta=exp(-2*pi*i*h)` with `N[dual(a),b,c]` | 359/410 |

Exactly 51 rows in 11 records distinguish the two convention pairs:
`FR_3_1_2_1`, `FR_4_1_2_1`, `FR_5_1_4_1`, `FR_6_1_4_5`, `FR_7_1_2_11`,
`FR_7_1_6_1`, `FR_8_1_4_1`, `FR_8_1_6_2`, `FR_9_1_6_10`, `FR_9_1_8_1`, and
`FR_9_1_8_2`. Because the pinned family-page evidence explicitly states
`theta=exp(+2*pi*i*h)`, the accepted translation keeps that positive phase and
interprets the displayed
matrix with a dual on its first categorical index. Directly comparing the page
matrix to `s_EGNO(a,b)/D` would therefore create systematic false mismatches.
The 11 distinguishing records form mandatory regression/adversarial evidence;
they are not a whitelist or a capability boundary.

## Mathematical convention supplied by the verifier

For a verified premodular category, EGNO defines the unnormalized categorical
matrix

\[
  s_{X,Y}=\operatorname{Tr}(c_{Y,X}c_{X,Y})
\]

and the twist scalar `theta_X`. Its balancing formula derives `s` from exact
fusion coefficients, dimensions, and twists. For a modular category, the
normalized `s/sqrt(dim(C))` and the diagonal matrix with entries
`theta_X^{-1}` give a projective, not canonically linear, representation of
`SL_2(Z)`. EGNO's modular-datum convention likewise uses `T=theta^{-1}`.

<!-- scientific-ref: EGNO_modular_S_twist_projective_data@tensor_categories_2015_sections_8_13_8_17 -->

The current exact Julia verifier already derives `theta`, exact rational phase
classes `h mod 1`, the Mueger centre, and the modular classification on its
pseudo-unitary canonical spherical branch. Its internal matrix is

\[
  S_{\mathrm{AW}}(a,b)
  =\frac{s_{\mathrm{EGNO}}(a^*,b)}{\mathcal D}
  =\frac{1}{\mathcal D\,\theta_a\theta_b}
    \sum_c N_{a^*,b}^{c}\,\theta_c d_c,
\]

using \(\theta_{a^*}=\theta_a\). This is the source-facing convention selected by
the complete differential above, not the unmodified standard EGNO index
convention. The verifier serializes exact label-indexed `h`, but it does not yet
serialize a complete exact label-indexed `S_AW` artifact. A source comparison
therefore needs a new content-bound exact projection that either serializes
both `s_EGNO` and `S_AW`, or binds their exact translation, plus a distinct
replayer. Scraping a log or using the existing floating display field is
inadmissible.

Exact modular-data agreement is not category identity. Inequivalent modular
categories can have identical modular data, so no result below may merge
categories, select a unique external category mapping, or establish braided
equivalence.

<!-- scientific-ref: Mignard_Schauenburg_modular_data_incomplete@arxiv_1708_02796v2 -->

## Accepted rule

### R1 — Name the source proposition narrowly

Each physical page row is a source assertion of a **fusion-ring-associated
normalized `S` matrix and twist-exponent vector**, not an assertion of a
literal anomaly-normalized linear `SL_2(Z)` representation and not a category
identity assertion.

For this pinned source profile, the source-level mathematical object is the
pair

\[
  (S_{\mathrm{src}},[h_{\mathrm{src}}])
\]

where each `h` coordinate is an element of `Q/Z`,

\[
  \theta_{\mathrm{src},i}=\exp(2\pi i h_{\mathrm{src},i}).
\]

The accepted translation to the EGNO/category convention is

\[
  S_{\mathrm{src}}(i,j)
  =S_{\mathrm{AW}}(i,j)
  =\frac{s_{\mathrm{EGNO}}(i^*,j)}{\mathcal D}.
\]

It has the source's positive Frobenius--Perron first row. This is a snapshot-
scoped repository interpretation supported jointly by the family-page formula,
the page-generator provenance, and the complete 410-row convention
differential. It is not falsely attributed to the blank global
`TwistFactors` page and is not an assertion that the source value is true.

The source-facing projective pair uses
`T_AW=diag(theta_src)`. A consumer using EGNO's generator instead constructs
`T_EGNO=diag(theta_src^(-1))` and translates the `S` convention explicitly. It
must not rename the displayed `h` row itself as `T`, identify the projective
pair with an anomaly-normalized linear representation, or mix the two
conventions in one equation.

### R2 — Separate ring-level validity from blind-product reproduction

Two exact propositions are distinct, and **each** requires a primary derivation
plus a genuinely distinct independent replay:

1. **Source-datum validity:** starting from the authenticated exact source
   fusion tensor and parsed page tokens, verify every source block/row against
   one fixed complete equation profile. The profile requires: a complete exact
   based ring; complete rank-by-rank, symmetric, unitary `S_AW`; positive
   `S_AW[0,a]=FPdim(a)/D`; `S_AW^2=C`; exact Verlinde reconstruction of the
   labelled fusion tensor; direct exact simultaneous diagonalization of every
   labelled fusion matrix; rational `h mod 1` with unit phase zero; dual-twist
   consistency; finite-order `theta`; the source-convention balancing equation
   with `N[dual(a),b,c]`; and the exact projective `S_AW,T_AW` relation with the
   positive Gauss anomaly plus its exact unit-modulus identity. The versioned
   profile may strengthen this list but may not silently omit an accepted
   equation. Passing it does not prove categorifiability.
2. **ADR-0031 reproduction:** starting only from a complete verified subject in
   the already frozen source-blind product, independently rederive exact
   `s_EGNO`, `theta`, the translated `S_AW`, and `[h]`, then compare them with
   the source occurrence. The witness must be the same complete verified
   pseudo-unitary ribbon/modular child with its canonical positive spherical
   dimensions, complete exact `N/F/R`, and the hypotheses required by the
   projection. A based ring, a self-consistent `(S,h)` pair, or an arbitrary
   unjoined refinement is insufficient. In accordance with ADR 0031, a
   modular-data record is not reproduced merely because its ring-level
   equations pass.

A valid ring-level datum with no complete product category witness is neither
false nor an external error. It remains unresolved for native-profile
reproduction unless a later accepted rule changes the product-witness
obligation.

### R3 — Quantify over the complete exact relabelling fibre

For a source based ring `R`, source row `(S_src,h_src)`, and product category
`C`, compare only after enumerating every unit-preserving exact based-ring
isomorphism `sigma:R -> K_0(C)`. The comparison also verifies
`sigma(dual(i))=dual(sigma(i))`. A compatible map satisfies, for all source
labels `i,j`,

\[
  S_{\mathrm{src}}(i,j)
  =S_{\mathrm{AW},C}(\sigma(i),\sigma(j)),\qquad
  h_{\mathrm{src}}(i)-h_C(\sigma(i))\in\mathbb Z.
\]

Here the product projection is explicitly

\[
  S_{\mathrm{AW},C}(a,b)
  =s_{\mathrm{EGNO},C}(a^*,b)/\mathcal D_C,
\]

not an implementation-dependent object named merely `normalized_S`.

Retain the complete compatible map fibre. Do not choose the first map, sort by
a learned score, or collapse distinct source rows. Equality of content hashes
or modular data is not occurrence identity.

The comparison applies no implicit quotient by complex conjugation, Galois
action, mirror reversal, global sign, or an arbitrary object permutation.
Those transformations are allowed only when represented by an exact based-
ring isomorphism and the same source row remains exactly equal. Mirror or
Galois-related rows supplied separately by the source remain separate
occurrences.

### R4 — Exact pages lead; decimal CSVs remain secondary

The exact page expression is the primary comparison source when its complete
grammar parses without ambiguity. The grammar may include rational numbers,
square roots, the golden ratio, rational-angle trigonometric values,
exponentials, explicit `i`, the pinned `Root[p,i]` order, and explicitly bound
Frobenius--Perron-dimension aliases.

An undefined identifier, ambiguous tokenization, unresolved alias, malformed
matrix shape, missing definition, or unsupported algebraic expression yields a
typed unresolved item. It never triggers an autocorrection, numeric fallback,
source-error verdict, or smaller denominator.

The linked CSV lexemes remain secondary finite-precision occurrences. They may
receive a terminal precision-certified comparison only after the exact
Mathematica `N[...,16]` formatting and rounding/interval policy is bound and
independently replayed. Until then, CSV agreement is diagnostic and CSV
disagreement is not a mathematical contradiction.

### R5 — Authority remains assertion-scoped

Passing the accepted comparison establishes only that one exact frozen-product
subject rederived one source modular-data assertion under the accepted
convention. It grants no source correctness, unique source-category mapping,
category equivalence, compatibility-fibre completeness beyond the stated
enumeration, external-error, record disposition, release, writer, product,
novelty, census, or union authority.

Only the complete-record assembler may consume an admitted assertion result
and assign one ADR-0031 disposition after every other item and typed absence in
that record is closed.

## Alternatives considered

1. **Keep every `h` row semantically unresolved indefinitely.** This is sound
   but leaves a finite, central external-benchmark field permanently open even
   though the source corpus supplies strong local convention evidence and the
   verifier already produces exact phase classes.
2. **Treat the page heading as a literal linear `SL_2(Z)` representation.**
   Rejected: the page supplies `h`, not a normalized linear `T`; EGNO uses
   `T=theta^{-1}` and obtains a projective representation before an additional
   anomaly normalization.
3. **Use only the decimal CSVs.** Rejected: no certified source rounding
   interval is currently bound, and a decimal match cannot replace the exact
   page expression.
4. **Permit conjugation, Galois action, sign, or mirror as automatic
   equivalences.** Rejected: that would erase distinct source occurrences and
   can turn a real mismatch into a match.
5. **Use `S+h` equality as category identity.** Rejected by exact
   counterexamples and by the existing identity policy.

## Implementation order authorized by this decision

1. Freeze a versioned source-semantic profile containing R1--R5, the corrected
   fourteen-condition equation list from the separate scientific audit, and the
   exact `S_AW <-> s_EGNO` translation; bind the exact source pages, generator
   evidence, reference entry, convention-differential evidence, and known
   residuals.
2. Add separate primary and independent exact parsers for page `S` and rational
   `h`; emit typed unresolved items for every unsupported or ambiguous token.
3. Add a product-side exact modular-data projection over the complete verified
   pseudo-unitary ribbon/modular child. Serialize every label-indexed standard
   `s_EGNO`, translated `S_AW`, and `theta`/`h` class exactly, bind the complete
   subject plus component/runtime closure, and replay it in a fresh distinct
   implementation.
4. Implement the comparator over the complete unit-preserving based-ring
   isomorphism fibre and retain every compatible map. Keep source-datum validity
   and ADR-0031 product reproduction as separate receipts.
5. Add the assertion-level admission interface; do not add a record disposition
   field or connect it to the writer.
6. Run focused one-fault tests, real source sentinels, and finally one streamed
   46-record primary/independent comparison. Counts and observed resources are
   snapshot evidence, not rank, time, memory, or capability limits.
7. Only after this assertion route and every other record item are released may
   the five-disposition assembler and complete three-source benchmark consume
   the evidence.

## Required adversarial controls

At minimum, the implementation must reject or preserve the following cases
with the stated semantics:

- one exact `S` coordinate, one `h` coordinate, the unit label, or one fusion
  coefficient changes;
- a nonintegral change in `h` fails while adding an integer preserves the same
  phase class;
- a global `S` sign, complex conjugation, Galois transform, or mirror is not
  accepted unless an exact allowed relabelling makes the same row equal;
- at least one non-self-dual, genuinely complex source record from the
  convention-distinguishing set must reject direct `s_EGNO/D` comparison while
  accepting the exact dual-first-index `S_AW` translation; changing or omitting
  the dual map must fail;
- multiple compatible based-ring maps are all retained, and permuting their
  enumeration order does not change the normalized fibre;
- equal modular data for two exact inequivalent categories never merge their
  category identities;
- undefined `d2`, malformed matrix shape, unbound dimension alias, unsupported
  `Root` form, and missing source bytes remain typed unresolved or operationally
  unavailable, never false or accepted;
- a CSV mutation cannot override an exact page comparison, and an uncertified
  decimal tolerance cannot create agreement or disagreement;
- source data cannot reach the product projection, solver, proposer, or writer;
  and
- every result keeps all authority ceilings false until its separately named
  release and assembler gates close.

## Human decision record

The project lead accepted amended R1--R5 after the scientific audit identified
and corrected the dual-first-index convention. Acceptance authorizes the
ordered candidate implementation above. It does not accept any AnyonWiki value
as correct, close any record, activate the comparator before its tests pass, or
waive any independent replay, source-blindness, complete-fibre, release, or
assembler obligation.
