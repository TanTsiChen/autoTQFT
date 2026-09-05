module LowEnergyManifoldCandidates

using TOML
using SHA
import JSON3
using ..SpectrumMetrics

export enumerate_low_energy_manifolds, candidate_set_envelope,
       materialize_candidate_ground_spaces, validate_candidate_set,
       validate_candidate_ground_space, candidate_branch_lineage,
       execute_candidate_branches, execute_candidate_workflow_stages

const POLICY_PATH = normpath(joinpath(@__DIR__, "../../../library/common/conventions/numerical-policies.toml"))
const CANDIDATE_TYPE = "low-energy-manifold-candidates-v1"
const CRITERION = "quasi_degenerate_low_energy_candidate_v1"

_identifier(value) = occursin(r"^[a-z0-9][a-z0-9._-]*$", String(value)) ? String(value) :
    throw(ArgumentError("invalid scientific identifier"))
_data(artifact) = artifact["data"]
_policies() = TOML.parsefile(POLICY_PATH)["policies"]
_planned_ground_id(candidate) = get(candidate,"planned_ground_space_artifact_id",
    get(candidate,"ground_space_artifact_id",nothing))
function _control(spectrum,name)
    controls=filter(c -> get(c,"name",nothing)==name,get(spectrum,"numerical_controls",Any[]))
    length(controls)<=1 || throw(ArgumentError("duplicate spectrum control $name"))
    return isempty(controls) ? nothing : only(controls)["value"]
end

function _method(method, spectrum)
    result = Dict{String,Any}(String(k) => v for (k,v) in pairs(method))
    for key in ("method_family_id", "display_name", "representation", "implementation_id", "environment_id")
        haskey(result,key) && result[key] isa AbstractString && !isempty(strip(result[key])) ||
            throw(ArgumentError("execution_method requires a nonempty $key"))
    end
    _identifier(result["method_family_id"])
    result["verified_symmetries_used"] = sort!(unique!(String.(get(result,"verified_symmetries_used",String[]))))
    result["implementation_id"] == spectrum["implementation"]["implementation_id"] ||
        throw(ArgumentError("execution method differs from spectrum implementation"))
    result["environment_id"] == spectrum["environment"]["environment_id"] ||
        throw(ArgumentError("execution method differs from spectrum environment"))
    declared = _control(spectrum,"execution_method")
    declared !== nothing && isequal(result,declared) ||
        throw(ArgumentError("execution method must match its recorded spectrum method"))
    return result
end

"""Resolve equality within the declared tolerance, accounting for residual intervals."""
function _numerical_multiplicity(energies,residuals,tolerance;
    source_covered,converged_state_count,complete_finite_space)
    observed=count(e -> Float64(e)-Float64(first(energies))<=tolerance,energies)
    boundary_present=observed<length(energies)
    last_required=boundary_present ? observed+1 : observed
    reason = !source_covered ? "LOWEST_LEVEL_COVERAGE_UNRESOLVED" :
        converged_state_count<last_required ? "LOWEST_LEVEL_STATES_NOT_CONVERGED" :
        !boundary_present && !complete_finite_space ? "LOWEST_LEVEL_EXCLUDED_STATE_MISSING" : nothing
    if reason===nothing
        for index in 2:last_required
            difference=Float64(energies[index])-Float64(first(energies))
            uncertainty=Float64(residuals[index])+Float64(first(residuals))
            lower=max(0.0,difference-uncertainty)
            upper=difference+uncertainty
            resolved=index<=observed ? upper<=tolerance : lower>tolerance
            if !resolved
                reason="LOWEST_LEVEL_MULTIPLICITY_UNRESOLVED_BY_RESIDUALS"
                break
            end
        end
    end
    return Dict{String,Any}(
        "multiplicity"=>reason===nothing ? observed : nothing,
        "observed_multiplicity"=>observed,
        "resolution_status"=>reason===nothing ? "RESOLVED" : "UNRESOLVED",
        "reason_code"=>reason,
        "member_indices"=>reason===nothing ? collect(0:observed-1) : Int[],
        "criterion_id"=>"numerical_eigenvalue_multiplicity_v1",
        "criterion_value"=>Float64(energies[observed])-Float64(first(energies)),
        "criterion_threshold"=>tolerance,
    )
end

