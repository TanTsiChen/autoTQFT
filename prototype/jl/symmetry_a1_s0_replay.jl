#!/usr/bin/env julia

# Independent exact replay of proposal-only A1 WZW S0 artifacts.
#
# The Python producer uses a custom reduced cyclotomic power basis.  This
# replayer instead reconstructs the declared standard root of unity as an
# exact Nemo QQBar value and checks every scientific identity there.  It does
# not validate F/R data and can never emit FULL_CATEGORY_REPLAYED authority.

using JSON
using LinearAlgebra
using Nemo

const QQBAR = QQBarField()
const RULESET = "a1-wzw-s0@proposal-v1"
const GRADE = "EXACT_N_ST_PRESENT"
const CHECK_NAMES = Set([
    "based_ring",
    "fusion_associativity",
    "fusion_dimension",
    "s_symmetry",
    "s_squared_charge_conjugation",
    "fusion_diagonalization",
    "balancing",
    "modular_st",
    "gauss",
    "wzw_central_charge_gauss_compatibility",
])

_require(condition, message) =
    condition || throw(ArgumentError(message))

function _integer(value, label)
    _require(
        value isa Integer && !(value isa Bool),
        "$label must be an integer")
    return BigInt(value)
end

function _rational(pair, label)
    _require(
        pair isa Vector && length(pair) == 2,
        "$label must be a rational pair")
    numerator = _integer(pair[1], "$label numerator")
    denominator = _integer(pair[2], "$label denominator")
    _require(denominator > 0, "$label denominator must be positive")
    _require(
        gcd(abs(numerator), denominator) == 1,
        "$label rational pair is not reduced")
    return QQ(numerator, denominator)
end

"""Return the exact exp(2*pi*i/order) root, without a floating verdict."""
function _standard_primitive_root(order::Int)
    _require(order >= 3, "cyclotomic order is invalid")
    Zx, x = polynomial_ring(ZZ, "x")
    roots_exact = roots(QQBAR, cyclotomic(order, x))
    upper = filter(root -> imag(root) > 0, roots_exact)
    _require(!isempty(upper), "cyclotomic polynomial has no upper root")
    # Among primitive roots in the upper half-plane, exp(2*pi*i/order) is
    # exactly the unique one with maximal real part.  QQBar comparisons are
    # exact, so approximate printing does not enter the verdict.
    maximum_real = maximum(real(root) for root in upper)
    selected = filter(
        root -> real(root) == maximum_real,
        upper)
    _require(
        length(selected) == 1,
        "standard cyclotomic embedding is not unique")
    zeta = only(selected)
    _require(zeta^order == 1, "selected cyclotomic root has wrong order")
    for proper_divisor in 1:(order - 1)
        if order % proper_divisor == 0
            _require(
                zeta^proper_divisor != 1,
                "selected cyclotomic root is not primitive")
        end
    end
    return zeta
end

function _field_context(candidate)
    descriptor = candidate["coefficient_field"]
    _require(
        descriptor isa Dict &&
        Set(keys(descriptor)) == Set([
            "schema",
            "primitive_root_order",
            "generator_convention",
            "basis",
            "degree",
            "minimal_polynomial_coefficients_ascending",
            "element_encoding",
        ]),
        "coefficient-field descriptor has the wrong shape")
    _require(
        descriptor["schema"] ==
            "oriented-cyclotomic-power-basis@v1",
        "coefficient-field schema changed")
    _require(
        descriptor["generator_convention"] ==
            "zeta=exp(2*pi*i/primitive_root_order)",
        "cyclotomic generator convention changed")
    _require(
        descriptor["basis"] ==
            "1,zeta,...,zeta^(degree-1)",
        "cyclotomic basis convention changed")
    _require(
        descriptor["element_encoding"] ==
            "dense_ascending_power_basis_reduced_rational_pairs@v1",
        "cyclotomic element encoding changed")
    order = Int(_integer(
        descriptor["primitive_root_order"],
        "primitive root order"))
    degree_declared = Int(_integer(
        descriptor["degree"], "cyclotomic degree"))
    Zx, x = polynomial_ring(ZZ, "x")
    polynomial = cyclotomic(order, x)
    degree_exact = degree(polynomial)
    _require(
        degree_declared == degree_exact,
        "declared cyclotomic degree is wrong")
    coefficients = descriptor[
        "minimal_polynomial_coefficients_ascending"]
    _require(
        coefficients isa Vector &&
        length(coefficients) == degree_exact + 1,
        "cyclotomic polynomial coefficient count is wrong")
    _require(
        [
            _integer(value, "cyclotomic polynomial coefficient")
            for value in coefficients
        ] == [
            BigInt(coeff(polynomial, exponent))
            for exponent in 0:degree_exact
        ],
        "declared polynomial is not the exact cyclotomic polynomial")
    return (
        order = order,
        degree = degree_exact,
        zeta = _standard_primitive_root(order),
    )
