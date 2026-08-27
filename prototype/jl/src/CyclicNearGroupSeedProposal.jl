"""Bounded polar seed proposals for cyclic near-group invariant search.

A proposer controls only relative nonnegative weights and rational phase turns
for the still-unknown `b(1),...,b(n-1)` coordinates.  The common seed boundary
fixes `b(0)` and normalizes the direction to the autocorrelation energy sphere.
Neither a direction nor its numerical materialization claims convergence, an
exact invariant solution, a category, a negative result, or search coverage.

The deterministic four-slot constructor is the control arm for a proposal-
method experiment.  It is not a completeness owner and does not establish a
permanent LLM allocation.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""
module CyclicNearGroupSeedProposal

using ..CyclicNearGroupInvariantTarget
using ..CyclicNearGroupSeedExactification

export PolarSeedDirection,
       mechanical_polar_seed_directions,
       validate_polar_seed_direction,
       materialize_b_seed

const Target = CyclicNearGroupInvariantTarget
const Exactification = CyclicNearGroupSeedExactification
const RationalBig = Rational{BigInt}

reject(message) = error("cyclic near-group seed proposal: " * String(message))

"""One authority-free polar direction for the unknown `b` coordinates."""
struct PolarSeedDirection
    seed_key::String
    weights::Vector{RationalBig}
    phase_turns::Vector{RationalBig}
end

Base.:(==)(left::PolarSeedDirection, right::PolarSeedDirection) =
    left.seed_key == right.seed_key &&
    left.weights == right.weights &&
    left.phase_turns == right.phase_turns
Base.hash(direction::PolarSeedDirection, seed::UInt) =
    hash((direction.seed_key, direction.weights, direction.phase_turns), seed)

function _plain_key(value)
    value isa AbstractString && !isempty(value) &&
        ncodeunits(value) <= 160 || reject("seed key must be bounded text")
    key = String(value)
    first_character = first(key)
    isascii(first_character) && islowercase(first_character) ||
        reject("seed key must begin with lowercase ASCII")
    all(character -> isascii(character) &&
        (islowercase(character) || isdigit(character) ||
         character in ('-', '_', '.')), key) ||
        reject("seed key must use lowercase ASCII key characters")
    key
end

function _canonical_rational(value, label)
    value isa Rational && !(value isa Bool) ||
        reject("$label must be rational")
    RationalBig(BigInt(numerator(value)), BigInt(denominator(value)))
end

function _direction(key, weights, phase_turns, unknown_count)
    length(weights) == length(phase_turns) == unknown_count ||
        reject("polar direction shape changed")
    selected_weights = RationalBig[
        _canonical_rational(value, "weight") for value in weights]
    selected_phases = RationalBig[
        _canonical_rational(value, "phase turn") for value in phase_turns]
    all(value -> value >= 0, selected_weights) ||
        reject("polar weights must be nonnegative")
    any(value -> value > 0, selected_weights) ||
        reject("polar direction must have positive norm")
    all(value -> 0 <= value < 1, selected_phases) ||
        reject("phase turns must lie in [0,1)")
    PolarSeedDirection(
        _plain_key(key), selected_weights, selected_phases)
end

_unit_interval(value::RationalBig) = value - floor(BigInt, value)

"""Return the four deterministic source-blind control directions.

The rules use only the frozen branch metadata `(n,p,q,c)` and the coordinate
ordinal.  They contain no exact `b`, category coordinate, external row, or
post-freeze comparison result.
"""
function mechanical_polar_seed_directions(
        branch::Target.CyclicNearGroupBranch)
    n = branch.order
    n >= 2 || reject("the four-slot control requires order at least two")
    unknown_count = n - 1
    p = branch.pairing_parameter
    q = branch.quadratic_exponent
    c = branch.cubic_root_index
    coordinates = collect(1:unknown_count)

    uniform = RationalBig[BigInt(1) // BigInt(1) for _ in coordinates]
    linear_grid = RationalBig[
        BigInt(x - 1) // BigInt(unknown_count) for x in coordinates]
    cyclic_grid = RationalBig[
        BigInt(mod(x, n)) // BigInt(n) for x in coordinates]
    branch_linear = RationalBig[
        _unit_interval(
            BigInt(mod(p * x, n)) // BigInt(n) +
            BigInt(c - 1) // BigInt(3))
        for x in coordinates]
    branch_quadratic = RationalBig[
        _unit_interval(
            BigInt(p * x^2 + q * x + c - 1) // BigInt(2n + 1))
        for x in coordinates]
    ramp_weights = RationalBig[
        BigInt(n + x) // BigInt(n) for x in coordinates]
    alternating_weights = RationalBig[
        BigInt(isodd(x) ? 2 : 1) // BigInt(1) for x in coordinates]

    directions = PolarSeedDirection[
        _direction("uniform-linear-grid", uniform, linear_grid,
            unknown_count),
        _direction("uniform-cyclic-grid", uniform, cyclic_grid,
            unknown_count),
        _direction("branch-linear-ramp", ramp_weights, branch_linear,
            unknown_count),
        _direction("branch-quadratic-alternating", alternating_weights,
            branch_quadratic, unknown_count),
    ]
    length(unique(direction.seed_key for direction in directions)) == 4 ||
        reject("mechanical seed keys are not unique")
    length(unique((direction.weights, direction.phase_turns)
                  for direction in directions)) == 4 ||
        reject("mechanical seed directions are not distinct")
    directions
end

"""Return a canonical direction after checking it against one branch."""
function validate_polar_seed_direction(
        branch::Target.CyclicNearGroupBranch,
        direction::PolarSeedDirection)
    _direction(
        direction.seed_key, direction.weights, direction.phase_turns,
        branch.order - 1)
end

"""Materialize one direction through the common normalization boundary."""
function materialize_b_seed(
        branch::Target.CyclicNearGroupBranch,
        direction::PolarSeedDirection;
        precision_bits=256)
    checked = validate_polar_seed_direction(branch, direction)
    Exactification.normalized_polar_b_seed(
        branch, checked.weights, checked.phase_turns;
        precision_bits=precision_bits)
end

end
