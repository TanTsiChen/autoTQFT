# Numerical research inputs: agreed policy and full-chain handoff

This dated report records the agreed numerical-methods recommendation for
full-chain receiving. It reviews numerical `d9e12997` and full-chain
`34839c6a`, whose latest executable delivery is `f5d87bfd`. It changes no
runtime. Current implementation status belongs in [STATUS](../../STATUS.md)
and execution order in the [roadmap](../ROADMAP.md).

## Agreed default

**Numerical research should default to working without supplied target
topological answers. First establish how well that research works. If it
already gives adequate scientific results, keep target information withheld.**
Selective hypothesis input is an optional research tool for a demonstrated
need. It is neither an automatic initial input nor a compulsory second stage
after every blind baseline. A study may remain blind throughout. A separately
chosen informed hypothesis test is legitimate, with its exposure recorded.

This agreement replaces the policy recommendations in the earlier
[staged audit review](numerical-target-disclosure-audit-2026-09-13.md),
[informed-input receiving review](numerical-hypothesis-input-review-2026-09-13.md)
and [disclosure-default assessment](numerical-disclosure-default-assessment-2026-09-13.md).
Their recorded tests and observations remain valid within their original
scope. The external audit work key
`fullchain-ed-audit-handoff-qdpb7_91/HANDOFF.md` was advisory; its proposed
mandatory baseline/disclosure sequence is not the agreement handed off here.

## The scientific tradeoff

| Risk | What can go wrong | What must be assessed |
| --- | --- | --- |
| Blind interpretation under finite-size effects | A correct spectrum can contain split candidate manifolds, ordinary excitations and geometry-dependent reorderings. Selecting the wrong physical manifold can give an inappropriate exterior gap or misleading scaling. | Whether the agent identifies the supported finite facts, retains competing explanations and chooses useful sizes, geometries, sectors and measurements. |
| Interpretation with a supplied target | An expected q, entropy constant or modular matrix can encourage selecting favorable states, cuts, fit ranges or explanations. This can create directional error rather than resolve finite-size ambiguity. | Whether the hypothesis improves independently assessable conclusions or predictions, including when it is misleading, and whether unfavorable evidence survives. |

Blindness alone does not make an analysis correct. Supplied hypotheses alone
do not resolve finite-size ambiguity. The concern that disclosure can induce
more serious errors is a reason for the conservative default, not a measured
failure-rate comparison already established by our experiments.

The following correctness questions must stay separate:

1. **Eigensolver:** do the lowest-k ordered energies and multiplicities agree
   with a complete small-system reference, and do fully returned degenerate
   eigenspaces span the reference spaces? A cut through a degenerate level
   does not define a unique k-dimensional reference subspace.
2. **Requested window and precision:** are enough states returned to assess
   each candidate q, its exterior levels and the required state accuracy?
   Insufficient k is distinct from an observed wrong lowest-k spectrum.
3. **Physical interpretation:** does that q-state span represent the proposed
   finite precursor of a ground manifold, rather than ordinary excitations,
   symmetry breaking or boundary effects? Does a justified size/geometry
   family support a bulk-gap or degeneracy claim?

Full diagonalization addresses the first question and supports the second.
It is not an independent oracle for the third. A finite candidate band need
not be exactly degenerate; a numerically isolated band is not by itself
topological GSD. If excitations interleave or relevant scales are inaccessible,
the physical manifold can remain unidentifiable with the available data.
Knowing an expected q does not remove that limitation.

## What the numerical role receives

The full-chain still retains the category/TQFT for theory, lattice construction
and later comparison. This policy controls its disclosure to the numerical
role; it does not remove the target from the project.

