#!/usr/bin/env julia
"""Generate one exact complete fusion-only finite abelian near-group presentation.

The source is either a named `Z3+3` calibration control or one strict persisted
exact-invariant artifact. The artifact path crosses its full source-equation
checker exactly once before complete Cuntz/F construction. The output remains
an untrusted `spec@v3` proposal until the qualified general matrix verifier
accepts it. No braiding, equivalence, identity, novelty, admission, census,
lifecycle, or product authority is claimed.
"""

using SHA

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .Verify
using .CyclicNearGroupCuntzCategory
using .CyclicNearGroupInvariantArtifact
using .ScientificExactVerifierProgress

length(ARGS) in (2, 3, 4) || error(
    "usage: cyclic_near_group_cuntz_category_generate.jl " *
    "(Z3+3-primary|Z3+3-conjugate|EXACT-INVARIANTS.json) OUTPUT.json " *
    "[qqbar|relative_field [--coefficient-coordinates-stdin]]")

source_argument = ARGS[1]
output = abspath(ARGS[2])
coefficient_arithmetic = length(ARGS) >= 3 ? Symbol(ARGS[3]) : :qqbar
coefficient_arithmetic in (:qqbar, :relative_field) ||
    error("unsupported exact coefficient arithmetic")
coordinate_input = length(ARGS) == 4
coordinate_input && (ARGS[4] != "--coefficient-coordinates-stdin" ||
    coefficient_arithmetic != :relative_field) &&
    error("coefficient coordinate input requires relative-field arithmetic")
(ispath(output) || islink(output)) &&
    error("cyclic near-group output must be fresh")
isdir(dirname(output)) || error("cyclic near-group output parent is absent")

named_control = source_argument in ("Z3+3-primary", "Z3+3-conjugate")
named_control && coefficient_arithmetic != :qqbar &&
    error("relative-field arithmetic requires an exact-invariant artifact")
progress = verifier_progress_callback(
    "cyclic_near_group_cuntz_category",
    named_control ? "EXACT_CUNTZ_CONTROL_TO_F" :
        "EXACT_ARTIFACT_TO_COMPLETE_F",
    named_control ? source_argument * "-compiler" :
        "persisted-exact-invariant-compiler";
    unit_kind="EXACT_CONSTRUCTION_CHECK")

source_kind = named_control ? "named_calibration_control" :
    "exact_invariant_artifact"
source_artifact_id = nothing
source_artifact_raw = nothing
source_schema = nothing
group_name = nothing
category = if named_control
    conjugate_system = source_argument == "Z3+3-conjugate"
    invariants = z3_plus_3_invariants(
        conjugate_system=conjugate_system)
    construct_z3_plus_3_category(
        invariants;
        category=conjugate_system ?
            "Z3+3-Cuntz-exact-conjugate-gauge" :
            "Z3+3-Cuntz-exact-gauge",
        progress=progress)
else
    source_path = abspath(source_argument)
    isfile(source_path) && !islink(source_path) ||
        error("exact invariant source must be a regular file")
    proposed_home = if coordinate_input
        CyclicNearGroupCuntzCategory._run_progress_stage(
                progress, "CYCLIC_PROPOSED_COEFFICIENT_HOME", 1) do
            started = time_ns()
            observe = (phase, kind, id, ordinal, count, state; message="") ->
                CyclicNearGroupCuntzCategory._emit_progress(progress, phase, state,
                    state == "STARTED" ? ordinal-1 : ordinal, count, started;
                    coordinate=(kind, id, message))
            Verify.CoefficientFields.coefficient_home_from_coordinates(
                Verify.SpecIO.parse_exact_json(read(stdin, String));
                decode_scalar=Verify.SpecIO.rebuild_exact, progress=observe)
        end
    else
        nothing
    end
    constructed = construct_category_from_exact_invariant_artifact(
        source_path; progress=progress, coefficient_arithmetic=coefficient_arithmetic,
        proposed_coefficient_home=proposed_home)
    source_artifact_id = constructed.document["artifact_id"]
    source_schema = constructed.document["schema"]
    if source_schema == ABELIAN_SCHEMA
        orders = constructed.document["body"]["group_orders"]
        group_name = isempty(orders) ? "Z1" : join(("Z$q" for q in orders), "x")
    end
    source_artifact_raw = Vector{UInt8}(
        codeunits(Verify.SpecIO.canonical_json(constructed.document)))
    constructed.category
end

serialization_units =
    sum(length(block) for block in values(category.F); init=0) +
    sum(length(block) for block in values(category.R); init=0) + 1
partial = output * ".partial-$(getpid())-$(time_ns())"
CyclicNearGroupCuntzCategory._run_counted_progress_stage(
        progress, "CUNTZ_SPEC_COORDINATE_SERIALIZATION",
        serialization_units) do advance
    Verify.SpecIO.emit_matrix_spec(
        category.labels, category.unit, category.fusion,
        category.F, partial;
        rblocks=category.R,
        ring=category.ring,
        cat=category.category,
        coordinate_advance=advance)
end
mv(partial, output; force=false)

raw = read(output)
order = length(category.labels) - 1
system_name = named_control ? source_argument :
    "$(group_name === nothing ? "Z$order" : group_name)+$(order)-exact-artifact"
document = Dict{String,Any}(
    "schema" => source_schema == ABELIAN_SCHEMA ?
        "abelian-near-group-cuntz-generation@v1-candidate" :
        "cyclic-near-group-cuntz-generation@v2-candidate",
    "system" => system_name,
    "source_kind" => source_kind,
    "coefficient_arithmetic" => String(coefficient_arithmetic),
    "exact_invariant_artifact_id" => source_artifact_id,
    "exact_invariant_byte_count" =>
        source_artifact_raw === nothing ? nothing : length(source_artifact_raw),
    "exact_invariant_sha256" => source_artifact_raw === nothing ? nothing :
        bytes2hex(SHA.sha256(source_artifact_raw)),
    "persisted_exact_invariant_replayed" => !named_control,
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
    "complete_F_coordinate_emission" => true,
    "general_matrix_pentagon_verifier_executed" => false,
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
print(stdout, Verify.SpecIO.canonical_json(document), "\n")
