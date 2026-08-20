# AnyonWiki exact `S`--`h` source-datum validity equation audit — 2026-08-18

**Audience:** scientific reviewers and external-benchmark implementers

**Status:** accepted pre-implementation correction to the candidate equation
profile; this document defines no source-value result, product reproduction,
record disposition, release, or product authority

**Successor implementation checkpoint (2026-08-20):** the corrected primary
and genuinely separate independent checkers now exist.  The primary retains a
complete exact Python/SymPy route and may use a complete-coordinate PARI/GP
route only after an exact real-cyclotomic representability certificate; the
independent path reconstructs the proposition in Julia/Nemo.  A targeted
current-snapshot run on `FR_6_1_0_14` has exact agreement on all fourteen
equations and refutes that source `S+h` datum at assertion scope.  This is not
an AnyonWiki error, record disposition, category nonexistence result, or
external-benchmark completion.  The complete frozen current campaign later
passed exact primary/independent replay over all 46 records, 97 physical `S`
blocks, and 410 `S+h` pairs, retaining 382 proved self-consistency candidates,
eight exact refutation candidates, and 20 typed-unresolved data at assertion
scope. It grants no source correctness, database-error, record-disposition,
release, writer, product, or union authority. The implementation order below is preserved as
decision history; current execution status and remaining order are owned by
ROADMAP section 5.

**Scope:** the source-local proposition for one complete labelled AnyonWiki
fusion tensor and one physically associated exact page `S` block plus `h` row

## Scientific question

The external databases are validation benchmarks for autoTQFT. Before the
project prioritizes unknown-category search, the system must independently
reconstruct and validate every supportable external scientific assertion, or
produce a theorem-level refutation under the separately governed external-error
process. The immediate question is therefore not whether a displayed `S,h`
pair looks familiar. It is whether a complete exact labelled source datum

\[
  (N,d,\mathcal D,S_{\rm AW},[h],\theta)
\]

satisfies every equation in one frozen, mechanically exhaustive proposition.
Passing this proposition is only source-datum self-consistency. Modular data do
not prove categorifiability and do not identify a category.

## Findings

### 1. `S_AW_SQUARE` was ambiguous

The AnyonWiki source says that its matrix is *square*, meaning rank by rank.
The candidate token `S_AW_SQUARE` could instead be read as a statement about
the matrix square, while the separate equation `S_AW^2=C` already has that
meaning. The shape condition is therefore renamed
`S_AW_COMPLETE_RANK_BY_RANK_MATRIX`.

### 2. Simultaneous diagonalization must be explicit

The source definition explicitly requires the displayed matrix to diagonalize
all labelled fusion matrices. Exact Verlinde reconstruction is stronger under
the other accepted hypotheses, but scientific completeness does not justify
silently omitting a source-stated condition merely because another equation can
imply it. The profile therefore adds
`S_AW_SIMULTANEOUSLY_DIAGONALIZES_ALL_LABELLED_FUSION_MATRICES` and requires a
direct exact check that `S_AW^-1 N_a S_AW` is diagonal for every label `a`.

### 3. The dual-first balancing formula is correct

For EGNO's unnormalized categorical matrix,

\[
  s_{a,b}=\frac{1}{\theta_a\theta_b}
  \sum_c N_{a,b}^{c}\theta_c d_c.
\]

The accepted source convention is

\[
  S_{\rm AW}(a,b)=\frac{s_{a^*,b}}{\mathcal D}.
\]

Using `theta[a*]=theta[a]` gives exactly

\[
  S_{\rm AW}(a,b)=
  \frac{1}{\mathcal D\theta_a\theta_b}
  \sum_c N_{a^*,b}^{c}\theta_c d_c.
\]

Thus the dual on the first fusion index is not an optimization, heuristic, or
data-fitting exception. It follows from the frozen convention. The independent
410-row convention differential is regression evidence for this translation,
not its proof and not a capability boundary.

<!-- scientific-ref: EGNO_modular_S_twist_projective_data@tensor_categories_2015_sections_8_13_8_17 -->

### 4. The source-facing projective relation uses the positive Gauss anomaly