"""Enumerate every resolved lowest-energy prefix; eligibility is a recorded search control."""
function enumerate_low_energy_manifolds(spectrum;
    size_id, maximum_dimension::Integer, execution_method,
    equality_tolerance = nothing, enumerated_sectors = nothing, expected_sectors = nothing,
    global_guard_passed = nothing, requested_state_count = nothing,
    converged_state_count = nothing,
)
    spectrum["artifact_type"] == "low-energy-spectrum-v1" || throw(ArgumentError("one spectrum source is required"))
    maximum_dimension >= 2 || throw(ArgumentError("maximum_dimension must be at least two"))
    size = _identifier(size_id)
    _control(spectrum,"size_id") == size ||
        throw(ArgumentError("candidate physical size must match its source spectrum size control"))
    for parent in get(spectrum,"parent_artifacts",Any[])
        provenance=lowercase(String(parent["artifact_type"])*" "*String(get(parent,"path","")))
        any(part -> occursin(part,provenance),("benchmark","oracle","candidate-topology","candidate_topology")) &&
            throw(ArgumentError("candidate spectrum has forbidden interpretation provenance"))
    end
    source = _data(spectrum)
    energies, residuals = source["energies"], source["residuals"]
    isempty(energies) && throw(ArgumentError("spectrum must contain a lowest state"))
    conservative_bounds(energies, residuals, 1)
    mappings = source["state_mappings"]
    sort(Int[m["sorted_index"] for m in mappings]) == collect(0:length(energies)-1) ||
        throw(ArgumentError("spectrum must map every stored state exactly once"))
    policies = _policies()
    equality = policies["numerical_eigenvalue_multiplicity_v1"]
    tolerance = equality_tolerance === nothing ? Float64(equality["maximum_absolute_energy_difference"]) : Float64(equality_tolerance)
    isfinite(tolerance) && tolerance >= 0 || throw(ArgumentError("invalid eigenvalue equality tolerance"))
    tolerance == Float64(equality["maximum_absolute_energy_difference"]) ||
        throw(ArgumentError("eigenvalue equality tolerance must match its predeclared policy"))
    followup = policies["candidate_manifold_follow_up_v1"]
    followup["require_complete_coverage"] === true || throw(ArgumentError("candidate follow-up requires complete coverage"))
    ratio_ids = ["spectrum_ratio_reference_grade_v1", "spectrum_ratio_finite_size_screen_v1"]
    followup["required_ratio_policy_id"] in ratio_ids || throw(ArgumentError("unknown follow-up ratio policy"))
    coverage_evidence = _control(spectrum,"low_energy_coverage")
    fallback = coverage_evidence === nothing ? Dict{String,Any}() : coverage_evidence
    enumerated_sectors === nothing && (enumerated_sectors=get(fallback,"enumerated_sectors",String[]))
    expected_sectors === nothing && (expected_sectors=get(fallback,"expected_sectors",String[]))
    global_guard_passed === nothing && (global_guard_passed=get(fallback,"global_guard_passed",false))
    requested_state_count === nothing && (requested_state_count=get(fallback,"requested_state_count",length(energies)))
    converged_state_count === nothing && (converged_state_count=get(fallback,"converged_state_count",0))
    input = Dict{String,Any}(
        "enumerated_sectors" => sort!(unique!(String.(enumerated_sectors))),
        "expected_sectors" => sort!(unique!(String.(expected_sectors))),
        "global_guard_passed" => global_guard_passed,
        "requested_state_count" => Int(requested_state_count),
        "converged_state_count" => Int(converged_state_count),
    )
    coverage_bound = coverage_evidence !== nothing && isequal(input,coverage_evidence)
    coverage_evidence === nothing || coverage_bound ||
        throw(ArgumentError("coverage input differs from source spectrum evidence"))
    # Keep measurable nonconverged prefixes too; q_max defines only the converged inventory.
    q_max = min(Int(maximum_dimension), Int(converged_state_count)-1)
    last_prefix = min(Int(maximum_dimension), length(energies)-1)
    coverage_receipt(; enumerated_sectors, expected_sectors, global_guard_passed,
        requested_state_count, available_state_count=length(energies), converged_state_count, q=1)
    candidates = Dict{String,Any}[]
    source_accepted = get(spectrum,"status",nothing) in ("PASS","COMPLETED")
    source_covered = source_accepted && coverage_bound && source["coverage_status"] in ("COMPLETE_FINITE_SPACE","LOW_ENERGY_COVERED")
    for q in 2:last_prefix
        result = analyze_spectrum(energies,residuals; q,enumerated_sectors,expected_sectors,
            global_guard_passed,requested_state_count,converged_state_count)
        b,c = result.bounds,result.coverage
        covered = source_covered && c.complete
        resolved = covered && b.gap_lower !== nothing && b.gap_lower > 0
        reference = resolved ? (b.ratio_upper <= policies[ratio_ids[1]]["maximum_width_to_gap_ratio"] ? "PASS" : "FAIL") : "UNRESOLVED"
        screen = resolved ? (b.ratio_upper <= policies[ratio_ids[2]]["maximum_width_to_gap_ratio"] ? "PASS" : "FAIL") : "UNRESOLVED"
        selected_screen = followup["required_ratio_policy_id"] == ratio_ids[1] ? reference : screen
        reasons = String[]
        !source_accepted && push!(reasons,"SOURCE_SPECTRUM_NOT_ACCEPTED")
        !coverage_bound && push!(reasons,"SOURCE_COVERAGE_EVIDENCE_MISSING")
        !source_covered && push!(reasons,"SOURCE_LOW_ENERGY_COVERAGE_UNRESOLVED")
        !c.sector_enumeration_complete && push!(reasons,"MISSING_SECTOR_EVIDENCE")
        !c.global_guard_passed && push!(reasons,"GLOBAL_LOW_ENERGY_GUARD_FAILED")
        !c.requested_count_satisfied && push!(reasons,"REQUESTED_STATE_COUNT_UNMET")
        !c.ground_group_converged && push!(reasons,"INCLUDED_STATES_NOT_CONVERGED")
        !c.first_excluded_converged && push!(reasons,"EXCLUDED_STATE_NOT_CONVERGED")
        (b.gap_lower === nothing || b.gap_lower <= 0) && push!(reasons,"CONSERVATIVE_EDGE_GAP_UNRESOLVED")
        selected_screen == "FAIL" && push!(reasons,"FOLLOW_UP_RATIO_SCREEN_FAILED")
        push!(candidates,Dict{String,Any}(
            "candidate_id"=>"$size.q$q", "planned_ground_space_artifact_id"=>"ground.$size.q$q",
            "dimension"=>q,"member_indices"=>collect(0:q-1),
            "multiplet_width"=>b.splitting,"edge_excitation_gap"=>b.gap,"width_to_gap_ratio"=>b.ratio,
            "multiplet_width_upper"=>b.delta_upper,"edge_excitation_gap_lower"=>b.gap_lower,
            "width_to_gap_ratio_upper"=>b.ratio_upper,"coverage_status"=>covered ? "LOW_ENERGY_COVERED" : "UNRESOLVED",
            "reference_grade_status"=>reference,"finite_size_screen_status"=>screen,
            "follow_up_status"=>selected_screen == "PASS" ? "ELIGIBLE" : selected_screen == "FAIL" ? "REJECTED" : "UNRESOLVED",
            "reasons"=>reasons,
        ))
    end
    eligible = count(c -> c["follow_up_status"] == "ELIGIBLE",candidates)
    search_scope_complete = converged_state_count > maximum_dimension
    complete = search_scope_complete && source_covered && global_guard_passed &&
        isempty(setdiff(expected_sectors,enumerated_sectors)) && requested_state_count <= length(energies)
    outcome = !complete ? "UNRESOLVED" : eligible > 1 ? "MULTIPLE_ELIGIBLE_CANDIDATES" : eligible == 1 ? "UNIQUE_ELIGIBLE_CANDIDATE" :
        any(c -> c["follow_up_status"] == "UNRESOLVED",candidates) ? "UNRESOLVED" : "NO_ELIGIBLE_MULTISTATE_CANDIDATE"
    reasons=String[]
    search_scope_complete || push!(reasons,"SEARCH_WINDOW_TRUNCATED")
    source_covered || push!(reasons,"SOURCE_LOW_ENERGY_COVERAGE_UNRESOLVED")
    multiplicity = _numerical_multiplicity(energies,residuals,tolerance;
        source_covered=source_covered && global_guard_passed && isempty(setdiff(expected_sectors,enumerated_sectors)),
        converged_state_count,complete_finite_space=source["coverage_status"]=="COMPLETE_FINITE_SPACE")
    return Dict{String,Any}(
        "size_id"=>size,"source_spectrum_artifact_id"=>spectrum["artifact_id"],
        "execution_method"=>_method(execution_method,spectrum),
        "exact_ground_eigenspace"=>multiplicity,
        "enumeration_policy"=>Dict{String,Any}("policy_id"=>"low_energy_prefix_enumeration_v1","policy_version"=>"1",
            "maximum_dimension"=>Int(maximum_dimension),"converged_maximum_dimension"=>max(0,q_max),
            "reference_grade_policy_id"=>ratio_ids[1],"finite_size_screen_policy_id"=>ratio_ids[2],
            "follow_up_policy_id"=>"candidate_manifold_follow_up_v1",
            "reference_grade_policy"=>deepcopy(policies[ratio_ids[1]]),"finite_size_screen_policy"=>deepcopy(policies[ratio_ids[2]]),
            "follow_up_policy"=>deepcopy(followup),"equality_policy"=>deepcopy(equality)),
        "coverage_inputs"=>input,"candidates"=>candidates,"enumeration_complete"=>complete,"outcome"=>outcome,
        "evaluated_maximum_dimension"=>max(0,last_prefix),"search_scope_complete"=>search_scope_complete,"reasons"=>reasons,
    )
