#!/usr/bin/env julia

using Test
import JSON
import SHA
import Nemo

include(joinpath(@__DIR__, "src", "MatrixEquivalence.jl"))
using .MatrixEquivalence
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
using .ExactRuntimeProbe
include(joinpath(@__DIR__, "src", "MatrixEquivalencePersistedReplay.jl"))
include(joinpath(@__DIR__, "test_support", "MatrixPresentationFixtures.jl"))

const FIXTURE = joinpath(
    @__DIR__, "..", "fixtures", "mult_control_a4.spec.json")
const CLASSIFICATION_CERTIFICATE = joinpath(
    @__DIR__, "..", "fixtures",
    "a4_neargroup_classification_certificate.json")

@testset "ordinary factor boundary exposes native phases without changing factors" begin
    CF = MatrixEquivalence.CoefficientFields
    K,_ = Nemo.cyclotomic_field(5)
    P,t = Nemo.polynomial_ring(Nemo.QQ, "t")
    expected = CF.observed_field_factorization(K, t^2-2)
    prior = CF.Hecke.get_verbosity_level(:PolyFactor)
    mktempdir() do directory
        open(joinpath(directory, "stdout"), "w+") do output
            open(joinpath(directory, "stderr"), "w+") do diagnostics
                events = String[]
                observer = (phase,kind,id,ordinal,count,state;message=nothing) ->
                    push!(events, state)
                actual = redirect_stdout(output) do
                    redirect_stderr(diagnostics) do
                        CF.observed_field_factorization(K, t^2-2; progress=observer)
                    end
                end
                @test Dict(actual) == Dict(expected)
                @test events == ["STARTED", "RETURNED"]
                @test CF.Hecke.get_verbosity_level(:PolyFactor) == prior
                seekstart(output)
                @test isempty(read(output, String))
                seekstart(diagnostics)
                @test occursin("Trager", read(diagnostics, String))
                broken = CF.observed_field_factorization(K, t^2-2;
                    progress=(args...;kwargs...) -> error("observer unavailable"))
                @test Dict(broken) == Dict(expected)
                @test CF.Hecke.get_verbosity_level(:PolyFactor) == prior
                empty!(events)
                @test_throws Exception CF.observed_field_factorization(
                    K, zero(P); progress=observer)
                @test events == ["STARTED", "FAILED"]
                @test CF.Hecke.get_verbosity_level(:PolyFactor) == prior
            end
        end
    end
end

@testset "complete matrix-pair coefficient descriptor roundtrip" begin
    CF = MatrixEquivalence.CoefficientFields
    # Use the actual pair value-selection owner, including the joint F/R case.
    side = MatrixEquivalence._pair_side(FIXTURE,
        MatrixEquivalence.Verify._load_matrix_spec_envelope(FIXTURE))
    polynomial_ring,_ = Nemo.polynomial_ring(Nemo.QQ, "t")
    for braided in (false, true)
        values = MatrixEquivalence._pair_values(side, side, braided)
        home = CF.relative_coefficient_home(values)
        replay = CF.coefficient_home_from_descriptor(values, home.descriptor)
        @test home.route == CF.COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE
        @test replay.route == "embedded_primitive@v1"
        @test home.descriptor == replay.descriptor
        @test Set(keys(home.val2field)) == Set(keys(replay.val2field))
        for value in Set(values), field in (home, replay)
            coordinate = get(field.val2field, value, nothing)
            if coordinate === nothing
                @test Nemo.degree(Nemo.minpoly(polynomial_ring, value)) == 1
            else
                @test CF.embedded_value(field.field, field.embedding_root, coordinate) == value
            end
        end
    end
end

function artifact_reference(identity, schema, raw)
    Dict{String,Any}(
        "schema" => "scientific-artifact-reference@v1",
        "artifact_id" => identity,
        "artifact_schema" => schema,
        "media_type" => "application/json",
        "byte_count" => length(raw),
        "sha256" => bytes2hex(SHA.sha256(raw)))
end

