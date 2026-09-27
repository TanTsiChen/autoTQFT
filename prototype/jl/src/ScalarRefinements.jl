"""Complete exact scalar refinements of one verified braided parent.

This selected native consumer composes the existing character solver, exact
checkers, parent-stabilizer quotient and canonical identities. Its return is
mathematical data, not a persistent bundle, release or product authority.
Multiplicity-matrix refinements and compatible-metric existence are outside
this scalar scope. Original proposal bundles replay at their producing Git
revision; no writer, replay protocol or compatibility envelope lives here.
"""
module ScalarRefinements

include(joinpath(@__DIR__, "Verify.jl"))
include(joinpath(@__DIR__, "ExactIdeals.jl"))
include(joinpath(@__DIR__, "GaugeClasses.jl"))
const SpecIO = Verify.SpecIO
include(joinpath(@__DIR__, "ScalarIdentity.jl"))
import Nemo

export scalar_refinements, complete_character_system

const CanonicalIdentity = ScalarIdentity.CanonicalIdentity

_coordinate_key(child, labels) = CanonicalIdentity.canonical_json(
    [Verify.Exact.serialize_qqbar(child[label]) for label in labels])

function _verified_parent(document)
    get(document, "schema", nothing) == "spec@v3" &&
        get(document, "indexing", nothing) == "scalar@v1" &&
        get(document, "multiplicity_free", nothing) === true ||
        error("scalar refinements require an exact scalar spec@v3 parent")
    prepared = mktemp() do path, io
        write(io, CanonicalIdentity.canonical_json(document))
        close(io)
        Verify._prepare_scalar_braided_object(path)
    end
    prepared.fusion[1] == :PROVED && prepared.braided !== nothing &&
        prepared.braided[1] == :PROVED && prepared.object !== nothing ||
        error("refinement parent did not pass complete exact N/F/R verification")
    labels, unit, Nd, F, R = prepared.object.loaded.data
    fkeys, rkeys = GaugeClasses._scalar_parent_key_universe(labels, unit, Nd)
    all(haskey(F, k) for k in fkeys) && all(haskey(R, k) for k in rkeys) ||
        error("verified parent lacks explicit complete scalar F/R coordinates")
    # Lift the completely checked scalar parent once. All refinement predicates
    # use the same block representation as genuine-multiplicity parents; the
    # scalar tables remain the inputs to the scalar gauge/identity algorithms.
    (; labels, unit, Nd, fkeys, rkeys,
       F=Dict{NTuple{6,String},Nemo.QQBarFieldElem}(k => F[k] for k in fkeys),
       R=Dict{NTuple{3,String},Nemo.QQBarFieldElem}(k => R[k] for k in rkeys),
       FM=Dict(k => Dict((1,1,1,1) => F[k]) for k in fkeys),
       RM=Dict(k => Dict((1,1) => R[k]) for k in rkeys),
       Nrows=[Any[a,b,c,BigInt(v)] for ((a,b,c),v) in sort!(collect(Nd); by=first) if v > 0])
end

"""Extract and independently check a complete finite labelled character set.

This algebraic operation also serves multiplicity-bearing character equations;
it does not supply the scalar parent's identity/lineage for a matrix category.
"""
function complete_character_system(labels, equations; progress=nothing)
    A, constants, input_error = Verify.refinement_character_matrix(labels, equations)
    input_error === nothing || return (
        status=:INPUT_INVALID, solutions=Dict{String,Nemo.QQBarFieldElem}[],
        evidence=Dict{String,Any}("detail"=>input_error[2]))
    proposal = ExactIdeals.solve_character_system(A, constants; progress=progress)
    solutions = [Dict(zip(labels, values)) for values in proposal.solutions]
    proposal.status in (:SOLVED, :EMPTY) ||
        return (status=proposal.status, solutions=solutions, evidence=proposal.evidence)
    ExactIdeals.emit_progress(progress, "character_verification_start", 1, length(equations), 0, 0;
                              candidate_count=length(solutions))
    replay = Verify.verify_refinement_character_solution_list(labels, equations, solutions)
    ExactIdeals.emit_progress(progress, "character_verification_returned", 1, length(equations), 0, 0;
                              outcome=replay[1], candidate_count=length(solutions))
    evidence = merge(proposal.evidence, Dict{String,Any}("replay"=>replay))
    if replay[1] != :PROVED
        evidence["detail"] = "extracted character points failed independent replay"
    end
    (status=replay[1] == :PROVED ? proposal.status : :UNRESOLVED,
     solutions=solutions, evidence=evidence)
