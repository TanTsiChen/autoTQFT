module LowEnergyManifoldCandidateTests
using Test
using LinearAlgebra
using SHA
import JSON3
using ..LatticeNumericsHarness.LowEnergyManifoldCandidates
using ..LatticeNumericsHarness: enumerate_mes_bases, MESCandidate, pair_cross_cut_branches,
    assemble_modular_data_series, assemble_candidate_modular_data_series, ReversibleGauge,
    compare_modular_t_sizes
const H = parentmodule(LowEnergyManifoldCandidates)
const snapshot=repeat("a",64)
function metadata(id)
    Dict{String,Any}("artifact_id"=>id,"run_id"=>"anonymous-run","model_snapshot_sha256"=>snapshot,
        "method"=>"ed","producer"=>Dict("kind"=>"workflow","component_id"=>"anonymous-spectrum","component_version"=>"1"),
        "implementation"=>Dict("implementation_id"=>"anonymous-diagonalization","version"=>"1","source_sha256"=>repeat("b",64),"registry_status"=>"experimental"),
        "environment"=>Dict("environment_id"=>"diagnostics","declaration_path"=>"lattice_numerics/environments/diagnostics/Project.toml"),
        "numerical_controls"=>Any[],"limitations"=>String[],"payloads"=>Any[])
end
function method()
    Dict{String,Any}("method_family_id"=>"full_diagonalization","display_name"=>"full diagonalization",
        "representation"=>"common occupation basis","verified_symmetries_used"=>["particle_number"],
        "implementation_id"=>"anonymous-diagonalization","environment_id"=>"diagnostics")
end
ref(a)=Dict{String,Any}("artifact_type"=>a["artifact_type"],"artifact_id"=>a["artifact_id"],
    "path"=>"lattice_numerics/work/anonymous/ed/anonymous-run/outputs/$(a["artifact_id"]).json","sha256"=>repeat("c",64))
function spectrum(energies;coverage="LOW_ENERGY_COVERED",converged=length(energies),bind_coverage=true)
    m=metadata("spectrum.anonymous")
    merge!(m,Dict("artifact_type"=>"low-energy-spectrum-v1","schema_version"=>"low-energy-spectrum-v1","status"=>"COMPLETED","parent_artifacts"=>Any[],
        "data"=>Dict{String,Any}("energies"=>Float64.(energies),"residuals"=>fill(1e-12,length(energies)),
            "state_mappings"=>[Dict("sorted_index"=>i,"discovery_index"=>i) for i in 0:length(energies)-1],"coverage_status"=>coverage,"next_state_evidence"=>"all stored states independently checked")))
    push!(m["numerical_controls"],Dict("name"=>"size_id","semantic_role"=>"physical_scope","value"=>"size-anonymous"))
    push!(m["numerical_controls"],Dict("name"=>"execution_method","semantic_role"=>"lossless_transform","value"=>method()))
    bind_coverage && push!(m["numerical_controls"],Dict("name"=>"low_energy_coverage","semantic_role"=>"physical_scope","value"=>Dict{String,Any}(
        "enumerated_sectors"=>["fixed-number"],"expected_sectors"=>["fixed-number"],"global_guard_passed"=>true,"requested_state_count"=>length(energies),"converged_state_count"=>converged)))
    m
end
function fixture(energies;maximum_dimension=max(2,length(energies)-1),kwargs...)
    source=spectrum(energies;kwargs...)
    data=enumerate_low_energy_manifolds(source;size_id="size-anonymous",maximum_dimension=maximum_dimension,execution_method=method())
    candidates=candidate_set_envelope(data;metadata=metadata("candidates.anonymous"),parent_artifacts=[ref(source)])
    grounds=materialize_candidate_ground_spaces(candidates;metadata=metadata("unused"),parent_artifacts=[ref(candidates),ref(source)])
    (source=source,candidates=candidates,grounds=grounds)
