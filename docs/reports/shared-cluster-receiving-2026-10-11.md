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
