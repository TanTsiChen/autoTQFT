#!/usr/bin/env julia
# Exact controls for the equivalence@v2 candidate-pair orbit decision
# (docs/design/equivalence-v2-candidate-pair-decision.md).  The decision is
# proposal-only: EQUIVALENT requires an extracted witness replayed by the
# landed independent checker, DISTINCT requires one engine-free replayed
# unit-ideal cofactor identity per based-ring isomorphism, and everything
# else stays nonterminal.  Literature anchors: the Rep(A4) near-group ring
# has exactly two monoidal classes
# (scientific-ref: EGO_corollary_7_4_n3@arxiv_math_0304194v2, pinned by
# fixtures/a4_neargroup_classification_certificate.json), and pointed
# Z2/Z3/V4 cocycle categories give the multiplicity-free embedding
# regression against released equivalence@v1 machinery.
include(joinpath(@__DIR__, "src", "MatrixEquivalence.jl"))
using .MatrixEquivalence
using .MatrixEquivalence.Verify
using .MatrixEquivalence.GaugeClasses
using .MatrixEquivalence.MatrixGaugeWitnessDualBasis
using Nemo
using Test
import JSON, SHA

struct OperationalFailureCertificate <: AbstractDict{String,Any}
    error::Exception
end
Base.length(::OperationalFailureCertificate) = 0
Base.iterate(::OperationalFailureCertificate) = nothing
Base.getindex(
    certificate::OperationalFailureCertificate, ::String) =
    throw(certificate.error)

const Q = Nemo.QQBarField()
const FIXTURE = joinpath(
    @__DIR__, "..", "fixtures", "mult_control_a4.spec.json")
const CERTIFICATE = joinpath(
    @__DIR__, "..", "fixtures",
    "a4_neargroup_classification_certificate.json")
const Z2_SELF_RESULT_SHA256 =
    "7e699d80c47448df68963fdb3bb7dfb42b63b1e1979cc38f9d1b1ad5e97dc6e5"
const Z2_DISTINCT_RESULT_SHA256 =
    "2989813ce201d2d778607c31fda042777a02a3ca10cbe1828ada822b189cdfdb"

result_sha256(document) = SHA.bytes2hex(SHA.sha256(
    codeunits(MatrixEquivalence.Solve.canonical_json(document))))

function write_doc(path, doc)
    open(path, "w") do io
        JSON.print(io, doc)
    end
    path
end

function exact_algnum(z)
    Zx, _ = Nemo.polynomial_ring(Nemo.ZZ, "t")
    mp = Nemo.minpoly(Zx, z)
    degree = Nemo.degree(mp)
    if degree == 1
        value = Nemo.QQ(
            -Nemo.coeff(mp, 0), Nemo.coeff(mp, 1))
        return Dict(
            "rat" => [
                BigInt(Nemo.numerator(value)),
                BigInt(Nemo.denominator(value))])
    end
    coeffs = [
        BigInt(Nemo.coeff(mp, i))
        for i in 0:degree]
    coeffs[end] < 0 &&
        (coeffs = [-coefficient for coefficient in coeffs])
    content = foldl(
        gcd, (abs(coefficient) for coefficient in coeffs);
        init = BigInt(0))
    content == 1 ||
        (coeffs = [div(coefficient, content)
                   for coefficient in coeffs])
    Dict(
        "coeffs" => coeffs,
        "root_order" => Verify.Exact.EXACT_ROOT_ORDER,
        "root_index" =>
            Verify.Exact.exact_root_index(coeffs, z))
end

function exact_matrix_doc(template, FM, RM)
    doc = deepcopy(template)
    doc["schema"] = "spec@v3"
    doc["indexing"] = "multiplicity@v2"
    doc["F"] = Dict(
        join(
            vcat(
                collect(base),
                string.(collect(indices))),
            "|") => exact_algnum(value)
        for (base, block) in FM
        for (indices, value) in block)
    doc["R"] = Dict(
        join(
            vcat(
                collect(base),
                string.(collect(indices))),
            "|") => exact_algnum(value)
        for (base, block) in RM
        for (indices, value) in block)
    doc
end

"Relabel every object coordinate, including the tensor unit, without changing Hom-basis indices."
function relabel_document(document, target_to_source)
    source = deepcopy(document)
    labels = String.(source["labels"])
    Set(keys(target_to_source)) == Set(labels) ||
        error("relabel_document has the wrong domain")
    length(Set(values(target_to_source))) == length(labels) ||
        error("relabel_document is not injective")
    source["labels"] = [target_to_source[label] for label in labels]
    source["unit"] = target_to_source[String(source["unit"])]
    source["N"] = Any[
        Any[
            target_to_source[String(row[1])],
            target_to_source[String(row[2])],
            target_to_source[String(row[3])],
            row[4]]
        for row in source["N"]]
    function relabel_key(key, object_arity)
        parts = split(String(key), "|")
        length(parts) >= object_arity ||
            error("coordinate key is shorter than its object-label arity")
        join(
            vcat(
                [target_to_source[parts[index]]
                 for index in 1:object_arity],
                parts[(object_arity + 1):end]),
            "|")
    end
    source["F"] = Dict(
        relabel_key(key, 6) => value
        for (key, value) in source["F"])
    source["R"] = Dict(
        relabel_key(key, 3) => value
        for (key, value) in source["R"])
    source
end

"Apply a strict-unit matrix gauge and relabelling exactly as the landed checkers do."
function gauge_tables(
        labels, unit, Nd, FM, RM, gauge;
        sigma = Dict(label => label for label in labels))
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    nonunit = [label for label in labels if label != unit]
    gauged_FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for a in nonunit, b in nonunit, c in nonunit, d in labels
        left = [
            (e, al, be)
            for e in labels
            for al in 1:Nv(a, b, e)
            for be in 1:Nv(e, c, d)]
        right = [
            (f, ga, de)
            for f in labels
            for ga in 1:Nv(b, c, f)
            for de in 1:Nv(a, f, d)]
        isempty(left) && continue
        Fblock = matrix(
            Q,
            [FM[(
                 sigma[a], sigma[b], sigma[c],
                 sigma[d], sigma[row[1]], sigma[col[1]])][
                 (row[2], row[3], col[2], col[3])]
             for row in left, col in right])
        Uleft = zero_matrix(Q, length(left), length(left))
        for row in eachindex(left), col in eachindex(left)
            er, alr, ber = left[row]
            ec, alc, bec = left[col]
            er == ec || continue
            Uleft[row, col] =
                gauge[(a, b, er)][alr, alc] *
                gauge[(er, c, d)][ber, bec]
        end
        Uright =
            zero_matrix(Q, length(right), length(right))
        for row in eachindex(right), col in eachindex(right)
            fr, gar, der = right[row]
            fc, gac, dec = right[col]
            fr == fc || continue
            Uright[row, col] =
                gauge[(b, c, fr)][gar, gac] *
                gauge[(a, fr, d)][der, dec]
        end
        transformed = Uleft * Fblock * inv(Uright)
        for (row, (e, al, be)) in enumerate(left),
            (col, (f, ga, de)) in enumerate(right)
            block = get!(
                gauged_FM, (a, b, c, d, e, f),
                Dict{NTuple{4,Int},QQBarFieldElem}())
            block[(al, be, ga, de)] =
                transformed[row, col]
        end
    end

    gauged_RM = Dict{
        NTuple{3,String},
        Dict{NTuple{2,Int},QQBarFieldElem}}()
    for a in nonunit, b in nonunit, c in labels
        n = Nv(a, b, c)
        n == 0 && continue
        raw = RM[(sigma[a], sigma[b], sigma[c])]
        block = matrix(
            Q,
            [raw[(row, col)]
             for row in 1:n, col in 1:n])
        transformed =
            gauge[(a, b, c)] *
            block *
            inv(gauge[(b, a, c)])
        gauged_RM[(a, b, c)] = Dict(
            (row, col) => transformed[row, col]
            for row in 1:n for col in 1:n)
    end
    gauged_FM, gauged_RM
