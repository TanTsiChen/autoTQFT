# Shared cluster command receiving

## Responsibility and source

PR #227 supplies one optional ordinary PBS command interface. Theory and
numerical tasks are received separately, with separate environment instructions
and scientific controls. C does not select methods, interpret results, transfer
scientific products or introduce another scheduler. The full-chain session owns
this shared-boundary audit and the downstream original-product reads.

- Main base: `aae848e5ab82550d71a2228c5ce2edee6019dba1`.
- Original PBS publication: `8d881a6f1c8e26c662173f13dbee6a13e0614322`.
- Updated remote PR reviewed: `561886833d394e73b23ba28955c22a6767a5f1d5`.
- Frozen scientific/execution source used by the remote commands:
  `d261c9f9fa2c75fb76cda1f713d041ec81c1c7a0`.

The remote PR update joins current main and changes only a receiving report
relative to the tested frozen source. All 655 staged source/contract files match
their recorded original bytes; scientific/execution code is unchanged. This
receiving now builds on the updated PR head, preserving original authorship.
No local C, verifier, lattice or numerical production code is replaced.

## Separate receiving

- [Theory receiving](theory-cluster-receiving-2026-10-11.md) owns the exact
  Python/Julia environment, complete category controls and category-reader result.
- [Numerical receiving](numerical-cluster-receiving-2026-10-11.md) owns the existing
  ED/DMRG environment, two-dimensional controls and original-state reading.

