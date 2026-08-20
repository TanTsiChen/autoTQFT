# AnyonWiki exact `S+h` source parser and independent replay design

**Audience:** external-validation implementers and scientific reviewers

**Status:** accepted implementation design after source-grammar and science-
boundary audit on 2026-08-18; the closed Python primary and separately written
Julia/Nemo independent paths now reconstruct complete candidate receipts and
pass an exact streamed join over all 46 currently supported records. The
[canonical-root correction report](../reports/anyonwiki-sl2-canonical-root-order-correction-and-independent-replay-2026-08-18.md)
supersedes the earlier primary-only algebraic-value evidence. Source-datum
validity now passes for the frozen current domain. The first exact source-blind
product comparison and its live causal product/source execution join also
pass; complete product coverage, durable comparison closure, released
transitive closure, record disposition, and every product authority remain open

**Purpose:** specify how the 46 inventoried AnyonWiki `S+h` records may acquire
exact mathematical source values without guessing syntax, using a numeric
fallback, or confusing source self-consistency with blind-product reproduction

## 1. Scientific objective and non-objectives

The [accepted source-semantics decision](../reports/anyonwiki-sl2-source-semantics-decision-2026-08-18.md)
fixes the comparison convention

\[
  \theta_a=\exp(2\pi i h_a),\qquad
  S_{\mathrm{AW}}(a,b)=s_{\mathrm{EGNO}}(a^*,b)/\mathcal D.
\]

The versioned
[`anyonwiki-sl2-source-semantics@v1-candidate`](../../sources/anyonwiki_sl2_source_semantics_v1_candidate.json)
profile binds that decision, the exact source evidence, the separately audited
fourteen-condition source-datum profile, two separate scientific propositions, the complete comparison
quantifier, and an all-false authority ceiling. The existing primary and
independent
[`S+h` source-occurrence inventory](../../prototype/anyonwiki_sl2_source_occurrence_inventory.py)
already proves lossless physical accounting for the current 46 records, 97
physical `S` blocks, and 410 associated `h` rows. It deliberately leaves every
mathematical value unresolved.

This design closes only the interface needed to turn supported page expressions
into exact mathematical values with a distinct replay. It does not itself:

- prove that a parsed source datum satisfies the required equations;
- prove that the source is correct or that any source record is wrong;
- reconstruct a category from source data;
- reproduce a source occurrence from the frozen source-blind product;
- establish a category mapping, equivalence, or unique compatible map;
- assign an external-record disposition; or
- grant admission, release, writer, product, census, novelty, or union authority.

The parser therefore precedes two different consumers. The source-datum
validity consumer checks the complete exact source pair against the corrected
fourteen conditions in the separate
[source-datum validity equation audit](../reports/anyonwiki-sl2-source-datum-validity-equation-audit-2026-08-18.md).

**Successor implementation checkpoint (2026-08-20):** both exact parser paths
and the complete current parser join pass. The following validity interface is
also implemented at candidate scope: a complete exact primary
PARI/GP-or-SymPy route and a separate Julia/Nemo replay. Their targeted
`FR_6_1_0_14` and `FR_6_1_0_18` runs agree on the full fourteen-equation
results and give assertion-level refutation candidates. The latter also
proves that source `S` roots may need the exact positive-total-dimension field
rather than the base twist field. A later successor also evaluates the exact
positive-Gauss condition directly from complete FP dimensions and rational
`h` data when the source `S` layout is typed-unresolved; the proposition stays
in scope even though the unrelated `S` syntax does not. The frozen full
410-pair campaign now passes exact primary/independent replay over all 46
records and 97 physical `S` blocks, with 382 proved self-consistency
candidates, eight exact refutation candidates, and 20 typed-unresolved data.
The source-blind projection, complete relabelling-fibre enumeration, exact
comparator, and first real `FR_2_1_0_1` sentinel now pass at a process-local
candidate boundary. The same comparator now also passes over the actual live
causal product projection and primary/independent source parses after the
source-blind freeze. Durable comparison closure and the complete 46-record
product comparison remain open. The design
requirements below remain normative; no
database-error, disposition, release, writer, product, or union authority
follows from this successor status.

