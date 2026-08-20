"""Real pinned-source review successor and candidate admission integration."""

import json
import os
import tempfile
import time

import anyonwiki_fp_dimension_conflict_admission_route as ROUTE
import anyonwiki_fp_dimension_conflict_dossier as DOSSIER
import anyonwiki_fp_dimension_conflict_evidence as EVIDENCE
import anyonwiki_fp_dimension_conflict_review as REVIEW
import external_error_dossier_admission as ADMISSION
import source_universe_anyonwiki as UNIVERSE


def _required(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(name + " is required")
    return value


def main():
    started = time.monotonic()
    source_root = _required("ANYONWIKI_DIR")
    julia_bin = _required("JULIA_BIN")
    julia_project = _required("JULIA_VERIFY_PROJECT")
    source_registry = json.load(open(
        EVIDENCE.SOURCE_REGISTRY_PATH, encoding="utf-8"))
    with tempfile.TemporaryDirectory() as root:
        source_artifact_root = os.path.join(root, "source-derived")
        os.makedirs(source_artifact_root)
        universe = UNIVERSE.generate(
            source_root, source_artifact_root, source_registry)
        universe_path = os.path.join(root, "source-universe.json")
        DOSSIER._write_atomic(universe_path, universe)
        replay_kwargs = {
            "root": source_root,
            "source_universe_path": universe_path,
            "artifact_root": source_artifact_root,
            "julia_bin": julia_bin,
            "julia_project": julia_project,
        }

        primary = EVIDENCE.build(
            role=EVIDENCE.PRIMARY_ROLE, **replay_kwargs)
        independent = EVIDENCE.build(
            role=EVIDENCE.INDEPENDENT_ROLE, **replay_kwargs)
        primary_path = os.path.join(root, "evidence", "primary.json")
        independent_path = os.path.join(root, "evidence", "independent.json")
        audit_path = os.path.join(root, "evidence", "audit.json")
        DOSSIER._write_atomic(primary_path, primary)
        DOSSIER._write_atomic(independent_path, independent)
        audit, pending = DOSSIER.compose(
            primary_path=primary_path,
            independent_path=independent_path,
            audit_path=audit_path,
            artifact_root=root,
            replay_kwargs=replay_kwargs)
        DOSSIER._write_atomic(audit_path, audit)

        pending_paths = {}
        for key, dossier in pending.items():
            path = os.path.join(
                root, "evidence", "pending", DOSSIER._filename(key))
            DOSSIER._write_atomic(path, dossier)
            pending_paths[key] = path
        reviewed = REVIEW.confirm_all(pending_paths, root)
        if tuple(reviewed) != REVIEW.EXPECTED_ASSERTION_KEYS:
            raise AssertionError("real reviewed assertion inventory changed")

        registry = ROUTE.registry()
        predecessor_ids = set()
        successor_ids = set()
        event_ids = set()
        receipt_ids = set()
        for key in REVIEW.EXPECTED_ASSERTION_KEYS:
            bundle = reviewed[key]
            dossier = bundle["dossier"]
            closure = REVIEW.artifact_closure(dossier, root)
            receipt = ADMISSION.build_admission_receipt(
                bundle["dossier_raw"], closure, bundle["review_event_raw"],
                registry=registry, route_profile=ROUTE.ROUTE_PROFILE)
            predecessor = json.loads(bundle["predecessor_raw"])
            predecessor_ids.add(predecessor["dossier_id"])
            successor_ids.add(dossier["dossier_id"])
            event_ids.add(dossier["review"]["event_id"])
            receipt_ids.add(receipt["admission_receipt_id"])
            if not (
                    receipt["body"]["item_evidence_state"] == "OPEN" and
                    receipt["body"]["fresh_replay_performed"] is True and
                    receipt["body"][
                        "release_admissible_boolean_used_as_evidence"] is False and
                    all(value is False for value in receipt["body"][
                        "claim_boundaries"].values())):
                raise AssertionError("real FP admission crossed its authority")
        if not (
                len(predecessor_ids) == len(successor_ids) ==
                    len(event_ids) == len(receipt_ids) == 10 and
                predecessor_ids.isdisjoint(successor_ids)):
            raise AssertionError("real FP successor identity accounting failed")

    print(
        "anyonwiki_fp_dimension_conflict_review_integration_test=PASS "
        "pinned_records=353 reviewed_assertions=10 predecessor_pending=10 "
        "confirmed_successors=10 review_events=10 candidate_open_receipts=10 "
        "record_dispositions=0 authority_grants=0 elapsed_seconds=%.3f" %
        (time.monotonic() - started))


if __name__ == "__main__":
    main()
