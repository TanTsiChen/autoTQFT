module CandidateSummaryCLITests

using Test, SHA, JSON3, LinearAlgebra
using ..LatticeNumericsHarness

module Validator
include(normpath(joinpath(@__DIR__, "..", "..", "..", "tools", "validate_artifact.jl")))
end

const ROOT = normpath(joinpath(@__DIR__, "..", "..", "..", ".."))
const TOOLS = joinpath(ROOT, "lattice_numerics", "tools")
const RUN = "lattice_numerics/work/anonymous/ed/anonymous-run"
const SNAPSHOT = repeat("a", 64)

function metadata(id)
  Dict{String,Any}("artifact_id"=>id, "run_id"=>"anonymous-run", "method"=>"ed",
    "model_snapshot_sha256"=>SNAPSHOT,
    "producer"=>Dict("kind"=>"workflow", "component_id"=>"anonymous-spectrum", "component_version"=>"1"),
    "implementation"=>Dict("implementation_id"=>"anonymous-diagonalization", "version"=>"1",
      "source_sha256"=>repeat("b",64), "registry_status"=>"experimental"),
    "environment"=>Dict("environment_id"=>"diagnostics",
      "declaration_path"=>"lattice_numerics/environments/diagnostics/Project.toml"),
    "numerical_controls"=>Any[], "limitations"=>String[], "payloads"=>Any[])
end

artifact(type, id, data; parents=Any[], status="COMPLETED") = merge(metadata(id),
  Dict("schema_version"=>type, "artifact_type"=>type, "status"=>status,
    "parent_artifacts"=>parents, "data"=>data))

function save_json(path, value)
  mkpath(dirname(path))
  write(path, JSON3.write(value) * "\n")
  return bytes2hex(sha256(read(path)))
end

function seal(root, document; kwargs...)
  relative = "$(RUN)/outputs/$(document["artifact_id"]).json"
  digest = save_json(joinpath(root, relative), document)
  return merge(Dict{String,Any}("artifact"=>document, "path"=>relative, "sha256"=>digest),
    Dict{String,Any}(String(key)=>value for (key,value) in kwargs))
end

reference(binding) = Dict("artifact_type"=>binding["artifact"]["artifact_type"],
  "artifact_id"=>binding["artifact"]["artifact_id"], "path"=>binding["path"], "sha256"=>binding["sha256"])

matrix_record(matrix) = Dict("real"=>[Float64.(real.(matrix[row,:])) for row in axes(matrix,1)],
  "imag"=>[Float64.(imag.(matrix[row,:])) for row in axes(matrix,1)])

function mes_document(ground, cut, matrix)
  q = ground["artifact"]["data"]["dimension"]
  restarts = [Dict("restart_index"=>column-1, "column_search_index"=>column-1,
    "sorted_column_index"=>column-1, "seed_kind"=>"projected_coefficient_basis", "seed_index"=>column-1,
    "initial_purity"=>1.0, "final_purity"=>1.0, "iterations"=>0, "accepted_steps"=>0,
    "termination_reason"=>"stationary_toy_basis", "gradient_norm"=>0.0, "converged"=>true,
    "final_objective_change"=>0.0, "phase_fixed_coefficients"=>Float64.(real.(matrix[:,column])),
    "reproduction_coefficient_error"=>0.0, "reproduction_purity_error"=>0.0) for column in 1:q]
  artifact("mes-basis-v1", "mes.$cut", Dict("cut_artifact_id"=>"cut.$cut", "dimension"=>q,
    "coefficient_matrix"=>matrix_record(matrix), "purities"=>ones(q), "entropies"=>zeros(q),
    "phase_fixing_indices"=>collect(0:q-1), "restart_policy"=>"deterministic_mes_multistart_v1",
    "restart_count"=>q, "selected_restarts"=>collect(0:q-1), "restart_records"=>restarts,
    "all_columns_converged"=>true, "maximum_mutual_overlap"=>0.0); parents=[reference(ground)])
end

