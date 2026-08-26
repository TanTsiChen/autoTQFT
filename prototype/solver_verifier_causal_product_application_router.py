"""Typed capability routing for causal-family and lane-neutral packages.

The caller supplies only content identities.  Each package declares its source
lane set and exact membership-profile domain in a small content-bound routing
view.  The legacy archive route retains its original descriptor; the
lane-neutral route reads only the exact package document before making a
capability decision:

* a domain consisting only of current scalar F/R profiles is delegated to the
  shared guarded writer, after a complete type-specific package replay;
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
import os

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import solver_verifier_causal_product_current_view as PRODUCT


REQUEST_SCHEMA = (
    "scientific-causal-product-application-request@v1-candidate")
RESULT_SCHEMA = (
    "scientific-causal-product-application-result@v1-candidate")
REQUEST_PREFIX = "causal-product-application-request-sha256-"
RESULT_PREFIX = "causal-product-application-result-sha256-"
REQUEST_TAG = "autotqft-causal-product-application-request@v1"
RESULT_TAG = "autotqft-causal-product-application-result@v1"
LANE_NEUTRAL_BINDING_SCHEMA = (
    "scientific-causal-product-lane-neutral-routing-binding@v1-candidate")
LANE_NEUTRAL_BINDING_PREFIX = (
    "causal-product-lane-neutral-routing-binding-sha256-")
LANE_NEUTRAL_BINDING_TAG = (
    "autotqft-causal-product-lane-neutral-routing-binding@v1")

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
    prefixes = (
        PRODUCT.RELEASE_PACKAGE.PACKAGE_PREFIX,
        PRODUCT.LANE_NEUTRAL_PACKAGE.PACKAGE_PREFIX)
    for prefix in prefixes:
        try:
            return PRODUCT._validate_prefixed_digest(
                value, prefix, "application release package identity")
        except (TypeError, ValueError):
            pass
    raise CausalProductApplicationRejected(
        "application release package identity is not a supported typed "
        "digest")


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


def _validate_bridge_domain(domain, label):
    fields = {
        "category_level", "categorical_profile", "mathematical_ruleset"}
    if not isinstance(domain, list) or not domain:
        raise CausalProductApplicationRejected(label + " is empty")
    for row in domain:
        if (
                not isinstance(row, dict) or set(row) != fields or
                any(not isinstance(row[field], str) or not row[field]
                    for field in fields)):
            raise CausalProductApplicationRejected(label + " changed shape")
    keys = [_bridge_key(row) for row in domain]
    if keys != sorted(keys) or len(keys) != len(set(keys)):
        raise CausalProductApplicationRejected(label + " is not canonical")
    return domain


def validate_lane_neutral_binding(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalProductApplicationRejected(
            "lane-neutral routing binding is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "binding_id", "body"} or
            exact["schema"] != LANE_NEUTRAL_BINDING_SCHEMA or
            not isinstance(exact["body"], dict)):
        raise CausalProductApplicationRejected(
            "lane-neutral routing binding envelope changed")
    body = exact["body"]
    fields = {
        "activation", "authority", "release_package", "source_lanes",
        "contained_membership_bridge_domain", "domain_derivation_rule",
        "package_document_exactly_validated",
        "full_package_replay_deferred_until_supported",
        "category_algebra_invoked_by_router", *_FALSE_AUTHORITY_FIELDS,
    }
    if (
            set(body) != fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["domain_derivation_rule"] !=
                "package-category-classes-exact-projection@v1" or
            body["package_document_exactly_validated"] is not True or
            body["full_package_replay_deferred_until_supported"] is not True or
            body["category_algebra_invoked_by_router"] is not False or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise CausalProductApplicationRejected(
            "lane-neutral routing binding crossed its claim boundary")
    try:
        PRODUCT._validate_reference(
            body["release_package"], PRODUCT.LANE_NEUTRAL_PACKAGE.SCHEMA,
            "lane-neutral routing source package")
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalProductApplicationRejected(
            "lane-neutral routing package reference is invalid") from exc
    lanes = body["source_lanes"]
    if (
            not isinstance(lanes, list) or not lanes or
            lanes != sorted(lanes) or len(lanes) != len(set(lanes)) or
            any(lane not in PRODUCT._LANES for lane in lanes)):
        raise CausalProductApplicationRejected(
            "lane-neutral routing source lanes changed")
    _validate_bridge_domain(
        body["contained_membership_bridge_domain"],
        "lane-neutral routing domain")
    if exact["binding_id"] != _content_id(
            LANE_NEUTRAL_BINDING_PREFIX,
            LANE_NEUTRAL_BINDING_TAG, body):
        raise CausalProductApplicationRejected(
            "lane-neutral routing binding address changed")
    return exact


def _validate_binding(binding, package_id):
    try:
        if (
                isinstance(binding, dict) and
                binding.get("schema") == LANE_NEUTRAL_BINDING_SCHEMA):
            exact = validate_lane_neutral_binding(binding)
            selected_id = exact["body"]["release_package"]["artifact_id"]
        else:
            exact = PRODUCT.RELEASE_PACKAGE.validate_routing_binding(binding)
            selected_id = exact["release_package_id"]
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, CausalProductApplicationRejected):
            raise
        raise CausalProductApplicationRejected(
            "application package routing binding is invalid") from exc
    if selected_id != package_id:
        raise CausalProductApplicationRejected(
            "application routing binding names another package")
    return exact


def _supported(binding):
    if binding["schema"] == LANE_NEUTRAL_BINDING_SCHEMA:
        body = binding["body"]
        domain_rows = body["contained_membership_bridge_domain"]
        package_schema = body["release_package"]["artifact_schema"]
        lanes_supported = bool(body["source_lanes"]) and set(
            body["source_lanes"]).issubset(PRODUCT._LANES)
        expected_schema = PRODUCT.LANE_NEUTRAL_PACKAGE.SCHEMA
    else:
        descriptor = binding["routing_descriptor"]["body"]
        domain_rows = descriptor["contained_membership_bridge_domain"]
        package_schema = binding["release_package_schema"]
        lanes_supported = descriptor["source_lane"] == "category_coordinates"
        expected_schema = PRODUCT.RELEASE_PACKAGE.SCHEMA
    domain = frozenset(_bridge_key(row) for row in domain_rows)
    return (
        package_schema == expected_schema and lanes_supported and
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
        if binding["schema"] == LANE_NEUTRAL_BINDING_SCHEMA:
            if receipt_body["release_package"] != binding["body"][
                    "release_package"]:
                raise CausalProductApplicationRejected(
                    "lane-neutral application changed its source package")
        elif receipt_body["release_package"]["artifact_schema"] != (
                PRODUCT.RELEASE_PACKAGE.SCHEMA):
            raise CausalProductApplicationRejected(
                "legacy application changed its source package profile")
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


def _lane_neutral_routing_binding_from_package(package):
    try:
        package = PRODUCT.LANE_NEUTRAL_PACKAGE.validate_package(
            package)
        reference = PRODUCT.LANE_NEUTRAL_PACKAGE.package_reference(package)
    except Exception as exc:
        raise CausalProductApplicationRejected(
            "lane-neutral routing package root is invalid") from exc
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "release_package": _copy_exact(reference),
        "source_lanes": _copy_exact(package["body"]["source_lanes"]),
        "contained_membership_bridge_domain": _copy_exact(
            package["body"]["contained_membership_bridge_domain"]),
        "domain_derivation_rule":
            "package-category-classes-exact-projection@v1",
        "package_document_exactly_validated": True,
        "full_package_replay_deferred_until_supported": True,
        "category_algebra_invoked_by_router": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return validate_lane_neutral_binding({
        "schema": LANE_NEUTRAL_BINDING_SCHEMA,
        "binding_id": _content_id(
            LANE_NEUTRAL_BINDING_PREFIX,
            LANE_NEUTRAL_BINDING_TAG, body),
        "body": body,
    })


def lane_neutral_routing_binding(projection):
    """Project one already validated package root to a routing binding."""
    projection_type = (
        PRODUCT.LANE_NEUTRAL_PROJECTION.
        LaneNeutralFactorizedSiblingsA1ProductProjection)
    if type(projection) is not projection_type:
        raise CausalProductApplicationRejected(
            "lane-neutral routing requires an exact product projection")
    try:
        PRODUCT.LANE_NEUTRAL_PROJECTION._require_callpoints()
        package = projection.source_release_package_document
        binding = _lane_neutral_routing_binding_from_package(package)
    except Exception as exc:
        if isinstance(exc, CausalProductApplicationRejected):
            raise
        raise CausalProductApplicationRejected(
            "lane-neutral routing projection is invalid") from exc
    if binding["body"]["release_package"] != (
            projection.source_release_package):
        raise CausalProductApplicationRejected(
            "lane-neutral routing projection changed its package root")
    return binding


def load_lane_neutral_routing_binding(archive_directory, package_id):
    """Read only the exact package object; do not resolve its closure yet."""
    _validate_package_id(package_id)
    if not package_id.startswith(
            PRODUCT.LANE_NEUTRAL_PACKAGE.PACKAGE_PREFIX):
        raise CausalProductApplicationRejected(
            "lane-neutral routing selected a legacy package address")
    archive = os.path.abspath(archive_directory)
    objects = os.path.join(archive, "objects")
    if (
            os.path.islink(archive) or not os.path.isdir(archive) or
            os.path.islink(objects) or not os.path.isdir(objects)):
        raise CausalProductApplicationRejected(
            "lane-neutral application archive layout is unavailable")
    try:
        raw = ARCHIVE._read_regular(
            ARCHIVE._object_path(objects, package_id),
            "lane-neutral application package root")
        package = PRODUCT.LANE_NEUTRAL_PACKAGE.loads_package(raw)
    except Exception as exc:
        raise CausalProductApplicationRejected(
            "lane-neutral application package root failed exact replay") \
            from exc
    if (
            CI.canonical_bytes(package) != raw or
            package["package_id"] != package_id):
        raise CausalProductApplicationRejected(
            "lane-neutral application package root changed exact bytes")
    return _lane_neutral_routing_binding_from_package(package)


def execute(
        request, product_directory, release_archive_directory,
        *, _publication_observer=None):
    """Route one package; unsupported profiles stop after its exact root."""
    request = validate_request(request)
    if not request["body"]["release_package_id"].startswith(
            PRODUCT.RELEASE_PACKAGE.PACKAGE_PREFIX):
        raise CausalProductApplicationRejected(
            "lane-neutral packages require the closed-archive route")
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


def execute_lane_neutral_archive(
        request, product_directory, release_archive_directory, manifest_id,
        *, _publication_observer=None):
    """Route one package root, then resolve its complete closure before write."""
    request = validate_request(request)
    if not request["body"]["release_package_id"].startswith(
            PRODUCT.LANE_NEUTRAL_PACKAGE.PACKAGE_PREFIX):
        raise CausalProductApplicationRejected(
            "legacy packages require the archive routing route")
    binding = load_lane_neutral_routing_binding(
        release_archive_directory,
        request["body"]["release_package_id"])
    binding = _validate_binding(
        binding, request["body"]["release_package_id"])
    if not _supported(binding):
        return _build_result(
            request, binding, outcome="INDETERMINATE",
            reason="UNSUPPORTED_PROFILE_BRIDGE", receipt=None)
    try:
        registry = (
            PRODUCT.LANE_NEUTRAL_PACKAGE.
            compile_release_package_profile_registry_candidate())
        closure = ARCHIVE.DurableClosureArchiveSession(registry).load(
            release_archive_directory, manifest_id)
        if closure.root_ids != (
                request["body"]["release_package_id"],):
            raise ValueError("selected closure has another package root")
        resolved = (
            PRODUCT.LANE_NEUTRAL_PACKAGE.open_resolved_release_package(
                closure))
        projection = (
            PRODUCT.LANE_NEUTRAL_PROJECTION.project_release_package(
                resolved))
    except Exception as exc:
        raise CausalProductApplicationRejected(
            "supported lane-neutral package failed complete physical replay") \
            from exc
    if lane_neutral_routing_binding(projection) != binding:
        raise CausalProductApplicationRejected(
            "full lane-neutral replay changed the routed package root")
    receipt = PRODUCT.apply_lane_neutral_release_package_projection(
        product_directory, projection,
        expected_head_revision_id=request["body"][
            "expected_head_revision_id"],
        _publication_observer=_publication_observer)
    return _build_result(
        request, binding, outcome="ROUTED_SUPPORTED_PROFILE", reason=None,
        receipt=receipt)
