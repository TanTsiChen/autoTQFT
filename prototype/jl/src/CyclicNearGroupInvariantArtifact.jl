"""Strict exact artifacts for finite abelian `G+|G|` source replay.

The exact-invariant artifact contains one complete low-dimensional tuple
consumed by `CyclicNearGroupCuntzCategory`, not an N/F/R presentation or a
category verdict. The original
cyclic contract reconstructs its pairing from one parameter. The explicit
abelian contract instead supplies cyclic factors and the whole pairing; both
use the same source equations, exact-root codec and complete Cuntz compiler.
The abelian contract makes no converse/classification assertion.

Only mathematical fields are required. Optional research annotations, including
historical authority/firewall declarations, are preserved by the record reader
but never used as source equations or acceptance conditions. The existing
artifact ID binds stored bytes; it supplies no mathematical authority.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""
module CyclicNearGroupInvariantArtifact

using Nemo
using SHA

using ..CyclicNearGroupCuntzCategory
using ..CyclicNearGroupInvariantTarget
using ..SpecIO
import ..CoefficientFields

export SCHEMA,
       ABELIAN_SCHEMA,
       encode_exact_invariant_artifact,
       build_exact_invariant_artifact,
       validate_exact_invariant_artifact,
       write_exact_invariant_artifact,
       load_exact_invariant_artifact,
       construct_category_from_exact_invariant_artifact

const SCHEMA = "cyclic-near-group-exact-invariants@v1-candidate"
const ID_PREFIX = "cyclic-near-group-exact-invariants-sha256-"
const FAMILY = "cyclic_near_group_n_equals_order"
const PROFILE = "evans_gannon_corollary5_n_equals_order@v1"
const _DOMAIN = Vector{UInt8}(
    codeunits("autoTQFT\0cyclic-near-group-exact-invariants@v1\0"))
const ABELIAN_SCHEMA = "abelian-near-group-exact-invariants@v1-candidate"
const _ABELIAN_FAMILY = "finite_abelian_near_group_n_equals_order"
const _ABELIAN_PROFILE = "evans_gannon_finite_abelian_n_equals_order@v1"
const _ABELIAN_DOMAIN = Vector{UInt8}(
    codeunits("autoTQFT\0abelian-near-group-exact-invariants@v1\0"))
const _TOP_FIELDS = Set(["schema", "artifact_id", "body"])
const _BODY_FIELDS = Set([
    "family",
    "equation_profile",
    "order",
    "multiplicity",
    "pairing_parameter",
    "a",
    "b",
    "c",
])
const _RESEARCH_FIELDS = Set([
    "authority",
    "ansatz_key",
    "source_branch",
    "proposal_origin",
    "source_firewall",
    "compiler_input_complete",
    "category_coordinate_closure_assertion",
    "authorities",
])
const _ABELIAN_BODY_FIELDS = union(
    setdiff(_BODY_FIELDS, Set(["pairing_parameter"])), Set(["group_orders", "pairing"]))
struct InvariantArtifactRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::InvariantArtifactRejected) =
    print(io, "cyclic near-group invariant artifact: ", error.message)

_reject(message) = throw(InvariantArtifactRejected(String(message)))

function _fields(value, required, label; optional=Set{String}())
    value isa AbstractDict || _reject("$label must be an object")
    all(key isa String for key in keys(value)) ||
        _reject("$label keys must be strings")
    required ⊆ keys(value) && Set(keys(value)) ⊆ union(required, optional) ||
        _reject("$label field set changed")
    nothing
end

function _machine_positive_integer(value, label)
    value isa Integer && !(value isa Bool) ||
        _reject("$label must be an integer, not a boolean")
    1 <= value <= typemax(Int) ||
        _reject("$label is outside the positive addressable range")
    Int(value)
end

function _canonical_pairing_parameter(value, order)
    value isa Integer && !(value isa Bool) ||
        _reject("pairing parameter must be an integer, not a boolean")
    typemin(Int) <= value <= typemax(Int) ||
        _reject("pairing parameter is outside the addressable range")
    parameter = Int(value)
    if order == 1
        parameter == 0 ||
            _reject("the trivial cyclic group requires pairing parameter zero")
    else
        1 <= parameter < order && gcd(parameter, order) == 1 ||
            _reject("pairing parameter is not a canonical unit modulo the order")
    end
    parameter
end

function _canonical_group_orders(value, order)
    value isa Union{Tuple,AbstractVector} && length(value) >= 2 ||
        _reject("explicit abelian sources require noncyclic invariant factors")
    orders = Tuple(_machine_positive_integer(q, "group factor") for q in value)
    all(q -> q >= 2, orders) && prod(BigInt(q) for q in orders) == order &&
        all(orders[i+1] % orders[i] == 0 for i in 1:length(orders)-1) ||
        _reject("group factors are not canonical invariant factors of the declared order")
    orders
end

function _canonical_json_bytes(value)
    Vector{UInt8}(codeunits(SpecIO.canonical_json(value)))
end

function _artifact_id(body)
    abelian = body["family"] == _ABELIAN_FAMILY
    digest = SHA.sha256(vcat(abelian ? _ABELIAN_DOMAIN : _DOMAIN, _canonical_json_bytes(body)))
    (abelian ? "abelian-near-group-exact-invariants-sha256-" : ID_PREFIX) * bytes2hex(digest)
end

_encode_exact(value) = SpecIO.Exact.serialize_qqbar(value)

function _decode_exact(value, label)
    decoded = try
        SpecIO.rebuild_exact(value)
    catch error
        if error isa SpecIO.SpecificationInputError ||
           error isa SpecIO.Exact.ExactInputError
            _reject("$label is not a canonical exact algebraic value")
        end
        rethrow(error)
    end
    SpecIO.Exact.serialize_qqbar(decoded) == value ||
        _reject("$label does not use the canonical exact algebraic encoding")
    decoded
end

function _decode_exact_vector(value, order, label)
    value isa AbstractVector && length(value) == order ||
        _reject("$label must contain exactly order entries")
    CyclicNearGroupCuntzCategory.Exact[
        _decode_exact(entry, "$label[$index]")
        for (index, entry) in enumerate(value)]
end

function _derived_invariants(body; progress=nothing, coefficient_arithmetic=:qqbar,
        proposed_coefficient_home=nothing)
    order = _machine_positive_integer(body["order"], "order")
    multiplicity = _machine_positive_integer(
        body["multiplicity"], "multiplicity")
    multiplicity == order ||
        _reject("only multiplicity equal to the cyclic order is supported")
    abelian = body["family"] == _ABELIAN_FAMILY
    group_orders = if abelian
        body["group_orders"] isa AbstractVector || _reject("group orders must be an array")
        _canonical_group_orders(body["group_orders"], order)
    else
        nothing
    end
    a = _decode_exact_vector(body["a"], order, "a")
    b = _decode_exact_vector(body["b"], order, "b")
    c = _decode_exact(body["c"], "c")
    qorder = CyclicNearGroupCuntzCategory.Q(order)
    delta = (qorder + sqrt(qorder^2 + 4qorder)) / 2
    pairing = if abelian
        rows = body["pairing"]
        rows isa AbstractVector && length(rows) == order || _reject("pairing row count changed")
        decoded = [_decode_exact_vector(row, order, "pairing row") for row in rows]
        [decoded[x][y] for x in 1:order, y in 1:order]
    else
        parameter = _canonical_pairing_parameter(body["pairing_parameter"], order)
        root = root_of_unity(CyclicNearGroupCuntzCategory.Q, order)
        [root^mod(parameter * x * y, order) for x in 0:(order - 1), y in 0:(order - 1)]
    end
    invariants = (
        order = order,
        multiplicity = multiplicity,
        delta = delta,
        pairing = pairing,
        a = a,
        b = b,
        c = c,
    )
    haskey(body, "source_branch") &&
        (invariants = merge(invariants, (source_branch=body["source_branch"],)))
    abelian && (invariants = merge(invariants, (group_orders=group_orders,)))
    coefficient_home = nothing
    coefficient_replay = nothing
    try
        if coefficient_arithmetic == :qqbar
            CyclicNearGroupCuntzCategory.validate_cyclic_near_group_invariants(
                invariants; progress=progress)
        else
            parameters = _source_field_parameters(invariants, progress;
                proposed_coefficient_home=proposed_coefficient_home)
            coefficient_home = parameters.home
            coefficient_replay = parameters.replay
            CyclicNearGroupCuntzCategory.visit_cyclic_near_group_b_residuals(
                    order, parameters.delta, parameters.pairing, parameters.a,
                    parameters.b, parameters.c, parameters.sqrt_order,
                    parameters.conjugate_pairing, parameters.conjugate_b;
                    progress=progress, group_orders=group_orders) do equation
                iszero(equation.residual) || _reject("exact invariant equations failed")
            end
        end
    catch error
        if error isa ErrorException && startswith(
                error.msg, "cyclic near-group Cuntz construction:")
            _reject("exact invariant equations failed")
        end
        rethrow(error)
    end
    (invariants=invariants, coefficient_home=coefficient_home, coefficient_replay=coefficient_replay)
end

"""Check stored-byte binding and all mathematical source premises exactly once.

