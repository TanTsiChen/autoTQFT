# Non-self-dual physical interpretation: numerical consumer handoff

The selected checkerboard comparison has complete retained cyclic-four N/F/R,
but none of the four current physical profiles interprets it. This is a real
category-to-prediction capability gap. It does not prevent blind ED/DMRG,
invalidate the category, or negate its finite numerical overlap data.

Numerical source: `7e6c032a`, on published main `36026ddf`. The public numerical
increment is PR #61. Theory PR #60 at `545a1274` was inspected separately;
its changes admit matrix-category sources and preserve source bindings but do
not extend the non-self-dual physical profile. No theory change was imported.

## Reproducer and original subject

Evidence is in `WORK/numerical-finite-modular-followup-f2ZOpima`, in
`interpretation_probe.py` and `interpretation-probe.json`. Run the probe with
the qualified project Python and `PYTHONPATH=prototype`; it reopens the existing
public result `WORK/remote-pr-closeout-2mGwdpmJ/method-natural/validations/0003`.
It performs no category construction, numerical solve or mutation of that result.

The original result digest is
`dbe0fdb8b8294848be7ccdbddee1143626cdf1a902ee948524bb01c384cfb624`;
the complete presentation digest is
`17e7b2ccb008289992585a0304fd7094ef27840d5724704d0d523be3e9605613`.
Both V4 profiles return `unsupported` because fusion is cyclic rather than
elementary abelian. Both scalar self-dual profiles return `inapplicable`
because labels 1 and 3 are mutually dual. These are correct domain refusals.

## Convention issue exposed by the actual input

Deleting the self-duality predicate is insufficient. The current profile also
uses positive self-dual cups or their Frobenius--Schur signs, real S, S squared
equal to the identity, and a real-S Verlinde contraction. A non-self-dual
extension needs qualified duality/ribbon data and consistent complex conventions.

On this retained pointed input, let `Splus[a,b] = R(a,b) R(b,a) / 2`,
`Tplus = diag(R(a,a))`, `C[a,b] = delta(a,dual(b))`, and
`xi = sum_a R(a,a)/2`. Exact calculations give:

- `Splus^2 = C`, with `C != I`.
- `(Splus Tplus)^3 = xi I`, and not `xi C`.
- `(conjugate(Splus) Tplus)^3 = xi C`.
- `(Splus inverse(Tplus))^3 = conjugate(xi) C`.

These are diagnostic identities of the actual supplied data, not a choice made
to fit a lattice result. EGNO's double-braiding S convention pairs its modular
group generator with inverse twists; its theorem 8.16.1 and sections 8.4,
8.13--8.16 make the convention distinction explicit. See
[Tensor Categories](https://math.mit.edu/~etingof/egnobookfinal.pdf).
Self-dual examples hide the distinction because their charge conjugation is
the identity and S is real. An extension must state which cycle/ket operation
each numerical matrix represents. A transpose, conjugation, inverse or dual
relabeling cannot be chosen solely to improve agreement with the target.

## Numerical-side result

The existing two-/three-cut overlap tools and physical-action projections do
not impose `S^2 = I`. The explicit-frame and contracted-Gram paths both recover
the complex C4 S and relative twists from a supplied `U*S^-1` action at
binary64 accuracy in the diagnostic. Every vacuum candidate remains available;
top-level S/T remain unset. No numerical kernel correction is justified by
this control. The Gram control exercises the same algebra consumed by native
MPS contractions; it is not an interacting-lattice MPS realization benchmark.

The comparison can already retain useful raw finite information and a labelled
conditional reference. The missing feature is a qualified, evidence-bound
physical prediction from this supplied category, not a better eigensolver or
an instruction to force a modular answer.

## Proposed smallest useful delivery and acceptance

The first consumer needs a general pointed unitary positive-ribbon profile,
including non-self-dual labels. It should derive fusion/duals and phases from
the complete supplied N/F/R and checked metric assumptions, without recognizing
a model name or requiring a cyclic-four constructor. Broader nonpointed or
matrix-category interpretation is a separate extension if needed.

Theory co-review must settle the positive ribbon/duality justification and
S/T orientation before production exposure. Reuse the existing interpretation
owner and public retained-category boundary. Check exact unitarity, balancing,
charge conjugation, the matched modular relation and complex Verlinde formula.
Retain unsupported scalar/gauge/metric inputs as scoped nonresults. Existing
self-dual predictions and original archived interpretations remain readable.

Qualification should include this original C4 consumer, a relabeling and
allowed gauge change, a conjugate category with explicitly changed orientation,
an odd-order pointed example, existing self-dual controls and a degenerate
braiding negative control. Current numerical evidence must pass unchanged
through comparison without interpreting finite errors as exact inconsistencies.
No extra ED size campaign is needed for this exact-input extension.

Numerical methods supplies this reproduced need and checks measurement and
comparison conventions. The category/physical-interpretation owners approve
and implement the exact profile; full-chain integration receives its public
outputs. Expected target data continues to enter after the blind numerical
analysis is frozen. There is no new numerical hypothesis-disclosure default.

Status: numerical consumer audit complete; production category-semantic
extension awaits theory co-review. Independent numerical capability work can
continue while that review is pending.
