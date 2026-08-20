"""Typed capability routing for one causal product-package root.

The caller supplies only content identities.  The package itself declares its
source lane and exact membership-profile domain in a small content-bound
routing descriptor.  ``execute`` reads and validates that package root before
making a capability decision:

* a domain consisting only of current scalar F/R profiles is delegated to the
  existing guarded writer, which then performs the complete package replay;
* every other well-formed package-declared domain returns ``INDETERMINATE``
  before full package replay, product layout, locking, or writer invocation;
* a missing or malformed package root is rejected rather than being confused
  with unsupported scientific content.

The result embeds a replayable descriptor-to-package binding.  It records only
whether a validated writer receipt is present; physical execution facts are
owned by that receipt and by execution tests, not asserted from routing alone.
Archive and product paths are operational arguments and never enter request or
result identity.
"""

import hashlib

import canonical_identity as CI
import solver_verifier_causal_product_current_view as PRODUCT


REQUEST_SCHEMA = (
    "scientific-causal-product-application-request@v1-candidate")
RESULT_SCHEMA = (
    "scientific-causal-product-application-result@v1-candidate")
REQUEST_PREFIX = "causal-product-application-request-sha256-"
RESULT_PREFIX = "causal-product-application-result-sha256-"
REQUEST_TAG = "autotqft-causal-product-application-request@v1"
RESULT_TAG = "autotqft-causal-product-application-result@v1"

AUTHORITY = (
    "package_bound_profile_routing_only_no_category_verdict_no_release_"
    "no_product")

_SUPPORTED_BRIDGE_KEYS = frozenset({
    (
        "F", "fusion-category@v1", "equivalence@v1"),
    (
        "R", "braided-fusion-category@v1",
        "equivalence@v1-joint-fr-gauge@2"),
})

_FALSE_AUTHORITY_FIELDS = (
    "category_validity_authority",
    "category_identity_authority",
    "released_authority",
    "released_current_view_authority",
    "released_writer_authority",
    "product_authority",
    "scientific_census_authority",
    "novelty_authority",
    "external_union_authority",
    "genesis_authority",
)


