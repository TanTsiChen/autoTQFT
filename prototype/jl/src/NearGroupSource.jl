"""Exact sufficient-theorem inputs for finite-abelian G+|G| categories.

The source is only group factors, pairing, a, b and c. The positive dimension
and multiplicity follow from this selected theorem, not a producer declaration.
Source validity alone is not a category proof: Verify must bind the complete
supplied N/F to the qualified normal-gauge formulas. No artifact ID, research
metadata, branch solver or catalogue is used here.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""
module NearGroupSource

using Nemo
using ..CyclicNearGroupCuntzCategory
using ..SpecIO
import ..CoefficientFields

export SourceRejected, source_data, load_source, check_source, construct_category,
       field_parameters, replay_coefficients, check_source_equations

const Cuntz = CyclicNearGroupCuntzCategory
struct SourceRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::SourceRejected) = print(io, "near-group source: ", error.message)
reject(message) = throw(SourceRejected(String(message)))

"Encode mathematical source coordinates; this does not check their validity."
function source_data(invariants)
    n = invariants.order
    orders = hasproperty(invariants, :group_orders) ? collect(invariants.group_orders) :
        (n == 1 ? Int[] : [n])
    encode = SpecIO.Exact.serialize_qqbar
    Dict("group_orders"=>orders,
        "pairing"=>[[encode(invariants.pairing[x,y]) for y in 1:n] for x in 1:n],
        "a"=>encode.(invariants.a), "b"=>encode.(invariants.b), "c"=>encode(invariants.c))
end

function _decode_source(document)
    # Read mathematical premises, not metadata or a producer's claimed identity.
    document isa AbstractDict && Set(["group_orders", "pairing", "a", "b", "c"]) ⊆ keys(document) ||
        reject("supply group_orders, pairing, a, b and c")
    orders = document["group_orders"]
    orders isa AbstractVector && all(q -> q isa Integer && !(q isa Bool) &&
        2 <= q <= typemax(Int), orders) || reject("group factors must be integers at least two")
    order = prod(BigInt(q) for q in orders; init=BigInt(1))
    order <= typemax(Int) || reject("group order is outside the addressable range")
    n = Int(order)
    decode(value) = try
        SpecIO.rebuild_exact(value)
    catch error
        error isa SpecIO.SpecificationInputError || error isa SpecIO.Exact.ExactInputError || rethrow()
        reject("source coefficient is not exact algebraic input")
    end
    vector(values) = begin
        values isa AbstractVector && length(values) == n || reject("source vector has wrong size")
        Cuntz.Exact[decode(value) for value in values]
    end
    rows = document["pairing"]
    rows isa AbstractVector && length(rows) == n || reject("pairing has wrong size")
    decoded = vector.(rows)
    qn = Cuntz.Q(n)
    (order=n, multiplicity=n, group_orders=Tuple(Int.(orders)),
        delta=(qn + sqrt(qn^2 + 4qn))/2,
        pairing=[decoded[x][y] for x in 1:n, y in 1:n],
        a=vector(document["a"]), b=vector(document["b"]), c=decode(document["c"]))
end

"""Replay every actual source/conjugate image in a faithful coefficient home."""
function replay_coefficients(home::CoefficientFields.CoefficientHome, sources, progress;
        phase="CUNTZ_BASE_COEFFICIENT_REPLAY")
    home.field === nothing && error("near-group dimension requires a nonrational field")
    base, image_equals = home.field, home.image_equals
    polynomial_ring, _ = Nemo.polynomial_ring(Nemo.QQ, "t")
    coordinates = Dict{Cuntz.Exact,Any}()
    tracker = SpecIO.start_progress(progress, phase, () -> length(sources))
    try
        for (ordinal, value) in enumerate(sources)
            coordinates[value] = if haskey(home.val2field, value)
                home.val2field[value]
            else
                polynomial = Nemo.minpoly(polynomial_ring, value)
                Nemo.degree(polynomial) == 1 || error("source coordinate is absent")
                base(-Nemo.coeff(polynomial, 0) / Nemo.coeff(polynomial, 1))
            end
            parent(coordinates[value]) === base || error("source coordinate is in another field")
            image_equals(coordinates[value], value) || error("base coefficient coordinate failed exact replay")
            SpecIO.advance_progress!(tracker, ("BASE_COEFFICIENT", ordinal))
        end
        SpecIO.finish_progress!(tracker)
    catch
        SpecIO.fail_progress!(tracker, nothing)
        rethrow()
    end
    (coordinates=coordinates, image_equals=image_equals)
end

"""Select exact arithmetic; this does not assert any source equation."""
function field_parameters(invariants, progress; proposed_coefficient_home=nothing)
    n = invariants.order
    sqrt_order = sqrt(Cuntz.Q(n))
    conjugate_pairing, conjugate_b = conj.(invariants.pairing), conj.(invariants.b)
    sources = unique(vcat(vec(invariants.pairing), invariants.a, invariants.b,
        vec(conjugate_pairing), conjugate_b, Cuntz.Exact[invariants.delta, sqrt_order, invariants.c]))
    started = time_ns()
    native_progress = progress === nothing ? nothing :
        (phase, kind, id, ordinal, count, state; message="") -> progress((
            phase=phase, state=state, completed=state == "STARTED" ? ordinal - 1 : ordinal,
            total=count, coordinate=(kind,id,message), elapsed_nanoseconds=Int(time_ns()-started),
            scientific_authority=false, resume_authority=false))
    home = proposed_coefficient_home === nothing ?
        CoefficientFields.relative_coefficient_home(sources; progress=native_progress) :
        proposed_coefficient_home
    replay = replay_coefficients(home, sources, progress; phase="CYCLIC_SOURCE_FIELD_REPLAY")
    coordinates = replay.coordinates
    mapped(values) = map(value -> coordinates[value], values)
    (home=home, replay=replay, delta=coordinates[invariants.delta], sqrt_order=coordinates[sqrt_order],
        pairing=mapped(invariants.pairing), a=mapped(invariants.a), b=mapped(invariants.b),
        c=coordinates[invariants.c], conjugate_pairing=mapped(conjugate_pairing),
        conjugate_b=mapped(conjugate_b))
end

"""Check every original b equation using the replayed exact source images."""
function check_source_equations(invariants, parameters; progress=nothing)
    group_orders = hasproperty(invariants, :group_orders) ? invariants.group_orders : nothing
    Cuntz.visit_cyclic_near_group_b_residuals(
            invariants.order, parameters.delta, parameters.pairing, parameters.a,
            parameters.b, parameters.c, parameters.sqrt_order,
            parameters.conjugate_pairing, parameters.conjugate_b;
            progress=progress, group_orders=group_orders) do equation
        iszero(equation.residual) || reject("exact invariant equations failed")
    end
    nothing
end

"Check the complete mathematical source, using the selected exact arithmetic."
function check_source(document; progress=nothing, coefficient_arithmetic=:relative_field,
        proposed_coefficient_home=nothing)
    coefficient_arithmetic in (:qqbar, :relative_field) ||
        throw(ArgumentError("unsupported exact coefficient arithmetic"))
    coefficient_arithmetic == :qqbar && proposed_coefficient_home !== nothing &&
        throw(ArgumentError("coefficient coordinates require relative-field arithmetic"))
    try
        invariants = _decode_source(document)
        if coefficient_arithmetic == :qqbar
            Cuntz.validate_cyclic_near_group_invariants(invariants; progress=progress)
            return (invariants=invariants, coefficient_home=nothing, coefficient_replay=nothing)
        end
        Cuntz.validate_cyclic_near_group_base(invariants.order, invariants.multiplicity,
            invariants.delta, invariants.pairing, invariants.a, invariants.c;
            group_orders=invariants.group_orders)
        parameters = field_parameters(invariants, progress;
            proposed_coefficient_home=proposed_coefficient_home)
        check_source_equations(invariants, parameters; progress=progress)
        (invariants=invariants, coefficient_home=parameters.home, coefficient_replay=parameters.replay)
    catch error
        if error isa SpecIO.SpecificationInputError || (error isa ErrorException &&
                startswith(error.msg, "cyclic near-group Cuntz construction:"))
            reject(sprint(showerror, error))
        end
        rethrow()
    end
end

"Read ordinary source JSON; whitespace and nonmathematical annotations are inert."
load_source(path; kwargs...) = check_source(SpecIO.load_spec_document(path); kwargs...)

"""Construct complete unverified N/F from the five mathematical source fields.

Every source equation is checked once, then the shared normal-gauge formulas
emit all coordinates. Optional exact field coordinates accelerate arithmetic;
their images are checked, not trusted. No storage artifact or verifier is used.
"""
function construct_category(document; ring=nothing, category=nothing, progress=nothing,
        coefficient_arithmetic=:relative_field, proposed_coefficient_home=nothing)
    checked = check_source(document; progress=progress,
        coefficient_arithmetic=coefficient_arithmetic,
        proposed_coefficient_home=proposed_coefficient_home)
    Cuntz.normal_gauge_category(checked.invariants;
        ring=ring, category=category, progress=progress)
end

end