end
function mes(ground,cut)
    d=ground["data"]["dimension"]
    artifact=metadata("mes.$(ground["artifact_id"]).$cut")
    merge!(artifact,Dict("artifact_type"=>"mes-basis-v2","parent_artifacts"=>[ref(ground)],
        "data"=>Dict("ground_space_artifact_id"=>ground["artifact_id"],"dimension"=>d)))
    artifact
end
@testset "Anonymous low-energy prefix regression" begin
    f=fixture([0,0.010565533,0.569813943,0.569813943+1e-12])
    d=f.candidates["data"]
    @test d["exact_ground_eigenspace"]["multiplicity"]==1
    @test [c["dimension"] for c in d["candidates"]]==[2,3]
    @test d["candidates"][1]["width_to_gap_ratio"]≈0.018892378 atol=2e-9
    @test d["candidates"][1]["follow_up_status"]=="ELIGIBLE"
    @test d["candidates"][2]["follow_up_status"]=="UNRESOLVED"
    @test length(f.grounds)==1
    @test f.grounds[1]["data"]["dimension"]==2
    @test validate_candidate_set(f.candidates,f.source)
    @test validate_candidate_ground_space(only(f.grounds),f.candidates,f.source)
    calls=Tuple[]
    routes=execute_candidate_branches(f.candidates,f.grounds,(key,g)->(push!(calls,key);"calculated");
        capabilities=(c,g)->Dict("common_basis_eigenvectors"=>true,"valid_cut"=>true,"resources_available"=>true))
    @test length(calls)==1
    @test only(routes)["evaluation_state"]=="COMPLETED"
    replay=fixture([0,0.010565533,0.569813943,0.569813943+1e-12])
    @test H.Renderer.canonical_json(f.candidates)==H.Renderer.canonical_json(replay.candidates)
    @test !occursin("model_id",H.Renderer.canonical_json(f.candidates))
    for mutation in (d->(d["candidates"][1]["multiplet_width"]=0.0),
                     d->(d["candidates"][1]["member_indices"]=[0,2]),
                     d->pop!(d["candidates"]),
                     d->(d["exact_ground_eigenspace"]["multiplicity"]=2),
                     d->(d["candidates"][1]["candidate_id"]="invented"))
        bad=deepcopy(f.candidates);mutation(bad["data"])
        @test_throws ArgumentError validate_candidate_set(bad,f.source)
    end
    bad=deepcopy(f.candidates)
    bad["data"]["exact_ground_eigenspace"]=Dict("multiplicity"=>4,"member_indices"=>[0,1,2,3],
        "criterion_id"=>"numerical_eigenvalue_multiplicity_v1","criterion_value"=>f.source["data"]["energies"][4],"criterion_threshold"=>1.0)
    @test_throws ArgumentError validate_candidate_set(bad,f.source)
    @test_throws ArgumentError enumerate_low_energy_manifolds(f.source;size_id="size-anonymous",maximum_dimension=3,
        execution_method=method(),equality_tolerance=1.0)
    bad=deepcopy(only(f.grounds));bad["data"]["energy_spread"]=0.0
    @test_throws ArgumentError validate_candidate_ground_space(bad,f.candidates,f.source)
    bad=deepcopy(f.candidates);push!(bad["parent_artifacts"],Dict("artifact_type"=>"benchmark-result-v1","artifact_id"=>"oracle"))
    @test_throws ArgumentError validate_candidate_set(bad,f.source)
