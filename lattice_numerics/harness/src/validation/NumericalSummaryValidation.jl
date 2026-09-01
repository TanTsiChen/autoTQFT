module NumericalSummaryValidation

using SHA
import JSON3
using ..NumericalSummary: assemble_numerical_validation_summary
using ..SourceResolver

export validate_numerical_summary_closure

const RATIO_RTOL = 1.0e-12
const RATIO_ATOL = 1.0e-14
const SOURCE_KEYS = ("artifact_type", "artifact_id", "path", "sha256")

function require_fields(value, fields, label)
  value isa AbstractDict || error("$(label) must be an object.")
  for field in fields
    haskey(value, field) || error("$(label) lacks $(field).")
  end
  return value
end

function semantic_equal(left, right)
  if left === nothing || right === nothing
    return left === right
  end
  if left isa Bool || right isa Bool
    return left isa Bool && right isa Bool && left == right
  elseif left isa Real || right isa Real
    left isa Real && right isa Real || return false
    isfinite(left) && isfinite(right) || return false
    return left == right
  elseif left isa AbstractDict || right isa AbstractDict
    left isa AbstractDict && right isa AbstractDict || return false
    left_keys = Set(String(key) for key in keys(left))
    right_keys = Set(String(key) for key in keys(right))
    left_keys == right_keys || return false
    return all(semantic_equal(left[key], right[key]) for key in left_keys)
  elseif left isa AbstractVector || right isa AbstractVector || left isa Tuple || right isa Tuple
    (left isa AbstractVector || left isa Tuple) &&
      (right isa AbstractVector || right isa Tuple) || return false
    length(left) == length(right) || return false
    return all(semantic_equal(left[index], right[index]) for index in eachindex(left))
  end
  return left == right
end

function require_equal(actual, expected, label)
  semantic_equal(actual, expected) || error("$(label) differs from its selected source value.")
  return actual
end

function finite_real(value, label)
  value isa Real && !(value isa Bool) || error("$(label) must be a real number.")
  isfinite(value) || error("$(label) must be finite.")
  return value
end

function file_sha256(path)
  return open(path, "r") do io
    bytes2hex(sha256(io))
  end
end

function contained_repository_file(repository_root, relative_path, label)
  text = String(relative_path)
  startswith(text, "lattice_numerics/") ||
    error("$(label) path is not repository-relative under lattice_numerics.")
  occursin('\\', text) && error("$(label) path must use POSIX separators.")
  any(part -> part in ("", ".", ".."), split(text, '/')) &&
    error("$(label) path contains a forbidden segment.")
  candidate = joinpath(repository_root, split(text, '/')...)
  isfile(candidate) || error("$(label) does not exist: $(text)")
  root_real = realpath(repository_root)
  candidate_real = realpath(candidate)
  relative_real = relpath(candidate_real, root_real)
  (relative_real == ".." || startswith(relative_real, "../")) &&
    error("$(label) resolves outside the repository.")
  return candidate_real
end

function forbidden_source(reference, document = nothing)
  artifact_type = lowercase(String(get(reference, "artifact_type", "")))
  path = lowercase(String(get(reference, "path", "")))
  occursin("benchmark", artifact_type) && return true
  occursin("candidate", artifact_type) && occursin("topology", artifact_type) && return true
  any(fragment -> occursin(fragment, path), (
    "/benchmarks/", "/oracles/", "candidate_topology", "candidate-topology",
  )) && return true
  document isa AbstractDict || return false
  for key in (
    "candidate_topology_opened", "candidate_topology_access",
    "candidate_topology_loaded", "benchmark_oracle_opened",
  )
    get(document, key, false) === true && return true
    data = get(document, "data", Dict{String, Any}())
    data isa AbstractDict && get(data, key, false) === true && return true
  end
  for parent in get(document, "parent_artifacts", Any[])
    parent isa AbstractDict && forbidden_source(parent) && return true
  end
  return false
end

function source_tuple(value)
  require_fields(value, SOURCE_KEYS, "Source reference")
  digest = String(value["sha256"])
  occursin(r"^[0-9a-f]{64}$", digest) || error("Source reference has an invalid SHA-256.")
  return (
    String(value["artifact_type"]), String(value["artifact_id"]),
    String(value["path"]), digest,
  )
