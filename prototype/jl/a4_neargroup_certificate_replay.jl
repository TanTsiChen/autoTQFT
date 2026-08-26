#!/usr/bin/env julia
"""Independently replay proposal Rep(A4)-ring classification certificates.

This file does not call the certificate writer. It reconstructs the based
ring, its complete automorphism group, both exact matrix parents, canonical
pseudo-unitary pivotal data, the separating self-dual indicators, and the
finite V4 cocycle claims. The cited classification theorem supplies the
ring-specific upper bound; the two independently checked and separated lifts
supply the lower bound.

One compact JSON result is printed for each input. Certificate rejection is a
typed result rather than a Julia process failure so mutation suites can replay
many candidates in one exact-core process.
"""

isempty(ARGS) &&
    error(
        "usage: a4_neargroup_certificate_replay.jl " *
        "CERTIFICATE...")

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .Verify
using .ScientificExactVerifierProgress: verifier_progress_callback
using Nemo
import JSON
import SHA

const Q = Nemo.QQBarField()
const EXPECTED_SCHEMA =
    "a4-neargroup-classification-certificate@proposal-v1"
const EXPECTED_CLASS_IDS = Set([
    "A4_NEARGROUP__trivial_v4_h3",
    "A4_NEARGROUP__nontrivial_v4_h3"])
const EXPECTED_CLASS_BINDINGS = Dict(
    "A4_NEARGROUP__trivial_v4_h3" => (
        "explicit_Rep_A4_intertwiners@v1",
        "trivial",
        1,
        "trivial_v4_3cocycle_class"),
    "A4_NEARGROUP__nontrivial_v4_h3" => (
        "explicit_Rep_A4_intertwiners_plus_invariant_v4_3cocycle@v1",
        "nontrivial",
        -1,
        "nontrivial_v4_3cocycle_class"))
# scientific-ref: EGO_corollary_7_4_n3@arxiv_math_0304194v2
# scientific-ref: ENO_pseudo_unitary_canonical_pivotal@arxiv_math_0203060v11
# scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2
# scientific-ref: Ng_Schauenburg_pseudo_unitary_FS_invariance@arxiv_math_0503167v2
const EXPECTED_THEOREMS = Dict(
    "classification" => Dict{String,Any}(
        "id" =>
            "EGO_corollary_7_4_n3@arxiv_math_0304194v2",
        "title" =>
            "Classification of fusion categories of dimension pq",
        "authors" => [
            "Pavel Etingof",
            "Shlomo Gelaki",
            "Viktor Ostrik"],
        "source" =>
            "https://arxiv.org/abs/math/0304194",
        "source_version" =>
            "arXiv:math/0304194v2",
        "locator" =>
            "Corollary 7.4, n=3",
        "role" =>
            "exactly two complex monoidal classes for the mechanically checked Z3-plus-one-dimension-three hypotheses"),
    "canonical_spherical_structure" =>
        Dict{String,Any}(
            "id" =>
                "ENO_pseudo_unitary_canonical_pivotal@arxiv_math_0203060v11",
            "title" =>
                "On fusion categories",
            "authors" => [
                "Pavel Etingof",
                "Dmitri Nikshych",
                "Viktor Ostrik"],
            "source" =>
                "https://arxiv.org/abs/math/0203060",
            "source_version" =>
                "arXiv:math/0203060v11",
            "locator" =>
                "Proposition 8.23",
            "role" =>
                "unique canonical positive pivotal structure on each verified pseudo-unitary parent"),
    "pivotal_indicator_formula" =>
        Dict{String,Any}(
            "id" =>
                "Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2",
            "title" =>
                "Fusion categories via string diagrams",
            "authors" =>
                ["Bruce Bartlett"],
            "source" =>
                "https://arxiv.org/abs/1502.02882",
            "source_version" =>
                "arXiv:1502.02882v2",
            "locator" =>
                "pivotal indicators and pivotal-operator formula in Section 4",
            "role" =>
                "exact reconstruction of the underlying self-dual pivotal indicator from associator data"),
    "indicator_invariance" =>
        Dict{String,Any}(
            "id" =>
                "Ng_Schauenburg_pseudo_unitary_FS_invariance@arxiv_math_0503167v2",
            "title" =>
                "Higher Frobenius-Schur Indicators for Pivotal Categories",
            "authors" => [
                "Siu-Hung Ng",
                "Peter Schauenburg"],
            "source" =>
                "https://arxiv.org/abs/math/0503167",
            "source_version" =>
                "arXiv:math/0503167v2",
            "locator" =>
                "Section 5: canonical pivotal structures and Frobenius-Schur indicators under monoidal equivalence",
            "role" =>
                "the opposite canonical self-dual indicators separate the two pseudo-unitary monoidal classes"))

