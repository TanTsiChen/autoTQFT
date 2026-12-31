# Export a study

[Running and resuming large calculations](../execution.md) · [Documentation](../../README.md)

## Close completed work without retaining every working copy

The creator owns the lifetime of source copies, input staging and temporary
test material. Ordinary tests and preparation clean their temporary material
on both successful and exceptional exits; retain a needed unresolved failure
reproducer deliberately. Fix a demonstrated lifetime leak in its existing
harness instead of adding a global retention controller.

Preserve original proofs, numerical results, precision/coverage, negative results
and the actual producing source and environment in readable or demonstrated
recoverable form. Git history can replace an expanded checkout only when the
needed source is reachable and its required data/runtime remain available.
Intermediate transfer copies and old checkouts are not permanent evidence by
default. Completed DBs and original scientific evidence are not rewritten by
this cleanup. Retain numerical states needed for further measurements, solver
initialization or rechecks under the
[numerical lifecycle contract](../../design/numerical-input.md#numerical-result-and-state-lifecycle).

Storage reuse must preserve input isolation as well as bytes. Use independent
copies, including filesystem copy-on-write clones where supported, for private
execution inputs. Hardlinks can invalidate admission even when ordinary readers
still reopen the data. After changing archive storage, check the consuming
preparation/submission boundary as well as public readers.

At work-unit completion, handoff or PR preparation, record five short items in
the existing note: retained evidence location; source/environment; validation
and failures; remaining consumers; temporary-material disposition. A receiver
names paths it still needs and informs the creator when that dependency ends.
Before removing a copy, check actual processes and supported readers, not only
directory age, a screening label or a successful transfer. These rules do not
claim that every historical harness already enforces cleanup automatically.

## Export a numerical study with selected states

Use the existing Python handoff entrypoint from the qualified numerical
environment. Supply the original physical model and a fresh output directory:

```python
from autotqft.realization.study_handoff import export_numerical

receipt = export_numerical(
    run, output, physical,
    retain_states=selected_experiment_ids,
)
```

`None` keeps all available states, `[]` keeps completed results only, and an
explicit list keeps the chosen current or historical experiment IDs. Use
`stage="research"` for an unfrozen study. The function validates original
evidence, checks the independent archive and returns the retained/omitted IDs
and omitted logical array bytes. That byte count is not measured reclaimed
disk space. The original study and C pool are unchanged.
Choose a destination outside all original owners, including referenced C jobs,
source snapshots and historical state directories; aliases are resolved before
this check. An archive inside an owner is not an independent retirement copy.

Before retiring an original owner, collect its jobs, check whether measurements,
warm starts or other sessions still need its states, and move those consumers
to a suitable independent archive. Keep recoverable actual source and runtime;
available original C source snapshots travel with collected result exports.
Pending executions remain attached to their original pool/connection. Neither
an old directory nor successful export alone authorizes deletion. A results-only
archive supports result reading, spectral analysis, comparison and feedback;
it cannot repeat a measurement or initialize DMRG from an omitted state.

<a id="memory-budget-and-host-safety"></a>

---

[Running and resuming large calculations](../execution.md) · [Next · Plan and monitor resources](resources.md)
