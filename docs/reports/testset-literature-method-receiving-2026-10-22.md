# Literature-method report receiving, 22 October 2026

This increment corrects a demonstrated presentation defect in the frozen
nineteen-entry testset 1/2 report. The renderer chose the original report's
representative matrix for the main comparison, even when a retained observation
using the paper's construction remained in the appendix. The correction selects
that observation by its source and method, preserves the original representative,
and carries consequential scope differences into the overview. It does not change
numerical implementation, original judgments or release acceptance.

The development base is `2df9015122de4f73ed61101656cff3fbab974f5f`.
Scientific observations retain their producing source,
`78df19cad96dfa77ab5fd44576c570be4b1357d0`. The original report remains intact;
the separately generated revision is retained under the project-relative path
`autoTQFT-data/reports/testset1-2-e2e-20261022-method-review/`.

## Demonstrated defect and corrected comparison

The following identifiers locate evaluator fixtures, not runtime policy keys.
Here `u = ||S†S - I||_F` measures unitarity defect; it is not a distance between
two matrices or a test of their physical interpretation.

| Retained study | Original main representative | Newly paired retained observation | Remaining comparison limits |
| --- | --- | --- | --- |
| 208-A | Three-cut, u = 0.3423357854 | Two-cut Renyi-2, u = 0.0948085163 | Current 20-spin torus versus the paper's 32 spins; candidate space, local distinctions and physical interpretation remain unresolved. |
| 211-B | Three-cut, u = 0.1936889556 | Complex two-cut, u = 0.1409472242 | Current conditional chiral branch on 24 spins versus the paper's momentum/TR construction on 36 spins. A common two-cut construction does not establish a matched complete protocol. |

For 208-A, [Yang et al., inspected v2](https://arxiv.org/pdf/2401.03434v2),
PDF p.6, Eq.(7), use two MES cuts, with the other cut obtained by rotation.
The printed matrix's u is 0.0766132633. Similar u values do not establish equal
matrices. The later 26-spin continuation remains a separately attributed result.
For 211-B, [Gong et al., inspected v2](https://arxiv.org/pdf/1312.4519v2),
supplementary ED section, PDF pp.11–12, Eq.(10), construct chiral combinations
before the two-cut overlap; that passage does not explicitly restate the entropy
order and does not report T.

The revised renderer uses explicit file/hash/field associations in the report's
small editorial data. It has no model-specific selection branch and does not
sort by u, overwrite the original `primary` flags, rephase matrices, or select a
new physical interpretation. Both original three-cut representatives remain in
the main sections, and all 48 retained matrices remain available. This is a
bounded report generator, not a new shared scientific schema or comparison
manager. The reusable change belongs to the
[report skill](../../.agents/skills/testset-comparison-report/SKILL.md) and the
[evaluator guide](../../harness/benchmarks/numerical/README.md#evaluator-information).

## Scope retained in the summary and next decision

Eleven audited entries now carry their consequential method/scope distinction
in both the overview and the main comparison. In particular:

- 206's axial Renyi-2 matrix is not the paper's von Neumann protocol; its S1
  follow-up on the diagonal cut does not supply the missing axial comparison.
  An orthogonal starting vector is not an orthogonal-complement constraint.
- 207's partial state returns do not by themselves prove wrong lowest states;
  residual accuracy does not establish manifold coverage.
- 102's unmeasured rotation U is not a measured incorrect T. Its supported
  finite intrinsic-order evidence remains distinct from that absent observation.
- 208-B, 209 and 211-A retain the missing finite-cylinder sector/ES comparison.
  Nematic order is not automatically incompatible with a chiral spin liquid.
  The report does not turn a paper's successful preparation into a model rule.
- The unresolved signed-Hamiltonian mapping and printed-gap discrepancy remain
  #442 and #443. Rewriting numerical parameters to fit the reference is not a
  demonstrated correction.

All original agent judgments remain unchanged. In particular, a completed report
does not promote unresolved positive benchmarks to release passes. Conventional
Ising controls retain their original negative findings without artificial S/T
requirements. Useful finite-method identification does not require the paper's
exact size or precision, or a compulsory T/TEE bundle.

## Qualification and limits

The retained-artifact check verifies 19 original reports, 38 input associations,
767 attachment records and 14 MES entropy rows. All 48 matrices equal their
original source fields. Independent NumPy arithmetic reproduces their recorded
diagnostics with maximum absolute difference `1.6653345369377348e-16`.
Five files carrying the campaign, source associations, matrices, entropies and
original comparison notes are byte-identical to the earlier report.

The actual renderer now places the selected two-cut records before the respective
paper matrices and preserves the original representatives afterward. Independent
controls reject a wrong source hash and a missing selected record. Reversing
record order and making the selected observation's diagnostic deliberately worse
does not change its selection. These are report controls, not scientific trials.

The compiled 109-page Chinese PDF has all 19 overview links to the correct model
sections, with four distinct A/B destinations. The two selected observations
appear in extracted PDF text; the overview and paired matrix pages were visually
checked. The TeX log contains no overflow, missing glyph or unresolved reference.
The compact [receiving record](evidence/testset-method-comparison-2026-10-22.json)
retains source associations, matrices, validation and delivery hashes. The
previous ZG14 full-text reinspection exception remains explicit.

No scientific solve, agent invocation or new search campaign was performed.
The general skill instructions are exercised by this report repair; they are
not evidence that an autonomous comparison/proposer episode now makes better
decisions. Issue #464 therefore retains broader consumer qualification.

Static tracing of `research_host.py` and `study_handoff.py` on the development
base finds the original physical question and reports carried through the
existing numerical/comparison/proposer handoff and continuation history. That
inspection does not reproduce an objective-loss bug or qualify a new continuation.
Issue #462 still requires actual consequential continuation and a distinct
transfer/justified-stop control. Issue #463 remains with the numerical owner for
native finite-MPS entanglement spectra and actual receiving; #357/#328 retain
method choice and low-space qualification. None of those duties is closed by
this reporting increment. The contemporaneous theory PRs #461/#465 are separate
guidance/experimental-construction work and are not integrated or qualified here.