end

function locator_tuple(value)
  haskey(value, "source_locator") || error("Source reference lacks source_locator.")
  locator = String(value["source_locator"])
  startswith(locator, '/') || error("source_locator must be an absolute JSON pointer.")
  return (source_tuple(value)..., locator)
end

function collect_source_references!(result, value)
  if value isa AbstractDict
    haskey(value, "source_locator") && push!(result, value)
    for child in values(value)
      collect_source_references!(result, child)
    end
  elseif value isa AbstractVector || value isa Tuple
    for child in value
      collect_source_references!(result, child)
    end
  end
  return result
end

function load_source_document!(documents, repository_root, source, snapshot)
  key = source_tuple(source)
  haskey(documents, key) && return documents[key]
  forbidden_source(source) &&
    error("Numerical summaries cannot bind benchmark or candidate-topology sources.")
  path = contained_repository_file(repository_root, source["path"], "Numerical-summary source")
  file_sha256(path) == String(source["sha256"]) ||
    error("Numerical-summary source SHA-256 differs from its declaration.")
  document = JSON3.read(read(path, String), Dict{String, Any})
  require_fields(
    document,
    ["artifact_type", "artifact_id", "model_snapshot_sha256", "data"],
    "Numerical-summary source document",
  )
  String(document["artifact_type"]) == String(source["artifact_type"]) ||
    error("Numerical-summary source document has the wrong artifact type.")
  String(document["artifact_id"]) == String(source["artifact_id"]) ||
    error("Numerical-summary source document has the wrong artifact ID.")
  String(document["model_snapshot_sha256"]) == String(snapshot) ||
    error("Numerical-summary source has a different model snapshot SHA-256.")
  forbidden_source(source, document) &&
    error("Numerical summaries cannot bind benchmark or candidate-topology source chains.")
  documents[key] = document
  return document
end

function build_resolution_context(summary, repository_root)
  isdir(repository_root) || error("repository_root must name an existing directory.")
  snapshot = String(summary["model_snapshot_sha256"])
  occursin(r"^[0-9a-f]{64}$", snapshot) ||
    error("Numerical summary has an invalid model snapshot SHA-256.")
  parents = get(summary, "parent_artifacts", Any[])
  parents isa AbstractVector || error("Numerical-summary parent_artifacts must be an array.")
  parent_tuples = Tuple{String, String, String, String}[source_tuple(parent) for parent in parents]
  length(parent_tuples) == length(unique(parent_tuples)) ||
    error("Numerical summary repeats a direct parent reference.")
  parent_ids = String[String(parent["artifact_id"]) for parent in parents]
  length(parent_ids) == length(unique(parent_ids)) ||
    error("Numerical summary repeats a direct parent artifact ID.")
  for parent in parents
    forbidden_source(parent) &&
      error("Numerical summaries cannot bind benchmark or candidate-topology parents.")
  end

  references = collect_source_references!(Any[], summary)
  resolved = Dict{Tuple{String, String, String, String, String}, Any}()
  documents = Dict{Tuple{String, String, String, String}, Any}()
  matched_parents = Set{Tuple{String, String, String, String}}()
  for source in references
    parent_key = source_tuple(source)
    matches = count(==(parent_key), parent_tuples)
    matches == 1 || error(
      "Each source_locator must match exactly one direct parent by type, ID, path, and hash.",
    )
    push!(matched_parents, parent_key)
    document = load_source_document!(documents, repository_root, source, snapshot)
    key = locator_tuple(source)
    value = SourceResolver.resolve_pointer(document, source["source_locator"])
    if haskey(resolved, key)
      semantic_equal(resolved[key], value) || error("Repeated source locator resolves inconsistently.")
    else
      resolved[key] = value
    end
  end
  matched_parents == Set(parent_tuples) ||
    error("Every direct numerical-summary parent must be selected by a source_locator.")
  return (
    resolved = resolved,
    documents = documents,
    parent_tuples = parent_tuples,
  )
end

source_value(context, source) = context.resolved[locator_tuple(source)]
source_document(context, source) = context.documents[source_tuple(source)]

