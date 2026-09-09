module NumericalSummaryRenderer

using SHA
using ..HarnessTypes
using ..Renderer: canonical_json, objective_language_lint, rendering_budget_record
using ..Renderer: numerical_method_text, GROUND_SYMBOL_DEFINITIONS

export DEFAULT_NUMERICAL_SUMMARY_BUDGET,
  render_numerical_summary,
  numerical_summary_rendering_receipt_data,
  numerical_summary_rendering_receipt_envelope,
  numerical_summary_renderer_source_sha256,
  numerical_summary_template_sha256

const RENDERER_ID = "numerical_validation_summary_renderer"
const RENDERER_VERSION = "1"
const TEMPLATE_VERSION = "numerical-validation-summary-markdown-v1"
const MAXIMUM_SUMMARY_MARKDOWN_BYTES = 64 * 1024
const MAXIMUM_LIMITATIONS = 8
const RUN_PAYLOAD_PATTERN = r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/(?:(?:inputs/model)|outputs)/[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$"
const TEMPLATE_CONTRACT = join([
  "# Numerical Results Summary",
  "## 1. Ground-state degeneracy",
  "## 2. Modular S and T matrices",
  "## Limitations",
  "sort:shape_family_id,size_metric_value,N_sites,size_id",
  "display:largest-copied-size-per-observable",
  "inline-matrices:S<=1,T<=1",
  "newline:LF",
], "\n") * "\n"

const DEFAULT_NUMERICAL_SUMMARY_BUDGET = HarnessTypes.RenderingBudget(
  maximum_inline_scalar_count = 64,
  maximum_inline_vector_length = 16,
  maximum_inline_matrix_dimension = 6,
  maximum_inline_table_rows = 64,
  maximum_inline_json_bytes = 4096,
  maximum_markdown_bytes = MAXIMUM_SUMMARY_MARKDOWN_BYTES,
  maximum_comprehensive_json_bytes = 2 * 1024 * 1024,
)

numerical_summary_renderer_source_sha256() = bytes2hex(sha256(read(@__FILE__)))
numerical_summary_template_sha256() = bytes2hex(sha256(codeunits(TEMPLATE_CONTRACT)))
artifact_data(artifact) = haskey(artifact, "data") ? artifact["data"] : artifact
string_dict(value) = Dict{String, Any}(String(key) => child for (key, child) in pairs(value))

function budget_value(budget, field)
  if budget isa AbstractDict
    haskey(budget, String(field)) && return Int(budget[String(field)])
  elseif hasproperty(budget, field)
    return Int(getproperty(budget, field))
  end
  error("Numerical-summary rendering budget lacks $(field).")
end

function validate_summary_budget(budget)
  for field in fieldnames(HarnessTypes.RenderingBudget)
    budget_value(budget, field) >= 0 || error(
      "Numerical-summary rendering budget $(field) must be nonnegative.",
    )
  end
  return budget
end

function summary_rendering_budget_record(budget)
  record = string_dict(rendering_budget_record(budget))
  record["policy_id"] = "numerical_summary_rendering_budget_v1"
  record["maximum_markdown_bytes"] = min(
    Int(record["maximum_markdown_bytes"]), MAXIMUM_SUMMARY_MARKDOWN_BYTES,
  )
  return record
end

function markdown_escape(value)
  return replace(
    string(value), '&' => "&amp;", '`' => "&#96;", '|' => "\\|",
    '\n' => "<br>", '\r' => "",
  )
end

function limitation_markdown(value)
  text = join(split(replace(String(value), '\r' => ' ', '\n' => ' ', '\t' => ' ')), " ")
  return replace(
    text,
    '&' => "&amp;", '<' => "&lt;", '>' => "&gt;", '#' => "&#35;",
    '`' => "&#96;", '*' => "&#42;", '_' => "&#95;", '[' => "&#91;",
    ']' => "&#93;", '|' => "&#124;",
  )
end

function status_to_text(status; subject = :general, count = nothing)
  code = status === nothing ? "UNAVAILABLE" : String(status)
  code == "COMPLETED" && return "Finished"
  code == "COMPLETE" && return "All requested results are available"
  code == "PARTIAL" && return "Finished, but some requested results are missing"
  code == "FAILED" && return "Stopped because of an error"
  code == "TIMEOUT" && return "Stopped after reaching the time limit"
  code == "RESOURCE_UNAVAILABLE" && return "The required computing resources are not available"
  code == "DEPENDENCY_MISSING" && return "Required software is missing"
  code == "OUTPUT_INVALID" && return "The calculation finished, but the saved result did not pass the checks"
  code == "REPORTED" && return "Calculated"
  code == "AVAILABLE" && return "Available"
  code == "PASS" && return "Passed"
  code == "COMPARED" && return "Compared"
  code == "CONFIRMED" && return "Confirmed"
  code == "IDENTIFIED" && return "Identified"
  code == "UNIQUE" && return "One result was identified"
  code == "SURVIVES" && return "Passed the checks"
  code == "BLIND_VALID" && return "Validated without using a known answer"
  code == "SEPARATE_COMPARISONS" && return "Compared separately"
  code == "COMPLETE_FINITE_SPACE" && return "All finite states were included"
  code == "EXACT_ACROSS_SIZES" && return "The same value was found at every completed size"
  code == "VALIDATED_COMMENSURABILITY_PATTERN" &&
    return "The values follow a confirmed repeating pattern across sizes"
  code == "PARTIALLY_CONSISTENT" &&
    return "Some sizes agree, but the value is not the same at every size"
  code == "ESTABLISHED" && return "Supported by the completed checks"
  code == "CONTRADICTED" && return "Contradicted by the completed checks"
  code == "INSUFFICIENT_EVIDENCE" && return "Not enough evidence"
  code == "APPLICABLE" && return "Applies to this calculation"
  code == "EXECUTED" && return "The calculation step ran"
  code == "NOT_EXECUTED" && return "The calculation step did not run"
  code == "ATTEMPTED" && return "The calculation step was attempted"
  code == "SUFFICIENT" && return "Enough data were available"
  code == "INSUFFICIENT" && return "Not enough data were available"
  code == "NOT_REQUIRED" && return "Not required"
  code == "EVALUATED" && return "Checked"
  code == "NOT_REQUESTED" && return "Not requested"
  code == "UNSTABLE" && return "The result changed when one size was omitted"
  code == "VALIDATED" && return "Passed the checks"
  code == "INCOMPLETE" && return "Some required results are missing"
  code == "INCONCLUSIVE" && return "The available data do not support a conclusion"
  code == "ALIGNED" && return "Matched after the allowed relabeling"
  code == "SELECTED" && return "Chosen for the result"
  code == "UNIQUELY_IDENTIFIED" && return "One result was identified"
  code == "LABEL_AMBIGUOUS" && return "Several possible state labelings remain"
  code == "UNIDENTIFIED" && return "No result was identified"
  if code == "AMBIGUOUS"
    suffix = count === nothing ? "" : " ($(count))"
    return subject == :fusion ? "Several possible rule sets remain$(suffix)" :
      subject in (:s_matrix, :t_matrix, :matrix) ? "Several possible matrices remain$(suffix)" :
      "Several possible results remain$(suffix)"
  end
  code == "INSUFFICIENT_DATA" && return "Not enough data"
  code == "UNRESOLVED" && subject == :fusion_comparison && return "Equivalence under relabeling could not be determined"
  code == "UNRESOLVED" && return subject == :fusion ?
    "Not yet evaluated or required conventions remain unresolved" : "Could not be determined"
  code == "NOT_APPLICABLE" && return subject in (:s_matrix, :t_matrix, :matrix) ?
    "Not calculated by this method" : "Not needed for this calculation"
  code == "UNAVAILABLE" && return subject == :fusion ?
    "Evaluated; no branch passed the fusion checks" : "No usable result is available"
  code == "DIAGNOSTIC_ONLY" && return "Shown only as an extra check; not used as the main result"
  code == "FAIL" && return "Did not pass"
  code == "NOT_EVALUATED" && return "Not checked"
  code in ("STABLE", "CONSISTENT") && return "Consistent across the sizes studied"
  code == "INCONSISTENT" && return "The result changes across the sizes studied"
  code == "TREND_ONLY" && return "A trend is visible, but there are too few sizes for a reliable extrapolation"
  code == "LOW_CONFIDENCE" && return "An estimate is available, but it is not yet reliable"
  code == "QUANTITATIVE" && return "A numerical estimate is available"
  code == "MODEL_DEPENDENT" && return "The estimate changes when a different fitting form is used"
  return "The saved result needs further review"
end

# generation_status records whether the report accounts for every requested
# branch and result state. It is not an availability or scientific-success
# verdict, so metadata needs wording specific to report completeness.
function report_status_text(status)
  code = status === nothing ? "UNAVAILABLE" : String(status)
  code == "COMPLETE" &&
    return "Complete; calculation availability and quality are reported below."
  code == "PARTIAL" &&
    return "Partial; some requested result states are still missing."
  code == "UNAVAILABLE" &&
    return "Unavailable; no complete result accounting was available."
  return "Unrecognized report status; see the JSON file for the recorded value."
end

safe_string(value, fallback = "") = value === nothing ? fallback : String(value)
safe_float(value, fallback = Inf) = value isa Real && !(value isa Bool) && isfinite(value) ?
  Float64(value) : fallback
safe_int(value, fallback = typemax(Int)) = value isa Integer && !(value isa Bool) ?
  Int(value) : fallback
natural_text_key(value) = replace(safe_string(value, "~"), r"\d+" => matched ->
  lpad(String(matched), 20, '0'))

function sorted_per_size(records)
  return sort!(collect(records); by = record -> (
    safe_string(get(record, "shape_family_id", nothing), "~"),
    safe_float(get(record, "size_metric_value", nothing)),
    safe_int(get(record, "N_sites", nothing)),
    natural_text_key(get(record, "size_id", nothing)),
  ))
end

function numeric_text(value)
  value isa Real && !(value isa Bool) || error("Displayed value must be real-valued.")
  isfinite(value) || error("Displayed value must be finite.")
  return canonical_json(value)
end

function complex_text(real_value, imag_value)
  real = numeric_text(real_value)
  imag_value == 0 && return real
  imag = numeric_text(abs(imag_value))
  real_value == 0 && return (imag_value < 0 ? "-" : "") * imag * "im"
  return real * (imag_value < 0 ? "-" : "+") * imag * "im"
end

function matrix_shape(matrix)
  matrix isa AbstractDict && haskey(matrix, "real") && haskey(matrix, "imag") ||
    error("Displayed complex matrix must contain real and imag arrays.")
  real_rows, imag_rows = matrix["real"], matrix["imag"]
  real_rows isa AbstractVector && imag_rows isa AbstractVector && !isempty(real_rows) ||
    error("Displayed complex matrix must be a nonempty square array.")
  length(real_rows) == length(imag_rows) || error("Complex matrix row counts differ.")
  dimension = length(real_rows)
  for index in eachindex(real_rows)
    length(real_rows[index]) == dimension && length(imag_rows[index]) == dimension ||
      error("Displayed complex matrix must be square and non-ragged.")
    for column in 1:dimension
      numeric_text(real_rows[index][column])
      numeric_text(imag_rows[index][column])
    end
  end
  return dimension
end

function inline_matrix(matrix, budget)
  dimension = matrix_shape(matrix)
  scalar_count = 2dimension^2
  dimension <= budget_value(budget, :maximum_inline_matrix_dimension) || return nothing
  scalar_count <= budget_value(budget, :maximum_inline_scalar_count) || return nothing
  ncodeunits(canonical_json(matrix)) <= budget_value(budget, :maximum_inline_json_bytes) ||
    return nothing
  return join([
    "`[" * join([
      complex_text(matrix["real"][row][column], matrix["imag"][row][column])
      for column in 1:dimension
    ], ", ") * "]`" for row in 1:dimension
  ], "  \n")
end

function physical_size_text(record)
  if get(record, "L1", nothing) isa Integer && get(record, "L2", nothing) isa Integer
    return "$(record["L1"]) × $(record["L2"])"
  end
  sites = get(record, "N_sites", nothing)
  return sites isa Integer ? "$(sites) sites" : "Geometry not recorded"
end

function display_data(data)
  # Geometry is already validated in the ground-space records. Enrich only the
  # rendering view; never infer physical shape from an internal family label.
  view = deepcopy(data)
  ground = get(view["ground_state_degeneracy"], "per_size", Any[])
  geometry = Dict(String(record["size_id"]) => record for record in ground)
  for record in get(view["modular_data"], "per_size", Any[])
    source = get(geometry, String(record["size_id"]), nothing)
    source === nothing && continue
    for candidate in get(source, "candidate_manifolds", Any[])
      matches = [branch for branch in get(record, "candidate_manifold_results", Any[])
        if branch["candidate_id"] == candidate["candidate_id"]]
      isempty(matches) && continue
      branch = only(matches)
      candidate["evaluated"] = any(key -> get(branch[key], "evaluation_state", "NOT_RUN") == "COMPLETED", ("s", "t", "fusion"))
    end
    for key in ("L1", "L2")
      haskey(source, key) && (record[key] = source[key])
    end
  end
  return view
end

function render_metadata!(io, data)
  sizes = unique(physical_size_text.(sorted_per_size(get(
    data["ground_state_degeneracy"], "per_size", Any[],
  ))))
  isempty(sizes) && append!(sizes, unique(physical_size_text.(get(
    data["modular_data"], "per_size", Any[],
  ))))
  sizes_text = isempty(sizes) ? "0" : join(markdown_escape.(sizes), ", ")
  println(io, "Model: ", markdown_escape(get(data, "model_id", "unknown")))
  println(io, "System sizes included in this report: ", sizes_text)
  println(io, "Report status: ", report_status_text(get(data, "generation_status", nothing)))
end

ratio_text(record) = get(record, "splitting_to_gap_ratio", nothing) === nothing ? "Not available" : begin
  text = numeric_text(record["splitting_to_gap_ratio"])
  upper = get(record, "splitting_to_gap_ratio_upper", nothing)
  upper === nothing ? text : "$(text) (upper bound $(numeric_text(upper)))"
end

function ground_meaning(record)
  status = get(record, "status", "UNAVAILABLE")
  status == "NOT_APPLICABLE" && get(record, "degeneracy", nothing) == 1 &&
    return "Not needed because only one ground state was found"
  status == "UNRESOLVED" && return "Could not be determined, so the ratio was not used"
  return status_to_text(status; subject = :ground)
end

function candidate_follow_up(candidate)
  get(candidate, "follow_up_evaluation_state", "") == "FAILED" && return "started; stopped before completion"
  (get(candidate, "evaluated", false) || get(candidate, "follow_up_evaluation_state", "") == "COMPLETED") && return "evaluated"
  get(candidate, "follow_up_evaluation_state", "") == "NOT_REQUESTED" && return "not requested"
  get(candidate, "follow_up_reason_code", "") == "RESOURCE_LIMIT" && return "not evaluated: resource limit"
  get(candidate, "follow_up_reason_code", "") == "COMMON_BASIS_STATES_UNAVAILABLE" &&
    return "not evaluated: common-basis states unavailable"
  get(candidate, "follow_up_reason_code", "") == "CUT_GEOMETRY_NOT_AVAILABLE" &&
    return "not evaluated: required spatial cuts unavailable"
  status = String(candidate["follow_up_status"])
  status == "ELIGIBLE" && return "MES and Modular S eligible"
  reasons = String.(get(candidate, "reason_codes", Any[]))
  "RESOURCE_LIMIT" in reasons && return "not evaluated: resource limit"
  any(reason -> occursin("COVERAGE", reason) || occursin("SECTOR", reason), reasons) &&
    return "unresolved: missing sector coverage"
  any(reason -> occursin("EXCLUDED", reason) || occursin("GAP", reason), reasons) &&
    return "unresolved: excluded-state gap not resolved"
  return status == "UNRESOLVED" ? "unresolved numerical evidence" : "did not pass the follow-up screen"
end

function render_candidate_ground!(io, records, ground)
  println(io, "The lowest-level multiplicity counts eigenvalues indistinguishable within the recorded numerical tolerance; it is unresolved when error intervals do not determine this count. " *
    "A quasi-degenerate low-energy manifold may contain several states with a small finite-size splitting " *
    "and a larger gap to the next state. Its dimension is q; δ is its energy width and Δ is the gap " *
    "to the next computed state, so δ/Δ is the dimensionless splitting-to-gap ratio.\n")
  println(io, "A minimum-entanglement state (MES) minimizes entanglement across a spatial cut within a candidate manifold. " *
    "The Lanczos method approximates low-energy eigenpairs in a Krylov subspace generated by repeated " *
    "Hamiltonian action. A residual norm measures the error in an eigenvalue equation.\n")
  println(io, "| Size | Lowest-level multiplicity within numerical tolerance | Candidate low-energy manifold | δ/Δ | Follow-up calculation | Numerical method |")
  println(io, "| --- | ---: | --- | ---: | --- | --- |")
  for record in records
    candidates = get(record, "candidate_manifolds", Any[])
    method = get(get(record, "method", Dict()), "display_name", "method not recorded")
    for candidate in (isempty(candidates) ? [nothing] : candidates)
      println(io, "| ", markdown_escape(physical_size_text(record)), " | ",
        (record["exact_ground_eigenspace_multiplicity"] === nothing ? "unresolved" : numeric_text(record["exact_ground_eigenspace_multiplicity"])), " | ",
        candidate === nothing ? "none" : "q = $(candidate["dimension"])", " | ",
        candidate === nothing ? "not available" : ratio_text(candidate), " | ",
        candidate === nothing ? (get(record, "enumeration_complete", true) ? "no eligible multi-state manifold" : "candidate evidence incomplete") : markdown_escape(candidate_follow_up(candidate)),
        " | ", markdown_escape(method), " |")
    end
  end
  for record in records
    candidates = get(record, "candidate_manifolds", Any[])
    eligible = [c for c in candidates if c["dimension"] > 1 && c["follow_up_status"] == "ELIGIBLE"]
    if length(eligible) > 1
      println(io, "\nSeveral candidate manifolds remain at ", physical_size_text(record), "; follow-up calculations are kept separate.")
    end
    if !get(record, "search_scope_complete", true)
      println(io, "\nThe stored low-energy spectrum contains too few converged eigenstates to check the declared maximum candidate dimension. More low-energy states are required.")
    elseif !get(record, "enumeration_complete", true) || any(c -> c["follow_up_status"] == "UNRESOLVED", candidates)
      println(io, "\nThe available low-energy data do not determine the candidate manifolds because sector coverage or excluded-state evidence is incomplete.")
    elseif isempty(eligible)
      println(io, "\nNo multi-state candidate passed the numerical follow-up screen at ", physical_size_text(record),
        ". This does not establish the absence of topological order.")
    end
  end
  for branch in get(ground, "candidate_size_dependence", Any[])
    dependence = branch["size_dependence"]
    println(io, "\nFor q = ", branch["dimension"], ", ", lowercase(status_to_text(dependence["ratio_trend_status"])), ".")
    if get(dependence, "thermodynamic_estimate", nothing) !== nothing
      println(io, "The ", markdown_escape(replace(string(dependence["selected_fit"]), "_" => " ")),
        " fit gives a limiting splitting-to-gap ratio of ", numeric_text(dependence["thermodynamic_estimate"]),
        "; confidence interval ", markdown_escape(string(dependence["confidence_interval"])), ".")
    end
  end
  isempty(get(ground, "candidate_size_dependence", Any[])) &&
    println(io, "\nCandidate-specific size dependence requires compatible sizes with the same candidate dimension.")
end

function render_ground!(io, ground)
  records = sorted_per_size(get(ground, "per_size", Any[]))
  any(record -> haskey(record, "candidate_manifolds"), records) &&
    return render_candidate_ground!(io, records, ground)
  println(io, GROUND_SYMBOL_DEFINITIONS, "\n")
  if isempty(records)
    println(io, "No ground-state result was available.")
    println(io, "The JSON file records why this result is missing.")
    return
  end
  println(io, "| Size | Candidate ground states q | δ/Δ | What this means |")
  println(io, "| --- | ---: | ---: | --- |")
  for record in records
    println(
      io, "| ", markdown_escape(physical_size_text(record)), " | ",
      numeric_text(record["degeneracy"]), " | ", ratio_text(record), " | ",
      markdown_escape(ground_meaning(record)), " |",
    )
  end
  dependence = get(ground, "size_dependence", Dict{String, Any}())
  families = sort!(unique(safe_string(get(record, "shape_family_id", nothing), "unspecified shape")
    for record in records))
  for family in families
    family_records = filter(record ->
      safe_string(get(record, "shape_family_id", nothing), "unspecified shape") == family, records)
    q_values = join((numeric_text(record["degeneracy"]) for record in family_records), " → ")
    ratios = join((get(record, "splitting_to_gap_ratio", nothing) === nothing ? "not available" :
      numeric_text(record["splitting_to_gap_ratio"]) for record in family_records), " → ")
    family_text = length(families) == 1 ? "" :
      " for systems of sizes " * join(physical_size_text.(family_records), ", ")
    family_degeneracies = [record["degeneracy"] for record in family_records]
    trustworthy_counts = all(record -> get(record, "status", "UNAVAILABLE") in (
      "REPORTED", "NOT_APPLICABLE",
    ), family_records)
    if !trustworthy_counts || length(family_records) < 2
      println(io, "\nThe available data did not determine whether the ground-state count is stable",
        family_text, ". Candidate counts were: ", q_values, ".")
    elseif length(unique(family_degeneracies)) == 1
      println(io, "\nThe same ground-state count was found at all completed sizes",
        family_text, ": ", q_values, ".")
    else
      println(io, "\nThe ground-state count changes across the completed sizes",
        family_text, ": ", q_values, ".")
    end
    println(io, "The splitting-to-gap ratio changes as ", ratios, ".")
  end
  consistency = get(dependence, "degeneracy_consistency", "UNRESOLVED")
  dependence_available = get(dependence, "status", "UNRESOLVED") == "AVAILABLE"
  all_counts_trustworthy = all(record -> get(record, "status", "UNAVAILABLE") in (
    "REPORTED", "NOT_APPLICABLE",
  ), records)
  if dependence_available && all_counts_trustworthy &&
      consistency == "VALIDATED_COMMENSURABILITY_PATTERN"
    println(io, "Across all completed systems, the ground-state counts follow a confirmed repeating pattern.")
  elseif dependence_available && all_counts_trustworthy &&
      consistency == "PARTIALLY_CONSISTENT"
    println(io, "Some completed sizes have the same ground-state count, but not all sizes agree.")
  elseif dependence_available && all_counts_trustworthy && consistency == "INCONSISTENT"
    println(io, "Across all completed systems, no consistent ground-state count was found.")
  end
  if dependence_available
    println(io, status_to_text(get(dependence, "ratio_trend_status", "UNRESOLVED")), ".")
  else
    println(io, "The available data did not support a reliable comparison across sizes.")
  end
end

function section_status_text(section, id_key, subject)
  if haskey(section, "evaluation_state")
    evaluation = section["evaluation_state"]
    result = section["result_state"]
    reason = section["reason_code"]
    evaluation == "NOT_REQUESTED" && return "not requested"
    evaluation == "FAILED" && return "started; failed before completion"
    evaluation == "COMPLETED" && result == "QUALITY_CHECK_FAILED" &&
      return subject == :fusion ? "calculated; no branch passed" : "calculated; quality checks failed"
    evaluation == "COMPLETED" && result == "AVAILABLE" && return "calculated and accepted"
    evaluation == "COMPLETED" && result == "AMBIGUOUS" && return subject == :fusion ?
      "calculated; several fusion rules remain" : "several matrices remain"
    evaluation == "COMPLETED" && return result == "NOT_APPLICABLE" ? "not applicable" : "calculated; unresolved"
    reason == "VALIDATED_MAPPING_CLASS_ACTION_UNAVAILABLE" && return "not run: no validated Dehn-twist action"
    reason == "NO_ELIGIBLE_CANDIDATE_MANIFOLD" && return "not run: no eligible multi-state manifold"
    reason == "ONE_DIMENSIONAL_MANIFOLD" && return "not applicable: one-dimensional manifold"
    reason == "RESOURCE_LIMIT" && return "not run: resource limit"
    reason == "COMMON_BASIS_STATES_UNAVAILABLE" && return "not run: common-basis states unavailable"
    reason == "CUT_GEOMETRY_NOT_AVAILABLE" && return "not run: two valid spatial cuts unavailable"
    reason == "VALIDATED_S_UNAVAILABLE" && return "not run: validated S unavailable"
    reason == "FOLLOW_UP_NOT_RUN" && return "not run: follow-up calculation pending"
    result == "NOT_APPLICABLE" && return "not applicable"
    return "not run: numerical evidence unresolved"
  end
  status = get(section, "status", nothing)
  if status == "AMBIGUOUS" && length(get(section, id_key, Any[])) < 2
    return status_to_text("UNRESOLVED"; subject = subject)
  end
  return status_to_text(status; subject = subject)
end

physical_size_key(record) = (
  safe_float(get(record, "size_metric_value", nothing), -Inf),
  safe_int(get(record, "N_sites", nothing), typemin(Int)),
  natural_text_key(get(record, "size_id", nothing)),
)

function largest_record(records, predicate)
  matching = filter(predicate, collect(records))
  isempty(matching) && return nothing
  sort!(matching; by = physical_size_key)
  return last(matching)
end

function render_matrix_representatives!(io, modular, budget; include_matrix_contents = true)
  records = get(modular, "per_size", Any[])
  for (label, key) in (("S", "s"), ("T", "t"))
    id_key = key == "s" ? "branch_ids" : "candidate_ids"
    record = largest_record(records, item -> begin
      section = get(item, key, Dict{String, Any}())
      get(section, "representative_matrix", nothing) !== nothing ||
        get(section, "status", "") == "AMBIGUOUS"
    end)
    record === nothing && continue
    section = record[key]
    ambiguous_ids = sort!(unique(String(id) for id in get(section, id_key, Any[])))
    if get(section, "status", "") == "AMBIGUOUS" && length(ambiguous_ids) >= 2
      println(
        io, "\nSeveral possible ", label, " matrices remain (", length(ambiguous_ids), ").\n",
        "The complete candidate matrices and their conventions are recorded in the accompanying numerical data file.",
      )
    elseif include_matrix_contents && get(section, "representative_matrix", nothing) !== nothing
      matrix = section["representative_matrix"]
      println(
        io, "\n", label, " matrix at the largest size with an available matrix (",
        markdown_escape(physical_size_text(record)), "):",
      )
      rendered = inline_matrix(matrix, budget)
      if rendered === nothing
        println(io, "The matrix is too large to show here. The JSON file shows where it was saved.")
      else
        println(io, rendered)
      end
    end
  end
end

function rule_text(rule)
  outputs = String[]
  for output in rule["outputs"]
    object = markdown_escape(output["object"])
    multiplicity = Int(output["multiplicity"])
    push!(outputs, multiplicity == 1 ? object : "$(multiplicity)·$(object)")
  end
  result = isempty(outputs) ? "0" : join(outputs, " + ")
  return "$(markdown_escape(rule["left_object"])) × " *
    "$(markdown_escape(rule["right_object"])) = $(result)"
end

function fusion_display_data(modular)
  representatives = Dict{Tuple, Any}()
  ambiguities = Dict{String, Any}()
  for record in sorted_per_size(get(modular, "per_size", Any[]))
    fusion = get(record, "fusion", Dict{String, Any}())
    family = safe_string(get(record, "shape_family_id", nothing), "unspecified shape")
    class_ids = sort!(unique(String.(get(fusion, "isomorphism_classes", Any[]))))
    if get(fusion, "status", "") == "AMBIGUOUS" && length(class_ids) > 1
      ambiguities[family] = (record = record, count = length(class_ids))
    end
    for rule_set in get(fusion, "nonzero_rule_sets", Any[])
      class_id = rule_set["isomorphism_class"]
      get(fusion, "status", "") == "AMBIGUOUS" && length(class_ids) > 1 && class_id !== nothing && continue
      key = class_id === nothing ? (family, nothing, record["size_id"], rule_set["branch_id"]) :
        (family, String(class_id), nothing, nothing)
      representatives[key] = (record = record, rule_set = rule_set)
    end
  end
  ordered_representatives = sort!(collect(values(representatives)); by = item -> (
    safe_string(get(item.record, "shape_family_id", nothing), "unspecified shape"),
    item.rule_set["isomorphism_class"] === nothing,
    something(item.rule_set["isomorphism_class"], ""),
    physical_size_key(item.record), String(item.rule_set["branch_id"]),
  ))
  ordered_ambiguities = sort!(collect(values(ambiguities)); by = item ->
    safe_string(get(item.record, "shape_family_id", nothing), "unspecified shape"))
  return ordered_representatives, ordered_ambiguities
end

function fusion_rule_count(modular)
  representatives, _ = fusion_display_data(modular)
  return sum(length(item.rule_set["rules"]) for item in representatives; init = 0)
end

function render_fusion!(io, modular, rule_limit)
  representatives, ambiguities = fusion_display_data(modular)
  for item in ambiguities
    println(
      io, "\nMore than one possible set of fusion rules remains at ",
      markdown_escape(physical_size_text(item.record)), " (", item.count, ").",
    )
    println(io, "The JSON file lists the alternatives.")
  end
  isempty(representatives) && return
  for record in sorted_per_size(get(modular, "per_size", Any[]))
    count_unclassified = count(rule_set -> rule_set["isomorphism_class"] === nothing,
      get(record["fusion"], "nonzero_rule_sets", Any[]))
    count_unclassified == 0 && continue
    println(io, "\nAt ", markdown_escape(physical_size_text(record)), ", ", count_unclassified,
      " fusion table(s) passed the algebraic checks. Equivalence under relabeling has not been established; ",
      "every table is retained in the accompanying numerical data.")
  end

  remaining = max(0, rule_limit)
  displayed = 0
  labels_explained = false
  for item in representatives
    remaining == 0 && break
    rules = item.rule_set["rules"]
    shown = first(rules, min(length(rules), remaining))
    isempty(shown) && continue
    record = item.record
    println(
      io, item.rule_set["isomorphism_class"] === nothing ? "\nValidated fusion table at size (" :
        "\nFusion rules at the largest size with this validated rule set (",
      markdown_escape(physical_size_text(record)), "):",
    )
    if !labels_explained
      println(io, "The labels 0, 1, ... are the labels used by the calculation.")
      labels_explained = true
    end
    for rule in shown
      println(io, "- ", rule_text(rule))
    end
    displayed += length(shown)
    remaining -= length(shown)
  end
  displayed < fusion_rule_count(modular) && println(
    io, "\nAdditional valid fusion rules are listed in the JSON file.",
  )
end

distance_text(value) = value === nothing ? "—" : numeric_text(value)

function comparison_row_meaning(row)
  aggregate = get(row, "status", "UNRESOLVED")
  aggregate == "INCONSISTENT" && return "Results differ across sizes"
  any(get(row, key, "INSUFFICIENT_DATA") == "AMBIGUOUS" for key in (
    "s_status", "t_status", "fusion_class_status",
  )) && return "Several possibilities remain"
  get(row, "t_status", "INSUFFICIENT_DATA") == "UNRESOLVED" &&
    return "Could not match the state labels"
  get(row, "s_status", "INSUFFICIENT_DATA") == "UNRESOLVED" &&
    return "The S matrices could not be compared"
  s_compared = get(row, "s_status", "INSUFFICIENT_DATA") == "COMPARED"
  t_compared = get(row, "t_status", "INSUFFICIENT_DATA") == "COMPARED"
  s_compared && t_compared && return "S and T were compared with the largest size"
  s_compared && return "S was compared with the largest size"
  t_compared && return "T was compared with the largest size"
  get(row, "fusion_class_status", "INSUFFICIENT_DATA") == "UNRESOLVED" &&
    return "Fusion equivalence under relabeling could not be determined"
  get(row, "fusion_class_status", "INSUFFICIENT_DATA") == "STABLE" &&
    return "Fusion rules were consistent across sizes"
  aggregate in ("STABLE", "COMPARED") && return "Compared with the largest size"
  aggregate == "PARTIAL" && return "Only some cross-size comparisons were available"
  aggregate == "INSUFFICIENT_DATA" && return "Not enough data"
  aggregate == "UNRESOLVED" && return "Could not be determined"
  return status_to_text(aggregate; subject = :comparison)
end

function render_modular_dependence!(io, dependence, per_size, row_limit)
  size_keys = Dict(
    (
      safe_string(get(record, "shape_family_id", nothing), "unspecified shape"),
      safe_string(get(record, "size_id", nothing), "unknown size"),
    ) => (
      safe_float(get(record, "size_metric_value", nothing)),
      safe_int(get(record, "N_sites", nothing)),
      natural_text_key(get(record, "size_id", nothing)),
    ) for record in per_size
  )
  families = sort!(collect(get(dependence, "shape_families", Any[])); by = item ->
      safe_string(get(item, "shape_family_id", nothing), "unspecified shape"))
  total_rows = sum(length(get(family, "rows", Any[])) for family in families; init = 0)
  remaining = max(0, row_limit)
  displayed = 0
  for family in families
    remaining == 0 && break
    family_id = safe_string(get(family, "shape_family_id", nothing), "unspecified shape")
    reference_id = get(family, "reference_size_id", "")
    reference = findfirst(record -> get(record, "size_id", "") == reference_id, per_size)
    reference_text = reference === nothing ? "Geometry not recorded" : physical_size_text(per_size[reference])
    println(io, "\nLargest completed system used for comparison: ", markdown_escape(reference_text), ".")
    println(io, "A value of 0 means the two matrices agree after the allowed changes of state order and phase convention.\n")
    println(io, "| Size | Change in S from the largest size | Change in T from the largest size | Fusion rules across sizes | What this means |")
    println(io, "| --- | ---: | ---: | --- | --- |")
    rows = sort!(collect(get(family, "rows", Any[])); by = row -> begin
      size_id = safe_string(get(row, "size_id", nothing), "unknown size")
      get(size_keys, (family_id, size_id), (Inf, typemax(Int), natural_text_key(size_id)))
    end)
    for row in first(rows, min(length(rows), remaining))
      position = findfirst(record -> get(record, "size_id", "") == get(row, "size_id", ""), per_size)
      size_text = position === nothing ? "Geometry not recorded" : physical_size_text(per_size[position])
      println(
        io, "| ", markdown_escape(size_text), " | ",
        distance_text(get(row, "s_distance", nothing)), " | ",
        distance_text(get(row, "t_distance", nothing)), " | ",
        markdown_escape(status_to_text(get(row, "fusion_class_status", "UNRESOLVED");
          subject = :fusion_comparison)), " | ",
        markdown_escape(comparison_row_meaning(row)),
        " |",
      )
      remaining -= 1
      displayed += 1
    end
  end
  displayed < total_rows && println(
    io, "\n", total_rows - displayed,
    " additional size comparison rows are listed in the JSON file.",
  )
end

function modular_comparison_row_count(modular)
  legacy = sum(
    length(get(family, "rows", Any[]))
    for family in get(get(modular, "size_dependence", Dict{String, Any}()),
      "shape_families", Any[]);
    init = 0,
  )
  return legacy + sum(sum(length(get(family, "rows", Any[]))
    for family in get(branch["size_dependence"], "shape_families", Any[]); init = 0)
    for branch in get(modular, "candidate_size_dependence", Any[]); init = 0)
end

function render_modular!(
  io, modular, budget;
  include_matrix_contents = true,
  fusion_rule_limit = budget_value(budget, :maximum_inline_table_rows),
  comparison_row_limit = budget_value(budget, :maximum_inline_table_rows),
)
  records = sorted_per_size(get(modular, "per_size", Any[]))
  println(io, "Modular S and T describe exchanging the torus cycles and a Dehn twist within the ground space. " *
    "A fusion rule gives the possible charges and their multiplicities when two excitations combine.\n")
  if any(record -> haskey(record, "candidate_manifold_results"), records)
    println(io, "| Size | Candidate manifold | Modular S | Modular T | Fusion rules |")
    println(io, "| --- | --- | --- | --- | --- |")
    for record in records
      branches = record["candidate_manifold_results"]
      for branch in branches
        println(io, "| ", markdown_escape(physical_size_text(record)), " | q = ", branch["dimension"], " | ",
          section_status_text(branch["s"], "branch_ids", :s_matrix), " | ",
          section_status_text(branch["t"], "candidate_ids", :t_matrix), " | ",
          section_status_text(branch["fusion"], "isomorphism_classes", :fusion), " |")
      end
    end
    for record in records
      branches = record["candidate_manifold_results"]
      if record["reason_code"] == "SEARCH_WINDOW_TRUNCATED"
        println(io, "\nMore low-energy eigenstates are needed before larger candidate manifolds and their Modular follow-up can be assessed.")
      elseif record["reason_code"] == "LOW_ENERGY_EVIDENCE_UNRESOLVED"
        println(io, "\nMissing sector or excluded-state evidence prevents determining the eligible low-energy manifolds.")
      elseif record["reason_code"] == "NO_ELIGIBLE_CANDIDATE_MANIFOLD"
        println(io, "\nThis size has no eligible multi-state low-energy manifold, so a nontrivial Modular S matrix was not calculated.")
      end
      for branch in branches, key in ("s", "t", "fusion")
        section = branch[key]
        if section["evaluation_state"] == "FAILED"
          println(io, "\nThe calculation started but stopped before completion.")
        elseif key == "fusion" && section["evaluation_state"] == "COMPLETED" && section["result_state"] == "QUALITY_CHECK_FAILED"
          println(io, "\nFusion coefficients were calculated, but no candidate passed the fusion-algebra checks. " *
            "The integer and nonnegative fusion-coefficient checks remain unchanged.")
        elseif key == "t" && section["reason_code"] == "VALIDATED_MAPPING_CLASS_ACTION_UNAVAILABLE"
          println(io, "\nA microscopic Dehn-twist action was not available, so Modular T was not calculated.")
        elseif key == "s" && section["reason_code"] == "CUT_GEOMETRY_NOT_AVAILABLE"
          println(io, "\nThe required spatial cuts were unavailable, so two MES bases could not be compared.")
        end
      end
    end
    # Full source matrices remain in the numerical data. One unique accepted
    # result may be displayed only for the sole eligible follow-up manifold.
    inline_records = Any[]
    for record in records
      branches = record["candidate_manifold_results"]
      active = [branch for branch in branches if branch["follow_up_status"] == "ELIGIBLE"]
      length(active) == 1 || continue
      merged = merge(copy(record), Dict(key => only(active)[key] for key in ("s", "t", "fusion")))
      push!(inline_records, merged)
    end
    display = merge(copy(modular), Dict("per_size" => inline_records))
    render_matrix_representatives!(io, display, budget; include_matrix_contents)
    render_fusion!(io, display, fusion_rule_limit)
    println(io, "\nDifferent candidate dimensions are compared separately across compatible system sizes.")
    remaining = comparison_row_limit
    for branch in get(modular, "candidate_size_dependence", Any[])
      println(io, "\nSize dependence for q = ", branch["dimension"], ":")
      render_modular_dependence!(io, branch["size_dependence"], records, remaining)
      count = sum(length(get(family, "rows", Any[])) for family in
        get(branch["size_dependence"], "shape_families", Any[]); init = 0)
      remaining = max(0, remaining - count)
    end
    return
  end
  if isempty(records)
    println(io, "No Modular S or T matrix was available.")
    println(io, "The JSON file records why each result is missing.")
    return
  end
  if all(record -> all(key -> get(record[key], "status", "UNAVAILABLE") in (
      "INSUFFICIENT_DATA", "UNRESOLVED", "NOT_APPLICABLE", "UNAVAILABLE",
    ), ("s", "t")), records)
    println(io, "No Modular S or T matrix was available.")
    println(io, "The JSON file records why each result is missing.\n")
  end
  println(io, "The table shows which matrices could be obtained at each system size.\n")
  println(io, "| Size | Modular S | Modular T | Fusion rules |")
  println(io, "| --- | --- | --- | --- |")
  for record in records
    println(
      io, "| ", markdown_escape(physical_size_text(record)), " | ",
      markdown_escape(section_status_text(record["s"], "branch_ids", :s_matrix)), " | ",
      markdown_escape(section_status_text(record["t"], "candidate_ids", :t_matrix)), " | ",
      markdown_escape(section_status_text(record["fusion"], "isomorphism_classes", :fusion)), " |",
    )
  end
  compatibility = get(modular, "joint_st_compatibility", "UNRESOLVED")
  compatibility_text = compatibility in ("AVAILABLE", "PASS", "CONFIRMED") ?
    "S and T use the same confirmed state labels." : compatibility == "NOT_APPLICABLE" ?
    "A shared S/T labeling was not needed for this calculation." :
    "S and T could not be matched to the same state labels."
  println(io, "\n", compatibility_text)
  render_matrix_representatives!(
    io, modular, budget; include_matrix_contents = include_matrix_contents,
  )
  render_fusion!(io, modular, fusion_rule_limit)
  render_modular_dependence!(
    io, modular["size_dependence"], records, comparison_row_limit,
  )
end

const GENERIC_LIMITATION_TEXT = "More technical details are available in the JSON file."
const PLAIN_LIMITATION_MESSAGES = Dict{String, String}(
  "ground-space-series-v1 is unavailable" =>
    "No ground-state results were available.",
  "modular-data-series-v1 is unavailable" =>
    "A cross-size Modular comparison was not available.",
  "size metric identity is unavailable" =>
    "The physical size measure was not available, so changes with size could not be compared.",
  "validated width_to_gap_ratio finite-size analysis is unavailable" =>
    "A validated splitting-to-gap trend was not available.",
  "cross-size dependence requires compatible system sizes" =>
    "Compatible system sizes were not available, so changes with size could not be compared.",
  "joint_st_compatibility = unresolved" =>
    "S and T could not be matched to the same state labels.",
  "multiple surviving s branches are retained without selection" =>
    "Several possible S matrices remain, so no single matrix was chosen.",
  "multiple surviving t candidates are retained without selection" =>
    "Several possible T matrices remain, so no single matrix was chosen.",
  "a cross-size t comparison lacks a common canonical anyon labeling" =>
    "The state labels could not be matched across sizes, so the T matrices were not compared.",
  "cross-size comparison requires at least two sizes in one shape family" =>
    "At least two systems with the same shape are needed to compare changes with size.",
  "leave-one-out status unstable" =>
    "The result changed when one size was omitted.",
)
const FIXED_METHOD_NOTES = Set{String}([
  "shape families are compared separately",
  "t comparison never uses independent row or column phases",
  "matrix entries are not extrapolated to the thermodynamic limit",
  "fusion rules are compared only by canonical ring isomorphism class",
])

function plain_limitation(value)
  original = strip(join(split(replace(String(value), '\r' => ' ', '\n' => ' ', '\t' => ' ')), " "))
  isempty(original) && return ""
  key = lowercase(original)
  key in FIXED_METHOD_NOTES && return ""
  return get(PLAIN_LIMITATION_MESSAGES, key, GENERIC_LIMITATION_TEXT)
end

function collect_limitations(summary, data)
  values = String.(get(summary, "limitations", Any[]))
  append!(values, String.(get(data["ground_state_degeneracy"]["size_dependence"], "limitations", Any[])))
  append!(values, String.(get(data["modular_data"]["size_dependence"], "limitations", Any[])))
  filtered = String[]
  for value in values
    rendered = plain_limitation(value)
    isempty(rendered) || push!(filtered, rendered)
  end
  sort!(unique!(filtered))
  if length(filtered) > MAXIMUM_LIMITATIONS
    filtered = vcat(
      first(filtered, MAXIMUM_LIMITATIONS - 1),
      ["Additional limitations are recorded in the concise JSON."],
    )
  end
  return filtered
end

function summary_markdown(
  summary, data, budget, limitations;
  include_matrix_contents = true,
  fusion_rule_limit = budget_value(budget, :maximum_inline_table_rows),
  comparison_row_limit = budget_value(budget, :maximum_inline_table_rows),
)
  io = IOBuffer()
  data = display_data(data)
  println(io, "# Numerical Results Summary\n")
  render_metadata!(io, data)
  if !any(record -> haskey(record, "method"), data["ground_state_degeneracy"]["per_size"])
    println(io, "Numerical method: ", numerical_method_text(summary), ".")
  end
  println(io, "\n## 1. Ground-state degeneracy\n")
  render_ground!(io, data["ground_state_degeneracy"])
  println(io, "\n## 2. Modular S and T matrices\n")
  render_modular!(
    io, data["modular_data"], budget;
    include_matrix_contents = include_matrix_contents,
    fusion_rule_limit = fusion_rule_limit,
    comparison_row_limit = comparison_row_limit,
  )
  println(io, "\n## Limitations")
  if isempty(limitations)
    println(io, "\n- None recorded.")
  else
    for limitation in limitations
      println(io, "\n- ", limitation_markdown(limitation))
    end
  end
  return String(take!(io))
end

function reduction_limits(maximum)
  maximum <= 0 && return [0]
  limits = Int[maximum]
  current = maximum
  while current > 1
    current = max(1, current ÷ 2)
    push!(limits, current)
  end
  push!(limits, 0)
  return unique(limits)
end

function render_numerical_summary(
  summary;
  budget = DEFAULT_NUMERICAL_SUMMARY_BUDGET,
  language = "en",
)
  language == "en" || error("Numerical summary renderer supports language=en only.")
  validate_summary_budget(budget)
  String(summary["artifact_type"]) == "numerical-validation-summary-v1" ||
    error("Numerical summary renderer requires numerical-validation-summary-v1.")
  String(summary["status"]) == "COMPLETED" || error("Source summary must be completed.")
  data = artifact_data(summary)
  Bool(data["source_selection_policy"]["benchmark_oracle_used"]) &&
    error("A numerical summary cannot use a benchmark oracle.")
  limitations = collect_limitations(summary, data)
  maximum_bytes = min(
    budget_value(budget, :maximum_markdown_bytes), MAXIMUM_SUMMARY_MARKDOWN_BYTES,
  )
  modular = data["modular_data"]
  row_budget = budget_value(budget, :maximum_inline_table_rows)
  fusion_limit = min(row_budget, fusion_rule_count(modular))
  comparison_limit = min(row_budget, modular_comparison_row_count(modular))
  markdown = summary_markdown(
    summary, data, budget, limitations;
    fusion_rule_limit = fusion_limit,
    comparison_row_limit = comparison_limit,
  )
  if ncodeunits(markdown) > maximum_bytes
    markdown = summary_markdown(
      summary, data, budget, limitations;
      include_matrix_contents = false,
      fusion_rule_limit = fusion_limit,
      comparison_row_limit = comparison_limit,
    )
  end
  if ncodeunits(markdown) > maximum_bytes
    for reduced_fusion_limit in Iterators.drop(reduction_limits(fusion_limit), 1)
      markdown = summary_markdown(
        summary, data, budget, limitations;
        include_matrix_contents = false,
        fusion_rule_limit = reduced_fusion_limit,
        comparison_row_limit = comparison_limit,
      )
      ncodeunits(markdown) <= maximum_bytes && break
    end
  end
  if ncodeunits(markdown) > maximum_bytes
    for reduced_comparison_limit in Iterators.drop(reduction_limits(comparison_limit), 1)
      markdown = summary_markdown(
        summary, data, budget, limitations;
        include_matrix_contents = false,
        fusion_rule_limit = 0,
        comparison_row_limit = reduced_comparison_limit,
      )
      ncodeunits(markdown) <= maximum_bytes && break
    end
  end
  ncodeunits(markdown) <= maximum_bytes || error(
    "The configured Markdown budget is too small to show the required per-size " *
    "ground-state and S/T results.",
  )
  lint = string_dict(objective_language_lint(markdown))
  lint["checked_sections"] = [
    "metadata", "ground_state_degeneracy", "modular_data", "limitations",
  ]
  Bool(lint["passed"]) || error("Objective-language lint rejected numerical summary Markdown.")
  return (
    markdown = markdown,
    externalized_payloads = Any[],
    objective_language_lint = lint,
    markdown_bytes = ncodeunits(markdown),
    rendering_budget = summary_rendering_budget_record(budget),
  )
end

function numerical_summary_rendering_receipt_data(
  rendered;
  source_summary_artifact_id,
  source_summary_path,
  source_summary_sha256,
  output_markdown_path,
  language = "en",
)
  String(language) == "en" || error(
    "Numerical summary rendering receipts currently support only language=en.",
  )
  occursin(r"^[a-z0-9][a-z0-9._-]*$", String(source_summary_artifact_id)) || error(
    "Rendering receipt source-summary artifact ID is invalid.",
  )
  occursin(RUN_PAYLOAD_PATTERN, String(source_summary_path)) || error(
    "Rendering receipt source-summary path is invalid.",
  )
  occursin(RUN_PAYLOAD_PATTERN, String(output_markdown_path)) || error(
    "Rendering receipt Markdown path is invalid.",
  )
  occursin(r"^[0-9a-f]{64}$", String(source_summary_sha256)) || error(
    "Rendering receipt source-summary SHA-256 is invalid.",
  )
  return Dict{String, Any}(
    "source_summary_artifact_id" => String(source_summary_artifact_id),
    "source_summary_path" => String(source_summary_path),
    "source_summary_sha256" => String(source_summary_sha256),
    "renderer_id" => RENDERER_ID,
    "renderer_version" => RENDERER_VERSION,
    "renderer_source_sha256" => numerical_summary_renderer_source_sha256(),
    "template_version" => TEMPLATE_VERSION,
    "template_source_sha256" => numerical_summary_template_sha256(),
    "output_markdown_path" => String(output_markdown_path),
    "output_markdown_sha256" => bytes2hex(sha256(codeunits(rendered.markdown))),
    "output_markdown_bytes" => ncodeunits(rendered.markdown),
    "rendering_budget" => rendered.rendering_budget,
    "deterministic_ordering" => Dict{String, Any}(
      "per_size_sort_keys" => [
        "shape_family_id", "size_metric_value", "N_sites", "size_id",
      ],
      "branch_sort_keys" => ["branch_pair_id", "candidate_id", "branch_id"],
      "payload_sort_keys" => ["role", "path"],
      "newline" => "LF",
      "stable_serialization" => true,
      "passed" => true,
    ),
    "externalized_payloads" => rendered.externalized_payloads,
    "language" => String(language),
    "objective_language_lint" => rendered.objective_language_lint,
  )
end

function numerical_summary_rendering_receipt_envelope(
  data,
  source_summary;
  metadata = Dict{String, Any}(),
)
  source_id = String(data["source_summary_artifact_id"])
  source_id == String(source_summary["artifact_id"]) || error(
    "Rendering receipt source ID differs from the source summary.",
  )
  payloads = Any[Dict{String, Any}(
    "role" => "rendered_markdown",
    "path" => String(data["output_markdown_path"]),
    "media_type" => "text/plain",
    "sha256" => String(data["output_markdown_sha256"]),
  )]
  append!(payloads, Any[Dict{String, Any}(
    "role" => String(payload["role"]),
    "path" => String(payload["path"]),
    "media_type" => String(payload["media_type"]),
    "sha256" => String(payload["sha256"]),
  ) for payload in data["externalized_payloads"]])
  roles = String[String(payload["role"]) for payload in payloads]
  length(roles) == length(unique(roles)) || error(
    "Rendering receipt payload roles must be unique.",
  )
  implementation = get(metadata, "implementation", Dict{String, Any}(
    "implementation_id" => "numerical_validation_summary_renderer_core",
    "version" => RENDERER_VERSION,
    "source_sha256" => numerical_summary_renderer_source_sha256(),
    "registry_status" => "run_local",
  ))
  producer = get(metadata, "producer", Dict{String, Any}(
    "kind" => "workflow",
    "component_id" => RENDERER_ID,
    "component_version" => RENDERER_VERSION,
  ))
  environment = get(metadata, "environment", source_summary["environment"])
  artifact_id = String(get(metadata, "artifact_id", "$(source_id).rendering"))
  occursin(r"^[a-z0-9][a-z0-9._-]*$", artifact_id) || error(
    "Rendering receipt artifact ID is invalid.",
  )
  run_id = String(get(metadata, "run_id", source_summary["run_id"]))
  run_id == String(source_summary["run_id"]) || error(
    "Rendering receipt run ID must equal the source summary run ID.",
  )
  method = String(get(metadata, "method", source_summary["method"]))
  method in ("common", "ed", "dmrg") || error(
    "Rendering receipt method must be common, ed, or dmrg.",
  )
  numerical_controls = Any[get(metadata, "numerical_controls", Any[])...]
  for control in numerical_controls
    control isa AbstractDict || error("Rendering receipt numerical controls must be objects.")
    all(key -> haskey(control, key), ("name", "semantic_role", "value")) || error(
      "Rendering receipt numerical control lacks required fields.",
    )
    String(control["semantic_role"]) in (
      "physical_scope", "lossless_transform", "search_control", "operational_stop",
    ) || error("Rendering receipt numerical control has an invalid semantic role.")
  end
  names = String[String(control["name"]) for control in numerical_controls]
  length(names) == length(unique(names)) || error(
    "Rendering receipt numerical-control names must be unique.",
  )
  limitations = sort!(unique(String.(get(metadata, "limitations", Any[]))))
  any(isempty, limitations) && error(
    "Rendering receipt limitations must be nonempty strings.",
  )
  return Dict{String, Any}(
    "schema_version" => "numerical-summary-rendering-receipt-v1",
    "artifact_type" => "numerical-summary-rendering-receipt-v1",
    "artifact_id" => artifact_id,
    "run_id" => run_id,
    "producer" => string_dict(producer),
    "method" => method,
    "implementation" => string_dict(implementation),
    "environment" => string_dict(environment),
    "model_snapshot_sha256" => String(source_summary["model_snapshot_sha256"]),
    "parent_artifacts" => [Dict{String, Any}(
      "artifact_type" => "numerical-validation-summary-v1",
      "artifact_id" => source_id,
      "path" => String(data["source_summary_path"]),
      "sha256" => String(data["source_summary_sha256"]),
    )],
    "numerical_controls" => numerical_controls,
    "status" => "COMPLETED",
    "limitations" => limitations,
    "payloads" => payloads,
    "data" => data,
  )
end

end
