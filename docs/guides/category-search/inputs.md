# Select the inputs

[Agentic category research](../category-search.md) · [Documentation](../../README.md)

## Selecting input files

Select inputs without copying databases or opening the host filesystem:

- `--retained-roots a:b` (or `AUTOTQFT_RETAINED_ROOTS`) selects parent
  directories of retained results/proofs. Use
  `autotqft_method_development_list_retained` to obtain the selected
  result/receipt IDs in method-only or free-exploration sessions. Stacking and
  gauging expose the same shared listing. Optional `include_structure=true`
  adds exact fusion and applicable braiding diagnostics; full data reach the
  method through `input_files`, not the catalogue response. Unreadable inputs
  remain explicit nonresults, not absent categories.
- `--method-roots a:b` (or `AUTOTQFT_METHOD_ROOTS`) selects external research roots
  for source/report inspection, selected report or ordinary JSON inputs,
  derivation or unchanged reuse. It is not a
  required memory system or a qualification of the methods.
  Use the exact `method_root` selector returned by `list_methods`. Distinct
  run roots named `worker` are distinguished as, for example, `first/worker`
  and `second/worker`; unique basenames remain short. These selectors address
  the launch's authorized roots, not arbitrary host paths. No directory
  rename, data copy, extra registry or new authorization syntax is needed.
- `run_method` / `apply_method` `input_files` maps flat JSON filenames
  other than `parameters.json` to those IDs or to this run's selected report
  experiment paths. For an authorized earlier report, use
  `input_files={"prior.json": {"method_root": "listed-root-name", "report_path": "recorded-experiment-path"}}`.
  The report is read in place, then its original bytes are supplied to the
  confined call; no method execution or category re-verification is involved
  in reading it. Root permission is required even when reusing another method.
  Retained inputs are `{spec, ...}`, preserving any recorded
  `splitting_basis`, `coefficient_coordinates` and `near_group_source`.
  A full result also exposes its recorded construction basis if its proof
  selected neither a basis nor a near-group source; a proof-only root cannot
  supply absent construction data. None of these inputs inherits validity.
  Damaged optional `CONSTRUCTION.json` is reported as unavailable by the public
  reader; independently proved data and required proof witnesses remain
  readable. Explicit construction/representation selection still requires its
  own readable, bound record. Damaged category proof is never ignored.
  Read `value['spec']`; absent auxiliary inputs are not regenerated.
  Small per-slot parameters remain bounded at 4,096 bytes. Reports keep their
  own JSON shape and have no mathematical authority.
- Ordinary mathematical input does not need to be a complete category or an
  already-produced finding. Use
  `input_files={"partial.json": {"input_path": "data/partial.json"}}`
  for a regular JSON file inside the current run root; add `method_root` to
  select an already-authorized research root. Paths are relative, with no
  traversal or symlinks. UTF-8, unique keys and finite JSON are checked;
  exact coefficient and coordinate checks still belong to the method/verifier.
  Original bytes are frozen once for this call, shared by its slots and copied
  read-only into confinement. No category/finding authority, arbitrary host
  access, source lock or extra input registry is introduced. Preserve required
  original input files under the creator's existing lifecycle responsibility;
  do not overwrite a scientific input needed by a retained finding.
- To pass recorded construction modules separately, use
  `input_files={"modules.json": {"result_id": ID, "component": "representation_data"}}`.
  This reads the existing group/module/fusion-basis object unchanged; ordinary
  ID selections keep the `{spec, ...}` shape. Missing records are unavailable,
  not reconstructed. These are research inputs, not a categorical symmetry
  action or proof; do not return them as a verifier auxiliary input.
- For finite-dimensional tensor bases, Python methods can call
  `autotqft_method_kit.tensor_basis()` and then `recouple(...)` to construct
  full nonunit F/R. `describe.conventions.tensor_basis` gives the signature,
  exact matrix/field conventions and optional associator. This loads the
  method's frozen shared helper, not the host repository; SymPy is needed only
  if selected. Assemble a complete spec from the resulting data and validate
  it normally. Caller-specific premises and encoding are not inferred.
  The same module exposes `reynolds_basis(...)` for finite-action intertwiners;
  `describe.conventions.reynolds_basis` specifies action order, projective
  inverses, grading-compatible seeds and normalization. Establish the complete
  Hom dimension and check all returned maps/decompositions. It replaces copying
  an averaging implementation into a method, not those premises or verification.

- For local matrix F equations, use `autotqft_method_kit.pentagon()`, or import
  `autotqft.completion.pentagon` in direct research. Call
  `pentagon_coordinates(labels, N, inputs=(a,b,c,d), outputs=(e,))`, then
  `pentagon_terms(labels, N, coordinate)`. `N` maps label triples to integer
  multiplicities. Every selected boundary path and internal multiplicity
  contraction is retained. `describe.conventions.matrix_pentagon` gives the
  coordinate convention. Supply your exact arithmetic, unit normalization and
  symbolic unknowns; missing F is never implicitly zero. A solution of selected
  equations still needs a complete presentation and ordinary full verification.
  This does not launch a solver or build inverse/gauge/identity data.

State what information was supplied. Select retained and method roots under
the study's information boundary: internal storage, confinement and a tool's
`source_blind` access class do not make literature-derived inputs source-blind.
The ordinary category writer defaults to `research`, not a discovery claim;
its optional source modes are declarations, not an information-content audit.
A parent's proof does
not transfer to changed output. Reuse requires a fresh launch grant and fresh
category verification; explicit withdrawal prevents unchanged application, not
inspection or a reasoned derivative.

---

[Agentic category research](../category-search.md) · [Next · Run the calculation](execution.md)