end

"""Build a pointed spec document from a scalar 3-cocycle table.  Rational
tables stay on the legacy `spec@v2` path; exact-root values require the
`spec@v3` envelope."""
function pointed_doc(ring_name, labels, unit, product, cocycle;
                     schema = "spec@v3")
    F = Dict{String,Any}()
    for a in labels, b in labels, c in labels
        unit in (a, b, c) && continue
        d = product(product(a, b), c)
        e = product(a, b)
        f = product(b, c)
        key = join(
            [a, b, c, d, e, f, "1", "1", "1", "1"], "|")
        F[key] = exact_algnum(cocycle(a, b, c))
    end
    doc = Dict{String,Any}(
        "schema" => schema,
        "ring" => ring_name,
        "cat" => "control",
        "labels" => labels,
        "unit" => unit,
        "N" => Any[
            Any[a, b, product(a, b), 1]
            for a in labels for b in labels],
        "F" => F,
        "R" => Dict{String,Any}(),
        "unrecognised" => Any[],
        "multiplicity_free" => true)
    schema == "spec@v3" &&
        (doc["indexing"] = "multiplicity@v2")
    doc
end

"Scalar F table (v1 key form) of a pointed cocycle for equivalence@v1 cross-checks."
function pointed_scalar_table(labels, unit, product, cocycle)
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for a in labels, b in labels, c in labels
        unit in (a, b, c) && continue
        d = product(product(a, b), c)
        F[(a, b, c, d, product(a, b), product(b, c))] =
            cocycle(a, b, c)
    end
    F
end

const Z2_LABELS = ["1", "s"]
z2_product(a, b) = a == b ? "1" : (a == "1" ? b : a)
const Z3_LABELS = ["1", "g", "h"]
const Z3_RESIDUE = Dict("1" => 0, "g" => 1, "h" => 2)
const Z3_LABEL = Dict(0 => "1", 1 => "g", 2 => "h")
z3_product(a, b) = Z3_LABEL[mod(
    Z3_RESIDUE[a] + Z3_RESIDUE[b], 3)]
z3_cocycle(k) = (a, b, c) -> Nemo.root_of_unity(Q, 3)^(
    k * Z3_RESIDUE[a] *
    div(Z3_RESIDUE[b] + Z3_RESIDUE[c], 3))

function outcome_of(result)
    result isa AbstractDict || error("pair decision must be a dictionary")
    String(result["outcome"])
end

@testset "operational failures are not scientific certificate rejection" begin
    @test_throws OutOfMemoryError begin
        MatrixEquivalence.replay_distinct_certificate(
            "unused-candidate", "unused-reference",
            OperationalFailureCertificate(OutOfMemoryError()))
    end
    @test_throws InterruptException begin
        MatrixEquivalence.replay_distinct_certificate(
            "unused-candidate", "unused-reference",
            OperationalFailureCertificate(InterruptException()))
    end
end

@testset "result envelope is typed and proposal-scoped" begin
    work = mktempdir()
    trivial = pointed_doc(
        "Z2_TRIVIAL", Z2_LABELS, "1", z2_product,
        (a, b, c) -> Q(1); schema = "spec@v2")
    path = write_doc(joinpath(work, "z2-trivial.json"), trivial)
    result = MatrixEquivalence.decide_pair(
        path, path, "fusion_category")
    @test result_sha256(result) == Z2_SELF_RESULT_SHA256
    @test result["schema"] ==
          MatrixEquivalence.PAIR_SCHEMA
    @test result["ruleset"] ==
          MatrixEquivalence.PAIR_RULESET
    @test occursin("proposal", result["ruleset"])
    @test occursin(
        "no_global_quotient", result["claim_scope"])
    @test outcome_of(result) == "EQUIVALENT"
    @test result["subjects"]["schema"] ==
          "matrix-equivalence-subject-pair@proposal-v1"
    @test result["subjects"]["candidate"]["sha256"] ==
          SHA.bytes2hex(SHA.sha256(read(path)))
    @test result["subjects"]["reference"]["sha256"] ==
          SHA.bytes2hex(SHA.sha256(read(path)))
    @test result["subjects"]["candidate"]["byte_count"] ==
          filesize(path)
    # The self-pair witness must replay through the landed independent
    # positive checker, not merely be asserted.
    @test result["evidence"]["witness_replay"] == "PROVED"
end