| Default numerical context includes | Default numerical context withholds |
| --- | --- |
| Complete Hamiltonian and local Hilbert spaces, operator actions and grading, lattice-to-chain order, geometry, boundaries, physical parameters and measurement conventions. | The conjectured realized category identity and expected topological answers, including target q, TEE and S/T values. |
| Conservation and sector definitions, with the basis and limits of any claimed symmetry explicit. Numerical settings and allocations remain separate from physical definitions. | Target-bearing proposal rhetoric, references, comparison summaries and feedback that would disclose the same answers indirectly. |
| Eligible retained numerical evidence, general theory and validated methodological experience. The agent may formulate and compare its own hypotheses. | Evaluator answers or case-specific expected results used to qualify blind scientific interpretation. |

Do not redact coefficients, F/R data or other facts actually needed to define
the physical Hamiltonian or an operator. Select information by scientific role,
not by forbidden words or file types. An exact category verification does not
establish that the proposed Hamiltonian realizes it.

The enforceable boundary is absence of *supplied target answers*. A familiar
Hamiltonian may still be recognized from general knowledge. Removing the
current packet does not erase earlier target-bearing history or analysis.
An informed continuation keeps its actual exposure; it cannot be relabelled
blind. A genuinely separate blind control requires eligible initial context.

General physical knowledge and experience should improve the agent's judgment.
The human practice of testing a conjecture is not, on its own, evidence that
this agent should receive an upstream target by default. Learned research
lessons must retain their assumptions and failures; benchmark-specific answers
must not silently become inputs to later nominally blind evaluations.

## Existing evidence and its limits

These are retained experiments, not new runs performed for this report.

| Evidence | Relevant observation | Limit |
| --- | --- | --- |
| [Anonymous spin-1 research](numerical-spin-research-2026-09-12.md) | Eight experiments and six measurements distinguish a ground-plus-excited-doublet span from degeneracy and preserve geometry and coverage limitations. | Useful analysis without supplied target answers; no bulk TQFT identification. |
| [Finite-fermion gap research](numerical-fermion-gap-research-2026-09-12.md) | The agent finds an omitted gap closing, examines approach scales and even/odd rings, and rejects an isolated-bundle interpretation along the entire path. | Demonstrates corrective experiment choice, not general topological identification. |
| [Entanglement research](numerical-entanglement-research-2026-09-12.md) and [later numerical review](numerical-adaptive-cost-and-release-qualification-2026-09-13.md) | The role investigates candidate bands, MES/cuts and geometry, preserves precision failures and chooses independently checked support measurements. | Remaining geometry and precision limits are real; known-model recognition is possible. |
| Actual full-chain informed/no-packet pair, reviewed in the [receiving report](numerical-hypothesis-input-review-2026-09-13.md) | Both routes distinguish the measured finite triplet from a conditional quartet and retain insufficient evidence. | One paired case; early disclosure versus no numerical disclosure, not a controlled early-versus-delayed study or a proof of either default's superiority. |
| Sixty-two shared handoff controls and two fixed-H q controls, recorded in the [assessment](numerical-disclosure-default-assessment-2026-09-13.md) | Fixed spectra/projectors, original evidence and recorded exposure survive hypothesis changes and reopening. | Software semantics; they do not measure an agent's target-induced choices of experiments or interpretations. |

The experience supports developing blind numerical research as a useful
capability. It does not establish reliable blind recovery of general TQFT data,
nor a measured benefit from routinely providing targets.

## Qualifying scientific sufficiency

Numerical methods should first qualify blind analysis on several independently
grounded physical families and changed sizes/geometries. Use exact physical
results, controlled effective descriptions within their stated regimes, or
well-studied reference families with independently checked finite-size facts.
Keep those answers on the evaluator side. A benchmark may have a known
asymptotic phase while a selected small instance still cannot identify it.

Assess both single-size and cross-size reasoning: competing q, internal
splitting and exterior gap with their uncertainties; sector completeness;
parity, aspect ratio and boundary effects; local distinguishability and
ordinary-excitation alternatives; fit assumptions and range sensitivity.
TEE, MES and S/T require their own state, geometry and convention checks when
selected. Agreement with an expected value alone is insufficient.

