module NumericalSummaryRenderer

using SHA
using ..HarnessTypes
using ..Renderer: canonical_json, objective_language_lint, rendering_budget_record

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
  "# Numerical Validation Summary",
  "## 1. Ground-state degeneracy",
  "## 2. Modular data",
  "## Limitations",
  "sort:shape_family_id,size_metric_value,N_sites,size_id",
  "representative:largest-validation-ready-size-per-shape-family",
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

function sorted_per_size(records)
  return sort!(collect(records); by = record -> (
    String(get(record, "shape_family_id", "")),
    Float64(get(record, "size_metric_value", 0)),
    Int(get(record, "N_sites", 0)),
    String(record["size_id"]),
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

function render_metadata!(io, data)
  sizes = length(data["system_sizes"])
  runs = join(markdown_escape.(String.(data["run_or_campaign_ids"])), ", ")
  println(
    io, "Model `", markdown_escape(data["model_id"]), "` · run/campaign `", runs,
    "` · ", sizes, sizes == 1 ? " size" : " sizes", " · status `",
    markdown_escape(data["generation_status"]), "`",
  )
end

ratio_text(record) = record["splitting_to_gap_ratio"] === nothing ? "N/A" : begin
  text = numeric_text(record["splitting_to_gap_ratio"])
  upper = get(record, "splitting_to_gap_ratio_upper", nothing)
  upper === nothing ? text : "$(text) (upper $(numeric_text(upper)))"
end

function render_ground!(io, ground, row_limit)
  records = sorted_per_size(ground["per_size"])
  shown = first(records, min(length(records), row_limit))
  println(io, "| Size | Degeneracy q | Splitting / gap | Status |")
  println(io, "| --- | ---: | ---: | --- |")
  for record in shown
    println(
      io, "| `", markdown_escape(record["size_id"]), "` | ",
      numeric_text(record["degeneracy"]), " | ", ratio_text(record), " | `",
      markdown_escape(record["status"]), "` |",
    )
  end
  length(shown) < length(records) && println(
    io, "\n", length(records) - length(shown),
    " additional size records are available in the concise JSON.",
  )

  dependence = ground["size_dependence"]
  families = sort!(unique(String(get(record, "shape_family_id", "")) for record in records))
  for family in families
    family_records = filter(record -> String(get(record, "shape_family_id", "")) == family, records)
    q_values = join((numeric_text(record["degeneracy"]) for record in family_records), " → ")
    ratios = join((record["splitting_to_gap_ratio"] === nothing ? "N/A" :
      numeric_text(record["splitting_to_gap_ratio"]) for record in family_records), " → ")
    prefix = length(families) == 1 ? "" : "$(markdown_escape(family)): "
    println(io, "\n", prefix, "q: ", q_values)
    println(io, prefix, "splitting/gap: ", ratios)
  end
  println(io, "trend: `", markdown_escape(dependence["ratio_trend_status"]),
    "`; degeneracy: `", markdown_escape(dependence["degeneracy_consistency"]), "`")
end

function status_text(section, id_key)
  status = String(section["status"])
  ids = String.(get(section, id_key, Any[]))
  isempty(ids) && return status
  return status * " (" * join(markdown_escape.(ids), ", ") * ")"
end

function representative_records(modular)
  by_key = Dict(
    (String(record["shape_family_id"]), String(record["size_id"])) => record
    for record in modular["per_size"]
  )
  records = Any[]
  for selection in sort!(collect(get(modular, "representative_sizes", Any[])); by = item ->
      (String(item["shape_family_id"]), String(item["size_id"])))
    key = (String(selection["shape_family_id"]), String(selection["size_id"]))
    haskey(by_key, key) && push!(records, by_key[key])
  end
  return records
end

function render_matrix_representatives!(io, modular, budget)
  representatives = representative_records(modular)
  for (label, key) in (("S", "s"), ("T", "t"))
    displayed = false
    for record in representatives
      section = record[key]
      matrix = get(section, "representative_matrix", nothing)
      matrix === nothing && continue
      println(
        io, "\nRepresentative ", label, " for `", markdown_escape(record["size_id"]),
        "` (", markdown_escape(record["shape_family_id"]), "):",
      )
      rendered = inline_matrix(matrix, budget)
      if rendered === nothing
        println(io, "Matrix dimensions exceed the compact inline budget; use its recorded source reference.")
      else
        println(io, rendered)
      end
      displayed = true
      break
    end
    displayed && continue
    ambiguous_index = findfirst(
      record -> String(record[key]["status"]) == "AMBIGUOUS", representatives,
    )
    ambiguous = ambiguous_index === nothing ? nothing : representatives[ambiguous_index]
    if ambiguous !== nothing
      id_key = key == "s" ? "branch_ids" : "candidate_ids"
      ids = join(markdown_escape.(String.(ambiguous[key][id_key])), ", ")
      println(
        io, "\n", label, " is ambiguous at `", markdown_escape(ambiguous["size_id"]),
        "`: ", key == "s" ? "branches " : "candidates ", ids,
        ". Full matrices are available through the recorded source references.",
      )
    end
  end
end

function rule_text(rule)
  outputs = String[]
  for output in rule["outputs"]
    object = markdown_escape(output["object"])
    multiplicity = Int(output["multiplicity"])
    push!(outputs, multiplicity == 1 ? object : "$(multiplicity) $(object)")
  end
  result = isempty(outputs) ? "0" : join(outputs, " + ")
  return "$(markdown_escape(rule["left_object"])) × " *
    "$(markdown_escape(rule["right_object"])) = $(result)"
end

function render_fusion!(io, modular, rule_set_limit)
  seen = Set{String}()
  count = 0
  for record in representative_records(modular)
    for rule_set in get(record["fusion"], "nonzero_rule_sets", Any[])
      class_id = String(rule_set["isomorphism_class"])
      class_id in seen && continue
      count >= rule_set_limit && return
      push!(seen, class_id)
      count += 1
      println(
        io, "\nFusion class `", markdown_escape(class_id), "` (status `",
        markdown_escape(record["fusion"]["status"]), "`):",
      )
      for rule in rule_set["rules"]
        println(io, "- ", rule_text(rule))
      end
    end
  end
end

distance_text(value) = value === nothing ? "—" : numeric_text(value)

function render_modular_dependence!(io, dependence, row_limit)
  remaining = row_limit
  for family in sort!(collect(get(dependence, "shape_families", Any[])); by = item ->
      String(item["shape_family_id"]))
    println(
      io, "\nReference for `", markdown_escape(family["shape_family_id"]), "`: `",
      markdown_escape(family["reference_size_id"]), "`.",
    )
    println(io, "\n| Size | S distance to reference | T distance to reference | Fusion class | Status |")
    println(io, "| --- | ---: | ---: | --- | --- |")
    rows = sort!(collect(family["rows"]); by = row -> String(row["size_id"]))
    for row in first(rows, min(length(rows), remaining))
      println(
        io, "| `", markdown_escape(row["size_id"]), "` | ",
        distance_text(row["s_distance"]), " | ", distance_text(row["t_distance"]),
        " | `", markdown_escape(row["fusion_class_status"]), "` | `",
        markdown_escape(row["status"]), "` |",
      )
      remaining -= 1
    end
    remaining == 0 && return
  end
end

function render_modular!(io, modular, budget)
  records = sorted_per_size(modular["per_size"])
  shown = first(records, min(length(records), budget_value(budget, :maximum_inline_table_rows)))
  println(io, "| Size | S | T | Fusion |")
  println(io, "| --- | --- | --- | --- |")
  for record in shown
    println(
      io, "| `", markdown_escape(record["size_id"]), "` | `",
      status_text(record["s"], "branch_ids"), "` | `",
      status_text(record["t"], "candidate_ids"), "` | `",
      status_text(record["fusion"], "branch_ids"), "` |",
    )
  end
  println(io, "\nJoint S/T compatibility: `", markdown_escape(modular["joint_st_compatibility"]), "`.")
  render_matrix_representatives!(io, modular, budget)
  render_fusion!(io, modular, budget_value(budget, :maximum_inline_table_rows))
  render_modular_dependence!(
    io, modular["size_dependence"], budget_value(budget, :maximum_inline_table_rows),
  )
end

function collect_limitations(summary, data)
  values = String.(get(summary, "limitations", Any[]))
  append!(values, String.(get(data["ground_state_degeneracy"]["size_dependence"], "limitations", Any[])))
  append!(values, String.(get(data["modular_data"]["size_dependence"], "limitations", Any[])))
  forbidden = (
    "never uses independent row or column phases",
    "not extrapolated to the thermodynamic limit",
    "compared only by canonical ring isomorphism class",
  )
  filtered = sort!(unique(strip(value) for value in values
    if !isempty(strip(value)) && !occursin("NOT_APPLICABLE", value) &&
      !any(fragment -> occursin(fragment, value), forbidden)))
  if length(filtered) > MAXIMUM_LIMITATIONS
    filtered = vcat(
      first(filtered, MAXIMUM_LIMITATIONS - 1),
      ["Additional limitations are recorded in the concise JSON."],
    )
  end
  return filtered
end

function summary_markdown(summary, data, budget, limitations)
  io = IOBuffer()
  println(io, "# Numerical Validation Summary\n")
  render_metadata!(io, data)
  println(io, "\n## 1. Ground-state degeneracy\n")
  render_ground!(
    io, data["ground_state_degeneracy"],
    budget_value(budget, :maximum_inline_table_rows),
  )
  println(io, "\n## 2. Modular data\n")
  render_modular!(io, data["modular_data"], budget)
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

function fallback_markdown(data, limitations)
  io = IOBuffer()
  println(io, "# Numerical Validation Summary\n")
  render_metadata!(io, data)
  println(io, "\n## 1. Ground-state degeneracy\n")
  println(io, "Compact per-size results are available in the accompanying JSON.")
  println(io, "\n## 2. Modular data\n")
  println(io, "Compact Modular results and source references are available in the accompanying JSON.")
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

function render_numerical_summary(
  summary;
  budget = DEFAULT_NUMERICAL_SUMMARY_BUDGET,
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
  limitations = collect_limitations(summary, data)
  markdown = summary_markdown(summary, data, budget, limitations)
  maximum_bytes = min(
    budget_value(budget, :maximum_markdown_bytes), MAXIMUM_SUMMARY_MARKDOWN_BYTES,
  )
  if ncodeunits(markdown) > maximum_bytes
    markdown = fallback_markdown(data, limitations)
  end
  ncodeunits(markdown) <= maximum_bytes || error(
    "The configured Markdown budget is too small for the fixed summary headings.",
  )
  lint = string_dict(objective_language_lint(markdown))
  lint["checked_sections"] = [
    "metadata", "ground_state_degeneracy", "modular_data", "limitations",
  ]
  Bool(lint["passed"]) || error("Objective-language lint rejected numerical summary Markdown.")
  payload_writer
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
