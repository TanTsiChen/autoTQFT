# Symbolic research continuation qualification

This report records qualification of the finite continuation specified by
the [P2.1--P4.3 PRD](../design/symbolic-study-phases-2-4.md), over Phase 1
source `933cfa70`. All P2.1--P4.3 mathematical, worker and actual tool-transfer
propositions and the final ordinary development gate pass. This closes the
local continuation for its declared finite scope. [Status](../../STATUS.md)
owns current delivery facts; integration and publication remain separate.

The Julia mathematics/Python control decision remains
[ADR 0056](../decisions/0056-julia-backed-symbolic-research.md). Phase 1 PR #37
was closed without merge; this continuation does not imply main-branch
integration. The existing finite Python operator and numerical consumers remain
the constant-domain baselines.

## Required propositions and evidence

| Requirement | Exact proposition and discriminating test | Evidence state |
| --- | --- | --- |
| P2.1 | Complete disjoint affine exceptional loci, including the four nullity strata of `diag(g,h)`, translated intersections, inverse exclusions and inconsistent domains; nonlinear coverage stays unresolved. | All native affine controls, including redundant equations, pass in the final focused replay. |
| P2.2 | All 75 ordered Bell-energy partitions for the XYZ dimer, with complete degeneracies, witnesses, ground spaces and gaps; restricted and common-shift controls. | 464 assertions pass, including independent surjective-assignment enumeration of the entire ordering denominator. |
| P2.3 | Prepared affine checks retain their original domain and reopen without algebra; changed conditions require their own binding. | Actual confined worker, stale-check controls and combined symbolic regressions pass. |
| P3.1 | Full four/six-site Majorana actions, CAR/adjoints, ordered parity convention, both periodic-boundary correspondences and exhaustive finite dimension. | Complete native mapping and independent occupation-bit actions pass. Missing strings, reversed boundaries, omitted sectors, incompatible dimension and non-skew input fail at their respective boundaries. |
| P3.2 | Complete spectra of both parity sectors at `(J,h)=(1,2),(1,1),(1,0),(0,1),(0,0),(-1,1)`, including zero modes and odd Majorana orientation. | All full spectra and multiplicities agree with independently constructed spin characteristic polynomials. Ground energy, ground multiplicity and gap agree on every case. |
| P3.3 | Exact selected real algebraic roots, complete root/Fock accounting, qualified observation and nonmathematical failures. | Rational and `1+sqrt(2)` mode controls, malformed-root readers, injected exact-operation/observer failures and the actual confined four-site worker pass. |
| P4.1 | Orthonormal charge-sector maps, pairwise orthogonality, projector completeness, charge labels, invariance and complete H reconstruction. | 34 native assertions pass on two/four-site nonuniform XXZ. Omitted/repeated blocks, changed basis order and transverse-field symmetry breaking are rejected. |
| P4.2 | Every checked block reaches the existing dense consumer; reconstructed physical-basis eigenvectors pass ordinary full-spectrum validation. | Actual worker test passes; full energies and every degenerate eigenspace agree with the unreduced solve. Stale inputs, altered matrices, excluded anchors, target-aware provenance and dimension-budget controls pass. |
| P4.3 | One actually AI-authored tool is frozen on a dimer, reused without rewriting on a different nonuniform four-site geometry, separately checked and numerically consumed. | Both actual episodes and the complete independent operator/eigenspace audit pass. The same tool refuses the broken-symmetry control; a separate check finds the nonzero commutator. Both earlier Phase 1 versions reopen without execution. |

## Mathematical scope

The scalar input field remains rational functions over `Q(zeta8)` with its
declared embedding. Rational affine equations are eliminated exactly. Complete
ordering enumerates the finite ordered-partition denominator and uses rational
Fourier--Motzkin feasibility; sampling does not determine cells. Excluded inverse
loci survive cancellation. A budget stop preserves unresolved coverage.

