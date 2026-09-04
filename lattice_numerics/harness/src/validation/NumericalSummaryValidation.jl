module NumericalSummaryValidation

using SHA
import JSON3
using ..SourceResolver
using ..NumericalSummary: project_ground_space, modular_series_projection

export validate_numerical_summary_closure

const RATIO_RTOL = 1.0e-12
const RATIO_ATOL = 1.0e-14
const SOURCE_KEYS = ("artifact_type", "artifact_id", "path", "sha256")
const ALLOWED_PARENT_TYPES = Set([
  "ground-space-series-v1", "finite-size-scaling-v1", "modular-s-v1",
  "modular-s-v2", "modular-t-v1", "modular-route-v1",
  "modular-data-series-v1", "fusion-rules-v1", "validation-report-v1",
  "low-energy-manifold-candidates-v1", "ground-space-v1",
])

function require_fields(value, fields, label)
  value isa AbstractDict || error("$(label) must be an object.")
  for field in fields
    haskey(value, field) || error("$(label) lacks $(field).")
  end
  return value
end

function finite_real(value, label)
  value isa Real && !(value isa Bool) || error("$(label) must be a real number.")
  isfinite(value) || error("$(label) must be finite.")
  return value
end

function validate_finite_tree(value, label)
  if value isa Real && !(value isa Bool)
    finite_real(value, label)
  elseif value isa AbstractDict
    for child in values(value)
      validate_finite_tree(child, label)
    end
  elseif value isa AbstractVector || value isa Tuple
    for child in value
      validate_finite_tree(child, label)
    end
  end
  return value
end

function semantic_equal(left, right)
  if left === nothing || right === nothing
    return left === right
  elseif left isa Real || right isa Real
    left isa Real && right isa Real && !(left isa Bool) && !(right isa Bool) ||
      return left == right
    return isfinite(left) && isfinite(right) && left == right
  elseif left isa AbstractDict || right isa AbstractDict
    left isa AbstractDict && right isa AbstractDict || return false
    left_keys = Set(String.(keys(left)))
    left_keys == Set(String.(keys(right))) || return false
    return all(semantic_equal(left[key], right[key]) for key in left_keys)
  elseif left isa AbstractVector || right isa AbstractVector || left isa Tuple || right isa Tuple
    (left isa AbstractVector || left isa Tuple) &&
      (right isa AbstractVector || right isa Tuple) || return false
    length(left) == length(right) || return false
    return all(semantic_equal(left[index], right[index]) for index in eachindex(left))
  end
  return left == right
end

file_sha256(path) = open(path, "r") do io
  bytes2hex(sha256(io))
end

function contained_repository_file(repository_root, relative_path, label)
  text = String(relative_path)
  startswith(text, "lattice_numerics/") || error(
    "$(label) path is not repository-relative under lattice_numerics.",
  )
  occursin('\\', text) && error("$(label) path must use POSIX separators.")
  any(part -> part in ("", ".", ".."), split(text, '/')) && error(
    "$(label) path contains a forbidden segment.",
  )
  candidate = joinpath(repository_root, split(text, '/')...)
  isfile(candidate) || error("$(label) does not exist: $(text)")
  root_real = realpath(repository_root)
  candidate_real = realpath(candidate)
  relative_real = relpath(candidate_real, root_real)
  (relative_real == ".." || startswith(relative_real, "../")) && error(
    "$(label) resolves outside the repository.",
  )
  return candidate_real
end

function source_identity(value, label = "Source")
  require_fields(value, SOURCE_KEYS, label)
  digest = String(value["sha256"])
  occursin(r"^[0-9a-f]{64}$", digest) || error("$(label) has an invalid SHA-256.")
  return (
    String(value["artifact_type"]), String(value["artifact_id"]),
    String(value["path"]), digest,
  )
end

function forbidden_parent(reference)
  artifact_type = lowercase(String(reference["artifact_type"]))
  path = lowercase(String(reference["path"]))
  occursin("benchmark", artifact_type) && return true
  occursin("candidate", artifact_type) && occursin("topology", artifact_type) && return true
  return any(fragment -> occursin(fragment, path), (
    "/benchmarks/", "/oracles/", "candidate_topology", "candidate-topology",
  ))
end

