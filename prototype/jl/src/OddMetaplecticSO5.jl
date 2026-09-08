"""Exact fixed `so(5)_2` metaplectic fusion system.

This is the single preregistered `(p,r,kappa,lambda)=(2,1,1,1)` member of
Ardonne--Finch--Titsworth, arXiv:1608.03762v2, Sections 4.1--4.3.  It
materializes exact algebraic `N/F/R` values only.  The ordinary verifier owns
all pentagon and hexagon verdicts.
"""
module OddMetaplecticSO5

using Nemo
using ..Exact: QQb, standard_primitive_root

export construct_values, fusion_outputs

# scientific-ref:Ardonne_Finch_Titsworth_metaplectic_FR@arxiv_1608_03762v2

const LABELS = ("1", "epsilon", "phi1", "phi2", "psi+", "psi-")
const NONUNIT = LABELS[2:end]
const POSITION = Dict(label => index for (index, label) in enumerate(LABELS))

_require(condition, message) = condition || throw(ArgumentError(message))
_is_phi(label) = startswith(label, "phi")
_is_psi(label) = label == "psi+" || label == "psi-"
_phi_index(label) = begin
    _is_phi(label) || throw(ArgumentError("label is not phi_i"))
    parse(Int, label[4:end])
end
_psi_sign(label) = begin
    label == "psi+" && return 1
    label == "psi-" && return -1
    throw(ArgumentError("label is not psi_+ or psi_-"))
end
_opposite_psi(label) = _psi_sign(label) == 1 ? "psi-" : "psi+"
_sign(exponent) = iseven(exponent) ? 1 : -1

function _g(value)
    residue = mod(value, 5)
    min(residue, 5 - residue)
end

function _ordered(values)
    sort!(unique(collect(values)); by = value -> POSITION[value])
end

"""Fusion outputs in the paper order `(1,epsilon,phi1,phi2,psi+,psi-)`."""
function fusion_outputs(left::String, right::String)
    left in LABELS && right in LABELS ||
        throw(ArgumentError("metaplectic fusion label is unavailable"))
    left == "1" && return [right]
    right == "1" && return [left]
    if left == "epsilon" && right == "epsilon"
        return ["1"]
    elseif left == "epsilon" && _is_phi(right)
        return [right]
    elseif right == "epsilon" && _is_phi(left)
        return [left]
    elseif left == "epsilon" && _is_psi(right)
        return [_opposite_psi(right)]
    elseif right == "epsilon" && _is_psi(left)
        return [_opposite_psi(left)]
    elseif _is_phi(left) && _is_phi(right)
        i, j = _phi_index(left), _phi_index(right)
        if i == j
            return _ordered(("1", "epsilon", "phi$(_g(2i))"))
        end
        return _ordered(("phi$(_g(i-j))", "phi$(_g(i+j))"))
    elseif (_is_phi(left) && _is_psi(right)) ||
           (_is_psi(left) && _is_phi(right))
        return ["psi+", "psi-"]
    elseif _is_psi(left) && _is_psi(right)
        return left == right ?
            ["1", "phi1", "phi2"] :
            ["epsilon", "phi1", "phi2"]
    end
    throw(ArgumentError("metaplectic fusion rule is incomplete"))
end

_contains(left, right, output) = output in fusion_outputs(left, right)

function _fusion_rows()
    rows = Any[]
    for left in LABELS, right in LABELS
        for output in fusion_outputs(left, right)
            push!(rows, Any[left, right, output, 1])
        end
    end
    rows
end

function _check_associativity()
    checks = 0
    for a in LABELS, b in LABELS, c in LABELS, d in LABELS
        left = sum(
            Int(_contains(a, b, e) && _contains(e, c, d))
            for e in LABELS)
        right = sum(
            Int(_contains(b, c, f) && _contains(a, f, d))
            for f in LABELS)
        left == right || throw(ArgumentError(
            "metaplectic fusion rule lost associativity"))
        checks += 1
    end
    checks
end

_q(value) = QQb(value)
function _matrix(rows...)
    width = length(first(rows))
    all(length(row) == width for row in rows) ||
        throw(ArgumentError("matrix rows have different lengths"))
    output = Matrix{QQBarFieldElem}(undef, length(rows), width)
    for (row_index, row) in enumerate(rows), (column_index, value) in enumerate(row)
        output[row_index, column_index] = _q(value)
    end
    output
end

function _a(s1, s2, s3, s4)
    inverse_sqrt_two = inv(sqrt(_q(2)))
    inverse_sqrt_two .* _matrix((s1, s2), (s3, s4))
end

_b() = _matrix((0, 1), (1, 0))