end
@testset "All candidates, absent candidates, and unresolved coverage" begin
    f=fixture([0,0.001,0.02,1.0])
    @test f.candidates["data"]["outcome"]=="MULTIPLE_ELIGIBLE_CANDIDATES"
    @test [g["data"]["dimension"] for g in f.grounds]==[2,3]
    @test length(unique(g["artifact_id"] for g in f.grounds))==2
    result=execute_candidate_branches(f.candidates,f.grounds,(key,g)->g["artifact_id"];
        capabilities=(c,g)->Dict("common_basis_eigenvectors"=>true,"valid_cut"=>true,"resources_available"=>c["dimension"]==2))
    @test [r["evaluation_state"] for r in result]==["COMPLETED","NOT_RUN"]
    @test result[2]["reason_code"]=="RESOURCE_LIMIT"
    attempts=Int[]
    failed=execute_candidate_branches(f.candidates,f.grounds,(key,g)->begin
        q=g["data"]["dimension"];push!(attempts,q);q==2 && error("failed numerical job");Dict("result_state"=>"AVAILABLE")
    end;capabilities=(c,g)->Dict("common_basis_eigenvectors"=>true,"valid_cut"=>true,"resources_available"=>true))
    @test attempts==[2,3]
    @test failed[1]["evaluation_state"]=="FAILED"
    @test failed[1]["reason_code"]=="IMPLEMENTATION_FAILED"
    @test failed[2]["result_state"]=="AVAILABLE"
    @test_throws ArgumentError enumerate_low_energy_manifolds(f.source;size_id="wrong-size",maximum_dimension=3,execution_method=method())
    none=fixture([0,1,2,3])
    @test isempty(none.grounds)
    @test none.candidates["data"]["outcome"]=="NO_ELIGIBLE_MULTISTATE_CANDIDATE"
    @test none.candidates["data"]["exact_ground_eigenspace"]["multiplicity"]==1
    for kwargs in ((coverage="INCOMPLETE",),(converged=2,),(bind_coverage=false,))
        unresolved=fixture([0,0.001,0.02,1.0];kwargs...)
        @test isempty(unresolved.grounds)
        @test unresolved.candidates["data"]["outcome"]=="UNRESOLVED"
        @test all(c->c["width_to_gap_ratio"]!==nothing,unresolved.candidates["data"]["candidates"])
    end
    invalid_source=deepcopy(f.source);invalid_source["status"]="OUTPUT_INVALID"
    invalid_data=enumerate_low_energy_manifolds(invalid_source;size_id="size-anonymous",maximum_dimension=3,execution_method=method())
    @test all(c -> c["follow_up_status"]=="UNRESOLVED",invalid_data["candidates"])
    invalid_set=candidate_set_envelope(invalid_data;metadata=metadata("invalid-candidates"),parent_artifacts=[ref(invalid_source)])
    @test isempty(materialize_candidate_ground_spaces(invalid_set;metadata=metadata("unused"),parent_artifacts=[ref(invalid_set),ref(invalid_source)]))
    unbound=spectrum([0,0.001,0.02,1.0];bind_coverage=false)
    data=enumerate_low_energy_manifolds(unbound;size_id="size-anonymous",maximum_dimension=3,execution_method=method(),
        global_guard_passed=true,converged_state_count=4,enumerated_sectors=["fixed-number"],expected_sectors=["fixed-number"])
    @test all(c->c["follow_up_status"]=="UNRESOLVED",data["candidates"])
    @test_throws ArgumentError enumerate_low_energy_manifolds(f.source;size_id="size-anonymous",maximum_dimension=3,
        execution_method=method(),expected_sectors=["invented"])
