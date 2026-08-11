"""Surface controls for the fixed Runtime-v12 qualification adapter."""

import copy
import pickle

import atlas_runtime_contract_v12 as RUNTIME
import solver_verifier_category_v2_release_origin_support_adapter \
    as ORIGIN_ADAPTER
import solver_verifier_category_v2_release_qualification_adapter as ADAPTER


def rejects(action, label):
    try:
        action()
    except (AttributeError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("invalid qualification adapter accepted: " + label)


def main():
    capability = RUNTIME.open_category_release_qualification_runtime()
    session = ADAPTER.open_qualification_session(capability)
    origin_session = ORIGIN_ADAPTER.open_origin_support_session(capability)
    roots = ADAPTER._runtime_roots(capability)
    assert roots["runtime_contract_root"][0]["artifact_schema"] == (
        RUNTIME.SCHEMA)
    rejects(lambda: copy.copy(session), "copied session")
    rejects(lambda: copy.deepcopy(session), "deep-copied session")
    rejects(lambda: pickle.dumps(session), "serialized session")
    rejects(
        lambda: ADAPTER.QualificationSession(capability),
        "direct session construction")
    rejects(
        lambda: ADAPTER.open_qualification_session(object()),
        "caller-selected Runtime object")
    rejects(lambda: copy.copy(origin_session), "copied origin-support session")
    rejects(
        lambda: copy.deepcopy(origin_session),
        "deep-copied origin-support session")
    rejects(
        lambda: pickle.dumps(origin_session),
        "serialized origin-support session")
    rejects(
        lambda: ORIGIN_ADAPTER.OriginSupportSession(capability),
        "direct origin-support session construction")
    rejects(
        lambda: ORIGIN_ADAPTER.open_origin_support_session(object()),
        "caller-selected origin-support Runtime object")
    rejects(
        lambda: ORIGIN_ADAPTER.assemble_partition_origin_support_candidate(
            object(), {}, source_resolved=object()),
        "origin-support assembly without fixed session")
    rejects(
        lambda: ORIGIN_ADAPTER.assemble_partition_origin_support_candidate(
            origin_session, {}, source_resolved=object()),
        "origin-support assembly without an exact predecessor closure")
    rejects(
        lambda: ADAPTER.qualify_partition_candidate(
            object(), {}, {}, (), source_resolved=object()),
        "qualification without fixed session")

    pair = {"canonical_identity": {"payload": {"subjects": [
        {"membership": {"artifact_id": "membership-a"}},
        {"membership": {"artifact_id": "membership-b"}},
    ]}}}
    assurances = ({
        "canonical_identity": {"payload": {
            "membership_claim": {"artifact_id": "membership-a"}}},
    }, {
        "canonical_identity": {"payload": {
            "membership_claim": {"artifact_id": "membership-b"}}},
    }, {
        "canonical_identity": {"payload": {
            "membership_claim": {"artifact_id": "membership-a"}}},
    })
    selected = ADAPTER._assurances_for_pair(pair, assurances)
    assert selected == assurances
    rejects(
        lambda: ADAPTER._assurances_for_pair(pair, assurances[:1]),
        "missing pair assurance coverage")

    print(
        "solver_verifier_category_v2_release_qualification_adapter_test: "
        "fixed typed Runtime roots, noncopyable process-local session, "
        "shared noncopyable origin-support session, multi-assurance pair "
        "selection, missing-coverage rejection, and no caller-selected root "
        "or projection passed")


if __name__ == "__main__":
    main()