The ADR-0031 reproduction consumer separately derives the same pair
from one complete verified pseudo-unitary ribbon/modular product child and
compares over the complete exact dual-preserving based-ring-isomorphism fibre.
Neither consumer may substitute for the other.

## 2. Audited source-language surface

The census below is a current-snapshot integration sentinel, not a parser cap,
rank bound, whitelist, or claim of future source stability. The parser grammar
is defined by token classes and exact semantics, never by these counts or by a
list of record IDs.

The 46 data-present records contain 97 physical `S` blocks and 410 rational
`h` rows. Their page matrices contain 5,298 scalar occurrences and 233 distinct
source tokens. The `h` rows contain 3,048 scalar occurrences and 204 distinct
tokens. Every current `h` token is an integer or a signed rational written with
an integer numerator and positive integer denominator.

The current `S` tokens use only the following audited semantic constructs:

- integers, rational arithmetic, parentheses, signs, and implicit products;
- integer powers and 324 occurrences of the rational exponent `2/3`;
- `sqrt`, rational-angle trigonometric values, `exp(i*pi*q)`, and explicit `i`;
- the golden-ratio token `phi`;
- Frobenius--Perron dimension aliases explicitly defined on the same page; and
- 4,824 `Root[p,k]` occurrences drawn from 62 distinct primitive, irreducible,
  square-free integer polynomials.

Every inventoried page `S` expression has two mathematical layers: a
block-global prefactor and a displayed array of cells. Across the current 97
blocks there are 38 distinct prefix spellings: 96 blocks contain an explicit
prefactor and one begins directly with the matrix-opening `\left(` wrapper,
which means the implicit multiplicative identity. The mathematical coordinate
is therefore

\[
  S_{ab}=P_{\mathrm{block}}\,C_{ab},
\]

not the bare cell `C_ab`. A parser receipt that records only cell tokens, or
silently distributes an explicit prefactor without preserving its own physical
span, is incomplete even when all cell expressions are exact. Conversely, the
bare-wrapper case must not invent a zero-length or synthetic source token for
the number one.

Fifty-nine of those polynomials have only real roots. Three have only complex
roots and more than one conjugate pair; they occur in `FR_7_1_6_1`,
`FR_9_1_6_10`, and `FR_9_1_8_1`. The pinned `RootObjects` page says that real
roots come first in increasing order and that complex conjugates are
consecutive with the negative-imaginary member first. It does **not** specify
the relative order of multiple complex-conjugate pairs. Distinct approximate
real parts do not supply that missing rule. Those three source-root families
therefore remain typed unresolved unless a later accepted decision binds an
additional source-supported ordering rule.

More generally, a generic computer-algebra-system root index is not the source
index. A primary and an independent implementation that both call the same
library root sorter would not constitute independent replay of this semantic
step.

Three known source residuals remain outside the exact matrix proposition:

- `FR_5_1_0_10` contains `d2`, although the page defines only `D_i`; and
- `FR_6_1_0_6` declares five LaTeX columns while its physical rows contain six
  coordinates; and
- the first `FR_6_1_4_5` `S` table row contains an additional Markdown `$$`
  token after the closing matrix wrapper. The prefactor, physical cell tokens,
  and associated `h` coordinates remain losslessly separable, but the complete
  block layout is typed unresolved rather than silently deleting the extra
  delimiter.

Neither residual may be autocorrected. Lossless source-token inventory remains
valid, but the affected whole mathematical block is typed unresolved until a
separate accepted source rule or correction binds an unambiguous meaning.

## 3. Closed exact expression language

The parser accepts a versioned closed language. Unknown commands, identifiers,
operators, delimiters, or layout productions are not delegated to a general
LaTeX interpreter. They produce `TYPED_UNRESOLVED` for the containing
mathematical proposition while preserving the exact token and physical span.

### 3.1 Lexical and syntactic contract

