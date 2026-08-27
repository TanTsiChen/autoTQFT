#!/usr/bin/env julia
"""Generate one exact complete fusion-only `Z3+3` Cuntz presentation.

The output is an untrusted `spec@v3` proposal until a separate general matrix
verifier accepts it.  No braiding, equivalence, identity, novelty, admission,
census, lifecycle, or product authority is claimed.
"""

using SHA

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .Solve
using .CyclicNearGroupCuntzCategory
using .ScientificExactVerifierProgress

length(ARGS) == 2 || error(
    "usage: cyclic_near_group_cuntz_category_generate.jl SYSTEM OUTPUT.json")

system_name = ARGS[1]
output = abspath(ARGS[2])
ispath(output) && error("cyclic near-group output must be fresh")
isdir(dirname(output)) || error("cyclic near-group output parent is absent")

conjugate_system = if system_name == "Z3+3-primary"
    false
elseif system_name == "Z3+3-conjugate"
    true
else
    error("unsupported cyclic near-group system")
end
invariants = z3_plus_3_invariants(conjugate_system=conjugate_system)
category = construct_z3_plus_3_category(
    invariants;
    category=conjugate_system ?
        "Z3+3-Cuntz-exact-conjugate-gauge" :
        "Z3+3-Cuntz-exact-gauge",
    progress=verifier_progress_callback(
        "cyclic_near_group_cuntz_category",
        "EXACT_CUNTZ_TO_F_COMPILATION",
        system_name * "-compiler";
        unit_kind="EXACT_CONSTRUCTION_CHECK"))
Solve.emit_matrix_spec(
    category.labels, category.unit, category.fusion,
    category.F, output;
    rblocks=category.R,
    ring=category.ring,
    cat=category.category)

raw = read(output)
document = Dict{String,Any}(
    "schema" => "cyclic-near-group-cuntz-generation@v1-candidate",
    "system" => system_name,
    "categorical_profile" => category.categorical_profile,
    "source_branch" => category.source_branch,
    "fusion_nonzero_row_count" => length(category.fusion),
    "F_coordinate_count" =>
        sum(length(block) for block in values(category.F)),
    "R_coordinate_count" => 0,
    "maximum_fusion_multiplicity" => category.maximum_multiplicity,
    "spec_byte_count" => length(raw),
    "spec_sha256" => bytes2hex(SHA.sha256(raw)),
    "complete_Cuntz_invariant_replay" => true,
    "complete_Cuntz_endomorphism_replay" => true,
    "complete_fusion_path_construction" => true,
    "general_category_verifier_executed" => false,
    "unknown_coordinates_selected" => false,
    "general_solver_invoked" => false,
    "braiding_constructed" => false,
    "scientific_authority" => false,
    "execution_authority" => false,
    "category_identity_authority" => false,
    "novelty_authority" => false,
    "release_authority" => false,
    "standalone_authority" => false,
)
print(stdout, Solve._cjson(document), "\n")