end

function _element(serialized, field, label)
    _require(
        serialized isa Vector &&
        length(serialized) == field.degree,
        "$label has the wrong power-basis width")
    value = QQBAR(0)
    for (index, pair) in enumerate(serialized)
        value += QQBAR(_rational(
            pair, "$label coefficient $(index - 1)")) *
            field.zeta^(index - 1)
    end
    return value
end

_fusion_coefficient(level, left, right, target) =
    Int(
        iseven(left + right + target) &&
        abs(left - right) <= target <=
            min(left + right, 2 * level - left - right))

function _fusion_table(candidate, level)
    rows = candidate["fusion_coefficients"]
    _require(rows isa Vector, "fusion coefficients are not an array")
    expected_rows = Any[
        Any[string(left), string(right), string(target), 1]
        for left in 0:level
        for right in 0:level
        for target in 0:level
        if _fusion_coefficient(level, left, right, target) == 1
    ]
    _require(
        rows == expected_rows,
        "fusion coefficients differ from the exact A1 rule")
    fusion = Dict{NTuple{3,Int},Int}()
    for row in rows
        _require(
            row isa Vector && length(row) == 4,
            "fusion row is malformed")
        left = parse(Int, row[1])
        right = parse(Int, row[2])
        target = parse(Int, row[3])
        coefficient = Int(_integer(
            row[4], "fusion coefficient"))
        key = (left, right, target)
        _require(
            !haskey(fusion, key),
            "fusion table repeats a coefficient")
        fusion[key] = coefficient
    end
    N(left, right, target) =
        get(fusion, (left, right, target), 0)
    rank = level + 1
    for left in 0:level, right in 0:level
        _require(
            N(0, left, right) == (left == right ? 1 : 0) &&
            N(left, 0, right) == (left == right ? 1 : 0),
            "fusion unit identity failed")
        _require(
            N(left, right, 0) == (left == right ? 1 : 0),
            "A1 self-dual unit pairing failed")
    end
    for left in 0:level, right in 0:level,
            third in 0:level, target in 0:level
        lhs = sum(
            N(left, right, middle) *
            N(middle, third, target)
            for middle in 0:level)
        rhs = sum(
            N(right, third, middle) *
            N(left, middle, target)
            for middle in 0:level)
        _require(lhs == rhs, "fusion associativity failed")
    end
    return N, rank
end

function _q_integer(zeta, positive_integer)
    _require(
        positive_integer >= 1,
        "q-integer index must be positive")
    return sum(
        zeta^(4 * (positive_integer - 1 - 2 * index))
        for index in 0:(positive_integer - 1);
        init = QQBAR(0))
end

