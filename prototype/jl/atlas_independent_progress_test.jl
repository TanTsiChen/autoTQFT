#!/usr/bin/env julia

using Test
import JSON

include(joinpath(@__DIR__, "scalar_independent_c6_driver.jl"))
using .AtlasRIndependent

function _unit_transport(path)
    document = Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "labels" => ["0"],
        "unit" => "0",
        "N" => Any[Any["0", "0", "0", 1]],
        "F" => Dict{String,Any}(),
        "R" => Dict{String,Any}(),
        "unrecognised" => Any[],
        "multiplicity_free" => true,
    )
    open(path, "w") do handle
        JSON.print(handle, document)
    end
end

function _z2_transport(path)
    document = Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "labels" => ["0", "1"],
        "unit" => "0",
        "N" => Any[
            Any[string(a), string(b), string((a + b) % 2), 1]
            for a in 0:1 for b in 0:1],
        "F" => Dict{String,Any}(
            "1|1|1|1|0|0|1|1|1|1" => Dict("rat" => [1, 1])),
        "R" => Dict{String,Any}(
            "1|1|0|1|1" => Dict("rat" => [1, 1])),
        "unrecognised" => Any[],
        "multiplicity_free" => true,
    )
    open(path, "w") do handle
        JSON.print(handle, document)
    end
end

@testset "independent C6 progress is verdict-inert" begin
    mktempdir() do temporary
        transport = joinpath(temporary, "unit.spec.json")
        _unit_transport(transport)

        expected = (
            :PROVED,
            "every R block is invertible and both exact matrix hexagons hold " *
            "on 1 path-space blocks")
        baseline = AtlasRIndependent.verify(transport)

        events = Any[]
        observed = AtlasRIndependent.verify(
            transport; progress=event -> push!(events, event))
        broken = AtlasRIndependent.verify(
            transport; progress=_event -> error("observer failure"))

        @test baseline == expected
        @test observed == baseline
        @test broken == baseline
        @test [(event.phase, event.state, event.completed, event.total)
               for event in events] == [
            ("FUSION_MATRIX_INVERTIBILITY", "STARTED", 0, 1),
            ("FUSION_MATRIX_INVERTIBILITY", "RETURNED", 1, 1),
            ("FUSION_PENTAGON", "STARTED", 0, 1),
            ("FUSION_PENTAGON", "RETURNED", 1, 1),
            ("BRAIDED_MATRIX_INVERTIBILITY", "STARTED", 0, 1),
            ("BRAIDED_MATRIX_INVERTIBILITY", "RETURNED", 1, 1),
            ("BRAIDED_HEXAGON", "STARTED", 0, 2),
            ("BRAIDED_HEXAGON", "OBSERVED", 1, 2),
            ("BRAIDED_HEXAGON", "RETURNED", 2, 2),
        ]
    end
end


@testset "nontrivial independent C6 denominators" begin
    mktempdir() do temporary
        transport = joinpath(temporary, "z2.spec.json")
        _z2_transport(transport)
        events = Any[]
        baseline = AtlasRIndependent.verify(transport)
        observed = AtlasRIndependent.verify(
            transport; progress=event -> push!(events, event))
        broken = AtlasRIndependent.verify(
            transport; progress=_event -> error("observer failure"))

        @test baseline == (
            :PROVED,
            "every R block is invertible and both exact matrix hexagons hold " *
            "on 8 path-space blocks")
        @test observed == baseline
        @test broken == baseline
        expected_totals = Dict(
            "FUSION_MATRIX_INVERTIBILITY" => 16,
            "FUSION_PENTAGON" => 32,
            "BRAIDED_MATRIX_INVERTIBILITY" => 4,
            "BRAIDED_HEXAGON" => 16,
        )
        for (phase, total) in expected_totals
            phase_events = [event for event in events if event.phase == phase]
            @test first(phase_events).state == "STARTED"
            @test first(phase_events).total == total
            @test last(phase_events).state == "RETURNED"
            @test last(phase_events).completed == total
            @test last(phase_events).total == total
        end

        # Both predicates must consume the one input read before observation.
        # Replacing the path after F starts cannot select another F/R table.
        changed = Ref(false)
        captured = AtlasRIndependent.verify(transport; progress=event -> begin
            if !changed[]
                replacement = JSON.parsefile(transport)
                replacement["R"]["1|1|0|1|1"] = Dict("rat" => [0, 1])
                open(transport, "w") do handle
                    JSON.print(handle, replacement)
                end
                changed[] = true
            end
        end)
        @test changed[]
        @test captured == baseline
        @test first(AtlasRIndependent.verify(transport)) == :DISPROVED
    end
end