For quadratic fermions the operator checker uses
`H = shift + (i/4) sum_ab A_ab gamma_a gamma_b` and
`P = (-i)^N gamma_0 ... gamma_(2N-1)`. It checks the supplied representation;
there is no Ising-name dispatch. Exact characteristic roots are selected in
the declared field embedding, including filtering the conjugate roots of a
field-norm polynomial where needed. Signed eigenvalue pairing, complete degree
exhaustion and an even zero-mode count are checked before Fock enumeration.
The Pfaffian fixes vacuum parity when the form is nonsingular; a zero mode
permits an explicit even-vacuum orientation with unchanged-energy parity
reversal. Both physical sectors are required for complete coverage.

Real algebraic output uses a primitive integer defining polynomial and an
index among sorted distinct real roots. The Python reader rejects repeated
roots, invalid indices, malformed coefficients and formula strings. This
extends spectrum output, not the symbolic operator coefficient domain.

For sector transfer, the public reader exports only physical matrices valid
at the prepared anchor and their evidence bindings. The numerical consumer
diagonalizes all blocks and reconstructs all vectors in the original basis;
it applies its ordinary residual, orthonormality and reconstruction tests to
the original physical H. Hashes preserve selected bytes, not mathematics.
Target-aware records cannot enter this handoff. Generated tool code and research
text are not inputs to the numerical consumer. Its quality estimates remain
floating diagnostics, not rigorous spectral intervals.

## Frozen execution and measured cost

The native Ising source snapshot has manifest
`b7636348ab986b9d2eb0ddb04d3d9d2cdd9ffe73458b8fbcc23e353be409c6ed`.
It is retained under work key `symbolic-phases234-tdnopnv5`, with source,
Project/Manifest bytes, commands, native progress, exit status and prior failed
development probes. The complete worker ran in named compute/progress tmux
windows after the representative progress/failure controls passed. Its watcher
was passive; neither it nor a model heartbeat owned deterministic progress.

| Workload | Complete elapsed time | Memory and outcome |
| --- | --- | --- |
| Native Ising qualification, all 282 assertions | 23.13 s | Maximum RSS 1,105,084,416 bytes; peak memory footprint 977,736,384 bytes; zero swaps. |
| Confined four-site quadratic worker plus exact output reading/reopening | 41.769 s | Julia call 41.695 s; sampled peak RSS 953,827,328 bytes; 5,691 output bytes. |
| Actual sector-check/consumer/control worker test, two exact calls | 75.896 s | Julia calls 38.089 and 37.594 s; sampled peaks 1,013,792,768 and 1,041,203,200 bytes. |
| Final five native suites | 105.192 s | 1,412 assertions pass: 105 baseline operators, 505 affine/XYZ, 486 stabilizers, 282 quadratics and 34 sectors. Largest maximum RSS 1,200,685,056 bytes. |
| Final affected symbolic Python suites | 345.859 s | 25 tests pass, including actual confinement, tool version/context, algebraic output and numerical handoff controls. |
| Final affected numerical Python suites | 50.425 s | 34 complete dense, Pauli counting and numerical-role consumer tests pass. |
| Unreduced dense-consumer and scalar-reader regression | 0.725 s | 17 tests pass. |
| DSH composition and policy controls | 48.67 s | 39 tests pass; TypeScript build passes. |
| Final ordinary G0/G1 | 325.229 s | Maximum RSS 2,260,254,720 bytes; zero swaps; complete frozen source manifest unchanged. |

These are complete-path measurements for the selected finite work. Native
progress reports polynomial degrees, root counts, completed CAR/Fock/sector
counts and expression sizes. No optimization or replacement of the numerical
Python default is inferred. A first DSH test invocation omitted the local
environment and failed before its composition tests; the configured invocation
passes. Early native probes exposed ordinary fixture/API errors, which were
corrected before the frozen run. No failed attempt is scientific refutation.

