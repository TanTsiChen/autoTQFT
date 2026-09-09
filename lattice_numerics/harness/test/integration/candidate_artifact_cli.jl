module CandidateArtifactCLITests

using Test
using SHA
using JSON3
using ..LatticeNumericsHarness
using ..LowEnergyManifoldCandidateTests: fixture, metadata, method, mes

module Validator
include(normpath(joinpath(@__DIR__, "..", "..", "..", "tools", "validate_artifact.jl")))
end

const REPOSITORY_ROOT = normpath(joinpath(@__DIR__, "..", "..", "..", ".."))
const ARTIFACT_ROOT = "lattice_numerics/library/common/artifacts"

function save_parent(root, artifact)
  path = "lattice_numerics/work/anonymous/ed/anonymous-run/outputs/$(artifact["artifact_id"]).json"
  full = joinpath(root, split(path, '/')...)
  mkpath(dirname(full))
  write(full, JSON3.write(artifact) * "\n")
  return Dict{String, Any}(
    "artifact_type" => artifact["artifact_type"], "artifact_id" => artifact["artifact_id"],
    "path" => path, "sha256" => bytes2hex(sha256(read(full))),
  )
end

@testset "Candidate envelopes survive file-backed artifact validation" begin
  mktempdir() do root
    target = joinpath(root, ARTIFACT_ROOT)
    mkpath(target)
    cp(joinpath(REPOSITORY_ROOT, ARTIFACT_ROOT, "schemas"), joinpath(target, "schemas"))
    cp(joinpath(REPOSITORY_ROOT, ARTIFACT_ROOT, "artifact-types.toml"),
      joinpath(target, "artifact-types.toml"))
    for energies in ([0, 0.010565533, 0.569813943, 0.569813943 + 1e-12],
                     [0, 0.001, 0.02, 1.0], [0, 1, 2, 3])
      data = fixture(energies)
      spectrum_ref = save_parent(root, data.source)
      data.candidates["parent_artifacts"] = [spectrum_ref]
      set_ref = save_parent(root, data.candidates)
      for parent in (spectrum_ref, set_ref)
        @test Validator.run_validator(parent["path"]; repository_root = root) === nothing
      end
      for ground in data.grounds
        ground["parent_artifacts"] = [set_ref, spectrum_ref]
        ground_ref = save_parent(root, ground)
        @test Validator.run_validator(ground_ref["path"]; repository_root = root) === nothing
        changed = deepcopy(ground)
        changed["data"]["member_indices"][end] += 1
        save_parent(root, changed)
        @test_throws ArgumentError Validator.run_validator(ground_ref["path"]; repository_root = root)
        save_parent(root, ground)
      end
      changed = deepcopy(data.candidates)
      changed["data"]["exact_ground_eigenspace"]["multiplicity"] += 1
      save_parent(root, changed)
      @test_throws ArgumentError Validator.run_validator(set_ref["path"]; repository_root = root)
      save_parent(root, data.candidates)
      # A source edit without a new parent hash cannot be hidden by a valid child schema.
      changed_source = deepcopy(data.source)
      changed_source["data"]["energies"][end] += 0.1
      save_parent(root, changed_source)
      @test_throws ErrorException Validator.run_validator(set_ref["path"]; repository_root = root)
    end
  end
end

@testset "Candidate search and numerical resolution survive schema validation" begin
  mktempdir() do root
    target=joinpath(root,ARTIFACT_ROOT)
    mkpath(target)
    cp(joinpath(REPOSITORY_ROOT,ARTIFACT_ROOT,"schemas"),joinpath(target,"schemas"))
    cp(joinpath(REPOSITORY_ROOT,ARTIFACT_ROOT,"artifact-types.toml"),joinpath(target,"artifact-types.toml"))
    source=fixture([0,5e-11,1.,2.]).source
    source["data"]["residuals"][1:2]=[1e-9,1e-9]
    source_ref=save_parent(root,source)
    data=enumerate_low_energy_manifolds(source;size_id="size-anonymous",maximum_dimension=5,execution_method=method())
    candidates=candidate_set_envelope(data;metadata=metadata("candidate-resolution"),parent_artifacts=[source_ref])
    set_ref=save_parent(root,candidates)
    @test Validator.run_validator(set_ref["path"];repository_root=root)===nothing
    @test candidates["data"]["exact_ground_eigenspace"]["multiplicity"]===nothing
    @test candidates["data"]["outcome"]=="UNRESOLVED"
    @test candidates["data"]["candidates"][1]["follow_up_status"]=="ELIGIBLE"
    changed=deepcopy(candidates)
    changed["data"]["candidates"][1]["ground_space_artifact_id"]="ground.not-created"
    save_parent(root,changed)
    @test_throws ErrorException Validator.run_validator(set_ref["path"];repository_root=root)
    changed=deepcopy(candidates)
    changed["data"]["exact_ground_eigenspace"]["multiplicity"]=2
    save_parent(root,changed)
    @test_throws ArgumentError Validator.run_validator(set_ref["path"];repository_root=root)
    changed=deepcopy(candidates)
    changed["data"]["search_scope_complete"]=true
    changed["data"]["enumeration_complete"]=true
    save_parent(root,changed)
    @test_throws ArgumentError Validator.run_validator(set_ref["path"];repository_root=root)
  end
end

