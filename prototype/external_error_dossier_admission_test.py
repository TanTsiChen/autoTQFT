"""Focused one-fault controls for typed external-error replay evidence."""

import copy
import hashlib

import canonical_identity as CI
import external_error_dossier as EED
import external_error_dossier_admission as ADMISSION


ROUTE_PROFILE = "test-exact-source-and-proof-replay@v1-candidate"


def _raw(value):
    return CI.canonical_bytes(value)


def _artifact(path, artifacts, value):
    raw = value if isinstance(value, bytes) else _raw(value)
    artifacts[path] = raw
    return {"path": path, "sha256": hashlib.sha256(raw).hexdigest()}


def _audit(path, artifacts, label, *, exhaustive=False):
    value = {
        "status": "PASSED",
        "artifact": _artifact(path, artifacts, {"audit": label}),
    }
    if exhaustive:
        value["scope_exhaustive"] = True
    return value


def _bind_review(dossier):
    dossier["review"]["event_id"] = ADMISSION.expected_review_event_id(dossier)


def _confirmed_dossier(*, record_id="test-source:row-7"):
    artifacts = {}
    source = _artifact(
        "validation/source-row.json", artifacts,
        {"displayed_entry": 8, "expected_entry": 6})
    primary = _artifact(
        "validation/primary-certificate.json", artifacts,
        {"arithmetic": "EXACT", "difference": 2, "contradiction": True})
    independent = _artifact(
        "validation/independent-certificate.json", artifacts,
        {"arithmetic": "EXACT", "reconstructed_difference": 2,
         "contradiction": True})
    shared_control = _artifact(
        "validation/passing-control.json", artifacts,
        {"same_pipeline_sibling_passed": True})
    dossier = {
        "schema": "external-error-dossier@v2",
        "artifact_layer": "validation_annex",
        "dossier_id": "external-error:test-source:%s:test-field" % record_id,
        "claim": {
            "grade": "REFUTED_THEOREM_REPLAYED",
            "scope": {
                "source_database": "test-source",
                "source_version": "snapshot-v1",
                "source_snapshot_sha256": "a" * 64,
                "source_record_id": record_id,
                "claim_paths": ["fields.S[1,2]"],
                "scope_kind": "RECORD_FIELD",
                "database_wide": False,
            },
            "source_assertion": {
                "raw_source_artifact": source,
                "raw_tokens_under_judgment": "S(1,2)=8",
                "asserted_meaning": (
                    "the displayed entry belongs to the claimed exact matrix"),
            },
            "theorem": {
                "id": "test-exact-entry-identity",
                "statement": "the selected exact entry equals six",
                "exact_domain": "integers",
                "assumptions": ["the source field has the documented meaning"],
            },
            "exact_contradiction": {
                "arithmetic": "EXACT",
                "outcome": "CONTRADICTION_REPLAYED",
                "implementation_id": "test-primary-exact-checker",
                "checker_version": "test-primary@v1",
                "certificate": primary,
            },
            "independent_replay": {
                "arithmetic": "EXACT",
                "outcome": "CONTRADICTION_REPLAYED",
                "implementation_id": "test-independent-exact-checker",
                "checker_version": "test-independent@v1",
                "certificate": independent,
            },
            "our_side_audits": {
                "source_acquisition": _audit(
                    "validation/source-acquisition.json", artifacts,
                    "source_acquisition"),
                "parser": _audit(
                    "validation/parser-roundtrip.json", artifacts, "parser"),
                "normalization": _audit(
                    "validation/normalization.json", artifacts,
                    "normalization"),
                "entity_resolution": _audit(
                    "validation/entity-resolution.json", artifacts,
                    "entity_resolution", exhaustive=True),
                "conventions": _audit(
                    "validation/convention-cover.json", artifacts,
                    "conventions", exhaustive=True),
                "solver": _audit(
                    "validation/solver-control.json", artifacts, "solver"),
                "checker": _audit(
                    "validation/checker-controls.json", artifacts, "checker"),
            },
            # The same control bytes may support two explicitly counted control
            # occurrences; role identity, not content deduplication, is tested.
            "controls": [
                {"description": "passing sibling control A",
                 "artifact": shared_control},
                {"description": "passing sibling control B",
                 "artifact": copy.deepcopy(shared_control)},
            ],
        },
        "review": {
            "status": "CONFIRMED",
            "reviewer_kind": "HUMAN_EXPERT",
            "event_id": "pending-content-binding",
        },
    }
    _bind_review(dossier)
    assert EED.validate(dossier)
    dossier_raw = CI.canonical_bytes(dossier)
    review_event_raw = ADMISSION.build_review_event_artifact(dossier_raw)
    return dossier, artifacts, review_event_raw