Let `U=s_EGNO/D`, let `C` be charge conjugation, and let
`T_EGNO=diag(theta^-1)`. EGNO gives

\[
  (U T_{\rm EGNO})^3=\xi^{-1}U^2,
  \qquad U^2=C,
  \qquad \xi=\frac{p_+}{\mathcal D},
  \qquad p_+=\sum_a d_a^2\theta_a.
\]

The source convention has

\[
  S_{\rm AW}=CU=U^{-1},\qquad
  T_{\rm AW}=T_{\rm EGNO}^{-1}=\operatorname{diag}(\theta).
\]

Because `T_EGNO` commutes with `C` when `theta[a*]=theta[a]`, inversion and
conjugation of the EGNO relation give

\[
  (S_{\rm AW}T_{\rm AW})^3=\xi S_{\rm AW}^2.
\]

The anomaly in this equation must therefore be named and computed as the
*positive* Gauss anomaly `xi_plus=p_plus/D`. It is not an unspecified scalar,
and the equation is not the EGNO inverse-twist equation copied without
translation.

### 5. Redundant consequences remain separately checked

Some requirements imply others after all hypotheses are available. For
example, rational `h mod 1` implies finite-order `theta`, and the full modular
identities constrain the Gauss anomaly. The checker nevertheless records these
as separate exact results because each corresponds to a distinct source or
theorem boundary and each catches a different implementation or convention
error. Redundancy is acceptable here; silent omission is not.

## Corrected complete equation profile

For every physical `S+h` occurrence whose exact source grammar is completely
resolved, both the primary implementation and a genuinely distinct independent
implementation must check all of the following over the complete labelled
domain:

1. `COMPLETE_EXACT_UNITAL_BASED_RING_WITH_DUALITY`: all `r^3` fusion
   coefficients, unit, associativity, involutive duality, and based-ring pairing
   are checked from exact source-derived `N`.
2. `S_AW_COMPLETE_RANK_BY_RANK_MATRIX`: exactly `r` rows and `r` entries per
   row, with no dropped or synthesized coordinate.
3. `S_AW_SYMMETRIC`: `S_AW[a,b]=S_AW[b,a]` for every ordered pair.
4. `S_AW_UNITARY`: `S_AW S_AW^dagger=I` exactly in the selected algebraic
   embedding.
5. `S_AW_POSITIVE_FP_FIRST_ROW`: `S_AW[0,a]=d_a/D` exactly and every value is
   positive in the selected real embedding.
6. `S_AW_SQUARED_EQUALS_CHARGE_CONJUGATION`: `S_AW^2=C`, with `C` rebuilt
   from the exact duality map.
7. `S_AW_SIMULTANEOUSLY_DIAGONALIZES_ALL_LABELLED_FUSION_MATRICES`:
   `S_AW^-1 N_a S_AW` is diagonal for every label `a`.
8. `S_AW_EXACT_VERLINDE_REPRODUCES_LABELLED_N`: the complete exact Verlinde
   sum reproduces every labelled `N[a,b,c]`; no numerical tolerance or sampled
   coordinate is allowed.
9. `H_RATIONAL_MOD_ONE_WITH_UNIT_ZERO`: every `h[a]` is a canonical element of
   `Q/Z` and `h[0]=0`.
10. `THETA_FINITE_ORDER`: every `theta[a]=exp(2*pi*i*h[a])` is certified as a
    root of unity and the exact finite common order is derived.
11. `THETA_DUAL_CONSISTENCY`: `theta[a*]=theta[a]` for every label.
12. `DUAL_FIRST_INDEX_SOURCE_BALANCING`: the complete dual-first balancing
    equation above holds for every ordered pair.
13. `SOURCE_PROJECTIVE_ST_CUBED_EQUALS_POSITIVE_GAUSS_ANOMALY_TIMES_S_SQUARED`:
    the translated source-facing projective identity holds exactly.
14. `POSITIVE_GAUSS_ANOMALY_EXACT_UNIT_MODULUS`: with
    `xi_plus=(sum_a d_a^2 theta[a])/D`, exact algebra proves
    `xi_plus*conjugate(xi_plus)=1`.

