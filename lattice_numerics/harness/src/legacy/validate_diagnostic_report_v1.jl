# Validate criterion-based diagnostic reports and render their canonical Markdown view.

import SHA as DIAGNOSTIC_SHA
import TOML as DIAGNOSTIC_TOML

Base.find_package("JSON3") === nothing && error(
  "JSON3.jl is required in the selected diagnostic environment.",
)
import JSON3 as DIAGNOSTIC_JSON3

const DIAGNOSTIC_CRITERION_STATUSES = (
  "PASS",
  "FAIL",
  "REPORTED",
  "INSUFFICIENT_DATA",
  "NOT_EVALUATED",
  "NOT_APPLICABLE",
  "UNRESOLVED",
)

const DIAGNOSTIC_CRITERION_STATUS_SET = Set(DIAGNOSTIC_CRITERION_STATUSES)

const DIAGNOSTIC_CRITERION_TYPES = Set([
  "STRUCTURAL",
  "NUMERICAL_QUALITY",
  "EVIDENCE_AVAILABILITY",
  "DESCRIPTIVE",
  "INTERPRETATION",
  "BENCHMARK",
  "REPRODUCIBILITY",
])

const DIAGNOSTIC_CLAIM_STATUSES = Set([
  "ESTABLISHED",
  "CONTRADICTED",
  "INSUFFICIENT_EVIDENCE",
  "NOT_EVALUATED",
  "NOT_APPLICABLE",
  "UNRESOLVED",
])

const DIAGNOSTIC_THRESHOLD_ORIGINS = Set([
  "GENERIC_POLICY",
  "WORKFLOW_CONFIGURATION",
  "USER_REQUEST",
  "DERIVED_FROM_UNCERTAINTY",
  "MODEL_BENCHMARK_ORACLE",
  "EXACT_IDENTITY",
  "NONE",
])

const DIAGNOSTIC_COMPARISON_OPERATORS = Set([
  "LT",
  "LE",
  "EQ",
  "GE",
  "GT",
  "WITHIN_RANGE",
  "APPROX_EQUAL",
  "IS_TRUE",
  "IS_FALSE",
  "EXACT_MATCH",
  "NONE",
])

const DIAGNOSTIC_CRITERION_REGISTRY_RELATIVE =
  "lattice_numerics/library/common/diagnostics/criterion_registry.toml"
const DIAGNOSTIC_CLAIM_REGISTRY_RELATIVE =
  "lattice_numerics/library/common/diagnostics/claim_registry.toml"
const DIAGNOSTIC_SUITE_ROOT_RELATIVE =
  "lattice_numerics/library/common/diagnostics/suites"

const DIAGNOSTIC_REQUIRED_SUITE_NAMES = Set([
  "model_input",
  "single_particle_band",
  "ed_execution",
  "spectrum_per_size",
  "spectrum_cross_size",
  "local_indistinguishability",
  "boundary_twist_flow",
  "entanglement_entropy",
  "mes",
  "modular_s",
  "modular_t",
  "tee",
  "benchmark_comparison",
  "reproducibility",
])

const DIAGNOSTIC_TEMPLATE_VERSION = "criterion-markdown-v1"
const DIAGNOSTIC_CRITERION_ROW_MARKER = "<!-- diagnostic-criterion-row -->"
const DIAGNOSTIC_CLAIM_ROW_MARKER = "<!-- diagnostic-claim-row -->"

function diagnostic_file_sha256(path)
  return open(path, "r") do io
    bytes2hex(DIAGNOSTIC_SHA.sha256(io))
  end
end

function diagnostic_find_repository_root()
  git_command = Sys.which("git")
  git_command === nothing && error("Git is required to locate the repository root.")
  root = try
    strip(
      read(
        pipeline(
          `$git_command -C $(@__DIR__) rev-parse --show-toplevel`,
          stderr = devnull,
        ),
        String,
      ),
    )
  catch
    error("Unable to locate the Git repository root.")
  end
  isdir(joinpath(root, "lattice_numerics")) ||
    error("The repository root does not contain lattice_numerics.")
  return root
end

function diagnostic_repository_path(repository_root, relative_path)
  relative_path isa AbstractString || error("Diagnostic path must be a string.")
  startswith(relative_path, "lattice_numerics/") ||
    error("Diagnostic path must be repository-relative under lattice_numerics.")
  occursin('\\', relative_path) &&
    error("Diagnostic path must use POSIX separators.")
  any(part -> part in ("", ".", ".."), split(relative_path, '/')) &&
    error("Diagnostic path contains a forbidden segment.")
  return joinpath(repository_root, split(relative_path, '/')...)
end

function diagnostic_require_contained_file(repository_root, relative_path, role)
  candidate = diagnostic_repository_path(repository_root, String(relative_path))
  isfile(candidate) || error("$(role) does not exist: $(relative_path)")
  root_real = realpath(repository_root)
  candidate_real = realpath(candidate)
  relative_real = relpath(candidate_real, root_real)
  (relative_real == ".." || startswith(relative_real, "../")) &&
    error("$(role) resolves outside the repository through a symbolic link.")
  return candidate_real
end

function diagnostic_read_json(path)
  return DIAGNOSTIC_JSON3.read(read(path, String), Dict{String, Any})
end

function diagnostic_require_keys(object, keys, context)
  object isa AbstractDict || error("$(context) must be an object.")
  for key in keys
    haskey(object, key) || error("Missing $(context) field: $(key)")
  end
  return nothing
end

function diagnostic_decode_pointer_token(token)
  return replace(String(token), "~1" => "/", "~0" => "~")
end

function diagnostic_resolve_pointer(document, pointer)
  pointer_string = String(pointer)
  pointer_string == "" && return document
  pointer_string == "#" && return document
  startswith(pointer_string, "#/") && (pointer_string = pointer_string[2:end])
  startswith(pointer_string, '/') ||
    error("Diagnostic JSON pointer must begin with slash.")
  current = document
  for raw_token in split(pointer_string[2:end], '/')
    token = diagnostic_decode_pointer_token(raw_token)
    if current isa AbstractDict
      haskey(current, token) ||
        error("Diagnostic JSON pointer does not resolve: $(pointer)")
      current = current[token]
    elseif current isa AbstractVector
      index = tryparse(Int, token)
      index === nothing &&
        error("Diagnostic JSON pointer has a noninteger array index.")
      0 <= index < length(current) ||
        error("Diagnostic JSON pointer array index is out of range.")
      current = current[index + 1]
    else
      error("Diagnostic JSON pointer traverses a scalar: $(pointer)")
    end
  end
  return current
end

function diagnostic_json_equal(left, right)
  if left isa Real && !(left isa Bool) && right isa Real && !(right isa Bool)
    return left == right
  elseif left isa AbstractDict && right isa AbstractDict
    Set(String.(keys(left))) == Set(String.(keys(right))) || return false
    return all(
      key -> diagnostic_json_equal(left[key], right[key]),
      String.(keys(left)),
    )
  elseif left isa AbstractVector && right isa AbstractVector
    length(left) == length(right) || return false
    return all(
      index -> diagnostic_json_equal(left[index], right[index]),
      eachindex(left),
    )
  end
  return left == right
end

function diagnostic_canonical_value(value)
  value === nothing && return "null"
  value isa Bool && return value ? "true" : "false"
  if value isa Real
    isfinite(value) || error("Diagnostic rendering refuses non-finite numbers.")
    return string(value)
  elseif value isa AbstractString
    return DIAGNOSTIC_JSON3.write(String(value))
  elseif value isa AbstractVector
    return "[" * join(diagnostic_canonical_value.(value), ",") * "]"
  elseif value isa AbstractDict
    keys_sorted = sort!(String.(collect(keys(value))))
    fields = [
      DIAGNOSTIC_JSON3.write(key) * ":" * diagnostic_canonical_value(value[key])
      for key in keys_sorted
    ]
    return "{" * join(fields, ",") * "}"
  end
  return DIAGNOSTIC_JSON3.write(value)
end

function diagnostic_registry_entries(document, singular_key, plural_key)
  raw = if haskey(document, plural_key)
    document[plural_key]
  elseif haskey(document, singular_key)
    document[singular_key]
  else
    Any[]
  end
  raw isa AbstractVector || error("Registry field $(plural_key) must be an array.")
  return Any[entry for entry in raw]
end

function diagnostic_suite_criterion_ids(document)
  raw = if haskey(document, "criteria")
    document["criteria"]
  elseif haskey(document, "criterion_ids")
    document["criterion_ids"]
  elseif haskey(document, "required_criteria")
    document["required_criteria"]
  else
    Any[]
  end
  raw isa AbstractVector || error("Suite criteria must be an array.")
  return [
    entry isa AbstractDict ? String(entry["criterion_id"]) : String(entry)
    for entry in raw
  ]
end

function diagnostic_entry_suite_id(entry)
  return String(get(entry, "suite_id", get(entry, "suite", "")))
end

function diagnostic_phase_name(value)
  phase = lowercase(String(value))
  phase in ("blind", "blind_diagnosis") && return "BLIND"
  phase in ("post_seal", "post_seal_benchmark") &&
    return "POST_SEAL_BENCHMARK"
  uppercase(String(value)) in ("BLIND", "POST_SEAL_BENCHMARK") &&
    return uppercase(String(value))
  error("Unknown diagnostic evaluation phase: $(value)")
end

