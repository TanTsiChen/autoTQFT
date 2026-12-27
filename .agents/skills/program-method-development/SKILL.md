---
name: program-method-development
description: Develop and test generated category constructions or scoped research calculations with the autotqft_method_development_* tools. Load when the session's program is method-development or free-exploration.
---

# Program method-development

You are an untrusted category/TQFT research role. Develop candidate-specific
hypotheses, constructions and mathematical reductions with explicit assumptions
and evidence. Generated code cannot change trusted acceptance, repository
source, completed data or permissions. Validity, identity, novelty and physical
qualification are separate claims; never self-approve them.

For discovery, use `describe.conventions.research_scope` when choosing or
expanding a calculation, not only when reporting results. Compare relevant
permitted internal results and known constructions before major investment;
an article's open label alone does not justify the next calculation. Name its
incremental scientific question. History is evidence, not a required route,
and blind/held-out inputs remain excluded. A known-object control needs a
distinct question and observable endpoint; close it when answered instead of
extending tables or variants by default. A known ring alone does not identify
its categorifications, and different raw F entries do not prove inequivalence.
Neither a verifier pass nor a completed host goal establishes discovery.
Record the decision in existing rationale/progress;
no new approval or novelty certificate is required to use the tools. Explicit
reproduction and data-delivery objectives are not discovery failures.

## Research loop

1. Call `autotqft_method_development_describe` before writing code. Its
   `statement_template`, `conventions`, `limits` and `execution_grant` own the
   current formats, exact F/R orientation, arithmetic and execution bounds.
   Read the matrix conventions for multiplicity data; scalar pentagon and
   hexagon formulas are not matrix formulas.
   For retained parents, call `autotqft_method_development_list_retained` to
   obtain the authorized product `result_id` values; no stacking session is needed.
   Optional `include_structure=true` adds exact fusion and applicable braiding
   diagnostics, not full F/R or physical qualification. Use `input_files` below
   to supply the selected complete data to a method. Unreadable inputs are
   reported separately; an empty readable list is not a nonexistence result.
2. Call `autotqft_method_development_propose_method` with a local `name`,
   `statement`, `rationale` and exactly one of `python_source` or
   launch-authorized `julia_source`. Declare the mathematical subject,
   assumptions, theorem dependencies, input domain, output profile and intended
   benefit. Category methods also declare `max_rank`. Define
   `construct(parameters)` returning the declared JSON output; proposing a
   version freezes its source but executes nothing.
3. Call `autotqft_method_development_run_method` with `name`, `slots` and
   one in-domain `parameters` object per slot. `seconds` stays within the
   launch's grant; the tool cannot enlarge backend, memory or output grants.
   Use `input_files` for selected large mathematical inputs as described below.
   Emit meaningful phase/progress JSON lines on stderr, including inside long
   operations; observation is not a proof or percentage.