end

function _envelope(data, type, metadata, parents)
    result = Dict{String,Any}(String(k)=>deepcopy(v) for (k,v) in pairs(metadata))
    result["artifact_type"] = type
    result["schema_version"] = type
    result["artifact_id"] = _identifier(result["artifact_id"])
    result["parent_artifacts"] = deepcopy(collect(parents))
    result["data"] = deepcopy(data)
    result["status"] = "COMPLETED"
    get!(result,"payloads",Any[])
    get!(result,"limitations",String[])
    get!(result,"numerical_controls",Any[])
    return result
end

function candidate_set_envelope(data;metadata,parent_artifacts)
    parents = collect(parent_artifacts)
    allowed = Set(["low-energy-spectrum-v1","run-manifest-v1","ed-size-campaign-v1","ed-size-campaign-v2","validation-report-v1"])
    all(p -> p["artifact_type"] in allowed,parents) || throw(ArgumentError("candidate set has a forbidden parent"))
    spectra = filter(p -> p["artifact_type"] == "low-energy-spectrum-v1",parents)
    length(spectra)==1 && only(spectra)["artifact_id"]==data["source_spectrum_artifact_id"] ||
        throw(ArgumentError("candidate set requires exactly its primary spectrum parent"))
    return _envelope(data,CANDIDATE_TYPE,metadata,parents)
end

"""Replay direct formulas and the complete declared candidate inventory from one spectrum."""
function validate_candidate_set(candidate_set,spectrum)
    candidate_set["artifact_type"] == CANDIDATE_TYPE || throw(ArgumentError("wrong candidate artifact type"))
    candidate_set["model_snapshot_sha256"] == spectrum["model_snapshot_sha256"] || throw(ArgumentError("candidate model identity differs"))
    candidate_set_envelope(_data(candidate_set);metadata=candidate_set,parent_artifacts=candidate_set["parent_artifacts"])
    d = _data(candidate_set); c=d["coverage_inputs"]
    replay = enumerate_low_energy_manifolds(spectrum;size_id=d["size_id"],maximum_dimension=d["enumeration_policy"]["maximum_dimension"],
        execution_method=d["execution_method"],equality_tolerance=d["exact_ground_eigenspace"]["criterion_threshold"],
        enumerated_sectors=c["enumerated_sectors"],expected_sectors=c["expected_sectors"],global_guard_passed=c["global_guard_passed"],
        requested_state_count=c["requested_state_count"],converged_state_count=c["converged_state_count"])
    # Old candidate files remain readable when their assertions still replay.
    # Incorrect historical completeness or unresolved multiplicity is not admitted.
    for field in ("evaluated_maximum_dimension","search_scope_complete","reasons")
        haskey(d,field) || delete!(replay,field)
    end
    for field in ("observed_multiplicity","resolution_status","reason_code")
        haskey(d["exact_ground_eigenspace"],field) || delete!(replay["exact_ground_eigenspace"],field)
    end
    for (stored,current) in zip(d["candidates"],replay["candidates"])
        if !haskey(stored,"planned_ground_space_artifact_id") && haskey(stored,"ground_space_artifact_id")
            current["ground_space_artifact_id"]=pop!(current,"planned_ground_space_artifact_id")
        end
    end
    isequal(d,replay) || throw(ArgumentError("candidate set does not replay from its spectrum and declared policies"))
    return true
