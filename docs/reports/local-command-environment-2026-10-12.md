# Local command environment receiving

The same-class audit of PR #252 reproduced an existing local execution defect
on main `07c9c6561`. Explicit `LC_CTYPE=C` reached the native command as
`C.UTF-8`. The PBS and local implementations have separate launch paths;
this main-based correction contains no PBS, theory or numerical-kernel change.

## Cause and resulting boundary

The local driver applied scientific environment overrides before starting its
Python command bootstrap. This gave those settings two unintended consumers:
the bootstrap and the selected program. Python could coerce the requested
locale, a scientific `PYTHONHOME` could prevent a non-Python program from ever
starting, and a selected `sitecustomize` hook ran twice.

Command settings now apply once, immediately before native exec, after the
existing cancellation and driver-identity checks. Declared thread variables
and unbuffered Python output retain their existing precedence. The driver and
bootstrap use the controller's runtime, while the selected program owns its
environment and imports. Each control-process launch carries only the original
LC_CTYPE presence/value transiently in argv, restoring it after Python startup.
Absent and empty values remain distinct. The full inherited environment is
neither saved nor copied into new persistent evidence.

There is no new process, scheduler, request envelope, public option, job state
or scientific policy. The same driver owns the process group, admission,
observation, cancellation and release. Existing jobs and frozen sources are
not migrated or hotpatched. The private startup-argument format is internal
to this immutable execution source; public submit/inspect/stop calls are unchanged.

## Validation

All three added test methods fail on the original main source: inherited locale
is changed, a native shell command with scientific Python settings returns 1
instead of its own 17, and the selected startup hook runs twice instead of once.
An additional standalone public submit/inspect probe independently confirms
the explicit-locale mismatch before repair and exact preservation afterward.

On the corrected source:

- All **58 local execution tests pass without skips**, preserving process-group
  cancellation, driver-loss windows, lock independence, reconnection, native
  signals, thread initialization and resource-release controls.
- The locale control checks eight inherited/explicit cases, including missing,
  empty, C/POSIX and LC_ALL precedence. Original request bytes are unchanged.
- The scientific Python-home/module-path control leaves the bootstrap usable
  and passes those values unchanged to the selected native program. The Python
  startup-hook control observes exactly one selected-program startup.
- All **eight ordinary-file research-host tests pass**, including actual command
  execution, restricted physical inputs, caller loss and same-job reconnection.

Three lifetime fixtures deliberately pause the command bootstrap through a
startup hook. They now inject that hook through the controller test environment,
which owns the bootstrap, instead of the scientific request environment. Their
original stop, process-identity, no-science and resource-release assertions remain.
The change does not reduce those tests to simulated state transitions.

The original failing logs, corrected controls and small probe remain in the
external work unit. This finite correction does not qualify a live agent study,
remote PBS placement or the whole numerical release. Publication needs its own
independent review; it does not receive ongoing theory performance work.
