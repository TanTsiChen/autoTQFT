module Renderer

using SHA
using ..HarnessTypes

export render_bounded_markdown, summarize_for_rendering, canonical_json,
  objective_language_lint, rendering_budget_record, rendering_receipt_data,
  rendering_receipt_envelope, renderer_source_sha256, render_template_sha256

const RENDERER_ID = "comprehensive_report_renderer"
const RENDERER_VERSION = "2"
const TEMPLATE_VERSION = "criterion-report-template-v2"
const TEMPLATE_CONTRACT = join([
  "calculation_details:model,system_sizes,check_totals,conclusion_totals",
  "checks_performed:check,system_size_or_calculation_part,result,measured_value,calculated_value,required_value_or_limit,reason",
  "checks_not_completed:check,system_size_or_calculation_part,missing_input,found,needed,status,next_step",
  "supported_conclusions:conclusion,status",
  "optional_known_result_comparison:readable_check_rows",
  "technical_details:identifiers,criterion_source_relationships,large_saved_result_files,files_used_for_report",
  "newline:LF",
], "\n") * "\n"

renderer_source_sha256() = bytes2hex(sha256(read(@__FILE__)))
render_template_sha256() = bytes2hex(sha256(codeunits(TEMPLATE_CONTRACT)))

function canonical_json(value)
  value === nothing && return "null"
  value isa Bool && return value ? "true" : "false"
  value isa Integer && return string(value)
  if value isa AbstractFloat
    isfinite(value) || error("Renderer refuses non-finite numbers.")
    return repr(value)
  elseif value isa Real
    return string(value)
  elseif value isa AbstractString
    escaped = IOBuffer()
    for character in String(value)
      if character == '\\'
        print(escaped, "\\\\")
      elseif character == '"'
        print(escaped, "\\\"")
      elseif character == '\n'
        print(escaped, "\\n")
      elseif character == '\r'
        print(escaped, "\\r")
      elseif character == '\t'
        print(escaped, "\\t")
      elseif character == '\b'
        print(escaped, "\\b")
      elseif character == '\f'
        print(escaped, "\\f")
      elseif Int(character) < 0x20
        print(escaped, "\\u", lpad(string(Int(character); base = 16), 4, '0'))
      else
        print(escaped, character)
      end
    end
    return "\"$(String(take!(escaped)))\""
  elseif value isa AbstractMatrix
    return canonical_json([collect(row) for row in eachrow(value)])
  elseif value isa AbstractVector || value isa Tuple
    return "[" * join(canonical_json.(collect(value)), ",") * "]"
  elseif value isa AbstractDict
    pairs_sorted = sort!(
      [(String(key), child) for (key, child) in pairs(value)]; by = first,
    )
    length(unique(first.(pairs_sorted))) == length(pairs_sorted) ||
      error("Renderer refuses dictionary keys that collide after string normalization.")
    return "{" * join(
      [canonical_json(key) * ":" * canonical_json(child) for (key, child) in pairs_sorted],
      ",",
    ) * "}"
  end
  return canonical_json(string(value))
end

function budget_value(budget, field)
  if budget isa AbstractDict
    key = String(field)
    haskey(budget, key) && return Int(budget[key])
    field == :maximum_report_json_bytes && haskey(budget, "maximum_comprehensive_json_bytes") &&
      return Int(budget["maximum_comprehensive_json_bytes"])
  else
    hasproperty(budget, field) && return Int(getproperty(budget, field))
    field == :maximum_report_json_bytes && hasproperty(budget, :maximum_comprehensive_json_bytes) &&
      return Int(getproperty(budget, :maximum_comprehensive_json_bytes))
  end
  error("Rendering budget lacks $(field).")
end

function rendering_budget_record(budget = HarnessTypes.DEFAULT_RENDERING_BUDGET)
  return Dict{String, Any}(
    "policy_id" => "diagnostic_rendering_budget_v1",
    "policy_version" => "1",
    "maximum_inline_scalar_count" => budget_value(budget, :maximum_inline_scalar_count),
    "maximum_inline_vector_length" => budget_value(budget, :maximum_inline_vector_length),
    "maximum_inline_matrix_dimension" => budget_value(budget, :maximum_inline_matrix_dimension),
    "maximum_inline_table_rows" => budget_value(budget, :maximum_inline_table_rows),
    "maximum_inline_json_bytes" => budget_value(budget, :maximum_inline_json_bytes),
    "maximum_markdown_bytes" => budget_value(budget, :maximum_markdown_bytes),
    "maximum_report_json_bytes" => budget_value(budget, :maximum_report_json_bytes),
  )
end

function value_metrics(value)
  encoded_bytes = ncodeunits(canonical_json(value))
  if value isa AbstractMatrix
    rows, columns = size(value)
    return (
      scalar_count = length(value), maximum_vector_length = max(rows, columns),
      maximum_matrix_dimension = max(rows, columns), maximum_table_rows = 0,
      maximum_json_bytes = encoded_bytes,
    )
  elseif value isa AbstractDict
    children = [value_metrics(child) for child in values(value)]
    return (
      scalar_count = sum(child.scalar_count for child in children; init = 0),
      maximum_vector_length = maximum((child.maximum_vector_length for child in children); init = 0),
      maximum_matrix_dimension = maximum((child.maximum_matrix_dimension for child in children); init = 0),
      maximum_table_rows = maximum((child.maximum_table_rows for child in children); init = 0),
      maximum_json_bytes = encoded_bytes,
    )
  elseif value isa AbstractVector || value isa Tuple
    vector = collect(value)
    children = [value_metrics(child) for child in vector]
    matrix_dimension = 0
    if !isempty(vector) && all(child -> child isa AbstractVector || child isa Tuple, vector)
      row_lengths = length.(vector)
      length(unique(row_lengths)) == 1 &&
        (matrix_dimension = max(length(vector), first(row_lengths)))
    end
    table_rows = !isempty(vector) && all(child -> child isa AbstractDict, vector) ? length(vector) : 0
    return (
      scalar_count = sum(child.scalar_count for child in children; init = 0),
      maximum_vector_length = max(
        length(vector), maximum((child.maximum_vector_length for child in children); init = 0),
      ),
      maximum_matrix_dimension = max(
        matrix_dimension,
        maximum((child.maximum_matrix_dimension for child in children); init = 0),
      ),
      maximum_table_rows = max(
        table_rows, maximum((child.maximum_table_rows for child in children); init = 0),
      ),
      maximum_json_bytes = encoded_bytes,
    )
  end
  return (
    scalar_count = value === nothing ? 0 : 1,
    maximum_vector_length = 0,
    maximum_matrix_dimension = 0,
    maximum_table_rows = 0,
    maximum_json_bytes = encoded_bytes,
  )
