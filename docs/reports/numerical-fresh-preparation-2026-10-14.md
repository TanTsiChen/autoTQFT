# Fresh physical-input preparation and method-choice qualification

## Outcome and scope

Two focused research questions complete on clean, unchanged scientific source
`01eaa647cf41960c97c6f3cc1d841b76d5a14429`, the reviewed implementation in #280.
Both start from the current physical Hamiltonian and conditions, without
supplied states, model names, target categories, expected degeneracies or
reference numerical answers. The evaluator identifies the input as the original
honeycomb spinless-fermion Hamiltonian, without flat-band projection.

The questions deliberately qualify different responsibilities:

- **Preparation:** the caller requests native finite-MPS low-energy states on
  a supplied 3 by 3 torus. The agent chooses initialization, solve parameters,
  reference calculations, measurements and stopping. This does not demonstrate
  an autonomous choice to use DMRG.
- **Method selection:** a supplied 6 by 3 torus has no prescribed method or
  next calculation. The agent chooses practical ED, smaller comparison
  instances, boundary and local-operator checks, MES and conditional modular
  extraction. This does not demonstrate resource-limited switching to DMRG.

Only the finite shape differs between the two physical inputs. The condition
is exactly N = number of cells / 3, not one-third filling per site. It resolves
to three particles on 18 modes and six particles on 36 modes, with fixed-charge
dimensions 816 and 1,947,792 respectively. Supplied target sizes are not
autonomously selected sizes. The input and question hashes remain unchanged.

The existing ordinary-file host, detached commands and qualified native
environment are reused. No numerical algorithm, tolerance, method-mode layer,
physical threshold or research-role instruction changes. The only proposed
help correction names the actual memory operation and distinguishes ED and MPS
entropy arguments/results. The live tests used the original help, not that
later correction. Release #136 remains open.

## Native preparation: observations and decisions

The agent independently transcribes the small occupation-basis Hamiltonian,
including fermionic exchange signs. Its matrix differs from the qualified
action by at most 1.11e-16. Complete double-precision diagonalization supplies
all 816 energies. This resolves small-system ordering and multiplicities;
accurate individual returned pairs alone would not do so.

Native TeNPy two-site DMRG starts from fixed-charge product states. Excited
seeds receive four native random-gate steps with an initial bond cap of eight.
A separate seed supplies an independent ground-state check. Neither ED
amplitudes nor pre-existing MPS enter native initialization.

A bond-12 pilot and subsequent bond-32 runs are initially inaccurate, despite
good mutual orthogonality. The agent derives the exact maximum fixed-charge
Schmidt rank, 20, and correctly declines further bond growth. It instead
continues the retained states with more sweeps and a larger allowed native
local-Lanczos iteration count, refining each orthogonality reference before
the next constrained solve.

The final request uses `max_sweeps=160`, `max_E_err=1e-12`,
`max_S_err=1e-8`, `chi_max=32`, and native Lanczos
`N_max=N_cache=80`, `reortho=True`, `E_tol=1e-13`.
These are this agent's experimental settings, not new project defaults.
The actual maximum bond remains 20.

| Native target | Energy error against complete ED | Physical residual norm | Recorded sweeps | Native stability |
| --- | ---: | ---: | ---: | --- |
| Ground state | 1.39e-13 | 1.28e-7 | 99 | true |
| First excited state | 1.20e-11 | 1.04e-6 | 156 | true |
| Second excited state | 5.88e-11 | 2.99e-6 | 161 | false |
| One ray in the next sixfold eigenspace | 1.21e-10 | 3.26e-6 | 161 | false |

The two false native flags are preserved. Complete ED, physical residuals and
measured observables support the stated finite accuracy without claiming the
requested native convergence flag. The fourth ray is compared with the entire
sixfold eigenspace, not with an arbitrary degenerate eigenvector. The independent
ground preparation has overlap magnitude approximately 0.99999999999984 with
the refined ground state.

