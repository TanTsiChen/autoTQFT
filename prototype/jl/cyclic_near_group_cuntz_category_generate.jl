#!/usr/bin/env julia
"""Generate one exact complete fusion-only finite abelian near-group presentation.

The source is either a named `Z3+3` calibration control or one strict persisted
exact-invariant artifact. The artifact path crosses its full source-equation
checker exactly once before complete Cuntz/F construction. The output remains
an untrusted `spec@v3` proposal until the qualified general matrix verifier
accepts it. No braiding, equivalence, identity, novelty, admission, census,
lifecycle, or product authority is claimed.
"""

include(joinpath(@__DIR__, "src", "SpecIO.jl"))
include(joinpath(@__DIR__, "src", "CoefficientFields.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .SpecIO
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
            CoefficientFields.coefficient_home_from_coordinates(
                SpecIO.parse_exact_json(read(stdin, String));
                decode_scalar=SpecIO.rebuild_exact, progress=observe)
        end
    else
        nothing
    end
    constructed = construct_category_from_exact_invariant_artifact(
        source_path; progress=progress, coefficient_arithmetic=coefficient_arithmetic,
        proposed_coefficient_home=proposed_home)
    constructed.category
end

serialization_units =
    sum(length(block) for block in values(category.F); init=0) +
    sum(length(block) for block in values(category.R); init=0) + 1
partial = output * ".partial-$(getpid())-$(time_ns())"
CyclicNearGroupCuntzCategory._run_counted_progress_stage(
        progress, "CUNTZ_SPEC_COORDINATE_SERIALIZATION",
        serialization_units) do advance
    SpecIO.emit_matrix_spec(
        category.labels, category.unit, category.fusion,
        category.F, partial;
        rblocks=category.R,
        ring=category.ring,
        cat=category.category,
        coordinate_advance=advance)
end
mv(partial, output; force=false)
