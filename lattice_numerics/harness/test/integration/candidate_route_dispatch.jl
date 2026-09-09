module CandidateRouteDispatchTests

using Test, TOML, SHA, JSON3, LinearAlgebra
using ..LatticeNumericsHarness

module Validator
include(normpath(joinpath(@__DIR__, "..", "..", "..", "tools", "validate_artifact.jl")))
end

const ROOT = normpath(joinpath(@__DIR__, "..", "..", "..", ".."))
const RUN_ROOT = "lattice_numerics/work/anonymous/ed/route-dispatch"
const SNAPSHOT = repeat("a", 64)

function metadata(id)
  Dict{String,Any}("artifact_id"=>id, "run_id"=>"route-dispatch", "method"=>"ed",
    "model_snapshot_sha256"=>SNAPSHOT,
    "producer"=>Dict("kind"=>"workflow", "component_id"=>"candidate-route-dispatch", "component_version"=>"1"),
    "implementation"=>Dict("implementation_id"=>"anonymous-diagonalization", "version"=>"1",
      "source_sha256"=>repeat("b",64), "registry_status"=>"experimental"),
    "environment"=>Dict("environment_id"=>"diagnostics",
      "declaration_path"=>"lattice_numerics/environments/diagnostics/Project.toml"),
    "numerical_controls"=>Any[], "limitations"=>String[], "payloads"=>Any[])
end

artifact(type,id,data;parents=Any[],status="COMPLETED")=merge(metadata(id),Dict(
  "schema_version"=>type,"artifact_type"=>type,"status"=>status,"parent_artifacts"=>parents,"data"=>data))

function seal(root,document)
  relative="$(RUN_ROOT)/outputs/$(document["artifact_id"]).json"
  path=joinpath(root,relative)
  mkpath(dirname(path))
  write(path,JSON3.write(document)*"\n")
  return Dict{String,Any}("artifact_type"=>document["artifact_type"],"artifact_id"=>document["artifact_id"],
    "path"=>relative,"sha256"=>bytes2hex(sha256(read(path))))
end

matrix(q)=Dict("real"=>[Float64[i==j for j in 1:q] for i in 1:q],"imag"=>[zeros(q) for _ in 1:q])

function source_candidate_ground(root)
  method=Dict("method_family_id"=>"full_diagonalization","display_name"=>"full diagonalization",
    "representation"=>"common occupation basis","verified_symmetries_used"=>String[],
    "implementation_id"=>"anonymous-diagonalization","environment_id"=>"diagnostics")
  spectrum=artifact("low-energy-spectrum-v1","spectrum.route",Dict(
    "energies"=>[0.0,0.001,0.02,0.03],"residuals"=>fill(1e-12,4),
    "state_mappings"=>[Dict("sorted_index"=>i,"discovery_index"=>i) for i in 0:3],
    "coverage_status"=>"LOW_ENERGY_COVERED","next_state_evidence"=>"four converged toy states"))
  spectrum["numerical_controls"]=[
    Dict("name"=>"size_id","semantic_role"=>"physical_scope","value"=>"size-route"),
    Dict("name"=>"execution_method","semantic_role"=>"lossless_transform","value"=>method),
    Dict("name"=>"low_energy_coverage","semantic_role"=>"physical_scope","value"=>Dict(
      "enumerated_sectors"=>["full"],"expected_sectors"=>["full"],"global_guard_passed"=>true,
      "requested_state_count"=>4,"converged_state_count"=>4))]
  spectrum_ref=seal(root,spectrum)
  data=enumerate_low_energy_manifolds(spectrum;size_id="size-route",maximum_dimension=3,execution_method=method)
  @assert count(c->c["follow_up_status"]=="ELIGIBLE",data["candidates"])==1
  candidates=candidate_set_envelope(data;metadata=metadata("candidates.route"),parent_artifacts=[spectrum_ref])
  candidates_ref=seal(root,candidates)
  ground=only(materialize_candidate_ground_spaces(candidates;metadata=metadata("unused"),
    parent_artifacts=[candidates_ref,spectrum_ref]))
  ground_ref=seal(root,ground)
  return (;spectrum,spectrum_ref,candidates,candidates_ref,ground,ground_ref)
end

