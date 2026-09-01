module NumericalSummary

using LinearAlgebra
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

function validated_identifier(value, label; envelope = false)
  identifier = String(value)
  pattern = envelope ? ENVELOPE_IDENTIFIER_PATTERN : IDENTIFIER_PATTERN
  occursin(pattern, identifier) || error("$(label) is not a valid identifier.")
  return identifier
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
    require_fields(
      parent, ["artifact_type", "artifact_id", "path", "sha256"], "$(label) parent",
    )
    occursin(r"^[a-z0-9][a-z0-9-]*-v[0-9]+$", String(parent["artifact_type"])) ||
      error("$(label) parent artifact type is invalid.")
    validated_identifier(parent["artifact_id"], "$(label) parent artifact ID"; envelope = true)
    occursin(RUN_PAYLOAD_PATTERN, String(parent["path"])) || error(
      "$(label) parent path is not a canonical run payload path.",
    )
    occursin(r"^[0-9a-f]{64}$", String(parent["sha256"])) || error(
      "$(label) parent SHA-256 is invalid.",
    )
  end
  for payload in payloads
    require_fields(
      payload, ["role", "path", "media_type", "sha256"], "$(label) payload",
    )
    occursin(r"^[a-z][a-z0-9_]*$", String(payload["role"])) || error(
      "$(label) payload role is invalid.",
    )
    occursin(RUN_PAYLOAD_PATTERN, String(payload["path"])) || error(
      "$(label) payload path is not a canonical run payload path.",
    )
    occursin(r"^[0-9a-f]{64}$", String(payload["sha256"])) || error(
      "$(label) payload SHA-256 is invalid.",
    )
  end
  return nothing
end

function require_fields(value, fields, label)
  value isa AbstractDict || error("$(label) must be an object.")
  for field in fields
    haskey(value, field) || error("$(label) lacks $(field).")
  end
  return value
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
  length(real_rows) == length(imag_rows) ||
    error("$(label) real and imaginary row counts differ.")
  !isempty(real_rows) || error("$(label) must be nonempty.")
  column_count = nothing
  for row_index in eachindex(real_rows)
    real_row = real_rows[row_index]
    imag_row = imag_rows[row_index]
    real_row isa AbstractVector && imag_row isa AbstractVector ||
      error("$(label) rows must be arrays.")
    length(real_row) == length(imag_row) ||
      error("$(label) real and imaginary row widths differ.")
    column_count === nothing && (column_count = length(real_row))
    length(real_row) == column_count || error("$(label) is ragged.")
  end
  length(real_rows) == column_count || error("$(label) must be square.")
  validate_finite_tree(value, label)
  return value
end

function binding_parts(binding, label; expected_types = nothing)
  binding isa AbstractDict || error("$(label) must be an artifact binding.")
  artifact = haskey(binding, "artifact") ? binding["artifact"] : binding
  require_fields(
    artifact,
    [
      "artifact_type", "artifact_id", "schema_version", "run_id", "method", "status",
      "model_snapshot_sha256", "parent_artifacts", "data",
    ],
    "$(label).artifact",
  )
  require_fields(binding, ["path", "sha256"], label)
  artifact_type = String(artifact["artifact_type"])
  artifact_type == String(artifact["schema_version"]) ||
    error("$(label) artifact type and schema version differ.")
  String(artifact["status"]) in ("COMPLETED", "PASS", "AMBIGUOUS", "UNRESOLVED") ||
    error("$(label) must bind a validated terminal artifact.")
  forbidden_source(artifact_type, path = String(binding["path"]), document = artifact) &&
    error("Benchmark or candidate-topology artifacts cannot become numerical-summary parents.")
  any(parent -> forbidden_source(
    String(parent["artifact_type"]); path = String(parent["path"]), document = parent,
  ), get(artifact, "parent_artifacts", Any[])) &&
    error("$(label) has a forbidden artifact in its parent chain.")
  expected_types === nothing || artifact_type in Set(String.(expected_types)) ||
    error("$(label) has unexpected artifact type $(artifact_type).")
  path = String(binding["path"])
  occursin(RUN_PAYLOAD_PATTERN, path) || error(
    "$(label) path is not a canonical run payload path.",
  )
  digest = String(binding["sha256"])
  occursin(r"^[0-9a-f]{64}$", digest) || error("$(label) has an invalid SHA-256.")
  return artifact, path, digest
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

function source_reference(binding, locator, label)
  artifact, path, digest = binding_parts(binding, label)
  pointer = String(locator)
  startswith(pointer, "/") || error("Source locator must be a JSON pointer.")
  return Dict{String, Any}(
    "artifact_type" => String(artifact["artifact_type"]),
    "artifact_id" => String(artifact["artifact_id"]),
    "path" => path,
    "sha256" => digest,
    "source_locator" => pointer,
  )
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

source_key(source) = (
  String(source["artifact_type"]), String(source["artifact_id"]),
  String(source["path"]), String(source["sha256"]), String(source["source_locator"]),
)

function unique_sources(sources)
  by_key = Dict{Tuple{String, String, String, String, String}, Any}()
  for source in sources
    by_key[source_key(source)] = source
  end
  return sort!(collect(values(by_key)); by = source_key)
end

function sourced_value(value, status, sources)
  status_string = String(status)
  status_string in AVAILABILITY_STATUSES || error("Unknown availability status $(status_string).")
  value === nothing || validate_finite_tree(value, "sourced value")
  return Dict{String, Any}(
    "value" => value,
    "status" => status_string,
    "sources" => unique_sources(collect(sources)),
  )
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
  quantities = artifact_data(artifact)["quantities"]
  matches = findall(
    quantity -> String(quantity["quantity_id"]) == String(quantity_id),
    quantities,
  )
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
  declared_id !== nothing || error(
    "Ground-space series does not declare the supplied finite-size scaling artifact.",
  )
  String(declared_id) == String(scaling_artifact["artifact_id"]) || error(
    "Finite-size scaling artifact does not match the ground-space series declaration.",
  )
  expected = parent_reference(scaling_binding, "finite_size_scaling")
  matches = [
    parent for parent in ground_artifact["parent_artifacts"]
    if String(parent["artifact_type"]) == "finite-size-scaling-v1"
  ]
  length(matches) == 1 || error(
    "Ground-space series must bind exactly one finite-size-scaling-v1 direct parent.",
  )
  actual = only(matches)
  all(String(actual[key]) == String(expected[key]) for key in (
    "artifact_type", "artifact_id", "path", "sha256",
  )) || error("Finite-size scaling binding differs from the ground-space direct parent.")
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
        "shape_family_handling" => "UNRESOLVED",
        "degeneracy_sequence" => Any[],
        "ratio_sequence" => Any[],
        "shape_family_series" => Any[],
        "dimension_consistency" => nothing,
        "outcome" => nothing,
        "evidence_grade" => nothing,
        "ratio_trend" => Dict{String, Any}(
          "status" => "INSUFFICIENT_DATA",
          "selected_fit" => nothing,
          "thermodynamic_estimate" => nothing,
          "confidence_interval" => nothing,
          "limitations" => ["ground-space-series-v1 is unavailable"],
          "sources" => Any[],
        ),
        "limitations" => ["ground-space-series-v1 is unavailable"],
        "sources" => Any[],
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
    id = String(point["size_id"])
    haskey(point_by_id, id) && error("Ground-space series repeats size point $(id).")
    point_by_id[id] = (point, index)
  end
  for (index, metric) in enumerate(metrics)
    id = String(metric["size_id"])
    haskey(metric_by_id, id) && error("Ground-space series repeats per-size metric $(id).")
    metric_by_id[id] = (metric, index)
  end
  Set(keys(point_by_id)) == Set(keys(metric_by_id)) ||
    error("Ground-space size points and metric records differ.")

  size_metric = nothing
  shape_family_handling = "SEPARATE_FITS"
  scaling_source = Any[]
  if scaling_binding !== nothing
    scaling_artifact, _, _ = binding_parts(
      scaling_binding, "finite_size_scaling"; expected_types = ["finite-size-scaling-v1"],
    )
    scaling_data = artifact_data(scaling_artifact)
    size_metric = String(scaling_data["size_metric"])
    shape_family_handling = String(scaling_data["shape_family_modeling"])
    push!(scaling_source, source_reference(
      scaling_binding, "/data/size_metric", "finite_size_scaling",
    ))
    push!(scaling_source, source_reference(
      scaling_binding, "/data/shape_family_modeling", "finite_size_scaling",
    ))
  end

  records = Any[]
  for id in sort!(collect(keys(point_by_id)); by = id -> point_sort_key(point_by_id[id][1]))
    point, point_index = point_by_id[id]
    metric, metric_index = metric_by_id[id]
    prefix_point = "/data/size_points/$(point_index - 1)"
    prefix_metric = "/data/per_size_metrics/$(metric_index - 1)"
    geometry_source = source_reference(ground_binding, prefix_point, "ground_space_series")
    q_source = source_reference(
      ground_binding, "$(prefix_metric)/candidate_dimension", "ground_space_series",
    )
    splitting_source = source_reference(
      ground_binding, "$(prefix_metric)/multiplet_width", "ground_space_series",
    )
    gap_source = source_reference(
      ground_binding, "$(prefix_metric)/edge_excitation_gap", "ground_space_series",
    )
    ratio_source = source_reference(
      ground_binding, "$(prefix_metric)/width_to_gap_ratio", "ground_space_series",
    )
    upper_source = source_reference(
      ground_binding, "$(prefix_metric)/width_to_gap_ratio_upper", "ground_space_series",
    )
    splitting_upper_source = source_reference(
      ground_binding, "$(prefix_metric)/multiplet_width_upper", "ground_space_series",
    )
    gap_lower_source = source_reference(
      ground_binding, "$(prefix_metric)/edge_excitation_gap_lower", "ground_space_series",
    )
    q = Int(metric["candidate_dimension"])
    q >= 1 || error("Candidate ground dimension must be positive.")
    splitting = finite_real(metric["multiplet_width"], "multiplet width")
    splitting >= 0 || error("Multiplet width must be nonnegative.")
    gap = finite_real(metric["edge_excitation_gap"], "edge excitation gap")
    excluded = Bool(metric["excluded_state_evidence"])
    source_ratio = get(metric, "width_to_gap_ratio", nothing)
    source_upper = get(metric, "width_to_gap_ratio_upper", nothing)
    splitting_upper = finite_real(metric["multiplet_width_upper"], "multiplet width upper bound")
    gap_lower = finite_real(metric["edge_excitation_gap_lower"], "edge excitation gap lower bound")
    splitting_upper + RATIO_ATOL >= splitting ||
      error("Conservative multiplet-width bound is below the central value for $(id).")
    gap_lower <= gap + RATIO_ATOL ||
      error("Conservative edge-gap lower bound exceeds the central value for $(id).")

    ratio_value = nothing
    ratio_status = "INSUFFICIENT_DATA"
    if q == 1
      ratio_status = "NOT_APPLICABLE"
    elseif !excluded
      ratio_status = "INSUFFICIENT_DATA"
    elseif gap <= 0
      ratio_status = "UNRESOLVED"
    elseif source_ratio === nothing
      ratio_status = "INSUFFICIENT_DATA"
    else
      ratio_value = finite_real(source_ratio, "width-to-gap ratio")
      ratio_value >= 0 || error("Width-to-gap ratio must be nonnegative.")
      replayed = splitting / gap
      isapprox(ratio_value, replayed; rtol = RATIO_RTOL, atol = RATIO_ATOL) ||
        error("Ground-space width-to-gap ratio fails independent replay for $(id).")
      ratio_status = "REPORTED"
    end

    upper_value = nothing
    upper_status = ratio_status
    if q == 1
      upper_status = "NOT_APPLICABLE"
    elseif source_upper !== nothing && excluded && gap_lower > 0
      upper_value = finite_real(source_upper, "conservative width-to-gap upper bound")
      upper_value >= 0 || error("Conservative ratio upper bound must be nonnegative.")
      replayed_upper = splitting_upper / gap_lower
      isapprox(upper_value, replayed_upper; rtol = RATIO_RTOL, atol = RATIO_ATOL) ||
        error("Ground-space conservative ratio bound fails independent replay for $(id).")
      upper_status = "REPORTED"
    elseif excluded && gap_lower <= 0
      upper_status = "UNRESOLVED"
    elseif ratio_status == "REPORTED"
      upper_status = "INSUFFICIENT_DATA"
    end

    sources = unique_sources([
      geometry_source, q_source, splitting_source, gap_source, ratio_source, upper_source,
      splitting_upper_source, gap_lower_source,
    ])
    push!(records, Dict{String, Any}(
      "size_id" => id,
      "L1" => Int(point["L1"]),
      "L2" => Int(point["L2"]),
      "N_sites" => Int(point["N_sites"]),
      "size_metric" => size_metric,
      "size_metric_value" => finite_real(point["size_metric_value"], "size metric value"),
      "shape_family_id" => String(point["shape_family_id"]),
      "degeneracy" => sourced_value(q, "REPORTED", [q_source]),
      "splitting" => sourced_value(splitting, "REPORTED", [splitting_source]),
      "gap" => sourced_value(gap, excluded ? "REPORTED" : "INSUFFICIENT_DATA", [gap_source]),
      "splitting_to_gap_ratio" => sourced_value(
        ratio_value, ratio_status, [ratio_source, splitting_source, gap_source, q_source],
      ),
      "splitting_to_gap_ratio_upper" => sourced_value(
        upper_value, upper_status,
        [upper_source, splitting_upper_source, gap_lower_source, q_source],
      ),
      "ratio_status" => ratio_status,
      "source_artifacts" => sources,
    ))
  end

  ratio_quantity, ratio_quantity_index = scaling_quantity(scaling_binding, "width_to_gap_ratio")
  trend_status = ratio_quantity === nothing ? "INSUFFICIENT_DATA" :
    String(ratio_quantity["extrapolation_status"])
  allowed_fit = trend_status in ("QUANTITATIVE", "LOW_CONFIDENCE", "MODEL_DEPENDENT")
  trend_sources = Any[]
  trend_limitations = String[]
  selected_fit = nothing
  thermodynamic_estimate = nothing
  confidence_interval = nothing
  model_spread = nothing
  bootstrap_or_resampling = nothing
  leave_one_out = nothing
  if ratio_quantity === nothing
    push!(trend_limitations, "validated width_to_gap_ratio finite-size analysis is unavailable")
  else
    prefix = "/data/quantities/$(ratio_quantity_index - 1)"
    push!(trend_sources, source_reference(scaling_binding, prefix, "finite_size_scaling"))
    append!(trend_limitations, String.(get(ratio_quantity, "limitations", Any[])))
    if allowed_fit
      selected_fit = get(ratio_quantity, "selected_fit", nothing)
      thermodynamic_estimate = get(ratio_quantity, "thermodynamic_estimate", nothing)
      confidence_interval = get(ratio_quantity, "confidence_interval", nothing)
      model_spread = get(ratio_quantity, "model_spread", nothing)
      bootstrap_or_resampling = get(ratio_quantity, "bootstrap_or_resampling", nothing)
      leave_one_out = get(ratio_quantity, "leave_one_out", nothing)
      thermodynamic_estimate === nothing || finite_real(
        thermodynamic_estimate, "thermodynamic ratio estimate",
      )
      confidence_interval === nothing || validate_finite_tree(
        confidence_interval, "thermodynamic ratio confidence interval",
      )
      model_spread === nothing || finite_real(model_spread, "finite-size model spread")
      leave_one_out === nothing || validate_finite_tree(leave_one_out, "leave-one-out record")
    end
  end

  degeneracy_sequence = Any[]
  ratio_sequence = Any[]
  for record in records
    push!(degeneracy_sequence, Dict{String, Any}(
      "size_id" => record["size_id"],
      "shape_family_id" => record["shape_family_id"],
      "size_metric_value" => record["size_metric_value"],
      "degeneracy" => record["degeneracy"],
    ))
    push!(ratio_sequence, Dict{String, Any}(
      "size_id" => record["size_id"],
      "shape_family_id" => record["shape_family_id"],
      "size_metric_value" => record["size_metric_value"],
      "ratio" => record["splitting_to_gap_ratio"],
      "conservative_upper_bound" => record["splitting_to_gap_ratio_upper"],
    ))
  end

  shape_family_series = Any[]
  for family_id in sort!(unique(String(record["shape_family_id"]) for record in records))
    family_degeneracy = [
      item for item in degeneracy_sequence if String(item["shape_family_id"]) == family_id
    ]
    family_ratios = [
      item for item in ratio_sequence if String(item["shape_family_id"]) == family_id
    ]
    push!(shape_family_series, Dict{String, Any}(
      "shape_family_id" => family_id,
      "degeneracy_sequence" => family_degeneracy,
      "ratio_sequence" => family_ratios,
    ))
  end

  comparable_size_dependence = if shape_family_handling == "JOINT_EXPLICIT_MODEL"
    length(records) >= 2
  else
    any(series -> length(series["degeneracy_sequence"]) >= 2, shape_family_series)
  end
  size_dependence_status = comparable_size_dependence ? "AVAILABLE" : "INSUFFICIENT_DATA"
  limitations = String[]
  size_metric === nothing && push!(limitations, "size metric identity is unavailable without finite-size-scaling-v1")
  !comparable_size_dependence && push!(
    limitations,
    length(records) < 2 ?
      "cross-size dependence requires at least two sizes" :
      "cross-size dependence requires two compatible sizes in one shape family or a joint explicit model",
  )
  ratio_quantity === nothing && push!(limitations, "ratio extrapolation is unavailable")
  all_ratio_complete = all(
    record -> record["ratio_status"] in ("REPORTED", "NOT_APPLICABLE"), records,
  )
  section_status = isempty(records) ? "UNAVAILABLE" :
    (size_dependence_status == "AVAILABLE" && all_ratio_complete ? "COMPLETE" : "PARTIAL")
  section_status in SECTION_STATUSES || error("Invalid ground section status.")

  source_root = source_reference(ground_binding, "/data", "ground_space_series")
  return Dict{String, Any}(
    "status" => section_status,
    "per_size" => records,
    "size_dependence" => Dict{String, Any}(
      "status" => size_dependence_status,
      "size_metric" => size_metric,
      "shape_family_handling" => shape_family_handling,
      "degeneracy_sequence" => degeneracy_sequence,
      "ratio_sequence" => ratio_sequence,
      "shape_family_series" => shape_family_series,
      "dimension_consistency" => String(data["dimension_consistency"]),
      "outcome" => String(data["outcome"]),
      "evidence_grade" => String(data["evidence_grade"]),
      "ratio_trend" => Dict{String, Any}(
        "status" => trend_status,
        "selected_fit" => selected_fit,
        "thermodynamic_estimate" => thermodynamic_estimate,
        "confidence_interval" => confidence_interval,
        "model_spread" => model_spread,
        "bootstrap_or_resampling" => bootstrap_or_resampling,
        "leave_one_out" => leave_one_out,
        "limitations" => sort!(unique(trend_limitations)),
        "sources" => unique_sources(trend_sources),
      ),
      "limitations" => sort!(unique(limitations)),
      "sources" => unique_sources(vcat([source_root], scaling_source)),
    ),
  )