Saved native states are reloaded and checked through actual measurements:
charge, energies, Gram matrices, densities, correlations and both von Neumann
and Renyi-2 entropies. The two physical bands include a contiguous chain region
and a noncontiguous graded fermionic cut. The latter uses explicit untruncated
native swaps. Ground-state entropies are approximately 2.00315 and 1.84790 nats;
these are ordinary regional entropies, not TEE. Across the returned states,
the largest entropy error relative to the exact projected eigenstate is
1.42e-5 nats, while native contractions and independent calculations on the
same approximate ray agree near floating-point precision.

The final physical judgment separates state accuracy from phase evidence.
On this 3 by 3 torus, the lowest-three width is 0.05847989 and its exterior
separation is 0.02463866; the full projected site densities are not scalar.
The agent does not claim a well-isolated topological triplet, invent a bulk
exclusion, or force modular analysis onto this preparation result. It stops
further sweeps as unhelpful for the finite question and identifies size/shape
information as the useful next physical uncertainty.

## Unprescribed method: actual ED research

The agent chooses ED because the supplied fixed-charge instance is practical.
After small complete references, it examines all 15 momentum sectors on 5 by 3
and all 18 on 6 by 3. Each block requests four states; the original larger scan
returns 70 of 72 requested columns. It preserves these partial returns.

The important 6 by 3 block initially has only three states. A separate native
generalized-Davidson command reuses those same-Hamiltonian columns and returns
the fourth state. This tests the candidate's boundary without doubling every
window. Another partial block lies above the relevant global exterior; the
agent does not finish an irrelevant request merely to fill a table.

| Torus | Fixed-charge dimension | Lowest-three width | Exterior separation |
| --- | ---: | ---: | ---: |
| 3 by 3 | 816 | 0.05847989 | 0.02463866 |
| 4 by 3 | 10,626 | 0.01807260 | 0.02293071 |
| 5 by 3 | 142,506 | 0.01773373 | 0.03082227 |
| 6 by 3 | 1,947,792 | 0.02902352 | 0.01118807 |

The three lowest 6 by 3 energies are -14.341482652789, -14.326225411757 and
-14.312459133957. The next global pair is near -14.301271064126. The recovered
fourth state in the first three states' momentum block is higher, at
-14.262874726335. These are numerical lowest-window coverage arguments, not
rigorous eigenvalue-counting certificates.

Further calculations use full projected local operators, density correlations,
an open-boundary 4 by 3 comparison and a separate noninteracting shell control.
The agent distinguishes a neutral fixed-charge separation from a charge gap,
an edge excitation from a bulk gap, and fixed-width length growth from a
two-dimensional extrapolation. Nonmonotonic spectral and local-operator trends
remain visible.

The selected lowest-three spans receive physical two-cut and three-cut MES
analysis. Raw nonorthogonal MES rays and overlaps are retained, without
unitarization or fitting to theoretical answers.

| Measured diagnostic, Frobenius norm | 4 by 3 | 6 by 3 |
| --- | ---: | ---: |
| Two-cut overlap unitarity defect | 0.11887 | 0.47260 |
| Three-cut S unitarity defect | 0.17209 | 0.93105 |

The smaller result supplies approximate three-sector Fourier-like evidence.
The thin 6 by 3 result is substantially less stable. Rather than treating it
as eigensolver failure or tightening state precision, the agent changes cut
terminations and width on the same saved span. Balanced displaced cuts preserve
the rays; a 24/12 rather than 18/18 partition changes the three-cut matrix by
1.50670 in Frobenius norm. The claimed local minima have positive tangent
curvatures in the agent's separate research check, with direct native entropy
agreement. Local stability is not global search completeness.

All nine conditional vacuum/attachment branches remain available. No branch
is selected by target proximity; no unique fermionic T, framing phase or
independent TEE is asserted. The final report supports a credible Abelian
topological candidate while withholding a clean universal modular-data or
thermodynamic identification. It explains the measured negative qualifications
rather than returning an uninformative unresolved status. Its proposed compact
tilted geometry is future research, not an implemented or pending calculation.