function diagnostic_load_registries(repository_root = diagnostic_find_repository_root())
  criterion_path = diagnostic_require_contained_file(
    repository_root,
    DIAGNOSTIC_CRITERION_REGISTRY_RELATIVE,
    "Criterion registry",
  )
  claim_path = diagnostic_require_contained_file(
    repository_root,
    DIAGNOSTIC_CLAIM_REGISTRY_RELATIVE,
    "Claim registry",
  )
  criterion_document = DIAGNOSTIC_TOML.parsefile(criterion_path)
  claim_document = DIAGNOSTIC_TOML.parsefile(claim_path)
  criterion_entries = diagnostic_registry_entries(
    criterion_document,
    "criterion",
    "criteria",
  )
  claim_entries = diagnostic_registry_entries(claim_document, "claim", "claims")

  criteria_by_id = Dict{String, Any}()
  for entry in criterion_entries
    diagnostic_require_keys(entry, ("criterion_id",), "criterion registry entry")
    criterion_id = String(entry["criterion_id"])
    haskey(criteria_by_id, criterion_id) &&
      error("Duplicate criterion registry ID: $(criterion_id)")
    criterion_type = String(get(entry, "criterion_type", ""))
    criterion_type in DIAGNOSTIC_CRITERION_TYPES ||
      error("Invalid criterion type for $(criterion_id): $(criterion_type)")
    isempty(diagnostic_entry_suite_id(entry)) &&
      error("Criterion $(criterion_id) does not declare a suite.")
    criteria_by_id[criterion_id] = entry
  end

  suite_root = diagnostic_repository_path(
    repository_root,
    DIAGNOSTIC_SUITE_ROOT_RELATIVE,
  )
  isdir(suite_root) || error("Diagnostic suite directory does not exist.")
  suite_documents = Dict{String, Any}()
  suite_criteria = Dict{String, Vector{String}}()
  for path in sort!(filter(path -> endswith(path, ".toml"), readdir(suite_root; join = true)))
    document = DIAGNOSTIC_TOML.parsefile(path)
    diagnostic_require_keys(
      document,
      (
        "schema_version",
        "suite_id",
        "suite_version",
        "observable_id",
        "phase",
        "criterion_count",
        "criteria",
      ),
      "criterion suite",
    )
    suite_id = String(get(document, "suite_id", splitext(basename(path))[1]))
    haskey(suite_documents, suite_id) && error("Duplicate suite ID: $(suite_id)")
    ids = diagnostic_suite_criterion_ids(document)
    length(unique(ids)) == length(ids) ||
      error("Suite $(suite_id) repeats a criterion ID.")
    Int(document["criterion_count"]) == length(ids) ||
      error("Suite $(suite_id) criterion count is stale.")
    diagnostic_phase_name(document["phase"])
    suite_documents[suite_id] = document
    suite_criteria[suite_id] = ids
  end
  Set(keys(suite_documents)) == DIAGNOSTIC_REQUIRED_SUITE_NAMES || error(
    "Diagnostic suite set differs from the required fourteen suites.",
  )
  registry_suite_entries = diagnostic_registry_entries(
    criterion_document,
    "suite",
    "suites",
  )
  registry_suites_by_id = Dict(
    String(entry["suite_id"]) => entry for entry in registry_suite_entries
  )
  length(registry_suites_by_id) == length(registry_suite_entries) ||
    error("Criterion registry repeats a suite ID.")
  Set(keys(registry_suites_by_id)) == Set(keys(suite_documents)) ||
    error("Criterion registry and suite-file sets differ.")
  for (suite_id, document) in suite_documents
    registry_suite = registry_suites_by_id[suite_id]
    for key in ("suite_version", "observable_id", "criterion_count")
      string(registry_suite[key]) == string(document[key]) ||
        error("Suite $(suite_id) metadata differs at $(key).")
    end
    diagnostic_phase_name(registry_suite["phase"]) ==
      diagnostic_phase_name(document["phase"]) ||
      error("Suite $(suite_id) phase differs from the registry.")
    expected_path = DIAGNOSTIC_SUITE_ROOT_RELATIVE * "/" * suite_id * ".toml"
    String(registry_suite["path"]) == expected_path ||
      error("Suite $(suite_id) registry path is not canonical.")
  end

  seen_suite_criteria = Set{String}()
  for (suite_id, ids) in suite_criteria
    suite_document = suite_documents[suite_id]
    suite_entry_by_id = Dict(
      String(entry["criterion_id"]) => entry
      for entry in suite_document["criteria"]
    )
    for criterion_id in ids
      haskey(criteria_by_id, criterion_id) ||
        error("Suite $(suite_id) contains unregistered criterion $(criterion_id).")
      registry_entry = criteria_by_id[criterion_id]
      suite_entry = suite_entry_by_id[criterion_id]
      diagnostic_entry_suite_id(registry_entry) == suite_id ||
        error("Criterion $(criterion_id) is assigned to a different suite.")
      String(registry_entry["criterion_version"]) ==
        String(suite_entry["criterion_version"]) ||
        error("Criterion $(criterion_id) version differs between registry and suite.")
      String(registry_entry["criterion_type"]) ==
        String(suite_entry["criterion_type"]) ||
        error("Criterion $(criterion_id) type differs between registry and suite.")
      diagnostic_phase_name(registry_entry["phase"]) ==
        diagnostic_phase_name(suite_document["phase"]) ||
        error("Criterion $(criterion_id) phase differs from its suite.")
      criterion_id in seen_suite_criteria &&
        error("Criterion $(criterion_id) occurs in multiple suites.")
      push!(seen_suite_criteria, criterion_id)
    end
  end
  seen_suite_criteria == Set(keys(criteria_by_id)) ||
    error("Criterion registry and suite files do not form an exact bijection.")

  claims_by_id = Dict{String, Any}()
  decision_rule_ids = Set(
    String(entry["decision_rule_id"])
    for entry in get(claim_document, "decision_rules", Any[])
  )
  length(decision_rule_ids) == length(get(claim_document, "decision_rules", Any[])) ||
    error("Claim registry repeats a decision-rule ID.")
  contradiction_rule_ids = Set(
    String(entry["contradiction_rule_id"])
    for entry in get(claim_document, "contradiction_rules", Any[])
  )
  length(contradiction_rule_ids) ==
    length(get(claim_document, "contradiction_rules", Any[])) ||
    error("Claim registry repeats a contradiction-rule ID.")
  for entry in claim_entries
    diagnostic_require_keys(entry, ("claim_id",), "claim registry entry")
    claim_id = String(entry["claim_id"])
    haskey(claims_by_id, claim_id) && error("Duplicate claim registry ID: $(claim_id)")
    required = Set(String.(get(entry, "required_criteria", Any[])))
    isempty(required) && error("Claim $(claim_id) has no required criteria.")
    optional = Set(String.(get(entry, "optional_criteria", Any[])))
    contradiction = Set(String.(get(entry, "contradiction_criteria", Any[])))
    isempty(intersect(required, optional)) ||
      error("Claim $(claim_id) repeats criteria across required and optional sets.")
    isempty(setdiff(contradiction, required)) ||
      error("Claim $(claim_id) contradiction criteria must be required criteria.")
    String(entry["decision_rule_id"]) in decision_rule_ids ||
      error("Claim $(claim_id) names an unknown decision rule.")
    String(entry["contradiction_rule_id"]) in contradiction_rule_ids ||
      error("Claim $(claim_id) names an unknown contradiction rule.")
    for criterion_id in union(required, optional)
      haskey(criteria_by_id, criterion_id) ||
        error("Claim $(claim_id) references unknown criterion $(criterion_id).")
    end
    phase = lowercase(String(get(
      entry,
      "evidence_phase",
      get(entry, "claim_phase", get(entry, "phase", "blind")),
    )))
    if diagnostic_phase_name(phase) == "BLIND"
      any(
        criterion_id -> String(criteria_by_id[criterion_id]["criterion_type"]) ==
                        "BENCHMARK",
        union(required, optional),
      ) && error("Blind claim $(claim_id) depends on benchmark criteria.")
    end
    claims_by_id[claim_id] = entry
  end

  return (
    criterion_document = criterion_document,
    claim_document = claim_document,
    criteria_by_id = criteria_by_id,
    claims_by_id = claims_by_id,
    suite_documents = suite_documents,
    suite_criteria = suite_criteria,
  )
end

function diagnostic_operand_value(criterion, operand)
  operand isa AbstractDict || return operand
  for key in ("json_pointer", "pointer")
    haskey(operand, key) &&
      return diagnostic_resolve_pointer(criterion, String(operand[key]))
  end
  return operand
end

function diagnostic_comparison_expected_operands(criterion)
  result = criterion["derived_result"] === nothing ?
    criterion["raw_result"] : criterion["derived_result"]
  result isa AbstractDict && haskey(result, "value") ||
    error("Resolved criterion comparison has no bound result value.")
  threshold = criterion["threshold"]
  operator = String(criterion["comparison"]["operator"])
  right = if operator == "WITHIN_RANGE"
    haskey(threshold, "range") ||
      error("WITHIN_RANGE comparison requires threshold.range.")
    threshold["range"]
  else
    haskey(threshold, "value") ||
      error("Resolved comparison requires threshold.value.")
    threshold["value"]
  end
  return (left = result["value"], right = right)
end

function diagnostic_validate_comprehensive_metadata(artifact, data)
  for field in ("model_id", "resource_profile_id", "resource_probe_id")
    value = data[field]
    value isa AbstractString && !isempty(strip(String(value))) ||
      error("Comprehensive report metadata $(field) must be nonempty.")
  end

  sizes = data["system_sizes"]
  sizes isa AbstractVector && !isempty(sizes) ||
    error("Comprehensive report metadata system_sizes must be nonempty.")
  all(size -> size isa AbstractString && !isempty(strip(String(size))), sizes) ||
    error("Comprehensive report system sizes must be nonempty identifiers.")
  length(unique(String.(sizes))) == length(sizes) ||
    error("Comprehensive report system sizes must be unique.")

  hashes = data["implementation_hashes"]
  hashes isa AbstractVector && !isempty(hashes) ||
    error("Comprehensive report implementation hashes must be nonempty.")
  all(
    hash -> hash isa AbstractString && occursin(r"^[0-9a-f]{64}$", String(hash)),
    hashes,
  ) || error("Comprehensive report has an invalid implementation hash.")
  length(unique(String.(hashes))) == length(hashes) ||
    error("Comprehensive report implementation hashes must be unique.")
  implementation = get(artifact, "implementation", nothing)
  diagnostic_require_keys(
    implementation,
    ("source_sha256",),
    "comprehensive report implementation",
  )
  String(implementation["source_sha256"]) in String.(hashes) ||
    error("Comprehensive report omits its envelope implementation hash.")
  return nothing
end

function diagnostic_validate_comparison_operands(criterion)
  comparison = criterion["comparison"]
  diagnostic_require_keys(
    comparison,
    ("left_operand", "right_operand"),
    "criterion comparison",
  )
  expected = diagnostic_comparison_expected_operands(criterion)
  left = diagnostic_operand_value(criterion, comparison["left_operand"])
  right = diagnostic_operand_value(criterion, comparison["right_operand"])
  diagnostic_json_equal(left, expected.left) ||
    error("Comparison left operand is detached from the criterion result value.")
  diagnostic_json_equal(right, expected.right) ||
    error("Comparison right operand is detached from the criterion threshold.")
  return nothing
end

function diagnostic_is_number(value)
  return value isa Real && !(value isa Bool)
end

function diagnostic_comparison_result(criterion)
  comparison = get(criterion, "comparison", nothing)
  comparison === nothing && return nothing
  comparison isa AbstractDict || error("Criterion comparison must be an object or null.")
  operator = uppercase(String(get(
    comparison,
    "operator",
    get(get(criterion, "threshold", Dict{String, Any}()), "comparison_operator", "NONE"),
  )))
  operator in ("NONE", "NOT_APPLICABLE") && return nothing

  left_raw = if haskey(comparison, "left_operand")
    comparison["left_operand"]
  elseif haskey(comparison, "observed")
    comparison["observed"]
  elseif get(criterion, "derived_result", nothing) !== nothing
    criterion["derived_result"]
  else
    get(criterion, "raw_result", nothing)
  end
  right_raw = if haskey(comparison, "right_operand")
    comparison["right_operand"]
  elseif haskey(comparison, "expected")
    comparison["expected"]
  else
    threshold = get(criterion, "threshold", Dict{String, Any}())
    haskey(threshold, "value") ? threshold["value"] :
      haskey(threshold, "range") ? threshold["range"] :
      get(threshold, "expression", nothing)
  end
  left = diagnostic_operand_value(criterion, left_raw)
  right = diagnostic_operand_value(criterion, right_raw)

  if operator in ("<=", "LE", "LESS_THAN_OR_EQUAL")
    diagnostic_is_number(left) && diagnostic_is_number(right) ||
      error("Numeric <= comparison has nonnumeric operands.")
    return left <= right
  elseif operator in ("<", "LT", "LESS_THAN")
    diagnostic_is_number(left) && diagnostic_is_number(right) ||
      error("Numeric < comparison has nonnumeric operands.")
    return left < right
  elseif operator in (">=", "GE", "GREATER_THAN_OR_EQUAL")
    diagnostic_is_number(left) && diagnostic_is_number(right) ||
      error("Numeric >= comparison has nonnumeric operands.")
    return left >= right
  elseif operator in (">", "GT", "GREATER_THAN")
    diagnostic_is_number(left) && diagnostic_is_number(right) ||
      error("Numeric > comparison has nonnumeric operands.")
    return left > right
  elseif operator in (
    "==",
    "EQ",
    "EQUAL",
    "EXACT_EQUAL",
    "EXACT_IDENTITY",
    "EXACT_MATCH",
  )
    return diagnostic_json_equal(left, right)
  elseif operator in ("!=", "NE", "NOT_EQUAL")
    return !diagnostic_json_equal(left, right)
  elseif operator in ("IN_RANGE", "WITHIN_RANGE", "BETWEEN_INCLUSIVE")
    right isa AbstractVector && length(right) == 2 ||
      error("Range comparison requires a two-element right operand.")
    diagnostic_is_number(left) && all(diagnostic_is_number, right) ||
      error("Range comparison requires numeric operands.")
    return right[1] <= left <= right[2]
  elseif operator == "OUTSIDE_RANGE"
    right isa AbstractVector && length(right) == 2 ||
      error("Outside-range comparison requires a two-element right operand.")
    diagnostic_is_number(left) && all(diagnostic_is_number, right) ||
      error("Outside-range comparison requires numeric operands.")
    return left < right[1] || left > right[2]
  elseif operator in ("FINITE", "IS_FINITE")
    if left isa Real
      return isfinite(left)
    elseif left isa AbstractVector
      return all(value -> value isa Real && isfinite(value), left)
    end
    return false
  elseif operator in ("NONEMPTY", "PRESENT")
    collection = left isa AbstractString || left isa AbstractVector ||
                 left isa AbstractDict
    return left !== nothing && (!collection || !isempty(left))
  elseif operator in ("BOOLEAN_TRUE", "PREDICATE_TRUE", "IS_TRUE")
    left isa Bool || error("Boolean comparison requires a Boolean left operand.")
    return left
  elseif operator == "IS_FALSE"
    left isa Bool || error("Boolean comparison requires a Boolean left operand.")
    return !left
  elseif operator in ("APPROX_EQUAL", "APPROXIMATELY_EQUAL")
    diagnostic_is_number(left) && diagnostic_is_number(right) ||
      error("Approximate comparison requires numeric operands.")
    adjustment = get(comparison, "uncertainty_adjustment", nothing)
    absolute_tolerance = if adjustment isa Real
      Float64(adjustment)
    elseif adjustment isa AbstractDict
      Float64(get(adjustment, "absolute", get(adjustment, "value", 0.0)))
    else
      uncertainty = get(criterion, "uncertainty", nothing)
      uncertainty isa AbstractDict ? Float64(get(uncertainty, "absolute", 0.0)) : 0.0
    end
    relative_tolerance = if adjustment isa AbstractDict
      Float64(get(adjustment, "relative", 0.0))
    else
      uncertainty = get(criterion, "uncertainty", nothing)
      uncertainty isa AbstractDict ? Float64(get(uncertainty, "relative", 0.0)) : 0.0
    end
    absolute_tolerance >= 0.0 && relative_tolerance >= 0.0 ||
      error("Approximate-comparison tolerances cannot be negative.")
    return isapprox(
      Float64(left),
      Float64(right);
      atol = absolute_tolerance,
      rtol = relative_tolerance,
    )
  end
  error("Unsupported diagnostic comparison operator: $(operator)")
end

function diagnostic_status_reason_present(criterion)
  reason = get(criterion, "status_reason", "")
  return reason isa AbstractString && !isempty(strip(String(reason)))
end

function diagnostic_missing_reason_present(criterion)
  data_requirement = get(criterion, "data_requirement", Dict{String, Any}())
  missing_inputs = get(data_requirement, "missing_inputs", Any[])
  return !isempty(missing_inputs) || diagnostic_status_reason_present(criterion) ||
         !isempty(get(criterion, "limitations", Any[]))
end

