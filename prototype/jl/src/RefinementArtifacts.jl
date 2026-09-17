"""Proposal-only persistent scalar categorical-refinement artifacts.

This module closes the local persistence gap in accepted ADR 0022 without
granting product authority.  A bundle is built only from an exact scalar
``spec@v3`` parent which independently passes the full pentagon and hexagon
checkers.  It then reconstructs both complete Laurent-character child sets,
replays the exact Smith counts, proves the braided-to-pivotal Drinfeld
lineage and parent-stabilizer equivariance, quotients by the exact parent
stabilizers, and binds all scientific objects through the proposal-only
ADR 0023 identity registry.

Raw array indices occur only in replay diagnostics.  Child identities use
the complete orbit of exact simple-label coordinates under all canonical
parent minimizers, so neither a solver order nor an arbitrarily selected
orbit representative becomes scientific identity.
"""
module RefinementArtifacts

include(joinpath(@__DIR__, "Solve.jl"))
include(joinpath(@__DIR__, "GaugeClasses.jl"))
include(joinpath(@__DIR__, "SpecIO.jl"))
include(joinpath(@__DIR__, "ScalarIdentity.jl"))
using .Solve, .GaugeClasses, .ScalarIdentity
import Nemo

export build_scalar_refinement_artifact,
       replay_scalar_refinement_artifact,
       write_scalar_refinement_artifact,
       load_scalar_refinement_artifact,
       canonical_scalar_refinement_child_identity

const Verify = Solve.Verify
const CanonicalIdentity = ScalarIdentity.CanonicalIdentity
const IdentityDomainRegistry = ScalarIdentity.IdentityDomainRegistry
const QQBAR = Nemo.QQBarField()

const ARTIFACT_SCHEMA =
    "scalar-refinement-bundle@proposal-v1"
const CHILD_KEY_SCHEMA =
    "categorical-refinement-child-key@v1"
const COMPLETENESS_BODY_SCHEMA =
    "scalar-refinement-completeness-body@v1"
const LINEAGE_BODY_SCHEMA =
    "balanced-induced-pivotal-lineage-edge-body@v1"
const IDENTITY_REFERENCE_SCHEMA =
    "canonical-identity-reference@v1"
const COORDINATE_CONVENTION =
    "simple-label-scalars-pullback@v1"
const CANONICAL_CHILD_ORBIT =
    "canonical-parent-signature-minimizer-orbit@v1"
const AUTHORITY_SCOPE =
    "proposal_only_exact_scalar_parent_bound"

const PIVOTAL_CHILD_PROFILE = (
    object_kind = "categorical_refinement_child",
    identity_profile = "pivotal-refinement-child-key@v1",
    equivalence_ruleset =
        "equivalence@v1-parent-stabilizer@v1",
    canonicalizer = CanonicalIdentity.CANONICALIZER,
)
const BALANCED_CHILD_PROFILE = (
    object_kind = "categorical_refinement_child",
    identity_profile = "balanced-refinement-child-key@v1",
    equivalence_ruleset =
        "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1",
    canonicalizer = CanonicalIdentity.CANONICALIZER,
)
const COMPLETENESS_PROFILE = (
    object_kind = "refinement_completeness_artifact",
    identity_profile = COMPLETENESS_BODY_SCHEMA,
    equivalence_ruleset =
        "exact-refinement-completeness-body@v1",
    canonicalizer = CanonicalIdentity.CANONICALIZER,
)
const LINEAGE_PROFILE = (
    object_kind = "refinement_lineage_edge",
    identity_profile = LINEAGE_BODY_SCHEMA,
    equivalence_ruleset =
        "exact-parent-child-bound-lineage@v1",
    canonicalizer = CanonicalIdentity.CANONICALIZER,
)

_exact_copy(value) =
    CanonicalIdentity.loads_exact_json(
        CanonicalIdentity.canonical_json(value))

function _identity_reference(identity)
    CanonicalIdentity.validate_identity(identity)
    canonical = _exact_copy(identity)
    Dict{String,Any}(
        "schema" => IDENTITY_REFERENCE_SCHEMA,
        "id" => canonical["id"],
        "canonical_identity" => canonical)
end

function _validate_identity_reference(reference)
    reference isa AbstractDict &&
        Set(String.(keys(reference))) ==
            Set(["schema", "id", "canonical_identity"]) &&
        get(reference, "schema", nothing) ==
            IDENTITY_REFERENCE_SCHEMA &&
        get(reference, "id", nothing) isa AbstractString ||
        error("invalid canonical identity reference")
    identity =
        CanonicalIdentity.validate_identity(
            reference["canonical_identity"])
    reference["id"] == identity["id"] ||
        error("identity reference address/envelope mismatch")
    reference
end