end

function exceeds_budget(metrics, budget)
  metrics.scalar_count > budget_value(budget, :maximum_inline_scalar_count) && return true
  metrics.maximum_vector_length > budget_value(budget, :maximum_inline_vector_length) && return true
  metrics.maximum_matrix_dimension > budget_value(budget, :maximum_inline_matrix_dimension) && return true
  metrics.maximum_table_rows > budget_value(budget, :maximum_inline_table_rows) && return true
  metrics.maximum_json_bytes > budget_value(budget, :maximum_inline_json_bytes) && return true
  return false
end

function value_shape(value)
  value isa AbstractMatrix && return [size(value, 1), size(value, 2)]
  if value isa AbstractVector
    if !isempty(value) && all(child -> child isa AbstractVector, value)
      lengths = length.(value)
      length(unique(lengths)) == 1 && return [length(value), first(lengths)]
    end
    return [length(value)]
  end
  value isa AbstractDict && return [length(value)]
  return Int[]
end

function sanitized_role(value)
  role = lowercase(replace(String(value), r"[^A-Za-z0-9_]+" => "_"))
  role = strip(role, '_')
  isempty(role) && return "rendered_value"
  isletter(first(role)) || (role = "value_" * role)
  if ncodeunits(role) > 80
    suffix = bytes2hex(sha256(codeunits(role)))[1:16]
    role = first(role, 63) * "_" * suffix
  end
  return role
end

function record_count(value)
  value isa AbstractVector && return length(value)
  value isa AbstractDict && haskey(value, "records") && value["records"] isa AbstractVector &&
    return length(value["records"])
  return nothing
end

function mes_summary(value, count_value)
  value isa AbstractVector || return nothing
  all(item -> item isa AbstractDict, value) || return nothing
  converged = count(item -> Bool(get(item, "converged", false)), value)
  selected_count = count(item -> Bool(get(item, "selected", false)), value)
  histogram = Dict{String, Int}()
  for item in value
    reason = String(get(item, "termination_reason", "UNRECORDED"))
    histogram[reason] = get(histogram, reason, 0) + 1
  end
  function maximum_recorded(keys; selected_only = false)
    recorded = Float64[]
    for item in value
      selected_only && !Bool(get(item, "selected", false)) && continue
      for key in keys
        if haskey(item, key) && item[key] isa Real
          push!(recorded, Float64(item[key]))
          break
        end
      end
    end
    return isempty(recorded) ? nothing : maximum(recorded)
  end
  coefficient_error = maximum_recorded([
    "reproduction_coefficient_error", "maximum_reproduction_coefficient_error",
  ])
  purity_error = maximum_recorded([
    "reproduction_purity_error", "maximum_reproduction_purity_error",
  ])
  gradient_norm = maximum_recorded(
    ["gradient_norm", "selected_gradient_norm", "maximum_selected_gradient_norm"];
    selected_only = true,
  )
  attempt_word = count_value == 1 ? "attempt was" : "attempts were"
  selected_word = selected_count == 1 ? "attempt was" : "attempts were"
  parts = String[
    "$(count_value) optimization $(attempt_word) recorded",
    "$(converged) converged",
    "$(selected_count) $(selected_word) selected for the reported result",
  ]
  coefficient_error === nothing || push!(
    parts, "the largest reproduction coefficient error was $(coefficient_error)",
  )
  purity_error === nothing || push!(
    parts, "the largest reproduction purity error was $(purity_error)",
  )
  gradient_norm === nothing || push!(
    parts, "the largest gradient norm among the selected attempts was $(gradient_norm)",
  )
  if !isempty(histogram)
    endings = join(
      ("$(readable_label(reason)): $(count)" for (reason, count) in
        sort!(collect(histogram); by = first)),
      ", ",
    )
    push!(parts, "recorded endings were $(endings)")
  end
  return uppercasefirst(join(parts, "; ")) * "."
end

function rendered_payload_summary(value, role, metrics, count_value)
  if occursin("mes", role) || occursin("restart", role)
    summary = mes_summary(value, count_value)
    return summary === nothing ?
      "A large set of optimization results was saved outside the main table." :
      summary
  end
  count_value === nothing && return "A large structured result was saved outside the main table."
  record_word = count_value == 1 ? "record" : "records"
  return "A large result containing $(count_value) $(record_word) was saved outside the main table."
end

function summarize_for_rendering(
  value;
  budget = HarnessTypes.DEFAULT_RENDERING_BUDGET,
  payload_writer = nothing,
  payload_role = "rendered_value",
  source_criterion_instance_id = "criterion.unknown@campaign",
  force_externalize = false,
)
  encoded = canonical_json(value)
  metrics = value_metrics(value)
  if !force_externalize && !exceeds_budget(metrics, budget)
    return Dict{String, Any}(
      "inline" => true,
      "value" => value,
      "payload_path" => nothing,
      "payload_sha256" => nothing,
      "json_bytes" => metrics.maximum_json_bytes,
      "scalar_count" => metrics.scalar_count,
      "shape" => value_shape(value),
      "metrics" => metrics,
      "externalized_payload" => nothing,
    )
  end
  role = sanitized_role(payload_role)
  payload_bytes = encoded * "\n"
  digest = bytes2hex(sha256(codeunits(payload_bytes)))
  path = payload_writer === nothing ? nothing : payload_writer(role, payload_bytes, digest)
  count_value = record_count(value)
  rendered_summary = rendered_payload_summary(value, role, metrics, count_value)
  externalized = path === nothing ? nothing : Dict{String, Any}(
    "source_criterion_instance_id" => String(source_criterion_instance_id),
    "role" => role,
    "path" => String(path),
    "media_type" => "application/json",
    "sha256" => digest,
    "byte_count" => ncodeunits(payload_bytes),
    "record_count" => count_value,
    "rendered_summary" => rendered_summary,
  )
  return Dict{String, Any}(
    "inline" => false,
    "value" => nothing,
    "payload_path" => path,
    "payload_sha256" => digest,
    "json_bytes" => metrics.maximum_json_bytes,
    "scalar_count" => metrics.scalar_count,
    "shape" => value_shape(value),
    "metrics" => metrics,
    "externalized_payload" => externalized,
    "rendered_summary" => rendered_summary,
  )