The grammar admits only:

1. signed base-10 integers and exact rational literals;
2. `+`, `-`, explicit or admitted implicit multiplication, exact division,
   parentheses, and braces in the audited source forms;
3. integer powers;
4. the rational power `2/3` under the branch rule below;
5. `sqrt(x)`, `sin(pi*q)`, `cos(pi*q)`, and `exp(i*pi*q)` with exact rational
   `q`;
6. the constants `i`, `pi`, and `phi=(1+sqrt(5))/2` in their audited roles;
7. `Root[p,k]`, where `p` is a primitive square-free integer polynomial,
   `k` is in range, and the accepted source rule uniquely determines that
   index; and
8. an explicitly page-bound FP-dimension alias with a mechanically established
   object ordinal.

Whitespace and LaTeX layout tokens are accepted only through enumerated
productions that preserve the original byte span. Normalization creates an
exact abstract syntax tree but never discards the source-token occurrence or
reconstructs a different source spelling.

### 3.2 Branch and alias proof obligations

`sqrt(x)` denotes the unique nonnegative real square root only after exact
proof that `x` is real and nonnegative. Likewise, `x^(2/3)` is admitted only
after exact proof that the source branch is unambiguous and `x` is a
nonnegative real algebraic number; it then denotes the unique nonnegative real
solution of `y^3=x^2`. Otherwise the expression is typed unresolved. A
floating approximation, a principal-complex-power library default, or a match
to the CSV decimal is not a proof of the branch.

An FP-dimension alias is resolved only from the authenticated same-record page
definition, exact label ordinal, and the separately content-bound
`anyonwiki-exact-based-ring-fp-derivation@v1-candidate` artifact. The page span
binds the source spelling and object designation; the exact value is derived
mechanically from the complete exact source `multtab` tensor and does not come
from a validation-derived source-universe comparison mapping. The parser must
distinguish the source's explicit lowercase aliases from uppercase indexed
aliases. Similar spelling, nearby prose, and a numerically compatible value do
not authorize a repair.

### 3.3 Global-prefactor, cell, and complete-coordinate contract

Each block records the global prefactor in one of two disjoint ways. An explicit
factor has its own source-expression token and byte span. An implicit identity
is fixed exactly to one and anchored to the physical matrix-opening `\left(`
span; the wrapper is evidence that no explicit factor precedes the array, not
a numeric source token. Each matrix coordinate separately records its physical
cell expression. The complete `S_ab` value is a third, mathematical layer
rather than a third physical occurrence.

An exact complete coordinate must bind the canonical postfix composition

```
prefactor_instructions || cell_instructions || MULTIPLY(arity=2)
```

and its evaluated exact value. It is `PARSED_EXACT` if and only if both source
factors are exact. If either factor is unresolved, the cell evidence remains
available but the complete coordinate and whole block are typed unresolved.
The contract separately counts prefactor states, cell-expression states, and
complete-coordinate states so that a whole-block verdict cannot hide a
partially parsed layer.

Explicit-prefactor or implicit-wrapper evidence and cell spans must be disjoint
physical occurrences. Repeating a prefactor in every cell would double-count
source evidence; omitting an explicit factor would change the mathematical
matrix; inventing an explicit `1` for the bare-wrapper case would fabricate
source bytes. The current candidate contract mechanically checks the schema,
exact postfix composition, disjoint source spans, count accounting, primary/
independent projection equality, and authority ceiling.
The parser implementations remain responsible for independently evaluating
the postfix programs and proving that their serialized exact values are the
values of those programs.

### 3.4 Source `Root[p,k]` ordering

The source root-order contract is part of the input semantics. Each
implementation must independently:

- parse and normalize the integer polynomial;
- prove primitivity, square-freeness, and the root count;
- isolate all roots exactly;
- place real roots in the source-defined increasing order;
- form every complex conjugate pair and put its negative-imaginary member
  first, as the source requires;
- refuse to invent an order among multiple complex-conjugate pairs when no
  accepted source rule supplies one; and