function candidate_request(root)
  method = Dict("method_family_id"=>"full_diagonalization", "display_name"=>"full diagonalization",
    "representation"=>"common occupation basis", "verified_symmetries_used"=>String[],
    "implementation_id"=>"anonymous-diagonalization", "environment_id"=>"diagnostics")
  spectrum = artifact("low-energy-spectrum-v1", "spectrum.anonymous", Dict(
    "energies"=>[0.0,0.001,0.02,1.0], "residuals"=>fill(1e-12,4),
    "state_mappings"=>[Dict("sorted_index"=>i,"discovery_index"=>i) for i in 0:3],
    "coverage_status"=>"LOW_ENERGY_COVERED", "next_state_evidence"=>"four independently checked toy states"))
  spectrum["numerical_controls"] = [
    Dict("name"=>"size_id", "semantic_role"=>"physical_scope", "value"=>"size-anonymous"),
    Dict("name"=>"execution_method", "semantic_role"=>"lossless_transform", "value"=>method),
    Dict("name"=>"low_energy_coverage", "semantic_role"=>"physical_scope", "value"=>Dict(
      "enumerated_sectors"=>["full"], "expected_sectors"=>["full"], "global_guard_passed"=>true,
      "requested_state_count"=>4, "converged_state_count"=>4))]
  source = seal(root, spectrum)
  data = enumerate_low_energy_manifolds(spectrum; size_id="size-anonymous", maximum_dimension=3, execution_method=method)
  candidates = seal(root, candidate_set_envelope(data; metadata=metadata("candidates.anonymous"),
    parent_artifacts=[reference(source)]); size_id="size-anonymous", L1=2, L2=2, N_sites=4,
    size_metric_value=2.0, shape_family_id="square")
  grounds = [seal(root,g) for g in materialize_candidate_ground_spaces(candidates["artifact"];
    metadata=metadata("unused"), parent_artifacts=[reference(candidates),reference(source)])]
  q2 = only(g for g in grounds if g["artifact"]["data"]["dimension"]==2)
  hadamard = [1.0 1.0; 1.0 -1.0] / sqrt(2)
  left = seal(root,mes_document(q2,"a",Matrix{Float64}(I,2,2)))
  right = seal(root,mes_document(q2,"b",hadamard))
  s = seal(root,artifact("modular-s-v1","modular-s.anonymous",Dict(
    "construction_kind"=>"two_mes_bases", "raw_overlaps"=>[matrix_record(hadamard)],
    "result_matrix"=>matrix_record(hadamard), "singular_values"=>[1.0,1.0],
    "gauge_record"=>Dict("convention"=>"fixed toy basis"), "quality_status"=>"PASS");
    parents=[reference(left),reference(right)]); size_id="size-anonymous")
  checks = Any[Dict("check_id"=>"scientific-parent-closure", "status"=>"PASS")]
  for candidate in data["candidates"], observable in ("s","t","fusion")
    available = candidate["dimension"]==2 && observable=="s"
    pending = candidate["dimension"]==3 && observable=="s"
    push!(checks,Dict("check_id"=>"candidate_follow_up_state_v1", "status"=>"PASS", "observed"=>Dict(
      "size_id"=>"size-anonymous", "candidate_id"=>candidate["candidate_id"],
      "dimension"=>candidate["dimension"], "observable"=>observable,
      "evaluation_state"=>available ? "COMPLETED" : pending ? "NOT_RUN" : "NOT_REQUESTED",
      "result_state"=>available ? "AVAILABLE" : "UNRESOLVED",
      "reason_code"=>available ? "RESULT_REPORTED" : pending ? "RESOURCE_LIMIT" : "NOT_REQUESTED")))
  end
  scientific = [candidates;grounds;source;left;right;s]
  validation = seal(root,artifact("validation-report-v1","validation.anonymous",Dict(
    "outcome"=>"PASS", "cross_file_checks_passed"=>true, "checks"=>checks);
    parents=reference.(scientific),status="PASS"))
  validation["artifact"]["producer"]["kind"]="validator"
  validation=seal(root,validation["artifact"])
  request = Dict{String,Any}("summary_metadata"=>Dict("summary_id"=>"summary.anonymous",
      "model_id"=>"anonymous", "model_snapshot_sha256"=>SNAPSHOT,
      "run_or_campaign_ids"=>["anonymous-run"], "system_sizes"=>["size-anonymous"]),
    "envelope"=>Dict("artifact_id"=>"summary.anonymous", "run_id"=>"anonymous-run", "method"=>"ed"),
    "candidate_manifold_sets"=>[candidates], "candidate_ground_spaces"=>grounds,
    "modular_s"=>[s], "candidate_lineage_artifacts"=>[source,left,right], "evidence_validation"=>validation)
  return (; request, source, candidates, grounds, left, right, s, validation)
end