end
@testset "Declared search window and planned ground identities" begin
    truncated=fixture([0,1,2,3];maximum_dimension=5)
    d=truncated.candidates["data"]
    @test !d["enumeration_complete"]
    @test !d["search_scope_complete"]
    @test d["evaluated_maximum_dimension"]==3
    @test "SEARCH_WINDOW_TRUNCATED" in d["reasons"]
    @test d["outcome"]=="UNRESOLVED"
    @test isempty(truncated.grounds)
    @test validate_candidate_set(truncated.candidates,truncated.source)
    bad=deepcopy(truncated.candidates);bad["data"]["enumeration_complete"]=true;bad["data"]["outcome"]="NO_ELIGIBLE_MULTISTATE_CANDIDATE"
    @test_throws ArgumentError validate_candidate_set(bad,truncated.source)
    # An unresolved larger search window does not erase a valid smaller prefix.
    partial=fixture([0,0.010565533,0.569813943,0.569813943+1e-12];maximum_dimension=5)
    @test partial.candidates["data"]["outcome"]=="UNRESOLVED"
    @test only(partial.grounds)["data"]["dimension"]==2
    @test all(c->haskey(c,"planned_ground_space_artifact_id") && !haskey(c,"ground_space_artifact_id"),partial.candidates["data"]["candidates"])
    @test only(partial.grounds)["artifact_id"]==partial.candidates["data"]["candidates"][1]["planned_ground_space_artifact_id"]
    # The omitted fifth level could isolate the entire four-state prefix.
    possible_four=fixture([0,1e-4,2e-4,3e-4];maximum_dimension=4)
    @test possible_four.candidates["data"]["outcome"]=="UNRESOLVED"
    completed=fixture([0,1e-4,2e-4,3e-4,1.0];maximum_dimension=4)
    @test completed.candidates["data"]["enumeration_complete"]
    @test only(completed.grounds)["data"]["dimension"]==4
    legacy=deepcopy(completed.candidates)
    for field in ("evaluated_maximum_dimension","search_scope_complete","reasons")
        delete!(legacy["data"],field)
    end
    for field in ("resolution_status","reason_code","observed_multiplicity")
        delete!(legacy["data"]["exact_ground_eigenspace"],field)
    end
    for candidate in legacy["data"]["candidates"]
        candidate["ground_space_artifact_id"]=pop!(candidate,"planned_ground_space_artifact_id")
    end
    @test validate_candidate_set(legacy,completed.source)
end
@testset "Lowest-level multiplicity has numerical resolution" begin
    precise=fixture([0,0,1.,2.])
    @test precise.candidates["data"]["exact_ground_eigenspace"]["multiplicity"]==2
    @test precise.candidates["data"]["exact_ground_eigenspace"]["resolution_status"]=="RESOLVED"
    source=spectrum([0,5e-11,1.,2.])
    source["data"]["residuals"][1:2]=[1e-9,1e-9]
    data=enumerate_low_energy_manifolds(source;size_id="size-anonymous",maximum_dimension=3,execution_method=method())
    exact=data["exact_ground_eigenspace"]
    @test exact["multiplicity"]===nothing
    @test exact["observed_multiplicity"]==2
    @test exact["resolution_status"]=="UNRESOLVED"
    @test isempty(exact["member_indices"])
    @test exact["reason_code"]=="LOWEST_LEVEL_MULTIPLICITY_UNRESOLVED_BY_RESIDUALS"
    set=candidate_set_envelope(data;metadata=metadata("candidates.unresolved-multiplicity"),parent_artifacts=[ref(source)])
    @test validate_candidate_set(set,source)
    bad=deepcopy(set);bad["data"]["exact_ground_eigenspace"]["multiplicity"]=2
    @test_throws ArgumentError validate_candidate_set(bad,source)
    source["data"]["energies"][2]=2e-10
    data=enumerate_low_energy_manifolds(source;size_id="size-anonymous",maximum_dimension=3,execution_method=method())
    @test data["exact_ground_eigenspace"]["observed_multiplicity"]==1
    @test data["exact_ground_eigenspace"]["multiplicity"]===nothing
    @test fixture([0.,0.];maximum_dimension=2).candidates["data"]["exact_ground_eigenspace"]["multiplicity"]===nothing
    @test fixture([0.,0.];maximum_dimension=2,coverage="COMPLETE_FINITE_SPACE").candidates["data"]["exact_ground_eigenspace"]["multiplicity"]==2