struct CertificateReplayError <: Exception
    message::String
end

require(condition, message) =
    condition || throw(CertificateReplayError(message))

canonical_json(value::AbstractString) = JSON.json(value)
canonical_json(value::Bool) =
    value ? "true" : "false"
canonical_json(value::Integer) = string(value)
canonical_json(::Nothing) = "null"
canonical_json(value::AbstractVector) =
    "[" * join(
        (canonical_json(item) for item in value),
        ",") * "]"
canonical_json(value::AbstractDict) =
    "{" * join(
        (
            JSON.json(String(key)) * ":" *
            canonical_json(item)
            for (key, item) in
                sort!(
                    collect(value);
                    by = pair -> String(first(pair)))),
        ",") * "}"

sha256_document(document) =
    bytes2hex(
        SHA.sha256(
            codeunits(canonical_json(document))))

function all_permutations(values)
    isempty(values) && return [eltype(values)[]]
    result = Vector{Vector{eltype(values)}}()
    for index in eachindex(values)
        rest = [
            values[j]
            for j in eachindex(values)
            if j != index]
        for tail in all_permutations(rest)
            push!(result, [values[index]; tail])
        end
    end
    result
end

function parse_fusion_ring(document)
    ring = document["fusion_ring"]
    labels = ring["labels"]
    unit = ring["unit"]
    require(
        labels == ["1", "1p", "1pp", "3"],
        "unexpected Rep(A4)-ring label basis")
    require(unit == "1", "unexpected tensor unit")
    rows = ring["N"]
    require(
        rows isa AbstractVector &&
        length(rows) == 19,
        "fusion tensor does not contain 19 nonzero rows")
    Nd = Dict{Tuple{String,String,String},Int}()
    for row in rows
        require(
            row isa AbstractVector &&
            length(row) == 4 &&
            all(value -> value isa String, row[1:3]) &&
            row[4] isa Integer &&
            !(row[4] isa Bool) &&
            row[4] > 0,
            "fusion tensor row has invalid shape")
        key = (row[1], row[2], row[3])
        require(
            !haskey(Nd, key),
            "fusion tensor contains a duplicate row")
        Nd[key] = Int(row[4])
    end
    based = Verify.verify_based_ring(
        labels, unit, Nd)
    require(
        based[1] == :PROVED,
        "fusion tensor failed the exact based-ring checker")

    subject = Dict{String,Any}(
        "labels" => labels,
        "unit" => unit,
        "N" => rows)
    require(
        ring["fusion_tensor_sha256"] ==
            sha256_document(subject),
        "fusion tensor hash failed independent replay")
    labels, unit, Nd
end

function replay_ring_hypotheses(
        document, labels, unit, Nd)
    dimensions =
        Verify.perron_dims(labels, unit, Nd)
    require(
        dimensions !== nothing,
        "Frobenius-Perron dimensions were not reconstructed")
    invertibles = sort([
        label for label in labels
        if dimensions[label] == Q(1)])
    require(
        invertibles == ["1", "1p", "1pp"],
        "invertible-object set is not the declared Z3")
    require(
        dimensions["3"] == Q(3),
        "unique noninvertible FP dimension is not three")

    function simple_product(a, b)
        support = [
            (c, get(Nd, (a, b, c), 0))
            for c in labels
            if get(Nd, (a, b, c), 0) != 0]
        require(
            length(support) == 1 &&
            support[1][2] == 1,
            "declared invertible product is not simple")
        support[1][1]
    end
    require(
        simple_product("1p", "1p") == "1pp" &&
        simple_product("1p", "1pp") == "1",
        "invertible objects do not form cyclic order three")
    require(
        all(
            get(Nd, ("3", "3", label), 0) == 1
            for label in invertibles) &&
        get(Nd, ("3", "3", "3"), 0) == 2,
        "near-group equation rho^2=sum_g(g)+2rho failed")

    hypotheses =
        document["fusion_ring"][
            "theorem_hypotheses"]
    require(
        hypotheses["invertible_labels"] ==
            ["1", "1p", "1pp"] &&
        hypotheses["invertible_group"] ==
            "cyclic_order_3" &&
        hypotheses[
            "unique_noninvertible_label"] == "3" &&
        Verify.rebuild_exact(
            hypotheses[
                "unique_noninvertible_fp_dimension"]) ==
            Q(3) &&
        hypotheses["near_group_multiplicity"] == 2,
        "serialized classification-theorem hypotheses disagree")

    automorphisms = Vector{Vector{String}}()
    for permutation in all_permutations(labels)
        sigma = Dict(
            labels[index] => permutation[index]
            for index in eachindex(labels))
        sigma[unit] == unit || continue
        all(
            get(Nd, (a, b, c), 0) ==
                get(
                    Nd,
                    (sigma[a], sigma[b], sigma[c]),
                    0)
            for a in labels,
                b in labels,
                c in labels) || continue
        push!(
            automorphisms,
            [sigma[label] for label in labels])
    end
    sort!(
        automorphisms;
        by = row -> join(row, "\0"))
    require(
        automorphisms == [
            ["1", "1p", "1pp", "3"],
            ["1", "1pp", "1p", "3"]],
        "complete based-ring automorphism census is not C2")
    require(
        document["fusion_ring"][
            "based_ring_automorphisms"] ==
            automorphisms,
        "serialized based-ring automorphisms disagree")
    require(
        all(row[4] == "3" for row in automorphisms),
        "a based-ring relabelling moves the separating object")
    dimensions, automorphisms
