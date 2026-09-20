#!/usr/bin/env julia
"""Cross-language controls for the proposal-only ADR 0023 identity contract."""

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
using .CanonicalIdentity
using Test
import SHA

fixture = load_exact_json(
    joinpath(@__DIR__, "..", "fixtures", "canonical_identity_v1.json"))
@test fixture["schema"] == "canonical-identity-controls@v1"

minted = Any[]
for vector in fixture["vectors"]
    identity = mint_identity(
        vector["domain"],
        vector["namespace"],
        vector["payload"])
    validate_identity(
        identity;
        expected_domain = vector["domain"],
        expected_namespace = vector["namespace"])
    envelope = canonical_envelope_bytes(
        vector["domain"],
        vector["namespace"],
        vector["payload"])
    @test bytes2hex(envelope) ==
        vector["canonical_envelope_utf8_hex"]
    @test identity["digest"] == vector["digest"]
    @test identity["id"] == vector["id"]
    @test length(identity["digest"]) == 64
    @test endswith(identity["id"], identity["digest"])
    push!(minted, identity)
end

@test minted[1]["digest"] != minted[2]["digest"]
other_domain = mint_identity(
    "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2",
    "SP",
    fixture["vectors"][1]["payload"])
@test other_domain["digest"] != minted[1]["digest"]

@test compare_identity_for_write(
    minted[1], deepcopy(minted[1]))
@test !compare_identity_for_write(minted[1], minted[2])
@test_throws IdentityCollisionError check_equal_id_content(
    "SP2-sha256-" * repeat("a", 64),
    Vector{UInt8}(codeunits("first")),
    "SP2-sha256-" * repeat("a", 64),
    Vector{UInt8}(codeunits("second")))

bad = deepcopy(minted[1])
bad["payload"]["z"]["a"] = 2
@test_throws ErrorException validate_identity(bad)
bad = deepcopy(minted[1])
bad["digest"] = repeat("0", 64)
@test_throws ErrorException validate_identity(bad)
bad = deepcopy(minted[1])
bad["id"] = "SP-" * bad["digest"][1:16]
@test_throws ErrorException validate_identity(bad)

@test_throws ErrorException canonical_json(Dict("x" => 0.5))
@test_throws ErrorException canonical_json(Dict("x" => "e\u0301"))
@test canonical_json(Dict(
    "😀" => 0,
    "é" => 1,
    "a" => 2,
)) == """{"a":2,"é":1,"😀":0}"""
@test canonical_json(Dict(
    "controls" => "\b\f\n\r\t\0\x1f/\u2028\u2029",
)) == "{\"controls\":\"\\b\\f\\n\\r\\t\\u0000\\u001f/" *
      "\u2028\u2029\"}"
@test_throws ErrorException loads_exact_json("""{"x":1,"x":2}""")
@test_throws ErrorException loads_exact_json(
    """{"outer":{"x":1,"x":2}}""")
@test_throws ErrorException loads_exact_json("""{"x":0.5}""")
@test_throws ErrorException loads_exact_json("""{"x":1e2}""")
@test_throws ErrorException loads_exact_json("""{"x":"e\\u0301"}""")
@test_throws ErrorException loads_exact_json("""{"x":"\\ud800"}""")
@test_throws ErrorException loads_exact_json("""{"x":"\\udc00"}""")
@test_throws ErrorException loads_exact_json("""{"x":1} trailing""")
@test loads_exact_json(
    """{"emoji":"\\ud83d\\ude00","large":123456789012345678901234567890}""") ==
    Dict(
        "emoji" => "😀",
        "large" => parse(BigInt, "123456789012345678901234567890"))
@test canonical_json(loads_exact_json(
    """ { "z" : [1, true, null], "a" : "\\u0061" } """)) ==
    """{"a":"a","z":[1,true,null]}"""
@test canonical_json(loads_exact_json("-0")) == "0"

for bad_domain in ("", "Uppercase", "domain with space", "valid\n")
    @test_throws ErrorException mint_identity(
        bad_domain, "SP", Dict("x" => 1))
end
for bad_namespace in ("", "sp", "SP-", "SP\n")
    @test_throws ErrorException mint_identity(
        "autotqft.test@v1", bad_namespace, Dict("x" => 1))
end