function sources_with_suffix(sources, suffix)
  return [source for source in sources if endswith(String(source["source_locator"]), String(suffix))]
end

function only_source_with_suffix(sources, suffix, label)
  matches = sources_with_suffix(sources, suffix)
  length(matches) == 1 || error("$(label) must select exactly one $(suffix) source.")
  return only(matches)
end

function validate_sourced_scalar(record, suffix, label, context)
  require_fields(record, ["value", "status", "sources"], label)
  source = only_source_with_suffix(record["sources"], suffix, label)
  require_equal(record["value"], source_value(context, source), label)
  return source_value(context, source)
end

function validate_ground_record(record, context)
  size_id = String(record["size_id"])
  geometry_sources = [
    source for source in record["source_artifacts"]
    if occursin(r"/data/size_points/[0-9]+$", String(source["source_locator"]))
  ]
  length(geometry_sources) == 1 ||
    error("Ground record $(size_id) must bind exactly one geometry record.")
  geometry = source_value(context, only(geometry_sources))
  require_fields(
    geometry,
    ["size_id", "L1", "L2", "N_sites", "size_metric_value", "shape_family_id"],
    "Ground geometry source",
  )
  for field in ("size_id", "L1", "L2", "N_sites", "size_metric_value", "shape_family_id")
    require_equal(record[field], geometry[field], "Ground $(size_id) $(field)")
  end

  q_value = validate_sourced_scalar(
    record["degeneracy"], "/candidate_dimension", "Ground degeneracy", context,
  )
  q_value isa Integer || error("Ground degeneracy must be an integer.")
  q = Int(q_value)
  q >= 1 || error("Ground degeneracy must be positive.")
  splitting = finite_real(validate_sourced_scalar(
    record["splitting"], "/multiplet_width", "Ground splitting", context,
  ), "Ground splitting")
  gap = finite_real(validate_sourced_scalar(
    record["gap"], "/edge_excitation_gap", "Ground gap", context,
  ), "Ground gap")

  ratio = record["splitting_to_gap_ratio"]
  ratio_source = only_source_with_suffix(
    ratio["sources"], "/width_to_gap_ratio", "Ground splitting-to-gap ratio",
  )
  source_ratio = source_value(context, ratio_source)
  upper = record["splitting_to_gap_ratio_upper"]
  upper_source = only_source_with_suffix(
    upper["sources"], "/width_to_gap_ratio_upper", "Ground conservative ratio bound",
  )
  source_upper = source_value(context, upper_source)
  splitting_upper_source = only_source_with_suffix(
    upper["sources"], "/multiplet_width_upper", "Ground conservative ratio bound",
  )
  gap_lower_source = only_source_with_suffix(
    upper["sources"], "/edge_excitation_gap_lower", "Ground conservative ratio bound",
  )
  splitting_upper = finite_real(
    source_value(context, splitting_upper_source), "Ground splitting upper bound",
  )
  gap_lower = finite_real(source_value(context, gap_lower_source), "Ground gap lower bound")

  String(record["ratio_status"]) == String(ratio["status"]) ||
    error("Ground ratio_status differs from its sourced ratio status.")
  if q == 1
    ratio["value"] === nothing && upper["value"] === nothing ||
      error("q=1 requires null ratio values.")
    if source_ratio !== nothing
      source_ratio_value = finite_real(source_ratio, "q=1 source splitting-to-gap ratio")
      gap > 0 || error("A finite q=1 source ratio requires a positive gap.")
      isapprox(source_ratio_value, splitting / gap; rtol = RATIO_RTOL, atol = RATIO_ATOL) ||
        error("q=1 source splitting-to-gap ratio fails independent replay.")
    end
    if source_upper !== nothing
      source_upper_value = finite_real(source_upper, "q=1 source conservative ratio bound")
      gap_lower > 0 || error("A finite q=1 source ratio bound requires a positive lower gap.")
      isapprox(
        source_upper_value, splitting_upper / gap_lower;
        rtol = RATIO_RTOL, atol = RATIO_ATOL,
      ) || error("q=1 source conservative ratio bound fails independent replay.")
    end
    String(ratio["status"]) == "NOT_APPLICABLE" &&
      String(upper["status"]) == "NOT_APPLICABLE" ||
      error("q=1 ratios must be NOT_APPLICABLE.")
  else
    if ratio["value"] !== nothing
      ratio_value = finite_real(ratio["value"], "Ground splitting-to-gap ratio")
      require_equal(ratio_value, source_ratio, "Ground splitting-to-gap ratio")
      gap > 0 || error("A reported splitting-to-gap ratio requires a positive gap.")
      isapprox(ratio_value, splitting / gap; rtol = RATIO_RTOL, atol = RATIO_ATOL) ||
        error("Ground splitting-to-gap ratio fails independent replay.")
    else
      String(ratio["status"]) == "REPORTED" &&
        error("A reported splitting-to-gap ratio cannot be null.")
    end
    if upper["value"] !== nothing
      upper_value = finite_real(upper["value"], "Ground conservative ratio bound")
      require_equal(upper_value, source_upper, "Ground conservative ratio bound")
      gap_lower > 0 || error("A reported conservative ratio bound requires a positive lower gap.")
      isapprox(upper_value, splitting_upper / gap_lower; rtol = RATIO_RTOL, atol = RATIO_ATOL) ||
        error("Ground conservative ratio bound fails independent replay.")
    else
      String(upper["status"]) == "REPORTED" &&
        error("A reported conservative ratio bound cannot be null.")
    end
  end
  return size_id