function load_direct_parents(summary, repository_root; parent_documents = nothing)
  isdir(repository_root) || error("repository_root must name an existing directory.")
  snapshot = String(summary["model_snapshot_sha256"])
  occursin(r"^[0-9a-f]{64}$", snapshot) || error(
    "Numerical summary has an invalid model snapshot SHA-256.",
  )
  parents = summary["parent_artifacts"]
  parents isa AbstractVector || error("Numerical-summary parent_artifacts must be an array.")
  documents = Dict{Tuple{String, String, String, String}, Any}()
  for parent in parents
    identity = source_identity(parent, "Direct parent")
    haskey(documents, identity) && error("Numerical summary repeats a direct parent.")
    identity[1] in ALLOWED_PARENT_TYPES || error(
      "Unsupported numerical-summary direct parent type $(identity[1]).",
    )
    forbidden_parent(parent) && error(
      "Numerical summaries cannot use benchmark or candidate-topology parents.",
    )
    path = contained_repository_file(repository_root, parent["path"], "Direct parent")
    document = if parent_documents === nothing
      bytes = read(path)
      bytes2hex(sha256(bytes)) == identity[4] || error("Direct-parent SHA-256 differs from its bytes.")
      JSON3.read(String(bytes), Dict{String, Any})
    else
      # The repository validator supplies documents after its byte-integrity pass.
      haskey(parent_documents, identity[2]) || error("Verified parent cache lacks a summary parent.")
      parent_documents[identity[2]]
    end
    require_fields(
      document, ["artifact_type", "artifact_id", "model_snapshot_sha256"],
      "Direct-parent document",
    )
    String(document["artifact_type"]) == identity[1] || error(
      "Direct-parent artifact type differs from its document.",
    )
    String(document["artifact_id"]) == identity[2] || error(
      "Direct-parent artifact ID differs from its document.",
    )
    String(document["model_snapshot_sha256"]) == snapshot || error(
      "Direct parent has a different model snapshot SHA-256.",
    )
    documents[identity] = document
  end
  return documents
end

function build_context(summary, repository_root; parent_documents = nothing)
  documents = load_direct_parents(summary, repository_root; parent_documents)
  sources = summary["data"]["sources"]
  sources isa AbstractDict || error("Numerical-summary sources must be an object.")
  registry = Dict{String, Any}()
  seen = Set{Tuple{String, String, String, String}}()
  for (source_id_value, source) in pairs(sources)
    source_id = String(source_id_value)
    isempty(source_id) && error("Numerical-summary source ID is empty.")
    identity = source_identity(source, "Source registry entry $(source_id)")
    haskey(documents, identity) || error(
      "Source registry entry $(source_id) does not match a direct parent.",
    )
    identity in seen && error("The source registry repeats one direct-parent identity.")
    push!(seen, identity)
    registry[source_id] = documents[identity]
  end
  return (registry = registry, sources = sources)
end

function resolve_reference(context, reference, label)
  require_fields(reference, ["source_id", "source_locator"], label)
  source_id = String(reference["source_id"])
  haskey(context.registry, source_id) || error("$(label) names an unknown source_id.")
  locator = String(reference["source_locator"])
  startswith(locator, '/') || error("$(label) source_locator must be an absolute JSON pointer.")
  return SourceResolver.resolve_pointer(context.registry[source_id], locator)
end

function replay_ratio(metric, ratio_field, numerator_field, denominator_field)
  source_ratio = get(metric, ratio_field, nothing)
  source_ratio !== nothing && return finite_real(source_ratio, ratio_field)
  numerator = get(metric, numerator_field, nothing)
  denominator = get(metric, denominator_field, nothing)
  numerator === nothing && return nothing
  denominator === nothing && return nothing
  numerator_value = finite_real(numerator, numerator_field)
  denominator_value = finite_real(denominator, denominator_field)
  denominator_value > 0 || return nothing
  return numerator_value / denominator_value
end

