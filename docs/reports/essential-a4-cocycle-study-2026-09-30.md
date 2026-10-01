# A complete twisted A4 double beyond cyclic inflation

On source **`ac07c279`**, the existing confined-method chain constructs and
verifies one complete **rank-14/maximum-multiplicity-2 N/F/R** category:
**497 N, 62,317 F and 539 R**. Its fusion ring differs from all three retained
cyclic-inflation A4 doubles. This is a new internally retained presentation
outside the current fixed constructor's parameter range, **not a claim of a
new mathematical category** or a classification result.

The study is scripted, not a live-model or source-blind experiment. Actual
programs, reports, failures, full proof, retained result and controls remain at
`WORK/theory-a4-essential.T4Vp3RjB`. No trusted implementation, acceptance
predicate, constructor family, schema or orchestration layer changes.

## Selected question and mathematical construction

The current twisted-double constructor uses inflation from a cyclic quotient.
For A4, that is A4/V4 = C3. The selected question is whether the existing
research tools can construct complete exact data for a cocycle nontrivial on
V4, without adding another fixed-family production path. This was selected
against automatic larger-HI/full-center continuation and another repository
census. It is an exact-data execution question in an established construction,
not an unresolved existence or general classification problem.

Identify V4 with F2 squared and write A4 = V4 semidirect C3. Let T be the
order-three action obtained from the actual permutation multiplication table.
For binary vectors u, v, w, use

```text
B(u,v,w) = sum(j=0..2) (T^j u)_0 (T^j v)_1 (T^j w)_1 mod 2
omega((u,a),(v,b),(w,c)) = (-1)^B(u,T^a v,T^(a+b) w).
```

The finite source checks every normalization entry and all **20,736** cocycle
equalities. Each nonidentity involution t in V4 has omega(t,t,t) = -1. For
every normalized U(1)-valued two-cochain beta, its coboundary at (t,t,t) is
beta(t,1)/beta(1,t) = 1. Thus each C2 restriction is nontrivial, excluding
inflation from A4/V4 even up to coboundary. This does not classify H3(A4,U(1))
or establish equivalence or inequivalence of arbitrary centers.