function candidate_report_scenario(root; state_updates = Dict(), s_quality = nothing)
  fixture = candidate_request(root)
  request = deepcopy(fixture.request)
  validation = deepcopy(fixture.validation["artifact"])
  if s_quality !== nothing
    s_document = deepcopy(fixture.s["artifact"])
    s_document["data"]["quality_status"] = String(s_quality)
    s_binding = seal(root, s_document; size_id = "size-anonymous")
    request["modular_s"] = [s_binding]
    validation["parent_artifacts"] = [
      parent["artifact_id"] == s_document["artifact_id"] ? reference(s_binding) : parent
      for parent in validation["parent_artifacts"]
    ]
  end
  for ((candidate_id, observable), state) in state_updates
    matches = [check for check in validation["data"]["checks"]
      if get(check, "check_id", "") == "candidate_follow_up_state_v1" &&
        get(check["observed"], "candidate_id", "") == candidate_id &&
        get(check["observed"], "observable", "") == observable]
    length(matches) == 1 || error("Scenario state does not select exactly one candidate observable.")
    observed = only(matches)["observed"]
    observed["evaluation_state"], observed["result_state"], observed["reason_code"] = state
  end
  request["evidence_validation"] = seal(root, validation)
  return request
end

function cli(tool, arguments)
  active = Base.active_project()
  project = active===nothing ? String[] : ["--project=$(dirname(active))"]
  command = Cmd(vcat(String.(Base.julia_cmd().exec),project,["--startup-file=no",joinpath(TOOLS,tool)],arguments))
  output,error_output = IOBuffer(),IOBuffer()
  process = run(pipeline(ignorestatus(command);stdout=output,stderr=error_output))
  return (exitcode=Int(process.exitcode),stdout=String(take!(output)),stderr=String(take!(error_output)))
end