The final focused source has manifest
`a4c5f98b5b52fe5c39903d8ae2f8990b70e5519408a61095b58ebe42ce722797`.
Its initial attempt stopped on a heterogeneous-array mistake in the newly
added redundant-equation fixture; the corrected fixture and all five native
suites pass in a fresh source snapshot. The ordinary gate then stopped in its
privacy self-test: read-only source permissions propagated to a disposable
script copy that the test deliberately modifies. A second hygiene attempt
correctly flags the gate checkout's untracked absolute Node dependency links.
Those self-created links are unnecessary for G0/G1 and are removed from that
checkout only. The final gate passes on identical source bytes with normal
file modes and before/after source hashing. All stopped attempts and their
source snapshots remain retained.

The full Ising workload reaches algebraic output degree eight and at most
12 canonical tensor terms; its largest observed scalar expression has two
polynomial terms. These measurements describe this workload, not an asymptotic
bound or justification for a new optimization.

The actual transfer source is separately frozen under manifest
`8b315435fcc8603efbab8d8885963129db221d1c03005381aa1b341e0d1c313a`.
It uses the existing local Codex configured Responses provider with
`gpt-5.6-sol/high`, the same authorization choice as Phase 1. Each exploratory
Julia call has a 120-second, 2 GiB allocation. Credentials, endpoints and local
source paths are not publication artifacts.

## Actual cross-model tool transfer

The development episode finishes in 610.522 seconds. Its eight records retain
two failed self-authored tool versions, a successful third version and its
invocation, a separate complete sector check, numerical consumption, an
additional stabilizer analysis and frozen findings. The selected tool source is
`b60c7023556b5331a90866b9a351420735c47f1d9fd818398a5900c88f0c2972`.
It identifies non-scalar real diagonal operators from their supplied matrices,
searches additive charges repeated by local-space type, inspects the actual
Hamiltonian commutator and groups complete product-basis states into sectors.
Its dimension and candidate-combination limits are explicit inputs. It contains
no model-name dispatch or fixed-size answer table. Its self-authored assertions
remain proposal evidence.

The fresh four-site episode finishes in 337.271 seconds. Its five records
retain invocation of that exact imported tool, an initial checker resource
outcome, a fresh successful check, complete numerical consumption and findings.
The initial request allocates 20,000 products, less than the check's complete
32,105-product accounting. The agent raises the declared allocation to 100,000
and obtains a new request binding. No clipped decomposition or mathematical
negative is substituted. All 17 code/project dependency hashes, including the
tool source, are identical between the two invocations.

The independent audit compares every source-H matrix entry with a separate
occupation-bit construction on each model, then checks all returned energies,
all physical-basis eigenvectors and every degenerate eigenspace projector.
It passes at dimensions four and sixteen, with sector dimensions `[1,2,1]`
and `[1,4,6,4,1]`. All 138 development and 85 reuse research files remain
unchanged after reopening without execution. Selected tool-call sampled RSS
peaks are 799,637,504 and 747,503,616 bytes. The actual full calls, failed
attempts, source/dependency bindings and numerical arrays remain in the
retained run roots; `transfer-exact-audit.json` records the exact-entry and
complete numerical audit outcome.

The broken-symmetry control uses the same frozen tool on the four-site model
with an added `X_0` term. The tool honestly declines its additive diagonal
search family. The separate exact checker gives `[H,Q]=-2i Y_0` for the prior
charge, not a global nonintegrability claim. This control and historical
reopening finish in 69.807 seconds. Both older Phase 1 tool versions reopen
with execution disabled and all 127 original research files unchanged, without
requiring their dependency closure to match the current library inventory.

## Final development gate

The corrected ordinary G0/G1 run passes in 325.229 seconds on the byte-identical
frozen source. Its complete source manifest remains unchanged after execution.
All classified executable sources, selected Julia dependency files, the
symbolic program manifest and its skill match the focused-qualified source.
Lifecycle, scientific-reference, TypeScript/DSH, privacy self-test/worktree,
local documentation links and diff-whitespace checks also pass. The test and
research workers have ended; their persistent source snapshots and complete
logs remain in the declared work root.

These finite tests establish no arbitrary-size Jordan--Wigner theorem, general
integrability classifier, thermodynamic phase, category realization, novelty,
release or new trusted checker written by the model. A failed quadratic or
charge decomposition limits that supplied method and proposal only.
