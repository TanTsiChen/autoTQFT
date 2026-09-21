#!/usr/bin/env julia

# Proposal-only full spine identity: N-row order is presentation-only and all
# orbit-key/ruleset content remains in the canonical preimage.
include(joinpath(@__DIR__, "src", "SpecIO.jl"))
include(joinpath(@__DIR__, "src", "ScalarIdentity.jl"))
using .ScalarIdentity
import JSON, Nemo

function zzmatrix(rows)
    row_count = length(rows)
    column_count = row_count == 0 ? 0 : length(first(rows))
    all(length(row) == column_count for row in rows) ||
        error("test matrix is not rectangular")
    Nemo.matrix(
        Nemo.ZZ,
        row_count,
        column_count,
        reduce(vcat, rows; init = Int[]))
end

function rejects_lattice(f, message)
    try
        f()
    catch exception
        occursin(message, sprint(showerror, exception)) ||
            rethrow()
        return true
    end
    false
end

# Nemo/FLINT producer path for the same exact integer controls replayed
# independently by Python/SymPy in autotqft/identity/spine_canonical_layout_test.py.
lattice_controls = [
    (
        [[1, 0], [0, 1], [1, 1]],
        [[1, 1, -1]],
    ),
    (
        [[1], [-2]],
        [[2, 1]],
    ),
    (
        [[1, 0], [0, 1], [1, 1], [2, -1]],
        [[1, 1, -1, 0], [0, 3, -2, 1]],
    ),
    (
        [[1], [-2], [0]],
        [[2, 1, 0], [0, 0, 1]],
    ),
    (
        [[1, 0], [0, 1]],
        Vector{Vector{Int}}(),
    ),
    (
        [Int[], Int[], Int[]],
        [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
    ),
]
for (matrix_rows, expected_rows) in lattice_controls
    matrix = zzmatrix(matrix_rows)
    expected = isempty(expected_rows) ?
        Nemo.zero_matrix(Nemo.ZZ, 0, length(matrix_rows)) :
        zzmatrix(expected_rows)
    basis =
        ScalarIdentity.CanonicalGaugeLattice.
        canonical_saturated_left_kernel(matrix)
    @assert basis == expected
    @assert ScalarIdentity.CanonicalGaugeLattice.
        validate_canonical_saturated_left_kernel(
            matrix, basis) == basis
end

matrix = zzmatrix(lattice_controls[3][1])
basis = zzmatrix(lattice_controls[3][2])
unimodular_mutation = zzmatrix([
    [
        basis[1, column] + 2basis[2, column]
        for column in 1:Nemo.ncols(basis)
    ],
    [
        -basis[1, column] - basis[2, column]
        for column in 1:Nemo.ncols(basis)
    ],
])
@assert ScalarIdentity.CanonicalGaugeLattice.
    canonicalize_saturated_left_kernel(
        matrix, unimodular_mutation) == basis
finite_index = deepcopy(basis)
for column in 1:Nemo.ncols(finite_index)
    finite_index[1, column] *= 2
end
@assert rejects_lattice(
    () -> ScalarIdentity.CanonicalGaugeLattice.
        canonicalize_saturated_left_kernel(
            matrix, finite_index),
    "nonsaturated")
@assert rejects_lattice(
    () -> ScalarIdentity.CanonicalGaugeLattice.
        validate_canonical_saturated_left_kernel(
            matrix, unimodular_mutation),
    "row-Hermite")
@assert rejects_lattice(
    () -> ScalarIdentity.CanonicalGaugeLattice.
        validate_canonical_saturated_left_kernel(
            matrix, basis[1:1, :]),
    "wrong rank")

controls = JSON.parsefile(joinpath(
    @__DIR__, "..", "fixtures",
    "spine_identity_v2_controls.json"))
@assert controls["schema"] == "spine-identity-controls@v3"
labels = String.(controls["labels"])
unit = String(controls["unit"])
N = controls["N"]
f_signature = String(controls["canonical_f_orbit_signature"])
joint_signature =
    String(controls["canonical_joint_fr_orbit_signature"])

based_ring = ScalarIdentity._mint_based_ring_identity(
    labels, unit, N)
@assert based_ring["id"] == controls["expected"]["BR"]

f = ScalarIdentity._mint_spine_identity(
    "F", based_ring; f_signature = f_signature)
f_reordered = ScalarIdentity._mint_spine_identity(
    "F", ScalarIdentity._mint_based_ring_identity(labels, unit, reverse(N));
    f_signature = f_signature)
@assert f == f_reordered
renamed_N = Any[]
for row in reverse(N)
    push!(renamed_N, Any[
        row[1] == "x" ? "z" : row[1],
        row[2] == "x" ? "z" : row[2],
        row[3] == "x" ? "z" : row[3],
        row[4],
    ])
end
f_renamed = ScalarIdentity._mint_spine_identity(
    "F", ScalarIdentity._mint_based_ring_identity(["z", "1"], "1", renamed_N);
    f_signature = f_signature)
@assert f == f_renamed
@assert f["domain"] == "autotqft.spine.f@equivalence-v1"
@assert f["id"] == controls["expected"]["F"]
@assert f["payload"]["based_ring_identity"] == based_ring
@assert based_ring["payload"]["labels"] == ["1", "2"]
@assert based_ring["payload"]["N"] == Any[
    Any["1", "1", "1", 1],
    Any["1", "2", "2", 1],
    Any["2", "1", "2", 1],
    Any["2", "2", "1", 1],
]

z3_N = Any[
    Any["1", "1", "1", 1],
    Any["1", "a", "a", 1],
    Any["1", "b", "b", 1],
    Any["a", "1", "a", 1],
    Any["b", "1", "b", 1],
    Any["a", "a", "b", 1],
    Any["a", "b", "1", 1],
    Any["b", "a", "1", 1],
    Any["b", "b", "a", 1],
]
z3 = ScalarIdentity._mint_based_ring_identity(
    ["1", "a", "b"], "1", z3_N)
rename = Dict("1" => "1", "a" => "v", "b" => "u")
z3_renamed_N = Any[]
for row in reverse(z3_N)
    push!(z3_renamed_N, Any[
        rename[row[1]],
        rename[row[2]],
        rename[row[3]],
        row[4],
    ])
end
@assert ScalarIdentity._mint_based_ring_identity(
    ["u", "1", "v"], "1", z3_renamed_N) == z3
@assert z3["payload"]["automorphism_order"] == 2

# The orbit signature itself must be presentation-independent, not merely the
# based-ring subidentity around a caller-supplied string.  Ising is the first
# small control where changing only incoming label order changes the exact
# integer-kernel basis used by the old presentation-coordinate algorithm.
Q = Nemo.QQBarField()
zeta16 = Nemo.root_of_unity(Q, 16)

# A pointed Z3 modular parent exercises the second ambiguity: the based-ring
# minimum is attained by two maps.  Reordering the incoming dual pair makes
# the reference canonicalizer choose the other map; the exhaustive
# canonical-ring automorphism minimum must still return one joint signature.
z3_labels = ["1", "a", "b"]
z3_exponent = Dict("1" => 0, "a" => 1, "b" => 2)
z3_label(value) = z3_labels[mod(value, 3) + 1]
z3_F = Dict{NTuple{6,String},Nemo.QQBarFieldElem}()
for a in z3_labels[2:end],
        b in z3_labels[2:end],
        c in z3_labels[2:end]
    e = z3_label(z3_exponent[a] + z3_exponent[b])
    right_channel =
        z3_label(z3_exponent[b] + z3_exponent[c])
    d = z3_label(
        z3_exponent[a] + z3_exponent[b] + z3_exponent[c])
    z3_F[(a, b, c, d, e, right_channel)] = Q(1)
end
zeta3 = Nemo.root_of_unity(Q, 3)
z3_R = Dict{NTuple{3,String},Nemo.QQBarFieldElem}()
for a in z3_labels[2:end], b in z3_labels[2:end]
    c = z3_label(z3_exponent[a] + z3_exponent[b])
    z3_R[(a, b, c)] =
        zeta3^(z3_exponent[a] * z3_exponent[b])
end
z3_context = ScalarIdentity._orbit_context(
    z3_labels, "1", z3_N)
z3_reordered_context = ScalarIdentity._orbit_context(
    ["b", "1", "a"], "1", reverse(z3_N))
@assert length(z3_context.automorphisms) == 2
@assert z3_context.canonical_to_source !=
    z3_reordered_context.canonical_to_source
for signature in ((table, ctx) -> ScalarIdentity._f_orbit_signature(table, ctx).serialized,
                  ScalarIdentity._f_orbit_signature_reference)
    @assert signature(z3_F, z3_context) ==
        signature(z3_F, z3_reordered_context)
end
for signature in ((ft, rt, ctx) -> ScalarIdentity._joint_orbit_signature(ft, rt, ctx).serialized,
                  ScalarIdentity._joint_orbit_signature_reference)
    @assert signature(z3_F, z3_R, z3_context) ==
        signature(z3_F, z3_R, z3_reordered_context)
end

ising_labels = ["1", "sigma", "psi"]
ising_N = Any[
    Any["1", "1", "1", 1],
    Any["1", "sigma", "sigma", 1],
    Any["sigma", "1", "sigma", 1],
    Any["1", "psi", "psi", 1],
    Any["psi", "1", "psi", 1],
    Any["sigma", "sigma", "1", 1],
    Any["sigma", "sigma", "psi", 1],
    Any["sigma", "psi", "sigma", 1],
    Any["psi", "sigma", "sigma", 1],
    Any["psi", "psi", "1", 1],
]
ising_F = Dict{NTuple{6,String},Nemo.QQBarFieldElem}(
    ("sigma", "sigma", "sigma", "sigma", "1", "1") =>
        sqrt(Q(2)) / 2,
    ("sigma", "sigma", "sigma", "sigma", "1", "psi") =>
        sqrt(Q(2)) / 2,
    ("sigma", "sigma", "sigma", "sigma", "psi", "1") =>
        sqrt(Q(2)) / 2,
    ("sigma", "sigma", "sigma", "sigma", "psi", "psi") =>
        -sqrt(Q(2)) / 2,
    ("sigma", "sigma", "psi", "1", "psi", "sigma") => Q(1),
    ("sigma", "sigma", "psi", "psi", "1", "sigma") => Q(1),
    ("sigma", "psi", "sigma", "1", "sigma", "sigma") => Q(1),
    ("sigma", "psi", "sigma", "psi", "sigma", "sigma") => Q(-1),
    ("sigma", "psi", "psi", "sigma", "sigma", "1") => Q(1),
    ("psi", "sigma", "sigma", "1", "sigma", "psi") => Q(1),
    ("psi", "sigma", "sigma", "psi", "sigma", "1") => Q(1),
    ("psi", "sigma", "psi", "sigma", "sigma", "sigma") => Q(-1),
    ("psi", "psi", "sigma", "sigma", "1", "sigma") => Q(1),
    ("psi", "psi", "psi", "psi", "1", "1") => Q(1),
)
ising_R = Dict{NTuple{3,String},Nemo.QQBarFieldElem}(
    ("sigma", "sigma", "1") => zeta16^-1,
    ("sigma", "sigma", "psi") => zeta16^3,
    ("psi", "psi", "1") => Q(-1),
    ("sigma", "psi", "sigma") => -zeta16^4,
    ("psi", "sigma", "sigma") => -zeta16^4,
)
context = ScalarIdentity._orbit_context(
    ising_labels, "1", ising_N)
reordered_context = ScalarIdentity._orbit_context(
    ["psi", "1", "sigma"], "1", reverse(ising_N))
ising_f_signature = ScalarIdentity._f_orbit_signature(ising_F, context).serialized
ising_joint_signature = ScalarIdentity._joint_orbit_signature(
    ising_F, ising_R, context).serialized
for signature in ((table, ctx) -> ScalarIdentity._f_orbit_signature(table, ctx).serialized,
                  ScalarIdentity._f_orbit_signature_reference)
    @assert signature(ising_F, context) == ising_f_signature
    @assert signature(ising_F, reordered_context) == ising_f_signature
end
for signature in ((ft, rt, ctx) -> ScalarIdentity._joint_orbit_signature(ft, rt, ctx).serialized,
                  ScalarIdentity._joint_orbit_signature_reference)
    @assert signature(ising_F, ising_R, context) == ising_joint_signature
    @assert signature(ising_F, ising_R, reordered_context) == ising_joint_signature
end

canonical_ising_F =
    ScalarIdentity._pull_f_to_canonical(ising_F, context)
ising_f_values = Nemo.QQBarFieldElem[
    get(canonical_ising_F, key, Q(0))
    for key in context.fkeys
]
ising_f_cache = Dict{String,Any}()
ising_f_lattice_signature =
    ScalarIdentity._canonical_lattice_signature(
        ising_f_values, context.fmatrix, ising_f_cache)
ising_f_support = Int[
    index for (index, value) in enumerate(ising_f_values)
    if !iszero(value)
]
ising_f_support_matrix =
    context.fmatrix[ising_f_support, :]
@assert ScalarIdentity.CanonicalGaugeLattice.
    validate_canonical_saturated_left_kernel(
        ising_f_support_matrix,
        ising_f_lattice_signature.saturated_kernel_basis) ==
            ising_f_lattice_signature.saturated_kernel_basis

# An arbitrary exact vertex gauge changes coordinates but not any character
# in the saturated left kernel.
gauge_parameters = Nemo.QQBarFieldElem[
    Q(column + 2)
    for column in 1:Nemo.ncols(context.fmatrix)
]
function gauged_f_value(row)
    value = ising_f_values[row]
    for column in 1:Nemo.ncols(context.fmatrix)
        exponent = BigInt(context.fmatrix[row, column])
        iszero(exponent) && continue
        value *= gauge_parameters[column]^exponent
    end
    value
end
gauged_f_values = Nemo.QQBarFieldElem[
    gauged_f_value(row)
    for row in eachindex(ising_f_values)
]
gauged_signature = ScalarIdentity._canonical_lattice_signature(
    gauged_f_values,
    context.fmatrix,
    Dict{String,Any}())
@assert ScalarIdentity._serialize_signature(
    gauged_signature) ==
        ScalarIdentity._serialize_signature(
            ising_f_lattice_signature)

# A unimodular mutation of a possible backend kernel basis canonicalizes back
# to the same public row-Hermite matrix.
ising_basis =
    ising_f_lattice_signature.saturated_kernel_basis
@assert Nemo.nrows(ising_basis) > 0
mutated_ising_basis = deepcopy(ising_basis)
for column in 1:Nemo.ncols(mutated_ising_basis)
    mutated_ising_basis[1, column] *= -1
end
if Nemo.nrows(mutated_ising_basis) > 1
    for column in 1:Nemo.ncols(mutated_ising_basis)
        mutated_ising_basis[2, column] +=
            3mutated_ising_basis[1, column]
    end
end
@assert ScalarIdentity.CanonicalGaugeLattice.
    canonicalize_saturated_left_kernel(
        ising_f_support_matrix,
        mutated_ising_basis) == ising_basis

# Changing one coordinate seen by a quotient character changes the complete
# invariant and therefore separates this exact non-orbit control.
basis_column = findfirst(
    column -> !iszero(ising_basis[1, column]),
    1:Nemo.ncols(ising_basis))
@assert basis_column !== nothing
perturbed_f_values = copy(ising_f_values)
perturbed_f_values[ising_f_support[basis_column]] *= Q(2)
perturbed_signature = ScalarIdentity._canonical_lattice_signature(
    perturbed_f_values,
    context.fmatrix,
    Dict{String,Any}())
@assert ScalarIdentity._serialize_signature(
    perturbed_signature) !=
        ScalarIdentity._serialize_signature(
            ising_f_lattice_signature)

rename_ising = Dict("1" => "vac", "sigma" => "s", "psi" => "p")
renamed_ising_N = Any[
    Any[
        rename_ising[String(row[1])],
        rename_ising[String(row[2])],
        rename_ising[String(row[3])],
        row[4],
    ]
    for row in reverse(ising_N)
]
renamed_ising_F =
    Dict{NTuple{6,String},Nemo.QQBarFieldElem}(
        ntuple(index -> rename_ising[key[index]], 6) => value
        for (key, value) in ising_F)
renamed_ising_R =
    Dict{NTuple{3,String},Nemo.QQBarFieldElem}(
        ntuple(index -> rename_ising[key[index]], 3) => value
        for (key, value) in ising_R)
renamed_context = ScalarIdentity._orbit_context(
    ["p", "vac", "s"], "vac", renamed_ising_N)
for signature in ((table, ctx) -> ScalarIdentity._f_orbit_signature(table, ctx).serialized,
                  ScalarIdentity._f_orbit_signature_reference)
    @assert signature(renamed_ising_F, renamed_context) == ising_f_signature
end
for signature in ((ft, rt, ctx) -> ScalarIdentity._joint_orbit_signature(ft, rt, ctx).serialized,
                  ScalarIdentity._joint_orbit_signature_reference)
    @assert signature(renamed_ising_F, renamed_ising_R, renamed_context) == ising_joint_signature
end

ising_based_ring = ScalarIdentity._mint_based_ring_identity(ising_labels, "1", ising_N)
renamed_based_ring = ScalarIdentity._mint_based_ring_identity(["p", "vac", "s"], "vac", renamed_ising_N)
ising_f_identity = ScalarIdentity._mint_spine_identity(
    "F", ising_based_ring; f_signature = ising_f_signature)
@assert ScalarIdentity._mint_spine_identity(
    "F", renamed_based_ring; f_signature = ising_f_signature) == ising_f_identity
ising_r_identity = ScalarIdentity._mint_spine_identity(
    "R", ising_based_ring;
    f_signature = ising_f_signature, joint_signature = ising_joint_signature)
@assert ScalarIdentity._mint_spine_identity(
    "R", renamed_based_ring;
    f_signature = ising_f_signature, joint_signature = ising_joint_signature) ==
        ising_r_identity

large_coefficient = big(2)^100
large_identity = ScalarIdentity._mint_based_ring_identity(
    ["1", "x"], "1", Any[
        Any["1", "1", "1", 1],
        Any["1", "x", "x", 1],
        Any["x", "1", "x", 1],
        Any["x", "x", "1", 1],
        Any["x", "x", "x", large_coefficient],
    ])
@assert large_identity["id"] ==
    "BR2-sha256-" *
    "48ddc70d4a24578e33d60a4e746da283dfb2a612458a59640665501e5999a879"

r = ScalarIdentity._mint_spine_identity(
    "R", based_ring; f_signature = f_signature, joint_signature = joint_signature)
@assert r["domain"] ==
    "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2"
@assert r["id"] == controls["expected"]["R"]
@assert r["id"] != f["id"]
@assert r["payload"]["canonical_f_orbit_signature"] == f_signature
@assert r["payload"]["canonical_joint_fr_orbit_signature"] ==
    joint_signature

# The historical NOCAT codec remains readable. No current producer may infer
# nonexistence from an identity or mint a short-ID catalogue entry.
nocat = ScalarIdentity.CanonicalIdentity.mint_registered_identity(
    ScalarIdentity.IDENTITY_DOMAIN_REGISTRY,
    (object_kind = "categorical_spine", identity_profile = ScalarIdentity.SPINE_KEY_SCHEMA,
     equivalence_ruleset = "autotqft-rules@0.2",
     canonicalizer = ScalarIdentity.CanonicalIdentity.CANONICALIZER),
    Dict{String,Any}("schema" => ScalarIdentity.SPINE_KEY_SCHEMA, "level" => "NOCAT",
                    "based_ring_identity" => based_ring))
@assert nocat["id"] == controls["expected"]["NOCAT"]

function rejects_missing_joint_signature()
    try
        ScalarIdentity._mint_spine_identity(
            "R", based_ring; f_signature = f_signature)
    catch
        return true
    end
    false
end
@assert rejects_missing_joint_signature()

println(
    "spine_identity_v2_test: ring-isomorphism canonical N and complete " *
    "full-identity " *
    "preimages pass")