end

function validate_ground_projection(ground, context)
  records = get(ground, "per_size", Any[])
  by_size = Dict{String, Any}()
  for record in records
    size_id = validate_ground_record(record, context)
    haskey(by_size, size_id) && error("Numerical summary repeats ground size $(size_id).")
    by_size[size_id] = record
  end
  dependence = ground["size_dependence"]
  sources = get(dependence, "sources", Any[])
  ground_roots = [
    source for source in sources
    if String(source["artifact_type"]) == "ground-space-series-v1" &&
      String(source["source_locator"]) == "/data"
  ]
  if !isempty(records)
    length(ground_roots) == 1 || error("Ground projection must bind one ground-series data root.")
    source_data = source_value(context, only(ground_roots))
    for field in ("dimension_consistency", "outcome", "evidence_grade")
      require_equal(dependence[field], source_data[field], "Ground size dependence $(field)")
    end
  end

  size_metric = get(dependence, "size_metric", nothing)
  metric_sources = sources_with_suffix(sources, "/size_metric")
  if size_metric === nothing
    isempty(metric_sources) || error("A null size metric cannot bind a size-metric value.")
  else
    length(metric_sources) == 1 || error("Ground size metric must bind exactly one source.")
    require_equal(size_metric, source_value(context, only(metric_sources)), "Ground size metric")
  end
  modeling_sources = sources_with_suffix(sources, "/shape_family_modeling")
  if !isempty(modeling_sources)
    length(modeling_sources) == 1 || error("Ground shape-family modeling repeats its source.")
    require_equal(
      dependence["shape_family_handling"], source_value(context, only(modeling_sources)),
      "Ground shape-family handling",
    )
  end

  degeneracy_sequence = get(dependence, "degeneracy_sequence", Any[])
  ratio_sequence = get(dependence, "ratio_sequence", Any[])
  length(degeneracy_sequence) == length(records) ||
    error("Ground degeneracy sequence does not cover every per-size record.")
  length(ratio_sequence) == length(records) ||
    error("Ground ratio sequence does not cover every per-size record.")
  for item in degeneracy_sequence
    size_id = String(item["size_id"])
    haskey(by_size, size_id) || error("Ground degeneracy sequence names an unknown size.")
    record = by_size[size_id]
    for field in ("shape_family_id", "size_metric_value")
      require_equal(item[field], record[field], "Ground degeneracy sequence $(field)")
    end
    require_equal(item["degeneracy"], record["degeneracy"], "Ground degeneracy sequence value")
  end
  for item in ratio_sequence
    size_id = String(item["size_id"])
    haskey(by_size, size_id) || error("Ground ratio sequence names an unknown size.")
    record = by_size[size_id]
    for field in ("shape_family_id", "size_metric_value")
      require_equal(item[field], record[field], "Ground ratio sequence $(field)")
    end
    require_equal(item["ratio"], record["splitting_to_gap_ratio"], "Ground ratio sequence value")
    require_equal(
      item["conservative_upper_bound"], record["splitting_to_gap_ratio_upper"],
      "Ground ratio sequence upper bound",
    )
  end

  trend = dependence["ratio_trend"]
  trend_sources = get(trend, "sources", Any[])
  if !isempty(trend_sources)
    length(trend_sources) == 1 || error("Ground ratio trend must bind exactly one source quantity.")
    quantity = source_value(context, only(trend_sources))
    require_equal(trend["status"], quantity["extrapolation_status"], "Ground ratio-trend status")
    for field in (
      "selected_fit", "thermodynamic_estimate", "confidence_interval", "model_spread",
      "bootstrap_or_resampling", "leave_one_out",
    )
      require_equal(get(trend, field, nothing), get(quantity, field, nothing), "Ground ratio trend $(field)")
    end
    require_equal(
      sort!(unique(String.(get(trend, "limitations", Any[])))),
      sort!(unique(String.(get(quantity, "limitations", Any[])))),
      "Ground ratio-trend limitations",
    )
  end
  return true