end

function markdown_escape(value)
  text = replace(String(value), '|' => "\\|", '\n' => "<br>", '\r' => "")
  return isempty(text) ? "-" : text
end

function readable_label(value)
  id = String(value)
  id == "BLIND_DIAGNOSTIC" && return "Numerical checks"
  id == "CLAIM_LEDGER" && return "Supported conclusions"
  id == "POST_SEAL_BENCHMARK" && return "Optional comparison with known results"
  id == "BENCHMARK_ELIGIBILITY" && return "Known-result comparison approval"
  id == "PAYLOAD" && return "Large saved result file"
  id == "SOURCE" && return "Source result"
  id == "observable-diagnostic-v2" && return "Numerical checks file v2"
  id == "claim-ledger-v2" && return "Supported conclusions file v2"
  id == "diagnostic-payload-v1" && return "Large saved result file v1"
  startswith(id, "claim.") && return "Conclusion " * readable_label(id[7:end])
  startswith(id, "diagnostic.") && return readable_label(id[12:end]) * " checks"
  words = split(replace(id, r"[._:@/-]+" => " "))
  text = join((lowercase(word) == "mes" ? "MES" : lowercase(word) for word in words), " ")
  text = replace(
    text,
    r"\bclaim ledger\b" => "supported conclusions",
    r"\bartifact ledger\b" => "files used for the report",
    r"\bartifact\b" => "result file",
    r"\bpayload\b" => "saved data file",
    r"\breceipt\b" => "audit record",
    r"\bdiagnostic\b" => "check",
    r"\bpost seal\b" => "optional known-result comparison",
    r"\boracle\b" => "known reference result",
  )
  return isempty(text) ? "Unnamed" : uppercasefirst(text)
end

label_with_id(value) = "$(readable_label(value)) (`$(markdown_escape(value))`)"

function full_status_text(status)
  code = String(status)
  code in ("COMPLETED", "COMPLETE") && return "Finished"
  code == "PARTIAL" && return "Finished, with some results missing"
  code == "PASS" && return "Passed"
  code == "FAIL" && return "Did not pass"
  code == "REPORTED" && return "Calculated"
  code == "AVAILABLE" && return "Available"
  code == "AMBIGUOUS" && return "Several possible results remain"
  code in ("INSUFFICIENT_DATA", "INSUFFICIENT_EVIDENCE") && return "Not enough data"
  code == "UNRESOLVED" && return "The available data do not determine this"
  code == "NOT_APPLICABLE" && return "Not needed for this calculation"
  code == "UNAVAILABLE" && return "No usable result is available"
  code == "NOT_EVALUATED" && return "Not checked"
  code == "DIAGNOSTIC_ONLY" && return "Shown only as an extra check"
  code == "ESTABLISHED" && return "Supported by the completed checks"
  code == "CONTRADICTED" && return "Contradicted by the completed checks"
  code == "FAILED" && return "Stopped because of an error"
  code == "TIMEOUT" && return "Stopped after reaching the time limit"
  code == "RESOURCE_UNAVAILABLE" && return "Required computing resources are not available"
  code == "DEPENDENCY_MISSING" && return "Required software is missing"
  code == "OUTPUT_INVALID" && return "The saved result did not pass the checks"
  return readable_label(code)
end

function reason_text(reason)
  code = String(reason)
  known = Dict(
    "APPLICABLE_AND_EVALUATED" =>
      "The required data were available and the check was completed",
    "APPLICABLE_CALCULATION_NOT_EXECUTED" =>
      "The calculation needed for this check was not run",
    "APPLICABLE_INPUT_MISSING" => "Required input data were missing",
    "APPLICABLE_RAW_VALUE_AVAILABLE" => "The required numerical result was available",
    "APPLICABLE_THRESHOLD_UNRESOLVED" =>
      "No valid comparison criterion could be determined",
    "VERIFIED_NOT_APPLICABLE" => "This check does not apply to this calculation",
    "CALCULATION_OMITTED" => "The calculation needed for this check was not run",
  )
  return get(known, code, readable_label(code))
end

function is_technical_scalar(value)
  text = strip(String(value))
  occursin(r"^[0-9a-fA-F]{64}$", text) && return true
  lowered = lowercase(text)
  startswith(lowered, "repo://") && return true
  startswith(lowered, "lattice_numerics/") && return true
  occursin(r"/(?:inputs|outputs|payloads|summary)/", lowered) && return true
  occursin('/', text) && occursin(r"\.(?:json|toml|jl|md|h5|hdf5)$", lowered) && return true
  tryparse(Float64, text) === nothing || return false
  occursin(r"^[A-Za-z][A-Za-z0-9_-]*(?:[.:@][A-Za-z0-9_.:@/-]+)+$", text) &&
    return true
  occursin(r"^[A-Za-z][A-Za-z0-9._-]*-v[0-9]+$"i, text) && return true
  return false
end

function human_value_text(value)
  value === nothing && return "-"
  value isa Bool && return value ? "Yes" : "No"
  if value isa AbstractString
    is_technical_scalar(value) &&
      return "Recorded; the exact technical value is available in the JSON report"
    return occursin(r"^[A-Z][A-Z0-9_]+$", value) ? full_status_text(value) : String(value)
  end
  value isa AbstractMatrix && return canonical_json(value)
  if value isa AbstractVector || value isa Tuple
    items = collect(value)
    isempty(items) && return "None"
    all(item -> item isa Number || item isa Bool, items) && return canonical_json(items)
    return join(human_value_text.(items), "; ")
  end
  if value isa AbstractDict
    technical_key = function (key)
      text = lowercase(String(key))
      return text == "id" || endswith(text, "_id") || occursin("sha256", text) ||
        text in ("path", "source_artifacts", "parent_artifacts")
    end
    entries = [
      "$(readable_label(key)): $(human_value_text(child))"
      for (key, child) in sort!(collect(pairs(value)); by = item -> String(first(item)))
      if !technical_key(key)
    ]
    return isempty(entries) ?
      "The structured result is available in the JSON report" : join(entries, "; ")
  end
  return canonical_json(value)