def exact_test_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry):
    if registry_entry["route_profile"] != ROUTE_PROFILE:
        raise ValueError("route profile crossed")
    return ADMISSION.expected_typed_route_result(dossier, evidence_rows)


def exact_test_route_validator(
        dossier, artifacts, evidence_rows, result, registry_entry):
    if registry_entry["route_profile"] != ROUTE_PROFILE:
        raise ValueError("route profile crossed")
    claim = dossier["claim"]
    source_reference = claim["source_assertion"]["raw_source_artifact"]
    primary_reference = claim["exact_contradiction"]["certificate"]
    independent_reference = claim["independent_replay"]["certificate"]
    source = CI.loads_exact_json(
        artifacts[source_reference["path"]].decode("utf-8"))
    primary = CI.loads_exact_json(
        artifacts[primary_reference["path"]].decode("utf-8"))
    independent = CI.loads_exact_json(
        artifacts[independent_reference["path"]].decode("utf-8"))
    if (
            source != {"displayed_entry": 8, "expected_entry": 6} or
            primary != {
                "arithmetic": "EXACT", "difference": 2,
                "contradiction": True} or
            independent != {
                "arithmetic": "EXACT", "reconstructed_difference": 2,
                "contradiction": True} or
            source["displayed_entry"] - source["expected_entry"] !=
                primary["difference"] or
            primary["difference"] != independent["reconstructed_difference"]):
        raise ValueError("exact source/proof fixture replay changed")
    for name, audit in sorted(claim["our_side_audits"].items()):
        if audit["status"] == "NOT_APPLICABLE":
            continue
        value = CI.loads_exact_json(
            artifacts[audit["artifact"]["path"]].decode("utf-8"))
        if value != {"audit": name}:
            raise ValueError("own-side audit fixture changed: " + name)
    for control in claim["controls"]:
        value = CI.loads_exact_json(
            artifacts[control["artifact"]["path"]].decode("utf-8"))
        if value != {"same_pipeline_sibling_passed": True}:
            raise ValueError("control fixture changed")
    if result != ADMISSION.expected_typed_route_result(dossier, evidence_rows):
        raise ValueError("typed route result changed")
    return True


def alternate_test_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry):
    return exact_test_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry)


def alternate_test_route_validator(
        dossier, artifacts, evidence_rows, result, registry_entry):
    return exact_test_route_validator(
        dossier, artifacts, evidence_rows, result, registry_entry)


def bad_test_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry):
    result = exact_test_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry)
    result["proof_replay"]["primary"][
        "route_specific_mechanical_check_passed"] = False
    return result


def operational_test_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry):
    raise RuntimeError("simulated internal route failure")


def crossed_certificate_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry):
    result = exact_test_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry)
    result["proof_replay"]["primary"], result["proof_replay"][
        "independent"] = (
            result["proof_replay"]["independent"],
            result["proof_replay"]["primary"])
    return result


def authority_tunnel_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry):
    result = exact_test_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry)
    result["external_error_authority"] = True
    return result


def disposition_tunnel_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry):
    result = exact_test_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry)
    result["scientific_error_disposition"] = True
    return result


def embedded_disposition_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry):
    result = exact_test_route_replayer(
        dossier, artifacts, evidence_rows, registry_entry)
    result["outcome"] = "selected=scientific_error_disposition"
    return result


def _registry(replayer=exact_test_route_replayer,
              validator=exact_test_route_validator):
    return ADMISSION.AdmissionReplayRegistry((
        (ROUTE_PROFILE, replayer, validator, ()),
    ))