function diagnostic_validate_criterion_record(criterion; registry_entry = nothing)
  diagnostic_require_keys(
    criterion,
    (
      "criterion_id",
      "criterion_version",
      "observable_id",
      "suite_id",
      "evaluation_phase",
      "criterion_type",
      "scope",
      "question",
      "applicability",
      "data_requirement",
      "status",
      "status_reason",
      "raw_result",
      "derived_result",
      "threshold",
      "comparison",
      "uncertainty",
      "source_artifacts",
      "evidence_scope",
      "limitations",
    ),
    "criterion record",
  )
  criterion_id = String(criterion["criterion_id"])
  status = String(criterion["status"])
  criterion_type = String(criterion["criterion_type"])
  phase = String(criterion["evaluation_phase"])
  status in DIAGNOSTIC_CRITERION_STATUS_SET ||
    error("Criterion $(criterion_id) has an unknown status: $(status)")
  criterion_type in DIAGNOSTIC_CRITERION_TYPES ||
    error("Criterion $(criterion_id) has an unknown type: $(criterion_type)")
  phase in ("BLIND", "POST_SEAL_BENCHMARK") ||
    error("Criterion $(criterion_id) has an unknown evaluation phase.")
  criterion_type == "BENCHMARK" && phase != "POST_SEAL_BENCHMARK" &&
    error("Benchmark criterion $(criterion_id) is present in a blind phase.")
  criterion_type != "BENCHMARK" && phase == "POST_SEAL_BENCHMARK" &&
    error("Post-seal benchmark suites may contain only benchmark criteria.")
  criterion_type == "EVIDENCE_AVAILABILITY" && status == "FAIL" &&
    error("Evidence availability cannot fail merely because evidence is absent.")
  criterion_type == "DESCRIPTIVE" && status in ("PASS", "FAIL") &&
    error("Descriptive criterion $(criterion_id) cannot fabricate a verdict.")
  diagnostic_status_reason_present(criterion) ||
    error("Criterion $(criterion_id) lacks a status reason.")

  if registry_entry !== nothing
    String(registry_entry["criterion_id"]) == criterion_id ||
      error("Criterion record does not match its registry ID.")
    diagnostic_entry_suite_id(registry_entry) == String(criterion["suite_id"]) ||
      error("Criterion $(criterion_id) has the wrong suite.")
    String(registry_entry["criterion_type"]) == criterion_type ||
      error("Criterion $(criterion_id) has the wrong registered type.")
    if haskey(registry_entry, "criterion_version")
      String(registry_entry["criterion_version"]) == String(criterion["criterion_version"]) ||
        error("Criterion $(criterion_id) has the wrong registered version.")
    end
    if haskey(registry_entry, "evaluation_phase") || haskey(registry_entry, "phase")
      registered_phase = haskey(registry_entry, "evaluation_phase") ?
        registry_entry["evaluation_phase"] : registry_entry["phase"]
      diagnostic_phase_name(registered_phase) == phase ||
        error("Criterion $(criterion_id) has the wrong registered phase.")
    end
  end

  applicability = criterion["applicability"]
  diagnostic_require_keys(
    applicability,
    ("applicable", "reason_code", "evaluated_model_facts"),
    "criterion applicability",
  )
  applicable = Bool(applicability["applicable"])
  !applicable && status != "NOT_APPLICABLE" &&
    error("Inapplicable criterion $(criterion_id) must use NOT_APPLICABLE.")
  status == "NOT_APPLICABLE" && applicable &&
    error("Applicable criterion $(criterion_id) cannot use NOT_APPLICABLE.")

  data_requirement = criterion["data_requirement"]
  diagnostic_require_keys(
    data_requirement,
    (
      "required_count",
      "observed_count",
      "required_scope",
      "satisfied",
      "missing_inputs",
      "next_executable_action",
    ),
    "criterion data requirement",
  )
  requirement_satisfied = Bool(data_requirement["satisfied"])
  required_count = data_requirement["required_count"]
  observed_count = data_requirement["observed_count"]
  if required_count !== nothing || observed_count !== nothing
    required_count !== nothing && observed_count !== nothing ||
      error("Criterion $(criterion_id) must record both requirement counts or neither.")
    Int(required_count) >= 0 && Int(observed_count) >= 0 ||
      error("Criterion $(criterion_id) has a negative requirement count.")
    (Int(observed_count) >= Int(required_count)) == requirement_satisfied ||
      error("Criterion $(criterion_id) requirement counts disagree with satisfied.")
  end
  status in ("PASS", "FAIL", "REPORTED") && !requirement_satisfied &&
    error("Criterion $(criterion_id) cannot resolve with insufficient data.")
  status == "INSUFFICIENT_DATA" && requirement_satisfied &&
    error("Criterion $(criterion_id) reports insufficient data despite a satisfied requirement.")
  status in ("INSUFFICIENT_DATA", "NOT_EVALUATED", "NOT_APPLICABLE", "UNRESOLVED") &&
    !diagnostic_missing_reason_present(criterion) &&
    error("Nonresolved criterion $(criterion_id) lacks an objective reason.")

  threshold = criterion["threshold"]
  threshold isa AbstractDict || error("Criterion threshold must be an object.")
  diagnostic_require_keys(
    threshold,
    (
      "threshold_kind",
      "origin",
      "comparison_operator",
      "units",
      "policy_id",
      "policy_version",
      "source_path",
    ),
    "criterion threshold",
  )
  threshold_origin = String(threshold["origin"])
  threshold_origin in DIAGNOSTIC_THRESHOLD_ORIGINS ||
    error("Criterion $(criterion_id) has an unknown threshold origin.")
  threshold_kind = String(threshold["threshold_kind"])
  comparison_operator = String(threshold["comparison_operator"])
  comparison_operator in DIAGNOSTIC_COMPARISON_OPERATORS ||
    error("Criterion $(criterion_id) has a nonconcrete comparison operator.")
  if threshold_origin == "NONE"
    threshold_kind == "NONE" && comparison_operator == "NONE" ||
      error("Criterion $(criterion_id) has an inconsistent no-threshold record.")
  end
  if status == "REPORTED"
    threshold_origin == "NONE" ||
      error("Reported criterion $(criterion_id) has a fabricated threshold.")
    criterion["comparison"] === nothing ||
      error("Reported criterion $(criterion_id) must not carry a comparison.")
    criterion["raw_result"] !== nothing || criterion["derived_result"] !== nothing ||
      error("Reported criterion $(criterion_id) has no result.")
  elseif status in ("PASS", "FAIL")
    threshold_origin != "NONE" ||
      error("Resolved criterion $(criterion_id) lacks a declared rule origin.")
    comparison_operator != "NONE" ||
      error("Resolved criterion $(criterion_id) lacks a concrete comparison operator.")
    criterion["raw_result"] !== nothing || criterion["derived_result"] !== nothing ||
      error("Resolved criterion $(criterion_id) has no computed result.")
    criterion["comparison"] !== nothing ||
      error("Resolved criterion $(criterion_id) lacks a comparison.")
    String(criterion["comparison"]["operator"]) == comparison_operator ||
      error("Criterion $(criterion_id) comparison and threshold operators differ.")
    diagnostic_validate_comparison_operands(criterion)
    replayed = diagnostic_comparison_result(criterion)
    replayed === nothing &&
      error("Resolved criterion $(criterion_id) comparison is not replayable.")
    recorded = Bool(criterion["comparison"]["result"])
    replayed == recorded ||
      error("Criterion $(criterion_id) comparison result does not replay.")
    (status == "PASS") == replayed ||
      error("Criterion $(criterion_id) status disagrees with its comparison.")
  else
    criterion["comparison"] === nothing || begin
      result = get(criterion["comparison"], "result", nothing)
      result === nothing ||
        error("Nonresolved criterion $(criterion_id) cannot carry a Boolean verdict.")
    end
  end

  sources = criterion["source_artifacts"]
  sources isa AbstractVector && !isempty(sources) ||
    error("Criterion $(criterion_id) must bind at least one source artifact.")
  for source in sources
    diagnostic_require_keys(
      source,
      ("artifact_type", "artifact_id", "path", "sha256"),
      "criterion source artifact",
    )
    pointer_count = Int(haskey(source, "json_pointer")) +
                    Int(haskey(source, "payload_dataset"))
    pointer_count == 1 ||
      error("Criterion $(criterion_id) source must select one JSON pointer or payload dataset.")
  end
  return nothing
end

function diagnostic_criterion_counts(criteria)
  counts = Dict(status => 0 for status in DIAGNOSTIC_CRITERION_STATUSES)
  for criterion in criteria
    status = String(criterion["status"])
    status in DIAGNOSTIC_CRITERION_STATUS_SET ||
      error("Cannot count unknown criterion status: $(status)")
    counts[status] += 1
  end
  counts["total"] = length(criteria)
  return counts
end

function diagnostic_claim_counts(claims)
  counts = Dict(status => 0 for status in sort!(collect(DIAGNOSTIC_CLAIM_STATUSES)))
  for claim in claims
    status = String(claim["status"])
    status in DIAGNOSTIC_CLAIM_STATUSES ||
      error("Cannot count unknown claim status: $(status)")
    counts[status] += 1
  end
  counts["total"] = length(claims)
  return counts
end

function diagnostic_coverage(expected_ids, criteria)
  expected = Set(String.(expected_ids))
  emitted_ids = String.(criterion["criterion_id"] for criterion in criteria)
  emitted = Set(emitted_ids)
  return Dict{String, Any}(
    "registered_criterion_count" => length(expected),
    "emitted_criterion_count" => length(emitted_ids),
    "missing_criterion_ids" => sort!(collect(setdiff(expected, emitted))),
    "unexpected_criterion_ids" => sort!(collect(setdiff(emitted, expected))),
    "complete" => length(unique(emitted_ids)) == length(emitted_ids) && emitted == expected,
  )
end

function diagnostic_assemble_observable_data(
  observable_id,
  suite_id,
  suite_version,
  evaluation_phase,
  criteria,
  registered_ids,
)
  return Dict{String, Any}(
    "observable_id" => String(observable_id),
    "suite_id" => String(suite_id),
    "suite_version" => String(suite_version),
    "evaluation_phase" => String(evaluation_phase),
    "criteria" => Any[criterion for criterion in criteria],
    "criterion_counts" => diagnostic_criterion_counts(criteria),
    "coverage" => diagnostic_coverage(registered_ids, criteria),
  )
end

function diagnostic_assemble_claim_data(registry_version, claims)
  return Dict{String, Any}(
    "registry_version" => String(registry_version),
    "claims" => Any[claim for claim in claims],
    "claim_counts" => diagnostic_claim_counts(claims),
  )
end

function diagnostic_missing_data_ledger(diagnostics)
  entries = Any[]
  for diagnostic in diagnostics
    for criterion in diagnostic["data"]["criteria"]
      status = String(criterion["status"])
      status in ("INSUFFICIENT_DATA", "NOT_EVALUATED", "UNRESOLVED") ||
        continue
      requirement = criterion["data_requirement"]
      inputs = requirement["missing_inputs"]
      isempty(inputs) && error(
        "Criterion $(criterion["criterion_id"]) requires a concrete missing input.",
      )
      action = requirement["next_executable_action"]
      action isa AbstractString && !isempty(strip(String(action))) || error(
        "Criterion $(criterion["criterion_id"]) requires a next executable action.",
      )
      for missing_input in inputs
        push!(entries, Dict{String, Any}(
          "criterion_id" => String(criterion["criterion_id"]),
          "missing_input" => String(missing_input),
          "observed" => requirement["observed_count"],
          "required" => requirement["required_count"],
          "status" => status,
          "next_executable_action" => String(action),
        ))
      end
    end
  end
  sort!(entries; by = entry -> (
    String(entry["criterion_id"]),
    String(entry["missing_input"]),
  ))
  return entries
end

function diagnostic_snapshot_map(snapshot)
  if snapshot isa AbstractDict
    return Dict(String(key) => String(value) for (key, value) in snapshot)
  elseif snapshot isa AbstractVector
    mapped = Dict{String, String}()
    for entry in snapshot
      diagnostic_require_keys(
        entry,
        ("criterion_id", "status", "evaluation_phase", "observable_diagnostic_artifact_id"),
        "claim criterion snapshot",
      )
      criterion_id = String(entry["criterion_id"])
      haskey(mapped, criterion_id) &&
        error("Claim snapshot repeats criterion $(criterion_id).")
      status = String(entry["status"])
      status in DIAGNOSTIC_CRITERION_STATUS_SET ||
        error("Claim snapshot has an invalid status for $(criterion_id).")
      mapped[criterion_id] = status
    end
    return mapped
  end
  error("Claim criterion snapshot must be an object or array.")
end

function diagnostic_claim_required_statuses(claim_rule)
  required = String.(get(claim_rule, "required_criteria", Any[]))
  configured = get(claim_rule, "required_statuses", Dict{String, Any}())
  result = Dict{String, Set{String}}()
  for criterion_id in required
    raw = get(configured, criterion_id, Any["PASS"])
    statuses = raw isa AbstractVector ? Set(String.(raw)) : Set([String(raw)])
    isempty(statuses) && error("Claim criterion $(criterion_id) has no accepted status.")
    statuses ⊆ DIAGNOSTIC_CRITERION_STATUS_SET ||
      error("Claim criterion $(criterion_id) has an invalid accepted status.")
    result[criterion_id] = statuses
  end
  return result