end

function binding_size_id(binding, label)
  haskey(binding, "size_id") || error("$(label) requires an explicit size_id binding.")
  id = String(binding["size_id"])
  isempty(id) && error("$(label) size_id must be nonempty.")
  return id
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
    if haskey(ground_context, size_id)
      expected = ground_context[size_id]
      context == expected || error("$(label) size metadata disagrees with ground-space-series-v1.")
    end
  elseif haskey(ground_context, size_id)
    context = ground_context[size_id]
  else
    error("$(label) requires shape_family_id, size_metric_value, and N_sites.")
  end
  if haskey(contexts, size_id)
    contexts[size_id] == context || error("Conflicting physical size metadata for $(size_id).")
  else
    contexts[size_id] = context
  end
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
    ground_id = String(point["ground_space_artifact_id"])
    haskey(result, size_id) && error("Ground-space series repeats size $(size_id).")
    result[size_id] = ground_id
  end
  return result
end

function validate_modular_size_binding(binding, artifact, expected_ground_id, label)
  ground_id = if expected_ground_id === nothing
    haskey(binding, "ground_space_artifact_id") ||
      error("$(label) requires ground_space_artifact_id when no ground-space series maps its size.")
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
    String(common["artifact_type"]) == "ground-space-v1" ||
      error("$(label) common ground space has the wrong artifact type.")
    String(common["artifact_id"]) == ground_id ||
      error("$(label) common ground space disagrees with its size binding.")
    direct_matches = [
      parent for parent in artifact["parent_artifacts"]
      if String(parent["artifact_id"]) == ground_id
    ]
    length(direct_matches) == 1 || error("$(label) must bind its common ground space directly.")
    direct = only(direct_matches)
    all(String(direct[key]) == String(common[key]) for key in (
      "artifact_type", "artifact_id", "path", "sha256",
    )) || error("$(label) common ground-space reference differs from its direct parent.")
  elseif artifact_type in ("modular-s-v1", "modular-t-v1")
    direct_matches = [
      parent for parent in artifact["parent_artifacts"]
      if String(parent["artifact_type"]) == "ground-space-v1"
    ]
    length(direct_matches) == 1 ||
      error("$(label) must have exactly one direct ground-space-v1 parent.")
    String(only(direct_matches)["artifact_id"]) == ground_id ||
      error("$(label) ground-space parent disagrees with its size binding.")
  end
  return ground_id
end

function validate_modular_route_binding(binding, artifact, ground_binding, label)
  ground_binding === nothing && error(
    "$(label) requires a ground-space-series-v1 campaign parent.",
  )
  expected = parent_reference(ground_binding, "ground_space_series")
  matches = [
    parent for parent in artifact["parent_artifacts"]
    if String(parent["artifact_type"]) == "ground-space-series-v1"
  ]
  length(matches) == 1 || error(
    "$(label) must have exactly one direct ground-space-series-v1 parent.",
  )
  parent_identity(only(matches)) == parent_identity(expected) || error(
    "$(label) ground-space-series parent differs from the selected campaign input.",
  )
  return nothing
end

function validate_cross_modality_compatibility(
  validation_binding, modular_series_binding, s_bindings, t_bindings,
)
  validation_binding === nothing && error(
    "Combined Modular S/T inputs require a validation-report-v1 compatibility receipt.",
  )
  modular_series_binding === nothing && error(
    "Combined Modular S/T inputs require modular-data-series-v1.",
  )
  validation_artifact, _, _ = binding_parts(
    validation_binding, "evidence_validation"; expected_types = ["validation-report-v1"],
  )
  validation_data = artifact_data(validation_artifact)
  String(validation_data["outcome"]) == "PASS" || error(
    "Combined Modular S/T compatibility requires a passing validation report.",
  )
  matches = [
    check for check in validation_data["checks"]
    if String(check["check_id"]) == "modular_s_t_basis_compatibility_v1"
  ]
  length(matches) == 1 || error(
    "Combined Modular S/T inputs require exactly one versioned basis-compatibility check.",
  )
  check = only(matches)
  String(check["status"]) == "PASS" || error(
    "The Modular S/T basis-compatibility check did not pass.",
  )
  observed = get(check, "observed", nothing)
  require_fields(observed, [
    "basis_contract", "series_artifact_id", "s_artifact_ids", "t_artifact_ids",
    "per_size_records",
  ], "Modular S/T basis-compatibility observation")
  String(observed["basis_contract"]) ==
    "shared_anyon_labeling_and_single_global_t_phase_v1" || error(
      "The Modular S/T basis-compatibility contract is unsupported.",
    )
  series_artifact, _, _ = binding_parts(
    modular_series_binding, "modular_data_series";
    expected_types = ["modular-data-series-v1"],
  )
  String(observed["series_artifact_id"]) == String(series_artifact["artifact_id"]) ||
    error("The basis-compatibility check binds a different Modular series.")
  expected_s_ids = sort!(String[
    String(binding["artifact"]["artifact_id"]) for binding in s_bindings
  ])
  expected_t_ids = sort!(String[
    String(binding["artifact"]["artifact_id"]) for binding in t_bindings
  ])
  sort!(series_string_vector(
    observed["s_artifact_ids"], "compatibility S artifact IDs",
  )) == expected_s_ids || error("The basis-compatibility check binds different S parents.")
  sort!(series_string_vector(
    observed["t_artifact_ids"], "compatibility T artifact IDs",
  )) == expected_t_ids || error("The basis-compatibility check binds different T parents.")
  expected_records = Any[]
  for record in artifact_data(series_artifact)["per_size_records"]
    isempty(record["s_record_ids"]) && continue
    isempty(record["t_candidate_ids"]) && continue
    push!(expected_records, Dict{String, Any}(
      "size_id" => String(record["size_id"]),
      "s_record_ids" => sort!(String.(record["s_record_ids"])),
      "t_candidate_ids" => sort!(String.(record["t_candidate_ids"])),
      "t_candidate_records" => series_t_candidate_records(
        record["t_candidate_records"], "series compatibility T candidates",
      ),
    ))
  end
  sort!(expected_records; by = record -> String(record["size_id"]))
  recorded_records = Any[]
  for record in observed["per_size_records"]
    require_fields(
      record, [
        "size_id", "s_record_ids", "t_candidate_ids", "t_candidate_records",
      ],
      "Modular S/T compatibility per-size record",
    )
    push!(recorded_records, Dict{String, Any}(
      "size_id" => String(record["size_id"]),
      "s_record_ids" => sort!(series_string_vector(
        record["s_record_ids"], "compatibility S record IDs",
      )),
      "t_candidate_ids" => sort!(series_string_vector(
        record["t_candidate_ids"], "compatibility T candidate IDs",
      )),
      "t_candidate_records" => series_t_candidate_records(
        record["t_candidate_records"], "compatibility T candidate records",
      ),
    ))
  end
  sort!(recorded_records; by = record -> String(record["size_id"]))
  recorded_records == expected_records && !isempty(expected_records) || error(
    "The basis-compatibility per-size ledger does not replay from the Modular series.",
  )
  return true
end

function validate_route_modalities(
  route_binding, s_bindings, t_bindings, modular_series_binding, validation_binding,
)
  if !isempty(s_bindings) && !isempty(t_bindings)
    validate_cross_modality_compatibility(
      validation_binding, modular_series_binding, s_bindings, t_bindings,
    )
    return nothing
  end
  route_binding === nothing && return nothing
  artifact, _, _ = binding_parts(
    route_binding, "modular_route"; expected_types = ["modular-route-v1"],
  )
  data = artifact_data(artifact)
  expected = Set(String.(data["expected_outputs"]))
  route = String(data["route"])
  if String(data["outcome"]) != "SELECTED"
    isempty(s_bindings) && isempty(t_bindings) || error(
      "An unresolved Modular route cannot authorize S or T summary parents.",
    )
    return nothing
  end
  s_authorized = route in (
    "ORDER_4_MODULAR_S", "TWO_CUT_MODULAR_S", "THREE_CUT_MODULAR_S",
  )
  t_authorized = route == "ORDER_6_MAPPING_CLASS_COMPOSITE"
  !isempty(s_bindings) && (!s_authorized || !("modular-s-v1" in expected)) && error(
    "The selected Modular route does not authorize a Modular S parent.",
  )
  !isempty(t_bindings) && (!t_authorized || !("modular-t-v1" in expected)) && error(
    "The selected Modular route does not authorize a Modular T parent.",
  )
  return nothing
