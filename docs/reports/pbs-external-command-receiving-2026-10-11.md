# PBS external-command receiving

The independent reviews of PRs #243 and #251 identified the same command-wrapper
defect already present on main `ea5e644f6`. An executable named `test` on the
command's selected PATH was replaced by the shell builtin. Its output marker
was absent although the retained command receipt reported exit zero.

## Responsibility and repair

The PBS adapter accepts an external program and an argument list, as the local
command runner does. Shell builtin selection is not an alternate scientific
execution method. A standard-library Python launcher now owns the literal
argument list and actual `os.execve` attempts. `os.get_exec_path` supplies
the ordered command PATH; only an execution failure permits trying its next
entry. A successful exec replaces the launcher, so an actual program's exit
126 or 127 can never cause another program to run. Explicit paths bypass search.
Relative paths receive an explicit `./` prefix without resolving symlinks or
changing the child environment; this also protects option-leading script names
from interpretation by their shebang runtime.

The parent shell still owns its signal traps and completion receipts. The launcher
starts before applying command overrides, with `-I -S`, and imports no
scientific package. Compute-side Python 3 is now an explicit prerequisite;
the private `launcher_python` profile field defaults to `python3` and can
select another installed interpreter. This is a process replacement, not a
new supervisor, scheduler, scientific environment or policy layer.

The same-boundary PATH audit checked the local runner, SSH command quoting and
the generated PBS script. Local execution already uses `os.execvpe`; its PATH
lookup needs no correction. The later startup-state audit below records a
separate existing local environment defect. Fixed SSH control commands do not select user scientific
programs through the defective builtin path. The shared correction belongs
here; numerical kernels do not need a workaround or a PBS dependency.

## Earlier shell-only corrections

The first repair at `fe79385da` replaced `command` with plain `exec`. All 84
then-current local/PBS tests passed, including 24 builtin-collision controls,
but independent review reproduced another interpretation of the same input:
Bash-based `sh` consumed program names `-c` and `--` as `exec` options. The
requested executable was absent while the receipt still reported success.

This was an incomplete external-program boundary, not a scheduler or numerical
defect. Merely adding `--` would break the tested `dash`; wrapping with `env`
would reinterpret names containing `=`. The next repair at `e6e6c95ae`
resolved explicit paths using shell file/permission checks. Those checks
removed operand reinterpretation, but did not establish that exec could
succeed: a script with a missing or non-executable interpreter passed them.
On dash, the base continued to a later valid PATH executable while that
repair stopped with 127 or 126. Native local lookup confirmed the regression.
The current launch boundary replaces those predictive filesystem checks with
the operating system's actual exec result and preserves the original argv
and environment. There is no controller-side executable resolution.

## Earlier corrected-source validation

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

## Exec-failure boundary correction — 2026-10-12

Independent review of `512f8429b` reproduced missing and non-executable shebang
interpreters blocking a later valid PATH program. The standard-library launcher
above replaces the shell prediction loop. Actual program exits never trigger
PATH retry, and no new command state or numerical dependency is introduced.

The related audit covers explicit/relative/PATH spellings, empty PATH components,
option-leading script names, literal argv/environment, failed bootstrap, signal
handling and receipt writing. Python's direct `execvpe` passes an unprefixed
relative script name to the kernel for an empty PATH component; shebang runtimes
can then interpret `-c` as an option. The explicit path prefix preserves the
already supported literal-script case without changing the child PATH or
resolving symlinks. The command itself still owns its scientific runtime.

Validation of the resulting source:

- All **35 PBS tests** pass without skips, including **36 new actual-script
  cases** for missing/blocked interpreters and real exits 126/127 across three
  program names and three shells.
- All **55 unchanged local-execution tests** pass in the accompanying run.
- The existing **54 independent literal-program controls** pass across absolute,
  relative and PATH spellings, preserving original PATH values and arguments.
- **12 additional corrected-head differential cases**, against the original
  main script and native local lookup, preserve selected programs and exit
  receipts. The previously failing dash cases now run the later executable
  and return 17. Successful programs returning 126/127 run only once.
- The bootstrap environment and scientific environment are tested separately,
  including deliberately unusable scientific Python settings with a non-Python
  command, a selected launcher path, and an absent launcher.

An initial test draft incorrectly required one shell-specific missing-launcher
exit code; the corrected assertion requires failure and no scientific execution.
The existing PATH tests caught the shebang operand detail before publication;
their assertions were preserved.

These are generated-script and process controls, not live PBS/site qualification.
The compute-side Python 3 prerequisite must be included in deployment checks.
PR #251 remains draft and must receive the corrected prerequisite before its
separate native exclusive-placement acceptance. Independent review of this
publication is still required; no merge is performed by this correction.

## Bootstrap-state correction — 2026-10-12

Independent reviews of `b4b028721` confirmed two regressions: an ignored
SIGPIPE/SIGXFSZ could turn native termination into completion, and Python's
startup locale coercion could change the command's text classification. These
share a launch-boundary cause. Correct argv/PATH resolution does not make an
intermediate runtime transparent to the program it subsequently executes.

The correction keeps one command replacement and the existing receipt owner:

- Restore SIGPIPE, SIGXFZ and SIGXFSZ where available, matching the existing
  local runner and Python's documented
  [native-child signal restoration](https://docs.python.org/3/library/subprocess.html#subprocess.Popen).
  Other signal dispositions are not broadly reset.
- Capture the original `LC_CTYPE` presence and value in the shell before
  Python starts. Restore it in the child environment, then apply the command's
  explicit overrides. Absent and empty values remain different; setting
  `LC_ALL` or `LANG` does not inadvertently inherit a coerced `LC_CTYPE`.
  This contains Python's documented
  [locale-coercion effect](https://docs.python.org/3/using/cmdline.html#envvar-PYTHONCOERCECLOCALE)
  without imposing a locale on either the launcher or the scientific runtime.

No additional process, persistent artifact, configuration option, scheduler,
scientific default or inference dependency is introduced. PATH attempts,
literal argv, command-specific environments and original receipt writing
retain their existing owners.

Before repair, two new public submission/inspection tests reproduce 24 failing
subcases. On the corrected source all **92 local/PBS tests pass without skips**.
The added controls cover six signal cases and thirty locale cases across `sh`,
POSIX Bash and `dash`, including inherited/explicit C/POSIX settings, missing
and empty variables and `LC_ALL` precedence. Native grep behavior, environment
values, command side effects and exit receipts match direct native controls.
An initial signal assertion mistook Bash's diagnostic echo of the command text
for program output; the corrected control inspects an actual output file and
the exit status instead. Original unsuccessful logs are retained.
All 54 independent literal-program/argument controls also pass unchanged.

The same-class local audit also reproduces an existing defect outside this PBS
patch: explicit `LC_CTYPE=C` is applied before the local Python command bootstrap
and becomes `C.UTF-8` before native exec. Its signal restoration already works.
That environment repair has a separate implementation/publication boundary;
the unchanged local test suite does not qualify locale transparency.

These controls exercise real processes with scheduler fixtures, not a live PBS
allocation or site exclusion. Corrected-head independent review remains needed.
PR #251 stays draft. PR #255 is not merged: theory's ongoing verifier-performance
research and owner closeout remain separate from its passing fixed-head reviews.