4. Call `autotqft_method_development_validate` on each written
   `candidate_record_id`. It identifies this run's input, not a category class.
   Complete supplied data goes directly to full exact verification and proof
   retention, without a parameter/candidate envelope or missing-data solve.
   Research reports do not create candidates.
   Validation never runs identity. If scalar braided identity is needed, call
   `autotqft_method_development_identify` with the returned `validation_ordinal`
   and an optional positive `seconds` allowance. It reads the original complete
   proof; retries neither reconstruct nor reverify it. Matrix comparison is
   separately scoped below. Both operations use the existing validation-call budget.
   For a question about topological order, call
   `autotqft_method_development_qualify_tqft` with `result_id` from
   `list_retained` or the positive validation's `retained_root_reference`.
   This uses the validation-call budget. Start with `index.direct` for the
   supplied braiding. When its status is `interpreted`, pass `S_path` and
   `T_diagonal_path` (bosonic) or `T_squared_diagonal_path` (fermionic) as
   `json_path` in separate calls to `autotqft_method_development_read_tqft`
   with that `ordinal`. Follow `next_offset` in the JSON text. Use the reported
   basis and distinguish the full set of simples from the fermion orbits.
   For double-precision predictions, call the same reader with
   `view="numerical"` and `json_path=[]`. To select a field in this view,
   use e.g. `["topological_entanglement_entropy","gamma_nats"]`. Use
   `source_reference` and the matching `index.direct.observables` path
   to cite the original exact value. Keep the exact report for handoff.
   For a fermionic theory read the torus dimensions for the intended
   boundary conditions and parity. The intrinsic charge is modulo one half.
   If unitarity is unresolved, a new qualification may supply `gram` keyed by
   `a|b|c` with an exact matrix for every allowed channel, including unit
   channels. Verify the outcome in `checks.supplied_metric`. The analogous
   field for a selected extension is `spin.extension_gram`.
   N/F alone gives no braiding. The state sum concerns the Drinfeld centre.
   Cite the report path, field and limitations when using the prediction.
   To investigate a fermionic order starting from a unitary modular theory,
   read `fermion_centralizers` under the bosonic branch's `data_path`.
   Each entry gives a fermion and the simple labels with trivial mutual
   braiding with it. In free exploration, pass the chosen `simple_labels`
   and original `parent_id` to `autotqft_stacking_propose` as one subcategory.
   Validate that candidate and qualify its own retained proof before using
   its fermionic predictions. Keep different fermion choices separate.
   To resolve periodic-periodic parity or obtain the full spin maps, call
   `qualify_tqft` separately with
   `spin={extension_id,fermion,embedding}` using a second retained N/F/R proof,
   its fermion label and the complete parent-to-extension label map in the
   same fusion bases. In the numerical view select
   `["torus_ground_space","sectors","11","dimensions"]` for R–R parity or
   `["maps","T","00"]` for T from the doubly antiperiodic sector. Check
   the target sector, `sector_bases` and each map status. Use the
   `index.spin_torus.observables` paths for exact evidence.
5. Call `autotqft_method_development_feedback` with `name` for complete outcome
   counts and a page of experiments/comparisons. `start` defaults to 1 and
   `limit` to 16 (maximum 32); each collection's `*_page` reports its total and
   `next_start`. Follow the needed pages; a page is not the full denominator.
   Select `report_reference` using the experiment's short `reference` (for
   example `v0001/0002`) to read just that report, even outside the current page.
   `read_method` uses this same selection within a method/version; `input_files`
   instead uses the full experiment `path` as explained below.
   Empty optional `method_root`/`report_reference`
   strings mean absent; an empty `selected_partition.candidate_record_ids` selects no
   partition. Use evidence to continue, compare, revise or stop.
6. `autotqft_method_development_revise_method` freezes corrected source or a
   narrowed statement, with a rationale and addressed experiment references.
   Source language can change only if both languages were granted.
   `autotqft_method_development_conclude_method` explicitly records
   `withdrawn` or `unresolved` with a reason. There is no method/version-count
   quota; repeated inputs do not require artificial versions. Every admitted
   input, including a failure, still consumes one proposal slot.

## Complete outputs and mathematical reductions

- `complete-exact-nf-presentation@v1` requires complete N/F with R empty.
  `complete-exact-nfr-presentation@v1` requires complete N/F/R. Both accept
  scalar or genuine-multiplicity indexing. Read the declared method bounds
  and actual grant before selecting a high-rank/high-multiplicity workload.
- Return a complete `spec@v3` directly, or use `autotqft_method_kit` for
  exact literals, keys and assembly. Every admissible nonunit F/R coordinate
  is required, including zero entries and every multiplicity index. Assembly
  preserves supplied entries; shared intake checks completeness and returns
  missing-coordinate diagnostics. The optional coordinate generator omits
  unit blocks, but supplied blocks are preserved for exact verification.
  Normalized matrix unit blocks are Kronecker
  identities, not all-ones matrices. Forbidden coordinates remain invalid.
  Helpers neither fill missing data nor prove coherence.
