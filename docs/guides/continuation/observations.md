# Record observations

[Reviewing and continuing studies](../continuation.md) · [Documentation](../../README.md)

## Concurrent observations

Program serializes each original Host observation through this publication;
another caller receives `host_active` while it is in progress. Explicit adoption
through `returned` uses that same original lock and the saved-observation checks
below; lock acquisition alone does not establish observation freshness. Different originals may
still proceed concurrently. Before publication, Program retains the observed
return in `return-receiving/<original>/return.json`: a small operational receipt
with evidence locators, not a second scientific workspace. Publication commits
the receipt ID, selected Search position and optional notification record in one
transaction. A retained unpublished receipt takes precedence over Host entry:
`run`/`advance` republishes it when storage recovers, without calling Host, even
when it is a failure with no product. A committed receipt cannot consume a later
explicit retry, including after a lost caller reply. If the original was first
selected into Search after that receipt was published, the new entry has not yet
received it. `Search.record` / `Program.returned` and original re-entry through
`run` / `advance` / `dispatch` first commit this selected receiving without
entering Host or launching a Worker. A failed receiving write retries the same
receipt. This distinction uses the entry's existing outcome: it is empty for
first receiving and retained across an explicit retry selection.

First receiving shares the token of an existing matching Program notice and
preserves its sent, acknowledged or uncertain state. It does not send that notice
again. The Search review still needs its separate owner decision; acknowledging
a Program notice does not select further work. If receiving was configured only
after the original return and no notification record exists, explicit first
adoption creates that record with the selected command. Without notification
configuration, the result is received into Search alone. A completed Search stays
closed, and quiet progress remains quiet. Host's scientific context
and original results remain authoritative for actual research re-entry.
The returned `owner_receiving_error` describes publication or notification failure
separately from the retained scientific outcome; `advance` retains these diagnostics by
original in `owner_receiving_errors` while progressing other selected entries.
Repeated cold receiving does not reopen
an acknowledged Search return merely because a successful launch code is absent.
For an unstarted original, the return contains its work disposition and decision
evidence. Mutable related-request and alias-association context remains available
through `inspect`; it is not a new return and cannot reopen a completed Search.
A completed Search keeps its final position even if a later Program observation
changes, such as an `ended` to `answered` annotation or an unavailable original
artifact. Those later returns remain visible, notifiable and acknowledgeable
through Program `returns` / `received`, without a new Search decision. Active,
waiting and paused Searches continue to receive selected observations normally.

Adopt the shared caller at a safe boundary; do not hot-edit frozen research.
The trusted Python caller may use `Program.returned(request, saved_outcome)` to
receive a saved original. Original/owner bindings are checked before any receipt
replacement or pending publication. A matching current observation reuses its
receipt, preserving publication and acknowledgement; it cannot consume a newly
selected Search retry. A delayed different observation is refused without
changing the current receipt, Search position or notification. `dispatch` returns
`owner_receiving_receipt` with the observation ID; a contended dispatch returns
`None` because it made no original observation, and adopting that busy reply does
nothing. Legacy unstamped values may be adopted initially or when they match the
current observation; a changed legacy value needs the explicit check below.

## Recording a new observation

For a genuinely new external observation or deliberate recovery of an older
product, capture `checked = program.return_receipt(request)` **before** observing
or reviewing that original. Then call
`program.returned(request, outcome, expected_receipt=checked)`.
`Search.record` accepts the same keyword. If another observation arrived during
that work, receiving refuses the replacement: re-read the original and decide
again. `None` means no prior receipt was observed and also participates in this
check. This permits recovery of a valid old product and publication of genuinely
new failures or pending progress; no status is permanently preferred. It grants
no new calculation, renewal or successor. Do not mechanically read the latest
ID only to force an unchecked saved value through this boundary, invent a result,
or treat an intermediate role report as a whole-inquiry return.

The same operations are available to an external caller whose scientific source
must remain frozen. Run the maintained receiver in a separate process with its
own `PYTHONPATH`; the scientific process keeps its original source and runtime:

```sh
# Before the selected original observation:
PYTHONPATH="$receiving_source/prototype" "$receiving_python" -B -m \
  autotqft.realization.research_investment --root "$control_dir" \
  return-receipt "$request_id" > "$observation_file"

# After the original caller has saved its actual whole-inquiry return:
PYTHONPATH="$receiving_source/prototype" "$receiving_python" -B -m \
  autotqft.realization.research_investment --root "$control_dir" \
  returned "$request_id" --outcome "$outcome_file" --observation "$observation_file"
```

The observation file contains the canonical `original_request` and current
`receipt` (possibly `null`); another original's capture cannot authorize this
replacement. Both commands print the current receipt view. That view is not an
owner acknowledgement, notification receipt or scientific completion verdict.
In particular, adopting a contended reply with no observation publishes nothing.
These commands enter neither Host nor a Worker and do not renew withdrawn work.
They use the existing Program return records, not a separate receiving database.

After a lost publication reply, `returned` without `--observation` can receive
the same saved outcome again under the Python API's matching-observation rules;
a different current outcome is refused. Do not recapture the current receipt
just to retry a stale result. Publication is silent by default. The existing
external notifier can deliver the pending notice, or a trusted external caller
may explicitly use `--notify-owner`. The research role cannot select that
command. Configuring a receiver alone does not add publication to a frozen
caller: its actual invocation/return boundary must use these operations and be
qualified before automatic receiving is claimed.

This entry separates Program's own top-level `owner_receiving_error` and
`owner_receiving_receipt` before retention. The saved caller value remains unchanged;
nested evidence and other outcome fields retain their meaning. Identity comparison uses the same
separation for earlier saved observations, preserving their acknowledgement and
uncertain notification attempt rather than creating a new token. Sending that
uncertain notice again still requires explicit `notify-returns --retry`.
An old caller does not acquire this integration merely because its Program has
been configured. Preserve its job/context/allocation identities and qualify the
actual owner command on the selected source. Unconfigured programs retain their
existing behavior. This API/state is outside scientific-role grants.

The [qualification report](../../reports/fullchain-owner-receiving-2026-11-07.txt)
separates composed controls, native queue controls and actual scientific adoption.
It does not infer scientific yield from successful notification or test counts.

---

[Reviewing and continuing studies](../continuation.md) · [Next · Continue a search](review.md)
