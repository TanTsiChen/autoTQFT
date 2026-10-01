# Exact integer transport at the DSH boundary

Historical implementation and validation report, 2026-09-30. Scope: the local
repair on base `045839e6a2f63c0d79656fa95f7df20a8a5818a2`, not a scientific
category result or a release qualification.

## Decision and ownership

The replacement for the withdrawn PR #120 keeps the scientific Python APIs,
worker JSON-RPC, parameter arrays, allocation semantics and completed data
formats unchanged. It does not patch, fork or monkey-patch DSH or its provider
dependencies. Our tools boundary decodes explicit large-integer leaves on
input, and renders exact JSON text before the host snapshots output. The same
integer-preserving reader handles live worker responses and the on-disk ledger
fallback. See the maintained [protocol description](../../integrations/dsh/docs/DEVELOPER_GUIDE.md#3-the-worker-protocol)
for the input encoding, literal escape and limitations.

This is a transport correction, not another scientific serialization or
arbitrary-precision floating-point system. Existing file/report references
remain the preferred route for large scientific payloads.

## Validation

The unmodified installed DSH runtime was `dsh-v0.1.2-rc.1`. All model responses
were scripted; provider conversion tests substituted only the external event
source. No live inference or credentials were used.

- TypeScript build passed.
- Final focused rerun: **48 passed**. Coverage includes exact positive/negative
  and very large integer tokens; unchanged ordinary values; malformed and bare
  unsafe input refusal; literal marker escaping; the real DSH result snapshot;
  installed provider stream finalization and both history routes; real Python
  `run_method`, `apply_method` and `feedback`; and a 1-deterministic/3-model
  allocation correctly charging two model inputs. Refused input creates no
  experiment, candidate, validation or charged proposal slot.
- Full bundle run: **139 passed, 1 failed, 1 optional skipped**. The failing
  existing control is the numerical inference-failure/resume case with
  `partial=true, waiting=false`. Do not report the whole suite as passing.
- Source lifecycle, incremental privacy and whitespace checks passed.

## Existing numerical control failure

The failed numerical control was rerun on the repair, then with all three
modified production modules (`tools.ts`, `worker.ts`, `run-surface.ts`)
restored to the exact base bytes and rebuilt. The new helper was unused in the
baseline comparison; numerical Python code and its scripted fixture were
unchanged. Both runs failed at the same assertion.

In both runs the job reaches `SUCCEEDED`, but collection reports
`status=unavailable`. The scripted next `measure` call is then refused because
there is no selected computed numerical frame. This establishes a baseline
failure in this environment, not its underlying numerical cause. It is a
separate consumer investigation, not justification to alter numerical science
as part of this transport repair. The repair files were restored and the
48 focused checks rerun successfully after the comparison.

## Remaining qualification

At the implementation handoff, the ordinary G0/G1 publication gate and
live-agent inference had not run. Subsequent publication-head qualification
is recorded in the PR. The provider test establishes conversion behavior for the
installed runtime, not every future provider version. The full-suite baseline
failure remains disclosed for integration review. Small baseline/candidate
failure artifacts are retained in local diagnostic storage; disposable passing
test runs clean their own output roots. No scientific database was rewritten.
