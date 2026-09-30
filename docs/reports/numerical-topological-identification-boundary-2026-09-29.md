# Intrinsic order, target mismatch and TQFT identification

This dated decision and implementation-review report records the numerical
session's discussion of a supported topological phase whose specific TQFT is
unidentified or differs from the lattice proposer's target. Scientific scope
is reliable numerical investigation of 2+1D intrinsic topological order.

Reviewed sources: numerical baseline `9412ece8` plus the local instruction
clarification, and full-chain receiving head `021793ec`. The clarification is
a numerical-session increment; this report does not claim full-chain receipt
or qualification of a new autonomous mismatch workflow. The maintained
[numerical contract](../design/first-round-numerical-protocol.md#observable-inputs-and-spectral-scope)
owns extraction scope; [STATUS](../../STATUS.md) and
[ROADMAP](../ROADMAP.md) own current capability and release work.

## Scientific decisions

Keep three questions separate:

| Question | Meaning |
| --- | --- |
| Does the evidence support intrinsic topological order? | A physical assessment of the Hamiltonian, states, observations, alternatives and finite-size limitations. |
| Does it support the originally proposed target A? | A comparison with A's applicable predictions under explicit physical conventions. |
| Which specific TQFT describes it? | An identification question, potentially requiring further mathematical work and data beyond the measured quantities. |

Evidence supporting intrinsic order with the type unresolved is a valid
numerical conclusion. Numerical completion does not require a category name,
a match in the available catalogue, exact F/R construction or a complete
classification. A missing catalogue entry establishes neither absence of
intrinsic order nor novelty. Even compatible modular data do not automatically
establish a unique complete category.

This boundary preserves the existing scientific requirements. Investigate
state accuracy, low-energy coverage, candidate-manifold splitting, exterior
gap, size/geometry dependence and competing local mechanisms. For a promising
candidate, account for useful applicable TEE/quantum-dimension, S and relative-T
extraction. An unresolved name does not excuse skipping useful measurements;
conversely, obtaining a name alone is not a reason to extend system sizes or
numerical precision indefinitely. If the uncertainty also undermines the
evidence for intrinsic order, retain that weaker physical conclusion.

A permissible output is: “The measured evidence supports intrinsic
topological order in the stated regime. The retained observations and their
uncertainties are listed. The specific TQFT remains unidentified.” This is
distinct from both an unsupported phase assertion and a claim of a new TQFT.

## Handling disagreement with the proposed target

First determine whether the apparent mismatch is a physically meaningful
discrepancy. Check state/manifold quality, finite-size effects, the physical
operation, vacuum/label correspondence and generator/framing conventions.
Retain the actual matrices, assumptions and unresolved branches. A discrepancy
tolerance is not a measurement-error bound or an automatic scientific verdict.
Do not alter numerical results or select conventions solely to force agreement.

If the evidence warrants it, retain both statements: intrinsic order is
supported, and the original target A is disfavored at the stated scope. If the
comparison remains uncertain, preserve that uncertainty without automatically
discarding the numerical physical assessment. Another suggested explanation
may remain unnamed or be recorded as a separate, potentially post hoc hypothesis.
Support for that explanation must not replace the original assessment of A.

```mermaid
flowchart TD
    N["Numerical observations and physical assessment"] --> C["Separate comparison with original target A"]
    C --> F["Proposer receives both original analyses"]
    F --> P["Physical research decision: continue, revise, research or stop"]
    P --> O["When another research question is warranted: full-chain coordination"]
    O --> Q["Numerical follow-up for a concrete physical uncertainty"]
    O --> T["Theory follow-up for mathematical interpretation"]
```

The final two dispatches describe the agreed responsibility boundary; an
automatic numerical-to-theory dispatch is not established by this review.

## Responsibility and research control

| Role | Responsibility |
| --- | --- |
| Numerical agent | Obtain and interpret reliable states and observables, assess evidence for intrinsic order, identify consequential numerical uncertainties, and choose methods, sizes, solver/refinement parameters and stopping within its task. |
| Target comparison | Compare frozen evidence with applicable predictions, preserve the original target and numerical assessment, and distinguish real tension from missing precision, applicability or correspondence. |
| Lattice proposer | Interpret the result in light of the microscopic construction; recommend model revision, further mechanism research, retention of an unexpected candidate or completion of the current question. |
| Full-chain agent | Coordinate research across roles, weighing scientific relevance and useful effort. Decide whether to open a separate interpretation question, commission additional evidence or retain a finding for later. |
| Category/theory side | Investigate compatible mathematical descriptions, exact construction/verification and identification or novelty questions at their declared scope. A complete catalogue is not a prerequisite to a selected question. |

Cross-role coordination does not transfer numerical parameter selection to
the proposer or full-chain agent. C and deterministic drivers execute and
observe requested work; they do not select a phase or adjudicate an unexpected
discovery. Resource estimates coordinate concurrent execution and do not
decide scientific feasibility or acceptance.

The ordinary numerical input remains free of preset target answers. A theory
suggestion B is not an instruction to make numerical data agree with B. State
the physical uncertainty that a new computation would resolve; retain the
independent target comparison after numerical output. Any separately qualified
hypothesis-informed experiment must preserve its actual exposure and cannot
be called blind evidence.

## Present implementation and verified limits

The existing numerical `analyze` interface requires observations, limitations
and next questions, with optional physical modular interpretations. It does
not require an identified category. Public report and export readers preserve
this assessment without running a classifier.

The full-chain implementation reviewed at `021793ec` already:

- retains the original numerical analysis alongside the target comparison;
- permits `tension` and `DISFAVORS_TARGET` without a replacement TQFT;
- retains separately assessed alternatives through `tested_alternatives`;
- requires proposer feedback to cite both original analyses;
- routes `continue` to another numerical study, `revise` to a changed candidate
  with fresh checks, `research` to construction/mechanism research, and `stop`
  to an explicitly qualified pause, candidate abandonment or episode completion.

The automatic research loop retains its original category binding. It does
not silently retarget an episode from A to B or automatically ask the category
side to identify an unnamed phase. The available category method-development
interface can serve a separately coordinated mathematical question; that
capability is not a completed automatic reverse research loop.

Implementation owners are
[numerical analysis](../../prototype/autotqft/realization/numerical_program.py),
[comparison](../../prototype/autotqft/realization/comparison_program.py),
[handoff](../../prototype/autotqft/realization/study_handoff.py),
[proposer response](../../prototype/autotqft/realization/lattice_program.py) and
[research routing](../../prototype/autotqft/realization/research_loop.py).
The local clarification updates the existing
[numerical](../../.agents/skills/program-numerical-study/SKILL.md) and
[comparison](../../.agents/skills/program-target-comparison/SKILL.md)
instructions; it adds no schema, mandatory classification stage or runtime gate.

## Evidence and remaining qualification

The [completed fresh toric episode](numerical-finite-interpretation-2026-09-29.md#completed-fresh-toric-episode)
supports a known fixed-point identification through spectroscopy, local-origin
checks, independent entropy and physical modular actions. It motivates a useful
positive numerical conclusion; it is not an unknown-type or target-mismatch test.

A public-API control over that qualified retained evidence preserves a
developer-supplied assessment with no selected category through freeze,
reopening, report generation and results-only export/reopening: PASS in 1.32 s.
Four related numerical/consumer controls pass in 4.90 s. No new numerical solve
or agent inference was performed for that delivery probe. Original evidence is
unchanged; disposable outputs were removed. The small driver/result are retained
with the original campaign, as recorded in the
[numerical report](numerical-finite-interpretation-2026-09-29.md#numerical-completion-without-a-tqft-identification).

On full-chain head `021793ec`, four additional selected controls pass in 0.385 s:

1. Alternative support cannot replace the original target assessment.
2. The candidate summary remains independent of a research stop.
3. Stop or an unsubmitted revision does not create numerical work.
4. A follow-up uses complete numerical history without importing target feedback.

These are scripted public-worker controls. The receiver's recent actual
three-role study tested a positive target-compatible toric interpretation;
its separate mismatching modular reference is a comparison control. Neither
establishes autonomous end-to-end handling of an unexpected or unidentified TQFT.
The receiver records its scope in
`docs/reports/fullchain-topological-study-receiving-2026-09-29.md` at the reviewed
full-chain head; that report is not yet present in this numerical worktree.

## First-release boundary and later extension

For the first numerical release, preserve reliable observations, the supported
physical assessment, unresolved identification and the original-target
comparison. Allow numerical delivery and justified stopping without naming a
TQFT. This does not reduce the existing benchmark extraction or autonomous
research requirements. Low-rank targets make it reasonable to defer automatic
interpretation branching, but do not guarantee that every proposed Hamiltonian
realizes its intended target.

Later, when a concrete research case warrants it, use the existing research
handoff to let full-chain coordination retain the original A study and open a
separate question about B or an unidentified order. Start with focused actual
agent tests of interpretation and routing over qualified retained evidence:
supported order with a conflicting target; supported order with no applicable
catalogue match; and unreliable evidence that must remain unresolved. Known
reference phases suffice to test a catalogue omission; no invented unknown
TQFT or new discovery is required.

Qualify the complete affected role chain before claiming autonomous handling.
Reusing evidence tests that handoff and judgment, not a fresh numerical study.
This extension is not a prerequisite to numerical delivery or a reason to
block current focused development on another long E2E computation. No new
classification engine, result registry or mandatory theory loop is proposed.
