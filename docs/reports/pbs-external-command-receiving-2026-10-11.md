# PBS external-command receiving

The independent reviews of PRs #243 and #251 identified the same command-wrapper
defect already present on main `ea5e644f6`. An executable named `test` on the
command's selected PATH was replaced by the shell builtin. Its output marker
was absent although the retained command receipt reported exit zero.

## Responsibility and repair

The PBS adapter accepts an external program and an argument list, as the local
command runner does. Shell builtin selection is not an alternate scientific
execution method. The child subshell now uses native `exec` instead of
`command`; the enclosing shell still owns the completion receipt and signal
handling. Command environment overrides remain isolated from receipt writing.
No executor, runtime dependency, scheduling policy or scientific decision is
added.

The same-boundary audit checked the local runner, SSH command quoting and the
generated PBS script. Local execution already uses `os.execvpe`; it needs no
correction. The fixed SSH control commands do not select user scientific
programs through the defective builtin path. Both dependent PRs should receive
this shared correction rather than implement separate workarounds.

## Validation

The new regression executes the generated script with four external programs
whose names collide with ordinary or special shell builtins: `test`, `true`,
`printf` and `exec`. Each must preserve literal arguments, its output marker
and exit zero or 17. All 24 shell/command/exit combinations fail before repair
and pass afterward.

All 84 local/PBS tests pass on the repaired source. These include child-only
PATH changes, executable paths containing equals signs and spaces, startup
failure, process-group signals, retained receipts without scheduler history and
no repeat submission after a lost acknowledgement. The three locally available
shells are `sh`, POSIX-mode `bash` and `dash`. Plain `exec` is used because
the tested POSIX `dash` does not accept `exec --`.

These are real generated-script and local-process controls with scheduler
fixtures. No cluster job, new scientific calculation or performance experiment
was run. They do not qualify native PBS host exclusivity or close the separate
site-policy and hosted-remote-access obligations. Publication and merge remain
subject to review of the actual corrected head.
