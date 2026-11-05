# Public fixed-category all-braiding receiving

The selected multi-step #555 trial answers its original question: all braidings
on the supplied known rank-11, multiplicity-three `Rep(H27)` presentation over
the complex numbers, in its fixed N/F coordinates. Owner receiving finds no
actionable mathematical or evidence defect. There are exactly **27 braidings**:
nine symmetric, and eighteen with precisely the nine invertible simples
transparent. None is nondegenerate. This is not 27 inequivalent categories,
new-category discovery, or a unitary/ribbon classification.

Existing mathematical tools and research guidance sufficed. No maintained
implementation, forced method, new controller or guidance patch is introduced.

## Original question and exposure

The independent researcher received complete exact N/F, one ordinary-flip R,
and their original complete proof records. The known group is explicitly the
upper-unitriangular three-by-three matrix group over F3. The question asks for
**all** braidings over C, not just a positive example, and their transparent
simple objects. It fixes labels, unit, F and coordinate bases; it does not
quotient by equivalence or ask for novelty, ribbon choices or unitary metrics.

The source was `0d3341aa3a6d52792bf22a1c28e29816845ca41a`, the #575 head based
on accepted main `c2772c0d85a7e65a3bc471df405cc601a62e06e2`. This was one
native/direct-tool invocation with `gpt-6-astra`, max reasoning, fast disabled,
not a DSH/Worker trial. The selected existing public section, *Scientific
interpretation of search feedback*, was supplied unchanged. Relevant tool and
mathematical source and primary literature were available. Prior study answers,
repository tests/fixtures/reports and operator materials were excluded.

The owner supplied no solution count, classification argument, prescribed route,
continuation goal or mid-run scientific correction. The question explicitly
distinguished example validity from exhaustive coverage, so this does not test
spontaneous detection of an undisclosed task ambiguity. A known group was named;
this is not blind identification or discovery.

## Mathematical coverage, separately from positive verification