def _reject(action, label):
    try:
        action()
    except (ValueError, ADMISSION.ExternalErrorDossierAdmissionRejected):
        return
    raise AssertionError("invalid dossier admission accepted: " + label)


def _expect_operational(action, label):
    try:
        action()
    except ADMISSION.ExternalErrorDossierAdmissionOperationalUnavailable:
        return
    except ADMISSION.ExternalErrorDossierAdmissionRejected as exc:
        raise AssertionError(
            "operational unavailability collapsed into rejection: " + label
        ) from exc
    raise AssertionError("operational failure was accepted: " + label)


def _reseal(receipt):
    receipt["admission_receipt_id"] = ADMISSION._identifier(
        "external-error-dossier-admission-receipt-sha256-",
        ADMISSION._RECEIPT_PROTOCOL, receipt["body"])


def _walk(value):
    yield value
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from _walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk(child)


def _rebound_review(dossier):
    _bind_review(dossier)
    raw = CI.canonical_bytes(dossier)
    return raw, ADMISSION.build_review_event_artifact(raw)


def main():
    assert issubclass(
        ADMISSION.ExternalErrorDossierAdmissionOperationalUnavailable,
        RuntimeError)
    assert not issubclass(
        ADMISSION.ExternalErrorDossierAdmissionOperationalUnavailable,
        ADMISSION.ExternalErrorDossierAdmissionRejected)
    assert not issubclass(
        ADMISSION.ExternalErrorDossierAdmissionOperationalUnavailable,
        ValueError)
    dossier, artifacts, review_event_raw = _confirmed_dossier()
    dossier_raw = CI.canonical_bytes(dossier)
    registry = _registry()

    # The old dossier-only Boolean must never enter this evidence path.
    original_release_admissible = EED.release_admissible
    EED.release_admissible = lambda _document: (_ for _ in ()).throw(
        AssertionError("release_admissible Boolean was consulted"))
    try:
        receipt = ADMISSION.build_admission_receipt(
            dossier_raw, artifacts, review_event_raw, registry=registry,
            route_profile=ROUTE_PROFILE)
    finally:
        EED.release_admissible = original_release_admissible

    assert ADMISSION.validate_admission_receipt(
        receipt, dossier_raw, artifacts, review_event_raw,
        registry=registry) == receipt
    assert ADMISSION.loads_exact_admission_receipt(
        CI.canonical_bytes(receipt), dossier_raw, artifacts, review_event_raw,
        registry=registry) == receipt
    body = receipt["body"]
    assert body["item_evidence_state"] == "OPEN"
    assert body["human_review_event"]["event"] == CI.loads_exact_json(
        review_event_raw.decode("utf-8"))
    assert body["release_admissible_boolean_used_as_evidence"] is False
    assert body["blocking_requirements"] == ADMISSION._BLOCKING_REQUIREMENTS
    assert all(value is False for value in body["claim_boundaries"].values())
    flattened_receipt = tuple(_walk(receipt))
    assert "record_disposition" not in flattened_receipt
    assert ADMISSION._RECORD_DISPOSITIONS.isdisjoint(
        value for value in flattened_receipt if isinstance(value, str))
    assert len(body["evidence_occurrences"]) == 12
    assert len(body["replay_result"]["evidence_replays"]) == 12
    assert [
        (row["occurrence_id"], row["role"], row["sha256"])
        for row in body["replay_result"]["evidence_replays"]
    ] == [
        (row["occurrence_id"], row["role"], row["sha256"])
        for row in body["evidence_occurrences"]
    ]
    control_rows = [
        row for row in body["evidence_occurrences"]
        if row["role"].startswith("control/")]
    assert len(control_rows) == 2
    assert control_rows[0]["sha256"] == control_rows[1]["sha256"]
    assert control_rows[0]["occurrence_id"] != control_rows[1]["occurrence_id"]

    mixed_audits = copy.deepcopy(dossier)
    mixed_artifacts = dict(artifacts)
    solver_audit = mixed_audits["claim"]["our_side_audits"]["solver"]
    mixed_artifacts.pop(solver_audit["artifact"]["path"])
    mixed_audits["claim"]["our_side_audits"]["solver"] = {
        "status": "NOT_APPLICABLE",
        "reason": "the exact finite derivation has no proposal solver stage",
    }
    mixed_raw, mixed_review_raw = _rebound_review(mixed_audits)
    mixed_receipt = ADMISSION.build_admission_receipt(
        mixed_raw, mixed_artifacts, mixed_review_raw, registry=registry,
        route_profile=ROUTE_PROFILE)
    assert len(mixed_receipt["body"]["evidence_occurrences"]) == 11
    assert not any(row["role"] == "audit/solver" for row in
                   mixed_receipt["body"]["evidence_occurrences"])

    original_run = ADMISSION.subprocess.run

    def unavailable_run(*_args, **_kwargs):
        raise OSError("simulated fresh-process spawn failure")

    ADMISSION.subprocess.run = unavailable_run
    try:
        _expect_operational(
            lambda: ADMISSION.build_admission_receipt(
                dossier_raw, artifacts, review_event_raw, registry=registry,
                route_profile=ROUTE_PROFILE),
            "fresh-process spawn OSError")
    finally:
        ADMISSION.subprocess.run = original_run

    _expect_operational(
        lambda: ADMISSION.build_admission_receipt(
            dossier_raw, artifacts, review_event_raw,
            registry=_registry(operational_test_route_replayer),
            route_profile=ROUTE_PROFILE),
        "unexpected child route RuntimeError")

    for forbidden_key in (
            "record_disposition", "external_error_authority", "admitted",
            "released"):
        tunneled = copy.deepcopy(dossier)
        tunneled["claim"]["theorem"][forbidden_key] = False
        _bind_review(tunneled)
        _reject(
            lambda value=tunneled: ADMISSION.build_review_event_artifact(
                CI.canonical_bytes(value)),
            "nested dossier semantic key " + forbidden_key)
    for forbidden_value in sorted(ADMISSION._RECORD_DISPOSITIONS | {
            "admitted", "authority", "authorized", "released"}):
        tunneled = copy.deepcopy(dossier)
        tunneled["claim"]["theorem"]["statement"] = forbidden_value
        _bind_review(tunneled)
        _reject(
            lambda value=tunneled: ADMISSION.build_review_event_artifact(
                CI.canonical_bytes(value)),
            "nested dossier semantic value " + forbidden_value)

    _reject(
        lambda: ADMISSION.AdmissionReplayRegistry((
            (ROUTE_PROFILE, exact_test_route_replayer,
             exact_test_route_validator, ()),
            (ROUTE_PROFILE, alternate_test_route_replayer,
             alternate_test_route_validator, ()),
        )), "duplicate registry route")

    duplicate = copy.deepcopy(receipt)
    duplicate["body"]["evidence_occurrences"].append(copy.deepcopy(
        duplicate["body"]["evidence_occurrences"][0]))
    _reseal(duplicate)
    _reject(lambda: ADMISSION.validate_admission_receipt(
        duplicate, dossier_raw, artifacts, review_event_raw,
        registry=registry), "duplicate evidence occurrence")

    crossed_dossier, crossed_artifacts, crossed_review_raw = _confirmed_dossier(
        record_id="test-source:row-8")
    crossed_raw = CI.canonical_bytes(crossed_dossier)
    _reject(lambda: ADMISSION.validate_admission_receipt(
        receipt, crossed_raw, crossed_artifacts, crossed_review_raw,
        registry=registry), "cross-dossier scope/review binding")

    reused_event_dossier = copy.deepcopy(crossed_dossier)
    reused_event_dossier["review"]["event_id"] = dossier["review"]["event_id"]
    assert EED.validate(reused_event_dossier)
    _reject(lambda: ADMISSION.build_admission_receipt(
        CI.canonical_bytes(reused_event_dossier), crossed_artifacts,
        review_event_raw, registry=registry, route_profile=ROUTE_PROFILE),
        "one review event reused for another dossier")

    alternate_registry = _registry(
        alternate_test_route_replayer, alternate_test_route_validator)
    _reject(lambda: ADMISSION.validate_admission_receipt(
        receipt, dossier_raw, artifacts, review_event_raw,
        registry=alternate_registry), "cross-component registry binding")

    for replayer, label in (
            (bad_test_route_replayer, "typed proof replay mutation"),
            (crossed_certificate_route_replayer,
             "primary/independent certificate cross-binding"),
            (authority_tunnel_route_replayer, "authority semantic tunnel"),
            (disposition_tunnel_route_replayer, "disposition semantic tunnel"),
            (embedded_disposition_route_replayer,
             "embedded disposition semantic tunnel")):
        _reject(lambda replayer=replayer: ADMISSION.build_admission_receipt(
            dossier_raw, artifacts, review_event_raw,
            registry=_registry(replayer), route_profile=ROUTE_PROFILE), label)

    runtime_mutation = copy.deepcopy(receipt)
    runtime_mutation["body"]["replay_route"]["registry_entry"][
        "component"]["runtime"]["python_version"][2] += 1
    _reseal(runtime_mutation)
    _reject(lambda: ADMISSION.validate_admission_receipt(
        runtime_mutation, dossier_raw, artifacts, review_event_raw,
        registry=registry), "runtime descriptor mutation")

    review_receipt_mutation = copy.deepcopy(receipt)
    review_receipt_mutation["body"]["human_review_event"]["event"][
        "event_id"] = "external-error-human-review-event-sha256-" + "0" * 64
    _reseal(review_receipt_mutation)
    _reject(lambda: ADMISSION.validate_admission_receipt(
        review_receipt_mutation, dossier_raw, artifacts, review_event_raw,
        registry=registry), "stored human-review event mutation")

    review_raw_mutation = CI.loads_exact_json(review_event_raw.decode("utf-8"))
    review_raw_mutation["dossier_id"] = "external-error:other"
    _reject(lambda: ADMISSION.build_admission_receipt(
        dossier_raw, artifacts, CI.canonical_bytes(review_raw_mutation),
        registry=registry, route_profile=ROUTE_PROFILE),
        "human-review event artifact misbinding")

    pending = copy.deepcopy(dossier)
    pending["review"] = {"status": "PENDING"}
    _reject(lambda: ADMISSION.build_admission_receipt(
        CI.canonical_bytes(pending), artifacts, review_event_raw,
        registry=registry, route_profile=ROUTE_PROFILE),
        "pending human review")

    all_na = copy.deepcopy(dossier)
    all_na_artifacts = dict(artifacts)
    for name, audit in list(all_na["claim"]["our_side_audits"].items()):
        all_na_artifacts.pop(audit["artifact"]["path"])
        all_na["claim"]["our_side_audits"][name] = {
            "status": "NOT_APPLICABLE",
            "reason": "declared not applicable",
        }
    _bind_review(all_na)
    assert EED.validate(all_na)
    _reject(lambda: ADMISSION.build_admission_receipt(
        CI.canonical_bytes(all_na), all_na_artifacts, review_event_raw,
        registry=registry, route_profile=ROUTE_PROFILE),
        "all own-side audits NOT_APPLICABLE")

    parser_mutation = copy.deepcopy(dossier)
    parser_artifacts = dict(artifacts)
    parser_reference = parser_mutation["claim"]["our_side_audits"][
        "parser"]["artifact"]
    parser_artifacts[parser_reference["path"]] = _raw({
        "audit": "FORGED_BUT_REHASHED"})
    parser_reference["sha256"] = hashlib.sha256(
        parser_artifacts[parser_reference["path"]]).hexdigest()
    parser_raw, parser_review_raw = _rebound_review(parser_mutation)
    _reject(lambda: ADMISSION.build_admission_receipt(
        parser_raw, parser_artifacts, parser_review_raw, registry=registry,
        route_profile=ROUTE_PROFILE), "content-rehashed parser audit")

    control_mutation = copy.deepcopy(dossier)
    control_artifacts = dict(artifacts)
    control_path = control_mutation["claim"]["controls"][0]["artifact"]["path"]
    control_artifacts[control_path] = _raw({"control": "FORGED"})
    control_digest = hashlib.sha256(control_artifacts[control_path]).hexdigest()
    for control in control_mutation["claim"]["controls"]:
        control["artifact"]["sha256"] = control_digest
    control_raw, control_review_raw = _rebound_review(control_mutation)
    _reject(lambda: ADMISSION.build_admission_receipt(
        control_raw, control_artifacts, control_review_raw, registry=registry,
        route_profile=ROUTE_PROFILE), "content-rehashed control")

    proof_mutation = copy.deepcopy(dossier)
    proof_artifacts = dict(artifacts)
    primary_path = proof_mutation["claim"]["exact_contradiction"][
        "certificate"]["path"]
    proof_artifacts[primary_path] = _raw({
        "arithmetic": "EXACT", "difference": 0, "contradiction": False})
    proof_mutation["claim"]["exact_contradiction"]["certificate"][
        "sha256"] = hashlib.sha256(proof_artifacts[primary_path]).hexdigest()
    proof_raw, proof_review_raw = _rebound_review(proof_mutation)
    _reject(lambda: ADMISSION.build_admission_receipt(
        proof_raw, proof_artifacts, proof_review_raw, registry=registry,
        route_profile=ROUTE_PROFILE), "content-rehashed false proof")

    source_mutation = copy.deepcopy(dossier)
    source_artifacts = dict(artifacts)
    source_path = source_mutation["claim"]["source_assertion"][
        "raw_source_artifact"]["path"]
    source_artifacts[source_path] = _raw({
        "displayed_entry": 6, "expected_entry": 6})
    source_mutation["claim"]["source_assertion"]["raw_source_artifact"][
        "sha256"] = hashlib.sha256(source_artifacts[source_path]).hexdigest()
    source_raw, source_review_raw = _rebound_review(source_mutation)
    _reject(lambda: ADMISSION.build_admission_receipt(
        source_raw, source_artifacts, source_review_raw, registry=registry,
        route_profile=ROUTE_PROFILE), "content-rehashed source assertion")

    same_implementation = copy.deepcopy(dossier)
    same_implementation["claim"]["independent_replay"][
        "implementation_id"] = same_implementation["claim"][
            "exact_contradiction"]["implementation_id"]
    _reject(lambda: ADMISSION.build_admission_receipt(
        CI.canonical_bytes(same_implementation), artifacts, review_event_raw,
        registry=registry, route_profile=ROUTE_PROFILE),
        "same primary and independent implementation ID")

    same_certificate = copy.deepcopy(dossier)
    same_certificate_artifacts = dict(artifacts)
    independent_path = same_certificate["claim"]["independent_replay"][
        "certificate"]["path"]
    same_certificate["claim"]["independent_replay"]["certificate"] = copy.deepcopy(
        same_certificate["claim"]["exact_contradiction"]["certificate"])
    same_certificate_artifacts.pop(independent_path)
    _reject(lambda: ADMISSION.build_admission_receipt(
        CI.canonical_bytes(same_certificate), same_certificate_artifacts,
        review_event_raw, registry=registry, route_profile=ROUTE_PROFILE),
        "same primary and independent certificate")

    authority_mutation = copy.deepcopy(receipt)
    authority_mutation["body"]["claim_boundaries"][
        "external_error_authority"] = True
    _reseal(authority_mutation)
    _reject(lambda: ADMISSION.validate_admission_receipt(
        authority_mutation, dossier_raw, artifacts, review_event_raw,
        registry=registry), "formal authority escalation")

    missing = dict(artifacts)
    missing.pop(next(iter(missing)))
    _reject(lambda: ADMISSION.build_admission_receipt(
        dossier_raw, missing, review_event_raw, registry=registry,
        route_profile=ROUTE_PROFILE), "missing evidence occurrence")
    extra = dict(artifacts)
    extra["validation/unreferenced.json"] = b"{}"
    _reject(lambda: ADMISSION.build_admission_receipt(
        dossier_raw, extra, review_event_raw, registry=registry,
        route_profile=ROUTE_PROFILE), "extra evidence occurrence")

    print(
        "external_error_dossier_admission_test=PASS typed per-occurrence "
        "route replay, route-specific fixture validation, content-bound review "
        "event, typed PASSED/NOT_APPLICABLE audits, one-fault cross-bindings, "
        "explicit blockers, and all release/product authorities false")


if __name__ == "__main__":
    main()