class CausalProductApplicationRejected(ValueError):
    """The routing request, package binding, or result failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _content_id(prefix, tag, body):
    digest = hashlib.sha256(CI.canonical_bytes([tag, body])).hexdigest()
    return prefix + digest


def _validate_package_id(value):
    try:
        PRODUCT._validate_prefixed_digest(
            value, PRODUCT.RELEASE_PACKAGE.PACKAGE_PREFIX,
            "application release package identity")
    except (TypeError, ValueError) as exc:
        raise CausalProductApplicationRejected(str(exc)) from exc
    return value


def _validate_head_id(value):
    if value is None:
        return value
    try:
        PRODUCT._validate_prefixed_digest(
            value, PRODUCT.HEAD_PREFIX,
            "application expected current head")
    except (TypeError, ValueError) as exc:
        raise CausalProductApplicationRejected(str(exc)) from exc
    return value


def _bridge_key(row):
    return (
        row["category_level"], row["categorical_profile"],
        row["mathematical_ruleset"])


def _validate_binding(binding, package_id):
    try:
        exact = PRODUCT.RELEASE_PACKAGE.validate_routing_binding(binding)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalProductApplicationRejected(
            "application package routing binding is invalid") from exc
    if exact["release_package_id"] != package_id:
        raise CausalProductApplicationRejected(
            "application routing binding names another package")
    return exact


def _supported(binding):
    descriptor = binding["routing_descriptor"]["body"]
    domain = frozenset(
        _bridge_key(row)
        for row in descriptor["contained_membership_bridge_domain"])
    return (
        binding["release_package_schema"] ==
            PRODUCT.RELEASE_PACKAGE.SCHEMA and
        descriptor["source_lane"] == "category_coordinates" and
        bool(domain) and domain.issubset(_SUPPORTED_BRIDGE_KEYS))


def validate_request(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalProductApplicationRejected(
            "application request is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "request_id", "body"} or
            exact["schema"] != REQUEST_SCHEMA or
            not isinstance(exact["body"], dict)):
        raise CausalProductApplicationRejected(
            "application request envelope changed")
    body = exact["body"]
    fields = {
        "activation", "authority", "release_package_id",
        "expected_head_revision_id", "unsupported_profile_semantics",
        "package_root_routing_binding_required",
        "full_package_replay_deferred_until_supported",
        "category_algebra_invoked_by_router",
        *_FALSE_AUTHORITY_FIELDS,
    }
    if (
            set(body) != fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["unsupported_profile_semantics"] !=
                "INDETERMINATE_NO_WRITE" or
            body["package_root_routing_binding_required"] is not True or
            body["full_package_replay_deferred_until_supported"] is not True or
            body["category_algebra_invoked_by_router"] is not False or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise CausalProductApplicationRejected(
            "application request crossed its claim boundary")
    _validate_package_id(body["release_package_id"])
    _validate_head_id(body["expected_head_revision_id"])
    if exact["request_id"] != _content_id(
            REQUEST_PREFIX, REQUEST_TAG, body):
        raise CausalProductApplicationRejected(
            "application request address changed")
    return exact


def build_request(release_package_id, *, expected_head_revision_id):
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "release_package_id": release_package_id,
        "expected_head_revision_id": expected_head_revision_id,
        "unsupported_profile_semantics": "INDETERMINATE_NO_WRITE",
        "package_root_routing_binding_required": True,
        "full_package_replay_deferred_until_supported": True,
        "category_algebra_invoked_by_router": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return validate_request({
        "schema": REQUEST_SCHEMA,
        "request_id": _content_id(REQUEST_PREFIX, REQUEST_TAG, body),
        "body": body,
    })


def validate_result(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalProductApplicationRejected(
            "application result is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "result_id", "body"} or
            exact["schema"] != RESULT_SCHEMA or
            not isinstance(exact["body"], dict)):
        raise CausalProductApplicationRejected(
            "application result envelope changed")
    body = exact["body"]
    fields = {
        "activation", "authority", "request", "routing_binding",
        "outcome", "reason", "writer_receipt_present", "write_receipt",
        "category_algebra_invoked_by_router", *_FALSE_AUTHORITY_FIELDS,
    }
    if (
            set(body) != fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["category_algebra_invoked_by_router"] is not False or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise CausalProductApplicationRejected(
            "application result crossed its claim boundary")
    request = validate_request(body["request"])
    binding = _validate_binding(
        body["routing_binding"], request["body"]["release_package_id"])
    supported = _supported(binding)
    if supported:
        if (
                body["outcome"] != "ROUTED_SUPPORTED_PROFILE" or
                body["reason"] is not None or
                body["writer_receipt_present"] is not True or
                not isinstance(body["write_receipt"], dict)):
            raise CausalProductApplicationRejected(
                "supported application result changed routing semantics")
        receipt = PRODUCT.validate_receipt(body["write_receipt"])
        receipt_body = receipt["body"]
        if (
                receipt_body["release_package"]["artifact_id"] !=
                    request["body"]["release_package_id"] or
                receipt_body["expected_previous_head_revision_id"] !=
                    request["body"]["expected_head_revision_id"]):
            raise CausalProductApplicationRejected(
                "supported application changed its exact writer receipt")
    else:
        if (
                body["outcome"] != "INDETERMINATE" or
                body["reason"] != "UNSUPPORTED_PROFILE_BRIDGE" or
                body["writer_receipt_present"] is not False or
                body["write_receipt"] is not None):
            raise CausalProductApplicationRejected(
                "unsupported application did not remain no-write")
    if exact["result_id"] != _content_id(
            RESULT_PREFIX, RESULT_TAG, body):
        raise CausalProductApplicationRejected(
            "application result address changed")
    return exact


def _build_result(request, binding, *, outcome, reason, receipt):
    request = validate_request(request)
    binding = _validate_binding(
        binding, request["body"]["release_package_id"])
    if receipt is not None:
        receipt = PRODUCT.validate_receipt(receipt)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "request": _copy_exact(request),
        "routing_binding": _copy_exact(binding),
        "outcome": outcome,
        "reason": reason,
        "writer_receipt_present": receipt is not None,
        "write_receipt": _copy_exact(receipt),
        "category_algebra_invoked_by_router": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return validate_result({
        "schema": RESULT_SCHEMA,
        "result_id": _content_id(RESULT_PREFIX, RESULT_TAG, body),
        "body": body,
    })


def execute(
        request, product_directory, release_archive_directory,
        *, _publication_observer=None):
    """Route one package; unsupported profiles stop after its exact root."""
    request = validate_request(request)
    try:
        binding = PRODUCT.RELEASE_PACKAGE.load_routing_binding(
            release_archive_directory,
            request["body"]["release_package_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalProductApplicationRejected(
            "application package routing root failed exact replay") from exc
    binding = _validate_binding(
        binding, request["body"]["release_package_id"])
    if not _supported(binding):
        return _build_result(
            request, binding, outcome="INDETERMINATE",
            reason="UNSUPPORTED_PROFILE_BRIDGE", receipt=None)
    receipt = PRODUCT.apply_release_package(
        product_directory, release_archive_directory,
        request["body"]["release_package_id"],
        expected_head_revision_id=request["body"][
            "expected_head_revision_id"],
        _publication_observer=_publication_observer)
    return _build_result(
        request, binding, outcome="ROUTED_SUPPORTED_PROFILE", reason=None,
        receipt=receipt)