@testset "pointed Z2: trivial vs semion F-data is DISTINCT with replayed certificates" begin
    work = mktempdir()
    trivial = pointed_doc(
        "Z2_TRIVIAL", Z2_LABELS, "1", z2_product,
        (a, b, c) -> Q(1); schema = "spec@v2")
    twisted = pointed_doc(
        "Z2_TWISTED", Z2_LABELS, "1", z2_product,
        (a, b, c) ->
            (a == "s" && b == "s" && c == "s") ?
                Q(-1) : Q(1); schema = "spec@v2")
    trivial_path = write_doc(
        joinpath(work, "z2-trivial.json"), trivial)
    twisted_path = write_doc(
        joinpath(work, "z2-twisted.json"), twisted)
    @test Verify.verify_fusion_category_v2(
              trivial_path)[1] == :PROVED
    @test Verify.verify_fusion_category_v2(
              twisted_path)[1] == :PROVED

    result = MatrixEquivalence.decide_pair(
        trivial_path, twisted_path, "fusion_category")
    @test result_sha256(result) == Z2_DISTINCT_RESULT_SHA256
    @test outcome_of(result) == "DISTINCT"

    # Operational observation must expose both the coarse pair phases and
    # libSingular's native protocol without changing one scientific byte.
    progress_events = Any[]
    protocol_path, protocol_handle = mktemp()
    close(protocol_handle)
    old_native_protocol_enabled =
        MatrixEquivalence.Solve.C4_NATIVE_PROTOCOL_ENABLED[]
    observed = try
        MatrixEquivalence.Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
        open(protocol_path, "w") do handle
            redirect_stderr(handle) do
                MatrixEquivalence.decide_pair(
                    trivial_path, twisted_path, "fusion_category";
                    progress = (
                        phase, unit_kind, unit_id, ordinal, count, state;
                        message = nothing) -> push!(progress_events, (
                            phase = String(phase),
                            unit_kind = String(unit_kind),
                            unit_id = String(unit_id),
                            ordinal = Int(ordinal),
                            count = Int(count),
                            state = String(state),
                            message = message)))
            end
        end
    finally
        MatrixEquivalence.Solve.C4_NATIVE_PROTOCOL_ENABLED[] =
            old_native_protocol_enabled
    end
    protocol_raw = read(protocol_path, String)
    rm(protocol_path)
    @test observed == result
    @test result_sha256(observed) == Z2_DISTINCT_RESULT_SHA256
    @test !isempty(protocol_raw)
    @test all(
        event -> 1 <= event.ordinal <= event.count,
        progress_events)
    progress_phases = Set(event.phase for event in progress_events)
    @test "BASED_RING_ISOMORPHISM_SEARCH" in progress_phases
    @test "COEFFICIENT_HOME_ROUTE" in progress_phases
    @test "COEFFICIENT_HOME_VALUE_CLASSIFICATION" in progress_phases
    @test "COEFFICIENT_HOME_EXACT_DEDUPLICATION" in progress_phases
    @test "COEFFICIENT_HOME_UNIQUE_VALUE_CLASSIFICATION" in progress_phases
    @test "RELABELING_STANDARD_BASIS" in progress_phases
    @test "UNIT_IDEAL_TRACKED_BASIS" in progress_phases
    @test !("UNIT_IDEAL_LIFT" in progress_phases)
    @test "RELABELING_GAUGE_DECISION" in progress_phases
    tracked_started = only(filter(
        event -> event.phase == "UNIT_IDEAL_TRACKED_BASIS" &&
                 event.state == "STARTED",
        progress_events))
    tracked_returned = only(filter(
        event -> event.phase == "UNIT_IDEAL_TRACKED_BASIS" &&
                 event.state == "RETURNED",
        progress_events))
    @test occursin("variables=", tracked_started.message)
    @test occursin("generators=", tracked_started.message)
    @test occursin("basis=", tracked_returned.message)
    @test occursin("constant_row=", tracked_returned.message)
    @test occursin("elapsed_ns=", tracked_returned.message)

    broken_protocol_path, broken_protocol_handle = mktemp()
    close(broken_protocol_handle)
    broken_observed = try
        MatrixEquivalence.Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
        open(broken_protocol_path, "w") do handle
            redirect_stderr(handle) do
                MatrixEquivalence.decide_pair(
                    trivial_path, twisted_path, "fusion_category";
                    progress = (_args...; _details...) ->
                        error("broken matrix progress observer"))
            end
        end
    finally
        MatrixEquivalence.Solve.C4_NATIVE_PROTOCOL_ENABLED[] =
            old_native_protocol_enabled
    end
    @test broken_observed == result
    @test result_sha256(broken_observed) == Z2_DISTINCT_RESULT_SHA256
    @test !isempty(read(broken_protocol_path, String))
    rm(broken_protocol_path)

    common_path, common_handle = mktemp()
    close(common_handle)
    open(common_path, "w") do handle
        redirect_stderr(handle) do
            MatrixEquivalence.stderr_progress_callback("TEST_PAIR")(
                "RELABELING_STANDARD_BASIS", "RELABELING",
                "relabeling-000001", 1, 1, "STARTED";
                message = "variables=1 generators=1")
        end
    end
    common_raw = read(common_path, String)
    rm(common_path)
    @test startswith(common_raw, MatrixEquivalence.PROGRESS_PREFIX)
    common_document = JSON.parse(chomp(common_raw)[
        length(MatrixEquivalence.PROGRESS_PREFIX) + 1:end])
    @test common_document["schema"] ==
          MatrixEquivalence.PROGRESS_SCHEMA
    @test common_document["lane"] == "category_matrix_equivalence"
    @test common_document["context"] == "TEST_PAIR"
    @test common_document["elapsed_nanoseconds"] isa Integer
    @test common_document["elapsed_nanoseconds"] >= 0
    @test all(common_document[key] === false for key in (
        "scientific_authority", "execution_authority",
        "resume_authority", "standalone_authority"))

    paced_path, paced_handle = mktemp()
    close(paced_handle)
    clock = Ref(UInt64(0))
    paced = MatrixEquivalence._stderr_progress_callback(
        "PACED_TEST";
        clock = () -> clock[],
        initial_interval_ns = UInt64(60),
        maximum_interval_ns = UInt64(240))
    open(paced_path, "w") do handle
        redirect_stderr(handle) do
            paced("FINE_PHASE", "FIELD_VALUE", "value-1", 1, 100, "STARTED")
            clock[] = 59
            paced("FINE_PHASE", "FIELD_VALUE", "value-2", 2, 100, "RETURNED")
            clock[] = 60
            paced("FINE_PHASE", "FIELD_VALUE", "value-3", 3, 100, "RETURNED")
            clock[] = 179
            paced("FINE_PHASE", "FIELD_VALUE", "value-4", 4, 100, "RETURNED")
            clock[] = 180
            paced("FINE_PHASE", "FIELD_VALUE", "value-5", 5, 100, "RETURNED")
            clock[] = 181
            paced("FINE_PHASE", "FIELD_VALUE", "value-100", 100, 100, "RETURNED")
            paced("SMALL_PHASE", "RELABELING", "small", 1, 4, "STARTED")
            paced("SMALL_PHASE", "RELABELING", "small", 1, 4, "RETURNED")
            for repetition in 1:10
                paced(
                    "REPEATED_SMALL_PHASE", "FIELD_FACTOR",
                    "factor-$repetition", 1, 1, "STARTED")
                paced(
                    "REPEATED_SMALL_PHASE", "FIELD_FACTOR",
                    "factor-$repetition", 1, 1, "RETURNED")
            end
        end
    end
    paced_documents = [
        JSON.parse(line[length(MatrixEquivalence.PROGRESS_PREFIX) + 1:end])
        for line in eachline(paced_path)]
    rm(paced_path)
    fine_documents = filter(
        document -> document["phase"] == "FINE_PHASE", paced_documents)
    @test [document["unit_ordinal"] for document in fine_documents] ==
        [1, 3, 5, 100]
    @test count(
        document -> document["phase"] == "SMALL_PHASE",
        paced_documents) == 2
    @test count(
        document -> document["phase"] == "REPEATED_SMALL_PHASE",
        paced_documents) == 2

    certificates =
        result["evidence"]["unit_ideal_certificates"]
    # Z2 has exactly one unit-fixing based-ring automorphism.
    @test length(certificates) == 1
    @test result["evidence"][
        "based_ring_isomorphism_search_exhausted"] === true
    for certificate in certificates
        @test MatrixEquivalence.replay_distinct_certificate(
            trivial_path, twisted_path, certificate) === true
    end

    # Engine-free replay must reject a tampered cofactor.
    tampered = deepcopy(certificates[1])
    cofactors = tampered["cofactors"]
    key = first(sort(collect(keys(cofactors))))
    entry = cofactors[key]
    entry[1][1] = entry[1][1] == "2/1" ? "3/1" : "2/1"
    @test MatrixEquivalence.replay_distinct_certificate(
        trivial_path, twisted_path, tampered) === false

    # A valid cofactor identity for a malformed relabelling or a different
    # ruleset is not a certificate for this proposition.
    bad_relabeling = deepcopy(certificates[1])
    bad_relabeling["target_to_source_labels"]["s"] = "1"
    @test MatrixEquivalence.replay_distinct_certificate(
        trivial_path, twisted_path, bad_relabeling) === false
    bad_direction = deepcopy(certificates[1])
    bad_direction["mapping_direction"] =
        "reference_source_labels_to_candidate_target_labels"
    @test MatrixEquivalence.replay_distinct_certificate(
        trivial_path, twisted_path, bad_direction) === false
    bad_coordinate_basis = deepcopy(certificates[1])
    bad_coordinate_basis["polynomial_coordinate_basis"] =
        "reference_source"
    @test MatrixEquivalence.replay_distinct_certificate(
        trivial_path, twisted_path, bad_coordinate_basis) === false
    bad_ruleset = deepcopy(certificates[1])
    bad_ruleset["ruleset"] = "equivalence@v2-other-proposal"
    @test MatrixEquivalence.replay_distinct_certificate(
        trivial_path, twisted_path, bad_ruleset) === false
    bad_encoding = deepcopy(certificates[1])
    bad_encoding["generator_encoding"] = "unbound-stream"
    @test MatrixEquivalence.replay_distinct_certificate(
        trivial_path, twisted_path, bad_encoding) === false

    # equivalence@v1 embedding regression: the released scalar machinery
    # separates the same pair.
    scalar_trivial = pointed_scalar_table(
        Z2_LABELS, "1", z2_product, (a, b, c) -> Q(1))
    scalar_twisted = pointed_scalar_table(
        Z2_LABELS, "1", z2_product,
        (a, b, c) ->
            (a == "s" && b == "s" && c == "s") ?
                Q(-1) : Q(1))
    fkeys, _ = GaugeClasses._scalar_parent_key_universe(
        Z2_LABELS, "1",
        Dict(
            (a, b, z2_product(a, b)) => 1
            for a in Z2_LABELS for b in Z2_LABELS))
    Nc(a, b, c) = z2_product(a, b) == c
    @test length(GaugeClasses.classify_tables(
        [scalar_trivial, scalar_twisted],
        fkeys, Z2_LABELS, "1", Nc)) == 2

    # The negative proposition is presentation-independent too: rename the
    # complete reference basis, including its tensor unit, and replay the
    # resulting cross-basis unit-ideal certificate.
    rename = Dict("1" => "u", "s" => "x")
    renamed_twisted_path = write_doc(
        joinpath(work, "z2-twisted-renamed.json"),
        relabel_document(twisted, rename))
    cross_basis = MatrixEquivalence.decide_pair(
        trivial_path, renamed_twisted_path, "fusion_category")
    @test outcome_of(cross_basis) == "DISTINCT"
    @test length(cross_basis["evidence"][
              "unit_ideal_certificates"]) == 1
    cross_certificate = cross_basis["evidence"][
        "unit_ideal_certificates"][1]
    @test cross_certificate["mapping_direction"] ==
          MatrixGaugeWitnessDualBasis.MAPPING_DIRECTION
    @test cross_certificate["target_to_source_labels"] == rename
    @test MatrixEquivalence.replay_distinct_certificate(
        trivial_path, renamed_twisted_path,
        cross_certificate) === true