end

function validate_s_branch(branch, context; diagnostic = false)
  matrix_source = branch["source"]
  require_equal(branch["matrix"], source_value(context, matrix_source), "Modular S matrix")
  document = source_document(context, matrix_source)
  source_version = String(branch["source_version"])
  String(document["artifact_type"]) == source_version ||
    error("Modular S source_version differs from its source artifact type.")
  data = document["data"]
  if source_version == "modular-s-v2"
    require_equal(
      branch["branch_pair_id"], data["branch_pair"]["branch_pair_id"],
      "Modular S branch-pair ID",
    )
    require_equal(
      branch["quality_evaluation"], source_value(context, branch["quality_source"]),
      "Modular S quality evaluation",
    )
    diagnostic || require_equal(branch["quality_status"], data["quality_status"], "Modular S quality status")
  elseif source_version == "modular-s-v1"
    require_equal(branch["branch_pair_id"], document["artifact_id"], "Legacy Modular S branch ID")
    quality_status = source_value(context, branch["quality_source"])
    require_equal(branch["quality_evaluation"]["status"], quality_status, "Legacy Modular S quality status")
    require_equal(
      branch["quality_evaluation"]["gauge_record"],
      source_value(context, branch["alignment_receipt"]),
      "Legacy Modular S gauge record",
    )
  else
    error("Unsupported Modular S summary source version $(source_version).")
  end
  return true
end

function validate_t_candidate(candidate, context)
  source = candidate["source"]
  selected = source_value(context, source)
  for field in ("candidate_id", "matrix", "vacuum_label_status")
    require_equal(candidate[field], selected[field], "Modular T candidate $(field)")
  end
  phase_source = candidate["common_phase_source"]
  source_tuple(source) == source_tuple(phase_source) ||
    error("Modular T candidate and common phase must bind the same parent artifact.")
  require_equal(
    candidate["common_phase_status"], source_value(context, phase_source),
    "Modular T common-phase status",
  )
  return true
end

function validate_fusion_branch(branch, context)
  selected = source_value(context, branch["source"])
  direct_fields = (
    "branch_id", "vacuum_index", "identity_object", "rounded_fusion_table",
    "conjugation_map", "fusion_ring_isomorphism_class", "finite_size_quality_grade",
  )
  for field in direct_fields
    require_equal(branch[field], selected[field], "Fusion branch $(field)")
  end
  require_equal(branch["matrix_role"], selected["evaluated_matrix_role"], "Fusion matrix role")
  validation_fields = (
    "denominator_minimum", "denominator_safety_threshold", "nearest_integer_error",
    "imaginary_residual", "negative_leakage", "associativity_status",
    "commutativity_status", "conjugation_consistency_status",
  )
  for field in validation_fields
    require_equal(
      branch["validation_metrics"][field], selected[field], "Fusion validation $(field)",
    )
  end
  return true
end