end

"""Materialize a distinct existing ground-space artifact for every eligible prefix."""
function materialize_candidate_ground_spaces(candidate_set;metadata,parent_artifacts)
    d = _data(candidate_set)
    parents=collect(parent_artifacts)
    ids = [p["artifact_id"] for p in parents]
    length(ids)==length(unique(ids)) || throw(ArgumentError("candidate ground parent identities must be unique"))
    sets=filter(p -> p["artifact_type"]==CANDIDATE_TYPE,parents)
    spectra=filter(p -> p["artifact_type"]=="low-energy-spectrum-v1",parents)
    length(sets)==1 && only(sets)["artifact_id"]==candidate_set["artifact_id"] &&
        length(spectra)==1 && only(spectra)["artifact_id"]==d["source_spectrum_artifact_id"] ||
        throw(ArgumentError("candidate grounds require their exact typed candidate-set and spectrum parents"))
    output = Dict{String,Any}[]
    for candidate in d["candidates"]
        candidate["follow_up_status"] == "ELIGIBLE" || continue
        ground_data = Dict{String,Any}("outcome"=>"PASS","dimension"=>candidate["dimension"],
            "member_indices"=>copy(candidate["member_indices"]),"energy_spread"=>candidate["multiplet_width"],
            "separation_to_next"=>candidate["edge_excitation_gap"],"clustering_criterion"=>CRITERION)
        m=Dict{String,Any}(String(k)=>v for (k,v) in pairs(metadata));m["artifact_id"]=_planned_ground_id(candidate)
        push!(output,_envelope(ground_data,"ground-space-v1",m,parents))
    end
    return output
end

function validate_candidate_ground_space(ground,candidate_set,spectrum)
    validate_candidate_set(candidate_set,spectrum)
    ground["model_snapshot_sha256"] == candidate_set["model_snapshot_sha256"] || throw(ArgumentError("candidate ground model identity differs"))
    parents=ground["parent_artifacts"]
    sets=filter(p -> p["artifact_type"]==CANDIDATE_TYPE,parents)
    length(sets)==1 && only(sets)["artifact_id"]==candidate_set["artifact_id"] || throw(ArgumentError("candidate ground set identity differs"))
    matches=filter(c -> _planned_ground_id(c)==ground["artifact_id"],_data(candidate_set)["candidates"])
    length(matches)==1 || throw(ArgumentError("ground is not listed in its candidate set"))
    expected=materialize_candidate_ground_spaces(candidate_set;metadata=ground,parent_artifacts=parents)
    matches=filter(g -> g["artifact_id"]==ground["artifact_id"],expected)
    length(matches)==1 && isequal(_data(only(matches)),_data(ground)) || throw(ArgumentError("candidate ground fields differ from eligible prefix"))
    return true
end

function _matrix_dimension(matrix)
    q=length(matrix["real"])
    length(matrix["imag"])==q && all(row -> length(row)==q,matrix["real"]) &&
        all(row -> length(row)==q,matrix["imag"]) || throw(ArgumentError("candidate matrix must be square"))
    return q
end

function _homology_matrix(value)
    value isa AbstractVector && length(value)==2 && all(row -> row isa AbstractVector && length(row)==2,value) ||
        throw(ArgumentError("mapping-class homology must be an integer two-by-two matrix"))
    all(x -> x isa Integer && !(x isa Bool),Iterators.flatten(value)) ||
        throw(ArgumentError("mapping-class homology entries must be integers"))
    matrix=[BigInt(value[i][j]) for i in 1:2,j in 1:2]
    matrix[1,1]*matrix[2,2]-matrix[1,2]*matrix[2,1]==1 ||
        throw(ArgumentError("mapping-class homology must preserve oriented torus intersection"))
    return matrix
end

function _validate_t_action_homology(artifact,action,resolver)
    data=_data(action)
    homology=_homology_matrix(data["homology_matrix"])
    if data["realization_kind"]=="dehn_twist"
        difference=homology-[1 0;0 1]
        homology[1,1]+homology[2,2]==2 && gcd(abs.(vec(difference))...)==1 ||
            throw(ArgumentError("Dehn-twist realization must have primitive unipotent homology"))
        return true
    end
    data["realization_kind"]=="microscopic_operator" ||
        throw(ArgumentError("candidate T requires a validated microscopic mapping-class realization"))
    routes=filter(p -> p["artifact_type"]=="modular-route-v1",artifact["parent_artifacts"])
    length(routes)==1 || throw(ArgumentError("microscopic candidate T requires one bound Modular route"))
    route=resolver(only(routes))
    route["model_snapshot_sha256"]==artifact["model_snapshot_sha256"] ||
        throw(ArgumentError("candidate T route model differs"))
    r=_data(route)
    r["outcome"]=="SELECTED" && r["route"] in ("ORDER_6_MAPPING_CLASS_COMPOSITE","MAPPING_CLASS_WITHOUT_MES") &&
        "modular-t-v1" in r["expected_outputs"] || throw(ArgumentError("bound mapping-class route does not authorize T"))
    _homology_matrix(r["selected_homology_matrix"])==homology &&
        _homology_matrix(r["modular_word_matrix"])==homology ||
        throw(ArgumentError("candidate T action homology differs from its selected mapping-class route"))
    selected=filter(a -> a["action_id"]==r["selected_action_id"],r["candidate_microscopic_actions"])
    length(selected)==1 && only(selected)["status"]=="PASS" &&
        _homology_matrix(only(selected)["homology_matrix"])==homology ||
        throw(ArgumentError("candidate T lacks its selected validated microscopic action"))
    if r["route"]=="ORDER_6_MAPPING_CLASS_COMPOSITE"
        only(selected)["order"]==6 && homology^6==[1 0;0 1] &&
            all(power -> homology^power != [1 0;0 1],(1,2,3)) ||
            throw(ArgumentError("candidate T composite does not have its declared order-six homology"))
    end
    return true