end

@testset "pointed Z3: gauged automorphism pullback is EQUIVALENT; nontrivial cocycle vs trivial is DISTINCT" begin
    work = mktempdir()
    omega = pointed_doc(
        "Z3_OMEGA", Z3_LABELS, "1", z3_product,
        z3_cocycle(1))
    omega_path = write_doc(
        joinpath(work, "z3-omega.json"), omega)
    @test Verify.verify_fusion_category_v2(
              omega_path)[1] == :PROVED
    load_progress = Any[]
    loaded_omega, loaded_outcome, _ =
        MatrixEquivalence._load_side(
            omega_path, "fusion_category";
            progress = (
                phase, unit_kind, unit_id, ordinal, count, state;
                message = nothing) -> push!(load_progress, (
                    phase = String(phase),
                    unit_kind = String(unit_kind),
                    unit_id = String(unit_id),
                    ordinal = Int(ordinal),
                    count = Int(count),
                    state = String(state),
                    message = message)),
            unit_id = "z3-omega")
    @test loaded_omega !== nothing
    @test loaded_outcome == "PROVED"
    exact_load_returned = only(filter(
        event -> event.phase ==
                     "EXACT_SPEC_VALUE_RECONSTRUCTION" &&
                 event.state == "RETURNED",
        load_progress))
    @test exact_load_returned.unit_kind == "EXACT_VALUE"
    @test exact_load_returned.count ==
          length(omega["F"]) + length(omega["R"])
    @test occursin("unique_values=", exact_load_returned.message)
    @test occursin("cache_hits=", exact_load_returned.message)
    @test occursin("cache_misses=", exact_load_returned.message)
    proved_load_progress = Any[]
    proved_omega = MatrixEquivalence._load_proved_side(
        omega_path;
        progress = (
            phase, unit_kind, unit_id, ordinal, count, state;
            message = nothing) -> push!(proved_load_progress, (
                phase = String(phase),
                unit_kind = String(unit_kind),
                unit_id = String(unit_id),
                ordinal = Int(ordinal),
                count = Int(count),
                state = String(state),
                message = message)),
        unit_id = "proved-z3-omega")
    @test proved_omega.labels == loaded_omega.labels
    proved_load_returned = only(filter(
        event -> event.phase ==
                     "EXACT_SPEC_VALUE_RECONSTRUCTION" &&
                 event.state == "RETURNED",
        proved_load_progress))
    @test proved_load_returned.unit_kind == "EXACT_VALUE"
    @test proved_load_returned.unit_id == "proved-z3-omega"
    empty_load_progress = Any[]
    MatrixEquivalence._equation_progress(
        (
            phase, unit_kind, unit_id, ordinal, count, state;
            message = nothing) -> push!(empty_load_progress, (
                phase = String(phase),
                unit_kind = String(unit_kind),
                unit_id = String(unit_id),
                ordinal = Int(ordinal),
                count = Int(count),
                state = String(state),
                message = message)),
        "empty-spec")((
            phase = "EXACT_SPEC_VALUE_RECONSTRUCTION",
            state = "RETURNED",
            completed = 0,
            total = 0,
            coordinate = nothing,
            orientation = nothing,
            elapsed_nanoseconds = 1))
    @test only(empty_load_progress).ordinal == 1
    @test only(empty_load_progress).count == 1
    @test occursin("completed=0/0", only(empty_load_progress).message)

    # Reference: pull back by the inversion automorphism, then apply a
    # nontrivial scalar coboundary, exactly as a differently gauged
    # presentation of the same category would arrive.
    inversion = Dict("1" => "1", "g" => "h", "h" => "g")
    u = Dict(
        (a, b) => (a == "g" && b == "g") ? Q(2) :
                  (a == "g" && b == "h") ? Q(3) : Q(1)
        for a in Z3_LABELS for b in Z3_LABELS)
    cocycle = z3_cocycle(1)
    twisted_reference(a, b, c) =
        cocycle(inversion[a], inversion[b], inversion[c]) *
        u[(a, b)] * u[(z3_product(a, b), c)] /
        (u[(b, c)] * u[(a, z3_product(b, c))])
    reference = pointed_doc(
        "Z3_OMEGA_PULLED", Z3_LABELS, "1", z3_product,
        twisted_reference)
    reference_path = write_doc(
        joinpath(work, "z3-omega-pulled.json"), reference)
    @test Verify.verify_fusion_category_v2(
              reference_path)[1] == :PROVED

    result = MatrixEquivalence.decide_pair(
        omega_path, reference_path, "fusion_category")
    @test outcome_of(result) == "EQUIVALENT"
    @test result["evidence"]["witness_replay"] == "PROVED"
    # The inversion acts on H^3(Z3, U(1)) by squares, hence trivially, so
    # the pullback stays in omega's class and either relabelling can carry
    # the witness; the decision must find one and replay it.

    trivial = pointed_doc(
        "Z3_TRIVIAL", Z3_LABELS, "1", z3_product,
        (a, b, c) -> Q(1))
    trivial_path = write_doc(
        joinpath(work, "z3-trivial.json"), trivial)
    distinct = MatrixEquivalence.decide_pair(
        omega_path, trivial_path, "fusion_category")
    @test outcome_of(distinct) == "DISTINCT"
    certificates =
        distinct["evidence"]["unit_ideal_certificates"]
    # Z3 has two unit-fixing based-ring automorphisms (identity and the
    # inversion); DISTINCT requires one replayed certificate per each.
    @test length(certificates) == 2
    for certificate in certificates
        @test MatrixEquivalence.replay_distinct_certificate(
            omega_path, trivial_path, certificate) === true
    end

    # equivalence@v1 embedding regression on the same scalar tables.
    Nd = Dict(
        (a, b, z3_product(a, b)) => 1
        for a in Z3_LABELS for b in Z3_LABELS)
    fkeys, _ = GaugeClasses._scalar_parent_key_universe(
        Z3_LABELS, "1", Nd)
    Nc(a, b, c) = z3_product(a, b) == c
    scalar_omega = pointed_scalar_table(
        Z3_LABELS, "1", z3_product, z3_cocycle(1))
    scalar_reference = pointed_scalar_table(
        Z3_LABELS, "1", z3_product, twisted_reference)
    scalar_trivial = pointed_scalar_table(
        Z3_LABELS, "1", z3_product, (a, b, c) -> Q(1))
    # The inversion pullback stays in omega's gauge class (m^2 action on
    # H^3), while the trivial cocycle is in another class.
    @test length(GaugeClasses.classify_tables(
        [scalar_omega, scalar_reference],
        fkeys, Z3_LABELS, "1", Nc)) == 1
    @test length(GaugeClasses.classify_tables(
        [scalar_omega, scalar_trivial],
        fkeys, Z3_LABELS, "1", Nc)) == 2