@testset "one independent C6 owner preserves every parent and child" begin
    mktempdir() do temporary
        path = joinpath(temporary, "z2.spec.json")
        _z2_transport(path)
        base = JSON.parsefile(path)
        function fusion(value)
            spec = deepcopy(base)
            spec["R"] = Dict{String,Any}()
            spec["F"]["1|1|1|1|0|0|1|1|1|1"] = Dict("rat" => [value, 1])
            spec
        end
        parents = Dict("bad" => fusion(0), "good" => fusion(1),
            "same" => fusion(1), "semion" => fusion(-1))
        children = [
            ("good", "good", 1, Dict("rat" => [1, 1])),
            ("hex_bad", "good", 1, Dict("rat" => [2, 1])),
            ("invalid", "good", -1, Dict("rat" => [1, 1])),
            ("same", "same", 1, Dict("rat" => [-1, 1])),
            ("semion", "semion", -1, Dict("coeffs" => [1, 0, 1],
                "root_order" => "real_imag_lex_exact@v1", "root_index" => 2)),
            ("singular", "good", 1, Dict("rat" => [0, 1])),
            ("skipped", "bad", 0, Dict("rat" => [1, 1])),
            ("unresolved", "good", 1, Dict("rat" => [1, 0])),
        ]
        braided = map(children) do (id, parent, f, r)
            spec = fusion(f)
            spec["R"]["1|1|0|1|1"] = r
            Dict("presentation_id" => id, "parent_fusion_presentation_id" => parent,
                 "transport" => spec)
        end
        input = Dict("schema" => INPUT_SCHEMA, "source_id" => "independent-c6-owners",
            "fusion_presentations" => [Dict("presentation_id" => id,
                "transport" => parents[id]) for id in sort!(collect(keys(parents)))],
            "braided_presentations" => braided)
        original = deepcopy(input)
        result = replay_presentations(input)
        @test input == original
        @test result["fusion_execution_count"] == 3
        @test length(result["fusion_results"]) == 4
        @test result["braided_presentation_count"] == 8
        @test result["braided_attempt_count"] == 7
        @test result["braided_kernel_execution_count"] == 6
        expected = Dict("good" => "PROVED", "hex_bad" => "DISPROVED",
            "invalid" => "INPUT_INVALID", "same" => "PROVED", "semion" => "PROVED",
            "singular" => "DISPROVED", "skipped" => nothing, "unresolved" => "UNRESOLVED")
        @test Dict(row["presentation_id"] => (row["braided"] === nothing ? nothing :
            row["braided"]["outcome"]) for row in result["braided_results"]) == expected
    end
end

# These are the mathematical sentinels formerly exercised through the F/R
# coordinate-blob adapters. Both implementations now read the same complete
# spec directly. Input generation is shared; the two proof algorithms are not.
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "test_support", "MatrixPresentationFixtures.jl"))
using .MatrixPresentationFixtures, Nemo