Research annotations are optional and opaque here. Source-blind eligibility
belongs to a research caller, not this constructor/verifier input boundary.

The opt-in source field evaluates every original equation after proving its
embedding faithful and replaying all input coordinates, including conjugates.
Its returned coefficient home is process-local arithmetic, not saved evidence
or a permission to skip validation when the artifact is reopened.
A supplied coefficient home is an untrusted arithmetic proposal, not a cache
of accepted equations. Its embedding, every actual source/conjugate image and
all source equations are checked on every use; no producer identity is trusted.
"""
function validate_exact_invariant_artifact(
        document; progress=nothing, coefficient_arithmetic=:qqbar,
        proposed_coefficient_home=nothing)
    coefficient_arithmetic in (:qqbar, :relative_field) ||
        error("unsupported invariant coefficient arithmetic")
    proposed_coefficient_home === nothing || (coefficient_arithmetic == :relative_field &&
        proposed_coefficient_home isa CoefficientFields.CoefficientHome) ||
        error("a proposed coefficient home requires relative-field arithmetic")
    _fields(document, _TOP_FIELDS, "artifact")
    document["schema"] in (SCHEMA, ABELIAN_SCHEMA) || _reject("schema changed")
    abelian = document["schema"] == ABELIAN_SCHEMA
    document["artifact_id"] isa String || _reject("artifact ID is not a string")
    body = document["body"]
    _fields(body, abelian ? _ABELIAN_BODY_FIELDS : _BODY_FIELDS, "artifact body";
        optional=_RESEARCH_FIELDS)
    body["family"] == (abelian ? _ABELIAN_FAMILY : FAMILY) || _reject("family changed")
    body["equation_profile"] == (abelian ? _ABELIAN_PROFILE : PROFILE) ||
        _reject("equation profile changed")
    document["artifact_id"] == _artifact_id(body) ||
        _reject("artifact ID does not bind the exact body")
    derived = _derived_invariants(body;
        progress=progress, coefficient_arithmetic=coefficient_arithmetic,
        proposed_coefficient_home=proposed_coefficient_home)

    result = (document=document, invariants=derived.invariants)
    coefficient_arithmetic == :qqbar ? result :
        merge(result, (coefficient_home=derived.coefficient_home,
            coefficient_replay=derived.coefficient_replay))
end

"""Encode exact proposal values without proving their source equations.