function replay_artifact(artifact)
    _require(
        artifact isa Dict &&
        artifact["schema"] ==
            "symmetry-a1-s0-artifact@proposal-v1",
        "artifact is not an A1 S0 proposal")
    replay = artifact[
        "construction_replay_identity"]["payload"]
    _require(
        replay["schema"] == "symmetry-construction-replay@v1" &&
        replay["construction_ruleset"] == RULESET &&
        replay["admission_grade"] == GRADE,
        "construction replay has the wrong ruleset or grade")
    candidate = replay["candidate"]
    _require(
        candidate["schema"] ==
            "symmetry-a1-s0-candidate@proposal-v1" &&
        candidate["construction_ruleset"] == RULESET &&
        candidate["admission_grade"] == GRADE &&
        candidate["product_spine_eligible"] === false,
        "candidate has the wrong ruleset, grade, or authority")
    coordinates = candidate["coordinates"]
    _require(
        coordinates["root_datum"] == "A1" &&
        coordinates["global_form"] == "simply_connected_SU2" &&
        coordinates["chiral_orientation"] ==
            "positive_standard_zeta",
        "A1 construction coordinates changed")
    level = Int(_integer(coordinates["level"], "A1 level"))
    _require(level >= 1, "A1 level must be positive")
    field = _field_context(candidate)
    _require(
        field.order == 8 * (level + 2),
        "cyclotomic order does not bind the A1 level")
    N, rank = _fusion_table(candidate, level)
    labels = [string(label) for label in 0:level]
    _require(
        candidate["simple_objects"] == labels &&
        candidate["unit_label"] == "0" &&
        candidate["dual"] == Dict(label => label for label in labels),
        "simple-object labels, unit, or duality changed")

    S = [
        _element(
            candidate["S_tilde"][left + 1][right + 1],
            field,
            "S_tilde[$left,$right]")
        for left in 0:level, right in 0:level
    ]
    expected_S = [
        _q_integer(
            field.zeta, (left + 1) * (right + 1))
        for left in 0:level, right in 0:level
    ]
    _require(
        S == expected_S,
        "S-tilde differs from the exact A1 Weyl-sum formula")
    dimensions = [
        _element(
            candidate["quantum_dimensions"][label + 1],
            field,
            "quantum dimension $label")
        for label in 0:level
    ]
    _require(
        dimensions == vec(S[1, :]),
        "quantum dimensions are not the vacuum S row")
    theta = [
        _element(
            candidate["theta"][label + 1],
            field,
            "theta[$label]")
        for label in 0:level
    ]
    expected_theta = [
        field.zeta^(2 * label * (label + 2))
        for label in 0:level
    ]
    _require(
        theta == expected_theta,
        "theta differs from the exact A1 conformal-weight formula")
    _require(S == transpose(S), "S-tilde is not symmetric")

    global_dimension = sum(
        dimension^2 for dimension in dimensions;
        init = QQBAR(0))
    _require(
        global_dimension != 0,
        "global dimension vanishes")
    S_squared = S * S
    expected_S_squared = [
        row == column ? global_dimension : QQBAR(0)
        for row in 1:rank, column in 1:rank
    ]
    _require(
        S_squared == expected_S_squared,
        "S squared does not equal D-squared charge conjugation")

    for left in 0:level, right in 0:level
        fusion_dimension = sum(
            N(left, right, target) *
            dimensions[target + 1]
            for target in 0:level;
            init = QQBAR(0))
        _require(
            dimensions[left + 1] *
                dimensions[right + 1] ==
                fusion_dimension,
            "fusion dimensions are inconsistent")
        for column in 0:level
            diagonalized = dimensions[column + 1] * sum(
                N(left, right, target) *
                S[target + 1, column + 1]
                for target in 0:level;
                init = QQBAR(0))
            _require(
                S[left + 1, column + 1] *
                    S[right + 1, column + 1] ==
                    diagonalized,
                "fusion diagonalization failed")
        end
        balancing_right = sum(
            N(left, right, target) *
            theta[target + 1] *
            dimensions[target + 1]
            for target in 0:level;
            init = QQBAR(0))
        _require(
            theta[left + 1] * theta[right + 1] *
                S[left + 1, right + 1] ==
                balancing_right,
            "balancing identity failed")
    end

    ST = S * Diagonal(theta)
    gauss_plus = sum(
        dimensions[label + 1]^2 * theta[label + 1]
        for label in 0:level;
        init = QQBAR(0))
    gauss_minus = sum(
        dimensions[label + 1]^2 / theta[label + 1]
        for label in 0:level;
        init = QQBAR(0))
    _require(
        ST^3 == [
            gauss_plus * S_squared[row, column]
            for row in 1:rank, column in 1:rank
        ],
        "modular ST identity failed")
    _require(
        gauss_plus * gauss_minus == global_dimension,
        "Gauss identity failed")

    charge = _rational(
        candidate["wzw_central_charge_lift"]["rat"],
        "WZW central-charge lift")
    _require(
        charge == QQ(3 * level, level + 2),
        "WZW central-charge lift differs from 3k/(k+2)")
    phase_exponent = QQ(field.order, 8) * charge
    _require(
        denominator(phase_exponent) == 1,
        "topological anomaly phase is outside the field")
    anomaly_phase = field.zeta^Int(numerator(phase_exponent))
    total_dimension = gauss_plus / anomaly_phase
    _require(
        total_dimension^2 == global_dimension,
        "central-charge phase selects the wrong square root")
    _require(
        isreal(total_dimension) && total_dimension > 0,
        "standard embedding does not select positive total dimension")
    _require(
        gauss_minus ==
            total_dimension / anomaly_phase,
        "negative Gauss sum disagrees with central charge")

    _require(
        _element(
            candidate["global_dimension"],
            field,
            "serialized global dimension") ==
            global_dimension,
        "serialized global dimension changed")
    _require(
        _element(
            candidate["total_quantum_dimension"],
            field,
            "serialized total quantum dimension") ==
            total_dimension,
        "serialized total quantum dimension changed")
    _require(
        _element(
            candidate["topological_anomaly_phase"],
            field,
            "serialized topological anomaly phase") ==
            anomaly_phase,
        "serialized topological anomaly phase changed")
    _require(
        candidate["present_layers"] == [
            "N",
            "S_tilde",
            "theta",
            "quantum_dimensions",
            "global_dimension",
            "total_quantum_dimension",
            "topological_anomaly_phase",
            "wzw_central_charge_lift",
        ],
        "present-layer declaration changed")
    _require(
        candidate["absent_layers"] == [
            "F",
            "R",
            "categorical_refinement_children",
            "microscopic_realization",
        ],
        "absent-layer declaration changed")
    checks = candidate["exact_checks"]
    _require(
        Set(keys(checks)) == CHECK_NAMES &&
        all(value === true for value in values(checks)),
        "exact-check declaration is incomplete or false")
    return (
        level = level,
        rank = rank,
        grade = GRADE,
    )