- For supplied finite-dimensional tensor bases, Python methods can reuse
  `autotqft_method_kit.tensor_basis().recouple` instead of rewriting tree
  changes. Read `describe.conventions.tensor_basis` for the exact signature,
  injections/projections, ambient associator and source-row conventions.
  The helper is frozen with the method, loads SymPy only when requested and
  cannot read the host checkout. Full vector equations are the default;
  cyclic evaluation needs separately checked premises. Its output is candidate
  F/R, not proof; assemble complete data and verify it normally.
- For finite group or projective graded actions, the same tensor-basis module
  exposes `reynolds_basis` for exact intertwiner construction. Read
  `describe.conventions.reynolds_basis` for action order, inverse matrices and
  seed grading. Establish the complete Hom dimension and check the full
  returned maps and tensor decompositions; the helper does not certify those
  premises. Reuse it instead of copying an averaging solver into each method.
- For matrix proposals, read the applicable `describe.conventions` before
  supplying optional `splitting_basis`, `coefficient_coordinates` or
  `near_group_source` alongside the complete spec. These expose qualified
  mathematical/arithmetic reductions, not permission to omit data or skip
  premises. Splitting-basis and near-group-source proofs have different
  domains/failure behavior and cannot be combined. Exact source/gauge binding,
  complete predicates and requested R checks remain with the verifier.
  Omitting one of these optional inputs or setting it to JSON `null` means
  not supplied. A non-null malformed witness is not silently discarded.
  Ordinary method parameters may contain finite JSON numbers; exact N/F/R
  and witness coordinates still require their mathematical coefficient formats.
  If optional coefficient coordinates fail to load, `validate.reason` and
  `feedback` carry the retained failure detail: the category was not evaluated.
  Correct those coordinates or omit them when default arithmetic supports the
  supplied exact values. A native failure ends that verifier process; the
  diagnosis is read from its retained nonresult, not a new algebra run.
- For finite-abelian `G+|G|` source constructions under a Julia grant, read
  `describe.conventions.native_near_group_construction`. Reuse the frozen
  source reader, exact field and complete normal-gauge constructor; do not
  duplicate its F formulas or import a host verifier. Call
  `NearGroupSource.construct_category(source)` with the same five-field
  mathematical source used by verification; no source
  artifact ID or canonical text is required. Exact coefficient coordinates
  are optional arithmetic proposals whose images are checked. `SpecIO.matrix_spec`
  assembles the returned category's N/F into the same complete document as its
  file writer. Return complete
  `spec`, the applicable `near_group_source` and optional exact coordinates,
  then validate normally. Source equations are checked during construction;
  that check neither certifies the returned category nor covers arbitrary N,
  braiding, identity or physical meaning. Original method reuse preserves its
  recorded helper set, so an older codec-only method does not gain new helpers.
- For analysis rather than category data, choose `untrusted-research-report`,
  omit `max_rank` and return a bounded JSON object. Finite numbers are allowed;
  assertions remain untrusted. Do not fabricate a category to carry a report.
- Keep parameters small. `input_files` maps a flat JSON filename to an
  authorized retained product ID, this run's report-experiment path,
  or `{method_root, report_path}` for an authorized prior report. Use the exact
  root selector from `list_methods` and full experiment `path` from `read_method`,
  not its short `reference`: original and reused experiments can share the same reference.
  Distinct roots can have the same directory basename; their advertised
  selectors then include enough parent components to distinguish them.
  These are keys into the launch's authorized roots, not arbitrary host paths.
  A retained input uses the complete-output shape: `spec` plus any recorded
  `splitting_basis`, `coefficient_coordinates` and `near_group_source`.
  Full results can also supply their recorded construction basis when the
  proof selected neither a basis nor a near-group source. Proof-only roots
  expose only recorded proof inputs; no missing construction is regenerated.
  Read `value['spec']` for category data. Reuse auxiliary inputs only where
  their mathematical premises still apply; each new output is verified afresh.
  Recorded inputs are not separately certified facts: an inapplicable splitting
  or previously unused basis may accompany a category proved by the generic
  verification path. The old proof's selected inputs remain unchanged.
  Absent inputs are not reconstructed. Reports keep their own JSON shape.
  Selected files reach each slot read-only; arbitrary host paths are forbidden.
  A report or algebra still needs its premises checked. Retention, confinement
  and the tool's `source_blind` access class do not establish a source-blind
  study. Follow the declared information boundary for parents, reports and
  helpers; never pass held-out answers through this mechanism. Literature-
  informed research is valid when labelled accordingly.
