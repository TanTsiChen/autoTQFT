# PBS external-command receiving

The independent reviews of PRs #243 and #251 identified the same command-wrapper
defect already present on main `ea5e644f6`. An executable named `test` on the
command's selected PATH was replaced by the shell builtin. Its output marker
was absent although the retained command receipt reported exit zero.

## Responsibility and repair

The PBS adapter accepts an external program and an argument list, as the local
command runner does. Shell builtin selection is not an alternate scientific
execution method. Resolve the external executable in the command's working
directory and compute-side PATH, then pass its explicit path to `exec` in the
existing child subshell. This avoids both builtin selection and interpretation
of a program name as an `exec` option. The enclosing shell still owns the
completion receipt and signal handling. Command environment overrides remain
isolated from receipt writing. The PATH scan uses only positional scratch
state, so it does not overwrite inherited or selected environment variables.
No executor, runtime dependency, scheduling policy or scientific decision is
added.

The same-boundary audit checked the local runner, SSH command quoting and the
generated PBS script. Local execution already uses `os.execvpe`; it needs no
correction. The fixed SSH control commands do not select user scientific
programs through the defective builtin path. The shared correction belongs
here; numerical kernels do not need a workaround or a PBS dependency.

## Review correction

The first repair at `fe79385da` replaced `command` with plain `exec`. All 84
then-current local/PBS tests passed, including 24 builtin-collision controls,
but independent review reproduced another interpretation of the same input:
Bash-based `sh` consumed program names `-c` and `--` as `exec` options. The
requested executable was absent while the receipt still reported success.

This was an incomplete external-program boundary, not a scheduler or numerical
defect. Merely adding `--` would break the tested `dash`; wrapping with `env`
would reinterpret names containing `=`. Explicit path execution resolves the
whole input distinction once. Absolute and relative explicit paths bypass
PATH lookup; bare names search the selected compute-side PATH in order,
including empty entries denoting the working directory. Missing and
non-executable programs leave failed receipts. No controller-side resolution
or additional compute runtime is required.

## Corrected-source validation

The correction is composed with merged main `07c9c6561`. All 87 local/PBS tests
pass without skips. The expanded program-name regression covers eight names,
three argument/exit cases and three shells: 72 generated-script combinations.
It reproduces 24 failures before the correction and none afterward. Another
27 combinations exercise PATH ordering, relative and empty entries,
non-executable/directory candidates, absent programs and preserved environment
values. Existing process-group signals, missing scheduler history, literal
arguments and lost-acknowledgement controls remain passing.

An additional 54 direct generated-script controls independently vary literal
program names and absolute, relative and PATH spellings, including trailing
newlines, quotes, spaces, equals signs and leading options. Every intended
program executes with the expected arguments and exit 17, and its receipt
agrees. The three locally available shells are `sh`, POSIX-mode `bash` and
`dash`.

These are real generated-script and local-process controls with scheduler
fixtures. No cluster job, new scientific calculation or performance experiment
was run for this correction. They do not qualify native PBS host exclusivity
or close the separate site-policy and hosted-remote-access obligations.
Publication and merge remain subject to review of the actual corrected head.

## Independent publication closeout

The earlier mixed PR #243 was replaced by #253 (ordinary-command Numba thread
configuration) and #254 (parallel numerical rows). They were independently
reviewed and merged, respectively, at `317d7a95f` and `07c9c6561`. Neither
includes this repair. On their unified main, two actual local commands each
initialize the requested two-thread Numba pool and pass 11 native ED controls,
once in real and once in complex double precision. Eight compiled-row and
13 translation controls also pass with the execution package unavailable.
The remote repository checks on that merge pass. An initial test command
misspelled the translation module; the corrected 13-test selection passed.
No larger numerical performance campaign was repeated.

PR #251 remains a separate draft for native exclusive placement and site
qualification. Its site prerequisite does not block local scientific research.