end
@testset "Candidate ground, MES, S, and fusion identity" begin
    f=fixture([0,0.001,0.02,1.0])
    documents=Dict(a["artifact_id"]=>a for a in [f.source,f.candidates,f.grounds...])
    resolve(p)=documents[p["artifact_id"]]
    left,right,other=mes(f.grounds[1],"a"),mes(f.grounds[1],"b"),mes(f.grounds[2],"b")
    for a in (left,right,other); documents[a["artifact_id"]]=a;end
    @test candidate_branch_lineage(left,resolve).dimension==2
    modular=metadata("modular.anonymous")
    merge!(modular,Dict("artifact_type"=>"modular-s-v1","parent_artifacts"=>[ref(left),ref(right)],"data"=>Dict{String,Any}()))
    @test candidate_branch_lineage(modular,resolve).dimension==2
    missing=deepcopy(modular);push!(missing["parent_artifacts"],Dict("artifact_type"=>"mes-basis-v2","artifact_id"=>"absent"))
    @test_throws ArgumentError candidate_branch_lineage(missing,p->get(documents,p["artifact_id"],nothing))
    bad=deepcopy(modular);bad["parent_artifacts"]=[ref(left),ref(other)]
    @test_throws ArgumentError candidate_branch_lineage(bad,resolve)
    documents[modular["artifact_id"]]=modular
    fusion=metadata("fusion.anonymous")
    merge!(fusion,Dict("artifact_type"=>"fusion-rules-v1","parent_artifacts"=>[ref(modular)],"data"=>Dict("source_s_artifact_id"=>modular["artifact_id"])))
    @test candidate_branch_lineage(fusion,resolve).dimension==2
    push!(fusion["parent_artifacts"],ref(f.grounds[2]))
    @test_throws ArgumentError candidate_branch_lineage(fusion,resolve)
    bad=deepcopy(left);bad["data"]["dimension"]=3
    @test_throws ArgumentError candidate_branch_lineage(bad,resolve)
    # Both dimensions can independently produce MES bases.
    branches=Any[]
    for ground in f.grounds
        q=ground["data"]["dimension"]
        states=Matrix{ComplexF64}(I,q,q)
        cs=[MESCandidate("c$i","cluster$i","cut-a",0.,states[:,i];converged=true,reproducible=true,reproduction_error=0.) for i in 1:q]
        basis=enumerate_mes_bases(cs;ground_dimension=q,maximum_reproduction_error=1e-10,ground_space_artifact_id=ground["artifact_id"])
        @test length(basis.branches)==1
        push!(branches,only(basis.branches))
    end
    other_cut=merge(branches[2],(cut_id="cut-b",))
    @test_throws ArgumentError pair_cross_cut_branches([branches[1]],[other_cut])
    matrix(q)=Dict("real"=>[Float64[i==j for j in 1:q] for i in 1:q],"imag"=>[zeros(q) for _ in 1:q])
    t=metadata("modular-t.anonymous")
    merge!(t,Dict("artifact_type"=>"modular-t-v1","parent_artifacts"=>[ref(f.grounds[1])],
        "data"=>Dict("admissible_candidates"=>[Dict("candidate_id"=>"t-candidate","matrix"=>matrix(2))])))
    @test_throws ArgumentError candidate_branch_lineage(t,resolve)
    action=metadata("action.anonymous")
    merge!(action,Dict("artifact_type"=>"mapping-class-operator-v1","status"=>"COMPLETED","parent_artifacts"=>[ref(f.grounds[1])],
        "data"=>Dict("geometry_validation"=>"PASS","realization_kind"=>"dehn_twist","homology_matrix"=>[[1,1],[0,1]],"subspace_leakage"=>1e-12,"subspace_matrix"=>matrix(2))))
    push!(action["numerical_controls"],Dict("name"=>"subspace_leakage_tolerance","semantic_role"=>"search_control","value"=>1e-8))
    documents[action["artifact_id"]]=action
    push!(t["parent_artifacts"],ref(action))
    @test candidate_branch_lineage(t,resolve).dimension==2
    bad_t=deepcopy(t);bad_t["data"]["admissible_candidates"][1]["matrix"]=matrix(3)
    @test_throws ArgumentError candidate_branch_lineage(bad_t,resolve)
    action["parent_artifacts"]=[ref(f.grounds[2])]
    @test_throws ArgumentError candidate_branch_lineage(t,resolve)
    action["parent_artifacts"]=[ref(f.grounds[1])]
    # An independently validated order-six microscopic action is also a T route.
    homology=[[0,-1],[1,1]]
    action["data"]["realization_kind"]="microscopic_operator"
    action["data"]["homology_matrix"]=homology
    route=metadata("route.anonymous")
    merge!(route,Dict("artifact_type"=>"modular-route-v1","parent_artifacts"=>Any[],"data"=>Dict(
        "route"=>"ORDER_6_MAPPING_CLASS_COMPOSITE","outcome"=>"SELECTED","expected_outputs"=>["mapping-class-operator-v1","modular-t-v1"],
        "selected_action_id"=>"action-six","selected_homology_matrix"=>homology,"modular_word_matrix"=>homology,
        "candidate_microscopic_actions"=>[Dict("action_id"=>"action-six","status"=>"PASS","order"=>6,"homology_matrix"=>homology)])))
    documents[route["artifact_id"]]=route
    @test_throws ArgumentError candidate_branch_lineage(t,resolve)
    push!(t["parent_artifacts"],ref(route))
    @test candidate_branch_lineage(t,resolve).dimension==2
    action["data"]["homology_matrix"]=[[0,1],[-1,1]]
    @test_throws ArgumentError candidate_branch_lineage(t,resolve)
    action["data"]["homology_matrix"]=homology
    route["data"]["modular_word_matrix"]=[[1,1],[0,1]]
    @test_throws ArgumentError candidate_branch_lineage(t,resolve)