function validate_ground(ground, declared_sizes, context)
  seen = Set{String}()
  all_records_trusted = true
  for record in ground["per_size"]
    size_id = String(record["size_id"])
    size_id in declared_sizes || error("Ground record names an undeclared system size.")
    size_id in seen && error("Ground section repeats size $(size_id).")
    push!(seen, size_id)
    metric = resolve_reference(context, record, "Ground record $(size_id)")
    metric isa AbstractDict || error("Ground source locator must select one metric record.")
    String(metric["size_id"]) == size_id || error("Ground source metric has the wrong size ID.")
    if haskey(record, "candidate_manifolds")
      source = context.registry[String(record["source_id"])]
      source["artifact_type"] == "low-energy-manifold-candidates-v1" ||
        error("Candidate ground rows require a candidate-set source.")
      record["exact_ground_eigenspace_multiplicity"] == metric["exact_ground_eigenspace"]["multiplicity"] ||
        error("Exact eigenspace multiplicity differs from the candidate set.")
      candidates = record["candidate_manifolds"]
      Set(String(c["candidate_id"]) for c in candidates) == Set(String(c["candidate_id"]) for c in metric["candidates"]) &&
        length(candidates) == length(metric["candidates"]) || error("Candidate summary omitted or repeated a candidate.")
      for candidate in candidates
        original = resolve_reference(context, candidate, "Candidate manifold row")
        String(candidate["source_id"]) == String(record["source_id"]) || error("Candidate row uses a different candidate set.")
        for key in ("candidate_id", "dimension", "ground_space_artifact_id", "follow_up_status")
          semantic_equal(candidate[key], original[key]) || error("Candidate row $(key) differs from its source.")
        end
        for (display, source_key) in (("splitting_to_gap_ratio", "width_to_gap_ratio"),
            ("splitting_to_gap_ratio_upper", "width_to_gap_ratio_upper"), ("reason_codes", "reasons"))
          semantic_equal(candidate[display], original[source_key]) || error("Candidate row $(display) differs from its source.")
        end
      end
      method = resolve_reference(context, record["method_source"], "Per-size method")
      String(record["method_source"]["source_id"]) == String(record["source_id"]) ||
        error("Per-size method source differs from the candidate set.")
      occursin(r"^[a-z][a-z0-9_]*$", String(record["method"]["method_family_id"])) &&
        !isempty(strip(String(record["method"]["display_name"]))) || error("Invalid per-size method metadata.")
      for key in ("method_family_id", "display_name", "representation", "verified_symmetries_used")
        default = key == "representation" ? "unspecified" : key == "verified_symmetries_used" ? String[] : nothing
        semantic_equal(record["method"][key], get(method, key, default)) ||
          error("Per-size numerical method differs from its scientific source.")
      end
      continue
    end
    q = record["degeneracy"]
    q isa Integer && !(q isa Bool) && q >= 1 || error("Ground degeneracy must be positive.")
    Int(metric["candidate_dimension"]) == Int(q) || error(
      "Ground degeneracy differs from its source metric.",
    )
    ratio = get(record, "splitting_to_gap_ratio", nothing)
    upper = get(record, "splitting_to_gap_ratio_upper", nothing)
    status = String(record["status"])
    coverage = String(metric["sector_coverage_status"])
    excluded = Bool(metric["excluded_state_evidence"])
    if coverage == "INCOMPLETE"
      all_records_trusted = false
      ratio === nothing && upper === nothing && status == "INSUFFICIENT_DATA" || error(
        "Incomplete sector coverage requires null ratios and INSUFFICIENT_DATA status.",
      )
      continue
    elseif coverage == "UNRESOLVED"
      all_records_trusted = false
      ratio === nothing && upper === nothing && status == "UNRESOLVED" || error(
        "Unresolved sector coverage requires null ratios and UNRESOLVED status.",
      )
      continue
    elseif !(coverage in ("COMPLETE_FINITE_SPACE", "LOW_ENERGY_COVERED"))
      error("Ground source has unsupported sector coverage status $(coverage).")
    elseif !excluded
      all_records_trusted = false
      ratio === nothing && upper === nothing && status == "INSUFFICIENT_DATA" || error(
        "Missing excluded-state evidence requires null ratios and INSUFFICIENT_DATA status.",
      )
      continue
    elseif q == 1
      ratio === nothing && upper === nothing && status == "NOT_APPLICABLE" || error(
        "A covered q=1 result requires null ratios and NOT_APPLICABLE status.",
      )
      continue
    end
    expected_ratio = replay_ratio(
      metric, "width_to_gap_ratio", "multiplet_width", "edge_excitation_gap",
    )
    if ratio === nothing
      all_records_trusted = false
      status in ("INSUFFICIENT_DATA", "UNRESOLVED") || error(
        "A null splitting-to-gap ratio requires an insufficient or unresolved status.",
      )
    else
      status == "REPORTED" || error(
        "A replayed splitting-to-gap ratio requires REPORTED status.",
      )
      expected_ratio === nothing && error("Displayed ratio cannot be replayed from its source.")
      isapprox(
        finite_real(ratio, "splitting-to-gap ratio"), expected_ratio;
        rtol = RATIO_RTOL, atol = RATIO_ATOL,
      ) || error("Displayed ratio differs from its source ratio or splitting/gap replay.")
    end
    if upper !== nothing
      expected_upper = replay_ratio(
        metric, "width_to_gap_ratio_upper", "multiplet_width_upper",
        "edge_excitation_gap_lower",
      )
      expected_upper === nothing && error("Displayed ratio upper bound cannot be replayed.")
      isapprox(
        finite_real(upper, "splitting-to-gap ratio upper bound"), expected_upper;
        rtol = RATIO_RTOL, atol = RATIO_ATOL,
      ) || error("Displayed ratio upper bound differs from its source.")
    end
  end
  if !all_records_trusted
    String(ground["status"]) == "PARTIAL" || error(
      "Untrusted ground records require a PARTIAL section.",
    )
    dependence = ground["size_dependence"]
    String(dependence["degeneracy_consistency"]) == "UNRESOLVED" || error(
      "Untrusted ground records cannot claim a global degeneracy conclusion.",
    )
    String(dependence["ratio_trend_status"]) == "INSUFFICIENT_DATA" || error(
      "Untrusted ground records cannot claim a splitting-to-gap trend.",
    )
  end
  for reference in get(ground["size_dependence"], "source_refs", Any[])
    resolve_reference(context, reference, "Ground size-dependence reference")
  end
  candidate_sizes = Set(String(source["data"]["size_id"]) for source in values(context.registry)
    if source["artifact_type"] == "low-energy-manifold-candidates-v1")
  isempty(candidate_sizes) || candidate_sizes == seen || error("A candidate-set physical size was silently omitted.")
  return true