No authority or source-blind declarations are invented. Use this after in-process exactification
to avoid repeating its exact check merely for serialization. This encoding
is not acceptance evidence: persisted compiler inputs must still cross the
full `load_exact_invariant_artifact` validation boundary.
"""
function encode_exact_invariant_artifact(
        invariants;
        pairing_parameter=nothing,
        ansatz_key=nothing,
        producer_kind=nothing,
        producer_ruleset=nothing,
        source_firewall=nothing)
    order = invariants.order
    group_orders = CyclicNearGroupCuntzCategory._group_orders(invariants)
    abelian = group_orders !== nothing
    parameter = if abelian
        pairing_parameter === nothing || _reject("explicit abelian sources do not use a cyclic pairing parameter")
        group_orders = _canonical_group_orders(group_orders, order)
        size(invariants.pairing) == (order, order) || _reject("pairing shape changed")
        nothing
    else
        p = _canonical_pairing_parameter(pairing_parameter, order)
        root = root_of_unity(CyclicNearGroupCuntzCategory.Q, order)
        invariants.pairing == [root^mod(p * x * y, order)
            for x in 0:(order - 1), y in 0:(order - 1)] ||
            _reject("pairing parameter does not reconstruct the supplied pairing")
        p
    end
    qorder = CyclicNearGroupCuntzCategory.Q(order)
    expected_delta = (qorder + sqrt(qorder^2 + 4qorder)) / 2
    invariants.delta == expected_delta ||
        _reject("dimension is not the canonical positive n'=n root")
    body = Dict{String,Any}(
        "family" => abelian ? _ABELIAN_FAMILY : FAMILY,
        "equation_profile" => abelian ? _ABELIAN_PROFILE : PROFILE,
        "order" => order,
        "multiplicity" => invariants.multiplicity,
        "a" => [
            SpecIO.Exact.serialize_qqbar(value)
            for value in invariants.a],
        "b" => [
            SpecIO.Exact.serialize_qqbar(value)
            for value in invariants.b],
        "c" => SpecIO.Exact.serialize_qqbar(invariants.c),
    )
    hasproperty(invariants, :source_branch) &&
        (body["source_branch"] = deepcopy(invariants.source_branch))
    ansatz_key === nothing || (body["ansatz_key"] = deepcopy(ansatz_key))
    origin = Dict{String,Any}()
    producer_kind === nothing || (origin["producer_kind"] = deepcopy(producer_kind))
    producer_ruleset === nothing || (origin["producer_ruleset"] = deepcopy(producer_ruleset))
    isempty(origin) || (body["proposal_origin"] = origin)
    source_firewall === nothing || (body["source_firewall"] = deepcopy(source_firewall))
    if abelian
        body["group_orders"] = collect(group_orders)
        body["pairing"] = [[_encode_exact(invariants.pairing[x, y]) for y in 1:order]
                           for x in 1:order]
    else
        body["pairing_parameter"] = parameter
    end
    Dict{String,Any}(
        "schema" => abelian ? ABELIAN_SCHEMA : SCHEMA,
        "artifact_id" => _artifact_id(body),
        "body" => body,
    )
end

"""Build one authority-free exact invariant artifact from exact values.