The twisted multiplication, tensor action, associator and braiding follow
[Mason–Ng, section 2, equations (4)–(12)](https://arxiv.org/html/math/0002246v1).
The source checks all **62,208** finite DPR identities. It selects the original
untwisted D(A4) graded modules through the authorized `representation_data`
input, trivializes the selected stabilizer multipliers with fourth-root phases,
and checks all **1,728** transported phase identities and every actual module
law and grading. No missing group representation is silently reconstructed.

Exact character orthogonality, Reynolds intertwiners and every complete binary
decomposition determine the fusion bases over Q(sqrt(3),i). The existing
`exact_algebraic` and `tensor_basis.recouple` helpers supply arithmetic and full
vector recoupling; no cyclic-vector shortcut is assumed. The method returns
the complete spec and its graded splitting-basis input. These are untrusted
outputs: ordinary verification independently binds all supplied F/R coordinates
and checks every premise of its qualified basis route. The result is **PROVED**,
with global identity still `not_computed` and feedback
`complete_verified_identity_unresolved`.

## Independent, adverse and consumer evidence

A separate integer/permutation checker imports neither the generated method,
SymPy, the constructor nor the verifier. It checks 432 normalization entries,
all 20,736 cocycle equations, 3,456 transgression entries, all 1,728 phase
equations and the three nontrivial C2 restrictions. A changed cocycle fails
50 equations; a changed module phase fails 31. This independently checks the
finite source premises, not a second implementation of full category coherence.

An independent calculation of duality from the four original complete N
tables gives:

| Original complete category | Self-dual simples | Dual pairs |
| --- | ---: | ---: |
| This essential sign twist | 2 | 6 |
| Untwisted D(A4) | 6 | 4 |
| Cyclic-inflation power 1 | 6 | 4 |
| Cyclic-inflation power 2 | 6 | 4 |

Unit-preserving fusion-ring isomorphisms preserve these cycle counts. Therefore
the new fusion ring differs from each of those three retained rings; no gauge
search or inference from different cocycle encodings is needed.

The ordinary **braided** C7 comparison with the original untwisted proof also
returns **DISTINCT**, using `EXACT_SELF_BRAIDING_TRACE_EXCLUSION`. This is a
separate exact obstruction on that pair. It is not a formal fusion-profile
pair receipt for all three comparisons, a global identity or novelty result.

Discriminating full-input controls preserve their distinct meanings:

- Removing one required zero F coordinate gives **INPUT_INCOMPLETE**.
- Changing the selected invertible self-unit R entry from 1 to 2 gives
  **DISPROVED** on that altered presentation.
- The deliberately corrupted source cocycle fails inside the method before
  creating a category; it is an **implementation_failure**, not nonexistence.

Actual task preparation and Worker reads preserve the complete category,
including a multiplicity-two R block and a normalized unit F block. They call
no backend or current-source reconstruction. Final read-only reopening covers
both positive closures, both negative proofs, the original comparison,
method/report history and all three original reference categories. After source
cleanup, **78 original files /61,938,402 bytes** remain unchanged; writes,
backend launches and current-source lookup are prohibited during that check.
This is sender consumer qualification, not independent full-chain acceptance.

## Costs and retained unsuccessful calls

| Measured scope | Seconds | Memory |
| --- | ---: | ---: |
| Confined complete Python construction | 59.003 | 114,606,080 B sampled RSS |
| Ordinary complete verification and retention | 42.650 | Included in whole process below |
| Whole selection, construction and validation process | 106.05 | 2,645,606,400 B maximum RSS |
| C7 braided comparison, requested 120 seconds | 27.014 | Included in qualification process below |
| Missing-F / changed-R checks | 23.925 /38.941 | Included in qualification process below |
| Actual downstream consumer | 1.027 | Included in qualification process below |
| Whole comparison, adverse and consumer process | 92.73 | 2,640,986,112 B maximum RSS |
| Independent finite-source process | 0.08 | 19,628,032 B maximum RSS |
| Independent four-original duality process | 2.02 | 291,569,664 B maximum RSS |
| Final original read after cleanup | 4.69 | 391,839,744 B maximum RSS |

All measured processes have zero swaps. Construction and qualification explicitly
use one thread. The preliminary source-only pilot inherited a four-thread
ceiling; its Python calculation is serial. Its deliberately corrupted and
valid source invocations take 0.935 and 1.105 seconds. The combined pilot process
takes 8.72 seconds /730,251,264 B maximum RSS. These are full-path feasibility
measurements, not a controlled speedup comparison or a general cost bound.

Two driver mistakes remain visible rather than being rewritten as successes:

1. After the successful source report, the first driver supplied a full
   experiment path to `report_reference`, which takes its short `reference`.
   The process exits with failure; its finally-written `study-result.json`
   still says `RUNNING`, so that field is not liveness evidence. A fresh worker
   reads the original source using the existing short-reference contract and
   constructs the complete candidate without rerunning or erasing those attempts.
2. The first comparison requested a fusion profile for complete N/F/R parents.
   The public boundary requires matching profiles and refuses that request as
   `unresolved`, stage `parents`, in 0.290 seconds. The driver expectation was
   wrong; the process takes 2.64 seconds /361,512,960 B and exits with failure.
   A fresh correctly scoped braided comparison succeeds on the same original
   proofs. No acceptance rule is weakened and no R data are silently dropped.

The operator guidance now distinguishes short report reading from full-path
authorized file selection. No alias or compatibility parser is introduced.

## Retention, receiving and next boundary

The owned 93 MiB clean frozen checkout is removed only after terminal,
process and open-file checks. Its source remains recoverable at `ac07c279`.
The owned compute and passive observer are closed. About **42 MiB** remain:
the actual method programs/helpers, reports and failures; ordinary complete
proof at `worker-02/verification/0001`; retained result at
`worker-02/validations/0001`; comparison at `comparison-nfr`; discriminating
proofs at `missing-zero-F` and `wrong-R`; and scripts, logs and summaries.
Original parent databases and proofs are referenced in place, not copied into
a new staging database. The negative artifacts retain their negative scope.

Receive this as a scientific-record batch with its original proof, method,
finite premises, scoped distinctions and consumer evidence. Do not infer
physical qualification, ribbon/modular structure, a globally novel category,
live-model superiority or independently accepted code from this record.
Existing code delivery and this study's receiving are separate, as recorded in
the [receiving packet](theory-receiving-closeout-2026-09-29.md).

Record closeout checks pass for 261 local link targets, the 81 registered
scientific dependencies, lifecycle and ledger consistency, 20 privacy controls,
the affected-file scan and the intended diff. All 14 pre-existing remaining
duties and prior completed checkpoint entries are preserved. The complete new
scientific input and adverse cases are actually verified; the unchanged
production implementation's full G0/G1 is not rerun for this record-only delta.

Conclude the selected question: existing reusable tools suffice beyond the
fixed constructor range. Do not automatically launch all cocycles, larger
groups, classification or another timing run. The executable inventory remains
**452 files /216,192 lines**; the whole-repository P1-R structural/scale gap and
all existing release/receiving duties remain open. This study adds no production
implementation and does not claim that P1-A/P1-R or M3 is complete.

## Electric-subcategory obstruction — 2026-09-30

On source **`2a341532`**, a subsequent finite structural study answers whether
the essential twist can retain an electric-moving symmetry like the
[proved untwisted partial Fourier map](method-development-loop-2026-09-17.md#partial-fourier-symmetry-outside-the-electric-stabilizer--2026-09-29).
**Every tensor autoequivalence of this particular twisted category preserves
its electric subcategory.** In particular, no braided autoequivalence moves
it. This is stronger than failure of the previously selected object map, but
does not classify the stabilizer or exclude nontrivial identity-label
tensorators. No new category is produced.

The question was selected over larger cocycle/group parameters and further
local kernel optimization. Both complete rank-14/max-2 parents and the original
untwisted C7 witness are available; an intrinsic fusion invariant gives a
shorter complete argument than matrix gauge search. The untwisted classification
in [Nikshych–Riepel, section 8.3](https://arxiv.org/pdf/1309.5026v1) is context
only: that paper's stated setting in section 4 is the cohomologically trivial
case, so its D12 conclusion is not transferred to this twist.

### Exact argument and checks

Let I be the invertible simples and S the self-dual simples. A tensor
autoequivalence permutes simples, preserves the unit and all N coefficients,
and therefore preserves I and S. For the twisted parent, the actual stored
data give:

```text
I = {0:1, 0:1p, 0:1pp}
S = {0:1, 0:3}
electric simples = I union S.
```

The electric set is identified from **identity-valued recorded grades**, not
the spelling of those labels, and is checked closed under fusion and duality.
Thus every based-ring automorphism preserves that set, which proves the
claimed necessary restriction on tensor autoequivalences. For the untwisted
control, S additionally contains `3:0, 3:1, 3:2, 3:3`, and I union S is not the
electric set. Its original fully checked Fourier map really does move that
subcategory; the criterion does not falsely rule it out.

The confined method checks all **2,744** N equations of the old permutation
on both original tables. All hold on the untwisted parent; **78 fail** on the
twist. One explicit obstruction is
`N[0:3,0:3,0:1]=1` versus `N[3:0,3:0,0:1]=0`.
This is an exact obstruction, not a timeout or an incomplete gauge search.

A separate mathematical check uses neither the generated method, constructor
nor symbolic arithmetic. It builds dense integer fusion matrices and finds invertible
objects by their permutation action, independently agreeing with the
method's dual-product test. It checks **392** dimension equations, unit-channel
duality, electric closure, the full old permutation and its 78 new failures.
It binds complete original N/F/R and the graded basis to the original positive
proofs, and reads the previously checked C7 witness without recomputation.
The argument uses N invariance; no new F/R validity proof is needed.

Controls cover all three experiment outcomes:

- Original inputs return the scoped report.
- Removing a required dual coefficient from a local analysis copy causes
  `implementation_failure`, not a negative category claim.
- Arbitrary relabelling and a full explicit-zero N encoding preserve the
  report's mathematical content. Both falsely enlarging and shrinking the
  electric set fail the independent intrinsic-set certificate.

Actual method feedback and a separate public `read_method` consumer preserve
two untrusted reports and one implementation failure. No candidate,
validation or fresh comparison record is created. The structural conclusion
rests on the reviewed invariant argument and independent arithmetic, not report
export or inherited method authority.

### Cost, retained failure and closeout

The three confined calls take **0.138 /0.132 /0.122 s**. The whole initial
driver takes **2.34 s /408,190,976 B maximum RSS**, with zero swaps. All calls
complete, but its last bookkeeping assertion indexes an absent optional
`matrix_comparisons` field and raises `KeyError`; its original log and
`UNRESOLVED` driver summary remain unchanged. The separate follow-through
correctly treats the absence as no comparison and reads the existing outputs;
it does not rerun or erase an experiment.

The independent mathematics and public-reader follow-through pass in
**1.88 s /381,485,056 B maximum RSS**, zero swaps. Writes, backend execution
and current-source/helper lookup are prohibited throughout; **53 retained
input/report files /19,363,333 bytes** remain unchanged. This is a complete
small-workload cost, not a benchmark speedup or a universal cost bound.

`WORK/theory-twist-symmetry.91Q6aKt4` retains **176 KiB** of actual program,
frozen method/helper, reports, failed/successful logs and independent checks.
Original parent proofs, data and the Fourier witness are referenced in place.
No checkout, environment or input-DB copy was made, no long worker/observer
remains, and runtime input staging is disposed by the existing executor.
The trusted implementation and executable census are unchanged. The full
G0/G1 qualification of `0302fd3d` is reused for this record-only increment.

Receive this as a scoped scientific relation between the original parents,
not a code change, full twisted-symmetry classification, global identity,
novelty or physical qualification. Independent receiving remains separate.
Conclude the electric-moving obstruction question; neither all cocycles nor
the remaining stabilizer becomes a new first-release prerequisite. Existing
P1-A/P1-R structural, receiving and release obligations remain open.

## Coherent outer action on the actual pointed source — 2026-09-30

On tool source **`93796db6`**, the selected S4 transposition does admit a
coherent C2 tensor action on **the actual Vec(A4, omega) source** of the
complete rank-14/max-2 parent. An explicit normalized tensorator and
square-to-identity map use fourth roots of unity. This is a source-level
structure result, not a new category, a complete original-gauge matrix action
on its center, a full autoequivalence classification or physical symmetry.

The question addresses a missing premise outside the public gauging
constructor's untwisted/cyclic-inflation cases. It was selected against a
larger HI/full-center calculation and another structural census. Establishing
this finite premise is useful before investing in a larger construction;
the latter is not made an automatic next task or release prerequisite.

### Conventions, complete equations and exact witness

Let phi be conjugation by `(0 1)` in S4, restricted to the recorded A4
permutations. Let `T(g)=phi(g)`, with tensorator
`beta(g,h): T(g) tensor T(h) -> T(gh)` and `eta(g): T^2(g) -> g`.
Both are normalized at the unit. The conventions follow
[EGNO's 2009 lecture notes, section 1.7, equations (1.7.1)–(1.7.3) and Remark 1.7.2](https://math.mit.edu/~etingof/tenscat.pdf).
The C2 action uses the monoidal-functor definition in
[GNN, section 2.4](https://arxiv.org/pdf/0905.3117v1).
Bindings: `scientific-ref:EGNO_monoidal_group_action@tensor_categories_2015_definitions_2_4_8_2_7_1`
and `scientific-ref:Gelaki_Naidu_Nikshych_relative_center@arxiv_0905_3117v1`.

The checked equations, with the original multiplicative associator omega, are

```text
omega(g,h,k) beta(gh,k) beta(g,h)
    = beta(g,hk) beta(h,k) omega(phi(g),phi(h),phi(k))
eta(g) eta(h) = eta(gh) beta(g,h) beta(phi(g),phi(h))
eta(phi(g)) = eta(g).
```

There are **132 normalized scalar unknowns** and **1,884 equations**:
1,728 tensor diagrams, 144 square-map equations and 12 C2 coherence equations.
All are checked, including entries involving the unit. All 20,736 original
cocycle equations are also checked. The source's group table, unit and all
**1,728 associator values** exactly match the graded associator supplied to
the original complete positive proof. This does not infer a source from a
family name, repeat a parent proof or promote unverified auxiliary data.

The method first tries sign phases. Its exact GF(2) solve finds no solution
in that restricted search and then returns a fourth-root witness. For the
integer equation `A x = 2 b mod 4`, a binary kernel basis K gives
`x = K z + 2 y`; the remaining equation is
`(A K / 2) z + A y = b mod 2`. The kernel spans all parity choices, rather
than choosing one arbitrary lift. SymPy supplies the exact finite-field
linear algebra; this is confined experimental code, not a new trusted solver.
A root-restricted failure would remain unresolved for general U(1) phases.
The scientific positive conclusion instead rests on checking the returned
explicit phases, independently of the solving route.

### Independent and adverse checks

A separate checker imports neither the generated program, SymPy, a constructor
nor a verifier. It composes actual permutations and multiplies exact integer
pairs in Z[i], rather than reusing the additive matrix equations. For each
positive case it checks all **1,728 tensor diagrams**, all **576 monoidality
diagrams** of the four C2 composition maps, and all **96 action-associativity
diagrams**, plus group action and unit conditions. Both the transposition and
identity controls pass. Enumerating all 12 inner conjugations confirms that
the selected group automorphism is outer; this does not classify center actions.

| Altered witness | Tensor-diagram failures | Composition-naturality failures | Action-associativity failures |
| --- | ---: | ---: | ---: |
| One changed tensorator entry | 40 | 2 | 0 |
| One changed square-map entry | 0 | 31 | 2 |
| All tensorator entries replaced by 1 | 662 | 31 | 0 |

In particular, checking only the tensor functor would miss the deliberately
incorrect C2 square map. Conversely, a bare group automorphism is not a valid
identity-tensorator shortcut for this stored cocycle.

The existing confined method returns two untrusted reports and two deliberate
implementation failures. Public `read_method` preserves those results and
the exact source data. Original category export preserves all 497 N /62,317 F
/539 R and unresolved identity. No candidate, validation or C7 comparison is
created; a saved report is not a new acceptance authority.

### Cost and closeout

The four confined invocations take **0.875 /0.764 /0.820 /0.819 s**. The
whole initial driver takes **4.29 s /207,126,528 B maximum RSS**. Its final
bookkeeping assertion incorrectly assumes the optional `matrix_comparisons`
ledger key exists and fails after all four calls complete. That original
script, log and `UNRESOLVED` summary remain; the follow-through reads the
existing results without rerunning them. This is a driver error, not a
mathematical or backend nonresult.

The independent five-case checker passes in **0.05 s /19,922,944 B maximum
RSS**. Separate public/original reads pass in **1.26 s /217,743,360 B** with
writes, backend execution and current-source/helper lookup prohibited.
All **47 input/report files /25,883,412 bytes** remain unchanged. Measured
processes have zero swaps; these are complete small-workload costs, not a
controlled speedup or a general bound.

`WORK/theory-a4-action.mM64Rrda` retains about **180 KiB** of actual program,
method/helper, reports, independent checks and logs. Original complete DBs and
source reports are referenced in place. No checkout or environment copy,
production change, additional framework, long-lived worker or watcher was
created; the existing executor disposes temporary input staging. Reuse the
unchanged production G0/G1 qualification at `d2abec0d` for this record-only
increment. The executable census remains 452 files /216,380 lines.

Receive this original scientific record separately from code acceptance.
Conclude the selected source-action question. Original-gauge center transport
or a broader gauging construction requires its own value/dependency decision,
complete evidence and consumer qualification; neither is silently delivered
here. All whole-repository P1-A/P1-R and release/receiving duties remain open.