end

function validate_evaluation(section, context, observable)
  haskey(section, "evaluation_state") || return true # historical summaries
  evaluation, result = String(section["evaluation_state"]), String(section["result_state"])
  evaluation in ("NOT_REQUESTED", "NOT_RUN", "COMPLETED") || error("Invalid evaluation state.")
  result in ("AVAILABLE", "AMBIGUOUS", "QUALITY_CHECK_FAILED", "UNRESOLVED", "NOT_APPLICABLE") || error("Invalid result state.")
  evaluation != "COMPLETED" && result in ("AVAILABLE", "AMBIGUOUS", "QUALITY_CHECK_FAILED") &&
    error("An accepted, ambiguous, or failed result requires a completed calculation.")
  refs = get(section, "evaluation_refs", Any[])
  evidence = [resolve_reference(context, ref, "$(observable) evaluation") for ref in refs]
  if observable == "s" && !isempty(evidence)
    all(data -> get(data, "quality_status", "") in ("FAIL", "OUTPUT_INVALID"), evidence) &&
      result != "QUALITY_CHECK_FAILED" && error("Failed S quality checks cannot become an accepted result.")
    result in ("AVAILABLE", "AMBIGUOUS") &&
      !any(data -> get(data, "quality_status", "") == "PASS", evidence) &&
      error("Accepted S requires passing scientific quality evidence.")
  end
  any(ref -> context.registry[String(ref["source_id"])]["artifact_type"] == "fusion-rules-v1", refs) && begin
    evaluated = any(data -> get(get(data, "request_state", Dict()), "evaluated", false) === true, evidence)
    (evaluation == "COMPLETED") == evaluated || error("Independent fusion evaluation state was erased or invented.")
    evaluated && all(data -> get(data, "outcome", "") == "UNAVAILABLE", evidence) &&
      result != "QUALITY_CHECK_FAILED" && error("Completed failed fusion must retain its quality-check failure.")
  end
  observable != "fusion" && ((evaluation == "COMPLETED") != !isempty(evidence)) &&
    error("Matrix evaluation state differs from its scientific result evidence.")
  result == "QUALITY_CHECK_FAILED" && get(section, "representative_matrix", nothing) !== nothing &&
    error("Failed matrix cannot be a primary representative.")
  return true
end

