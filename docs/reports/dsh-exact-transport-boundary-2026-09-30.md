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

## Full-chain receiving on the merged recovery baseline

The receiver joins producer `f6f6b1b9` with published main `8bdc2260` at
`1fdeeb37`. The original producer commit is retained. Import conflicts keep
both exact transport and the merged session/image recovery; the main ledger
is the unchanged prefix and incoming events are replayed with its committed
writer. No numerical solver or scientific acceptance predicate changes.

Validation on the clean combined source:

- TypeScript compilation passes.
- The complete DSH bundle passes **144 tests**, with three optional PDF cases
  skipped in the numerical environment. A selected run using the existing PDF
  environment passes all three plus one repeated check-role control: **147
  distinct tests are covered** across these runs. The latter run does not
  rerun its 59 unselected cases.
- The original partial-ED inference-failure/supervision control passes with
  the qualified numerical environment. The producer's disclosed failure is not
  reproduced here. No numerical code or test assertion is changed, and this
  receiving result does not identify the cause in the producer environment.
- Source lifecycle, the task ledger and whitespace checks pass.

A separate real `gpt-6-astra`/maximum-effort inquiry completes in 174.125 seconds
of accounted host time. The agent writes its own untrusted report method,
submits two structured native-integer inputs, reads the original feedback and
feeds a computed integer into a third experiment. Independent Python checks
confirm all three retained reports, their model-visible feedback and the
subsequent structured tool arguments agree exactly:

| Input | Selected retained result |
| --- | --- |
| `9007199254740993` | Square `81129638414606699710187514626049` |
| `-1180591620717411303421` | Square `1393796574908163946338898842316218126303241` |
| The first square, reused as an integer | Square `6582018229284827091623151392035725205131096535226562296309350401` |

All reports also preserve the original input and its successor. Three
experiments charge three slots, with no category candidates or verifications.
The initial method declaration encounters the existing bounded-schema rule
for a large numeric bound. The agent corrects that declaration without human
intervention; the unbounded integer parameter then accepts the exact inputs.
The refusal remains in the original record and is not hidden or attributed to
the transport repair.

This is a targeted live-agent transport check, not autonomous category discovery,
new mathematical evidence or full scientific-release qualification. Original
attempts, reports and transcripts remain retained; disposable test fixtures
clean their own outputs and existing environments are reused. Publication-gate
and remote-head results are recorded on the PR separately from these source-bound
checks. Main integration still requires its own review and merge decision.

## Independent review findings and receiving repairs

Both independent findings on `f6f6b1b9` reproduce on the combined receiver:

1. The provider test assumes the CLI's `.bin` directory layout. The same
   executable named by its resolved path remains operational but fails that
   test's adapter import. Resolve installed dependencies through the actual CLI
   package with Node's module resolver. The analogous pin check uses the same
   rule instead of silently skipping its version assertion for that spelling.
2. A valid request with a 4,300-digit integer receives a reply, but a 4,301-digit
   input is dropped before dispatch under Python's default conversion limit.
   The worker previously treated a numeric conversion failure like an unreadable
   envelope, losing the request id and leaving the caller to time out. The
   decoder now retains the envelope and refuses that request through the normal
   recorded `unsupported` path. No placeholder reaches a program. Supported
   exact values, configured runtime limits and later requests retain their
   meanings; neither a JavaScript cutoff nor a global Python limit change is
   introduced.

The new real-worker controls cover two configured conversion limits and an
explicitly unrestricted runtime, signed nested integers, recorded nonresults
and subsequent requests. A real DSH tool control checks that an encoded token
refused by Python admits no experiment and charges no slot. Provider/history
and pin controls exercise both executable spellings. Other inspected JSON-line
readers consume optional progress or return explicit failures; they do not
share this request/reply omission. Earlier passing tests and the original live
inquiry retain their recorded source; the repaired-head qualification is
recorded separately.

## Repaired receiving qualification

Clean source `b9c565aa` retains producer `f6f6b1b9`, main `8bdc2260` and both
independent-review repairs. TypeScript compilation and four selected shared
Worker controls pass. The complete DSH bundle passes **147 tests**, skipping
three optional PDF cases; the existing PDF environment passes those three plus
one repeated check-role control. This covers **150 distinct bundle tests**.
With the same installed CLI named by its resolved executable path, six
selected pin and accounted run/reuse controls also pass. No numerical
implementation or scientific assertion changes are used to obtain these
results.

A fresh real `gpt-6-astra`/maximum-effort invocation discovers and reads the
previous agent-authored method and original report, then reuses that method
through `apply_method`. The original square
`81129638414606699710187514626049` reaches Python as an integer and produces
the exact successor and square already listed above. Independent checks of
the retained reports and native transcript confirm the selected old report,
structured encoded argument, new report and model-visible feedback agree.
One experiment charges one slot, with no new method version, category
candidate or verification. The host completes in 134.442 seconds. The agent
first uses an artifact path where a report reference is required, receives the
existing typed navigation refusal and corrects it without intervention; that
error remains in the record.

These checks qualify transport, method reuse and the joined recovery paths.
They do not establish a new scientific result, autonomous category-discovery
performance or full release qualification. Original evidence and failed probes
are retained; the final documentation/checkpoint commit and its ordinary
publication-gate outcome are recorded on the PR. No automatic merge is part of
this receiving work.