end

function route_applicability(route_binding)
  route_binding === nothing && return (
    route = nothing, source = nothing, s_missing = "INSUFFICIENT_DATA",
    t_missing = "INSUFFICIENT_DATA", fusion_missing = "INSUFFICIENT_DATA",
  )
  artifact, _, _ = binding_parts(
    route_binding, "modular_route"; expected_types = ["modular-route-v1"],
  )
  data = artifact_data(artifact)
  route = String(data["route"])
  outcome = String(data["outcome"])
  source = source_reference(route_binding, "/data/route", "modular_route")
  outcome == "SELECTED" || return (
    route = route, source = source, s_missing = "UNRESOLVED",
    t_missing = "UNRESOLVED", fusion_missing = "UNRESOLVED",
  )
  if route in ("ORDER_4_MODULAR_S", "TWO_CUT_MODULAR_S", "THREE_CUT_MODULAR_S")
    return (
      route = route, source = source, s_missing = "INSUFFICIENT_DATA",
      t_missing = "NOT_APPLICABLE", fusion_missing = "INSUFFICIENT_DATA",
    )
  elseif route == "ORDER_6_MAPPING_CLASS_COMPOSITE"
    return (
      route = route, source = source, s_missing = "NOT_APPLICABLE",
      t_missing = "INSUFFICIENT_DATA", fusion_missing = "NOT_APPLICABLE",
    )
  elseif route == "MAPPING_CLASS_WITHOUT_MES"
    return (
      route = route, source = source, s_missing = "UNRESOLVED",
      t_missing = "UNRESOLVED", fusion_missing = "UNRESOLVED",
    )
  end
  return (
    route = route, source = source, s_missing = "UNRESOLVED",
    t_missing = "UNRESOLVED", fusion_missing = "UNRESOLVED",
  )
end

function matching_quality_evaluation(data)
  matches = [
    evaluation for evaluation in get(data, "quality_evaluations", Any[])
    if String(evaluation["matrix_role"]) == "blind_convention_aligned"
  ]
  length(matches) == 1 || error("modular-s-v2 must contain one blind-aligned quality evaluation.")
  return only(matches)
end

function project_s_for_size(bindings, size_id; missing_status = "INSUFFICIENT_DATA")
  isempty(bindings) && return Dict{String, Any}(
    "status" => String(missing_status), "branches" => Any[],
    "diagnostic_only_branches" => Any[],
  )
  v2 = Any[]
  v1 = Any[]
  for (index, binding) in enumerate(bindings)
    artifact, _, _ = binding_parts(
      binding, "modular_s[$(index)]"; expected_types = ["modular-s-v1", "modular-s-v2"],
    )
    String(artifact["artifact_type"]) == "modular-s-v2" ? push!(v2, (binding, artifact, index)) :
      push!(v1, (binding, artifact, index))
  end
  selected = isempty(v2) ? v1 : v2
  branches = Any[]
  diagnostic = Any[]
  ambiguous = false
  for (binding, artifact, index) in selected
    data = artifact_data(artifact)
    if String(artifact["artifact_type"]) == "modular-s-v2"
      pair = data["branch_pair"]
      matrix_record = data["matrix_records"]["blind_convention_aligned"]
      evaluation = matching_quality_evaluation(data)
      validate_complex_matrix(matrix_record["matrix"], "modular_s[$(index)] blind matrix")
      replay_pass = String(matrix_record["transformation_replay_status"]) == "PASS" &&
        String(data["blind_alignment_receipt"]["alignment_replay_status"]) == "PASS"
      blind_valid = String(pair["pairing_status"]) == "BLIND_VALID" && replay_pass
      quality_pass = String(evaluation["status"]) == "PASS" &&
        String(data["quality_status"]) in ("PASS", "AMBIGUOUS")
      branch = Dict{String, Any}(
        "source_version" => "modular-s-v2",
        "branch_pair_id" => String(pair["branch_pair_id"]),
        "matrix_role" => "blind_convention_aligned",
        "matrix" => matrix_record["matrix"],
        "quality_status" => String(data["quality_status"]),
        "quality_evaluation" => evaluation,
        "quality_source" => source_reference(
          binding,
          "/data/quality_evaluations/$(findfirst(==(evaluation), data["quality_evaluations"]) - 1)",
          "modular_s[$(index)]",
        ),
        "alignment_receipt" => source_reference(
          binding, "/data/blind_alignment_receipt", "modular_s[$(index)]",
        ),
        "source" => source_reference(
          binding, "/data/matrix_records/blind_convention_aligned/matrix", "modular_s[$(index)]",
        ),
      )
      if blind_valid && quality_pass
        push!(branches, branch)
        ambiguous |= String(data["blind_alignment_receipt"]["status"]) == "AMBIGUOUS"
      else
        branch["quality_status"] = "DIAGNOSTIC_ONLY"
        push!(diagnostic, branch)
      end
    else
      validate_complex_matrix(data["result_matrix"], "modular_s[$(index)] result matrix")
      branch = Dict{String, Any}(
        "source_version" => "modular-s-v1",
        "branch_pair_id" => String(artifact["artifact_id"]),
        "matrix_role" => "legacy_result_matrix",
        "matrix" => data["result_matrix"],
        "quality_status" => String(data["quality_status"]),
        "quality_evaluation" => Dict{String, Any}(
          "status" => String(data["quality_status"]),
          "gauge_record" => data["gauge_record"],
        ),
        "quality_source" => source_reference(
          binding, "/data/quality_status", "modular_s[$(index)]",
        ),
        "alignment_receipt" => source_reference(
          binding, "/data/gauge_record", "modular_s[$(index)]",
        ),
        "source" => source_reference(
          binding, "/data/result_matrix", "modular_s[$(index)]",
        ),
      )
      if String(data["quality_status"]) in ("PASS", "AMBIGUOUS")
        push!(branches, branch)
        ambiguous |= String(data["quality_status"]) == "AMBIGUOUS"
      else
        push!(diagnostic, branch)
      end
    end
  end
  sort!(branches; by = branch -> String(branch["branch_pair_id"]))
  sort!(diagnostic; by = branch -> String(branch["branch_pair_id"]))
  status = if length(branches) > 1 || ambiguous
    "AMBIGUOUS"
  elseif length(branches) == 1
    "AVAILABLE"
  elseif !isempty(diagnostic)
    "DIAGNOSTIC_ONLY"
  else
    "UNRESOLVED"
  end
  return Dict{String, Any}(
    "status" => status,
    "branches" => branches,
    "diagnostic_only_branches" => diagnostic,
  )
end