end

@testset "pointed V4: order-three pullback is EQUIVALENT only through a nontrivial relabelling" begin
    labels = ["1", "a", "b", "c"]
    unit = "1"
    bits = Dict(
        "1" => (0, 0), "a" => (1, 0),
        "b" => (0, 1), "c" => (1, 1))
    label_of = Dict(value => key for (key, value) in bits)
    v4_product(x, y) = label_of[(
        xor(bits[x][1] == 1, bits[y][1] == 1) ? 1 : 0,
        xor(bits[x][2] == 1, bits[y][2] == 1) ? 1 : 0)]
    v4_cocycle(x, y, z) =
        isodd(bits[x][1] * bits[y][1] * bits[z][1]) ?
            Q(-1) : Q(1)
    work = mktempdir()
    source = pointed_doc(
        "V4_SOURCE", labels, unit, v4_product, v4_cocycle;
        schema = "spec@v2")
    source_path = write_doc(
        joinpath(work, "v4-source.json"), source)
    cycle_sigma = Dict(
        "1" => "1", "a" => "b", "b" => "c", "c" => "a")
    pulled = pointed_doc(
        "V4_PULLED", labels, unit, v4_product,
        (x, y, z) -> v4_cocycle(
            cycle_sigma[x], cycle_sigma[y],
            cycle_sigma[z]);
        schema = "spec@v2")
    source_rename = Dict(
        "1" => "u", "a" => "w", "b" => "x", "c" => "y")
    pulled_path = write_doc(
        joinpath(work, "v4-pulled-renamed.json"),
        relabel_document(pulled, source_rename))
    @test Verify.verify_fusion_category_v2(
              source_path)[1] == :PROVED
    @test Verify.verify_fusion_category_v2(
              pulled_path)[1] == :PROVED

    # Without a relabelling the two cocycles sit in different gauge
    # classes, so the discovered witness must carry a nontrivial sigma.
    Nd = Dict(
        (x, y, v4_product(x, y)) => 1
        for x in labels for y in labels)
    fkeys, _ = GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    Nc(x, y, z) = v4_product(x, y) == z
    scalar_source = pointed_scalar_table(
        labels, unit, v4_product, v4_cocycle)
    scalar_pulled = pointed_scalar_table(
        labels, unit, v4_product,
        (x, y, z) -> v4_cocycle(
            cycle_sigma[x], cycle_sigma[y],
            cycle_sigma[z]))
    @test length(GaugeClasses.classify_tables(
        [scalar_source, scalar_pulled],
        fkeys, labels, unit, Nc)) == 2

    result = MatrixEquivalence.decide_pair(
        source_path, pulled_path, "fusion_category")
    @test outcome_of(result) == "EQUIVALENT"
    @test result["evidence"]["witness_replay"] == "PROVED"
    target_to_source = result["evidence"][
        "target_to_source_labels"]
    @test Set(keys(target_to_source)) == Set(labels)
    @test Set(values(target_to_source)) ==
          Set(values(source_rename))
    @test result["evidence"]["mapping_direction"] ==
          MatrixGaugeWitnessDualBasis.MAPPING_DIRECTION

    # Both compositions below are unit-fixing based-ring isomorphisms.  Only
    # the inverse-cycle pullback has the correct F direction, so this detects
    # a silent inversion of target->source semantics.
    inverse_cycle = Dict(value => key for (key, value) in cycle_sigma)
    correct_map = Dict(
        label => source_rename[inverse_cycle[label]] for label in labels)
    wrong_map = Dict(
        label => source_rename[cycle_sigma[label]] for label in labels)
    labels_t, unit_t, Nd_t, FM_t, _RM_t =
        Verify.load_spec_v2(source_path)
    labels_s, unit_s, Nd_s, FM_s, _RM_s =
        Verify.load_spec_v2(pulled_path)
    identity_gauge = Dict(
        key => identity_matrix(Q, multiplicity)
        for (key, multiplicity) in Nd_t if multiplicity > 0)
    @test verify_matrix_parent_gauge_witness_dual_basis(
                  labels_t, unit_t, Nd_t,
                  labels_s, unit_s, Nd_s,
                  FM_s, nothing, FM_t, nothing,
                  correct_map, identity_gauge)[1] == :PROVED
    @test verify_matrix_parent_gauge_witness_dual_basis(
                  labels_t, unit_t, Nd_t,
                  labels_s, unit_s, Nd_s,
                  FM_s, nothing, FM_t, nothing,
                  wrong_map, identity_gauge)[1] == :DISPROVED
