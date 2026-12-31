# Continue a search

[Reviewing and continuing studies](../continuation.md) · [Documentation](../../README.md)

## Continuing-search receiving

For an explicitly continuing assignment, the trusted consumption owner can add
`research_search.Search` to its existing Program. It stores its position in the
same protected database; do not expose either API, state or CLI to research
roles. Existing programs are not automatically adopted. Configure the scientific
objective, owner, account/runtime and resource choices locally; the receiving
semantics do not depend on a particular model or deployment.

```python
from autotqft.realization.research_search import Search

search = Search.create(program)  # Once; use Search(program) on restart.
owner_prompt = research_scope.read(owner_input.root).prompt(search=search)
# Supply this assembly to the existing owner launch/resume entry. Reassemble
# on re-entry so the original objective and current position are both present.
position = search.status()
# request_id is an original already accepted using Program.accept(...).
position = search.advance(host_for, decision={
    "revision": position["revision"],
    "requests": [request_id],
    "reason": "Investigate the accepted mechanism's unresolved finite premise.",
})
```

### Review and continuation

The prompt includes the original selected task and a compact current Search
position: status, disposition, revision, decision reason, review time, ready
requests and pending return tokens/statuses. It does not inline completed-entry
history, scientific reports, peer progress or catalogue contents. Read relevant
original evidence when making a decision, and reread the position before
committing it. This snapshot is context, not a second current-state store.
The equivalent CLI is `python -m autotqft.realization.research_scope prompt
--task "$owner_input_dir" --search-root "$control_dir"`; the Search must already
exist. Omitting `--search-root` preserves ordinary task preparation.

Completing an inquiry, or receiving all current inquiries, does not by itself
finish a continuing assignment. The owner decides whether useful work remains
within its delegation, or whether to wait, pause or explicitly complete the
Search, recording the scope and reason. A successor, parameter scan or larger
system is never mandatory. Temporary original-only recovery preserves the
scientific objective but grants no new work. Explicit pauses, completed Searches,
allocation limits and withdrawn investment remain binding. This prompt assembly
does not restart an exited owner; the existing launcher owns operational re-entry.

`host_for(request_id)` supplies the existing trusted Host configuration for that
original. `advance` commits the decision before entering Program/Host and runs
the explicitly selected entries; `follow=False` returns at the existing caller's
next receiving boundary. `run(request_id, host, follow=...)` permits independent
selected entries to progress concurrently without adding a scheduler. There is
no fixed branch count, new resource reservation or additional numerical method
approval. Root/model/job completion remains with its existing owner.

An inquiry return yields `search_decision_required` with original `returns` and
their exact tokens. The consumption owner reads the scientific originals, may
dispose of the old inquiry through Program, and accepts any new scope there.
It then supplies those received tokens and the accepted successor requests to
`advance`. Selection alone is not execution: `dispatch_intent_at` records the
committed handoff to dispatch; the original Host/C receipts establish actual
inference and computation. After a lost reply or receiving publication, reopen
`Search(program)` and call `advance(host_for)` without another decision. The
existing selected original is recovered; neither acceptance nor clocks reset.
After an explicit interruption or other nonautomatic return, acknowledge its
token and select that same original again to receive it. A retained product's
`delivery_available` does not mean its interrupted invocation, or the entire
numerical episode, has been received. Program/Host reads the original product
before launching another attempt. Selecting an existing entry remains possible
after its investment is paused, ended or answered; this does not reactivate
investment or authorize new calculations. A new Search selection still requires
an accepted Program inquiry. Retry exhaustion and time-allocation renewal remain
with the original caller and are not reset by this selection.
The revision serializes owner decisions and each received token identifies an
exact return. Unrelated background results remain pending without invalidating
an independent selection. Do not replay an old decision with a new revision to
bypass a conflicting owner choice or acknowledge a changed return.

The trusted CLI exposes the same steps:

```sh
python -m autotqft.realization.research_search --root "$control_dir" create
python -m autotqft.realization.research_search --root "$control_dir" status
python -m autotqft.realization.research_search --root "$control_dir" decide \
  --revision "$received_revision" --request "$accepted_request" \
  --reason "$selection_reason"
python -m autotqft.realization.research_search --root "$control_dir" run \
  "$accepted_request" --once
```

For numerical entries supply the existing `--runtime`, `--comparison-runtime`
and explicit `--time-allocation` when appropriate. Omitting the request from
`run` advances the persisted selected entries. The Python entry forwards explicit
Program dispatch options unchanged; it does not invent retry or deadline renewal.

The owner can explicitly select `waiting` with a finite future `review_at`, or
`paused`. This defers new search entries without withdrawing already admitted
inquiries or cancelling jobs. Use Program disposition for the latter authority
decision and the original scientific owner for job control. A dispatch intent
committed before a search pause remains recoverable; a queued successor cannot
start after that pause. Wait expiry returns responsibility to the owner and is
not permission to run. Unknown/unavailable owners leave the decision durable;
unrelated already selected work can still progress while another return is due.

Only an explicit `complete` decision ends the search, after selected returns are
received and each entry has a complete Worker delivery (`delivered`), complete
episode feedback (`feedback_ready`), or an explicit unstarted inquiry closure
(`ended`/`answered`) received from Program. A paused, unstarted inquiry is not
complete. After ending or renewing it in Program, select the same entry again
to receive that changed disposition or execute the renewed original; an old
pause token cannot stand in for the new return. Explicitly ending unstarted
work permits closure without forcing a scientific calculation.
`original_root` is a reservation, not proof that a role started. If expiry or
startup failure left only preparation, Program supplies its explicit terminal
selection and Host receives closure under the existing original lock. Worker
context and all episode roles, direct deliveries and aggregate reports are checked;
an unstarted next role cannot erase earlier work. A paused inquiry still needs
an owner decision, and a retained context or product keeps its original receiving
path. This neither renews investment nor discards retry/allocation history.
Candidate failure, `stop`, delivery,
allocation expiry and an operator model's final answer never imply completion.
An expired result retains its original episode and retry context. The lifecycle
does not select new science or prove search yield. Native owner attention, when
selected, uses the shared [Program receiving boundary](../continuation.md#original-inquiry-owner-receiving)
after Search has recorded the returned position; Search does not own native turns.
The owner must consume pending decisions and execute useful selections; integration
qualification needs actual follow-through, not just an active client or written
suggestion. Adopt at a new accepted boundary without editing frozen studies.

---

[Reviewing and continuing studies](../continuation.md)
