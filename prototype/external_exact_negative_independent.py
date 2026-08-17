"""Independent replay of the first ADR-0045 theorem-obstruction candidate.

This implementation intentionally does not import ``external_exact_negative``.
It reconstructs the normalized proposition identity, the complete tensor, the
first noncommuting product vector, the primary proof identity, and the final
certificate identity from exact JSON.  Its tensor algorithm differs from the
primary coordinate loop: it compares complete product vectors for each ordered
pair and only then extracts the first unequal coordinate.

Replay proves only the bound candidate mathematical implication.  Every
release, source-correctness, external-error, admission, writer, and product
authority remains false.
"""

import hashlib
import os
import platform
import re
import sys

import canonical_identity as CI


PROPOSITION_SCHEMA = "normalized-exact-negative-proposition@v1-candidate"
PRIMARY_PROOF_SCHEMA = "exact-negative-theorem-obstruction-proof@v1-candidate"
REPLAY_SCHEMA = "exact-negative-independent-replay@v1-candidate"
CERTIFICATE_SCHEMA = (
    "validation-derived-exact-negative-certificate@v1-candidate")

ROUTE_PROFILE = (
    "braided-grothendieck-ring-noncommutativity-obstruction@v1-candidate")
REFERENCE_ID = (
    "EGNO_braided_implies_commutative_grothendieck_ring@"
    "tensor_categories_2015_remark_4_14_9")
INDEPENDENT_PROFILE = (
    "python-product-vector-asymmetry-reconstruction@v1-candidate")
PRIMARY_PROFILE = "python-complete-tensor-first-asymmetry@v1-candidate"

_PROPOSITION_PROTOCOL = "autotqft-normalized-exact-negative-proposition@v1"
_SUBJECT_PROTOCOL = "autotqft-complete-labelled-fusion-tensor-subject@v1"
_PRIMARY_PROTOCOL = "autotqft-exact-negative-primary-proof@v1"
_REPLAY_PROTOCOL = "autotqft-exact-negative-independent-replay@v1"
_CERTIFICATE_PROTOCOL = "autotqft-validation-derived-exact-negative-certificate@v1"
_COMPONENT_PROTOCOL = "autotqft-exact-negative-component@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_REFERENCE_PATH = os.path.join(
    _HERE, "external_exact_negative_scientific_reference_v1_candidate.json")
_SHARED_DEPENDENCY_PATHS = (
    ("canonicalizer_source", os.path.join(_HERE, "canonical_identity.py")),
    ("runtime_requirements", os.path.join(_REPO, "requirements.txt")),
    ("scientific_reference_binding", _REFERENCE_PATH),
)
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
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


class ExactNegativeIndependentRejected(ValueError):
    """Independent reconstruction did not exactly reproduce the candidate."""


class ExactNegativeIndependentUnresolved(RuntimeError):
    """This exact theorem route does not obstruct the supplied proposition."""


def _copy(value):
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ExactNegativeIndependentRejected(
            "independent replay input is not exact JSON") from exc


def _digest(protocol, value):
    return hashlib.sha256(CI.canonical_bytes([protocol, value])).hexdigest()


def _id(prefix, protocol, value):
    return prefix + _digest(protocol, value)


