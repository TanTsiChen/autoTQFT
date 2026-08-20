"""Real-source integration for the first ADR-0045 candidate vertical.

This scientific-milestone harness reconstructs the pinned AnyonWiki universe,
selects the real ``FR_6_1_2_1`` BFC=F source item, independently replays its
native profile, checks the exact validation-derived N tensor directly against
``multtab.csv``, and runs the theorem-obstruction certificate vertical.

Passing remains candidate evidence.  The resulting source-item application is
item-level OPEN evidence until the release and final comparison blockers
recorded in that artifact close; it carries no record disposition.
"""

import csv
import json
import os
import tempfile

import external_exact_negative as NEG
import external_exact_negative_independent as INDEPENDENT
import external_record_native_claim_profile_anyonwiki as NATIVE_PRIMARY
import external_record_native_claim_profile_anyonwiki_independent as NATIVE_REPLAY
import source_universe_anyonwiki as UNIVERSE


RECORD_ID = "anyonwiki:based-ring:FR_6_1_2_1"
RING = "FR_6_1_2_1"


def _raw_multtab_tensor(configured_root):
    root = NATIVE_PRIMARY._resolve_root(configured_root)
    path = os.path.join(
        root, "data", "FusionRings", RING, "multtab.csv")
    coefficients = []
    with open(path, newline="", encoding="utf-8") as stream:
        for row in csv.reader(stream):
            tokens = [token.strip() for token in row]
            if not any(tokens):
                continue
            if len(tokens) != 4:
                raise AssertionError("real AnyonWiki multtab row is malformed")
            a, b, c, multiplicity = tokens
            value = int(multiplicity)
            if value < 1:
                raise AssertionError("real AnyonWiki multtab is not positive sparse N")
            coefficients.append([a, b, c, value])
    rank = int(RING.split("_")[1])
    return {
        "labels": [str(index) for index in range(1, rank + 1)],
        "unit": "1",
        "coefficients": coefficients,
        "zero_coefficients_implicit": True,
    }


def _record(universe):
    matches = [
        row for row in universe["body"]["records"]
        if row["record_id"] == RECORD_ID]
    if len(matches) != 1:
        raise AssertionError("real AnyonWiki record is absent or duplicated")
    return matches[0]


def _exact_invariant_raw(record, artifact_root):
    matches = [
        row for row in record["comparison_mappings"]
        if row["mapping_kind"] == "exact_necessary_invariants" and
        row["state"] == "AVAILABLE"]
    if len(matches) != 1:
        raise AssertionError("real AnyonWiki exact-N mapping is not unique")
    with open(
            os.path.join(artifact_root, matches[0]["artifact"]["file"]),
            "rb") as stream:
        return stream.read()


def main():
    configured_root = os.environ["ANYONWIKI_DIR"]
    with open(UNIVERSE.SOURCE.SOURCE_REGISTRY_PATH, encoding="utf-8") as stream:
        registry = json.load(stream)

    with tempfile.TemporaryDirectory() as artifact_root:
        universe = UNIVERSE.generate(
            configured_root, artifact_root, registry)
        record = _record(universe)
        invariant_raw = _exact_invariant_raw(record, artifact_root)
        invariant = NEG._load_exact_bytes(
            invariant_raw, "real AnyonWiki exact invariant")
        source_tensor = _raw_multtab_tensor(configured_root)
        assert invariant["body"]["invariants"]["fusion_tensor"] == source_tensor

        primary_session = NATIVE_PRIMARY.AnyonWikiNativeClaimSession(
            universe, root=configured_root, artifact_root=artifact_root,
            source_registry=registry)
        replay_session = NATIVE_REPLAY.AnyonWikiNativeClaimReplaySession(
            universe, root=configured_root, artifact_root=artifact_root,
            source_registry=registry)
        native = primary_session.build(RECORD_ID)
        native_summary = replay_session.replay(
            native.profile_raw, native.artifact_closure())
        assert native_summary["semantic_scope"] == (
            "ring_status_and_exact_fusion_tensor_detail_science_pending")

        proposition = NEG.build_braided_nonexistence_proposition(invariant)
        primary = NEG.build_primary_theorem_obstruction(proposition)
        independent = INDEPENDENT.replay(proposition, primary)
        certificate = NEG.build_certificate(
            proposition, primary, independent)
        assert INDEPENDENT.replay_certificate(certificate) == independent
        applicability = NEG.build_anyonwiki_bfc_applicability(
            native.profile_raw, native.artifact_closure(), invariant_raw,
            proposition, certificate)
        assert NEG.loads_exact_applicability(
            applicability.document_raw,
            applicability.artifact_closure()) == applicability.document

        witness = primary["body"]["noncommutativity_witness"]
        assert witness == {
            "a": "2", "b": "3", "c": "5",
            "n_ab_to_c": 0, "n_ba_to_c": 1,
        }
        assessment = applicability["body"]["item_assessment"]
        assert applicability["body"]["translation"]["mapping_id"] == (
            invariant["body"]["mapping_id"])
        assert applicability["body"]["translation"][
            "exact_invariant_reference"] == next(
                row["artifact"] for row in record["comparison_mappings"]
                if row["mapping_id"] == invariant["body"]["mapping_id"])
        assert assessment["item_support_state"] == "OPEN"
        assert assessment["released_terminal_item_support"] is False
        assert assessment["external_error_claimed"] is False
        assert assessment["source_correctness_claimed"] is False

    print(
        "external_exact_negative_anyonwiki_integration_test=PASS "
        "real FR_6_1_2_1 BFC=F source item, direct exact multtab binding, "
        "N[2,3,5]=0 != N[3,2,5]=1 theorem obstruction, distinct replay, "
        "and OPEN no-authority item-level applicability")


if __name__ == "__main__":
    main()