end

const V4 =
    NTuple{2,Int}[
        (0, 0), (1, 0), (0, 1), (1, 1)]
v4_add(x, y) =
    (xor(x[1], y[1]), xor(x[2], y[2]))
v4_action(x) =
    (x[2], xor(x[1], x[2]))

function replay_cohomology(cohomology)
    require(
        cohomology["group"] == "V4_additive" &&
        cohomology["coefficient_group"] == "U1" &&
        cohomology["z3_action"] ==
            "(x1,x2)->(x2,x1+x2)",
        "cohomology domain or action changed")
    parameters = cohomology[
        "standard_h3_parameters"]
    require(
        parameters isa AbstractVector &&
        length(parameters) == 3 &&
        all(value -> value in (0, 1), parameters),
        "standard H3 parameters are invalid")

    negative_pairs = Set{Tuple{
        NTuple{2,Int},NTuple{2,Int}}}()
    for raw_pair in cohomology[
            "invariant_representative_coboundary_negative_pairs"]
        require(
            raw_pair isa AbstractVector &&
            length(raw_pair) == 2 &&
            all(
                raw -> raw isa AbstractVector &&
                       length(raw) == 2 &&
                       all(bit -> bit in (0, 1), raw),
                raw_pair),
            "coboundary pair is not V4-valued")
        pair = (
            (Int(raw_pair[1][1]),
             Int(raw_pair[1][2])),
            (Int(raw_pair[2][1]),
             Int(raw_pair[2][2])))
        require(
            !(pair in negative_pairs),
            "coboundary pair is duplicated")
        push!(negative_pairs, pair)
    end

    theta_exponent(x, y) =
        ((x, y) in negative_pairs) ? 1 : 0
    function omega(x, y, z)
        base =
            parameters[1] * x[1] * y[1] * z[1] +
            parameters[2] * x[2] * y[2] * z[2] +
            parameters[3] * x[2] * y[1] * z[1]
        coboundary =
            theta_exponent(y, z) +
            theta_exponent(v4_add(x, y), z) +
            theta_exponent(x, v4_add(y, z)) +
            theta_exponent(x, y)
        isodd(base + coboundary) ? -1 : 1
    end

    zero = (0, 0)
    require(
        all(
            omega(x, y, z) == 1
            for x in V4, y in V4, z in V4
            if x == zero || y == zero || z == zero),
        "3-cocycle is not normalized")
    require(
        all(
            omega(y, z, t) *
            omega(v4_add(x, y), z, t) *
            omega(x, v4_add(y, z), t) *
            omega(x, y, v4_add(z, t)) *
            omega(x, y, z) == 1
            for x in V4, y in V4,
                z in V4, t in V4),
        "3-cocycle equation failed")
    require(
        all(
            v4_action(v4_action(v4_action(x))) == x
            for x in V4) &&
        all(
            omega(
                v4_action(x),
                v4_action(y),
                v4_action(z)) ==
            omega(x, y, z)
            for x in V4, y in V4, z in V4),
        "3-cocycle representative is not strictly Z3-invariant")

    generator = (1, 0)
    require(
        cohomology["restriction_generator"] ==
            [1, 0] &&
        cohomology["restriction_value"] ==
            omega(generator, generator, generator),
        "serialized order-two restriction disagrees")
    class_kind = cohomology["class_kind"]
    if class_kind == "trivial"
        require(
            parameters == [0, 0, 0] &&
            isempty(negative_pairs) &&
            all(
                omega(x, y, z) == 1
                for x in V4, y in V4, z in V4),
            "declared trivial cohomology class is nontrivial")
    elseif class_kind == "nontrivial"
        # For any normalized U(1)-valued 2-cochain beta and order-two g,
        #
        # d beta(g,g,g) =
        # beta(g,g) beta(g,0) /
        # (beta(0,g) beta(g,g)) = 1.
        #
        # Replay that formal cancellation as an exponent vector rather than
        # enumerating a finite subset of U(1).
        exponents = Dict{
            Tuple{NTuple{2,Int},NTuple{2,Int}},
            Int}()
        function add_factor(pair, exponent)
            (pair[1] == zero ||
             pair[2] == zero) && return
            exponents[pair] =
                get(exponents, pair, 0) + exponent
            exponents[pair] == 0 &&
                delete!(exponents, pair)
        end
        add_factor((generator, generator), 1)
        add_factor(
            (generator, v4_add(
                generator, generator)), 1)
        add_factor(
            (v4_add(generator, generator),
             generator), -1)
        add_factor((generator, generator), -1)
        require(
            isempty(exponents) &&
            omega(generator, generator, generator) == -1,
            "nontriviality restriction certificate failed")
    else
        throw(CertificateReplayError(
            "unknown cohomology class kind"))
    end
    class_kind
