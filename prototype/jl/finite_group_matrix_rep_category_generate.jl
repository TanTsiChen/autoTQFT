#!/usr/bin/env julia
"""Generate one exact finite-group matrix N/F/R proposal.

The fresh output remains an untrusted `spec@v3` proposal until a separate
general-verifier process accepts it.  This driver grants no category identity,
solver-skip, admission, novelty, or release authority.
"""

using SHA

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "FiniteGroupScalarRepCategory.jl"))

using .Solve
using .FiniteGroupScalarRepCategory

length(ARGS) == 2 || error(
    "usage: finite_group_matrix_rep_category_generate.jl FAMILY OUTPUT.json")

family_name = ARGS[1]
output = abspath(ARGS[2])
ispath(output) && error("finite-group matrix output must be fresh")
isdir(dirname(output)) || error("finite-group matrix output parent is absent")

family = if family_name == "Rep(A4)"
    a4_irreducibles()
elseif family_name == "Rep(Aff1(F5))"
    affine_prime_irreducibles(5)
else
    error("unsupported finite-group matrix calibration family")
end

category = construct_matrix_category(
    family;
    ring = family_name * "-fusion-ring",
    category = family_name * "-independent-exact-CG-gauge")
Solve.emit_matrix_spec(
    category.labels, category.unit, category.fusion,
    category.F, output;
    rblocks = category.R,
    ring = category.ring,
    cat = category.category)

raw = read(output)
document = Dict{String,Any}(
    "schema" => "finite-group-matrix-rep-category-generation@v1-candidate",
    "category_family" => family_name,
    "fusion_nonzero_row_count" => length(category.fusion),
    "F_coordinate_count" =>
        sum(length(block) for block in values(category.F)),
    "R_coordinate_count" =>
        sum(length(block) for block in values(category.R)),
    "maximum_fusion_multiplicity" => category.maximum_multiplicity,
    "spec_byte_count" => length(raw),
    "spec_sha256" => bytes2hex(SHA.sha256(raw)),
    "complete_explicit_irrep_construction" => true,
    "complete_CG_channel_construction" => true,
    "general_category_verifier_executed" => false,
    "scientific_authority" => false,
    "execution_authority" => false,
    "category_identity_authority" => false,
    "general_solver_skip_authority" => false,
    "novelty_authority" => false,
    "release_authority" => false,
    "standalone_authority" => false,
)
print(stdout, Solve.canonical_json(document), "\n")