end

function replay_document(document)
    artifacts = document isa Vector ? document :
        get(document, "accepted", nothing)
    _require(
        artifacts isa Vector && !isempty(artifacts),
        "replay input has no accepted artifacts")
    results = [replay_artifact(artifact) for artifact in artifacts]
    if document isa Dict
        rejected = get(document, "rejected", Any[])
        _require(
            rejected isa Vector,
            "rejected controls are not an array")
        for control in rejected
            _require(
                control isa Dict &&
                control["label"] isa String &&
                haskey(control, "artifact"),
                "rejected control is malformed")
            did_reject = false
            try
                replay_artifact(control["artifact"])
            catch error
                error isa ArgumentError || rethrow()
                did_reject = true
            end
            _require(
                did_reject,
                "invalid control was accepted: $(control["label"])")
        end
    end
    return results
end

function main(arguments)
    length(arguments) == 1 ||
        throw(ArgumentError(
            "usage: symmetry_a1_s0_replay.jl ARTIFACTS.json"))
    document = JSON.parsefile(arguments[1]; dicttype = Dict{String,Any})
    results = replay_document(document)
    println(JSON.json(Dict(
        "schema" => "symmetry-a1-s0-independent-replay@v1",
        "construction_ruleset" => RULESET,
        "admission_grade" => GRADE,
        "full_category_authority" => false,
        "replayed_levels" => [
            result.level for result in results
        ],
        "all_exact_checks_passed" => true,
    )))
end

if abspath(PROGRAM_FILE) == @__FILE__
    main(ARGS)
end
