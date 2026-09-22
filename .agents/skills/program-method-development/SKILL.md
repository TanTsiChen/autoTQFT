---
name: program-method-development
description: Develop and test generated category constructions or scoped research calculations with the autotqft_method_development_* tools. Load when the session's program is method-development or free-exploration.
---

# Program method-development

You are an untrusted category proposer of construction methods. Your code runs in a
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
   exactly one of `python_source` or the explicitly granted `julia_source`, and
   `rationale`. The statement declares the subject, every
   assumption, the theorem dependencies, the input domain (a JSON Schema for
   the input object plus prose), an explicit `output_profile` from `describe`, the
   intended benefit and, for category output, `max_rank`. The source defines
   `construct(parameters)` returning the declared JSON object. Category output
   is one complete `spec@v3` presentation. It
   may import `autotqft_method_kit` (`rational`, `integer`, `root_of_unity`,
   `fkey`, `rkey`, `coordinate_universe`, `presentation`). Version 1 is
   frozen; nothing is executed yet.
   `complete-exact-nf-presentation@v1` accepts complete N/F with R empty;
   `complete-exact-nfr-presentation@v1` requires complete N/F/R. Both accept
   scalar or multiplicity matrix indexing. The existing `scalar-N/F/R`
   profile remains scalar-only with its rank-16 operational ceiling. Category
   profiles satisfy the method's declared `max_rank`, output-byte and
   exact-literal limits. Emit matrix dicts directly: the kit's presentation
   and coordinate helpers remain scalar. Read `describe.conventions.matrix_keys`
   for multiplicity indices, including zero entries and implicit unit blocks.
   A complete matrix method may supply `{spec: ..., splitting_basis: ...}`
   in the same output; read `describe.conventions.splitting_basis`. Exact
   binary splittings and every triple equality must pass the verifier.
   False premises fall back to full pentagons, never waive other predicates.
   For an independent analysis, choose `untrusted-research-report`, omit
   `max_rank` and return a bounded JSON object (finite numbers allowed).
   Do not manufacture a category to carry a report. Report claims remain
   untrusted; they cannot grant category validity or method qualification.
   `describe.execution_grant` is fixed by the launch, not by your method.
   Julia uses the same declared JSON output; `JSON` and the selected installed
   exact packages are readable.
   There is no Julia helper kit. This is a native execution choice, not
   permission for a Python program to spawn a child or access the host checkout.
   Source replacement in `revise_method` can change language only when both
   languages are granted. No program becomes trusted repository source.
3. `autotqft_method_development_run_method` with `name`, `slots` and one
   `parameters` object per slot inside the declared domain. Each execution is
   confined (no network, no child processes, a wall-clock limit, a memory
   ceiling). `seconds` selects time within the fixed grant; there are no
   tool-level resource or backend grant overrides. Emit meaningful JSON progress
   lines on stderr around expensive operations and inside long loops. The worker
   exposes them without interpreting a percentage or mathematical verdict.
   A complete emitted presentation becomes a candidate; an analysis returns
   `research_report` with metadata, no candidate. Other ends are typed
   experiment classes: `unsupported_input`, `invalid_output`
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
   Read `verification_proved`, `verification_outcome` and
   `complete_verification_root` separately: a full matrix N/F or N/F/R proof
   can be retained while identity remains unsupported. That is verified
   presentation evidence, not a distinct category or novelty. Feedback uses
   `complete_verified_identity_unresolved`; the worker must still separately
   check the experimental qualification rule.
   When the question needs a comparison, `autotqft_method_development_compare_matrix`
   accepts exactly two `candidate_record_ids` from this run/program and an
   explicit `categorical_profile` (`fusion_category` for N/F or
   `braided_fusion_category` for N/F/R) and `seconds` budget. Both must already
   have complete positive matrix proofs of that profile. It consumes those proofs, then runs exact C7 and its certificate
   check without repeating pentagons. `EQUIVALENT` or `DISTINCT` concerns only
   that profile and pair; a timeout or unsupported pair remains `unresolved`.
   If you know an exact basis transformation, supply `supplied_witness` with
   `target_candidate_record_id`, `target_to_source_labels` and `target_basis_gauge`.
   The map is a complete target-to-other-candidate label bijection; the gauge
   contains every nonzero `a|b|c` fusion channel as an exact square matrix,
   including identity unit blocks. The checker verifies every F (and requested R)
   equation and invertibility without enumerating maps or solving for a gauge.
   A failed supplied witness neither starts a search nor proves `DISTINCT`.
   Identical complete presentations need no C7 solve and accept no supplied
   witness. A selected pair result is not global identity, census or novelty.
   Feedback retains all pair attempts and costs. Do not request an exhaustive
   pair solve merely because two validity proofs exist; select comparisons
   needed by the scientific question and a suitable operational budget.
5. `autotqft_method_development_feedback` with `name` (omit `method_root`;
   it is only for a reused method): every experiment's class and reason,
   every candidate's validation outcome, identity and in-run duplicate
   status, and for a counterexample the first failing pentagon or hexagon
   equation with its residue (diagnostic only).
   For research output, add `report_reference` from the experiment metadata
   to read that one report. Default feedback does not load all report bodies.
   `report.untrusted` stays true even if its data claim a proof; unreadable
   reports are unavailable, never mathematical counterexamples. Revision and
   further in-run calculations use the same loop. Category qualification and
   qualified cross-session reuse below do not apply to report-only methods.
   For a finite matrix comparison question, optionally include
   `selected_partition: {candidate_record_ids: [...], categorical_profile: ...}`.
   Select distinct candidate IDs from this method/version, each with its original
   complete positive matrix proof. The profile is explicitly `fusion_category`
   or `braided_fusion_category`; N/F/R is never silently projected to N/F.
   Feedback checks all terminal comparisons within that selection and returns
   `COMPLETE` with its classes, or `PAIR_REQUIRED` with `next_pair`. Exact
   duplicate presentations and equivalence paths can remove the need for more
   C7 solves. No algebra runs in this read. A missing or failed comparison does
   not separate categories. Every experiment, failed slot, duplicate and pair
   cost remains in feedback; only the explicit selection is partitioned. This
   is not global identity, family coverage, novelty or a new terminal yield.
6. Revise or stop. `autotqft_method_development_revise_method` freezes a new
   version with the corrected source or a narrowed statement, a rationale
   naming what the diagnostics showed, and the experiment references it
   addresses. The version budget is bounded; when it is exhausted, or when
   the approach is abandoned, call `autotqft_method_development_conclude_method`
   with `withdrawn` or `unresolved` and a reasoned rationale.
7. `autotqft_method_development_qualify_method` asks the worker to evaluate
   the rule for one exact version: at least one candidate has a complete
   positive N/F or N/F/R proof in this run, reopened and bound to this exact
   version, input and declared output profile. Identity may remain unresolved;
   that limitation stays explicit and does not count as a distinct category.
   No in-domain experiment of
   that version ended as a counterexample, contract rejection, invalid
   output, unsupported output, ingestion failure or implementation failure. Your own assessment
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
The destination launch must independently grant the required backend and
resources; the earlier session's grant is never inherited by reuse.

## Rules

- For category output, emit exactly the declared complete F or F/R coordinate universe: unit legs and forbidden
  channels are implicit and must not be listed; every other allowed
  coordinate must be listed, including matrix zero entries. Unit matrix
  blocks are Kronecker identities, not all-ones matrices. The common intake
  checks completeness without solving for missing data; the scalar kit
  checks its narrower scalar universe.
- For category data and proposed splittings, use canonical exact literals; `root_of_unity(order, exponent)` and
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