_serialize_exact(value) =
    Verify.Exact.serialize_qqbar(value)

function _coordinate_vector(child, labels)
    [
        _serialize_exact(child[label])
        for label in labels
    ]
end

_coordinate_key(child, labels) =
    CanonicalIdentity.canonical_json(
        _coordinate_vector(child, labels))

function _sort_solutions(solutions, labels)
    out = collect(solutions)
    sort!(out; by = child -> _coordinate_key(child, labels))
    out
end

function _canonical_sparse_fusion_rows(Nd)
    [
        Any[a, b, c, BigInt(value)]
        for ((a, b, c), value) in
            sort!(collect(Nd); by = pair -> pair[1])
        if value > 0
    ]
end

function _compact_parent_tables(labels, unit, Nd, F, R)
    fkeys, rkeys =
        GaugeClasses._scalar_parent_key_universe(
            labels, unit, Nd)
    all(haskey(F, key) for key in fkeys) ||
        error("verified scalar parent lacks a complete explicit F universe")
    all(haskey(R, key) for key in rkeys) ||
        error("verified scalar parent lacks a complete explicit R universe")
    compact_F = Dict{NTuple{6,String},Nemo.QQBarFieldElem}(
        key => F[key] for key in fkeys)
    compact_R = Dict{NTuple{3,String},Nemo.QQBarFieldElem}(
        key => R[key] for key in rkeys)
    compact_F, compact_R, fkeys, rkeys
end

function _with_parent_document(callback, document)
    canonical = CanonicalIdentity.canonical_json(document)
    mktemp() do path, io
        write(io, canonical)
        close(io)
        callback(path)
    end
end

function _verified_scalar_parent(document)
    document isa AbstractDict ||
        error("scalar refinement parent must be an exact spec document")
    get(document, "schema", nothing) == "spec@v3" &&
        get(document, "indexing", nothing) == "scalar@v1" &&
        get(document, "multiplicity_free", nothing) === true ||
        error(
            "scalar refinement artifact requires exact scalar spec@v3")
    _with_parent_document(document) do path
        prepared = Verify._prepare_scalar_braided_object(path)
        fusion = prepared.fusion
        fusion[1] == :PROVED ||
            error(
                "refinement parent did not pass the exact fusion checker: " *
                string(fusion[1]))
        braided = prepared.braided
        braided === nothing &&
            error("refinement parent does not supply exact braiding data")
        braided[1] == :PROVED ||
            error(
                "refinement parent did not pass the exact braided checker: " *
                string(braided[1]))
        prepared.object === nothing &&
            error("proved braided parent has no process-local proof state")
        labels, unit, Nd, F, R = prepared.object.loaded.data
        compact_F, compact_R, fkeys, rkeys =
            _compact_parent_tables(
                labels, unit, Nd, F, R)
        (
            document = _exact_copy(document),
            labels = labels,
            unit = unit,
            Nd = Nd,
            Nrows = _canonical_sparse_fusion_rows(Nd),
            F = compact_F,
            R = compact_R,
            fkeys = fkeys,
            rkeys = rkeys,
            fusion_verdict = fusion,
            braided_verdict = braided,
        )
    end
end

function _parent_signature_candidates(
        kind, F, R, context)
    kind in (:pivotal, :balanced) ||
        error("unsupported scalar refinement child kind")
    canonical_F =
        ScalarIdentity._pull_f_to_canonical(F, context)
    canonical_R =
        kind == :balanced ?
            ScalarIdentity._pull_r_to_canonical(R, context) :
            nothing
    matrix =
        kind == :pivotal ?
            context.fmatrix :
            context.joint_matrix
    matrix === nothing &&
        error(
            "balanced refinement identity requires a commutative based ring")
    values(Ftable, Rtable = nothing) =
        kind == :pivotal ?
            Nemo.QQBarFieldElem[
                Ftable[key] for key in context.fkeys] :
            vcat(
                Nemo.QQBarFieldElem[
                    Ftable[key] for key in context.fkeys],
                Nemo.QQBarFieldElem[
                    Rtable[key] for key in context.rkeys])
    cache = Dict{String,Any}()
    candidates = [
        begin
            relabeled_F =
                GaugeClasses.relabel_table(
                    canonical_F, context.fkeys, sigma)
            relabeled_R =
                kind == :balanced ?
                    GaugeClasses.relabel_r_table(
                        canonical_R,
                        context.rkeys,
                        sigma) :
                    nothing
            signature =
                ScalarIdentity._canonical_lattice_signature(
                    values(relabeled_F, relabeled_R),
                    matrix, cache)
            (
                sigma = sigma,
                serialized =
                    ScalarIdentity._serialize_signature(
                        signature),
            )
        end
        for sigma in context.automorphisms
    ]
    isempty(candidates) &&
        error("canonical based ring has no exact automorphism")
    minimum_signature =
        minimum(candidate.serialized for candidate in candidates)
    expected =
        kind == :pivotal ?
            ScalarIdentity._f_orbit_signature(F, context).serialized :
            ScalarIdentity._joint_orbit_signature(F, R, context).serialized
    minimum_signature == expected ||
        error("canonical parent signature minimizer disagrees with spine identity")
    minimum_signature, [
        candidate.sigma
        for candidate in candidates
        if candidate.serialized == minimum_signature
    ]
