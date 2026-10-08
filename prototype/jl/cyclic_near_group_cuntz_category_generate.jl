#!/usr/bin/env julia
"""Generate complete unverified N/F from ordinary finite-abelian G+|G| source JSON.

Only group_orders, pairing, a, b and c are mathematical input. All source
equations are checked, but this proposal still needs complete verification.
No artifact ID, braiding, identity, novelty or physical claim is supplied.
"""

include(joinpath(@__DIR__, "src", "SpecIO.jl"))
include(joinpath(@__DIR__, "src", "CoefficientFields.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "src", "NearGroupSource.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

length(ARGS) in (2, 3, 4) || error(
    "usage: cyclic_near_group_cuntz_category_generate.jl SOURCE.json OUTPUT.json " *
    "[qqbar|relative_field [--coefficient-coordinates-stdin]]")

source_path, output = abspath.(ARGS[1:2])
coefficient_arithmetic = length(ARGS) >= 3 ? Symbol(ARGS[3]) : :relative_field
coefficient_arithmetic in (:qqbar, :relative_field) ||
    error("unsupported exact coefficient arithmetic")
coordinate_input = length(ARGS) == 4
coordinate_input && (ARGS[4] != "--coefficient-coordinates-stdin" ||
    coefficient_arithmetic != :relative_field) &&
    error("coefficient coordinate input requires relative-field arithmetic")
(ispath(output) || islink(output)) && error("near-group output must be fresh")
isdir(dirname(output)) || error("near-group output parent is absent")
isfile(source_path) && !islink(source_path) || error("source must be a regular file")

progress = ScientificExactVerifierProgress.verifier_progress_callback(
    "cyclic_near_group_cuntz_category", "EXACT_SOURCE_TO_COMPLETE_F",
    "near-group-source-construction"; unit_kind="EXACT_CONSTRUCTION_CHECK")

proposed_home = if coordinate_input
    started = time_ns()
    observe = (phase, kind, id, ordinal, count, state; message="") -> progress((
        phase=phase, state=state, completed=state == "STARTED" ? ordinal-1 : ordinal,
        total=count, coordinate=(kind, id, message),
        elapsed_nanoseconds=Int(time_ns()-started), scientific_authority=false,
        resume_authority=false))
    CoefficientFields.coefficient_home_from_coordinates(
        SpecIO.parse_exact_json(read(stdin, String));
        decode_scalar=SpecIO.rebuild_exact, progress=observe)
else
    nothing
end
category = NearGroupSource.construct_category(SpecIO.load_spec_document(source_path);
    progress=progress, coefficient_arithmetic=coefficient_arithmetic,
    proposed_coefficient_home=proposed_home)

serialization_units = sum(length(block) for block in values(category.F); init=0) + 1
tracker = SpecIO.start_progress(progress, "CUNTZ_SPEC_COORDINATE_SERIALIZATION",
    () -> serialization_units)
partial = output * ".partial-$(getpid())-$(time_ns())"
try
    SpecIO.emit_matrix_spec(category.labels, category.unit, category.fusion, category.F,
        partial; rblocks=category.R, ring=category.ring, cat=category.category,
        coordinate_advance=coordinate -> SpecIO.advance_progress!(tracker, coordinate))
    mv(partial, output; force=false)
    SpecIO.finish_progress!(tracker)
catch
    SpecIO.fail_progress!(tracker, nothing)
    rethrow()
finally
    isfile(partial) && rm(partial)
end
