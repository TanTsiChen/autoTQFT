"""Candidate ADR-0045 exact-negative vertical for one theorem obstruction.

This module deliberately implements only the following normalized proposition:

    no braided fusion category over the complex numbers has the supplied
    complete labelled fusion tensor as its Grothendieck multiplication.

The admitted proof route is a noncommutativity witness in that complete exact
tensor.  EGNO Remark 4.14.9 supplies the registered fact that a braided tensor
category has commutative Grothendieck ring.  The local checker, rather than the
source assertion or the citation alone, expands both products in the simple
class basis and derives ``N_ab^c = N_ba^c`` coefficient by coefficient.

The documents built here are candidates.  They are validation-derived and
content addressed, but they grant no released source authentication,
record-disposition, source-correctness, external-error, Atlas, admission,
writer, or product authority.  In particular, the AnyonWiki applicability
edge below is item-level OPEN evidence only.  It cannot select or carry any
ADR-0031 record disposition and it cannot enter source-blind generation.
"""

import hashlib
import os
import platform
import re
import sys

import jsonschema

import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import source_universe as SOURCE


PROPOSITION_SCHEMA = "normalized-exact-negative-proposition@v1-candidate"
PRIMARY_PROOF_SCHEMA = "exact-negative-theorem-obstruction-proof@v1-candidate"
INDEPENDENT_REPLAY_SCHEMA = "exact-negative-independent-replay@v1-candidate"
CERTIFICATE_SCHEMA = (
    "validation-derived-exact-negative-certificate@v1-candidate")
V1_APPLICABILITY_SCHEMA = (
    "external-record-assertion-certificate-applicability@v1-candidate")
APPLICABILITY_SCHEMA = (
    "external-record-assertion-certificate-applicability@v2-candidate")

PROPOSITION_AUTHORITY = (
    "normalized_candidate_proposition_only_no_truth_no_source_correctness_"
    "no_external_error_no_admission_no_writer_no_product")
CERTIFICATE_AUTHORITY = (
    "validation_derived_candidate_exact_negative_evidence_no_released_"
    "certificate_no_source_correctness_no_external_error_no_admission_no_"
    "writer_no_product")
V1_APPLICABILITY_AUTHORITY = (
    "candidate_source_item_applicability_only_record_disposition_unresolved_"
    "no_source_correctness_no_external_error_no_admission_no_writer_no_"
    "product")
APPLICABILITY_AUTHORITY = (
    "candidate_source_item_applicability_only_open_item_support_no_source_"
    "correctness_no_external_error_no_admission_no_writer_no_product")

ROUTE_PROFILE = (
    "braided-grothendieck-ring-noncommutativity-obstruction@v1-candidate")
STRUCTURE_PROFILE = "braided-fusion-category@v1"
COEFFICIENT_FIELD = "complex-numbers@v1"
THEOREM_REFERENCE_ID = (
    "EGNO_braided_implies_commutative_grothendieck_ring@"
    "tensor_categories_2015_remark_4_14_9")
PRIMARY_IMPLEMENTATION_PROFILE = (
    "python-complete-tensor-first-asymmetry@v1-candidate")
INDEPENDENT_IMPLEMENTATION_PROFILE = (
    "python-product-vector-asymmetry-reconstruction@v1-candidate")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_SCHEMA_PATHS = {
    PROPOSITION_SCHEMA: os.path.join(
        _HERE, "schemas",
        "normalized_exact_negative_proposition_v1_candidate.schema.json"),
    CERTIFICATE_SCHEMA: os.path.join(
        _HERE, "schemas",
        "validation_derived_exact_negative_certificate_v1_candidate.schema.json"),
    V1_APPLICABILITY_SCHEMA: os.path.join(
        _HERE, "schemas",
        "external_record_assertion_certificate_applicability_v1_candidate.schema.json"),
    APPLICABILITY_SCHEMA: os.path.join(
        _HERE, "schemas",
        "external_record_assertion_certificate_applicability_v2_candidate.schema.json"),
}

_PROPOSITION_PROTOCOL = "autotqft-normalized-exact-negative-proposition@v1"
_SUBJECT_PROTOCOL = "autotqft-complete-labelled-fusion-tensor-subject@v1"
_PRIMARY_PROOF_PROTOCOL = "autotqft-exact-negative-primary-proof@v1"
_INDEPENDENT_REPLAY_PROTOCOL = "autotqft-exact-negative-independent-replay@v1"
_CERTIFICATE_PROTOCOL = "autotqft-validation-derived-exact-negative-certificate@v1"
_V1_APPLICABILITY_PROTOCOL = "autotqft-external-negative-applicability@v1"
_APPLICABILITY_PROTOCOL = "autotqft-external-negative-applicability@v2"
_COMPONENT_PROTOCOL = "autotqft-exact-negative-component@v1"
_INPUT_ARTIFACT_PROTOCOL = "autotqft-exact-negative-input-artifact@v1"

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_REFERENCE_PATH = os.path.join(
    _HERE, "external_exact_negative_scientific_reference_v1_candidate.json")
_SHARED_DEPENDENCY_PATHS = (
    ("canonicalizer_source", os.path.join(_HERE, "canonical_identity.py")),
    ("runtime_requirements", os.path.join(_REPO, "requirements.txt")),
    ("scientific_reference_binding", _REFERENCE_PATH),
)
_FALSE_BOUNDARIES = {
    "released_source_authentication_authority": False,
    "released_source_inventory_completeness_authority": False,
    "released_exact_negative_certificate_authority": False,
    "native_profile_reproduction_authority": False,
    "source_correctness_authority": False,
    "external_error_authority": False,
    "exact_category_mapping_authority": False,
    "atlas_claim_authority": False,
    "admission_authority": False,
    "writer_authority": False,
    "product_authority": False,
}


class ExactNegativeRejected(ValueError):
    """An exact-negative candidate is malformed or changes its proposition."""


class ExactNegativeUnresolved(RuntimeError):
    """The selected exact route does not prove the normalized proposition."""


class ExactNegativeOperationalUnavailable(RuntimeError):
    """An independent replay could not execute; no evidence verdict follows."""


