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
unicode_labels = Dict("é" => 1, "e\u0301" => 2)
@test canonical_json(unicode_labels) == "{\"e\u0301\":2,\"é\":1}"
@test loads_exact_json(canonical_json(unicode_labels)) == unicode_labels
@test loads_exact_json("{\"e\\u0301\":2,\"é\":1}") == unicode_labels
invalid_utf8 = String(UInt8[0xff])
@test_throws ErrorException canonical_json(invalid_utf8)
@test_throws ErrorException loads_exact_json("\"" * invalid_utf8 * "\"")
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
@test loads_exact_json("""{"x":"e\\u0301"}""") == Dict("x" => "e\u0301")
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

println("canonical_identity_test.jl: full identities, strict parsing, collision " *
        "controls pass")