end

function _canonical_child_identity_data(
        kind, child, labels, unit, Nd, F, R)
    kind in (:pivotal, :balanced) ||
        error("unsupported scalar refinement child kind")
    child isa AbstractDict &&
        Set(keys(child)) == Set(labels) &&
        all(
            value -> value isa Nemo.QQBarFieldElem &&
                     !iszero(value),
            values(child)) ||
        error(
            "refinement child must contain one nonzero exact coordinate per simple label")
    Nrows = _canonical_sparse_fusion_rows(Nd)
    context =
        ScalarIdentity._orbit_context(
            labels, unit, Nrows)
    signature, minimizers =
        _parent_signature_candidates(
            kind, F, R, context)
    canonical_child = Dict(
        canonical_label =>
            child[context.canonical_to_source[canonical_label]]
        for canonical_label in context.labels)
    coordinate_sets = Dict{String,Any}()
    for sigma in minimizers
        image = Dict(
            label => canonical_child[sigma[label]]
            for label in context.labels)
        coordinates =
            _coordinate_vector(image, context.labels)
        coordinate_sets[
            CanonicalIdentity.canonical_json(coordinates)] =
                coordinates
    end
    orbit = [
        coordinate_sets[key]
        for key in sort!(collect(keys(coordinate_sets)))
    ]
    parent_identity = if kind == :pivotal
        ScalarIdentity._mint_spine_identity(
            "F", context.based_ring_identity;
            f_signature = signature)
    else
        fsignature =
            ScalarIdentity._f_orbit_signature(F, context).serialized
        ScalarIdentity._mint_spine_identity(
            "R", context.based_ring_identity;
            f_signature = fsignature,
            joint_signature = signature)
    end
    profile =
        kind == :pivotal ?
            PIVOTAL_CHILD_PROFILE :
            BALANCED_CHILD_PROFILE
    payload = Dict{String,Any}(
        "schema" => CHILD_KEY_SCHEMA,
        "kind" => String(kind),
        "coordinate_convention" =>
            COORDINATE_CONVENTION,
        "canonicalization" =>
            CANONICAL_CHILD_ORBIT,
        "equivalence_ruleset" =>
            profile.equivalence_ruleset,
        "canonical_labels" => copy(context.labels),
        "parent" => _identity_reference(parent_identity),
        "canonical_parent_minimizer_coordinate_orbit" =>
            orbit)
    identity =
        IdentityDomainRegistry.mint_registered_identity(
            ScalarIdentity.IDENTITY_DOMAIN_REGISTRY,
            profile,
            payload;
            expected_registry_sha256 =
                ScalarIdentity.IDENTITY_DOMAIN_REGISTRY_SHA256)
    (
        identity = identity,
        parent_identity = parent_identity,
        parent_signature = signature,
        parent_minimizer_count = length(minimizers),
        coordinate_orbit_size = length(orbit),
    )
end

"""Mint one proposal-only exact scalar child identity relative to its parent.

This primitive owns identity only.  It does not check the pentagon, hexagons,
or completeness of the child set; product callers must use the full bundle
builder, whose parent and completeness checks are mandatory.
"""
function canonical_scalar_refinement_child_identity(
        kind, child, labels, unit, Nd, F;
        R = Dict{
            NTuple{3,String},
            Nemo.QQBarFieldElem}())
    symbol =
        kind isa Symbol ?
            kind :
            Symbol(String(kind))
    _canonical_child_identity_data(
        symbol, child, labels, unit, Nd, F, R).identity
end

function _solve_complete_refinement(
        labels, equations, name)
    result =
        Solve.solve_refinement_character_system(
            labels, equations)
    result.status in (:SOLVED, :EMPTY) ||
        error(
            "$name refinement system did not yield a finite complete set: " *
            string(result.status))
    replay = get(result.evidence, "replay", nothing)
    replay isa Tuple && replay[1] == :PROVED ||
        error("$name refinement solver result lacks exact completeness replay")
    solutions =
        _sort_solutions(
            result.solutions, labels)
    point_count =
        BigInt(result.evidence["point_count"])
    smith_invariants =
        BigInt.(
            get(
                result.evidence,
                "smith_invariants",
                BigInt[]))
    if result.status == :SOLVED
        !isempty(solutions) &&
            point_count == length(solutions) &&
            all(>(0), smith_invariants) &&
            prod(
                smith_invariants;
                init = BigInt(1)) ==
                point_count ||
            error(
                "$name refinement Smith evidence does not bind the complete exact solution list")
    else
        isempty(solutions) &&
            point_count == 0 &&
            isempty(smith_invariants) ||
            error(
                "$name empty refinement evidence is internally inconsistent")
    end
    (
        solutions = solutions,
        point_count = point_count,
        smith_invariants = smith_invariants,
    )