- reject an index whose order is not uniquely proved by that contract.

If more than one conjugate pair remains after the real roots and no accepted
source rule orders those pairs, every affected `Root[p,k]` token is unresolved,
even if numerical approximations sort the pairs cleanly. Numerical sorting is
permitted as diagnostic telemetry only and never supplies missing source
semantics or selects a root.

The evaluated value may later be serialized using the repository's exact
algebraic-number representation, such as a minimal polynomial plus a separately
defined canonical root order. That serialization order is not the AnyonWiki
source order. The source-index-to-canonical-value translation remains explicit
evidence in the parser receipt.

## 4. Primary and independent interfaces

The two implementations consume the same authenticated predecessor occurrence
and semantic-profile bytes but interpret every mathematical token separately.
They may share generic content-addressing, canonical JSON, snapshot validation,
and raw-byte transport primitives. They must not share a scanner, grammar
table, abstract syntax tree, alias resolver, root-order implementation,
algebraic evaluator, or result constructed by the other path.

Authentication and the exclusion of validation-derived mappings from source
identity follow the separate
[external-source snapshot authentication and provenance firewall](external-source-snapshot-authentication-and-provenance-firewall.md).
In particular, a self-consistently resealed generated universe is not a source
pin, and changing a validation-derived invariant must not change this parser's
source-only profile or closure.

### 4.1 Primary path

The primary path is a Python implementation with a closed recursive-descent
scanner/parser and exact algebraic evaluation. SymPy may supply exact
polynomial factorization, root isolation, and algebraic-number primitives only
behind repository checks that establish every branch and source-order
obligation. No `sympify`, unrestricted LaTeX conversion, `eval`, floating
fallback, or tolerance-selected algebraic value is allowed.

For each physical `S+h` occurrence, it emits a content-bound candidate receipt
containing:

- the exact predecessor inventory profile and closure references;
- the exact semantic/equation-profile reference;
- every source token, byte span, physical row/column ordinal, and normalized
  AST node;
- the separately parsed global prefactor, physical cell value, and composed
  complete `S_ab=P_block C_ab` value without duplicating the prefactor span;
- every alias definition and resolved object ordinal;
- every root polynomial, source index, exact isolating evidence, and translated
  canonical algebraic value;
- the complete exact `S` matrix and `[h] in (Q/Z)^r` only when every required
  coordinate and structural check is exact;
- typed per-coordinate and whole-block residuals; and
- exact implementation, dependency, and runtime references with every
  scientific/release authority false.

The corrected current-snapshot primary/independent integration streamed all 46
inventory-selected records and reconstructed 97 blocks, 5,298 physical `S`
coordinates, 410
`h` vectors, and 3,048 `h` coordinates. It produced 4,937 exact `S`
coordinates, 360 typed-unresolved coordinates from the three underdetermined
multi-conjugate-pair root families, and one typed-unresolved `d2` coordinate.
All `h` coordinates and all 97 global prefactors parsed exactly. The independent
block-level shape and layout checks left 84 blocks exact and 13 unresolved:
the coordinate residuals above, the six-versus-five column declaration, and
the extra Markdown delimiter all remain visible rather than being repaired.
These counts are current pinned-snapshot evidence only; they do not define the
parser's domain or grant any source-datum, reproduction, or downstream
authority. The earlier primary-only run used an incorrect assumption about
SymPy's nonreal-root iteration order for some canonical algebraic values. Its
affected identities are superseded; the corrected primary uses exact
resultant projection of complex-root real parts and agrees with the independent
Julia/Nemo global `(Re, Im)` ordering.

### 4.2 Independent path

The independent path is a separately written Julia/Nemo implementation. It
restarts from raw predecessor bytes and the accepted semantic profile; it does
not import, deserialize, or trust the primary AST or exact values. It uses an
independent scanner, parser control flow, alias reconstruction, polynomial/root
ordering procedure, and exact evaluator, then reconstructs the complete
candidate receipt and compares canonical mathematical outputs and residual
states.