function validate_candidate_dependence(section, context, artifact_type)
  candidate_mode = any(source -> source["artifact_type"] == "low-energy-manifold-candidates-v1", values(context.registry))
  if !haskey(section, "candidate_size_dependence")
    candidate_mode && error("Candidate size-dependence inventory was omitted.")
    return true
  end
  expected_ids = Set(String(source["artifact_id"]) for source in values(context.registry)
    if source["artifact_type"] == artifact_type)
  observed = Set{String}()
  observed_branches = Set{Tuple{Int, String}}()
  for branch in section["candidate_size_dependence"]
    ground_series = artifact_type == "ground-space-series-v1"
    reference = ground_series ? branch : branch["size_dependence"]["source_ref"]
    resolve_reference(context, reference, "Candidate size dependence")
    source_id = String(reference["source_id"])
    source_id in observed && error("Candidate size dependence repeats a source.")
    push!(observed, source_id)
    source = context.registry[source_id]
    source["artifact_type"] == artifact_type || error("Candidate dependence uses the wrong source type.")
    dimension = Int(branch["dimension"])
    source["data"]["candidate_manifold_dimension"] == dimension || error("Candidate dependence changed dimension.")
    if ground_series
      all(metric -> metric["candidate_dimension"] == dimension, source["data"]["per_size_metrics"]) ||
        error("Ground size dependence mixes candidate dimensions.")
    end
    points = source["data"][ground_series ? "size_points" : "per_size_records"]
    families = unique(String(point["shape_family_id"]) for point in points)
    length(families) == 1 || error("Candidate size dependence mixes geometry families.")
    key = (dimension, only(families))
    key in observed_branches && error("Repeated candidate dimension and geometry size series.")
    push!(observed_branches, key)
    source_ref = context.sources[source_id]
    binding = Dict{String, Any}("artifact" => source, "path" => source_ref["path"], "sha256" => source_ref["sha256"])
    # Replay only the direct-source scalar/array projection. No workflow
    # planning, execution, source selection, or numerical calculation is rerun.
    expected = ground_series ? project_ground_space(binding, nothing)["size_dependence"] :
      modular_series_projection(binding)
    semantic_equal(branch["size_dependence"], expected) || error("Candidate size-dependence projection differs from its source.")
  end
  observed == expected_ids || error("A candidate size series was silently omitted.")
  return true
end

function validate_matrix(matrix, label)
  matrix isa AbstractDict && haskey(matrix, "real") && haskey(matrix, "imag") || error(
    "$(label) must contain real and imag arrays.",
  )
  real_rows, imag_rows = matrix["real"], matrix["imag"]
  real_rows isa AbstractVector && imag_rows isa AbstractVector && !isempty(real_rows) ||
    error("$(label) must be a nonempty square matrix.")
  dimension = length(real_rows)
  length(imag_rows) == dimension || error("$(label) has inconsistent row counts.")
  for index in 1:dimension
    length(real_rows[index]) == dimension && length(imag_rows[index]) == dimension ||
      error("$(label) must be square and non-ragged.")
    for column in 1:dimension
      finite_real(real_rows[index][column], "$(label) real entry")
      finite_real(imag_rows[index][column], "$(label) imaginary entry")
    end
  end
  return matrix
end

function validate_matrix_section(section, context, label)
  source_matrices = Any[]
  for reference in section["matrix_refs"]
    matrix = resolve_reference(context, reference, "$(label) matrix reference")
    validate_matrix(matrix, "$(label) source matrix")
    push!(source_matrices, matrix)
  end
  representative = get(section, "representative_matrix", nothing)
  if representative !== nothing
    validate_matrix(representative, "$(label) representative matrix")
    any(source -> semantic_equal(representative, source), source_matrices) || error(
      "$(label) representative matrix differs from its source references.",
    )
  end
  return true
end

function fusion_branch(context, reference)
  table = resolve_reference(context, reference, "Fusion-table reference")
  locator = String(reference["source_locator"])
  source_id = String(reference["source_id"])
  source = context.registry[source_id]
  if String(source["artifact_type"]) == "fusion-rules-v1"
    matched = match(r"^(/data/branches/[0-9]+)/rounded_fusion_table$", locator)
    matched === nothing && error("Fusion-table locator does not select an independent branch table.")
    branch = SourceResolver.resolve_pointer(source, String(matched.captures[1]))
    String(source["data"]["outcome"]) in ("AVAILABLE", "AMBIGUOUS") &&
      String(branch["status"]) == "PASS" || error("Displayed fusion rules require passing independent results.")
    all(field -> String(branch[field]) == "PASS", (
      "identity_status", "commutativity_status", "associativity_status", "conjugation_status",
    )) || error("Displayed fusion rules require every ring check to pass.")
    return table, branch
  end
  matched = match(r"^(/data/verlinde_branches/[0-9]+)/rounded_fusion_table$", locator)
  matched === nothing && error("Fusion-table locator does not select a Verlinde branch table.")
  source_id = String(reference["source_id"])
  branch = SourceResolver.resolve_pointer(context.registry[source_id], String(matched.captures[1]))
  String(branch["branch_status"]) == "SURVIVES" || error(
    "Displayed fusion rules require a surviving source branch.",
  )
  String(branch["evaluated_matrix_role"]) == "blind_convention_aligned" || error(
    "Displayed fusion rules require a blind convention-aligned source branch.",
  )
  grade = get(branch, "finite_size_quality_grade", Dict{String, Any}())
  for metric in get(grade, "evaluated_metrics", Any[])
    String(metric["status"]) == "PASS" || error(
      "Displayed fusion rules require passing source quality metrics.",
    )
  end
  return table, branch