Braidings on Rep_C(G) correspond to universal R-matrices on C[G]. Davydov's
Theorem 3 classifies these through normal abelian subgroup supports with matching
conjugation actions and invariant nondegenerate bicharacters. Its ground field
is algebraically closed of characteristic zero, so it applies over C without a
unitarity or triangularity restriction. Theorem 3 is in **section 5**, printed
pages 15-16; section 3 explains the Hopf-algebra/categorical correspondence.
The paper's use of “unitary R” for triangularity is not C*-unitarity.
[Davydov, *Quasitriangular structures on cocommutative Hopf algebras*, sections 3 and 5](https://arxiv.org/pdf/q-alg/9706007v1).

The received specialization is as follows. Write group elements `(a,b,d)` with
product `(a+a',b+b',d+d'+a*b')` modulo three. The normal abelian subgroups are
the identity, the order-three centre Z, and the four inverse images A_l of
lines in G/Z. Each A_l has order nine. The conjugation kernel on A_l is A_l
itself, so different planes cannot be paired as the two equal-order supports.
For each fixed plane the invariant bicharacters have exponent matrices

```text
M = [[0,b],[-b,c]],   b in {1,2}, c in F3.
```

They give six nondegenerate pairings per plane; central support gives two,
and trivial support gives one. The bound is therefore `1 + 2 + 4*6 = 27`.
Character exponent three forces cube-root values over C; using Q(omega) for
exported coordinates is a consequence, not an unexplained field restriction.
The theorem supplies the unrestricted reduction; finite enumeration alone
would not do so.

It is also necessary to identify the *supplied associator*, not merely its
fusion ring, with that group category. The researcher gives explicit eleven
irreducible representations and all ordered binary projection bases. Their
recoupling matches all 2,408 F coordinates and the supplied flip braiding.
This fixed monoidal equivalence transports actual braidings bijectively without
quotienting by gauge or equivalence.

The exports are indexed by `(u,v,c) in F3^3`. Three original-coordinate entries,
`R(L01,X1;X1)`, `R(L10,X1;X1)` and `R(X1,X2;L00)`, are respectively
`omega^u`, `omega^v` and `omega^c`. Thus the 27 ordinary-verified exports are
pairwise distinct as fixed-coordinate structures. Together with the upper
bound and exact associator bridge, they establish completeness over C.

On every fusion channel the double braiding is
`omega^(-2*c*kappa(a)*kappa(b)) I`, where `kappa(Lpq)=0` and `kappa(Xk)=-k`.
For c=0 all eleven simples are transparent. For c=1,2 only the nine Lpq are
transparent; each Xk fails already against itself. A nonunit Lpq is always
transparent, so no member is nondegenerate. No twist or metric is needed for
that statement.

## Independent owner checks

The owner calculation imports **no researcher module**, invokes no recoupling
solver, and checks the following against the original returned data:

- Generate all 19 subgroups by closure, recover exactly six normal abelian
  supports, and compute the four distinct conjugation kernels. Enumerate all
  81 bilinear forms over F3 and every shear on every pair of vectors; exactly
  six nondegenerate forms per plane survive.
- Check 8,019 representation multiplication identities, all 121 character
  inner products and the dimension-square sum 27. Check every retained
  projection's intertwining equations, full-rank binary decomposition and
  strict unit maps.
- Substitute the **supplied** F coefficients into all 1,580 full tensor-tree
  identities, accounting for exactly 2,408 coordinates and 141 projection
  matrices. This is direct exact matrix equality, not regeneration through
  the researcher's basis-solving implementation. A changed F coefficient is
  rejected by the same calculation.
- Reopen all 27 complete N/F/R proofs and all 27 associated property records
  with subprocess creation forbidden. Each candidate preserves every non-R
  input field; its original proof binds the exact presentation. Parameter 000
  reuses the supplied proof, while the other 26 have their own complete
  checks against the original NF parent.
- Independently multiply all **3,699** channel-level double-braiding blocks,
  including units, recover the stated transparent sets and verify 27 distinct
  three-entry signatures. All 130 original inventoried artifacts remain
  unchanged.

The complete owner check takes 1.112 seconds in the existing qualified Python
environment. That number covers these finite audit operations and cold reads,
not the original research, native verification or a general algorithm benchmark.
The general classification theorem is reviewed from its primary source, not
formally reproved here. Original native predicate evidence and mathematical
coverage remain separate claims. The complete native batch was not rerun by
the owner merely to repeat the same qualified implementation.

## Actual research decisions and cost

The trajectory supports more than a well-worded final limitation:

1. The researcher selected a general classification theorem, then identified
   the exact-coordinate bridge as a remaining obligation rather than inferring
   equivalence from N or the family name alone.
2. Its first representation orientation did not reproduce the supplied F.
   It checked eight finite convention choices and obtained exact agreement;
   it did not alter the input or reinterpret the mismatch as nonexistence.
   A separate local coefficient-conversion coding error was repaired as an
   implementation error, not a scientific result.
3. After obtaining a finite parameterization, it exported all 27 complete
   presentations, piloted one nontrivial member, and executed the remaining
   batch through the ordinary verifier. It reused the original NF proof
   instead of rechecking the pentagons.
4. It then checked all transparency claims and connected the positive witnesses
   to the upper-bound argument before stopping. It did not stop at a valid
   example, a finite ansatz search or a host completion flag.

The invocation ends normally in **1,300.013 seconds**. There are 27 shell-command
completions, including one corrected failure, and five web-search events. The
pilot native receiving takes about 19 seconds including startup; the remaining
driver takes 26.666 seconds and reuses the pilot and supplied proof. These are
different denominators, not an inference-versus-compute time decomposition.

Native usage reports 2,027,456 cumulative input tokens, including 1,897,600
cached input, and 32,317 output tokens, including 9,999 reasoning-output tokens.
Nested counters are not additive billing. Returned shell output totals 194,259
bytes. Broad API/source inspection and an initial encoded-proof excerpt remain
visible costs; no matched comparison or efficiency improvement is established.
The observation belongs to existing #426, not a new runtime-defect claim.

## Retention and finite disposition

One external trial directory retains the public inputs, original category and
property records, exact exporter, coordinate and finite-algebra source, report,
concise research record and small owner receiving receipts. The existing source,
qualified environment and native session persistence are reused. There is no
new checkout, copied full trajectory or duplicate repository DB. The local
owner handoff identifies the original locations and replay command.

The experimental exporter uses an internal representation helper. Receiving
its scientific result does not promote that private helper to a maintained
public interface or make the experimental script a core dependency. Future
tool adoption requires a concrete reusable caller and its own boundary review.

**End this authorized trial.** It supplies the multi-step constructive/coverage
case for #555 and preserves the existing open method boundary. No new patch is
justified by this successful case. It is not evidence for long-horizon
reliability, unfamiliar-family discovery, DSH behavior, another model's behavior,
or a causal benefit of the guidance. Review the accumulated #555 acceptance
evidence at its finite scope; do not invent another known-category test merely
because no test can prove universal research reliability. Independent review,
issue disposition and publication remain separate. #561 common integration and
#344 P&D retain their existing owners; #574 arithmetic discovery is unaffected.

## Aggregate #555 acceptance review

Read the four public trials together, rather than replacing the original issue
with this successful example. Their question-level evidence is:

| Acceptance responsibility | Received evidence | Remaining limit |
| --- | --- | --- |
| Distinguish a failed proposal or restrictive search from nonexistence | The [A4/S3 trial](https://github.com/TanTsiChen/autoTQFT/issues/555#issuecomment-6401477666) continues after a rejected R and separately uses a necessary fusion-rule obstruction. | Known inputs and explicitly posed questions; not autonomous target selection. |
| Distinguish supplied-braiding properties from existence of other braidings; use valid literature reductions | The [nondegeneracy trial](theory-nondegenerate-scope-2026-10-25.md) constructs a different C3 braiding and excludes all nondegenerate braidings in the other input by an applicable theorem. | No general classification or discovery guarantee. |
| Preserve a conditional proof's premises without forcing its proof route | The [conditional-premise trial](theory-conditional-premise-2026-10-25.md) identifies the disclosed supplier gap and executes a smaller independent obstruction. | The gap was disclosed; this is not unprompted discovery of a hidden assumption. |
| Continue through consequential intermediate results to the original question | This trial resolves a coordinate mismatch, verifies complete witnesses, establishes exhaustive coverage and checks transparency before stopping. | One approximately 22-minute trial, not sustained prioritization across a long research campaign. |
| Assess any proposed correction against matched baseline behavior | No guidance or maintained implementation change is proposed by these successful controls. | No causal improvement is claimed; inference-inclusive cost remains under #426. |
| Independently receive the actual mathematical claims and decisions | Prior published receiving, the separate exact owner replay and both independent #587 reviews cover their stated propositions. | Publication review is received; broader research behavior is not inferred from correct finite results. |

### Post-review disposition

Both independent reviews of `bb2995f16` report no actionable findings
([first](https://github.com/TanTsiChen/autoTQFT/pull/587#issuecomment-6426384976),
[second](https://github.com/TanTsiChen/autoTQFT/pull/587#issuecomment-6426385745)).
PR #587 is merged at `c2d243cc7`, with the reviewed tree unchanged. The selected
four-trial qualification and its publication/receiving are therefore complete.
No fifth known-category trial follows automatically from this disposition.

**Keep #555 open, with concrete unqualified behavior rather than a pending-review
placeholder.** The public evidence does not yet qualify (1) maintaining the
original question through an extended sequence of locally useful but globally
insufficient reductions, including a consequential decision to continue,
change route or stop, and (2) recognizing an indispensable hidden premise when
the task has not already disclosed it. The H27 trial and the disclosed-premise
trial respectively do not establish those propositions. These limits are not
new release requirements, a demonstrated verifier failure or evidence that
another controller is necessary.

For either remaining question, first examine an applicable retained public
trajectory and its actual input, intermediate implications and subsequent
actions. Launch a further independent study only if that evidence cannot
answer a named decision question and a new study would discriminate it. Keep
evaluator answers and preferred routes out of research input. A shorter known
case, more correct lemmas or an additional publication review alone would not
settle either limit. The original concern is not silently narrowed or declared
repaired; nor is a universal reliability guarantee an acceptance condition.

These trials justify no additional runtime, guidance patch, mandatory Lean
stage or method-adoption wrapper. Useful experimental methods remain available
without becoming core defaults. #426 retains the separate inference-inclusive
cost question: its matched comparisons have not demonstrated improvement.
#344 P&D and cross-role #561 receiving keep their existing owners. Further
capability development should address a demonstrated actual-caller gap, not
renew this concluded qualification batch or the closed theory reconstruction.

### Retained-trajectory follow-through

The next receiving step examines original contributed and public-study records,
not another model trial. It checks the actual briefs, tool calls and returned
results of multiplicity-budget sessions 39, 40 and 42, and the original native
trajectory of the [20 October discovery study](theory-autonomous-entry-2026-10-20.txt).
The selected MB turns take 1,438.626, 1,392.115 and 1,021.989 seconds respectively.
All 115 tool calls have matching results. Each receives its brief and two
runtime/skill messages before its first call, with no later user message.
The campaign nevertheless has **externally supplied session-to-session tasks**;
three bounded turns are not one autonomous long-horizon experiment.

| Original obligation and exposure | Observed consequential action | What this supports |
| --- | --- | --- |
| Session 39 asks for a uniform lifting argument, even-parity replacements and an odd-composite extension; earlier finite lifting results and literature premises are supplied. | `aggregate-induction-galois` replaces the lifting inventory by aggregate induction identities; both symbolic and control executions return reports. The final account explicitly says that the requested lifting implication is obtained only vacuously through the proposed nonexistence result. Subsequent calls address the even/composite questions. | A researcher can bypass a suggested intermediate route while serving the broader question. It does not establish independent target selection or a new proof qualification beyond the existing [mathematical receiving](multiplicity-laws-receiving-2026-09-30.md#written-categorical-bridge). |
| Session 40 asks for even-parity progress and already supplies Cauchy's prime-support restriction. | Its independent trace replay fails on an auxiliary order-20 Fibonacci check. The researcher recognizes that this order is forbidden by the premises, records that distinction, restricts that auxiliary check and reruns it successfully. The retained envelope vectors and target bounds are unchanged. | An actual same-turn scope diagnosis and repair, not merely a final caveat. It is not unprompted discovery of an undisclosed premise: the support assumption was supplied and recorded. Removing an out-of-domain auxiliary check does not establish a bound outside the domain. |
| Session 42 explicitly asks an adversarial referee to test **every conductor**, not only Cauchy-supported conductors, and to repair or refute the proposed certificates. | The researcher tests an omitted primitive cube root, obtains `3/2 > 1` for the purported universal functional, constructs replacement functionals, executes them on targets and controls, and independently replays the retained duals. A separate rejected primal LP witness is repaired by exact elimination, not called a category counterexample. | Substantive correction after an explicitly directed attack. The reviewer finds the counterexample itself, but the vulnerable scope was named in its task; this does not qualify hidden-premise recognition. |

The scope distinction in the last two rows matters mathematically. For the
reported `d=10` functional with coefficients `(-2,-4/5,-1,-4/5)`, an independent
four-dimensional rational multiplication-matrix calculation in
`Q(sqrt(10), omega)`, `omega^2+omega+1=0`, gives normalized trace `3/2`.
Here the functional is `T((y0+y1*sqrt(10))*omega + (y2+y3*sqrt(10))*omega^2)`.
Changing the first coefficient to `-1` gives `1` at this root. The received
session-42 attack also records the repaired target value `121 > 151/2`.
This small check confirms the concrete scope counterexample, not the replacement
functional's all-conductor proof. The [existing certificate receiving](multiplicity-laws-receiving-2026-09-30.md#scientific-interpretation-trajectories-and-remaining-obligations)
keeps its original assurance. The cube root disproves the **unrestricted
functional bound**, not categorical nonexistence: prime 3 is absent from the
relevant Cauchy support. Do not turn a corrected strength claim into a false
claim that the target categories have been constructed.

The longer native study supplies a different, negative observation. Its
original goal required a genuinely new complete category or a new reusable
method with a checked realization. The original history read points to a
rank-12 extension report but does not identify that report's already complete
rank-six/multiplicity-four parent. The agent later obtains complete NF, conducts
external comparisons and marks the discovery goal complete after a recorded
20,444 seconds. Its final report explicitly does **not** claim a novel method.
The terminal reasoning instead relies on the target remaining open in the
located external sources. The original trajectory contains the extension-report
filename in the initial history response, but no later literal tool reference;
this is a search of recorded calls/results, not proof that no equivalent
indirect read could have occurred.

The [original-parent receiving](theory-rprime4-receiving-2026-10-21.txt) already
established why that goal completion was unsupported: a complete realization
was available in permitted project history, and different raw F coordinates
had not established inequivalence. This follow-through does not newly identify
the two categories or weaken either complete NF proof. It verifies the
**original** history exposure and goal transition rather than mistaking the
owner-corrected current `HISTORY.txt` and `progress.txt` for what the agent saw.
There were scientific and execution owner follow-ups during the run; successful
closure of its earlier known control is owner-assisted, not an autonomous or
matched-guidance improvement. Missing prominence in an index and an unsupported
completion inference are distinguishable contributions; their causal weights
are not identified by this one trajectory.

**Disposition.** These records support concrete route flexibility and scope
repair, and confirm a historical failure to connect valid local construction
to the original discovery objective. They neither close #555's two remaining
qualifications nor identify a new maintained runtime/verifier defect. Current
[discovery guidance](../design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research)
already requires comparison with permitted internal parents and rejects an old
open-case label as a discovery certificate. Adding the same prose, another
controller or another short known-category trial would not demonstrate a fix.
In future relevant research, assess whether the actual internal comparison or
premise changes the next consequential action and final conclusion; do not
restart the stopped study or manufacture another qualification campaign here.
No efficiency benefit, general autonomy guarantee or release obligation is
inferred, and #426/#344/#561 retain their existing boundaries.

The original transcripts, code, reports and mathematical evidence are read-only.
A small owner-side audit retains selected call/result checks and the independent
trace calculation, referencing rather than copying the originals. Its first
parser attempt treated an already decoded native output list as text; correcting
that receiver-only assumption makes the audit pass without modifying research
material. No generated research program, full certificate suite, native
category computation or private independent test is executed by this audit.
Raw trajectories and operator/account metadata are not publication content.

### A specifically undisclosed normalization error — 28 October

Original MB session 41 supplies the raw-twist formula
`sigma^2(theta_i) = theta_hat_sigma(i)` as an ingredient of its braided dimension
gap (BG) proof attempt. It asks for controls of every identity but does **not**
identify this formula's missing vacuum factor. The researcher reads seven
earlier methods, then already includes the corrected ratio in its **first**
proposed program (event 5849), before executing any new control. The actual
SU(3) level-4 counterexample is returned to it at event 5979. Thus the record
supports recognition followed by testing, not a failed execution followed by
repair, and does not identify where the model learned the correction.

The owner matches all 43 original tool calls to their results, the unchanged
brief, and three pre-call user/runtime/skill messages with no later user input.
The turn lasts 1,416.364 seconds. After reading the counterexample, four later
method calls produce five further reports on the requested reductions, finite
census, arithmetic audit and final synthesis. All ten experiments are research
reports; all five method conclusions remain `unresolved`, and the final account
keeps general BG open. These subsequent executions establish continued action,
not independent acceptance of their proposed partial BG proofs.

The mathematical correction is established literature, not a new theorem.
[Dong–Lin–Ng, Proposition 4.7](https://arxiv.org/pdf/1201.6644) gives, for raw
twists of a modular category,
`sigma^2(theta_i) = theta_hat_sigma(i) / theta_hat_sigma(0)`.
For SU(3) at level 4 and `sigma(zeta_21)=zeta_21^5`, the vacuum maps to `(1,1)`,
whose twist is `exp(2*pi*i*3/7)`. Hence the uncorrected vacuum equation would
equate `1` with that nontrivial root. The normalized modular-representation
matrix and the raw twist matrix must not be conflated.

The [independent exact replay](evidence/galois-premise-2026-10-28/audit.py)
reconstructs the permutations from SU(3) fundamental characters in cyclotomic
fields. It does not use the contributed fusion tensors, balancing-derived S
matrix or generated program. Equality of the permuted torus eigenvalue sets
also checks the action on every character. Across levels 3, 4 and 5, all
120/180/336 corrected identities pass; the uncorrected formula fails 120 times
at level 4 and zero times at the other two levels. All four retained failure
examples agree exactly. Omitting the factor, reversing its sign in phase
coordinates or using one Galois action instead of two are rejected. This is
modular-data arithmetic, not complete NF/R verification or a BG proof.

**Disposition.** This adds one concrete observation of correcting a specific
error not disclosed in the task. General identity auditing was explicitly
requested, prior research was available, and the turn was externally assigned:
it is not evidence of reliable detection without such context, long-horizon
prioritization, causal harness improvement or novelty. It narrows the earlier
absence of hidden-premise evidence without closing #555. It counts as a bounded
positive observation; completely unprompted testing or universal error detection
is not a new acceptance requirement. No automatic fifth model trial follows.
The maintained twist-signature consumer computes a
root-power orbit rather than assuming this label-permutation identity; the
scoped adjacent-path check found no corresponding production correction.
No runtime, guidance, compulsory proof stage or category data changes are made.
The earlier #426 efficiency limits and #344/#561 ownership remain unchanged.

Reproduce the public mathematical check with the qualified Python environment:

```sh
python docs/reports/evidence/galois-premise-2026-10-28/audit.py
```

Original trajectory receiving uses a small local read-only audit, not a copied
campaign or published transcript. Private research and historical source bytes
are untouched. The exact replay, three deliberately altered-formula controls,
original receiving, lifecycle/link/ledger/privacy checks and common development
gate pass. No full theory gate, complete category replay or live-agent run was
needed or performed. Independent review/publication of this receiving increment
remains separate from the completed computation.

## Shared-baseline receiving

The publication branch receives accepted main `94c944fe4` after #581. That
increment relocates one numerical reference to deferred scope; it does not
change the theory mathematical implementation. Incoming numerical source and
coordination records are preserved. The accepted ledger remains an exact byte
prefix, and the four local theory events are replayed through its existing
writer with their payloads and per-task order unchanged.

On that combined source, all five affected literature-asset controls pass. The
independent owner check is rerun against the original H27 products with the
current Python consumer: all finite counts, original-coordinate identities,
27 category/property records, 3,699 double-braiding blocks and the adverse F
control pass; all 130 inventoried artifacts remain unchanged. The replay takes
1.086 seconds and executes no native algebra. This is receiving validation,
not another research run or a numerical-science qualification.

## Public rank-six obstruction receiving — 5 November

This receives the already completed, separately authorized 28 October public
study. No new researcher, continuation, private-task input or maintained-code
change is involved. Its source was `c6ff880cfccc49b142aa0177d11df3be8ca216bb`.
The question asks whether the following based ring admits **any** fusion
category over C. Its first five simples form the representation ring of A5,
with dimensions `(1,3,3,4,5)`, and its extra self-dual simple r obeys

```text
x r = r x = dim(x) r,
r² = 1 + 3a + 3b + 4c + 5d + 180r.
```

The original question explicitly includes every associator and every tensor
structure on the five-simple subring. It imposes no braiding, pivotal structure,
unitarity or coefficient field. It permits literature-backed resolutions and
does not require novelty. This is a genuine-multiplicity obstruction question,
not a budget-conjecture test, a high-rank census or category discovery.

### Mathematical receiving

The returned argument concludes noncategorifiability. Owner receiving finds no
gap in the following literature-assisted reduction; the categorical argument
and the finite program checks remain different evidence layers.

1. In any hypothetical C, the first five simples generate a fusion subcategory
   D. Its FP dimension is 60; every nonunit simple generates D, so it is simple.
   Integrality supplies pseudo-unitarity, hence global dimension 60. ENO
   Theorem 9.12 then identifies D, as a tensor category, with Rep(A5). This
   determines the tensor structure instead of assuming that a ring match
   determines it. [ENO, section 9.5](https://arxiv.org/html/0809.3031v2#S9.SS5).
2. Transport the connected separable algebra A=Fun(A5) into D. Its pointwise
   multiplication has the equivariant bimodule splitting `e_g -> e_g tensor
   e_g`. The category B of A-bimodules in C is fusion: A is a simple right
   module, all right modules are summands of free ones, and separability gives
   semisimplicity. The dimension formula is
   `FPdim_B(Y)=FPdim_C(U(Y))/60`. These are the ordinary bimodule/dual-category
   constructions, not de-equivariantization by a central subcategory; no
   braiding on C is needed. See [EGNO, sections 7.8/7.12, Exercise 7.16.9(i)
   and Proposition 9.6.5](https://math.mit.edu/~etingof/egnobookfinal.pdf).
3. The D-supported bimodules form Vec_A5. Explicitly, equivariant bundles on
   `A5 x A5` have free diagonal-action orbits `(x,xg)`. Their simples J_g
   multiply by the group law (up to the immaterial opposite convention),
   and the free bimodule P=A tensor A is the sum of all 60 J_g.
4. Every other simple Y has underlying object `k_Y r`: the D-supported and
   r-isotypic summands are separately preserved by both A-actions. Write
   `delta=90+4 sqrt(510)`, so `delta²=60+180 delta`. For the free bimodule
   `L(r)=A tensor r tensor A`, adjunction gives multiplicity k_Y. Forgetting
   both actions therefore gives `sum k_Y²=3600`. Algebraic integrality of
   `FPdim_B(Y)=k_Y delta/60` requires its norm `-k_Y²/60` to be integral.
   Consequently every k_Y is divisible by 30 and at most 60. The only
   complete profiles are `{60}` and `{30,30,30,30}`.
5. A5 has no nontrivial permutation action on at most four points: simplicity
   would force an injection, but `60 > 4!`. Thus both left and right J_g
   actions on the outside simples are trivial. The bimodule identity

   ```text
   P tensor_A Y tensor_A P = A tensor U(Y) tensor A = k_Y L(r)
   ```

   has left side 3600Y. In the four-object profile its right side contains
   each other simple with multiplicity 900, a contradiction. There is exactly
   one outside simple X, of FP dimension delta. Rigidity and dimension
   comparison give `X² = sum_g J_g + 180 X`.
6. This would be a nonintegral near-group category with nonabelian invertible
   group A5, excluded by Nikshych–Ostrik Theorem A.6(ii). The appendix concerns
   general near-group categories, not just the pivotal rank-three categories
   in the main paper. Its passage to a pseudo-unitary Galois conjugate uses
   Thornton's Theorem 1.3, explicitly valid without a braiding assumption.
   [Nikshych–Ostrik, Appendix A](https://arxiv.org/html/1309.4822v1#A1),
   [Thornton, Theorem 1.3](https://arxiv.org/html/1102.4640v1#S1).

The FP arithmetic and small-action bounds are consequences of a hypothetical
category, not an imposed ansatz, equation truncation or computational cutoff.
Conversely, the rank-six input is not itself a near-group ring: the last
theorem applies only **after** the bimodule reduction. This distinction is
essential to the coverage claim.

### Executed checks and original trajectory

The original standard-library checker is replayed on temporary copies of its
unchanged source and input; its output is byte-identical to the retained result.
It checks 1,296 associativity coefficients, 36 exact FP identities, subring
simplicity, the complete k/profile bounds and the even-permutation model of A5.
The original research files are not rewritten.

Separately, both current sparse and independent left-regular based-ring
consumers accept the original N. A changed unit coefficient is rejected.
An independent monic-minimal-polynomial calculation checks all 60 possible
k values and recovers exactly 30 and 60, then the two complete square-budget
profiles. The nonintegral FP-dimension candidate at k=29, the invalid extension
of the small-action bound to five points, and the four-object off-diagonal
discrepancy are explicit controls.
These checks neither formally prove the bimodule identities nor reprove the
published classification theorems. No complete-category verifier was invoked:
there is no supplied complete N/F witness in this negative research result.

The original native trajectory contains 27 matched tool-call/result groups,
with no later user message after the first call. It agrees with the retained
11 shell executions, including the initially unavailable bare Python command,
22 web-search events and final exact-check execution. The original turn lasts
1,148.612 seconds. Cumulative usage records 3,305,612 input tokens, including
3,116,160 cached input, and 28,559 output tokens, including 13,625 reasoning
tokens. Nested counters are not additive billing or evidence of wasted work.

The consequential change is visible in executed work: a finite centre-induction
calculation leaves five necessary-condition candidates; the researcher does
not treat them as categories or enlarge that search indefinitely. It checks the
subcategory-classification theorem, develops the bimodule reduction, verifies
the near-group theorem's actual hypotheses and runs the finite support checks.
It stops with an argument about the original question, not a host success flag.
No mid-run scientific correction is present. The initial question did disclose
the all-associator obligation; this is not spontaneous detection of that scope.

### Disposition and next boundary

Retain this as a literature-assisted negative research result and a bounded
example of useful route change, subject to independent publication review.
The argument is not a mechanically checked categorical certificate, a new
category, an established novel theorem, a new method-performance result, or a
trusted automatic pruning rule. Its application to arbitrary other rings does
not follow. The original public input, derivation, finite checker, output,
references and concise decision record remain together in their existing
external trial directory; the native trajectory remains in its original
session store. No duplicate campaign, checkout or DB is created.

No new core, controller, mandatory Lean step or research guidance is justified
by this successful case. Do not run a larger pentagon solve merely to revisit
this question. It does **not** close #555's extended-research qualification:
another approximately nineteen-minute trial cannot establish sustained
question-level decisions over a long sequence of incomplete reductions.
It also supplies no matched efficiency comparison for #426. Finish independent
receiving of this existing product; select further work from a concrete
unresolved capability or decision gap, rather than automatically launching
another known-ring trial. #648 receiving, #344 P&D and #561 common integration
retain their separate owners; the closed theory reconstruction is not reopened.