The [operation guide](../INSTALL_AND_OPERATE.md#theory-environment-setup) keeps
those setup instructions separate. Only submission, authorized physical host
separation, lifetime, reconnection, privacy and generic storage principles are
shared in the [PBS guide](../../prototype/autotqft/execution/PBS.md).

On the updated remote head, all 78 current local/PBS controls pass in 38.9 s.
The equivalent frozen source also passes all 28 privacy self-tests, source
lifecycle validation and the ordinary common gate (19.3 s). These are finite
command/interface checks, not whole-release qualification. The original
scalar-only remote report does not substitute for current matrix receiving.

A controller's imports do not qualify a submitted child process. Domain owners
check their own actual execution paths and read their retained scientific
results; neither command exit nor a native scheduler status is a verdict.
No production C defect was confirmed in this receiving scope.

## Access and retained evidence

Sessions with authorized ordinary Python/SSH control can use this interface.
The present confined `research-files` adapter remains local-only: its
`research_run` denies networking, and supplying a PBS profile does not change
that grant. Automatic remote exposure there needs separate host-adapter
qualification, without changing scientific APIs or relaxing confinement.

Private profiles, environment settings, commands and original results remain in
`WORK/shared-cluster-receiving-20261011-kw9tp11_`. Environment and task handoffs are
separate for theory and numerics. Compatible jobs reuse their owner's qualified
installation; they do not copy a whole environment or study on each invocation.
The two obsolete intermediate dependency installations from this receiving are
retired after the independent environments and original-product reads pass;
existing owner environments and original scientific results are preserved.
Connection loss and temporary resource waiting are not scientific rejection.
PR #227 remains subject to independent review; this unit does not merge it.

## Follow-up execution and privacy repair

Independent review of `7d438cf28` exposed four gaps beyond the earlier receiving:
signal termination could yield a successful fallback receipt; child environment
overrides could damage receipt generation; compact JSON host fields were missed;
and bare DNS values could be mistaken for source references. The DNS issue also
affected host lists and SSH URI authorities.

The repair keeps one command wrapper. Explicit signal traps preserve nonzero
termination, and `env` confines runtime overrides to the child. The wrapper's
utility environment and PBS identity remain intact. The scanner distinguishes
literal endpoints from explicit scalar source syntax and checks compact fields,
including later and nested fields. No scheduling, scientific admission or
automatic recovery policy is added.

The new adverse controls reproduce the original failures before repair. After
repair, 80 local/PBS controls pass, including actual generated scripts under
the available sh, Bash POSIX and dash shells, successful/failed commands with
isolated child environments, and TERM/HUP/INT/KILL interruption with scheduler
history absent. Forty privacy controls cover compact/pretty JSON, shell/YAML
settings, host lists, SSH URIs, safe examples and nondisclosing diagnostics.
These checks extend the execution boundary; original remote scientific receiving
retains its original source and scope. Active computations are unchanged.

## Command and source-context review follow-through

Independent review of `15cc21706` reproduced three remaining boundary errors:
an executable containing `=` could be consumed as an environment assignment and
reported complete without running; only the first host list on a compact JSON
line was inspected; and permitted scalar environment lookups were rejected as
literal hostnames. The third regression came from the preceding literal-context
repair. Passing its original controls did not qualify these additional inputs.

The command wrapper now applies child settings in a subshell and invokes the
literal command through the shell's `command` builtin. The parent still owns
receipt generation and PBS identity. Environment declaration and startup failures
remain nonzero; quoting, PATH lookup and argument boundaries remain explicit.
There is no new execution owner or scheduler. Local C already passes argv and
environment separately and needs no analogous correction.

The scanner walks every host list, continuing after each closing bracket and
across line breaks. One environment-expression pattern is shared with its
existing value checks, but only unquoted scalar source values may use that
exception. Quoted values, list members and URI authorities retain literal
semantics; literal fallbacks are still rejected. This remains a plaintext lint,
not a general source evaluator or configuration parser.

Validation covers 54 unchanged local-command controls and all 28 PBS controls,
including the six newly reproduced executable-path/argument cases, missing
runtime startup, child-only environments and signal interruption under the
available sh, Bash POSIX and dash shells. All 61 privacy self-tests pass, including
compact/multiline multiple lists, later profiles, safe runtime references and
unsafe quoted/fallback values. An intermediate shell invocation failed the dash
controls before correction; original failed logs remain retained. The repaired
shell path also passes 24 separate generated-script controls for literal names,
PATH lookup, argument values and successful/nonzero receipts across those shells.

These are actual local processes with PBS control-command fixtures, not fresh
site-scheduler or scientific qualification. Earlier remote results keep their
original source. Whole-host placement and confined research-host access remain
separate receiving tasks. This repair is prepared for independent PR review;
no merge or automatic restart of active calculations is part of it.

## Scalar-comment receiving repair

Independent review of `403af2474` found that cluster scalar checks included
trailing comments in the value. Eight matched source forms reproduced the
false rejection: shell references, Python environment/mapping lookups and
quoted or unquoted reserved example destinations passed without a comment
and failed with one. Existing self-tests did not cover this formatting.

Both the cluster scalar reader and the older generic assignment reader now
use one small extraction function. It skips quoted and escaped characters
and removes whitespace-separated hash comments outside those values.
An attached hash can be literal shell data and remains checked. The generic
reader no longer truncates every hash, including those inside literal values.
This changes value extraction, not permitted destinations or the literal/source
distinction. Full-line leak checks still inspect the original line; the lint
does not become a source-language parser or evaluate expressions.

All 99 privacy self-tests pass, including 38 new controls. The added tests fail
on the prior implementation before the repair. Separate public-scanner probes
confirm 24 repaired commented-value cases, eight unchanged plain safe values
and 18 rejected literal/fallback cases. Actual staged reads fail on the old
scanner and pass on the repaired scanner; cold and warm history scans of the
portable fixture both pass. Shell syntax, outgoing-source privacy, lifecycle,
ledger and diff checks pass. Test material is synthetic and diagnostics do not
echo the candidate values.

PBS execution, scientific consumers and runtime configuration are unchanged.
This repair does not repeat the earlier execution or remote scientific
qualification. The updated PR still requires independent review.

## Deployment boundary closeout

The architecture review of `5d5e715f2` found one unnecessary coupling: loading
one profile inspected every other profile in the same file to reject duplicate
physical hosts. This also rejected same-owner alternative queue configurations
and unfinished unrelated profiles, while separate files bypassed that check.
It did not establish cross-session theory/numerical host isolation.

`load` now constructs only the selected profile through the existing `Cluster`
validation. Deployment owners retain the requirement to keep theory and
numerical physical assignments disjoint, including aliases and separate
configuration files. Selected-profile validation, exclusion of declared login
nodes, native host selection and the actual startup-host check remain intact.
No role field, assignment registry, resource estimator or scheduling layer is
introduced. The operations guide distinguishes deployment qualification from
routine allocation/progress observations and reuses qualified runtimes.

The previous global-uniqueness assertion is replaced with actual generated
command controls for a selected profile alone, beside a same-host alternative
queue, and beside an unfinished profile. The last two cases fail on the prior
implementation. All three now execute with the selected queue and retain
readable completion records. Separate adverse controls preserve rejection of
invalid selected destinations, paths and walltimes before any command starts.

All 83 local/PBS tests and 99 privacy self-tests pass. The execution suite
retains signal, command/environment isolation, host mismatch, lost-response
and original-receipt controls. This is a finite command/configuration change;
it neither repeats the earlier remote scientific receiving nor qualifies
site-wide exclusivity or hosted-agent remote access. Those remain separate
receiving obligations, and the changed head requires independent review.