end

function validate_sparse_rules(rule_set, table, branch)
  String(rule_set["branch_id"]) == String(branch["branch_id"]) || error(
    "Fusion rule-set branch ID differs from its source branch.",
  )
  rule_set["isomorphism_class"] == branch["fusion_ring_isomorphism_class"] ||
    error("Fusion rule-set class differs from its source branch.")
  table isa AbstractVector && !isempty(table) || error("Fusion source table must be nonempty.")
  object_count = length(table)
  canonical_rules = Any[]
  for (left, slice) in enumerate(table)
    slice isa AbstractVector && length(slice) == object_count ||
      error("Fusion source table must be a rank-three cube.")
    for (right, row) in enumerate(slice)
      row isa AbstractVector && length(row) == object_count ||
        error("Fusion source table must be a rank-three cube.")
      all(value -> value isa Integer && !(value isa Bool) && value >= 0, row) ||
        error("Fusion source multiplicities must be nonnegative integers.")
      outputs = Any[Dict{String, Any}("object" => object - 1, "multiplicity" => multiplicity)
        for (object, multiplicity) in enumerate(row) if multiplicity > 0]
      isempty(outputs) || push!(canonical_rules, Dict{String, Any}(
        "left_object" => left - 1, "right_object" => right - 1, "outputs" => outputs,
      ))
    end
  end
  # Reconstruct the entire ordered projection from the parent. Checking only
  # entries that happen to be present cannot detect omissions or duplicates.
  rules = rule_set["rules"]
  rules isa AbstractVector || error("Sparse fusion rules must be an array.")
  for rule in rules
    require_fields(rule, ["left_object", "right_object", "outputs"], "Sparse fusion rule")
    all(key -> rule[key] isa Integer && !(rule[key] isa Bool), ["left_object", "right_object"]) ||
      error("Fusion object labels must be integers.")
    rule["outputs"] isa AbstractVector || error("Fusion outputs must be an array.")
    for output in rule["outputs"]
      require_fields(output, ["object", "multiplicity"], "Sparse fusion output")
      all(key -> output[key] isa Integer && !(output[key] isa Bool), ["object", "multiplicity"]) ||
        error("Fusion output labels and multiplicities must be integers.")
    end
  end
  semantic_equal(rules, canonical_rules) ||
    error("Sparse fusion rules must exactly match every nonzero source entry in canonical order.")
  return true
end

function validate_fusion(section, context)
  branches = Dict{String, Tuple{Any, Any}}()
  for reference in section["table_refs"]
    table, branch = fusion_branch(context, reference)
    branches[String(branch["branch_id"])] = (table, branch)
  end
  for rule_set in section["nonzero_rule_sets"]
    branch_id = String(rule_set["branch_id"])
    haskey(branches, branch_id) || error("Fusion rule set lacks a matching source-table reference.")
    validate_sparse_rules(rule_set, branches[branch_id]...)
  end
  unclassified = Set(id for (id, (_, branch)) in branches if branch["fusion_ring_isomorphism_class"] === nothing)
  displayed_unclassified = [String(rule_set["branch_id"]) for rule_set in section["nonzero_rule_sets"]
    if rule_set["isomorphism_class"] === nothing]
  length(displayed_unclassified) == length(unclassified) && Set(displayed_unclassified) == unclassified ||
    error("Every unclassified passing branch must retain its own rule set.")
  return true
end

function validate_projective_alignment(alignment)
  forbidden = Set(["row_phases", "column_phases", "left_phases", "right_phases"])
  isempty(intersect(Set(String.(keys(alignment))), forbidden)) || error(
    "T comparison cannot use independent row or column phases.",
  )
  mode = String(alignment["comparison_mode"])
  treatment = String(alignment["common_phase_treatment"])
  if mode == "PROJECTIVE"
    treatment == "ONE_GLOBAL_UNIT_PHASE_REMOVED" || error(
      "Projective T comparison may remove only one common global phase.",
    )
  elseif mode == "DIRECT"
    treatment == "IDENTIFIED_DIRECT" || error("Direct T comparison cannot remove a phase.")
  else
    error("Unsupported T comparison mode $(mode).")
  end
  phase = alignment["applied_global_phase"]
  real_part = finite_real(phase["real"], "T global phase real part")
  imag_part = finite_real(phase["imag"], "T global phase imaginary part")
  isapprox(real_part^2 + imag_part^2, 1.0; rtol = 1.0e-12, atol = 1.0e-12) || error(
    "Applied T global phase must have unit modulus.",
  )
  mode == "DIRECT" && !isapprox(
    real_part, 1.0; rtol = 1.0e-12, atol = 1.0e-12,
  ) && error("Direct T comparison must retain the identity phase.")
  mode == "DIRECT" && !isapprox(
    imag_part, 0.0; rtol = 0.0, atol = 1.0e-12,
  ) && error("Direct T comparison must retain the identity phase.")
  canonical = String.(alignment["canonical_label_order"])
  for key in ("size_permutation", "reference_permutation")
    permutation = Int.(alignment[key])
    sort(permutation) == collect(1:length(canonical)) || error(
      "T $(key) is not a permutation of the canonical label order.",
    )
  end
  return true
