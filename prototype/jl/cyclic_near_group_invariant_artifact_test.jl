#!/usr/bin/env julia

using JSON
using Test

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))

using .CyclicNearGroupCuntzCategory
using .CyclicNearGroupInvariantArtifact

const Cuntz = CyclicNearGroupCuntzCategory
const Artifact = CyclicNearGroupInvariantArtifact

function n1_invariants()
    delta = (Cuntz.Q(1) + sqrt(Cuntz.Q(5))) / Cuntz.Q(2)
    (
        order = 1,
        multiplicity = 1,
        delta = delta,
        pairing = reshape(Cuntz.Exact[Cuntz.Q(1)], 1, 1),
        a = Cuntz.Exact[Cuntz.Q(1)],
        b = Cuntz.Exact[-inv(delta)],
        c = Cuntz.Q(1),
        source_branch = "Z1+1-exact-artifact-control",
    )
end

function rebind!(document)
    document["artifact_id"] = Artifact._artifact_id(document["body"])
    document
end

function rebind_target!(document)
    document["artifact_id"] =
        Artifact._target_artifact_id(document["body"])
    document
end

function duplicate_top_schema(raw, schema=Artifact.SCHEMA)
    marker = "\"schema\":\"$schema\""
    replacement = marker * "," * marker
    replace(String(raw), marker => replacement; count=1)
end

@testset "faithful source-field residual arithmetic" begin
    residual_count = 0
    for (invariants, pairing_parameter) in ((n1_invariants(), 0),
            (Cuntz.z3_plus_3_invariants(), 1),
            (Cuntz.z3_plus_3_invariants(conjugate_system=true), 2))
        variants = [copy(invariants.b), zero.(invariants.b)]
        if invariants.order == 3
            for index in 1:3
                changed = copy(invariants.b)
                changed[index] += Cuntz.Q(1)
                push!(variants, changed)
            end
        end
        for (ordinal, b) in enumerate(variants)
            selected = merge(invariants, (b=b,))
            expected = Cuntz.cyclic_near_group_b_equation_residuals(selected)
            parameters = Artifact._source_field_parameters(selected, nothing)
            embed = value -> Artifact.CoefficientFields.embedded_value(
                parameters.home.field, parameters.home.embedding_root, value)
            # Actual conjugates are inputs, not inferred from the equation
            # being tested. Mutating b must still expose that equation's failure.
            @test embed.(parameters.conjugate_b) == conj.(b)
            actual = Any[]
            Cuntz.visit_cyclic_near_group_b_residuals(
                    selected.order, parameters.delta, parameters.pairing,
                    parameters.a, parameters.b, parameters.c, parameters.sqrt_order,
                    parameters.conjugate_pairing, parameters.conjugate_b) do row
                push!(actual, merge(row, (residual=embed(row.residual),)))
            end
            @test actual == expected
            @test length(actual) == selected.order^2 + 3 * selected.order + 1
            residual_count += length(actual)
            document = Artifact.encode_exact_invariant_artifact(selected;
                pairing_parameter=pairing_parameter, ansatz_key="source-field-control",
                producer_kind="deterministic_constructor",
                producer_ruleset="source-field-arithmetic-control")
            events = Any[]
            if ordinal == 1
                result = validate_exact_invariant_artifact(document;
                    coefficient_arithmetic=:relative_field,
                    progress=e -> push!(events, e))
                @test result.invariants == selected
                @test all(iszero(row.residual) for row in actual)
            else
                @test any(!iszero(row.residual) for row in actual)
                @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(
                    document; coefficient_arithmetic=:relative_field,
                    progress=e -> push!(events, e))
                @test any(e -> e.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
                    e.state == "FAILED", events)
                @test !any(e -> e.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
                    e.state == "RETURNED", events)
            end
        end
    end
    @test residual_count == 200

    parameters = Artifact._source_field_parameters(n1_invariants(), nothing)
    home = parameters.home
    value = only(n1_invariants().b)
    changed = copy(home.val2field)
    changed[value] += 1
    @test_throws ErrorException Artifact._checked_field_coordinates(
        (field=home.field, embedding_root=home.embedding_root, val2field=changed),
        [value], nothing)
    @test_throws ErrorException Artifact._checked_field_coordinates(
        (field=home.field, embedding_root=home.embedding_root + 1,
            val2field=home.val2field), [value], nothing)
    # A root of a reducible defining polynomial need not give an injective
    # map. Matching only its rational input coordinates would miss this.
    polynomial_ring, t = Artifact.Nemo.polynomial_ring(Artifact.Nemo.QQ, "t")
    foreign, _ = Artifact.Nemo.number_field(t^2 - 2, "foreign"; cached=false)
    @test_throws ErrorException Artifact._checked_field_coordinates(
        (field=home.field, embedding_root=home.embedding_root,
            val2field=Dict(Cuntz.Q(1) => foreign(1))), [Cuntz.Q(1)], nothing)
    quotient, _ = Artifact.Nemo.number_field((t^2 - 5) * (t - 1), "bad"; check=false)
    @test_throws ErrorException Artifact._checked_field_coordinates(
        (field=quotient, embedding_root=sqrt(Cuntz.Q(5)), val2field=Dict()),
        [Cuntz.Q(1)], nothing)