@testset "Candidate series rows preserve physical source assignments" begin
  mktempdir() do root
    source_refs, ground_refs, s_refs, t_refs = Any[], Any[], Any[], Any[]
    points, modular_points = Any[], Any[]
    matrix = Dict("real" => [[1.0, 0.0], [0.0, 1.0]], "imag" => [[0.0, 0.0], [0.0, 0.0]])
    for size_id in ("small", "large")
      source = fixture([0, 0.001, 0.1, 0.1 + 1e-12]).source
      source["artifact_id"] = "spectrum.$size_id"
      only(filter(c -> c["name"] == "size_id", source["numerical_controls"]))["value"] = size_id
      source_ref = save_parent(root, source)
      push!(source_refs, source_ref)
      data = enumerate_low_energy_manifolds(source; size_id, maximum_dimension = 3, execution_method = method())
      candidates = candidate_set_envelope(data; metadata = metadata("candidates.$size_id"), parent_artifacts = [source_ref])
      set_ref = save_parent(root, candidates)
      ground = only(materialize_candidate_ground_spaces(candidates; metadata = metadata("unused"), parent_artifacts = [set_ref, source_ref]))
      ground_ref = save_parent(root, ground)
      push!(ground_refs, ground_ref)
      push!(points, Dict("size_id" => size_id, "shape_family_id" => "same-shape",
        "ground_space_artifact_id" => ground["artifact_id"], "low_energy_spectrum_artifact_id" => source["artifact_id"]))
      left, right = mes(ground, "a"), mes(ground, "b")
      left["parent_artifacts"] = [ground_ref]
      right["parent_artifacts"] = [ground_ref]
      s = metadata("modular.$size_id")
      merge!(s, Dict("artifact_type" => "modular-s-v1", "parent_artifacts" => [save_parent(root, left), save_parent(root, right)],
        "data" => Dict("result_matrix" => matrix)))
      push!(s_refs, save_parent(root, s))
      action = metadata("action.$size_id")
      merge!(action, Dict("artifact_type" => "mapping-class-operator-v1", "status" => "COMPLETED", "parent_artifacts" => [ground_ref],
        "data" => Dict("geometry_validation" => "PASS", "realization_kind" => "dehn_twist", "homology_matrix" => [[1,1],[0,1]],
          "subspace_leakage" => 0.0, "subspace_matrix" => matrix)))
      push!(action["numerical_controls"], Dict("name" => "subspace_leakage_tolerance", "semantic_role" => "search_control", "value" => 1e-8))
      t = metadata("modular-t.$size_id")
      merge!(t, Dict("artifact_type" => "modular-t-v1", "parent_artifacts" => [ground_ref, save_parent(root, action)],
        "data" => Dict("admissible_candidates" => [Dict("candidate_id" => "t.$size_id", "matrix" => matrix)])))
      push!(t_refs, save_parent(root, t))
      push!(modular_points, Dict("size_id" => size_id, "shape_family_id" => "same-shape",
        "s_record_ids" => [s["artifact_id"]], "t_candidate_ids" => ["t.$size_id"]))
    end
    # These deliberately minimal envelopes exercise direct scientific closure,
    # independently of the existing schema and numerical-metric tests above.
    series = metadata("ground-series.same-q")
    merge!(series, Dict("artifact_type" => "ground-space-series-v1", "parent_artifacts" => vcat(source_refs, ground_refs),
      "data" => Dict("candidate_manifold_dimension" => 2, "candidate_ground_space_artifact_ids" => [p["artifact_id"] for p in ground_refs],
        "candidate_dimensions" => [2], "selected_dimension" => 2, "size_points" => points,
        "per_size_metrics" => [Dict("candidate_dimension" => 2) for _ in points])))
    @test Validator.validate_candidate_branch_closure(series, root)
    changed = deepcopy(series)
    changed["data"]["size_points"][1]["ground_space_artifact_id"], changed["data"]["size_points"][2]["ground_space_artifact_id"] =
      changed["data"]["size_points"][2]["ground_space_artifact_id"], changed["data"]["size_points"][1]["ground_space_artifact_id"]
    @test_throws ErrorException Validator.validate_candidate_branch_closure(changed, root)
    changed = deepcopy(series)
    changed["data"]["size_points"][1]["low_energy_spectrum_artifact_id"], changed["data"]["size_points"][2]["low_energy_spectrum_artifact_id"] =
      changed["data"]["size_points"][2]["low_energy_spectrum_artifact_id"], changed["data"]["size_points"][1]["low_energy_spectrum_artifact_id"]
    @test_throws ErrorException Validator.validate_candidate_branch_closure(changed, root)
    modular = metadata("modular-series.same-q")
    merge!(modular, Dict("artifact_type" => "modular-data-series-v1", "parent_artifacts" => vcat([save_parent(root, series)], s_refs, t_refs),
      "data" => Dict("candidate_manifold_dimension" => 2, "candidate_ground_space_artifact_ids" => [p["artifact_id"] for p in ground_refs],
        "per_size_records" => modular_points)))
    @test Validator.validate_candidate_branch_closure(modular, root)
    for field in ("s_record_ids", "t_candidate_ids")
      changed = deepcopy(modular)
      changed["data"]["per_size_records"][1][field], changed["data"]["per_size_records"][2][field] =
        changed["data"]["per_size_records"][2][field], changed["data"]["per_size_records"][1][field]
      @test_throws ErrorException Validator.validate_candidate_branch_closure(changed, root)
    end
  end
end

end
