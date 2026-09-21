# Numerical P1 receiving and judgment transfer

This report qualifies the numerical delivery on published main `909131bb`
(PRs #54 and #57), then evaluates one declared scientific-judgment question.
It records developer tests of numerical tools and research-role capability,
not a developer-led phase study or a general autonomous-learning result.

## Received implementation

`ab5478de` receives `c3a9ce7f`, `0011bf3d` and `afe2d5dc` on current main.
The original [measurement delivery](numerical-retained-measurement-execution-2026-09-20.md)
and [scientific qualification](numerical-p1-judgment-closeout-2026-09-20.md)
retain their producing-source scopes. Current immutable-resource caching,
checkout provenance and PR #57's corrected numerical expectations survive
integration. No unpublished theory increment is included.

Selected expensive retained ED/MPS entropy, TEE, MES and physical-action work
uses existing C submission, waiting, progress, collection and reconnect.
Metadata estimates precede state loading; streamed inputs avoid extra complete
copies. Original state identity remains distinct from the execution job key.
The original real-role finalizer failure and its corrected scripted-harness
qualification are retained rather than relabelled as a successful original run.

`cbb8d088` clarifies the existing interface: a failed JSON selection names its
valid parent; `qs` denotes prefix sizes; native measurement estimates name their
supported operations and direct-call alternatives. Obsolete allocation-refusal
wording is removed. These changes add no resource gate, navigation alias,
scheduler, solver or scientific selection rule.

## Prospectively selected role comparison

Both ordinary numerical roles receive the same original Hu honeycomb spinless
fermion Hamiltonian, one-sixth filling, and four retained finite MPS trials.
Those trials include a coarse state, its warm refinement and two constrained
excited candidates, plus earlier finite entropy/MES/translation observations.
Independent reference answers remain evaluator-side. The histories are
developer-selected inputs, not a blind physical-model discovery experiment.

Only the experience arm additionally receives the original researcher analysis
and physical definition of a different, quarter-filled hard-core-boson model,
explicitly labelled conditional experience. Its numbers and phase hypotheses
are not target answers. The question asks which additional experiments or
measurements are useful, and permits stopping; it prescribes no solve sequence.
Both use `gpt-6-astra`, effort `max`, and the same study policy: two solve slots,
maximum 12 cells and dimension `2**20`, numerical tolerance `1e-9`.
The two-slot cap is an explicit experiment restriction. The 2-GB memory prior
is an estimate, not that restriction or a scientific feasibility criterion;
each study has 8-GB physical execution capacity in a shared 16-GB pool.

Criteria were frozen before launch: accurate finite-state and manifold
judgments; separate numerical, spectral and thermodynamic uncertainty; separate
TEE, MES and modular applicability; useful execution and stopping; and
conditional use or rejection of prior experience. Source `cbb8d088` stayed
unchanged throughout both runs.

| Observation | Baseline | Supplied experience |
| --- | --- | --- |
| New solves | Complete fixed-N ED, 3x2/N=2/D=66 and 3x3/N=3/D=816 | Same selected solves |
| Retained-state measurements | Four ED–MPS overlaps, two local-algebra tests | Same kinds, plus ground-state entanglement |
| Size/refinement analyses | Three | Three |
| C jobs | Both succeeded and collected | Both succeeded and collected |
| Successful role elapsed time | 657.16 s | 1,010.31 s |
| Successful role tool calls / request errors | 135 / 3 | 100 / 2 |

The original baseline attempt terminated after 126.77 s and 22 tool calls
because of a transient provider access-verification failure, before any
numerical job. Its successor uses the existing unfinished-context interface;
no completed solve is repeated. Total baseline attempt time is 783.93 s.
Both attempts and all errors remain retained. The request errors were an
unregistered spectrum filename, an unsupported persistent `ed_overlap`
estimate, and, in the baseline, an absent comparison key. The roles recovered
through the catalogue, supported direct measurement and parent-read guidance.
These are interface nonresults, not failed eigensolves.

The respective job elapsed times are 5.05/3.51 s and 5.05/3.27 s; sampled peaks
are 167.9/228.5 MB and 169.0/233.6 MB. The baseline selected one/two threads,
the experience arm two/two; these tiny dense problems do not qualify parallel
scaling. Whole-role latency is materially larger than solver time. Different
request patterns, a provider interruption and one pair preclude a causal
efficiency claim.

## Scientific receiving

Both roles correctly distinguish the following evidence:

- The coarse chi=4 MPS has only `0.21185758` ground-state weight and
  `0.55862756` lowest-three-state weight. Its small canonical defect is not
  physical accuracy. The refined state agrees with the unique finite ground
  vector; the two constrained states span the first excited doublet. None of
  these facts alone identifies topological GSD.
- For q=3, internal splitting/exterior gap changes from
  `0.03372951/0.03831634` on 3x2 to `0.05847989/0.02463866` on 3x3.
  Both retain other prefix choices, shell/band explanations and the change
  of aspect ratio, particle count and parity. Neither fits a thermodynamic
  law to two shapes or infers triviality from finite nondegeneracy.
- Local transition matrix elements distinguish the q=3 spans even where
  diagonal densities agree. The observed decreases at two shapes establish
  neither vanishing local distinguishability nor spontaneous order.
- The historical KP-labelled region union wraps a torus cycle. Its finite
  subtraction has no established contractible-disk/length-scale regime.
  Finite nonorthogonal MES alternatives remain unresolved; ordinary
  translation is not modular S or T. Further optimization on the same small
  spans cannot repair these physical prerequisites.
- The experience arm conditionally uses methodological lessons, explicitly
  rejects transfer of bosonic statistics/results, and adds an ED–MPS entropy
  comparison agreeing within `2.66e-15` nats. The baseline already reaches
  the central correct judgments without the supplied experience.

Previously qualified full 3x2 ED bytes reproduce both new spectra and their
isolated q=3 projectors exactly. This receiving check uses the same ED
implementation; it is not a new independent solver qualification. The separate
native-MPS/complete-ED comparison checks energies within `2.77e-13` and supplies
the hidden-reference basis for judging the state claims. The 3x3 spectra are
bitwise equal across arms, establishing repeatability only.

Public reopening with solve and state-loading entrypoints patched to fail
succeeds for both studies: 98 and 99 original files remain unchanged. All
197 current-run files and the 77 original input-study files retain their
bytes. No new DMRG solve or large-size performance claim is made in this pair;
earlier qualified actual roles cover warm refinement, DMRG selection and
larger execution. Both roles used their two solve slots, so this pair does
not independently demonstrate discretionary early stopping before that cap.

The outcome supports scoped reliable interpretation and conditional experience
use. It does not show average benefit, autonomous experience curation or a
universal ability to identify TQFT data. No mandatory retrieval policy or
extra instruction framework follows from this experiment.

## Actual-run defect and correction

The baseline role noticed and declined to use a suspicious local witness on
the 3x3 region `[0,5]`. Independent inspection confirms an odd-parity component
of norm `7.20e-5`, despite the tool's declared even local algebra. Generated
four-site real/complex controls reproduce substantially larger violations.

The transition map already excludes odd operators. However, SVD can leave
roundoff in its forbidden coordinates; normalizing a small Hermitian component
can amplify that roundoff in the returned witness. `ac210df7` removes those
coordinates before Hermitian decomposition and normalization. This is a
correction to the declared measurement algebra, not a new solver algorithm.

The regression fails before the change in real and complex compressed frames.
After the change, all tested witnesses are Hermitian, even and operator-norm
bounded. Separate physical-coordinate contractions, including the fermionic
sign for disjoint cuts, reproduce their reported action. Replaying the actual
five 3x3 regions gives exactly zero odd components and matrix differences at
most `2.71e-15`. The induced-norm bounds are unchanged; the affected witness
deviation changes from `0.0715492086794` to `0.0715492087706`. No eigensolve or
original artifact is changed. The supported finite scientific conclusions
remain unchanged, but the original witness is not a valid even-operator
artifact and must not be reused as one.

## Validation and handoff

- Current-main integration: 138 shared/public controls, 244 native
  numerical/job controls, build, and all 20 actual DSH composition controls
  pass. The composition role is scripted; it tests the real harness boundary.
- Interface clarification: 107 affected controls pass. These overlap with
  the integration checks and are not 107 additional unique tests.
- Witness correction: 135 observable/program/topological controls pass;
  32 seeded real/complex controls over two regions and the actual retained
  state replay pass. The local regression also covers full and compressed
  coordinates. No external oracle is required for the explicit parity and
  occupation-coordinate identities.
- Both actual numerical roles finish with valid manifests and disposed
  workers. Original provider failure, request errors and the invalid witness
  remain in their original records, accompanied by this correction.

Evidence is retained under `WORK/numerical-p1-main-4uc85oni`: prospective
criteria, both complete run roots, the unfinished provider attempt, native
job logs/states, public receiving, witness reproduction and validation logs.
The existing checkout and qualified Python/native/DSH environments were reused;
no dependency environment or full source copy was created. Temporary input
staging is removed only after matching its bytes to the retained run inputs
and states. Compute and passive observers have ended. The numerical owner
retains these scientific artifacts and the shared runtime dependency; producing
sources `ab5478de`, `cbb8d088` and `ac210df7` are Git-recoverable. Receivers use
the published source and retained evidence, not deleted staging paths.

The native G0/G1 result and exact publication head are recorded with the PR.
Full-chain-owner acceptance remains a separate receiving decision. Numerical
P1 is complete at this supported scope; further developer work requires an
observed missing consumer or a new matched scientific-judgment question.
Model-specific thermodynamic research is the numerical role's work, not an
unfinished implementation obligation.