end

function missing_input_text(value)
  text = strip(String(value))
  text == "typed_source_operand" && return "A required numerical result"
  text == "source_selection" && return "A unique source result"
  occursin(r"^[A-Za-z0-9_.:@/-]+$", text) && return readable_label(text)
  return replace(
    text,
    r"\bsource artifact\b"i => "numerical result",
    r"\bartifact\b"i => "result file",
    r"\bcriterion\b"i => "check",
    r"\bscope\b"i => "system size or calculation part",
  )
end

function next_step_text(value)
  text = strip(String(value))
  known = Dict(
    "Produce the registered source artifact for this criterion scope." =>
      "Run the calculation that provides the data needed for this check.",
    "Produce a current typed artifact for this criterion." =>
      "Run the current calculation that provides the data needed for this check.",
    "Execute the registered criterion calculation." =>
      "Run the calculation needed for this check.",
  )
  haskey(known, text) && return known[text]
  occursin(r"^[A-Za-z0-9_.:@/-]+$", text) && return readable_label(text) * "."
  return replace(
    text,
    r"\bsource artifact\b"i => "numerical result",
    r"\bartifact\b"i => "result file",
    r"\bcriterion\b"i => "check",
    r"\bscope\b"i => "system size or calculation part",
  )
end

function plain_count_summary(value)
  value isa AbstractDict || return value
  entries = sort!(collect(pairs(value)); by = item -> String(first(item)))
  return join((key == "total" ? "Total: $(count)" :
    "$(full_status_text(key)): $(count)" for (key, count) in entries), ", ")
end

function render_cell(
  value;
  budget,
  payload_writer,
  payload_role,
  source_criterion_instance_id,
  force_externalize = false,
)
  value === nothing && return "-", nothing
  summary = summarize_for_rendering(
    value;
    budget = budget,
    payload_writer = payload_writer,
    payload_role = payload_role,
    source_criterion_instance_id = source_criterion_instance_id,
    force_externalize = force_externalize,
  )
  if Bool(summary["inline"])
    return markdown_escape(human_value_text(summary["value"])), summary
  end
  label = if summary["payload_path"] === nothing
    String(summary["rendered_summary"]) *
      " No separate file was written; the complete value remains in the JSON report."
  else
    String(summary["rendered_summary"]) *
      " See the saved result listed in Technical details."
  end
  return markdown_escape(label), summary
end

function criterion_value(criterion, field)
  result = get(criterion, field, nothing)
  result isa AbstractDict && haskey(result, "value") && return result["value"]
  return result
end

function criterion_scope_id(criterion)
  scope = get(criterion, "scope", "campaign")
  return scope isa AbstractDict ? String(get(scope, "scope_id", "campaign")) : String(scope)
end

function criterion_instance_id(criterion)
  return String(get(
    criterion,
    "criterion_instance_id",
    "$(criterion["criterion_id"])@$(criterion_scope_id(criterion))",
  ))
end

artifact_data(artifact) = artifact isa AbstractDict && haskey(artifact, "data") ? artifact["data"] : artifact

function claims_from_input(claims)
  claims isa AbstractVector && return claims
  return get(artifact_data(claims), "claims", Any[])
end

report_data(report) = artifact_data(report)

function render_criterion_table!(io, criteria, summaries, budget, payload_writer, namespace)
  println(io, "| Check | System size or calculation part | Result | Measured value | Calculated value | Required value or limit | Reason |")
  println(io, "| --- | --- | --- | --- | --- | --- | --- |")
  ordered = sort!(collect(criteria); by = item -> (
    criterion_scope_id(item), String(item["criterion_id"]), criterion_instance_id(item),
  ))
  for criterion in ordered
    id = String(criterion["criterion_id"])
    instance_id = criterion_instance_id(criterion)
    render_value = function (value, role)
      used_scalars = sum(
        Int(summary["metrics"].scalar_count)
        for summary in summaries if Bool(summary["inline"]);
        init = 0,
      )
      metrics = value === nothing ? nothing : value_metrics(value)
      force_externalize = metrics !== nothing &&
        used_scalars + metrics.scalar_count > budget_value(budget, :maximum_inline_scalar_count)
      return render_cell(
        value; budget = budget, payload_writer = payload_writer, payload_role = role,
        source_criterion_instance_id = instance_id,
        force_externalize = force_externalize,
      )
    end
    raw_cell, raw_summary = render_value(
      criterion_value(criterion, "raw_result"), "$(namespace)_$(instance_id)_raw",
    )
    raw_summary === nothing || push!(summaries, raw_summary)
    derived_cell, derived_summary = render_value(
      criterion_value(criterion, "derived_result"), "$(namespace)_$(instance_id)_derived",
    )
    derived_summary === nothing || push!(summaries, derived_summary)
    threshold_cell, threshold_summary = render_value(
      get(criterion, "threshold", nothing), "$(namespace)_$(instance_id)_threshold",
    )
    threshold_summary === nothing || push!(summaries, threshold_summary)
    println(
      io, "| ", markdown_escape(readable_label(id)), " | ",
      markdown_escape(readable_label(criterion_scope_id(criterion))),
      " | ", markdown_escape(full_status_text(criterion["status"])), " | ", raw_cell, " | ",
      derived_cell, " | ", threshold_cell, " | ",
      markdown_escape(reason_text(get(criterion, "reason_code", "unrecorded"))), " |",
    )
  end
  return length(ordered)
end

function render_metadata!(io, report)
  data = report_data(report)
  sizes = get(data, "system_sizes", Any[])
  size_text = sizes isa AbstractVector ?
    join(readable_label.(String.(sizes)), ", ") : readable_label(sizes)
  rows = [
    "Model" => readable_label(get(data, "model_id", "unknown")),
    "System sizes included in this report" => isempty(size_text) ? "None recorded" : size_text,
    "Check totals" => plain_count_summary(get(data, "criterion_counts", Dict())),
    "Conclusion totals" => plain_count_summary(get(data, "claim_counts", Dict())),
  ]
  println(io, "| Field | Value |")
  println(io, "| --- | --- |")
  for (field, value) in rows
    println(io, "| ", field, " | ", markdown_escape(value), " |")
  end
end