The source equations are checked once before serialization.  Re-validating the
freshly serialized body here would run the same expensive exact checker a
second time without crossing a persistence or implementation boundary.
"""
function build_exact_invariant_artifact(
        invariants;
        pairing_parameter=nothing,
        ansatz_key=nothing,
        producer_kind=nothing,
        producer_ruleset=nothing,
        progress=nothing,
        source_firewall=nothing)
    CyclicNearGroupCuntzCategory.validate_cyclic_near_group_invariants(
        invariants; progress=progress)
    encode_exact_invariant_artifact(
        invariants;
        pairing_parameter=pairing_parameter,
        ansatz_key=ansatz_key,
        producer_kind=producer_kind,
        producer_ruleset=producer_ruleset,
        source_firewall=source_firewall)
end

function _write_canonical_document(path, validated)
    selected = abspath(String(path))
    parent = dirname(selected)
    isdir(parent) && !islink(parent) ||
        _reject("output parent must be a real existing directory")
    ispath(selected) && _reject("output path must be fresh")
    raw = _canonical_json_bytes(validated)
    handle = try
        Base.Filesystem.open(
            selected,
            Base.JL_O_WRONLY | Base.JL_O_CREAT | Base.JL_O_EXCL |
                Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW,
            0o600)
    catch error
        _reject("output could not be created exclusively: " *
                sprint(showerror, error))
    end
    completed = false
    try
        isfile(handle) || _reject("output is not a regular file")
        write(handle, raw)
        flush(handle)
        completed = true
    finally
        close(handle)
        completed || rm(selected; force=true)
    end
    raw
end

function _load_canonical_document(path)
    raw = read(path)
    document = try
        SpecIO.load_spec_document(path)
    catch error
        error isa SpecIO.SpecificationInputError || rethrow(error)
        _reject("artifact is not duplicate-free exact JSON")
    end
    raw == _canonical_json_bytes(document) ||
        _reject("artifact is not canonical exact JSON")
    document
end

"""Write one canonical exact-invariant artifact to a fresh path."""
function write_exact_invariant_artifact(
        path, document; progress=nothing, coefficient_arithmetic=:qqbar,
        proposed_coefficient_home=nothing)
    validated = validate_exact_invariant_artifact(
        document; progress=progress, coefficient_arithmetic=coefficient_arithmetic,
        proposed_coefficient_home=proposed_coefficient_home).document
    _write_canonical_document(path, validated)
end

"""Load canonical exact-invariant bytes with duplicate-key rejection."""
function load_exact_invariant_artifact(
        path; progress=nothing, coefficient_arithmetic=:qqbar,
        proposed_coefficient_home=nothing)
    validate_exact_invariant_artifact(
        _load_canonical_document(path);
        progress=progress, coefficient_arithmetic=coefficient_arithmetic,
        proposed_coefficient_home=proposed_coefficient_home)
end

function _checked_field_coordinates(home::CoefficientFields.CoefficientHome, sources, progress;
        phase="CUNTZ_BASE_COEFFICIENT_REPLAY")
    Cuntz = CyclicNearGroupCuntzCategory
    home.field === nothing && error("cyclic dimension requires a nonrational field")
    base = home.field
    image_equals = home.image_equals
    polynomial_ring, _ = Nemo.polynomial_ring(Nemo.QQ, "t")
    coordinates = Dict{Cuntz.Exact,Any}()
    Cuntz._run_counted_progress_stage(progress, phase, length(sources)) do advance
        for (ordinal, value) in enumerate(sources)
            coordinates[value] = if haskey(home.val2field, value)
                home.val2field[value]
            else
                polynomial = Nemo.minpoly(polynomial_ring, value)
                Nemo.degree(polynomial) == 1 || error("source coordinate is absent")
                base(-Nemo.coeff(polynomial, 0) / Nemo.coeff(polynomial, 1))
            end
            parent(coordinates[value]) === base || error("source coordinate is in another field")
            image_equals(coordinates[value],value) ||
                error("base coefficient coordinate failed exact replay")
            advance(("BASE_COEFFICIENT", ordinal))
        end
    end
    (coordinates=coordinates, image_equals=image_equals)
end

function _source_field_parameters(invariants, progress; proposed_coefficient_home=nothing)
    Cuntz = CyclicNearGroupCuntzCategory
    n = invariants.order
    group_orders = Cuntz._group_orders(invariants)
    Cuntz.validate_cyclic_near_group_base(n, invariants.multiplicity,
        invariants.delta, invariants.pairing, invariants.a, invariants.c;
        group_orders=group_orders)
    length(invariants.b) == n && all(v -> v isa Cuntz.Exact, invariants.b) ||
        _reject("b must contain one exact value per group element")
    sqrt_order = sqrt(Cuntz.Q(n))
    conjugate_pairing, conjugate_b = conj.(invariants.pairing), conj.(invariants.b)
    sources = unique(vcat(vec(invariants.pairing), invariants.a, invariants.b,
        vec(conjugate_pairing), conjugate_b,
        Cuntz.Exact[invariants.delta, sqrt_order, invariants.c]))
    started = time_ns()
    native_progress = (phase, kind, id, ordinal, count, state; message="") ->
        Cuntz._emit_progress(progress, phase, state,
            state == "STARTED" ? ordinal - 1 : ordinal, count, started;
            coordinate=(kind, id, message))
    rational = proposed_coefficient_home === nothing && group_orders === nothing ?
        CyclicNearGroupInvariantTarget.z13_source_field_coordinates(
            invariants; progress=progress) : nothing
    home = if proposed_coefficient_home !== nothing
        proposed_coefficient_home
    elseif rational !== nothing
        field,_ = Nemo.number_field(rational.polynomial,"source";cached=false,check=false)
        # The home checks the field; every actual source coordinate below
        # still needs its exact image before any source equation is used.
        CoefficientFields.CoefficientHome("embedded_primitive@v1",field,rational.root,
            Dict(value=>field(p) for (value,p) in rational.coordinates),nothing;
            progress=native_progress)
    else
        supplied = group_orders !== nothing ? nothing : n==15 ?
            CyclicNearGroupInvariantTarget.z15_source_field_coordinates(invariants;progress=progress) :
            CyclicNearGroupInvariantTarget.z14_source_field_coordinates(invariants;progress=progress)
        supplied === nothing ?
            CoefficientFields.relative_coefficient_home(sources; progress=native_progress) :
            CoefficientFields.relative_coefficient_home(supplied.field, supplied.base_root,
                supplied.polynomial, supplied.root, supplied.coordinates;
                progress=native_progress, descriptor=false, keep_relative=n==15)
    end
    replay = _checked_field_coordinates(home, sources, progress;
        phase="CYCLIC_SOURCE_FIELD_REPLAY")
    coordinates = replay.coordinates
    mapped(values) = map(value -> coordinates[value], values)
    (home=home, replay=replay, delta=coordinates[invariants.delta], sqrt_order=coordinates[sqrt_order],
        pairing=mapped(invariants.pairing), a=mapped(invariants.a),
        b=mapped(invariants.b), c=coordinates[invariants.c],
        conjugate_pairing=mapped(conjugate_pairing), conjugate_b=mapped(conjugate_b))
end

"""Read a strict source document or path and compile it after checking its equations.

