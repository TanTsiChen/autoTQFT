"""Proposal-only implementation of ADR 0036 / ``SYM-CAN-I1``.

This module models the claim-calibrated successor without changing any current
product entrypoint.  It separates:

* complete N validity;
* exact canonical based-ring identity; and
* the stronger pullback plus complete ``Aut(N)`` equivalence context.

The exhaustive and LRAT-development adapters are replaceable exact methods.
Their outputs have no release, writer, claim-admission, or product authority.
The LRAT adapter performs the Python reconstruction/replay only; a future
released certificate method must consume the independently admitted E3 record
rather than self-promoting this development result.
"""

import hashlib
import itertools

import atlas_n_primary_artifact as N_ARTIFACT
import based_ring_canonical_lrat as LRAT
import based_ring_canonical_sat as SAT
import canonical_identity as CI
import identity_domain_registry as IDR
import kb_identity_v2 as K2


N_VALIDITY_SCHEMA = "n-validity-admission@proposal-v1"
ROUTE_RESULT_SCHEMA = "based-ring-exact-route-result@proposal-v1"
CANONICAL_ADMISSION_SCHEMA = (
    "based-ring-canonical-identity-admission@proposal-v1")
EQUIVALENCE_CONTEXT_SCHEMA = "based-ring-equivalence-context@proposal-v1"
SUBJECT_RESOLUTION_SCHEMA = "based-ring-subject-resolution@proposal-v1"
ROUTE_REQUEST_SCHEMA = "based-ring-exact-route-request@proposal-v1"
ROUTE_EXECUTION_SCHEMA = "based-ring-exact-route-execution@proposal-v1"

EXHAUSTIVE_ROUTE = "legacy-exhaustive-relabeling@v1"
LRAT_DEVELOPMENT_ROUTE = "lrat-certificate-python-replay@proposal-v2"
REGISTERED_PROPOSAL_ROUTES = (
    EXHAUSTIVE_ROUTE,
    LRAT_DEVELOPMENT_ROUTE,
)

REQUIRED_ROUTE_MODE = "required_route"
ANY_EXACT_ROUTE_MODE = "any_released_exact_route"
DIFFERENTIAL_ROUTE_MODE = "differential_routes"
ROUTE_MODES = (
    REQUIRED_ROUTE_MODE,
    ANY_EXACT_ROUTE_MODE,
    DIFFERENTIAL_ROUTE_MODE,
)

LEGACY_PRIMARY_SELECTOR = "legacy-exhaustive-primary@v1"
AUTOMORPHISM_REPRESENTATION = (
    "complete-canonical-label-image-permutations@v1")

PROPOSAL_AUTHORITY = (
    "proposal_only_no_rule_release_no_writer_no_product_authority")

_N_VALIDITY_DOMAIN = "autotqft.proposal.n-validity-admission@v1"
_ROUTE_RESULT_DOMAIN = "autotqft.proposal.based-ring-exact-route-result@v1"
_CANONICAL_ADMISSION_DOMAIN = (
    "autotqft.proposal.based-ring-canonical-identity-admission@v1")
_EQUIVALENCE_CONTEXT_DOMAIN = (
    "autotqft.proposal.based-ring-equivalence-context@v1")
_SUBJECT_RESOLUTION_DOMAIN = (
    "autotqft.proposal.based-ring-subject-resolution@v1")

_BASED_RING_PROFILE = {
    "object_kind": "based_ring",
    "identity_profile": K2.BASED_RING_KEY_SCHEMA,
    "equivalence_ruleset": K2.BASED_RING_CANONICALIZATION,
}
_IDENTITY_REGISTRY = IDR.load_registry(
    IDR.proposal_registry_path(),
    expected_sha256=K2.IDENTITY_DOMAIN_REGISTRY_SHA256)


class RouteUnresolved(RuntimeError):
    """An exact method did not complete and issued no scientific verdict."""


class RouteEvidenceRejected(ValueError):
    """A completed evidence validator rejected one exact-route package."""