end

function diagnostic_claim_phase(claim_rule)
  return diagnostic_phase_name(get(
    claim_rule,
    "evaluation_phase",
    get(
      claim_rule,
      "evidence_phase",
      get(claim_rule, "claim_phase", get(claim_rule, "phase", "BLIND")),
    ),
  ))
end

function diagnostic_evaluate_claim_status(claim_rule, snapshot; registries = nothing)
  statuses = diagnostic_snapshot_map(snapshot)
  required = String.(get(claim_rule, "required_criteria", Any[]))
  optional = Set(String.(get(claim_rule, "optional_criteria", Any[])))
  contradiction = Set(String.(get(claim_rule, "contradiction_criteria", Any[])))
  isempty(setdiff(contradiction, Set(required))) ||
    error("Claim contradiction criteria must be required criteria.")
  required_statuses = diagnostic_claim_required_statuses(claim_rule)
  missing = [criterion_id for criterion_id in required if !haskey(statuses, criterion_id)]
  isempty(missing) || return "INSUFFICIENT_EVIDENCE"

  phase = diagnostic_claim_phase(claim_rule)
  phase in ("BLIND", "POST_SEAL_BENCHMARK") ||
    error("Claim rule has an unknown evaluation phase.")
  if phase == "BLIND"
    registries === nothing && (registries = diagnostic_load_registries())
    benchmark_ids = Set(
      criterion_id for (criterion_id, entry) in registries.criteria_by_id
      if String(entry["criterion_type"]) == "BENCHMARK"
    )
    relevant_ids = union(Set(required), optional)
    any(
      criterion_id -> criterion_id in benchmark_ids ||
                      startswith(criterion_id, "benchmark."),
      relevant_ids,
    ) &&
      error("Benchmark criteria cannot establish a blind claim.")
    any(
      criterion_id -> criterion_id in benchmark_ids ||
                      startswith(criterion_id, "benchmark."),
      keys(statuses),
    ) &&
      error("Benchmark snapshots cannot enter a blind claim.")
    if snapshot isa AbstractVector
      for entry in snapshot
        String(entry["evaluation_phase"]) == "POST_SEAL_BENCHMARK" &&
          error("Post-seal benchmark evidence cannot establish a blind claim.")
      end
    end
  end

  contradicted = [
    criterion_id for criterion_id in required
    if criterion_id in contradiction && statuses[criterion_id] == "FAIL"
  ]
  if !isempty(contradicted)
    contradiction_rule = lowercase(String(get(
      claim_rule,
      "contradiction_rule_id",
      haskey(claim_rule, "failure_outcome") ? "explicit_failure_outcome" :
        isempty(contradiction) ? "none" : "any_explicit_fail",
    )))
    contradiction_rule == "none" ||
      contradiction_rule in ("any_explicit_fail", "explicit_failure_outcome") ||
      error("Unsupported claim contradiction rule: $(contradiction_rule)")
    contradiction_rule == "none" || begin
      failure_outcome = String(get(claim_rule, "failure_outcome", "CONTRADICTED"))
      failure_outcome in DIAGNOSTIC_CLAIM_STATUSES ||
        error("Claim rule has an invalid failure outcome.")
      return failure_outcome
    end
  end

  observed = [statuses[criterion_id] for criterion_id in required]
  if any(status -> status == "FAIL", observed)
    failure_outcome = String(get(claim_rule, "failure_outcome", "INSUFFICIENT_EVIDENCE"))
    failure_outcome in DIAGNOSTIC_CLAIM_STATUSES ||
      error("Claim rule has an invalid failure outcome.")
    failure_outcome == "CONTRADICTED" && error(
      "Only a failed explicitly named contradiction criterion can contradict a claim.",
    )
    return failure_outcome
  end
  any(status -> status == "INSUFFICIENT_DATA", observed) &&
    return "INSUFFICIENT_EVIDENCE"
  any(status -> status == "NOT_EVALUATED", observed) && return "NOT_EVALUATED"
  all(status -> status == "NOT_APPLICABLE", observed) && return "NOT_APPLICABLE"
  any(status -> status == "UNRESOLVED", observed) && return "UNRESOLVED"
  any(status -> status == "NOT_APPLICABLE", observed) &&
    return "INSUFFICIENT_EVIDENCE"

  rule_id = lowercase(String(get(
    claim_rule,
    "decision_rule_id",
    get(claim_rule, "decision_rule", "all_required_pass"),
  )))
  all_accepted = all(
    criterion_id -> statuses[criterion_id] in required_statuses[criterion_id],
    required,
  )
  if rule_id in ("all_required_pass", "all_required_statuses")
    return all_accepted ? "ESTABLISHED" : "INSUFFICIENT_EVIDENCE"
  elseif rule_id == "all_required_pass_and_any_optional_pass"
    optional_pass = any(
      criterion_id -> get(statuses, criterion_id, "") == "PASS",
      optional,
    )
    return all_accepted && optional_pass ? "ESTABLISHED" : "INSUFFICIENT_EVIDENCE"
  elseif rule_id == "any_required_pass"
    return any(
      criterion_id -> statuses[criterion_id] in required_statuses[criterion_id],
      required,
    ) ? "ESTABLISHED" : "INSUFFICIENT_EVIDENCE"
  end
  error("Unsupported claim decision rule: $(rule_id)")
end

function diagnostic_dict_matches_counts(recorded, actual, context)
  recorded isa AbstractDict || error("$(context) counts must be an object.")
  Set(String.(keys(recorded))) == Set(String.(keys(actual))) ||
    error("$(context) count keys are incomplete or unexpected.")
  for (key, value) in actual
    Int(recorded[key]) == Int(value) ||
      error("$(context) count for $(key) is inconsistent.")
  end
  return nothing
end

function diagnostic_parent_map(artifact)
  parents = get(artifact, "parent_artifacts", Any[])
  mapped = Dict{String, Any}()
  for parent in parents
    diagnostic_require_keys(
      parent,
      ("artifact_type", "artifact_id", "path", "sha256"),
      "diagnostic parent",
    )
    artifact_id = String(parent["artifact_id"])
    haskey(mapped, artifact_id) && error("Diagnostic artifact repeats parent $(artifact_id).")
    mapped[artifact_id] = parent
  end
  return mapped
end

function diagnostic_source_matches_parent(source, parent)
  for key in ("artifact_type", "artifact_id", "path", "sha256")
    String(source[key]) == String(parent[key]) ||
      error("Criterion source $(source["artifact_id"]) differs from its direct parent.")
  end
  return nothing
end

function diagnostic_validate_observable_diagnostic(artifact, registries)
  String(get(artifact, "artifact_type", "")) == "observable-diagnostic-v1" ||
    error("Expected observable-diagnostic-v1.")
  String(get(artifact, "status", "")) == "COMPLETED" ||
    error("A successfully generated observable diagnostic must use COMPLETED.")
  data = artifact["data"]
  diagnostic_require_keys(
    data,
    (
      "observable_id",
      "suite_id",
      "suite_version",
      "evaluation_phase",
      "criteria",
      "criterion_counts",
      "coverage",
    ),
    "observable diagnostic data",
  )
  suite_id = String(data["suite_id"])
  haskey(registries.suite_criteria, suite_id) ||
    error("Observable diagnostic names unknown suite $(suite_id).")
  suite_document = registries.suite_documents[suite_id]
  haskey(suite_document, "observable_id") &&
    String(suite_document["observable_id"]) != String(data["observable_id"]) &&
    error("Observable diagnostic has the wrong observable ID for $(suite_id).")
  haskey(suite_document, "suite_version") &&
    String(suite_document["suite_version"]) != String(data["suite_version"]) &&
    error("Observable diagnostic has the wrong suite version.")
  suite_phase = get(
    suite_document,
    "evaluation_phase",
    get(suite_document, "phase", nothing),
  )
  suite_phase === nothing && error("Suite $(suite_id) lacks an evaluation phase.")
  diagnostic_phase_name(suite_phase) != String(data["evaluation_phase"]) &&
    error("Observable diagnostic has the wrong evaluation phase.")

  criteria = data["criteria"]
  suite_entries_by_id = Dict(
    String(entry["criterion_id"]) => entry
    for entry in suite_document["criteria"]
  )
  criterion_ids = String.(criterion["criterion_id"] for criterion in criteria)
  length(unique(criterion_ids)) == length(criterion_ids) ||
    error("Observable diagnostic repeats a criterion record.")
  for criterion in criteria
    criterion_id = String(criterion["criterion_id"])
    haskey(registries.criteria_by_id, criterion_id) ||
      error("Observable diagnostic emits unregistered criterion $(criterion_id).")
    suite_entry = suite_entries_by_id[criterion_id]
    String(criterion["question"]) == String(suite_entry["question"]) ||
      error("Criterion $(criterion_id) question differs from its suite contract.")
    threshold = criterion["threshold"]
    String(threshold["origin"]) == String(suite_entry["threshold_origin"]) ||
      error("Criterion $(criterion_id) threshold origin differs from its suite contract.")
    String(threshold["policy_id"]) == String(suite_entry["threshold_policy_id"]) ||
      error("Criterion $(criterion_id) threshold policy differs from its suite contract.")
    String(criterion["observable_id"]) == String(data["observable_id"]) ||
      error("Criterion $(criterion_id) has the wrong observable ID.")
    String(criterion["suite_id"]) == suite_id ||
      error("Criterion $(criterion_id) has the wrong suite ID.")
    String(criterion["evaluation_phase"]) == String(data["evaluation_phase"]) ||
      error("Criterion $(criterion_id) has the wrong phase.")
    diagnostic_validate_criterion_record(
      criterion;
      registry_entry = registries.criteria_by_id[criterion_id],
    )
  end
  expected_coverage = diagnostic_coverage(registries.suite_criteria[suite_id], criteria)
  diagnostic_json_equal(data["coverage"], expected_coverage) ||
    error("Observable diagnostic coverage does not replay.")
  Bool(expected_coverage["complete"]) ||
    error("Observable diagnostic omits or adds registered criteria.")
  diagnostic_dict_matches_counts(
    data["criterion_counts"],
    diagnostic_criterion_counts(criteria),
    "Criterion",
  )

  parents = diagnostic_parent_map(artifact)
  source_parent_ids = Set(
    String(source["artifact_id"])
    for criterion in criteria for source in criterion["source_artifacts"]
  )
  Set(keys(parents)) == source_parent_ids ||
    error("Observable diagnostic parents must equal its source-reference closure.")
  if String(data["evaluation_phase"]) == "BLIND"
    for parent in values(parents)
      parent_path = lowercase(String(parent["path"]))
      parent_type = lowercase(String(parent["artifact_type"]))
      occursin("benchmark", parent_type) &&
        error("A blind observable diagnostic cannot have a benchmark parent.")
      occursin("candidate", parent_type) && occursin("topology", parent_type) &&
        error("A blind observable diagnostic cannot have a topology-candidate parent.")
      any(fragment -> occursin(fragment, parent_path), (
        "candidate_topology",
        "candidate_topologies",
        "candidate-topology",
        "topology_candidates",
        "/benchmarks/",
        "/oracles/",
      )) && error("A blind observable diagnostic has a forbidden parent path.")
    end
  end
  for criterion in criteria, source in criterion["source_artifacts"]
    artifact_id = String(source["artifact_id"])
    haskey(parents, artifact_id) ||
      error("Criterion source $(artifact_id) is not a direct diagnostic parent.")
    diagnostic_source_matches_parent(source, parents[artifact_id])
    String(source["artifact_type"]) == "benchmark-report-v1" &&
      String(data["evaluation_phase"]) == "BLIND" &&
      error("A blind observable diagnostic cannot depend on a benchmark report.")
    occursin("topology_candidates", lowercase(String(source["path"]))) &&
      error("Candidate topology files cannot be blind diagnostic parents.")
  end
  return nothing
end

function diagnostic_claim_registry_rule(claim_record, registry_entry)
  rule = Dict{String, Any}(String(key) => value for (key, value) in registry_entry)
  rule["required_criteria"] = String.(get(registry_entry, "required_criteria", Any[]))
  rule["optional_criteria"] = String.(get(registry_entry, "optional_criteria", Any[]))
  if haskey(claim_record, "decision_rule_id")
    rule["decision_rule_id"] = String(claim_record["decision_rule_id"])
  end
  return rule
end