end

function _assert_same_exact_child_set(
        left, right, labels)
    left_keys =
        Set(_coordinate_key(child, labels) for child in left)
    right_keys =
        Set(_coordinate_key(child, labels) for child in right)
    left_keys == right_keys ||
        error(
            "direct pivotal enumeration and Drinfeld-induced pivotal set disagree")
    true
end

function _same_partition(groups, orbits)
    left = Set(
        Tuple(sort!(copy(group["raw_members"])))
        for group in groups)
    right = Set(
        Tuple(sort!(Int.(copy(orbit))))
        for orbit in orbits)
    left == right
end

function _group_child_identities(
        kind, children, classifications,
        parent, parent_stabilizer_order)
    by_id = Dict{String,Dict{String,Any}}()
    for (index, child) in enumerate(children)
        data =
            _canonical_child_identity_data(
                kind, child,
                parent.labels, parent.unit, parent.Nd,
                parent.F, parent.R)
        data.parent_minimizer_count ==
            parent_stabilizer_order ||
            error(
                "canonical parent minimizers do not match the exact parent stabilizer order")
        identity = data.identity
        id = String(identity["id"])
        if haskey(by_id, id)
            CanonicalIdentity.compare_identity_for_write(
                by_id[id]["identity"], identity)
            by_id[id]["classification"] ==
                classifications[index] ||
                error(
                    "one exact child orbit has inconsistent structural classification")
            push!(by_id[id]["raw_members"], index)
        else
            by_id[id] = Dict{String,Any}(
                "identity" => identity,
                "classification" =>
                    classifications[index],
                "raw_members" => [index])
        end
    end
    [
        by_id[id]
        for id in sort!(collect(keys(by_id)))
    ]
end

function _child_group_map(groups)
    out = Dict{Int,Dict{String,Any}}()
    for group in groups, member in group["raw_members"]
        haskey(out, member) &&
            error("raw refinement child occurs in multiple identity groups")
        out[member] = group
    end
    out
end

function _lineage_identities(
        lineage_orbits, balanced_groups, pivotal_groups,
        fusion_parent_identity, braided_parent_identity)
    balanced_group_of =
        _child_group_map(balanced_groups)
    pivotal_group_of =
        _child_group_map(pivotal_groups)
    identities = Any[]
    seen_balanced_ids = Set{String}()
    for edge in lineage_orbits["orbit_lineage_witnesses"]
        pairs = edge["raw_lineage_members"]
        isempty(pairs) &&
            error("lineage orbit edge has no raw member")
        first_pair = first(pairs)
        balanced_group =
            balanced_group_of[
                Int(first_pair["balanced_child"])]
        pivotal_group =
            pivotal_group_of[
                Int(first_pair["induced_pivotal_child"])]
        all(
            balanced_group_of[Int(pair["balanced_child"])] ===
                balanced_group &&
            pivotal_group_of[Int(pair["induced_pivotal_child"])] ===
                pivotal_group
            for pair in pairs) ||
            error(
                "one quotient lineage edge crosses child identity orbits")
        balanced_identity = balanced_group["identity"]
        pivotal_identity = pivotal_group["identity"]
        balanced_id = String(balanced_identity["id"])
        balanced_id in seen_balanced_ids &&
            error(
                "one balanced child identity has multiple lineage edges")
        push!(seen_balanced_ids, balanced_id)
        ribbon =
            Bool(balanced_group["classification"]["ribbon"])
        spherical =
            Bool(pivotal_group["classification"]["spherical"])
        ribbon == spherical ||
            error(
                "ribbon and induced-pivotal spherical classifications disagree")
        payload = Dict{String,Any}(
            "schema" => LINEAGE_BODY_SCHEMA,
            "drinfeld_lineage_convention" =>
                Verify.DRINFELD_LINEAGE_CONVENTION,
            "fusion_parent" =>
                _identity_reference(fusion_parent_identity),
            "braided_parent" =>
                _identity_reference(braided_parent_identity),
            "balanced_child" =>
                _identity_reference(balanced_identity),
            "induced_pivotal_child" =>
                _identity_reference(pivotal_identity),
            "balanced_ribbon" => ribbon,
            "induced_pivotal_spherical" => spherical,
            "ribbon_spherical_agreement" => true)
        push!(
            identities,
            IdentityDomainRegistry.mint_registered_identity(
                ScalarIdentity.IDENTITY_DOMAIN_REGISTRY,
                LINEAGE_PROFILE,
                payload;
                expected_registry_sha256 =
                    ScalarIdentity.IDENTITY_DOMAIN_REGISTRY_SHA256))
    end
    length(seen_balanced_ids) == length(balanced_groups) ||
        error(
            "lineage identities do not cover every balanced child orbit")
    sort!(identities; by = identity -> String(identity["id"]))