No equation may be disabled by rank, source family, timeout, memory budget,
parser branch, or a learned route. Counts observed in the pinned 46-record
snapshot are regression sentinels only.

## Input and result boundary

The validity checker must consume exact source-derived data, not a
validation-derived mapping artifact:

- complete raw fusion-table provenance plus primary and independent exact
  `N`/duality/FP-dimension derivations;
- the complete physical page `S+h` occurrence and the already established
  primary and independent exact parse receipts;
- the frozen convention and this equation profile; and
- exact implementation, runtime, and scientific-reference closure for each
  checking path.

One receipt is minted per physical `S+h` pairing, not merely per page or per
fusion ring. A shared `S` block may participate in several distinct `h`
occurrences without collapsing those occurrences.

An unresolved exact source token, malformed source shape, unavailable source
byte, or incomplete `N` derivation is nonterminal and cannot become a failed
equation. An exact failed equation is an assertion-level mathematical
refutation candidate; it is not by itself an external-error verdict or a record
disposition. A complete pass is a source-datum-validity candidate; it is not a
category-existence, category-identity, reproduction, mapping, release, or
product result.

## Independent-replay requirement

The independent path must reconstruct the labelled `N,d,D,S,h,theta` values
and all fourteen equation results from authenticated source bytes without
importing the primary parser or checker. Comparing a primary Boolean, receipt,
or serialized equation transcript is insufficient. The final join must bind
the exact physical occurrence, complete equation inventory, all quantifier
counts, and both implementation/runtime closures.

## Mandatory one-fault controls

At minimum, focused tests must reject or preserve as appropriate:

- omission, duplication, or renaming of any of the fourteen equations;
- a non-square or incomplete `S`, a changed exact coordinate, or a changed
  fusion coefficient;
- a matrix that passes shape and symmetry but fails unitarity;
- a matrix that diagonalizes only a sampled subset of fusion matrices;
- one altered dual label, one failed `S^2=C` coordinate, or direct-standard
  balancing substituted for dual-first balancing;
- a changed unit label or nonpositive/mismatched first-row entry;
- an incomplete Verlinde sum or one relabelled output coefficient;
- a nonrational `h`, nonzero unit class, failed dual twist, or a phase represented
  by a noncanonical `Q/Z` lift;
- `T=diag(theta^-1)` substituted into the source-facing equation, or
  `xi_minus`/an arbitrary fitted scalar substituted for `xi_plus`;
- a typed-unresolved source block promoted to pass or fail;
- a primary receipt replayed by the purported independent implementation;
- any source-correctness, categorifiability, mapping, external-error,
  disposition, admission, release, writer, product, novelty, census, or union
  authority changed to true.

The real integration must stream the entire currently supportable domain and
report all unresolved source occurrences without shrinking the denominator.
It has no timeout, RAM, rank, fusion-multiplicity, or record-count capability
limit.

## Implementation order

1. Correct and bind the machine-readable equation profile and known source
   residual inventory.
2. Build the primary exact source-datum checker over complete exact `N,S,h`.
3. Build the genuinely distinct independent checker and exact join.
4. Run focused equation-by-equation and adversarial controls.
5. Run the full current pinned source-datum validity campaign once on frozen
   bytes, retaining typed unresolved and exact failures without reinterpretation.
6. Only afterward implement the separate blind-product projection and complete
   isomorphism-fibre comparison, then measure complete current-product coverage
   over the frozen source denominator. Introduce assertion admission only when
   a real trust or assembler consumer requires a durable artifact; do not add a
   wrapper that merely renames process-local candidate evidence.

Successor status: steps 1--5 now pass for the frozen current domain. The
source-blind projection, two complete fibre enumerators, exact comparator, and
first live causal product/source sentinel also pass. The explicit current
product-denominator campaign and complete-record assembler remain open; this
historical ordering does not claim otherwise.

This ordering follows the project's scientific goal: first prove that the
solver--verifier system can account for the external scientific benchmark;
only then prioritize improvements to unknown-category proposal search.
