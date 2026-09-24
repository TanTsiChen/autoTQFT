# Finite-MPS entropy judgment and PR #62 receiving

The finite entropy-subtraction capability unit closes on executable source
`81bfdbf897a75286f3dce4d55c32dfade5cad4b9`. One actual numerical role chooses
its own ED reference, MPS parameters, physical regions, refinements and stopping
decision. Independent receiving supports its finite accuracy claim and its
refusal to identify a microscopic subtraction with thermodynamic TEE. This is
a method-directed capability test, not unrestricted model discovery, universal
autonomy or evidence of a causal learning advantage.

The separately requested review of merged [PR #62](https://github.com/TanTsiChen/autoTQFT/pull/62)
finds no actionable numerical correctness or design conflict. Its exact
merge-equivalent source passes 19 selected controls, including actual native
ED/MPS execution and retained-history consumers. The scientific role above
uses the numerical branch, not the PR merge; these qualifications are separate.

## Selected question and execution

Reuse the reviewed Hu honeycomb hard-core-boson Hamiltonian on a 4x2 periodic
lattice, 16 sites at particle number four. The role receives the physical
definition and a finite-MPS entropy-subtraction accuracy question, without
previous numerical states, spectra or expected topological answers. Requested
accuracies are 1e-6 in total energy and 1e-4 nats in the selected subtraction.
It may choose affordable ED itself. Six solves are an allowance, not a quota.

The role chooses a contractible elementary hexagon, partitioned into three
adjacent two-site arcs: `[3,10]`, `[1,2]`, `[8,9]`. It computes the seven
Kitaev-Preskill terms on the same pure state. An independent full selected-sector
ED reference has dimension 1,820; other particle numbers remain outside scope.

| Experiment | Calculation | Native sweeps | Absolute energy discrepancy | Finite subtraction discrepancy |
| --- | --- | ---: | ---: | ---: |
| p0001 | Complete selected-sector ED | — | Spectrum agrees with independent reference within 1.25e-14 | Reference |
| p0002 | MPS, chi_max=32, seed=17, max_sweeps=30 | 31, unstable | 6.63e-5 | 1.59e-4 nats |
| p0003 | Warm start from p0002, chi_max=64, max_sweeps=80 | 81, unstable | 2.21e-8 | 2.30e-5 nats |
| p0004 | Warm start from p0003, otherwise same options, max_sweeps=400 | 296, stable | Roundoff, about 2e-15 | 8.39e-10 nats |

p0003 also disables the warm-start mixer and native `P_tol_to_trunc` adaptation;
the role does not attribute its improvement solely to bond dimension. It keeps
the standard local solver, with dense Hermitian ED below local dimension 400,
Lanczos `E_tol=1e-13`, `P_tol=1e-14`, `N_max=80` and reorthogonalization.
The final two runs retain the full attainable fixed-charge Schmidt rank 46.
No project eigensolver or parameter default changes.

The consequential decision is the extra refinement after p0003 already meets
both requested scalar tolerances. The role notices component entropy errors
up to 3.99e-4 nats cancel in the subtraction. p0004 changes only sweep effort;
the final seven component errors are below 1.40e-8. Direct ED overlaps distinguish
the ground ray from the close two-state span. Final ground-ray distance is
4.21e-8; independent original-H residual is 1.27e-9. Energy, zero discarded
weight and native convergence are not treated as substitute accuracy tests.

The role uses existing C jobs for four solves and three native TEE measurements,
with four threads per job. It reads initialization and intermediate sweep
output, records reviews, and collects all seven jobs. Native MPS solve times
are 10.94, 25.02 and 46.71 seconds; the whole role completes in 982.809 seconds.
Four recoverable request errors remain in the transcript: sector comparison
scope, unsorted region indices, an unsupported persistent overlap estimate,
and an absent JSON selector. None changes the physical input or consumes an
extra solve. The separate denied policy canary is not a scientific failure.

The launcher has a 32 GB pool and a separate **explicit 4 GB per-study ceiling**.
This latter setting is a test-harness restriction, not a memory estimate or
the project default. The role observes it; every request is at most 1.5 GB,
so it does not constrain the selected calculations. Do not describe this
episode as exercising 32 GB jobs. Future unconstrained local capability tests
should omit that additional ceiling. Estimates remain concurrent-execution
requirements with headroom, not scientific selection or termination rules.

## Scientific interpretation and independent checks

The final ground-state subtraction is 0.02504974220 nats; independent ED gives
0.02504974304. Repartitioning the same six-site union and exterior into adjacent
arcs `[10]`, `[2,3]`, `[1,8,9]` gives 0.02106194357. The approximately 0.004
change is microscopic partition dependence, much larger than the numerical
uncertainty. The role therefore leaves `thermodynamic_gamma` unset. The width-two
torus and one-bond regions provide no demonstrated separation of physical
length scales or two-direction thermodynamic trend.

A separate complete local-algebra probe of the finite low pair finds scalar
onsite density but bond witnesses with deviations 0.13473 and 0.07488. These
are finite local distinguishability observations, not proof of spontaneous
symmetry breaking or exclusion of intrinsic order at larger sizes. The role
does not choose thermodynamic GSD from an isolated gap, average different pure
states into an entropy, or force MES/S/T extraction. It stops after four solves
because the selected accuracy question is answered; further bulk research
requires different evidence, not expenditure of the remaining allowance.

Independent receiving reuses the original QuSpin Hamiltonian, complete
selected-sector spectrum and retained reference vectors. Explicit small-system
Schmidt decompositions check every measured entropy; direct physical overlaps
and local witness contractions check all nine measurement artifacts. The 15
state/region/prefix checks pass; maximum same-state entropy discrepancy is
1.34e-15. Original study files remain unchanged. Six additional controls on
earlier coarse/refined MPS test KP and LW combinations and cancellation without
a new solve. Those controls qualify contractions, not macroscopic region geometry.

Before this episode, receiving upstream `8347d084` corrects obsolete tests that
expected resource shortages to raise errors. The old test fails reproducibly;
all seven selected public/native controls pass afterward. G0/G1 passes on
`81bfdbf8` in 451.324 seconds. No production kernel, controller, role instruction,
state format or evidence-binding mechanism is added in this unit.

## PR #62 design review

Review merge `036813528dfcc78602b0c2e5a043c48daec8c9bc` against first parent
`38cc20a6295fb9e471db0cf27d470c0517bda1f6`. Tests run on the identical clean
tree `24ea69a3ba7bc3d9701e7f0189d82d1e49a7d451` at head `d6acfdee1b8e8a5531d821a6398ebc946b1794f4`.

- Same-model history uses the existing handoff; changed models start fresh.
  Original failures and target exposure survive. The role still selects its
  calculations, and informed or undeclared history cannot become a blind input.
- Requirements, optional explicit ceilings and current pool capacity remain
  distinct. Temporarily unadmitted requests stay prepared for later submission.
  Estimates do not truncate the scientific request or stop a running task.
- Cheap charge counting only tightens conservative workspace estimates. Its
  crossover is not a physical-sector or measurement-precision cutoff.
- ED/MPS comparison contracts original selected coordinates and retains omitted
  MPS weight, rank and spectral-coverage qualifications. No renormalization hides
  leakage; completed readers do not require today's runtime identity.
- Native variance keeps the same double-precision centered contraction, uses
  standard sparse MPO addition and existing measurement jobs, and retains
  signed roundoff and native Krylov diagnostics. Small variance does not prove
  a correct ground state. No custom eigensolver or new controller is introduced.

All 19 selected controls pass in 18.764 seconds; source HEAD/status are unchanged.
The later numerical complex-action comparison `fb4ca55e` is explicitly outside
this PR, not lost during merging. Non-self-dual physical interpretation remains
a separate extension needing theory co-review. No remote comment or source fix
is needed for this review.

## Evidence and lifecycle

Retain `WORK/numerical-entropy-judgment-1vyktg4b`: prospective inputs, original
failure and receiving logs, role transcript/state files, C jobs, independent
checks, G0/G1 output and `pr62-review/`. Reuse the existing source and qualified
runtime; the producing source remains recoverable from Git. Original reference
evidence stays in `WORK/numerical-stable-capability-5mf2tspl` and
`WORK/numerical-dmrg-observable-tnzneadk` under their existing retention scopes.

After workers and observers exit, remove only byte-checked duplicate input
staging and the completed disposable role home: 724,813 bytes. All 556 retained
scientific/job/session files remain unchanged. Public receiving reopens 42
files and all 13 report links with solves and state loading disabled. No runtime,
original numerical state, negative attempt or shared dependency is removed.

The next extension still needs a demonstrated unsupported operation, accuracy
failure, measured cost obstacle or consequential agent-judgment question. This
positive finite episode is not a new all-model/all-size release prerequisite.
