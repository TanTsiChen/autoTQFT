module NumericalSummary

using SHA

export assemble_numerical_validation_summary,
  assemble_numerical_validation_summary_artifact,
  numerical_summary_envelope,
  validate_modular_data_series_semantics,
  validate_modular_data_series_closure

const AVAILABILITY_STATUSES = Set([
  "REPORTED", "AVAILABLE", "AMBIGUOUS", "INSUFFICIENT_DATA", "UNRESOLVED",
  "NOT_APPLICABLE", "UNAVAILABLE", "DIAGNOSTIC_ONLY",
])
const SECTION_STATUSES = Set(["COMPLETE", "PARTIAL", "UNAVAILABLE"])
const RATIO_RTOL = 1.0e-12
const RATIO_ATOL = 1.0e-14
const IDENTIFIER_PATTERN = r"^[a-zA-Z0-9][a-zA-Z0-9._-]*$"
const ENVELOPE_IDENTIFIER_PATTERN = r"^[a-z0-9][a-z0-9._-]*$"
const RUN_PAYLOAD_PATTERN = r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/(?:(?:inputs/model)|outputs)/[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$"

string_dict(value) = Dict{String, Any}(String(key) => child for (key, child) in pairs(value))
artifact_data(artifact) = haskey(artifact, "data") ? artifact["data"] : artifact

function require_fields(value, fields, label)
  value isa AbstractDict || error("$(label) must be an object.")
  for field in fields
    haskey(value, field) || error("$(label) lacks $(field).")
  end
  return value
end

function validated_identifier(value, label; envelope = false)
  identifier = String(value)
  pattern = envelope ? ENVELOPE_IDENTIFIER_PATTERN : IDENTIFIER_PATTERN
  occursin(pattern, identifier) || error("$(label) is not a valid identifier.")
  return identifier
end

function finite_real(value, label; allow_nothing = false)
  value === nothing && allow_nothing && return nothing
  value isa Real && !(value isa Bool) || error("$(label) must be a real number.")
  isfinite(value) || error("$(label) must be finite.")
  return value
end

function validate_finite_tree(value, label)
  if value isa Real
    isfinite(value) || error("$(label) contains a non-finite number.")
  elseif value isa AbstractDict
    for (key, child) in pairs(value)
      validate_finite_tree(child, "$(label).$(key)")
    end
  elseif value isa AbstractVector || value isa Tuple
    for (index, child) in enumerate(value)
      validate_finite_tree(child, "$(label)[$(index)]")
    end
  end
  return value
end

function validate_complex_matrix(value, label)
  require_fields(value, ["real", "imag"], label)
  real_rows = value["real"]
  imag_rows = value["imag"]
  real_rows isa AbstractVector && imag_rows isa AbstractVector ||
    error("$(label) real and imaginary parts must be row arrays.")
  length(real_rows) == length(imag_rows) && !isempty(real_rows) ||
    error("$(label) must be a nonempty square matrix.")
  width = length(real_rows)
  for index in eachindex(real_rows)
    real_rows[index] isa AbstractVector && imag_rows[index] isa AbstractVector ||
      error("$(label) rows must be arrays.")
    length(real_rows[index]) == width == length(imag_rows[index]) ||
      error("$(label) must be square and non-ragged.")
  end
  validate_finite_tree(value, label)
  return value
end

function validate_envelope_controls(controls, label)
  for control in controls
    require_fields(control, ["name", "semantic_role", "value"], "$(label) control")
    validated_identifier(control["name"], "$(label) control name"; envelope = true)
    String(control["semantic_role"]) in (
      "physical_scope", "lossless_transform", "search_control", "operational_stop",
    ) || error("$(label) control has an invalid semantic role.")
    haskey(control, "units") && isempty(String(control["units"])) &&
      error("$(label) control units are empty.")
    haskey(control, "source") && isempty(String(control["source"])) &&
      error("$(label) control source is empty.")
  end
  return controls
end

function validate_envelope_references(parents, payloads, label)
  for parent in parents
    require_fields(parent, ["artifact_type", "artifact_id", "path", "sha256"], "$(label) parent")
    occursin(r"^[a-z0-9][a-z0-9-]*-v[0-9]+$", String(parent["artifact_type"])) ||
      error("$(label) parent artifact type is invalid.")
    validated_identifier(parent["artifact_id"], "$(label) parent artifact ID"; envelope = true)
    occursin(RUN_PAYLOAD_PATTERN, String(parent["path"])) ||
      error("$(label) parent path is not a canonical run payload path.")
    occursin(r"^[0-9a-f]{64}$", String(parent["sha256"])) ||
      error("$(label) parent SHA-256 is invalid.")
  end
  for payload in payloads
    require_fields(payload, ["role", "path", "media_type", "sha256"], "$(label) payload")
    occursin(r"^[a-z][a-z0-9_]*$", String(payload["role"])) ||
      error("$(label) payload role is invalid.")
    occursin(RUN_PAYLOAD_PATTERN, String(payload["path"])) ||
      error("$(label) payload path is not a canonical run payload path.")
    occursin(r"^[0-9a-f]{64}$", String(payload["sha256"])) ||
      error("$(label) payload SHA-256 is invalid.")
  end
  return nothing
end

function forbidden_source(artifact_type; path = "", document = Dict{String, Any}())
  normalized_type = lowercase(String(artifact_type))
  normalized_path = lowercase(String(path))
  occursin("benchmark", normalized_type) && return true
  occursin("candidate", normalized_type) && occursin("topology", normalized_type) && return true
  any(fragment -> occursin(fragment, normalized_path), (
    "/benchmarks/", "/oracles/", "candidate_topology", "candidate-topology",
  )) && return true
  for key in (
    "candidate_topology_opened", "candidate_topology_access",
    "candidate_topology_loaded", "benchmark_oracle_opened",
  )
    get(document, key, false) === true && return true
    get(get(document, "data", Dict{String, Any}()), key, false) === true && return true
  end
  return false
end

function binding_parts(binding, label; expected_types = nothing)
  binding isa AbstractDict || error("$(label) must be an artifact binding.")
  artifact = haskey(binding, "artifact") ? binding["artifact"] : binding
  require_fields(artifact, [
    "artifact_type", "artifact_id", "schema_version", "run_id", "method", "status",
    "model_snapshot_sha256", "parent_artifacts", "data",
  ], "$(label).artifact")
  require_fields(binding, ["path", "sha256"], label)
  artifact_type = String(artifact["artifact_type"])
  artifact_type == String(artifact["schema_version"]) ||
    error("$(label) artifact type and schema version differ.")
  String(artifact["status"]) in ("COMPLETED", "PASS", "AMBIGUOUS", "UNRESOLVED") ||
    error("$(label) must bind a validated terminal artifact.")
  forbidden_source(artifact_type; path = binding["path"], document = artifact) &&
    error("Benchmark or candidate-topology artifacts cannot become numerical-summary parents.")
  expected_types === nothing || artifact_type in Set(String.(expected_types)) ||
    error("$(label) has unexpected artifact type $(artifact_type).")
  path = String(binding["path"])
  occursin(RUN_PAYLOAD_PATTERN, path) ||
    error("$(label) path is not a canonical run payload path.")
  digest = String(binding["sha256"])
  occursin(r"^[0-9a-f]{64}$", digest) || error("$(label) has an invalid SHA-256.")
  return artifact, path, digest
end

function parent_reference(binding, label)
  artifact, path, digest = binding_parts(binding, label)
  return Dict{String, Any}(
    "artifact_type" => String(artifact["artifact_type"]),
    "artifact_id" => String(artifact["artifact_id"]),
    "path" => path,
    "sha256" => digest,
  )
end

parent_identity(reference) = (
  String(reference["artifact_type"]), String(reference["artifact_id"]),
  String(reference["path"]), String(reference["sha256"]),
)

function source_reference(binding, locator, label)
  artifact, _, _ = binding_parts(binding, label)
  pointer = String(locator)
  startswith(pointer, "/") || error("Source locator must be a JSON pointer.")
  return Dict{String, Any}(
    "source_id" => String(artifact["artifact_id"]),
    "source_locator" => pointer,
  )
end

source_ref_key(reference) = (String(reference["source_id"]), String(reference["source_locator"]))

function unique_source_refs(references)
  by_key = Dict{Tuple{String, String}, Any}()
  for reference in references
    by_key[source_ref_key(reference)] = reference
  end
  return sort!(collect(values(by_key)); by = source_ref_key)
end

function point_sort_key(point)
  return (
    String(point["shape_family_id"]), Float64(point["size_metric_value"]),
    Int(point["N_sites"]), String(point["size_id"]),
  )
end

function scaling_quantity(scaling_binding, quantity_id)
  scaling_binding === nothing && return nothing, nothing
  artifact, _, _ = binding_parts(
    scaling_binding, "finite_size_scaling"; expected_types = ["finite-size-scaling-v1"],
  )
  quantities = get(artifact_data(artifact), "quantities", Any[])
  matches = findall(quantity -> String(quantity["quantity_id"]) == String(quantity_id), quantities)
  length(matches) <= 1 || error("Finite-size scaling repeats quantity $(quantity_id).")
  isempty(matches) && return nothing, nothing
  return quantities[only(matches)], only(matches)
end

function validate_ground_scaling_parent(ground_binding, scaling_binding)
  scaling_binding === nothing && return nothing
  ground_artifact, _, _ = binding_parts(
    ground_binding, "ground_space_series"; expected_types = ["ground-space-series-v1"],
  )
  scaling_artifact, _, _ = binding_parts(
    scaling_binding, "finite_size_scaling"; expected_types = ["finite-size-scaling-v1"],
  )
  declared_id = get(artifact_data(ground_artifact), "finite_size_scaling_artifact_id", nothing)
  declared_id !== nothing && String(declared_id) == String(scaling_artifact["artifact_id"]) ||
    error("Ground-space series does not declare the supplied finite-size scaling artifact.")
  expected = parent_reference(scaling_binding, "finite_size_scaling")
  matches = [
    parent for parent in ground_artifact["parent_artifacts"]
    if String(parent["artifact_type"]) == "finite-size-scaling-v1"
  ]
  length(matches) == 1 && parent_identity(only(matches)) == parent_identity(expected) ||
    error("Finite-size scaling binding differs from the ground-space direct parent.")
  return scaling_artifact
end

function project_ground_space(ground_binding, scaling_binding)
  if ground_binding === nothing
    return Dict{String, Any}(
      "status" => "UNAVAILABLE",
      "per_size" => Any[],
      "size_dependence" => Dict{String, Any}(
        "status" => "INSUFFICIENT_DATA",
        "size_metric" => nothing,
        "shape_family_handling" => "SEPARATE",
        "degeneracy_consistency" => "UNRESOLVED",
        "ratio_trend_status" => "INSUFFICIENT_DATA",
        "selected_fit" => nothing,
        "thermodynamic_estimate" => nothing,
        "confidence_interval" => nothing,
        "limitations" => ["ground-space-series-v1 is unavailable"],
        "source_refs" => Any[],
      ),
    )
  end

  artifact, _, _ = binding_parts(
    ground_binding, "ground_space_series"; expected_types = ["ground-space-series-v1"],
  )
  validate_ground_scaling_parent(ground_binding, scaling_binding)
  data = artifact_data(artifact)
  points = get(data, "size_points", Any[])
  metrics = get(data, "per_size_metrics", Any[])
  point_by_id = Dict{String, Tuple{Any, Int}}()
  metric_by_id = Dict{String, Tuple{Any, Int}}()
  for (index, point) in enumerate(points)
    size_id = String(point["size_id"])
    haskey(point_by_id, size_id) && error("Ground-space series repeats size point $(size_id).")
    point_by_id[size_id] = (point, index)
  end
  for (index, metric) in enumerate(metrics)
    size_id = String(metric["size_id"])
    haskey(metric_by_id, size_id) && error("Ground-space series repeats per-size metric $(size_id).")
    metric_by_id[size_id] = (metric, index)
  end
  Set(keys(point_by_id)) == Set(keys(metric_by_id)) ||
    error("Ground-space size points and metric records differ.")

  size_metric = nothing
  shape_family_handling = "SEPARATE"
  if scaling_binding !== nothing
    scaling_artifact, _, _ = binding_parts(
      scaling_binding, "finite_size_scaling"; expected_types = ["finite-size-scaling-v1"],
    )
    scaling_data = artifact_data(scaling_artifact)
    size_metric = String(scaling_data["size_metric"])
    modeling = String(scaling_data["shape_family_modeling"])
    shape_family_handling = startswith(modeling, "SEPARATE") ? "SEPARATE" : modeling
  end

  records = Any[]
  for size_id in sort!(collect(keys(point_by_id)); by = id -> point_sort_key(point_by_id[id][1]))
    point, _ = point_by_id[size_id]
    metric, metric_index = metric_by_id[size_id]
    q = Int(metric["candidate_dimension"])
    q >= 1 || error("Candidate ground dimension must be positive.")
    splitting = finite_real(metric["multiplet_width"], "multiplet width")
    splitting >= 0 || error("Multiplet width must be nonnegative.")
    gap = finite_real(get(metric, "edge_excitation_gap", nothing), "edge excitation gap"; allow_nothing = true)
    excluded = Bool(get(metric, "excluded_state_evidence", false))
    source_ratio = get(metric, "width_to_gap_ratio", nothing)

    ratio = nothing
    status = "INSUFFICIENT_DATA"
    if q == 1
      status = "NOT_APPLICABLE"
    elseif !excluded
      status = "INSUFFICIENT_DATA"
    elseif gap === nothing
      status = "INSUFFICIENT_DATA"
    elseif gap <= 0
      status = "UNRESOLVED"
    elseif source_ratio === nothing
      status = "INSUFFICIENT_DATA"
    else
      ratio = finite_real(source_ratio, "width-to-gap ratio")
      ratio >= 0 || error("Width-to-gap ratio must be nonnegative.")
      isapprox(ratio, splitting / gap; rtol = RATIO_RTOL, atol = RATIO_ATOL) ||
        error("Ground-space width-to-gap ratio fails independent replay for $(size_id).")
      status = "REPORTED"
    end

    upper = nothing
    source_upper = get(metric, "width_to_gap_ratio_upper", nothing)
    splitting_upper = get(metric, "multiplet_width_upper", nothing)
    gap_lower = get(metric, "edge_excitation_gap_lower", nothing)
    if q > 1 && excluded && source_upper !== nothing &&
        splitting_upper !== nothing && gap_lower !== nothing
      splitting_upper = finite_real(splitting_upper, "multiplet width upper bound")
      gap_lower = finite_real(gap_lower, "edge excitation gap lower bound")
      splitting_upper + RATIO_ATOL >= splitting ||
        error("Conservative multiplet-width bound is below the central value for $(size_id).")
      gap === nothing || gap_lower <= gap + RATIO_ATOL ||
        error("Conservative edge-gap lower bound exceeds the central value for $(size_id).")
      if gap_lower > 0
        upper = finite_real(source_upper, "conservative width-to-gap upper bound")
        upper >= 0 || error("Conservative ratio upper bound must be nonnegative.")
        isapprox(upper, splitting_upper / gap_lower; rtol = RATIO_RTOL, atol = RATIO_ATOL) ||
          error("Ground-space conservative ratio bound fails independent replay for $(size_id).")
      end
    end

    record = Dict{String, Any}(
      "size_id" => size_id,
      "L1" => Int(point["L1"]),
      "L2" => Int(point["L2"]),
      "N_sites" => Int(point["N_sites"]),
      "size_metric_value" => finite_real(point["size_metric_value"], "size metric value"),
      "shape_family_id" => String(point["shape_family_id"]),
      "degeneracy" => q,
      "splitting_to_gap_ratio" => ratio,
      "status" => status,
      "source_id" => String(artifact["artifact_id"]),
      "source_locator" => "/data/per_size_metrics/$(metric_index - 1)",
    )
    upper === nothing || (record["splitting_to_gap_ratio_upper"] = upper)
    push!(records, record)
  end

  ratio_quantity, _ = scaling_quantity(scaling_binding, "width_to_gap_ratio")
  trend_status = ratio_quantity === nothing ? "INSUFFICIENT_DATA" :
    String(ratio_quantity["extrapolation_status"])
  quantitative = trend_status in ("QUANTITATIVE", "LOW_CONFIDENCE", "MODEL_DEPENDENT")
  selected_fit = quantitative ? get(ratio_quantity, "selected_fit", nothing) : nothing
  estimate = quantitative ? get(ratio_quantity, "thermodynamic_estimate", nothing) : nothing
  interval = quantitative ? get(ratio_quantity, "confidence_interval", nothing) : nothing
  estimate === nothing || finite_real(estimate, "thermodynamic ratio estimate")
  interval === nothing || validate_finite_tree(interval, "thermodynamic ratio confidence interval")
  trend_limitations = ratio_quantity === nothing ?
    ["validated width_to_gap_ratio finite-size analysis is unavailable"] :
    sort!(unique(String.(get(ratio_quantity, "limitations", Any[]))))

  family_counts = Dict{String, Int}()
  for record in records
    family = String(record["shape_family_id"])
    family_counts[family] = get(family_counts, family, 0) + 1
  end
  comparable = shape_family_handling == "JOINT_EXPLICIT_MODEL" ? length(records) >= 2 :
    any(count >= 2 for count in values(family_counts))
  dependence_status = comparable ? "AVAILABLE" : "INSUFFICIENT_DATA"
  limitations = copy(trend_limitations)
  size_metric === nothing && push!(limitations, "size metric identity is unavailable")
  comparable || push!(limitations, "cross-size dependence requires compatible system sizes")
  source_refs = Any[source_reference(ground_binding, "/data", "ground_space_series")]
  scaling_binding === nothing || push!(source_refs, source_reference(
    scaling_binding, "/data", "finite_size_scaling",
  ))
  all_ratios = all(record -> String(record["status"]) in ("REPORTED", "NOT_APPLICABLE"), records)
  section_status = isempty(records) ? "UNAVAILABLE" :
    dependence_status == "AVAILABLE" && all_ratios ? "COMPLETE" : "PARTIAL"
  return Dict{String, Any}(
    "status" => section_status,
    "per_size" => records,
    "size_dependence" => Dict{String, Any}(
      "status" => dependence_status,
      "size_metric" => size_metric,
      "shape_family_handling" => shape_family_handling,
      "degeneracy_consistency" => String(get(data, "dimension_consistency", "UNRESOLVED")),
      "ratio_trend_status" => trend_status,
      "selected_fit" => selected_fit,
      "thermodynamic_estimate" => estimate,
      "confidence_interval" => interval,
      "limitations" => sort!(unique(limitations)),
      "source_refs" => unique_source_refs(source_refs),
    ),
  )
end

function binding_size_id(binding, label)
  haskey(binding, "size_id") || error("$(label) requires an explicit size_id binding.")
  return validated_identifier(binding["size_id"], "$(label) size ID"; envelope = true)
end

function register_size_context!(contexts, binding, size_id, ground_context, label)
  required = ("shape_family_id", "size_metric_value", "N_sites")
  if all(haskey(binding, field) for field in required)
    context = (
      shape_family_id = String(binding["shape_family_id"]),
      size_metric_value = Float64(finite_real(binding["size_metric_value"], "$(label) size metric")),
      N_sites = Int(binding["N_sites"]),
    )
    context.N_sites > 0 || error("$(label) N_sites must be positive.")
    haskey(ground_context, size_id) && context != ground_context[size_id] &&
      error("$(label) size metadata disagrees with ground-space-series-v1.")
  elseif haskey(ground_context, size_id)
    context = ground_context[size_id]
  else
    error("$(label) requires shape_family_id, size_metric_value, and N_sites.")
  end
  haskey(contexts, size_id) && contexts[size_id] != context &&
    error("Conflicting physical size metadata for $(size_id).")
  contexts[size_id] = context
  return context
end

function ground_space_id_map(ground_binding)
  ground_binding === nothing && return Dict{String, String}()
  artifact, _, _ = binding_parts(
    ground_binding, "ground_space_series"; expected_types = ["ground-space-series-v1"],
  )
  result = Dict{String, String}()
  for point in artifact_data(artifact)["size_points"]
    size_id = String(point["size_id"])
    haskey(result, size_id) && error("Ground-space series repeats size $(size_id).")
    result[size_id] = String(point["ground_space_artifact_id"])
  end
  return result
end

function validate_modular_size_binding(binding, artifact, expected_ground_id, label)
  ground_id = if expected_ground_id === nothing
    haskey(binding, "ground_space_artifact_id") || error("$(label) lacks a ground-space ID.")
    String(binding["ground_space_artifact_id"])
  else
    String(expected_ground_id)
  end
  haskey(binding, "ground_space_artifact_id") &&
    String(binding["ground_space_artifact_id"]) != ground_id &&
    error("$(label) explicit ground-space ID disagrees with the ground-space series.")
  artifact_type = String(artifact["artifact_type"])
  if artifact_type == "modular-s-v2"
    common = artifact_data(artifact)["branch_pair"]["common_ground_space"]
    String(common["artifact_type"]) == "ground-space-v1" &&
      String(common["artifact_id"]) == ground_id ||
      error("$(label) common ground space disagrees with its size binding.")
    matches = [parent for parent in artifact["parent_artifacts"] if String(parent["artifact_id"]) == ground_id]
    length(matches) == 1 && parent_identity(only(matches)) == parent_identity(common) ||
      error("$(label) common ground-space reference differs from its direct parent.")
  else
    matches = [
      parent for parent in artifact["parent_artifacts"]
      if String(parent["artifact_type"]) == "ground-space-v1"
    ]
    length(matches) == 1 && String(only(matches)["artifact_id"]) == ground_id ||
      error("$(label) must bind the declared ground-space-v1 parent.")
  end
  return ground_id
end

function matching_quality_evaluation(data)
  matches = [
    evaluation for evaluation in get(data, "quality_evaluations", Any[])
    if String(evaluation["matrix_role"]) == "blind_convention_aligned"
  ]
  length(matches) == 1 || error("modular-s-v2 must contain one blind-aligned quality evaluation.")
  return only(matches)
end

function project_s_for_size(bindings; missing_status = "INSUFFICIENT_DATA")
  isempty(bindings) && return Dict{String, Any}(
    "status" => String(missing_status), "quality_status" => nothing,
    "branch_ids" => String[], "representative_matrix" => nothing, "matrix_refs" => Any[],
  )
  selected = Any[]
  has_v2 = any(binding -> String(binding["artifact"]["artifact_type"]) == "modular-s-v2", bindings)
  for (index, binding) in enumerate(bindings)
    artifact, _, _ = binding_parts(
      binding, "modular_s[$(index)]"; expected_types = ["modular-s-v1", "modular-s-v2"],
    )
    has_v2 && String(artifact["artifact_type"]) != "modular-s-v2" && continue
    data = artifact_data(artifact)
    if String(artifact["artifact_type"]) == "modular-s-v2"
      pair = data["branch_pair"]
      matrix_record = data["matrix_records"]["blind_convention_aligned"]
      evaluation = matching_quality_evaluation(data)
      validate_complex_matrix(matrix_record["matrix"], "modular_s[$(index)] blind matrix")
      valid = String(pair["pairing_status"]) == "BLIND_VALID" &&
        String(matrix_record["transformation_replay_status"]) == "PASS" &&
        String(data["blind_alignment_receipt"]["alignment_replay_status"]) == "PASS" &&
        String(evaluation["status"]) == "PASS" &&
        String(data["quality_status"]) in ("PASS", "AMBIGUOUS")
      valid && push!(selected, Dict{String, Any}(
        "id" => String(pair["branch_pair_id"]),
        "matrix" => matrix_record["matrix"],
        "quality" => String(data["quality_status"]),
        "ambiguous" => String(data["blind_alignment_receipt"]["status"]) == "AMBIGUOUS" ||
          String(data["quality_status"]) == "AMBIGUOUS",
        "ref" => source_reference(
          binding, "/data/matrix_records/blind_convention_aligned/matrix", "modular_s[$(index)]",
        ),
      ))
    else
      validate_complex_matrix(data["result_matrix"], "modular_s[$(index)] result matrix")
      quality = String(data["quality_status"])
      quality in ("PASS", "AMBIGUOUS") && push!(selected, Dict{String, Any}(
        "id" => String(artifact["artifact_id"]),
        "matrix" => data["result_matrix"],
        "quality" => quality,
        "ambiguous" => quality == "AMBIGUOUS",
        "ref" => source_reference(binding, "/data/result_matrix", "modular_s[$(index)]"),
      ))
    end
  end
  sort!(selected; by = item -> (item["id"], source_ref_key(item["ref"])))
  ambiguous = length(selected) > 1 || any(item -> Bool(item["ambiguous"]), selected)
  status = isempty(selected) ? "DIAGNOSTIC_ONLY" : ambiguous ? "AMBIGUOUS" : "AVAILABLE"
  qualities = sort!(unique(String(item["quality"]) for item in selected))
  return Dict{String, Any}(
    "status" => status,
    "quality_status" => isempty(qualities) ? nothing : length(qualities) == 1 ? only(qualities) : "AMBIGUOUS",
    "branch_ids" => sort!(unique(String(item["id"]) for item in selected)),
    "representative_matrix" => status == "AVAILABLE" ? only(selected)["matrix"] : nothing,
    "matrix_refs" => unique_source_refs([item["ref"] for item in selected]),
  )
end

function project_t_for_size(bindings; missing_status = "INSUFFICIENT_DATA")
  isempty(bindings) && return Dict{String, Any}(
    "status" => String(missing_status), "quality_status" => nothing,
    "candidate_ids" => String[], "representative_matrix" => nothing, "matrix_refs" => Any[],
  )
  candidates = Any[]
  outcomes = String[]
  for (index, binding) in enumerate(bindings)
    artifact, _, _ = binding_parts(
      binding, "modular_t[$(index)]"; expected_types = ["modular-t-v1"],
    )
    data = artifact_data(artifact)
    push!(outcomes, String(data["outcome"]))
    for (candidate_index, candidate) in enumerate(get(data, "admissible_candidates", Any[]))
      validate_complex_matrix(candidate["matrix"], "modular_t[$(index)] candidate matrix")
      push!(candidates, Dict{String, Any}(
        "id" => String(candidate["candidate_id"]),
        "matrix" => candidate["matrix"],
        "vacuum" => String(candidate["vacuum_label_status"]),
        "phase" => String(data["common_phase_status"]),
        "ref" => source_reference(
          binding, "/data/admissible_candidates/$(candidate_index - 1)/matrix", "modular_t[$(index)]",
        ),
      ))
    end
  end
  sort!(candidates; by = item -> (item["id"], source_ref_key(item["ref"])))
  unique_result = length(bindings) == 1 && length(candidates) == 1 &&
    length(unique(outcomes)) == 1 && only(outcomes) == "UNIQUELY_IDENTIFIED" &&
    only(candidates)["vacuum"] == "IDENTIFIED" && only(candidates)["phase"] == "IDENTIFIED"
  status = isempty(candidates) ? "UNRESOLVED" : unique_result ? "AVAILABLE" : "AMBIGUOUS"
  quality = isempty(outcomes) ? nothing : length(unique(outcomes)) == 1 ? only(outcomes) : "AMBIGUOUS"
  return Dict{String, Any}(
    "status" => status,
    "quality_status" => quality,
    "candidate_ids" => sort!(unique(String(item["id"]) for item in candidates)),
    "representative_matrix" => unique_result ? only(candidates)["matrix"] : nothing,
    "matrix_refs" => unique_source_refs([item["ref"] for item in candidates]),
  )
end

function metric_replays(metric)
  String(metric["status"]) == "PASS" || return false
  observed = finite_real(metric["observed"], "fusion quality metric observed value")
  threshold = finite_real(metric["threshold"], "fusion quality metric threshold")
  operator = String(metric["operator"])
  operator == "LE" && return observed <= threshold
  operator == "LT" && return observed < threshold
  operator == "GE" && return observed >= threshold
  operator == "GT" && return observed > threshold
  return false
end

function fusion_branch_primary(branch)
  String(branch["branch_status"]) == "SURVIVES" || return false
  String(branch["evaluated_matrix_role"]) == "blind_convention_aligned" || return false
  finite_real(branch["denominator_minimum"], "fusion denominator minimum") >
    finite_real(branch["denominator_safety_threshold"], "fusion denominator threshold") || return false
  branch["identity_object"] === nothing && return false
  all(field -> String(branch[field]) == "PASS", (
    "associativity_status", "conjugation_consistency_status", "commutativity_status",
  )) || return false
  metrics = branch["finite_size_quality_grade"]["evaluated_metrics"]
  !isempty(metrics) && all(metric_replays, metrics) || return false
  metrics_by_id = Dict(String(metric["metric_id"]) => metric for metric in metrics)
  for (metric_id, field) in (
    "modular_s.verlinde_integer_error" => "nearest_integer_error",
    "modular_s.verlinde_imaginary_residual" => "imaginary_residual",
    "modular_s.verlinde_negative_leakage" => "negative_leakage",
  )
    haskey(metrics_by_id, metric_id) || return false
    isapprox(
      finite_real(metrics_by_id[metric_id]["observed"], "$(metric_id) observed"),
      finite_real(branch[field], field); rtol = RATIO_RTOL, atol = RATIO_ATOL,
    ) || return false
  end
  return branch["fusion_ring_isomorphism_class"] !== nothing
end

function sparse_fusion_rules(table, label)
  table isa AbstractVector || error("$(label) must be a dense rank-3 array in its parent.")
  rules = Any[]
  for (left_index, left_slice) in enumerate(table)
    left_slice isa AbstractVector || error("$(label) must be rank 3.")
    for (right_index, output_row) in enumerate(left_slice)
      output_row isa AbstractVector || error("$(label) must be rank 3.")
      outputs = Any[]
      for (output_index, multiplicity) in enumerate(output_row)
        multiplicity isa Integer && !(multiplicity isa Bool) && multiplicity >= 0 ||
          error("$(label) multiplicities must be nonnegative integers.")
        multiplicity == 0 || push!(outputs, Dict{String, Any}(
          "object" => output_index - 1,
          "multiplicity" => Int(multiplicity),
        ))
      end
      isempty(outputs) || push!(rules, Dict{String, Any}(
        "left_object" => left_index - 1,
        "right_object" => right_index - 1,
        "outputs" => outputs,
      ))
    end
  end
  return rules
end

function project_fusion_for_size(bindings; missing_status = "INSUFFICIENT_DATA")
  primary = Any[]
  has_v2 = false
  for (index, binding) in enumerate(bindings)
    artifact, _, _ = binding_parts(
      binding, "modular_s[$(index)]"; expected_types = ["modular-s-v1", "modular-s-v2"],
    )
    String(artifact["artifact_type"]) == "modular-s-v2" || continue
    has_v2 = true
    for (branch_index, branch) in enumerate(get(artifact_data(artifact), "verlinde_branches", Any[]))
      fusion_branch_primary(branch) || continue
      push!(primary, Dict{String, Any}(
        "branch_id" => String(branch["branch_id"]),
        "class" => String(branch["fusion_ring_isomorphism_class"]),
        "rules" => sparse_fusion_rules(branch["rounded_fusion_table"], "rounded fusion table"),
        "ref" => source_reference(
          binding, "/data/verlinde_branches/$(branch_index - 1)/rounded_fusion_table",
          "modular_s[$(index)]",
        ),
      ))
    end
  end
  sort!(primary; by = item -> (item["class"], item["branch_id"], source_ref_key(item["ref"])))
  classes = sort!(unique(String(item["class"]) for item in primary))
  rule_sets = Any[]
  for class_id in classes
    representative = first(filter(item -> item["class"] == class_id, primary))
    push!(rule_sets, Dict{String, Any}(
      "isomorphism_class" => class_id,
      "branch_id" => representative["branch_id"],
      "rules" => representative["rules"],
    ))
  end
  status = isempty(primary) ? (has_v2 ? "UNAVAILABLE" : isempty(bindings) ? String(missing_status) : "NOT_APPLICABLE") :
    length(classes) == 1 ? "AVAILABLE" : "AMBIGUOUS"
  return Dict{String, Any}(
    "status" => status,
    "quality_status" => isempty(primary) ? nothing : "PASS",
    "branch_ids" => sort!(unique(String(item["branch_id"]) for item in primary)),
    "isomorphism_classes" => classes,
    "nonzero_rule_sets" => rule_sets,
    "table_refs" => unique_source_refs([item["ref"] for item in primary]),
  )
end

function validate_modular_route_binding(binding, artifact, ground_binding, label)
  ground_binding === nothing && error("$(label) requires a ground-space-series-v1 campaign parent.")
  expected = parent_reference(ground_binding, "ground_space_series")
  matches = [
    parent for parent in artifact["parent_artifacts"]
    if String(parent["artifact_type"]) == "ground-space-series-v1"
  ]
  length(matches) == 1 && parent_identity(only(matches)) == parent_identity(expected) ||
    error("$(label) ground-space-series parent differs from the selected campaign input.")
  return nothing
end

function route_applicability(route_binding)
  route_binding === nothing && return (
    route = nothing, s_missing = "INSUFFICIENT_DATA",
    t_missing = "INSUFFICIENT_DATA", fusion_missing = "INSUFFICIENT_DATA",
  )
  artifact, _, _ = binding_parts(
    route_binding, "modular_route"; expected_types = ["modular-route-v1"],
  )
  data = artifact_data(artifact)
  route = String(data["route"])
  String(data["outcome"]) == "SELECTED" || return (
    route = route, s_missing = "UNRESOLVED", t_missing = "UNRESOLVED",
    fusion_missing = "UNRESOLVED",
  )
  if route in ("ORDER_4_MODULAR_S", "TWO_CUT_MODULAR_S", "THREE_CUT_MODULAR_S")
    return (route = route, s_missing = "INSUFFICIENT_DATA", t_missing = "NOT_APPLICABLE", fusion_missing = "INSUFFICIENT_DATA")
  elseif route in ("ORDER_6_MAPPING_CLASS_COMPOSITE", "MAPPING_CLASS_WITHOUT_MES")
    return (route = route, s_missing = "NOT_APPLICABLE", t_missing = "INSUFFICIENT_DATA", fusion_missing = "NOT_APPLICABLE")
  end
  return (route = route, s_missing = "UNRESOLVED", t_missing = "UNRESOLVED", fusion_missing = "UNRESOLVED")
end

function validate_route_modalities(route_binding, s_bindings, t_bindings)
  !isempty(s_bindings) && !isempty(t_bindings) && return nothing
  route_binding === nothing && return nothing
  artifact, _, _ = binding_parts(
    route_binding, "modular_route"; expected_types = ["modular-route-v1"],
  )
  data = artifact_data(artifact)
  if String(data["outcome"]) != "SELECTED"
    isempty(s_bindings) && isempty(t_bindings) || error(
      "An unresolved Modular route cannot authorize S or T summary parents.",
    )
    return nothing
  end
  expected = Set(String.(data["expected_outputs"]))
  route = String(data["route"])
  s_authorized = route in ("ORDER_4_MODULAR_S", "TWO_CUT_MODULAR_S", "THREE_CUT_MODULAR_S")
  t_authorized = route in (
    "ORDER_6_MAPPING_CLASS_COMPOSITE", "MAPPING_CLASS_WITHOUT_MES",
  )
  !isempty(s_bindings) && (!s_authorized || !("modular-s-v1" in expected)) &&
    error("The selected Modular route does not authorize a Modular S parent.")
  !isempty(t_bindings) && (!t_authorized || !("modular-t-v1" in expected)) &&
    error("The selected Modular route does not authorize a Modular T parent.")
  return nothing
end

function joint_st_compatibility(validation_binding, s_bindings, t_bindings)
  (isempty(s_bindings) || isempty(t_bindings)) && return "NOT_APPLICABLE"
  validation_binding === nothing && return "UNRESOLVED"
  artifact, _, _ = binding_parts(
    validation_binding, "evidence_validation"; expected_types = ["validation-report-v1"],
  )
  checks = [
    check for check in get(artifact_data(artifact), "checks", Any[])
    if String(get(check, "check_id", "")) == "modular_s_t_basis_compatibility_v1"
  ]
  return length(checks) == 1 && String(only(checks)["status"]) == "PASS" ?
    "AVAILABLE" : "UNRESOLVED"
end

function validate_modular_data_series_semantics(artifact_or_data)
  data = artifact_data(artifact_or_data)
  require_fields(data, [
    "per_size_records", "size_dependence", "size_metric", "shape_family_handling",
    "outcome", "limitations",
  ], "modular-data-series-v1 data")
  validate_finite_tree(data, "modular-data-series-v1 data")
  records = data["per_size_records"]
  records isa AbstractVector || error("Modular series per_size_records must be an array.")
  record_by_id = Dict{String, Any}()
  for record in records
    require_fields(record, ["size_id", "shape_family_id", "size_metric_value", "N_sites"], "Modular series per-size record")
    size_id = String(record["size_id"])
    haskey(record_by_id, size_id) && error("Modular series repeats size $(size_id).")
    finite_real(record["size_metric_value"], "Modular series size metric") > 0 ||
      error("Modular series size metric must be positive.")
    Int(record["N_sites"]) > 0 || error("Modular series N_sites must be positive.")
    record_by_id[size_id] = record
  end
  families = data["size_dependence"]
  families isa AbstractVector || error("Modular series size_dependence must be an array.")
  seen_families = Set{String}()
  for family in families
    require_fields(family, ["shape_family_id", "reference_size_id", "rows", "status"], "Modular size-dependence family")
    family_id = String(family["shape_family_id"])
    family_id in seen_families && error("Modular series repeats shape family $(family_id).")
    push!(seen_families, family_id)
    reference_id = String(family["reference_size_id"])
    haskey(record_by_id, reference_id) || error("Modular reference size is absent from per_size_records.")
    String(record_by_id[reference_id]["shape_family_id"]) == family_id ||
      error("Modular reference size belongs to a different shape family.")
    rows = family["rows"]
    family_size_count = count(record -> String(record["shape_family_id"]) == family_id, records)
    length(rows) <= max(0, family_size_count - 1) ||
      error("Modular reference-size comparison emits more than N-1 rows.")
    seen_sizes = Set{String}()
    for row in rows
      require_fields(row, [
        "size_id", "s_status", "s_distance", "t_status", "t_distance", "t_alignment",
        "fusion_class_status", "common_fusion_classes", "status",
      ], "Modular reference-size row")
      size_id = String(row["size_id"])
      size_id != reference_id || error("A Modular comparison row cannot repeat its reference size.")
      size_id in seen_sizes && error("Modular reference-size rows repeat size $(size_id).")
      push!(seen_sizes, size_id)
      haskey(record_by_id, size_id) && String(record_by_id[size_id]["shape_family_id"]) == family_id ||
        error("Modular comparison row belongs to a different shape family.")
      for (field, status_field) in (("s_distance", "s_status"), ("t_distance", "t_status"))
        distance = row[field]
        if distance !== nothing
          finite_real(distance, "Modular $(field)") >= 0 || error("Modular distances must be nonnegative.")
          String(row[status_field]) == "COMPARED" ||
            error("A numerical Modular distance requires COMPARED status.")
        end
      end
      row["t_distance"] === nothing || row["t_alignment"] !== nothing ||
        error("A T distance requires an explicit canonical-label alignment.")
      if row["t_alignment"] !== nothing
        alignment = row["t_alignment"]
        require_fields(alignment, [
          "shape_family_id", "reference_size_id", "size_id",
          "size_candidate_id", "reference_candidate_id", "size_permutation",
          "reference_permutation", "canonical_label_order", "comparison_mode",
          "common_phase_treatment", "applied_global_phase", "phase_minimizer_status",
          "normalized_frobenius_distance", "status",
        ], "T alignment")
        String(alignment["shape_family_id"]) == family_id &&
          String(alignment["reference_size_id"]) == reference_id &&
          String(alignment["size_id"]) == size_id ||
          error("T alignment identifiers disagree with their comparison row.")
        comparison_mode = String(alignment["comparison_mode"])
        comparison_mode in ("DIRECT", "PROJECTIVE") ||
          error("Unsupported T comparison mode.")
        phase_treatment = String(alignment["common_phase_treatment"])
        phase_treatment in (
          "IDENTIFIED_DIRECT", "ONE_GLOBAL_UNIT_PHASE_REMOVED",
        ) ||
          error("T comparison may remove at most one common global phase.")
        comparison_mode == "DIRECT" && phase_treatment != "IDENTIFIED_DIRECT" &&
          error("A direct T comparison cannot remove a projective phase.")
        comparison_mode == "PROJECTIVE" &&
          phase_treatment != "ONE_GLOBAL_UNIT_PHASE_REMOVED" &&
          error("A projective T comparison may remove only one common global phase.")
        validate_finite_tree(alignment["applied_global_phase"], "applied T global phase")
        String(alignment["status"]) == "COMPARED" ||
          error("A resolved T alignment must have COMPARED status.")
        isapprox(
          finite_real(alignment["normalized_frobenius_distance"], "aligned T distance"),
          finite_real(row["t_distance"], "T comparison-row distance");
          rtol = RATIO_RTOL, atol = RATIO_ATOL,
        ) || error("T alignment distance differs from its comparison row.")
      end
    end
  end
  return true
end

function validate_modular_data_series_closure(artifact, parent_bindings)
  String(get(artifact, "artifact_type", "")) == "modular-data-series-v1" ||
    error("Closure validation requires modular-data-series-v1.")
  validate_modular_data_series_semantics(artifact)
  expected = Set(parent_identity(parent) for parent in artifact["parent_artifacts"])
  observed = Set{Tuple{String, String, String, String}}()
  for (index, binding) in enumerate(parent_bindings)
    parent, _, _ = binding_parts(binding, "modular series parent[$(index)]")
    String(parent["model_snapshot_sha256"]) == String(artifact["model_snapshot_sha256"]) ||
      error("Modular series parent binds a different model snapshot.")
    push!(observed, parent_identity(parent_reference(binding, "modular series parent[$(index)]")))
  end
  observed == expected || error("Modular series direct parent bindings are incomplete or inconsistent.")
  return true
end

function validate_modular_series_provenance(
    series_binding, system_sizes, size_context, s_by_size, t_by_size, ground_binding,
)
  series_binding === nothing && return nothing
  artifact, _, _ = binding_parts(
    series_binding, "modular_data_series"; expected_types = ["modular-data-series-v1"],
  )
  validate_modular_data_series_semantics(artifact)
  declared_sizes = Set(String.(system_sizes))
  for record in artifact_data(artifact)["per_size_records"]
    size_id = String(record["size_id"])
    size_id in declared_sizes || error("Modular series contains an undeclared size.")
    haskey(size_context, size_id) || error("Modular series lacks current physical size metadata.")
    context = size_context[size_id]
    String(record["shape_family_id"]) == context.shape_family_id ||
      error("Modular series shape family disagrees with current size metadata.")
    isapprox(
      finite_real(record["size_metric_value"], "Modular series size metric"),
      context.size_metric_value; rtol = RATIO_RTOL, atol = RATIO_ATOL,
    ) || error("Modular series size metric disagrees with current size metadata.")
    Int(record["N_sites"]) == context.N_sites ||
      error("Modular series site count disagrees with current size metadata.")
  end
  required = Set{Tuple{String, String, String, String}}()
  ground_binding === nothing || push!(required, parent_identity(parent_reference(ground_binding, "ground_space_series")))
  for bindings in values(s_by_size)
    for binding in bindings
      push!(required, parent_identity(parent_reference(binding, "modular S input")))
    end
  end
  for bindings in values(t_by_size)
    for binding in bindings
      push!(required, parent_identity(parent_reference(binding, "modular T input")))
    end
  end
  actual = Set(
    parent_identity(parent) for parent in artifact["parent_artifacts"]
    if String(parent["artifact_type"]) != "validation-report-v1"
  )
  actual == required || error("Modular series direct parents differ from current scientific inputs.")
  return artifact
end

function modular_series_projection(series_binding)
  series_binding === nothing && return Dict{String, Any}(
    "status" => "INSUFFICIENT_DATA", "outcome" => "INSUFFICIENT_DATA",
    "size_metric" => nothing, "shape_family_handling" => "SEPARATE",
    "shape_families" => Any[],
    "limitations" => ["modular-data-series-v1 is unavailable"],
    "source_ref" => nothing,
  )
  artifact, _, _ = binding_parts(
    series_binding, "modular_data_series"; expected_types = ["modular-data-series-v1"],
  )
  data = artifact_data(artifact)
  validate_modular_data_series_semantics(data)
  outcome = String(data["outcome"])
  status = outcome == "STABLE" ? "AVAILABLE" : outcome == "AMBIGUOUS" ? "AMBIGUOUS" :
    outcome == "INSUFFICIENT_DATA" ? "INSUFFICIENT_DATA" : "UNRESOLVED"
  return Dict{String, Any}(
    "status" => status,
    "outcome" => outcome,
    "size_metric" => data["size_metric"],
    "shape_family_handling" => data["shape_family_handling"],
    "shape_families" => data["size_dependence"],
    "limitations" => sort!(unique(String.(get(data, "limitations", Any[])))),
    "source_ref" => source_reference(series_binding, "/data/size_dependence", "modular_data_series"),
  )
end

function project_validation_gate(validation_binding, scientific_bindings)
  if validation_binding === nothing
    isempty(scientific_bindings) || error(
      "Scientific summary inputs require a covering validation-report-v1 artifact.",
    )
    return Dict{String, Any}(
      "status" => "INSUFFICIENT_DATA", "outcome" => nothing,
      "cross_file_checks_passed" => nothing, "source" => nothing,
    )
  end
  artifact, _, _ = binding_parts(
    validation_binding, "evidence_validation"; expected_types = ["validation-report-v1"],
  )
  data = artifact_data(artifact)
  require_fields(data, ["outcome", "checks", "cross_file_checks_passed"], "validation report")
  Bool(data["cross_file_checks_passed"]) && String(data["outcome"]) == "PASS" ||
    error("Evidence validation must pass before scientific values are projected.")
  required = Set(parent_identity(parent_reference(binding, label)) for (binding, label) in scientific_bindings)
  validated = Set(parent_identity(parent) for parent in artifact["parent_artifacts"])
  issubset(required, validated) ||
    error("Evidence validation does not cover every selected scientific summary parent.")
  return Dict{String, Any}(
    "status" => "AVAILABLE",
    "outcome" => "PASS",
    "cross_file_checks_passed" => true,
    "source" => source_reference(validation_binding, "/data", "evidence_validation"),
  )
end

function representative_sizes(per_size)
  families = sort!(unique(
    String(record["shape_family_id"]) for record in per_size
    if record["shape_family_id"] !== nothing
  ))
  result = Any[]
  for family in families
    ready = [
      record for record in per_size
      if record["shape_family_id"] == family && any(
        observable -> String(record[observable]["status"]) in ("AVAILABLE", "AMBIGUOUS"),
        ("s", "t", "fusion"),
      )
    ]
    isempty(ready) && continue
    selected = last(sort!(ready; by = record -> (
      Float64(record["size_metric_value"]), Int(record["N_sites"]), String(record["size_id"]),
    )))
    push!(result, Dict{String, Any}(
      "shape_family_id" => family,
      "size_id" => String(selected["size_id"]),
    ))
  end
  return result
end

function project_modular_data(
  system_sizes, modular_s_bindings, modular_t_bindings, modular_route_bindings,
  modular_series_binding, ground_ids, ground_context, ground_binding, validation_binding,
)
  s_by_size = Dict{String, Vector{Any}}()
  t_by_size = Dict{String, Vector{Any}}()
  contexts = Dict{String, Any}(String(id) => context for (id, context) in ground_context)
  for (index, binding) in enumerate(modular_s_bindings)
    size_id = binding_size_id(binding, "modular_s[$(index)]")
    register_size_context!(contexts, binding, size_id, ground_context, "modular_s[$(index)]")
    artifact, _, _ = binding_parts(
      binding, "modular_s[$(index)]"; expected_types = ["modular-s-v1", "modular-s-v2"],
    )
    validate_modular_size_binding(binding, artifact, get(ground_ids, size_id, nothing), "modular_s[$(index)]")
    push!(get!(s_by_size, size_id, Any[]), binding)
  end
  for (index, binding) in enumerate(modular_t_bindings)
    size_id = binding_size_id(binding, "modular_t[$(index)]")
    register_size_context!(contexts, binding, size_id, ground_context, "modular_t[$(index)]")
    artifact, _, _ = binding_parts(binding, "modular_t[$(index)]"; expected_types = ["modular-t-v1"])
    validate_modular_size_binding(binding, artifact, get(ground_ids, size_id, nothing), "modular_t[$(index)]")
    push!(get!(t_by_size, size_id, Any[]), binding)
  end
  length(modular_route_bindings) <= 1 || error("A campaign may bind at most one modular-route-v1 artifact.")
  route_binding = isempty(modular_route_bindings) ? nothing : only(modular_route_bindings)
  if route_binding !== nothing
    artifact, _, _ = binding_parts(route_binding, "modular_route"; expected_types = ["modular-route-v1"])
    validate_modular_route_binding(route_binding, artifact, ground_binding, "modular_route")
  end
  validate_route_modalities(route_binding, modular_s_bindings, modular_t_bindings)
  validate_modular_series_provenance(
    modular_series_binding, system_sizes, contexts, s_by_size, t_by_size, ground_binding,
  )

  size_ids = unique(vcat(String.(system_sizes), collect(keys(s_by_size)), collect(keys(t_by_size))))
  sort!(size_ids; by = size_id -> haskey(contexts, size_id) ? (
    0, contexts[size_id].shape_family_id, contexts[size_id].size_metric_value,
    contexts[size_id].N_sites, size_id,
  ) : (1, "", 0.0, 0, size_id))
  route = route_applicability(route_binding)
  per_size = Any[]
  for size_id in size_ids
    context = get(contexts, size_id, nothing)
    push!(per_size, Dict{String, Any}(
      "size_id" => size_id,
      "shape_family_id" => context === nothing ? nothing : context.shape_family_id,
      "size_metric_value" => context === nothing ? nothing : context.size_metric_value,
      "N_sites" => context === nothing ? nothing : context.N_sites,
      "s" => project_s_for_size(get(s_by_size, size_id, Any[]); missing_status = route.s_missing),
      "t" => project_t_for_size(get(t_by_size, size_id, Any[]); missing_status = route.t_missing),
      "fusion" => project_fusion_for_size(get(s_by_size, size_id, Any[]); missing_status = route.fusion_missing),
    ))
  end
  size_dependence = modular_series_projection(modular_series_binding)
  reported = any(record -> any(
    observable -> String(record[observable]["status"]) in ("AVAILABLE", "AMBIGUOUS"),
    ("s", "t", "fusion"),
  ), per_size)
  complete = !isempty(per_size) && all(record -> all(
    observable -> String(record[observable]["status"]) in ("AVAILABLE", "NOT_APPLICABLE"),
    ("s", "t", "fusion"),
  ), per_size) && String(size_dependence["status"]) == "AVAILABLE"
  return Dict{String, Any}(
    "status" => !reported ? "UNAVAILABLE" : complete ? "COMPLETE" : "PARTIAL",
    "joint_st_compatibility" => joint_st_compatibility(
      validation_binding, modular_s_bindings, modular_t_bindings,
    ),
    "representative_sizes" => representative_sizes(per_size),
    "per_size" => per_size,
    "size_dependence" => size_dependence,
  )
end

function collect_bindings(
  ground_binding, scaling_binding, s_bindings, t_bindings, route_bindings,
  series_binding, validation_binding,
)
  result = Any[]
  ground_binding === nothing || push!(result, (ground_binding, "ground_space_series"))
  scaling_binding === nothing || push!(result, (scaling_binding, "finite_size_scaling"))
  for (index, binding) in enumerate(s_bindings)
    push!(result, (binding, "modular_s[$(index)]"))
  end
  for (index, binding) in enumerate(t_bindings)
    push!(result, (binding, "modular_t[$(index)]"))
  end
  for (index, binding) in enumerate(route_bindings)
    push!(result, (binding, "modular_route[$(index)]"))
  end
  series_binding === nothing || push!(result, (series_binding, "modular_data_series"))
  validation_binding === nothing || push!(result, (validation_binding, "evidence_validation"))
  return result
end

function binding_run_identity(binding, artifact, label)
  matched = match(
    r"^lattice_numerics/work/[^/]+/(ed|dmrg)/([^/]+)/(?:inputs/model|outputs)/",
    replace(String(binding["path"]), '\\' => '/'),
  )
  matched === nothing && error("$(label) path is outside a canonical run tree.")
  method = String(matched.captures[1])
  run_id = String(matched.captures[2])
  String(artifact["method"]) == method || error("$(label) method differs from its path.")
  String(artifact["run_id"]) == run_id || error("$(label) run ID differs from its path.")
  return run_id
end

function validate_source_consistency(bindings, expected_snapshot, allowed_run_ids)
  parent_by_id = Dict{String, Any}()
  allowed = Set(String.(allowed_run_ids))
  for (binding, label) in bindings
    artifact, _, _ = binding_parts(binding, label)
    String(artifact["model_snapshot_sha256"]) == expected_snapshot ||
      error("$(label) binds a different model snapshot.")
    binding_run_identity(binding, artifact, label) in allowed ||
      error("$(label) binds an undeclared run ID.")
    parent = parent_reference(binding, label)
    artifact_id = String(parent["artifact_id"])
    haskey(parent_by_id, artifact_id) && parent_identity(parent_by_id[artifact_id]) != parent_identity(parent) &&
      error("Conflicting references bind the same summary parent artifact ID.")
    parent_by_id[artifact_id] = parent
  end
  return sort!(collect(values(parent_by_id)); by = parent -> (
    String(parent["artifact_type"]), String(parent["artifact_id"]), String(parent["path"]),
  ))
end

function compact_source_registry(bindings)
  registry = Dict{String, Any}()
  for (binding, label) in bindings
    parent = parent_reference(binding, label)
    source_id = String(parent["artifact_id"])
    haskey(registry, source_id) && parent_identity(registry[source_id]) != parent_identity(parent) &&
      error("Conflicting source-registry entries use source ID $(source_id).")
    registry[source_id] = parent
  end
  return registry
end

function assemble_numerical_validation_summary(
  metadata;
  ground_space_series = nothing,
  finite_size_scaling = nothing,
  modular_s = Any[],
  modular_t = Any[],
  modular_routes = Any[],
  modular_data_series = nothing,
  evidence_validation = nothing,
)
  require_fields(metadata, [
    "summary_id", "model_id", "model_snapshot_sha256", "run_or_campaign_ids", "system_sizes",
  ], "summary metadata")
  snapshot = String(metadata["model_snapshot_sha256"])
  occursin(r"^[0-9a-f]{64}$", snapshot) || error("Summary model snapshot SHA-256 is invalid.")
  summary_id = validated_identifier(metadata["summary_id"], "Summary ID"; envelope = true)
  model_id = validated_identifier(metadata["model_id"], "Summary model ID")
  run_ids = sort!(unique(validated_identifier(
    value, "Summary run or campaign ID"; envelope = true,
  ) for value in metadata["run_or_campaign_ids"]))
  system_sizes = sort!(unique(validated_identifier(
    value, "Summary system-size ID"; envelope = true,
  ) for value in metadata["system_sizes"]))
  isempty(run_ids) && error("Summary requires at least one run or campaign ID.")
  isempty(system_sizes) && error("Summary requires at least one declared system size.")
  ground_space_series === nothing && finite_size_scaling !== nothing &&
    error("Finite-size scaling cannot be projected without ground-space-series-v1.")

  scientific_bindings = collect_bindings(
    ground_space_series, finite_size_scaling, modular_s, modular_t, modular_routes,
    modular_data_series, nothing,
  )
  bindings = collect_bindings(
    ground_space_series, finite_size_scaling, modular_s, modular_t, modular_routes,
    modular_data_series, evidence_validation,
  )
  validate_source_consistency(bindings, snapshot, run_ids)
  ground = project_ground_space(ground_space_series, finite_size_scaling)
  declared_sizes = Set(system_sizes)
  ground_sizes = Set(String(record["size_id"]) for record in ground["per_size"])
  ground_space_series === nothing || ground_sizes == declared_sizes ||
    error("Ground-space series must cover exactly the declared system sizes.")
  ground_ids = ground_space_id_map(ground_space_series)
  ground_context = Dict{String, Any}(
    String(record["size_id"]) => (
      shape_family_id = String(record["shape_family_id"]),
      size_metric_value = Float64(record["size_metric_value"]),
      N_sites = Int(record["N_sites"]),
    ) for record in ground["per_size"]
  )
  modular = project_modular_data(
    system_sizes, collect(modular_s), collect(modular_t), collect(modular_routes),
    modular_data_series, ground_ids, ground_context, ground_space_series, evidence_validation,
  )
  Set(String(record["size_id"]) for record in modular["per_size"]) == declared_sizes ||
    error("Modular bindings contain a size absent from summary metadata.")
  validation_gate = project_validation_gate(evidence_validation, scientific_bindings)
  generation_status = ground["status"] == "UNAVAILABLE" && modular["status"] == "UNAVAILABLE" ?
    "UNAVAILABLE" : ground["status"] == "COMPLETE" && modular["status"] == "COMPLETE" ?
    "COMPLETE" : "PARTIAL"
  generation_status == "COMPLETE" && validation_gate["status"] != "AVAILABLE" &&
    (generation_status = "PARTIAL")
  return Dict{String, Any}(
    "summary_id" => summary_id,
    "model_id" => model_id,
    "run_or_campaign_ids" => run_ids,
    "system_sizes" => system_sizes,
    "generation_status" => generation_status,
    "sources" => compact_source_registry(bindings),
    "ground_state_degeneracy" => ground,
    "modular_data" => modular,
    "source_selection_policy" => Dict{String, Any}(
      "policy_id" => "numerical_validation_summary_source_policy_v1",
      "policy_version" => "1",
      "benchmark_oracle_used" => false,
      "validation_gate" => validation_gate,
    ),
  )
end

function numerical_summary_envelope(data; metadata, parent_artifacts)
  source_hash = bytes2hex(sha256(read(@__FILE__)))
  implementation = get(metadata, "implementation", Dict{String, Any}(
    "implementation_id" => "numerical_validation_summary_assembler_core",
    "version" => "1",
    "source_sha256" => source_hash,
    "registry_status" => "run_local",
  ))
  producer = get(metadata, "producer", Dict{String, Any}(
    "kind" => "workflow",
    "component_id" => "numerical_validation_summary_assembler",
    "component_version" => "1",
  ))
  environment = get(metadata, "environment", Dict{String, Any}(
    "environment_id" => "diagnostics",
    "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
  ))
  numerical_controls = Any[get(metadata, "numerical_controls", Any[])...]
  reserved = Set([
    "summary_ratio_replay_relative_tolerance", "summary_ratio_replay_absolute_tolerance",
  ])
  any(control -> control isa AbstractDict && String(get(control, "name", "")) in reserved, numerical_controls) &&
    error("Numerical summary replay controls are implementation-owned.")
  names = String[String(get(control, "name", "")) for control in numerical_controls if control isa AbstractDict]
  length(names) == length(unique(names)) || error("Numerical-control names must be unique.")
  append!(numerical_controls, [
    Dict{String, Any}(
      "name" => "summary_ratio_replay_relative_tolerance",
      "semantic_role" => "lossless_transform",
      "value" => RATIO_RTOL,
      "source" => "numerical_validation_summary_source_policy_v1",
    ),
    Dict{String, Any}(
      "name" => "summary_ratio_replay_absolute_tolerance",
      "semantic_role" => "lossless_transform",
      "value" => RATIO_ATOL,
      "source" => "numerical_validation_summary_source_policy_v1",
    ),
  ])
  validate_envelope_controls(numerical_controls, "Numerical summary")
  artifact_id = String(get(metadata, "artifact_id", data["summary_id"]))
  artifact_id == String(data["summary_id"]) ||
    error("Numerical summary artifact_id must equal data.summary_id.")
  run_id = validated_identifier(
    get(metadata, "run_id", first(data["run_or_campaign_ids"])),
    "Numerical summary run ID"; envelope = true,
  )
  run_id in Set(String.(data["run_or_campaign_ids"])) ||
    error("Numerical summary run_id must be declared by the summary.")
  method = String(get(metadata, "method", "common"))
  method in ("common", "ed", "dmrg") || error("Numerical summary method is invalid.")
  parent_ids = String[String(parent["artifact_id"]) for parent in parent_artifacts]
  length(parent_ids) == length(unique(parent_ids)) || error("Direct parent IDs must be unique.")
  payloads = Any[get(metadata, "payloads", Any[])...]
  roles = String[String(payload["role"]) for payload in payloads]
  length(roles) == length(unique(roles)) || error("Payload roles must be unique.")
  validate_envelope_references(parent_artifacts, payloads, "Numerical summary")
  limitations = sort!(unique(String.(get(metadata, "limitations", Any[]))))
  any(isempty, limitations) && error("Numerical summary limitations must be nonempty strings.")
  envelope = Dict{String, Any}(
    "schema_version" => "numerical-validation-summary-v1",
    "artifact_type" => "numerical-validation-summary-v1",
    "artifact_id" => artifact_id,
    "run_id" => run_id,
    "producer" => string_dict(producer),
    "method" => method,
    "implementation" => string_dict(implementation),
    "environment" => string_dict(environment),
    "model_snapshot_sha256" => String(metadata["model_snapshot_sha256"]),
    "parent_artifacts" => parent_artifacts,
    "numerical_controls" => numerical_controls,
    "status" => "COMPLETED",
    "limitations" => limitations,
    "payloads" => payloads,
    "data" => data,
  )
  validate_finite_tree(envelope, "Numerical summary envelope")
  return envelope
end

function assemble_numerical_validation_summary_artifact(
  metadata;
  ground_space_series = nothing,
  finite_size_scaling = nothing,
  modular_s = Any[],
  modular_t = Any[],
  modular_routes = Any[],
  modular_data_series = nothing,
  evidence_validation = nothing,
  envelope_metadata = Dict{String, Any}(),
)
  data = assemble_numerical_validation_summary(
    metadata;
    ground_space_series = ground_space_series,
    finite_size_scaling = finite_size_scaling,
    modular_s = modular_s,
    modular_t = modular_t,
    modular_routes = modular_routes,
    modular_data_series = modular_data_series,
    evidence_validation = evidence_validation,
  )
  bindings = collect_bindings(
    ground_space_series, finite_size_scaling, modular_s, modular_t, modular_routes,
    modular_data_series, evidence_validation,
  )
  parents = validate_source_consistency(
    bindings, String(metadata["model_snapshot_sha256"]), String.(metadata["run_or_campaign_ids"]),
  )
  merged = Dict{String, Any}(String(key) => value for (key, value) in envelope_metadata)
  merged["model_snapshot_sha256"] = String(metadata["model_snapshot_sha256"])
  return numerical_summary_envelope(data; metadata = merged, parent_artifacts = parents)
end

end