end

function _solve_complete_refinement(labels, equations, name)
    result = complete_character_system(labels, equations)
    result.status in (:SOLVED, :EMPTY) ||
        error("$name refinement did not yield a finite complete set: $(result.status)")
    replay = get(result.evidence, "replay", nothing)
    replay isa Tuple && replay[1] == :PROVED ||
        error("$name refinement lacks exact completeness replay")
    solutions = sort!(collect(result.solutions); by=c -> _coordinate_key(c, labels))
    point_count = BigInt(result.evidence["point_count"])
    smith_invariants = BigInt.(get(result.evidence, "smith_invariants", BigInt[]))
    if result.status == :SOLVED
        !isempty(solutions) && point_count == length(solutions) &&
            all(>(0), smith_invariants) && prod(smith_invariants; init=BigInt(1)) == point_count ||
            error("$name Smith evidence does not bind the complete exact solution list")
    else
        isempty(solutions) && point_count == 0 && isempty(smith_invariants) ||
            error("$name empty refinement evidence is inconsistent")
    end
    (; solutions, point_count, smith_invariants)
end

function _assert_same_exact_child_set(left, right, labels)
    left_keys = [_coordinate_key(c, labels) for c in left]
    right_keys = [_coordinate_key(c, labels) for c in right]
    # Equality of sets alone would silently admit duplicate raw solutions.
    length(Set(left_keys)) == length(left_keys) == length(right_keys) ==
        length(Set(right_keys)) && Set(left_keys) == Set(right_keys) ||
        error("direct and Drinfeld-induced pivotal sets disagree or repeat children")
    true
end

function _group_children(kind, children, classification, parents, stabilizer_order)
    length(getproperty(parents, kind).minimizers) == stabilizer_order ||
        error("canonical parent minimizers disagree with its exact stabilizer")
    length(children) == length(classification) || error("child classifications are incomplete")
    by_id = Dict{String,Dict{String,Any}}()
    for (i, child) in enumerate(children)
        identity = ScalarIdentity.refinement_child_identity(kind, child, parents)
        id = String(identity["id"])
        if haskey(by_id, id)
            CanonicalIdentity.compare_identity_for_write(by_id[id]["identity"], identity)
            by_id[id]["classification"] == classification[i] ||
                error("one child orbit has inconsistent structural classification")
            push!(by_id[id]["raw_members"], i)
        else
            by_id[id] = Dict("identity" => identity, "classification" => classification[i],
                "raw_members" => [i])
        end
    end
    [by_id[id] for id in sort!(collect(keys(by_id)))]
end

function _check_partition(groups, orbits, count)
    members = [Int(i) for g in groups for i in g["raw_members"]]
    sort!(members) == collect(1:count) &&
        Set(Tuple(sort!(copy(g["raw_members"]))) for g in groups) ==
        Set(Tuple(sort!(Int.(copy(o)))) for o in orbits) ||
        error("child identities disagree with the complete independent orbit partition")
    true
end

function _check_lineage(lineage, balanced_groups, pivotal_groups)
    bmap = Dict(i => g for g in balanced_groups for i in g["raw_members"])
    pmap = Dict(i => g for g in pivotal_groups for i in g["raw_members"])
    seen = Set{String}()
    for edge in lineage["orbit_lineage_witnesses"]
        pairs = edge["raw_lineage_members"]
        isempty(pairs) && error("lineage edge has no raw member")
        b = bmap[Int(first(pairs)["balanced_child"])]
        p = pmap[Int(first(pairs)["induced_pivotal_child"])]
        all(bmap[Int(x["balanced_child"])] === b &&
            pmap[Int(x["induced_pivotal_child"])] === p for x in pairs) ||
            error("lineage edge crosses canonical child identity orbits")
        id = String(b["identity"]["id"])
        id in seen && error("balanced child orbit has multiple lineage edges")
        push!(seen, id)
        b["classification"]["ribbon"] == p["classification"]["spherical"] ||
            error("ribbon and induced-pivotal spherical classifications disagree")
    end
    length(seen) == length(balanced_groups) || error("lineage omits a balanced orbit")
    true