function parent_pair(candidate_path, reference_path; profile = "fusion_category")
    subjects = [
        artifact_reference(
            "matrix-parent-a", JSON.parsefile(candidate_path)["schema"], read(candidate_path)),
        artifact_reference(
            "matrix-parent-b", JSON.parsefile(reference_path)["schema"], read(reference_path)),
    ]
    receipts = [
        artifact_reference(
            "matrix-parent-receipt-a",
            "scientific-verification-receipt@v1-candidate",
            collect(codeunits("receipt-a"))),
        artifact_reference(
            "matrix-parent-receipt-b",
            "scientific-verification-receipt@v1-candidate",
            collect(codeunits("receipt-b"))),
    ]
    members = Any[
        Dict{String,Any}(
            "subject" => subject,
            "parent_receipt" => receipt,
            "parent_receipt_id" => receipt["artifact_id"])
        for (subject, receipt) in zip(subjects, receipts)]
    sort!(
        members;
        by = row -> (
            row["subject"]["artifact_id"], row["parent_receipt_id"]))
    body = Dict{String,Any}(
        "authority" =>
            "frozen_proved_parent_pair_no_equivalence_verdict_no_quotient_no_writer",
        "categorical_profile" => profile,
        "member_proposition_profile" =>
            profile == "fusion_category" ? "fusion-category-validity@v1" : "braided-fusion-category-validity@v1",
        "members" => members,
        "pair_semantics" =>
            "one_unordered_pair_of_proved_presentations",
        "scientific_verdict" => "NONE",
        "solution_family_exhaustion_authority" => false,
        "exact_equivalence_authority" => false,
        "global_quotient_authority" => false,
        "category_identity_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    Dict{String,Any}(
        "schema" =>
            "scientific-exact-presentation-pair@v1-candidate",
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "pair_id" => "exact-presentation-pair-sha256-" *
            bytes2hex(SHA.sha256(
                collect(codeunits("matrix-parent-pair")))),
        "body" => body)
end

function write_json(path, document)
    open(path, "w") do handle
        JSON.print(handle, document)
    end
end