end

"""Recover one candidate chain. The resolver must authenticate each parent reference."""
function candidate_branch_lineage(artifact,resolver;active=Set{String}())
    id=String(artifact["artifact_id"])
    id in active && throw(ArgumentError("candidate lineage contains a cycle"))
    active=union(active,Set([id]))
    type=artifact["artifact_type"]
    parents=get(artifact,"parent_artifacts",Any[])
    if type == "ground-space-v1"
        sets=filter(p -> p["artifact_type"]==CANDIDATE_TYPE,parents)
        if isempty(sets)
            get(_data(artifact),"clustering_criterion",nothing)==CRITERION &&
                throw(ArgumentError("candidate ground has lost its candidate-set parent"))
            return nothing
        end
        length(sets)==1 || throw(ArgumentError("ground space mixes candidate sets"))
        set=resolver(only(sets))
        spectrum_refs=filter(p -> p["artifact_type"]=="low-energy-spectrum-v1",parents)
        length(spectrum_refs)==1 || throw(ArgumentError("candidate ground requires exactly one spectrum"))
        validate_candidate_ground_space(artifact,set,resolver(only(spectrum_refs)))
        c=only(filter(c -> _planned_ground_id(c)==id,_data(set)["candidates"]))
        return (size_id=_data(set)["size_id"],candidate_id=c["candidate_id"],dimension=c["dimension"],
            ground_space_artifact_id=id,candidate_set_artifact_id=set["artifact_id"])
    end
    relevant=filter(p -> p["artifact_type"] in ("ground-space-v1","mes-basis-v1","mes-basis-v2","modular-s-v1","modular-s-v2","modular-t-v1","mapping-class-operator-v1"),parents)
    branches=Any[]
    legacy=false
    for parent in relevant
        document=resolver(parent)
        if document === nothing
            legacy=true
            continue
        end
        document["model_snapshot_sha256"]==artifact["model_snapshot_sha256"] || throw(ArgumentError("candidate lineage model identity differs"))
        lineage=candidate_branch_lineage(document,resolver;active)
        lineage===nothing ? (legacy=true) : push!(branches,lineage)
    end
    isempty(branches) && return nothing
    legacy && throw(ArgumentError("candidate and legacy ground-space chains cannot be mixed"))
    length(unique(branches))==1 || throw(ArgumentError("scientific output mixes candidate ground-space branches"))
    branch=first(branches)
    if type in ("mes-basis-v1","mes-basis-v2")
        grounds=filter(p -> p["artifact_type"]=="ground-space-v1",parents)
        length(grounds)==1 && only(grounds)["artifact_id"]==branch.ground_space_artifact_id ||
            throw(ArgumentError("MES requires its unique candidate ground parent"))
        # The immutable v1 format carries this identity only in its parent ref.
        type=="mes-basis-v2" && _data(artifact)["ground_space_artifact_id"]!=branch.ground_space_artifact_id &&
            throw(ArgumentError("MES candidate ground identity differs"))
        haskey(_data(artifact),"dimension") && _data(artifact)["dimension"]!=branch.dimension &&
            throw(ArgumentError("MES candidate dimension differs"))
    elseif type in ("modular-s-v1","modular-s-v2")
        mes=filter(p -> p["artifact_type"] in ("mes-basis-v1","mes-basis-v2"),relevant)
        length(mes)>=2 || throw(ArgumentError("candidate Modular S requires its separate MES basis parents"))
        matrices = type=="modular-s-v1" ? [get(_data(artifact),"result_matrix",nothing)] :
            [record["matrix"] for record in values(get(_data(artifact),"matrix_records",Dict()))]
        for matrix in matrices
            matrix === nothing && continue
            _matrix_dimension(matrix)==branch.dimension || throw(ArgumentError("Modular S matrix differs from candidate dimension"))
        end
        if type=="modular-s-v2" && haskey(_data(artifact),"branch_pair")
            provenance=_data(artifact)["branch_pair"]
            provenance["common_ground_space"]["artifact_id"]==branch.ground_space_artifact_id ||
                throw(ArgumentError("Modular S common ground provenance differs from its candidate"))
        end
    elseif type=="modular-t-v1"
        candidates=get(_data(artifact),"admissible_candidates",Any[])
        if !isempty(candidates)
            actions=filter(p -> p["artifact_type"]=="mapping-class-operator-v1",parents)
            isempty(actions) && throw(ArgumentError("candidate Modular T lacks a validated microscopic mapping-class action"))
            for reference in actions
                action=resolver(reference)
                a=_data(action)
                a["geometry_validation"]=="PASS" && action["status"]=="COMPLETED" ||
                    throw(ArgumentError("candidate T action geometry is not validated"))
                _validate_t_action_homology(artifact,action,resolver)
                leakage_tolerance=_control(action,"subspace_leakage_tolerance")
                leakage_tolerance isa Real && isfinite(leakage_tolerance) && leakage_tolerance>=0 &&
                    a["subspace_leakage"]<=leakage_tolerance || throw(ArgumentError("candidate T action leakage is not validated"))
                candidate_branch_lineage(action,resolver;active)==branch ||
                    throw(ArgumentError("candidate T action acts on another ground-space branch"))
                _matrix_dimension(a["subspace_matrix"])==branch.dimension || throw(ArgumentError("candidate action matrix dimension differs"))
            end
            all(c -> _matrix_dimension(c["matrix"])==branch.dimension,candidates) ||
                throw(ArgumentError("Modular T matrix differs from candidate dimension"))
        end
    elseif type=="fusion-rules-v1"
        source=_data(artifact)["source_s_artifact_id"]
        any(p -> p["artifact_id"]==source && p["artifact_type"] in ("modular-s-v1","modular-s-v2"),relevant) ||
            throw(ArgumentError("fusion source is not the bound candidate S parent"))
    end
    return branch