end

scalar_refinements(path::AbstractString) = scalar_refinements(Verify.load_spec_document(path))

"""Fully check the parent, enumerate both finite child sets, and quotient.

Raw pivotal coordinates use the matching balanced child's Drinfeld image,
after equality with the independently solved complete pivotal set is proved.
All non-ribbon balanced children remain present. An unresolved solve/check
raises an error; it is neither an empty child set nor a nonexistence result.
"""
function scalar_refinements(document::AbstractDict)
    parent = _verified_parent(document)
    labels, unit, Nd, F, R = parent.labels, parent.unit, parent.Nd, parent.F, parent.R
    pivotal_system = Verify.pivotal_character_system_v2(labels, unit, Nd, parent.FM)
    balancing_system = Verify.balancing_character_system_v2(labels, unit, Nd, parent.RM)
    pivotal_system[1] == :PROVED && balancing_system[1] == :PROVED ||
        error("complete refinement character systems did not reconstruct")
    pivotal = _solve_complete_refinement(labels, pivotal_system[3]["equations"], "pivotal")
    balanced = _solve_complete_refinement(labels, balancing_system[3]["equations"], "balanced")
    forgetful = GaugeClasses.classify_refinement_stabilizer_forgetful_map(
        F, R, parent.fkeys, parent.rkeys, labels, unit, Nd)
    get(forgetful, "certified", false) || error("parent-stabilizer inclusion did not certify")
    action = Verify.verify_balanced_pivotal_action_equivariance_v2(
        labels, unit, Nd, parent.FM, parent.RM, balanced.solutions,
        forgetful["braided_stabilizer_label_actions"])
    action[1] == :PROVED || error("complete Drinfeld action-equivariance replay failed")
    induced = action[3]["induced_pivotal_coordinates"]
    _assert_same_exact_child_set(pivotal.solutions, induced, labels)
    lineage = GaugeClasses.classify_refinement_lineage_orbit_map(
        F, R, parent.fkeys, parent.rkeys, labels, unit, Nd, balanced.solutions, induced,
        action[3]["raw_balanced_to_induced_pivotal_witnesses"])
    get(lineage, "certified", false) || error("refinement lineage did not descend to orbits")
    pivotal_checks = [Verify.verify_pivotal_refinement_v2(labels, unit, Nd, parent.FM, c) for c in induced]
    balanced_checks = [Verify.verify_balanced_refinement_v2(labels, unit, Nd, parent.RM, c) for c in balanced.solutions]
    all(c -> c[1] == :PROVED, pivotal_checks) && all(c -> c[1] == :PROVED, balanced_checks) ||
        error("a refinement child failed exact replay")
    spherical = Bool[c[3]["spherical"] for c in pivotal_checks]
    ribbon = Bool[c[3]["ribbon"] for c in balanced_checks]
    parents = ScalarIdentity.refinement_identity_context(labels, unit, parent.Nrows, F, R)
    pivotal_groups = _group_children(:pivotal, induced, [Dict("spherical" => x) for x in spherical],
        parents, length(forgetful["fusion_stabilizer_label_actions"]))
    balanced_groups = _group_children(:balanced, balanced.solutions, [Dict("ribbon" => x) for x in ribbon],
        parents, length(forgetful["braided_stabilizer_label_actions"]))
    _check_partition(pivotal_groups, lineage["induced_pivotal_child_orbits"], length(induced))
    _check_partition(balanced_groups, lineage["balanced_child_orbits"], length(balanced.solutions))
    _check_lineage(lineage, balanced_groups, pivotal_groups)
    (; labels, parents=(fusion=parents.pivotal.identity, braided=parents.balanced.identity),
       pivotal=(coordinates=induced, spherical, groups=pivotal_groups,
           point_count=pivotal.point_count, smith_invariants=pivotal.smith_invariants),
       balanced=(coordinates=balanced.solutions, ribbon, groups=balanced_groups,
           point_count=balanced.point_count, smith_invariants=balanced.smith_invariants),
       forgetful, lineage)
end

end