@testset "self-braiding trace exclusion and full-gauge invariance" begin
    ME=MatrixEquivalencePersistedReplay.MatrixEquivalence
    Q=ME.QQBAR
    base=JSON.parsefile(FIXTURE)
    labels,unit,N,F,R=ME.Verify.load_spec_v2(FIXTURE)
    gauge=Dict(space=>Nemo.identity_matrix(Q,n) for (space,n) in N if n>0)
    gauge[("3","3","3")]=Nemo.matrix(Q,[Q(2)+sqrt(Q(-1)) Q(1);Q(0) Q(1)])
    # Distinct input objects have independent gauges: trace(R_ab) is NOT invariant.
    gauge[("1p","3","3")]=Nemo.matrix(Q,[Q(2);;])
    gf,gr=MatrixPresentationFixtures.gauge_tables(labels,unit,N,F,R,gauge)
    @test R[("1p","3","3")][(1,1)]!=gr[("1p","3","3")][(1,1)]
    @test R[("3","3","3")]!=gr[("3","3","3")]
    transformed=MatrixPresentationFixtures.relabel_document(
        MatrixPresentationFixtures.exact_matrix_document(base,gf,gr),
        Dict(a=>"new-"*a for a in labels))
    mktempdir() do directory
        target=joinpath(directory,"gauge.json")
        write_json(target,transformed)
        @test ME.Verify.verify_braided_v2(target)[1]==:PROVED
        a=ME._load_proved_side(FIXTURE);b=ME._load_proved_side(target)
        @test ME._self_braiding_traces(a)==ME._self_braiding_traces(b)
        @test ME._self_braiding_trace_obstruction(a,b)===nothing
        changed=deepcopy(a)
        changed.RM[("3","3","3")][(1,1)]+=1
        @test ME._self_braiding_trace_obstruction(a,changed)!==nothing
        # Equal trace is not a complete spectral/classification criterion.
        collision=deepcopy(a)
        collision.RM[("3","3","3")][(1,1)]+=1
        collision.RM[("3","3","3")][(2,2)]-=1
        @test ME._self_braiding_trace_obstruction(a,collision)===nothing

        z2=Dict{String,Any}("schema"=>"spec@v3","indexing"=>"multiplicity@v2",
            "ring"=>"C2","cat"=>"trace-control","labels"=>["u","x"],"unit"=>"u",
            "N"=>Any[Any[a,b,a==b ? "u" : "x",1] for a in ("u","x") for b in ("u","x")],
            "F"=>Dict("x|x|x|x|u|u|1|1|1|1"=>Dict("rat"=>[1,1])),
            "R"=>Dict("x|x|u|1|1"=>Dict("rat"=>[1,1])),
            "unrecognised"=>Any[],"multiplicity_free"=>true)
        x,y,p=(joinpath(directory,name*".json") for name in ("x","y","pair"))
        write_json(x,z2)
        z2["R"]["x|x|u|1|1"]=Dict("rat"=>[-1,1]);write_json(y,z2)
        for path in (x,y)
            @test ME.Verify.verify_braided_v2(path)[1]==:PROVED
        end
        write_json(p,parent_pair(x,y;profile="braided_fusion_category"))
        phases=String[]
        result=ME._decide_proved_pair(x,y,"braided_fusion_category",p;
            coefficient_home_constructor=(_values;progress=nothing)->error("trace exclusion built a field"),
            progress=(phase,args...;kwargs...)->push!(phases,phase))
        @test result["outcome"]=="DISTINCT"
        @test result["proof_kind"]=="EXACT_SELF_BRAIDING_TRACE_EXCLUSION"
        @test "SELF_BRAIDING_TRACE" in phases
        @test all(phase->!occursin("ISOMORPHISM",phase) && !occursin("GAUGE",phase),phases)
        # Replay consumes mathematical evidence, not producer observation fields.
        result["evidence"]=Dict("equivalence_ruleset"=>ME.PAIR_RULESET,
            "self_braiding_trace_obstruction"=>result["evidence"]["self_braiding_trace_obstruction"])
        replay=MatrixEquivalencePersistedReplay.replay_pair_result(x,y,"braided_fusion_category",result)
        @test replay["replay_state"]=="EXACT_TERMINAL_REPLAY_VALID"
        @test replay["proof_replay"]["unit_fixing_based_ring_isomorphism_count_recomputed"]===nothing
        for field in ("candidate_count","reference_count","multiplicity")
            wrong=deepcopy(result);wrong["evidence"]["self_braiding_trace_obstruction"][field]+=1
            @test MatrixEquivalencePersistedReplay.replay_pair_result(x,y,"braided_fusion_category",wrong)["replay_state"]=="REPLAY_REJECTED"
        end
        wrong=deepcopy(result);wrong["evidence"]["self_braiding_trace_obstruction"]["trace"]=Dict("rat"=>[9,1])
        @test MatrixEquivalencePersistedReplay.replay_pair_result(x,y,"braided_fusion_category",wrong)["replay_state"]=="REPLAY_REJECTED"
        @test MatrixEquivalencePersistedReplay.replay_pair_result(x,x,"braided_fusion_category",result)["replay_state"]=="REPLAY_REJECTED"
        wrong=deepcopy(result);wrong["categorical_profile"]="fusion_category"
        @test MatrixEquivalencePersistedReplay.replay_pair_result(x,y,"fusion_category",wrong)["replay_state"]=="REPLAY_REJECTED"
        fusion=ME._decide_loaded(ME._load_proved_side(x),ME._load_proved_side(y),"fusion_category")
        @test fusion["outcome"]=="EQUIVALENT" # Same F, different braiding.
    end
end