The independent route is a closed Julia/Nemo expression kernel plus a Python
transport and complete-receipt builder that does not import the primary parser
or receipt builder. Focused evidence establishes exact byte-for-byte agreement
with the primary projection for representative integer, rational, nested-
radical, rational-angle trigonometric, exact phase, golden-ratio, page-bound
FP-alias, source-`Root`, `2/3` branch, rational-`h`, and nontrivially reordered
complex-root cases, together with the known typed residual classes. Branch-
proof artifacts are independently reminted and agree by content identity.
Missing Julia/runtime inputs remain operational, not scientific rejections.

The independent alias predecessor is also implemented at focused scope. It
reparses the page fusion table and `multtab.csv`, requires their complete exact
tensors to agree, proves the based-ring axioms, and derives the Perron roots in
Julia/Nemo. Rank-one and nontrivial rank-two controls remint the primary
`anyonwiki-exact-based-ring-fp-derivation@v1-candidate` bytes exactly. The
adapter does not import the Python derivation implementation. This proves an
independent candidate derivation route, not source truth or category
existence.

The complete route now independently reconstructs the physical block/span
inventory, page-bound alias-definition spans, complete `N`/FP predecessor,
whole candidate receipt, selected direct component/runtime closure, and exact
mathematical projection. Six-record focused evidence and the complete
46-record streamed current-snapshot integration pass the primary/independent
join. This is still a process-local candidate replay: it persists no join
artifact and explicitly does not claim a complete transitive release closure.

A single long-lived Julia process may serve one ordered, process-local source
lane so that startup is amortized. This changes no proof obligation: every
record still sends one complete exact request through the independent kernel
and receives a separately validated result. The worker and its process state
are never serialized, stored replay still launches a fresh process, nested
streams are rejected, and any mid-stream exception aborts the worker without
an aggregate completion claim. An `A/B/A` control requires the two `A`
receipts and closures to be byte-identical to each other and to the ordinary
fresh-process result. A process cache is keyed by the complete exact
polynomial or page-definition identity and may reuse only already independently
proved exact results. Cache eviction, retry, or resource exhaustion is
operational and cannot change a verdict.

### 4.3 Exact join and disagreement

The join requires equality of the selected source occurrence, token/span
partition, exact resolved values, aliases, root translations, block shape,
residual classification, and complete item accounting. Primary and independent
agreement is necessary but not source truth.

Parser disagreement is a separate nonterminal state. It is not silently
converted to source false, mathematical contradiction, external error, or a
record disposition. The raw occurrence remains preserved for diagnosis and a
later corrected replay.

## 5. State and authority taxonomy

The source-value layer uses disjoint states:

| state | meaning | permitted consequence |
|---|---|---|
| `PARSED_EXACT` | both implementations independently reconstructed the same exact value and provenance | eligible input to a separately implemented scientific proposition |
| `TYPED_UNRESOLVED` | source bytes are present, but syntax, branch, alias, layout, or accepted semantics do not determine an exact value | retain bytes and residual; no negative conclusion |
| `OPERATIONAL_UNAVAILABLE` | required bytes, runtime, dependency, or process are unavailable | retry or diagnose; no scientific verdict |
| `REJECTED` | the supplied envelope, snapshot binding, shape, or content-address contract is malformed | reject that artifact; do not judge the source proposition |
| `PRIMARY_INDEPENDENT_DISAGREEMENT` | both paths ran but did not reconstruct the same exact result | preserve both diagnostics; no source/error/disposition verdict |

An individual cell expression may be `PARSED_EXACT` and retained as
assertion-level evidence while its complete `S` coordinate, row, or block
remains unresolved because the block prefactor is unresolved. A whole exact
matrix receipt exists only when every prefactor, cell, complete coordinate,
declared/physical shape, alias, and source-order obligation closes. Partial
values must not be padded, autocorrected, or used as if they formed a complete
source datum.

Every parser artifact keeps source-value truth, source correctness,
source-datum validity result, blind-product reproduction, mapping, equivalence,
compatible-fibre, external-error, record-disposition, admission, release,
writer, product, novelty, census, genesis, and union authority false.

