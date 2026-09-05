module NumericalSummary

using SHA
import JSON3
using ..LowEnergyManifoldCandidates: candidate_branch_lineage

include(joinpath(@__DIR__, "..", "topology", "VerlindeBranches.jl"))
using .VerlindeBranches: validate_fusion_rules_artifact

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
const MODULAR_SERIES_STATUSES = Set([
  "COMPARED", "PARTIAL", "AMBIGUOUS", "INCONSISTENT", "INSUFFICIENT_DATA",
  "UNRESOLVED",
])
const MODULAR_MATRIX_COMPARISON_STATUSES = Set([
  "COMPARED", "AMBIGUOUS", "INSUFFICIENT_DATA", "UNRESOLVED",
])
const MODULAR_FUSION_COMPARISON_STATUSES = Set([
  "STABLE", "AMBIGUOUS", "INCONSISTENT", "INSUFFICIENT_DATA", "UNRESOLVED",
])
const RATIO_RTOL = 1.0e-12
const RATIO_ATOL = 1.0e-14
const IDENTIFIER_PATTERN = r"^[a-zA-Z0-9][a-zA-Z0-9._-]*$"
const ENVELOPE_IDENTIFIER_PATTERN = r"^[a-z0-9][a-z0-9._-]*$"
const RUN_PAYLOAD_PATTERN = r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/(?:(?:inputs/model)|outputs)/[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$"

string_dict(value) = Dict{String, Any}(String(key) => child for (key, child) in pairs(value))
artifact_data(artifact) = haskey(artifact, "data") ? artifact["data"] : artifact
planned_ground_id(candidate) = get(candidate, "planned_ground_space_artifact_id", get(candidate, "ground_space_artifact_id", nothing))
function candidate_follow_up_execution(branch)
  failed = findfirst(key -> branch[key]["evaluation_state"] == "FAILED", ("s", "t", "fusion"))
  failed === nothing || return (state = "FAILED", reason = branch[("s", "t", "fusion")[failed]]["reason_code"])
  any(key -> branch[key]["evaluation_state"] == "COMPLETED", ("s", "t", "fusion")) &&
    return (state = "COMPLETED", reason = "CALCULATION_COMPLETED")
  return (state = branch["s"]["evaluation_state"], reason = branch["s"]["reason_code"])
end

function authenticated_summary_resolver(bindings; repository_root = nothing)
  supplied = Dict{Tuple{String, String, String, String}, Any}()
  for (binding, label) in bindings
    reference = parent_reference(binding, label)
    supplied[parent_identity(reference)] = binding["artifact"]
  end
  cache = Dict{Tuple{String, String, String, String}, Any}()
  function resolve(reference)
    identity = parent_identity(reference)
    haskey(cache, identity) && return cache[identity]
    forbidden_source(reference["artifact_type"]; path = reference["path"]) && error("Forbidden lineage parent.")
    occursin(RUN_PAYLOAD_PATTERN, String(reference["path"])) || error("Invalid lineage parent path.")
    document = if repository_root === nothing
      haskey(supplied, identity) || error("Candidate lineage lacks an authenticated parent binding.")
      supplied[identity]
    else
      root = realpath(repository_root)
      path = joinpath(root, String(reference["path"]))
      isfile(path) || error("Candidate lineage parent file is missing.")
      startswith(realpath(path), root * "/") || error("Candidate lineage parent escapes the repository.")
      bytes = read(path)
      bytes2hex(sha256(bytes)) == reference["sha256"] || error("Candidate lineage parent hash differs from file bytes.")
      loaded = JSON3.read(String(bytes), Dict{String, Any})
      haskey(supplied, identity) && !isequal(supplied[identity], loaded) && error("Inline parent differs from sealed file.")
      loaded
    end
    document["artifact_id"] == reference["artifact_id"] && document["artifact_type"] == reference["artifact_type"] ||
      error("Candidate lineage parent identity differs from its reference.")
    cache[identity] = document
    return document
  end
  repository_root === nothing || foreach(identity -> resolve(Dict(zip(("artifact_type", "artifact_id", "path", "sha256"), identity))), keys(supplied))
  return resolve
end

function sealed_candidate_state!(section, validation_binding, candidate, size_id, observable)
  validation_binding === nothing && error("Candidate states require sealed validation evidence.")
  checks = validation_binding["artifact"]["data"]["checks"]
  matches = [(index, check["observed"]) for (index, check) in enumerate(checks)
    if get(check, "check_id", "") == "candidate_follow_up_state_v1" && get(check, "status", "") == "PASS" &&
      get(get(check, "observed", Dict()), "size_id", nothing) == size_id &&
      get(get(check, "observed", Dict()), "candidate_id", nothing) == candidate["candidate_id"] &&
      get(get(check, "observed", Dict()), "observable", nothing) == observable]
  length(matches) == 1 || error("Every candidate observable requires one sealed state record.")
  index, state = only(matches)
  state["dimension"] == candidate["dimension"] || error("Sealed state has another candidate dimension.")
  require_fields(state, ["evaluation_state", "result_state", "reason_code"], "Sealed candidate state")
  state["evaluation_state"] in ("NOT_REQUESTED", "NOT_RUN", "COMPLETED", "FAILED") || error("Invalid candidate evaluation state.")
  state["result_state"] in ("AVAILABLE", "AMBIGUOUS", "QUALITY_CHECK_FAILED", "UNRESOLVED", "NOT_APPLICABLE") || error("Invalid candidate result state.")
  occursin(r"^[A-Z][A-Z0-9_]*$", String(state["reason_code"])) || error("Invalid candidate reason code.")
  if section["evaluation_state"] == "COMPLETED"
    all(key -> state[key] == section[key], ("evaluation_state", "result_state", "reason_code")) ||
      error("Sealed state contradicts the completed scientific result.")
  else
    state["evaluation_state"] == "COMPLETED" && error("Completed candidate state lacks its scientific result.")
    state["result_state"] in ("AVAILABLE", "AMBIGUOUS", "QUALITY_CHECK_FAILED") && error("An uncompleted state cannot claim a scientific result.")
  end
  for key in ("evaluation_state", "result_state", "reason_code")
    section[key] = state[key]
  end
  section["state_source"] = source_reference(validation_binding, "/data/checks/$(index - 1)/observed", "Candidate state")
  return section
end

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
    coverage = String(get(metric, "sector_coverage_status", "UNRESOLVED"))
    trusted_coverage = coverage in ("COMPLETE_FINITE_SPACE", "LOW_ENERGY_COVERED")

    ratio = nothing
    status = "INSUFFICIENT_DATA"
    if coverage == "INCOMPLETE"
      status = "INSUFFICIENT_DATA"
    elseif coverage == "UNRESOLVED"
      status = "UNRESOLVED"
    elseif !trusted_coverage
      error("Unsupported sector coverage status $(coverage) for $(size_id).")
    elseif !excluded
      status = "INSUFFICIENT_DATA"
    elseif q == 1
      status = "NOT_APPLICABLE"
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
    if trusted_coverage && q > 1 && excluded && source_upper !== nothing &&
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
  trusted_records = [
    record for record in records
    if String(record["status"]) in ("REPORTED", "NOT_APPLICABLE")
  ]
  all_records_trusted = length(trusted_records) == length(records)
  trend_status = ratio_quantity === nothing || !all_records_trusted ? "INSUFFICIENT_DATA" :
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
  for record in trusted_records
    family = String(record["shape_family_id"])
    family_counts[family] = get(family_counts, family, 0) + 1
  end
  comparable = shape_family_handling == "JOINT_EXPLICIT_MODEL" ? length(trusted_records) >= 2 :
    any(count >= 2 for count in values(family_counts))
  dependence_status = comparable ? "AVAILABLE" :
    any(record -> String(record["status"]) == "UNRESOLVED", records) ?
      "UNRESOLVED" : "INSUFFICIENT_DATA"
  limitations = copy(trend_limitations)
  size_metric === nothing && push!(limitations, "size metric identity is unavailable")
  all_records_trusted || push!(
    limitations, "some ground-state results lack enough evidence for a complete comparison",
  )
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
      "degeneracy_consistency" => all_records_trusted ?
        String(get(data, "dimension_consistency", "UNRESOLVED")) : "UNRESOLVED",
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

function validate_modular_size_binding(binding, artifact, expected_ground_id, label; lineage_resolver = nothing)
  ground_id = if expected_ground_id === nothing
    haskey(binding, "ground_space_artifact_id") || error("$(label) lacks a ground-space ID.")
    String(binding["ground_space_artifact_id"])
  else
    String(expected_ground_id)
  end
  haskey(binding, "ground_space_artifact_id") &&
    String(binding["ground_space_artifact_id"]) != ground_id &&
    error("$(label) explicit ground-space ID disagrees with the ground-space series.")
  if lineage_resolver !== nothing
    branch = candidate_branch_lineage(artifact, lineage_resolver)
    branch !== nothing && branch.ground_space_artifact_id == ground_id || error("$(label) has another candidate lineage.")
    return ground_id
  end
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

# Execution and scientific acceptance are independent. In particular an
# independently evaluated fusion result remains completed when every branch fails.
function evaluation_projection!(section, bindings; observable, missing_reason = nothing)
  data = [artifact_data(binding["artifact"]) for binding in bindings]
  evaluated = observable == "fusion" ? any(item ->
    get(get(item, "request_state", Dict()), "evaluated", false) === true, data) : !isempty(data)
  requested = isempty(data) || any(item ->
    get(get(item, "request_state", Dict()), "requested", true) === true, data)
  status = String(section["status"])
  result = status in ("AVAILABLE", "AMBIGUOUS", "NOT_APPLICABLE") ? status :
    evaluated && (status == "UNAVAILABLE" || get(section, "quality_status", nothing) in
      ("FAIL", "OUTPUT_INVALID")) ? "QUALITY_CHECK_FAILED" : "UNRESOLVED"
  evaluation = evaluated ? "COMPLETED" : requested ? "NOT_RUN" : "NOT_REQUESTED"
  reason = !requested ? "NOT_REQUESTED" : result == "QUALITY_CHECK_FAILED" ?
    "QUALITY_CHECK_FAILED" : result in ("AVAILABLE", "AMBIGUOUS") ? "RESULT_REPORTED" :
    missing_reason !== nothing && !evaluated ? String(missing_reason) :
    observable == "t" && !evaluated ? "VALIDATED_MAPPING_CLASS_ACTION_UNAVAILABLE" :
    observable == "fusion" && !evaluated ? "VALIDATED_S_UNAVAILABLE" :
    "NUMERICAL_EVIDENCE_UNRESOLVED"
  section["evaluation_state"] = evaluation
  section["result_state"] = result
  section["reason_code"] = reason
  section["evaluation_refs"] = unique_source_refs(Any[
    source_reference(binding, "/data", "$(observable) evaluation") for binding in bindings
  ])
  return section
end

function project_s_for_size(bindings; missing_status = "INSUFFICIENT_DATA")
  isempty(bindings) && return Dict{String, Any}(
    "status" => String(missing_status), "quality_status" => nothing,
    "branch_ids" => String[], "representative_matrix" => nothing, "matrix_refs" => Any[],
  )
  evidence = Any[]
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
      alignment = data["blind_alignment_receipt"]
      pairing_status = String(pair["pairing_status"])
      matrix_replay = String(matrix_record["transformation_replay_status"])
      alignment_replay = String(alignment["alignment_replay_status"])
      alignment_status = String(alignment["status"])
      evaluation_status = String(evaluation["status"])
      quality = String(data["quality_status"])
      conditioning_status = String(pair["conditioning"]["status"])
      state = if quality == "OUTPUT_INVALID" || matrix_replay == "FAIL" ||
          alignment_replay == "FAIL" || evaluation_status == "FAIL" ||
          conditioning_status == "SINGULAR"
        "INVALID"
      elseif pairing_status in ("AMBIGUOUS", "UNRESOLVED") ||
          matrix_replay == "UNRESOLVED" || alignment_replay == "UNRESOLVED" ||
          alignment_status in ("AMBIGUOUS", "UNRESOLVED") ||
          evaluation_status == "UNRESOLVED" || quality in ("AMBIGUOUS", "UNRESOLVED") ||
          conditioning_status == "UNRESOLVED"
        "UNRESOLVED"
      elseif evaluation_status == "DIAGNOSTIC_ONLY" || quality == "DIAGNOSTIC_ONLY" ||
          conditioning_status == "ILL_CONDITIONED"
        "DIAGNOSTIC_ONLY"
      elseif pairing_status == "BLIND_VALID" && matrix_replay == "PASS" &&
          alignment_replay == "PASS" && alignment_status == "ALIGNED" &&
          evaluation_status == "PASS" && quality == "PASS" &&
          conditioning_status == "ACCEPTABLE"
        "USABLE"
      else
        "INVALID"
      end
      state == "USABLE" &&
        validate_complex_matrix(matrix_record["matrix"], "modular_s[$(index)] blind matrix")
      push!(evidence, Dict{String, Any}(
        "id" => String(pair["branch_pair_id"]),
        "matrix" => state == "USABLE" ? matrix_record["matrix"] : nothing,
        "quality" => quality,
        "state" => state,
        "ref" => source_reference(
          binding, "/data/matrix_records/blind_convention_aligned/matrix", "modular_s[$(index)]",
        ),
      ))
    else
      quality = String(data["quality_status"])
      state = quality == "PASS" ? "USABLE" : quality in ("AMBIGUOUS", "UNRESOLVED") ?
        "UNRESOLVED" : "INVALID"
      state == "USABLE" &&
        validate_complex_matrix(data["result_matrix"], "modular_s[$(index)] result matrix")
      push!(evidence, Dict{String, Any}(
        "id" => String(artifact["artifact_id"]),
        "matrix" => state == "USABLE" ? data["result_matrix"] : nothing,
        "quality" => quality,
        "state" => state,
        "ref" => source_reference(binding, "/data/result_matrix", "modular_s[$(index)]"),
      ))
    end
  end
  sort!(evidence; by = item -> (item["id"], source_ref_key(item["ref"])))
  usable = [item for item in evidence if item["state"] == "USABLE"]
  usable_ids = unique(String(item["id"]) for item in usable)
  states = Set(String(item["state"]) for item in evidence)
  status = length(usable_ids) > 1 ? "AMBIGUOUS" : !isempty(usable) ? "AVAILABLE" :
    "UNRESOLVED" in states ? "UNRESOLVED" :
    "DIAGNOSTIC_ONLY" in states ? "DIAGNOSTIC_ONLY" : "UNAVAILABLE"
  retained = isempty(usable) ? evidence : usable
  qualities = sort!(unique(String(item["quality"]) for item in retained))
  return Dict{String, Any}(
    "status" => status,
    "quality_status" => isempty(qualities) ? nothing : length(qualities) == 1 ? only(qualities) : "AMBIGUOUS",
    "branch_ids" => sort!(unique(String(item["id"]) for item in retained)),
    "representative_matrix" => status == "AVAILABLE" ? first(usable)["matrix"] : nothing,
    "matrix_refs" => unique_source_refs([item["ref"] for item in retained]),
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
  status = isempty(candidates) ? "UNRESOLVED" : length(candidates) == 1 ?
    (unique_result ? "AVAILABLE" : "UNRESOLVED") : "AMBIGUOUS"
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
  String(branch["finite_size_quality_grade"]["grade"]) in (
    "REFERENCE_GRADE", "FINITE_SIZE_ACCEPTABLE",
  ) || return false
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
  return true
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

function project_fusion_for_size(bindings; fusion_bindings = Any[], missing_status = "INSUFFICIENT_DATA")
  primary = Any[]
  evidence = Any[]
  receipt_states = String[]
  has_v2 = false
  independent_source_ids = Set{String}()
  for (index, binding) in enumerate(fusion_bindings)
    artifact, _, _ = binding_parts(binding, "fusion_rules[$(index)]"; expected_types = ["fusion-rules-v1"])
    data = artifact_data(artifact)
    source_id = data["source_s_artifact_id"]
    source_id === nothing || push!(independent_source_ids, String(source_id))
    outcome = String(data["outcome"])
    outcome in AVAILABILITY_STATUSES || error("Unknown fusion outcome $(outcome).")
    has_v2 = true
    push!(receipt_states, outcome == "UNRESOLVED" ? "UNRESOLVED" : "COMPLETE")
    isempty(data["branches"]) && push!(receipt_states, outcome)
    for (branch_index, branch) in enumerate(data["branches"])
      passed = String(branch["status"]) == "PASS" && outcome in ("AVAILABLE", "AMBIGUOUS")
      ref = source_reference(binding, "/data/branches/$(branch_index - 1)/rounded_fusion_table", "fusion_rules[$(index)]")
      state = passed ? "PRIMARY" : outcome == "DIAGNOSTIC_ONLY" ? "DIAGNOSTIC_ONLY" :
          String(branch["status"]) == "UNRESOLVED" ? "UNRESOLVED" : "UNAVAILABLE"
      push!(evidence, Dict{String, Any}("branch_id" => String(branch["branch_id"]), "state" => state, "ref" => ref))
      passed || continue
      push!(primary, Dict{String, Any}(
        "branch_id" => String(branch["branch_id"]),
        "class" => branch["fusion_ring_isomorphism_class"],
        "rules" => sparse_fusion_rules(branch["rounded_fusion_table"], "rounded fusion table"), "ref" => ref,
      ))
    end
  end
  for (index, binding) in enumerate(bindings)
    artifact, _, _ = binding_parts(
      binding, "modular_s[$(index)]"; expected_types = ["modular-s-v1", "modular-s-v2"],
    )
    String(artifact["artifact_id"]) in independent_source_ids && continue
    String(artifact["artifact_type"]) == "modular-s-v2" || continue
    has_v2 = true
    data = artifact_data(artifact)
    receipt = data["verlinde_enumeration_receipt"]
    receipt_status = String(receipt["status"])
    push!(receipt_states, receipt_status == "COMPLETE" && Bool(receipt["enumeration_complete"]) ?
      "COMPLETE" : "UNRESOLVED")
    for (branch_index, branch) in enumerate(get(data, "verlinde_branches", Any[]))
      is_primary = fusion_branch_primary(branch)
      branch_status = String(branch["branch_status"])
      check_statuses = String[String(branch[field]) for field in (
        "associativity_status", "conjugation_consistency_status", "commutativity_status",
      )]
      metric_statuses = String[
        String(metric["status"])
        for metric in branch["finite_size_quality_grade"]["evaluated_metrics"]
      ]
      state = if is_primary
        "PRIMARY"
      elseif branch_status == "FAIL"
        "UNAVAILABLE"
      elseif branch_status == "AMBIGUOUS" || "AMBIGUOUS" in check_statuses
        "AMBIGUOUS"
      elseif branch_status == "UNRESOLVED" || "UNRESOLVED" in check_statuses ||
          "UNRESOLVED" in metric_statuses || branch["identity_object"] === nothing
        "UNRESOLVED"
      elseif String(branch["evaluated_matrix_role"]) != "blind_convention_aligned" ||
          String(get(branch["finite_size_quality_grade"], "grade", "")) == "DIAGNOSTIC_ONLY"
        "DIAGNOSTIC_ONLY"
      else
        "UNAVAILABLE"
      end
      ref = source_reference(
        binding, "/data/verlinde_branches/$(branch_index - 1)/rounded_fusion_table",
        "modular_s[$(index)]",
      )
      push!(evidence, Dict{String, Any}(
        "branch_id" => String(branch["branch_id"]), "state" => state, "ref" => ref,
      ))
      is_primary || continue
      entry = Dict{String, Any}(
        "branch_id" => String(branch["branch_id"]),
        "class" => branch["fusion_ring_isomorphism_class"],
        "rules" => sparse_fusion_rules(branch["rounded_fusion_table"], "rounded fusion table"),
        "ref" => ref,
      )
      push!(primary, entry)
    end
  end
  sort!(primary; by = item -> (item["class"] === nothing, something(item["class"], ""), item["branch_id"], source_ref_key(item["ref"])))
  classes = sort!(unique(String(item["class"]) for item in primary if item["class"] !== nothing))
  rule_sets = Any[]
  for class_id in classes
    representative = first(filter(item -> item["class"] == class_id, primary))
    push!(rule_sets, Dict{String, Any}(
      "isomorphism_class" => class_id,
      "branch_id" => representative["branch_id"],
      "rules" => representative["rules"],
    ))
  end
  # Unclassified passing branches are independent tables, never one inferred class.
  for entry in primary
    entry["class"] === nothing || continue
    push!(rule_sets, Dict{String, Any}("isomorphism_class" => nothing,
      "branch_id" => entry["branch_id"], "rules" => entry["rules"]))
  end
  incomplete_enumeration = has_v2 && "UNRESOLVED" in receipt_states
  evidence_ids = unique(String(item["branch_id"]) for item in evidence)
  evidence_states = Set(String(item["state"]) for item in evidence)
  ambiguous_competition = "AMBIGUOUS" in evidence_states && length(evidence_ids) > 1
  unresolved_competition = "UNRESOLVED" in evidence_states
  uncertain_sibling = !isempty(primary) && (ambiguous_competition || unresolved_competition)
  if incomplete_enumeration || uncertain_sibling
    status = length(classes) > 1 || ambiguous_competition ? "AMBIGUOUS" : "UNRESOLVED"
    rule_sets = Any[]
  elseif isempty(primary)
    if !has_v2
      status = isempty(bindings) ? String(missing_status) : "UNRESOLVED"
    else
      states = union(Set(String(item["state"]) for item in evidence), Set(receipt_states))
      ambiguous_count = length(unique(
        String(item["branch_id"]) for item in evidence if item["state"] == "AMBIGUOUS"
      ))
      status = ambiguous_count > 0 && length(evidence_ids) > 1 ? "AMBIGUOUS" :
        "UNRESOLVED" in states || "AMBIGUOUS" in states || "UNRESOLVED" in receipt_states ?
          "UNRESOLVED" : "DIAGNOSTIC_ONLY" in states ? "DIAGNOSTIC_ONLY" :
          "INSUFFICIENT_DATA" in states ? "INSUFFICIENT_DATA" :
          "NOT_APPLICABLE" in states ? "NOT_APPLICABLE" : "UNAVAILABLE"
    end
  else
    status = length(classes) > 1 ? "AMBIGUOUS" : "AVAILABLE"
  end
  primary_reported = !isempty(primary) && !incomplete_enumeration && !uncertain_sibling
  retained = primary_reported ? primary : evidence
  result = Dict{String, Any}(
    "status" => status,
    "quality_status" => !primary_reported ?
      (status in ("AMBIGUOUS", "UNRESOLVED", "DIAGNOSTIC_ONLY") ? status : nothing) : "PASS",
    "branch_ids" => sort!(unique(String(item["branch_id"]) for item in retained)),
    "isomorphism_classes" => classes,
    "nonzero_rule_sets" => rule_sets,
    "table_refs" => primary_reported ? unique_source_refs([item["ref"] for item in primary]) : Any[],
  )
  if !isempty(fusion_bindings)
    evaluation_projection!(result, fusion_bindings; observable = "fusion")
  elseif has_v2
    evaluation_projection!(result, bindings; observable = "s")
  end
  return result
end

function validate_modular_route_binding(binding, artifact, ground_binding, label)
  ground_binding === nothing && error("$(label) requires its ground-space or branch-series parent.")
  expected = parent_reference(ground_binding, "ground_space_series")
  matches = [
    parent for parent in artifact["parent_artifacts"]
    if String(parent["artifact_type"]) == expected["artifact_type"]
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

function modular_series_aggregate_status(statuses)
  isempty(statuses) && return "INSUFFICIENT_DATA"
  "INCONSISTENT" in statuses && return "INCONSISTENT"
  "AMBIGUOUS" in statuses && return "AMBIGUOUS"
  all(==("COMPARED"), statuses) && return "COMPARED"
  all(==("INSUFFICIENT_DATA"), statuses) && return "INSUFFICIENT_DATA"
  "PARTIAL" in statuses && return "PARTIAL"
  "COMPARED" in statuses && return "PARTIAL"
  "UNRESOLVED" in statuses && return "UNRESOLVED"
  return "INSUFFICIENT_DATA"
end

function modular_series_row_status(row)
  statuses = String[
    String(row["s_status"]), String(row["t_status"]),
    String(row["fusion_class_status"]),
  ]
  "INCONSISTENT" in statuses && return "INCONSISTENT"
  "AMBIGUOUS" in statuses && return "AMBIGUOUS"
  all(status -> status in ("COMPARED", "STABLE"), statuses) && return "COMPARED"
  all(==("INSUFFICIENT_DATA"), statuses) && return "INSUFFICIENT_DATA"
  any(status -> status in ("COMPARED", "STABLE"), statuses) && return "PARTIAL"
  "UNRESOLVED" in statuses && return "UNRESOLVED"
  return "INSUFFICIENT_DATA"
end

function validate_modular_data_series_semantics(artifact_or_data)
  data = artifact_data(artifact_or_data)
  require_fields(data, [
    "per_size_records", "size_dependence", "size_metric", "shape_family_handling",
    "outcome", "limitations",
  ], "modular-data-series-v1 data")
  validate_finite_tree(data, "modular-data-series-v1 data")
  String(data["outcome"]) in MODULAR_SERIES_STATUSES ||
    error("Modular series has an invalid outcome.")
  records = data["per_size_records"]
  records isa AbstractVector || error("Modular series per_size_records must be an array.")
  record_by_id = Dict{String, Any}()
  for record in records
    require_fields(record, [
      "size_id", "shape_family_id", "size_metric_value", "N_sites",
      "fusion_ring_isomorphism_classes",
    ], "Modular series per-size record")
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
    String(family["status"]) in MODULAR_SERIES_STATUSES ||
      error("Modular size-dependence family has an invalid status.")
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
      String(row["status"]) in MODULAR_SERIES_STATUSES ||
        error("Modular reference-size row has an invalid status.")
      for status_field in ("s_status", "t_status")
        String(row[status_field]) in MODULAR_MATRIX_COMPARISON_STATUSES ||
          error("Modular reference-size row has an invalid $(status_field).")
      end
      String(row["fusion_class_status"]) in MODULAR_FUSION_COMPARISON_STATUSES ||
        error("Modular reference-size row has an invalid fusion_class_status.")
      size_id = String(row["size_id"])
      size_id != reference_id || error("A Modular comparison row cannot repeat its reference size.")
      size_id in seen_sizes && error("Modular reference-size rows repeat size $(size_id).")
      push!(seen_sizes, size_id)
      haskey(record_by_id, size_id) && String(record_by_id[size_id]["shape_family_id"]) == family_id ||
        error("Modular comparison row belongs to a different shape family.")
      for (field, status_field) in (("s_distance", "s_status"), ("t_distance", "t_status"))
        distance = row[field]
        if String(row[status_field]) == "COMPARED"
          distance !== nothing || error("COMPARED Modular matrices require a numerical distance.")
          finite_real(distance, "Modular $(field)") >= 0 || error("Modular distances must be nonnegative.")
        else
          distance === nothing || error("A numerical Modular distance requires COMPARED status.")
        end
      end
      row["t_distance"] === nothing || row["t_alignment"] !== nothing ||
        error("A T distance requires an explicit canonical-label alignment.")
      if row["t_alignment"] !== nothing
        String(row["t_status"]) == "COMPARED" ||
          error("A T alignment requires COMPARED status.")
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
      size_fusion_values = record_by_id[size_id]["fusion_ring_isomorphism_classes"]
      reference_fusion_values = record_by_id[reference_id]["fusion_ring_isomorphism_classes"]
      size_fusion_classes = sort!(unique(String(value) for value in size_fusion_values if value !== nothing))
      reference_fusion_classes = sort!(unique(String(value) for value in reference_fusion_values if value !== nothing))
      common_fusion_classes = sort!(collect(intersect(Set(size_fusion_classes), Set(reference_fusion_classes))))
      common_fusion_classes == sort!(unique(String.(row["common_fusion_classes"]))) ||
        error("Modular fusion comparison reports incorrect common classes.")
      expected_fusion_status = if isempty(size_fusion_values) || isempty(reference_fusion_values)
        "INSUFFICIENT_DATA"
      elseif any(isnothing, size_fusion_values) || any(isnothing, reference_fusion_values)
        "UNRESOLVED"
      elseif isempty(common_fusion_classes)
        "INCONSISTENT"
      elseif length(size_fusion_classes) == length(reference_fusion_classes) ==
             length(common_fusion_classes) == 1
        "STABLE"
      else
        "AMBIGUOUS"
      end
      String(row["fusion_class_status"]) == expected_fusion_status || error(
        "Modular fusion consistency requires the same unique rule class at both sizes.",
      )
      String(row["status"]) == modular_series_row_status(row) ||
        error("Modular reference-size row has an inconsistent aggregate status.")
    end
    String(family["status"]) == modular_series_aggregate_status(
      String[String(row["status"]) for row in rows],
    ) || error("Modular size-dependence family has an inconsistent aggregate status.")
  end
  String(data["outcome"]) == modular_series_aggregate_status(
    String[String(family["status"]) for family in families],
  ) || error("Modular series outcome disagrees with its size-dependence families.")
  return true
end

function validate_modular_series_evidence(artifact, parent_bindings)
  allowed = Set(["ground-space-series-v1", "modular-s-v1", "modular-s-v2", "modular-t-v1",
    "fusion-rules-v1", "validation-report-v1"])
  bindings_by_id = Dict{String, Any}()
  s_aliases = Dict{String, Vector{Any}}()
  fusion_by_size = Dict{String, Vector{Any}}()
  records = artifact_data(artifact)["per_size_records"]
  size_ids = Set(String(record["size_id"]) for record in records)
  for binding in parent_bindings
    source = binding["artifact"]
    kind, id = String(source["artifact_type"]), String(source["artifact_id"])
    kind in allowed || error("Modular series has an unrelated direct parent type.")
    haskey(bindings_by_id, id) && error("Modular series repeats a direct parent identity.")
    bindings_by_id[id] = binding
    if kind in ("modular-s-v1", "modular-s-v2")
      aliases = String[id]
      kind == "modular-s-v2" && push!(aliases, String(source["data"]["branch_pair"]["branch_pair_id"]))
      for alias in unique(aliases)
        push!(get!(s_aliases, alias, Any[]), binding)
      end
    elseif kind == "fusion-rules-v1"
      size_id = String(source["data"]["size_id"])
      size_id in size_ids || error("Fusion parent belongs to a size absent from the Modular series.")
      push!(get!(fusion_by_size, size_id, Any[]), binding)
    end
  end
  any(!isempty(record["t_candidate_ids"]) for record in records) ==
    any(binding["artifact"]["artifact_type"] == "modular-t-v1" for binding in parent_bindings) ||
    error("Modular T evidence does not match its typed T parents.")
  # Replay each independent result against the exact S file already bound as
  # a direct series parent. A class string is never its own source evidence.
  for fusions in values(fusion_by_size), binding in fusions
    fusion = binding["artifact"]
    source_id = fusion["data"]["source_s_artifact_id"]
    source = if source_id === nothing
      nothing
    else
      haskey(bindings_by_id, String(source_id)) || error("Fusion parent lacks its direct Modular S source.")
      source_binding = bindings_by_id[String(source_id)]
      length(fusion["parent_artifacts"]) == 1 &&
        parent_identity(only(fusion["parent_artifacts"])) == parent_identity(parent_reference(source_binding, "fusion S source")) ||
        error("Fusion parent does not bind the exact Modular S file used by the series.")
      source_binding["artifact"]
    end
    validate_fusion_rules_artifact(fusion, source)
  end
  source_sizes = Dict{String, String}()
  for record in records
    size_id = String(record["size_id"])
    s_bindings = Any[]
    for id in record["s_record_ids"]
      matches = get(s_aliases, String(id), Any[])
      length(matches) == 1 || error("Modular S record ID lacks one exact typed S parent.")
      push!(s_bindings, only(matches))
    end
    s_ids = Set(String(binding["artifact"]["artifact_id"]) for binding in s_bindings)
    has_s_records = !isempty(s_ids)
    fusions = get(fusion_by_size, size_id, Any[])
    fusion_ids = Set(String(binding["artifact"]["artifact_id"]) for binding in fusions)
    requested_ids = get(record, "fusion_source_ids", nothing)
    legacy = Any[]
    if requested_ids === nothing
      # Historical source inference is limited to actual v2 embedded Verlinde
      # parents selected by this size's S record IDs.
      if !isempty(record["fusion_ring_isomorphism_classes"]) || record["fusion_status"] != "INSUFFICIENT_DATA"
        append!(legacy, [binding for binding in s_bindings if binding["artifact"]["artifact_type"] == "modular-s-v2"])
      end
    else
      ids = String.(requested_ids)
      length(ids) == length(unique(ids)) || error("Fusion source IDs must be unique.")
      issubset(fusion_ids, Set(ids)) || error("Modular series omits a supplied fusion result for this size.")
      for id in ids
        id in fusion_ids && continue
        haskey(bindings_by_id, id) && (!has_s_records || id in s_ids) &&
          bindings_by_id[id]["artifact"]["artifact_type"] == "modular-s-v2" ||
          error("Fusion source ID is missing, belongs to another size, or lacks embedded Verlinde evidence.")
        push!(legacy, bindings_by_id[id])
        push!(s_ids, id)
      end
    end
    for fusion in fusions
      source_id = fusion["artifact"]["data"]["source_s_artifact_id"]
      source_id === nothing && continue
      !has_s_records || String(source_id) in s_ids || error("Fusion source disagrees with this size's Modular S records.")
      push!(s_ids, String(source_id))
    end
    for id in s_ids
      get(source_sizes, id, size_id) == size_id || error("A Modular S source is assigned to different physical sizes.")
      source_sizes[id] = size_id
    end
    projected = project_fusion_for_size(legacy; fusion_bindings = fusions)
    status = String(projected["status"])
    classes = Any[]
    if status in ("AVAILABLE", "AMBIGUOUS")
      append!(classes, projected["isomorphism_classes"])
      any(rule["isomorphism_class"] === nothing for rule in projected["nonzero_rule_sets"]) && push!(classes, nothing)
    end
    record["fusion_ring_isomorphism_classes"] == classes || error("Modular fusion classes differ from their complete bound source results.")
    String(record["fusion_status"]) == status || error("Modular fusion availability differs from its bound source results.")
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
  validate_modular_series_evidence(artifact, parent_bindings)
  return true
end

function validate_modular_series_provenance(
    series_binding, system_sizes, size_context, s_by_size, t_by_size, fusion_by_size, ground_binding,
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
  for bindings in values(fusion_by_size), binding in bindings
    push!(required, parent_identity(parent_reference(binding, "fusion input")))
  end
  actual = Set(
    parent_identity(parent) for parent in artifact["parent_artifacts"]
    if String(parent["artifact_type"]) != "validation-report-v1"
  )
  actual == required || error("Modular series direct parents differ from current scientific inputs.")
  bindings = Any[]
  ground_binding === nothing || push!(bindings, ground_binding)
  for by_size in (s_by_size, t_by_size, fusion_by_size), size_bindings in values(by_size)
    append!(bindings, size_bindings)
  end
  validate_modular_series_evidence(artifact, bindings)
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
  status = outcome in ("COMPARED", "INCONSISTENT", "PARTIAL") ? "AVAILABLE" :
    outcome == "AMBIGUOUS" ? "AMBIGUOUS" :
    outcome == "INSUFFICIENT_DATA" ? "INSUFFICIENT_DATA" :
    outcome == "UNRESOLVED" ? "UNRESOLVED" :
    error("Unsupported modular-data-series outcome $(outcome).")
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

display_size_key(record) = (
  Float64(record["size_metric_value"]), Int(record["N_sites"]), String(record["size_id"]),
)

# Null is lack of a class, not a shared class identifier. The branch/size keys
# below are presentation bookkeeping and carry no equivalence assertion.
fusion_display_key(family, size_id, rule_set) = rule_set["isomorphism_class"] === nothing ?
  (String(family), nothing, String(size_id), String(rule_set["branch_id"])) :
  (String(family), String(rule_set["isomorphism_class"]), nothing, nothing)

function representative_display_selection(per_size)
  families = sort!(unique(
    String(record["shape_family_id"]) for record in per_size
    if record["shape_family_id"] !== nothing
  ))
  s_size_by_family = Dict{String, String}()
  t_size_by_family = Dict{String, String}()
  fusion_size_by_result = Dict{Tuple, String}()
  representatives = Any[]
  for family in families
    family_records = [record for record in per_size if record["shape_family_id"] == family]
    ready = [
      record for record in family_records
      if any(
        observable -> String(record[observable]["status"]) in ("AVAILABLE", "AMBIGUOUS"),
        ("s", "t", "fusion"),
      )
    ]
    if !isempty(ready)
      representative = last(sort(ready; by = display_size_key))
      push!(representatives, Dict{String, Any}(
        "shape_family_id" => family,
        "size_id" => String(representative["size_id"]),
      ))
    end
    for (observable, selected_by_family) in (
      ("s", s_size_by_family), ("t", t_size_by_family),
    )
      ready = [
        record for record in family_records
        if record[observable]["representative_matrix"] !== nothing
      ]
      isempty(ready) && continue
      selected = last(sort(ready; by = display_size_key))
      size_id = String(selected["size_id"])
      selected_by_family[family] = size_id
    end
    for record in family_records
      for rule_set in record["fusion"]["nonzero_rule_sets"]
        result_key = fusion_display_key(family, record["size_id"], rule_set)
        if !haskey(fusion_size_by_result, result_key)
          fusion_size_by_result[result_key] = String(record["size_id"])
          continue
        end
        current_id = fusion_size_by_result[result_key]
        current = only(item for item in family_records if String(item["size_id"]) == current_id)
        display_size_key(record) > display_size_key(current) &&
          (fusion_size_by_result[result_key] = String(record["size_id"]))
      end
    end
  end
  return (
    representatives = representatives,
    s_size_by_family = s_size_by_family,
    t_size_by_family = t_size_by_family,
    fusion_size_by_result = fusion_size_by_result,
  )
end

function retain_representative_display_data!(per_size, selection)
  for record in per_size
    family = record["shape_family_id"]
    family_id = family === nothing ? nothing : String(family)
    size_id = String(record["size_id"])
    if family_id === nothing || get(selection.s_size_by_family, family_id, nothing) != size_id
      record["s"]["representative_matrix"] = nothing
    end
    if family_id === nothing || get(selection.t_size_by_family, family_id, nothing) != size_id
      record["t"]["representative_matrix"] = nothing
    end
    record["fusion"]["nonzero_rule_sets"] = Any[
      rule_set for rule_set in record["fusion"]["nonzero_rule_sets"]
      if family_id !== nothing && get(
        selection.fusion_size_by_result,
        fusion_display_key(family_id, size_id, rule_set),
        nothing,
      ) == size_id
    ]
  end
  return per_size
end

function project_modular_data(
  system_sizes, modular_s_bindings, modular_t_bindings, modular_route_bindings,
  modular_series_binding, ground_ids, ground_context, ground_binding, validation_binding, fusion_bindings; lineage_resolver = nothing,
)
  s_by_size = Dict{String, Vector{Any}}()
  t_by_size = Dict{String, Vector{Any}}()
  fusion_by_size = Dict{String, Vector{Any}}()
  contexts = Dict{String, Any}(String(id) => context for (id, context) in ground_context)
  for (index, binding) in enumerate(modular_s_bindings)
    size_id = binding_size_id(binding, "modular_s[$(index)]")
    register_size_context!(contexts, binding, size_id, ground_context, "modular_s[$(index)]")
    artifact, _, _ = binding_parts(
      binding, "modular_s[$(index)]"; expected_types = ["modular-s-v1", "modular-s-v2"],
    )
    validate_modular_size_binding(binding, artifact, get(ground_ids, size_id, nothing), "modular_s[$(index)]"; lineage_resolver)
    push!(get!(s_by_size, size_id, Any[]), binding)
  end
  for (index, binding) in enumerate(modular_t_bindings)
    size_id = binding_size_id(binding, "modular_t[$(index)]")
    register_size_context!(contexts, binding, size_id, ground_context, "modular_t[$(index)]")
    artifact, _, _ = binding_parts(binding, "modular_t[$(index)]"; expected_types = ["modular-t-v1"])
    validate_modular_size_binding(binding, artifact, get(ground_ids, size_id, nothing), "modular_t[$(index)]"; lineage_resolver)
    push!(get!(t_by_size, size_id, Any[]), binding)
  end
  for (index, binding) in enumerate(fusion_bindings)
    artifact, _, _ = binding_parts(binding, "fusion_rules[$(index)]"; expected_types = ["fusion-rules-v1"])
    size_id = String(artifact["data"]["size_id"])
    haskey(binding, "size_id") && String(binding["size_id"]) != size_id && error("Fusion size binding differs from its data.")
    register_size_context!(contexts, binding, size_id, ground_context, "fusion_rules[$(index)]")
    source_id = artifact["data"]["source_s_artifact_id"]
    source_matches = [candidate for candidate in get(s_by_size, size_id, Any[])
      if candidate["artifact"]["artifact_id"] == source_id]
    if source_id !== nothing
      length(source_matches) == 1 || error("Fusion requires its validated S input at the same size.")
      source_binding = only(source_matches)
      source_ref = parent_reference(source_binding, "Fusion S source")
      length(artifact["parent_artifacts"]) == 1 &&
        parent_identity(only(artifact["parent_artifacts"])) == parent_identity(source_ref) ||
        error("Fusion S parent reference differs from the selected source.")
      validate_fusion_rules_artifact(artifact, source_binding["artifact"])
    else
      validate_fusion_rules_artifact(artifact)
    end
    push!(get!(fusion_by_size, size_id, Any[]), binding)
  end
  length(modular_route_bindings) <= 1 || error("A campaign may bind at most one modular-route-v1 artifact.")
  route_binding = isempty(modular_route_bindings) ? nothing : only(modular_route_bindings)
  if route_binding !== nothing
    artifact, _, _ = binding_parts(route_binding, "modular_route"; expected_types = ["modular-route-v1"])
    validate_modular_route_binding(route_binding, artifact, ground_binding, "modular_route")
  end
  validate_route_modalities(route_binding, modular_s_bindings, modular_t_bindings)
  validate_modular_series_provenance(
    modular_series_binding, system_sizes, contexts, s_by_size, t_by_size, fusion_by_size, ground_binding,
  )

  size_ids = unique(vcat(String.(system_sizes), collect(keys(s_by_size)), collect(keys(t_by_size)), collect(keys(fusion_by_size))))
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
      "fusion" => project_fusion_for_size(get(s_by_size, size_id, Any[]);
        fusion_bindings = get(fusion_by_size, size_id, Any[]), missing_status = route.fusion_missing),
    ))
    row = last(per_size)
    evaluation_projection!(row["s"], get(s_by_size, size_id, Any[]); observable = "s")
    evaluation_projection!(row["t"], get(t_by_size, size_id, Any[]); observable = "t")
    haskey(row["fusion"], "evaluation_state") || evaluation_projection!(
      row["fusion"], Any[]; observable = "fusion",
    )
  end
  display_selection = representative_display_selection(per_size)
  retain_representative_display_data!(per_size, display_selection)
  representatives = display_selection.representatives
  size_dependence = modular_series_projection(modular_series_binding)
  reported = any(record -> any(
    observable -> String(record[observable]["status"]) in ("AVAILABLE", "AMBIGUOUS"),
    ("s", "t", "fusion"),
  ), per_size)
  complete = !isempty(per_size) && all(record -> all(
    observable -> String(record[observable]["status"]) in ("AVAILABLE", "NOT_APPLICABLE"),
    ("s", "t", "fusion"),
  ), per_size) && String(size_dependence["status"]) == "AVAILABLE" &&
    String(size_dependence["outcome"]) in ("COMPARED", "INCONSISTENT")
  return Dict{String, Any}(
    "status" => !reported ? "UNAVAILABLE" : complete ? "COMPLETE" : "PARTIAL",
    "joint_st_compatibility" => joint_st_compatibility(
      validation_binding, modular_s_bindings, modular_t_bindings,
    ),
    "representative_sizes" => representatives,
    "per_size" => per_size,
    "size_dependence" => size_dependence,
  )
end

function collect_bindings(
  ground_binding, scaling_binding, s_bindings, t_bindings, route_bindings,
  series_binding, validation_binding, fusion_bindings = Any[],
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
  for (index, binding) in enumerate(fusion_bindings)
    push!(result, (binding, "fusion_rules[$(index)]"))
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

function normalized_method(method)
  require_fields(method, ["method_family_id", "display_name"], "Per-size numerical method")
  family = String(method["method_family_id"])
  occursin(r"^[a-z][a-z0-9_]*$", family) || error("Numerical method family must be normalized.")
  display = String(method["display_name"])
  isempty(strip(display)) && error("Numerical method display name must not be empty.")
  return Dict{String, Any}(
    "method_family_id" => family, "display_name" => display,
    "representation" => get(method, "representation", "unspecified"),
    "verified_symmetries_used" => String.(get(method, "verified_symmetries_used", Any[])),
  )
end

function candidate_scaling_binding(series, scaling_bindings)
  artifact = series["artifact"]
  declared = get(artifact["data"], "finite_size_scaling_artifact_id", nothing)
  declared === nothing && return nothing
  matches = [b for b in scaling_bindings if b["artifact"]["artifact_id"] == declared]
  length(matches) == 1 || error("Candidate series requires its declared scaling result.")
  binding = only(matches)
  validate_ground_scaling_parent(series, binding)
  controls = [c["value"] for c in get(binding["artifact"], "numerical_controls", Any[])
    if get(c, "name", "") == "candidate_branch_binding"]
  length(controls) == 1 || error("Candidate scaling requires one sealed branch binding.")
  expected = Dict("ground_space_series_artifact_id" => artifact["artifact_id"],
    "candidate_manifold_dimension" => artifact["data"]["candidate_manifold_dimension"],
    "shape_family_id" => only(unique(p["shape_family_id"] for p in artifact["data"]["size_points"])))
  isequal(only(controls), expected) || error("Scaling result belongs to another candidate dimension, geometry, or series.")
  series_points = Dict(String(p["size_id"]) => p for p in artifact["data"]["size_points"])
  series_metrics = Dict(String(m["size_id"]) => m for m in artifact["data"]["per_size_metrics"])
  length(series_points) == length(artifact["data"]["size_points"]) &&
    length(series_metrics) == length(artifact["data"]["per_size_metrics"]) &&
    Set(keys(series_points)) == Set(keys(series_metrics)) || error("Candidate scaling series repeats or omits a physical size.")
  metric_fields = Dict("ground_multiplet_width" => "multiplet_width",
    "edge_excitation_gap" => "edge_excitation_gap", "ground_to_excited_gap" => "ground_to_excited_gap",
    "width_to_gap_ratio" => "width_to_gap_ratio")
  quantities = binding["artifact"]["data"]["quantities"]
  !isempty(quantities) && length(unique(q["quantity_id"] for q in quantities)) == length(quantities) ||
    error("Candidate scaling requires distinct fitted quantities.")
  for quantity in quantities
    quantity_id = String(quantity["quantity_id"])
    haskey(metric_fields, quantity_id) || error("Unknown candidate scaling quantity.")
    points = quantity["data_points"]
    length(points) == length(series_points) && Set(String(p["size_id"]) for p in points) == Set(keys(series_points)) ||
      error("Candidate scaling points differ from the selected series size inventory.")
    for point in points
      size_id = String(point["size_id"])
      source_point, metric = series_points[size_id], series_metrics[size_id]
      metric["candidate_dimension"] == expected["candidate_manifold_dimension"] || error("Scaling source metric belongs to another candidate dimension.")
      for key in ("low_energy_spectrum_artifact_id", "ground_space_artifact_id", "size_metric_value",
          "N_sites", "shape_family_id", "commensurability_class")
        point[key] == source_point[key] || error("Candidate scaling point $(key) differs from its selected series.")
      end
      # Matching labels cannot authorize a fit of another ground or spectrum.
      # The series and fit must bind the same immutable scientific parents.
      for (key, kind) in (("low_energy_spectrum_artifact_id", "low-energy-spectrum-v1"),
          ("ground_space_artifact_id", "ground-space-v1"))
        sources = [p for p in artifact["parent_artifacts"] if p["artifact_type"] == kind && p["artifact_id"] == point[key]]
        fitted = [p for p in binding["artifact"]["parent_artifacts"] if p["artifact_type"] == kind && p["artifact_id"] == point[key]]
        length(sources) == 1 && length(fitted) == 1 && parent_identity(only(sources)) == parent_identity(only(fitted)) ||
          error("Candidate scaling point has a different scientific parent identity.")
      end
      value = finite_real(point["value"], "Candidate scaling value")
      source_value = finite_real(metric[metric_fields[quantity_id]], "Candidate series metric")
      value == source_value || error("Candidate scaling value differs from its selected series metric.")
      finite_real(point["uncertainty"], "Candidate scaling uncertainty") >= 0 || error("Candidate scaling uncertainty must be nonnegative.")
    end
  end
  return binding
end

function project_candidate_ground(candidate_bindings, series_bindings, scaling_bindings = Any[])
  ground = project_ground_space(nothing, nothing)
  records = Any[]
  for binding in candidate_bindings
    artifact, _, _ = binding_parts(binding, "candidate manifold set";
      expected_types = ["low-energy-manifold-candidates-v1"])
    data = artifact_data(artifact)
    size_id = String(data["size_id"])
    get(binding, "size_id", size_id) == size_id || error("Candidate set size differs from binding.")
    require_fields(binding, ["L1", "L2", "N_sites", "size_metric_value", "shape_family_id"],
      "Candidate-set physical size")
    any(row -> row["size_id"] == size_id, records) && error("Repeated candidate-set size.")
    exact = data["exact_ground_eigenspace"]["multiplicity"]
    exact === nothing || (exact isa Integer && exact >= 1) || error("Lowest-level multiplicity must be positive or unresolved.")
    candidates = Any[]
    for (index, candidate) in enumerate(data["candidates"])
      push!(candidates, Dict{String, Any}(
        "candidate_id" => candidate["candidate_id"], "dimension" => candidate["dimension"],
        "planned_ground_space_artifact_id" => planned_ground_id(candidate),
        "ground_space_artifact_id" => nothing,
        "splitting_to_gap_ratio" => candidate["width_to_gap_ratio"],
        "splitting_to_gap_ratio_upper" => candidate["width_to_gap_ratio_upper"],
        "follow_up_status" => candidate["follow_up_status"],
        "reason_codes" => String.(candidate["reasons"]),
        "source_id" => artifact["artifact_id"], "source_locator" => "/data/candidates/$(index - 1)",
      ))
    end
    length(unique(row["candidate_id"] for row in candidates)) == length(candidates) ||
      error("Candidate IDs must be unique.")
    length(unique(row["dimension"] for row in candidates)) == length(candidates) ||
      error("Candidate dimensions must be unique.")
    sort!(candidates; by = row -> Int(row["dimension"]))
    record = Dict{String, Any}(String(key) => binding[key] for key in
      ("L1", "L2", "N_sites", "size_metric_value", "shape_family_id"))
    merge!(record, Dict{String, Any}(
      "size_id" => size_id, "exact_ground_eigenspace_multiplicity" => exact,
      "multiplicity_resolution_status" => get(data["exact_ground_eigenspace"], "resolution_status", "RESOLVED"),
      "multiplicity_tolerance" => data["exact_ground_eigenspace"]["criterion_threshold"],
      "enumeration_complete" => data["enumeration_complete"],
      "search_scope_complete" => get(data, "search_scope_complete", data["enumeration_complete"]),
      "enumeration_reason_codes" => String.(get(data, "reasons", String[])),
      "candidate_manifolds" => candidates,
      "method" => normalized_method(data["execution_method"]),
      "method_source" => source_reference(binding, "/data/execution_method", "Candidate-set method"),
      "status" => data["enumeration_complete"] ? "REPORTED" : "UNRESOLVED",
      "source_id" => artifact["artifact_id"], "source_locator" => "/data",
    ))
    push!(records, record)
  end
  sort!(records; by = point_sort_key)
  ground["per_size"] = records
  ground["status"] = isempty(records) ? "UNAVAILABLE" : all(r -> r["enumeration_complete"], records) ? "COMPLETE" : "PARTIAL"
  ground["size_dependence"]["limitations"] = ["Candidate dimensions are compared only within their own compatible size series."]
  ground["candidate_size_dependence"] = Any[]
  used_scaling = Set{String}()
  used_branches = Set{Tuple{Int, String}}()
  for binding in series_bindings
    artifact, _, _ = binding_parts(binding, "candidate ground series";
      expected_types = ["ground-space-series-v1"])
    dimension = Int(artifact["data"]["candidate_manifold_dimension"])
    all(point -> Int(point["candidate_dimension"]) == dimension,
      artifact["data"]["per_size_metrics"]) || error("Ground series mixes candidate dimensions.")
    points = artifact["data"]["size_points"]
    length(unique(point["shape_family_id"] for point in points)) == 1 ||
      error("Candidate ground series requires one compatible geometry family.")
    branch_key = (dimension, String(first(points)["shape_family_id"]))
    branch_key in used_branches && error("Repeated candidate dimension and geometry size series.")
    push!(used_branches, branch_key)
    for point in points
      rows = [row for row in records if row["size_id"] == point["size_id"]]
      length(rows) == 1 || error("Candidate ground series names an unknown size.")
      row = only(rows)
      all(key -> point[key] == row[key], ("L1", "L2", "N_sites", "size_metric_value", "shape_family_id")) ||
        error("Candidate ground series physical size differs from its candidate set.")
      any(c -> Int(c["dimension"]) == dimension && planned_ground_id(c) == point["ground_space_artifact_id"],
        row["candidate_manifolds"]) || error("Candidate ground series uses another candidate.")
    end
    scaling = candidate_scaling_binding(binding, scaling_bindings)
    if scaling !== nothing
      id = String(scaling["artifact"]["artifact_id"])
      id in used_scaling && error("A scaling result cannot belong to multiple candidate series.")
      push!(used_scaling, id)
    end
    push!(ground["candidate_size_dependence"], Dict{String, Any}(
      "dimension" => dimension, "source_id" => artifact["artifact_id"],
      "source_locator" => "/data", "size_dependence" => project_ground_space(binding, scaling)["size_dependence"],
    ))
  end
  used_scaling == Set(String(b["artifact"]["artifact_id"]) for b in scaling_bindings) || error("An unmatched candidate scaling result was supplied.")
  sort!(ground["candidate_size_dependence"]; by = row -> (Int(row["dimension"]), String(row["source_id"])))
  return ground
end

function project_candidate_modular(ground, candidate_sets, candidate_grounds, s_bindings,
    t_bindings, fusion_bindings, ground_series, modular_series, validation_binding, route_bindings, lineage_resolver)
  sets = Dict(String(binding["artifact"]["artifact_id"]) => binding for binding in candidate_sets)
  grounds = Dict(String(binding["artifact"]["artifact_id"]) => binding for binding in candidate_grounds)
  length(grounds) == length(candidate_grounds) || error("Repeated candidate ground-space binding.")
  seen_s, seen_t, seen_fusion = Set{String}(), Set{String}(), Set{String}()
  seen_grounds, seen_routes = Set{String}(), Set{String}()
  lineages = Dict(String(b["artifact"]["artifact_id"]) => candidate_branch_lineage(b["artifact"], lineage_resolver)
    for b in vcat(s_bindings, t_bindings, fusion_bindings))
  records = Any[]
  for row in ground["per_size"]
    size_id = String(row["size_id"])
    context = (shape_family_id = String(row["shape_family_id"]),
      size_metric_value = Float64(row["size_metric_value"]), N_sites = Int(row["N_sites"]))
    branches = Any[]
    for candidate in row["candidate_manifolds"]
      ground_id = String(planned_ground_id(candidate))
      candidate_id = String(candidate["candidate_id"])
      source_candidate = only(item for item in sets[String(row["source_id"])]["artifact"]["data"]["candidates"]
        if item["candidate_id"] == candidate_id)
      ground_binding = get(grounds, ground_id, nothing)
      if ground_binding !== nothing
        push!(seen_grounds, ground_id)
        candidate["ground_space_artifact_id"] = ground_id
        artifact, _, _ = binding_parts(ground_binding, "candidate ground space"; expected_types = ["ground-space-v1"])
        parents = [p for p in artifact["parent_artifacts"] if p["artifact_type"] == "low-energy-manifold-candidates-v1"]
        expected = parent_reference(sets[String(row["source_id"])], "candidate set")
        length(parents) == 1 && parent_identity(only(parents)) == parent_identity(expected) ||
          error("Candidate ground space differs from its candidate-set parent.")
        lineage = candidate_branch_lineage(artifact, lineage_resolver)
        lineage !== nothing && lineage.candidate_id == candidate_id && lineage.size_id == size_id || error("Ground space lacks its source candidate lineage.")
        data = artifact["data"]
        Int(data["dimension"]) == Int(candidate["dimension"]) &&
          data["member_indices"] == source_candidate["member_indices"] &&
          data["energy_spread"] == source_candidate["multiplet_width"] &&
          data["separation_to_next"] == source_candidate["edge_excitation_gap"] ||
          error("Candidate ground-space values differ from their source candidate.")
      end
      same_ground(binding) = any(p -> p["artifact_type"] == "ground-space-v1" &&
        p["artifact_id"] == ground_id, binding["artifact"]["parent_artifacts"])
      in_branch(binding) = get(lineages, String(binding["artifact"]["artifact_id"]), nothing) !== nothing &&
        lineages[String(binding["artifact"]["artifact_id"])].ground_space_artifact_id == ground_id
      sb = filter(in_branch, s_bindings)
      tb = filter(in_branch, t_bindings)
      sids = Set(String(b["artifact"]["artifact_id"]) for b in sb)
      fb = filter(in_branch, fusion_bindings)
      if !isempty(sb) || !isempty(tb) || !isempty(fb)
        ground_binding === nothing && error("Evaluated Modular branch requires its candidate ground space.")
        String(candidate["follow_up_status"]) == "ELIGIBLE" ||
          error("Primary Modular follow-up requires an eligible candidate.")
        for binding in vcat(sb, tb, fb)
          branch_lineage = lineages[String(binding["artifact"]["artifact_id"])]
          branch_lineage.candidate_id == candidate_id && branch_lineage.dimension == candidate["dimension"] ||
            error("Modular candidate lineage differs from its source candidate.")
        end
      end
      union!(seen_s, sids)
      union!(seen_t, String(b["artifact"]["artifact_id"]) for b in tb)
      union!(seen_fusion, String(b["artifact"]["artifact_id"]) for b in fb)
      branch_series = [b for b in ground_series if any(point ->
        point["size_id"] == size_id && point["ground_space_artifact_id"] == ground_id,
        b["artifact"]["data"]["size_points"])]
      routes = [b for b in route_bindings if same_ground(b) || any(series ->
        any(p -> p["artifact_type"] == "ground-space-series-v1" &&
          p["artifact_id"] == series["artifact"]["artifact_id"], b["artifact"]["parent_artifacts"]), branch_series)]
      length(routes) <= 1 || error("One candidate has conflicting Modular routes.")
      route_parent = ground_binding
      if !isempty(routes)
        push!(seen_routes, String(only(routes)["artifact"]["artifact_id"]))
        if !same_ground(only(routes))
          route_parent = only(series for series in branch_series if any(p ->
            p["artifact_id"] == series["artifact"]["artifact_id"], only(routes)["artifact"]["parent_artifacts"]))
        end
      end
      projection = project_modular_data([size_id], sb, tb, routes, nothing,
        Dict(size_id => ground_id), Dict(size_id => context), route_parent, validation_binding, fb; lineage_resolver)
      branch = Dict{String, Any}(key => only(projection["per_size"])[key] for key in ("s", "t", "fusion"))
      merge!(branch, Dict{String, Any}("candidate_id" => candidate_id,
        "dimension" => candidate["dimension"], "ground_space_artifact_id" => candidate["ground_space_artifact_id"],
        "planned_ground_space_artifact_id" => ground_id,
        "follow_up_status" => candidate["follow_up_status"],
        "joint_st_compatibility" => projection["joint_st_compatibility"],
        "source_id" => candidate["source_id"], "source_locator" => candidate["source_locator"]))
      for key in ("s", "t", "fusion")
        sealed_candidate_state!(branch[key], validation_binding, candidate, size_id, key)
      end
      push!(branches, branch)
    end
    record = Dict{String, Any}(key => row[key] for key in ("size_id", "shape_family_id", "size_metric_value", "N_sites"))
    record["candidate_manifold_results"] = branches
    record["reason_code"] = any(c -> c["dimension"] > 1 && c["follow_up_status"] == "ELIGIBLE", row["candidate_manifolds"]) ?
      "CANDIDATE_FOLLOW_UP" : !row["search_scope_complete"] ? "SEARCH_WINDOW_TRUNCATED" :
      !row["enumeration_complete"] || any(c -> c["follow_up_status"] == "UNRESOLVED", row["candidate_manifolds"]) ? "LOW_ENERGY_EVIDENCE_UNRESOLVED" : "NO_ELIGIBLE_CANDIDATE_MANIFOLD"
    if length(branches) == 1
      for key in ("s", "t", "fusion")
        record[key] = only(branches)[key]
      end
    end
    push!(records, record)
  end
  Set(keys(grounds)) == seen_grounds || error("An orphan candidate ground space was supplied.")
  Set(String(b["artifact"]["artifact_id"]) for b in route_bindings) == seen_routes ||
    error("A Modular route lacks a matching candidate branch.")
  for (bindings, seen) in ((s_bindings, seen_s), (t_bindings, seen_t), (fusion_bindings, seen_fusion))
    Set(String(b["artifact"]["artifact_id"]) for b in bindings) == seen ||
      error("A Modular result lacks a matching candidate branch.")
  end
  dependence = modular_series_projection(nothing)
  branch_dependence = Any[]
  for binding in modular_series
    artifact, _, _ = binding_parts(binding, "candidate Modular series"; expected_types = ["modular-data-series-v1"])
    dimension = Int(artifact["data"]["candidate_manifold_dimension"])
    validate_modular_data_series_semantics(artifact)
    all(id -> haskey(grounds, String(id)) && Int(grounds[String(id)]["artifact"]["data"]["dimension"]) == dimension,
      artifact["data"]["candidate_ground_space_artifact_ids"]) || error("Modular series mixes candidate dimensions.")
    parents = [b for b in ground_series if any(p ->
      parent_identity(p) == parent_identity(parent_reference(b, "candidate ground series")), artifact["parent_artifacts"])]
    length(parents) == 1 || error("Candidate Modular series requires its one ground series.")
    ground_parent = only(parents)
    ground_parent["artifact"]["data"]["candidate_manifold_dimension"] == dimension ||
      error("Modular series dimension differs from its ground series.")
    ground_ids = Set(String(point["ground_space_artifact_id"]) for point in ground_parent["artifact"]["data"]["size_points"])
    Set(String.(artifact["data"]["candidate_ground_space_artifact_ids"])) == ground_ids ||
      error("Modular series candidate grounds differ from its ground series.")
    source_size(binding) = String(haskey(binding, "size_id") ? binding["size_id"] : binding["artifact"]["data"]["size_id"])
    by_size(bindings) = Dict(source_size(b) => Any[item for item in bindings if source_size(item) == source_size(b)] for b in bindings)
    sb = [b for b in s_bindings if get(lineages, String(b["artifact"]["artifact_id"]), nothing) !== nothing && lineages[String(b["artifact"]["artifact_id"])].ground_space_artifact_id in ground_ids]
    tb = [b for b in t_bindings if get(lineages, String(b["artifact"]["artifact_id"]), nothing) !== nothing && lineages[String(b["artifact"]["artifact_id"])].ground_space_artifact_id in ground_ids]
    sids = Set(String(b["artifact"]["artifact_id"]) for b in sb)
    fb = [b for b in fusion_bindings if get(b["artifact"]["data"], "source_s_artifact_id", nothing) in sids]
    contexts = Dict(String(row["size_id"]) => (shape_family_id = String(row["shape_family_id"]),
      size_metric_value = Float64(row["size_metric_value"]), N_sites = Int(row["N_sites"])) for row in records)
    validate_modular_series_provenance(binding, collect(keys(contexts)), contexts,
      by_size(sb), by_size(tb), by_size(fb), ground_parent)
    push!(branch_dependence, Dict{String, Any}("dimension" => dimension,
      "size_dependence" => modular_series_projection(binding)))
  end
  sort!(branch_dependence; by = row -> (Int(row["dimension"]), String(row["size_dependence"]["source_ref"]["source_id"])))
  complete = all(row -> row["enumeration_complete"], ground["per_size"]) && all(branch[key]["evaluation_state"] in ("COMPLETED", "FAILED", "NOT_REQUESTED") ||
    (branch[key]["evaluation_state"] == "NOT_RUN" && branch[key]["reason_code"] != "FOLLOW_UP_NOT_RUN")
    for row in records for branch in row["candidate_manifold_results"] for key in ("s", "t", "fusion"))
  return Dict{String, Any}("status" => complete ? "COMPLETE" : "PARTIAL", "per_size" => records,
    "joint_st_compatibility" => "UNRESOLVED",
    "representative_sizes" => Any[], "size_dependence" => dependence,
    "candidate_size_dependence" => branch_dependence)
end

function assemble_numerical_validation_summary(
  metadata;
  ground_space_series = nothing,
  finite_size_scaling = nothing,
  modular_s = Any[],
  modular_t = Any[],
  modular_routes = Any[],
  modular_data_series = nothing,
  fusion_rules = Any[],
  evidence_validation = nothing,
  candidate_manifold_sets = Any[],
  candidate_ground_spaces = Any[],
  ground_space_series_branches = Any[],
  modular_data_series_branches = Any[],
  finite_size_scaling_branches = Any[],
  candidate_lineage_artifacts = Any[],
  repository_root = nothing,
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
    modular_data_series, nothing, fusion_rules,
  )
  bindings = collect_bindings(
    ground_space_series, finite_size_scaling, modular_s, modular_t, modular_routes,
    modular_data_series, evidence_validation, fusion_rules,
  )
  extra_bindings = Any[(binding, label) for (group, label) in (
    (candidate_manifold_sets, "candidate manifold set"), (candidate_ground_spaces, "candidate ground space"),
    (ground_space_series_branches, "candidate ground series"), (modular_data_series_branches, "candidate Modular series"),
    (finite_size_scaling_branches, "candidate scaling"), (candidate_lineage_artifacts, "candidate lineage"),
  ) for binding in group]
  append!(bindings, extra_bindings)
  append!(scientific_bindings, extra_bindings)
  validate_source_consistency(bindings, snapshot, run_ids)
  candidate_mode = !isempty(candidate_manifold_sets)
  any(b -> haskey(b, "follow_up_requests"), candidate_manifold_sets) && error("Unsealed follow-up requests are forbidden.")
  any(b -> haskey(b, "candidate_id"), vcat(modular_s, modular_t, fusion_rules)) && error("Candidate identity must come from sealed scientific lineage.")
  resolver = authenticated_summary_resolver(bindings; repository_root)
  candidate_mode && (ground_space_series !== nothing || modular_data_series !== nothing) &&
    error("Candidate summaries use branch-specific series; flat campaign sources cannot mix dimensions.")
  ground = candidate_mode ? project_candidate_ground(candidate_manifold_sets, ground_space_series_branches, finite_size_scaling_branches) :
    project_ground_space(ground_space_series, finite_size_scaling)
  declared_sizes = Set(system_sizes)
  ground_sizes = Set(String(record["size_id"]) for record in ground["per_size"])
  (!candidate_mode && ground_space_series === nothing) || ground_sizes == declared_sizes ||
    error("Ground-space series must cover exactly the declared system sizes.")
  ground_ids = ground_space_id_map(ground_space_series)
  ground_context = Dict{String, Any}(
    String(record["size_id"]) => (
      shape_family_id = String(record["shape_family_id"]),
      size_metric_value = Float64(record["size_metric_value"]),
      N_sites = Int(record["N_sites"]),
    ) for record in ground["per_size"]
  )
  modular = candidate_mode ? project_candidate_modular(ground, candidate_manifold_sets,
    candidate_ground_spaces, collect(modular_s), collect(modular_t), collect(fusion_rules),
    ground_space_series_branches, modular_data_series_branches, evidence_validation, collect(modular_routes), resolver) : project_modular_data(
    system_sizes, collect(modular_s), collect(modular_t), collect(modular_routes),
    modular_data_series, ground_ids, ground_context, ground_space_series, evidence_validation, collect(fusion_rules),
  )
  if candidate_mode
    for row in ground["per_size"]
      modular_row = only(record for record in modular["per_size"] if record["size_id"] == row["size_id"])
      for candidate in row["candidate_manifolds"]
        branch = only(b for b in modular_row["candidate_manifold_results"] if b["candidate_id"] == candidate["candidate_id"])
        execution = candidate_follow_up_execution(branch)
        candidate["follow_up_evaluation_state"] = execution.state
        candidate["follow_up_reason_code"] = execution.reason
      end
    end
  end
  Set(String(record["size_id"]) for record in modular["per_size"]) == declared_sizes ||
    error("Modular bindings contain a size absent from summary metadata.")
  system_sizes = String[String(record["size_id"]) for record in modular["per_size"]]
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
  fusion_rules = Any[],
  evidence_validation = nothing,
  candidate_manifold_sets = Any[],
  candidate_ground_spaces = Any[],
  ground_space_series_branches = Any[],
  modular_data_series_branches = Any[],
  finite_size_scaling_branches = Any[],
  candidate_lineage_artifacts = Any[],
  repository_root = nothing,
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
    fusion_rules = fusion_rules,
    evidence_validation = evidence_validation,
    candidate_manifold_sets = candidate_manifold_sets,
    candidate_ground_spaces = candidate_ground_spaces,
    ground_space_series_branches = ground_space_series_branches,
    modular_data_series_branches = modular_data_series_branches,
    finite_size_scaling_branches = finite_size_scaling_branches,
    candidate_lineage_artifacts = candidate_lineage_artifacts,
    repository_root = repository_root,
  )
  bindings = collect_bindings(
    ground_space_series, finite_size_scaling, modular_s, modular_t, modular_routes,
    modular_data_series, evidence_validation, fusion_rules,
  )
  for (group, label) in ((candidate_manifold_sets, "candidate manifold set"),
      (candidate_ground_spaces, "candidate ground space"), (ground_space_series_branches, "candidate ground series"),
      (modular_data_series_branches, "candidate Modular series"), (finite_size_scaling_branches, "candidate scaling"),
      (candidate_lineage_artifacts, "candidate lineage"))
    append!(bindings, [(binding, label) for binding in group])
  end
  parents = validate_source_consistency(
    bindings, String(metadata["model_snapshot_sha256"]), String.(metadata["run_or_campaign_ids"]),
  )
  merged = Dict{String, Any}(String(key) => value for (key, value) in envelope_metadata)
  merged["model_snapshot_sha256"] = String(metadata["model_snapshot_sha256"])
  return numerical_summary_envelope(data; metadata = merged, parent_artifacts = parents)
end

end