@testset "complete bound identity-domain consumers" begin
    for (name, digest, version, count) in (
        ("proposal", "59630fd7729056299c6cf48e0031178b5c5a1212344720b841e708db63d67439",
         "autotqft-identity-domains@proposal-4", 19),
        ("current_candidate", "696021679b18967047b9a53cefe379a0df094558882462cd79bc3ef7f7dd41d7",
         "autotqft-identity-domains@current-candidate-1", 125))
        path = joinpath(@__DIR__, "..", "identity_domain_registry_" * name * ".json")
        raw = read(path)
        document = loads_exact_json(String(copy(raw)))
        domains = load_identity_domains(path; expected_sha256=digest)
        @test domains.registry_sha256 == digest
        @test domains.registry_version == version
        @test length(domains.entries) == count
        for (entry, expected) in zip(domains.entries, document["entries"])
            @test Dict(String(key) => value for (key, value) in pairs(entry)) == expected
            profile = (; object_kind=entry.object_kind, identity_profile=entry.identity_profile,
                         equivalence_ruleset=entry.equivalence_ruleset, canonicalizer=entry.canonicalizer)
            payload = Dict("schema" => entry.identity_profile, "value" => Any[big(2)^99, "\u7cbe\u786e", nothing, true])
            identity = mint_registered_identity(domains, profile, payload)
            @test canonical_bytes(identity) == canonical_bytes(mint_identity(entry.domain, entry.namespace, payload))
            @test validate_registered_identity(domains, profile, identity) === identity
            changed = deepcopy(identity)
            changed["payload"]["value"][1] += 1
            @test_throws ErrorException validate_registered_identity(domains, profile, changed)
            wrong = mint_identity("autotqft.caller-selected-domain@v1", entry.namespace, payload)
            @test_throws ErrorException validate_registered_identity(domains, profile, wrong)
            @test_throws ErrorException mint_registered_identity(domains,
                merge(profile, (; identity_profile="unregistered-caller-choice")), payload)
            @test_throws ErrorException mint_registered_identity(domains,
                merge(profile, (; canonicalizer="unregistered-canonicalizer")), payload)
            @test_throws ErrorException mint_registered_identity(domains,
                merge(profile, (; extra="unregistered-field")), payload)
            @test_throws ErrorException mint_registered_identity(domains,
                merge(profile, (; identity_profile=1)), payload)
        end
        # The retained table contains only tuples, named tuples and strings.
        # Neither its source buffer nor a returned entry can alter selection.
        source = copy(raw)
        frozen = CanonicalIdentity.IdentityDomains(source, digest)
        fill!(source, 0)
        @test frozen.entries == domains.entries
        @test_throws Exception setproperty!(frozen, :entries, ())
        @test_throws Exception setproperty!(first(frozen.entries), :namespace, "ZZ")
        @test_throws Exception setindex!(frozen.entries, last(frozen.entries), 1)
        @test_throws ErrorException CanonicalIdentity.IdentityDomains(raw, repeat("0", 64))
        @test_throws ErrorException CanonicalIdentity.IdentityDomains(raw, "")
        missing = deepcopy(document)
        pop!(missing["entries"])
        @test_throws ErrorException CanonicalIdentity.IdentityDomains(
            vcat(canonical_bytes(missing), UInt8('\n')), digest)
        # Rebinding bad bytes does not bypass structural/authority checks.
        for change in (
            d -> (d["activation"] = "released"),
            d -> (d["entries"] = Any[]),
            d -> (d["entries"] = reverse(d["entries"])),
            d -> push!(d["entries"], deepcopy(last(d["entries"]))),
            d -> begin
                row = deepcopy(first(d["entries"]))
                row["domain"] = "autotqft.duplicate-profile@v1"
                insert!(d["entries"], 2, row)
            end,
            d -> (d["entries"][end]["domain"] = d["entries"][1]["domain"]),
            d -> (d["registry_version"] = "unknown"),
            d -> (d["extra"] = true),
            d -> (d["entries"][1]["extra"] = true),
            d -> (d["entries"][1]["namespace"] = "bad namespace"),
            d -> (d["entries"][1]["domain"] = "UPPERCASE"),
            d -> (d["entries"][1]["object_kind"] = "not-an-object-kind"),
            d -> (d["entries"][1]["identity_profile"] = ""),
            d -> (d["entries"][1]["equivalence_ruleset"] = 1),
            d -> (d["entries"][1]["canonicalizer"] = "unknown"),
            d -> (d["entries"][1]["digest_algorithm"] = "unknown"),
            d -> (d["entries"][1]["value_language"] = "unknown"))
            changed = deepcopy(document)
            change(changed)
            changed_raw = vcat(canonical_bytes(changed), UInt8('\n'))
            @test_throws ErrorException CanonicalIdentity.IdentityDomains(
                changed_raw, bytes2hex(SHA.sha256(changed_raw)))
        end
        for changed in (vcat(UInt8(' '), raw), raw[1:end-1],
                        collect(codeunits("{\"activation\":\"proposal-only\",\"activation\":\"released\"}\n")))
            @test_throws ErrorException CanonicalIdentity.IdentityDomains(
                changed, bytes2hex(SHA.sha256(changed)))
        end
        @test read(path) == raw
    end
end

println("canonical_identity_test.jl: full identities, strict parsing, collision " *
        "controls and both complete bound domain tables pass")
