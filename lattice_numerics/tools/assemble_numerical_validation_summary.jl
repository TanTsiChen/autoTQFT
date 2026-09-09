include(joinpath(@__DIR__, "diagnostic_cli_common.jl"))
using .DiagnosticCLICommon
using SHA
include(joinpath(@__DIR__, "validate_artifact.jl"))

const NUMERICAL_SUMMARY_SCHEMA = joinpath(
  @__DIR__, "..", "library", "common", "artifacts", "schemas",
  "numerical-validation-summary-v1.schema.json",
)

function summary_repository_root(output; artifact = nothing)
  output == "-" && return LatticeNumericsHarness.find_repository_root()
  current = dirname(abspath(output))
  while dirname(current) != current
    if basename(current) == "work" && basename(dirname(current)) == "lattice_numerics"
      root = dirname(dirname(current))
      relative = replace(relpath(abspath(output), root), '\\' => '/')
      matched = match(
        r"^lattice_numerics/work/[^/]+/(ed|dmrg)/([^/]+)/outputs/summary/numerical_validation_summary\.json$",
        relative,
      )
      matched === nothing && error(
        "Summary JSON output is outside the canonical run summary tree.",
      )
      if artifact !== nothing
        String(artifact["method"]) == String(matched.captures[1]) || error(
          "Summary method differs from its output run tree.",
        )
        String(artifact["run_id"]) == String(matched.captures[2]) || error(
          "Summary run ID differs from its output run tree.",
        )
      end
      return root
    end
    current = dirname(current)
  end
  error("Summary JSON output is outside lattice_numerics/work.")
end

function numerical_summary_main(args)
  require_arity(
    args, 1, 2,
    "assemble_numerical_validation_summary.jl request.json numerical_validation_summary.json";
    reason = "This command needs an input file and may also be given an output file.",
    example = "julia lattice_numerics/tools/assemble_numerical_validation_summary.jl request.json numerical_validation_summary.json",
  )
  request = read_json(args[1])
  haskey(request, "summary_metadata") || error("Request lacks summary_metadata.")
  envelope_metadata = Dict{String, Any}(
    String(key) => value for (key, value) in get(request, "envelope", Dict{String, Any}())
  )
  haskey(envelope_metadata, "implementation") &&
    error("The numerical-summary assembler implementation identity is tool-owned.")
  haskey(envelope_metadata, "producer") &&
    error("The numerical-summary assembler producer identity is tool-owned.")
  envelope_metadata["implementation"] = Dict{String, Any}(
    "implementation_id" => "numerical_validation_summary_assembler",
    "version" => "1",
    "source_sha256" => bytes2hex(sha256(read(@__FILE__))),
    "registry_status" => "experimental",
  )
  envelope_metadata["producer"] = Dict{String, Any}(
    "kind" => "workflow",
    "component_id" => "numerical_validation_summary_assembler",
    "component_version" => "1",
  )
  output = length(args) == 2 ? args[2] : "-"
  repository_root = summary_repository_root(output)
  artifact = LatticeNumericsHarness.assemble_numerical_validation_summary_artifact(
    request["summary_metadata"];
    ground_space_series = get(request, "ground_space_series", nothing),
    finite_size_scaling = get(request, "finite_size_scaling", nothing),
    modular_s = get(request, "modular_s", Any[]),
    modular_t = get(request, "modular_t", Any[]),
    fusion_rules = get(request, "fusion_rules", Any[]),
    modular_routes = get(request, "modular_routes", Any[]),
    modular_data_series = get(request, "modular_data_series", nothing),
    evidence_validation = get(request, "evidence_validation", nothing),
    candidate_manifold_sets = get(request, "candidate_manifold_sets", Any[]),
    candidate_ground_spaces = get(request, "candidate_ground_spaces", Any[]),
    ground_space_series_branches = get(request, "ground_space_series_branches", Any[]),
    modular_data_series_branches = get(request, "modular_data_series_branches", Any[]),
    finite_size_scaling_branches = get(request, "finite_size_scaling_branches", Any[]),
    candidate_lineage_artifacts = get(request, "candidate_lineage_artifacts", Any[]),
    repository_root = repository_root,
    envelope_metadata = envelope_metadata,
  )
  output == "-" || basename(abspath(output)) ==
    "numerical_validation_summary.json" || error(
      "Summary JSON output must use the canonical summary filename.",
    )
  validate_numerical_summary_artifact(
    artifact, summary_repository_root(output; artifact = artifact),
  )
  write_json_atomic(output, artifact)
  println(stderr, "The numerical summary was created.")
  println(stderr, "JSON: $(output == "-" ? "standard output" : output)")
end

if abspath(PROGRAM_FILE) == @__FILE__
  exit(run_cli(
    numerical_summary_main,
    ARGS;
    action = "create the numerical summary",
    next_step = "Check that the input files come from one calculation, then try again.",
  ))
end
