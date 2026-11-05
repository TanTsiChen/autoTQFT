# Selected fermion-punctured torus S

This finite continuation of #647 extends the #658 mathematical producer. It
does not implement #648 consumer integration, extension search, higher genus,
an absolute central-charge lift, or microscopic phase identification.

## Formula and coordinate bridge

Use a separately verified and qualified unitary modular extension, its positive
ribbon dimensions `d`, twists `theta`, total dimension `D`, and Gauss anomaly
`xi`. The chosen invertible fermion is `f`. The existing entry checks the full
parent centralizer and minimal extension dimension.

For every fixed simple `b`, the odd RR state uses the actual one-dimensional
splitting coordinate `Hom(b,f tensor b)`. Let `a` be another fixed simple. Closing
the `x` strand in the associator gives the transverse Wilson action

```text
W_x[a,b] = sum_{mu=1}^{N[b,x,a]} F[f,b,x,a,b,a][1,mu,mu,1].
K = (1/D) sum_x d[x] theta[x] W_x.
S_odd = T_odd^(-1) K T_odd^(-1),   T_odd[b,b] = theta[b].
```

In the repository convention, left splitting tree `i` equals
`sum_j right_tree[j] F[i,j]`; this is not a column-vector change in the opposite
direction. The closed diagram traces the existing trees
`a -> ((f b) x)` and `a -> (f (b x))`. Both surviving multiplicity indices must
be traced; keeping only one would change the operator. Normalized unit
associators are implicit as in the complete verifier.

