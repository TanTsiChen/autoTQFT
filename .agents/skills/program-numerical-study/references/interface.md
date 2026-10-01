# Inputs, source selectors and retained evidence

Use `autotqft_numerical_study_describe` and `read` to inspect the complete
physical model and numeric resource policy. Follow pagination to the end.
Only registered resources are available; references are data, not file access.
Select text from returned references or `describe.resources` entries with
`readable_as_text=true`; binary states are measurement inputs. After `collect`,
read `record.resource` for a solve or `measurement.resource` for an observation.
For a large JSON object, `read(keys_only=true, json_path=[...])` pages its complete
key list with the ordinary text offsets; select keys in a later read for values.
Structure reads also accept arrays and scalars, returning `[]` for their named
keys, `value_type`, and an array's `element_count`. Mixed-type batches are valid.
Omit `keys_only` for actual values; array path steps are integers.
New measurements bind their run's complete original spectral view through
`spectral_evidence_reference`; read that catalogue resource for prefix and
coverage uncertainty. Historical measurements may embed that view instead.
`describe.research` identifies supplied research inputs and their exposure in
earlier studies. `describe.research_question` and `research_resources` give the
question and resource catalogue, including kinds and exact `read.json_path`
selectors. Ordinary research receives no supplied target topological answers.
Use complete physical definitions, general theory and eligible experience to
develop your own hypotheses. Recognizing a model is permitted; supplied target
answers and evaluator references remain outside ordinary inputs.

An optional `inputs/research.json` carries a general question and references,
explicitly declared `target_answers: not_supplied`. It must not supply preset
TQFT answers or target-aware interpretation. A declaration is not a content
audit: if a resource supplies an expected phase or result, identify the exposure
and do not use it as blind evidence. General methods and hypotheses developed
from the Hamiltonian and observed data remain appropriate.
`selection_context: target_aware_lattice_proposer` records that the question was
chosen upstream after target-aware reasoning, even though preset answers are
not supplied here. Preserve that provenance; do not call the selected follow-up
independent blind confirmation.

When `describe.history` is nonempty, inspect the original frozen analyses
and all attempts through the listed `history/s...` resources. Earlier studies
retain their actual instances, parameters, errors and failed attempts. They
are not independent repeats. Each study retains its original research inputs;
informed or undeclared historical exposure cannot be presented as a blind control.
General resources explicitly declared without target answers may remain in history.
History binds the same
physical model; it does not grant arbitrary access to old raw arrays.
Tools use `create_experiment` and `experiment_id` (plural `experiment_ids`).
Each ID selects one calculation, not one state. The original `pNNNN` IDs and
retained `plan`/`plans` fields and `plans/` paths are unchanged; `read` returns
those original bytes. Use the current argument names when selecting that evidence.
`describe.history[].frames` states which original frames are supplied. Existing
measurement, transport, size and sector tools accept those experiment identifiers,
for example `history/s0001/p0001`. They preserve the original basis, sector,
precision and coverage. Missing states remain unavailable. A policy with
`max_runs: 0` permits new measurements and a separate analysis of retained states
without new ED or treating historical attempts as current computations.

For an ordinary size/geometry scan, pass `instances: [{shape, periodic}, ...]`
to `create_experiment`, with shared parameters, method and low-energy options. It returns
ordinary experiment identifiers for independent execution; no per-size algorithm or
rationale is required. A shared reason can state the physical question.
Additional instances and measurements remain available after inspecting results.

Declare exactly one measurement source: `experiment_id` for a single ED/MPS run,
`sector_analysis` for an ED union, `candidate_experiment_ids` for an ordered MPS span,
or `mes_bases` for reuse of saved MES bases. MES references already bind the
source frame and state count; omit `experiment_id`, `candidate_experiment_ids` and `qs` when
using them. Coverage remains separate from the selected state's source precision.
One saved MES basis can supply products, entanglement or TEE in ED and MPS,
preserving its original normalized rays and finite nonorthogonality. These
measurements need no boundary-cycle claim; modular interpretation still does.

For specified physical states within one retained prefix, supply
`state_coefficients: {real, imaginary}` with orthonormal columns and one `qs`.
This preserves coherence and source uncertainty. General combinations are not
automatically eigenstates. Resolve fermionic total parity before interpreting
pure-state entropy; a parity-mixed diagnostic is not a physical measurement.
