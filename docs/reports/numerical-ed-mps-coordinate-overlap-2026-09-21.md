# Selected-coordinate ED/MPS reference comparison

## Result and scope

After PR #61 merged into main `abef1744`, numerical development at `85a90e2b`
removes a reproduced representation cost in the existing `ed_overlap` owner.
The original Hu checkerboard 4x4, N=4 ED frame has 35,960 physical coordinates,
whereas its complete Hilbert space has 4,294,967,296 coordinates. Expanding
the MPS into the latter representation made a useful ED reference comparison
impractical. The replacement contracts the original selected coordinates and
keeps all omitted weight in the span distance.

All 228 affected native/public/consumer tests pass. One actual same-Hamiltonian
DMRG job, original ED comparison, independent amplitude/projection checks and
completed-study reopening pass. This qualifies a tool capability, not a phase,
convergence, general agent autonomy or new eigensolver result. Theory PR #60
and the separate non-self-dual prediction-profile handoff remain outside this
implementation.

## Calculation and scientific boundary

The native finite MPS is copied and right-canonicalized through TeNPy with
zero singular-value cutoff. Sorted original ED coordinates determine physical
digit prefixes in the declared chain order. Ordinary matrix multiplication
contracts those prefixes; results return in the original ED row order and
preserve the MPS phase. A right-canonical suffix is an isometry, so a discarded
branch contributes the norm of its prefix vector directly. Disjoint branch
norms accumulate with `hypot`, without a complete ket or subtraction of nearly
equal probabilities. Normalization includes selected and omitted coordinates.

The existing standard SciPy SVD identifies each selected ED span's rank and
projector. The final distance combines the selected-coordinate residual with
the omitted norm. Original ED columns, sector and spectral evidence remain
unchanged; a low distance does not establish that a chosen span is the physical
ground manifold. An incomplete sector selection is not silently renormalized.

The public measurement arguments and scientific result fields are unchanged.
`max_dimension` now scopes the actual retained ED coordinate count. Memory
estimates include native tensors/canonicalization, batched prefixes and ED/SVD
workspace. They arrange concurrent execution; even an initial estimate of one
byte does not refuse or shorten this measurement. The estimate's representation
breakdown uses `coordinate_workspace_bytes` in place of
`full_ket_workspace_bytes`; original historical records remain readable.

There is one comparison path, no new production module, schema, controller,
solver or approximate MPS compression. The implementation adds 33 net production
lines across two existing files and 87 net test lines, with no executable file
increase. Dense batched contraction and standard SVD still scale with the
retained ED coordinate count, bond dimensions and requested span width; this is
not a size-independent operation. Persistent measurement submission is unchanged.

## Qualification

The frozen producing source was `85a90e2b0e0ad1f27ce7dce5f5ecdcf0b3cbaa9d`.
The qualified shared runtime was reused, with four standard-library threads
configured before imports. Native tensors and ED arrays use double precision.

- Complete small-vector controls cover spinless/spinful fermions, hard-core
  bosons, finite-cutoff bosons and spin 1/2, 1 and 3/2. They check complex phases,
  unsorted coordinates, original-state immutability, rank-deficient/nonorthogonal
  reference spans and a retained omitted amplitude of 1e-12. Probability
  subtraction would round the last example to zero.
- A 64-site product control has an unaddressable full ket but succeeds with
  one or two ED coordinates, including an unsorted uint64 index of 2^64-1.
- The actual small public ED/DMRG route checks a four-coordinate charge sector
  inside a 16-dimensional space, original archive bytes, history reopening and
  the separately declared coordinate-count scope. Complete-ket calls are
  prohibited during measurement.
- `mps_test`, `mps_observables_test`, `numerical_program_test` and
  `study_handoff_test` pass: 228 tests in 73.668 seconds. This includes existing
  actual native solves, retained measurements, failure cases and consumers.

The representative Hu control reuses the original 16-state 4x4, N=4 ED archive
from the completed finite-modular follow-up. It submits one native DMRG job
through C, with chi_max=16, svd_min=1e-14, max_sweeps=6, max_E_err=1e-12,
max_S_err=1e-11 and seed=23. TeNPy 1.1.1 stops after `sweeps > max_sweeps` and
records seven completed sweeps. The driver's phrase "six-sweep" refers to the
requested option; the retained native progress and summary give the actual
count. Startup and sweep output were reviewed. No new ED calculation or LLM
role was launched.

The original `adcc1b21` estimator was also evaluated on this same retained MPS,
ED frame and prefix request [1, 2, 4, 16], without attempting its full-ket
allocation:

| Quantity | Observation |
| --- | --- |
| Old full-ket contraction estimate | 1,031,307,880,490 bytes |
| New contraction estimate | 626,732,010 bytes |
| Complete public measurement estimate | 688,073,706 bytes |
| Public measurement elapsed time | 0.40545 seconds |
| Qualification driver peak RSS | 475,971,584 bytes |
| C DMRG job elapsed / sampled peak RSS | 16.374 seconds / 310,755,328 bytes |
| Native product-MPS amplitude comparisons | 16; maximum error 1.42e-16 |
| Norm outside the complete fixed-N coordinates | 0 |

Independent native product-state overlaps check actual amplitudes; a separate
Gram-system projection agrees with all four reported span distances to within
1e-12. Full-ket expansion was disabled. These are measured new-path costs and
matched estimates, not a measured speedup over an executed 1 TB baseline.

The coarse MPS remains unconverged: energy is 0.09611 above the first retained
ED value, and distances to q=1,2,4,16 spans are approximately 0.93863, 0.93856,
0.74824 and 0.45657. The output preserves that limitation. A successful
comparison does not declare the candidate correct or the reference span
physically complete; refining this state is an agent research choice.

## Evidence, retention and next boundary

`WORK/numerical-ed-mps-overlap-27sy977z` retains the pre-change baseline,
qualification drivers, original estimator, logs, actual C job, original
retained ED arrays, native MPS, comparison and closeout record. `hu-01/result.json`
contains the measurement and independent checks; `closeout.json` records the
matched costs, preservation and byte-checked staging cleanup.

All 100 public scientific files reopen after cleanup with solving and state
loading disabled. The complete 118-file study remains byte-identical. Nine
duplicated input-staging files totaling 89,384,332 bytes are removed only after
comparison with their retained counterparts. C archives remain for receiving
and reconnection. Compute and passive progress observers have exited; the
disposable frozen checkout is retired after its consumers finish. The producing
source remains Git-recoverable and the qualified shared environment is reused.

The existing numerical agent can request this comparison without a new policy
or special model instruction. Further bond/measurement convergence and choice
of ED, DMRG, geometry or stopping remain its research decisions. A new developer
work unit needs a reproduced defect or actual missing capability, rather than
another mandatory model/size campaign. Local qualification, publication and
independent receiving remain separate milestones.