end

function replay_parent(
        row, labels, unit, Nd, perron)
    spec = row["representative_spec"]
    require(
        spec["schema"] == "spec@v3" &&
        spec["indexing"] == "multiplicity@v2" &&
        spec["labels"] == labels &&
        spec["unit"] == unit &&
        isempty(spec["R"]) &&
        isempty(spec["unrecognised"]),
        "representative spec envelope is invalid")
    path = joinpath(
        mktempdir(), "representative.json")
    open(path, "w") do io
        write(io, canonical_json(spec))
    end
    parent =
        Verify.verify_fusion_category_v2(
            path;
            progress = verifier_progress_callback(
                "a4_neargroup_certificate_replay",
                "A4_NEARGROUP_REPLAY_REPRESENTATIVE_PARENT",
                String(row["class_id"])))
    require(
        parent[1] == :PROVED,
        "representative failed the exact matrix pentagon checker")
    spec_labels, spec_unit, spec_Nd, FM, RM =
        Verify.load_spec_v2(path)
    require(
        spec_labels == labels &&
        spec_unit == unit &&
        spec_Nd == Nd &&
        isempty(RM),
        "representative changes the declared fusion parent")
    digest = sha256_document(spec)
    require(
        row["representative_sha256"] == digest,
        "representative content digest disagrees")

    spherical =
        row["canonical_spherical_structure"]
    gamma_payload = spherical["pivotal_scalars"]
    dimension_payload =
        spherical["quantum_dimensions"]
    require(
        Set(keys(gamma_payload)) == Set(labels) &&
        Set(keys(dimension_payload)) == Set(labels),
        "canonical spherical payload omits labels")
    gamma = Dict(
        label =>
            Verify.rebuild_exact(
                gamma_payload[label])
        for label in labels)
    require(
        all(gamma[label] == Q(1) for label in labels),
        "canonical positive pivotal scalar is not one")
    pivotal =
        Verify.verify_pivotal_refinement_v2(
            labels, unit, Nd, FM, gamma)
    require(
        pivotal[1] == :PROVED &&
        pivotal[3]["spherical"] === true,
        "canonical pivotal/spherical replay failed")
    require(
        all(
            pivotal[3]["quantum_dimensions"][label] ==
                perron[label] &&
            Verify.rebuild_exact(
                dimension_payload[label]) ==
                perron[label]
            for label in labels),
        "canonical quantum dimensions do not equal FP dimensions")
    indicator =
        pivotal[3]["pivotal_indicators"]["3"]
    invariant = row["separating_invariant"]
    require(
        invariant["kind"] ==
            "canonical_self_dual_pivotal_indicator" &&
        invariant["object_label"] == "3" &&
        invariant["derivation"] ==
            "exact_fair_duality_bubble_and_pivotal_operator_reconstruction@proposal-v1" &&
        invariant["value"] == indicator &&
        indicator in (-1, 1),
        "class-separating indicator replay failed")
    digest, indicator
end