function project_t_for_size(bindings; missing_status = "INSUFFICIENT_DATA")
  isempty(bindings) && return Dict{String, Any}(
    "status" => String(missing_status), "outcome" => "UNRESOLVED", "candidates" => Any[],
  )
  candidates = Any[]
  outcomes = String[]
  for (index, binding) in enumerate(bindings)
    artifact, _, _ = binding_parts(
      binding, "modular_t[$(index)]"; expected_types = ["modular-t-v1"],
    )
    data = artifact_data(artifact)
    outcome = String(data["outcome"])
    push!(outcomes, outcome)
    for (candidate_index, candidate) in enumerate(get(data, "admissible_candidates", Any[]))
      validate_complex_matrix(candidate["matrix"], "modular_t[$(index)] candidate matrix")
      push!(candidates, Dict{String, Any}(
        "candidate_id" => String(candidate["candidate_id"]),
        "matrix" => candidate["matrix"],
        "vacuum_label_status" => String(candidate["vacuum_label_status"]),
        "common_phase_status" => String(data["common_phase_status"]),
        "common_phase_source" => source_reference(
          binding, "/data/common_phase_status", "modular_t[$(index)]",
        ),
        "source" => source_reference(
          binding,
          "/data/admissible_candidates/$(candidate_index - 1)",
          "modular_t[$(index)]",
        ),
      ))
    end
  end
  sort!(candidates; by = candidate -> (String(candidate["candidate_id"]), source_key(candidate["source"])))
  unique_outcomes = unique(outcomes)
  outcome = length(unique_outcomes) == 1 ? only(unique_outcomes) : "AMBIGUOUS"
  # A unique result is an artifact-level statement.  Two distinct artifacts or
  # two retained candidates cannot be promoted to one unique aggregate result.
  if outcome == "UNIQUELY_IDENTIFIED" && (length(bindings) != 1 || length(candidates) != 1)
    outcome = "AMBIGUOUS"
  end
  if outcome == "UNIQUELY_IDENTIFIED" && length(candidates) == 1
    candidate = only(candidates)
    if String(candidate["vacuum_label_status"]) != "IDENTIFIED" ||
        String(candidate["common_phase_status"]) != "IDENTIFIED"
      outcome = "UNRESOLVED"
    end
  end
  status = if isempty(candidates)
    "UNRESOLVED"
  elseif outcome == "UNIQUELY_IDENTIFIED" && length(candidates) == 1
    "AVAILABLE"
  elseif outcome == "AMBIGUOUS" || length(candidates) > 1
    "AMBIGUOUS"
  else
    "UNRESOLVED"
  end
  return Dict{String, Any}(
    "status" => status,
    "outcome" => outcome,
    "candidates" => candidates,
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
  error("Unsupported fusion quality operator $(operator).")
end

function fusion_branch_primary(branch)
  String(branch["branch_status"]) == "SURVIVES" || return false
  String(branch["evaluated_matrix_role"]) == "blind_convention_aligned" || return false
  finite_real(branch["denominator_minimum"], "fusion denominator minimum") >
    finite_real(branch["denominator_safety_threshold"], "fusion denominator threshold") || return false
  branch["identity_object"] === nothing && return false
  String(branch["associativity_status"]) == "PASS" || return false
  String(branch["conjugation_consistency_status"]) == "PASS" || return false
  String(branch["commutativity_status"]) == "PASS" || return false
  metrics = branch["finite_size_quality_grade"]["evaluated_metrics"]
  !isempty(metrics) && all(metric_replays, metrics) || return false
  metrics_by_id = Dict{String, Any}()
  for metric in metrics
    metric_id = String(metric["metric_id"])
    haskey(metrics_by_id, metric_id) && return false
    metrics_by_id[metric_id] = metric
  end
  required_metrics = (
    "modular_s.verlinde_integer_error" => "nearest_integer_error",
    "modular_s.verlinde_imaginary_residual" => "imaginary_residual",
    "modular_s.verlinde_negative_leakage" => "negative_leakage",
  )
  for (metric_id, branch_field) in required_metrics
    haskey(metrics_by_id, metric_id) || return false
    metric = metrics_by_id[metric_id]
    observed = finite_real(metric["observed"], "$(metric_id) observed value")
    branch_value = finite_real(branch[branch_field], "$(branch_field)")
    isapprox(observed, branch_value; rtol = RATIO_RTOL, atol = RATIO_ATOL) || return false
  end
  branch["fusion_ring_isomorphism_class"] === nothing && return false
  return true
end

function projected_fusion_branch(binding, branch, branch_index, label)
  validate_finite_tree(branch["rounded_fusion_table"], "rounded fusion table")
  return Dict{String, Any}(
    "branch_id" => String(branch["branch_id"]),
    "matrix_role" => String(branch["evaluated_matrix_role"]),
    "vacuum_index" => Int(branch["vacuum_index"]),
    "identity_object" => branch["identity_object"],
    "rounded_fusion_table" => branch["rounded_fusion_table"],
    "conjugation_map" => branch["conjugation_map"],
    "fusion_ring_isomorphism_class" => branch["fusion_ring_isomorphism_class"],
    "finite_size_quality_grade" => branch["finite_size_quality_grade"],
    "validation_metrics" => Dict{String, Any}(
      "denominator_minimum" => branch["denominator_minimum"],
      "denominator_safety_threshold" => branch["denominator_safety_threshold"],
      "nearest_integer_error" => branch["nearest_integer_error"],
      "imaginary_residual" => branch["imaginary_residual"],
      "negative_leakage" => branch["negative_leakage"],
      "associativity_status" => branch["associativity_status"],
      "commutativity_status" => branch["commutativity_status"],
      "conjugation_consistency_status" => branch["conjugation_consistency_status"],
    ),
    "source" => source_reference(
      binding, "/data/verlinde_branches/$(branch_index - 1)", label,
    ),
  )
end

function project_fusion_for_size(bindings; missing_status = "INSUFFICIENT_DATA")
  v2_bindings = Any[]
  for (index, binding) in enumerate(bindings)
    artifact, _, _ = binding_parts(
      binding, "modular_s[$(index)]"; expected_types = ["modular-s-v1", "modular-s-v2"],
    )
    String(artifact["artifact_type"]) == "modular-s-v2" && push!(v2_bindings, (binding, artifact, index))
  end
  isempty(v2_bindings) && return Dict{String, Any}(
    "status" => isempty(bindings) ? String(missing_status) : "NOT_APPLICABLE",
    "isomorphism_classes" => Any[], "branches" => Any[], "diagnostic_only_branches" => Any[],
  )
  primary = Any[]
  diagnostic = Any[]
  unresolved_survivor = false
  for (binding, artifact, index) in v2_bindings
    for (branch_index, branch) in enumerate(get(artifact_data(artifact), "verlinde_branches", Any[]))
      projected = projected_fusion_branch(binding, branch, branch_index, "modular_s[$(index)]")
      if fusion_branch_primary(branch)
        push!(primary, projected)
      elseif String(branch["branch_status"]) == "SURVIVES" &&
          String(branch["evaluated_matrix_role"]) in ("lowdin_conditioned", "polar_unitary")
        push!(diagnostic, projected)
      elseif String(branch["branch_status"]) == "SURVIVES"
        unresolved_survivor = true
      end
    end
  end
  sort!(primary; by = branch -> String(branch["branch_id"]))
  sort!(diagnostic; by = branch -> String(branch["branch_id"]))
  classes = sort!(unique(String(branch["fusion_ring_isomorphism_class"]) for branch in primary))
  status = if length(classes) == 1
    "AVAILABLE"
  elseif length(classes) > 1
    "AMBIGUOUS"
  elseif !isempty(diagnostic)
    "DIAGNOSTIC_ONLY"
  elseif unresolved_survivor
    "UNRESOLVED"
  else
    "UNAVAILABLE"
  end
  return Dict{String, Any}(
    "status" => status,
    "isomorphism_classes" => classes,
    "branches" => primary,
    "diagnostic_only_branches" => diagnostic,
  )
end

function modular_series_projection(series_binding)
  if series_binding === nothing
    return Dict{String, Any}(
      "status" => "INSUFFICIENT_DATA",
      "outcome" => "INSUFFICIENT_DATA",
      "size_metric" => nothing,
      "shape_family_handling" => "UNRESOLVED",
      "s_comparisons" => Any[],
      "t_comparisons" => Any[],
      "t_unresolved_pairs" => Any[],
      "t_tie_tolerance" => nothing,
      "fusion_comparisons" => Any[],
      "limitations" => ["modular-data-series-v1 is unavailable"],
      "source" => nothing,
    )
  end
  artifact, _, _ = binding_parts(
    series_binding, "modular_data_series"; expected_types = ["modular-data-series-v1"],
  )
  data = artifact_data(artifact)
  validate_finite_tree(data, "modular-data series")
  outcome = String(data["outcome"])
  status = outcome == "STABLE" ? "AVAILABLE" :
    outcome == "AMBIGUOUS" ? "AMBIGUOUS" :
    outcome == "INSUFFICIENT_DATA" ? "INSUFFICIENT_DATA" : "UNRESOLVED"
  return Dict{String, Any}(
    "status" => status,
    "outcome" => outcome,
    "size_metric" => data["size_metric"],
    "shape_family_handling" => data["shape_family_handling"],
    "s_comparisons" => data["s_comparisons"],
    "t_comparisons" => data["t_comparisons"],
    "t_unresolved_pairs" => data["t_unresolved_pairs"],
    "t_tie_tolerance" => data["t_tie_tolerance"],
    "fusion_comparisons" => data["fusion_comparisons"],
    "limitations" => String.(get(data, "limitations", Any[])),
    "source" => source_reference(series_binding, "/data", "modular_data_series"),
  )
end

parent_identity(reference) = (
  String(reference["artifact_type"]), String(reference["artifact_id"]),
  String(reference["path"]), String(reference["sha256"]),
)

function project_validation_gate(validation_binding, scientific_bindings)
  if validation_binding === nothing
    isempty(scientific_bindings) || error(
      "Scientific summary inputs require a covering validation-report-v1 artifact.",
    )
    return Dict{String, Any}(
      "status" => "INSUFFICIENT_DATA",
      "outcome" => nothing,
      "cross_file_checks_passed" => nothing,
      "source" => nothing,
    )
  end
  artifact, _, _ = binding_parts(
    validation_binding, "evidence_validation"; expected_types = ["validation-report-v1"],
  )
  data = artifact_data(artifact)
  require_fields(data, ["outcome", "checks", "cross_file_checks_passed"], "validation report")
  Bool(data["cross_file_checks_passed"]) ||
    error("Evidence validation did not pass its cross-file checks.")
  String(data["outcome"]) == "PASS" || error(
    "Evidence validation must have outcome PASS before scientific values are projected.",
  )
  all(check -> String(check["status"]) in ("PASS", "NOT_APPLICABLE"), data["checks"]) ||
    error("Evidence validation contains a failed or unresolved check.")
  required = Set(
    parent_identity(parent_reference(binding, label))
    for (binding, label) in scientific_bindings
  )
  validated = Set(parent_identity(parent) for parent in artifact["parent_artifacts"])
  issubset(required, validated) || error(
    "Evidence validation does not cover every selected scientific summary parent.",
  )
  return Dict{String, Any}(
    "status" => "AVAILABLE",
    "outcome" => String(data["outcome"]),
    "cross_file_checks_passed" => true,
    "source" => source_reference(validation_binding, "/data", "evidence_validation"),
  )
end

function series_string_vector(value, label; unique_entries = true)
  value isa AbstractVector || error("$(label) must be an array.")
  result = String.(value)
  any(isempty, result) && error("$(label) contains an empty identifier.")
  unique_entries && length(result) != length(unique(result)) &&
    error("$(label) contains duplicates.")
  return result
end

const SERIES_S_ROLE_ORDER = Dict(
  "blind_convention_aligned" => 1,
  "raw_overlap" => 2,
  "lowdin_conditioned" => 3,
  "polar_unitary" => 4,
)

function series_t_candidate_records(value, label)
  value isa AbstractVector || error("$(label) must be an array.")
  result = Any[]
  seen = Set{String}()
  for record in value
    require_fields(record, [
      "candidate_id", "shared_anyon_permutation", "comparison_mode",
      "alignment_contract", "alignment_receipt_id",
    ], label)
    candidate_id = String(record["candidate_id"])
    isempty(candidate_id) && error("$(label) contains an empty candidate ID.")
    candidate_id in seen && error("$(label) repeats candidate $(candidate_id).")
    push!(seen, candidate_id)
    permutation = record["shared_anyon_permutation"]
    permutation isa AbstractVector && !isempty(permutation) || error(
      "$(label) candidate $(candidate_id) lacks a shared anyon permutation.",
    )
    all(value -> value isa Integer && !(value isa Bool), permutation) || error(
      "$(label) candidate $(candidate_id) permutation must contain integers.",
    )
    normalized_permutation = Int.(permutation)
    sort(normalized_permutation) == collect(1:length(normalized_permutation)) || error(
      "$(label) candidate $(candidate_id) permutation is invalid.",
    )
    mode = String(record["comparison_mode"])
    mode in ("DIRECT", "PROJECTIVE") || error(
      "$(label) candidate $(candidate_id) comparison mode is unsupported.",
    )
    String(record["alignment_contract"]) == "shared_anyon_labeling_v1" || error(
      "$(label) candidate $(candidate_id) alignment contract is unsupported.",
    )
    receipt_id = String(record["alignment_receipt_id"])
    isempty(receipt_id) && error(
      "$(label) candidate $(candidate_id) alignment receipt ID is empty.",
    )
    push!(result, Dict{String, Any}(
      "candidate_id" => candidate_id,
      "shared_anyon_permutation" => normalized_permutation,
      "comparison_mode" => mode,
      "alignment_contract" => "shared_anyon_labeling_v1",
      "alignment_receipt_id" => receipt_id,
    ))
  end
  sort!(result; by = record -> (
    String(record["comparison_mode"]),
    Tuple(Int.(record["shared_anyon_permutation"])),
    String(record["candidate_id"]),
  ))
  return result
end

function series_phase(value, label)
  require_fields(value, ["real", "imag"], label)
  return (
    Float64(finite_real(value["real"], "$(label).real")),
    Float64(finite_real(value["imag"], "$(label).imag")),
  )
end

function validate_modular_series_semantics(data, records, record_by_id)
  String(data["shape_family_handling"]) == "SEPARATE_COMPARISONS" || error(
    "Modular data series must keep shape families in separate comparisons.",
  )
  isempty(String(data["size_metric"])) && error("Modular series size metric is empty.")
  tolerance = Float64(finite_real(data["t_tie_tolerance"], "Modular T tie tolerance"))
  tolerance >= 0 || error("Modular T tie tolerance must be nonnegative.")

  rank = Dict{String, Int}()
  s_entries = Dict{String, Vector{Tuple{String, String}}}()
  t_candidates = Dict{String, Set{String}}()
  t_candidate_metadata = Dict{String, Dict{String, Any}}()
  fusion_classes = Dict{String, Set{String}}()
  physical_keys = Tuple{String, Float64, Int, String}[]
  for (index, record) in enumerate(records)
    size_id = String(record["size_id"])
    rank[size_id] = index
    push!(physical_keys, (
      String(record["shape_family_id"]),
      Float64(record["size_metric_value"]),
      Int(record["N_sites"]),
      size_id,
    ))

    roles = series_string_vector(
      record["s_matrix_roles"], "S matrix roles for $(size_id)";
      unique_entries = false,
    )
    record_ids = series_string_vector(record["s_record_ids"], "S record IDs for $(size_id)")
    length(roles) == length(record_ids) || error(
      "Modular series S roles and record IDs differ in length for $(size_id).",
    )
    all(role -> haskey(SERIES_S_ROLE_ORDER, role), roles) || error(
      "Modular series contains an unsupported S matrix role.",
    )
    entries = collect(zip(roles, record_ids))
    entries == sort(entries; by = entry -> (
      SERIES_S_ROLE_ORDER[entry[1]], entry[2],
    )) || error("Modular series S records are not deterministically ordered.")
    length(entries) == length(unique(entries)) || error(
      "Modular series repeats an S role/record identity.",
    )
    role_counts = Dict{String, Int}()
    for role in roles
      role_counts[role] = get(role_counts, role, 0) + 1
    end
    expected_s_status = isempty(roles) ? "INSUFFICIENT_DATA" :
      any(>(1), values(role_counts)) ? "AMBIGUOUS" : "AVAILABLE"
    String(record["s_status"]) == expected_s_status || error(
      "Modular series S status does not replay from its per-size records.",
    )
    s_entries[size_id] = entries

    candidate_ids = series_string_vector(
      record["t_candidate_ids"], "T candidate IDs for $(size_id)",
    )
    expected_t_status = isempty(candidate_ids) ? "INSUFFICIENT_DATA" :
      length(candidate_ids) == 1 ? "AVAILABLE" : "AMBIGUOUS"
    String(record["t_status"]) == expected_t_status || error(
      "Modular series T status does not replay from its per-size records.",
    )
    t_candidates[size_id] = Set(candidate_ids)
    candidate_records = series_t_candidate_records(
      record["t_candidate_records"], "T candidate records for $(size_id)",
    )
    [String(item["candidate_id"]) for item in candidate_records] == candidate_ids || error(
      "Modular series T candidate records do not match their ordered ID ledger.",
    )
    t_candidate_metadata[size_id] = Dict(
      String(item["candidate_id"]) => item for item in candidate_records
    )

    classes = series_string_vector(
      record["fusion_ring_isomorphism_classes"], "fusion classes for $(size_id)",
    )
    classes == sort(classes) || error("Fusion classes must be deterministically ordered.")
    expected_fusion_status = isempty(classes) ? "INSUFFICIENT_DATA" :
      length(classes) == 1 ? "AVAILABLE" : "AMBIGUOUS"
    String(record["fusion_status"]) == expected_fusion_status || error(
      "Modular series fusion status does not replay from its per-size records.",
    )
    fusion_classes[size_id] = Set(classes)
  end
  physical_keys == sort(physical_keys) || error(
    "Modular series per-size records are not in deterministic physical order.",
  )

  expected_s = Set{NTuple{6, String}}()
  families = sort!(unique(String(record["shape_family_id"]) for record in records))
  for family in families
    family_ids = [
      String(record["size_id"]) for record in records
      if String(record["shape_family_id"]) == family
    ]
    for left_index in 1:(length(family_ids) - 1)
      left = family_ids[left_index]
      for right_index in (left_index + 1):length(family_ids)
        right = family_ids[right_index]
        for left_entry in s_entries[left], right_entry in s_entries[right]
          left_entry[1] == right_entry[1] || continue
          push!(expected_s, (
            family, left_entry[1], left, right, left_entry[2], right_entry[2],
          ))
        end
      end
    end
  end
  actual_s = Set{NTuple{6, String}}()
  for comparison in data["s_comparisons"]
    left = String(comparison["left_size_id"])
    right = String(comparison["right_size_id"])
    rank[left] < rank[right] || error("Modular S pair order is not deterministic.")
    key = (
      String(comparison["shape_family_id"]), String(comparison["matrix_role"]),
      left, right, String(comparison["left_record_id"]),
      String(comparison["right_record_id"]),
    )
    key in actual_s && error("Modular series repeats an S comparison.")
    push!(actual_s, key)
    String(comparison["status"]) == "COMPARED" || error(
      "Modular series S comparison has a non-replayable status.",
    )
    String(comparison["gauge_class"]) ==
      "reversible_permutations_and_unit_phases" || error(
        "Modular series S comparison uses an unsupported gauge class.",
      )
    Float64(finite_real(
      comparison["normalized_frobenius_distance"], "Modular S distance",
    )) >= 0 || error("Modular S distance must be nonnegative.")
  end
  actual_s == expected_s || error(
    "Modular series S comparison inventory does not replay from per-size records.",
  )

  expected_t_pairs = Set{Tuple{String, String}}()
  for family in families
    family_ids = [
      String(record["size_id"]) for record in records
      if String(record["shape_family_id"]) == family
    ]
    for left_index in 1:(length(family_ids) - 1)
      for right_index in (left_index + 1):length(family_ids)
        push!(expected_t_pairs, (family_ids[left_index], family_ids[right_index]))
      end
    end
  end
  comparison_groups = Dict{Tuple{String, String}, Vector{Any}}()
  for comparison in data["t_comparisons"]
    left = String(comparison["left_size_id"])
    right = String(comparison["right_size_id"])
    rank[left] < rank[right] || error("Modular T pair order is not deterministic.")
    pair = (left, right)
    pair in expected_t_pairs || error("Modular T comparison has an unexpected size pair.")
    String(comparison["left_candidate_id"]) in t_candidates[left] || error(
      "Modular T comparison references an unknown left candidate.",
    )
    String(comparison["right_candidate_id"]) in t_candidates[right] || error(
      "Modular T comparison references an unknown right candidate.",
    )
    left_metadata = t_candidate_metadata[left][String(comparison["left_candidate_id"])]
    right_metadata = t_candidate_metadata[right][String(comparison["right_candidate_id"])]
    permutation = comparison["shared_anyon_permutation"]
    permutation isa AbstractVector && !isempty(permutation) || error(
      "Modular T comparison must record a shared anyon permutation.",
    )
    all(value -> value isa Integer && !(value isa Bool), permutation) || error(
      "Modular T shared anyon permutation must contain integers.",
    )
    sort(Int.(permutation)) == collect(1:length(permutation)) || error(
      "Modular T shared anyon permutation is invalid.",
    )
    Int.(permutation) == Int.(left_metadata["shared_anyon_permutation"]) ==
      Int.(right_metadata["shared_anyon_permutation"]) || error(
        "Modular T shared permutation does not replay from candidate alignment records.",
      )
    String(comparison["alignment_contract"]) ==
      String(left_metadata["alignment_contract"]) ==
      String(right_metadata["alignment_contract"]) || error(
        "Modular T comparison alignment contract does not replay.",
      )
    String(comparison["left_alignment_receipt_id"]) ==
      String(left_metadata["alignment_receipt_id"]) || error(
        "Modular T left alignment receipt does not replay.",
      )
    String(comparison["right_alignment_receipt_id"]) ==
      String(right_metadata["alignment_receipt_id"]) || error(
        "Modular T right alignment receipt does not replay.",
      )
    distance = Float64(finite_real(
      comparison["normalized_frobenius_distance"], "Modular T distance",
    ))
    distance >= 0 || error("Modular T distance must be nonnegative.")
    mode = String(comparison["comparison_mode"])
    mode == String(left_metadata["comparison_mode"]) ==
      String(right_metadata["comparison_mode"]) || error(
        "Modular T comparison mode does not replay from candidate records.",
      )
    applied = series_phase(comparison["applied_global_phase"], "applied global phase")
    removed = series_phase(comparison["removed_global_phase"], "removed global phase")
    isapprox(applied[1]^2 + applied[2]^2, 1.0; rtol = RATIO_RTOL, atol = RATIO_ATOL) ||
      error("Modular T applied global phase is not unit modulus.")
    isapprox(removed[1], applied[1]; rtol = RATIO_RTOL, atol = RATIO_ATOL) &&
      isapprox(removed[2], -applied[2]; rtol = RATIO_RTOL, atol = RATIO_ATOL) ||
      error("Modular T removed phase is not the conjugate of the applied phase.")
    if mode == "DIRECT"
      String(comparison["common_phase_treatment"]) == "IDENTIFIED_DIRECT" &&
        String(comparison["phase_minimizer_status"]) == "NOT_APPLICABLE" &&
        isapprox(applied[1], 1.0; rtol = RATIO_RTOL, atol = RATIO_ATOL) &&
        isapprox(applied[2], 0.0; rtol = RATIO_RTOL, atol = RATIO_ATOL) || error(
          "Direct Modular T comparison has inconsistent phase metadata.",
        )
    elseif mode == "PROJECTIVE"
      String(comparison["common_phase_treatment"]) == "ONE_GLOBAL_UNIT_PHASE_REMOVED" &&
        String(comparison["phase_minimizer_status"]) in ("UNIQUE", "NONUNIQUE") || error(
          "Projective Modular T comparison has inconsistent phase metadata.",
        )
    else
      error("Modular T comparison mode is unsupported.")
    end
    push!(get!(comparison_groups, pair, Any[]), comparison)
  end

  unresolved_by_pair = Dict{Tuple{String, String}, Any}()
  for unresolved in data["t_unresolved_pairs"]
    left = String(unresolved["left_size_id"])
    right = String(unresolved["right_size_id"])
    rank[left] < rank[right] || error("Unresolved Modular T pair order is not deterministic.")
    pair = (left, right)
    pair in expected_t_pairs || error("Modular T unresolved ledger has an unexpected pair.")
    haskey(unresolved_by_pair, pair) && error("Modular T unresolved ledger repeats a pair.")
    haskey(comparison_groups, pair) && error(
      "A Modular T size pair cannot be both compared and unresolved.",
    )
    omitted = Set(series_string_vector(
      unresolved["omitted_size_ids"], "Modular T omitted size IDs",
    ))
    status = String(unresolved["status"])
    if status == "INSUFFICIENT_DATA"
      expected_omitted = Set(
        size_id for size_id in (left, right) if isempty(t_candidates[size_id])
      )
      !isempty(expected_omitted) && omitted == expected_omitted || error(
        "Modular T insufficient-data ledger does not identify missing candidates.",
      )
      String(unresolved["reason"]) == "T candidates are unavailable" || error(
        "Modular T insufficient-data reason is not canonical.",
      )
    elseif status == "UNRESOLVED"
      !isempty(t_candidates[left]) && !isempty(t_candidates[right]) && isempty(omitted) ||
        error("Modular T unresolved pair has inconsistent candidate availability.")
      String(unresolved["reason"]) ==
        "no shared anyon permutation and phase treatment" || error(
          "Modular T unresolved reason is not canonical.",
        )
    else
      error("Modular T unresolved ledger has an unsupported status.")
    end
    unresolved_by_pair[pair] = unresolved
  end
  union(Set(keys(comparison_groups)), Set(keys(unresolved_by_pair))) == expected_t_pairs || error(
    "Modular T comparison inventory does not cover every compatible-family size pair.",
  )

  for comparisons in values(comparison_groups)
    candidate_pairs = Set{Tuple{String, String}}()
    distances = Float64[]
    for comparison in comparisons
      candidate_pair = (
        String(comparison["left_candidate_id"]),
        String(comparison["right_candidate_id"]),
      )
      candidate_pair in candidate_pairs && error("Modular T comparison repeats a candidate pair.")
      push!(candidate_pairs, candidate_pair)
      push!(distances, Float64(comparison["normalized_frobenius_distance"]))
    end
    expected_status = length(comparisons) == 1 ? "UNIQUE" : "TIED"
    for comparison in comparisons
      Int(comparison["tie_count"]) == length(comparisons) || error(
        "Modular T tie count does not match the retained candidate correspondences.",
      )
      String(comparison["status"]) == expected_status || error(
        "Modular T tie status does not match the retained candidate correspondences.",
      )
    end
    best = minimum(distances)
    all(distance -> abs(distance - best) <=
      tolerance * max(1.0, abs(distance), abs(best)), distances) || error(
        "Modular T retained candidates are not tied within the recorded tolerance.",
      )
  end

  attempted_t = any(
    !isempty(t_candidates[left]) && !isempty(t_candidates[right])
    for (left, right) in expected_t_pairs
  )
  all_t_comparisons = data["t_comparisons"]
  all_t_unresolved = data["t_unresolved_pairs"]
  t_outcome = if length(records) < 2
    "INSUFFICIENT_DATA"
  elseif isempty(all_t_comparisons)
    attempted_t ? "UNRESOLVED" : "INSUFFICIENT_DATA"
  elseif any(record -> String(record["status"]) == "UNRESOLVED", all_t_unresolved)
    "UNRESOLVED"
  elseif any(record -> String(record["status"]) == "INSUFFICIENT_DATA", all_t_unresolved)
    "INSUFFICIENT_DATA"
  elseif any(record -> String(record["status"]) == "TIED", all_t_comparisons) ||
      any(record -> String(record["phase_minimizer_status"]) == "NONUNIQUE", all_t_comparisons)
    "AMBIGUOUS"
  else
    "STABLE"
  end

  fusion_by_family = Dict{String, Any}()
  for comparison in data["fusion_comparisons"]
    family = String(comparison["shape_family_id"])
    family in families || error("Fusion comparison has an unknown shape family.")
    haskey(fusion_by_family, family) && error("Fusion comparison repeats a shape family.")
    fusion_by_family[family] = comparison
  end
  Set(keys(fusion_by_family)) == Set(families) || error(
    "Fusion comparison inventory does not cover every shape family.",
  )
  fusion_statuses = String[]
  for family in families
    comparison = fusion_by_family[family]
    family_ids = [
      String(record["size_id"]) for record in records
      if String(record["shape_family_id"]) == family
    ]
    per_size = Dict{String, Any}()
    for item in comparison["per_size_classes"]
      size_id = String(item["size_id"])
      size_id in family_ids || error("Fusion class ledger has an unexpected size.")
      haskey(per_size, size_id) && error("Fusion class ledger repeats a size.")
      classes = series_string_vector(
        item["fusion_ring_isomorphism_classes"], "fusion comparison classes",
      )
      Set(classes) == fusion_classes[size_id] || error(
        "Fusion class ledger disagrees with the per-size record.",
      )
      per_size[size_id] = item
    end
    Set(keys(per_size)) == Set(family_ids) || error(
      "Fusion class ledger does not cover every size in its shape family.",
    )
    omitted = Dict{String, Any}()
    for item in comparison["omitted_sizes"]
      size_id = String(item["size_id"])
      size_id in family_ids || error("Fusion omitted-size ledger has an unexpected size.")
      haskey(omitted, size_id) && error("Fusion omitted-size ledger repeats a size.")
      isempty(String(item["reason"])) && error("Fusion omitted-size reason is empty.")
      omitted[size_id] = item
    end
    expected_omitted = Set(size_id for size_id in family_ids if isempty(fusion_classes[size_id]))
    Set(keys(omitted)) == expected_omitted || error(
      "Fusion omitted-size ledger does not replay from per-size class availability.",
    )
    available_sets = [fusion_classes[size_id] for size_id in family_ids if !isempty(fusion_classes[size_id])]
    common = isempty(available_sets) ? Set{String}() : reduce(intersect, available_sets)
    recorded_common = series_string_vector(
      comparison["common_canonical_classes"], "common canonical fusion classes",
    )
    recorded_common == sort(recorded_common) && Set(recorded_common) == common || error(
      "Common canonical fusion classes do not replay from per-size records.",
    )
    status = if length(family_ids) < 2 || length(available_sets) < 2
      "INSUFFICIENT_DATA"
    elseif isempty(common)
      "INCONSISTENT"
    elseif !isempty(expected_omitted)
      "AMBIGUOUS"
    elseif length(common) == 1 && all(classes -> classes == common, available_sets)
      "STABLE"
    else
      "AMBIGUOUS"
    end
    String(comparison["status"]) == status || error(
      "Fusion comparison status does not replay from per-size records.",
    )
    push!(fusion_statuses, status)
  end

  outcome = if length(records) < 2
    "INSUFFICIENT_DATA"
  elseif "INCONSISTENT" in fusion_statuses
    "INCONSISTENT"
  elseif t_outcome == "UNRESOLVED"
    "UNRESOLVED"
  elseif "AMBIGUOUS" in fusion_statuses
    "AMBIGUOUS"
  elseif t_outcome == "AMBIGUOUS"
    "AMBIGUOUS"
  elseif !isempty(all_t_unresolved)
    "INSUFFICIENT_DATA"
  elseif !isempty(data["s_comparisons"])
    "STABLE"
  elseif t_outcome == "STABLE"
    "STABLE"
  elseif "STABLE" in fusion_statuses
    "STABLE"
  else
    "INSUFFICIENT_DATA"
  end
  String(data["outcome"]) == outcome || error(
    "Modular series outcome does not replay from its comparison ledgers.",
  )

  expected_limitations = String[]
  length(records) < 2 && push!(
    expected_limitations, "cross-size comparison requires at least two sizes",
  )
  length(families) > 1 && push!(expected_limitations, "shape families are compared separately")
  isempty(data["s_comparisons"]) && push!(
    expected_limitations, "no compatible cross-size S comparison is available",
  )
  isempty(all_t_comparisons) && push!(
    expected_limitations, "no compatible cross-size T comparison is available",
  )
  !isempty(all_t_unresolved) && push!(
    expected_limitations,
    "one or more cross-size T pairs are unresolved or lack candidate data",
  )
  all(status -> status == "INSUFFICIENT_DATA", fusion_statuses) && push!(
    expected_limitations,
    "fusion comparison requires class evidence at two or more compatible sizes",
  )
  append!(expected_limitations, [
    "T comparison never uses independent row or column phases",
    "matrix entries are not extrapolated to the thermodynamic limit",
    "fusion data are compared only by canonical ring isomorphism class",
  ])
  sort!(unique!(expected_limitations))
  String.(data["limitations"]) == expected_limitations || error(
    "Modular series limitations do not replay from its comparison ledgers.",
  )
  return nothing
end

"""Replay all source-independent invariants of a modular-data-series-v1 data object."""
function validate_modular_data_series_semantics(artifact_or_data)
  artifact = haskey(artifact_or_data, "data") ? artifact_or_data : nothing
  data = artifact === nothing ? artifact_or_data : artifact["data"]
  require_fields(data, [
    "per_size_records", "s_comparisons", "t_comparisons", "t_unresolved_pairs",
    "t_tie_tolerance", "fusion_comparisons", "size_metric",
    "shape_family_handling", "outcome", "limitations",
  ], "Modular data series")
  records = data["per_size_records"]
  records isa AbstractVector && !isempty(records) || error(
    "Modular data series must retain at least one per-size record.",
  )
  record_by_id = Dict{String, Any}()
  for record in records
    require_fields(record, [
      "size_id", "shape_family_id", "size_metric_value", "N_sites",
      "s_status", "s_matrix_roles", "s_record_ids", "t_status",
      "t_candidate_ids", "t_candidate_records", "fusion_status",
      "fusion_ring_isomorphism_classes",
    ], "Modular data series per-size record")
    size_id = String(record["size_id"])
    isempty(size_id) && error("Modular data series size ID is empty.")
    haskey(record_by_id, size_id) && error(
      "Modular data series repeats size $(size_id).",
    )
    record_by_id[size_id] = record
  end
  series_sizes = Set(keys(record_by_id))
  for collection in ("s_comparisons", "t_comparisons", "t_unresolved_pairs")
    data[collection] isa AbstractVector || error(
      "Modular data series $(collection) must be an array.",
    )
    for comparison in data[collection]
      require_fields(comparison, [
        "left_size_id", "right_size_id", "shape_family_id",
      ], "Modular data series $(collection) record")
      left = String(comparison["left_size_id"])
      right = String(comparison["right_size_id"])
      left != right || error("Modular series comparison endpoints must be distinct.")
      left in series_sizes && right in series_sizes || error(
        "Modular series comparison endpoint is absent from per_size_records.",
      )
      family = String(comparison["shape_family_id"])
      family == String(record_by_id[left]["shape_family_id"]) ==
        String(record_by_id[right]["shape_family_id"]) || error(
          "Modular series comparison crosses shape families.",
        )
    end
  end
  data["fusion_comparisons"] isa AbstractVector || error(
    "Modular data series fusion_comparisons must be an array.",
  )
  validate_modular_series_semantics(data, records, record_by_id)
  if artifact !== nothing
    parents = artifact["parent_artifacts"]
    parent_ids = String[String(parent["artifact_id"]) for parent in parents]
    length(parent_ids) == length(unique(parent_ids)) || error(
      "Modular data series direct parent artifact IDs must be unique.",
    )
    parent_types = String[String(parent["artifact_type"]) for parent in parents]
    allowed_parent_types = Set([
      "ground-space-series-v1", "modular-s-v1", "modular-s-v2", "modular-t-v1",
      "validation-report-v1",
    ])
    all(parent_type -> parent_type in allowed_parent_types, parent_types) || error(
      "Modular data series has an unrelated direct parent type.",
    )
    count(==("ground-space-series-v1"), parent_types) <= 1 || error(
      "Modular data series may bind at most one ground-space series.",
    )
    has_s_evidence = any(record ->
      !isempty(record["s_record_ids"]) ||
      !isempty(record["fusion_ring_isomorphism_classes"]),
      records,
    )
    has_t_evidence = any(record -> !isempty(record["t_candidate_ids"]), records)
    has_s_parents = any(parent_type ->
      parent_type in ("modular-s-v1", "modular-s-v2"), parent_types,
    )
    has_t_parents = "modular-t-v1" in parent_types
    has_s_evidence == has_s_parents || error(
      "Modular data series S/fusion evidence does not match its typed S parents.",
    )
    has_t_evidence == has_t_parents || error(
      "Modular data series T evidence does not match its typed T parents.",
    )
  end
  return true
end

function validate_modular_series_parent_projection(records, s_by_size, t_by_size)
  supported_s_roles = Set([
    "blind_convention_aligned", "raw_overlap", "lowdin_conditioned", "polar_unitary",
  ])
  for record in records
    size_id = String(record["size_id"])
    s_projection = project_s_for_size(get(s_by_size, size_id, Any[]), size_id)
    allowed_s = Set{Tuple{String, String}}()
    for branch in vcat(
      s_projection["branches"], s_projection["diagnostic_only_branches"],
    )
      role = String(branch["matrix_role"])
      role in supported_s_roles || continue
      push!(allowed_s, (role, String(branch["branch_pair_id"])))
    end
    recorded_s = Set(zip(
      String.(record["s_matrix_roles"]), String.(record["s_record_ids"]),
    ))
    recorded_s == allowed_s || error(
      "Modular series S records do not exactly replay from the selected S parents.",
    )

    t_projection = project_t_for_size(get(t_by_size, size_id, Any[]))
    expected_t = Set(String(candidate["candidate_id"]) for candidate in t_projection["candidates"])
    Set(String.(record["t_candidate_ids"])) == expected_t || error(
      "Modular series T candidate IDs do not replay from the selected T parents.",
    )

    fusion_projection = project_fusion_for_size(get(s_by_size, size_id, Any[]))
    expected_fusion = Set(String.(fusion_projection["isomorphism_classes"]))
    Set(String.(record["fusion_ring_isomorphism_classes"])) == expected_fusion || error(
      "Modular series fusion classes do not replay from the selected S parents.",
    )
  end
  return nothing
end

function replay_complex_matrix(value, label)
  validate_complex_matrix(value, label)
  dimension = length(value["real"])
  return ComplexF64[
    ComplexF64(
      Float64(value["real"][row][column]),
      Float64(value["imag"][row][column]),
    ) for row in 1:dimension, column in 1:dimension
  ]
end

function replay_series_gauge(matrix, gauge, label)
  require_fields(gauge, [
    "row_permutation", "column_permutation", "row_phases", "column_phases",
  ], label)
  dimension = size(matrix, 1)
  row_permutation = Int.(gauge["row_permutation"])
  column_permutation = Int.(gauge["column_permutation"])
  sort(row_permutation) == collect(1:dimension) || error(
    "$(label) row permutation is invalid.",
  )
  sort(column_permutation) == collect(1:dimension) || error(
    "$(label) column permutation is invalid.",
  )
  length(gauge["row_phases"]) == dimension == length(gauge["column_phases"]) ||
    error("$(label) phase dimensions differ from the matrix.")
  row_phases = ComplexF64[
    ComplexF64(series_phase(phase, "$(label) row phase")...) for phase in gauge["row_phases"]
  ]
  column_phases = ComplexF64[
    ComplexF64(series_phase(phase, "$(label) column phase")...)
    for phase in gauge["column_phases"]
  ]
  all(phase -> isapprox(abs(phase), 1.0; rtol = RATIO_RTOL, atol = RATIO_ATOL), row_phases) ||
    error("$(label) row phase is not unit modulus.")
  all(phase -> isapprox(abs(phase), 1.0; rtol = RATIO_RTOL, atol = RATIO_ATOL), column_phases) ||
    error("$(label) column phase is not unit modulus.")
  return Diagonal(row_phases) * matrix[row_permutation, column_permutation] *
    Diagonal(column_phases)
end

normalized_series_distance(left, right) =
  norm(left - right) / max(norm(left), norm(right), eps(Float64))

function replay_t_candidate_pair(left_matrix, right_matrix, metadata)
  size(left_matrix) == size(right_matrix) || return nothing
  permutation = Int.(metadata["shared_anyon_permutation"])
  sort(permutation) == collect(1:size(left_matrix, 1)) || return nothing
  left = left_matrix[permutation, permutation]
  right = right_matrix[permutation, permutation]
  mode = String(metadata["comparison_mode"])
  if mode == "DIRECT"
    return (
      comparison_mode = "DIRECT",
      common_phase_treatment = "IDENTIFIED_DIRECT",
      applied_global_phase = 1.0 + 0.0im,
      phase_minimizer_status = "NOT_APPLICABLE",
      normalized_frobenius_distance = normalized_series_distance(left, right),
    )
  elseif mode == "PROJECTIVE"
    inner = dot(vec(right), vec(left))
    inner_tolerance = eps(Float64) * max(norm(left) * norm(right), 1.0)
    unique_phase = abs(inner) > inner_tolerance
    phase = unique_phase ? inner / abs(inner) : 1.0 + 0.0im
    return (
      comparison_mode = "PROJECTIVE",
      common_phase_treatment = "ONE_GLOBAL_UNIT_PHASE_REMOVED",
      applied_global_phase = phase,
      phase_minimizer_status = unique_phase ? "UNIQUE" : "NONUNIQUE",
      normalized_frobenius_distance = normalized_series_distance(
        left, phase .* right,
      ),
    )
  end
  return nothing
end

function validate_modular_series_numeric_replay(data, s_by_size, t_by_size)
  s_lookup = Dict{Tuple{String, String, String}, Matrix{ComplexF64}}()
  for (size_id, bindings) in s_by_size
    projected = project_s_for_size(bindings, size_id)
    for branch in vcat(projected["branches"], projected["diagnostic_only_branches"])
      key = (
        String(size_id), String(branch["matrix_role"]), String(branch["branch_pair_id"]),
      )
      haskey(s_lookup, key) && error("Modular series S matrix identity is ambiguous.")
      s_lookup[key] = replay_complex_matrix(branch["matrix"], "Projected Modular S matrix")
    end
  end
  for comparison in data["s_comparisons"]
    left_key = (
      String(comparison["left_size_id"]), String(comparison["matrix_role"]),
      String(comparison["left_record_id"]),
    )
    right_key = (
      String(comparison["right_size_id"]), String(comparison["matrix_role"]),
      String(comparison["right_record_id"]),
    )
    haskey(s_lookup, left_key) && haskey(s_lookup, right_key) || error(
      "Modular series S comparison lacks a projected parent matrix.",
    )
    left = replay_series_gauge(
      s_lookup[left_key], comparison["left_applied_gauge"], "left Modular S gauge",
    )
    right = replay_series_gauge(
      s_lookup[right_key], comparison["right_applied_gauge"], "right Modular S gauge",
    )
    expected = normalized_series_distance(left, right)
    isapprox(
      Float64(comparison["normalized_frobenius_distance"]), expected;
      rtol = RATIO_RTOL, atol = RATIO_ATOL,
    ) || error("Modular series S distance does not replay from its typed parents.")
  end

  t_lookup = Dict{Tuple{String, String}, Matrix{ComplexF64}}()
  for (size_id, bindings) in t_by_size
    projected = project_t_for_size(bindings)
    for candidate in projected["candidates"]
      key = (String(size_id), String(candidate["candidate_id"]))
      haskey(t_lookup, key) && error("Modular series T candidate identity is ambiguous.")
      t_lookup[key] = replay_complex_matrix(candidate["matrix"], "Projected Modular T matrix")
    end
  end
  records = data["per_size_records"]
  metadata_by_size = Dict{String, Vector{Any}}()
  for record in records
    size_id = String(record["size_id"])
    candidate_records = series_t_candidate_records(
      record["t_candidate_records"], "Modular series T candidate records for $(size_id)",
    )
    metadata_by_size[size_id] = candidate_records
    matrix_ids = Set(
      candidate_id for (candidate_size, candidate_id) in keys(t_lookup)
      if candidate_size == size_id
    )
    metadata_ids = Set(String(item["candidate_id"]) for item in candidate_records)
    matrix_ids == metadata_ids || error(
      "Modular series T candidate matrices do not exactly replay from typed parents.",
    )
    for item in candidate_records
      candidate_id = String(item["candidate_id"])
      matrix = t_lookup[(size_id, candidate_id)]
      permutation = Int.(item["shared_anyon_permutation"])
      sort(permutation) == collect(1:size(matrix, 1)) || error(
        "Modular series T candidate permutation does not match its typed matrix dimension.",
      )
    end
  end

  actual_by_pair = Dict{Tuple{String, String}, Dict{Tuple{String, String}, Any}}()
  for comparison in data["t_comparisons"]
    pair = (
      String(comparison["left_size_id"]), String(comparison["right_size_id"]),
    )
    candidate_pair = (
      String(comparison["left_candidate_id"]),
      String(comparison["right_candidate_id"]),
    )
    group = get!(actual_by_pair, pair, Dict{Tuple{String, String}, Any}())
    haskey(group, candidate_pair) && error(
      "Modular series T comparison repeats a candidate correspondence.",
    )
    group[candidate_pair] = comparison
  end

  tolerance = Float64(data["t_tie_tolerance"])
  for left_index in 1:(length(records) - 1)
    left_record = records[left_index]
    left_id = String(left_record["size_id"])
    for right_index in (left_index + 1):length(records)
      right_record = records[right_index]
      right_id = String(right_record["size_id"])
      String(left_record["shape_family_id"]) == String(right_record["shape_family_id"]) ||
        continue
      pair = (left_id, right_id)
      left_candidates = metadata_by_size[left_id]
      right_candidates = metadata_by_size[right_id]
      if isempty(left_candidates) || isempty(right_candidates)
        isempty(get(actual_by_pair, pair, Dict{Tuple{String, String}, Any}())) || error(
          "Modular series records a T comparison without candidates at both sizes.",
        )
        continue
      end
      compatible = Any[]
      for left_metadata in left_candidates, right_metadata in right_candidates
        Int.(left_metadata["shared_anyon_permutation"]) ==
          Int.(right_metadata["shared_anyon_permutation"]) || continue
        String(left_metadata["comparison_mode"]) ==
          String(right_metadata["comparison_mode"]) || continue
        left_key = (left_id, String(left_metadata["candidate_id"]))
        right_key = (right_id, String(right_metadata["candidate_id"]))
        haskey(t_lookup, left_key) && haskey(t_lookup, right_key) || error(
          "Modular series T candidate lacks a projected parent matrix.",
        )
        replayed = replay_t_candidate_pair(
          t_lookup[left_key], t_lookup[right_key], left_metadata,
        )
        replayed === nothing || push!(compatible, (
          left = left_metadata, right = right_metadata, replayed = replayed,
        ))
      end
      if isempty(compatible)
        isempty(get(actual_by_pair, pair, Dict{Tuple{String, String}, Any}())) || error(
          "Modular series records a T comparison without compatible alignments.",
        )
        continue
      end
      direct = filter(
        item -> item.replayed.comparison_mode == "DIRECT", compatible,
      )
      admissible = isempty(direct) ? compatible : direct
      best = minimum(item.replayed.normalized_frobenius_distance for item in admissible)
      tied = filter(item -> abs(item.replayed.normalized_frobenius_distance - best) <=
        tolerance * max(
          1.0, abs(item.replayed.normalized_frobenius_distance), abs(best),
        ), admissible)
      expected_keys = Set(
        (String(item.left["candidate_id"]), String(item.right["candidate_id"]))
        for item in tied
      )
      actual = get(actual_by_pair, pair, Dict{Tuple{String, String}, Any}())
      Set(keys(actual)) == expected_keys || error(
        "Modular series T comparison inventory omits or adds a best candidate tie.",
      )
      expected_status = length(tied) == 1 ? "UNIQUE" : "TIED"
      for item in tied
        key = (String(item.left["candidate_id"]), String(item.right["candidate_id"]))
        comparison = actual[key]
        Int.(comparison["shared_anyon_permutation"]) ==
          Int.(item.left["shared_anyon_permutation"]) || error(
            "Modular series T shared permutation does not replay.",
          )
        String(comparison["alignment_contract"]) ==
          String(item.left["alignment_contract"]) ==
          String(item.right["alignment_contract"]) || error(
            "Modular series T alignment contract does not replay.",
          )
        String(comparison["left_alignment_receipt_id"]) ==
          String(item.left["alignment_receipt_id"]) || error(
            "Modular series T left alignment receipt does not replay.",
          )
        String(comparison["right_alignment_receipt_id"]) ==
          String(item.right["alignment_receipt_id"]) || error(
            "Modular series T right alignment receipt does not replay.",
          )
        String(comparison["comparison_mode"]) == item.replayed.comparison_mode || error(
          "Modular series T comparison mode does not replay.",
        )
        String(comparison["common_phase_treatment"]) ==
          item.replayed.common_phase_treatment || error(
            "Modular series T common-phase treatment does not replay.",
          )
        String(comparison["phase_minimizer_status"]) ==
          item.replayed.phase_minimizer_status || error(
            "Modular series T phase-minimizer status does not replay.",
          )
        recorded_phase = ComplexF64(series_phase(
          comparison["applied_global_phase"], "recorded Modular T global phase",
        )...)
        isapprox(
          recorded_phase, item.replayed.applied_global_phase;
          rtol = RATIO_RTOL, atol = RATIO_ATOL,
        ) || error("Modular series T global phase does not replay from typed parents.")
        recorded_removed = ComplexF64(series_phase(
          comparison["removed_global_phase"], "recorded removed Modular T phase",
        )...)
        isapprox(
          recorded_removed, conj(item.replayed.applied_global_phase);
          rtol = RATIO_RTOL, atol = RATIO_ATOL,
        ) || error("Modular series T removed phase does not replay.")
        isapprox(
          Float64(comparison["normalized_frobenius_distance"]),
          item.replayed.normalized_frobenius_distance;
          rtol = RATIO_RTOL, atol = RATIO_ATOL,
        ) || error("Modular series T distance does not replay from its typed parents.")
        Int(comparison["tie_count"]) == length(tied) || error(
          "Modular series T tie count does not replay from all candidate pairs.",
        )
        String(comparison["status"]) == expected_status || error(
          "Modular series T tie status does not replay from all candidate pairs.",
        )
      end
    end
  end
  return nothing
end

function parent_binding_matches_size(binding, record, modality)
  size_id = String(record["size_id"])
  if modality == :s
    projection = project_s_for_size(Any[binding], size_id)
    projected_ids = Set(String(branch["branch_pair_id"]) for branch in vcat(
      projection["branches"], projection["diagnostic_only_branches"],
    ))
    fusion = project_fusion_for_size(Any[binding])
    projected_classes = Set(String.(fusion["isomorphism_classes"]))
    isempty(projected_ids) && isempty(projected_classes) && return false
    recorded_ids = Set(String.(record["s_record_ids"]))
    recorded_classes = Set(String.(record["fusion_ring_isomorphism_classes"]))
    return issubset(projected_ids, recorded_ids) &&
      issubset(projected_classes, recorded_classes)
  elseif modality == :t
    projection = project_t_for_size(Any[binding])
    projected_ids = Set(String(candidate["candidate_id"]) for candidate in projection["candidates"])
    isempty(projected_ids) && return false
    return issubset(projected_ids, Set(String.(record["t_candidate_ids"])))
  end
  error("Unsupported Modular series parent modality.")
end

function validate_modular_series_ground_projection(ground_binding, records)
  ground, _, _ = binding_parts(
    ground_binding, "modular series ground parent";
    expected_types = ["ground-space-series-v1"],
  )
  points = Dict{String, Any}()
  for point in artifact_data(ground)["size_points"]
    size_id = String(point["size_id"])
    haskey(points, size_id) && error("Ground-space series repeats a size ID.")
    points[size_id] = point
  end
  for record in records
    size_id = String(record["size_id"])
    haskey(points, size_id) || error(
      "Modular series size $(size_id) is absent from its ground-space-series parent.",
    )
    point = points[size_id]
    String(record["shape_family_id"]) == String(point["shape_family_id"]) || error(
      "Modular series shape family does not replay from its ground-space-series parent.",
    )
    Int(record["N_sites"]) == Int(point["N_sites"]) || error(
      "Modular series site count does not replay from its ground-space-series parent.",
    )
    Float64(record["size_metric_value"]) == Float64(point["size_metric_value"]) || error(
      "Modular series size metric does not replay from its ground-space-series parent.",
    )
  end
  return true
end

function validate_modular_t_alignment_receipt(
  validation_binding, data, t_bindings,
)
  records = data["per_size_records"]
  report, _, _ = binding_parts(
    validation_binding, "modular T alignment receipt";
    expected_types = ["validation-report-v1"],
  )
  report_data = artifact_data(report)
  String(report_data["outcome"]) == "PASS" &&
    Bool(report_data["cross_file_checks_passed"]) || error(
      "Modular T alignment receipt is not a passing cross-file validation.",
    )
  checks = [
    check for check in report_data["checks"]
    if String(check["check_id"]) == "modular_t_candidate_alignment_v1"
  ]
  length(checks) == 1 && String(only(checks)["status"]) == "PASS" || error(
    "Modular T series requires exactly one passing candidate-alignment check.",
  )
  observed = get(only(checks), "observed", nothing)
  require_fields(observed, [
    "alignment_contract", "t_artifact_ids", "per_size_records",
    "t_tie_tolerance", "t_comparisons", "t_unresolved_pairs",
  ], "Modular T candidate-alignment observation")
  String(observed["alignment_contract"]) == "shared_anyon_labeling_v1" || error(
    "Modular T candidate-alignment contract is unsupported.",
  )
  expected_t_ids = sort!(String[
    String(binding["artifact"]["artifact_id"]) for binding in t_bindings
  ])
  sort!(series_string_vector(
    observed["t_artifact_ids"], "Modular T alignment artifact IDs",
  )) == expected_t_ids || error(
    "Modular T alignment receipt binds different T parents.",
  )
  actual_t_parents = Set(
    parent_identity(parent) for parent in report["parent_artifacts"]
    if String(parent["artifact_type"]) == "modular-t-v1"
  )
  expected_t_parents = Set(
    parent_identity(parent_reference(binding, "Modular T alignment source"))
    for binding in t_bindings
  )
  actual_t_parents == expected_t_parents || error(
    "Modular T alignment receipt direct parents differ from the series T parents.",
  )
  receipt_id = String(report["artifact_id"])
  expected_records = Any[]
  for record in records
    candidates = series_t_candidate_records(
      record["t_candidate_records"], "series T candidate alignment records",
    )
    isempty(candidates) && continue
    all(item -> String(item["alignment_receipt_id"]) == receipt_id, candidates) || error(
      "Modular T candidate names a different alignment receipt artifact.",
    )
    push!(expected_records, Dict{String, Any}(
      "size_id" => String(record["size_id"]),
      "t_candidate_records" => candidates,
    ))
  end
  sort!(expected_records; by = item -> String(item["size_id"]))
  recorded_records = Any[]
  for record in observed["per_size_records"]
    require_fields(record, ["size_id", "t_candidate_records"],
      "Modular T alignment per-size record")
    push!(recorded_records, Dict{String, Any}(
      "size_id" => String(record["size_id"]),
      "t_candidate_records" => series_t_candidate_records(
        record["t_candidate_records"], "receipt T candidate alignment records",
      ),
    ))
  end
  sort!(recorded_records; by = item -> String(item["size_id"]))
  recorded_records == expected_records && !isempty(expected_records) || error(
    "Modular T alignment receipt does not exactly replay the series candidate ledger.",
  )
  Float64(finite_real(
    observed["t_tie_tolerance"], "receipt Modular T tie tolerance",
  )) == Float64(data["t_tie_tolerance"]) || error(
    "Modular T alignment receipt binds a different tie tolerance.",
  )
  observed["t_comparisons"] == data["t_comparisons"] || error(
    "Modular T alignment receipt does not exactly bind the comparison ledger.",
  )
  observed["t_unresolved_pairs"] == data["t_unresolved_pairs"] || error(
    "Modular T alignment receipt does not exactly bind the unresolved-pair ledger.",
  )
  return true
end

"""Replay a modular-data-series-v1 artifact against its loaded direct parents."""
function validate_modular_data_series_closure(artifact, parent_bindings)
  String(get(artifact, "artifact_type", "")) == "modular-data-series-v1" || error(
    "Modular series closure requires modular-data-series-v1.",
  )
  validate_modular_data_series_semantics(artifact)
  data = artifact_data(artifact)
  records = data["per_size_records"]
  s_by_size = Dict{String, Vector{Any}}(
    String(record["size_id"]) => Any[] for record in records
  )
  t_by_size = Dict{String, Vector{Any}}(
    String(record["size_id"]) => Any[] for record in records
  )
  ground_bindings = Any[]
  validation_bindings = Any[]
  t_bindings = Any[]
  seen_ids = Set{String}()
  for binding in parent_bindings
    parent, _, _ = binding_parts(binding, "modular series direct parent")
    parent_id = String(parent["artifact_id"])
    parent_id in seen_ids && error("Modular series closure repeats a direct parent.")
    push!(seen_ids, parent_id)
    parent_type = String(parent["artifact_type"])
    modality = if parent_type in ("modular-s-v1", "modular-s-v2")
      :s
    elseif parent_type == "modular-t-v1"
      push!(t_bindings, binding)
      :t
    elseif parent_type == "ground-space-series-v1"
      push!(ground_bindings, binding)
      continue
    elseif parent_type == "validation-report-v1"
      push!(validation_bindings, binding)
      continue
    else
      error("Modular series closure has an unsupported parent type $(parent_type).")
    end
    matches = [
      String(record["size_id"]) for record in records
      if parent_binding_matches_size(binding, record, modality)
    ]
    length(matches) == 1 || error(
      "Modular series parent $(parent_id) does not map to exactly one per-size record.",
    )
    target = modality == :s ? s_by_size : t_by_size
    push!(target[only(matches)], binding)
  end
  length(ground_bindings) == 1 || error(
    "Standalone Modular series requires exactly one ground-space-series-v1 parent.",
  )
  validate_modular_series_ground_projection(only(ground_bindings), records)
  has_t_evidence = any(record -> !isempty(record["t_candidate_records"]), records)
  if has_t_evidence
    length(validation_bindings) == 1 || error(
      "Standalone Modular T series requires exactly one alignment validation receipt.",
    )
    validate_modular_t_alignment_receipt(
      only(validation_bindings), data, t_bindings,
    )
  elseif !isempty(validation_bindings)
    error("A Modular series without T evidence cannot bind a T alignment receipt.")
  end
  validate_modular_series_parent_projection(records, s_by_size, t_by_size)
  validate_modular_series_numeric_replay(data, s_by_size, t_by_size)
  return true
end

function validate_modular_series_provenance(
    series_binding, system_sizes, size_context, s_by_size, t_by_size, ground_binding,
)
  series_binding === nothing && return nothing
  artifact, _, _ = binding_parts(
    series_binding, "modular_data_series"; expected_types = ["modular-data-series-v1"],
  )
  data = artifact_data(artifact)
  records = get(data, "per_size_records", Any[])
  isempty(records) && error("Modular data series must retain its per-size records.")
  record_by_id = Dict{String, Any}()
  declared_sizes = Set(String.(system_sizes))
  for record in records
    size_id = String(record["size_id"])
    haskey(record_by_id, size_id) && error("Modular data series repeats size $(size_id).")
    size_id in declared_sizes || error(
      "Modular data series contains a size absent from summary metadata.",
    )
    haskey(size_context, size_id) || error(
      "Modular data series lacks current physical metadata for size $(size_id).",
    )
    context = size_context[size_id]
    String(record["shape_family_id"]) == context.shape_family_id ||
      error("Modular data series shape family disagrees with current size metadata.")
    isapprox(
      finite_real(record["size_metric_value"], "Modular series size metric"),
      context.size_metric_value; rtol = RATIO_RTOL, atol = RATIO_ATOL,
    ) || error("Modular data series size metric disagrees with current size metadata.")
    Int(record["N_sites"]) == context.N_sites ||
      error("Modular data series site count disagrees with current size metadata.")
    record_by_id[size_id] = record
  end
  series_sizes = Set(keys(record_by_id))

  for collection in ("s_comparisons", "t_comparisons", "t_unresolved_pairs")
    for comparison in get(data, collection, Any[])
      left = String(comparison["left_size_id"])
      right = String(comparison["right_size_id"])
      left != right || error("Modular series comparison endpoints must be distinct.")
      left in series_sizes && right in series_sizes || error(
        "Modular series comparison endpoint is absent from per_size_records.",
      )
      String(comparison["shape_family_id"]) ==
        String(record_by_id[left]["shape_family_id"]) ==
        String(record_by_id[right]["shape_family_id"]) || error(
          "Modular series comparison crosses shape families.",
        )
    end
  end
  for comparison in get(data, "fusion_comparisons", Any[])
    family = String(comparison["shape_family_id"])
    listed = Set{String}()
    for per_size in comparison["per_size_classes"]
      size_id = String(per_size["size_id"])
      size_id in series_sizes || error(
        "Fusion comparison size is absent from Modular per_size_records.",
      )
      String(record_by_id[size_id]["shape_family_id"]) == family || error(
        "Fusion comparison shape family disagrees with its per-size record.",
      )
      size_id in listed && error("Fusion comparison repeats a size.")
      push!(listed, size_id)
    end
    for omitted in comparison["omitted_sizes"]
      String(omitted["size_id"]) in listed || error(
        "Fusion omitted-size record is absent from its per-size class ledger.",
      )
    end
  end

  validate_modular_series_semantics(data, records, record_by_id)
  validate_modular_series_parent_projection(records, s_by_size, t_by_size)
  validate_modular_series_numeric_replay(data, s_by_size, t_by_size)

  required_parents = Set{Tuple{String, String, String, String}}()
  ground_binding === nothing || push!(
    required_parents,
    parent_identity(parent_reference(ground_binding, "ground_space_series")),
  )
  for size_id in series_sizes
    for binding in vcat(get(s_by_size, size_id, Any[]), get(t_by_size, size_id, Any[]))
      push!(required_parents, parent_identity(parent_reference(binding, "modular series input")))
    end
  end
  validation_parents = [
    parent for parent in artifact["parent_artifacts"]
    if String(parent["artifact_type"]) == "validation-report-v1"
  ]
  length(validation_parents) <= 1 || error(
    "Modular data series repeats its alignment validation parent.",
  )
  actual_parents = Set(
    parent_identity(parent) for parent in artifact["parent_artifacts"]
    if String(parent["artifact_type"]) != "validation-report-v1"
  )
  actual_parents == required_parents || error(
    "Modular data series direct parents differ from the current ground/S/T inputs.",
  )
  return artifact
end

function project_modular_data(
  system_sizes, modular_s_bindings, modular_t_bindings, modular_route_bindings,
  modular_series_binding, ground_ids, ground_context, ground_binding,
  validation_binding,
)
  s_by_size = Dict{String, Vector{Any}}()
  t_by_size = Dict{String, Vector{Any}}()
  size_context = Dict{String, Any}(String(id) => context for (id, context) in ground_context)
  for (index, binding) in enumerate(modular_s_bindings)
    id = binding_size_id(binding, "modular_s[$(index)]")
    register_size_context!(size_context, binding, id, ground_context, "modular_s[$(index)]")
    artifact, _, _ = binding_parts(
      binding, "modular_s[$(index)]"; expected_types = ["modular-s-v1", "modular-s-v2"],
    )
    expected_ground_id = get(ground_ids, id, nothing)
    validate_modular_size_binding(binding, artifact, expected_ground_id, "modular_s[$(index)]")
    push!(get!(s_by_size, id, Any[]), binding)
  end
  for (index, binding) in enumerate(modular_t_bindings)
    id = binding_size_id(binding, "modular_t[$(index)]")
    register_size_context!(size_context, binding, id, ground_context, "modular_t[$(index)]")
    artifact, _, _ = binding_parts(
      binding, "modular_t[$(index)]"; expected_types = ["modular-t-v1"],
    )
    expected_ground_id = get(ground_ids, id, nothing)
    validate_modular_size_binding(binding, artifact, expected_ground_id, "modular_t[$(index)]")
    push!(get!(t_by_size, id, Any[]), binding)
  end
  length(modular_route_bindings) <= 1 || error(
    "A numerical campaign may bind at most one modular-route-v1 artifact.",
  )
  route_binding = isempty(modular_route_bindings) ? nothing : only(modular_route_bindings)
  if route_binding !== nothing
    artifact, _, _ = binding_parts(
      route_binding, "modular_route"; expected_types = ["modular-route-v1"],
    )
    validate_modular_route_binding(
      route_binding, artifact, ground_binding, "modular_route",
    )
  end
  validate_route_modalities(
    route_binding, modular_s_bindings, modular_t_bindings,
    modular_series_binding, validation_binding,
  )
  validate_modular_series_provenance(
    modular_series_binding, system_sizes, size_context, s_by_size, t_by_size, ground_binding,
  )
  size_ids = unique(vcat(
    String.(system_sizes), collect(keys(s_by_size)), collect(keys(t_by_size)),
  ))
  sort!(size_ids; by = size_id -> haskey(size_context, size_id) ? (
    0,
    size_context[size_id].shape_family_id,
    size_context[size_id].size_metric_value,
    size_context[size_id].N_sites,
    size_id,
  ) : (1, "", 0.0, 0, size_id))
  per_size = Any[]
  for size_id in size_ids
    route = route_applicability(route_binding)
    s = project_s_for_size(
      get(s_by_size, size_id, Any[]), size_id; missing_status = route.s_missing,
    )
    t = project_t_for_size(
      get(t_by_size, size_id, Any[]); missing_status = route.t_missing,
    )
    fusion = project_fusion_for_size(
      get(s_by_size, size_id, Any[]); missing_status = route.fusion_missing,
    )
    sources = Any[]
    for binding in vcat(
      get(s_by_size, size_id, Any[]), get(t_by_size, size_id, Any[]),
      route_binding === nothing ? Any[] : [route_binding],
    )
      push!(sources, source_reference(binding, "/data", "modular source"))
    end
    push!(per_size, Dict{String, Any}(
      "size_id" => size_id,
      "shape_family_id" => haskey(size_context, size_id) ?
        size_context[size_id].shape_family_id : nothing,
      "size_metric_value" => haskey(size_context, size_id) ?
        size_context[size_id].size_metric_value : nothing,
      "N_sites" => haskey(size_context, size_id) ? size_context[size_id].N_sites : nothing,
      "route" => Dict{String, Any}(
        "value" => route.route,
        "source" => route.source,
      ),
      "s" => s,
      "t" => t,
      "fusion" => fusion,
      "source_artifacts" => unique_sources(sources),
    ))
  end
  size_dependence = modular_series_projection(modular_series_binding)
  reported = any(record ->
    String(record["s"]["status"]) in ("AVAILABLE", "AMBIGUOUS") ||
    String(record["t"]["status"]) in ("AVAILABLE", "AMBIGUOUS") ||
    String(record["fusion"]["status"]) in ("AVAILABLE", "AMBIGUOUS"), per_size)
  complete = !isempty(per_size) && all(record ->
    String(record["s"]["status"]) in ("AVAILABLE", "NOT_APPLICABLE") &&
    String(record["t"]["status"]) in ("AVAILABLE", "NOT_APPLICABLE") &&
    String(record["fusion"]["status"]) in ("AVAILABLE", "NOT_APPLICABLE"), per_size) &&
    String(size_dependence["status"]) == "AVAILABLE"
  status = !reported ? "UNAVAILABLE" : complete ? "COMPLETE" : "PARTIAL"
  return Dict{String, Any}(
    "status" => status,
    "per_size" => per_size,
    "size_dependence" => size_dependence,
  )
end

function collect_bindings(
  ground_binding, scaling_binding, s_bindings, t_bindings, route_bindings, series_binding,
  validation_binding,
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
  normalized = replace(String(binding["path"]), '\\' => '/')
  matched = match(
    r"^lattice_numerics/work/[^/]+/(ed|dmrg)/([^/]+)/(?:inputs/model|outputs)/",
    normalized,
  )
  matched === nothing && error("$(label) path is outside a canonical run tree.")
  method = String(matched.captures[1])
  run_id = String(matched.captures[2])
  String(artifact["method"]) == method || error(
    "$(label) method differs from its repository path.",
  )
  String(artifact["run_id"]) == run_id || error(
    "$(label) run ID differs from its repository path.",
  )
  return run_id
end

function validate_source_consistency(bindings, expected_snapshot, allowed_run_ids)
  parent_by_id = Dict{String, Any}()
  allowed = Set(String.(allowed_run_ids))
  for (binding, label) in bindings
    artifact, _, _ = binding_parts(binding, label)
    String(artifact["model_snapshot_sha256"]) == expected_snapshot ||
      error("$(label) binds a different model snapshot.")
    run_id = binding_run_identity(binding, artifact, label)
    run_id in allowed || error("$(label) binds an undeclared run ID.")
    parent = parent_reference(binding, label)
    id = String(parent["artifact_id"])
    if haskey(parent_by_id, id)
      all(String(parent_by_id[id][key]) == String(parent[key]) for key in (
        "artifact_type", "artifact_id", "path", "sha256",
      )) || error("Conflicting references bind the same summary parent artifact ID.")
    else
      parent_by_id[id] = parent
    end
  end
  return sort!(collect(values(parent_by_id)); by = parent -> (
    String(parent["artifact_type"]), String(parent["artifact_id"]), String(parent["path"]),
  ))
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
  require_fields(
    metadata,
    [
      "summary_id", "model_id", "model_snapshot_sha256", "run_or_campaign_ids",
      "system_sizes",
    ],
    "summary metadata",
  )
  snapshot = String(metadata["model_snapshot_sha256"])
  occursin(r"^[0-9a-f]{64}$", snapshot) || error("Summary model snapshot SHA-256 is invalid.")
  summary_id = validated_identifier(metadata["summary_id"], "Summary ID"; envelope = true)
  model_id = validated_identifier(metadata["model_id"], "Summary model ID")
  run_ids = sort!(unique([
    validated_identifier(value, "Summary run or campaign ID"; envelope = true)
    for value in metadata["run_or_campaign_ids"]
  ]))
  system_sizes = sort!(unique([
    validated_identifier(value, "Summary system-size ID"; envelope = true)
    for value in metadata["system_sizes"]
  ]))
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
  if ground_space_series === nothing
    isempty(ground_sizes) || error("Ground projection exists without ground-space-series-v1.")
  else
    ground_sizes == declared_sizes || error(
      "Ground-space series must cover exactly the system sizes declared by summary metadata.",
    )
  end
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
    modular_data_series, ground_ids, ground_context, ground_space_series,
    evidence_validation,
  )
  Set(String(record["size_id"]) for record in modular["per_size"]) == declared_sizes ||
    error("Modular bindings contain a size absent from summary metadata.")
  validation_gate = project_validation_gate(evidence_validation, scientific_bindings)
  generation_status = if ground["status"] == "UNAVAILABLE" && modular["status"] == "UNAVAILABLE"
    "UNAVAILABLE"
  elseif ground["status"] == "COMPLETE" && modular["status"] == "COMPLETE"
    "COMPLETE"
  else
    "PARTIAL"
  end
  generation_status == "COMPLETE" && validation_gate["status"] != "AVAILABLE" &&
    (generation_status = "PARTIAL")
  return Dict{String, Any}(
    "summary_id" => summary_id,
    "model_id" => model_id,
    "run_or_campaign_ids" => run_ids,
    "system_sizes" => system_sizes,
    "generation_status" => generation_status,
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
  reserved_controls = Set([
    "summary_ratio_replay_relative_tolerance",
    "summary_ratio_replay_absolute_tolerance",
  ])
  any(control ->
    control isa AbstractDict && String(get(control, "name", "")) in reserved_controls,
    numerical_controls,
  ) && error("Numerical summary replay controls are implementation-owned.")
  control_names = String[
    String(get(control, "name", "")) for control in numerical_controls
    if control isa AbstractDict
  ]
  length(control_names) == length(unique(control_names)) || error(
    "Numerical summary numerical-control names must be unique.",
  )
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
    "Numerical summary run ID";
    envelope = true,
  )
  run_id in Set(String.(data["run_or_campaign_ids"])) || error(
    "Numerical summary run_id must be one of data.run_or_campaign_ids.",
  )
  method = String(get(metadata, "method", "common"))
  method in ("common", "ed", "dmrg") || error(
    "Numerical summary method must be common, ed, or dmrg.",
  )
  parent_ids = String[String(parent["artifact_id"]) for parent in parent_artifacts]
  length(parent_ids) == length(unique(parent_ids)) || error(
    "Numerical summary direct parent artifact IDs must be unique.",
  )
  payloads = Any[get(metadata, "payloads", Any[])...]
  payload_roles = String[String(payload["role"]) for payload in payloads]
  length(payload_roles) == length(unique(payload_roles)) || error(
    "Numerical summary payload roles must be unique.",
  )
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
    bindings, String(metadata["model_snapshot_sha256"]),
    String.(metadata["run_or_campaign_ids"]),
  )
  merged_metadata = Dict{String, Any}(String(key) => value for (key, value) in envelope_metadata)
  merged_metadata["model_snapshot_sha256"] = String(metadata["model_snapshot_sha256"])
  return numerical_summary_envelope(data; metadata = merged_metadata, parent_artifacts = parents)
end

end
