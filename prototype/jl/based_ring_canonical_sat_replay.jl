#!/usr/bin/env julia

import JSON
import SHA
include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "BasedRingCanonicalSAT.jl"))
using .CanonicalIdentity
using .BasedRingCanonicalSAT

length(ARGS) == 2 || error(
    "usage: based_ring_canonical_sat_replay.jl CERTIFICATE BLOB_DIRECTORY")

const CERTIFICATE_SCHEMA =
    "based-ring-canonicalization-certificate@proposal-v1"
const CERTIFICATE_AUTHORITY =
    "proposal_only_no_identity_or_product_authority"
const CERTIFICATE_CANONICALIZER = "autotqft-exact-json@v1"
const CERTIFICATE_DIGEST_ALGORITHM = "sha256"
const RULESET = "unit-duality-layout-lexmin@v1"
const CHALLENGE_ENCODING = "shared-relabeling-bit-circuit@proposal-v1"

function exact_keys(value, expected, message)
    value isa AbstractDict && Set(String.(keys(value))) == Set(expected) ||
        error(message)
    value
end

sha256_bytes(raw) = bytes2hex(SHA.sha256(raw))
sha256_document(document) =
    sha256_bytes(CanonicalIdentity.canonical_bytes(document))

certificate_raw = read(ARGS[1])
certificate_text = String(copy(certificate_raw))
isvalid(certificate_text) || error("certificate is not valid UTF-8")
certificate = CanonicalIdentity.loads_exact_json(certificate_text)
certificate_raw == CanonicalIdentity.canonical_bytes(certificate) ||
    error("certificate is not canonical exact JSON bytes")
exact_keys(certificate, [
    "schema",
    "authority",
    "canonicalizer",
    "digest_algorithm",
    "canonicalization_ruleset",
    "challenge_encoding",
    "source_presentation",
    "source_presentation_sha256",
    "canonical_payload",
    "canonical_payload_sha256",
    "primary_target_to_source_labels",
    "complete_minimizer_target_to_source_labels",
    "statements",
    "claim_boundaries",
], "canonicalization certificate has the wrong fields")
certificate["schema"] == CERTIFICATE_SCHEMA ||
    error("unsupported canonicalization certificate schema")
certificate["authority"] == CERTIFICATE_AUTHORITY ||
    error("canonicalization certificate authority escalated")
certificate["canonicalizer"] == CERTIFICATE_CANONICALIZER ||
    error("canonicalization certificate canonicalizer changed")
certificate["digest_algorithm"] == CERTIFICATE_DIGEST_ALGORITHM ||
    error("canonicalization certificate digest algorithm changed")
certificate["canonicalization_ruleset"] == RULESET ||
    error("canonicalization ruleset changed")
certificate["challenge_encoding"] == CHALLENGE_ENCODING ||
    error("canonicalization challenge encoding changed")
certificate["claim_boundaries"] == Dict{String,Any}(
    "identity_semantics_changed" => false,
    "sat_solver_return_is_authority" => false,
    "product_authority" => false,
    "resource_exhaustion_is_refutation" => false,
) || error("canonicalization claim boundary changed")

source = exact_keys(
    certificate["source_presentation"],
    ["labels", "unit", "N"],
    "source presentation has the wrong fields")
certificate["source_presentation_sha256"] == sha256_document(source) ||
    error("source-presentation digest does not match exact content")
labels = String.(source["labels"])
problem = prepare_problem(labels, String(source["unit"]), source["N"])
label_index = Dict(
    label => index for (index, label) in enumerate(labels))

function decode_mapping(raw)
    raw isa AbstractVector && length(raw) == length(labels) &&
        all(label isa AbstractString && String(label) in keys(label_index)
            for label in raw) ||
        error("invalid target-to-source label witness")
    mapping = Int[label_index[String(label)] for label in raw]
    admissible(problem, mapping) ||
        error("target-to-source label witness is inadmissible")
    mapping
end

primary = decode_mapping(
    certificate["primary_target_to_source_labels"])
listed = certificate[
    "complete_minimizer_target_to_source_labels"]
listed isa AbstractVector ||
    error("complete minimizer witness list is not an array")
minimizers = [decode_mapping(mapping) for mapping in listed]
minimizer_tuples = Tuple.(minimizers)
minimizer_tuples == sort(unique(minimizer_tuples)) ||
    error("complete minimizer witness list is not canonical")