end

function _candidate_route_branch(group,reference,resolve,ground,size_id)
    group["selector_artifact_type"]==reference["artifact_type"]=="modular-route-v1" &&
        group["selector_field"]=="route" && group["exactly_one_when_selected"]===true ||
        throw(ArgumentError("candidate dispatch requires the declared Modular route selector"))
    route=resolve(reference)
    route["artifact_type"]==reference["artifact_type"] && route["artifact_id"]==reference["artifact_id"] &&
        route["model_snapshot_sha256"]==ground["model_snapshot_sha256"] ||
        throw(ArgumentError("selected route identity differs from its candidate"))
    # Routes can bind the candidate directly or through its same-dimension series.
    ground_refs=filter(p -> p["artifact_type"]=="ground-space-v1",route["parent_artifacts"])
    for parent in filter(p -> p["artifact_type"]=="ground-space-series-v1",route["parent_artifacts"])
        series=resolve(parent)
        series["model_snapshot_sha256"]==ground["model_snapshot_sha256"] &&
            _data(series)["candidate_manifold_dimension"]==_data(ground)["dimension"] ||
            throw(ArgumentError("selected route series differs from its candidate"))
        points=filter(p -> p["size_id"]==size_id,_data(series)["size_points"])
        length(points)==1 && only(points)["ground_space_artifact_id"]==ground["artifact_id"] ||
            throw(ArgumentError("selected route series lacks its candidate ground space"))
        append!(ground_refs,filter(p -> p["artifact_type"]=="ground-space-v1" &&
            p["artifact_id"]==ground["artifact_id"],series["parent_artifacts"]))
    end
    !isempty(ground_refs) && all(p -> isequal(resolve(p),ground),ground_refs) ||
        throw(ArgumentError("selected route has a different candidate ground parent"))
    data=_data(route)
    data[group["selector_field"]] in group["unresolved_values"] && return nothing
    route["status"] in ("COMPLETED","PASS") && data["outcome"]=="SELECTED" ||
        throw(ArgumentError("candidate dispatch requires a validated selected route"))
    branches=filter(b -> b["route_value"]==data[group["selector_field"]],group["branches"])
    length(branches)==1 || throw(ArgumentError("selected route must match exactly one manifest branch"))
    branch=only(branches)
    branch["requires_spatial_cut"] isa Bool || throw(ArgumentError("route cut requirement must be Boolean"))
    without_cut=data["route"] in ("ORDER_6_MAPPING_CLASS_COMPOSITE","MAPPING_CLASS_WITHOUT_MES") &&
        branch["component"]=="modular_t_mapping_class"
    branch["requires_spatial_cut"]==!without_cut ||
        throw(ArgumentError("manifest cut requirement differs from the selected scientific route"))
    Set(data["expected_outputs"]) ⊆ Set(branch["expected_artifacts"]) ||
        throw(ArgumentError("selected route outputs differ from its manifest branch"))
    return branch
end