const NUMERICAL_METHOD_NAMES = Dict(
  "full_diagonalization" => "Full diagonalization",
  "matrix_free_lanczos" => "Lanczos method with matrix-free Hamiltonian-vector multiplication",
  "lanczos" => "Lanczos method",
  "restarted_lanczos" => "Restarted Lanczos method",
  "symmetry_resolved_lanczos" => "Symmetry-resolved Lanczos method",
  "stabilizer_formalism" => "Stabilizer formalism",
  "dmrg" => "Density-matrix renormalization group",
  "dmrg_or_mps" => "Density-matrix renormalization group or matrix product states",
  "mes" => "Minimum-entanglement-state search",
)

function numerical_method_text(result)
  for control in get(result, "numerical_controls", Any[])
    get(control, "name", "") in ("method_family", "numerical_method") || continue
    value = get(control, "value", nothing)
    value isa AbstractString || continue
    key = replace(lowercase(strip(value)), r"[-\s]+" => "_")
    haskey(NUMERICAL_METHOD_NAMES, key) && return NUMERICAL_METHOD_NAMES[key]
  end
  method = get(result, "method", "common")
  method == "ed" && return "Finite-system diagonalization; the specific algorithm was not recorded"
  method == "dmrg" && return "Density-matrix renormalization group"
  return "The numerical method was not recorded in the supplied results"
end

const GROUND_SYMBOL_DEFINITIONS =
  "q is the candidate ground-state multiplicity; δ is the maximum energy splitting " *
  "within that multiplet; Δ is the gap from the multiplet to the next computed state; " *
  "δ/Δ is the dimensionless finite-size splitting ratio."

const SCIENTIFIC_TERM_DEFINITIONS = (
  "Hilbert space" => "Hilbert space is the vector space of quantum states.",
  "momentum" => "A momentum sector contains states with the same verified translation eigenvalues.",
  "Krylov" => "A Krylov subspace is spanned by repeated Hamiltonian actions on an initial vector.",
  "residual" => "The residual norm measures the error in the computed eigenvalue equation.",
  "MES" => "A minimum-entanglement state (MES) minimizes spatial entanglement within the candidate ground space.",
  "Modular" => "Modular S and T matrices describe exchanging the torus cycles and a Dehn twist in the ground space.",
  "fusion" => "A fusion rule gives the possible charges and their multiplicities when two excitations combine.",
  "Chern" => "A Chern number is an integral of Berry curvature over a closed parameter space.",
  "scaling" => "Finite-size scaling estimates how observables change as the system size increases.",
)

function scientific_definitions(report, diagnostics)
  content = lowercase(canonical_json(Any[report, diagnostics]))
  definitions = String[GROUND_SYMBOL_DEFINITIONS]
  for (term, definition) in SCIENTIFIC_TERM_DEFINITIONS
    occursin(lowercase(term), content) && push!(definitions, definition)
  end
  return join(definitions, " ")
end

function render_missing_data!(io, report)
  data = report_data(report)
  entries = sort!(collect(get(data, "missing_data_ledger", Any[])); by = item -> (
    String(item["criterion_id"]), String(get(item, "criterion_instance_id", "")),
    String(item["missing_input"]),
  ))
  println(io, "| Check | System size or calculation part | Missing input | Found | Needed | Status | Next step |")
  println(io, "| --- | --- | --- | --- | --- | --- | --- |")
  for entry in entries
    scope = get(entry, "scope", Dict("scope_id" => "campaign"))
    scope_id = scope isa AbstractDict ? get(scope, "scope_id", "campaign") : scope
    println(
      io, "| ", markdown_escape(readable_label(entry["criterion_id"])), " | ",
      markdown_escape(readable_label(scope_id)), " | ",
      markdown_escape(missing_input_text(entry["missing_input"])), " | ",
      markdown_escape(human_value_text(get(entry, "observed", nothing))), " | ",
      markdown_escape(human_value_text(get(entry, "required", nothing))), " | ",
      markdown_escape(full_status_text(entry["status"])), " | ",
      markdown_escape(next_step_text(entry["next_executable_action"])), " |",
    )
  end
  isempty(entries) && println(io, "| - | - | - | - | - | - | No missing inputs were recorded. |")
end

function render_claims!(io, claims)
  ordered = sort!(collect(claims_from_input(claims)); by = item -> String(item["claim_id"]))
  println(io, "| Conclusion | Status |")
  println(io, "| --- | --- |")
  for claim in ordered
    println(
      io, "| ", markdown_escape(readable_label(claim["claim_id"])), " | ",
      markdown_escape(full_status_text(claim["status"])), " |",
    )
  end
  return length(ordered)
end

function render_technical_metadata!(io, report)
  data = report_data(report)
  rows = Pair{String, Any}[
    "Report ID" => get(data, "report_id", get(report, "artifact_id", "unknown")),
    "Report file ID" => get(report, "artifact_id", "unknown"),
    "Model ID" => get(data, "model_id", "unknown"),
    "Calculation IDs" => get(data, "run_or_campaign_ids", Any[]),
  ]
  for (label, key) in (
    "Resource profile ID" => "resource_profile_id",
    "Resource check ID" => "resource_probe_id",
    "Model snapshot SHA-256" => "model_snapshot_sha256",
    "Implementation SHA-256 values" => "implementation_hashes",
  )
    haskey(data, key) && push!(rows, label => data[key])
  end
  println(io, "| Item | Technical value |")
  println(io, "| --- | --- |")
  for (label, value) in rows
    println(io, "| ", label, " | ", markdown_escape(canonical_json(value)), " |")
  end
end