function validate_modular_projection(modular, context)
  for record in get(modular, "per_size", Any[])
    route = get(record, "route", nothing)
    if route isa AbstractDict && get(route, "source", nothing) !== nothing
      require_equal(route["value"], source_value(context, route["source"]), "Modular route")
    end
    s = record["s"]
    for branch in get(s, "branches", Any[])
      validate_s_branch(branch, context)
    end
    for branch in get(s, "diagnostic_only_branches", Any[])
      validate_s_branch(branch, context; diagnostic = true)
    end
    for candidate in get(record["t"], "candidates", Any[])
      validate_t_candidate(candidate, context)
    end
    fusion = record["fusion"]
    for branch in get(fusion, "branches", Any[])
      validate_fusion_branch(branch, context)
    end
    for branch in get(fusion, "diagnostic_only_branches", Any[])
      validate_fusion_branch(branch, context)
    end
  end

  dependence = modular["size_dependence"]
  series_source = get(dependence, "source", nothing)
  if series_source !== nothing
    series = source_value(context, series_source)
    for field in (
      "outcome", "size_metric", "shape_family_handling", "s_comparisons",
      "t_comparisons", "t_unresolved_pairs", "t_tie_tolerance",
      "fusion_comparisons",
    )
      require_equal(dependence[field], series[field], "Modular series $(field)")
    end
    require_equal(
      sort!(unique(String.(get(dependence, "limitations", Any[])))),
      sort!(unique(String.(get(series, "limitations", Any[])))),
      "Modular series limitations",
    )
    outcome = String(series["outcome"])
    expected_status = outcome == "STABLE" ? "AVAILABLE" :
      outcome == "AMBIGUOUS" ? "AMBIGUOUS" :
      outcome == "INSUFFICIENT_DATA" ? "INSUFFICIENT_DATA" : "UNRESOLVED"
    String(dependence["status"]) == expected_status ||
      error("Modular-series summary status does not match its source outcome.")
  end
  return true
end

function binding_for_parent(context, parent)
  key = source_tuple(parent)
  haskey(context.documents, key) ||
    error("Numerical-summary direct parent was not loaded through a source locator.")
  return Dict{String, Any}(
    "artifact" => context.documents[key],
    "path" => String(parent["path"]),
    "sha256" => String(parent["sha256"]),
  )
end

function modular_record_for_parent(summary_data, parent)
  key = source_tuple(parent)
  matches = Any[]
  for record in summary_data["modular_data"]["per_size"]
    references = collect_source_references!(Any[], record)
    any(source -> source_tuple(source) == key, references) && push!(matches, record)
  end
  length(matches) == 1 || error(
    "Each Modular direct parent must be associated with exactly one summary size record.",
  )
  return only(matches)
end

function direct_ground_space_id(artifact)
  artifact_type = String(artifact["artifact_type"])
  if artifact_type == "modular-s-v2"
    common = artifact["data"]["branch_pair"]["common_ground_space"]
    String(common["artifact_type"]) == "ground-space-v1" ||
      error("Modular S v2 common ground-space reference has the wrong type.")
    return String(common["artifact_id"])
  end
  matches = [
    parent for parent in artifact["parent_artifacts"]
    if String(parent["artifact_type"]) == "ground-space-v1"
  ]
  length(matches) == 1 || error(
    "A Modular summary parent must have exactly one direct ground-space-v1 parent.",
  )
  return String(only(matches)["artifact_id"])
end

function modular_binding_for_parent(summary_data, context, parent)
  binding = binding_for_parent(context, parent)
  record = modular_record_for_parent(summary_data, parent)
  for field in ("size_id", "shape_family_id", "size_metric_value", "N_sites")
    value = get(record, field, nothing)
    value === nothing && error("Modular size record lacks $(field).")
    binding[field] = value
  end
  binding["ground_space_artifact_id"] = direct_ground_space_id(binding["artifact"])
  return binding
end

function require_at_most_one(bindings, label)
  length(bindings) <= 1 || error("Numerical summary repeats $(label) direct parents.")
  return isempty(bindings) ? nothing : only(bindings)
end

