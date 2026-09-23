# Conserved native MPS measurements and finite topology

The next numerical capability review reuses the completed Hu ED comparisons.
Checkerboard finite S observations and honeycomb hard-core-boson S/twist
branches already have matched-convention evidence; they are not fresh missing
kernel tests. The remaining interacting-model MPS question concerns accurate
candidate states and useful finite measurements through the ordinary research
consumer. A positive applicable finite result, its numerical reliability and
its physical interpretation are separate obligations.

## Concrete measurement obstacle and correction

The original checkerboard 4x4, N=4 coarse chi16 MPS reveals a real planning
obstacle. The existing physical quarter rotation predicts 3,436,309,614,750
bytes for the native operation. The actual unchanged operation completes in
0.426 s with a 496,107,520-byte driver RSS peak. Its 220 adjacent exchanges
reach maximum bond 144. Independent occupation-coordinate permutation agrees
with the resulting state within 1.63e-14; no full physical ket is expanded.
This is an operation on a coarse variational state, not a modular or
ground-state claim.

The estimate had propagated unrestricted ranks through the swap sequence,
despite the state's exact native particle-number charge. For a physical cut
A in a declared diagonal-charge sector Q, its Schmidt rank is bounded by

`sum_q min(dim(H_A,q), dim(H_complement,Q-q))`.

Here the formula uses additive notation; product parity uses the corresponding
complementary sign. The existing complete sector counter also covers
simultaneous additive charges and product parity. It counts every allowed direction, including directions
with roundoff-sized amplitudes; it does not infer a smaller rank from a
singular-value threshold. For the 16/16 cut here the upper rank is 154.

The correction in `mps_observables.py` uses those existing counts at each
physical intermediate cut. It applies to exact region rearrangement,
candidate superpositions and charge-preserving physical circuits, including
their metadata-only preparation in `numerical_program.py`. Counter workspace,
dense SVD workspace, native tensors, simultaneous sources and spare capacity
remain included. Unrestricted states retain the unrestricted estimate.

For the identical original MPS and action, the corrected native-operation
estimate is 528,305,470 bytes. Estimation itself takes 0.119 s versus 0.00042 s
for the uninformative unrestricted forecast. The physical contraction,
double precision and retention of all nonzero singular values are unchanged.
No eigensolver, compression scheme, resource gate or controller is added.
Requirements estimates continue to arrange concurrent work; they are not
scientific feasibility decisions or termination thresholds.

## Qualification

Implementation source is `4ec668d9`, based on the previously qualified
selected-coordinate ED/MPS comparison. Two new controls pass in 0.835 s:

- Actual native conserved rearrangements in all seven finite local-space
  families agree with direct physical-coordinate actions. They cover complex
  amplitudes, simultaneous charges, parity, negative/nonuniform charge tables,
  intermediate tensor storage and unchanged source states.
- The 32-site regression preserves the unrestricted forecast while bounding
  the declared sector, including four-candidate superposition workspace.

All 230 affected MPS, observable, public numerical and handoff tests pass in
73.091 s; runner elapsed time is 73.812 s, with 422,281,216-byte peak RSS.

An actual public C measurement then submits the original coarse MPS rotation,
executes, collects and reopens 107 retained files. The launch requirement is
778,056,973 bytes, the measurement estimate is 547,813,279 bytes and the sampled
job peak is 303,808,512 bytes; job elapsed time is 2.151 s. These estimates have
different scopes: launch also includes execution transport, and the retained
whole-calculation figure uses the maximum of sequential solve/measurement
stages. A one-byte prior estimate changes no scientific request or calculation.

The developer driver initially reads the collected reference with the wrong
dictionary key after collection has already succeeded. Its failure is retained;
a fresh research context reuses and freezes the original result without a
second job. This is a driver error, not a failed numerical measurement.

## Actual numerical-agent decision

The frozen source and shared qualified runtime are reused by one completed
`gpt-6-astra`/`max` numerical role. Its input is the original same-Hamiltonian
ED history plus coarse MPS, without new target category, expected GSD or
modular answers. Earlier data-informed interpretations remain visible as
historical exposure; this is not a fresh blind discovery control.

The role chooses the lowest retained ED vector as a finite-state entropy
reference, explicitly distinguishing that choice from GSD=1. It decides that
several accurate native candidates would be needed before a new MES/action
study, and first tests state and observable accuracy. It autonomously reuses
the chi16 MPS for chi64 refinement, then reuses that result for chi192
refinement. Neither seed is imported from the ED vector.