end

function validate_modular(modular, declared_sizes, context)
  record_sizes = Set{String}()
  candidate_mode = any(row -> haskey(row, "candidate_manifold_results"), modular["per_size"])
  retained_results = Set{String}()
  for record in modular["per_size"]
    size_id = String(record["size_id"])
    size_id in declared_sizes || error("Modular record names an undeclared system size.")
    size_id in record_sizes && error("Modular section repeats size $(size_id).")
    push!(record_sizes, size_id)
    branches = get(record, "candidate_manifold_results", [record])
    if haskey(record, "candidate_manifold_results")
      sources = [source for source in values(context.registry) if
        source["artifact_type"] == "low-energy-manifold-candidates-v1" && source["data"]["size_id"] == size_id]
      length(sources) == 1 || error("Modular size requires one candidate-set source.")
      candidates = only(sources)["data"]["candidates"]
      length(branches) == length(candidates) &&
        Set(String(b["candidate_id"]) for b in branches) == Set(String(c["candidate_id"]) for c in candidates) ||
        error("Modular summary omitted or repeated a candidate branch.")
      length(branches) > 1 && any(haskey(record, key) for key in ("s", "t", "fusion")) &&
        error("Several candidate dimensions cannot have a flat Modular projection.")
    end
    for branch in branches
      if haskey(branch, "candidate_id")
        candidate = resolve_reference(context, branch, "Modular candidate")
        for key in ("candidate_id", "dimension", "ground_space_artifact_id", "follow_up_status")
          branch[key] == candidate[key] || error("Modular branch identity differs from candidate.")
        end
        for key in ("s", "t", "fusion")
          for ref in vcat(get(branch[key], "evaluation_refs", Any[]),
              get(branch[key], key == "fusion" ? "table_refs" : "matrix_refs", Any[]))
            push!(retained_results, String(ref["source_id"]))
            source = context.registry[String(ref["source_id"])]
            if source["artifact_type"] == "fusion-rules-v1"
              source_id = source["data"]["source_s_artifact_id"]
              source_id === nothing && continue
              haskey(context.registry, String(source_id)) || error("Fusion branch lacks its S source.")
              source = context.registry[String(source_id)]
            end
            grounds = [p for p in source["parent_artifacts"] if p["artifact_type"] == "ground-space-v1"]
            length(grounds) == 1 && only(grounds)["artifact_id"] == branch["ground_space_artifact_id"] ||
              error("Modular result belongs to another candidate ground space.")
            ground_id = String(only(grounds)["artifact_id"])
            haskey(context.registry, ground_id) || error("Modular branch lacks its ground-space scientific source.")
            ground = context.registry[ground_id]
            Int(ground["data"]["dimension"]) == Int(branch["dimension"]) || error("Mixed candidate dimensions.")
            source_identity(only(grounds)) == source_identity(context.sources[ground_id]) ||
              error("Modular ground-parent hash or path differs from supplied ground space.")
          end
        end
      end
      validate_matrix_section(branch["s"], context, "S at $(size_id)")
      validate_matrix_section(branch["t"], context, "T at $(size_id)")
      validate_fusion(branch["fusion"], context)
      for key in ("s", "t", "fusion")
        validate_evaluation(branch[key], context, key)
      end
      if haskey(branch, "dimension")
        for key in ("s", "t"), ref in branch[key]["matrix_refs"]
          matrix = resolve_reference(context, ref, "Candidate matrix")
          length(matrix["real"]) == Int(branch["dimension"]) || error("Matrix dimension differs from its candidate manifold.")
        end
      end
    end
  end
  if candidate_mode
    expected_results = Set(String(source["artifact_id"]) for source in values(context.registry)
      if source["artifact_type"] in ("modular-s-v1", "modular-s-v2", "modular-t-v1", "fusion-rules-v1"))
    retained_results == expected_results || error("A scientific Modular result was silently omitted from candidate branches.")
  end
  for representative in modular["representative_sizes"]
    String(representative["size_id"]) in record_sizes || error(
      "Representative Modular size is absent from per_size.",
    )
  end
  dependence = modular["size_dependence"]
  dependence["source_ref"] === nothing || resolve_reference(
    context, dependence["source_ref"], "Modular size-dependence reference",
  )
  for family in dependence["shape_families"]
    family_id = String(family["shape_family_id"])
    reference_size_id = String(family["reference_size_id"])
    reference_size_id in record_sizes || error(
      "Modular reference size is absent from per_size.",
    )
    for row in family["rows"]
      size_id = String(row["size_id"])
      size_id in record_sizes || error(
        "Modular comparison row names an unknown size.",
      )
      alignment = get(row, "t_alignment", nothing)
      if alignment !== nothing
        String(alignment["shape_family_id"]) == family_id || error(
          "T alignment names a different shape family than its comparison row.",
        )
        String(alignment["size_id"]) == size_id || error(
          "T alignment names a different size than its comparison row.",
        )
        String(alignment["reference_size_id"]) == reference_size_id || error(
          "T alignment names a different reference size than its comparison family.",
        )
        validate_projective_alignment(alignment)
      end
    end
  end
  return true