end

@testset "Rep(A4) structured permutation witness is exact and bounded" begin
    labels, unit, Nd, FM, RM = Verify.load_spec_v2(FIXTURE)
    gauge = Dict(
        key => identity_matrix(Q, multiplicity)
        for (key, multiplicity) in Nd if multiplicity > 0)
    gauge[("3", "3", "3")] =
        matrix(Q, [Q(0) Q(1); Q(1) Q(0)])
    gauged_FM, gauged_RM = gauge_tables(
        labels, unit, Nd, FM, RM, gauge)
    work = mktempdir()
    template = JSON.parsefile(FIXTURE)
    candidate_path = write_doc(
        joinpath(work, "a4-permutation-gauged.json"),
        exact_matrix_doc(template, gauged_FM, gauged_RM))
    @test Verify.verify_fusion_category_v2(candidate_path)[1] ==
          :PROVED

    candidate = MatrixEquivalence._load_proved_side(candidate_path)
    reference = MatrixEquivalence._load_proved_side(FIXTURE)
    isomorphisms = MatrixEquivalence.based_ring_isomorphisms(
        candidate, reference)
    selected = findfirst(
        sigma -> !MatrixEquivalence._sigma_fast_path(
            candidate, reference, sigma, false),
        isomorphisms)
    @test selected !== nothing
    sigma = isomorphisms[selected]
    structured_gauge, attempts, truncated =
        MatrixEquivalence._structured_permutation_witness(
            candidate, reference, sigma;
            braided = false, maximum_attempts = 8)
    @test structured_gauge !== nothing
    @test attempts == 1
    @test truncated === false
    @test verify_matrix_parent_gauge_witness_dual_basis(
                  candidate.labels, candidate.unit, candidate.fusion,
                  reference.labels, reference.unit, reference.fusion,
                  reference.FM, nothing, candidate.FM, nothing,
                  sigma, structured_gauge)[1] == :PROVED
    structured_result = MatrixEquivalence._equivalent_result(
        candidate, reference, sigma, structured_gauge,
        "fusion_category", false, length(isomorphisms);
        witness_search_route =
            "STRUCTURED_PERMUTATION_THEN_EXACT_WITNESS_REPLAY")
    @test outcome_of(structured_result) == "EQUIVALENT"
    @test structured_result["evidence"]["witness_search_route"] ==
          "STRUCTURED_PERMUTATION_THEN_EXACT_WITNESS_REPLAY"

    progress_events = Any[]
    result = MatrixEquivalence.decide_pair(
        candidate_path, FIXTURE, "fusion_category";
        progress = (
            phase, unit_kind, unit_id, ordinal, count, state;
            message = nothing) -> push!(progress_events, (
                phase = String(phase),
                state = String(state),
                message = message)))
    @test outcome_of(result) == "EQUIVALENT"
    @test result["evidence"]["witness_replay"] == "PROVED"
    @test result["evidence"]["witness_search_route"] ==
          "DIRECT_EXACT_WITNESS_REPLAY"
    @test !any(
        event -> event.phase == "RELABELING_STANDARD_BASIS",
        progress_events)

end