The [Wilson-loop source](../SCIENTIFIC_REFERENCES.md#delmastro_gaiotto_gomis_punctured_torusarxiv_2101_02218v2)
and [boundary mapping-class source](../SCIENTIFIC_REFERENCES.md#babakhani_bonderson_boundary_mcgarxiv_2210_14943v2)
are used together. A positive Kirby loop is `xi S T^-1 S^-1`; the unframed
mapping-class relation makes this `T S T`. This fixes the scalar normalization,
not just the projective class. No ordinary-S submatrix supplies the odd action.

As an orientation check, a vacuum puncture would replace the trace by
`N[b,x,a]`. Frobenius reciprocity and invariance of `d,theta` under duality give
exactly the repository's ordinary ribbon-S formula using `N[dual(a),b,x]`.

Under a general fusion-basis change, the internal `b tensor x -> a` matrix
cancels inside the trace. If `g_b` rescales `Hom(b,f tensor b)`, the resulting
map transforms as `S'[a,b] = g_b/g_a S[a,b]`. In particular this is the
splitting-vertex basis, not its dual fusion basis. The report names those coordinates;
it does not assert that a nonorthonormal input gauge has a Euclidean-unitary S.

## Acceptance and boundaries

The native producer checks `S_odd^4 = -I` and
`(S_odd T_odd)^3 = xi S_odd^2` exactly. These replay the derived map; they are
not a replacement for complete category verification or the formula's
mathematical premises. A failed replay returns an unresolved odd block while
preserving the other sectors. No state is silently discarded.

Only existing theory owners change: `SpinTorus`, its native caller, the ordinary
modular arithmetic in `Verify`, tests and the public operation's description.
All original category/property evidence remains read-only. The new contraction
reads existing F once per contributing channel and stores only the final fixed-vortex matrix, not a second table of
Wilson matrices or new certificate framework.

## Whole-path arithmetic prerequisite (#663)

The actual Ising × Fibonacci receiving control exposed an upstream bottleneck:
ordinary modular relations exhausted both 180-second and 600-second allowances,
before the new punctured operation. Complete category verification succeeded;
the timeouts remained operational nonresults. Native sampling located repeated
algebraic polynomial factorization in QQbar matrix multiply-add operations.

`Verify.derive_modular_data_v2` now reuses its existing coefficient-image owner.
Every original S entry, twist, anomaly, vacuum-row value and needed conjugate
is checked against its exact embedded image. The same matrix relations and
complete fusion-character equations then run in that field; original public
QQbar values and the remaining mathematical predicates are unchanged. No
third-party patch, second field backend or production timeout change is added.
The analogous fermion-orbit helper continues to accept QQbar matrices; the
fusion-character contraction is field-generic rather than duplicating it.

The complete Ising × Fibonacci test subsequently passed in 92.4 seconds,
including construction, complete proofs, original-proof receiving, all spin
maps and comparison with the independently known product S. The selected
qualification was again given its original 180-second test allowance. This is
not an isolated-kernel speedup claim or a general high-rank performance bound.
The separate [issue #663](https://github.com/TanTsiChen/autoTQFT/issues/663)
tracks this concrete prerequisite and its affected consumers.

## Separate receiving under #648

The public entry and original-proof association are unchanged. The new output
is the previously unresolved odd RR S block, plus its exact splitting-channel
coordinate and replay checks. Receiving must preserve per-block status, parity,
source/target sectors and rows/columns; `evaluated` alone is not a complete-map
claim. A raw nonorthonormal odd basis is not a Euclidean orthonormal basis, and
two different gauges cannot be compared entrywise without a justified map.
The existing compatible-F Gram convention is inverse-transpose to the
splitting-basis Gram; it must not be mistaken for an odd-state Gram matrix.
Neither ordinary extension S nor the parent's reduced S/T² replaces these
sector maps. Failed odd replay leaves the even data and state counts available.

This report is a producer handoff, not downstream acceptance. Full-chain owns
the actual resource, comparison and cold-feedback consumers; theory supplies
semantic co-review when that independent receiving increment is ready.

## Validation status

Final focused validation passes without skips:

- `autotqft.verification.spin_test`: 14 tests, 502.6 seconds. Original proofs,
  non-split SU(2)6, multi-state product S, complex nonorthonormal gauges,
  opposite chirality/indicator, exact association, adverse inputs and read-only
  evidence all pass.
- `autotqft.verification.qualification_test`: 16 tests, 398.3 seconds. Ordinary
  qualification, cold CLI, nonunitary/fermionic distinctions and metric reuse
  remain correct.
- `prototype/jl/tqft_qualification_test.jl`: 156 assertions, including the
  multiplicity trace, independent low-degree QQbar relation replays,
  incorrect dimensions and unavailable-observer controls.
- `prototype/jl/unitary_witness_test.jl`: 169 assertions; the existing supplied
  metric/ribbon consumer of the same modular arithmetic remains correct.
- `scripts/prepush_suites.sh`, scientific-reference/lifecycle checks and
  `git diff --check`: pass. No full release suite was requested or run.

The multiplicity-two partial-trace control is deliberately synthetic arithmetic,
not a new complete modular category. Complete genuine-multiplicity coverage
in the qualification suite uses the existing A4 category; its braiding is
degenerate, so it does not establish a multiplicity-two modular-extension
end-to-end result. Exact Ising, opposite chirality/indicator, product examples
and the existing non-split SU(2)6 extension test the positive punctured maps.
No extension search, higher-genus, live-agent, microscopic phase or downstream
acceptance is implied. The subsequent independent review and finite closeout
are recorded below.

## Merged qualification and scope closeout — 2026-11-05

PR #664 is merged at `6d7d342a7358715e01a99abf4da4b88fb78bd4d0`.
The merged tree equals reviewed `943df5ef4`; both independent reviews report no
actionable defects. The [first review](https://github.com/TanTsiChen/autoTQFT/pull/664#pullrequestreview-5780163584)
independently reran the 30 focused Python tests and 325 native assertions above,
plus 90 direct arithmetic controls. The second reviewed the same whole diff,
reran the focused suites and added base/head and adverse comparisons. These
overlapping runs are not added together as distinct coverage or a second
independent category verifier. This report-only reconciliation reuses their
unchanged mathematical qualification.

The five theory-owned requirements of [#647](https://github.com/TanTsiChen/autoTQFT/issues/647)
are received at this finite scope:

| Requirement | Delivered scope and evidence |
| --- | --- |
| Authenticate the selected refinement | Two original complete N/F/R proofs, every parent coordinate under a supplied same-basis embedding, qualified unitary modular extension, distinguished fermion, full centralizer and minimal dimension. Changed symbols, incomplete images and guessed gauge changes are refused. |
| Spin-sector maps and dimensions | All four genus-one sectors, even/odd dimensions, source/target-changing S/T and fixed-vortex odd RR S. Raw splitting coordinates, exact replay checks and per-block unresolved states are retained. |
| Central-charge meaning | The selected extension's exact congruence modulo eight and its framing/anomaly convention; absolute central charge stays absent. A separately supplied physical lift or invertible-phase assertion remains independent consumer evidence, not an inferred output or a new argument to this operation. |
| TEE applicability | The existing conditional vacuum-disk entropy and normalization of the parent. Already available parent quantities do not require selecting an extension. |
| Nontrivial and adverse qualification | Original toric, Ising, non-self-dual, multi-state product and non-split PSU(2)6 consumers, complex nonorthonormal gauges, wrong association/fermion and failed-map controls. Synthetic multiplicity trace coverage is not a complete genuine-multiplicity modular-extension E2E. |

This concludes #647's selected **unitary genus-one producer**, not every
possible fermionic refinement. Earlier comments listing higher genus as
remaining mathematics do not establish a qualified implementation or expand
this finite delivery. Higher-genus calculations, nonunitary spin refinement,
extension/gauge discovery and independently supplied absolute-charge data
retain their limitations; implementing them needs a concrete selected use and
its own scope. No missing required consumer is waived: #648 remains open for
resource preparation, comparison and cold-feedback receiving, with theory
semantic co-review. Entanglement spectra remain outside this batch.

The separately reproduced exact modular-replay performance defect #663 is
closed by the same reviewed implementation and actual Ising × Fibonacci
consumer. Its completion is not a universal arithmetic performance claim.
The agreed theory reconstruction remains closed. Further high-rank/
genuine-multiplicity work is selected by a demonstrated capability need or
research uncertainty, not by automatically extending this punctured-torus case.