@testset "direct complete matrix F/R independent controls" begin
    mktempdir() do temporary
        path = joinpath(temporary, "complete.spec.json")
        function check(document, fusion, braided)
            original = deepcopy(document)
            write_document(path, document)
            @test first(Verify.verify_fusion_category_v2(path)) == fusion
            @test first(AtlasRIndependent.AtlasFIndependent.verify(path)) == fusion
            @test first(Verify.verify_braided_v2(path)) == braided
            @test first(AtlasRIndependent.verify(path)) == braided
            @test document == original
        end
        fixture = joinpath(@__DIR__, "..", "fixtures", "mult_control_a4.spec.json")
        labels, unit, n, f, r = Verify.load_spec_v2(fixture)
        a4 = JSON.parsefile(fixture)
        @test length(a4["F"]) == 123 && maximum(values(n)) == 2
        check(a4, :PROVED, :PROVED)
        # Same complete values, not a new F/R producer or equation compiler.
        compact = deepcopy(a4)
        compact["coefficient_field"] = Dict("coeffs"=>[1,0,-1,0,1],
            "root_order"=>"real_imag_lex_exact@v1", "root_index"=>4)
        reader = AF.SpecIO.ExactValueDecoder(compact["coefficient_field"])
        for table in ("F", "R"), (key, raw) in a4[table]
            haskey(raw,"rat") && continue
            p, index = raw["coeffs"], raw["root_index"]
            coefficients = if p in ([-3,0,1],[-1,0,3],[-1,0,27])
                d = p[end]==1 ? 1 : p[end]==3 ? 3 : 9
                [QQ(0),QQ(2,d),QQ(0),QQ(-1,d)]
            elseif p in ([1,1,1],[1,3,9])
                scale = QQ(1,p[end]==1 ? 1 : 3)
                index==1 ? [QQ(0),QQ(0),-scale] : [-scale,QQ(0),scale]
            else
                error("unaccounted A4 coefficient")
            end
            compact[table][key] = Dict("coordinates"=>[[BigInt(numerator(q)),BigInt(denominator(q))]
                                                     for q in coefficients])
            @test AF.SpecIO.decode_exact_value!(reader,compact[table][key]) == Verify.rebuild_exact(raw)
        end
        check(compact, :PROVED, :PROVED)
        parent = merge(compact,Dict("R"=>Dict()))
        changed_embedding = deepcopy(compact)
        changed_embedding["coefficient_field"]["root_index"] = 3
        unreadable = deepcopy(compact)
        unreadable["F"][first(keys(unreadable["F"]))] = Dict("coordinates"=>Any[])
        inputs = Dict("schema"=>INPUT_SCHEMA,"source_id"=>"field-parent-control",
            "fusion_presentations"=>[Dict("presentation_id"=>"parent","transport"=>parent)],
            "braided_presentations"=>[Dict("presentation_id"=>label,
                "parent_fusion_presentation_id"=>"parent","transport"=>child)
                for (label,child) in (("changed",changed_embedding),("compact",compact),
                                      ("original",a4),("unreadable",unreadable))])
        result = replay_presentations(inputs)
        @test result["fusion_execution_count"] == 1
        @test result["braided_kernel_execution_count"] == 2
        @test [row["braided"]["outcome"] for row in result["braided_results"]] ==
            ["INPUT_INVALID","PROVED","PROVED","UNRESOLVED"]
        @test !last(result["braided_results"])["braided_kernel_executed"]
        @test occursin("reconstruction unavailable",last(result["braided_results"])["braided"]["detail"])
        for invalid in (Dict("coordinates"=>Any[Any[true,1]]),
                        Dict("coordinates"=>Any[Any[1,0]]))
            bad = deepcopy(compact)
            bad["F"][first(keys(bad["F"]))] = invalid
            write_document(path,bad)
            @test first(AtlasRIndependent.verify(path)) == :UNRESOLVED
        end
        # Independent equations share only byte/coefficient intake. Repeated
        # values still get separate editable objects, and no primary verifier
        # module is loaded by the independent module itself.
        @test !isdefined(AF,:Verify)
        @test !isdefined(AtlasRIndependent,:Verify)
        Q = Nemo.QQBarField()
        gauge = Dict(key => identity_matrix(Q, m) for (key, m) in n if m > 0)
        gauge[("3", "3", "3")] = matrix(Q, [Q(2) Q(1); Q(0) Q(1)])
        gf, gr = gauge_tables(labels, unit, n, f, r, gauge)
        @test gr[("3", "3", "3")][(1, 2)] != gr[("3", "3", "3")][(2, 1)]
        check(exact_matrix_document(a4, gf, gr), :PROVED, :PROVED)
        for (table, key, expected_f) in (
                ("F", "1|3|3|3|3|3|1|1|2|1", :INPUT_INVALID),
                ("R", "1|3|3|1|1", :PROVED))
            bad = deepcopy(a4)
            bad[table][key] = Dict("rat" => [table == "F" ? 1 : 0, 1])
            check(bad, expected_f, :INPUT_INVALID)
        end
        _z2_transport(path)
        z2 = JSON.parsefile(path)
        z2["ring"], z2["cat"] = "Z2", "complete-control"
        for (table, value, expected_f) in (("F", 0, :DISPROVED),
                ("F", 2, :DISPROVED), ("R", 0, :PROVED), ("R", 2, :PROVED))
            bad = deepcopy(z2)
            bad[table][first(keys(bad[table]))] = Dict("rat" => [value, 1])
            check(bad, expected_f, :DISPROVED)
        end
        # Noncommutative Vec(S3) has a complete associator, but no braiding.
        group = JSON.parsefile(joinpath(@__DIR__, "..", "fixtures", "vec_s3.json"))
        labels, unit = group["basis_labels"], group["unit_label"]
        product = Dict((row["a"], row["b"]) => row["c"] for row in group["fusion_coefficients"])
        nonunit = filter(!=(unit), labels)
        s3 = Dict("schema" => "spec@v3", "indexing" => "multiplicity@v2",
            "ring" => "Vec(S3)", "cat" => "trivial-associator",
            "labels" => labels, "unit" => unit, "multiplicity_free" => true, "unrecognised" => [],
            "N" => [[a, b, c, 1] for ((a, b), c) in product],
            "F" => Dict(join((a, b, c, product[(product[(a,b)],c)],
                product[(a,b)], product[(b,c)], "1", "1", "1", "1"), "|") => Dict("rat" => [1,1])
                for a in nonunit for b in nonunit for c in nonunit),
            "R" => Dict(join((a, b, product[(a,b)], "1", "1"), "|") => Dict("rat" => [1,1])
                for a in nonunit for b in nonunit if product[(a,b)] == product[(b,a)]))
        check(s3, :PROVED, :DISPROVED)
    end
end

println("atlas_independent_progress_test: PASS")