end

function validate_numerical_summary_closure(summary; repository_root, parent_documents = nothing)
  require_fields(summary, [
    "schema_version", "artifact_type", "artifact_id", "run_id",
    "model_snapshot_sha256", "parent_artifacts", "status", "data",
  ], "Numerical validation summary")
  String(summary["schema_version"]) == "numerical-validation-summary-v1" &&
    String(summary["artifact_type"]) == "numerical-validation-summary-v1" || error(
      "Lightweight validation requires numerical-validation-summary-v1.",
    )
  String(summary["status"]) == "COMPLETED" || error(
    "Numerical validation summary must be completed.",
  )
  data = summary["data"]
  require_fields(data, [
    "summary_id", "run_or_campaign_ids", "system_sizes", "sources",
    "ground_state_degeneracy", "modular_data", "source_selection_policy",
  ], "Numerical validation summary data")
  String(data["summary_id"]) == String(summary["artifact_id"]) || error(
    "Numerical summary_id must equal the envelope artifact_id.",
  )
  run_ids = Set(String.(data["run_or_campaign_ids"]))
  String(summary["run_id"]) in run_ids || error(
    "Numerical summary run_id is absent from run_or_campaign_ids.",
  )
  Bool(get(data["source_selection_policy"], "benchmark_oracle_used", true)) && error(
    "Numerical summary declares benchmark or oracle use.",
  )
  declared_sizes = Set(String.(data["system_sizes"]))
  length(declared_sizes) == length(data["system_sizes"]) || error(
    "Numerical summary repeats a declared system size.",
  )
  context = build_context(summary, repository_root; parent_documents)
  validate_finite_tree(data["ground_state_degeneracy"], "Displayed ground-state value")
  validate_finite_tree(data["modular_data"], "Displayed Modular value")
  validate_ground(data["ground_state_degeneracy"], declared_sizes, context)
  validate_modular(data["modular_data"], declared_sizes, context)
  validate_candidate_dependence(data["ground_state_degeneracy"], context, "ground-space-series-v1")
  validate_candidate_dependence(data["modular_data"], context, "modular-data-series-v1")
  for row in data["ground_state_degeneracy"]["per_size"]
    haskey(row, "candidate_manifolds") || continue
    modular_row = only(record for record in data["modular_data"]["per_size"] if record["size_id"] == row["size_id"])
    for candidate in row["candidate_manifolds"]
      branch = only(b for b in modular_row["candidate_manifold_results"] if b["candidate_id"] == candidate["candidate_id"])
      completed = any(key -> branch[key]["evaluation_state"] == "COMPLETED", ("s", "t", "fusion"))
      expected_state = completed ? "COMPLETED" : branch["s"]["evaluation_state"]
      expected_reason = completed ? "CALCULATION_COMPLETED" : branch["s"]["reason_code"]
      get(candidate, "follow_up_evaluation_state", nothing) == expected_state &&
        get(candidate, "follow_up_reason_code", nothing) == expected_reason ||
        error("Ground follow-up execution metadata differs from its candidate Modular branch.")
    end
  end
  gate_source = get(data["source_selection_policy"]["validation_gate"], "source", nothing)
  gate_source === nothing || resolve_reference(context, gate_source, "Validation-gate source")
  return true
end

end
