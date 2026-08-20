#!/usr/bin/env julia

import JSON

include(joinpath(
    @__DIR__, "anyonwiki_sl2_source_datum_validity_independent.jl"))

function main()
    request = JSON.parse(read(stdin, String))
    projected = execute_with_projection_policy(
        request; cyclotomic_projection_enabled=true)
    fallback = execute_with_projection_policy(
        request; cyclotomic_projection_enabled=false)
    projected_science = deepcopy(projected)
    fallback_science = deepcopy(fallback)
    delete!(projected_science, "implementation_observations")
    delete!(fallback_science, "implementation_observations")
    projected_science == fallback_science || error(
        "exact cyclotomic and complete QQBar results differ")
    projected_observations = projected["implementation_observations"]
    fallback_observations = fallback["implementation_observations"]
    projected_observations["exact_cyclotomic_block_count"] > 0 || error(
        "real focused request did not exercise exact cyclotomic arithmetic")
    fallback_observations["exact_cyclotomic_block_count"] == 0 || error(
        "forced complete QQBar differential used cyclotomic arithmetic")
    fallback_observations["complete_qqbar_fallback_block_count"] ==
        fallback_observations["block_count"] || error(
        "forced complete QQBar differential omitted a block")
    println(JSON.json(Dict(
        "schema" =>
            "anyonwiki-sl2-cyclotomic-differential-test@v1-candidate",
        "status" => "PASS",
        "block_count" => projected_observations["block_count"],
        "exact_cyclotomic_block_count" =>
            projected_observations["exact_cyclotomic_block_count"],
        "complete_qqbar_differential_block_count" =>
            fallback_observations["complete_qqbar_fallback_block_count"],
        "complete_science_projection_equal" => true,
        "numerical_tolerance_used" => false,
        "equation_omission_used" => false,
        "rank_or_record_cap_used" => false,
    )))
end

main()
