module NumericalSummaryRenderer

using SHA
using ..HarnessTypes
using ..Renderer: canonical_json, objective_language_lint, rendering_budget_record

export render_numerical_summary,
  numerical_summary_rendering_receipt_data,
  numerical_summary_rendering_receipt_envelope,
  numerical_summary_renderer_source_sha256,
  numerical_summary_template_sha256

const RENDERER_ID = "numerical_validation_summary_renderer"
const RENDERER_VERSION = "1"
const TEMPLATE_VERSION = "numerical-validation-summary-markdown-v1"
const RUN_PAYLOAD_PATTERN = r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/(?:(?:inputs/model)|outputs)/[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*$"
const TEMPLATE_CONTRACT = join([
  "# Numerical Validation Summary",
  "## Run metadata",
  "## 1. Ground-state degeneracy",
  "### Per-size results",
  "### Size dependence",
  "## 2. Modular data",
  "### Per-size S and T",
  "### Fusion rules",
  "### Size dependence",
  "## Availability and limitations",
  "sort:shape_family_id,size_metric_value,N_sites,size_id",
  "sort:branch_pair_id,candidate_id,branch_id",
  "newline:LF",
], "\n") * "\n"

numerical_summary_renderer_source_sha256() = bytes2hex(sha256(read(@__FILE__)))
numerical_summary_template_sha256() = bytes2hex(sha256(codeunits(TEMPLATE_CONTRACT)))

artifact_data(artifact) = haskey(artifact, "data") ? artifact["data"] : artifact
string_dict(value) = Dict{String, Any}(String(key) => child for (key, child) in pairs(value))

function budget_value(budget, field)
  if budget isa AbstractDict
    key = String(field)
    haskey(budget, key) && return Int(budget[key])
  elseif hasproperty(budget, field)
    return Int(getproperty(budget, field))
  end
  error("Numerical-summary rendering budget lacks $(field).")
end

function validate_summary_budget(budget)
  for field in (
    :maximum_inline_scalar_count,
    :maximum_inline_vector_length,
    :maximum_inline_matrix_dimension,
    :maximum_inline_table_rows,
    :maximum_inline_json_bytes,
    :maximum_markdown_bytes,
    :maximum_comprehensive_json_bytes,
  )
    budget_value(budget, field) >= 0 || error(
      "Numerical-summary rendering budget $(field) must be nonnegative.",
    )
  end
  return budget
end

function markdown_escape(value)
  return replace(
    String(value), '&' => "&amp;", '`' => "&#96;", '|' => "\\|",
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

function matrix_shape(matrix)
  matrix isa AbstractDict || error("Complex matrix must be an object.")
  haskey(matrix, "real") && haskey(matrix, "imag") ||
    error("Complex matrix lacks real or imaginary data.")
  real_rows = matrix["real"]
  imag_rows = matrix["imag"]
  real_rows isa AbstractVector && imag_rows isa AbstractVector ||
    error("Complex matrix rows must be arrays.")
  length(real_rows) == length(imag_rows) || error("Complex matrix row counts differ.")
  !isempty(real_rows) || error("Complex matrix must be nonempty.")
  width = length(first(real_rows))
  length(real_rows) == width || error("Complex matrix must be square.")
  for index in eachindex(real_rows)
    length(real_rows[index]) == width && length(imag_rows[index]) == width ||
      error("Complex matrix is ragged.")
  end
  return length(real_rows), width
end

function numeric_text(value)
  value isa Real || error("Matrix entry must be real-valued JSON data.")
  isfinite(value) || error("Matrix entry must be finite.")
  return canonical_json(value)
end

function complex_text(real_value, imag_value)
  real_value isa Real && imag_value isa Real || error("Complex matrix entry is not numeric.")
  isfinite(real_value) && isfinite(imag_value) || error("Complex matrix entry is not finite.")
  imag_value == 0 && return numeric_text(real_value)
  real_value == 0 && return numeric_text(imag_value) * "im"
  sign = imag_value < 0 ? "-" : "+"
  return numeric_text(real_value) * sign * numeric_text(abs(imag_value)) * "im"
end

function sanitized_role(value)
  role = lowercase(replace(String(value), r"[^A-Za-z0-9_]+" => "_"))
  role = strip(role, '_')
  isempty(role) && (role = "summary_value")
  isletter(first(role)) || (role = "value_" * role)
  return ncodeunits(role) <= 80 ? role : first(role, 63) * "_" *
    bytes2hex(sha256(codeunits(role)))[1:16]
end

function externalize_value!(payloads, value, role, payload_writer; shape = Int[])
  payload_writer === nothing && error("Oversized summary values require a payload writer.")
  bytes = canonical_json(value) * "\n"
  digest = bytes2hex(sha256(codeunits(bytes)))
  normalized_role = sanitized_role(role)
  any(payload -> String(payload["role"]) == normalized_role, payloads) &&
    error("Numerical summary repeats external payload role $(normalized_role).")
  path = payload_writer(normalized_role, bytes, digest)
  record = Dict{String, Any}(
    "role" => normalized_role,
    "path" => String(path),
    "media_type" => "application/json",
    "sha256" => digest,
    "byte_count" => ncodeunits(bytes),
    "shape" => shape,
  )
  push!(payloads, record)
  return "External payload: `$(record["path"])`; SHA-256: `$(digest)`; shape: `$(canonical_json(shape))`."
end

function source_role_token(source)
  source isa AbstractDict || error("Externalized scientific values require a source reference.")
  identity = join([
    String(get(source, "artifact_type", "")),
    String(get(source, "artifact_id", "")),
    String(get(source, "path", "")),
    String(get(source, "sha256", "")),
    String(get(source, "source_locator", "")),
  ], "\n")
  isempty(replace(identity, "\n" => "")) && error("Source reference identity is empty.")
  artifact_token = sanitized_role(get(source, "artifact_id", "source"))
  return "$(artifact_token)_$(bytes2hex(sha256(codeunits(identity)))[1:16])"
end

function matrix_markdown!(payloads, matrix, role, payload_writer, budget)
  rows, columns = matrix_shape(matrix)
  json_bytes = ncodeunits(canonical_json(matrix))
  scalar_count = 2rows * columns
  external = max(rows, columns) > budget_value(budget, :maximum_inline_matrix_dimension) ||
    scalar_count > budget_value(budget, :maximum_inline_scalar_count) ||
    json_bytes > budget_value(budget, :maximum_inline_json_bytes)
  external && return externalize_value!(
    payloads, matrix, role, payload_writer; shape = [rows, columns],
  )
  lines = String[]
  for row in 1:rows
    entries = [
      complex_text(matrix["real"][row][column], matrix["imag"][row][column])
      for column in 1:columns
    ]
    push!(lines, "`[" * join(entries, ", ") * "]`")
  end
  return join(lines, "  \n")
end

function structured_markdown!(payloads, value, role, payload_writer, budget; shape = Int[])
  encoded = canonical_json(value)
  scalar_count = function count_scalars(item)
    item === nothing && return 0
    item isa AbstractDict && return sum(count_scalars(child) for child in values(item); init = 0)
    (item isa AbstractVector || item isa Tuple) &&
      return sum(count_scalars(child) for child in item; init = 0)
    return 1
  end
  if ncodeunits(encoded) > budget_value(budget, :maximum_inline_json_bytes) ||
      count_scalars(value) > budget_value(budget, :maximum_inline_scalar_count)
    return externalize_value!(payloads, value, role, payload_writer; shape = shape)
  end
  return "`$(markdown_escape(encoded))`"
end

function value_text(record)
  record isa AbstractDict || return canonical_json(record)
  value = get(record, "value", nothing)
  return value === nothing ? "-" : canonical_json(value)
end

function render_run_metadata!(io, data)
  println(io, "| Field | Value |")
  println(io, "| --- | --- |")
  println(io, "| Summary ID | `", markdown_escape(data["summary_id"]), "` |")
  println(io, "| Model ID | `", markdown_escape(data["model_id"]), "` |")
  println(io, "| Run or campaign IDs | `", markdown_escape(canonical_json(data["run_or_campaign_ids"])), "` |")
  println(io, "| System sizes | `", markdown_escape(canonical_json(data["system_sizes"])), "` |")
  println(io, "| Generation status | `", markdown_escape(data["generation_status"]), "` |")
end

function render_ground_table!(io, records)
  println(io, "| Size | Degeneracy q | Splitting δ | Gap Δ | δ/Δ | Conservative upper bound | Status |")
  println(io, "| --- | --- | --- | --- | --- | --- | --- |")
  for record in records
    println(
      io,
      "| `", markdown_escape(record["size_id"]), "` | ",
      markdown_escape(value_text(record["degeneracy"])), " | ",
      markdown_escape(value_text(record["splitting"])), " | ",
      markdown_escape(value_text(record["gap"])), " | ",
      markdown_escape(value_text(record["splitting_to_gap_ratio"])), " | ",
      markdown_escape(value_text(record["splitting_to_gap_ratio_upper"])), " | `",
      markdown_escape(record["ratio_status"]), "` |",
    )
  end
end

function render_ground_dependence!(io, dependence)
  println(io, "- Status: `", dependence["status"], "`.")
  println(io, "- Size metric: `", canonical_json(dependence["size_metric"]), "`.")
  println(io, "- Shape-family handling: `", dependence["shape_family_handling"], "`.")
  q_sequence = [
    Dict(
      "size_id" => item["size_id"],
      "shape_family_id" => item["shape_family_id"],
      "size_metric_value" => item["size_metric_value"],
      "q" => item["degeneracy"]["value"],
    ) for item in dependence["degeneracy_sequence"]
  ]
  ratio_sequence = [
    Dict(
      "size_id" => item["size_id"],
      "shape_family_id" => item["shape_family_id"],
      "size_metric_value" => item["size_metric_value"],
      "ratio" => item["ratio"]["value"],
      "ratio_status" => item["ratio"]["status"],
      "upper_bound" => item["conservative_upper_bound"]["value"],
    ) for item in dependence["ratio_sequence"]
  ]
  println(io, "- Ordered degeneracy sequence: `", markdown_escape(canonical_json(q_sequence)), "`.")
  println(io, "- Dimension consistency: `", canonical_json(dependence["dimension_consistency"]), "`.")
  println(io, "- Ordered ratio sequence: `", markdown_escape(canonical_json(ratio_sequence)), "`.")
  trend = dependence["ratio_trend"]
  trend_record = Dict{String, Any}(
    "status" => trend["status"],
    "selected_fit" => trend["selected_fit"],
    "thermodynamic_estimate" => trend["thermodynamic_estimate"],
    "confidence_interval" => trend["confidence_interval"],
    "model_spread" => get(trend, "model_spread", nothing),
    "bootstrap_or_resampling" => get(trend, "bootstrap_or_resampling", nothing),
    "leave_one_out" => get(trend, "leave_one_out", nothing),
  )
  println(io, "- Ratio trend and extrapolation: `", markdown_escape(canonical_json(trend_record)), "`.")
end

function render_s_and_t!(io, per_size, payloads, payload_writer, budget)
  for record in per_size
    size_id = String(record["size_id"])
    s = record["s"]
    t = record["t"]
    println(io, "- Size `", markdown_escape(size_id), "`: S status `", s["status"],
      "`; T status `", t["status"], "`; T outcome `", t["outcome"], "`.")
    for branch in get(s, "branches", Any[])
      println(io)
      println(
        io, "  S branch `", markdown_escape(branch["branch_pair_id"]), "`; role `",
        branch["matrix_role"], "`; source `", branch["source_version"], "`; quality `",
        branch["quality_status"], "`.",
      )
      println(io)
      println(io, matrix_markdown!(
        payloads, branch["matrix"],
        "s_$(size_id)_$(branch["branch_pair_id"])_$(source_role_token(branch["source"]))",
        payload_writer, budget,
      ))
    end
    for candidate in get(t, "candidates", Any[])
      println(io)
      println(
        io, "  T candidate `", markdown_escape(candidate["candidate_id"]),
        "`; vacuum label `", candidate["vacuum_label_status"],
        "`; common phase `", candidate["common_phase_status"], "`.",
      )
      println(io)
      println(io, matrix_markdown!(
        payloads, candidate["matrix"],
        "t_$(size_id)_$(candidate["candidate_id"])_$(source_role_token(candidate["source"]))",
        payload_writer, budget,
      ))
    end
  end
end

function render_fusion!(io, per_size, payloads, payload_writer, budget)
  any_branch = false
  for record in per_size
    fusion = record["fusion"]
    println(
      io, "- Size `", markdown_escape(record["size_id"]), "`: status `",
      fusion["status"], "`; isomorphism classes `",
      markdown_escape(canonical_json(fusion["isomorphism_classes"])), "`.",
    )
    for branch in get(fusion, "branches", Any[])
      any_branch = true
      println(
        io, "  Branch `", markdown_escape(branch["branch_id"]), "`; vacuum index `",
        branch["vacuum_index"], "`; identity object `", canonical_json(branch["identity_object"]),
        "`; class `", markdown_escape(branch["fusion_ring_isomorphism_class"]), "`.",
      )
      table = branch["rounded_fusion_table"]
      dimension = length(table)
      println(io, "  Fusion table: ", structured_markdown!(
        payloads, table,
        "fusion_$(record["size_id"])_$(branch["branch_id"])_$(source_role_token(branch["source"]))",
        payload_writer, budget; shape = [dimension, dimension, dimension],
      ))
      println(io, "  Validation: `", markdown_escape(canonical_json(branch["validation_metrics"])), "`.")
    end
  end
  isempty(per_size) && println(io, "No per-size Modular records are available.")
  return any_branch
end

function render_modular_dependence!(io, dependence, payloads, payload_writer, budget)
  println(io, "- Status: `", dependence["status"], "`.")
  println(io, "- Size metric: `", canonical_json(dependence["size_metric"]), "`.")
  println(io, "- Shape-family handling: `", dependence["shape_family_handling"], "`.")
  println(io, "- S comparisons: ", structured_markdown!(
    payloads, dependence["s_comparisons"], "modular_s_size_comparisons",
    payload_writer, budget; shape = [length(dependence["s_comparisons"])],
  ))
  println(io, "- T comparisons: ", structured_markdown!(
    payloads, dependence["t_comparisons"], "modular_t_size_comparisons",
    payload_writer, budget; shape = [length(dependence["t_comparisons"])],
  ))
  println(io, "- T unresolved or insufficient pairs: ", structured_markdown!(
    payloads, dependence["t_unresolved_pairs"], "modular_t_unresolved_pairs",
    payload_writer, budget; shape = [length(dependence["t_unresolved_pairs"])],
  ))
  println(io, "- T tie tolerance: `", canonical_json(dependence["t_tie_tolerance"]), "`.")
  println(io, "- Fusion comparisons: ", structured_markdown!(
    payloads, dependence["fusion_comparisons"], "fusion_size_comparisons",
    payload_writer, budget; shape = [length(dependence["fusion_comparisons"])],
  ))
end

function collect_limitations(summary, data)
  limitations = String.(get(summary, "limitations", Any[]))
  ground = data["ground_state_degeneracy"]
  modular = data["modular_data"]
  append!(limitations, String.(get(ground["size_dependence"], "limitations", Any[])))
  append!(limitations, String.(get(ground["size_dependence"]["ratio_trend"], "limitations", Any[])))
  append!(limitations, String.(get(modular["size_dependence"], "limitations", Any[])))
  ground["status"] == "COMPLETE" || push!(
    limitations, "ground-state degeneracy section status: $(ground["status"])",
  )
  modular["status"] == "COMPLETE" || push!(
    limitations, "Modular data section status: $(modular["status"])",
  )
  for record in modular["per_size"]
    for key in ("s", "t", "fusion")
      status = String(record[key]["status"])
      status == "AVAILABLE" || push!(
        limitations, "$(uppercase(key)) at size $(record["size_id"]): $(status)",
      )
    end
  end
  return sort!(unique(filter(!isempty, strip.(limitations))))
end

function render_numerical_summary(
  summary;
  budget = HarnessTypes.DEFAULT_RENDERING_BUDGET,
  payload_writer = nothing,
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
  payloads = Any[]
  io = IOBuffer()
  println(io, "# Numerical Validation Summary")
  println(io)
  println(io, "## Run metadata")
  println(io)
  render_run_metadata!(io, data)
  println(io)
  println(io, "## 1. Ground-state degeneracy")
  println(io)
  println(io, "### Per-size results")
  println(io)
  render_ground_table!(io, data["ground_state_degeneracy"]["per_size"])
  println(io)
  println(io, "### Size dependence")
  println(io)
  render_ground_dependence!(io, data["ground_state_degeneracy"]["size_dependence"])
  println(io)
  println(io, "## 2. Modular data")
  println(io)
  println(io, "### Per-size S and T")
  println(io)
  render_s_and_t!(
    io, data["modular_data"]["per_size"], payloads, payload_writer, budget,
  )
  println(io)
  println(io, "### Fusion rules")
  println(io)
  render_fusion!(io, data["modular_data"]["per_size"], payloads, payload_writer, budget)
  println(io)
  println(io, "### Size dependence")
  println(io)
  render_modular_dependence!(
    io, data["modular_data"]["size_dependence"], payloads, payload_writer, budget,
  )
  println(io)
  println(io, "## Availability and limitations")
  limitations = collect_limitations(summary, data)
  if isempty(limitations)
    println(io)
    println(io, "- No recorded limitations.")
  else
    for limitation in limitations
      println(io)
      println(io, "- ", limitation_markdown(limitation))
    end
  end
  markdown = String(take!(io))
  ncodeunits(markdown) <= budget_value(budget, :maximum_markdown_bytes) ||
    error("Numerical summary Markdown exceeds the registered rendering budget.")
  lint = string_dict(objective_language_lint(markdown))
  lint["checked_sections"] = [
    "run_metadata",
    "ground_state_degeneracy",
    "modular_data",
    "availability_and_limitations",
  ]
  Bool(lint["passed"]) || error("Objective-language lint rejected numerical summary Markdown.")
  sort!(payloads; by = payload -> (String(payload["role"]), String(payload["path"])))
  return (
    markdown = markdown,
    externalized_payloads = payloads,
    objective_language_lint = lint,
    markdown_bytes = ncodeunits(markdown),
    rendering_budget = rendering_budget_record(budget),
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
  output_payload = Dict{String, Any}(
    "role" => "rendered_markdown",
    "path" => String(data["output_markdown_path"]),
    "media_type" => "text/plain",
    "sha256" => String(data["output_markdown_sha256"]),
  )
  external_payloads = Any[
    Dict{String, Any}(
      "role" => String(payload["role"]),
      "path" => String(payload["path"]),
      "media_type" => String(payload["media_type"]),
      "sha256" => String(payload["sha256"]),
    ) for payload in data["externalized_payloads"]
  ]
  payloads = vcat([output_payload], external_payloads)
  payload_roles = String[String(payload["role"]) for payload in payloads]
  length(payload_roles) == length(unique(payload_roles)) || error(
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
  control_names = String[
    String(control["name"]) for control in numerical_controls
    if control isa AbstractDict && haskey(control, "name")
  ]
  length(control_names) == length(unique(control_names)) || error(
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