end

@testset "complete cyclic rho-unitary reduction" begin
    for orientation in (false, true)
        inv = Cuntz.z3_plus_3_invariants(conjugate_system=orientation)
        image = Artifact._relative_coefficient_image(inv, nothing)
        context = Cuntz._build_context(inv, (_coordinate; kwargs...) -> nothing, nothing;
            coefficient_image=image)
        events = Any[]
        reduced = Cuntz._checked_rho_unitary_images(context, image, e -> push!(events, e))
        @test length(reduced) == inv.order
        for g in 0:(inv.order - 1)
            expanded = Cuntz._apply_images(context.unitaries[g + 1], context.rho_images)
            @test Cuntz._assert_equal(expanded, reduced[g + 1], context.alphabet_size,
                "whole rho unitary differs") === true
            for h in 0:(inv.order - 1)
                @test Cuntz._assert_equal(
                    Cuntz._multiply(reduced[g + 1], context.s_generators[h + 1]),
                    context.s_generators[mod(h - g, inv.order) + 1],
                    context.alphabet_size, "rho unitary S action differs") === true
                @test Cuntz._assert_equal(
                    Cuntz._multiply(reduced[g + 1], context.t_generators[h + 1]),
                    Cuntz._scale(inv.a[g + 1] * conj(inv.pairing[g + 1, h + 1]),
                        Cuntz._multiply(context.t_generators[mod(h + g, inv.order) + 1],
                            context.unitaries[g + 1])),
                    context.alphabet_size, "rho unitary T action differs") === true
            end
        end
        returned = only(filter(e -> e.state == "RETURNED", events))
        @test returned.phase == "CUNTZ_RHO_UNITARY_REPLAY"
        @test returned.completed == returned.total == inv.order^2 + 2
        @test any(e -> e.coordinate isa Tuple &&
            first(e.coordinate) == "GROUPED_EXACT_QUOTIENT_REDUCTION_RETURNED", events)
        @test [x.terms for x in Cuntz._checked_rho_unitary_images(
            context, image, _ -> error("failed observer"))] == [x.terms for x in reduced]
        wrong = Cuntz._add(reduced[2], Cuntz._multiply(
            context.s_generators[1], Cuntz._star(context.s_generators[1])))
        @test_throws ErrorException Cuntz._check_rho_unitary_generator(
            context, wrong, image, (_coordinate; kwargs...) -> nothing)
        wrong_a = copy(inv.a)
        wrong_a[end] *= -1
        wrong_context = merge(context, (invariants=merge(inv, (a=wrong_a,)),))
        failed_events = Any[]
        @test_throws ErrorException Cuntz._checked_rho_unitary_images(
            wrong_context, image, e -> push!(failed_events, e))
        @test last(failed_events).state == "FAILED"
        @test last(failed_events).completed >= 2
        @test !any(e -> e.state == "RETURNED", failed_events)
    end
end

