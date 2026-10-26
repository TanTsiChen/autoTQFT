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