"""Execute independently by (physical size, candidate ground ID), retaining resource skips.

For manifest dispatch, supply `route_group`, `selected_routes` keyed by candidate
ground ID, and `validated_route_resolver`. The resolver authenticates parent bytes
and runs the existing schema and scientific semantic validators before returning
documents. The callback receives `(key, ground, selected_manifest_branch)`; its
scientific outputs still require the existing artifact/lineage validation. Calls
without route inputs retain the conservative MES capability requirements.
"""
function execute_candidate_branches(candidate_set,ground_spaces,callback;
    capabilities,estimated_cost = candidate -> candidate["dimension"],
    route_group=nothing,selected_routes=nothing,validated_route_resolver=nothing)
    route_mode=route_group!==nothing
    all(x -> (x!==nothing)==route_mode,(selected_routes,validated_route_resolver)) ||
        throw(ArgumentError("manifest dispatch requires both selected routes and their validated resolver"))
    data=_data(candidate_set)
    grounds=Dict(g["artifact_id"]=>g for g in ground_spaces)
    candidates=filter(c -> c["follow_up_status"]=="ELIGIBLE",data["candidates"])
    route_mode && Set(keys(selected_routes))!=Set(_planned_ground_id(c) for c in candidates) &&
        throw(ArgumentError("selected routes must cover exactly the eligible candidate grounds"))
    costs=Dict(c["candidate_id"]=>Float64(estimated_cost(c)) for c in candidates)
    all(v -> isfinite(v) && v>=0,values(costs)) || throw(ArgumentError("candidate cost must be finite and nonnegative"))
    sort!(candidates;by=c -> (costs[c["candidate_id"]],c["candidate_id"]))
    output=Dict{String,Any}[]
    for candidate in candidates
        id=_planned_ground_id(candidate)
        haskey(grounds,id) || throw(ArgumentError("eligible candidate ground artifact is missing"))
        ground=grounds[id]
        ground["model_snapshot_sha256"]==candidate_set["model_snapshot_sha256"] ||
            throw(ArgumentError("candidate route model identity differs"))
        expected=only(filter(g -> g["artifact_id"]==id,
            materialize_candidate_ground_spaces(candidate_set;metadata=ground,parent_artifacts=ground["parent_artifacts"])))
        isequal(ground["data"],expected["data"]) || throw(ArgumentError("route ground differs from candidate prefix"))
        branch=route_mode ? _candidate_route_branch(route_group,selected_routes[id],
            validated_route_resolver,ground,data["size_id"]) : nothing
        requires_cut=route_mode ? (branch!==nothing && branch["requires_spatial_cut"]) : true
        capability=capabilities(candidate,ground)
        reason = route_mode && branch===nothing ? "MODULAR_ROUTE_UNRESOLVED" :
            !get(capability,"common_basis_eigenvectors",false) ? "COMMON_BASIS_STATES_UNAVAILABLE" :
            requires_cut && !get(capability,"valid_cut",false) ? "CUT_GEOMETRY_NOT_AVAILABLE" :
            !get(capability,"resources_available",false) ? "RESOURCE_LIMIT" : nothing
        row=Dict{String,Any}("size_id"=>data["size_id"],"candidate_id"=>candidate["candidate_id"],
            "candidate_manifold_dimension"=>candidate["dimension"],"ground_space_artifact_id"=>id,
            "evaluation_state"=>reason===nothing ? "COMPLETED" : "NOT_RUN",
            "result_state"=>"UNRESOLVED","reason_code"=>reason,"result"=>nothing)
        if reason===nothing
            try
                row["result"]=route_mode ? callback((data["size_id"],id),ground,branch) :
                    callback((data["size_id"],id),ground)
                if row["result"] isa AbstractDict
                    row["result_state"]=get(row["result"],"result_state","UNRESOLVED")
                    row["reason_code"]=get(row["result"],"reason_code",nothing)
                end
            catch error
                error isa InterruptException && rethrow()
                row["evaluation_state"]="FAILED"
                row["reason_code"]="IMPLEMENTATION_FAILED"
                row["result_state"]="UNRESOLVED"
                # Exception text belongs to ignored run logs; never copy paths or host data.
                row["result"]=Dict("failure_kind"=>string(nameof(typeof(error))))
            end
        end
        push!(output,row)
    end
    return output
end