function diagnostic_validate_claim_ledger(artifact, registries)
  String(get(artifact, "artifact_type", "")) == "claim-ledger-v1" ||
    error("Expected claim-ledger-v1.")
  String(get(artifact, "status", "")) == "COMPLETED" ||
    error("A successfully generated claim ledger must use COMPLETED.")
  data = artifact["data"]
  diagnostic_require_keys(data, ("registry_version", "claims", "claim_counts"), "claim ledger data")
  haskey(registries.claim_document, "registry_version") &&
    String(registries.claim_document["registry_version"]) != String(data["registry_version"]) &&
    error("Claim ledger registry version is stale.")
  claims = data["claims"]
  claim_ids = String.(claim["claim_id"] for claim in claims)
  length(unique(claim_ids)) == length(claim_ids) || error("Claim ledger repeats a claim.")
  Set(claim_ids) == Set(keys(registries.claims_by_id)) ||
    error("Claim ledger does not cover the complete claim registry.")
  for claim in claims
    diagnostic_require_keys(
      claim,
      (
        "claim_id",
        "claim_text",
        "decision_rule_id",
        "required_criteria",
        "optional_criteria",
        "criterion_status_snapshot",
        "status",
        "status_reason",
      ),
      "claim record",
    )
    claim_id = String(claim["claim_id"])
    registry_entry = registries.claims_by_id[claim_id]
    String.(claim["required_criteria"]) ==
      String.(get(registry_entry, "required_criteria", Any[])) ||
      error("Claim $(claim_id) required criteria differ from the registry.")
    String.(claim["optional_criteria"]) ==
      String.(get(registry_entry, "optional_criteria", Any[])) ||
      error("Claim $(claim_id) optional criteria differ from the registry.")
    haskey(registry_entry, "claim_text") &&
      String(registry_entry["claim_text"]) != String(claim["claim_text"]) &&
      error("Claim $(claim_id) text differs from the registry.")
    haskey(registry_entry, "decision_rule_id") &&
      String(registry_entry["decision_rule_id"]) != String(claim["decision_rule_id"]) &&
      error("Claim $(claim_id) decision rule differs from the registry.")
    expected = diagnostic_evaluate_claim_status(
      diagnostic_claim_registry_rule(claim, registry_entry),
      claim["criterion_status_snapshot"],
      registries = registries,
    )
    String(claim["status"]) == expected ||
      error("Claim $(claim_id) status does not replay: expected $(expected).")
    isempty(strip(String(claim["status_reason"]))) &&
      error("Claim $(claim_id) lacks a status reason.")
  end
  diagnostic_dict_matches_counts(
    data["claim_counts"],
    diagnostic_claim_counts(claims),
    "Claim",
  )
  return nothing
end

function diagnostic_validate_comprehensive_basic(artifact)
  String(get(artifact, "artifact_type", "")) == "comprehensive-topology-report-v1" ||
    error("Expected comprehensive-topology-report-v1.")
  String(get(artifact, "status", "")) == "COMPLETED" ||
    error("A successfully generated comprehensive report must use COMPLETED.")
  data = artifact["data"]
  diagnostic_require_keys(
    data,
    (
      "report_id",
      "model_id",
      "model_snapshot_sha256",
      "run_or_campaign_ids",
      "system_sizes",
      "resource_profile_id",
      "resource_probe_id",
      "implementation_hashes",
      "observable_diagnostics",
      "claim_ledger_artifact_id",
      "criterion_counts",
      "claim_counts",
      "missing_data_ledger",
      "artifact_ledger",
      "post_seal_benchmark_appendices",
      "rendered_markdown_path",
      "rendered_markdown_sha256",
    ),
    "comprehensive report data",
  )
  String(data["model_snapshot_sha256"]) == String(artifact["model_snapshot_sha256"]) ||
    error("Comprehensive report model hash disagrees with its envelope.")
  diagnostic_validate_comprehensive_metadata(artifact, data)
  references = data["observable_diagnostics"]
  reference_ids = String.(reference["artifact_id"] for reference in references)
  length(unique(reference_ids)) == length(reference_ids) ||
    error("Comprehensive report repeats an observable diagnostic.")
  for reference in references
    String(reference["artifact_type"]) == "observable-diagnostic-v1" ||
      error("Blind observable reference has the wrong artifact type.")
    String(reference["evaluation_phase"]) == "BLIND" ||
      error("Blind observable reference has the wrong phase.")
  end
  for reference in data["post_seal_benchmark_appendices"]
    String(reference["evaluation_phase"]) == "POST_SEAL_BENCHMARK" ||
      error("Benchmark appendix reference has the wrong phase.")
    String(reference["suite_id"]) == "benchmark_comparison" ||
      error("Benchmark appendix reference has the wrong suite.")
  end
  return nothing
end

function diagnostic_validate_rendering_receipt_basic(artifact)
  String(get(artifact, "artifact_type", "")) == "report-rendering-receipt-v1" ||
    error("Expected report-rendering-receipt-v1.")
  String(get(artifact, "status", "")) == "COMPLETED" ||
    error("A successful rendering receipt must use COMPLETED.")
  data = artifact["data"]
  diagnostic_require_keys(
    data,
    (
      "source_report_json_sha256",
      "template_version",
      "renderer_source_sha256",
      "output_markdown_sha256",
      "criterion_row_count",
      "claim_row_count",
      "language",
      "objective_language_lint",
    ),
    "rendering receipt data",
  )
  Int(data["criterion_row_count"]) >= 0 && Int(data["claim_row_count"]) >= 0 ||
    error("Rendering receipt row counts cannot be negative.")
  String(data["language"]) in ("en", "zh") ||
    error("Rendering receipt has an unsupported language.")
  lint = data["objective_language_lint"]
  Bool(lint["passed"]) || error("Rendering receipt records a failed objective-language lint.")
  Int(lint["forbidden_phrase_count"]) == 0 && isempty(lint["matches"]) ||
    error("Rendering receipt retains forbidden-language findings.")
  return nothing
end

function diagnostic_validate_artifact_semantics(artifact; registries = nothing)
  artifact_type = String(get(artifact, "artifact_type", ""))
  if artifact_type == "observable-diagnostic-v1"
    registries === nothing && (registries = diagnostic_load_registries())
    diagnostic_validate_observable_diagnostic(artifact, registries)
  elseif artifact_type == "claim-ledger-v1"
    registries === nothing && (registries = diagnostic_load_registries())
    diagnostic_validate_claim_ledger(artifact, registries)
  elseif artifact_type == "comprehensive-topology-report-v1"
    diagnostic_validate_comprehensive_basic(artifact)
  elseif artifact_type == "report-rendering-receipt-v1"
    diagnostic_validate_rendering_receipt_basic(artifact)
  end
  return nothing
end

function diagnostic_label(language, key)
  language == "en" && return Dict(
    "title" => "Comprehensive Topology Diagnostic Report",
    "metadata" => "Report metadata",
    "legend" => "Criterion status legend",
    "observables" => "Blind observable diagnostics",
    "missing" => "Missing-data ledger",
    "claims" => "Claim ledger",
    "appendix" => "Post-seal benchmark appendix",
    "artifacts" => "Artifact ledger",
    "criterion" => "Criterion ID",
    "scope" => "Scope",
    "status" => "Status",
    "raw" => "Raw result",
    "derived" => "Derived metric",
    "threshold" => "Threshold / rule",
    "origin" => "Threshold origin",
    "uncertainty" => "Uncertainty",
    "sufficiency" => "Data sufficiency",
    "source" => "Source artifact",
    "missing_input" => "Missing input",
    "observed" => "Observed",
    "required" => "Required",
    "next_action" => "Next executable action",
    "claim" => "Claim ID",
    "rule" => "Decision rule",
    "required_criteria" => "Required criteria",
    "observed_statuses" => "Observed criterion statuses",
    "artifact_type" => "Artifact type",
    "artifact_id" => "Artifact ID",
    "path" => "Path",
    "sha256" => "SHA-256",
    "role" => "Role",
  )[key]
  language == "zh" || error("Unsupported report language: $(language)")
  return Dict(
    "title" => "\u5168\u9762\u62d3\u6251\u8bca\u65ad\u62a5\u544a",
    "metadata" => "\u62a5\u544a\u5143\u6570\u636e",
    "legend" => "\u5224\u636e\u72b6\u6001\u56fe\u4f8b",
    "observables" => "\u76f2\u8bca\u89c2\u6d4b\u91cf\u5224\u636e",
    "missing" => "\u7f3a\u5931\u6570\u636e\u53f0\u8d26",
    "claims" => "\u79d1\u5b66\u58f0\u660e\u53f0\u8d26",
    "appendix" => "\u5c01\u5b58\u540e\u57fa\u51c6\u9644\u5f55",
    "artifacts" => "\u4ea7\u7269\u53f0\u8d26",
    "criterion" => "\u5224\u636e ID",
    "scope" => "\u8303\u56f4",
    "status" => "\u72b6\u6001",
    "raw" => "\u539f\u59cb\u7ed3\u679c",
    "derived" => "\u6d3e\u751f\u91cf",
    "threshold" => "\u9608\u503c\u6216\u89c4\u5219",
    "origin" => "\u9608\u503c\u6765\u6e90",
    "uncertainty" => "\u4e0d\u786e\u5b9a\u5ea6",
    "sufficiency" => "\u6570\u636e\u5145\u5206\u6027",
    "source" => "\u6e90\u4ea7\u7269",
    "missing_input" => "\u7f3a\u5931\u8f93\u5165",
    "observed" => "\u5df2\u89c2\u6d4b",
    "required" => "\u6240\u9700",
    "next_action" => "\u4e0b\u4e00\u4e2a\u53ef\u6267\u884c\u52a8\u4f5c",
    "claim" => "\u58f0\u660e ID",
    "rule" => "\u51b3\u7b56\u89c4\u5219",
    "required_criteria" => "\u5fc5\u9700\u5224\u636e",
    "observed_statuses" => "\u5df2\u89c2\u6d4b\u5224\u636e\u72b6\u6001",
    "artifact_type" => "\u4ea7\u7269\u7c7b\u578b",
    "artifact_id" => "\u4ea7\u7269 ID",
    "path" => "\u8def\u5f84",
    "sha256" => "SHA-256",
    "role" => "\u89d2\u8272",
  )[key]
end

function diagnostic_markdown_cell(value)
  text = value isa AbstractString ? String(value) : diagnostic_canonical_value(value)
  text = replace(text, "|" => "\\|", "\r\n" => "<br>", '\n' => "<br>", '\r' => "<br>")
  return isempty(text) ? "-" : text
end

function diagnostic_result_cell(result)
  result === nothing && return "-"
  result isa AbstractDict || return diagnostic_markdown_cell(result)
  value = get(result, "value", nothing)
  units = get(result, "units", nothing)
  rendered = diagnostic_canonical_value(value)
  units === nothing || (rendered *= " " * String(units))
  return diagnostic_markdown_cell(rendered)
end

function diagnostic_threshold_cell(threshold)
  threshold isa AbstractDict || return "-"
  payload = if haskey(threshold, "value")
    threshold["value"]
  elseif haskey(threshold, "range")
    threshold["range"]
  else
    get(threshold, "expression", nothing)
  end
  return diagnostic_markdown_cell(Dict(
    "kind" => threshold["threshold_kind"],
    "operator" => threshold["comparison_operator"],
    "value" => payload,
    "units" => threshold["units"],
  ))
end

function diagnostic_data_sufficiency_cell(requirement)
  return diagnostic_markdown_cell(Dict(
    "satisfied" => requirement["satisfied"],
    "observed_count" => requirement["observed_count"],
    "required_count" => requirement["required_count"],
    "required_scope" => requirement["required_scope"],
    "missing_inputs" => requirement["missing_inputs"],
  ))
end

function diagnostic_source_cell(sources)
  return join([
    diagnostic_markdown_cell(
      String(source["artifact_id"]) * " @ " * String(source["path"]) *
      (haskey(source, "json_pointer") ? "#" * String(source["json_pointer"]) :
       "::" * String(source["payload_dataset"])),
    )
    for source in sort!(collect(sources); by = source -> (
      String(source["artifact_type"]),
      String(source["artifact_id"]),
      String(source["path"]),
    ))
  ], "<br>")
end

function diagnostic_render_criterion_table(io, language, criteria)
  headers = [
    diagnostic_label(language, "criterion"),
    diagnostic_label(language, "scope"),
    diagnostic_label(language, "status"),
    diagnostic_label(language, "raw"),
    diagnostic_label(language, "derived"),
    diagnostic_label(language, "threshold"),
    diagnostic_label(language, "origin"),
    diagnostic_label(language, "uncertainty"),
    diagnostic_label(language, "sufficiency"),
    diagnostic_label(language, "source"),
  ]
  println(io, "| ", join(headers, " | "), " |")
  println(io, "| ", join(fill("---", length(headers)), " | "), " |")
  for criterion in sort!(collect(criteria); by = item -> String(item["criterion_id"]))
    println(io, DIAGNOSTIC_CRITERION_ROW_MARKER)
    cells = [
      diagnostic_markdown_cell(criterion["criterion_id"]),
      diagnostic_markdown_cell(criterion["scope"]),
      diagnostic_markdown_cell(criterion["status"]),
      diagnostic_result_cell(criterion["raw_result"]),
      diagnostic_result_cell(criterion["derived_result"]),
      diagnostic_threshold_cell(criterion["threshold"]),
      diagnostic_markdown_cell(criterion["threshold"]["origin"]),
      diagnostic_markdown_cell(criterion["uncertainty"]),
      diagnostic_data_sufficiency_cell(criterion["data_requirement"]),
      diagnostic_source_cell(criterion["source_artifacts"]),
    ]
    println(io, "| ", join(cells, " | "), " |")
  end
end

