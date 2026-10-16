# Lattice correction and recovery receiving

The runtime at `6b1a85314a6b70c6a67c97e1e8b5212f817c5cd8` integrates
PR #321 with the accepted inference-recovery owner from PR #325. Correction
feedback now uses that same receiver as other Worker roles. The receiver owns
attempt selection and recovery; the lattice loop consumes the checked delivery
and its actual producing attempt. Neither owns the scientific decision or
changes a check result. Main's coordination-ledger prefix is preserved.

## Original candidate and actual research

This test reuses the stopped honeycomb spin-orbital candidate, with two spin
degrees of freedom per site. The original auxiliary argument incorrectly
claimed exactly one retained bond per site and color even at open boundaries.
The corrected statement distinguishes at-most-one incidence from the exactly-one
periodic case. The microscopic Hamiltonian, source formula and unrestricted
physical conditions remain byte-identical to the original candidate.

A real lattice proposer selected a scoped independent recheck. The checker
produced an exact calculation, then the test injected one WebSocket closure.
The next attempt deliberately failed before creating a Worker. On explicit
reentry, the receiver selected the earlier recoverable conversation, preserved
its single completed calculation and completed the report without executing it
again. These two faults are controlled test conditions, not claimed naturally
occurring failures on this head.

The report records seven passed subject checks and one explicitly not-checked
out-of-scope item. It retains the original open-boundary counterexample and
checks corrected counting, support omission, auxiliary commutation, projected
closed-loop conservation and the limited edit scope. The exact finite controls
cover 196 geometries; their coverage does not establish a thermodynamic phase.
The report's SHA-256 is
`863bc8733fd7325828b209b9925aaf7575b402d91992e2ea101e2ea3f63632e1`.

After reading that report, the real lattice proposer selected a separately
scheduled numerical study of projected low-energy sectors, sector competition,
bulk gaps and flux-excitation costs. It did not declare the target phase
established. The bounded run completed two research rounds and five operational
attempts, ending at `candidate_ready`. No approximate numerical work was launched
by this correction test. Sizes, methods and precision remain numerical-research
decisions; the selected question supplies no target category answer.

Cold receiving of the final decision reproduces the candidate, both selected
check reports and the next study question with zero new role launches. Original
candidate and completed-calculation bytes remain unchanged. Original evidence
and private runtime records remain with the work-unit owner; no state arrays or
credentials are included in this report.

## Validation and limits

The 180 selected Python controls pass with the required local runtime
configuration, including recovery through a failed startup. The TypeScript
build, 28 inference-failure controls and four native continuation controls pass.
The common development gate passes, with its two numerical controls executed
through remote PBS. An additional combined correction/PBS host selection passes
80 tests. These checks are scoped integration evidence, not another numerical
campaign or qualification of every generated checker.

The generated derivation and checker remain research products requiring their
own scientific receiving under #329. This test establishes correction, recovery,
evidence retention and consequential feedback. It does not establish a ground
sector, thermodynamic gap, intrinsic topological order or category realization.