class ExactRouteDisagreement(RuntimeError):
    """Two completed exact methods disagree on their normalized result."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _mint(domain, namespace, payload):
    return CI.mint_identity(domain, namespace, payload)


def _validate_identity(identity, domain, namespace):
    CI.validate_identity(
        identity, expected_domain=domain, expected_namespace=namespace)
    return identity


def _require_exact_fields(document, fields, schema):
    if (
            not isinstance(document, dict) or
            set(document) != set(fields) or
            document.get("schema") != schema):
        raise ValueError("invalid %s document" % schema)
    return document


def _logical_problem(logical_identity):
    N_ARTIFACT.validate_logical_presentation_identity(logical_identity)
    payload = logical_identity["payload"]
    labels = list(payload["basis_labels"])
    rank = len(labels)
    rows = []
    for left in range(rank):
        for right in range(rank):
            for target in range(rank):
                value = payload["coefficients"][
                    (left * rank + right) * rank + target]
                if value:
                    rows.append([
                        labels[left], labels[right], labels[target], value])
    problem = SAT.prepare_problem(
        labels, payload["unit_label"], rows)
    derived_dual = [labels[index] for index in problem.dual]
    if derived_dual != payload["dual_labels"]:
        raise ValueError(
            "logical N explicit duality differs from the complete tensor")
    return problem, rows


def _decode_label_mapping(problem, raw):
    positions = {label: index for index, label in enumerate(problem.labels)}
    if (
            not isinstance(raw, list) or len(raw) != problem.rank or
            any(not isinstance(label, str) or label not in positions
                for label in raw)):
        raise ValueError("invalid target-to-source label mapping")
    mapping = tuple(positions[label] for label in raw)
    if not problem.is_admissible(mapping):
        raise ValueError("target-to-source mapping is inadmissible")
    return mapping


def _mapping_labels(problem, mapping):
    return [problem.labels[index] for index in mapping]


def _legacy_exhaustive_mappings(problem):
    """Yield exactly the mapping order of the current exhaustive canonicalizer."""
    nonunit = [
        source for source in range(problem.rank)
        if source != problem.unit_index
    ]
    self_dual = [
        source for source in nonunit
        if problem.dual[source] == source
    ]
    dual_pairs = [
        (source, problem.dual[source])
        for source in nonunit
        if source < problem.dual[source]
    ]
    if len(self_dual) + 2 * len(dual_pairs) != len(nonunit):
        raise AssertionError("dual-orbit partition is incomplete")
    target_self_dual = tuple(range(1, 1 + len(self_dual)))
    first_pair = 1 + len(self_dual)
    target_pairs = tuple(
        (first_pair + 2 * index, first_pair + 2 * index + 1)
        for index in range(len(dual_pairs))
    )
    for self_targets in itertools.permutations(target_self_dual):
        for pair_order in itertools.permutations(range(len(target_pairs))):
            for orientation in range(1 << len(dual_pairs)):
                source_to_target = {problem.unit_index: 0}
                source_to_target.update(zip(self_dual, self_targets))
                for index, (left, right) in enumerate(dual_pairs):
                    target_left, target_right = target_pairs[
                        pair_order[index]]
                    if (orientation >> index) & 1:
                        target_left, target_right = target_right, target_left
                    source_to_target[left] = target_left
                    source_to_target[right] = target_right
                mapping = [None] * problem.rank
                for source, target in source_to_target.items():
                    mapping[target] = source
                if any(source is None for source in mapping):
                    raise AssertionError(
                        "legacy exhaustive mapping is incomplete")
                yield tuple(mapping)


def _legacy_mapping_key(problem, mapping):
    """Return the nested-loop key without repeating the factorial sweep."""
    mapping = tuple(mapping)
    if not problem.is_admissible(mapping):
        raise ValueError("legacy primary candidate is inadmissible")
    source_to_target = [None] * problem.rank
    for target, source in enumerate(mapping):
        source_to_target[source] = target
    nonunit = [
        source for source in range(problem.rank)
        if source != problem.unit_index
    ]
    self_dual = [
        source for source in nonunit
        if problem.dual[source] == source
    ]
    dual_pairs = [
        (source, problem.dual[source])
        for source in nonunit
        if source < problem.dual[source]
    ]
    first_pair = 1 + len(self_dual)
    target_pairs = tuple(
        (first_pair + 2 * index, first_pair + 2 * index + 1)
        for index in range(len(dual_pairs))
    )
    target_pair_position = {
        frozenset(pair): index for index, pair in enumerate(target_pairs)
    }
    pair_order = []
    orientation = 0
    for index, (left, right) in enumerate(dual_pairs):
        images = (
            source_to_target[left], source_to_target[right])
        pair_index = target_pair_position.get(frozenset(images))
        if pair_index is None:
            raise ValueError("mapping does not preserve the target dual layout")
        pair_order.append(pair_index)
        if images[0] == target_pairs[pair_index][1]:
            orientation |= 1 << index
    return (
        tuple(source_to_target[source] for source in self_dual),
        tuple(pair_order),
        orientation,
    )


def _normalize_witnesses(
        problem, candidate, evidence_primary, minimizers,
        expected_payload=None):
    candidate = tuple(candidate)
    evidence_primary = tuple(evidence_primary)
    minimizers = tuple(tuple(mapping) for mapping in minimizers)
    if (
            minimizers != tuple(sorted(set(minimizers))) or
            evidence_primary not in minimizers or
            any(problem.cell_vector(mapping) != candidate
                for mapping in minimizers)):
        raise ValueError("route did not supply a complete canonical witness set")
    payload = SAT.canonical_payload_from_solution(
        problem, candidate, evidence_primary, minimizers)
    if (
            expected_payload is not None and
            CI.canonical_bytes(payload) !=
                CI.canonical_bytes(expected_payload)):
        raise ValueError("route canonical payload differs from exact witnesses")
    return payload, minimizers


def _route_result_payload(
        logical_identity, route, payload, evidence_primary, minimizers,
        evidence_binding):
    return {
        "schema": ROUTE_RESULT_SCHEMA,
        "authority": PROPOSAL_AUTHORITY,
        "route": route,
        "logical_presentation": _copy_exact(logical_identity),
        "canonical_payload": _copy_exact(payload),
        "evidence_local_primary_target_to_source_labels": [
            str(label) for label in evidence_primary],
        "complete_minimizer_target_to_source_labels": [
            [str(label) for label in mapping]
            for mapping in minimizers
        ],
        "evidence_binding": _copy_exact(evidence_binding),
        "released_authority": False,
        "product_authority": False,
    }


def validate_route_result_envelope(route_result):
    _validate_identity(
        route_result, _ROUTE_RESULT_DOMAIN, "CR")
    payload = _require_exact_fields(
        route_result["payload"], {
            "schema", "authority", "route", "logical_presentation",
            "canonical_payload",
            "evidence_local_primary_target_to_source_labels",
            "complete_minimizer_target_to_source_labels",
            "evidence_binding", "released_authority", "product_authority",
        }, ROUTE_RESULT_SCHEMA)
    if (
            payload["authority"] != PROPOSAL_AUTHORITY or
            payload["route"] not in REGISTERED_PROPOSAL_ROUTES or
            payload["released_authority"] is not False or
            payload["product_authority"] is not False):
        raise ValueError("exact route result acquired unsupported authority")
    problem, _rows = _logical_problem(payload["logical_presentation"])
    primary = _decode_label_mapping(
        problem,
        payload["evidence_local_primary_target_to_source_labels"])
    minimizers = tuple(
        _decode_label_mapping(problem, mapping)
        for mapping in payload[
            "complete_minimizer_target_to_source_labels"])
    normalized, _ = _normalize_witnesses(
        problem,
        payload["canonical_payload"].get("canonical_cell_vector", []),
        primary,
        minimizers,
        expected_payload=payload["canonical_payload"])
    if normalized["automorphism_order"] != len(minimizers):
        raise ValueError("canonical automorphism order is not exact")
    return route_result


def build_exhaustive_route_result(logical_identity):
    """Complete the current finite mapping sweep exactly once."""
    problem, _rows = _logical_problem(logical_identity)
    best = None
    primary = None
    minimizers = []
    relabeling_count = 0
    for mapping in _legacy_exhaustive_mappings(problem):
        relabeling_count += 1
        vector = problem.cell_vector(mapping)
        if best is None or vector < best:
            best = vector
            primary = mapping
            minimizers = [mapping]
        elif vector == best:
            minimizers.append(mapping)
    if best is None or primary is None:
        raise AssertionError("exhaustive route found no admissible mapping")
    minimizers = tuple(sorted(minimizers))
    payload, minimizers = _normalize_witnesses(
        problem, best, primary, minimizers)
    route_payload = _route_result_payload(
        logical_identity,
        EXHAUSTIVE_ROUTE,
        payload,
        _mapping_labels(problem, primary),
        tuple(_mapping_labels(problem, mapping) for mapping in minimizers),
        {
            "profile": "complete-duality-compatible-relabeling-cover@v1",
            "relabeling_count": relabeling_count,
            "cover_exhausted": True,
            "resource_outcome_is_verdict": False,
        })
    result = _mint(_ROUTE_RESULT_DOMAIN, "CR", route_payload)
    validate_route_result_envelope(result)
    return result


def _certificate_matches_logical(problem, certificate):
    source = certificate["source_presentation"]
    certificate_problem = SAT.prepare_problem(
        source["labels"], source["unit"], source["N"])
    if (
            certificate_problem.labels != problem.labels or
            certificate_problem.unit_index != problem.unit_index or
            certificate_problem.dual != problem.dual or
            dict(certificate_problem.coefficient_map) !=
                dict(problem.coefficient_map)):
        raise RouteEvidenceRejected(
            "certificate source does not reconstruct the same logical N")
    return certificate_problem


def build_lrat_development_route_result(
        logical_identity, certificate, artifact_directory):
    """Replay proposal-v2 in Python and normalize it without E3 authority."""
    problem, _rows = _logical_problem(logical_identity)
    try:
        LRAT.validate_certificate_bundle(certificate, artifact_directory)
    except LRAT.LratEvidenceRejected as exc:
        raise RouteEvidenceRejected(
            "LRAT evidence validator rejected the certificate package") \
            from exc
    certificate_problem = _certificate_matches_logical(problem, certificate)
    primary = _decode_label_mapping(
        certificate_problem,
        certificate["primary_target_to_source_labels"])
    minimizers = tuple(
        _decode_label_mapping(certificate_problem, mapping)
        for mapping in certificate[
            "complete_minimizer_target_to_source_labels"])
    payload, minimizers = _normalize_witnesses(
        certificate_problem,
        certificate["canonical_payload"]["canonical_cell_vector"],
        primary,
        minimizers,
        expected_payload=certificate["canonical_payload"])
    certificate_sha256 = hashlib.sha256(
        CI.canonical_bytes(certificate)).hexdigest()
    route_payload = _route_result_payload(
        logical_identity,
        LRAT_DEVELOPMENT_ROUTE,
        payload,
        _mapping_labels(certificate_problem, primary),
        tuple(
            _mapping_labels(certificate_problem, mapping)
            for mapping in minimizers),
        {
            "profile": "python-full-lrat-reconstruction-development@v1",
            "certificate_sha256": certificate_sha256,
            "canonical_payload_sha256": certificate[
                "canonical_payload_sha256"],
            "statements": _copy_exact(certificate["statements"]),
            "python_replay_completed": True,
            "independent_julia_replay_admitted": False,
            "reference_replay_admitted": False,
            "assurance_level_3_admitted": False,
        })
    result = _mint(_ROUTE_RESULT_DOMAIN, "CR", route_payload)
    validate_route_result_envelope(result)
    return result


def replay_route_result(
        route_result, *, certificate=None, artifact_directory=None):
    """Re-execute one exact method before issuing an admission candidate."""
    validate_route_result_envelope(route_result)
    payload = route_result["payload"]
    if payload["route"] == EXHAUSTIVE_ROUTE:
        expected = build_exhaustive_route_result(
            payload["logical_presentation"])
    elif payload["route"] == LRAT_DEVELOPMENT_ROUTE:
        if certificate is None or artifact_directory is None:
            raise RouteUnresolved(
                "LRAT route evidence is unavailable for replay")
        expected = build_lrat_development_route_result(
            payload["logical_presentation"], certificate,
            artifact_directory)
    else:
        raise ValueError("unregistered exact route")
    if not CI.compare_identity_for_write(route_result, expected):
        raise ValueError("exact route result differs from fresh replay")
    return route_result


def build_n_validity_admission(logical_identity):
    """Replay the two exact N checkers without canonicalizing or minting."""
    N_ARTIFACT.validate_logical_presentation_identity(logical_identity)
    logical_payload = logical_identity["payload"]
    ordinary = N_ARTIFACT._ordinary_replay(logical_payload)
    independent = N_ARTIFACT.INDEPENDENT.replay(logical_payload)
    ordinary_valid = ordinary["outcome"] == "PROVED"
    independent_valid = independent["outcome"] == "PROVED"
    if ordinary_valid != independent_valid:
        raise RuntimeError("independent N-validity replays disagree")
    payload = {
        "schema": N_VALIDITY_SCHEMA,
        "authority": PROPOSAL_AUTHORITY,
        "logical_presentation": _copy_exact(logical_identity),
        "profile": "BasedRingProfile@v1",
        "ordinary_replay": ordinary,
        "independent_replay": independent,
        "outcome": "PROVED_VALID" if ordinary_valid else "PROVED_INVALID",
        "semantic_subject": None,
        "canonicalization_premise": None,
        "released_authority": False,
        "product_authority": False,
    }
    result = _mint(_N_VALIDITY_DOMAIN, "NV", payload)
    validate_n_validity_admission_envelope(result)
    return result


def validate_n_validity_admission_envelope(admission):
    _validate_identity(admission, _N_VALIDITY_DOMAIN, "NV")
    payload = _require_exact_fields(
        admission["payload"], {
            "schema", "authority", "logical_presentation", "profile",
            "ordinary_replay", "independent_replay", "outcome",
            "semantic_subject", "canonicalization_premise",
            "released_authority", "product_authority",
        }, N_VALIDITY_SCHEMA)
    N_ARTIFACT.validate_logical_presentation_identity(
        payload["logical_presentation"])
    if (
            payload["authority"] != PROPOSAL_AUTHORITY or
            payload["profile"] != "BasedRingProfile@v1" or
            payload["outcome"] not in {"PROVED_VALID", "PROVED_INVALID"} or
            payload["semantic_subject"] is not None or
            payload["canonicalization_premise"] is not None or
            payload["released_authority"] is not False or
            payload["product_authority"] is not False):
        raise ValueError("N-validity admission crossed its authority boundary")
    ordinary_valid = payload["ordinary_replay"].get("outcome") == "PROVED"
    independent_valid = (
        payload["independent_replay"].get("outcome") == "PROVED")
    if (
            ordinary_valid != independent_valid or
            (payload["outcome"] == "PROVED_VALID") != ordinary_valid):
        raise ValueError("N-validity admission outcomes disagree")
    return admission


def replay_n_validity_admission(admission):
    validate_n_validity_admission_envelope(admission)
    expected = build_n_validity_admission(
        admission["payload"]["logical_presentation"])
    if not CI.compare_identity_for_write(admission, expected):
        raise ValueError("N-validity admission differs from fresh replay")
    return admission


def build_canonical_identity_admission(route_result):
    """Issue a proposal admission after the exact route has been replayed."""
    validate_route_result_envelope(route_result)
    route_payload = route_result["payload"]
    payload = {
        "schema": CANONICAL_ADMISSION_SCHEMA,
        "authority": PROPOSAL_AUTHORITY,
        "logical_presentation": _copy_exact(
            route_payload["logical_presentation"]),
        "canonical_payload": _copy_exact(
            route_payload["canonical_payload"]),
        "supporting_route_result_id": route_result["id"],
        "supporting_route": route_payload["route"],
        "equivalence_context_required_for_n_subject": False,
        "released_authority": False,
        "product_authority": False,
    }
    result = _mint(_CANONICAL_ADMISSION_DOMAIN, "CA", payload)
    validate_canonical_identity_admission_envelope(result)
    return result


def validate_canonical_identity_admission_envelope(admission):
    _validate_identity(admission, _CANONICAL_ADMISSION_DOMAIN, "CA")
    payload = _require_exact_fields(
        admission["payload"], {
            "schema", "authority", "logical_presentation",
            "canonical_payload", "supporting_route_result_id",
            "supporting_route", "equivalence_context_required_for_n_subject",
            "released_authority", "product_authority",
        }, CANONICAL_ADMISSION_SCHEMA)
    N_ARTIFACT.validate_logical_presentation_identity(
        payload["logical_presentation"])
    canonical = payload["canonical_payload"]
    if (
            payload["authority"] != PROPOSAL_AUTHORITY or
            payload["supporting_route"] not in REGISTERED_PROPOSAL_ROUTES or
            not isinstance(payload["supporting_route_result_id"], str) or
            canonical.get("schema") != K2.BASED_RING_KEY_SCHEMA or
            canonical.get("canonicalization") !=
                K2.BASED_RING_CANONICALIZATION or
            not isinstance(canonical.get("automorphism_order"), int) or
            isinstance(canonical.get("automorphism_order"), bool) or
            canonical["automorphism_order"] <= 0 or
            payload["equivalence_context_required_for_n_subject"] is not
                False or
            payload["released_authority"] is not False or
            payload["product_authority"] is not False):
        raise ValueError("invalid canonical-identity admission boundary")
    CI.canonical_bytes(canonical)
    return admission


def _inverse_permutation(mapping):
    inverse = [None] * len(mapping)
    for source, target in enumerate(mapping):
        if not isinstance(target, int) or not 0 <= target < len(mapping):
            raise ValueError("invalid permutation")
        if inverse[target] is not None:
            raise ValueError("permutation is not injective")
        inverse[target] = source
    if any(value is None for value in inverse):
        raise ValueError("permutation is not surjective")
    return tuple(inverse)


def _compose_permutations(left, right):
    return tuple(left[right[index]] for index in range(len(left)))


def normalized_equivalence_context_fields(
        problem, canonical_payload, minimizers):
    """Derive the route-independent pullback and complete Aut(N) action."""
    candidate = tuple(canonical_payload["canonical_cell_vector"])
    minimizers = tuple(tuple(mapping) for mapping in minimizers)
    if (
            not minimizers or
            minimizers != tuple(sorted(set(minimizers))) or
            any(problem.cell_vector(mapping) != candidate
                for mapping in minimizers)):
        raise ValueError("invalid complete minimizer set for equivalence context")
    legacy_primary = min(
        minimizers, key=lambda mapping: _legacy_mapping_key(problem, mapping))
    primary_inverse = [None] * problem.rank
    for target, source in enumerate(legacy_primary):
        primary_inverse[source] = target
    if any(target is None for target in primary_inverse):
        raise AssertionError("legacy primary has no inverse")
    automorphisms = tuple(sorted(set(
        tuple(primary_inverse[source] for source in mapping)
        for mapping in minimizers
    )))
    if len(automorphisms) != canonical_payload["automorphism_order"]:
        raise ValueError("derived automorphism set has the wrong order")
    canonical_problem = SAT.prepare_problem(
        canonical_payload["labels"], canonical_payload["unit"],
        canonical_payload["N"])
    identity = tuple(range(problem.rank))
    if identity not in automorphisms:
        raise ValueError("derived automorphism set omits the identity")
    if any(
            not canonical_problem.is_admissible(mapping) or
            canonical_problem.cell_vector(mapping) != candidate
            for mapping in automorphisms):
        raise ValueError("derived permutation does not preserve canonical N")
    automorphism_set = set(automorphisms)
    if any(
            _compose_permutations(left, right) not in automorphism_set
            for left in automorphisms for right in automorphisms):
        raise ValueError("derived automorphism set is not closed")
    if any(
            _inverse_permutation(mapping) not in automorphism_set
            for mapping in automorphisms):
        raise ValueError("derived automorphism set omits an inverse")
    canonical_labels = canonical_payload["labels"]
    return {
        "selector": LEGACY_PRIMARY_SELECTOR,
        "canonical_to_source_labels": _mapping_labels(
            problem, legacy_primary),
        "automorphism_representation": AUTOMORPHISM_REPRESENTATION,
        "canonical_label_image_permutations": [
            [canonical_labels[index] for index in mapping]
            for mapping in automorphisms
        ],
    }


def _derive_equivalence_context_fields(route_result):
    validate_route_result_envelope(route_result)
    route_payload = route_result["payload"]
    problem, _rows = _logical_problem(route_payload["logical_presentation"])
    minimizers = tuple(
        _decode_label_mapping(problem, mapping)
        for mapping in route_payload[
            "complete_minimizer_target_to_source_labels"])
    return normalized_equivalence_context_fields(
        problem, route_payload["canonical_payload"], minimizers)


def build_equivalence_context(route_result, canonical_admission):
    """Derive the stronger F/R equivalence input without changing N identity."""
    validate_route_result_envelope(route_result)
    validate_canonical_identity_admission_envelope(canonical_admission)
    route_payload = route_result["payload"]
    admission_payload = canonical_admission["payload"]
    if (
            admission_payload["supporting_route_result_id"] !=
                route_result["id"] or
            not CI.compare_identity_for_write(
                admission_payload["logical_presentation"],
                route_payload["logical_presentation"]) or
            CI.canonical_bytes(admission_payload["canonical_payload"]) !=
                CI.canonical_bytes(route_payload["canonical_payload"])):
        raise ValueError("canonical admission and route result do not match")
    fields = _derive_equivalence_context_fields(route_result)
    payload = {
        "schema": EQUIVALENCE_CONTEXT_SCHEMA,
        "authority": PROPOSAL_AUTHORITY,
        "logical_presentation": _copy_exact(
            route_payload["logical_presentation"]),
        "canonical_payload": _copy_exact(
            route_payload["canonical_payload"]),
        **fields,
        "required_for_n_subject": False,
        "required_for_complete_f_or_fr_quotient": True,
        "released_authority": False,
        "product_authority": False,
    }
    result = _mint(_EQUIVALENCE_CONTEXT_DOMAIN, "EC", payload)
    validate_equivalence_context_envelope(result)
    return result


def validate_equivalence_context_envelope(context):
    _validate_identity(context, _EQUIVALENCE_CONTEXT_DOMAIN, "EC")
    payload = _require_exact_fields(
        context["payload"], {
            "schema", "authority", "logical_presentation",
            "canonical_payload", "selector", "canonical_to_source_labels",
            "automorphism_representation",
            "canonical_label_image_permutations", "required_for_n_subject",
            "required_for_complete_f_or_fr_quotient",
            "released_authority", "product_authority",
        }, EQUIVALENCE_CONTEXT_SCHEMA)
    N_ARTIFACT.validate_logical_presentation_identity(
        payload["logical_presentation"])
    canonical_payload = payload["canonical_payload"]
    canonical_labels = canonical_payload.get("labels")
    permutations = payload["canonical_label_image_permutations"]
    if (
            payload["authority"] != PROPOSAL_AUTHORITY or
            payload["selector"] != LEGACY_PRIMARY_SELECTOR or
            payload["automorphism_representation"] !=
                AUTOMORPHISM_REPRESENTATION or
            not isinstance(canonical_labels, list) or
            not isinstance(permutations, list) or not permutations or
            any(
                not isinstance(mapping, list) or
                len(mapping) != len(canonical_labels) or
                set(mapping) != set(canonical_labels)
                for mapping in permutations) or
            [tuple(row) for row in permutations] !=
                sorted({tuple(row) for row in permutations}) or
            len(permutations) !=
                canonical_payload.get("automorphism_order") or
            payload["required_for_n_subject"] is not False or
            payload["required_for_complete_f_or_fr_quotient"] is not True or
            payload["released_authority"] is not False or
            payload["product_authority"] is not False):
        raise ValueError("invalid based-ring equivalence context")
    logical_problem, _rows = _logical_problem(payload["logical_presentation"])
    primary = _decode_label_mapping(
        logical_problem, payload["canonical_to_source_labels"])
    candidate = tuple(canonical_payload.get("canonical_cell_vector", []))
    if logical_problem.cell_vector(primary) != candidate:
        raise ValueError("equivalence-context pullback misses canonical N")
    canonical_problem = SAT.prepare_problem(
        canonical_labels, canonical_payload.get("unit"),
        canonical_payload.get("N"))
    canonical_positions = {
        label: index for index, label in enumerate(canonical_labels)}
    numeric = tuple(
        tuple(canonical_positions[label] for label in mapping)
        for mapping in permutations)
    numeric_set = set(numeric)
    identity = tuple(range(len(canonical_labels)))
    if (
            identity not in numeric_set or
            any(
                not canonical_problem.is_admissible(mapping) or
                canonical_problem.cell_vector(mapping) != candidate
                for mapping in numeric) or
            any(
                _compose_permutations(left, right) not in numeric_set
                for left in numeric for right in numeric) or
            any(_inverse_permutation(mapping) not in numeric_set
                for mapping in numeric)):
        raise ValueError("equivalence context is not the exact Aut(N) action")
    return context


def resolve_based_ring_subject(validity_admission, canonical_admission):
    """Mint the unchanged based-ring identity from the two lower admissions."""
    validate_n_validity_admission_envelope(validity_admission)
    validate_canonical_identity_admission_envelope(canonical_admission)
    validity_payload = validity_admission["payload"]
    canonical_payload = canonical_admission["payload"]
    if validity_payload["outcome"] != "PROVED_VALID":
        raise ValueError("proved-invalid N presentation has no subject")
    if not CI.compare_identity_for_write(
            validity_payload["logical_presentation"],
            canonical_payload["logical_presentation"]):
        raise ValueError("validity and canonical identity bind different N")
    subject = IDR.mint_registered_identity(
        _IDENTITY_REGISTRY,
        _BASED_RING_PROFILE,
        canonical_payload["canonical_payload"],
        expected_registry_sha256=K2.IDENTITY_DOMAIN_REGISTRY_SHA256)
    IDR.validate_registered_identity(
        _IDENTITY_REGISTRY,
        _BASED_RING_PROFILE,
        subject,
        expected_registry_sha256=K2.IDENTITY_DOMAIN_REGISTRY_SHA256)
    resolution_payload = {
        "schema": SUBJECT_RESOLUTION_SCHEMA,
        "authority": PROPOSAL_AUTHORITY,
        "n_validity_admission": _copy_exact(validity_admission),
        "canonical_identity_admission": _copy_exact(canonical_admission),
        "equivalence_context_consumed": False,
        "based_ring_subject": subject,
        "released_authority": False,
        "product_authority": False,
    }
    receipt = _mint(
        _SUBJECT_RESOLUTION_DOMAIN, "SJ", resolution_payload)
    validate_subject_resolution_envelope(receipt)
    return receipt


def validate_subject_resolution_envelope(receipt):
    _validate_identity(receipt, _SUBJECT_RESOLUTION_DOMAIN, "SJ")
    payload = _require_exact_fields(
        receipt["payload"], {
            "schema", "authority", "n_validity_admission",
            "canonical_identity_admission", "equivalence_context_consumed",
            "based_ring_subject", "released_authority", "product_authority",
        }, SUBJECT_RESOLUTION_SCHEMA)
    validate_n_validity_admission_envelope(
        payload["n_validity_admission"])
    validate_canonical_identity_admission_envelope(
        payload["canonical_identity_admission"])
    canonical_payload = payload[
        "canonical_identity_admission"]["payload"]["canonical_payload"]
    IDR.validate_registered_identity(
        _IDENTITY_REGISTRY,
        _BASED_RING_PROFILE,
        payload["based_ring_subject"],
        expected_registry_sha256=K2.IDENTITY_DOMAIN_REGISTRY_SHA256)
    if (
            payload["authority"] != PROPOSAL_AUTHORITY or
            payload["n_validity_admission"]["payload"]["outcome"] !=
                "PROVED_VALID" or
            not CI.compare_identity_for_write(
                payload["n_validity_admission"]["payload"][
                    "logical_presentation"],
                payload["canonical_identity_admission"]["payload"][
                    "logical_presentation"]) or
            CI.canonical_bytes(
                payload["based_ring_subject"]["payload"]) !=
                CI.canonical_bytes(canonical_payload) or
            payload["equivalence_context_consumed"] is not False or
            payload["released_authority"] is not False or
            payload["product_authority"] is not False):
        raise ValueError("invalid based-ring subject resolution")
    return receipt


def build_route_request(mode, routes, *, require_equivalence_context):
    request = {
        "schema": ROUTE_REQUEST_SCHEMA,
        "mode": mode,
        "routes": list(routes),
        "require_equivalence_context": require_equivalence_context,
        "route_order_has_scientific_meaning": False,
    }
    validate_route_request(request)
    return request


def validate_route_request(request):
    _require_exact_fields(request, {
        "schema", "mode", "routes", "require_equivalence_context",
        "route_order_has_scientific_meaning",
    }, ROUTE_REQUEST_SCHEMA)
    routes = request["routes"]
    if (
            request["mode"] not in ROUTE_MODES or
            not isinstance(routes, list) or not routes or
            any(route not in REGISTERED_PROPOSAL_ROUTES for route in routes) or
            len(set(routes)) != len(routes) or
            not isinstance(request["require_equivalence_context"], bool) or
            request["route_order_has_scientific_meaning"] is not False or
            request["mode"] == REQUIRED_ROUTE_MODE and len(routes) != 1 or
            request["mode"] == DIFFERENTIAL_ROUTE_MODE and len(routes) < 2):
        raise ValueError("invalid exact-route request")
    return request


def _run_route(logical_identity, route, route_inputs):
    inputs = route_inputs.get(route, {})
    if route == EXHAUSTIVE_ROUTE:
        return build_exhaustive_route_result(logical_identity)
    if route == LRAT_DEVELOPMENT_ROUTE:
        if (
                not isinstance(inputs, dict) or
                "certificate" not in inputs or
                "artifact_directory" not in inputs):
            raise RouteUnresolved("LRAT development evidence is unavailable")
        return build_lrat_development_route_result(
            logical_identity,
            inputs["certificate"],
            inputs["artifact_directory"])
    raise ValueError("unregistered exact route")


def execute_route_request(logical_identity, request, route_inputs=None):
    """Execute explicit route semantics without turning failure into a verdict."""
    validate_route_request(request)
    N_ARTIFACT.validate_logical_presentation_identity(logical_identity)
    route_inputs = {} if route_inputs is None else route_inputs
    if not isinstance(route_inputs, dict):
        raise ValueError("route inputs must be keyed by exact route")
    attempts = []
    completed = []
    for route in request["routes"]:
        try:
            route_result = _run_route(logical_identity, route, route_inputs)
            canonical_admission = build_canonical_identity_admission(
                route_result)
            context = None
            if request["require_equivalence_context"]:
                context = build_equivalence_context(
                    route_result, canonical_admission)
            attempt = {
                "route": route,
                "outcome": "PROVED",
                "failure_class": None,
                "route_result": route_result,
                "canonical_identity_admission": canonical_admission,
                "equivalence_context": context,
            }
            attempts.append(attempt)
            completed.append(attempt)
            if request["mode"] in {
                    REQUIRED_ROUTE_MODE, ANY_EXACT_ROUTE_MODE}:
                break
        except (RouteUnresolved, LRAT.EvidenceUnresolved):
            attempts.append({
                "route": route,
                "outcome": "UNRESOLVED",
                "failure_class": "route_resource_or_evidence_unavailable",
                "route_result": None,
                "canonical_identity_admission": None,
                "equivalence_context": None,
            })
            if request["mode"] == REQUIRED_ROUTE_MODE:
                break
        except RouteEvidenceRejected:
            attempts.append({
                "route": route,
                "outcome": "EVIDENCE_REJECTED",
                "failure_class": "completed_evidence_validator_rejection",
                "route_result": None,
                "canonical_identity_admission": None,
                "equivalence_context": None,
            })
            if request["mode"] == REQUIRED_ROUTE_MODE:
                break
        except Exception:
            # A component contract or implementation failure is deliberately
            # less conclusive than an explicit evidence-validator rejection.
            # It blocks this attempt but says nothing about the evidence, the
            # N presentation, or another exact method.
            attempts.append({
                "route": route,
                "outcome": "UNRESOLVED",
                "failure_class": (
                    "route_implementation_or_unclassified_failure"),
                "route_result": None,
                "canonical_identity_admission": None,
                "equivalence_context": None,
            })
            if request["mode"] == REQUIRED_ROUTE_MODE:
                break

    status = "PROVED" if completed else "UNRESOLVED"
    selected = completed[0] if completed else None
    if request["mode"] == DIFFERENTIAL_ROUTE_MODE:
        if len(completed) != len(request["routes"]):
            status = "UNRESOLVED"
            selected = None
        else:
            reference = completed[0]["canonical_identity_admission"][
                "payload"]
            for attempt in completed[1:]:
                candidate = attempt["canonical_identity_admission"][
                    "payload"]
                if (
                        not CI.compare_identity_for_write(
                            reference["logical_presentation"],
                            candidate["logical_presentation"]) or
                        CI.canonical_bytes(reference["canonical_payload"]) !=
                            CI.canonical_bytes(candidate[
                                "canonical_payload"])):
                    raise ExactRouteDisagreement(
                        "completed exact canonicalization methods disagree")
                if request["require_equivalence_context"] and not (
                        CI.compare_identity_for_write(
                            completed[0]["equivalence_context"],
                            attempt["equivalence_context"])):
                    raise ExactRouteDisagreement(
                        "completed exact equivalence contexts disagree")
            selected = completed[0]

    return {
        "schema": ROUTE_EXECUTION_SCHEMA,
        "request": _copy_exact(request),
        "logical_presentation_id": logical_identity["id"],
        "attempts": attempts,
        "status": status,
        "selected_route": None if selected is None else selected["route"],
        "selected_canonical_identity_admission": (
            None if selected is None else
            selected["canonical_identity_admission"]),
        "selected_equivalence_context": (
            None if selected is None else selected["equivalence_context"]),
        "resource_outcome_is_scientific_verdict": False,
        "released_authority": False,
        "product_authority": False,
    }