Both new solves request 40 sweeps and record 41 native sweep rows. They use
native two-site Lanczos DMRG, a mixer, `svd_min=trunc_cut=1e-14`, energy-change
tolerance 1e-12 and entropy-change tolerance 1e-10. These strict native
sweep-stability criteria are **not met** by either returned state.

| Retained MPS | Energy excess over selected ED reference | Distance to that ED ray | Largest entropy difference on three selected regions |
| --- | ---: | ---: | ---: |
| Original chi16 | 0.0961 | 0.9386 | 2.98525 nats |
| Refined chi64 | 0.00177156 | 0.0314002 | 0.0157454 nats |
| Refined chi192, actual final bond154 | 1.79e-10 | 7.95635e-5 | 3.91577e-6 nats |

The regions are the two transverse half-torus strips and a microscopic square.
The role declares a 1e-5-nat observable criterion before the final comparison;
all three regions meet it. It reports this positive finite, reference-relative
agreement while retaining the stricter native nonconvergence and actual state
distance. An energy close to ED and zero final truncation are not substituted
for state accuracy. Warm refinements are not counted as distinct manifold
members. A wrapped strip entropy is not relabelled TEE.

The role uses two of eight available solves, six measurements and four saved
comparisons, then stops with an explicit scientific next question. No new ED,
model, geometry or phase search is run. The next MPS manifold benchmark would
need additional separately optimized candidates, their Gram rank and full ED
span overlap, before matched MES and a justified physical action. This unit
does not qualify interacting-model MPS S/T extraction by replacing it with
an entropy result.

## Independent receiving and complete cost

The retained independent QuSpin Hamiltonian reproduces both new MPS energies
within 1.78e-14. Direct physical-coordinate Schmidt calculations reproduce
every selected ED/MPS entropy within 1e-14. Independent Gram projections agree
with all selected ED-span distances within 1.39e-16, and twelve native
product-state overlaps check the coordinate amplitudes within 4.99e-16. The
public coarse-state rotation matrix agrees with direct permutation within
4.51e-16; its large singleton leakage is preserved. No new reference solve is
performed. The first receiving read races the role's completed analysis and
correctly refuses research resumption; the completed-evidence reader succeeds.
Both receiving logs remain available.

The role completes in 1,800.14 s. Its six C jobs total 956.57 s, with largest
sampled RSS 830 MB. The chi192 solve exceeds its 600-s time estimate and
completes at 632.55 s. Three and four semantic reviews of the respective
solves inspect initialization/sweep progress and explicitly retain unresolved
convergence. Measurement jobs temporarily wait for the shared four-thread
allocation, then run under their unchanged requests. No estimate triggers
termination or a scientific verdict.

There are 136 tool calls. Two recoverable request errors concern a missing
metadata key and asking the persistent estimator about a direct-only
comparison; the policy canary is separately denied as intended. Provider
fallback is unnecessary. The role records 388,426 uncached input, 16,140,416
cache-read and 34,525 output tokens. These are complete capability-test costs,
not evidence of a general latency or learning improvement.

Public readers reopen 129 role files, 107 developer-measurement files and 100
original-study files with solvers and state deserialization disabled. All 416
on-disk scientific files in those studies remain unchanged after 129 verified
duplicate files totaling 193,802,115 bytes are removed. Disposable role storage
is removed after retaining its plain bound transcript and usage. Original
states, failures, scientific records and C archives remain for receiving and
reconnection; the shared environment is untouched. All compute and passive
observers exit. The temporary producing checkout is removed after receiving;
its exact source remains reachable at `4ec668d9` and in the executed C archives.

## Evidence and scope

`WORK/numerical-mps-finite-topology-t5hkow35` retains prospective scope,
original-source baseline, actual native operation, matched estimates, affected
tests, public C result and completed role. The Hu model, original ED arrays
and original native MPS remain unchanged. Benchmark observations and their
known interpretation limits remain as recorded in the
[Hu receiving review](numerical-hu-benchmark-receiving-2026-09-16.md) and
[finite modular consumer](numerical-finite-modular-consumer-2026-09-21.md).
The selected work unit is locally qualified. Publication and independent
owner receiving remain separate. Its scientific successor is a matched
interacting-model MPS candidate-span/MES/action capability test using the
retained states; complete ground-manifold coverage, bulk order and general
agent autonomy remain open. No mandatory literature-size campaign follows.