## 6. Separation from the two scientific replays

Exact parsing supplies values; it does not validate them. After parser closure:

1. a source-datum validity primary checker and a genuinely distinct checker
   consume exact source `N`, `S_AW`, and `[h]` and independently verify all
   fourteen conditions named by the corrected semantic profile; and
2. a blind-product projection primary and distinct replayer start from the
   same complete verified pseudo-unitary ribbon/modular product child, rederive
   exact labelled `s_EGNO`, `theta`, `S_AW`, and `[h]`, and compare through
   every exact dual-preserving based-ring isomorphism.

The exact product projection must extend the current verifier path with a
content-bound labelled exact `s_EGNO`/`S_AW` artifact. Scraping logs or using
floating display output is inadmissible. Source bytes and source values never
enter that derivation. The source comparison occurs only after the source-blind
product is frozen.

A failed source-datum equation is an assertion-level exact mathematical
contradiction under the accepted convention. It is not, by itself, source
incorrectness, an external-error dossier admission, or a complete-record
disposition. Likewise, a valid source datum without a complete matching
product category is not false and is not reproduced.

## 7. Precision and secondary CSV policy

The linked `smat` and twist CSV files remain separately inventoried finite-
precision source occurrences. They may check physical association and provide
diagnostic comparisons, but they do not:

- choose among exact parses or algebraic roots;
- repair an unsupported page token or matrix shape;
- certify equality without a separately bound generator/printing and rounding
  interval contract; or
- turn a decimal mismatch into an exact contradiction or external error.

If a future certified decimal route is added, it is a separate proposition
with an explicit rounding/preimage interval and distinct replay. It does not
weaken or replace the page-exact route.

## 8. Efficiency contract subordinate to science

The implementation streams records and keeps one primary and one independent
source session per lane. Page definitions and exact FP aliases are parsed once
per record; primary source-expression results are reused only under complete
token-plus-alias identity. Each factory validates one immutable record evidence
closure, and every pair receipt binds its exact row without copying or
recursively revalidating the whole record closure. The live process constructs
the primary/independent exact parse join once per record, then still compares
every pair's subject, fourteen equation results, summary, and authority
ceiling. Persisted/raw receipts do not use this capability: they execute the
complete fresh validators.

The independent mathematical execution remains one complete Julia/Nemo
request and one separately bound execution result per record. A live campaign
may send those complete requests sequentially through one ephemeral Julia
process; this amortizes runtime startup only and does not reuse a prior
record's scientific result. It may use a standard embedded cyclotomic field
for one block only
after every exact `S`, FP-dimension, total-dimension, conjugation, and rational
twist value is mechanically shown to have the required exact image/preimage.
The block otherwise follows the complete `QQBar` route. A differential test
requires the complete fourteen-equation scientific output to equal forced
`QQBar` output, and a non-cyclotomic exact mutation exercises the fallback.
When `S` is typed-unresolved but the complete FP dimensions and `h` vector are
exact, both implementations separately construct an h-only exact cyclotomic
representation for the positive-Gauss equation. They do not suppress that
equation or make it inherit the `S` residual. The Python route falls back to
complete SymPy algebraic-number equality and the Julia route to complete
`QQBar`; focused differentials require identical scientific results. One
block-wide projection covers every physical h vector exactly once.
Cross-record Julia startup amortization is implemented at focused candidate
scope; complete current-source campaign evidence remains required before it is
treated as the full-integration execution path.

Full profile/closure objects are released after their exact join. Record-wide
evidence is retained only for the lifetime of that record stream.

These choices avoid redundant algebra without trading time for lossy state.
The implementation must not introduce a record-count, rank, token-count,
polynomial-degree, time, RAM, retry, or cache-size limit into scientific
semantics. The 46/97/410 and grammar counts above are current regression
sentinels only. Resource exhaustion remains operational, and every selected
record remains owed.

## 9. Mandatory adversarial and integration evidence

