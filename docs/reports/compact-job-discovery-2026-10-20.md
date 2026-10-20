# Compact original-job discovery

## Problem and resulting behavior

An ongoing numerical inquiry repeatedly received output tails for every job
when discovering its original computations. One measured five-job response
contained 52,779 bytes, including 48,581 bytes of output tails. This is the
[bounded observation in issue #236](https://github.com/TanTsiChen/autoTQFT/issues/236#issuecomment-6293970605),
not a measurement of tokens, inference latency or scientific throughput.

`research_job({})` now returns every authorized original with its name,
execution status, available costs and non-output diagnostics, without reading
command output. `research_job({"name": "original-name"})` still reads that
original's bounded output tail. The local file host also supplies the explicit
name already used by PBS. Existing log files, named inspection, termination,
placement adjustment and scientific results retain their original ownership.

The change belongs to the file host's presentation boundary. PBS already
supports batched observation without output. Local discovery uses the same
execution-owned observation as named inspection, with output reading omitted.
Usage consumes this compact inventory on both backends. No task cap, new
registry, scheduling policy or scientific stopping rule is introduced.

## Receiving

Against main `59b40a39c0e77b5aef1396667b6caf8a4f987017`, a controlled PBS
fixture retains 20,000 output bytes per original:

| Originals | Previous JSON bytes | Compact JSON bytes | Control calls, both versions | Retained CPU-slot seconds |
| --- | ---: | ---: | ---: | ---: |
| 5 | 84,500 | 4,405 | 4 | 30 |
| 131 | 2,213,648 | 115,159 | 7 | 786 |

All non-output fields match. Discovery reads zero log tails; named inspection
still returns the original final 16,000 bytes. For 131 originals the actual
control-response stdout decreases from 2,969,444 to 173,904 bytes. These are
local fixture measurements, including path-dependent record sizes; they do
not establish native site latency or whole-search throughput.

Validation covers:

- 87 existing file/PBS controls plus one new mixed-outcome control: every
  failed, running and uncertain original remains visible, with its original
  diagnostics and known or unknown costs. Local discovery and usage reject
  attempted output reads; the 131-original PBS test also rejects them.
  Stale local mounts, unavailable native observation, corrupt records,
  workspace authorization and unchanged original bytes remain covered.
- 18 DSH controls, including ten actual native-host smoke controls. The
  scripted adapter discovers the original, selects its returned name and
  reads its output before delivering. Native continuation retains one
  original command across plain, pause and working returns; local, PBS
  fixture and remote file-owner paths remain exercised.
- TypeScript build, source lifecycle check and diff check pass.

The native-host controls use scripted inference and scheduler fixtures where
applicable. They are not live-model research evidence or native PBS site
qualification. Existing scientific inquiries continue from their frozen
sources and are not replayed for this presentation change.

Independent review and publication acceptance remain separate. Issue #236
stays open for consequential scientific checkpoint decisions and the
numerical/comparison/proposer join. This change does not discharge placement,
startup, whole-payload accounting, historical coverage or release duties.
