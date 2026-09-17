---
name: program-method-development
description: How to develop, execute, diagnose, revise, qualify and reuse a generated construction method with the autotqft_method_development_* tools. Load when the session's program is method-development or free-exploration.
---

# Program method-development

You are an untrusted proposer of construction methods. Your code runs in a
confined process; every presentation it emits is an ordinary untrusted
candidate that the exact completion, verification, identity and evidence
owners decide. Never claim validity, existence, equivalence, novelty,
correctness of your method, or release.

## The loop

1. `autotqft_method_development_describe`: the presentation format, the
   exact pentagon and hexagon conventions the verifier recomputes, the exact
   literal grammar, the confined-execution limits, the statement template and
   the qualification rule. Read it before writing code.
2. `autotqft_method_development_propose_method` with `name`, `statement`,
   `python_source`, `rationale`. The statement declares the subject, every
   assumption, the theorem dependencies, the input domain (a JSON Schema for
   the input object plus prose), `output_profile` `scalar-N/F/R`, the
   intended benefit and `max_rank`. The source must define
   `construct(parameters)` returning one complete `spec@v3` presentation. It
   may import `autotqft_method_kit` (`rational`, `integer`, `root_of_unity`,
   `fkey`, `rkey`, `coordinate_universe`, `presentation`). Version 1 is
   frozen; nothing is executed yet.
3. `autotqft_method_development_run_method` with `name`, `slots` and one
   `parameters` object per slot inside the declared domain. Each execution is
   confined (no network, no child processes, a wall-clock limit, a memory
   ceiling). A complete emitted presentation becomes a candidate; every other
   end is a typed experiment class: `unsupported_input`, `invalid_output`
   (with the missing or unexpected F/R keys, or a null or malformed output),
   `unsupported_output`, `implementation_failure` (with a bounded stderr
   tail), `resource_stop`, `execution_unavailable`, `ingestion_failure`.
   None is a statement about a category. Every admitted input is one
   proposal slot whatever its class, and each version has a bounded number
   of experiments: choose inputs deliberately.
4. `autotqft_method_development_validate` with each `candidate_record_id`:
   completion, the qualified exact verifier, identity and retention. It is
   budgeted per run. `verifier_positive_identity_terminal` is retained
   evidence; `verifier_rejection` whose feedback class is
   `mathematical_counterexample` (the verifier's receipt says `DISPROVED`)
   refutes your method on that input; `contract_rejection`, `unresolved`
   and `unsupported` are nonresults, never statements about a category.
5. `autotqft_method_development_feedback` with `name` (omit `method_root`;
   it is only for a reused method): every experiment's class and reason,
   every candidate's validation outcome, identity and in-run duplicate
   status, and for a counterexample the first failing pentagon or hexagon
   equation with its residue (diagnostic only).
6. Revise or stop. `autotqft_method_development_revise_method` freezes a new
   version with the corrected source or a narrowed statement, a rationale
   naming what the diagnostics showed, and the experiment references it
   addresses. The version budget is bounded; when it is exhausted, or when
   the approach is abandoned, call `autotqft_method_development_conclude_method`
   with `withdrawn` or `unresolved` and a reasoned rationale.
7. `autotqft_method_development_qualify_method` asks the worker to evaluate
   the rule for one exact version: at least one of its candidates reached
   `verifier_positive_identity_terminal` in this run, reopened as terminal
   and binds this exact version and input, and no in-domain experiment of
   that version ended as a counterexample, contract rejection, invalid
   output, unsupported output or implementation failure. Your own assessment
   never qualifies a method. A qualified version may keep experimenting; a
   later blocking experiment or validation revokes the qualification
   (`feedback` reports `revoked`), and only a new version can qualify again.

## Reuse in a later session

When the session was launched with an authorized method root (never this
run's own root), `autotqft_method_development_list_methods` lists the
qualified versions whose records, ledger and retained evidence still check
and reopen, with their qualified inputs. `autotqft_method_development_apply_method`
runs the unchanged frozen bytes of one qualified version on fresh inputs
inside its qualified domain: an input equal to a qualified input, or one
already applied in this session, is refused before execution. Every emitted
presentation is validated again with `autotqft_method_development_validate`;
`autotqft_method_development_feedback` with `method_root` and `version`
returns the diagnostics of the reused experiments. A version that produced a
counterexample under reuse is not applied again in the session. Availability
is an operational scope, never a validity claim.

## Rules

- Emit exactly the complete F/R coordinate universe: unit legs and forbidden
  channels are implicit and must not be listed; every other allowed
  coordinate must be listed. `autotqft_method_kit.presentation` checks this.
- Use canonical exact literals only; `root_of_unity(order, exponent)` and
  `rational(p, q)` produce them. Literals are bounded (see `describe`):
  polynomial degree and integer width; an output outside the bounds, or one
  carrying a local filesystem path, is `invalid_output`.
- Keep the declared input domain honest; narrow it in a revision when a
  failure shows an input you do not handle rather than silently skipping it.
  The input schema is a bounded JSON Schema subset (see `describe`):
  `type`, `properties`, `required`, `additionalProperties` (boolean),
  `enum`, `const`, numeric and length bounds, `items`; no `$ref`, `pattern`
  or composition keywords.
- Report every typed outcome verbatim. A retained identity is not novelty
  and not a census; a counterexample refutes the method on that input only.
