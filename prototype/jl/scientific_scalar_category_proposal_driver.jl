#!/usr/bin/env julia

"""Proposal-only scalar category-coordinate solver for F or R children."""

include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
import JSON

const OUTPUT_SCHEMA = "scientific-scalar-category-proposal-output@v1-candidate"

function _spec_document(source, Ftab, Rtab)
    Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "scalar@v1",
        "ring" => String(source["ring"]),
        # Solver position is provenance, not a presentation coordinate.  Keep
        # it in origin_id so duplicate coordinate tables can coalesce exactly.
        "cat" => String(source["cat"]),
        "labels" => String.(source["labels"]),
        "unit" => String(source["unit"]),
        "N" => source["N"],
        "F" => Dict(
            join(key, "|") => Solve._serialize_qqbar(value)
            for (key, value) in Ftab),
        "R" => Dict(
            join(key, "|") => Solve._serialize_qqbar(value)
            for (key, value) in Rtab),
        "unrecognised" => String[],
        "multiplicity_free" => true)
end

function _result(mode, outcome, detail, proposals, raw_count)
    Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "authority" =>
            "untrusted_coordinate_solver_output_no_verdict_no_coverage_no_identity_no_writer",
        "mode" => mode,
        "execution_outcome" => outcome,
        "detail" => detail,
        "raw_engine_candidates_seen" => raw_count,
        "complete_presentations" => proposals,
        "scientific_verdict" => "NONE",
        "solution_family_exhaustion_authority" => false,
        "empty_locus_authority" => false,
        "exact_equivalence_authority" => false,
        "category_identity_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
end

function propose(mode, input_path)
    source = Solve.Verify.load_spec_document(input_path)
    get(source, "schema", nothing) == "spec@v3" ||
        throw(Solve.Verify.SpecificationInputError(
            "category proposal input requires spec@v3"))
    loaded = Solve.Verify._load_spec_v3_scalar_envelope(
        input_path; document = source)
    isempty(loaded.unrecognised) ||
        throw(Solve.Verify.SpecificationInputError(
            "category proposal input contains unrecognised coordinates"))
    labels, unit, Nd, Ftab, Rtab = loaded.data
    if mode == "fusion"
        isempty(Ftab) && isempty(Rtab) ||
            throw(Solve.Verify.SpecificationInputError(
                "fusion proposal route requires exact N-only input"))
        Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
        outcome = Solve.solve_pentagon(labels, unit, Nc)
        if outcome isa Solve.PentagonSolved
            proposals = [
                Dict{String,Any}(
                    "origin_id" => "scalar-pentagon-batch/f-$(index)",
                    "spec" => _spec_document(
                        source, table,
                        Dict{NTuple{3,String},typeof(Solve.QQBAR(1))}()))
                for (index, table) in enumerate(outcome.solutions)]
            return _result(
                mode, "COMPLETED",
                "the normal-return scalar Pentagon batch was fully materialized without object verification",
                proposals, length(outcome.solutions))
        elseif outcome isa Solve.PentagonEmptyCandidate
            return _result(
                mode, "COMPLETED",
                "the solver proposed no F presentation; no empty-locus authority is attached",
                Any[], 0)
        elseif outcome isa Solve.PentagonInvalidRing
            return _result(
                mode, "UNSUPPORTED",
                "the coordinate solver did not accept the supplied based ring",
                Any[], 0)
        else
            return _result(
                mode, "UNSUPPORTED",
                "the scalar Pentagon proposal route did not materialize a closed batch",
                Any[], 0)
        end
    elseif mode == "braiding"
        # A complete rank-one F presentation has an empty non-unit F table.
        # The Python boundary proves the parent role with its scoped receipt;
        # coordinate cardinality must not be used as a proxy for that type.
        isempty(Rtab) ||
            throw(Solve.Verify.SpecificationInputError(
                "braiding proposal route requires exact N/F and no R input"))
        solutions = Solve.solve_hexagon(labels, unit, Nd, Ftab)
        solutions isa AbstractVector ||
            return _result(
                mode, "UNSUPPORTED",
                "the scalar hexagon proposal route did not materialize a closed batch",
                Any[], 0)
        proposals = [
            Dict{String,Any}(
                "origin_id" => "scalar-hexagon-batch/r-$(index)",
                "spec" => _spec_document(
                    source, Ftab, table))
            for (index, table) in enumerate(solutions)]
        return _result(
            mode, "COMPLETED",
            isempty(solutions) ?
                "the solver proposed no R presentation; no empty-locus authority is attached" :
                "the normal-return scalar hexagon batch was fully materialized without child verification",
            proposals, length(solutions))
    end
    error("unsupported category proposal mode")
end

function main()
    length(ARGS) == 2 || error(
        "usage: scientific_scalar_category_proposal_driver.jl MODE INPUT")
    mode, input_path = ARGS
    result = try
        propose(mode, input_path)
    catch error
        if error isa Solve.Verify.SpecificationInputError ||
           error isa Solve.Verify.Exact.ExactInputError
            _result(
                mode, "UNSUPPORTED",
                "the proposal input failed its exact scalar presentation contract",
                Any[], 0)
        elseif error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        else
            if get(ENV, "AUTOTQFT_REPLAY_DEBUG", "0") == "1"
                showerror(stderr, error, catch_backtrace())
                println(stderr)
            end
            _result(
                mode, "IMPLEMENTATION_FAILURE",
                "the scalar category proposal process did not close normally",
                Any[], 0)
        end
    end
    write(stdout, Solve._cjson(result))
end

main()