function replay_certificate(document)
    require(
        document["schema"] == EXPECTED_SCHEMA &&
        document["release_status"] ==
            "PROPOSAL_ONLY_RULE_GATE_REQUIRED" &&
        document["certificate_id"] ==
            "A4_NEARGROUP__complex_monoidal_classes",
        "certificate identity or release status changed")
    require(
        document["claim"]["base_field"] ==
            "complex_numbers_characteristic_zero" &&
        document["claim"]["equivalence_relation"] ==
            "complex_linear_monoidal_equivalence_including_based_ring_relabelling" &&
        document["claim"]["fusion_ring"] ==
            "Z3_plus_2_near_group__Rep_A4" &&
        document["claim"]["monoidal_class_count"] == 2 &&
        document["claim"]["proof_strategy"] ==
            "classification_theorem_upper_bound_plus_two_exact_indicator_separated_lifts",
        "classification claim scope changed")

    require(
        Set(keys(document["theorems"])) ==
            Set(keys(EXPECTED_THEOREMS)),
        "theorem dependency set changed")
    for (key, expected) in EXPECTED_THEOREMS
        theorem = document["theorems"][key]
        require(
            theorem == expected,
            "theorem record $key changed")
    end

    labels, unit, Nd =
        parse_fusion_ring(document)
    perron, automorphisms =
        replay_ring_hypotheses(
            document, labels, unit, Nd)

    classes = document["classes"]
    require(
        classes isa AbstractVector &&
        length(classes) == 2,
        "certificate does not contain exactly two classes")
    class_ids = [
        row["class_id"] for row in classes]
    require(
        Set(class_ids) == EXPECTED_CLASS_IDS &&
        length(Set(class_ids)) == 2,
        "certificate class IDs are missing or duplicated")

    hashes = String[]
    indicators = Int[]
    kinds = String[]
    for row in classes
        binding =
            EXPECTED_CLASS_BINDINGS[row["class_id"]]
        require(
            row["construction_id"] == binding[1] &&
            row["cohomology"]["class_kind"] ==
                binding[2] &&
            row["separating_invariant"]["value"] ==
                binding[3] &&
            row["representative_spec"]["cat"] ==
                binding[4],
            "class identity and exact construction are not bound")
        push!(
            kinds,
            replay_cohomology(row["cohomology"]))
        digest, indicator =
            replay_parent(
                row, labels, unit, Nd, perron)
        push!(hashes, digest)
        push!(indicators, indicator)
    end
    require(
        Set(kinds) == Set(["trivial", "nontrivial"]),
        "cohomology class partition is incomplete")
    require(
        length(Set(hashes)) == 2,
        "exact parent representatives are duplicated")
    require(
        sort(indicators) == [-1, 1],
        "canonical indicators do not separate two classes")

    exactly_once = document["exactly_once"]
    require(
        exactly_once["theorem_upper_bound"] == 2 &&
        exactly_once[
            "verified_distinct_lower_bound"] == 2 &&
        exactly_once["class_ids"] ==
            sort(class_ids) &&
        exactly_once["representative_sha256"] ==
            sort(hashes) &&
        exactly_once[
            "separating_indicator_values"] ==
            sort(indicators) &&
        exactly_once[
            "based_ring_automorphism_count"] ==
            length(automorphisms) &&
        exactly_once[
            "combined_quotient_support_complete"] ===
            true,
        "exactly-once quotient accounting failed")

    limitations = document["limitations"]
    require(
        limitations["ring_specific"] === true &&
        limitations[
            "general_product_gl_quotient_closed"] ===
            false &&
        limitations[
            "general_matrix_solver_closed"] ===
            false &&
        limitations["product_rule_released"] ===
            false &&
        limitations["statement"] ==
            "This certificate closes only the combined gauge-and-relabelling support of the named Rep(A4) near-group ring under the cited classification theorem. It does not provide a general nonabelian gauge quotient or matrix F/R solver.",
        "certificate overstates its scientific authority")
    Dict{String,Any}(
        "outcome" => "CERTIFICATE_PROVED",
        "class_count" => 2,
        "indicator_values" => sort(indicators),
        "based_ring_automorphism_count" =>
            length(automorphisms),
        "claim_scope" =>
            "Rep(A4)-ring combined gauge-and-relabelling support only")
end

for path in ARGS
    result = try
        document = JSON.parsefile(path)
        replay_certificate(document)
    catch error
        Dict{String,Any}(
            "outcome" => "CERTIFICATE_REJECTED",
            "detail" =>
                error isa CertificateReplayError ?
                    error.message :
                    sprint(showerror, error))
    end
    result["artifact"] = basename(path)
    JSON.print(stdout, result)
    println()
end