function series_document(f)
  fake(type,id)=Dict("artifact_type"=>type,"artifact_id"=>id,
    "path"=>"$(RUN_ROOT)/outputs/$id.json","sha256"=>repeat("c",64))
  campaign=fake("ed-size-campaign-v1","campaign.route")
  symmetry=fake("symmetry-fingerprint-v1","symmetry.route")
  parents=[campaign,f.spectrum_ref,f.ground_ref,symmetry]
  document=artifact("ground-space-series-v1","ground-series.route",Dict(
    "candidate_manifold_dimension"=>2,"candidate_ground_space_artifact_ids"=>[f.ground["artifact_id"]],
    "size_points"=>[Dict("size_id"=>"size-route","low_energy_spectrum_artifact_id"=>f.spectrum["artifact_id"],
      "ground_space_artifact_id"=>f.ground["artifact_id"],"symmetry_fingerprint_artifact_id"=>"symmetry.route",
      "L1"=>2,"L2"=>2,"N_sites"=>4,"size_metric_value"=>2.0,"shape_family_id"=>"square",
      "commensurability_class"=>"generic")],"candidate_dimensions"=>[2],"selected_dimension"=>2,
    "dimension_consistency"=>"EXACT_ACROSS_SIZES","commensurability_analysis"=>Dict(
      "status"=>"NOT_APPLICABLE","tested_variables"=>String[],"selected_period"=>nothing,
      "supporting_size_ids"=>String[],"competing_periods"=>Int[],"derivation"=>"single toy size"),
    "sector_correspondence"=>Any[],"per_size_metrics"=>[Dict("size_id"=>"size-route",
      "candidate_dimension"=>2,"spectrum_state_count"=>4,"multiplet_width"=>0.001,
      "edge_excitation_gap"=>0.019,"ground_to_excited_gap"=>0.02,"width_to_gap_ratio"=>0.001/0.019,
      "multiplet_width_upper"=>0.001+2e-12,"edge_excitation_gap_lower"=>0.019-2e-12,
      "width_to_gap_ratio_upper"=>(0.001+2e-12)/(0.019-2e-12),"excluded_state_evidence"=>true,
      "sector_coverage_status"=>"LOW_ENERGY_COVERED")],"finite_size_scaling_artifact_id"=>nothing,
    "outcome"=>"STABLE","evidence_grade"=>"INCONCLUSIVE");parents)
  return document
end

function route_document(route,series_ref; action_status="PASS",power_error=0.0,leakage=1e-12,
    selected_homology=[[1,1],[0,1]])
  fake(type,id)=Dict("artifact_type"=>type,"artifact_id"=>id,
    "path"=>"$(RUN_ROOT)/outputs/$id.json","sha256"=>repeat("d",64))
  parents=[fake("model-snapshot-v1","model.route"),fake("lattice-mapping-v1","lattice.route"),series_ref]
  mapping_route=route=="MAPPING_CLASS_WITHOUT_MES"
  homology=[[1,1],[0,1]]
  action=mapping_route ? [Dict("action_id"=>"dehn_twist","order"=>1,"angle_metadata_radians"=>nothing,
    "exact_site_permutation"=>true,"local_dof_compatible"=>true,"boundary_compatible"=>true,
    "power_identity_error"=>power_error,"power_identity_tolerance"=>1e-10,
    "coefficient_invariance_error"=>0.0,"coefficient_invariance_tolerance"=>1e-10,
    "cut_mapping_status"=>"NOT_REQUIRED","mes_alignment_status"=>"NOT_REQUIRED","homology_matrix"=>homology,
    "determinant"=>1,"orientation"=>"preserving","subspace_leakage"=>leakage,
    "subspace_leakage_tolerance"=>1e-8,"status"=>action_status)] : Any[]
  outputs=mapping_route ? ["mapping-class-operator-v1","modular-t-v1","validation-report-v1"] :
    ["modular-s-v1","validation-report-v1"]
  data=Dict{String,Any}("route"=>route,"finite_cluster_symmetry_status"=>mapping_route ? "EXACT" : "UNAVAILABLE",
    "candidate_microscopic_actions"=>action,"selected_action_id"=>mapping_route ? "dehn_twist" : nothing,
    "selected_homology_matrix"=>mapping_route ? selected_homology : nothing,
    "active_or_passive_convention"=>mapping_route ? "active" : "unresolved",
    "bra_cut"=>mapping_route ? nothing : "cut-a","ket_cut"=>mapping_route ? nothing : "cut-b",
    "cut_artifact_ids"=>mapping_route ? String[] : ["cut-a","cut-b"],
    "modular_word"=>mapping_route ? "T" : "S","modular_word_matrix"=>mapping_route ? homology : [[0,-1],[1,0]],
    "required_parent_artifacts"=>[Dict("artifact_type"=>p["artifact_type"],"artifact_id"=>p["artifact_id"],
      "sha256"=>p["sha256"]) for p in parents],"expected_outputs"=>outputs,
    "missing_requirements"=>String[],"outcome"=>"SELECTED")
  return artifact("modular-route-v1","route.$(lowercase(route))",data;parents)