function render_source_relationships!(io, diagnostics)
  entries = Any[]
  for diagnostic in diagnostics
    data = artifact_data(diagnostic)
    for criterion in get(data, "criteria", Any[])
      for source in get(criterion, "source_artifacts", Any[])
        push!(entries, Dict{String, Any}(
          "criterion_id" => String(criterion["criterion_id"]),
          "scope_id" => criterion_scope_id(criterion),
          "artifact_type" => String(get(source, "artifact_type", "unknown")),
          "artifact_id" => String(get(source, "artifact_id", "unknown")),
          "path" => String(get(source, "path", "unknown")),
          "sha256" => String(get(source, "sha256", "unknown")),
        ))
      end
    end
  end
  sort!(entries; by = entry -> (
    entry["criterion_id"], entry["scope_id"], entry["artifact_type"],
    entry["artifact_id"], entry["path"], entry["sha256"],
  ))
  println(io, "| Check | Calculation part | Source file type | Source file ID | Path | SHA-256 |")
  println(io, "| --- | --- | --- | --- | --- | --- |")
  for entry in entries
    println(
      io, "| ", label_with_id(entry["criterion_id"]), " | ",
      markdown_escape(entry["scope_id"]), " | ",
      label_with_id(entry["artifact_type"]), " | ",
      label_with_id(entry["artifact_id"]), " | ",
      markdown_escape(entry["path"]), " | ", markdown_escape(entry["sha256"]), " |",
    )
  end
  isempty(entries) && println(io, "| - | - | - | - | - | No source-file relationships were recorded. |")
end

function render_payloads!(io, report, externalized_payloads)
  data = report_data(report)
  recorded = collect(get(data, "report_payloads", Any[]))
  generated = Any[
    Dict{String, Any}(
      "role" => payload["role"], "path" => payload["path"],
      "sha256" => payload["sha256"], "byte_count" => payload["byte_count"],
      "record_count" => payload["record_count"], "summary" => payload["rendered_summary"],
    )
    for payload in externalized_payloads
  ]
  entries = vcat(recorded, generated)
  sort!(entries; by = item -> (
    String(item["path"]), String(item["sha256"]), String(item["role"]),
  ))
  println(io, "| Purpose | Path | SHA-256 | Bytes | Records | Summary |")
  println(io, "| --- | --- | --- | --- | --- | --- |")
  for payload in entries
    summary = get(payload, "summary", get(payload, "rendered_summary", Dict()))
    summary_text = summary isa AbstractDict ? canonical_json(summary) : String(summary)
    println(
      io, "| ", label_with_id(payload["role"]), " | ",
      markdown_escape(payload["path"]), " | ", markdown_escape(payload["sha256"]), " | ",
      markdown_escape(canonical_json(get(payload, "byte_count", 0))), " | ",
      markdown_escape(canonical_json(get(payload, "record_count", nothing))), " | ",
      markdown_escape(summary_text), " |",
    )
  end
  isempty(entries) && println(io, "| - | - | - | 0 | - | No large saved result files were recorded. |")
end

function render_artifacts!(io, report)
  entries = sort!(collect(get(report_data(report), "artifact_ledger", Any[])); by = item -> (
    String(item["role"]), String(item["artifact_type"]), String(item["artifact_id"]), String(item["path"]),
  ))
  println(io, "| Purpose | File type | File ID | Path | SHA-256 |")
  println(io, "| --- | --- | --- | --- | --- |")
  for entry in entries
    println(
      io, "| ", label_with_id(entry["role"]), " | ",
      label_with_id(entry["artifact_type"]), " | ",
      label_with_id(entry["artifact_id"]), " | ",
      markdown_escape(entry["path"]), " | ", markdown_escape(entry["sha256"]), " |",
    )
  end
end

function english_forbidden_phrases()
  return [
    ("objective_en_001", "like" * "ly"),
    ("objective_en_002", "probab" * "ly"),
    ("objective_en_003", "sug" * "gests"),
    ("objective_en_004", "appears" * "\\s+" * "to"),
    ("objective_en_005", "se" * "ems"),
    ("objective_en_006", "may" * "\\s+" * "indicate"),
    ("objective_en_007", "possib" * "ly"),
    ("objective_en_008", "we" * "\\s+" * "believe"),
    ("objective_en_009", "we" * "\\s+" * "expect"),
  ]
end

function chinese_forbidden_phrases()
  return [
    ("could_be", "\u53ef\u80fd\u662f"),
    ("roughly", "\u5927\u6982"),
    ("seemingly", "\u4f3c\u4e4e"),
    ("looks_like", "\u770b\u8d77\u6765"),
    ("implies", "\u6697\u793a"),
    ("speculate", "\u63a8\u6d4b"),
    ("we_think", "\u6211\u4eec\u8ba4\u4e3a"),
    ("we_expect_zh", "\u6211\u4eec\u9884\u8ba1"),
    ("leans_toward", "\u503e\u5411\u4e8e"),
  ]
end

function character_column(line, byte_offset)
  byte_offset <= firstindex(line) && return 1
  return length(SubString(line, firstindex(line), prevind(line, byte_offset))) + 1
end

function objective_language_lint(markdown)
  findings = Any[]
  section = "document"
  for (line_number, line) in enumerate(split(String(markdown), '\n'; keepempty = true))
    startswith(line, "#") && (section = strip(replace(line, r"^#+\s*" => "")))
    for (phrase_id, pattern) in english_forbidden_phrases()
      for matched in eachmatch(Regex("\\b(?:" * pattern * ")\\b", "i"), line)
        push!(findings, Dict{String, Any}(
          "phrase_id" => phrase_id, "language" => "en", "line_number" => line_number,
          "column_number" => character_column(line, matched.offset), "section" => section,
        ))
      end
    end
    for (phrase_id, phrase) in chinese_forbidden_phrases()
      start = firstindex(line)
      while start <= ncodeunits(line)
        found = findnext(phrase, line, start)
        found === nothing && break
        push!(findings, Dict{String, Any}(
          "phrase_id" => phrase_id, "language" => "zh", "line_number" => line_number,
          "column_number" => character_column(line, first(found)), "section" => section,
        ))
        start = nextind(line, last(found))
      end
    end
  end
  return Dict{String, Any}(
    "policy_version" => "objective-language-v1",
    "passed" => isempty(findings),
    "checked_sections" => ["blind_report", "post_seal_benchmark_appendix"],
    "forbidden_phrase_count" => length(findings),
    "matches" => findings,
  )
end

function normalize_budget_exceptions(exceptions)
  result = Dict{String, Any}()
  for exception in exceptions
    exception isa AbstractDict || error("A rendering budget exception must be an object.")
    metric = String(exception["metric"])
    haskey(result, metric) && error("Duplicate budget exception for $(metric).")
    Bool(get(exception, "bounded", false)) || error("A rendering budget exception must be bounded.")
    reason = strip(String(get(exception, "reason", "")))
    isempty(reason) && error("A rendering budget exception requires a reason.")
    result[metric] = Dict{String, Any}(
      "metric" => metric, "limit" => Int(exception["limit"]),
      "observed" => Int(exception["observed"]), "reason" => reason, "bounded" => true,
    )
  end
  return result