@testset "matrix receipt-consuming C7" begin
    mktempdir() do temporary
        candidate_path = joinpath(temporary, "candidate.json")
        reference_path = joinpath(temporary, "reference.json")
        pair_path = joinpath(temporary, "pair.json")
        twisted_path = joinpath(temporary, "twisted.json")
        twisted_pair_path = joinpath(temporary, "twisted-pair.json")
        cp(FIXTURE, candidate_path)
        classification = JSON.parsefile(CLASSIFICATION_CERTIFICATE)
        twisted_class = only([
            row for row in classification["classes"]
            if occursin("nontrivial", row["class_id"])])
        write_json(twisted_path, twisted_class["representative_spec"])
        reference = JSON.parsefile(FIXTURE)
        reference["cat"] = "byte-distinct receipt-bound reference"
        write_json(reference_path, reference)
        pair = parent_pair(candidate_path, reference_path)
        write_json(pair_path, pair)
        twisted_pair = parent_pair(candidate_path, twisted_path)
        write_json(twisted_pair_path, twisted_pair)

        standalone_seconds = @elapsed standalone =
            MatrixEquivalence.decide_pair(
                candidate_path, reference_path, "fusion_category")
        @test standalone["outcome"] == "EQUIVALENT"
        @test standalone["proof_kind"] ==
            "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"
        standalone_distinct_seconds = @elapsed standalone_distinct =
            MatrixEquivalence.decide_pair(
                candidate_path, twisted_path, "fusion_category")
        @test standalone_distinct["outcome"] == "DISTINCT"
        @test standalone_distinct["proof_kind"] ==
            "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION"

        # A genuinely noncyclotomic matrix gauge reaches the public fallback,
        # not a constructor injected by the test. Keep full parent verification,
        # every ring map and serialized terminal replay in the same consumer.
        ME = MatrixEquivalence
        labels, unit, N, F, R = ME.Verify.load_spec_v2(FIXTURE)
        gauge = Dict(space => Nemo.identity_matrix(ME.QQBAR, n) for (space,n) in N if n > 0)
        gauge[("3", "3", "3")] = Nemo.matrix(ME.QQBAR,
            [Nemo.root(ME.QQBAR(2),3) ME.QQBAR(1); ME.QQBAR(0) ME.QQBAR(1)])
        changed_F, changed_R = MatrixPresentationFixtures.gauge_tables(labels,unit,N,F,R,gauge)
        changed_path, changed_result = joinpath.(temporary, ("gauged.json", "gauged-result.json"))
        write_json(changed_path, MatrixPresentationFixtures.exact_matrix_document(
            JSON.parsefile(FIXTURE), changed_F, changed_R))
        routes = String[]
        changed = ME.decide_pair(changed_path, twisted_path, "fusion_category";
            progress=(phase,kind,id,ordinal,count,state;message=nothing)->begin
                phase=="COEFFICIENT_HOME_ROUTE" && state=="RETURNED" && push!(routes,id)
            end)
        @test "embedded-relative" in routes
        @test changed["outcome"] == standalone_distinct["outcome"]
        @test changed["proof_kind"] == standalone_distinct["proof_kind"]
        @test length(changed["evidence"]["unit_ideal_certificates"]) == 2
        write_json(changed_result, changed)
        replay = MatrixEquivalencePersistedReplay.replay_serialized_pair(
            changed_path, twisted_path, "fusion_category", changed_result
        )
        @test (replay["replay_state"], replay["detail"]) == ("EXACT_TERMINAL_REPLAY_VALID", "")

        # Poison both endpoint-verification entrypoints after establishing the
        # unchanged standalone oracle.  The parent-receipt route must still
        # execute the complete pair proposition, proving it does not replay
        # either endpoint's local predicates.
        @eval MatrixEquivalence.Verify begin
            function _verify_fusion_category_v2_loaded(_loaded)
                error("receipt-consuming pair replayed fusion validity")
            end
            function _verify_braided_after_fusion_v2_loaded(_loaded)
                error("receipt-consuming pair replayed braided validity")
            end
        end
        receipt_seconds = @elapsed receipt_bound =
            MatrixEquivalence.decide_proved_pair(
                candidate_path, reference_path, "fusion_category", pair_path)
        @test receipt_bound["outcome"] == standalone["outcome"]
        @test receipt_bound["proof_kind"] == standalone["proof_kind"]
        evidence = receipt_bound["evidence"]
        @test evidence["proved_parent_receipt_mode"] === true
        @test evidence["repeated_object_verification_skipped"] === true
        @test evidence["global_quotient_claimed"] === false
        @test evidence["parent_receipt_ids"] == [
            "matrix-parent-receipt-a", "matrix-parent-receipt-b"]

        receipt_distinct_seconds = @elapsed receipt_bound_distinct =
            MatrixEquivalence.decide_proved_pair(
                candidate_path, twisted_path, "fusion_category",
                twisted_pair_path)
        @test receipt_bound_distinct["outcome"] ==
            standalone_distinct["outcome"]
        @test receipt_bound_distinct["proof_kind"] ==
            standalone_distinct["proof_kind"]
        @test receipt_bound_distinct["evidence"][
            "repeated_object_verification_skipped"] === true
        @test length(receipt_bound_distinct["evidence"][
            "unit_ideal_certificates"]) == 2

        failed = MatrixEquivalence._decide_proved_pair(
            candidate_path, twisted_path, "fusion_category", twisted_pair_path;
            coefficient_home_constructor = (_values; progress = nothing) -> error(
                "controlled coefficient conversion failure /private/control/field token=example-control\nprivate traceback"))
        @test failed["outcome"] == "INDETERMINATE"
        @test failed["proof_kind"] == "IMPLEMENTATION_FAILURE"
        @test occursin("ErrorException: controlled coefficient conversion failure", failed["detail"])
        @test !occursin("/private/", failed["detail"])
        @test !occursin("example-control", failed["detail"])
        @test !occursin("traceback", failed["detail"])
        @test failed["subjects"] == receipt_bound_distinct["subjects"]
        @test !haskey(failed["evidence"], "unit_ideal_certificates")
        @test length(MatrixEquivalence.Verify.failure_detail(ErrorException("x"^1000))) < 360
        malformed_path = joinpath(temporary, "malformed.json")
        write(malformed_path, "{")
        replay = MatrixEquivalencePersistedReplay.replay_pair_result(
            malformed_path, reference_path, "fusion_category", receipt_bound_distinct)
        @test replay["replay_state"] == "REPLAY_REJECTED"
        @test occursin("SpecificationInputError", replay["detail"])
        @test !occursin(temporary, replay["detail"])
        @test isempty(replay["proof_replay"])

        direct_with_injection = MatrixEquivalence._decide_proved_pair(
            candidate_path, reference_path, "fusion_category", pair_path;
            coefficient_home_constructor =
                (_values; progress = nothing) ->
                    error("direct witness unexpectedly built a field"))
        @test direct_with_injection["outcome"] == "EQUIVALENT"
        @test direct_with_injection["proof_kind"] ==
            receipt_bound["proof_kind"]

        experimental_output_path = mkdir(joinpath(temporary, "relative-pair"))
        experimental_stdout_path = joinpath(
            temporary, "relative-pair.stdout")
        experimental_stderr_path = joinpath(
            temporary, "relative-pair.stderr")
        driver = joinpath(
            @__DIR__, "matrix_equivalence_parent_receipt_driver.jl")
        julia_command = Base.julia_cmd()
        project_directory = dirname(Base.active_project())
        expected_relative_route = MatrixEquivalence.CoefficientFields.COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE
        command = `$julia_command --startup-file=no --history-file=no --project=$project_directory $driver $candidate_path $twisted_path fusion_category $twisted_pair_path $experimental_output_path $expected_relative_route`
        process = open(experimental_stdout_path, "w") do stdout_handle
            open(experimental_stderr_path, "w") do stderr_handle
                run(pipeline(
                    ignorestatus(command),
                    stdout = stdout_handle,
                    stderr = stderr_handle))
            end
        end
        @test success(process)
        if success(process)
            experimental = JSON.parsefile(joinpath(experimental_output_path, "kernel.json"))
            @test JSON.parsefile(joinpath(experimental_output_path, "runtime.json")) == ExactRuntimeProbe.observe_julia_runtime()
            replay = JSON.parsefile(joinpath(experimental_output_path, "replay.json"))
            @test replay["replay_state"] == "EXACT_TERMINAL_REPLAY_VALID"
            @test replay["proof_replay"]["unit_fixing_based_ring_isomorphism_count_recomputed"] == 2
            @test experimental["outcome"] ==
                receipt_bound_distinct["outcome"]
            @test experimental["proof_kind"] ==
                receipt_bound_distinct["proof_kind"]
            @test experimental["evidence"][
                "nondefault_coefficient_home_experiment"] === true
            @test experimental["evidence"][
                "coefficient_home_construction_requested"] ==
                expected_relative_route
            @test experimental["evidence"][
                "coefficient_home_construction_observed"] ==
                expected_relative_route
            @test experimental["evidence"][
                "default_coefficient_home_route_changed"] === false
            @test experimental["evidence"][
                "scientific_process_runtime_attested"] === true
            @test occursin(
                "COEFFICIENT_HOME_RELATIVE_MERGE",
                read(experimental_stderr_path, String))
        end

        forged = deepcopy(pair)
        forged["body"]["members"][1]["subject"]["sha256"] =
            repeat("0", 64)
        forged_path = joinpath(temporary, "forged-pair.json")
        write_json(forged_path, forged)
        rejected = MatrixEquivalence.decide_proved_pair(
            candidate_path, reference_path, "fusion_category", forged_path)
        @test rejected["outcome"] == "INPUT_INVALID"
        @test rejected["proof_kind"] ==
            "PROVED_PARENT_PAIR_CONTRACT_FAILURE"

        println(
            "matrix parent-receipt differential: standalone=",
            round(standalone_seconds; digits = 3), "s receipt-bound=",
            round(receipt_seconds; digits = 3), "s; distinct standalone=",
            round(standalone_distinct_seconds; digits = 3),
            "s receipt-bound=",
            round(receipt_distinct_seconds; digits = 3), "s")
    end
