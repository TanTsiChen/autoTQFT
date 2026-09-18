# Numerical MPS and entropy: full-chain receiving

The receiving branch starts at published main `ea5ced44` and merges numerical
delivery `ad1f3657` as `ffec5148`, preserving its original history. This includes
optional MPS energy variance (`957005d3`), the general MPO compiler repair
(`4b507c1c`), their combined receiving (`112613e3`), and retained ED/MPS entropy
comparisons. The shared report correction is `e492053a`; the subsequent
physical-domain comparison repair is `049b4e96`, the final frozen executable
source. The delivery is accepted locally after the checks below. Remote
publication remains separate.

## Scientific and architectural review

All three additions serve the existing numerical research boundary:

- The compiler consumes the physical lattice contract, including actual term
  ordering, local spaces and JW strings. Exact local normalization reuse,
  shared site-operator names and native multi-coupling construction reduce
  repeated work and MPO storage without dropping terms or approximately
  compressing the operator. There is no constructor-name branch or requirement
  that the lattice proposer supply an executable MPO. TeNPy's documented
  [multi-coupling split](https://tenpy.readthedocs.io/en/v1.0.6/reference/tenpy.networks.terms.MultiCouplingTerms.html)
  is a representation heuristic, not a Hamiltonian symmetry or solvability
  assumption. The installed implementation and complete small-action controls
  qualify its use here; the split is not claimed to minimize bond dimension.
- Energy variance is an optional same-state diagnostic using native centered
  contractions. Explicit scalar offsets, normalization, signed roundoff and
  estimated cost remain visible. Excited states can also have zero variance;
  a small value does not establish ground selection, a complete manifold,
  gap or accuracy of another observable. It adds no mandatory convergence gate.
- `compare_measurements` consumes original scalar measurements and their
  bound state, region, sector and quality context. Fixed-problem refinement,
  same-state region changes and geometry changes remain distinct. Complete
  sector partitions retain their actual physical domain instead of an anchor
  momentum block. Incomplete partitions, failed measurements and missing
  fermionic parity evidence retain their limitations. Empirical agreement is
  not a state-error bound, an extrapolation or thermodynamic TEE.

No category semantics, lattice contract, solver algorithm, admission rule or
scientific role boundary changes. C remains the existing minimal execution
tool. These capabilities are optional and impose no exact-solvability
requirement. Kernel correctness, retained evidence and autonomous research
usefulness remain separate propositions. The numerical owner's actual-role
evaluations support their declared finite decision tests, not a general
learning or latency claim.

## Receiving corrections

The shared research-report renderer previously treated every entry under
`size_analyses` as a spectrum. A valid entropy comparison rendered as
`plans None, prefixes all returned`, hiding the selected pure states and
regions. The report now renders the original quantity, comparison mode and
sample selections. Its section title includes measurement comparisons. The
existing public handoff test reproduces the misleading view before the repair
and passes afterward; it also checks that target comparison rejects using the
entropy analysis as closed-surface spectral evidence. No measurement or
analysis bytes are rewritten.

An additional public-interface control finds a false refusal in refinement:
two separately retained partial-sector comparisons of the identical saved
block cannot be compared because their resource references differ. The repair
compares the declared charges, translation axes and labels of the actual
retained blocks. It also recognizes an identical single block supplied directly.
Different momentum blocks and partial-versus-unsplit spaces remain distinct.
The regression fails before the change and passes afterward, including these
negative controls. Original references, state precision and unresolved global
coverage remain in the output; no artifact format or historical bytes change.

## Qualification

On final executable source `049b4e96`, all 304 affected tests pass without
skips in 110.634 seconds; the complete driver takes 111.351 seconds with a
reported 366,804,992-byte child peak.
Coverage includes MPS, MPS observables, matrix-free ED, finite-size analysis,
the public numerical program, shared handoffs and minimal execution. Small
complete action tests include general long-range terms, all supported local
space families, real/complex arithmetic and graded/charged actions. No large
physical Hilbert space is diagonalized for this receiving.

The final TypeScript build and all 46 host tests pass, including actual
DSH/worker composition with a scripted model, in a 71.973-second host driver. The
first host driver omitted required local DSH settings and fails; its log is
retained. Supplying those settings fixes the test environment without changing
production code. Initial ordinary G0/G1 passes in 320.621 seconds; the final
gate after the physical-domain repair passes in 320.754 seconds with a
reported 2,664,464,384-byte child peak. These reruns are qualification of
successive code changes, not independent scientific evidence. Numerical
libraries receive four threads per child process; this is a development-test allocation, not a
production policy or a requirement that small operations use every thread.

Final original-evidence receiving passes in 24.174 seconds, with a reported
469,991,424-byte child peak:

- Two original Hu honeycomb MPS states pass the current public variance and
  local-observable comparison paths. Same-state independent Hamiltonian action
  agrees in variance within `1.76e-14` and energy within `3.56e-15`. Both
  variance values retain `roundoff_limited`; this receiving performs three
  new same-state measurements and zero new solves or jobs.
- The original 18-factor, six-state periodic compiler/C pilot reopens with
  compilation prohibited. Its finite variational result and convergence
  uncertainty survive unchanged. The numerical owner's prior physical-action
  and actual-job qualification is reused, not counted as another calculation.
- Text-only historical entropy comparisons preserve a coarse/refined spread
  of `0.00887476127` nats, a refined-endpoint spread of `3.32103e-6` nats, and
  a changed-region finite-subtraction spread of `0.65676395191` nats. At the
  explicitly chosen `1e-4` tolerance only the refined endpoints agree; none
  becomes thermodynamic gamma. Native state loading, compilation and solving
  are prohibited during these comparisons.
- The completed numerical owner's actual entropy role reopens all fifteen
  measurements and six comparisons. All six report entries show their actual
  sample selections. Its original provider interruptions and continued work
  are not reclassified as uninterrupted execution.
- PR #51's earlier actual nine-role E2E reopens through the public linked
  report on the integrated source, with numerical solves, native loading and
  compilation prohibited. This is historical compatibility receiving, not a
  newly executed model-driven E2E on this head.

The same-state/pilot check preserves 103 original files; the entropy and
actual-role check preserves 271 original files. These sets overlap and must
not be summed as independent evidence. All comparisons refer to their original
states and retain finite-space, sector and state-quality scope.

## Coordination and next consumer

The published ledger prefix through event 2595 is unchanged. Fourteen incoming
numerical events are replayed through the committed writer as 2596--2609,
preserving sender completion separately from receiver acceptance. Event 2610
records full-chain acceptance and its final executable source and tests.

Concurrent theory work is inspected read-only at `dd60e2de`, including its
uncommitted DSH checkout-provenance work. That ongoing delivery is not silently
imported. The current public theory inputs and scientific-agent role isolation
remain the accepted main interfaces.

At closure the numerical worktree has begun uncommitted correlation and
structure-factor work on top of `ad1f3657`. That next increment remains with its
owner and is outside this acceptance.

Next, autonomous lattice research may use the repaired generic MPO consumer
when an earlier candidate merits numerical continuation; the historical
compiler refusal is no longer a current blanket capability limit. Numerical
methods continues to own convergence, useful correlation/structure-factor
extensions and method cost. Full-chain owns comparison, consequential feedback
and integration. Neither a larger-size campaign nor a new controller is
required to accept this delivery.

Evidence is retained under `WORK/numerical-mps-fullchain-izfeecjx`. Credentials,
provider configuration and local runtime paths are not publication artifacts.

## PR #52: actual E2E and selected-state correction

PR #52 publishes the initial receiving at `8fc4bbb4`. Its ordinary push gate
passes in 326.109 seconds. After PR creation, a freshly fetched PR-head
checkout passes 304 affected Python tests, 46 host controls, optional-tool
isolation checks and runtime preflight. The actual `gpt-6-astra`/`max` E2E
then completes nine roles in 6,332.379 seconds including preparation. It uses
an explicitly selected known complete-category calibration and an open lattice
brief. The lattice proposer chooses a familiar square-edge-qubit construction;
this is not a novel-model or causal research-improvement result.

The numerical role receives an independent finite-entropy question with no
supplied target answers. Two complete ED solves on 2x2 and 2x3 and two 2x2 MPS
solves retain ten measurements, one spectral size comparison and six entropy
comparisons. The inaccurate low-bond MPS and its dependent refinement both
remain visible, as does a corrected invalid operator request. No energy
variance was measured. The comparison keeps `INSUFFICIENT_DATA`,
`SUPPORTS_TARGET`, `COMPATIBLE_WITH_MULTIPLE_HYPOTHESES`, and `NOT_ASSESSED`
robustness separate. The final lattice proposer requests further independent
construction research after the one allocated research cycle is exhausted;
`research_round_limit_reached` is an operational pause after complete numerical,
comparison and feedback stages. It is not a physical conclusion.

An independent review subsequently reproduces a false refusal for region
comparisons of the same saved first sector-union column measured with different
spectral prefixes. Numerical-owner commit `76a70808`, a direct child of
`8fc4bbb4`, is received unchanged. It identifies the selected column in its
bound original frame, including declared complex coefficients, instead of
equating all context metadata. Unselected columns and coverage diagnostics do
not change that identity. Original precision and coverage remain unchanged in
the output. Independently solved frames, different selected columns and
different relative phases remain distinct; no state-equivalence solver or
artifact format is introduced.

Both delivered regressions reproduce the expected false refusal on `8fc4bbb4`
and pass on `76a70808`. All 143 public numerical and shared-handoff tests pass
in 20.210 seconds. The regressions include text-only history with state loading,
Hamiltonian compilation and solving prohibited, negative state-identity
controls, and unavailable measurements with explicit coefficients. The real
nine-role E2E above belongs to the earlier head; qualification of the correction
is recorded separately and must not be presented as a fresh model-driven E2E.

Publication and follow-up evidence is retained under
`WORK/numerical-mps-pr-7b7o7n_6`. The initial local E2E summary helper assumed
ED spectra for MPS candidates and raised `KeyError: energies`; its corrected
read-only summary keeps method-specific energy fields. This is a receiving
harness correction, with no change to production code or original science.