The persisted bytes cross the complete exact invariant checker exactly once
in this process.  Construction then uses only the immediately returned exact
tuple; it does not turn the artifact or this bridge into a category verdict.
Acceptance still requires direct verification or Verify's separate complete-input
source-theorem entrypoint; this module does not depend on the verifier.
The opt-in `:relative_field` arithmetic checks all source equations in one
exact field; `:qqbar` remains the default. Complete F coordinates then use the
same closed normal-gauge formulas. There is no Cuntz operator expansion or
partial-context resume, and neither route skips source equations.
"""
function construct_category_from_exact_invariant_artifact(
        source; ring=nothing, category=nothing, progress=nothing,
        coefficient_arithmetic=:qqbar, proposed_coefficient_home=nothing)
    coefficient_arithmetic in (:qqbar, :relative_field) ||
        error("unsupported Cuntz coefficient arithmetic")
    validated = CyclicNearGroupCuntzCategory._run_progress_stage(
            progress, "CUNTZ_INVARIANT_REPLAY", 1) do
        source isa AbstractDict ?
            validate_exact_invariant_artifact(source;
                progress=progress, coefficient_arithmetic=coefficient_arithmetic,
                proposed_coefficient_home=proposed_coefficient_home) :
            load_exact_invariant_artifact(source;
                progress=progress, coefficient_arithmetic=coefficient_arithmetic,
                proposed_coefficient_home=proposed_coefficient_home)
    end
    compiled = CyclicNearGroupCuntzCategory.
        _construct_validated_cyclic_near_group_category(
            validated.invariants;
            ring=ring, category=category, progress=progress)
    (
        document=validated.document,
        invariants=validated.invariants,
        category=compiled,
    )
end

end