end

function _raw_pivotal_records(
        children, groups, labels)
    group_of = _child_group_map(groups)
    [
        Dict{String,Any}(
            "raw_index" => index,
            "coordinates" => _coordinate_vector(child, labels),
            "child" =>
                _identity_reference(
                    group_of[index]["identity"]),
            "spherical" =>
                Bool(
                    group_of[index][
                        "classification"]["spherical"]))
        for (index, child) in enumerate(children)
    ]
end

function _raw_balanced_records(
        balanced, pivotal, balanced_groups,
        pivotal_groups, labels)
    balanced_group_of =
        _child_group_map(balanced_groups)
    pivotal_group_of =
        _child_group_map(pivotal_groups)
    [
        Dict{String,Any}(
            "raw_index" => index,
            "coordinates" =>
                _coordinate_vector(
                    balanced[index], labels),
            "child" =>
                _identity_reference(
                    balanced_group_of[index]["identity"]),
            "ribbon" =>
                Bool(
                    balanced_group_of[index][
                        "classification"]["ribbon"]),
            "induced_pivotal_coordinates" =>
                _coordinate_vector(
                    pivotal[index], labels),
            "induced_pivotal_child" =>
                _identity_reference(
                    pivotal_group_of[index]["identity"]),
            "induced_pivotal_spherical" =>
                Bool(
                    pivotal_group_of[index][
                        "classification"]["spherical"]))
        for index in eachindex(balanced)
    ]
end

_identity_references(groups) = [
    _identity_reference(group["identity"])
    for group in groups
]

function _classified_identity_references(
        groups, field)
    [
        _identity_reference(group["identity"])
        for group in groups
        if Bool(group["classification"][field])
    ]
end

function _completeness_identity(
        fusion_parent_identity,
        braided_parent_identity,
        pivotal_solution,
        balancing_solution,
        pivotal_groups,
        balanced_groups,
        lineage_identities,
        fusion_stabilizer_order,
        braided_stabilizer_order)
    payload = Dict{String,Any}(
        "schema" => COMPLETENESS_BODY_SCHEMA,
        "authority_scope" => AUTHORITY_SCOPE,
        "product_authority" => false,
        "parent" => Dict{String,Any}(
            "fusion" =>
                _identity_reference(
                    fusion_parent_identity),
            "braided" =>
                _identity_reference(
                    braided_parent_identity)),
        "exact_rules" => Dict{String,Any}(
            "parent_value_contract" =>
                "spec@v3-real_imag_lex_exact@v1",
            "fusion_parent_equivalence" =>
                "equivalence@v1",
            "braided_parent_equivalence" =>
                GaugeClasses.JOINT_GAUGE_RULESET,
            "child_coordinate_convention" =>
                COORDINATE_CONVENTION,
            "child_canonicalization" =>
                CANONICAL_CHILD_ORBIT,
            "drinfeld_lineage_convention" =>
                Verify.DRINFELD_LINEAGE_CONVENTION),
        "pivotal" => Dict{String,Any}(
            "smith_invariants" =>
                pivotal_solution.smith_invariants,
            "raw_child_count" =>
                pivotal_solution.point_count,
            "parent_stabilizer_order" =>
                fusion_stabilizer_order,
            "quotient_child_count" =>
                length(pivotal_groups),
            "children" =>
                _identity_references(
                    pivotal_groups),
            "spherical_children" =>
                _classified_identity_references(
                    pivotal_groups, "spherical")),
        "balanced" => Dict{String,Any}(
            "smith_invariants" =>
                balancing_solution.smith_invariants,
            "raw_child_count" =>
                balancing_solution.point_count,
            "parent_stabilizer_order" =>
                braided_stabilizer_order,
            "quotient_child_count" =>
                length(balanced_groups),
            "children" =>
                _identity_references(
                    balanced_groups),
            "ribbon_children" =>
                _classified_identity_references(
                    balanced_groups, "ribbon")),
        "lineage_edges" => [
            _identity_reference(identity)
            for identity in lineage_identities],
        "certified_claims" => Dict{String,Any}(
            "fusion_parent_exactly_verified" => true,
            "braided_parent_exactly_verified" => true,
            "pivotal_raw_set_smith_complete" => true,
            "balanced_raw_set_smith_complete" => true,
            "direct_and_induced_pivotal_sets_equal" => true,
            "parent_stabilizer_forgetful_inclusion" => true,
            "drinfeld_action_equivariance_complete" => true,
            "child_parent_stabilizer_quotients_replayed" => true,
            "lineage_orbit_descent_replayed" => true))
    IdentityDomainRegistry.mint_registered_identity(
        ScalarIdentity.IDENTITY_DOMAIN_REGISTRY,
        COMPLETENESS_PROFILE,
        payload;
        expected_registry_sha256 =
            ScalarIdentity.IDENTITY_DOMAIN_REGISTRY_SHA256)