"""Execute the two declared candidate stages over sealed campaign outputs.

`persist` is the existing run writer: it returns a typed path/hash reference,
which is immediately read back. This adapter only binds these two stages;
it does not execute a solver or interpret other workflow components.
"""
function execute_candidate_workflow_stages(manifest, campaign_binding;
    repository_root, coverage_bindings, maximum_dimension, metadata_for, persist)
    stages = Dict(String(s["stage_id"]) => s for s in manifest["stages"])
    enumeration = stages["low_energy_manifold_candidates"]
    grounds_stage = stages["candidate_ground_spaces"]
    Set(enumeration["depends_on"]) == Set(["size_campaign", "per_size_spectrum_metrics"]) ||
        throw(ArgumentError("candidate enumeration must bind both campaign and spectrum metrics"))
    enumeration["component"] == grounds_stage["component"] == "low_energy_manifold_candidates" ||
        throw(ArgumentError("candidate stages require their registered component"))
    enumeration["entry_function"] == "enumerate_low_energy_manifolds" &&
        enumeration["executor_function"] == "execute_candidate_workflow_stages" &&
        grounds_stage["entry_function"] == "materialize_candidate_ground_spaces" &&
        grounds_stage["depends_on"] == ["low_energy_manifold_candidates"] ||
        throw(ArgumentError("candidate stage entrypoints or order differ from their contract"))
    inputs = enumeration["input_bindings"]
    inputs["spectrum"] == Dict("from_stage"=>"size_campaign", "artifact_type"=>"low-energy-spectrum-v1",
        "cardinality"=>"one_per_physical_size", "campaign_entry_field"=>"low_energy_spectrum_artifact_id") ||
        throw(ArgumentError("candidate spectrum input binding is incomplete"))
    inputs["coverage"] == Dict("from_stage"=>"per_size_spectrum_metrics", "artifact_type"=>"validation-report-v1",
        "check_id"=>"low_energy_coverage_v1", "source_control"=>"low_energy_coverage") ||
        throw(ArgumentError("candidate coverage input binding is incomplete"))
    inputs["execution_method"] == Dict("from_stage"=>"size_campaign", "artifact_type"=>"low-energy-spectrum-v1",
        "source_control"=>"execution_method", "same_source_as"=>"spectrum") ||
        throw(ArgumentError("candidate method must come from the same sealed spectrum"))
    root = realpath(repository_root)
    function read_sealed(reference)
        relative = String(reference["path"])
        isabspath(relative) && throw(ArgumentError("stage source paths must be repository relative"))
        path = normpath(joinpath(root, relative))
        inside(p) = startswith(p, root * Base.Filesystem.path_separator)
        inside(path) && isfile(path) && !islink(path) && inside(realpath(path)) ||
            throw(ArgumentError("stage source is missing or escapes the repository"))
        bytes = read(path)
        bytes2hex(sha256(bytes)) == reference["sha256"] || throw(ArgumentError("stage source hash differs"))
        artifact = JSON3.read(String(bytes), Dict{String,Any})
        for field in ("artifact_id", "artifact_type")
            haskey(reference, field) && artifact[field] != reference[field] &&
                throw(ArgumentError("stage source identity differs"))
        end
        haskey(reference, "artifact") && !isequal(reference["artifact"], artifact) &&
            throw(ArgumentError("stage binding differs from its sealed file"))
        return artifact
    end
    typed_ref(binding, artifact) = Dict("artifact_id"=>artifact["artifact_id"], "artifact_type"=>artifact["artifact_type"],
        "path"=>binding["path"], "sha256"=>binding["sha256"])
    function save(artifact)
        reference = persist(artifact)
        isequal(read_sealed(reference), artifact) || throw(ArgumentError("candidate stage output readback differs"))
        return merge(typed_ref(reference, artifact), Dict("artifact"=>artifact))
    end
    campaign = read_sealed(campaign_binding)
    campaign["artifact_type"] in ("ed-size-campaign-v1", "ed-size-campaign-v2") ||
        throw(ArgumentError("candidate stage requires a size campaign output"))
    campaign["data"]["model_snapshot_sha256"] == campaign["model_snapshot_sha256"] ||
        throw(ArgumentError("campaign model identity differs from its envelope"))
    entries = [e for e in campaign["data"]["entries"] if e["size_id"] in campaign["data"]["spectrum_size_set"]]
    length(unique(e["size_id"] for e in entries)) == length(entries) &&
        Set(e["size_id"] for e in entries) == Set(campaign["data"]["spectrum_size_set"]) ||
        throw(ArgumentError("campaign must provide one spectrum entry per physical size"))
    receipts = [read_sealed(binding) for binding in coverage_bindings]
    used_receipts = Set{String}()
    candidate_sets, ground_spaces = Any[], Any[]
    enumerate_stage = getfield(@__MODULE__, Symbol(enumeration["entry_function"]))
    materialize_stage = getfield(@__MODULE__, Symbol(grounds_stage["entry_function"]))
    for entry in sort(entries; by=e -> String(e["size_id"]))
        size_id = entry["size_id"]
        sources = filter(p -> p["artifact_type"] == inputs["spectrum"]["artifact_type"] &&
            p["artifact_id"] == entry[inputs["spectrum"]["campaign_entry_field"]], campaign["parent_artifacts"])
        length(sources) == 1 || throw(ArgumentError("campaign size lacks its unique spectrum parent"))
        spectrum_ref = only(sources)
        spectrum = read_sealed(spectrum_ref)
        spectrum["model_snapshot_sha256"] == campaign["model_snapshot_sha256"] &&
            spectrum["run_id"] == entry["run_id"] || throw(ArgumentError("campaign spectrum model or run differs"))
        coverage = _control(spectrum, inputs["coverage"]["source_control"])
        method = _control(spectrum, inputs["execution_method"]["source_control"])
        coverage === nothing && throw(ArgumentError("sealed spectrum lacks coverage controls"))
        method === nothing && throw(ArgumentError("sealed spectrum lacks execution method"))
        matches = [(index, report, check) for (index, report) in enumerate(receipts) for check in get(report["data"], "checks", Any[])
            if get(check, "check_id", nothing) == inputs["coverage"]["check_id"] &&
                get(get(check, "observed", Dict()), "size_id", nothing) == size_id]
        length(matches) == 1 || throw(ArgumentError("size requires one validated coverage record"))
        receipt_index, report, check = only(matches)
        report["artifact_type"] == report["schema_version"] == "validation-report-v1" &&
            report["producer"]["kind"] == "validator" && report["status"] == "PASS" && check["status"] == "PASS" &&
            report["data"]["outcome"] == "PASS" && report["data"]["cross_file_checks_passed"] === true &&
            report["model_snapshot_sha256"] == spectrum["model_snapshot_sha256"] ||
            throw(ArgumentError("coverage validation identity or status differs"))
        observed = check["observed"]
        observed["spectrum_artifact_id"] == spectrum["artifact_id"] && observed["spectrum_sha256"] == spectrum_ref["sha256"] &&
            isequal(observed["coverage_inputs"], coverage) && any(p -> isequal(p, spectrum_ref), report["parent_artifacts"]) ||
            throw(ArgumentError("coverage validation is not bound to the selected spectrum"))
        push!(used_receipts, report["artifact_id"])
        data = enumerate_stage(spectrum; size_id, maximum_dimension, execution_method=method)
        metadata = metadata_for(size_id, spectrum)
        candidates = candidate_set_envelope(data; metadata,
            parent_artifacts=[spectrum_ref, typed_ref(campaign_binding, campaign),
                typed_ref(coverage_bindings[receipt_index], report)])
        validate_candidate_set(candidates, spectrum)
        binding = save(candidates)
        push!(candidate_sets, binding)
        for ground in materialize_stage(candidates; metadata,
            parent_artifacts=[typed_ref(binding, candidates), spectrum_ref])
            validate_candidate_ground_space(ground, candidates, spectrum)
            push!(ground_spaces, save(ground))
        end
    end
    used_receipts == Set(r["artifact_id"] for r in receipts) || throw(ArgumentError("unused coverage validation supplied"))
    return (; candidate_sets, ground_spaces,
        executed_stages=["low_energy_manifold_candidates", "candidate_ground_spaces"])
end

end # module