end

function require_size_exception!(used, supplied, metric, limit, observed, legacy_reason)
  observed <= limit && return
  exception = get(supplied, metric, nothing)
  if exception === nothing && legacy_reason isa AbstractString && !isempty(strip(legacy_reason))
    exception = Dict{String, Any}(
      "metric" => metric, "limit" => limit, "observed" => observed,
      "reason" => String(legacy_reason), "bounded" => true,
    )
  end
  exception === nothing && error("$(metric) exceeds the registered rendering budget.")
  Int(exception["limit"]) == limit || error("$(metric) exception records the wrong limit.")
  Int(exception["observed"]) == observed || error("$(metric) exception records the wrong observation.")
  used[metric] = exception
end

function render_bounded_markdown(
  report,
  diagnostics,
  claims;
  budget = HarnessTypes.DEFAULT_RENDERING_BUDGET,
  payload_writer = nothing,
  size_exception = nothing,
  budget_exceptions = Any[],
  post_seal_benchmark_appendices = Any[],
  language = "en",
)
  language == "en" || error("The v2 bounded renderer currently supports language=en only.")
  report_bytes = ncodeunits(canonical_json(report) * "\n")
  supplied_exceptions = normalize_budget_exceptions(budget_exceptions)
  used_exceptions = Dict{String, Any}()
  require_size_exception!(
    used_exceptions, supplied_exceptions, "REPORT_JSON_BYTES",
    budget_value(budget, :maximum_report_json_bytes), report_bytes, size_exception,
  )

  io = IOBuffer()
  println(io, "# Detailed Numerical Check Report")
  println(io)
  println(io, "## Calculation details")
  println(io)
  println(io, "Numerical method: ", numerical_method_text(report), ".\n")
  println(io, scientific_definitions(report, diagnostics), "\n")
  render_metadata!(io, report)
  println(io)
  println(io, "## Checks performed")
  payload_summaries = Any[]
  criterion_row_count = 0
  ordered_diagnostics = sort!(collect(diagnostics); by = item -> begin
    data = artifact_data(item)
    scope = get(data, "scope", Dict("scope_id" => "campaign"))
    scope_id = scope isa AbstractDict ? String(get(scope, "scope_id", "campaign")) : String(scope)
    (
      String(get(data, "suite_id", "")), scope_id,
      String(get(data, "diagnostic_instance_id", get(item, "artifact_id", ""))),
    )
  end)
  for diagnostic in ordered_diagnostics
    data = artifact_data(diagnostic)
    suite_id = String(get(data, "suite_id", "unknown"))
    scope = get(data, "scope", Dict("scope_id" => "campaign"))
    scope_id = scope isa AbstractDict ? get(scope, "scope_id", "campaign") : scope
    println(io)
    println(io, "### ", readable_label(suite_id), " — ", readable_label(scope_id))
    println(io)
    criterion_row_count += render_criterion_table!(
      io, get(data, "criteria", Any[]), payload_summaries, budget, payload_writer,
      String(get(data, "diagnostic_instance_id", suite_id)),
    )
  end

  println(io)
  println(io, "## Checks that could not be completed")
  println(io)
  render_missing_data!(io, report)
  println(io)
  println(io, "## Conclusions supported by the checks")
  println(io)
  claim_row_count = render_claims!(io, claims)
  println(io)
  println(io, "## Optional comparison with known results")
  if isempty(post_seal_benchmark_appendices)
    println(io)
    println(io, "No optional comparison with known results was requested.")
  else
    for appendix in sort!(collect(post_seal_benchmark_appendices); by = item -> String(item["artifact_id"]))
      println(io)
      println(io, "### ", readable_label(appendix["artifact_id"]))
      println(io)
      criterion_row_count += render_criterion_table!(
        io, get(artifact_data(appendix), "criteria", Any[]), payload_summaries,
        budget, payload_writer, String(appendix["artifact_id"]),
      )
    end
  end
  externalized_payloads = Any[
    summary["externalized_payload"] for summary in payload_summaries
    if get(summary, "externalized_payload", nothing) !== nothing
  ]
  sort!(externalized_payloads; by = item -> (
    String(item["source_criterion_instance_id"]), String(item["role"]), String(item["path"]),
  ))
  println(io)
  println(io, "## Technical details")
  println(io)
  println(io, "Exact identifiers, hashes, file paths, and file relationships are collected here for reproducibility. They are also available in the JSON report.")
  println(io)
  println(io, "### Identifiers")
  println(io)
  render_technical_metadata!(io, report)
  println(io)
  println(io, "### Source files for individual checks")
  println(io)
  render_source_relationships!(
    io, vcat(ordered_diagnostics, collect(post_seal_benchmark_appendices)),
  )
  println(io)
  println(io, "### Large saved result files")
  println(io)
  render_payloads!(io, report, externalized_payloads)
  println(io)
  println(io, "### Files used for this report")
  println(io)
  render_artifacts!(io, report)
  markdown = String(take!(io))

  markdown_bytes = ncodeunits(markdown)
  require_size_exception!(
    used_exceptions, supplied_exceptions, "MARKDOWN_BYTES",
    budget_value(budget, :maximum_markdown_bytes), markdown_bytes, size_exception,
  )
  unused = setdiff(Set(keys(supplied_exceptions)), Set(keys(used_exceptions)))
  isempty(unused) || error("Unused rendering budget exceptions: $(sort!(collect(unused))).")

  inline = [summary for summary in payload_summaries if Bool(summary["inline"])]
  inline_usage = Dict{String, Any}(
    "scalar_count" => sum(Int(summary["metrics"].scalar_count) for summary in inline; init = 0),
    "maximum_vector_length" => maximum(
      (Int(summary["metrics"].maximum_vector_length) for summary in inline); init = 0,
    ),
    "maximum_matrix_dimension" => maximum(
      (Int(summary["metrics"].maximum_matrix_dimension) for summary in inline); init = 0,
    ),
    "maximum_table_rows" => maximum(
      (Int(summary["metrics"].maximum_table_rows) for summary in inline); init = 0,
    ),
    "maximum_json_bytes" => maximum(
      (Int(summary["metrics"].maximum_json_bytes) for summary in inline); init = 0,
    ),
  )
  inline_usage["within_budget"] =
    inline_usage["scalar_count"] <= budget_value(budget, :maximum_inline_scalar_count) &&
    inline_usage["maximum_vector_length"] <= budget_value(budget, :maximum_inline_vector_length) &&
    inline_usage["maximum_matrix_dimension"] <= budget_value(budget, :maximum_inline_matrix_dimension) &&
    inline_usage["maximum_table_rows"] <= budget_value(budget, :maximum_inline_table_rows) &&
    inline_usage["maximum_json_bytes"] <= budget_value(budget, :maximum_inline_json_bytes)

  lint = objective_language_lint(markdown)
  exceptions_used = sort!(collect(values(used_exceptions)); by = item -> String(item["metric"]))
  return (
    markdown = markdown,
    payload_summaries = payload_summaries,
    externalized_payloads = externalized_payloads,
    inline_usage = inline_usage,
    budget_exceptions = exceptions_used,
    objective_language_lint = lint,
    criterion_row_count = criterion_row_count,
    claim_row_count = claim_row_count,
    report_json_bytes = report_bytes,
    rendering_usage = Dict{String, Any}(
      "markdown_bytes" => markdown_bytes, "report_json_bytes" => report_bytes,
      "externalized_value_count" => count(summary -> !Bool(summary["inline"]), payload_summaries),
      "inline_value_count" => length(inline), "size_exception" => size_exception,
    ),
  )