Focused one-fault tests must independently reject or classify at least:

- token, delimiter, span, row/column ordinal, and declared-shape mutation;
- explicit global-prefactor omission, span overlap, value mutation, a valid
  cell paired with an unresolved prefactor, and an implicit identity that is
  not exactly one or is not anchored to the bare opening wrapper;
- unsupported command/identifier and the known `d2` alias residual;
- alias definition, object ordinal, and uppercase/lowercase substitution;
- root polynomial, coefficient, index, source ordering, conjugate-pair order,
  and canonical-translation mutation;
- a rational-power input whose real/nonnegative branch is not exactly proved;
- a nonrational `h` and an out-of-range source root index;
- a nonzero unit `h` that is parsed exactly and passed to the later
  source-datum validity proposition rather than misclassified as a parse
  residual;
- a missing source/runtime dependency as operational rather than rejected or
  false;
- primary/independent parser disagreement without verdict collapse;
- any attempt to use a CSV decimal to select or repair an exact page value;
- omitted, duplicated, reordered, or cross-record-reused source occurrence,
  raw field, item, or receipt identity while permitting shared content
  artifacts and identical bytes; and
- every attempted authority escalation.

Positive controls must cover every supported grammar production and branch,
including all-real root polynomials, explicit page-bound aliases, the `2/3`
power rule, exact rational `h mod 1`, and source-to-canonical root translation.
Separate residual controls must prove that each current multi-conjugate-pair
polynomial remains unresolved without an accepted inter-pair ordering rule.

The real integration streams the complete selected source domain derived from
the authenticated inventory; it does not loop to a hard-coded count. It must
show exact selected-set equality, one primary parse and one real independent
parse per occurrence, exact global occurrence accounting, zero swallowed
operational failures, and no partial sealed result. Snapshot counts and timing/
memory observations are reported but never used as admission thresholds.

## 10. Implementation order and stop conditions

Implement in this order:

1. freeze candidate schemas for the exact AST, algebraic value, per-coordinate
   result, whole-block receipt, and disjoint failure states (**implemented**);
2. implement the Python parser/evaluator, authenticated primary-receipt path,
   and focused grammar/branch/source-binding controls (**implemented; complete
   current-snapshot primary integration passed at the stated candidate-only
   boundary**);
3. implement the Julia/Nemo parser/evaluator without importing the primary
   grammar or AST (**implemented, including independent exact `N`/FP remint,
   physical source-span and alias reconstruction, and whole-receipt
   reconstruction**);
4. reconstruct the complete independent receipt, close exact primary/
   independent joins, and run the real complete-source streamed integration
   (**implemented and passed for the current 46-record pinned domain; candidate
   and process-local only**);
5. retain the implemented complete exact primary PARI/GP-or-SymPy checker and
   separate Julia/Nemo checker, then close the complete current 410-pair
   validity campaign (**completed on the frozen current snapshot: all 46
   records, 97 physical `S` blocks, and 410 `S+h` pairs passed exact primary/
   independent replay; the assertion-level state partition is 382 proved
   self-consistency candidates, eight exact refutation candidates, and 20
   typed-unresolved data, with no source-correctness, database-error, record-
   disposition, release, writer, product, or union authority**);
6. retain the implemented labelled exact product `s_EGNO`/`S_AW` projection
   and distinct replay;
7. retain both implemented complete dual-preserving relabelling-fibre
   enumerators and the exact two-path comparator; and
8. bind them to the actual package/source-parser execution before building
   assertion-level applicability/admission artifacts for the
   deterministic complete-record assembler.

Pause for a new human rule decision if the source grammar requires a construct,
alias, branch, root order, or matrix interpretation not defined here or in the
accepted semantic profile. This applies immediately to the relative ordering
of the multiple complex-conjugate pairs in the three current polynomial
families named in section 2. A new source token or a numerically clean ordering
is not evidence that the nearest computer-algebra interpretation was intended.
The correct state before a reviewed extension is `TYPED_UNRESOLVED`.