@testset "exact cyclic near-group invariant artifact" begin
    n1 = n1_invariants()
    # The image boundary rejects wrong coordinates independently of any
    # downstream context relation, including a bad supplied embedding.
    coordinate_values = unique(vcat(vec(n1.pairing), n1.a, n1.b,
        Cuntz.Exact[n1.c, n1.delta, sqrt(n1.delta), Cuntz.Q(1)]))
    coordinates = Dict(value => value for value in coordinate_values)
    @test Cuntz._rho_coefficient_image(n1, coordinates, identity).zero == Cuntz.Q(0)
    changed_coordinates = copy(coordinates)
    changed_coordinates[n1.b[1]] *= 2
    @test_throws ErrorException Cuntz._rho_coefficient_image(
        n1, changed_coordinates, identity)
    @test_throws ErrorException Cuntz._rho_coefficient_image(
        n1, coordinates, value -> value + 1)
    @test_throws ErrorException iszero(Cuntz._PairedCoefficient(
        Cuntz.Q(0), Cuntz.Q(1), Cuntz.Q(0), Cuntz.Q(1)))
    build_progress = Any[]
    first_artifact = build_exact_invariant_artifact(
        n1;
        pairing_parameter=0,
        ansatz_key="z1-plus-1-generic-control",
        producer_kind="deterministic_constructor",
        producer_ruleset="cyclic-near-group-artifact-control@v1",
        progress=event -> push!(build_progress, event))
    @test count(
        event -> event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
            event.state == "STARTED",
        build_progress) == 1
    @test count(
        event -> event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
            event.state == "RETURNED",
        build_progress) == 1
    second = build_exact_invariant_artifact(
        n1;
        pairing_parameter=0,
        ansatz_key="z1-plus-1-generic-control",
        producer_kind="deterministic_constructor",
        producer_ruleset="cyclic-near-group-artifact-control@v1")
    @test first_artifact == second
    @test Artifact.encode_exact_invariant_artifact(
        n1;
        pairing_parameter=0,
        ansatz_key="z1-plus-1-generic-control",
        producer_kind="deterministic_constructor",
        producer_ruleset="cyclic-near-group-artifact-control@v1") ==
        first_artifact
    unproved = merge(n1, (b=Cuntz.Exact[Cuntz.Q(0)],))
    untrusted_document = Artifact.encode_exact_invariant_artifact(
        unproved;
        pairing_parameter=0,
        ansatz_key="z1-serialization-is-not-validation",
        producer_kind="untrusted_worker",
        producer_ruleset="artifact-boundary-negative-control@v1")
    @test all(value === false for value in
        values(untrusted_document["body"]["authorities"]))
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(
        untrusted_document)
    validated = validate_exact_invariant_artifact(first_artifact)
    @test validated.invariants == n1
    @test startswith(first_artifact["artifact_id"], Artifact.ID_PREFIX)
    @test all(
        value === false
        for value in values(first_artifact["body"]["authorities"]))
    @test all(
        value === false
        for value in values(first_artifact["body"]["source_firewall"]))

    primary = z3_plus_3_invariants()
    conjugate_system = z3_plus_3_invariants(conjugate_system=true)
    primary_artifact = build_exact_invariant_artifact(
        primary;
        pairing_parameter=1,
        ansatz_key="z3-plus-3-primary-control",
        producer_kind="main_agent",
        producer_ruleset="z3-plus-3-exact-calibration@v1")
    conjugate_artifact = build_exact_invariant_artifact(
        conjugate_system;
        pairing_parameter=2,
        ansatz_key="z3-plus-3-conjugate-control",
        producer_kind="main_agent",
        producer_ruleset="z3-plus-3-exact-calibration@v1")
    @test validate_exact_invariant_artifact(primary_artifact).invariants ==
          primary
    @test validate_exact_invariant_artifact(conjugate_artifact).invariants ==
          conjugate_system
    @test_throws ErrorException validate_exact_invariant_artifact(
        first_artifact; coefficient_arithmetic=:unsupported)

    different_origin = deepcopy(primary_artifact)
    different_origin["body"]["proposal_origin"] = Dict(
        "producer_kind" => "exact_solver",
        "producer_ruleset" => "method-neutral-origin-control@v1")
    rebind!(different_origin)
    @test different_origin["artifact_id"] != primary_artifact["artifact_id"]
    @test validate_exact_invariant_artifact(different_origin).invariants ==
          validate_exact_invariant_artifact(primary_artifact).invariants

    stale_id = deepcopy(first_artifact)
    stale_id["body"]["ansatz_key"] = "changed"
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(stale_id)

    authority_mutation = deepcopy(first_artifact)
    authority_mutation["body"]["authorities"]["novelty_authority"] = true
    rebind!(authority_mutation)
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(authority_mutation)

    firewall_mutation = deepcopy(first_artifact)
    firewall_mutation["body"]["source_firewall"][
        "external_database_rows_available_to_proposer"] = true
    rebind!(firewall_mutation)
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(firewall_mutation)

    equation_mutation = deepcopy(first_artifact)
    equation_mutation["body"]["b"][1] = Dict("rat" => [0, 1])
    rebind!(equation_mutation)
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(equation_mutation)

    noncanonical_exact = deepcopy(first_artifact)
    noncanonical_exact["body"]["a"][1] = Dict("rat" => [2, 2])
    rebind!(noncanonical_exact)
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(noncanonical_exact)

    nonstring_key = Dict{Any,Any}(first_artifact)
    nonstring_key[:schema] = pop!(nonstring_key, "schema")
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(nonstring_key)

    malformed_exact = deepcopy(first_artifact)
    malformed_exact["body"]["a"] = Any[["not", "an", "exact", "value"]]
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(malformed_exact)

    for invalid in (stale_id, authority_mutation, firewall_mutation,
            equation_mutation, noncanonical_exact, nonstring_key, malformed_exact)
        @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(
            invalid; coefficient_arithmetic=:relative_field)
    end

    @test_throws Artifact.InvariantArtifactRejected begin
        build_exact_invariant_artifact(
            primary;
            pairing_parameter=2,
            ansatz_key="wrong-pairing",
            producer_kind="main_agent",
            producer_ruleset="wrong-pairing-control@v1")
    end

    schema = JSON.parsefile(joinpath(
        @__DIR__, "..", "schemas",
        "cyclic_near_group_exact_invariants_v1_candidate.schema.json"))
    @test schema["properties"]["schema"]["const"] == Artifact.SCHEMA
    @test schema["properties"]["body"]["properties"][
        "category_coordinate_closure_assertion"]["const"] == "not_claimed"

    target = build_equation_target_artifact(
        5;
        target_role="calibration",
        target_key="z5-plus-5-source-blind-calibration-v1")
    validated_target = validate_equation_target_artifact(target)
    @test length(validated_target.branches) == 12
    @test target["body"]["pairing_parameters"] == [1, 2, 3, 4]
    @test target["body"]["base_branch_count"] == 12
    @test target["body"]["b_coordinate_count_per_branch"] == 5
    @test target["body"]["equation_denominator"][
        "per_branch_residual_count"] == 41
    @test target["body"]["equation_denominator"][
        "all_branch_residual_slot_count"] == 492
    @test all(value === false
        for value in values(target["body"]["source_firewall"]))
    @test all(value === false
        for value in values(target["body"]["payload_absence"]))
    @test all(value === false
        for value in values(target["body"]["authorities"]))
    @test all(
        Set(keys(branch)) == Set([
            "branch_key", "pairing_parameter", "quadratic_exponent",
            "cubic_root_index", "a", "c"])
        for branch in target["body"]["branches"])

    stale_target = deepcopy(target)
    stale_target["artifact_id"] =
        Artifact.TARGET_ID_PREFIX * repeat("0", 64)
    @test_throws Artifact.InvariantArtifactRejected validate_equation_target_artifact(stale_target)

    target_solution_injection = deepcopy(target)
    target_solution_injection["body"]["branches"][1]["c"] =
        deepcopy(target["body"]["delta"])
    rebind_target!(target_solution_injection)
    @test_throws Artifact.InvariantArtifactRejected validate_equation_target_artifact(target_solution_injection)

    same_id_target_injection = deepcopy(target)
    same_id_target_injection["body"]["branches"][1]["c"] =
        deepcopy(target["body"]["delta"])
    @test same_id_target_injection["artifact_id"] == target["artifact_id"]
    @test_throws Artifact.InvariantArtifactRejected begin
        validate_equation_target_artifact(same_id_target_injection)
    end

    target_authority = deepcopy(target)
    target_authority["body"]["authorities"][
        "proposal_method_authority"] = true
    rebind_target!(target_authority)
    @test_throws Artifact.InvariantArtifactRejected validate_equation_target_artifact(target_authority)

    target_schema = JSON.parsefile(joinpath(
        @__DIR__, "..", "schemas",
        "cyclic_near_group_equation_target_v1_candidate.schema.json"))
    @test target_schema["properties"]["schema"]["const"] ==
          Artifact.TARGET_SCHEMA
    @test target_schema["properties"]["body"]["properties"][
        "payload_absence"]["\$ref"] == "#/\$defs/payloadAbsence"

    mktempdir() do directory
        path = joinpath(directory, "invariants.json")
        write_progress = Any[]
        raw = write_exact_invariant_artifact(
            path, first_artifact;
            progress=event -> push!(write_progress, event))
        @test count(event -> event.state == "STARTED", write_progress) == 1
        @test read(path) == raw
        load_progress = Any[]
        @test load_exact_invariant_artifact(
            path; progress=event -> push!(load_progress, event)).invariants == n1
        @test count(event -> event.state == "STARTED", load_progress) == 1

        field_path = joinpath(directory, "field-written.json")
        @test write_exact_invariant_artifact(field_path, first_artifact;
            coefficient_arithmetic=:relative_field) == raw
        @test load_exact_invariant_artifact(field_path).invariants == n1
        unavailable_path = joinpath(directory, "unsupported-arithmetic.json")
        @test_throws ErrorException write_exact_invariant_artifact(
            unavailable_path, first_artifact; coefficient_arithmetic=:unsupported)
        @test !ispath(unavailable_path)

        construction_progress = Any[]
        constructed = construct_category_from_exact_invariant_artifact(
            path; progress=event -> push!(construction_progress, event))
        @test constructed.document == first_artifact
        @test constructed.invariants == n1
        @test constructed.category.labels == ["g0", "rho"]
        @test length(constructed.category.fusion) == 5
        @test sum(length(block) for block in
                  values(constructed.category.F); init=0) == 5
        @test count(
            event -> event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
                event.state == "STARTED",
            construction_progress) == 1
        @test count(
            event -> event.phase == "CUNTZ_INVARIANT_REPLAY" &&
                event.state == "RETURNED",
            construction_progress) == 1
        ordinary_categories = Dict{String,Any}()
        for (name, document, expected) in (
                ("n1", first_artifact, constructed.category),
                ("primary", primary_artifact, nothing),
                ("conjugate", conjugate_artifact, nothing))
            selected = name == "n1" ? path : joinpath(directory, name * ".json")
            name == "n1" || write_exact_invariant_artifact(selected, document)
            before = read(selected)
            ordinary = expected === nothing ?
                construct_category_from_exact_invariant_artifact(selected).category : expected
            ordinary_categories[name] = ordinary
            events = Any[]
            mapped = construct_category_from_exact_invariant_artifact(
                selected; coefficient_arithmetic=:relative_field,
                progress=event -> push!(events, event))
            @test mapped.document == document
            @test mapped.category == ordinary
            @test read(selected) == before
            n = mapped.invariants.order
            for (phase, total) in (
                    ("CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS", n^2 + 3n + 1),
                    ("CUNTZ_INVARIANT_REPLAY", 1),
                    ("CUNTZ_COEFFICIENT_HOME", 1),
                    ("CUNTZ_ENDOMORPHISM_REPLAY", 9n^2 + 2n + 1))
                @test count(e -> e.phase == phase && e.state == "STARTED", events) == 1
                returned = only(filter(e -> e.phase == phase && e.state == "RETURNED", events))
                @test returned.completed == returned.total == total
            end
            @test any(e -> startswith(e.phase, "COEFFICIENT_HOME_") &&
                e.state == "RETURNED", events)
            @test count(e -> e.phase == "COEFFICIENT_HOME_RELATIVE_INITIAL_EMBEDDING" &&
                e.state == "STARTED", events) == 1
            @test any(e -> e.phase == "CYCLIC_SOURCE_FIELD_REPLAY" &&
                e.state == "RETURNED" && e.completed == e.total > 0, events)
            @test any(e -> e.phase == "CUNTZ_DERIVED_COEFFICIENT_REPLAY" &&
                e.state == "RETURNED" && e.completed == e.total > 0, events)
            rho_returns = filter(e -> e.phase == "CUNTZ_RHO_UNITARY_REPLAY" &&
                e.state == "RETURNED", events)
            @test n == 1 ? isempty(rho_returns) :
                only(rho_returns).completed == only(rho_returns).total == n^2 + 2
            @test all(e -> !e.scientific_authority && !e.resume_authority, events)
            @test construct_category_from_exact_invariant_artifact(
                selected; coefficient_arithmetic=:relative_field,
                progress=_ -> error("failed observer")).category == ordinary
        end
        unsupported_progress = Any[]
        @test_throws ErrorException construct_category_from_exact_invariant_artifact(
            path; coefficient_arithmetic=:unsupported,
            progress=event -> push!(unsupported_progress, event))
        @test isempty(unsupported_progress)
        # Exercise the actual public CLI/progress transport, not only a local
        # callback. Its complete output must match the ordinary constructor.
        cli_spec = joinpath(directory, "cli.spec.json")
        cli_report = joinpath(directory, "cli-report.json")
        cli_progress = joinpath(directory, "cli-progress.log")
        driver = joinpath(@__DIR__, "cyclic_near_group_cuntz_category_generate.jl")
        project = dirname(Base.active_project())
        cli_source = joinpath(directory, "primary.json")
        run(pipeline(`$(Base.julia_cmd()) --startup-file=no --history-file=no --threads=1 --project=$project $driver $cli_source $cli_spec relative_field`;
            stdout=cli_report, stderr=cli_progress))
        report = JSON.parsefile(cli_report)
        @test report["coefficient_arithmetic"] == "relative_field"
        @test report["persisted_exact_invariant_replayed"] === true
        ordinary = ordinary_categories["primary"]
        f_count = sum(length(block) for block in values(ordinary.F))
        @test report["F_coordinate_count"] == f_count && report["R_coordinate_count"] == 0
        @test report["general_matrix_pentagon_verifier_executed"] === false
        expected_spec = joinpath(directory, "ordinary.spec.json")
        Verify.SpecIO.emit_matrix_spec(ordinary.labels, ordinary.unit, ordinary.fusion,
            ordinary.F, expected_spec; rblocks=ordinary.R, ring=ordinary.ring, cat=ordinary.category)
        @test read(cli_spec) == read(expected_spec)
        prefix = "AUTOTQFT_PROGRESS "
        events = [JSON.parse(line[(length(prefix)+1):end])
            for line in readlines(cli_progress) if startswith(line, prefix)]
        @test count(e -> e["phase"] == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
            e["state"] == "RETURNED", events) == 1
        @test any(e -> e["phase"] == "CUNTZ_SPEC_COORDINATE_SERIALIZATION" &&
            e["state"] == "RETURNED" && e["unit_count"] == f_count + 1, events)
        @test any(e -> e["phase"] == "CUNTZ_RHO_UNITARY_REPLAY" &&
            e["state"] == "RETURNED" && e["unit_count"] == 11, events)
        @test_throws Artifact.InvariantArtifactRejected write_exact_invariant_artifact(path, first_artifact)

        newline_path = joinpath(directory, "newline.json")
        write(newline_path, vcat(raw, UInt8('\n')))
        @test_throws Artifact.InvariantArtifactRejected load_exact_invariant_artifact(newline_path)

        duplicate_path = joinpath(directory, "duplicate.json")
        write(duplicate_path, duplicate_top_schema(raw))
        @test_throws Artifact.InvariantArtifactRejected load_exact_invariant_artifact(duplicate_path)
        invalid_progress = Any[]
        @test_throws Artifact.InvariantArtifactRejected construct_category_from_exact_invariant_artifact(
            duplicate_path; coefficient_arithmetic=:relative_field,
            progress=event -> push!(invalid_progress, event))
        @test !any(e -> e.phase == "CUNTZ_COEFFICIENT_HOME", invalid_progress)
        @test any(e -> e.phase == "CUNTZ_INVARIANT_REPLAY" &&
            e.state == "FAILED", invalid_progress)

        target_path = joinpath(directory, "target.json")
        target_raw = write_equation_target_artifact(target_path, target)
        @test read(target_path) == target_raw
        @test length(load_equation_target_artifact(target_path).branches) == 12

        duplicate_target_path = joinpath(directory, "duplicate-target.json")
        write(
            duplicate_target_path,
            duplicate_top_schema(target_raw, Artifact.TARGET_SCHEMA))
        @test_throws Artifact.InvariantArtifactRejected load_equation_target_artifact(duplicate_target_path)
    end
end

println("cyclic_near_group_invariant_artifact_test: PASS")
