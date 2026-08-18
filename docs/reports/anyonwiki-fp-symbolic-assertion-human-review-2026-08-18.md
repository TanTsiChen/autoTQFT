# AnyonWiki Frobenius--Perron symbolic-assertion human review — 2026-08-18

**Status:** accepted human-expert scientific review at assertion scope;
candidate machine successor/replay complete; authenticated/released admission,
record disposition, release, and product authority remain open

**Decision:** confirm ten exact symbolic-equality contradictions in four
versioned AnyonWiki based-ring records

**Source version:** AnyonWiki commit
`a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc`

**Claim boundary:** this report judges only the ten symbolic cells named below.
It does not reject an entire source record, make a database-wide claim, decide
that any other field is wrong, or prove a cause such as a typo or generator
defect.

## Purpose and decision procedure

The project requires a separate, explicit human review before a mechanically
replayed source conflict can support an external-error claim. This document is
the standalone scientific record of that review. The project lead accepted the
ten assertion-level conclusions on 2026-08-18 after inspecting the source
scope, theorem applicability, independent calculations, controls, and claim
boundaries described here.

The reviewed proposition for each row is:

> In the specified AnyonWiki source version, record, labelled basis, and
> Frobenius--Perron table field, the displayed symbolic expression is not equal
> to the Frobenius--Perron value uniquely derived from the complete exact
> integer fusion tensor of that same record.

The computation does not use the source FP expressions as solver input. It
first proves the complete page fusion table and `multtab.csv` tensor equal,
checks the based-ring premises, derives every Perron root from the exact fusion
matrices, and only then compares the source symbolic field.

## Source-byte scope

The official remote `main` and `HEAD` were reobserved at the same commit on
2026-08-18. The reviewed files have these SHA-256 identities:

| Record | Detail page | `multtab.csv` | `qdims.csv` |
|---|---|---|---|
| `FR_3_1_0_3` | `9316d034eb35f96e5c04c0a66ee789397ba491a621ac166de81f3ba0e3723806` | `ef298373837494c21e8bd9cd6104ee281689b422d30a42ffaa23f5025da4066f` | `50710eb02815acaafa661f091e353ae5a114b7b55fa434829a99e8ab3c42bc41` |
| `FR_5_1_0_10` | `e9357e31a981d3b8c026de6aa5f004c8f4f6d51add37554f69206b8d46b975ec` | `356e1b079f59427834a2e16f8533b4cd8a604a0020f14d18f8e1f33af5d2afa3` | `94381046adc922b1381838de3530e0c44c05b551b8621d9441d007ab3774638f` |
| `FR_6_1_0_14` | `606ef41059e831099131e63f9e07dd978908c31d4df2d82e3c87aeae7a242ec3` | `da9d6ebe93ec489bfbff8bff084e9b262f2c0f45013905e11fd47f3e1ae40a35` | `2c9bc3908fdcacf083d796f5362003144e9f38b329a7c24488a2784e80166587` |
| `FR_8_1_0_36` | `711d44a025bff0ac8b94adf8ab78fea7715584e2d79f1ab6dab9b1fd8abe6d78` | `ff738279a743ee428559770dab70f95afe4315ae645550b00939b0013c152e33` | `a64831d442202af9babd83a7c66c013a1457ff3cbcd73e4e8b7be79707b5048f` |

The commit-pinned source pages are:

