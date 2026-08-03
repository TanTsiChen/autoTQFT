#!/usr/bin/env julia

import JSON
import SHA
include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "BasedRingCanonicalSAT.jl"))
include(joinpath(@__DIR__, "src", "BasedRingCanonicalLRAT.jl"))
include(joinpath(@__DIR__, "src", "BasedRingCanonicalIntegration.jl"))
using .CanonicalIdentity
using .BasedRingCanonicalSAT
using .BasedRingCanonicalLRAT
using .BasedRingCanonicalIntegration

length(ARGS) == 2 || error(
    "usage: based_ring_canonical_lrat_replay.jl CERTIFICATE BLOB_DIRECTORY")

const CERTIFICATE_SCHEMA =
    "based-ring-canonicalization-certificate@proposal-v2"
const CERTIFICATE_AUTHORITY =
    "proposal_only_no_identity_or_product_authority"
const CERTIFICATE_CANONICALIZER = "autotqft-exact-json@v1"
const CERTIFICATE_DIGEST_ALGORITHM = "sha256"
const RULESET = "unit-duality-layout-lexmin@v1"
const CHALLENGE_ENCODING = "shared-relabeling-bit-circuit@proposal-v1"
const PROOF_EVIDENCE_PROFILE =
    "standard-lrat-rup-independent-replay@proposal-v1"
const PROOF_FORMAT = "lrat-ascii-rup-only@v1"

function exact_keys(value, expected, message)
    value isa AbstractDict && Set(String.(keys(value))) == Set(expected) ||
        error(message)
    value
end

sha256_bytes(raw) = bytes2hex(SHA.sha256(raw))
sha256_document(document) =
    sha256_bytes(CanonicalIdentity.canonical_bytes(document))

const ADMISSION_REQUIREMENT = Dict{String,Any}(
    "minimum_assurance_level" => 3,
    "profile" => "independent-python-julia-lrat-replay@proposal-v1",
    "python_full_reconstruction_and_replay_required" => true,
    "julia_full_reconstruction_and_replay_required" => true,
    "third_party_reference_replay_required" => true,
)

const CLAIM_BOUNDARIES = Dict{String,Any}(
    "identity_semantics_changed" => false,
    "sat_solver_return_is_authority" => false,
    "proof_producer_is_authority" => false,
    "reference_checker_alone_is_authority" => false,
    "based_ring_identity_merges_categorical_refinements" => false,
    "product_authority" => false,
    "resource_exhaustion_is_refutation" => false,
)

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
    "proof_evidence_profile",
    "admission_requirement",
    "source_presentation",
    "source_presentation_sha256",
    "canonical_payload",
    "canonical_payload_sha256",
    "primary_target_to_source_labels",
    "complete_minimizer_target_to_source_labels",
    "statements",
    "claim_boundaries",
], "proposal-v2 canonicalization certificate has the wrong fields")
certificate["schema"] == CERTIFICATE_SCHEMA ||
    error("unsupported proposal-v2 certificate schema")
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
certificate["proof_evidence_profile"] == PROOF_EVIDENCE_PROFILE ||
    error("canonicalization proof-evidence profile changed")
certificate["admission_requirement"] == ADMISSION_REQUIREMENT ||
    error("canonicalization admission requirement changed")
certificate["claim_boundaries"] == CLAIM_BOUNDARIES ||
    error("canonicalization claim boundary changed")

source = exact_keys(
    certificate["source_presentation"],
    ["labels", "unit", "N"],
    "source presentation has the wrong fields")
certificate["source_presentation_sha256"] == sha256_document(source) ||
    error("source-presentation digest does not match exact content")
labels = String.(source["labels"])
problem = prepare_problem(labels, String(source["unit"]), source["N"])
label_index = Dict(label => index for (index, label) in enumerate(labels))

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

primary = decode_mapping(certificate["primary_target_to_source_labels"])
listed = certificate["complete_minimizer_target_to_source_labels"]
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