## Independent scientific and delivery receiving

Receiving evaluates the actual saved outputs, not only reports or successful
process exits. The following all pass:

| Independent check | Scope and result |
| --- | --- |
| Complete small reference | All 816 energies agree with the independent physical Hamiltonian within 7.11e-15. |
| Native MPS | 295 comparison groups over eleven initial/refined states: physical ket, charge, independent Hamiltonian residuals, exact eigenspace projection, Gram matrices, local observables and explicitly graded partial traces. Maximum compared-value difference: 1.51e-14. |
| Larger ED states | All 130 original 5 by 3 / 6 by 3 momentum columns and four recovery columns are expanded and tested against the unreduced fixed-charge action. Maximum residual: 9.98e-9; maximum Gram defect: 2.23e-13. |
| Smaller/boundary states | 22 saved columns plus complete small spectra. The cylinder's largest returned residual, 9.26e-8, remains explicitly above its requested 1e-8 target, not silently upgraded. |
| Local evidence | 228 comparison groups across four torus sizes, including full projected site operators, correlations, explicit JW products and structure-factor matrices. Maximum difference: 7.02e-14. |
| Original modular measurements | 49 comparison groups, including 18 selected MES entropies, physical cycles/regions, raw overlaps, phase conventions, the three-cut relation and all nine reported target spin branches. Maximum difference: 4.30e-13. |
| Additional cuts | 100 comparison groups independently check four changed partitions and their measured overlaps, entropies and conditional branches. Maximum difference: 5.38e-13. Independent physical partial-trace construction also reproduces twelve local curvature checks, with minimum curvature 0.3084 and maximum eigenvalue difference 1.52e-9 at step 1e-3. |
| Actual delivery | Existing public readers accept all 41 delivered text bindings; all 25 report links exist, all six original input/question files are unchanged, and both continuation records are delivered. |

The receiver uses independent physical-coordinate and graded-partial-trace
calculations. The extra local-curvature script is experiment evidence, not a
new production optimizer or acceptance threshold. The quoted counts are
comparison groups and checked columns; they are not a new aggregate unit-test
count.

## Operational observations and complete-path cost

Two preparation commands fail after preserving useful scientific output:
a guessed `mps_memory.solve` help attribute and an unsupported `n` argument
to `vectors.entropy`. The agent corrects them and reuses the complete ED and
pilot MPS rather than repeating those solves. The proposed help-only change
names `solve_requirements` and explains that ED returns both entropy fields,
whereas native MPS entropy selects its order with `n`. It adds no alias or
unified ED/DMRG interface.

One inference session ends with `WebSocket closed 1000`, reported by the
host as unavailable. Its accepted refinement command continues and completes.
The operator relaunches the same question, source and workspace without a
scientific hint, changed account or duplicate solve. This is disclosed manual
transport recovery, not uninterrupted or automatically recovered autonomy.
Existing timed pauses also wake without new output; elapsed walltime is never
treated as scientific failure.

| Observation | Preparation | Method selection |
| --- | ---: | ---: |
| First-to-last agent event, seconds | 2350.031 | 2076.257 |
| Submitted commands, including failed/help/report commands | 9 | 14 |
| Failed commands, subsequently recovered | 2 | 0 |
| Sum of command elapsed times, seconds | 551.202 | 1012.915 |
| Largest command high-water mark, bytes | 261718016 | 1134936064 |
| Tool calls | 208 | 162 |
| Runtime uncached input / output tokens | 531304 / 45552 | 393832 / 52244 |
| Runtime accumulated cached input tokens | 5054848 | 6013568 |

The 6 by 3 sector scan takes 844.390 seconds with a 611090432-byte high-water
mark and four configured threads; its separate two-thread recovery takes
73.584 seconds and 762855424 bytes. Native MPS refinement takes 454.623 seconds
and 238878720 bytes. These are command observations, not thread-scaling or
estimator-accuracy qualifications. The agents' rounded command reservations
are not outputs of a newly evaluated memory estimator.

