#!/usr/bin/env julia

"""Independent per-record exact N/FP derivation for the S+h replay lane."""

include(joinpath(@__DIR__, "anyonwiki_fp_dimensions_independent.jl"))
include(joinpath(@__DIR__, "anyonwiki_sl2_exact_source_parse_independent.jl"))

const REQUEST_SCHEMA =
    "anyonwiki-exact-based-ring-fp-independent-request@v1-candidate"
const RESULT_SCHEMA =
    "anyonwiki-exact-based-ring-fp-independent-result@v1-candidate"

function derive_task(task)
    Set(keys(task)) == Set(["ring_source_key", "page_text", "multtab_text"]) ||
        fail("independent per-record N/FP task has the wrong field set")
    ring = String(task["ring_source_key"])
    page = String(task["page_text"])
    multtab = String(task["multtab_text"])
    labels, unit, tensor = parse_multtab(multtab, ring)
    parse_page_fusion(page, ring) == tensor || fail(
        "independent page fusion table differs from multtab.csv")
    Verify.verify_based_ring(labels, unit, tensor)[1] == :PROVED || fail(
        "independent exact N is not a proved based ring")
    dimensions = Verify.perron_dims(labels, unit, tensor)
    dimensions === nothing && fail(
        "independent exact FP roots are unresolved")
    coefficients = [
        Any[a, b, c, tensor[(a, b, c)]]
        for a in labels for b in labels for c in labels
        if get(tensor, (a, b, c), BigInt(0)) > 0
    ]
    total = sum(dimensions[label]^2 for label in labels)
    return Dict(
        "ring_source_key" => ring,
        "rank" => length(labels),
        "labels" => labels,
        "unit_label" => unit,
        "fusion_coefficients" => coefficients,
        "zero_coefficients_implicit" => true,
        "page_fusion_tensor_equals_multtab" => true,
        "based_ring_axioms_proved" => true,
        "fp_dimensions" => [Dict(
            "object_ordinal" => index,
            "basis_label" => label,
            "exact_value" => real_root_identity(dimensions[label]),
        ) for (index, label) in enumerate(labels)],
        "alias_expression_exact_values" => [Dict(
            "object_ordinal" => index,
            "basis_label" => label,
            "exact_value" =>
                AnyonWikiSL2ExactIndependent.serialize_exact(
                    dimensions[label]),
        ) for (index, label) in enumerate(labels)],
        "total_fp_dimension_squared" => real_root_identity(total),
        "derivation_state" => "EXACT_FROM_COMPLETE_N",
    )
end

function execute_request(request)
    Set(keys(request)) == Set(["schema", "tasks"]) || fail(
        "independent per-record N/FP request has the wrong field set")
    request["schema"] == REQUEST_SCHEMA || fail(
        "independent per-record N/FP request schema is wrong")
    request["tasks"] isa Vector || fail(
        "independent per-record N/FP tasks are not a list")
    return Dict(
        "schema" => RESULT_SCHEMA,
        "status" => "PASS",
        "results" => [derive_task(task) for task in request["tasks"]],
        "source_truth_authority" => false,
        "blind_product_reproduction_authority" => false,
        "record_disposition_authority" => false,
        "release_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
        "union_authority" => false,
    )
end

function independent_main()
    try
        request = JSON.parse(read(stdin, String))
        println(JSON.json(execute_request(request)))
    catch error
        if error isa IndependentFPRejected
            println(JSON.json(Dict(
                "schema" => RESULT_SCHEMA,
                "status" => "REJECTED",
                "message" => error.message,
            )))
            return
        end
        rethrow()
    end
end

function _stream_response(request)
    try
        schema = get(request, "schema", nothing)
        if schema == REQUEST_SCHEMA
            return execute_request(request)
        elseif schema ==
                "anyonwiki-sl2-exact-independent-kernel-request@v1-candidate"
            return AnyonWikiSL2ExactIndependent.execute(request)
        end
        return Dict(
            "schema" => "anyonwiki-independent-stream-result@v1-candidate",
            "status" => "REJECTED",
            "message" => "independent stream request schema is unsupported",
        )
    catch error
        if error isa IndependentFPRejected
            return Dict(
                "schema" => RESULT_SCHEMA,
                "status" => "REJECTED",
                "message" => error.message,
            )
        elseif error isa AnyonWikiSL2ExactIndependent.IndependentRejected
            return Dict(
                "schema" =>
                    "anyonwiki-sl2-exact-independent-kernel-result@v1-candidate",
                "status" => "REJECTED",
                "message" => error.message,
            )
        end
        rethrow()
    end
end

function stream_main()
    for raw in eachline(stdin)
        request = JSON.parse(raw)
        println(JSON.json(_stream_response(request)))
        flush(stdout)
    end
end

if abspath(PROGRAM_FILE) == abspath(@__FILE__)
    "--stream" in ARGS ? stream_main() : independent_main()
end
