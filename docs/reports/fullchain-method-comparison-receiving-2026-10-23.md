# Method matched comparison receiving and next research questions

The existing comparison role has received the original 206 and 208-A numerical
studies and a separately attributed 206 MES continuation. Its result preserves
positive finite evidence for 206 and unresolved intrinsic order for original
208-A. This receiving carries those distinctions into the development decision:
investigate the remaining physical spaces, cuts and operations before attributing
either result to a missing solver or choosing an entropy objective by agreement
with the reference.

The original two-study receiving is supplemented by a separate
[210 retained-space comparison](fullchain-retained-space-comparison-210-2026-10-23.md)
of three attributed histories. The frozen nineteen-entry report and
its [earlier method-pairing correction](testset-literature-method-receiving-2026-10-22.md)
remain historical records. The newer ED-first cohort, directed DMRG tests and
[three general-entry controls](fullchain-entry-receiving-2026-10-23.txt) retain
their own inputs and trajectories; their results are not inserted into these rows.

## Summary

Model links open the corresponding detailed comparison. The judgment column
reports the original numerical assessment at its finite scope, not a release
pass or the evaluator's expected answer.

| Model | Original agent: intrinsic order | Received comparison | Development consequence |
| --- | --- | --- | --- |
| [206 constrained bosons](#206-constrained-bosons) | `true`, finite non-Abelian candidate | Original axial S2 differs from the reference's S1. Later full-span S1 nearly reproduces the reference entropies, while narrow-cut results reverse the apparent S1 advantage. T and unique TQFT identity remain unresolved. | Retain the positive result. Distinguish cut width, search domain and physical cycle operations; no universal S1 preference or repeated state solve follows from this comparison. |
| [208-A chiral square spin model](#208-a-chiral-square-spin-model) | `undetermined`, 12–20 spins | Two-cut S2 is the appropriate retained route to pair with the paper. Similar unitarity defects conceal a substantial matrix distance; the candidate doublet remains split and locally distinguishable. | Keep low-space and local-distinction qualification ahead of a stronger modular interpretation. Do not infer a conventional phase from finite nematicity or replace the missing evidence with ES counting. |
| [210 constrained spin ring exchange](fullchain-retained-space-comparison-210-2026-10-23.md) | Separate earlier, directed-DMRG and retained-space assessments; no merged judgment flag | Positive finite ED/MES evidence survives the unresolved native 36-site DMRG case. A lower S2 defect is explained by ray-order/anchor reconciliation; earlier conditional spins and finite entropy observations remain. | Reuse qualified representations, preserve physical and method scopes, and retain the native preparation gap without target-directed matrix repair. |

## 206 constrained bosons

The input is the half-flux square-lattice hopping problem with occupations
restricted to 0, 1, 2, fixed filling relative to flux `nu = 1`, and no two-body
interaction. The paper counterpart is its square-lattice Moore–Read example,
not its honeycomb or higher-filling examples. The original coefficient audit
matches the half-flux Gaussian hopping expression to `6.94e-18`; equality of
every published cutoff and boundary convention remains unestablished.
The reference uses S1 and distinguishes further searches in the first MES's
orthogonal complement. Its square entropies are in Table I, PDF p.3, and S is
Supplement Eq.(6), PDF p.7, in
[Zhu, Gong, Haldane and Sheng, inspected 2013 v1](https://arxiv.org/pdf/1308.3878v1)
(published in PRL in 2014).

The original 4 by 4 torus has 16 sites and 8 bosons. Five of six requested pairs
returned, including three ground candidates with width `7.99e-15` and first
exterior separation `0.06818497`. Maximum ground and first-exterior residuals
are `1.48e-8` and `3.13e-8`: larger than the requested tolerance, much smaller
than that separation. This is finite neutral spectral evidence, with partial
coverage retained. Local projected-operator measurements and MES overlaps add
evidence beyond the state count.

| Axial 4 by 4 result | Search protocol | Minimum entropies in nats |
| --- | --- | --- |
| Original numerical study | Full-span S2 | 1.590914, 2.520157, 2.647675 |
| Later retained-state inquiry | Full-span S1 | 2.544928, 2.923797, 3.356857 |
| Reference Table I | S1; first-MES complement distinguished | 2.546, 2.924, 3.357 |

The later entropy triple differs from the printed values by at most `0.0011`
nats. Its third-minus-first-pair-mean contrast is `0.622495`, versus the printed
`0.622`; this is not an independent disk TEE. The continuation's square y rays
use the previously checked gauge-compensated rotation. They are not a new
independent y minimization or the paper's full search protocol.

In the retained displayed conventions, the representatives are approximately:

```text
Original S2                  Later S1
[ .463342  .528688  .677117]  [ .510539  .510482  .706359]
[ .528688  .506743 -.724711]  [ .510482  .465925 -.707966]
[ .677117 -.724711  .051591]  [ .706359 -.707966  .028356]

Reference Eq.(6)             Ising fusion-data comparison
1/1.961 * [1.000 1.025 1.373]  1/2 * [1  1  sqrt(2)]
          [ .929  .920 -1.431]        [1  1 -sqrt(2)]
          [1.392 -1.376 .037]        [sqrt(2) -sqrt(2) 0]
```

Displayed observed entries are rounded; omitted imaginary magnitudes are below
`7.6e-9` for original S2 and `1.4e-9` for later S1. Diagnostics use the full
retained complex matrices. No target fit, unitarization or new basis choice is
applied here. With `u = ||S* S - I||_F` and `S*` denoting the adjoint:

| Representative | u | Distance to displayed ideal | Distance to printed reference |
| --- | ---: | ---: | ---: |
| Original S2 | 0.117979 | 0.090086 | 0.099340 |
| Later S1 | 0.042742 | 0.047943 | 0.046516 |
| Printed reference | 0.049847 | 0.056643 | 0 |

The one-row cut gives the opposite S2/S1 defect ordering, `0.17442/0.25034`.
The original balanced-cut S2 rays have positive tested tangent curvatures;
their difference is not established to be a failed minimization. Tested diagonal
cuts lack a complete discovered MES basis or sufficient transverse width.
Missing T therefore retains its actual physical-route limitation and does not
erase the positive finite non-Abelian evidence. S alone leaves theories with
the same fusion data unresolved.

## 208-A chiral square spin model

The retained input and reference point use spin one half with
`H = sum_NN Si.Sj + 0.5 sum_NNN Si.Sj + 0.5 sum_CCW Si.(Sj x Sk)`, including
both square diagonals and four oriented triangles per plaquette. The retained
tori have 12, 16, 20 tilted and 20 rectangular sites. The reference's paired
S measurement uses 32 sites, S2, an orthogonal-pair parameterization and a
physical C4 rotation for the other cut; see Eqs.(6–7), PDF pp.5–6, in
[Yang, Liu and Wang, inspected 2025 v2](https://arxiv.org/pdf/2401.03434v2)
(published in PRB in 2024). The retained search independently minimizes both
cuts over the full span and preserves their nonorthogonality.

The tilted torus has periods `(4,2),(-2,4)`. Its candidate two-singlet width is
`0.408951`, versus exterior separation `0.868772`. The other shapes have widths
`0.513909`, `0.607237` and `0.617858`; the improvement does not establish a
size trend. Lowest-pair residuals below `6.2e-9` are not the source of those
splittings. Projected local exchange and nematic operators still distinguish
the candidate states; finite nematicity alone neither proves a conventional
phase nor excludes coexistence with intrinsic order.

```text
Retained tilted-20 two-cut S2   Printed reference Eq.(7)
[ .544667  .815325]             .750 * [ .968  .890]
[ .815325 -.611738]                    [ .890 -1.038]

Semion comparison: 1/sqrt(2) * [1 1; 1 -1]
```

The retained imaginary magnitudes omitted from this display are below `5.4e-10`.
Full complex values give:

| Representative | u | Distance to displayed semion ideal | Distance to printed reference |
| --- | ---: | ---: | ---: |
| Retained tilted-20 two-cut S2 | 0.094809 | 0.242703 | 0.323104 |
| Printed 32-site reference | 0.076613 | 0.092689 | 0 |

The separate three-cut defect is `0.342336`; it is not the two-cut reproduction
error. Conditional relative-spin branches remain unresolved, rather than a
uniquely measured T. Finite KP entropy results near `log(sqrt(2))` lack a
plateau. Reference cylinder ES is supplementary literature evidence; its absence
is outside the [first-release standard measurements](../ROADMAP.md#first-release-benchmark-and-publication-boundary).
This receiving does not adopt the historical comparison's suggested ES follow-up
as a required next step. Later 208-A studies remain separately attributed.

## Development disposition and handoff

The actual comparison role chose the method associations and next questions
without a supplied desired matrix or conclusion. Full-chain accepts the
comparison and the finite conclusions above. The following are developer
dispositions; they do not claim that another numerical or proposer turn ran.

| Evidence | Consequential next question | Owner and existing task |
| --- | --- | --- |
| Entropy order, cut width and search constraints change different parts of 206's evidence | Which retained state, cut and search-domain check would discriminate the remaining instability? Reuse qualified states where sufficient; choose any new geometry from the physical uncertainty. | Numerical scientific choice; general MES/cut work [#150](https://github.com/TanTsiChen/autoTQFT/issues/150), [#152](https://github.com/TanTsiChen/autoTQFT/issues/152), [#357](https://github.com/TanTsiChen/autoTQFT/issues/357). |
| 208-A's local distinctions and candidate splitting remain substantial across shapes | Does a better qualified low space or a larger, appropriate geometry change those distinctions while retaining state accuracy? Choose ED, DMRG, retained-state analysis or a justified stop from that evidence. | Numerical low-space/research work [#155](https://github.com/TanTsiChen/autoTQFT/issues/155), [#328](https://github.com/TanTsiChen/autoTQFT/issues/328), [#357](https://github.com/TanTsiChen/autoTQFT/issues/357). |
| S information is stronger than the available spin/T information | If finer identification warrants further work, what physically justified operation and endpoint/cycle correspondence can supply it? | Numerical physical-T capability [#293](https://github.com/TanTsiChen/autoTQFT/issues/293), full-chain comparison of its declared result. |
| Completed comparison differs from the original caller taking an action | Retain these method and uncertainty distinctions when an actual caller decides to continue, reuse, transfer or stop; inspect the resulting action and consequence. | Full-chain [#462](https://github.com/TanTsiChen/autoTQFT/issues/462), [#326](https://github.com/TanTsiChen/autoTQFT/issues/326), [#327](https://github.com/TanTsiChen/autoTQFT/issues/327). |

No model identifier selects an implementation, tolerance or runtime policy.
These fixtures have no initiating lattice proposer to reconstruct. Their
evaluator references stay outside blind numerical inputs; any new numerical
question must carry the physical problem and permitted numerical evidence,
not this target-aware comparison. Actual lattice-originated feedback retains its
own proposal and comparison. The existing distinct-candidate stop control is
[separately received](https://github.com/TanTsiChen/autoTQFT/issues/462#issuecomment-6341069796);
it does not establish consumption of these two studies.

## Source binding and qualification

The original numerical source is `78df19cad96dfa77ab5fd44576c570be4b1357d0`.
The later autonomous retained-state inquiry is separately received at numerical
source `57a91796d3e65835594cff9183deba13480abd1a` in
[#357](https://github.com/TanTsiChen/autoTQFT/issues/357#issuecomment-6337439181).
The actual common comparison source is
`e4abaa6195ecae55afedd83f3cd01360f434fc2d`; its
[numerical co-review](https://github.com/TanTsiChen/autoTQFT/issues/464#issuecomment-6338019062)
checks five delivery bindings, four reference-file hashes and 59 independent
matrix/entropy relations, with maximum difference `1.67e-16`.

The delivered comparison report has SHA-256
`ff846025348e078c31f6146129c3c05657b69d7462def3e58e78b8852613a769`.
Its arithmetic attachment has SHA-256
`43552de64822196abe82ad7b39bc67aeab0a2a2845a49c3a439df2a564c0dee0`.
206's original matrix comes from
`evidence_summary.json:modular.square_4x4.phase_fixed_anchor00`, its continuation
from `scientific_summary.json:axial_comparisons.square_4x4.S1.matrix`, and
208-A's two-cut matrix from `tilt20_modular.json:extraction.two_cut.matrix`.
All three selections are fixed by their physical method and producing study.
The comparison's experimental script corrected an initially ambiguous branch
lookup by checking the complete original matrix; shared diagonal entries did
not suffice. No target-fitted branch selection is accepted.

This receiving reopens the delivered bindings and those arithmetic relations,
then checks the summary, source associations and next dispositions against the
actual report and original assessments. It performs no state solve or new agent
invocation. [#464](https://github.com/TanTsiChen/autoTQFT/issues/464) retains
review of this downstream receiving; actual caller consequences and
[#136](https://github.com/TanTsiChen/autoTQFT/issues/136) release acceptance remain
separate. A completed finite inquiry does not promote unresolved original 208-A
to a passed positive benchmark.