@testset "Candidate summary CLI follows sealed MES parents and state evidence" begin
  mktempdir() do root
    artifacts = "lattice_numerics/library/common/artifacts"
    mkpath(joinpath(root,artifacts))
    cp(joinpath(ROOT,artifacts,"schemas"),joinpath(root,artifacts,"schemas"))
    cp(joinpath(ROOT,artifacts,"artifact-types.toml"),joinpath(root,artifacts,"artifact-types.toml"))
    f = candidate_request(root)
    request_path = joinpath(root,"request.json")
    summary_relative = "$(RUN)/outputs/summary/numerical_validation_summary.json"
    summary_path = joinpath(root,summary_relative)
    assemble(request=f.request) = begin
      save_json(request_path,request)
      cli("assemble_numerical_validation_summary.jl",[request_path,summary_path])
    end
    function render(summary)
      markdown_relative = "$(RUN)/outputs/summary/numerical_validation_summary.md"
      markdown_path = joinpath(root,markdown_relative)
      render_request = Dict("summary"=>summary,"source_summary_file"=>summary_path,
        "source_summary_path"=>summary_relative,"source_summary_sha256"=>bytes2hex(sha256(read(summary_path))),
        "output_markdown_path"=>markdown_relative)
      render_path = joinpath(root,"render.json")
      save_json(render_path,render_request)
      rendered=cli("render_numerical_validation_summary.jl",[render_path,markdown_path])
      @test rendered.exitcode==0
      rendered.exitcode==0 || error(rendered.stderr)
      return read(markdown_path,String)
    end
    function complete_markdown(request)
      result = assemble(request)
      @test result.exitcode == 0
      result.exitcode == 0 || error(result.stderr)
      summary = JSON3.read(read(summary_path,String),Dict{String,Any})
      @test summary["data"]["generation_status"] == "COMPLETE"
      markdown = render(summary)
      @test startswith(markdown, "# Numerical Results Summary\n")
      @test occursin(
        "Report status: Complete; calculation availability and quality are reported below.",
        markdown,
      )
      @test !occursin("All requested results are available", markdown)
      return summary, markdown
    end
    result = assemble()
    @test result.exitcode==0
    result.exitcode==0 || error(result.stderr)
    summary = JSON3.read(read(summary_path,String),Dict{String,Any})
    rows = only(summary["data"]["modular_data"]["per_size"])["candidate_manifold_results"]
    @test [row["dimension"] for row in rows]==[2,3]
    @test rows[1]["s"]["evaluation_state"]=="COMPLETED"
    @test rows[1]["s"]["result_state"]=="AVAILABLE"
    @test rows[2]["s"]["reason_code"]=="RESOURCE_LIMIT"
    @test rows[2]["s"]["representative_matrix"]===nothing
    @test all(p["artifact_type"]=="mes-basis-v1" for p in f.s["artifact"]["parent_artifacts"])
    @test Validator.validate_numerical_summary_artifact(summary,root)
    @test Validator.validate_direct_parent_schemas(summary,root)

    markdown=render(summary)
    @test occursin("| 2 × 2 | q = 2 |",markdown)
    @test occursin("not run: resource limit",markdown)
    @test summary["data"]["generation_status"] == "COMPLETE"
    @test occursin(
      "Report status: Complete; calculation availability and quality are reported below.",
      markdown,
    )
    @test !occursin("All requested results are available",markdown)
    @test occursin("Several candidate manifolds remain", markdown)

    # Full file-backed reports preserve complete accounting without converting
    # result availability, execution, or quality into a headline success claim.
    all_available = candidate_report_scenario(root; state_updates = Dict(
      ("size-anonymous.q3", "s") => ("NOT_REQUESTED", "UNRESOLVED", "NOT_REQUESTED"),
    ))
    _, all_available_markdown = complete_markdown(all_available)
    @test occursin("calculated and accepted", all_available_markdown)
    @test occursin("Several candidate manifolds remain", all_available_markdown)

    execution_failed = candidate_report_scenario(root; state_updates = Dict(
      ("size-anonymous.q3", "s") => ("FAILED", "UNRESOLVED", "IMPLEMENTATION_FAILURE"),
    ))
    _, failed_markdown = complete_markdown(execution_failed)
    @test occursin("started; failed before completion", failed_markdown)
    @test occursin("calculation started but stopped before completion", failed_markdown)

    quality_failed = candidate_report_scenario(root;
      s_quality = "OUTPUT_INVALID",
      state_updates = Dict(
        ("size-anonymous.q2", "s") =>
          ("COMPLETED", "QUALITY_CHECK_FAILED", "QUALITY_CHECK_FAILED"),
        ("size-anonymous.q3", "s") =>
          ("NOT_REQUESTED", "UNRESOLVED", "NOT_REQUESTED"),
      ),
    )
    _, quality_markdown = complete_markdown(quality_failed)
    @test occursin("calculated; quality checks failed", quality_markdown)

    # Restore the original sealed fixture before adverse provenance mutations.
    f = candidate_request(root)
    result = assemble()
    @test result.exitcode == 0
    result.exitcode == 0 || error(result.stderr)
    summary = JSON3.read(read(summary_path,String),Dict{String,Any})

    changed=deepcopy(f.request)
    changed["modular_s"][1]["candidate_id"]="size-anonymous.q3"
    @test assemble(changed).exitcode==1
    altered=deepcopy(summary)
    altered["data"]["modular_data"]["per_size"][1]["candidate_manifold_results"][2]["s"]["reason_code"]="NOT_REQUESTED"
    @test_throws ErrorException Validator.validate_numerical_summary_artifact(altered,root)
    altered=deepcopy(summary)
    altered["data"]["modular_data"]["per_size"][1]["candidate_manifold_results"][2]["s"]["state_source"]["source_locator"]="/data/checks/1/observed"
    @test_throws ErrorException Validator.validate_numerical_summary_artifact(altered,root)

    # A changed sealed decision file must invalidate both the request and old summary.
    validation_path=joinpath(root,f.validation["path"])
    original=read(validation_path)
    changed_validation=deepcopy(f.validation["artifact"])
    changed_validation["data"]["checks"][5]["observed"]["reason_code"]="NOT_REQUESTED"
    save_json(validation_path,changed_validation)
    @test assemble().exitcode==1
    @test_throws ErrorException Validator.validate_numerical_summary_artifact(summary,root)
    write(validation_path,original)
    changed=deepcopy(f.request)
    changed["evidence_validation"]["sha256"]=repeat("0",64)
    @test assemble(changed).exitcode==1

    # Reseal a valid q3 MES and all affected references: only branch identity is wrong.
    q3=only(g for g in f.grounds if g["artifact"]["data"]["dimension"]==3)
    mixed=seal(root,mes_document(q3,"b",Matrix{Float64}(I,3,3)))
    mixed_s=deepcopy(f.s["artifact"])
    mixed_s["parent_artifacts"]=[reference(f.left),reference(mixed)]
    mixed_s=seal(root,mixed_s;size_id="size-anonymous")
    changed=deepcopy(f.request)
    changed["candidate_lineage_artifacts"]=[f.source,f.left,mixed]
    changed["modular_s"]=[mixed_s]
    validation=deepcopy(f.validation["artifact"])
    validation["parent_artifacts"]=reference.([f.candidates;f.grounds;f.source;f.left;mixed;mixed_s])
    changed["evidence_validation"]=seal(root,validation)
    @test assemble(changed).exitcode==1
  end
end

end