def _portable_repo_path(value, label):
    if (
            not isinstance(value, str) or not value or value.startswith("/") or
            "\\" in value or
            any(part in {"", ".", ".."} for part in value.split("/"))):
        raise ExactNegativeIndependentRejected(
            label + " is not a portable repo path")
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
        raise ExactNegativeIndependentRejected(
            "repo file is absent, symlinked, or escapes the repo")
    raw = open(resolved, "rb").read()
    return {
        "repo_relative_path": relative,
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _resolve_repo_file(reference, label):
    if not isinstance(reference, dict) or set(reference) != {
            "repo_relative_path", "byte_count", "sha256"}:
        raise ExactNegativeIndependentRejected(
            label + " content reference shape changed")
    relative = _portable_repo_path(reference["repo_relative_path"], label)
    if (
            isinstance(reference["byte_count"], bool) or
            not isinstance(reference["byte_count"], int) or
            reference["byte_count"] < 1 or
            not isinstance(reference["sha256"], str) or
            _SHA256.fullmatch(reference["sha256"]) is None):
        raise ExactNegativeIndependentRejected(
            label + " content metadata is invalid")
    direct = os.path.abspath(os.path.join(_REPO, relative))
    resolved = os.path.realpath(direct)
    if (
            os.path.commonpath([os.path.realpath(_REPO), resolved]) !=
                os.path.realpath(_REPO) or
            direct != resolved or not os.path.isfile(resolved)):
        raise ExactNegativeIndependentRejected(
            label + " is absent, symlinked, or escapes the repo")
    raw = open(resolved, "rb").read()
    if (
            len(raw) != reference["byte_count"] or
            hashlib.sha256(raw).hexdigest() != reference["sha256"]):
        raise ExactNegativeIndependentRejected(label + " bytes changed")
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


def _component_for(path, profile):
    body = {
        "component_profile": profile,
        "content": _repo_file_reference(path),
        "shared_dependencies": _shared_dependencies(),
        "runtime": _runtime_descriptor(),
    }
    return {
        "component_id": _id(
            "exact-negative-component-sha256-", _COMPONENT_PROTOCOL, body),
        **body,
    }


def _component():
    return _component_for(__file__, INDEPENDENT_PROFILE)


def _validate_component(value):
    required = {
        "component_id", "component_profile", "content",
        "shared_dependencies", "runtime",
    }
    if not isinstance(value, dict) or set(value) != required:
        raise ExactNegativeIndependentRejected("component reference shape changed")
    if (
            not isinstance(value["component_profile"], str) or
            not value["component_profile"]):
        raise ExactNegativeIndependentRejected("component profile is invalid")
    _resolve_repo_file(value["content"], "exact-negative component")
    dependencies = value["shared_dependencies"]
    if (
            not isinstance(dependencies, list) or
            dependencies != _shared_dependencies() or
            [row.get("role") for row in dependencies] != [
                role for role, _path in _SHARED_DEPENDENCY_PATHS]):
        raise ExactNegativeIndependentRejected(
            "shared dependency closure changed")
    for dependency in dependencies:
        if not isinstance(dependency, dict) or set(dependency) != {
                "role", "content"}:
            raise ExactNegativeIndependentRejected(
                "shared dependency shape changed")
        _resolve_repo_file(
            dependency["content"], "shared dependency " + dependency["role"])
    if value["runtime"] != _runtime_descriptor():
        raise ExactNegativeIndependentRejected("runtime dependency changed")
    body = {key: value[key] for key in required - {"component_id"}}
    if value["component_id"] != _id(
            "exact-negative-component-sha256-", _COMPONENT_PROTOCOL, body):
        raise ExactNegativeIndependentRejected("component identity is stale")
    return value


def _reference_binding():
    raw = _resolve_repo_file(
        _repo_file_reference(_REFERENCE_PATH), "scientific reference binding")
    try:
        value = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExactNegativeIndependentRejected(
            "scientific reference binding is not exact JSON") from exc
    if (
            not isinstance(value, dict) or
            value.get("schema") !=
                "exact-negative-scientific-reference-binding@v1-candidate" or
            value.get("authority") != (
                "bibliographic_dependency_only_local_checker_must_establish_"
                "the_instantiated_contradiction") or
            value.get("reference_id") != REFERENCE_ID or
            value.get("source") != {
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
            } or
            value.get("pin") != {
                "artifact_kind": "author-final-version",
                "public_url": "https://math.mit.edu/~etingof/egnobookfinal.pdf",
                "byte_count": 3067397,
                "sha256": (
                    "a40d076197b666d8b3b231ac59748a95f9b311d49ce57f4024c0da8308796db3"),
            } or
            value.get("locator") != {
                "numbered_result": "Remark 4.14.9",
                "section": (
                    "4.14 The adjoint subcategory and universal grading"),
                "printed_page": 85,
            } or
            value.get("role") != {
                "registered_fact": (
                    "a_braided_tensor_category_has_commutative_"
                    "grothendieck_ring"),
                "instantiated_scope": "complex_braided_fusion_category",
                "local_obligation": (
                    "expand_products_in_the_simple_class_basis_and_check_N_ab_"
                    "to_c_equals_N_ba_to_c_for_every_a_b_c"),
            } or
            set(value) != {
                "schema", "authority", "reference_id", "source", "pin",
                "locator", "role"}):
        raise ExactNegativeIndependentRejected(
            "scientific reference source, pin, locator, or role changed")
    return value


def _tensor(fusion):
    if not isinstance(fusion, dict) or set(fusion) != {
            "labels", "unit", "coefficients", "zero_coefficients_implicit"}:
        raise ExactNegativeIndependentRejected("fusion tensor shape changed")
    labels = fusion["labels"]
    if (
            not isinstance(labels, list) or not labels or
            len(labels) != len(set(labels)) or
            any(not isinstance(label, str) or not label for label in labels) or
            fusion["unit"] not in labels or
            fusion["zero_coefficients_implicit"] is not True):
        raise ExactNegativeIndependentRejected("fusion tensor labels are invalid")
    positions = {label: index for index, label in enumerate(labels)}
    values = {}
    observed_order = []
    for row in fusion["coefficients"]:
        if (
                not isinstance(row, list) or len(row) != 4 or
                any(label not in positions for label in row[:3]) or
                isinstance(row[3], bool) or not isinstance(row[3], int) or
                row[3] < 1):
            raise ExactNegativeIndependentRejected(
                "fusion tensor has an invalid coefficient")
        key = tuple(row[:3])
        if key in values:
            raise ExactNegativeIndependentRejected(
                "fusion tensor repeats a coordinate")
        values[key] = row[3]
        observed_order.append(tuple(positions[label] for label in key))
    if observed_order != sorted(observed_order):
        raise ExactNegativeIndependentRejected(
            "fusion tensor coordinates are not canonical")
    return labels, values


# scientific-ref: EGNO_braided_implies_commutative_grothendieck_ring@tensor_categories_2015_remark_4_14_9
def _product_vector_derivation(fusion):
    labels, values = _tensor(fusion)
    products = {
        (a, b): tuple(values.get((a, b, c), 0) for c in labels)
        for a in labels for b in labels
    }
    witness = None
    checked = 0
    for a in labels:
        for b in labels:
            left = products[a, b]
            right = products[b, a]
            for index, (left_value, right_value) in enumerate(
                    zip(left, right)):
                checked += 1
                if witness is None and left_value != right_value:
                    witness = {
                        "a": a,
                        "b": b,
                        "c": labels[index],
                        "n_ab_to_c": left_value,
                        "n_ba_to_c": right_value,
                    }
    return {
        "registered_premise": (
            "braided_tensor_category_implies_commutative_grothendieck_ring"),
        "basis_rule": (
            "simple_object_classes_are_a_Z_basis_so_equal_products_have_"
            "equal_coefficients"),
        "derived_universal_equation": "N_ab_to_c_equals_N_ba_to_c",
        "checked_coordinate_count": checked,
        "first_violated_equation": witness,
        "all_required_equalities_hold": witness is None,
    }


def _proposition(document):
    value = _copy(document)
    if not isinstance(value, dict) or set(value) != {
            "schema", "canonicalizer", "digest_algorithm", "proposition_id",
            "body"}:
        raise ExactNegativeIndependentRejected("proposition envelope changed")
    body = value["body"]
    if not isinstance(body, dict) or set(body) != {
            "authority", "logical_polarity", "logical_form", "subject",
            "target", "quantifiers", "source_independent_identity",
            "claim_boundaries"}:
        raise ExactNegativeIndependentRejected("proposition body changed")
    subject = body["subject"]
    if not isinstance(subject, dict) or set(subject) != {
            "subject_profile", "subject_id", "fusion_tensor"}:
        raise ExactNegativeIndependentRejected("proposition subject changed")
    fusion = subject["fusion_tensor"]
    _tensor(fusion)
    subject_id = _id(
        "complete-fusion-tensor-subject-sha256-", _SUBJECT_PROTOCOL, fusion)
    if (
            value["schema"] != PROPOSITION_SCHEMA or
            value["canonicalizer"] != "autotqft-exact-json@v1" or
            value["digest_algorithm"] != "sha256" or
            body["authority"] != (
                "normalized_candidate_proposition_only_no_truth_no_source_"
                "correctness_no_external_error_no_admission_no_writer_no_product") or
            body["logical_polarity"] != "NEGATIVE" or
            body["logical_form"] != (
                "NO_BRAIDED_FUSION_CATEGORY_WITH_GROTHENDIECK_FUSION_TENSOR") or
            subject["subject_profile"] !=
                "complete-labelled-fusion-tensor@v1" or
            subject["subject_id"] != subject_id or
            body["target"] != {
                "structure_profile": "braided-fusion-category@v1",
                "coefficient_field": "complex-numbers@v1",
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
        raise ExactNegativeIndependentRejected("proposition semantics changed")
    if value["proposition_id"] != _id(
            "normalized-exact-negative-proposition-sha256-",
            _PROPOSITION_PROTOCOL, body):
        raise ExactNegativeIndependentRejected("proposition identity is stale")
    return value


def _primary(proof, proposition, derivation):
    value = _copy(proof)
    if not isinstance(value, dict) or set(value) != {
            "schema", "proof_id", "body"}:
        raise ExactNegativeIndependentRejected("primary proof envelope changed")
    body = value["body"]
    if not isinstance(body, dict) or set(body) != {
        "authority", "proposition_id", "route_profile", "theorem",
            "hypothesis_checks", "local_k0_derivation",
            "noncommutativity_witness", "arithmetic", "outcome",
            "implementation", "claim_boundaries"}:
        raise ExactNegativeIndependentRejected("primary proof body changed")
    _validate_component(body["implementation"])
    witness = derivation["first_violated_equation"]
    if (
            value["schema"] != PRIMARY_PROOF_SCHEMA or
            body["authority"] != (
                "candidate_exact_primary_proof_no_released_certificate_authority") or
            body["proposition_id"] != proposition["proposition_id"] or
            body["route_profile"] != ROUTE_PROFILE or
            body["theorem"] != {
                "reference_id": REFERENCE_ID,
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
            body["local_k0_derivation"] != derivation or
            body["noncommutativity_witness"] != witness or
            body["arithmetic"] != "EXACT_NONNEGATIVE_INTEGERS" or
            body["outcome"] != "EXACT_NEGATIVE_PROVED" or
            body["claim_boundaries"] != _FALSE_BOUNDARIES):
        raise ExactNegativeIndependentRejected("primary proof did not replay")
    if body["implementation"] != _component_for(
            os.path.join(_HERE, "external_exact_negative.py"),
            PRIMARY_PROFILE):
        raise ExactNegativeIndependentRejected(
            "primary component did not resolve to the exact implementation")
    if value["proof_id"] != _id(
            "exact-negative-primary-proof-sha256-", _PRIMARY_PROTOCOL, body):
        raise ExactNegativeIndependentRejected("primary proof identity is stale")
    return value


def replay(proposition, primary_proof):
    """Independently reconstruct the exact noncommutativity implication."""
    proposition = _proposition(proposition)
    derivation = _product_vector_derivation(
        proposition["body"]["subject"]["fusion_tensor"])
    witness = derivation["first_violated_equation"]
    if witness is None:
        raise ExactNegativeIndependentUnresolved(
            "complete product vectors are commutative; no obstruction exists")
    primary = _primary(primary_proof, proposition, derivation)
    implementation = _component()
    if implementation["component_id"] == primary["body"]["implementation"][
            "component_id"]:
        raise ExactNegativeIndependentRejected(
            "independent implementation aliases the primary component")
    body = {
        "authority": (
            "candidate_independent_exact_replay_no_released_authority"),
        "proposition_id": proposition["proposition_id"],
        "primary_proof_id": primary["proof_id"],
        "route_profile": ROUTE_PROFILE,
        "reconstructed_subject_id": proposition["body"]["subject"][
            "subject_id"],
        "local_k0_derivation": derivation,
        "reconstructed_noncommutativity_witness": witness,
        "arithmetic": "EXACT_NONNEGATIVE_INTEGERS",
        "outcome": "EXACT_NEGATIVE_REPLAYED",
        "implementation": implementation,
        "primary_implementation_reused": False,
        "claim_boundaries": _copy(_FALSE_BOUNDARIES),
    }
    return {
        "schema": REPLAY_SCHEMA,
        "replay_id": _id(
            "exact-negative-independent-replay-sha256-",
            _REPLAY_PROTOCOL, body),
        "body": body,
    }


def replay_certificate(certificate):
    """Rebuild the receipt and require the complete certificate to match."""
    value = _copy(certificate)
    if not isinstance(value, dict) or set(value) != {
            "schema", "canonicalizer", "digest_algorithm", "certificate_id",
            "body"}:
        raise ExactNegativeIndependentRejected("certificate envelope changed")
    body = value["body"]
    if not isinstance(body, dict) or set(body) != {
            "authority", "mathematical_evidence_state", "proposition",
            "proof_route", "primary_proof", "independent_replay",
            "operational_outcome_used_as_evidence", "claim_boundaries"}:
        raise ExactNegativeIndependentRejected("certificate body changed")
    proposition = _proposition(body["proposition"])
    reconstructed = replay(proposition, body["primary_proof"])
    if (
            value["schema"] != CERTIFICATE_SCHEMA or
            value["canonicalizer"] != "autotqft-exact-json@v1" or
            value["digest_algorithm"] != "sha256" or
            body["authority"] != (
                "validation_derived_candidate_exact_negative_evidence_no_"
                "released_certificate_no_source_correctness_no_external_error_"
                "no_admission_no_writer_no_product") or
            body["mathematical_evidence_state"] != (
                "EXACT_NEGATIVE_PRIMARY_AND_DISTINCT_IMPLEMENTATION_REPLAYED_"
                "CANDIDATE") or
            body["proof_route"] != {
                "route_class": "THEOREM_OR_INVARIANT_OBSTRUCTION",
                "route_profile": ROUTE_PROFILE,
                "reference_id": REFERENCE_ID,
                "reference_binding": _reference_binding(),
                "reference_artifact": _repo_file_reference(_REFERENCE_PATH),
            } or
            body["independent_replay"] != reconstructed or
            body["operational_outcome_used_as_evidence"] is not False or
            body["claim_boundaries"] != _FALSE_BOUNDARIES):
        raise ExactNegativeIndependentRejected(
            "certificate does not equal independent reconstruction")
    if value["certificate_id"] != _id(
            "validation-derived-exact-negative-certificate-sha256-",
            _CERTIFICATE_PROTOCOL, body):
        raise ExactNegativeIndependentRejected("certificate identity is stale")
    return reconstructed


def replay_canonical_bytes(raw):
    if not isinstance(raw, bytes):
        raise ExactNegativeIndependentRejected("certificate is not frozen bytes")
    try:
        value = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExactNegativeIndependentRejected(
            "certificate bytes are not exact JSON") from exc
    if CI.canonical_bytes(value) != raw:
        raise ExactNegativeIndependentRejected(
            "certificate bytes are not canonical")
    return replay_certificate(value)