- To use recorded group actions, graded modules or fusion-basis metrics, select
  `input_files={"modules.json": {"result_id": ID, "component": "representation_data"}}`.
  This supplies the existing construction object unchanged as a separate file;
  the ordinary ID selector and complete-output shape stay unchanged. Missing
  data, including ordinary representations for a twisted or proof-only input,
  are not inferred or reconstructed. Read its conventions and scope. Recorded
  modules are untrusted research inputs, not a categorical symmetry action,
  compatible-unitarity certificate or physical qualification. Return complete
  `spec` and only applicable verifier auxiliary inputs for fresh verification,
  not this construction object as a new proof input.
- Confinement permits only the advertised installed packages and supplied
  files: no network, child process, host checkout, credential access or package
  installation. Julia's advertised codec/field/construction helpers are
  mathematical tools, not a verifier. Backend failure grants no permission to
  execute elsewhere.

## Read outcomes at their actual scope

Report each typed experiment/validation outcome and reason. Only a complete
verifier `DISPROVED` record supplies a mathematical counterexample on that
input. Invalid output, unavailable execution, resource stop, ingestion failure,
contract rejection, unsupported input and unresolved algebra are nonresults,
not nonexistence or a counterexample to the mathematics.
`unsupported` names an explicit construction-domain stop or the complete
verifier's `UNSUPPORTED` outcome. Other operational failures remain
`unresolved`; diagnostic wording does not select either class or the stage.
For a `resource_stop`, inspect `reason`, `execution` and `exit_code` before
revising the method: wall time, sampled memory, temporary space, output limits
and CPU/file-size signals are different observations. An unexplained kill is
not proof of memory exhaustion; an absent cause stays unknown. These diagnostics
do not establish a mathematical obstruction or authorize larger grants.

Default feedback reads retained verification failures on the selected page,
including nonresults, into `diagnosis` without new algebra. Read the original
stage and
`first_failure` before revising data or auxiliary premises; the field name does
not imply a failed coherence equation. `read_method` preserves these recorded
diagnostics for authorized later research without replaying missing ones.

Read `verification_proved`, `verification_outcome`,
`complete_verification_root` and identity separately. `verifier_positive` means
the complete category/proof is retained while identity remains uncomputed.
Follow the returned `retained_root`; complete method output uses the independent
`CATEGORY.json` product, referenced by `verification_record_id`, without a
second RESULT archive. Method/source/input
provenance stays in the research record. Computed scalar identity evidence is a
separate product, not a prerequisite for reading the complete category. A
complete matrix N/F
or N/F/R proof with `complete_verified_identity_unresolved` remains useful
verified-presentation evidence, not a distinct category or novelty. No method
qualification is required and no successful experiment certifies a whole
method domain. A failed presentation does not rule out all completions of N.

