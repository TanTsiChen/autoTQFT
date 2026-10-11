# PBS command-boundary review repairs — 2026-10-11

PR #227 receiving head `7d438cf28` had four independently reproduced findings:
command environment overrides could remove completion tools or replace the
recorded PBS identity; HUP/TERM could publish a successful fallback receipt;
literal host values could pass a runtime-reference exception; compact JSON host
fields escaped the line-start scanner.

During independent receiving, the owner published `ca8f58760` with the same
repairs and broader shell/privacy controls. This receiving preserves that
implementation and its author history. It adds one remaining literal-context
correction: a hostname shaped like `process.env.<name>` in a host list or SSH
URI is still literal data, not a source expression. Both new adverse controls
fail against the owner head and pass with the correction.

## Responsibility correction

The generated shell now owns control and completion in its original scheduler
environment. One ordinary `env` invocation applies reviewed overrides to the
scientific command. Explicit signal handlers preserve nonzero termination in the
existing exit receipt. No new process supervisor, receipt protocol or scheduler
is introduced. Native PBS state continues to own allocation release; absent
receipts and unavailable history do not establish success.

The privacy scanner retains literal context for quoted/list/URI host values and
checks quoted fields at compact-JSON boundaries. Source references and synthetic
endpoints remain usable. This remains plaintext lint, not a parser or a proof
that arbitrary text contains no identifying information.

## Validation

New controls first reproduced the original defects: restrictive command PATH
lost the receipt, and HUP/TERM under both tested shell launchers returned false
success. On the repair, all 80 local/PBS execution tests pass. These include
actual generated-shell processes, eight shell/signal combinations (HUP, INT,
TERM and KILL), original job identity, nonzero command exit, missing history,
reconnection and unchanged local execution.

All 42 privacy self-tests pass, including dotted host list/URI literals, first
and later compact-JSON fields, preserved runtime references and synthetic
examples. The changed outgoing files pass the privacy scan and whitespace check.

Three short real PBS jobs pass on an observed idle, authorized compute host:
an empty command PATH and overridden command-local PBS identity still produce
the correct completion record; exit 17 stays failed with code 17; native qdel
after a start marker yields a failed command with code 143 and no end marker.
The controller reads the retained records through the public inspection path.
The test changes no cluster configuration and starts no new scientific study.

The ordinary common development gate passes, including the new-rule cold
privacy scan, lifecycle checks and unchanged shared scientific controls.
Private deployment settings and raw operational evidence remain outside Git
under the existing shared-cluster receiving work unit.

## Remaining boundary

These repairs qualify command outcomes and the changed privacy lint. They do
not establish automatic physical-resource discovery, enforced cross-role host
separation or an autonomous remote research campaign. Issues #246 and #247 own
those separate shared-execution/host capabilities; #248–#250 retain the distinct
numerical core-selection and theory execution/verification work. Existing
domain scientific receiving keeps its original source and scope.
