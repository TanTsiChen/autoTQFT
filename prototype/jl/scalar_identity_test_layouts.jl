"""Test adapter to the production Python N owner; not independent assurance.

Exhaustive layout and SAT controls independently check this owner's output.
Production Julia kernels never invoke Python or retain this test cache.
"""
module ScalarIdentityTestLayouts

import ..ScalarIdentity
const C = ScalarIdentity.CanonicalIdentity
const layouts = Dict{String,Any}()

function layout(labels, unit, rows)
    raw = C.canonical_json(Dict("labels"=>labels, "unit"=>unit, "N"=>rows))
    result = get!(layouts, raw) do
        python = ENV["AUTOTQFT_PYTHON"]
        program = "import sys; from autotqft.identity import spine; " *
            "from autotqft.evidence import exact_json as C; " *
            "s=C.loads_exact_json(sys.stdin.read()); " *
            "print(C.canonical_json(spine.canonical_based_ring_context(s['labels'],s['unit'],s['N'])))"
        command = addenv(`$python -B -c $program`,
            "PYTHONPATH"=>normpath(joinpath(@__DIR__, "..")))
        document = C.loads_exact_json(read(pipeline(command; stdin=IOBuffer(raw)), String))
        ScalarIdentity.canonical_layout(document)
    end
    deepcopy(result)
end

based_ring_identity(labels, unit, rows) =
    ScalarIdentity._mint_based_ring_identity(layout(labels, unit, rows).payload)
orbit_context(labels, unit, rows) = ScalarIdentity._orbit_context(layout(labels, unit, rows))
fusion_identity(labels, unit, Nd, F, rows; kwargs...) =
    ScalarIdentity.fusion_identity(labels, unit, Nd, F, layout(labels, unit, rows); kwargs...)
braided_orbit_fields(labels, unit, Nd, F, R, rows; kwargs...) =
    ScalarIdentity.braided_orbit_fields(labels, unit, Nd, F, R, layout(labels, unit, rows); kwargs...)
function scalar_orbit_batch(presentations; kwargs...)
    isempty(presentations) && return ScalarIdentity.scalar_orbit_batch(presentations, nothing; kwargs...)
    labels, unit, Nd, _F, _R = first(presentations)
    rows = [Any[a,b,c,value] for ((a,b,c),value) in Nd if value > 0]
    ScalarIdentity.scalar_orbit_batch(presentations, layout(labels, unit, rows); kwargs...)
end

end