end

function _normalized_quotient_groups(groups)
    [
        Dict{String,Any}(
            "identity" => group["identity"],
            "classification" =>
                group["classification"],
            "raw_members" =>
                Int.(group["raw_members"]))
        for group in groups
    ]
end

"""Build the complete proposal-only scalar refinement bundle for one parent."""
function build_scalar_refinement_artifact(spec_path::AbstractString)
    document =
        Verify.load_spec_document(spec_path)
    build_scalar_refinement_artifact(document)
end

function build_scalar_refinement_artifact(document::AbstractDict)
    parent = _verified_scalar_parent(document)
    labels, unit, Nd =
        parent.labels, parent.unit, parent.Nd

    pivotal_system =
        Verify.pivotal_character_system(
            labels, unit, Nd, parent.F)
    pivotal_system[1] == :PROVED ||
        error(
            "complete pivotal character system did not reconstruct")
    pivotal_solution =
        _solve_complete_refinement(
            labels,
            pivotal_system[3]["equations"],
            "pivotal")

    balancing_system =
        Verify.balancing_character_system(
            labels, unit, Nd, parent.R)
    balancing_system[1] == :PROVED ||
        error(
            "complete balancing character system did not reconstruct")
    balancing_solution =
        _solve_complete_refinement(
            labels,
            balancing_system[3]["equations"],
            "balancing")

    forgetful =
        GaugeClasses.classify_refinement_stabilizer_forgetful_map(
            parent.F, parent.R,
            parent.fkeys, parent.rkeys,
            labels, unit, Nd)
    get(forgetful, "certified", false) ||
        error(
            "exact parent-stabilizer forgetful inclusion did not certify")
    fusion_stabilizer_order =
        length(
            forgetful[
                "fusion_stabilizer_label_actions"])
    braided_stabilizer_order =
        length(
            forgetful[
                "braided_stabilizer_label_actions"])

    action_lineage =
        Verify.verify_balanced_pivotal_action_equivariance(
            labels, unit, Nd, parent.F, parent.R,
            balancing_solution.solutions,
            forgetful[
                "braided_stabilizer_label_actions"])
    action_lineage[1] == :PROVED ||
        error(
            "complete Drinfeld action-equivariance replay failed: " *
            string(action_lineage[1]))
    induced_pivotal =
        action_lineage[3][
            "induced_pivotal_coordinates"]
    _assert_same_exact_child_set(
        pivotal_solution.solutions,
        induced_pivotal,
        labels)

    lineage_orbits =
        GaugeClasses.classify_refinement_lineage_orbit_map(
            parent.F, parent.R,
            parent.fkeys, parent.rkeys,
            labels, unit, Nd,
            balancing_solution.solutions,
            induced_pivotal,
            action_lineage[3][
                "raw_balanced_to_induced_pivotal_witnesses"])
    get(lineage_orbits, "certified", false) ||
        error(
            "exact refinement lineage did not descend to parent-stabilizer orbits")

    pivotal_checks = [
        Verify.verify_pivotal_refinement(
            labels, unit, Nd, parent.F, child)
        for child in induced_pivotal
    ]
    all(check -> check[1] == :PROVED, pivotal_checks) ||
        error("an induced pivotal child failed exact replay")
    balanced_checks = [
        Verify.verify_balanced_refinement(
            labels, unit, Nd, parent.R, child)
        for child in balancing_solution.solutions
    ]
    all(check -> check[1] == :PROVED, balanced_checks) ||
        error("a balanced child failed exact replay")
    pivotal_classifications = [
        Dict{String,Any}(
            "spherical" =>
                Bool(check[3]["spherical"]))
        for check in pivotal_checks
    ]
    balanced_classifications = [
        Dict{String,Any}(
            "ribbon" =>
                Bool(check[3]["ribbon"]))
        for check in balanced_checks
    ]

    pivotal_groups =
        _group_child_identities(
            :pivotal, induced_pivotal,
            pivotal_classifications, parent,
            fusion_stabilizer_order)
    balanced_groups =
        _group_child_identities(
            :balanced,
            balancing_solution.solutions,
            balanced_classifications, parent,
            braided_stabilizer_order)
    _same_partition(
        pivotal_groups,
        lineage_orbits[
            "induced_pivotal_child_orbits"]) ||
        error(
            "pivotal child identities disagree with the independently replayed quotient")
    _same_partition(
        balanced_groups,
        lineage_orbits[
            "balanced_child_orbits"]) ||
        error(
            "balanced child identities disagree with the independently replayed quotient")

    context =
        ScalarIdentity._orbit_context(
            labels, unit, parent.Nrows)
    fsignature =
        ScalarIdentity._f_orbit_signature(parent.F, context).serialized
    joint_signature =
        ScalarIdentity._joint_orbit_signature(parent.F, parent.R, context).serialized
    fusion_parent_identity =
        ScalarIdentity._mint_spine_identity(
            "F", context.based_ring_identity;
            f_signature = fsignature)
    braided_parent_identity =
        ScalarIdentity._mint_spine_identity(
            "R", context.based_ring_identity;
            f_signature = fsignature,
            joint_signature =
                joint_signature)

    for group in pivotal_groups
        reference =
            _validate_identity_reference(
                group["identity"]["payload"]["parent"])
        reference["id"] == fusion_parent_identity["id"] &&
            CanonicalIdentity.compare_identity_for_write(
                reference["canonical_identity"],
                fusion_parent_identity) ||
            error(
                "pivotal child identity is not bound to the complete exact fusion-parent envelope")
    end
    for group in balanced_groups
        reference =
            _validate_identity_reference(
                group["identity"]["payload"]["parent"])
        reference["id"] == braided_parent_identity["id"] &&
            CanonicalIdentity.compare_identity_for_write(
                reference["canonical_identity"],
                braided_parent_identity) ||
            error(
                "balanced child identity is not bound to the complete exact braided-parent envelope")
    end

    lineage_identities =
        _lineage_identities(
            lineage_orbits,
            balanced_groups, pivotal_groups,
            fusion_parent_identity,
            braided_parent_identity)
    completeness_identity =
        _completeness_identity(
            fusion_parent_identity,
            braided_parent_identity,
            pivotal_solution,
            balancing_solution,
            pivotal_groups,
            balanced_groups,
            lineage_identities,
            fusion_stabilizer_order,
            braided_stabilizer_order)

    Dict{String,Any}(
        "schema" => ARTIFACT_SCHEMA,
        "activation" => "proposal-only",
        "authority_scope" => AUTHORITY_SCOPE,
        "product_authority" => false,
        "identity_domain_registry_sha256" =>
            ScalarIdentity.IDENTITY_DOMAIN_REGISTRY_SHA256,
        "parent_spec" => parent.document,
        "parent_identities" => Dict{String,Any}(
            "fusion" =>
                _identity_reference(
                    fusion_parent_identity),
            "braided" =>
                _identity_reference(
                    braided_parent_identity)),
        "raw_children" => Dict{String,Any}(
            "pivotal" =>
                _raw_pivotal_records(
                    induced_pivotal,
                    pivotal_groups, labels),
            "balanced" =>
                _raw_balanced_records(
                    balancing_solution.solutions,
                    induced_pivotal,
                    balanced_groups,
                    pivotal_groups,
                    labels)),
        "quotient_children" => Dict{String,Any}(
            "pivotal" =>
                _normalized_quotient_groups(
                    pivotal_groups),
            "balanced" =>
                _normalized_quotient_groups(
                    balanced_groups)),
        "lineage_edges" => lineage_identities,
        "completeness_identity" =>
            completeness_identity,
        "replay_diagnostics" => Dict{String,Any}(
            "fusion_parent_stabilizer_label_actions" =>
                forgetful[
                    "fusion_stabilizer_label_actions"],
            "braided_parent_stabilizer_label_actions" =>
                forgetful[
                    "braided_stabilizer_label_actions"],
            "forgetful_membership_witnesses" =>
                forgetful[
                    "forgetful_membership_witnesses"],
            "pivotal_child_orbits" =>
                lineage_orbits[
                    "induced_pivotal_child_orbits"],
            "balanced_child_orbits" =>
                lineage_orbits[
                    "balanced_child_orbits"],
            "complete_action_lineage_witnesses" =>
                lineage_orbits[
                    "complete_action_lineage_witnesses"],
            "orbit_lineage_witnesses" =>
                lineage_orbits[
                    "orbit_lineage_witnesses"]))