Both questions share a deliberately four-slot local pool. Preparation waits
826.678 seconds for refinement capacity while the other arm's ED scan runs.
This is allowed contention between two independent tests, not a waiting-memory
refusal or evidence that one study naturally requires that queue. Measured
command times, overlap, waiting and inference/report work must not be added as
independent whole-episode durations. High-water marks exclude the agent host.

Repeated source reads and context reconstruction are substantial: the
preparation role receives 461,788 source characters across its invocations and
the selection role 401,018. Cached-token totals are repeated input, not unique
context sizes. Successful scientific decisions do not close the efficiency
question in #147. This unit does not introduce another manager or expand the
main instruction to compensate.

## Handoff, retention and remaining work

Original physical inputs, questions, native states, vectors, commands,
failed attempts, final reports, trajectories and independent receiving remain
in external work unit `numerical-fresh-preparation-20261014-xk88aphl`.
The final reports are
`arms/preparation/workspace/scientific_assessment_final.md` and
`arms/selection/workspace/scientific-assessment-final.md`.
The `review/` directory contains reproducible independent probes and receipts,
including `delivery-*-receiving.local.json`,
`received-additional-cuts.local.json` and per-role trajectory summaries.
Scientific arrays are not copied into Git or reports. The unit retains about
1.8 GiB of original arm data for receiving; its qualified source and environment
are reused. All scientific commands and invocation owners are terminal;
passive progress windows are closed after receiving.

The local help increment passes all 42 existing vector/state tests and the
ordinary common development gate. The experiments above used the original
immutable implementation; they do not establish a causal benefit from the
later help correction. Final document links, privacy, ledger and diff checks
are recorded with this work unit.

The next boundaries remain distinct:

1. Receive the full-chain-owned retirement of fresh old Study producers at
   their actual changed consumers. The
   [numerical entry audit](numerical-study-entry-receiving-2026-10-14.md)
   already identifies the necessary original reads and operator transitions.
2. Use these concrete trajectories for #119/#147/#148: clarify the reproduced
   help mistakes, reduce unnecessary repeated reading at the existing owner,
   and qualify a genuinely resource-relevant larger method decision when that
   question is selected. Do not force DMRG when ED already answers it.
3. Preserve full-chain comparison/proposer receiving and publication separately.
   This focused numerical result supplies no new target-comparison claim.
4. Run release #136 only on the integrated clean candidate, with the six
   original fresh Hamiltonian studies and actual consumer receiving. This
   paired single-Hamiltonian unit is not that campaign.

No remote issue is closed or PR merged by this unit. No automatic next
calculation is scheduled merely because this candidate has further physics
to study.

## Full-chain publication receiving — 2026-10-14

The complete local delivery `69741d2cc` is published separately above the
Study-entry audit, with original authorship and both checkpoint histories
preserved. The only executable-file edit remains the entropy docstring;
comparison of parsed code with docstrings removed confirms an unchanged
executable AST. Subsequent on-demand help reorganization is not included.

Fresh receiving on the publication composition reopens all 41 delivered text
files and 25 links, verifies the six unchanged inputs and all 23 terminal
scientific/report commands, and directly recontracts all eleven original MPS
against the qualified 816-dimensional physical reference. The original
295-group native/vector/graded-entropy check is rerun against these actual
outputs, with maximum difference `1.51e-14`. This supplements the original
large ED/MES receiving above without repeating its solves, large contractions
or agent inference. Original files remain with their producer.

The existing 42 state/vector tests, common publication gate, scoped links,
lifecycle and ledger-history checks pass. The two source-quality flags, manual
transport recovery, caller-selected MPS method/shape and absence of a
resource-limited method switch remain explicit. Updated-head independent
review precedes merge; the independent integrated release remains open.
