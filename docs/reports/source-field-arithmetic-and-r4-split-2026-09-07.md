# Exact source arithmetic and the R4 split boundary

## Scope and implementation

The selected symmetry increment changes coefficient representation, not the
source equations, search allocation or category-validity boundary. It edits
five existing Julia implementation/test files; no executable owner, schema,
backend or resume format is added. The complete residual formula has one owner
in `CyclicNearGroupCuntzCategory.jl`; field construction reuses
`CoefficientFields.jl`. The strict artifact loader and complete source-orbit
checker accept opt-in `coefficient_arithmetic=:relative_field`. QQBar remains
the default. The compiler reuses only the field constructed in that invocation.

For a field presented as `K = Q[t]/p`, the selected exact root must satisfy
`p(root)=0` and have minimal-polynomial degree `degree(K)`. This proves the
induced map into QQBar is injective. Every input coordinate must belong to K
and map exactly to its original value. Actual conjugates are mapped separately;
the conjugation equation under test does not supply its own inputs. The base
premises establish the nonzero denominators. Consequently addition,
multiplication and the required inverses commute with the embedding, and each
field residual is zero exactly when its original QQBar residual is zero.

Both paths traverse all `1 + 3n + n^2` equations with the same addresses. The
positive validator checks the full denominator; a negative can fail on its
first nonzero residual. Mapping/implementation failure is not a proof of
category nonexistence. This representation differential is not an independent
algorithmic assurance claim. Complete F construction and qualified pentagon
verification remain separate obligations; fusion N/F does not imply R.

## Executed controls and first measured target

Evidence is retained under work key `source-field-yPI8qi`, with separate
pre-change, qualified and final source snapshots based on local `0d5891c5`.
The snapshots preserve the dirty-tree implementation; the base commit alone
does not identify these changes. No completed database was rewritten.

| Boundary | Result |
| --- | --- |
| Pre-change baseline | 12 valid/invalid inputs, all 200 residuals and three complete N/F specifications retained; 24.24 s. |
| Pre/post arithmetic differential | Every residual value/address and all three full specifications agree for both QQBar and field arithmetic; 65.60 s. |
| Artifact and rho controls | Initial 281 assertions pass, including wrong coordinates/embedding, noninjective quotient, malformed input, exactly-once source checking, actual constructor CLI and inert failed observers; 117.72 s. |
| Complete Cuntz controls | Both Z3 orientations pass, including their complete 263-F-coordinate outputs and 5,346 pentagons each; 64.94 s. |
| Source orbit controls | Same canonical tuples for equivalent, distinct and renamed inputs; complete source counts and malformed/observer controls pass; 30.10 s. |
| Ordinary G0/G1 | PASS in 319.89 s; peak RSS 3,019,210,752 bytes, zero swaps. This is not a release or full scientific census. |

The actual fixed input is the retained P2
`deterministic-sign-1-seed-1-phase/exact-input.json`, not a new model proposal.
The first cold field-orbit call checks all **239 source equations and six
automorphisms**, giving the same complete canonical orbit as its retained
QQBar reference. It takes 137.334 s including process startup; the source/orbit
operation takes 128.447 s, and the equation loop itself 5.213 s. The old whole
QQBar-orbit record is 3,364.308 s. This is a same-input historical comparison,
not a randomized latency study or a complete-chain speedup claim.

Peak RSS is **3,786,326,016 bytes**, exceeding the unchanged 3-GiB gate by
565,100,544 bytes. There are no swaps or timeout. Therefore the mathematical
differential passes but **performance acceptance fails**. The wrapper returns
failure despite the subsequent ordinary development gate passing. Do not
raise the threshold, start a full cold constructor run from this result, or
mark the previous constructor's 12-GiB failure resolved. Field preparation,
not the five-second equation loop, is now the selected local cost question.

The final same-field coordinate-parent guard passes 282 artifact/rho/source
assertions in 122.39 s. The source-target consumer checks all declared branch
sets at orders 1/3/5/14 in 15.47 s; numerical/exactification consumer controls
pass in 32.29 s. These are affected-proposition tests, not a new version gate.

A second cold run from the final guarded source again checks all 239 equations
and the identical six-member orbit: **137.180 s**, peak RSS **3,808,854,016
bytes**, no swaps or timeout. Its unchanged memory gate also fails. The phase
observations already show RSS 3,712,057,344 bytes at the start of source-image
replay, after field construction; it reaches 3,724,754,944 bytes before the
equation loop. Thus the excess is present before that loop. Julia GC accounting
is not interpreted as resident memory. This narrows the next investigation to
field preparation/representation rather than fewer equations or a larger gate.
Neither cold run reuses partial arithmetic state.

## R4 proof boundary

For a fixed localized ideal I, splitting a factor x gives the disjoint
point-set decomposition into `V(I + <x>)` and the projection of
`V(I + <z*x-1>)`. The latter projection has the unique inverse `z=1/x`.
For each polynomial `p=x^k*q`, division on the nonzero branch has the exact
reverse identity

```text
q = z^k*p - (z*x-1)*(1 + z*x + ... + (z*x)^(k-1))*q.
```

On the zero branch, `p = p|x=0 + x*r` gives the corresponding exact identity.
Neither argument permits dropping the zero branch, inverting every coordinate,
or treating a fixed gauge slice as global enumeration.

Crucially, this is **not** preservation of scheme length: `I=<x^2,y>` has
quotient dimension two, while its zero branch `<x,y>` has dimension one. The
existing R4 completeness path uses `vdim` and separate radical evidence;
adding branch `vdim` values cannot replace that certificate. The bounded
experiment checks both this counterexample and all fixed-system
transformation identities before any full solver comparison.

The actual preflight rebuilds all 5,844 pentagon/gauge equations on 335 F
variables in the **current default gauge**, not the historical cost-aware
direct chart. Existing presolve and complete M1 localization give 5,458
generators. At that boundary every split identity passes, with original
coordinate 21 (compact coordinate 10) dividing 792 equations on the nonzero
branch. The zero branch has 4,667 generators / 13,358 terms; the nonzero
branch has 5,459 / 25,223, against 5,458 / 25,221 before splitting. Smaller
shape on one branch is not a runtime result. Free coordinates are not dropped
from the declared ambient system.

Initial preflight: 14.13 s, peak RSS 1,322,369,024 bytes. Explicit gauge,
kept-variable and proved-unit bindings are retained in `r4-split-bound.json`;
the repeat agrees in 13.67 s, peak RSS 1,316,765,696 bytes. No swaps occur.
This qualifies the split identities at the existing localized boundary, not
a new independent presolve proof, global gauge cover, generic R4 solver,
scheme-length certificate or terminal performance comparison.

## Remaining work

The roadmap owns execution order; these obligations can overlap.

1. Investigate the identified source-field preparation memory cost without
   weakening embedding, conjugation or complete-equation checks.
2. Carry the R4 split through a selected complete fixed-input reconstruction and a
   bounded terminal comparison, with point-set versus multiplicity accounting
   explicit. This does not wait for a successful full symmetry cost run.
3. Contract the shared cohort consumer away from rank-two-private ownership;
   preserve complete F/R, archive, identity and whole-ring recovery controls.
4. Integrate fixed-branch completion in its existing owner and run one full
   cold N/F–verification–identity comparison only after its prerequisites pass.
   Whole-repo contraction, broader R4 completion, Z5 identity and later search
   questions remain open; this arithmetic increment does not close them.

All workers and their read-only watchers for this increment are terminal. No
old R4 task was restarted and no full cold category construction was launched.