Record supported positive findings, missed available information, unsupported
claims, honest unidentifiability and the usefulness/cost of follow-up choices.
Always returning "unknown" is not success when informative evidence is
available. Conversely, failure to identify a phase from intrinsically
insufficient data is not automatically an agent failure.

Only after identifying a concrete difficulty should a targeted comparison ask
whether supplying a relevant conditional hypothesis helps. Recurring difficulty
across cases would give stronger grounds for a broader exception than one
anecdote. Compare blind and selected informed research with matched physical
inputs, eligible history, model settings and complete resource accounting.
Include correct, misleading and observationally indistinguishable hypotheses.
Evaluate additional checkable predictions and correct judgments, not closeness
to the proposed answer. Do not start a generic disclosure-timing campaign as
a prerequisite to adopting the agreed default.

## Optional hypothesis-assisted research

State the unresolved question and why the selected prediction could help,
then provide the prediction, its scope and assumptions through the existing
research input. Examples include discriminating competing finite manifolds or
choosing a geometry that separates physical alternatives. More target data is
justified only when relevant to that question; a full category packet is not
automatically required.

Preserve any existing blind results and interpretation. Record new exposure
and distinguish an explanation suggested after seeing data from a prediction
tested on additional data. A hypothesis may motivate another window, geometry
or precision request. It cannot establish convergence or coverage, relax
accuracy criteria, force a subspace or fit, or rewrite unfavorable observations.
Comparison retains the original target and alternatives separately.

No positive result, mandatory pilot ED or fixed preliminary stage is required
to authorize an explicitly selected informed study. Existing observations may
already establish the question; an honest feasibility assessment can explain
why further blind work is uninformative or unaffordable. The current
planning-only analysis guard, documented in the earlier assessment, needs a
narrow correction only if the selected workflow must retain such a completed
assessment. It is not a reason to recreate `first_round` or force a dummy run.

## Full-chain receiving and ownership

At reviewed full-chain `34839c6a`, `study_handoff.prepare_initial_task` and
`prepare_followup_task` still default to `target_blind=False`.
`numerical_research` copies broad category, proposal and reference context.
Optional research input, exposure-preserving history, scoped resource access
and target/alternative comparison already exist. Reuse those mechanisms.

The requested receiving order is:

1. **Full-chain:** reconcile the default with this agreement in existing
   preparation, launcher instructions, resource access and current designs.
   A new ordinary study receives physical/numerical inputs without target
   answers. Informed tasks and continuations remain explicit and accurately
   labelled. Filtering only the prompt is insufficient if accessible resources
   or inherited feedback still reveal the target.
2. **Numerical methods:** assess blind physical interpretation through existing
   numerical tools and retained evidence, adding experiments for a specific
   unanswered physical question. Identify any missing numerical operation
   before changing methods. Solver correctness tests remain separate.
3. **Shared receiving:** changing an undisclosed target with H, settings and
   eligible history fixed must leave the numerical scientific inputs unchanged.
   Exercise hidden-resource refusal, exposure across continuations, selected
   hypothesis inputs, immutable observations, comparison and feedback. A changed
   path needs an actual numerical-role receiving case as well as scripted
   controls; neither alone establishes general scientific sufficiency.
4. **On demonstrated need:** qualify a selected informed follow-up and its
   actual research choices, including an adverse prediction. Preserve all
   results and assess whether the extra context improved scientific judgment.

This handoff does not reopen the qualified numerical foundations, choose a
new eigensolver, add a universal GSD classifier, mandate a gap-ratio threshold,
or introduce a disclosure service, research manager or C extension. The agent's
improvement target is its analysis and judgment of numerical evidence.

The full-chain receiving response should identify its disposition, delivery
commit/files, focused controls and actual-run evidence, plus any unresolved
scientific limitation. Report delivery and executable receiving are separate
completion states. This report prepares the former; the reviewed full-chain
runtime has not yet received this policy change.