def _copy(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _digest(protocol, payload):
    return hashlib.sha256(CI.canonical_bytes([protocol, payload])).hexdigest()


def _identifier(prefix, protocol, body):
    return prefix + _digest(protocol, body)


def _load_schema(schema_name):
    with open(_SCHEMA_PATHS[schema_name], encoding="utf-8") as stream:
        return CI.loads_exact_json(stream.read())


def _schema_validate(document, schema_name, label):
    try:
        CI.canonical_bytes(document)
        jsonschema.Draft202012Validator(
            _load_schema(schema_name)).validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise ExactNegativeRejected(label + " failed its structural contract") \
            from exc


def _portable_repo_path(value, label):
    if (
            not isinstance(value, str) or not value or value.startswith("/") or
            "\\" in value or
            any(part in {"", ".", ".."} for part in value.split("/"))):
        raise ExactNegativeRejected(label + " is not a portable repo path")
    return value


def _repo_file_reference(path):
    relative = os.path.relpath(path, _REPO).replace(os.sep, "/")
    _portable_repo_path(relative, "repo file reference")
    direct = os.path.abspath(os.path.join(_REPO, relative))
    resolved = os.path.realpath(direct)
    if (
            os.path.commonpath([os.path.realpath(_REPO), resolved]) !=
                os.path.realpath(_REPO) or
            direct != resolved or not os.path.isfile(resolved)):
        raise ExactNegativeRejected(
            "repo file reference is absent, symlinked, or escapes the repo")
    raw = open(resolved, "rb").read()
    return {
        "repo_relative_path": relative,
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _resolve_repo_file(reference, label):
    if not isinstance(reference, dict) or set(reference) != {
            "repo_relative_path", "byte_count", "sha256"}:
        raise ExactNegativeRejected(label + " content reference shape changed")
    relative = _portable_repo_path(
        reference["repo_relative_path"], label + " path")
    if (
            isinstance(reference["byte_count"], bool) or
            not isinstance(reference["byte_count"], int) or
            reference["byte_count"] < 1 or
            not isinstance(reference["sha256"], str) or
            _SHA256.fullmatch(reference["sha256"]) is None):
        raise ExactNegativeRejected(label + " content metadata is invalid")
    direct = os.path.abspath(os.path.join(_REPO, relative))
    resolved = os.path.realpath(direct)
    if (
            os.path.commonpath([os.path.realpath(_REPO), resolved]) !=
                os.path.realpath(_REPO) or
            direct != resolved or not os.path.isfile(resolved)):
        raise ExactNegativeRejected(
            label + " content path is absent, symlinked, or escapes the repo")
    raw = open(resolved, "rb").read()
    if (
            len(raw) != reference["byte_count"] or
            hashlib.sha256(raw).hexdigest() != reference["sha256"]):
        raise ExactNegativeRejected(label + " content bytes changed")
    return raw


def _runtime_descriptor():
    return {
        "runtime_profile": "python-exact-json-runtime@v1-candidate",
        "python_implementation": platform.python_implementation(),
        "python_version": [
            sys.version_info.major, sys.version_info.minor, sys.version_info.micro,
        ],
        "cache_tag": sys.implementation.cache_tag,
    }


def _shared_dependencies():
    return [
        {"role": role, "content": _repo_file_reference(path)}
        for role, path in _SHARED_DEPENDENCY_PATHS
    ]


def _component_reference(path, profile):
    content = _repo_file_reference(path)
    body = {
        "component_profile": profile,
        "content": content,
        "shared_dependencies": _shared_dependencies(),
        "runtime": _runtime_descriptor(),
    }
    return {
        "component_id": _identifier(
            "exact-negative-component-sha256-", _COMPONENT_PROTOCOL, body),
        **body,
    }


def _validate_component(reference):
    required = {
        "component_id", "component_profile", "content",
        "shared_dependencies", "runtime",
    }
    if not isinstance(reference, dict) or set(reference) != required:
        raise ExactNegativeRejected("exact-negative component shape changed")
    if (
            not isinstance(reference["component_profile"], str) or
            not reference["component_profile"]):
        raise ExactNegativeRejected("exact-negative component profile is invalid")
    _resolve_repo_file(reference["content"], "exact-negative component")
    dependencies = reference["shared_dependencies"]
    if (
            not isinstance(dependencies, list) or
            dependencies != _shared_dependencies() or
            [row.get("role") for row in dependencies] != [
                role for role, _path in _SHARED_DEPENDENCY_PATHS]):
        raise ExactNegativeRejected(
            "exact-negative shared dependency closure changed")
    for dependency in dependencies:
        if not isinstance(dependency, dict) or set(dependency) != {
                "role", "content"}:
            raise ExactNegativeRejected(
                "exact-negative shared dependency shape changed")
        _resolve_repo_file(
            dependency["content"],
            "exact-negative dependency " + dependency["role"])
    if reference["runtime"] != _runtime_descriptor():
        raise ExactNegativeRejected(
            "exact-negative runtime dependency does not match this replay")
    body = {key: reference[key] for key in required - {"component_id"}}
    if reference["component_id"] != _identifier(
            "exact-negative-component-sha256-", _COMPONENT_PROTOCOL, body):
        raise ExactNegativeRejected("exact-negative component identity is stale")
    return reference


def _reference_binding():
    raw = _resolve_repo_file(
        _repo_file_reference(_REFERENCE_PATH), "scientific reference binding")
    try:
        value = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExactNegativeRejected(
            "scientific reference binding is not exact JSON") from exc
    expected = {
        "schema": "exact-negative-scientific-reference-binding@v1-candidate",
        "authority": (
            "bibliographic_dependency_only_local_checker_must_establish_the_"
            "instantiated_contradiction"),
        "reference_id": THEOREM_REFERENCE_ID,
        "source": {
            "authors": [
                "Pavel Etingof", "Shlomo Gelaki", "Dmitri Nikshych",
                "Victor Ostrik",
            ],
            "title": "Tensor Categories",
            "series": "Mathematical Surveys and Monographs",
            "volume": 205,
            "publisher": "American Mathematical Society",
            "publication_year": 2015,
            "isbn": "978-1-4704-2024-6",
            "doi": "10.1090/surv/205",
            "mr_number": "MR3242743",
            "publisher_url": "https://bookstore.ams.org/surv-205",
        },
        "pin": {
            "artifact_kind": "author-final-version",
            "public_url": "https://math.mit.edu/~etingof/egnobookfinal.pdf",
            "byte_count": 3067397,
            "sha256": (
                "a40d076197b666d8b3b231ac59748a95f9b311d49ce57f4024c0da8308796db3"),
        },
        "locator": {
            "numbered_result": "Remark 4.14.9",
            "section": "4.14 The adjoint subcategory and universal grading",
            "printed_page": 85,
        },
        "role": {
            "registered_fact": (
                "a_braided_tensor_category_has_commutative_grothendieck_ring"),
            "instantiated_scope": "complex_braided_fusion_category",
            "local_obligation": (
                "expand_products_in_the_simple_class_basis_and_check_N_ab_to_"
                "c_equals_N_ba_to_c_for_every_a_b_c"),
        },
    }
    if value != expected:
        raise ExactNegativeRejected(
            "scientific reference source, pin, locator, or role changed")
    return value


def _tensor_data(fusion_tensor):
    if not isinstance(fusion_tensor, dict) or set(fusion_tensor) != {
            "labels", "unit", "coefficients", "zero_coefficients_implicit"}:
        raise ExactNegativeRejected("fusion tensor shape changed")
    labels = fusion_tensor["labels"]
    if (
            not isinstance(labels, list) or not labels or
            len(labels) != len(set(labels)) or
            any(not isinstance(label, str) or not label for label in labels) or
            fusion_tensor["unit"] not in labels or
            fusion_tensor["zero_coefficients_implicit"] is not True):
        raise ExactNegativeRejected("fusion tensor label or zero semantics changed")
    order = {label: index for index, label in enumerate(labels)}
    coefficients = {}
    coordinate_order = []
    for row in fusion_tensor["coefficients"]:
        if (
                not isinstance(row, list) or len(row) != 4 or
                any(label not in order for label in row[:3]) or
                isinstance(row[3], bool) or not isinstance(row[3], int) or
                row[3] <= 0):
            raise ExactNegativeRejected("fusion coefficient is invalid")
        key = tuple(row[:3])
        if key in coefficients:
            raise ExactNegativeRejected("fusion tensor repeats a coordinate")
        coefficients[key] = row[3]
        coordinate_order.append(tuple(order[value] for value in key))
    if coordinate_order != sorted(coordinate_order):
        raise ExactNegativeRejected("fusion tensor coordinates are not ordered")
    return labels, coefficients


def _first_asymmetry(fusion_tensor):
    labels, coefficients = _tensor_data(fusion_tensor)
    for a in labels:
        for b in labels:
            for c in labels:
                left = coefficients.get((a, b, c), 0)
                right = coefficients.get((b, a, c), 0)
                if left != right:
                    return {
                        "a": a, "b": b, "c": c,
                        "n_ab_to_c": left,
                        "n_ba_to_c": right,
                    }
    return None


# scientific-ref: EGNO_braided_implies_commutative_grothendieck_ring@tensor_categories_2015_remark_4_14_9
def _k0_commutativity_derivation(fusion_tensor):
    """Instantiate K0 commutativity in the simple-class basis exactly.

    In a fusion category the simple classes form a Z-basis.  Therefore the
    registered equality ``[a][b] = [b][a]`` is equivalent, coefficient by
    coefficient, to ``N_ab^c = N_ba^c`` for every simple ``c``.  This checker
    evaluates every one of those finite equations; it does not infer the
    contradiction from the source F token or from a solver outcome.
    """
    labels, coefficients = _tensor_data(fusion_tensor)
    first_violation = None
    checked = 0
    for a in labels:
        for b in labels:
            for c in labels:
                checked += 1
                left = coefficients.get((a, b, c), 0)
                right = coefficients.get((b, a, c), 0)
                if first_violation is None and left != right:
                    first_violation = {
                        "a": a,
                        "b": b,
                        "c": c,
                        "n_ab_to_c": left,
                        "n_ba_to_c": right,
                    }
    return {
        "registered_premise": (
            "braided_tensor_category_implies_commutative_grothendieck_ring"),
        "basis_rule": (
            "simple_object_classes_are_a_Z_basis_so_equal_products_have_"
            "equal_coefficients"),
        "derived_universal_equation": "N_ab_to_c_equals_N_ba_to_c",
        "checked_coordinate_count": checked,
        "first_violated_equation": first_violation,
        "all_required_equalities_hold": first_violation is None,
    }


def _subject_id(fusion_tensor):
    _tensor_data(fusion_tensor)
    return _identifier(
        "complete-fusion-tensor-subject-sha256-", _SUBJECT_PROTOCOL,
        fusion_tensor)


def _exact_invariant(document):
    value = _copy(document)
    try:
        SOURCE.validate_exact_reference_invariants(value)
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ExactNegativeRejected(
            "exact source-derived invariant profile is invalid") from exc
    invariants = value["body"]["invariants"]
    if "fusion_tensor" not in invariants:
        raise ExactNegativeUnresolved(
            "the exact invariant profile has no complete fusion tensor")
    provenance = {
        row["field"]: row["basis"]
        for row in invariants["field_provenance"]
    }
    if provenance.get("fusion_tensor") != "SOURCE_EXACT_FIELD":
        raise ExactNegativeUnresolved(
            "the fusion tensor is not authenticated as an exact source field")
    _tensor_data(invariants["fusion_tensor"])
    return value


def build_braided_nonexistence_proposition(exact_invariant_profile):
    """Normalize one complete exact N tensor; source occurrence is not identity."""
    invariant = _exact_invariant(exact_invariant_profile)
    fusion_tensor = _copy(invariant["body"]["invariants"]["fusion_tensor"])
    body = {
        "authority": PROPOSITION_AUTHORITY,
        "logical_polarity": "NEGATIVE",
        "logical_form": (
            "NO_BRAIDED_FUSION_CATEGORY_WITH_GROTHENDIECK_FUSION_TENSOR"),
        "subject": {
            "subject_profile": "complete-labelled-fusion-tensor@v1",
            "subject_id": _subject_id(fusion_tensor),
            "fusion_tensor": fusion_tensor,
        },
        "target": {
            "structure_profile": STRUCTURE_PROFILE,
            "coefficient_field": COEFFICIENT_FIELD,
            "equivalence_scope": "existence-independent-of-presentation@v1",
        },
        "quantifiers": {
            "category_domain": (
                "all_complex_braided_fusion_categories_with_exact_subject_"
                "grothendieck_tensor"),
            "finite_search_bound": None,
            "operational_bound": None,
            "complete_tensor_domain_required": True,
        },
        "source_independent_identity": True,
        "claim_boundaries": _copy(_FALSE_BOUNDARIES),
    }
    document = {
        "schema": PROPOSITION_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "proposition_id": _identifier(
            "normalized-exact-negative-proposition-sha256-",
            _PROPOSITION_PROTOCOL, body),
        "body": body,
    }
    return validate_proposition(document)


def validate_proposition(document):
    value = _copy(document)
    _schema_validate(value, PROPOSITION_SCHEMA, "normalized proposition")
    body = value["body"]
    if (
            body["authority"] != PROPOSITION_AUTHORITY or
            body["logical_polarity"] != "NEGATIVE" or
            body["logical_form"] != (
                "NO_BRAIDED_FUSION_CATEGORY_WITH_GROTHENDIECK_FUSION_TENSOR") or
            body["target"] != {
                "structure_profile": STRUCTURE_PROFILE,
                "coefficient_field": COEFFICIENT_FIELD,
                "equivalence_scope": "existence-independent-of-presentation@v1",
            } or
            body["quantifiers"] != {
                "category_domain": (
                    "all_complex_braided_fusion_categories_with_exact_subject_"
                    "grothendieck_tensor"),
                "finite_search_bound": None,
                "operational_bound": None,
                "complete_tensor_domain_required": True,
            } or
            body["source_independent_identity"] is not True or
            body["claim_boundaries"] != _FALSE_BOUNDARIES):
        raise ExactNegativeRejected("normalized proposition semantics changed")
    tensor = body["subject"]["fusion_tensor"]
    if (
            body["subject"]["subject_profile"] !=
                "complete-labelled-fusion-tensor@v1" or
            body["subject"]["subject_id"] != _subject_id(tensor)):
        raise ExactNegativeRejected("normalized proposition subject is stale")
    expected = _identifier(
        "normalized-exact-negative-proposition-sha256-",
        _PROPOSITION_PROTOCOL, body)
    if value["proposition_id"] != expected:
        raise ExactNegativeRejected("normalized proposition identity is stale")
    return value


def build_primary_theorem_obstruction(proposition):
    """Prove the selected proposition by one exact noncommutativity witness."""
    proposition = validate_proposition(proposition)
    derivation = _k0_commutativity_derivation(
        proposition["body"]["subject"]["fusion_tensor"])
    witness = derivation["first_violated_equation"]
    if witness is None:
        raise ExactNegativeUnresolved(
            "the complete tensor is commutative; this theorem route is inapplicable")
    body = {
        "authority": (
            "candidate_exact_primary_proof_no_released_certificate_authority"),
        "proposition_id": proposition["proposition_id"],
        "route_profile": ROUTE_PROFILE,
        "theorem": {
            "reference_id": THEOREM_REFERENCE_ID,
            "reference_binding": _reference_binding(),
            "reference_artifact": _repo_file_reference(_REFERENCE_PATH),
            "locator": "Remark 4.14.9",
            "registered_role": (
                "braided_tensor_category_implies_commutative_"
                "grothendieck_ring"),
        },
        "hypothesis_checks": {
            "complete_exact_labelled_fusion_tensor": True,
            "zero_coefficients_interpreted_exactly": True,
            "target_structure_contains_a_braiding": True,
            "target_coefficient_field_matches": True,
            "finite_or_operational_search_used": False,
        },
        "local_k0_derivation": derivation,
        "noncommutativity_witness": witness,
        "arithmetic": "EXACT_NONNEGATIVE_INTEGERS",
        "outcome": "EXACT_NEGATIVE_PROVED",
        "implementation": _component_reference(
            __file__, PRIMARY_IMPLEMENTATION_PROFILE),
        "claim_boundaries": _copy(_FALSE_BOUNDARIES),
    }
    proof = {
        "schema": PRIMARY_PROOF_SCHEMA,
        "proof_id": _identifier(
            "exact-negative-primary-proof-sha256-",
            _PRIMARY_PROOF_PROTOCOL, body),
        "body": body,
    }
    return validate_primary_proof(proof, proposition)


def validate_primary_proof(proof, proposition):
    proof = _copy(proof)
    proposition = validate_proposition(proposition)
    if not isinstance(proof, dict) or set(proof) != {
            "schema", "proof_id", "body"}:
        raise ExactNegativeRejected("primary theorem proof shape changed")
    body = proof["body"]
    required = {
        "authority", "proposition_id", "route_profile", "theorem",
        "hypothesis_checks", "local_k0_derivation",
        "noncommutativity_witness", "arithmetic", "outcome",
        "implementation", "claim_boundaries",
    }
    if not isinstance(body, dict) or set(body) != required:
        raise ExactNegativeRejected("primary theorem proof body changed")
    expected_derivation = _k0_commutativity_derivation(
        proposition["body"]["subject"]["fusion_tensor"])
    expected_witness = expected_derivation["first_violated_equation"]
    if expected_witness is None:
        raise ExactNegativeUnresolved(
            "the proposition has no noncommutativity obstruction")
    if (
            proof["schema"] != PRIMARY_PROOF_SCHEMA or
            body["authority"] != (
                "candidate_exact_primary_proof_no_released_certificate_authority") or
            body["proposition_id"] != proposition["proposition_id"] or
            body["route_profile"] != ROUTE_PROFILE or
            body["theorem"] != {
                "reference_id": THEOREM_REFERENCE_ID,
                "reference_binding": _reference_binding(),
                "reference_artifact": _repo_file_reference(_REFERENCE_PATH),
                "locator": "Remark 4.14.9",
                "registered_role": (
                    "braided_tensor_category_implies_commutative_"
                    "grothendieck_ring"),
            } or
            body["hypothesis_checks"] != {
                "complete_exact_labelled_fusion_tensor": True,
                "zero_coefficients_interpreted_exactly": True,
                "target_structure_contains_a_braiding": True,
                "target_coefficient_field_matches": True,
                "finite_or_operational_search_used": False,
            } or
            body["local_k0_derivation"] != expected_derivation or
            body["noncommutativity_witness"] != expected_witness or
            body["arithmetic"] != "EXACT_NONNEGATIVE_INTEGERS" or
            body["outcome"] != "EXACT_NEGATIVE_PROVED" or
            body["claim_boundaries"] != _FALSE_BOUNDARIES):
        raise ExactNegativeRejected("primary theorem proof semantics changed")
    _resolve_repo_file(
        body["theorem"]["reference_artifact"],
        "primary theorem reference artifact")
    _validate_component(body["implementation"])
    if body["implementation"] != _component_reference(
            __file__, PRIMARY_IMPLEMENTATION_PROFILE):
        raise ExactNegativeRejected(
            "primary implementation does not resolve to its exact component")
    expected_id = _identifier(
        "exact-negative-primary-proof-sha256-",
        _PRIMARY_PROOF_PROTOCOL, body)
    if proof["proof_id"] != expected_id:
        raise ExactNegativeRejected("primary theorem proof identity is stale")
    return proof


def validate_independent_replay(receipt, proposition, primary_proof):
    """Validate the receipt envelope; its mathematics is rerun independently."""
    receipt = _copy(receipt)
    proposition = validate_proposition(proposition)
    primary_proof = validate_primary_proof(primary_proof, proposition)
    if not isinstance(receipt, dict) or set(receipt) != {
            "schema", "replay_id", "body"}:
        raise ExactNegativeRejected("independent replay receipt shape changed")
    body = receipt["body"]
    required = {
        "authority", "proposition_id", "primary_proof_id",
        "route_profile", "reconstructed_subject_id",
        "local_k0_derivation", "reconstructed_noncommutativity_witness",
        "arithmetic", "outcome", "implementation",
        "primary_implementation_reused", "claim_boundaries",
    }
    if not isinstance(body, dict) or set(body) != required:
        raise ExactNegativeRejected("independent replay receipt body changed")
    if (
            receipt["schema"] != INDEPENDENT_REPLAY_SCHEMA or
            body["authority"] != (
                "candidate_independent_exact_replay_no_released_authority") or
            body["proposition_id"] != proposition["proposition_id"] or
            body["primary_proof_id"] != primary_proof["proof_id"] or
            body["route_profile"] != ROUTE_PROFILE or
            body["reconstructed_subject_id"] !=
                proposition["body"]["subject"]["subject_id"] or
            body["local_k0_derivation"] != _k0_commutativity_derivation(
                proposition["body"]["subject"]["fusion_tensor"]) or
            body["reconstructed_noncommutativity_witness"] !=
                primary_proof["body"]["noncommutativity_witness"] or
            body["arithmetic"] != "EXACT_NONNEGATIVE_INTEGERS" or
            body["outcome"] != "EXACT_NEGATIVE_REPLAYED" or
            body["primary_implementation_reused"] is not False or
            body["claim_boundaries"] != _FALSE_BOUNDARIES):
        raise ExactNegativeRejected("independent replay receipt semantics changed")
    _validate_component(body["implementation"])
    if (
            body["implementation"] != _component_reference(
                os.path.join(_HERE, "external_exact_negative_independent.py"),
                INDEPENDENT_IMPLEMENTATION_PROFILE) or
            body["implementation"]["component_id"] ==
                primary_proof["body"]["implementation"]["component_id"]):
        raise ExactNegativeRejected(
            "independent replay aliases the primary implementation")
    expected_id = _identifier(
        "exact-negative-independent-replay-sha256-",
        _INDEPENDENT_REPLAY_PROTOCOL, body)
    if receipt["replay_id"] != expected_id:
        raise ExactNegativeRejected("independent replay identity is stale")
    return receipt


def _require_distinct_implementation_replay(
        receipt, proposition, primary_proof):
    """Execute, rather than trust, the separately implemented reconstruction."""
    try:
        import external_exact_negative_independent as independent
    except (ImportError, OSError) as exc:
        raise ExactNegativeOperationalUnavailable(
            "distinct exact-negative reconstruction is unavailable") from exc
    try:
        reconstructed = independent.replay(proposition, primary_proof)
    except (ImportError, OSError) as exc:
        raise ExactNegativeOperationalUnavailable(
            "distinct exact-negative reconstruction is unavailable") from exc
    except (TypeError, ValueError) as exc:
        raise ExactNegativeRejected(
            "distinct exact-negative reconstruction did not replay") from exc
    except Exception as exc:
        raise ExactNegativeOperationalUnavailable(
            "distinct exact-negative reconstruction failed internally") from exc
    if reconstructed != receipt:
        raise ExactNegativeRejected(
            "independent receipt differs from fresh distinct reconstruction")
    return receipt


def build_certificate(proposition, primary_proof, independent_replay):
    """Assemble the two exact paths without granting release authority."""
    proposition = validate_proposition(proposition)
    primary_proof = validate_primary_proof(primary_proof, proposition)
    independent_replay = validate_independent_replay(
        independent_replay, proposition, primary_proof)
    _require_distinct_implementation_replay(
        independent_replay, proposition, primary_proof)
    body = {
        "authority": CERTIFICATE_AUTHORITY,
        "mathematical_evidence_state": (
            "EXACT_NEGATIVE_PRIMARY_AND_DISTINCT_IMPLEMENTATION_REPLAYED_"
            "CANDIDATE"),
        "proposition": proposition,
        "proof_route": {
            "route_class": "THEOREM_OR_INVARIANT_OBSTRUCTION",
            "route_profile": ROUTE_PROFILE,
            "reference_id": THEOREM_REFERENCE_ID,
            "reference_binding": _reference_binding(),
            "reference_artifact": _repo_file_reference(_REFERENCE_PATH),
        },
        "primary_proof": primary_proof,
        "independent_replay": independent_replay,
        "operational_outcome_used_as_evidence": False,
        "claim_boundaries": _copy(_FALSE_BOUNDARIES),
    }
    document = {
        "schema": CERTIFICATE_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "certificate_id": _identifier(
            "validation-derived-exact-negative-certificate-sha256-",
            _CERTIFICATE_PROTOCOL, body),
        "body": body,
    }
    return validate_certificate(document)


def validate_certificate(document):
    value = _copy(document)
    _schema_validate(value, CERTIFICATE_SCHEMA, "exact-negative certificate")
    body = value["body"]
    proposition = validate_proposition(body["proposition"])
    primary = validate_primary_proof(body["primary_proof"], proposition)
    independent = validate_independent_replay(
        body["independent_replay"], proposition, primary)
    _require_distinct_implementation_replay(
        independent, proposition, primary)
    if (
            body["authority"] != CERTIFICATE_AUTHORITY or
            body["mathematical_evidence_state"] != (
                "EXACT_NEGATIVE_PRIMARY_AND_DISTINCT_IMPLEMENTATION_REPLAYED_"
                "CANDIDATE") or
            body["proof_route"] != {
                "route_class": "THEOREM_OR_INVARIANT_OBSTRUCTION",
                "route_profile": ROUTE_PROFILE,
                "reference_id": THEOREM_REFERENCE_ID,
                "reference_binding": _reference_binding(),
                "reference_artifact": _repo_file_reference(_REFERENCE_PATH),
            } or
            body["primary_proof"] != primary or
            body["independent_replay"] != independent or
            body["operational_outcome_used_as_evidence"] is not False or
            body["claim_boundaries"] != _FALSE_BOUNDARIES):
        raise ExactNegativeRejected("exact-negative certificate semantics changed")
    _resolve_repo_file(
        body["proof_route"]["reference_artifact"],
        "certificate theorem reference artifact")
    expected = _identifier(
        "validation-derived-exact-negative-certificate-sha256-",
        _CERTIFICATE_PROTOCOL, body)
    if value["certificate_id"] != expected:
        raise ExactNegativeRejected("exact-negative certificate identity is stale")
    return value


def _load_exact_bytes(raw, label):
    if not isinstance(raw, bytes):
        raise ExactNegativeRejected(label + " is not frozen bytes")
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExactNegativeRejected(label + " is not exact JSON") from exc


def _input_artifact_reference(role, artifact_schema, raw):
    if (
            not isinstance(role, str) or not role or
            not isinstance(artifact_schema, str) or not artifact_schema or
            not isinstance(raw, bytes)):
        raise ExactNegativeRejected("applicability input metadata is invalid")
    body = {
        "role": role,
        "artifact_schema": artifact_schema,
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    return {
        "artifact_id": _identifier(
            "exact-negative-input-artifact-sha256-",
            _INPUT_ARTIFACT_PROTOCOL, body),
        **body,
    }


def _validate_input_artifact_reference(reference):
    if not isinstance(reference, dict) or set(reference) != {
            "artifact_id", "role", "artifact_schema", "byte_count", "sha256"}:
        raise ExactNegativeRejected("applicability input reference shape changed")
    if (
            not isinstance(reference["role"], str) or not reference["role"] or
            not isinstance(reference["artifact_schema"], str) or
            not reference["artifact_schema"] or
            isinstance(reference["byte_count"], bool) or
            not isinstance(reference["byte_count"], int) or
            reference["byte_count"] < 0 or
            not isinstance(reference["sha256"], str) or
            _SHA256.fullmatch(reference["sha256"]) is None):
        raise ExactNegativeRejected("applicability input reference is invalid")
    body = {key: reference[key] for key in (
        "role", "artifact_schema", "byte_count", "sha256")}
    if reference["artifact_id"] != _identifier(
            "exact-negative-input-artifact-sha256-",
            _INPUT_ARTIFACT_PROTOCOL, body):
        raise ExactNegativeRejected("applicability input identity is stale")
    return reference


def _resolve_input_artifact(reference, artifact_bytes_by_id, label):
    _validate_input_artifact_reference(reference)
    try:
        raw = artifact_bytes_by_id[reference["artifact_id"]]
    except KeyError as exc:
        raise ExactNegativeRejected(label + " bytes are absent") from exc
    if (
            not isinstance(raw, bytes) or
            len(raw) != reference["byte_count"] or
            hashlib.sha256(raw).hexdigest() != reference["sha256"]):
        raise ExactNegativeRejected(label + " exact bytes changed")
    return raw


def _native_artifact_references(profile):
    occurrence = profile["body"]["source_occurrence"]
    rows = [
        occurrence["source_snapshot"], occurrence["source_record"],
        *profile["body"]["bindings"].values(),
    ]
    for raw_field in profile["body"]["raw_fields"]:
        rows.append(raw_field["raw_field_artifact"])
    for item in profile["body"]["items"]:
        if item["item_kind"] == "SCIENTIFIC_ASSERTION":
            rows.append(item["assertion"]["assertion_payload"])
        else:
            rows.extend(item["non_assertion"]["evidence_artifacts"])
    by_id = {}
    for row in rows:
        prior = by_id.get(row["artifact_id"])
        if prior is not None and prior != row:
            raise ExactNegativeRejected(
                "native artifact ID aliases unequal metadata")
        by_id[row["artifact_id"]] = _copy(row)
    return [by_id[key] for key in sorted(by_id)]


def _native_profile(profile_or_raw):
    if isinstance(profile_or_raw, bytes):
        return NATIVE.loads_exact_profile(profile_or_raw)
    value = _copy(profile_or_raw)
    try:
        return NATIVE.validate_profile(value)
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ExactNegativeRejected("native source profile is invalid") from exc


def _native_profile_and_raw(profile_or_raw):
    profile = _native_profile(profile_or_raw)
    raw = (
        bytes(profile_or_raw) if isinstance(profile_or_raw, bytes)
        else CI.canonical_bytes(profile))
    if CI.canonical_bytes(profile) != raw:
        raise ExactNegativeRejected(
            "native source profile is not persisted as canonical exact bytes")
    return profile, raw


def _anyonwiki_source_link(
        profile, artifacts, invariant, invariant_raw, native_item_key):
    try:
        NATIVE.validate_artifact_closure(profile, artifacts)
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ExactNegativeRejected(
            "native profile artifact closure is invalid") from exc
    occurrence = profile["body"]["source_occurrence"]
    if occurrence["source_id"] != "anyonwiki":
        raise ExactNegativeRejected("applicability names another source")
    record_id = occurrence["source_local_occurrence_id"]
    prefix = "anyonwiki:based-ring:"
    if not record_id.startswith(prefix):
        raise ExactNegativeRejected("applicability is not a based-ring record")
    items = [
        item for item in profile["body"]["items"]
        if item["native_item_key"] == native_item_key]
    if len(items) != 1:
        raise ExactNegativeRejected(
            "native source-negative item is absent or duplicated")
    item = items[0]
    if item["item_kind"] != "SCIENTIFIC_ASSERTION":
        raise ExactNegativeRejected(
            "blank or non-assertive source content cannot use a certificate")
    assertion = item["assertion"]
    if (
            native_item_key != "ring-categorifiability-status:bfc" or
            item["source_field_occurrence_keys"] != [
                "ring-categorifiability-status/bfc"] or
            len(item["raw_field_ids"]) != 1 or
            assertion["assertion_profile"] != (
                "braided-fusion-category-source-negative-boolean-over-"
                "complex@v1-candidate") or
            assertion["subject"] != {
                "subject_level": "based-ring-source-occurrence@v1-candidate",
                "source_subject_key": record_id,
            } or
            assertion["epistemic_qualifier"] !=
                "source-explicit-assertion@v1-candidate" or
            assertion["conventions"] != {
                "state": "DECLARED",
                "profile_ids": [
                    "anyonwiki-losmffr-source-boolean-table@v1-candidate"],
            } or
            assertion["units"] != {
                "state": "NOT_APPLICABLE", "profile_ids": []} or
            assertion["coordinate_ordering"] != {
                "state": "NOT_APPLICABLE", "profile_ids": []} or
            assertion["comparison_mode"] != "EXACT_EQUALITY_REQUIRED"):
        raise ExactNegativeRejected(
            "source item does not assert the selected normalized proposition")

    matching_raw_fields = [
        row for row in profile["body"]["raw_fields"]
        if row["raw_field_id"] == item["raw_field_ids"][0]]
    if len(matching_raw_fields) != 1:
        raise ExactNegativeRejected(
            "selected source-negative item lacks one unique raw field")
    raw_field = matching_raw_fields[0]
    if (
            raw_field["source_field_occurrence_key"] !=
                "ring-categorifiability-status/bfc" or
            raw_field["field_locator"] != {
                "locator_profile": "source-specific-logical-key@v1",
                "value": "losmffr/rows/%s/BFC" % record_id[len(prefix):],
            }):
        raise ExactNegativeRejected(
            "selected source-negative raw field names another source column")
    source_token_reference = raw_field["raw_field_artifact"]
    try:
        source_token_raw = artifacts[source_token_reference["artifact_id"]]
    except KeyError as exc:
        raise ExactNegativeRejected("source token bytes are absent") from exc
    if (
            source_token_reference["artifact_schema"] !=
                "anyonwiki-source-raw-field@v1-candidate" or
            source_token_reference["media_type"] != "text/plain" or
            NATIVE.artifact_reference(
                source_token_reference["artifact_schema"], source_token_raw,
                media_type=source_token_reference["media_type"]) !=
                    source_token_reference or
            source_token_raw != b"F"):
        raise ExactNegativeRejected(
            "selected source-negative raw token is not exact F")

    payload_reference = assertion["assertion_payload"]
    try:
        payload_raw = artifacts[payload_reference["artifact_id"]]
    except KeyError as exc:
        raise ExactNegativeRejected("source assertion payload is absent") from exc
    payload = _load_exact_bytes(payload_raw, "source assertion payload")
    if CI.canonical_bytes(payload) != payload_raw:
        raise ExactNegativeRejected("source assertion payload is not canonical")
    expected_payload = {
        "schema": "anyonwiki-source-assertion-payload@v1-candidate",
        "claim_kind": (
            "independent_structure_source_negative_boolean_over_complex"),
        "based_ring_source_key": record_id[len(prefix):],
        "structure_profile": STRUCTURE_PROFILE,
        "source_boolean": False,
        "source_token": "F",
        "source_polarity": (
            "SOURCE_NEGATIVE_BOOLEAN_ASSERTION_NO_THEOREM_AUTHORITY"),
        "source_correctness_authority_asserted": False,
        "source_nonexistence_asserted": True,
        "nonexistence_theorem_authority_asserted": False,
        "same_witness_as_other_columns_asserted": False,
    }
    if payload != expected_payload:
        raise ExactNegativeRejected(
            "source assertion payload does not exactly translate to BFC nonexistence")

    if invariant["body"]["source_id"] != "anyonwiki" or invariant[
            "body"]["source_record_id"] != record_id:
        raise ExactNegativeRejected(
            "exact fusion tensor is bound to another source record")
    source_record_reference = occurrence["source_record"]
    source_record_raw = artifacts[source_record_reference["artifact_id"]]
    source_record = _load_exact_bytes(source_record_raw, "source record")
    if source_record.get("record_id") != record_id:
        raise ExactNegativeRejected("source record identity changed")
    matching_mappings = [
        mapping for mapping in source_record.get("comparison_mappings", [])
        if mapping.get("mapping_id") == invariant["body"]["mapping_id"]]
    if len(matching_mappings) != 1:
        raise ExactNegativeRejected(
            "source record does not bind the exact invariant profile")
    mapping = matching_mappings[0]
    artifact = mapping.get("artifact", {})
    if (
            mapping.get("mapping_kind") != "exact_necessary_invariants" or
            mapping.get("state") != "AVAILABLE" or
            artifact.get("schema") != SOURCE.INVARIANT_SCHEMA or
            artifact.get("artifact_layer") != "validation_derived" or
            artifact.get("source_assertion") is not False or
            artifact.get("byte_length") != len(invariant_raw) or
            artifact.get("sha256") != hashlib.sha256(invariant_raw).hexdigest()):
        raise ExactNegativeRejected(
            "source-record to exact-invariant binding is stale")
    return (
        occurrence, item, source_token_reference, payload_reference,
        source_record_reference, source_record, mapping)


def _applicability_body(
        profile, occurrence, item, source_token_reference, payload_reference,
        source_record_reference, mapping, invariant, invariant_raw,
        proposition, certificate, validation_inputs):
    return {
        "authority": APPLICABILITY_AUTHORITY,
        "source_item": {
            "source_occurrence_id": occurrence["source_occurrence_id"],
            "source_snapshot_artifact_id": occurrence[
                "source_snapshot"]["artifact_id"],
            "source_record_artifact_id": source_record_reference[
                "artifact_id"],
            "native_profile_id": profile["profile_id"],
            "native_item_id": item["item_id"],
            "native_item_key": item["native_item_key"],
            "source_token_artifact_id": source_token_reference["artifact_id"],
            "assertion_payload_artifact_id": payload_reference["artifact_id"],
            "source_polarity": "NEGATIVE",
        },
        "translation": {
            "translation_profile": (
                "anyonwiki-bfc-f-to-normalized-braided-nonexistence@v1-candidate"),
            "mapping_id": mapping["mapping_id"],
            "exact_invariant_reference": _copy(mapping["artifact"]),
            "exact_invariant_profile_id": invariant["profile_id"],
            "exact_invariant_sha256": hashlib.sha256(invariant_raw).hexdigest(),
            "normalized_proposition_id": proposition["proposition_id"],
            "source_false_used_as_theorem": False,
            "blank_or_absent_treated_as_false": False,
        },
        "certificate_id": certificate["certificate_id"],
        "independent_replay_id": certificate["body"][
            "independent_replay"]["replay_id"],
        "validation_inputs": _copy(validation_inputs),
        "comparison_context": {
            "state": "PRE_RELEASE_VALIDATION_CANDIDATE",
            "frozen_product_snapshot_id": None,
        },
        "item_assessment": {
            "item_support_state": "OPEN",
            "source_assertion_polarity_preserved": True,
            "exact_negative_candidate_evidence_replayed": True,
            "released_terminal_item_support": False,
            "external_error_claimed": False,
            "source_correctness_claimed": False,
            "blocking_requirements": [
                "FINAL_FROZEN_PRODUCT_COMPARISON_CONTEXT",
                "INDEPENDENT_SOURCE_ITEM_INVENTORY_RECEIPT",
                "RELEASED_APPLICABILITY_AND_FIVE_DISPOSITION_ASSEMBLER",
                "RELEASED_EXACT_NEGATIVE_COMPONENT_AND_RUNTIME_CLOSURE",
                "RELEASED_SOURCE_SCHEMA_AND_SEMANTIC_PROFILE",
            ],
        },
        "claim_boundaries": _copy(_FALSE_BOUNDARIES),
    }


def _put_input(closure, reference, raw):
    prior = closure.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise ExactNegativeRejected(
            "one applicability artifact ID aliases unequal bytes")
    closure[reference["artifact_id"]] = bytes(raw)


class ExactNegativeApplicabilityCandidate:
    """Frozen applicability document plus its complete replay byte closure."""

    __slots__ = ("_document_raw", "_artifacts")

    def __init__(self, document, artifacts):
        self._document_raw = CI.canonical_bytes(document)
        self._artifacts = {
            key: bytes(value) for key, value in artifacts.items()}
        loads_exact_applicability(self._document_raw, self._artifacts)

    @property
    def document(self):
        return loads_exact_applicability(
            self._document_raw, self._artifacts)

    @property
    def document_raw(self):
        return bytes(self._document_raw)

    def artifact_closure(self):
        return {key: bytes(value) for key, value in self._artifacts.items()}

    def __getitem__(self, key):
        return self.document[key]


def build_anyonwiki_bfc_applicability(
        profile_or_raw, artifacts, exact_invariant_profile_raw, proposition,
        certificate, *,
        native_item_key="ring-categorifiability-status:bfc"):
    """Bind one AnyonWiki F cell to exact candidate evidence, fail closed.

    The returned in-memory candidate retains the exact persisted document and
    the complete byte closure required for independent replay.  Its item
    assessment is intentionally OPEN and owns no record-level disposition.
    """
    profile, profile_raw = _native_profile_and_raw(profile_or_raw)
    if not isinstance(artifacts, dict):
        raise ExactNegativeRejected("native artifact closure is not a byte map")
    invariant = _exact_invariant(_load_exact_bytes(
        exact_invariant_profile_raw, "exact invariant profile"))
    proposition = validate_proposition(proposition)
    certificate = validate_certificate(certificate)
    certificate_raw = CI.canonical_bytes(certificate)
    if certificate["body"]["proposition"] != proposition:
        raise ExactNegativeRejected(
            "certificate and applicability proposition differ")
    tensor = invariant["body"]["invariants"]["fusion_tensor"]
    if proposition["body"]["subject"]["fusion_tensor"] != tensor:
        raise ExactNegativeRejected(
            "source-linked exact tensor and normalized proposition differ")
    (
        occurrence, item, source_token_reference, payload_reference,
        source_record_reference, _source_record, mapping,
    ) = _anyonwiki_source_link(
        profile, artifacts, invariant, exact_invariant_profile_raw,
        native_item_key)

    item_raw = CI.canonical_bytes(item)
    mapping_raw = CI.canonical_bytes(mapping)
    profile_reference = _input_artifact_reference(
        "native_profile", NATIVE.SCHEMA, profile_raw)
    item_reference = _input_artifact_reference(
        "selected_native_item", "external-native-profile-item@v1-candidate",
        item_raw)
    mapping_reference = _input_artifact_reference(
        "source_comparison_mapping", "source-local-comparison-mapping@v1",
        mapping_raw)
    invariant_reference = _input_artifact_reference(
        "exact_invariant", SOURCE.INVARIANT_SCHEMA,
        exact_invariant_profile_raw)
    certificate_reference = _input_artifact_reference(
        "exact_negative_certificate", CERTIFICATE_SCHEMA, certificate_raw)
    validation_inputs = {
        "native_profile": profile_reference,
        "native_artifact_closure": _native_artifact_references(profile),
        "selected_item": item_reference,
        "source_record": _copy(source_record_reference),
        "source_mapping": mapping_reference,
        "exact_invariant": {
            "mapping_id": mapping["mapping_id"],
            "mapping_artifact": _copy(mapping["artifact"]),
            "content": invariant_reference,
        },
        "certificate": certificate_reference,
    }
    closure = {
        key: bytes(value) for key, value in artifacts.items()}
    for reference, raw in (
            (profile_reference, profile_raw),
            (item_reference, item_raw),
            (mapping_reference, mapping_raw),
            (invariant_reference, exact_invariant_profile_raw),
            (certificate_reference, certificate_raw)):
        _put_input(closure, reference, raw)
    body = _applicability_body(
        profile, occurrence, item, source_token_reference, payload_reference,
        source_record_reference, mapping, invariant,
        exact_invariant_profile_raw, proposition, certificate,
        validation_inputs)
    document = {
        "schema": APPLICABILITY_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "applicability_id": _identifier(
            "external-record-assertion-certificate-applicability-sha256-",
            _APPLICABILITY_PROTOCOL, body),
        "body": body,
    }
    return ExactNegativeApplicabilityCandidate(document, closure)


def validate_applicability(document, artifact_bytes_by_id):
    """Independently replay every persisted applicability input and closure."""
    value = _copy(document)
    _schema_validate(
        value, APPLICABILITY_SCHEMA, "exact-negative applicability")
    if not isinstance(artifact_bytes_by_id, dict):
        raise ExactNegativeRejected(
            "applicability replay closure is not an exact byte map")
    body = value["body"]
    inputs = body["validation_inputs"]

    profile_raw = _resolve_input_artifact(
        inputs["native_profile"], artifact_bytes_by_id, "native profile")
    if inputs["native_profile"]["role"] != "native_profile" or inputs[
            "native_profile"]["artifact_schema"] != NATIVE.SCHEMA:
        raise ExactNegativeRejected("native profile input role changed")
    try:
        profile = NATIVE.loads_exact_profile(profile_raw)
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ExactNegativeRejected(
            "native profile input did not independently replay") from exc

    expected_native_references = _native_artifact_references(profile)
    if inputs["native_artifact_closure"] != expected_native_references:
        raise ExactNegativeRejected(
            "persisted native artifact closure does not match the profile")
    native_ids = {row["artifact_id"] for row in expected_native_references}
    try:
        native_closure = {
            artifact_id: artifact_bytes_by_id[artifact_id]
            for artifact_id in native_ids}
        NATIVE.validate_artifact_closure(profile, native_closure)
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ExactNegativeRejected(
            "native artifact bytes did not independently replay") from exc

    item_raw = _resolve_input_artifact(
        inputs["selected_item"], artifact_bytes_by_id, "selected native item")
    if (
            inputs["selected_item"]["role"] != "selected_native_item" or
            inputs["selected_item"]["artifact_schema"] !=
                "external-native-profile-item@v1-candidate"):
        raise ExactNegativeRejected("selected native item role changed")
    item = _load_exact_bytes(item_raw, "selected native item")
    if CI.canonical_bytes(item) != item_raw:
        raise ExactNegativeRejected("selected native item is not canonical")
    matching_items = [
        row for row in profile["body"]["items"]
        if row["item_id"] == item.get("item_id")]
    if len(matching_items) != 1 or matching_items[0] != item:
        raise ExactNegativeRejected(
            "selected native item bytes are not the exact profile item")

    occurrence = profile["body"]["source_occurrence"]
    source_record_reference = inputs["source_record"]
    if source_record_reference != occurrence["source_record"]:
        raise ExactNegativeRejected(
            "persisted source-record reference differs from the profile")
    try:
        source_record_raw = native_closure[
            source_record_reference["artifact_id"]]
    except KeyError as exc:
        raise ExactNegativeRejected("source-record exact bytes are absent") from exc
    if NATIVE.artifact_reference(
            source_record_reference["artifact_schema"], source_record_raw,
            media_type=source_record_reference["media_type"]) != (
                source_record_reference):
        raise ExactNegativeRejected("source-record exact bytes changed")
    source_record = _load_exact_bytes(source_record_raw, "source record")

    mapping_raw = _resolve_input_artifact(
        inputs["source_mapping"], artifact_bytes_by_id, "source mapping")
    if (
            inputs["source_mapping"]["role"] != "source_comparison_mapping" or
            inputs["source_mapping"]["artifact_schema"] !=
                "source-local-comparison-mapping@v1"):
        raise ExactNegativeRejected("source mapping input role changed")
    mapping = _load_exact_bytes(mapping_raw, "source mapping")
    if CI.canonical_bytes(mapping) != mapping_raw:
        raise ExactNegativeRejected("source mapping is not canonical")
    matching_mappings = [
        row for row in source_record.get("comparison_mappings", [])
        if row.get("mapping_id") == mapping.get("mapping_id")]
    if len(matching_mappings) != 1 or matching_mappings[0] != mapping:
        raise ExactNegativeRejected(
            "source mapping bytes are not the exact source-record mapping")

    invariant_binding = inputs["exact_invariant"]
    if (
            invariant_binding["mapping_id"] != mapping["mapping_id"] or
            invariant_binding["mapping_artifact"] != mapping["artifact"]):
        raise ExactNegativeRejected(
            "exact invariant lost its mapping ID or complete artifact reference")
    invariant_raw = _resolve_input_artifact(
        invariant_binding["content"], artifact_bytes_by_id, "exact invariant")
    if (
            invariant_binding["content"]["role"] != "exact_invariant" or
            invariant_binding["content"]["artifact_schema"] !=
                SOURCE.INVARIANT_SCHEMA or
            mapping["artifact"]["byte_length"] != len(invariant_raw) or
            mapping["artifact"]["sha256"] !=
                hashlib.sha256(invariant_raw).hexdigest()):
        raise ExactNegativeRejected("exact invariant artifact binding changed")
    invariant = _exact_invariant(
        _load_exact_bytes(invariant_raw, "exact invariant"))
    if invariant["body"]["mapping_id"] != mapping["mapping_id"]:
        raise ExactNegativeRejected("exact invariant names another mapping")

    certificate_raw = _resolve_input_artifact(
        inputs["certificate"], artifact_bytes_by_id,
        "exact-negative certificate")
    if (
            inputs["certificate"]["role"] != "exact_negative_certificate" or
            inputs["certificate"]["artifact_schema"] != CERTIFICATE_SCHEMA):
        raise ExactNegativeRejected("certificate input role changed")
    if CI.canonical_bytes(
            _load_exact_bytes(certificate_raw, "exact-negative certificate")) != (
                certificate_raw):
        raise ExactNegativeRejected("certificate input is not canonical")
    certificate = validate_certificate(
        _load_exact_bytes(certificate_raw, "exact-negative certificate"))
    proposition = certificate["body"]["proposition"]

    (
        replay_occurrence, replay_item, source_token_reference,
        payload_reference, replay_source_record_reference,
        replay_source_record, replay_mapping,
    ) = _anyonwiki_source_link(
        profile, native_closure, invariant, invariant_raw,
        item["native_item_key"])
    if (
            replay_occurrence != occurrence or replay_item != item or
            replay_source_record_reference != source_record_reference or
            replay_source_record != source_record or replay_mapping != mapping or
            proposition["body"]["subject"]["fusion_tensor"] !=
                invariant["body"]["invariants"]["fusion_tensor"]):
        raise ExactNegativeRejected(
            "applicability inputs do not close the normalized proposition")

    reconstructed_inputs = {
        "native_profile": _input_artifact_reference(
            "native_profile", NATIVE.SCHEMA, profile_raw),
        "native_artifact_closure": expected_native_references,
        "selected_item": _input_artifact_reference(
            "selected_native_item", "external-native-profile-item@v1-candidate",
            item_raw),
        "source_record": _copy(source_record_reference),
        "source_mapping": _input_artifact_reference(
            "source_comparison_mapping", "source-local-comparison-mapping@v1",
            mapping_raw),
        "exact_invariant": {
            "mapping_id": mapping["mapping_id"],
            "mapping_artifact": _copy(mapping["artifact"]),
            "content": _input_artifact_reference(
                "exact_invariant", SOURCE.INVARIANT_SCHEMA, invariant_raw),
        },
        "certificate": _input_artifact_reference(
            "exact_negative_certificate", CERTIFICATE_SCHEMA,
            certificate_raw),
    }
    if inputs != reconstructed_inputs:
        raise ExactNegativeRejected(
            "persisted applicability input references are stale")
    expected_artifact_ids = native_ids | {
        reconstructed_inputs[key]["artifact_id"]
        for key in ("native_profile", "selected_item", "source_mapping",
                    "certificate")}
    expected_artifact_ids.add(
        reconstructed_inputs["exact_invariant"]["content"]["artifact_id"])
    if set(artifact_bytes_by_id) != expected_artifact_ids:
        raise ExactNegativeRejected(
            "applicability byte closure omits or adds an exact input")

    expected_body = _applicability_body(
        profile, occurrence, item, source_token_reference, payload_reference,
        source_record_reference, mapping, invariant, invariant_raw,
        proposition, certificate, reconstructed_inputs)
    if body != expected_body:
        raise ExactNegativeRejected(
            "exact-negative applicability semantics or no-authority boundary changed")
    expected = _identifier(
        "external-record-assertion-certificate-applicability-sha256-",
        _APPLICABILITY_PROTOCOL, body)
    if value["applicability_id"] != expected:
        raise ExactNegativeRejected("exact-negative applicability identity is stale")
    return value


def migrate_v1_applicability_to_item_open(
        document, artifact_bytes_by_id):
    """Explicitly remint one legacy v1 candidate as item-level OPEN v2.

    The old candidate is never accepted by ``validate_applicability``.  This
    migration validates its frozen v1 structural contract, address, source
    profile, and complete input closure.  It does not inherit the old proof's
    authority or require old implementation bytes to equal current bytes.
    Instead it rebuilds the proposition, both proof paths, certificate, and
    v2 application under the current exact components, then requires every
    stable source/item endpoint to equal v1.  It grants no compatibility or
    admission authority.
    """
    legacy = _copy(document)
    _schema_validate(
        legacy, V1_APPLICABILITY_SCHEMA,
        "legacy exact-negative applicability migration input")
    body = legacy["body"]
    assessment = body["assessment"]
    if (
            body["authority"] != V1_APPLICABILITY_AUTHORITY or
            assessment != {
                "source_assertion_polarity_preserved": True,
                "exact_negative_candidate_evidence_replayed": True,
                "released_terminal_assertion_support": False,
                "record_disposition": "unresolved",
                "external_error_claimed": False,
                "source_correctness_claimed": False,
                "blocking_requirements": [
                    "FINAL_FROZEN_PRODUCT_COMPARISON_CONTEXT",
                    "INDEPENDENT_SOURCE_ITEM_INVENTORY_RECEIPT",
                    "RELEASED_APPLICABILITY_AND_FIVE_DISPOSITION_ASSEMBLER",
                    "RELEASED_EXACT_NEGATIVE_COMPONENT_AND_RUNTIME_CLOSURE",
                    "RELEASED_SOURCE_SCHEMA_AND_SEMANTIC_PROFILE",
                ],
            }):
        raise ExactNegativeRejected(
            "legacy applicability carries unexpected record-level semantics")
    expected_legacy_id = _identifier(
        "external-record-assertion-certificate-applicability-sha256-",
        _V1_APPLICABILITY_PROTOCOL, body)
    if legacy["applicability_id"] != expected_legacy_id:
        raise ExactNegativeRejected("legacy applicability identity is stale")

    if not isinstance(artifact_bytes_by_id, dict):
        raise ExactNegativeRejected(
            "legacy applicability replay closure is not an exact byte map")
    inputs = body["validation_inputs"]
    profile_raw = _resolve_input_artifact(
        inputs["native_profile"], artifact_bytes_by_id,
        "legacy native profile")
    if (
            inputs["native_profile"]["role"] != "native_profile" or
            inputs["native_profile"]["artifact_schema"] != NATIVE.SCHEMA):
        raise ExactNegativeRejected("legacy native-profile role changed")
    try:
        profile = NATIVE.loads_exact_profile(profile_raw)
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ExactNegativeRejected(
            "legacy native profile did not replay") from exc
    native_references = _native_artifact_references(profile)
    if inputs["native_artifact_closure"] != native_references:
        raise ExactNegativeRejected(
            "legacy native closure references changed")
    native_ids = {row["artifact_id"] for row in native_references}
    try:
        native_closure = {
            artifact_id: artifact_bytes_by_id[artifact_id]
            for artifact_id in native_ids}
        NATIVE.validate_artifact_closure(profile, native_closure)
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ExactNegativeRejected(
            "legacy native closure did not replay") from exc

    # Every legacy auxiliary reference must still resolve exactly, including
    # the old proof bytes.  Those bytes are retained as migration input but do
    # not become current proof authority.
    auxiliary_raw = {}
    for key, label in (
            ("selected_item", "legacy selected item"),
            ("source_mapping", "legacy source mapping"),
            ("certificate", "legacy certificate")):
        auxiliary_raw[key] = _resolve_input_artifact(
            inputs[key], artifact_bytes_by_id, label)
    legacy_certificate = _load_exact_bytes(
        auxiliary_raw["certificate"], "legacy certificate")
    if CI.canonical_bytes(legacy_certificate) != auxiliary_raw["certificate"]:
        raise ExactNegativeRejected("legacy certificate is not canonical")
    if (
            inputs["certificate"]["role"] != "exact_negative_certificate" or
            inputs["certificate"]["artifact_schema"] != CERTIFICATE_SCHEMA or
            not isinstance(legacy_certificate, dict) or
            set(legacy_certificate) != {
                "schema", "canonicalizer", "digest_algorithm",
                "certificate_id", "body"} or
            legacy_certificate["schema"] != CERTIFICATE_SCHEMA or
            legacy_certificate["canonicalizer"] !=
                "autotqft-exact-json@v1" or
            legacy_certificate["digest_algorithm"] != "sha256" or
            legacy_certificate["certificate_id"] != _identifier(
                "validation-derived-exact-negative-certificate-sha256-",
                _CERTIFICATE_PROTOCOL, legacy_certificate["body"]) or
            legacy_certificate["certificate_id"] != body["certificate_id"]):
        raise ExactNegativeRejected(
            "legacy certificate envelope or identity is stale")
    legacy_replay = legacy_certificate["body"].get("independent_replay")
    if (
            not isinstance(legacy_replay, dict) or
            set(legacy_replay) != {"schema", "replay_id", "body"} or
            legacy_replay["schema"] != INDEPENDENT_REPLAY_SCHEMA or
            legacy_replay["replay_id"] != _identifier(
                "exact-negative-independent-replay-sha256-",
                _INDEPENDENT_REPLAY_PROTOCOL, legacy_replay["body"]) or
            legacy_replay["replay_id"] != body["independent_replay_id"]):
        raise ExactNegativeRejected(
            "legacy independent replay envelope or identity is stale")
    invariant_raw = _resolve_input_artifact(
        inputs["exact_invariant"]["content"], artifact_bytes_by_id,
        "legacy exact invariant")
    expected_artifact_ids = native_ids | {
        inputs[key]["artifact_id"]
        for key in ("native_profile", "selected_item", "source_mapping",
                    "certificate")}
    expected_artifact_ids.add(
        inputs["exact_invariant"]["content"]["artifact_id"])
    if set(artifact_bytes_by_id) != expected_artifact_ids:
        raise ExactNegativeRejected(
            "legacy applicability closure omits or adds an exact input")

    invariant = _exact_invariant(_load_exact_bytes(
        invariant_raw, "legacy exact invariant"))
    proposition = build_braided_nonexistence_proposition(invariant)
    primary = build_primary_theorem_obstruction(proposition)
    try:
        import external_exact_negative_independent as independent
    except (ImportError, OSError) as exc:
        raise ExactNegativeOperationalUnavailable(
            "legacy migration independent proof rebuild is unavailable") from exc
    try:
        replay = independent.replay(proposition, primary)
    except (ImportError, OSError) as exc:
        raise ExactNegativeOperationalUnavailable(
            "legacy migration independent proof rebuild is unavailable") from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise ExactNegativeRejected(
            "legacy migration independent proof rebuild failed") from exc
    except Exception as exc:
        raise ExactNegativeOperationalUnavailable(
            "legacy migration independent proof rebuild failed internally") \
            from exc
    certificate = build_certificate(proposition, primary, replay)
    current = build_anyonwiki_bfc_applicability(
        profile_raw, native_closure, invariant_raw, proposition, certificate,
        native_item_key=body["source_item"]["native_item_key"])

    def stable_projection(candidate_body, *, legacy_body):
        validation_inputs = _copy(candidate_body["validation_inputs"])
        del validation_inputs["certificate"]
        return {
            "source_item": _copy(candidate_body["source_item"]),
            "translation": _copy(candidate_body["translation"]),
            "validation_inputs": validation_inputs,
            "comparison_context": _copy(candidate_body["comparison_context"]),
            "claim_boundaries": _copy(candidate_body["claim_boundaries"]),
            "item_open": (
                legacy_body["assessment"]["record_disposition"] ==
                "unresolved"
                if legacy_body is not None else
                candidate_body["item_assessment"]["item_support_state"] ==
                "OPEN"),
        }

    if stable_projection(body, legacy_body=body) != stable_projection(
            current.document["body"], legacy_body=None):
        raise ExactNegativeRejected(
            "legacy migration changed a stable source/item endpoint")
    return current


def loads_exact_applicability(raw, artifact_bytes_by_id):
    """Replay one canonical persisted applicability and every referenced byte."""
    value = _load_exact_bytes(raw, "persisted exact-negative applicability")
    if CI.canonical_bytes(value) != raw:
        raise ExactNegativeRejected(
            "persisted exact-negative applicability is not canonical")
    return validate_applicability(value, artifact_bytes_by_id)


def loads_exact_document(raw, validator):
    """Parse canonical persisted candidate bytes and apply one validator."""
    value = _load_exact_bytes(raw, "exact-negative document")
    if CI.canonical_bytes(value) != raw:
        raise ExactNegativeRejected(
            "persisted exact-negative document is not canonical")
    return validator(value)