- [`FR_3_1_0_3`](https://raw.githubusercontent.com/AnyonWiki/anyonwiki.github.io/a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc/pages/FRPages/FR_3_1_0_3.md)
- [`FR_5_1_0_10`](https://raw.githubusercontent.com/AnyonWiki/anyonwiki.github.io/a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc/pages/FRPages/FR_5_1_0_10.md)
- [`FR_6_1_0_14`](https://raw.githubusercontent.com/AnyonWiki/anyonwiki.github.io/a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc/pages/FRPages/FR_6_1_0_14.md)
- [`FR_8_1_0_36`](https://raw.githubusercontent.com/AnyonWiki/anyonwiki.github.io/a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc/pages/FRPages/FR_8_1_0_36.md)

The current-page observation is time-local. This report does not claim that a
future AnyonWiki version will retain the same bytes.

## Mathematical basis and independent evidence

The theorem dependency is EGNO, *Tensor Categories*, Section 3.3, especially
Definition 3.3.3, Proposition 3.3.6, and Definition 3.3.12, registered as
`EGNO_frobenius_perron_dimension@tensor_categories_2015_section_3_3`.
<!-- scientific-ref: EGNO_frobenius_perron_dimension@tensor_categories_2015_section_3_3 -->
The exact labelled based-ring hypotheses and complete finite fusion matrices
are mechanically checked for every reviewed record; categorification existence
is not a hypothesis of the FP-dimension calculation.

Two separately written implementations agree:

- Python/SymPy independently parses the source fields, reconstructs exact
  fusion matrices, computes characteristic polynomials, and isolates the
  positive real roots; and
- Julia/Nemo independently parses the source fields, rechecks the based ring,
  and recomputes the exact roots and source expressions in `QQBar`.

The complete frozen comparison retains these controls:

- 353 of 353 page fusion tables equal their exact `multtab.csv` tensors;
- all 353 exact based-ring premises pass;
- 3,061 sibling symbolic equalities pass;
- all 6,142 page and CSV decimal occurrences pass the strict unique-nearest
  comparison at their declared digits;
- exactly the ten symbolic assertions below conflict; and
- no mathematical comparison remains unresolved in this FP profile.

The decimal channels are supporting sibling controls, not a third independent
exact proof.

## Confirmed assertion-level contradictions

### `FR_3_1_0_3` total FP dimension

The source symbolic cell is

\[
\frac{7}{4\sin(\pi/7)}.
\]

The complete exact fusion tensor instead gives

\[
\operatorname{FPdim}(R)
=\frac{7}{4\sin^2(\pi/7)}
=9.295896943239772\ldots .
\]

The page decimal `9.2959` and `qdims.csv` support the exact derived value. The
assertion is **CONFIRMED FALSE**. A missing exponent is a plausible cause
hypothesis only.

### `FR_5_1_0_10` total FP dimension

The source symbolic cell is

\[
\frac{11}{2\sin(\pi/11)}.
\]

The complete exact fusion tensor instead gives

\[
\operatorname{FPdim}(R)
=\frac{11}{4\sin^2(\pi/11)}
=34.64644031511598\ldots .
\]

The page decimal `34.6464` and `qdims.csv` support the exact derived value. The
assertion is **CONFIRMED FALSE**. The denominator replacement is a correction
to the proposition, not proof of how the source defect arose.

### `FR_6_1_0_14` total FP dimension

Writing

\[
A=\frac{7}{4\sin^2(\pi/7)},
\]

the source symbolic cell is \(\phi^2 A\), whereas the complete exact fusion
tensor gives

\[
\operatorname{FPdim}(R)=(1+\phi^2)A
=33.63287109655775\ldots .
\]

All six object-level symbolic values agree with exact \(N\), and the page and
CSV total decimals support the derived total. The total assertion is
**CONFIRMED FALSE**. A missing unit contribution is a cause hypothesis only;
the source construction label is not used as proof.

### `FR_8_1_0_36` object values and total

For the six affected labelled basis elements, the confirmed correction is:

| Label | Source symbolic expression | Exact \(N\)-derived value |
|---:|---|---|
| 2 | \(\sin(3\pi/17)/\sin(\pi/17)\) | \(\sin(2\pi/17)/\sin(\pi/17)\) |
| 3 | \(\sin(5\pi/17)/\sin(\pi/17)\) | \(\sin(3\pi/17)/\sin(\pi/17)\) |
| 4 | \(\sin(7\pi/17)/\sin(\pi/17)\) | \(\sin(4\pi/17)/\sin(\pi/17)\) |
| 5 | \(\sin(9\pi/17)/\sin(\pi/17)\) | \(\sin(5\pi/17)/\sin(\pi/17)\) |
| 7 | \(\sin(13\pi/17)/\sin(\pi/17)\) | \(\sin(7\pi/17)/\sin(\pi/17)\) |
| 8 | \(\sin(15\pi/17)/\sin(\pi/17)\) | \(\sin(8\pi/17)/\sin(\pi/17)\) |

Object 1 is correct. Object 6 is also correct because
\(\sin(11\pi/17)=\sin(6\pi/17)\). Each of the six rows in the table is
**CONFIRMED FALSE** at the source symbolic-expression equality.

The source total is

\[
\frac{\sum_{k=1}^{7}\sin^2((2k-1)\pi/17)}
     {\sin^2(\pi/17)}.
\]

The exact total is equivalently

\[
\frac{\sum_{j=1}^{8}\sin^2(j\pi/17)}{\sin^2(\pi/17)}
=\frac{17}{4\sin^2(\pi/17)}
=125.8741392618740\ldots .
\]

The source total differs from the exact total by precisely the square of the
correct object-2 value. Equivalently, extending the source odd-index sum
through \(k=8\) supplies the missing term. The total assertion is
**CONFIRMED FALSE**.

The six displaced expressions and the missing total term support an indexing
or presentation-defect hypothesis. They do not prove a specific generator,
author action, or software cause.

## Explicit nonclaims and downstream state

This decision confirms ten local source assertions and nothing broader:

- it does not declare the four complete records wrong;
- it does not reject their fusion rules, category data, modular data,
  character data, categorification statements, or construction labels;
- it does not make a database-wide reliability claim;
- it does not identify a source-correction mechanism or rewrite the source;
- it does not establish source correctness for any passing field;
- it does not identify categories, close compatibility fibres, or reproduce a
  source record from the autoTQFT product; and
- it grants no record disposition, admission, release, writer, product,
  novelty, census, genesis, or external-union authority.

The scientific human review is complete at the ten assertion scopes. Existing
candidate dossier bytes remain immutable `PENDING` predecessors. A distinct
machine successor now remints all ten with new identities binding both the
predecessor bytes and this document, builds content-derived review events, and
passes the real 353-record primary/independent evidence through fresh-child
replay into ten `OPEN` candidate receipts. This does not authenticate a human
identity or release an external-error admission. Assertion-level evidence
cannot assign a record disposition; the deterministic five-disposition
assembler must first consume every scientific item and typed absence of each
record.

## Machine follow-up checkpoint

1. **Candidate complete:** bind this document's exact bytes and repository-
   relative path into ten content-derived human-review events.
2. **Candidate complete:** remint ten different-ID human-confirmed successors
   without inheriting authority from the earlier `PENDING` bytes.
3. **Candidate complete:** freshly replay the two exact FP implementations,
   complete source inventory, controls, components, runtime, and review binding
   through ten `OPEN` external-error admission candidates.
4. Keep every admission and release authority false until the separately
   reviewed released admission profile exists.
5. Let only the complete-record assembler choose the final disposition after
   all other record items have terminal evidence or typed absence.

## Machine-readable decision manifest

This manifest is part of the human-reviewed document. It names the complete
assertion scope of this decision, but it is not a record disposition, release
receipt, or source-correction instruction.

<!-- autotqft-machine-review-manifest:begin -->
```json
{"assertion_keys":["anyonwiki:based-ring:FR_3_1_0_3#total","anyonwiki:based-ring:FR_5_1_0_10#total","anyonwiki:based-ring:FR_6_1_0_14#total","anyonwiki:based-ring:FR_8_1_0_36#object:2","anyonwiki:based-ring:FR_8_1_0_36#object:3","anyonwiki:based-ring:FR_8_1_0_36#object:4","anyonwiki:based-ring:FR_8_1_0_36#object:5","anyonwiki:based-ring:FR_8_1_0_36#object:7","anyonwiki:based-ring:FR_8_1_0_36#object:8","anyonwiki:based-ring:FR_8_1_0_36#total"],"database_wide":false,"decision":"CONFIRMED_FALSE_AT_ASSERTION_SCOPE","external_error_admission_authority":false,"record_disposition_granted":false,"schema":"anyonwiki-fp-symbolic-assertion-human-review-manifest@v1","source_database":"anyonwiki","source_version":"a3cdcd41464a8ae08daf8d5e47dd26afa78f0cdc"}
```
<!-- autotqft-machine-review-manifest:end -->