end

function _validate_registered_bundle_identities(artifact)
    parent_identities =
        artifact["parent_identities"]
    fusion =
        _validate_identity_reference(
            parent_identities["fusion"])[
                "canonical_identity"]
    braided =
        _validate_identity_reference(
            parent_identities["braided"])[
                "canonical_identity"]
    IdentityDomainRegistry.validate_registered_identity(
        ScalarIdentity.IDENTITY_DOMAIN_REGISTRY,
        ScalarIdentity.F_SPINE_PROFILE, fusion;
        expected_registry_sha256 =
            ScalarIdentity.IDENTITY_DOMAIN_REGISTRY_SHA256)
    IdentityDomainRegistry.validate_registered_identity(
        ScalarIdentity.IDENTITY_DOMAIN_REGISTRY,
        ScalarIdentity.R_SPINE_PROFILE, braided;
        expected_registry_sha256 =
            ScalarIdentity.IDENTITY_DOMAIN_REGISTRY_SHA256)
    for kind in ("pivotal", "balanced")
        profile =
            kind == "pivotal" ?
                PIVOTAL_CHILD_PROFILE :
                BALANCED_CHILD_PROFILE
        for group in
                artifact[
                    "quotient_children"][kind]
            IdentityDomainRegistry.validate_registered_identity(
                ScalarIdentity.IDENTITY_DOMAIN_REGISTRY,
                profile,
                group["identity"];
                expected_registry_sha256 =
                    ScalarIdentity.IDENTITY_DOMAIN_REGISTRY_SHA256)
        end
    end
    for identity in artifact["lineage_edges"]
        IdentityDomainRegistry.validate_registered_identity(
            ScalarIdentity.IDENTITY_DOMAIN_REGISTRY,
            LINEAGE_PROFILE, identity;
            expected_registry_sha256 =
                ScalarIdentity.IDENTITY_DOMAIN_REGISTRY_SHA256)
    end
    IdentityDomainRegistry.validate_registered_identity(
        ScalarIdentity.IDENTITY_DOMAIN_REGISTRY,
        COMPLETENESS_PROFILE,
        artifact["completeness_identity"];
        expected_registry_sha256 =
            ScalarIdentity.IDENTITY_DOMAIN_REGISTRY_SHA256)
    true