end

function rendering_receipt_data(
  rendered;
  source_report_artifact_id,
  source_report_path,
  source_report_json_sha256,
  output_markdown_path,
  budget = HarnessTypes.DEFAULT_RENDERING_BUDGET,
  language = "en",
)
  missing_paths = [
    summary for summary in rendered.payload_summaries
    if !Bool(summary["inline"]) && summary["externalized_payload"] === nothing
  ]
  isempty(missing_paths) || error("Oversized rendered values require materialized payload paths.")
  markdown_hash = bytes2hex(sha256(codeunits(rendered.markdown)))
  return Dict{String, Any}(
    "source_report_artifact_id" => String(source_report_artifact_id),
    "source_report_path" => String(source_report_path),
    "source_report_json_sha256" => String(source_report_json_sha256),
    "template_version" => TEMPLATE_VERSION,
    "template_sha256" => render_template_sha256(),
    "renderer_id" => RENDERER_ID,
    "renderer_version" => RENDERER_VERSION,
    "renderer_source_sha256" => renderer_source_sha256(),
    "output_markdown_path" => String(output_markdown_path),
    "output_markdown_sha256" => markdown_hash,
    "output_markdown_bytes" => ncodeunits(rendered.markdown),
    "criterion_row_count" => Int(rendered.criterion_row_count),
    "claim_row_count" => Int(rendered.claim_row_count),
    "language" => String(language),
    "rendering_budget" => rendering_budget_record(budget),
    "inline_usage" => rendered.inline_usage,
    "externalized_payloads" => rendered.externalized_payloads,
    "budget_exceptions" => rendered.budget_exceptions,
    "deterministic_ordering" => Dict{String, Any}(
      "criterion_sort_keys" => ["suite_id", "scope_id", "criterion_id", "criterion_instance_id"],
      "claim_sort_keys" => ["claim_id"],
      "payload_sort_keys" => ["source_criterion_instance_id", "role", "path"],
      "newline" => "LF", "stable_serialization" => true, "passed" => true,
    ),
    "objective_language_lint" => rendered.objective_language_lint,
  )
end

string_dict(value) = Dict{String, Any}(String(key) => child for (key, child) in value)

function rendering_receipt_envelope(data, source_report; metadata = Dict{String, Any}())
  source_id = String(data["source_report_artifact_id"])
  run_id = String(get(source_report, "run_id", get(metadata, "run_id", "diagnostic-render")))
  output_payload = Dict{String, Any}(
    "role" => "rendered_markdown", "path" => String(data["output_markdown_path"]),
    "media_type" => "text/plain", "sha256" => String(data["output_markdown_sha256"]),
  )
  external_payloads = Any[
    Dict{String, Any}(
      "role" => String(payload["role"]), "path" => String(payload["path"]),
      "media_type" => String(payload["media_type"]), "sha256" => String(payload["sha256"]),
    )
    for payload in data["externalized_payloads"]
  ]
  limitations = String.(get(metadata, "limitations", Any[]))
  for exception in data["budget_exceptions"]
    push!(limitations, "$(exception["metric"]): $(exception["reason"])")
  end
  return Dict{String, Any}(
    "schema_version" => "report-rendering-receipt-v2",
    "artifact_type" => "report-rendering-receipt-v2",
    "artifact_id" => String(get(metadata, "artifact_id", "$(source_id).rendering")),
    "run_id" => String(get(metadata, "run_id", run_id)),
    "producer" => string_dict(get(metadata, "producer", Dict{String, Any}(
      "kind" => "workflow", "component_id" => RENDERER_ID, "component_version" => RENDERER_VERSION,
    ))),
    "method" => String(get(metadata, "method", "common")),
    "implementation" => string_dict(get(metadata, "implementation", Dict{String, Any}(
      "implementation_id" => RENDERER_ID, "version" => RENDERER_VERSION,
      "source_sha256" => renderer_source_sha256(), "registry_status" => "experimental",
    ))),
    "environment" => string_dict(get(metadata, "environment", Dict{String, Any}(
      "environment_id" => "diagnostics",
      "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
    ))),
    "model_snapshot_sha256" => String(source_report["model_snapshot_sha256"]),
    "parent_artifacts" => Any[Dict{String, Any}(
      "artifact_type" => String(source_report["artifact_type"]),
      "artifact_id" => String(source_report["artifact_id"]),
      "path" => String(data["source_report_path"]),
      "sha256" => String(data["source_report_json_sha256"]),
    )],
    "numerical_controls" => get(metadata, "numerical_controls", Any[Dict{String, Any}(
      "name" => "rendering_budget", "semantic_role" => "operational_stop",
      "value" => data["rendering_budget"], "source" => "diagnostic_rendering_budget_v1",
    )]),
    "status" => "COMPLETED",
    "limitations" => sort!(unique(limitations)),
    "payloads" => vcat(Any[output_payload], external_payloads),
    "data" => data,
  )
end

end