function diagnostic_render_metadata(io, report)
  data = report["data"]
  implementation = report["implementation"]
  environment = report["environment"]
  rows = [
    "report_id" => data["report_id"],
    "model_id" => data["model_id"],
    "model_snapshot_sha256" => data["model_snapshot_sha256"],
    "run_or_campaign_ids" => data["run_or_campaign_ids"],
    "method" => report["method"],
    "system_sizes" => data["system_sizes"],
    "resource_profile_id" => data["resource_profile_id"],
    "resource_probe_id" => data["resource_probe_id"],
    "implementation_hashes" => data["implementation_hashes"],
    "implementation_id" => implementation["implementation_id"],
    "implementation_source_sha256" => implementation["source_sha256"],
    "environment_id" => environment["environment_id"],
    "report_schema" => report["schema_version"],
    "report_generation_status" => report["status"],
    "criterion_counts" => data["criterion_counts"],
    "claim_counts" => data["claim_counts"],
  ]
  println(io, "| Field | Value |")
  println(io, "| --- | --- |")
  for (field, value) in rows
    println(io, "| ", field, " | ", diagnostic_markdown_cell(value), " |")
  end
end

function diagnostic_render_missing_ledger(io, language, entries)
  headers = [
    diagnostic_label(language, "criterion"),
    diagnostic_label(language, "missing_input"),
    diagnostic_label(language, "observed"),
    diagnostic_label(language, "required"),
    diagnostic_label(language, "status"),
    diagnostic_label(language, "next_action"),
  ]
  println(io, "| ", join(headers, " | "), " |")
  println(io, "| ", join(fill("---", length(headers)), " | "), " |")
  for entry in sort!(collect(entries); by = item -> (
    String(item["criterion_id"]),
    String(item["missing_input"]),
  ))
    cells = [
      entry["criterion_id"],
      entry["missing_input"],
      entry["observed"],
      entry["required"],
      entry["status"],
      entry["next_executable_action"],
    ]
    println(io, "| ", join(diagnostic_markdown_cell.(cells), " | "), " |")
  end
end

function diagnostic_render_claim_ledger(io, language, claims)
  headers = [
    diagnostic_label(language, "claim"),
    diagnostic_label(language, "status"),
    diagnostic_label(language, "rule"),
    diagnostic_label(language, "required_criteria"),
    diagnostic_label(language, "observed_statuses"),
  ]
  println(io, "| ", join(headers, " | "), " |")
  println(io, "| ", join(fill("---", length(headers)), " | "), " |")
  for claim in sort!(collect(claims); by = item -> String(item["claim_id"]))
    println(io, DIAGNOSTIC_CLAIM_ROW_MARKER)
    snapshot = Dict(
      String(entry["criterion_id"]) => String(entry["status"])
      for entry in claim["criterion_status_snapshot"]
    )
    cells = [
      claim["claim_id"],
      claim["status"],
      claim["decision_rule_id"],
      claim["required_criteria"],
      snapshot,
    ]
    println(io, "| ", join(diagnostic_markdown_cell.(cells), " | "), " |")
  end
end

function diagnostic_render_artifact_ledger(io, language, entries)
  headers = [
    diagnostic_label(language, "artifact_type"),
    diagnostic_label(language, "artifact_id"),
    diagnostic_label(language, "path"),
    diagnostic_label(language, "sha256"),
    diagnostic_label(language, "role"),
  ]
  println(io, "| ", join(headers, " | "), " |")
  println(io, "| ", join(fill("---", length(headers)), " | "), " |")
  for entry in sort!(collect(entries); by = item -> (
    String(item["role"]),
    String(item["artifact_id"]),
    String(item["path"]),
    String(item["sha256"]),
  ))
    cells = [
      entry["artifact_type"],
      entry["artifact_id"],
      entry["path"],
      entry["sha256"],
      entry["role"],
    ]
    println(io, "| ", join(diagnostic_markdown_cell.(cells), " | "), " |")
  end
end

function diagnostic_render_markdown(
  report,
  diagnostics,
  claim_ledger,
  appendices = Any[];
  language = "en",
)
  io = IOBuffer()
  println(io, "# ", diagnostic_label(language, "title"))
  println(io)
  println(io, "## ", diagnostic_label(language, "metadata"))
  println(io)
  diagnostic_render_metadata(io, report)
  println(io)
  println(io, "## ", diagnostic_label(language, "legend"))
  println(io)
  println(io, "| Status | Definition |")
  println(io, "| --- | --- |")
  definitions = language == "en" ? Dict(
    "PASS" => "Data satisfy the declared criterion.",
    "FAIL" => "Data do not satisfy the declared criterion.",
    "REPORTED" => "A descriptive result has no universal threshold.",
    "INSUFFICIENT_DATA" => "The declared data requirement is not satisfied.",
    "NOT_EVALUATED" => "The calculation was not executed in this report.",
    "NOT_APPLICABLE" => "The criterion does not apply to the recorded model facts.",
    "UNRESOLVED" => "The attempted evaluation did not yield a unique result.",
  ) : Dict(
    "PASS" => "\u6570\u636e\u6ee1\u8db3\u5df2\u58f0\u660e\u5224\u636e\u3002",
    "FAIL" => "\u6570\u636e\u4e0d\u6ee1\u8db3\u5df2\u58f0\u660e\u5224\u636e\u3002",
    "REPORTED" => "\u63cf\u8ff0\u6027\u7ed3\u679c\u65e0\u901a\u7528\u9608\u503c\u3002",
    "INSUFFICIENT_DATA" => "\u5df2\u58f0\u660e\u6570\u636e\u9700\u6c42\u672a\u6ee1\u8db3\u3002",
    "NOT_EVALUATED" => "\u672c\u62a5\u544a\u672a\u6267\u884c\u8be5\u8ba1\u7b97\u3002",
    "NOT_APPLICABLE" =>
      "\u8be5\u5224\u636e\u4e0d\u9002\u7528\u4e8e" *
      "\u5df2\u8bb0\u5f55\u6a21\u578b\u4e8b\u5b9e\u3002",
    "UNRESOLVED" => "\u8be5\u8bc4\u4f30\u672a\u4ea7\u751f\u552f\u4e00\u7ed3\u679c\u3002",
  )
  for status in DIAGNOSTIC_CRITERION_STATUSES
    println(io, "| ", status, " | ", definitions[status], " |")
  end
  println(io)
  println(io, "## ", diagnostic_label(language, "observables"))
  for diagnostic in sort!(collect(diagnostics); by = item -> (
    String(item["data"]["suite_id"]),
    String(item["artifact_id"]),
  ))
    println(io)
    println(io, "### `", diagnostic["data"]["observable_id"], "`")
    println(io)
    diagnostic_render_criterion_table(io, language, diagnostic["data"]["criteria"])
  end
  println(io)
  println(io, "## ", diagnostic_label(language, "missing"))
  println(io)
  diagnostic_render_missing_ledger(io, language, report["data"]["missing_data_ledger"])
  println(io)
  println(io, "## ", diagnostic_label(language, "claims"))
  println(io)
  diagnostic_render_claim_ledger(io, language, claim_ledger["data"]["claims"])
  println(io)
  println(io, "## ", diagnostic_label(language, "appendix"))
  if isempty(appendices)
    println(io)
    println(
      io,
      language == "en" ? "No post-seal benchmark criteria were evaluated." :
        "\u672a\u8bc4\u4f30\u5c01\u5b58\u540e\u57fa\u51c6\u5224\u636e\u3002",
    )
  else
    for appendix in sort!(collect(appendices); by = item -> String(item["artifact_id"]))
      println(io)
      println(io, "### `", appendix["artifact_id"], "`")
      println(io)
      diagnostic_render_criterion_table(io, language, appendix["data"]["criteria"])
    end
  end
  println(io)
  println(io, "## ", diagnostic_label(language, "artifacts"))
  println(io)
  diagnostic_render_artifact_ledger(io, language, report["data"]["artifact_ledger"])
  return String(take!(io))
end

function diagnostic_english_forbidden_phrases()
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

function diagnostic_chinese_forbidden_phrases()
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

function diagnostic_character_column(line, byte_offset)
  byte_offset <= firstindex(line) && return 1
  return length(SubString(line, firstindex(line), prevind(line, byte_offset))) + 1
end

function diagnostic_objective_language_findings(markdown)
  findings = Any[]
  current_section = "document"
  for (line_number, line) in enumerate(split(String(markdown), '\n'; keepempty = true))
    startswith(line, "#") && (current_section = strip(replace(line, r"^#+\s*" => "")))
    for (phrase_id, pattern) in diagnostic_english_forbidden_phrases()
      regex = Regex("\\b(?:" * pattern * ")\\b", "i")
      for match in eachmatch(regex, line)
        push!(findings, Dict{String, Any}(
          "phrase_id" => phrase_id,
          "language" => "en",
          "line_number" => line_number,
          "column_number" => diagnostic_character_column(line, match.offset),
          "section" => current_section,
        ))
      end
    end
    for (phrase_id, phrase) in diagnostic_chinese_forbidden_phrases()
      start = firstindex(line)
      while start <= ncodeunits(line)
        found = findnext(phrase, line, start)
        found === nothing && break
        offset = first(found)
        push!(findings, Dict{String, Any}(
          "phrase_id" => phrase_id,
          "language" => "zh",
          "line_number" => line_number,
          "column_number" => diagnostic_character_column(line, offset),
          "section" => current_section,
        ))
        start = nextind(line, last(found))
      end
    end
  end
  return findings
end

function diagnostic_objective_language_lint(markdown)
  findings = diagnostic_objective_language_findings(markdown)
  return Dict{String, Any}(
    "policy_version" => "objective-language-v1",
    "passed" => isempty(findings),
    "checked_sections" => ["blind_report", "post_seal_benchmark_appendix"],
    "forbidden_phrase_count" => length(findings),
    "matches" => findings,
  )
end

function diagnostic_repository_relative(repository_root, path)
  relative = relpath(realpath(path), realpath(repository_root))
  (relative == ".." || startswith(relative, "../")) &&
    error("Diagnostic input resolves outside the repository.")
  return replace(relative, '\\' => '/')
end

function diagnostic_contained_input(repository_root, input_path, role)
  raw = String(input_path)
  candidate = if isabspath(raw)
    raw
  elseif startswith(raw, "lattice_numerics/")
    diagnostic_repository_path(repository_root, raw)
  else
    abspath(raw)
  end
  isfile(candidate) || error("$(role) does not exist: $(raw)")
  candidate_real = realpath(candidate)
  diagnostic_repository_relative(repository_root, candidate_real)
  return candidate_real
end

function diagnostic_reference_key(reference, role)
  return join(
    String[
      String(reference["artifact_type"]),
      String(reference["artifact_id"]),
      String(reference["path"]),
      String(reference["sha256"]),
      String(role),
    ],
    "\0",
  )
end

function diagnostic_reference_matches(reference, artifact, context)
  for key in ("artifact_type", "artifact_id")
    String(reference[key]) == String(get(artifact, key, "")) ||
      error("$(context) $(key) does not match the referenced artifact.")
  end
  return nothing
end

function diagnostic_reference_matches_parent(reference, parent, context)
  for key in ("artifact_type", "artifact_id", "path", "sha256")
    String(reference[key]) == String(parent[key]) ||
      error("$(context) differs from its direct parent at $(key).")
  end
  return nothing
end

function diagnostic_load_artifact_reference(
  repository_root,
  reference,
  role;
  model_snapshot_sha256 = nothing,
)
  diagnostic_require_keys(
    reference,
    ("artifact_type", "artifact_id", "path", "sha256"),
    role,
  )
  path = diagnostic_require_contained_file(
    repository_root,
    String(reference["path"]),
    role,
  )
  actual_sha256 = diagnostic_file_sha256(path)
  actual_sha256 == String(reference["sha256"]) ||
    error("$(role) SHA-256 does not match: $(reference["path"])")
  artifact = diagnostic_read_json(path)
  diagnostic_reference_matches(reference, artifact, role)
  if model_snapshot_sha256 !== nothing
    String(get(artifact, "model_snapshot_sha256", "")) ==
      String(model_snapshot_sha256) ||
      error("$(role) has a different model snapshot SHA-256.")
  end
  return (path = path, artifact = artifact)
end

function diagnostic_recursive_true_flag(value, flag_names)
  if value isa AbstractDict
    for (key, child) in value
      lowercase(String(key)) in flag_names && child === true && return true
      diagnostic_recursive_true_flag(child, flag_names) && return true
    end
  elseif value isa AbstractVector
    any(child -> diagnostic_recursive_true_flag(child, flag_names), value) &&
      return true
  end
  return false
end

function diagnostic_blind_source_forbidden(source, document)
  path = lowercase(String(source["path"]))
  artifact_type = lowercase(String(source["artifact_type"]))
  occursin("benchmark", artifact_type) && return true
  occursin("candidate", artifact_type) && occursin("topology", artifact_type) &&
    return true
  any(fragment -> occursin(fragment, path), (
    "candidate_topology",
    "candidate_topologies",
    "candidate-topology",
    "topology_candidates",
    "/benchmarks/",
    "/oracles/",
  )) && return true
  flags = Set([
    "candidate_topology_opened",
    "candidate_topology_access",
    "candidate_topology_loaded",
    "candidate_topologies_opened",
    "benchmark_oracle_opened",
  ])
  return diagnostic_recursive_true_flag(document, flags)
end

function diagnostic_read_structured_source(path)
  text = read(path, String)
  if endswith(lowercase(path), ".toml")
    return DIAGNOSTIC_TOML.parse(text)
  end
  try
    return DIAGNOSTIC_JSON3.read(text, Dict{String, Any})
  catch json_error
    try
      return DIAGNOSTIC_TOML.parse(text)
    catch
      error("Bound source is not JSON or TOML: $(path); $(json_error)")
    end
  end