end
@testset "Candidate spectrum series partition and sector gates" begin
    f=fixture([0,0.001,0.02,1.0])
    points=H.SpectrumSizePoint[]
    for (size,cycle) in (("small",2.),("large",3.)), ground in f.grounds
        q=ground["data"]["dimension"]
        metrics=H.analyze_spectrum(f.source["data"]["energies"],f.source["data"]["residuals"];q)
        push!(points,H.SpectrumSizePoint(size,(Int(cycle),Int(cycle)),metrics;
            particle_count=1,shortest_noncontractible_cycle=cycle,shape_family="shape-anonymous",spectrum_state_count=4,
            spectrum_artifact_id="spectrum.$size",ground_space_artifact_id="ground.$size.q$q",symmetry_fingerprint_artifact_id="symmetry.$size"))
    end
    policy=H.ShapeSelectionPolicy("shape-anonymous";maximum_aspect_ratio=1.,minimum_point_count=1)
    @test_throws ArgumentError H.build_spectrum_series(points;shape_policy=policy,candidate_manifold_dimension=2,
        candidate_periods=[2],sector_correspondences=H.SectorCorrespondenceBinding[])
    series=H.build_candidate_spectrum_series(points;shape_policies=Dict("shape-anonymous"=>policy),candidate_periods=[2],
        sector_correspondences=H.SectorCorrespondenceBinding[])
    @test [s.candidate_manifold_dimension for s in series]==[2,3]
    @test all(s->isempty(s.series.finite_size_analyses),series)
    singleton=H.build_candidate_spectrum_series(points[1:2];shape_policies=Dict("shape-anonymous"=>policy),candidate_periods=[2],
        sector_correspondences=H.SectorCorrespondenceBinding[])
    @test length(singleton)==2
    @test all(s->s.series.evidence_grade==:inconclusive,singleton)
end
@testset "Candidate Modular size partition" begin
    function record(size,q,metric)
        matrix=Matrix{ComplexF64}(I,q,q)
        gauge=ReversibleGauge(collect(1:q),collect(1:q),ones(ComplexF64,q),ones(ComplexF64,q))
        (size_id=size,shape_family_id="shape-anonymous",size_metric_value=metric,N_sites=Int(metric^2),
            candidate_manifold_dimension=q,candidate_ground_space_artifact_id="ground.$size.q$q",
            s_matrix=matrix,s_gauge=gauge,s_matrix_role="blind_convention_aligned",
            t_candidates=Any[],fusion_classes=String[])
    end
    records=[record("small",2,2),record("large",2,3),record("small",3,2),record("large",3,3)]
    @test_throws ArgumentError assemble_modular_data_series(records)
    @test_throws ArgumentError compare_modular_t_sizes([records[1],records[4]])
    series=assemble_candidate_modular_data_series(records)
    @test [s["candidate_manifold_dimension"] for s in series]==[2,3]
    @test all(s->length(s["candidate_ground_space_artifact_ids"])==2,series)
end
end