@testset "Rep(A4) self-pair under ring automorphism and non-diagonal GL(2) gauge" begin
    labels, unit, Nd, FM, RM = Verify.load_spec_v2(FIXTURE)
    @test get(Nd, ("3", "3", "3"), 0) == 2
    sigma = Dict(
        "1" => "1", "1p" => "1pp", "1pp" => "1p", "3" => "3")
    gauge = Dict(
        key => identity_matrix(Q, multiplicity)
        for (key, multiplicity) in Nd if multiplicity > 0)
    gauge[("3", "3", "3")] =
        matrix(Q, [Q(2) Q(1); Q(0) Q(1)])
    gauge[("1p", "3", "3")] =
        matrix(Q, reshape([Q(5)], 1, 1))
    gauge[("3", "3", "1")] =
        matrix(Q, reshape([Q(-2)//Q(3)], 1, 1))
    gauged_FM, gauged_RM = gauge_tables(
        labels, unit, Nd, FM, RM, gauge; sigma = sigma)
    work = mktempdir()
    template = JSON.parsefile(FIXTURE)
    # decide_pair(candidate, reference) reads the reference through the
    # relabelling, so the constructed pair places the gauged pullback as
    # the candidate and the fixture as the reference.
    candidate_path = write_doc(
        joinpath(work, "a4-gauged.json"),
        exact_matrix_doc(template, gauged_FM, gauged_RM))
    source_rename = Dict(
        "1" => "u", "1p" => "p", "1pp" => "q", "3" => "x")
    reference_path = write_doc(
        joinpath(work, "a4-reference-renamed.json"),
        relabel_document(template, source_rename))
    @test Verify.verify_braided_v2(candidate_path)[1] ==
          :PROVED
    @test Verify.verify_braided_v2(reference_path)[1] ==
          :PROVED

    fusion = MatrixEquivalence.decide_pair(
        candidate_path, reference_path, "fusion_category")
    @test outcome_of(fusion) == "EQUIVALENT"
    @test fusion["evidence"]["witness_replay"] == "PROVED"

    braided = MatrixEquivalence.decide_pair(
        candidate_path, reference_path, "braided_fusion_category")
    @test outcome_of(braided) == "EQUIVALENT"
    @test braided["evidence"]["witness_replay"] == "PROVED"
    @test braided["evidence"]["witness_search_route"] ==
          "QQ_GROEBNER_THEN_EXACT_WITNESS_REPLAY"
    @test braided["evidence"]["arithmetic"] ==
          "EXACT_QQBAR_AND_QQ_GROEBNER"

    # Re-verify the returned braided witness against the landed checker
    # independently of the module's own replay bookkeeping.
    witness_sigma = Dict(
        String(key) => String(value)
        for (key, value) in
            braided["evidence"]["target_to_source_labels"])
    witness_gauge =
        MatrixEquivalence.witness_gauge_matrices(
            braided["evidence"]["target_basis_gauge"], labels, Nd)
    labels_c, unit_c, Nd_c, FM_c, RM_c =
        Verify.load_spec_v2(candidate_path)
    labels_s, unit_s, Nd_s, FM_s, RM_s =
        Verify.load_spec_v2(reference_path)
    replay = verify_matrix_parent_gauge_witness_dual_basis(
        labels_c, unit_c, Nd_c,
        labels_s, unit_s, Nd_s,
        FM_s, RM_s, FM_c, RM_c,
        witness_sigma, witness_gauge)
    @test replay[1] == :PROVED
    @test replay[3]["mapping_direction"] ==
          MatrixGaugeWitnessDualBasis.MAPPING_DIRECTION
    @test replay[3]["gauge_coordinate_basis"] ==
          "candidate_target"

    # The legacy same-label core remains unchanged and keeps replaying the
    # same exact parent with an identity object map and identity full gauge.
    identity_map = Dict(label => label for label in labels_s)
    identity_source_gauge = Dict(
        key => identity_matrix(Q, multiplicity)
        for (key, multiplicity) in Nd_s if multiplicity > 0)
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
                  labels_s, unit_s, Nd_s,
                  FM_s, RM_s, FM_s, RM_s,
                  identity_map, identity_source_gauge)[1] == :PROVED

    # The map is validated independently of the proposer.  These one-fault
    # mutations remain nonterminal input failures, never positive evidence.
    wrong_unit_map = copy(witness_sigma)
    unit_image = wrong_unit_map[unit_c]
    nonunit_target = first(label for label in labels_c if label != unit_c)
    nonunit_image = wrong_unit_map[nonunit_target]
    wrong_unit_map[unit_c] = nonunit_image
    wrong_unit_map[nonunit_target] = unit_image
    @test verify_matrix_parent_gauge_witness_dual_basis(
                  labels_c, unit_c, Nd_c,
                  labels_s, unit_s, Nd_s,
                  FM_s, RM_s, FM_c, RM_c,
                  wrong_unit_map, witness_gauge)[1] == :INPUT_INVALID
    nonfusion_map = copy(witness_sigma)
    one_dimensional_target = first(
        label for label in labels_c
        if label != unit_c && label != "3")
    nonfusion_map[one_dimensional_target], nonfusion_map["3"] =
        nonfusion_map["3"], nonfusion_map[one_dimensional_target]
    nonfusion_replay =
        verify_matrix_parent_gauge_witness_dual_basis(
            labels_c, unit_c, Nd_c,
            labels_s, unit_s, Nd_s,
            FM_s, RM_s, FM_c, RM_c,
            nonfusion_map, witness_gauge)
    @test nonfusion_replay[1] == :INPUT_INVALID
    @test occursin("complete fusion tensor", nonfusion_replay[2])

    duplicate_image_map = copy(witness_sigma)
    duplicate_targets = [
        label for label in labels_c if label != unit_c][1:2]
    duplicate_image_map[duplicate_targets[2]] =
        duplicate_image_map[duplicate_targets[1]]
    duplicate_replay =
        verify_matrix_parent_gauge_witness_dual_basis(
            labels_c, unit_c, Nd_c,
            labels_s, unit_s, Nd_s,
            FM_s, RM_s, FM_c, RM_c,
            duplicate_image_map, witness_gauge)
    @test duplicate_replay[1] == :INPUT_INVALID
    @test occursin("repeated source image", duplicate_replay[2])

    rank_mismatch_labels = vcat(labels_c, ["rank-mismatch-control"])
    rank_mismatch_map = Dict(
        label => witness_sigma[label] for label in labels_c)
    rank_mismatch_map["rank-mismatch-control"] =
        witness_sigma[duplicate_targets[1]]
    rank_mismatch_replay =
        verify_matrix_parent_gauge_witness_dual_basis(
            rank_mismatch_labels, unit_c, Nd_c,
            labels_s, unit_s, Nd_s,
            FM_s, RM_s, FM_c, RM_c,
            rank_mismatch_map, witness_gauge)
    @test rank_mismatch_replay[1] == :INPUT_INVALID
    @test occursin("ranks differ", rank_mismatch_replay[2])

    source_keyed_gauge = Dict(
        NTuple{3,String}(witness_sigma[label] for label in key) => block
        for (key, block) in witness_gauge)
    @test verify_matrix_parent_gauge_witness_dual_basis(
                  labels_c, unit_c, Nd_c,
                  labels_s, unit_s, Nd_s,
                  FM_s, RM_s, FM_c, RM_c,
                  witness_sigma, source_keyed_gauge)[1] == :INPUT_INCOMPLETE

    missing_gauge = copy(witness_gauge)
    delete!(missing_gauge, ("3", "3", "3"))
    @test verify_matrix_parent_gauge_witness_dual_basis(
                  labels_c, unit_c, Nd_c,
                  labels_s, unit_s, Nd_s,
                  FM_s, RM_s, FM_c, RM_c,
                  witness_sigma, missing_gauge)[1] == :INPUT_INCOMPLETE

    singular_gauge = copy(witness_gauge)
    singular_gauge[("3", "3", "3")] = zero_matrix(Q, 2, 2)
    singular_replay =
        verify_matrix_parent_gauge_witness_dual_basis(
            labels_c, unit_c, Nd_c,
            labels_s, unit_s, Nd_s,
            FM_s, RM_s, FM_c, RM_c,
            witness_sigma, singular_gauge)
    @test singular_replay[1] == :INPUT_INVALID
    @test occursin("singular", singular_replay[2])

    mutated_source_F = deepcopy(FM_s)
    mutated_f_key = first(sort([
        key for key in keys(mutated_source_F)
        if all(label -> label != unit_s, key[1:3])]))
    mutated_f_index = first(sort(collect(
        keys(mutated_source_F[mutated_f_key]))))
    mutated_source_F[mutated_f_key][mutated_f_index] += Q(1)
    @test verify_matrix_parent_gauge_witness_dual_basis(
                  labels_c, unit_c, Nd_c,
                  labels_s, unit_s, Nd_s,
                  mutated_source_F, RM_s, FM_c, RM_c,
                  witness_sigma, witness_gauge)[1] == :DISPROVED

    mutated_source_R = deepcopy(RM_s)
    mutated_r_key = first(sort([
        key for key in keys(mutated_source_R)
        if key[1] != unit_s && key[2] != unit_s]))
    mutated_r_index = first(sort(collect(
        keys(mutated_source_R[mutated_r_key]))))
    mutated_source_R[mutated_r_key][mutated_r_index] += Q(1)
    @test verify_matrix_parent_gauge_witness_dual_basis(
                  labels_c, unit_c, Nd_c,
                  labels_s, unit_s, Nd_s,
                  FM_s, mutated_source_R, FM_c, RM_c,
                  witness_sigma, witness_gauge)[1] == :DISPROVED
end

@testset "Rep(A4) vs the nontrivial V4 cocycle parent is DISTINCT (EGO two classes)" begin
    certificate_doc = JSON.parsefile(CERTIFICATE)
    classes = certificate_doc["classes"]
    twisted_class_index = findfirst(
        cl -> occursin("nontrivial", cl["class_id"]),
        classes)
    @test twisted_class_index !== nothing
    twisted_spec =
        classes[twisted_class_index]["representative_spec"]
    work = mktempdir()
    twisted_path = write_doc(
        joinpath(work, "a4-twisted.json"), twisted_spec)
    @test Verify.verify_fusion_category_v2(
              twisted_path)[1] == :PROVED

    twisted_labels, twisted_unit, twisted_N, twisted_F, twisted_R =
        Verify.load_spec_v2(twisted_path)
    twisted_permutation = Dict(
        key => identity_matrix(Q, multiplicity)
        for (key, multiplicity) in twisted_N if multiplicity > 0)
    twisted_permutation[("3", "3", "3")] =
        matrix(Q, [Q(0) Q(1); Q(1) Q(0)])
    twisted_dummy_R = Dict(
        (a, b, c) => Dict(
            (row, col) => Q(row == col ? 1 : 0)
            for row in 1:multiplicity for col in 1:multiplicity)
        for ((a, b, c), multiplicity) in twisted_N
        if a != twisted_unit && b != twisted_unit && multiplicity > 0)
    twisted_gauged_F, twisted_gauged_R = gauge_tables(
        twisted_labels, twisted_unit, twisted_N,
        twisted_F, twisted_dummy_R, twisted_permutation)
    twisted_gauged_path = write_doc(
        joinpath(work, "a4-twisted-permutation-gauged.json"),
        exact_matrix_doc(
            twisted_spec, twisted_gauged_F, twisted_gauged_R))
    twisted_gauged_result = MatrixEquivalence.decide_pair(
        twisted_gauged_path, twisted_path, "fusion_category")
    @test outcome_of(twisted_gauged_result) == "EQUIVALENT"
    @test twisted_gauged_result["evidence"]["witness_search_route"] ==
          "STRUCTURED_PERMUTATION_THEN_EXACT_WITNESS_REPLAY"

    result = MatrixEquivalence.decide_pair(
        FIXTURE, twisted_path, "fusion_category")
    @test outcome_of(result) == "DISTINCT"
    certificates =
        result["evidence"]["unit_ideal_certificates"]
    # The Rep(A4) near-group ring has exactly two unit-fixing based-ring
    # automorphisms; both must be excluded.
    @test length(certificates) == 2
    for certificate in certificates
        @test MatrixEquivalence.replay_distinct_certificate(
            FIXTURE, twisted_path, certificate) === true
    end
    # Agreement with the pinned ring-specific classification certificate:
    # two monoidal classes, and this pair realizes both.
    @test certificate_doc["claim"][
        "monoidal_class_count"] == 2
end

@testset "nonterminal and unsupported paths stay fail-closed" begin
    work = mktempdir()
    omega = pointed_doc(
        "Z3_OMEGA", Z3_LABELS, "1", z3_product,
        z3_cocycle(1))
    omega_path = write_doc(
        joinpath(work, "z3-omega.json"), omega)

    # An incomplete coordinate universe must not produce a verdict.
    incomplete = deepcopy(omega)
    delete!(
        incomplete["F"],
        first(sort(collect(keys(incomplete["F"])))))
    incomplete_path = write_doc(
        joinpath(work, "z3-incomplete.json"), incomplete)
    broken = MatrixEquivalence.decide_pair(
        omega_path, incomplete_path, "fusion_category")
    @test !(outcome_of(broken) in ("EQUIVALENT", "DISTINCT"))

    # A braided request without complete R data must not produce a verdict.
    unbraided = MatrixEquivalence.decide_pair(
        omega_path, omega_path, "braided_fusion_category")
    @test !(outcome_of(unbraided) in ("EQUIVALENT", "DISTINCT"))

    # Object names, including the unit name, are presentation data rather
    # than a category invariant.  A disjoint exact label basis must replay the
    # same category rather than becoming unsupported.
    rename = Dict("1" => "u", "g" => "x", "h" => "y")
    relabeled = relabel_document(omega, rename)
    relabeled_path = write_doc(
        joinpath(work, "z3-relabeled.json"), relabeled)
    cross_basis = MatrixEquivalence.decide_pair(
        omega_path, relabeled_path, "fusion_category")
    @test outcome_of(cross_basis) == "EQUIVALENT"
    @test cross_basis["evidence"]["mapping_direction"] ==
          MatrixGaugeWitnessDualBasis.MAPPING_DIRECTION
    @test cross_basis["evidence"]["target_to_source_labels"] ==
          rename
    @test cross_basis["evidence"]["witness_search_route"] ==
          "DIRECT_EXACT_WITNESS_REPLAY"
    @test cross_basis["evidence"]["arithmetic"] == "EXACT_QQBAR"

    # An unknown profile is an input contract failure.
    invalid = MatrixEquivalence.decide_pair(
        omega_path, omega_path, "modular_category")
    @test outcome_of(invalid) == "INPUT_INVALID"
end

println("matrix_equivalence_test: ALL PASS")
