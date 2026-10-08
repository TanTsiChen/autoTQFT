# Modular data and R symbols for theory research

This bounded study explains where two Ng–Rowell–Wen papers can help the
high-rank/genuine-multiplicity research framework. Mathematical and consumer
baseline: `b0a39b577`. It reviews the short R-symbol proof, selected classification
methods in Sections II–VI and VIII, the rank-12 exceptions in Appendices B–D,
and the ancillary reader plus rank-two data format. It does not reproduce the
828-page classification, certify every proof or establish present-day novelty.

The useful direction is modular-data-constrained method research, not another
acceptance framework. The exact controls below qualify this study's conventions;
no production constructor, verifier, identity rule or completed DB changed.

## Mathematical results and limits

[Classification of modular data up to rank 12, 2308.09670v2](https://arxiv.org/abs/2308.09670v2)
(2025-07-03) searches congruence representations with GAP/SL2Reps, then finds
the distinguished basis using Galois, integrality and Frobenius–Schur constraints.
Degenerate T eigenspaces are difficult; integral cases use dimension arithmetic
and restricted Egyptian fractions. GAP/Singular remains part of the algebraic
work, not a demonstrated replacement for our pentagon solver. Necessary-data
classification is not categorical realization. Rank-12 levels 5, 7 and 14 retain
conjectural exclusions after bounded search. Section VIII distinguishes
constructions, supporting evidence and unknown realizations. Appendix G's
`NsdGOL[iGO][iMD]` stores `Nij_k`, exact `d`, rational spins `s`, and approximate
`df`; it supplies neither F nor R. The sample reader executes GAP source via
`Read`, so it is not an inert JSON importer. These are literature-aware inputs,
not source-blind proposals or a ready complete-category DB.

[Recovering R-symbols from modular data, 2408.02748v2](https://arxiv.org/abs/2408.02748v2)
(2026-09-20), Proposition 1 and Theorem 3, permit multiplicities. In a chosen
gauge, R is identity for `a>b`, balancing scalar for `a<b`, and
`sqrt(theta_c)/theta_a * diag(I_p,-I_q)` for `a=b`. For modular input,

\[
\nu_a^c={1\over D^2}\sum_{k,l}d_k\overline{S_{cl}}N^{kl}_a
{\theta_k^2\over\theta_l^2},\qquad
p,q={1\over2}\left(N^{aa}_c\pm{\nu_a^c\over\sqrt{\theta_c}}\right),
\qquad \nu_a^c=\theta_a\operatorname{Tr}R^{aa}_c.
\]

Here S is unnormalized; changing the square-root sign exchanges p and q.
Premodular input instead needs generalized indicators; S/T alone do not suffice.
The v2 theorem's standalone block display omits a minus present in Remark 2
and the preceding derivation; use the signed block, checked below. This recovers
R up to gauge, not F, categorifiability or category identity. Multiplicity-free
uniqueness is explicitly conjectural.

## Convention checks against the current implementation

Our exact interpretation uses `s = normalized_S`, `T = theta`, and
`S = D*s`, where `D` is the positive total dimension. The executable control
independently checks every entry against
`S_ab = sum_c N_ab^c * theta_a*theta_b/theta_c * d_c` before using the formula.
The complex conjugation in the indicator must remain. A numerical framing
matrix with an unknown common T phase is not this input.

The category contract stores source-row/target-column coefficients of
`c_ab(B_ab[i]) = sum_j R[i,j] B_ba[j]`. The paper uses precomposition on
projection spaces. Composition-dual projections recover the same coefficients:
`pi_ba[j] c_ab B_ab[i] = R[i,j]`. This is a linear dual pairing, not a Hermitian
adjoint. Our C3 control checks the induced joint F/R gauge change explicitly.
Changing channel bases also requires transforming any supplied channel metrics
and construction embeddings; the present study does not implement that general
matrix operation. A normal form is not a unique basis: repeated eigenvalues
leave basis freedom, which the remaining associator calculation must handle.

## Executed exact controls

The retained, small research unit is `WORK/theory-modular-study-j39g7WhQ`:
`check_indicators.py` and `result.json`. `WORK` is the configured local work
storage, not a tracked checkout or new DB. The script accepts the existing A2
parent, metric and ribbon roots as arguments; it imports current mathematical
owners through `PYTHONPATH=prototype`. It is research source, not a published
general-purpose implementation.

| Control | Actual result |
| --- | --- |
| Pointed C3 with complex S and twists | All 9 `(a,c)` pairs pass, including absent self-fusion channels. Original complete N/F/R passes ordinary verification. |
| C3 gauge consistency | Replacing R alone is `DISPROVED`; changing F and R by the same channel gauge is `PROVED`. This rejects the unsafe R-only substitution without changing any existing data. |
| Original A2 rank 7, maximum multiplicity 2 | Reopened its complete original N/F/R proof, then rechecked the supplied metric/ribbon through the existing native public consumer. All 49 pairs pass; all 23 nonzero self-channels have nonnegative integral eigenvalue counts. |
| Genuine-multiplicity channels | `(a,c) = ((1,1),(1,1)), ((2,2),(1,1)), ((2,2),(2,2))` each has multiplicity 2 with `p=q=1`. The negative eigenvalue block is essential. |
| Wrong conventions | Omitting S conjugation disagrees with the saved R traces on 4 C3 and 16 A2 pairs. Using normalized S without its factor D disagrees on 3 and 20 pairs respectively. |
| Root choices and contraction | Reversing each square-root sign exchanges the counts. Factored and literal indicator sums agree on all 58 pairs. No rounding or numerical eigenvalue decision is used. |

A2's original pentagon/hexagon proof is read, not rerun or reminted. Its supplied
metric/ribbon operation rechecks full matrix balance, not merely traces. The
study compares its independently computed indicators with original R traces;
it does not produce a new matrix F/R presentation in the paper's gauge.
The final whole study took 17.927 s; the supplied metric/ribbon check took
16.136 s and produced 59 progress events. These are control costs, not a solver
comparison or a high-rank scaling claim.
The existing input roots are `WORK/theory-a2-algebra.z4DQsJ`,
`WORK/theory-a2-unitarity.m6uP9l` and `WORK/theory-a2-ribbon.wHUwTSFa`, documented
in the [original public interpretation qualification](theory-p1r-owner-handoff-2026-09-30.md#f-r2-producer-implementation-and-qualification).

An initial exploratory check incorrectly tried to place every original-gauge
A2 off-diagonal R entry in `Q(zeta_16)` and returned a field-coercion error.
No category was rejected. The study now uses that field only for the checked
indicator/trace arithmetic; full block balance stays with the existing native
algebraic verifier. Thus a small eigenvalue field does not license restricting
the field of arbitrary-gauge coordinates. The final result retains this limit.

## Bounded adoption decision

The following are project inferences and recommendations, not performance
claims made by the papers:

1. When a research candidate already supplies exact modular data, deriving the
   R normal form is a promising way to remove free R coordinates before seeking
   compatible F. The A2 table has 148 scalar R coordinates across all channels;
   this is a size observation, not 148 independent unknowns or a measured speedup.
   No F-completion benchmark was performed. Existing structured constructors
   that already provide complete F/R need not take this detour.
2. The indicator arithmetic can form
   `B[a,l] = theta_l^-2 * sum_k N[k,l,a]*d[k]*theta_k^2`, then contract with
   conjugate S. With supplied sparse N, this uses `O(nnz(N)+rank^3)` field
   operations and `O(rank^2)` extra entries for all indicators. This direct
   rearrangement was checked against the literal sum; exact field/bit costs
   and the remaining F equations still matter.
3. Use the existing method research route for a case-specific prototype, if a
   concrete candidate needs it. Exact-value helpers and complete presented
   inputs already exist; the ordinary complete matrix verifier remains the
   authority. Do not add a mandatory modular-data gateway, R-recovery service,
   standalone Worker/DSH coupling or a parallel validity protocol.
4. Modular-data arithmetic and integral/graded constraints are useful candidate
   filters only within their proven hypotheses. Do not apply them to arbitrary
   unbraided N/F, discard denominator-zero branches without review, or turn
   bounded search into nonexistence. Do not use shared S/T to merge categories.
5. A production method would still need one complete matrix result in the
   selected gauge, ordinary verification, all convention/adverse controls and
   a measured whole-path advantage over its available construction. That is
   a possible later capability study, not an added first-release condition.

The reading and bounded convention inquiry are complete. Classification
reproduction, current novelty review of individual unknown entries and a
general F-completion implementation were not commissioned or completed. Return
to the existing P1-A/P1-R release obligations; do not extend this inquiry into
another campaign automatically. The fixed reconstruction receiving packet and
other sessions' responsibilities are unchanged.