end

"""Freshly regenerate and canonical-byte compare a persisted proposal bundle."""
function replay_scalar_refinement_artifact(artifact)
    checks = Dict{String,Any}()
    try
        artifact isa AbstractDict ||
            error("scalar refinement artifact must be an object")
        checks["proposal_authority_boundary"] =
            get(artifact, "schema", nothing) ==
                ARTIFACT_SCHEMA &&
            get(artifact, "activation", nothing) ==
                "proposal-only" &&
            get(artifact, "authority_scope", nothing) ==
                AUTHORITY_SCOPE &&
            get(artifact, "product_authority", nothing) ===
                false
        checks["registry_binding"] =
            get(
                artifact,
                "identity_domain_registry_sha256",
                nothing) ==
            ScalarIdentity.IDENTITY_DOMAIN_REGISTRY_SHA256
        all(values(checks)) ||
            return Dict{String,Any}(
                "replayed" => false,
                "checks" => checks,
                "reason" =>
                    "proposal authority or registry binding differs")
        checks["registered_identity_envelopes"] =
            _validate_registered_bundle_identities(
                artifact)
        expected =
            build_scalar_refinement_artifact(
                artifact["parent_spec"])
        checks["canonical_bundle_bytes"] =
            CanonicalIdentity.canonical_bytes(expected) ==
            CanonicalIdentity.canonical_bytes(artifact)
        Dict{String,Any}(
            "replayed" => all(values(checks)),
            "checks" => checks,
            "reason" =>
                all(values(checks)) ? "" :
                "persisted scalar refinement bundle differs from fresh exact replay")
    catch exception
        (exception isa InterruptException ||
         exception isa OutOfMemoryError) &&
            rethrow()
        checks["exception_free_exact_replay"] = false
        Dict{String,Any}(
            "replayed" => false,
            "checks" => checks,
            "reason" =>
                "fresh exact scalar refinement replay rejected the persisted bundle")
    end
end

function load_scalar_refinement_artifact(path::AbstractString)
    artifact =
        CanonicalIdentity.loads_exact_json(
            read(path, String))
    replay =
        replay_scalar_refinement_artifact(artifact)
    get(replay, "replayed", false) ||
        error(
            "scalar refinement artifact failed fresh exact replay")
    artifact
end

function write_scalar_refinement_artifact(
        spec_path::AbstractString,
        output_path::AbstractString)
    artifact =
        build_scalar_refinement_artifact(spec_path)
    replay =
        replay_scalar_refinement_artifact(artifact)
    get(replay, "replayed", false) ||
        error(
            "new scalar refinement artifact failed its own fresh replay")
    open(output_path, "w") do io
        write(
            io,
            CanonicalIdentity.canonical_json(artifact))
        write(io, '\n')
    end
    output_path
end

end