end

function diagnostic_hdf5_module()
  Base.find_package("HDF5") === nothing &&
    error("HDF5.jl is required to resolve a bound HDF5 dataset.")
  return Base.require(Base.PkgId(
    Base.UUID("f67ccb44-e63f-5c2f-98bd-6dc0ccc4ba2f"),
    "HDF5",
  ))
end

function diagnostic_verify_hdf5_dataset(path, dataset, context)
  diagnostic_hdf5 = diagnostic_hdf5_module()
  handle = Base.invokelatest(diagnostic_hdf5.h5open, path, "r")
  try
    dataset_name = String(dataset["name"])
    Base.invokelatest(haskey, handle, dataset_name) ||
      error("$(context) HDF5 dataset does not exist: $(dataset_name)")
    object = Base.invokelatest(getindex, handle, dataset_name)
    if haskey(dataset, "shape")
      collect(Base.invokelatest(size, object)) == Int.(dataset["shape"]) ||
        error("$(context) HDF5 dataset shape differs from its declaration.")
    end
    if haskey(dataset, "element_type")
      actual_type = string(Base.invokelatest(eltype, object))
      actual_type == String(dataset["element_type"]) ||
        error("$(context) HDF5 dataset element type differs from its declaration.")
    end
  finally
    Base.invokelatest(close, handle)
  end
  return nothing
end

function diagnostic_verify_payload_dataset(
  repository_root,
  source_document,
  dataset_name,
  context,
)
  payloads = get(source_document, "payloads", Any[])
  matches = Any[]
  for payload in payloads
    for dataset in get(payload, "datasets", Any[])
      String(get(dataset, "name", "")) == String(dataset_name) &&
        push!(matches, (payload = payload, dataset = dataset))
    end
  end
  length(matches) == 1 || error(
    "$(context) payload dataset must resolve exactly once: $(dataset_name)",
  )
  match = only(matches)
  diagnostic_require_keys(match.payload, ("path", "sha256"), "source payload")
  payload_path = diagnostic_require_contained_file(
    repository_root,
    String(match.payload["path"]),
    "Source payload",
  )
  diagnostic_file_sha256(payload_path) == String(match.payload["sha256"]) ||
    error("$(context) payload SHA-256 does not match.")
  media_type = String(get(match.payload, "media_type", ""))
  if media_type in (
    "application/x-hdf5",
    "application/x-matlab-data",
  )
    diagnostic_verify_hdf5_dataset(
      payload_path,
      match.dataset,
      context,
    )
    haskey(match.dataset, "json_pointer") && diagnostic_resolve_pointer(
      source_document,
      String(match.dataset["json_pointer"]),
    )
  elseif haskey(match.dataset, "json_pointer")
    diagnostic_resolve_pointer(
      source_document,
      String(match.dataset["json_pointer"]),
    )
  else
    payload_document = diagnostic_read_structured_source(payload_path)
    dataset_name = String(match.dataset["name"])
    if startswith(dataset_name, "/")
      diagnostic_resolve_pointer(payload_document, dataset_name)
    elseif payload_document isa AbstractDict
      haskey(payload_document, dataset_name) ||
        error("$(context) named payload dataset does not resolve.")
    else
      error("$(context) named payload dataset does not resolve.")
    end
  end
  return nothing
end

function diagnostic_validate_bound_source(
  repository_root,
  source,
  parent,
  phase,
  model_snapshot_sha256,
)
  diagnostic_reference_matches_parent(source, parent, "Criterion source")
  path = diagnostic_require_contained_file(
    repository_root,
    String(source["path"]),
    "Criterion source",
  )
  diagnostic_file_sha256(path) == String(source["sha256"]) ||
    error("Criterion source SHA-256 does not match: $(source["path"])")
  document = diagnostic_read_structured_source(path)
  diagnostic_require_keys(
    document,
    ("artifact_type", "artifact_id", "model_snapshot_sha256"),
    "criterion source artifact",
  )
  diagnostic_reference_matches(source, document, "Criterion source")
  String(document["model_snapshot_sha256"]) == String(model_snapshot_sha256) ||
    error("Criterion source has a different model snapshot SHA-256.")
  if haskey(source, "json_pointer")
    diagnostic_resolve_pointer(document, String(source["json_pointer"]))
  else
    diagnostic_verify_payload_dataset(
      repository_root,
      document,
      String(source["payload_dataset"]),
      "Criterion source $(source["artifact_id"])",
    )
  end
  String(phase) == "BLIND" &&
    diagnostic_blind_source_forbidden(source, document) &&
    error("Blind diagnostics cannot bind benchmark or candidate-topology sources.")
  return document
end

function diagnostic_add_ledger_entry!(entries, reference, role)
  key = diagnostic_reference_key(reference, role)
  entries[key] = Dict{String, Any}(
    "artifact_type" => String(reference["artifact_type"]),
    "artifact_id" => String(reference["artifact_id"]),
    "path" => String(reference["path"]),
    "sha256" => String(reference["sha256"]),
    "role" => String(role),
  )
  return nothing
end

function diagnostic_expected_artifact_ledger(
  blind_references,
  claim_reference,
  appendix_references,
  diagnostics,
  appendices,
)
  entries = Dict{String, Any}()
  for reference in blind_references
    diagnostic_add_ledger_entry!(entries, reference, "BLIND_DIAGNOSTIC")
  end
  diagnostic_add_ledger_entry!(entries, claim_reference, "CLAIM_LEDGER")
  for reference in appendix_references
    diagnostic_add_ledger_entry!(entries, reference, "POST_SEAL_BENCHMARK")
  end
  for diagnostic in vcat(Any[diagnostics...], Any[appendices...])
    for criterion in diagnostic["data"]["criteria"]
      for source in criterion["source_artifacts"]
        diagnostic_add_ledger_entry!(entries, source, "SOURCE")
      end
    end
  end
  return sort!(collect(values(entries)); by = entry -> (
    String(entry["role"]),
    String(entry["artifact_id"]),
    String(entry["path"]),
  ))
end

function diagnostic_validate_artifact_ledger(recorded, expected)
  recorded isa AbstractVector || error("Artifact ledger must be an array.")
  recorded_keys = String[]
  for entry in recorded
    diagnostic_require_keys(
      entry,
      ("artifact_type", "artifact_id", "path", "sha256", "role"),
      "artifact ledger entry",
    )
    push!(recorded_keys, diagnostic_reference_key(entry, entry["role"]))
  end
  length(unique(recorded_keys)) == length(recorded_keys) ||
    error("Artifact ledger contains duplicate entries.")
  expected_keys = Set(
    diagnostic_reference_key(entry, entry["role"]) for entry in expected
  )
  Set(recorded_keys) == expected_keys ||
    error("Artifact ledger is not the exact reference/source closure.")
  return nothing
end

function diagnostic_add_counts!(aggregate, addition)
  for status in DIAGNOSTIC_CRITERION_STATUSES
    aggregate[status] += Int(addition[status])
  end
  aggregate["total"] += Int(addition["total"])
  return aggregate
end

function diagnostic_validate_claim_snapshots(
  claim_ledger,
  diagnostics_by_id,
  claim_parents,
  blind_references_by_id,
)
  snapshot_parent_ids = Set{String}()
  for claim in claim_ledger["data"]["claims"]
    allowed_ids = union(
      Set(String.(claim["required_criteria"])),
      Set(String.(claim["optional_criteria"])),
    )
    snapshot_ids = Set{String}()
    for snapshot in claim["criterion_status_snapshot"]
      criterion_id = String(snapshot["criterion_id"])
      criterion_id in allowed_ids || error(
        "Claim $(claim["claim_id"]) snapshots an unrelated criterion.",
      )
      criterion_id in snapshot_ids && error(
        "Claim $(claim["claim_id"]) repeats criterion $(criterion_id).",
      )
      push!(snapshot_ids, criterion_id)
      diagnostic_id = String(snapshot["observable_diagnostic_artifact_id"])
      haskey(diagnostics_by_id, diagnostic_id) || error(
        "Claim $(claim["claim_id"]) snapshots a non-blind diagnostic.",
      )
      diagnostic = diagnostics_by_id[diagnostic_id]
      haskey(claim_parents, diagnostic_id) || error(
        "Claim snapshot diagnostic $(diagnostic_id) is not a direct claim parent.",
      )
      push!(snapshot_parent_ids, diagnostic_id)
      diagnostic_reference_matches_parent(
        blind_references_by_id[diagnostic_id],
        claim_parents[diagnostic_id],
        "Claim snapshot parent",
      )
      criterion_matches = [
        criterion for criterion in diagnostic["data"]["criteria"]
        if String(criterion["criterion_id"]) == criterion_id &&
           (!haskey(snapshot, "scope") ||
            String(criterion["scope"]) == String(snapshot["scope"]))
      ]
      length(criterion_matches) == 1 || error(
        "Claim snapshot criterion $(criterion_id) does not resolve exactly once.",
      )
      criterion = only(criterion_matches)
      String(snapshot["status"]) == String(criterion["status"]) ||
        error("Claim snapshot status for $(criterion_id) was altered.")
      String(snapshot["evaluation_phase"]) ==
        String(criterion["evaluation_phase"]) == "BLIND" ||
        error("Claim snapshot for $(criterion_id) is not blind evidence.")
    end
    Set(String.(claim["required_criteria"])) ⊆ snapshot_ids ||
      error("Claim $(claim["claim_id"]) omits a required criterion snapshot.")
  end
  Set(keys(claim_parents)) == snapshot_parent_ids ||
    error("Claim-ledger parents must equal its snapshot-diagnostic closure.")
  return nothing
end

function diagnostic_validate_raw_seal(repository_root, raw_parent, benchmark_document)
  raw_path = diagnostic_require_contained_file(
    repository_root,
    String(raw_parent["path"]),
    "Sealed benchmark raw artifact",
  )
  raw_relative = diagnostic_repository_relative(repository_root, raw_path)
  raw_parts = split(raw_relative, '/')
  output_indices = findall(part -> part == "outputs", raw_parts)
  length(output_indices) == 1 ||
    error("Benchmark raw-artifact path does not contain one canonical outputs segment.")
  output_index = only(output_indices)
  seal_relative = join(vcat(raw_parts[1:output_index], ["raw_seal.json"]), "/")
  seal_path = diagnostic_require_contained_file(
    repository_root,
    seal_relative,
    "Raw-artifact seal",
  )
  seal = diagnostic_read_json(seal_path)
  String(get(seal, "schema_version", "")) == "raw-artifact-seal-v1" ||
    error("Benchmark raw-artifact seal has an unknown schema version.")
  sealed_at = get(seal, "sealed_at_utc", get(seal, "sealed_utc", nothing))
  sealed_at isa AbstractString && !isempty(strip(String(sealed_at))) ||
    error("Benchmark raw-artifact seal has no seal timestamp.")
  oracle_flag = if haskey(seal, "benchmark_oracles_opened_before_seal")
    seal["benchmark_oracles_opened_before_seal"]
  else
    get(seal, "benchmark_oracle_opened", nothing)
  end
  oracle_flag === false ||
    error("Benchmark oracle was open before the raw-artifact seal.")
  haskey(seal, "candidate_topology_opened") &&
    seal["candidate_topology_opened"] !== false &&
    error("Candidate topology was open before the raw-artifact seal.")
  String(get(seal, "run_id", "")) == String(benchmark_document["run_id"]) ||
    error("Raw-artifact seal and benchmark report have different run IDs.")
  entries = haskey(seal, "artifacts") ? seal["artifacts"] : get(seal, "entries", Any[])
  matches = [
    entry for entry in entries
    if String(get(entry, "path", "")) == String(raw_parent["path"]) &&
       String(get(entry, "sha256", "")) == String(raw_parent["sha256"])
  ]
  length(matches) == 1 ||
    error("Benchmark raw artifact is not uniquely recorded in its raw seal.")
  match = only(matches)
  haskey(match, "artifact_id") &&
    String(match["artifact_id"]) != String(raw_parent["artifact_id"]) &&
    error("Raw-seal artifact ID differs from the benchmark parent.")
  haskey(match, "artifact_type") &&
    String(match["artifact_type"]) != String(raw_parent["artifact_type"]) &&
    error("Raw-seal artifact type differs from the benchmark parent.")
  return nothing
end