function validate_complete_projection_replay(summary, context)
  data = summary["data"]
  ground_bindings = Any[]
  scaling_bindings = Any[]
  s_bindings = Any[]
  t_bindings = Any[]
  route_bindings = Any[]
  series_bindings = Any[]
  validation_bindings = Any[]
  for parent in summary["parent_artifacts"]
    artifact_type = String(parent["artifact_type"])
    if artifact_type == "ground-space-series-v1"
      push!(ground_bindings, binding_for_parent(context, parent))
    elseif artifact_type == "finite-size-scaling-v1"
      push!(scaling_bindings, binding_for_parent(context, parent))
    elseif artifact_type in ("modular-s-v1", "modular-s-v2")
      push!(s_bindings, modular_binding_for_parent(data, context, parent))
    elseif artifact_type == "modular-t-v1"
      push!(t_bindings, modular_binding_for_parent(data, context, parent))
    elseif artifact_type == "modular-route-v1"
      push!(route_bindings, binding_for_parent(context, parent))
    elseif artifact_type == "modular-data-series-v1"
      push!(series_bindings, binding_for_parent(context, parent))
    elseif artifact_type == "validation-report-v1"
      push!(validation_bindings, binding_for_parent(context, parent))
    else
      error("Unsupported numerical-summary direct parent type $(artifact_type).")
    end
  end
  metadata = Dict{String, Any}(
    "summary_id" => data["summary_id"],
    "model_id" => data["model_id"],
    "model_snapshot_sha256" => summary["model_snapshot_sha256"],
    "run_or_campaign_ids" => data["run_or_campaign_ids"],
    "system_sizes" => data["system_sizes"],
  )
  replayed = assemble_numerical_validation_summary(
    metadata;
    ground_space_series = require_at_most_one(ground_bindings, "ground-space-series-v1"),
    finite_size_scaling = require_at_most_one(scaling_bindings, "finite-size-scaling-v1"),
    modular_s = s_bindings,
    modular_t = t_bindings,
    modular_routes = route_bindings,
    modular_data_series = require_at_most_one(series_bindings, "modular-data-series-v1"),
    evidence_validation = require_at_most_one(validation_bindings, "validation-report-v1"),
  )
  semantic_equal(data, replayed) || error(
    "Numerical-summary data does not replay completely from all direct scientific parents.",
  )
  return true
end

function validate_numerical_summary_closure(summary; repository_root)
  require_fields(
    summary,
    [
      "schema_version", "artifact_type", "artifact_id", "model_snapshot_sha256",
      "parent_artifacts", "status", "data",
    ],
    "Numerical validation summary",
  )
  String(summary["schema_version"]) == "numerical-validation-summary-v1" &&
    String(summary["artifact_type"]) == "numerical-validation-summary-v1" ||
    error("Closure validation requires numerical-validation-summary-v1.")
  String(summary["status"]) == "COMPLETED" ||
    error("Numerical validation summary must be completed.")
  data = summary["data"]
  require_fields(
    data,
    [
      "summary_id", "ground_state_degeneracy", "modular_data",
      "source_selection_policy",
    ],
    "Numerical validation summary data",
  )
  String(data["summary_id"]) == String(summary["artifact_id"]) ||
    error("Numerical summary_id must equal the envelope artifact_id.")
  String(summary["run_id"]) in Set(String.(data["run_or_campaign_ids"])) || error(
    "Numerical summary run_id is absent from data.run_or_campaign_ids.",
  )
  Bool(get(data["source_selection_policy"], "benchmark_oracle_used", true)) &&
    error("Numerical summary declares benchmark or oracle use.")
  controls = get(summary, "numerical_controls", Any[])
  for (name, expected) in (
    "summary_ratio_replay_relative_tolerance" => RATIO_RTOL,
    "summary_ratio_replay_absolute_tolerance" => RATIO_ATOL,
  )
    matches = [control for control in controls if String(get(control, "name", "")) == name]
    length(matches) == 1 || error("Numerical summary must record exactly one $(name) control.")
    require_equal(only(matches)["value"], expected, "Numerical control $(name)")
  end

  context = build_resolution_context(summary, repository_root)
  validate_ground_projection(data["ground_state_degeneracy"], context)
  validate_modular_projection(data["modular_data"], context)
  validate_complete_projection_replay(summary, context)
  return true
end

end