lex_clauses = compact_strictly_smaller_clauses(problem, candidate)
minimizer_clauses = compact_minimizer_completeness_clauses(
    problem, candidate, minimizers)
lex_variable_count = compact_strictly_smaller_num_vars(problem, candidate)
minimizer_variable_count = compact_minimizer_completeness_num_vars(
    problem, candidate)
lex_cnf = dimacs_bytes(lex_clauses, lex_variable_count)
minimizer_cnf = dimacs_bytes(minimizer_clauses, minimizer_variable_count)

blob_directory = ARGS[2]
lex_cnf_path = joinpath(blob_directory, "lex-minimality.cnf")
minimizer_cnf_path = joinpath(
    blob_directory, "minimizer-completeness.cnf")
read(lex_cnf_path) == lex_cnf ||
    error("lex-minimality CNF differs from independent reconstruction")
read(minimizer_cnf_path) == minimizer_cnf ||
    error("minimizer-completeness CNF differs from independent reconstruction")

lex_replay = check_lrat_rup(
    lex_clauses,
    lex_variable_count,
    joinpath(blob_directory, "lex-minimality.lrat"),
)
minimizer_replay = check_lrat_rup(
    minimizer_clauses,
    minimizer_variable_count,
    joinpath(blob_directory, "minimizer-completeness.lrat"),
)

function cnf_binding(name, raw, clause_count, variable_count)
    Dict{String,Any}(
        "name" => name,
        "format" => "dimacs-cnf-text@v1",
        "sha256" => sha256_bytes(raw),
        "byte_count" => length(raw),
        "item_count" => clause_count,
        "variable_count" => variable_count,
    )
end

function proof_binding(name, replay)
    Dict{String,Any}(
        "name" => name,
        "format" => PROOF_FORMAT,
        "sha256" => replay["sha256"],
        "byte_count" => replay["byte_count"],
        "item_count" => replay["line_count"],
        "addition_count" => replay["addition_count"],
        "deletion_line_count" => replay["deletion_line_count"],
        "deleted_clause_count" => replay["deleted_clause_count"],
        "final_clause_id" => replay["final_clause_id"],
    )
end

expected_statements = Dict{String,Any}(
    "strictly_smaller_relabeling_does_not_exist" => Dict{String,Any}(
        "cnf" => cnf_binding(
            "lex-minimality.cnf", lex_cnf, length(lex_clauses),
            lex_variable_count),
        "proof" => proof_binding("lex-minimality.lrat", lex_replay),
    ),
    "unlisted_minimizer_does_not_exist" => Dict{String,Any}(
        "cnf" => cnf_binding(
            "minimizer-completeness.cnf", minimizer_cnf,
            length(minimizer_clauses), minimizer_variable_count),
        "proof" => proof_binding(
            "minimizer-completeness.lrat", minimizer_replay),
    ),
)
CanonicalIdentity.canonical_bytes(certificate["statements"]) ==
    CanonicalIdentity.canonical_bytes(expected_statements) ||
    error("proposal-v2 statement/blob binding is stale")

normalized_context = BasedRingCanonicalIntegration.normalized_context(
    problem, candidate, minimizers;
    canonical_payload = payload)

println(JSON.json(Dict(
    "schema" =>
        "based-ring-canonicalization-certificate-replay@proposal-v2",
    "certificate_replayed" => true,
    "canonical_payload_sha256" =>
        certificate["canonical_payload_sha256"],
    "lex_minimality_lrat_replayed" => true,
    "minimizer_completeness_lrat_replayed" => true,
    "automorphism_order" => length(minimizers),
    "legacy_primary_selector" => normalized_context["selector"],
    "legacy_primary_target_to_source_labels" =>
        normalized_context["canonical_to_source_labels"],
    "automorphism_representation" =>
        normalized_context["automorphism_representation"],
    "canonical_label_image_permutations" =>
        normalized_context["canonical_label_image_permutations"],
    "assurance_level_3_route_still_requires_reference_replay" => true,
)))