function diagnostic_validate_benchmark_appendix(
  appendix,
  repository_root,
  model_snapshot_sha256,
)
  status_by_id = Dict(
    String(criterion["criterion_id"]) => String(criterion["status"])
    for criterion in appendix["data"]["criteria"]
  )
  for criterion_id in (
    "benchmark.raw_artifact_sealed",
    "benchmark.oracle_loaded_post_seal",
  )
    get(status_by_id, criterion_id, "") == "PASS" ||
      error("Post-seal benchmark appendix lacks passing firewall criterion $(criterion_id).")
  end
  parents = diagnostic_parent_map(appendix)
  benchmark_documents = Any[]
  seen_sources = Set{String}()
  for criterion in appendix["data"]["criteria"]
    for source in criterion["source_artifacts"]
      source_key = diagnostic_reference_key(source, "SOURCE")
      source_key in seen_sources && continue
      push!(seen_sources, source_key)
      parent = parents[String(source["artifact_id"])]
      document = diagnostic_validate_bound_source(
        repository_root,
        source,
        parent,
        "POST_SEAL_BENCHMARK",
        model_snapshot_sha256,
      )
      String(source["artifact_type"]) == "benchmark-report-v1" &&
        push!(benchmark_documents, document)
    end
  end
  isempty(benchmark_documents) &&
    error("Benchmark appendix has no benchmark-report source.")
  for document in benchmark_documents
    data = get(document, "data", Dict{String, Any}())
    get(data, "opened_after_seal", false) === true ||
      error("Benchmark oracle was not opened after the raw-artifact seal.")
    oracle_path = diagnostic_require_contained_file(
      repository_root,
      String(get(data, "oracle_path", "")),
      "Benchmark oracle",
    )
    diagnostic_file_sha256(oracle_path) == String(get(data, "oracle_sha256", "")) ||
      error("Benchmark oracle SHA-256 does not match its report.")
    endswith(lowercase(oracle_path), ".toml") ||
      error("Benchmark oracle must be a TOML document.")
    DIAGNOSTIC_TOML.parsefile(oracle_path)
    raw_sha256 = String(get(data, "raw_artifact_sha256", ""))
    raw_parents = [
      parent for parent in get(document, "parent_artifacts", Any[])
      if String(parent["sha256"]) == raw_sha256
    ]
    isempty(raw_parents) &&
      error("Benchmark raw-artifact SHA-256 is not a direct sealed parent.")
    for raw_parent in raw_parents
      diagnostic_load_artifact_reference(
        repository_root,
        raw_parent,
        "Sealed benchmark raw artifact";
        model_snapshot_sha256 = model_snapshot_sha256,
      )
      diagnostic_validate_raw_seal(repository_root, raw_parent, document)
    end
  end
  return nothing
end

function diagnostic_marker_count(markdown, marker)
  return count(line -> line == marker, split(String(markdown), '\n'))
end

function diagnostic_validate_report_files(
  report_path,
  receipt_path;
  repository_root = diagnostic_find_repository_root(),
)
  report_file = diagnostic_contained_input(
    repository_root,
    report_path,
    "Comprehensive report",
  )
  receipt_file = diagnostic_contained_input(
    repository_root,
    receipt_path,
    "Rendering receipt",
  )
  report = diagnostic_read_json(report_file)
  receipt = diagnostic_read_json(receipt_file)
  registries = diagnostic_load_registries(repository_root)
  diagnostic_validate_artifact_semantics(report; registries = registries)
  diagnostic_validate_artifact_semantics(receipt; registries = registries)

  report_sha256 = diagnostic_file_sha256(report_file)
  model_sha256 = String(report["model_snapshot_sha256"])
  receipt_data = receipt["data"]
  String(receipt_data["source_report_json_sha256"]) == report_sha256 ||
    error("Rendering receipt source-report SHA-256 does not match.")
  String(receipt["model_snapshot_sha256"]) == model_sha256 ||
    error("Rendering receipt has a different model snapshot SHA-256.")
  String(receipt_data["template_version"]) == DIAGNOSTIC_TEMPLATE_VERSION ||
    error("Rendering receipt template version is not current.")
  String(receipt_data["renderer_source_sha256"]) ==
    diagnostic_file_sha256(@__FILE__) ||
    error("Rendering receipt renderer-source SHA-256 does not match.")

  report_relative = diagnostic_repository_relative(repository_root, report_file)
  receipt_parents = diagnostic_parent_map(receipt)
  report_id = String(report["artifact_id"])
  Set(keys(receipt_parents)) == Set([report_id]) ||
    error("Rendering-receipt parents must contain only the source report.")
  haskey(receipt_parents, report_id) ||
    error("Comprehensive report is not a direct rendering-receipt parent.")
  report_parent = receipt_parents[report_id]
  String(report_parent["artifact_type"]) == String(report["artifact_type"]) &&
    String(report_parent["path"]) == report_relative &&
    String(report_parent["sha256"]) == report_sha256 ||
    error("Rendering-receipt report parent does not match the source report.")

  report_data = report["data"]
  run_or_campaign_ids = Set(String.(report_data["run_or_campaign_ids"]))
  String(report["run_id"]) in run_or_campaign_ids ||
    error("Comprehensive-report run ID is absent from run_or_campaign_ids.")
  String(receipt["run_id"]) in run_or_campaign_ids ||
    error("Rendering-receipt run ID is absent from run_or_campaign_ids.")
  report_parents = diagnostic_parent_map(report)
  blind_references = report_data["observable_diagnostics"]
  appendix_references = report_data["post_seal_benchmark_appendices"]
  blind_references_by_id = Dict(
    String(reference["artifact_id"]) => reference
    for reference in blind_references
  )
  expected_report_parent_ids = union(
    Set(keys(blind_references_by_id)),
    Set(String(reference["artifact_id"]) for reference in appendix_references),
    Set([String(report_data["claim_ledger_artifact_id"])]),
  )
  Set(keys(report_parents)) == expected_report_parent_ids ||
    error("Comprehensive-report parents must equal its structured-reference closure.")
  diagnostics = Any[]
  appendices = Any[]
  diagnostics_by_id = Dict{String, Any}()

  for reference in blind_references
    artifact_id = String(reference["artifact_id"])
    haskey(report_parents, artifact_id) ||
      error("Blind diagnostic $(artifact_id) is not a direct report parent.")
    diagnostic_reference_matches_parent(
      reference,
      report_parents[artifact_id],
      "Blind diagnostic reference",
    )
    loaded = diagnostic_load_artifact_reference(
      repository_root,
      reference,
      "Blind diagnostic";
      model_snapshot_sha256 = model_sha256,
    )
    diagnostic = loaded.artifact
    diagnostic_validate_artifact_semantics(diagnostic; registries = registries)
    String(diagnostic["run_id"]) in run_or_campaign_ids ||
      error("Blind diagnostic run ID is absent from run_or_campaign_ids.")
    String(diagnostic["data"]["evaluation_phase"]) == "BLIND" ||
      error("Blind reference loaded a post-seal diagnostic.")
    String(diagnostic["data"]["observable_id"]) ==
      String(reference["observable_id"]) ||
      error("Blind diagnostic reference has the wrong observable ID.")
    String(diagnostic["data"]["suite_id"]) == String(reference["suite_id"]) ||
      error("Blind diagnostic reference has the wrong suite ID.")
    haskey(diagnostics_by_id, artifact_id) &&
      error("Comprehensive report repeats a diagnostic artifact ID.")
    diagnostics_by_id[artifact_id] = diagnostic
    push!(diagnostics, diagnostic)
  end

  expected_blind_suites = setdiff(
    DIAGNOSTIC_REQUIRED_SUITE_NAMES,
    Set(["benchmark_comparison"]),
  )
  emitted_blind_suites = Set(
    String(diagnostic["data"]["suite_id"]) for diagnostic in diagnostics
  )
  emitted_blind_suites == expected_blind_suites ||
    error("Comprehensive report does not emit every registered blind suite.")
  for suite_id in expected_blind_suites
    emitted_count = count(
      diagnostic -> String(diagnostic["data"]["suite_id"]) == suite_id,
      diagnostics,
    )
    (suite_id == "spectrum_per_size" ? emitted_count >= 1 : emitted_count == 1) ||
      error("Comprehensive report has an invalid multiplicity for suite $(suite_id).")
  end

  for reference in appendix_references
    artifact_id = String(reference["artifact_id"])
    haskey(report_parents, artifact_id) ||
      error("Benchmark appendix $(artifact_id) is not a direct report parent.")
    diagnostic_reference_matches_parent(
      reference,
      report_parents[artifact_id],
      "Benchmark appendix reference",
    )
    loaded = diagnostic_load_artifact_reference(
      repository_root,
      reference,
      "Benchmark appendix";
      model_snapshot_sha256 = model_sha256,
    )
    appendix = loaded.artifact
    diagnostic_validate_artifact_semantics(appendix; registries = registries)
    String(appendix["run_id"]) in run_or_campaign_ids ||
      error("Benchmark appendix run ID is absent from run_or_campaign_ids.")
    diagnostic_validate_benchmark_appendix(
      appendix,
      repository_root,
      model_sha256,
    )
    push!(appendices, appendix)
  end

  claim_id = String(report_data["claim_ledger_artifact_id"])
  haskey(report_parents, claim_id) ||
    error("Claim ledger is not a direct comprehensive-report parent.")
  claim_reference = report_parents[claim_id]
  String(claim_reference["artifact_type"]) == "claim-ledger-v1" ||
    error("Claim-ledger report parent has the wrong artifact type.")
  loaded_claim = diagnostic_load_artifact_reference(
    repository_root,
    claim_reference,
    "Claim ledger";
    model_snapshot_sha256 = model_sha256,
  )
  claim_ledger = loaded_claim.artifact
  diagnostic_validate_artifact_semantics(claim_ledger; registries = registries)
  String(claim_ledger["run_id"]) in run_or_campaign_ids ||
    error("Claim-ledger run ID is absent from run_or_campaign_ids.")
  diagnostic_validate_claim_snapshots(
    claim_ledger,
    diagnostics_by_id,
    diagnostic_parent_map(claim_ledger),
    blind_references_by_id,
  )

  aggregate_counts = Dict(status => 0 for status in DIAGNOSTIC_CRITERION_STATUSES)
  aggregate_counts["total"] = 0
  for diagnostic in diagnostics
    diagnostic_add_counts!(aggregate_counts, diagnostic["data"]["criterion_counts"])
    parents = diagnostic_parent_map(diagnostic)
    for criterion in diagnostic["data"]["criteria"]
      for source in criterion["source_artifacts"]
        diagnostic_validate_bound_source(
          repository_root,
          source,
          parents[String(source["artifact_id"])],
          "BLIND",
          model_sha256,
        )
      end
    end
  end
  diagnostic_dict_matches_counts(
    report_data["criterion_counts"],
    aggregate_counts,
    "Comprehensive criterion",
  )
  diagnostic_dict_matches_counts(
    report_data["claim_counts"],
    diagnostic_claim_counts(claim_ledger["data"]["claims"]),
    "Comprehensive claim",
  )
  diagnostic_json_equal(
    report_data["missing_data_ledger"],
    diagnostic_missing_data_ledger(diagnostics),
  ) || error("Missing-data ledger is not the exact affected-criterion closure.")
  expected_artifact_ledger = diagnostic_expected_artifact_ledger(
    blind_references,
    claim_reference,
    appendix_references,
    diagnostics,
    appendices,
  )
  diagnostic_validate_artifact_ledger(
    report_data["artifact_ledger"],
    expected_artifact_ledger,
  )

  markdown_file = diagnostic_require_contained_file(
    repository_root,
    String(report_data["rendered_markdown_path"]),
    "Rendered Markdown",
  )
  markdown = read(markdown_file, String)
  markdown_sha256 = diagnostic_file_sha256(markdown_file)
  markdown_sha256 == String(report_data["rendered_markdown_sha256"]) ||
    error("Comprehensive-report Markdown SHA-256 does not match.")
  markdown_sha256 == String(receipt_data["output_markdown_sha256"]) ||
    error("Rendering-receipt Markdown SHA-256 does not match.")
  rendered = diagnostic_render_markdown(
    report,
    diagnostics,
    claim_ledger,
    appendices;
    language = String(receipt_data["language"]),
  )
  markdown == rendered ||
    error("Rendered Markdown bytes do not replay from the structured report.")
  criterion_rows = diagnostic_marker_count(
    markdown,
    DIAGNOSTIC_CRITERION_ROW_MARKER,
  )
  claim_rows = diagnostic_marker_count(markdown, DIAGNOSTIC_CLAIM_ROW_MARKER)
  criterion_rows == Int(receipt_data["criterion_row_count"]) ||
    error("Rendering receipt criterion-row count does not match Markdown.")
  claim_rows == Int(receipt_data["claim_row_count"]) ||
    error("Rendering receipt claim-row count does not match Markdown.")
  criterion_rows == sum(
    length(diagnostic["data"]["criteria"])
    for diagnostic in vcat(Any[diagnostics...], Any[appendices...])
  ) || error("Markdown criterion-row count does not match JSON.")
  claim_rows == length(claim_ledger["data"]["claims"]) ||
    error("Markdown claim-row count does not match JSON.")
  lint = diagnostic_objective_language_lint(markdown)
  diagnostic_json_equal(receipt_data["objective_language_lint"], lint) ||
    error("Rendering receipt objective-language lint does not replay.")

  return (
    report = report,
    receipt = receipt,
    diagnostics = diagnostics,
    claim_ledger = claim_ledger,
    appendices = appendices,
    markdown = markdown,
  )
end

function diagnostic_main(arguments)
  length(arguments) == 2 || error(
    "Usage: validate_diagnostic_report.jl <comprehensive-report.json> <rendering-receipt.json>",
  )
  result = diagnostic_validate_report_files(arguments[1], arguments[2])
  println(
    "Validated diagnostic report ",
    result.report["artifact_id"],
    " and rendering receipt ",
    result.receipt["artifact_id"],
    ".",
  )
  return nothing
end

if abspath(PROGRAM_FILE) == @__FILE__
  try
    diagnostic_main(ARGS)
  catch diagnostic_error
    println(stderr, "ERROR: ", sprint(showerror, diagnostic_error))
    exit(1)
  end
end
