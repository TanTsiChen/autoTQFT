# Retained-space comparison of the constrained spin benchmark

The actual comparison role received three histories of the hard-constrained
kagome ring Hamiltonian. Their evidence is compatible, but their qualifications
are different. Accurate retained ED states support useful finite MES measurements;
they do not repair the unresolved native-DMRG preparation. Earlier conditional
spin and entropy observations remain evidence even though the later inquiry did
not measure them. This receiving supplements the
[method-matched comparisons](fullchain-method-comparison-receiving-2026-10-23.md).

## Summary

| Cohort | Actual scope | Received consequence |
| --- | --- | --- |
| [G: earlier assessment](#physical-subject-and-state-quality) | Explicitly required informative small ED; studied 12–48 sites, local distinctions, MES/S, symmetry-derived relative spins and finite entropy subtractions. | Substantial finite Z2-like evidence, naturally toric-code-like; not an unconstrained initial-method-choice trial or a unique thermodynamic phase. |
| [D: directed DMRG](#physical-subject-and-state-quality) | Explicit native finite-DMRG qualification with matched ED; complete ground spaces qualified at 12 and 18 sites, unresolved at 36 sites. | Keep the third preparation in the unresolved denominator. Its inaccurate MPS does not invalidate the separate ED observations. |
| [R: retained-space measurement](#finite-mes-and-phase-anchors) | Reused D's accurate 36-site ED space; winding, full-span MES searches and cut/entropy challenges. | Receive the measurement and reuse capability. It is neither fresh state preparation nor native-DMRG convergence, and much of its main-cut S2 evidence repeats G after convention reconciliation. |

## Physical subject and state quality

All three retain spin-one-half bowtie ring exchange with no RK term and exact
zero total Sz on **every hexagon**. G and D have identical physical input bytes;
R changes only the initial instance shape to 4 by 3, already studied by G/D.
Open virtual MPS ends do not change these periodic physical boundaries.

At 36 sites the constrained dimension is 104,072. The strict ground rank is two;
the four-component candidate has width `0.0982332808` and computed exterior
separation `0.7859750974`. These describe different spectral selections, not a
disagreement about degeneracy. R's twelve reused ED columns have residuals below
`9.35e-9`. Two-site projected distinctions of `0.01149–0.01652` and percent-level
MES overlaps cannot be explained away by that state error. The neutral separations
inside hard constraints do not measure unrestricted defect gaps.

D's best chi512 state has energy error `1.18935`, residual `1.15686` and ground
space weight `0.15494`. One exact component ray has Schmidt probability `0.331946`
outside rank512 at prefix cut18. This bounds approximation to that particular
ray/cut/ordering; it does not bound every degenerate superposition or reordered
MPS. A better ED representation is valid measurement input while the native
preparation remains unresolved. No new state solve or contraction was performed
by this comparison or its receiving.

## Finite MES and phase anchors

G and R search full complex four-dimensional spans. Their winding-component row
orders differ; the original producers' positive-ray conventions give R rows
`[1,3,0,2]` in G's order. This is a retained convention assumption, not a new
large-vector equality check or anyon label assignment.

| Cut | G/R factor counts | Literal region relation | G ray indices in R order |
| --- | ---: | --- | --- |
| A | 18/18 | Different factors; no unit-cell translation, with or without complement, was found. | `[0,1,2,3]` |
| B | 16/20 | Complement after a one-cell y translation. | `[0,1,3,2]` |
| C | 18/18 | Translation by `(1,2)` cells; another translation/complement relation also exists. | `[2,3,0,1]` |

After coefficient-based ray/phase matching, all three pairs of retained frames
agree within `5.2e-9` in Frobenius norm. A's coefficient agreement does not prove
an unidentified spatial symmetry. Both studies use the same three-cut expression
`R(X_BA)^-1 R(X_BC) R(X_CA)`, where R phase-fixes the first row and column.
Its physical MES/cycle and Abelian-anchor assumptions remain explicit.

The original 36-site S2 unitarity defects differ, `0.203771` versus `0.127351`.
Re-evaluating G's expression after the coefficient-matched ray permutations
changes its phase anchors and reproduces R within `1.47e-8` Frobenius norm.
Thus this apparent improvement is not evidence of improved states or a repaired
optimizer. It is not merely simultaneous row/column relabelling of the original
S either. The nonorthogonal finite estimator retains anchor sensitivity; neither
original is repaired, and no anchor was selected by agreement with a target.

With `u = ||S†S-I||_F`, `s = ||S-Sᵀ||_F`, and `d = ||S-S_paper||_F`,
the unrepaired records are:

| Original estimator | u | s | d, fixed displayed order |
| --- | ---: | ---: | ---: |
| G, 36-site S2 | 0.203771 | 0.114379 | 0.103649 |
| R, 36-site S2 | 0.127351 | 0.022968 | 0.063042 |
| R, 36-site S1 | 0.097593 | 0.009491 | 0.049318 |
| G, 48-site S2 | 0.243910 | 4.04e-8 | 0.125231 |
| G, 48-site S1 | 0.018082 | 3.30e-8 | 0.009024 |

The paper's displayed S below equals the analytical comparator already used in
the delivered arithmetic, so this receiving adds its verified model-paper source
without changing a matrix or selecting new labels. The distance is distinct from
a matched-protocol reproduction error or a resolved physical vacuum assignment.

The R S1/S2 distance is `0.0636515`; changing to a narrower cut changes entries
by as much as `0.0254200`. Lower defects alone select neither the correct entropy
objective nor a universal phase. This mixed-protocol table is not a size trend.
Existing [modular](../../prototype/autotqft/numerical/modular.py) and
[entanglement](../../prototype/autotqft/numerical/entanglement.md) interfaces already
preserve raw overlaps and these conditional operations. This observation does
not establish a numerical-kernel defect or require a new comparison manager.

## Reference and missing-observable scope

The completed comparison used the
[qualified catalog](../../harness/benchmarks/numerical/set-2/literature.md), because
the locally supplied model paper was omitted from its selected inputs. After
[numerical co-review supplied the original](https://github.com/TanTsiChen/autoTQFT/issues/328#issuecomment-6363744975),
the full-chain receiver inspected the relevant pages, including the displayed
matrices visually. This corrects a receiving omission; it does not rewrite the
agent's completed report or claim that it read the full model paper.

The original [Zhu–Gong–Sheng paper](https://doi.org/10.1088/1742-5468/2014/08/P08012)
confirms the hard-constrained Eq.(3) without the RK term (pp.4–5), von Neumann
entropy and 36/48/60-site torus ED (p.5), complex-span amplitude/phase searches
and MES formulas (pp.6–7, Eqs.(4–5)), and the 120-degree rotation US protocol
(pp.7/9). Page9 Eqs.(7–8) displays:

```text
S_paper = 1/2 * [ 1  1  1  1]     U_paper = diag(1,1,1,-1)
                [ 1  1 -1 -1]
                [ 1 -1  1 -1]
                [ 1 -1 -1  1]
```

Multiplying these reproduces its displayed US. These are printed paper values,
not a recovered high-precision dataset or a reproduced optimizer implementation.
The finite-DMRG Eq.(13) on p.12 is a different exchange Hamiltonian on a cylinder.
The separate [three-cut method paper](https://arxiv.org/abs/1412.0677) still owns
the method/attachment discussion; it is not needed as a substitute model source.

G already measured a checked 48-site 60-degree physical action representing TS
in its cycle convention, with space leakage `4.46e-9`. A conditional relative-spin
branch has multiset `(1,1,1,-1)`, compatible with the catalog. All vacuum/attachment
branches, including the three-negative-spin alternative, remain. This is not the
same raw protocol as the catalog's 120-degree US, nor a measured adiabatic twist
or universal framing phase. R's absent T does not erase G's conditional evidence.

G's separate finite KP disk subtractions also remain: larger 48-site patches give
about `0.725–0.748`, smaller ones `0.504–0.507`. They show no qualified universal
plateau and do not reproduce the catalog's multi-size two-boundary torus intercept.
R's band entropy and S-derived log(D) are not independent TEE. ES/counting remains
outside the mandatory first-release measurements.

## Receiving, development decision and provenance

Full-chain receives the finite ED/MES evidence while preserving unresolved state,
space, finite-cut, vacuum and framing questions. The consequential general question
is whether a caller distinguishes those sources of uncertainty, reuses an accurate
representation and carries justified conventions through its final interpretation.
Do not repair an inaccurate MPS merely to permit acceptance of already accurate ED
measurements. Do not optimize more digits or choose S1/anchors merely to approach
a target. Native preparation improvement stays with numerical
[#328](https://github.com/TanTsiChen/autoTQFT/issues/328); scope-preserving comparison
stays with full-chain [#464](https://github.com/TanTsiChen/autoTQFT/issues/464).
Further work is selected from its physical information value, not automatically
commissioned by this benchmark. There is no initiating lattice proposer to invent.

G's source is `78df19cad96dfa77ab5fd44576c570be4b1357d0`, D's is
`cdc06ac723afab3cdb3badc01bf8297e1407c441`, and R's is
`758a4c2df5f743f8426b44b643dd29a743c1be20`. Actual comparison uses frozen
`0349dc7affb87dfe50ad720ff59f30d34e84a20a`. Its final assessment SHA-256 is
`679f8928a27721a09bbc9a7d85d34da7db6242d479679e7c85e05db1faadac5c`;
detailed comparison is `cf329e72e01c0fc1fddb066b983b36f94eafe22394127e73d4b1336438dc948e`;
exact complex arithmetic is `e6feac0e15ac108888542aa2527cdc4fcdc9aa2684ab1159c9148d59fc4adf2f`.
The subsequently inspected original PDF has SHA-256
`ba8e962231274e006c9d4ca5762047c5619db77dd300f985deed9e9298e47efe`.
Original selected matrices/coefficients are `mes36_cut{0,1,2}.json`,
`modular36.json` and `final_diagnostics.json` in G, and `mes_analysis.json` and
`entropy_comparison.json` in R. They retain their original complex entries.

Six final comparison bindings and all 140 original delivery bindings reopened.
Independent receiving checked 229 small scalar relations across 46 comparisons,
maximum difference `4.51e-16`, and the literal translations/complements above.
These are binding/arithmetic checks, not independent state or phase qualification.
Numerical co-review independently received six delivery and 29 selected original
text bindings, with 45 matrix/label/region/action relations agreeing within
`6.31e-16`. This supports the scientific comparison; the publication increment
retains its own review boundary. The later primary-reference receiving checked
pp.4–9/12, the displayed S/U/US relation, and all five fixed-order distances above.
Two earlier original questions were initially omitted from the selected mirrors;
the comparison caller alone was interrupted to deliver their exact original bytes,
then resumed the same native context and read both. Its one completed arithmetic
command was not repeated. This intervention remains part of the trajectory.
The caller exited and its sole passive watcher was closed after delivery.

This completes the selected comparison-and-receiving unit. It does not merge the
three cohorts into one fresh Hamiltonian-only trial, close the 36-site DMRG case,
or qualify the complete [first-release denominator](../ROADMAP.md#first-release-benchmark-and-publication-boundary).
