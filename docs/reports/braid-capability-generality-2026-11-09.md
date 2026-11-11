# Exact braid-capability receiving on other retained UMTCs

This work tests the computational-capability verifier against original complete
category data outside the rank-26 construction. It repairs ordinary N/F/R
admission and shared exact arithmetic, while preserving the difference between
a local braid-image theorem and arbitrary-register universal computation.
The tracked work is [#688](https://github.com/TanTsiChen/autoTQFT/issues/688).
The [design](../design/exact-braid-capability.md) states the proof rules and
operation models. No new category or universal classification algorithm is
claimed.

Qualification completed on 2026-11-10: seven retained categories and three
coordinate variants each pass two complete receiving checks, with identical
verdicts. All 13 adverse controls, 51 capability tests, 65 directly affected
shared-interface tests and the actual retained-reader control pass. The
[compact record](evidence/braid-capability-2026-11-09/generality-qualification.json)
preserves input/output hashes, scopes and source provenance.

## Retained category corpus and conclusions

All inputs are retained complete N/F/R data, not separately authored braid
matrices. The small copied controls and their exact provenance are in
[`prototype/fixtures/braid_capability`](../../prototype/fixtures/braid_capability).
The A2 input preserves its original byte stream in compressed form.
The committed [`import_fixtures.py`](evidence/braid-capability-2026-11-09/import_fixtures.py)
writer reproduces the corpus byte for byte after checking its coordinate
contracts. Four import/refusal controls pass. Importing does not establish
category coherence; the independent receiving runs below establish that premise.

| Category | Rank / maximum multiplicity | Exact scoped conclusion |
| --- | --- | --- |
| Fibonacci | 2 / 1 | Complete two-object F/R match and positive metrics establish approximate braid universality for the declared arbitrary-register encoding. |
| A1 level 1, semion | 2 / 1 | Every fixed-label, fixed-total fusion space has dimension at most one, for every strand count. No braiding-only fusion-space qubit exists. |
| A1 level 2, Ising fusion type | 3 / 1 | The selected two-dimensional B3 representation has projective image of order 24. This check does not decide all encodings or measurement-assisted computation. |
| A1 level 3 | 4 / 1 | The full parent contains a checked Fibonacci braided subcategory, sufficient for the same declared universal encoding. |
| A1 level 4 | 5 / 1 | Selected two- and three-dimensional B3 images have projective orders 12 and 54. No category-wide nonuniversality conclusion follows. |
| Toric code | 4 / 1 | The same all-strand pointed obstruction applies in the stated fusion-space model. |
| Neutral A2 level 5 | 7 / 2 | Complete parent verification, positive metrics and nondegenerate braiding are checked; three- and eight-dimensional actions retain every multiplicity index. Arbitrary-register universality remains unresolved. |

Fibonacci is also tested after reflection, opaque relabelling and a
nonorthonormal vertex-basis change with its transformed positive Gram matrices.
These are controls of coordinate independence, not additional category
discoveries. The larger A1 level-3 parent tests subcategory detection rather
than acceptance of a named rank-two input.

The positive operation model uses braiding, ideal preparation and fusion-charge
readout, with four selected anyons of total vacuum per qubit. Approximation
allows arbitrarily small leakage. It does not supply a gate compiler, an
efficient synthesis bound or exact finite-word leakage-free gates. The negative
pointed statement concerns fixed-label fusion spaces; it does not exclude
supplemented measurements, defects, surface topology changes or additional gates.

## Gaps found and general repairs

1. **Ordinary category input was missing.** The previous local verifier accepted
   supplied exact representations, and the joined global entry handled compact
   centre data. The new `verification.category_braid` entry calls the maintained
   complete-category verifier on original bytes, checks all positive vertex
   metrics and F/R isometries, and derives selected B3 actions itself. Saved
   success flags cannot replace these premises. Construction and witness search
   remain separate from acceptance.
2. **Orthonormal category coordinates need not fit the local cyclotomic format.**
   Fibonacci already exposes this through square-root normalization. The native
   adapter computes an exact diagonal basis change from the actual matrices and
   transports the Gram matrix with it. The existing field recognizer checks all
   resulting coordinates in the physical embedding. A bounded field-recognition
   miss remains unresolved; no category-specific hard-coded matrix is inserted.
3. **Odd conductors do not give the full order of roots of unity in the field.**
   Q(zeta_5) contains tenth roots. The old spectrum search missed a valid
   Fibonacci density certificate in this representation. The shared cyclotomic
   adapter now supplies the full torsion generator; certificates name and verify
   the spectrum convention. Old certificates retain their original convention.
   On the identical exact input, the old bounded search is unresolved and the
   repaired rule proves local PU(2) density. No floating-point spectrum is used.
4. **Matrix transparency did not honor the permitted native arithmetic path.**
   The first full A2 run passed complete category coherence and the positive
   metric check, then stopped at unsupported double-braiding arithmetic. The
   shared coefficient backend now evaluates exact finite sums of products using
   its existing QQBar codec. Transparency checks every matrix entry. The A2
   calculation evaluates 135 nonunit entries across 120 nonunit fusion channels,
   with 13 implicit unit channels; only the vacuum is transparent. Optional
   readers explicitly disable native work and preserve an uncomputed result.
5. **Failure and observation boundaries needed qualification.** Native timeouts
   and unavailable arithmetic leave the mathematical result unresolved. Native
   prefixed progress bytes are decoded before reaching structured observers;
   observer failure cannot affect scientific verdicts. Wrong data or false
   witnesses cannot become nonuniversality theorems.

The two ordinary global rules are structural sufficient criteria. The Fibonacci
rule matches every nonunit N/F/R coordinate up to a checked scalar vertex gauge
and reflection, then applies the fixed Freedman--Larsen--Wang density theorem.
The pointed obstruction follows by induction on all fusion trees. Neither rule
accepts a name, modular-data match or narrative certificate as authority.

## Verification and provenance

The reproducible driver is
[`qualify_other_umtcs.py`](evidence/braid-capability-2026-11-09/qualify_other_umtcs.py).
It derives proposed certificates and independently replays complete-category
acceptance. Repetitions compare complete deterministic verdicts, not just their
success fields. Repeating one implementation is a determinism test, not an
independent implementation of its mathematical proof rules.

The two A2 receiving checks run in separate fresh processes and take 821.7 and
818.6 seconds. Each checks the full supplied N/F/R, then exact isometry of all
1,635 associator blocks and 133 braiding blocks before the transparency and
computational assessments. Neither repetition reuses a previous category verdict.

The source snapshots and full outputs are retained in
`WORK/braid-generality-qualified-ipzk30u4`. After the corpus source was frozen,
the native progress-prefix adapter and explicit no-native policy for optional
readers were corrected and qualified separately on the final source. The
category, metric, recoupling and image predicates used by the corpus did not
change. A complete matrix-indexed Fibonacci check emits 97 structured native
events and proves the declared encoding. The actual retained-reader test also
passes with process launching forbidden during its read operations. The native
Git hook runs the common development gate on the final clean publication commit.

Adverse controls cover corrupted or missing F, corrupted R, saved-success tokens,
a negative metric, a false density word, false Fibonacci and pointed assertions
on Ising data, incomplete finite-group closure and wrong sector binding.
Explicitly bounded group and coefficient-field searches must abstain when their
bounds are insufficient. A coherent Galois-conjugate Fibonacci input passes
category coherence but fails the proposed positive metric, and therefore receives
no physical universality verdict. Failure of that metric witness is not a proof
of nonunitarizability by every possible witness.

The original rank-26 encoded criterion is also replayed on the complete selected
F/R input: all 12 pair-charge sectors again give joint rank 1689. Its standalone
verdict remains conditional. The earlier joined compact-centre verification
already discharges the global premise and is unchanged by these receiving
repairs; its full evidence is preserved in the
[original report](exact-braid-capability-2026-11-09.md#complete-global-centre-admission).
The odd-conductor repair is inactive for its conductor-24 arithmetic.

Initial failed runs are retained. The first native pilot exposed a rational
serialization mismatch, then was corrected using the maintained exact codec.
The initial corpus stopped at A2 transparency after completing the six smaller
categories twice. Shared-consumer testing subsequently found that optional
readers had relied on matrix arithmetic always refusing native work; those
callers now pass the explicit no-native option. Operational setup failures and
these superseded attempts do not count as passing qualification.

A prototype-only test snapshot omitted repository schemas needed by the
retained-reader test; that control passes in the complete frozen repository.
An initial progress-control harness used the scalar phase name instead of
`MATRIX_PENTAGON`; the corrected native control passes without changing a
mathematical predicate. An overbroad 232-test run was deliberately stopped and
replaced by the 65 directly affected product/transparency/property tests and
the separate retained-reader control. The interrupted run is not counted as
passed. Its records and the superseded queued shared-suite run remain available.

## PR #692 execution-context correction

Review of `d72b91d015b1b75859422353f99bdaa4eeaec6f7` found that the
ordinary entry dropped its explicit environment and deadline at transparency.
With Julia configured only in the caller's environment, complete Fibonacci
category and metric checks succeeded but transparency reported a configuration
failure as a rejected certificate. The review also reproduced a positive result
after the caller's deadline. This is an execution defect, not a mathematical
counterexample.

The correction passes the same environment and absolute deadline through both
scalar products and matrix sums, uses the maintained deadline-aware process
owner, and checks deadlines before accepting cached or completed results.
Configuration and child-process failures remain unresolved. The mathematical
predicates and explicit no-native reader behavior are unchanged.

The 118 affected tests pass, including two real complete Fibonacci admissions
with ambient Julia settings removed and explicit configuration retained. Boundary
controls cover missing configuration, exhausted deadlines, changed execution
contexts, cache hits, matrix context forwarding and a real silent child that is
terminated and joined on timeout. The process-owner regression driver also
passes. The two native positive admissions replay the mathematical predicates;
the isolated failure controls do not independently establish category validity.
The original seven-category qualification above is retained, not rerun in full
for this correction.

## PR #692 foreground cancellation correction

Review of `0c3d60e72c5892f3bd931dbaf9a04165577d292b` found that the preceding
deadline repair accidentally changed coefficient-process ownership: the new
capture function defaults to a separate session. An external job stop could
therefore report released resources while the Julia child continued running.
The new ordinary and centre admission APIs also lacked a way to select the
existing foreground ownership option. Independent base/head cancellation
controls reproduced the coefficient regression; ordinary admission reproduced
the same escape. The preceding 118-test selection did not cover external stop.

The correction restores coefficient constructors' original foreground default
and threads explicit ownership through ordinary and centre verification. Their
CLI entries and the qualification driver select foreground ownership; Python
verification APIs retain standalone defaults. Optional sysimage resolution uses
the same selection. Internal timeout cleanup also terminates a cooperative
resolver's observed descendants without signalling the caller's shared group.
No mathematical predicate, shared local executor or released certificate changes.

All 120 capability/product tests and five adjacent category lifetime tests pass,
without skips. Twelve real local-executor controls cover gentle and forced stop
for coefficient construction, both ordinary and centre APIs, both verification
CLIs, and the optional resolver. Every control observes shared group membership,
stopped state, released resources and no surviving native process. The category
controls use original Fibonacci data and a complete matrix-indexed toric parent.
The resolver control uses an actual Julia sleep process and tests routing only.
No scientific verdict or native command is replaced in these cancellation
controls, and interrupted computations are not counted as mathematical proofs.

Two complete native Fibonacci admissions still pass with explicit-only Julia
configuration, now exercising standalone and foreground ownership. The shared
process regression driver passes, including resolver timeout cleanup in both
modes. The five adjacent controls cover simultaneous native-owner loss, crashed
owners, batch failure, input-algebra deadlines and staging cleanup.
A normal run of the maintained qualification driver also completes inside the
local executor on the retained semion input, releases its resources and returns
the expected scoped pointed obstruction. This checks successful foreground
completion in addition to cancellation.

This is the cooperative theory-caller portion of
[#519](https://github.com/TanTsiChen/autoTQFT/issues/519). Arbitrary detached
descendants and platform-wide containment remain with the shared execution
owner; this correction does not close that issue. Original scientific archives
remain immutable, and the long joined rank-26 replay is not rerun here.

## Remaining capability boundaries

The local density criterion currently covers dimensions two and three under
explicit spectral hypotheses. A2's three-dimensional spectrum does not exclude
the projective SO(3) alternative, and its eight-dimensional sector lies outside
that criterion. Neither observation proves finiteness or nonuniversality.
Finite image at B3 does not prove finiteness for all strand counts.

General higher-dimensional density, general arbitrary-register encoding
criteria, measurement-assisted universality, efficient compilation and fermionic
parity/readout qualification remain separate work. The finite corpus demonstrates
reuse across exact fields, gauges, indexing profiles and genuine multiplicity;
it does not establish coverage of all UMTCs. Independent scientific review and
research-host adoption remain separate from publication of this branch.