function _c()
    inverse_sqrt_two = inv(sqrt(_q(2)))
    _matrix(
        (1//2, -1//2, inverse_sqrt_two),
        (-1//2, 1//2, inverse_sqrt_two),
        (inverse_sqrt_two, inverse_sqrt_two, 0))
end

const Q = standard_primitive_root(10)

function _d(i, j)
    real = Nemo.real(Q^(i*j))
    imaginary = Nemo.imag(Q^(i*j))
    _matrix(
        (-real, _sign(i+j) * imaginary),
        (_sign(i+j) * imaginary, real))
end

function _e(i, j)
    real = Nemo.real(Q^(i*j))
    imaginary = Nemo.imag(Q^(i*j))
    -_sign(i*j) .* _matrix(
        (_sign(i+j) * imaginary, real),
        (real, _sign(i+j+1) * imaginary))
end

function _j(i, j)
    exponent = (2 - Int(i == 0) - Int(j == 0)) // 2
    scale = exponent == 0 ? _q(1) :
        exponent == 1//2 ? sqrt(_q(2)) : _q(2)
    scale * Q^(i*j) / sqrt(_q(5))
end

function _g_matrix()
    _matrix(([
        _sign((i-1)*(j-1)) * Nemo.imag(_j(i, j))
        for j in 1:2] for i in 1:2)...)
end

function _h_matrix(; prime=false)
    _matrix(([
        (prime ? _sign(Int(i == 0) + Int(j == 0) + 1) : 1) *
            _sign(i*j) * Nemo.real(_j(i, j))
        for j in 0:2] for i in 0:2)...)
end

function _orthogonal(matrix)
    rows, columns = size(matrix)
    rows == columns || return false
    all(
        sum(matrix[index, left] * matrix[index, right] for index in 1:rows) ==
            _q(left == right ? 1 : 0)
        for left in 1:columns, right in 1:columns)
end

function _base_matrix(a, b, c, d)
    d == "1" && return _matrix((1,))

    if a == "epsilon" && b == "epsilon" && c == "epsilon" &&
            d == "epsilon"
        return _matrix((1,))
    elseif a == "epsilon" && _is_phi(b) && c == "epsilon" && d == b
        return _matrix((1,))
    elseif a == "epsilon" && b == "epsilon" && _is_phi(c) && d == c
        return _matrix((-1,))
    elseif a == "epsilon" && _is_phi(b) && _is_phi(c) && _is_phi(d)
        i, j, k = _phi_index(b), _phi_index(c), _phi_index(d)
        value = if j <= i || (k == _g(i+j))
            _sign(j)
        elseif k == _g(i-j)
            _sign(j-1)
        else
            return nothing
        end
        return _matrix((value,))
    end

    if all(_is_phi, (a, b, c, d))
        i, j, k, l = map(_phi_index, (a, b, c, d))
        if i == j == k == l
            return _c()
        elseif i == k && j == l && i != j
            return _b()
        elseif i == j && k == l && i != k
            return _a(1, 1, _sign(k-i+1), _sign(k-i))
        end
        return nothing
    end

    if all(_is_psi, (a, b, c, d))
        if a == b == c == d
            return _h_matrix()
        elseif a == c && b == d && a != b
            return -_h_matrix()
        elseif a == b && c == d && a != c
            return _h_matrix(prime=true)
        elseif a == b == c && d == _opposite_psi(a)
            return _psi_sign(a) .* _g_matrix()
        end
    end

    if _is_phi(a) && _is_psi(b) && _is_phi(c) && _is_psi(d)
        i, j = _phi_index(a), _phi_index(c)
        if d == b
            return -_psi_sign(b) * _sign(i*j) .* _d(i, j)
        elseif d == _opposite_psi(b)
            return _e(i, j)
        end
    end

    if _is_phi(a) && _is_phi(b) && _is_psi(c) && _is_psi(d)
        i, j, source_sign = _phi_index(a), _phi_index(b), _psi_sign(c)
        if i == j && d == c
            return _a(1, 1, 1, -1)
        elseif i != j && d == c && iseven(i-j)
            return _a(source_sign, source_sign, 1, -1)
        elseif i != j && d == c
            return _a(1, -1, source_sign, source_sign)
        elseif i == j && d == _opposite_psi(c)
            return _a(-1, -1, _sign(i), _sign(i+1))
        elseif i < j && c == "psi+" && d == "psi-"
            return _a(_sign(j+1), _sign(i+1), _sign(j), _sign(i+1))
        elseif i < j && c == "psi-" && d == "psi+"
            return _a(_sign(i), _sign(j), _sign(i), _sign(j+1))
        elseif i > j && c == "psi+" && d == "psi-"
            return _a(_sign(j), _sign(i), _sign(j), _sign(i+1))
        elseif i > j && c == "psi-" && d == "psi+"
            return _a(_sign(i+1), _sign(j+1), _sign(i), _sign(j+1))
        end
    end

    if a == "epsilon" && _is_phi(b) && _is_psi(c) && _is_psi(d)
        return _matrix((1,))
    elseif a == "epsilon" && _is_psi(b) && _is_phi(c) && _is_psi(d)
        return _matrix((d == b ? 1 : -1,))
    elseif a == "epsilon" && _is_psi(b) && _is_psi(c) && _is_phi(d)
        return _matrix((1,))
    elseif a == "epsilon" && b == "epsilon" && _is_psi(c) && d == c
        return _matrix((-1,))
    elseif a == "epsilon" && _is_psi(b) && c == "epsilon" && d == b
        return _matrix((-1,))
    end
    nothing
end

function _f_matrix(a, b, c, d)
    labels = (a, b, c, d)
    for rotation in 0:3
        matrix = _base_matrix(labels...)
        if matrix !== nothing
            return isodd(rotation) ? Matrix(transpose(matrix)) : matrix
        end
        labels = (labels[2], labels[3], labels[4], labels[1])
    end
    all(_is_phi, (a, b, c, d)) && return _matrix((1,))
    throw(ArgumentError(
        "metaplectic F table did not cover ($a,$b,$c;$d)"))
end

function _f_values()
    values = Dict{String,QQBarFieldElem}()
    matrix_checks = 0
    for a in NONUNIT, b in NONUNIT, c in NONUNIT, d in LABELS
        rows = [
            e for e in LABELS
            if _contains(a, b, e) && _contains(e, c, d)]
        columns = [
            f for f in LABELS
            if _contains(b, c, f) && _contains(a, f, d)]
        isempty(rows) && continue
        length(rows) == length(columns) || throw(ArgumentError(
            "metaplectic F matrix is not square"))
        matrix = _f_matrix(a, b, c, d)
        size(matrix) == (length(rows), length(columns)) ||
            throw(ArgumentError(
                "metaplectic F matrix shape differs from its channels for " *
                "($a,$b,$c;$d): $(size(matrix)) versus " *
                "($(length(rows)),$(length(columns)))"))
        _orthogonal(matrix) || throw(ArgumentError(
            "metaplectic F matrix is not exactly orthogonal for " *
            "($a,$b,$c;$d): $matrix"))
        matrix_checks += 1
        for (row, e) in enumerate(rows), (column, f) in enumerate(columns)
            values[join((a, b, c, d, e, f), "|")] = matrix[row, column]
        end
    end
    values, matrix_checks
end

function _h_value(label)
    label == "1" && return 0//1
    label == "epsilon" && return 1//1
    _is_phi(label) && begin
        i = _phi_index(label)
        return i * (5-i) // 10
    end
    label == "psi+" && return 1//2
    label == "psi-" && return 1//1
    throw(ArgumentError("metaplectic scaling dimension is unavailable"))
end

function _sigma1(a, b, c)
    labels = (a, b, c)
    for _ in 1:3
        x, y, z = labels
        if _is_phi(x) && _is_psi(y) && _is_psi(z)
            i = _phi_index(x)
            return mod(i, 4) in (2, 3) ? -1 : 1
        elseif _is_phi(x) && _is_phi(y) && _is_phi(z) &&
                _phi_index(z) == _g(_phi_index(x) + _phi_index(y))
            return _sign(_phi_index(x) * _phi_index(y))
        end
        labels = (labels[2], labels[3], labels[1])
    end
    1
end

function _phase(exponent::Rational)
    numerator_value = numerator(exponent)
    denominator_value = denominator(exponent)
    denominator_value == 1 && return _q(_sign(numerator_value))
    root = standard_primitive_root(2 * denominator_value)
    root^numerator_value
end

function _r_values()
    values = Dict{String,QQBarFieldElem}()
    for a in NONUNIT, b in NONUNIT, c in fusion_outputs(a, b)
        values[join((a, b, c), "|")] =
            _sigma1(a, b, c) * _phase(_h_value(a) + _h_value(b) - _h_value(c))
    end
    values
end

"""Construct the fixed exact member without asserting coherence."""
function construct_values()
    fusion_rows = _fusion_rows()
    f_values, matrix_checks = _f_values()
    r_values = _r_values()
    (
        fusion_rows = fusion_rows,
        f_values = f_values,
        r_values = r_values,
        fusion_associativity_checks = _check_associativity(),
        exact_orthogonal_f_matrix_checks = matrix_checks,
    )
end

end
