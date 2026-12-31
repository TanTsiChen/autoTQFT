# Reviewing and continuing studies

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Review results from a controlled investigation and continue an existing search. The [session controls](research-control.md#external-investment-control) describe the required inputs.

| Research session | Topics |
| --- | --- |
| **[Receive a result](#original-inquiry-owner-receiving)** | Review and acknowledge a result and dispatch a follow-up |
| <a id="concurrent-observations"></a><a id="recording-a-new-observation"></a>**[Record observations](continuation/observations.md)** | Concurrent observations and new evidence |
| <a id="continuing-search-receiving"></a><a id="review-and-continuation"></a>**[Continue a search](continuation/review.md)** | Receive a previous search and decide on the next question |

## Original inquiry owner receiving

Select a receiver on the existing protected Program before entering new work.
Both `Program.dispatch(...)` and the trusted dispatch CLI publish substantive
original returns through this shared boundary. Construction/check products,
category-bound episode feedback and ordinary physical comparison returns use
the same path. Internal role transitions and quiet pending work do not notify
the outer owner. The caller still follows original jobs through the existing
Host. Publication does not require native session-storage access. Notification
is an external-host responsibility; it does not observe remote jobs again.

```sh
# Explicit human receiving:
python -m autotqft.realization.research_investment --root "$control_dir" \
  configure-receiving --human
# Alternatively, select a local JSON argv file for the existing owner host:
python -m autotqft.realization.research_investment --root "$control_dir" \
  configure-receiving --command-json "$receiver_argv_file"
python -m autotqft.realization.research_investment --root "$control_dir" returns
python -m autotqft.realization.research_investment --root "$control_dir" \
  received "$request_id" --token "$return_token"
```

The command file contains a nonempty JSON array of executable/argument strings.
Program appends one attention-text argument; no shell interprets it. A locally
selected native CLI supporting `queue` can use
`["codex", "queue", "--thread", "original-thread-id", "--message"]`.
Use the existing owner's configured executable/account environment. Do not add
`--resume` or launch a second owner: the selected native host owns idle/active
turn handling. Its successful queue command establishes only notification, not
reading the scientific evidence. A stopped host still needs its existing
process/account recovery; a queued message does not establish live receiving.
Qualification is specific to the installed native host and must be repeated if
its supported queue semantics change.

The external receiving adapter only sends through the selected notification
command; it does not inspect, delete or rewrite queued messages. In the qualified
native host, editing a queued message preserves its ID, while deletion accepts
only that ID. A separate content check cannot make automatic deletion safe
against a concurrent edit. The adapter therefore leaves queued inputs intact.

### Receiving and acknowledging a result

Each new notice directs the owner to first read current pending returns. If its
request has no pending return, end the notice's receiving action without another
evidence audit, acknowledgement or repeated disposition. If a current return
supersedes the notice, receive that current return instead. Any separately
outstanding investment decision remains with the owner; acknowledgement is not
that decision. This does not change research work, allocations or accounts.

A notice queued before acknowledgement can still start another native turn.
This correction supplies a short stale-notice path; it does not establish zero
extra turns or a measured reduction in real-agent review time. Earlier queued
notice text is not rewritten. Safely cancelling obsolete queued inputs would
require a supported native operation that checks the current input and removes
it atomically. The adapter does not modify the external package or its internal
database to supply that missing operation.

The pending view exposes the original return and its token. Read the referenced
scientific or operational originals, then acknowledge that exact current token.
An alias associated with the same original does not create a second obligation.
Superseded returns remain historical; an old token cannot acknowledge a new
return. Acknowledgement does not dispose or renew investment. The owner still
records its scientific decision through Program and separately enters any newly
accepted inquiry. Withdrawn investment preserves original receiving.
After an explicit Search reselection, another identical failure has a new token
in both Search and Program. Without reselection, cold reads of the acknowledged
result remain coalesced. Quiet progress followed by the same failure also creates
a new return, including for a Program without Search; quiet observations do not
notify, and consecutive quiet polls do not grow the notification history.

`returned_at` records the caller-return publication, not remote compute
completion. `attempted_at`, `notified_at` and `received_at` distinguish notification
attempt, successful command and explicit owner acknowledgement. Original Host/C
records remain the completion clock; Program decision/entry records remain
separate. Native turn completion is not acknowledgement. Human receiving leaves
an explicit pending obligation without pretending an unattended decision occurred.

The command selection is retained with each return; reconfiguration affects
future returns and does not silently redirect a pending original. A failed or
interrupted notification retains the product and visible pending state. The
attempt is committed before invoking the command. Ordinary re-entry does not
blindly repeat an uncertain notification or scientific calculation. Inspect the
original native queue/context before explicitly using `notify-returns --retry`.
`notify-returns` without `--retry` sends only previously unattempted notifications.
Neither command performs inference itself or grants new scientific work.

### Dispatch and delivery

Ordinary `dispatch` and `returned` calls only publish. An explicitly trusted,
unconfined caller may call `notify_returns()` separately or select
`notify_owner=True` on dispatch. Do not enable that option inside a research
sandbox or grant native account/session storage to make it work. The existing
external native adapter can drain one selected Program without model polling:

```sh
python integrations/codex/inference_wait.py \
  --upstream "$AUTOTQFT_INFERENCE_BASE_URL" \
  --receiving-root "$control_dir" \
  --receiving-command-json "$receiver_argv_file" \
  -- codex resume "$original_thread_id"
```

Keep the operator-selected command file, executable and any script operands
outside the research workspace's writable grants. The adapter reads the argv
once before starting the native host and only executes matching retained
receivers. Changing Program data cannot select another external command or
destination. A mismatch remains visible without an execution attempt.
Command pinning alone is not database confinement. The native adapter opens no
Program database externally: its persistent file-confined child performs all
Program reads and updates, while the parent only invokes the fixed command.
The child reuses `autotqft.execution.files.FileGrants`, also used by the file
owner, with no execution pool or job submission. The documented script launch
requires only the configured `prototype` package path, including from another
working directory with absolute source/package paths. It requires the qualified
local file backend (macOS sandbox or Linux bubblewrap), the selected Python environment and trusted source outside
the writable Program root. A missing backend remains unavailable; it never
falls back to unrestricted database access. Root/database replacement or a
database alias is refused. Filesystem confinement covers substitutions after
identity checks, SQLite sidecars, and writes after the notification command.
Restoring the original restores access; an attempted notification without a
retained receipt remains uncertain and is not automatically sent again.
Direct `notify_returns(...)` remains an explicitly trusted operator API; its
`expected_command` argument alone does not make mutable paths safe to access
with broader filesystem authority.
The optional native drain checks only this Program once per second, stops with
the host, and preserves uncertain attempts. Its control-pipe reader runs while
idle and during notification; EOF terminates the helper even after parent-only
SIGKILL. Its confinement launcher no longer detaches from the owner's process
group; backend namespace isolation remains unchanged. An in-flight attempt whose
acknowledgement is lost remains uncertain.
A selected, non-completed Search position and its Program return commit together.
Notification requires their matching durable position;
availability of a process lock alone is insufficient. The notifier treats
request identifiers as data, never paths, and opens its lock relative to the
selected Program without following directory or lock-file symlinks.
It neither scans peers nor drives scientific decisions or review timers.