end

function trusted_resolver(root)
  schemas=Validator.registered_artifact_schema_paths(ROOT)
  function resolve(reference)
    relative=String(reference["path"])
    isabspath(relative) && error("absolute source path")
    path=normpath(joinpath(root,relative))
    startswith(path,normpath(root)*Base.Filesystem.path_separator) || error("source escaped fake repository")
    bytes=read(path)
    bytes2hex(sha256(bytes))==reference["sha256"] || error("source hash mismatch")
    document=JSON3.read(String(bytes),Dict{String,Any})
    document["artifact_type"]==reference["artifact_type"] && document["artifact_id"]==reference["artifact_id"] ||
      error("typed source identity mismatch")
    Validator.validate_registered_schema(document,schemas[document["artifact_type"]])
    Validator.validate_artifact_semantics(document;repository_root=root)
    return document
  end
  return resolve
end

@testset "Manifest candidate route dispatch preserves route-specific geometry gates" begin
  mktempdir() do root
    f=source_candidate_ground(root)
    series=series_document(f);series_ref=seal(root,series)
    resolve=trusted_resolver(root)
    manifest=TOML.parsefile(joinpath(ROOT,"lattice_numerics/library/ed/workflows/topological_order_diagnosis/manifest.toml"))
    route_group=only(group for group in manifest["route_groups"] if group["route_group_id"]=="modular_calculation")
    @test route_group["branch_execution_function"]=="execute_candidate_branches"
    dispatch=getfield(LatticeNumericsHarness,Symbol(route_group["branch_execution_function"]))
    key=f.ground["artifact_id"]
    capabilities=(candidate,ground)->Dict("common_basis_eigenvectors"=>true,"valid_cut"=>false,"resources_available"=>true)

    mapping=route_document("MAPPING_CLASS_WITHOUT_MES",series_ref);mapping_ref=seal(root,mapping)
    called=String[]
    rows=dispatch(f.candidates,[f.ground],(iteration,ground,branch)->begin
      push!(called,branch["route_value"])
      Dict("result_state"=>"UNRESOLVED","reason_code"=>"SCIENTIFIC_OUTPUT_REQUIRES_VALIDATION")
    end;capabilities,route_group,selected_routes=Dict(key=>mapping_ref),validated_route_resolver=resolve)
    @test called==["MAPPING_CLASS_WITHOUT_MES"]
    @test only(rows)["evaluation_state"]=="COMPLETED"
    @test only(rows)["result_state"]=="UNRESOLVED"

    pass_route=deepcopy(mapping)
    pass_route["artifact_id"]="route.mapping-class-pass"
    pass_route["status"]="PASS"
    pass_route_ref=seal(root,pass_route)
    empty!(called)
    rows=dispatch(f.candidates,[f.ground],(iteration,ground,branch)->begin
      push!(called,branch["route_value"])
      Dict("result_state"=>"UNRESOLVED","reason_code"=>"SCIENTIFIC_OUTPUT_REQUIRES_VALIDATION")
    end;capabilities,route_group,selected_routes=Dict(key=>pass_route_ref),validated_route_resolver=resolve)
    @test called==["MAPPING_CLASS_WITHOUT_MES"]
    @test only(rows)["evaluation_state"]=="COMPLETED"

    cut=route_document("TWO_CUT_MODULAR_S",series_ref);cut_ref=seal(root,cut)
    empty!(called)
    rows=dispatch(f.candidates,[f.ground],(args...)->push!(called,"called");capabilities,route_group,
      selected_routes=Dict(key=>cut_ref),validated_route_resolver=resolve)
    @test isempty(called)
    @test only(rows)["evaluation_state"]=="NOT_RUN"
    @test only(rows)["reason_code"]=="CUT_GEOMETRY_NOT_AVAILABLE"

    # Invalid microscopic actions are rejected by the authenticated route resolver before dispatch.
    mutations=[("status",(;action_status="FAILED")),("power",(;power_error=1e-3)),
      ("leakage",(;leakage=1e-3)),("homology",(;selected_homology=[[1,0],[0,1]]))]
    for (label,kwargs) in mutations
      bad=route_document("MAPPING_CLASS_WITHOUT_MES",series_ref;kwargs...)
      bad["artifact_id"]="route.bad-$label"
      bad_ref=seal(root,bad)
      empty!(called)
      @test_throws Exception dispatch(f.candidates,[f.ground],(args...)->push!(called,"called");capabilities,
        route_group,selected_routes=Dict(key=>bad_ref),validated_route_resolver=resolve)
      @test isempty(called)
    end

    absent=deepcopy(route_group);delete!(only(b for b in absent["branches"] if
      b["route_value"]=="MAPPING_CLASS_WITHOUT_MES"),"requires_spatial_cut")
    @test_throws Exception dispatch(f.candidates,[f.ground],(args...)->nothing;capabilities,route_group=absent,
      selected_routes=Dict(key=>mapping_ref),validated_route_resolver=resolve)
    mixed_series=deepcopy(series);mixed_series["data"]["candidate_manifold_dimension"]=3
    mixed_series["data"]["candidate_dimensions"]=[3];mixed_series["data"]["selected_dimension"]=3
    mixed_series["data"]["per_size_metrics"][1]["candidate_dimension"]=3
    mixed_series["artifact_id"]="ground-series.mixed";mixed_ref=seal(root,mixed_series)
    mixed_route=route_document("MAPPING_CLASS_WITHOUT_MES",mixed_ref);mixed_route["artifact_id"]="route.mixed"
    mixed_route_ref=seal(root,mixed_route)
    @test_throws ArgumentError dispatch(f.candidates,[f.ground],(args...)->nothing;capabilities,route_group,
      selected_routes=Dict(key=>mixed_route_ref),validated_route_resolver=resolve)

    # Callback entry is only dispatch. A T claim still needs the validated action/route/ground lineage.
    action=artifact("mapping-class-operator-v1","action.route",Dict("realization_kind"=>"microscopic_operator",
      "homology_matrix"=>[[1,1],[0,1]],"subspace_matrix"=>matrix(2),"geometry_validation"=>"PASS",
      "subspace_leakage"=>1e-12);parents=[f.ground_ref])
    push!(action["numerical_controls"],Dict("name"=>"subspace_leakage_tolerance",
      "semantic_role"=>"search_control","value"=>1e-8))
    action_ref=seal(root,action)
    t=artifact("modular-t-v1","modular-t.route",Dict("outcome"=>"UNIQUELY_IDENTIFIED",
      "admissible_candidates"=>[Dict("candidate_id"=>"t.route","matrix"=>matrix(2),
        "vacuum_label_status"=>"IDENTIFIED")],"evidence"=>["validated microscopic mapping-class action"],
      "missing_evidence"=>String[],"common_phase_status"=>"IDENTIFIED");
      parents=[f.ground_ref,action_ref,mapping_ref])
    t_ref=seal(root,t)
    @test resolve(t_ref)["artifact_id"]==t["artifact_id"]
    lineage=candidate_branch_lineage(t,resolve)
    @test lineage.ground_space_artifact_id==f.ground["artifact_id"]
    @test lineage.dimension==2
    bad_action=deepcopy(action);bad_action["data"]["subspace_leakage"]=1e-3
    bad_action["artifact_id"]="action.bad-leakage";bad_action_ref=seal(root,bad_action)
    bad_t=deepcopy(t);bad_t["artifact_id"]="modular-t.bad-leakage"
    bad_t["parent_artifacts"]=[f.ground_ref,bad_action_ref,mapping_ref]
    @test_throws ArgumentError candidate_branch_lineage(bad_t,resolve)
  end
end

end