end

# These sentinels intentionally replace methods in the separate replay module.
# Run them last: ordinary negative-certificate replay still needs enumeration.
@testset "supplied full matrix witnesses bypass search, not F/R or invertibility" begin
    ME = MatrixEquivalencePersistedReplay.MatrixEquivalence
    Q = Nemo.QQBarField()
    labels, unit, fusion, fblocks, rblocks = ME.Verify.load_spec_v2(FIXTURE)
    gauge = Dict(space => Nemo.identity_matrix(Q, n) for (space, n) in fusion if n > 0)
    gauge[("3", "3", "3")] = Nemo.matrix(Q, [2 1; 0 1])
    gauged_f, gauged_r = MatrixPresentationFixtures.gauge_tables(labels, unit, fusion, fblocks, rblocks, gauge)
    target = MatrixPresentationFixtures.exact_matrix_document(JSON.parsefile(FIXTURE), gauged_f, gauged_r)
    # Neither this label permutation nor the non-diagonal basis is its inverse.
    sigma = Dict("1"=>"1", "1p"=>"3", "3"=>"1pp", "1pp"=>"1p")
    source = MatrixPresentationFixtures.relabel_document(JSON.parsefile(FIXTURE), sigma)
    encoded(blocks) = Dict(join(space, "|") => [[MatrixPresentationFixtures.serialize_qqbar(block[i,j])
        for j in 1:size(block,2)] for i in 1:size(block,1)] for (space,block) in blocks)
    witnesses = [Dict("target_side"=>"candidate", "target_to_source_labels"=>sigma,
                     "target_basis_gauge"=>encoded(gauge)),
                 Dict("target_side"=>"reference", "target_to_source_labels"=>Dict(v=>k for (k,v) in sigma),
                     "target_basis_gauge"=>encoded(Dict(Tuple(sigma[x] for x in space)=>inv(block)
                                                       for (space,block) in gauge)))]
    # This separate module instance leaves the other exhaustive controls intact.
    @eval MatrixEquivalencePersistedReplay.MatrixEquivalence begin
        function based_ring_isomorphisms(A::PairSide, B::PairSide)
            error("supplied witness enumerated all label maps")
        end
    end
    @eval MatrixEquivalencePersistedReplay begin
        function _unit_fixing_based_ring_isomorphisms(candidate, reference)
            error("supplied witness replay enumerated all label maps")
        end
    end
    mktempdir() do directory
        a, b, p, r = (joinpath(directory, name * ".json") for name in ("a", "b", "pair", "result"))
        for profile in ("fusion_category", "braided_fusion_category")
            ta, sb = deepcopy(target), deepcopy(source)
            if profile == "fusion_category"
                ta["R"], sb["R"] = Dict(), Dict()
            end
            write_json(a, ta); write_json(b, sb)
            for path in (a,b)
                verdict = profile == "fusion_category" ? ME.Verify.verify_fusion_category_v2(path) : ME.Verify.verify_braided_v2(path)
                @test verdict[1] == :PROVED
            end
            write_json(p, parent_pair(a,b;profile=profile))
            for witness in witnesses
                result = ME._decide_proved_pair(a,b,profile,p; supplied_witness=witness,
                    coefficient_home_constructor=(_values;progress=nothing)->error("supplied witness built a coefficient home"))
                @test result["outcome"] == "EQUIVALENT"
                @test result["evidence"]["based_ring_isomorphism_count"] === nothing
                @test result["evidence"]["witness_search_route"] == "SUPPLIED_EXACT_WITNESS_REPLAY"
                # The Python pair owner retains operational parent evidence in
                # the kernel and passes only mathematical evidence to replay.
                for key in ("proved_parent_receipt_mode", "frozen_pair_id", "frozen_pair_sha256",
                            "parent_receipt_ids", "closed_object_proposition_consumed_from_parent_receipts",
                            "repeated_object_verification_skipped", "global_quotient_claimed")
                    delete!(result["evidence"], key)
                end
                write_json(r,result)
                replay = MatrixEquivalencePersistedReplay.replay_pair_result(a,b,profile,result)
                @test replay["replay_state"] == "EXACT_TERMINAL_REPLAY_VALID"
                replay["replay_state"] == "EXACT_TERMINAL_REPLAY_VALID" || error(replay["detail"])
                @test replay["proof_replay"]["supplied_witness_only"] === true
                @test replay["proof_replay"]["unit_fixing_based_ring_isomorphism_count_recomputed"] === nothing
                changed = deepcopy(result)
                changed["evidence"]["based_ring_isomorphism_count"] = 1
                write_json(r,changed)
                # This conditional kernel proves the witness, not producer
                # accounting. The Python recorded-replay boundary rejects a
                # supplied-witness record claiming an exhaustive map count.
                @test MatrixEquivalencePersistedReplay.replay_pair_result(a,b,profile,changed) == replay
            end
            for defect in (:oversized, :missing, :singular, :unit, :wrong_map, :wrong_gauge)
                wrong = deepcopy(witnesses[1])
                blocks = wrong["target_basis_gauge"]
                if defect == :oversized
                    push!(blocks["3|3|3"], deepcopy(blocks["3|3|3"][1]))
                elseif defect == :missing
                    delete!(blocks,"3|3|3")
                elseif defect == :singular
                    blocks["3|3|3"][2] = deepcopy(blocks["3|3|3"][1])
                elseif defect == :unit
                    blocks["1|1|1"][1][1] = Dict("rat"=>[2,1])
                elseif defect == :wrong_map
                    wrong["target_to_source_labels"]["1p"] = "1"
                else
                    blocks["3|3|3"] = [[Dict("rat"=>[i==j ? 1 : 0,1]) for j in 1:2] for i in 1:2]
                end
                phases = String[]
                result = ME.decide_proved_pair(a,b,profile,p; supplied_witness=wrong,
                    progress=(phase,args...;kwargs...)->push!(phases,phase))
                @test result["outcome"] ∉ ("EQUIVALENT", "DISTINCT")
                @test all(phase->!occursin("ISOMORPHISM",phase), phases)
                if defect in (:singular, :unit, :wrong_gauge)
                    @test result["proof_kind"] == "WITNESS_REPLAY_FAILED"
                    @test startswith(result["detail"], "exact gauge witness rejected (")
                    expected = defect == :singular ? "singular on" :
                        defect == :unit ? "convention-fixed unit fusion space" : "F equation failed on"
                    @test occursin(expected, result["detail"])
                end
            end
            if profile == "braided_fusion_category"
                # Deliberately inconsistent parent premise tests pair-equation
                # coverage only: unchanged F cannot hide one incorrect R entry.
                ta["R"][first(sort!(collect(keys(ta["R"]))))] = Dict("rat"=>[7,1])
                write_json(a,ta)
                write_json(p,parent_pair(a,b;profile=profile))
                result = ME.decide_proved_pair(a,b,profile,p;supplied_witness=witnesses[1])
                @test result["outcome"] == "INDETERMINATE"
                @test result["proof_kind"] == "WITNESS_REPLAY_FAILED"
                @test occursin("R equation failed on", result["detail"])
            end
        end
    end
end