payload = certificate["canonical_payload"]
payload isa AbstractDict || error("canonical payload is not an object")
certificate["canonical_payload_sha256"] == sha256_document(payload) ||
    error("canonical-payload digest does not match exact content")
candidate = payload["canonical_cell_vector"]
expected_payload = canonical_payload(
    problem, candidate, primary, minimizers)
CanonicalIdentity.canonical_bytes(payload) ==
    CanonicalIdentity.canonical_bytes(expected_payload) ||
    error("canonical payload differs from its exact witnesses")

blob_names = [
    "lex-minimality.cnf",
    "lex-minimality.drup",
    "minimizer-completeness.cnf",
    "minimizer-completeness.drup",
]
blobs = Dict(
    name => read(joinpath(ARGS[2], name)) for name in blob_names)

lex_clauses = compact_strictly_smaller_clauses(problem, candidate)
minimizer_clauses = compact_minimizer_completeness_clauses(
    problem, candidate, minimizers)
lex_variable_count = compact_strictly_smaller_num_vars(
    problem, candidate)
minimizer_variable_count = compact_minimizer_completeness_num_vars(
    problem, candidate)
lex_cnf = dimacs_bytes(lex_clauses, lex_variable_count)
minimizer_cnf = dimacs_bytes(
    minimizer_clauses, minimizer_variable_count)
blobs["lex-minimality.cnf"] == lex_cnf ||
    error("lex-minimality CNF differs from independent reconstruction")
blobs["minimizer-completeness.cnf"] == minimizer_cnf ||
    error("minimizer-completeness CNF differs from independent reconstruction")

function proof_lines(raw)
    raw isa AbstractVector{UInt8} && !isempty(raw) &&
        last(raw) == UInt8('\n') && all(byte <= 0x7f for byte in raw) ||
        error("DRUP blob must be nonempty newline-terminated ASCII bytes")
    lines = split(String(copy(raw)), '\n'; keepempty = true)
    pop!(lines) == "" || error("DRUP blob lacks one final newline")
    all(!isempty(line) for line in lines) ||
        error("DRUP blob contains an empty physical line")
    String.(lines)
end

lex_proof = proof_lines(blobs["lex-minimality.drup"])
minimizer_proof = proof_lines(blobs["minimizer-completeness.drup"])

function blob_binding(
        name, format, raw, item_count;
        variable_count = nothing)
    binding = Dict{String,Any}(
        "name" => name,
        "format" => format,
        "sha256" => sha256_bytes(raw),
        "byte_count" => length(raw),
        "item_count" => item_count,
    )
    variable_count === nothing ||
        (binding["variable_count"] = variable_count)
    binding
end

expected_statements = Dict{String,Any}(
    "strictly_smaller_relabeling_does_not_exist" => Dict{String,Any}(
        "cnf" => blob_binding(
            "lex-minimality.cnf",
            "dimacs-cnf-text@v1",
            lex_cnf,
            length(lex_clauses);
            variable_count = lex_variable_count),
        "proof" => blob_binding(
            "lex-minimality.drup",
            "drup-text-rup-only@v1",
            blobs["lex-minimality.drup"],
            length(lex_proof)),
    ),
    "unlisted_minimizer_does_not_exist" => Dict{String,Any}(
        "cnf" => blob_binding(
            "minimizer-completeness.cnf",
            "dimacs-cnf-text@v1",
            minimizer_cnf,
            length(minimizer_clauses);
            variable_count = minimizer_variable_count),
        "proof" => blob_binding(
            "minimizer-completeness.drup",
            "drup-text-rup-only@v1",
            blobs["minimizer-completeness.drup"],
            length(minimizer_proof)),
    ),
)
CanonicalIdentity.canonical_bytes(certificate["statements"]) ==
    CanonicalIdentity.canonical_bytes(expected_statements) ||
    error("canonicalization statement/blob binding is stale")
check_drup_naive(lex_clauses, lex_proof)
check_drup(lex_clauses, lex_proof)
check_drup_naive(minimizer_clauses, minimizer_proof)
check_drup(minimizer_clauses, minimizer_proof)

println(JSON.json(Dict(
    "schema" =>
        "based-ring-canonicalization-certificate-replay@proposal-v1",
    "certificate_replayed" => true,
    "canonical_payload_sha256" =>
        certificate["canonical_payload_sha256"],
    "lex_minimality_drup_replayed" => true,
    "minimizer_completeness_drup_replayed" => true,
    "automorphism_order" => length(minimizers),
)))
