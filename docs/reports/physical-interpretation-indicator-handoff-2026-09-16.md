# Physical interpretation of normalized self-dual inputs

This report gives the theory/full-chain co-review a concrete original input,
consumer reproduction and exact diagnostic. It proposes an extension of the
existing physical interpretation boundary, not a new category verifier,
lattice contract or required construction method. The accepted source remains
`3f920594`; no physical profile is extended by this report. Work key:
`lattice-physical-followthrough-_3niap1c`.

## Original input and observed consumer behavior

The completed A1 level 2 input used in the
[hypothesis-selection study](lattice-hypothesis-selection-2026-09-16.md)
contains all 10 N, 14 F and 5 R coordinates. The public retained-result reader
reopens its original complete-category evidence. In its original labels,
`F[1,1,1;1][0,0] = -1/sqrt(2)`. Unit F/R entries are normalized to one and
omitted, as declared by the scalar presentation.

`realization.tqft_interpretation.derive_self_dual` currently implements
`self-dual-scalar-positive-cups@v1`. Its positive-vacuum-entry condition
returns `inapplicable`, with no `derived_data`, at label `1`. This is the
declared interpreter's sufficient-domain boundary, not failed category
verification or evidence against a microscopic realization.

The public reproduction completes in **0.167 seconds**, with subprocesses
forbidden. All **13 original files / 48,825 bytes** remain unchanged:

- the original complete category reaches the actual lattice-worker reader;
- the unavailable interpretation remains readable alongside it;
- the supported closed-surface-dimension and TEE comparisons return
  `prediction_unavailable`; and
- the supplied-interpretation boundary refuses a positive prediction attached
  to an unavailable status.

`interpretation-reproduction/result.json` retains the bindings and outcomes.
The probe also exercises the helper's early nonprediction return with three
other quantity strings; these are not advertised comparison operations and
do not qualify S/T or central-charge comparison. No model call or new category
computation is performed in this reproduction.

## Mathematical question