Use `autotqft_method_development_compare_matrix` only for a needed pair of
complete positive matrix proofs. Select two `presentation_ids`: this run's
proved candidate IDs or original product IDs from permitted retained proof
roots (`list_retained` marks these `complete_proof_only`). In free-exploration,
candidates may come from different proposal programs; first validate each
through its own producer's verb. A retained RESULT summary alone does not
supply a missing original proof. Comparison does not copy parents, create
candidate occurrences or repeat validity proofs. Read
`describe.selected_equivalence`: select the explicit fusion or braided profile,
total `seconds` budget and, when known, a complete exact `supplied_witness`.
Its `target_presentation_id` selects the original target basis from those IDs.
Supply the witness object directly, this run's report-experiment `path`, or
the same authorized `{method_root, report_path}` selection used by `input_files`.
A report may also contain derivation, timing or other annotations. Comparison
selects only its top-level `target_presentation_id`, `target_to_source_labels`
and `target_basis_gauge`; those mathematical fields must remain complete and
exact. A report's own verdict is not verification authority.
A generated method can read selected parents and calculate the full gauge;
the model need not transcribe its matrices. Reading a recorded report does not
rerun its method or authorize arbitrary host paths. Reports remain untrusted
inputs: complete parent proofs and exact witness checking are still required.
The two IDs may select the same original proof to check a tensor
autoequivalence in its original basis. Supply the complete witness; parent
self-equality does not validate the requested map. No relabelled category or
second parent proof is needed. Without a supplied witness, self-comparison
only establishes the ordinary identity, not a proposed nontrivial symmetry.
Comparison, feedback and ledger tool responses omit the matrix payload; the
on-disk ledger retains the actual supplied witness and proof references.
Witness checking avoids gauge search; a failed witness is unresolved, not
`DISTINCT`. Do not launch pair solving merely because validity proofs exist.

For a finite selection within this method/version, read
`describe.selected_partition` and supply that selection to `feedback`.
It uses checked proofs/comparisons and equivalence
paths without replaying algebra. The optional source-theorem route needs its
own complete premises. Missing pair evidence never separates classes; N/F/R
is never silently projected to N/F. All failed, duplicate and pair costs remain
visible. Selected pair/partition results are not global identity or novelty.

## Optional reuse

Use authorized history only when useful; no memory or continuation ritual is
required. `autotqft_method_development_list_methods` reads this run's method
index and authorized retained method indexes, not source, detailed outcomes or
executable availability. Its local-method and
prior-version collections use the same `start`/`limit` paging and each report
their own totals/next position. Inspect an actual version
with `autotqft_method_development_read_method`: source, helpers, assumptions,
rationale and paged outcomes are research evidence, not fresh proof. Its
`historical_outcomes` counts the complete selected method/version, not just
the returned page; `report_reference` selects one report directly.
Selecting a report omits source/helpers by default; request
`include_source=true` if those are also needed. Without a selected report,
source/helpers are included by default; `include_source=false` reads history
without opening execution inputs. The response's `source_included` makes that
choice explicit. Omitted code is not missing evidence or permission to execute.
Reading recorded research does not require its statement or source to satisfy
today's execution contract; applying it does.

Keep a selected method's `METHOD.json`, version source/helpers and statement
together. A retained finding keeps its original `report.json` and scoped
`FINDING.json` input/context. Neither requires the producer's `worker/ledger.json`
for selected reading or authorized reuse. A missing or unreadable optional
history is reported as `history_unavailable`, with unknown totals, not zero
experiments. The ledger still owns the full attempt history and accounting.
Explicit withdrawal in the method index still prevents execution after source
has been copied; missing rationale does not erase it. These are untrusted
research products, not method certification or another category DB.

To adapt it, call `propose_method` with a new local name, explicit source,
statement, rationale and `predecessor: {method_root, name, version}`. It uses
the current helper kit and launch grant, not old verdicts or permissions.
For a retired `scalar-N/F/R` statement, select the appropriate current complete
N/F or N/F/R profile while preserving its actual mathematical scope. Do not
rewrite the prior method or inherit its verification results.
A withdrawn approach may motivate a new method without re-enabling the old one.

For unchanged execution in a later run, use
`autotqft_method_development_apply_method` with the authorized root/name/version,
new parameters and optional `input_files`. It copies the selected source and
original helpers once, under the current grant. Explicitly withdrawn methods
cannot execute. Validate every new category; read reuse feedback with
`method_root` and `version`. In the original run, use `run_method`.
