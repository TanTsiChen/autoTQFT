#!/usr/bin/env julia
"""Output-file driver for one exact finite-group scalar construction.

The output is an untrusted `spec@v3` proposal until a fresh general verifier
process accepts it.  This driver has no category-identity, solver-skip,
admission, novelty, or release authority.
"""

using JSON
using SHA

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "FiniteGroupScalarRepCategory.jl"))

using .Solve
using .FiniteGroupScalarRepCategory

length(ARGS) == 2 || error(
    "usage: finite_group_scalar_rep_category_generate.jl FAMILY OUTPUT.json")

family_name = ARGS[1]
output = abspath(ARGS[2])
ispath(output) && error("finite-group scalar output must be fresh")
isdir(dirname(output)) || error("finite-group scalar output parent is absent")

family = if family_name == "Rep(S3)"
    dihedral_irreducibles(3)
elseif family_name == "Rep(D11-order22)"
    dihedral_irreducibles(11)
elseif family_name == "Rep(D20)"
    dihedral_irreducibles(10)
elseif family_name == "Rep(D26)"
    dihedral_irreducibles(13)
elseif family_name == "Rep(Dic5)"
    dicyclic_irreducibles(5)
else
    error("unsupported finite-group scalar family")
end

category = construct_scalar_category(
    family;
    ring = family_name * "-fusion-ring",
    category = family_name * "-deterministic-CG-gauge")
Solve.emit_spec(
    category.labels, category.unit, category.fusion,
    category.F, output;
    rtab = category.R,
    ring = category.ring,
    cat = category.category)

raw = read(output)
document = Dict{String,Any}(
    "schema" => "finite-group-scalar-rep-category-generation@v1-candidate",
    "category_family" => family_name,
    "fusion_nonzero_row_count" => length(category.fusion),
    "F_coordinate_count" => length(category.F),
    "R_coordinate_count" => length(category.R),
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