In the normalized unitary setting, the vacuum associator entry obeys
`F_vacuum = kappa_a / d_a`, with a self-dual Frobenius--Schur indicator
`kappa_a = +/-1`. The positive trace gives
`theta_a = sum_c d_c Tr(R_aa^c) / d_a`, and the vacuum braid obeys
`R_aa^1 theta_a = kappa_a`.
See [Kitaev, Appendix E, Eqs. (187), (211), (215)](https://arxiv.org/pdf/cond-mat/0506438v3).
Thus a negative entry can carry invariant information; making the stored F
entry positive is not a harmless default repair.

The concrete question is whether the complete, coherent, unit-normalized
scalar presentation, together with checked identity-metric F/R unitarity,
already qualifies the canonical positive spherical/ribbon interpretation for
this self-dual domain, including negative indicators. Establish this before
requesting additional metadata. If another premise is necessary, identify its
mathematical role and the existing place to supply and check it. This question
does not require a general weighted-metric or non-self-dual interpreter first.

A concrete construction to review uses the two oriented duality vectors
`sqrt(d_a) |1>` and `kappa_a sqrt(d_a) |1>`. Under the declared F convention,
the two simple-object triangle scalars are `kappa_a d_a F_vacuum` and its
complex conjugate; both equal one. Both vector norms squared are `d_a`.
This preserves the sign instead of identifying the two orientations. The
remaining review connects these component equations and the checked unitary
skeletal presentation to the standard positive trace and ribbon convention.
For that implication, [EGNO, Remark 9.4.7 and Proposition 9.5.1](https://math.mit.edu/~etingof/egnobookfinal.pdf)
give the unitary-to-pseudounitary relation and the unique spherical structure
with positive Frobenius--Perron dimensions. Applying those results to this
encoded presentation, rather than the theorem statement itself, is the
repository-specific qualification question.

## Exact diagnostic for the co-review

`indicator_diagnostic.py` keeps every original F/R entry. It derives candidate
positive dimensions from the norm of each nonzero real normalized vacuum
entry and retains its sign as an indicator. It then checks all ordered F
blocks, every stored R isometry, fusion dimension products, unitary trace
twists, the vacuum braid/indicator relation, balancing, the transparent
center, self-dual modular identities and the complete Verlinde tensor.

The original input passes **33 F blocks, 5 R isometries, 9 dimension products,
3 vacuum braid relations, 10 balancing channels and 27 Verlinde entries**.
Its diagnostic dimensions are `(1, sqrt(2), 1)`, total dimension `2`, and
indicators `(1, -1, 1)`. Its trace twists are
`(1, exp(3*pi*i/8), -1)`; the multiplicative central charge has the same
nontrivial phase. Its conditional vacuum surface dimensions for genera
0 through 3 are `(1, 3, 10, 36)`.

These are diagnostic identities pending interpretation qualification. They
have not been supplied as accepted target predictions or used to relabel the
existing numerical comparison. In particular, equal fusion dimensions and
surface dimensions do not make this input the existing positive-indicator
Ising fixture: that fixture has a different twist and central-charge phase.

The full nine-case diagnostic completes in **10.646 seconds**:

| Case | Outcome |
| --- | --- |
| Original A1 level 2 | Exact listed identities pass with the negative indicator retained. |
| Existing Ising and Fibonacci fixtures | Dimensions, S, twists and central-charge phase agree exactly with the existing accepted interpreter. |
| Semion/antisemion product | The diagnostic supports negative indicators; the existing fourth-root interpreter already interprets this input while the positive-cup interpreter declines it. |
| Relabelled/reordered original, with misleading family names | All label-indexed data transform covariantly; no family-name dispatch occurs. |
| Changed F amplitude | Rejected by complete F-block unitarity. |
| R amplitude near but unequal to unit magnitude | Rejected exactly by R unitarity. |
| Erased original negative vacuum sign | Rejected by F-block unitarity. |
| Transparent braiding | Rejected as nonmodular. |

This is a local diagnostic, sharing the current exact scalar decoder. It
assumes upstream coherence and is not independent verifier qualification or
a general rigidity theorem. The original category bytes and the accepted
interpreter are unchanged. No diagnostic result is installed as a tool or
inserted into the concurrent lattice research's inputs.

## Unapplied implementation candidate

The same work root contains `draft-interpretation.patch` and its complete
`draft-tqft-interpretation.py`. They reuse the existing exact interpreter and
add an explicit proposed self-dual positive-ribbon profile. The historical
positive-cup default keeps its original results. The added domain retains
the indicator, derives positive dimensions without changing F, checks the
vacuum braid relation, and exposes the indicator vector beside the existing
conditional data. This is an unapplied patch, not another installed module.

An isolated test process loads that candidate and passes **19 existing tests
and 10 additional cases**, plus the original retained-input/task/worker and
finite-comparison consumers, in **19.929 seconds**. The added cases include
chirality conjugation, which retains the indicators and changes the proposed
central-charge class from `3/2` to `13/2 mod 8`. Unmeasured GSD remains absent,
an unreturned spectral prefix remains unreturned, and an unavailable TEE
measurement remains unavailable even when conditional predictions exist.
All thirteen original files and the accepted interpreter source are unchanged.

The first local test used a sector-domain flag as if it measured availability
of spectral evidence. That assertion failed after the mathematical and existing
controls passed. The corrected test checks `prefix_not_returned` and
`finite_gap_resolved=false`. Its predecessor script, log and outputs remain
retained; no production comparison change was necessary. The successful
record is `interpretation-draft-check-02/result.json`.

The patch is ready for theory review of its mathematical domain and
conventions. Passing these controls does not provide that co-review, qualify
all unitary categories, or authorize supplying new predictions to the running
research allocation.

## Minimal implementation proposal and receiving obligations

Keep `category_input` as the complete-category and construction-context
exporter. Keep physical interpretation and conditional observable predictions
in the existing separate interpretation artifact. Preserve unavailable results
and the lattice proposer's ability to investigate them.

Subject to theory co-review, extend only the mathematically justified
self-dual unitary domain. Preserve the original sign, check the complete
input rather than a vacuum entry alone, and state the adopted duality,
positive trace and braid orientation conventions. An expanded domain must be
identified explicitly without relabelling historical positive-cup outputs.
No category-name table, supplied expected S matrix or lattice hypothesis may
select the answer. Arbitrary metrics and non-self-dual cases retain their
own unsupported scope until independently justified.

Theory review should settle the sufficiency of the existing presentation,
the duality/pivotal construction and its relation to the ribbon trace, and
the selected domain's qualification. Full-chain receiving should then check
original retained inputs, unaffected positive-indicator cases, changed labels
and chirality, wrong metrics/coefficient controls, nonmodular refusals, and
the actual lattice/target-comparison consumers. A passed identity diagnostic
does not substitute for this review.

This co-review can proceed alongside autonomous construction research. The
concurrent inquiry retains the original unavailable interpretation, all
previous numerical and independent-check evidence, and no new target answer.
Numerical method selection, physical coverage and experimental measurements
remain separately owned. No scheduler, symbolic coordinator or new evidence
contract is needed to address this interpretation gap.
