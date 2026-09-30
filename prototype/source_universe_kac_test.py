"""Hermetic adversarial tests for the typed Kac source universe."""

import copy
import hashlib
import json
import os
import tempfile

import gen_kac_reference as KAC_REFERENCE
import source_universe_kac as KAC_UNIVERSE
import source_universe_kac_independent as INDEPENDENT


BINARY_SHA = "a" * 64


def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _write(path, document):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _capture(_kind, _rank, level, include_full_data):
    if level == 1:
        rows = [
            "  0  (0,1)  0.0000000   0    ",
            "  1  (1,0)  0.2500000   1/4  ",
        ]
        central = "1.000000000000000"
    else:
        rows = [
            "  0  (0,2)  0.0000000   0    ",
            "  1  (1,1)  0.1875000   3/16 ",
            "  2  (2,0)  0.5000000   1/2  ",
        ]
        central = "1.500000000000000"
    transcript = "\n".join([
        "Algebra A 1 %d" % level,
        "CFT A1 level %d; %d primaries" % (level, len(rows)),
        "> Display",
        " L.  Grnd.  Weights     Wts. ",
        *rows,
    ]) + "\n"
    if include_full_data:
        assert level == 1
        transcript += (
            "> S\n"
            "S(0,0) =      0.70710678 \n"
            "S(0,1) =      0.70710678 \n"
            "S(1,1) =     -0.70710678 \n"
            "> Fusion\n"
            "(0) x (0) =  (0) \n"
            "(0) x (1) =  (1) \n"
            "(1) x (1) =  (0) \n")
    transcript += (
        "> Browse Central charge\n"
        "Central charge              %s\n"
        "> Quit\n" % central)
    observation = KAC_REFERENCE.KAC.parse_source_output(
        transcript, include_full_data=include_full_data)
    observation["query"] = {
        "family": "single_factor_affine_wzw",
        "algebra_type": "A",
        "lie_rank": 1,
        "level": level,
    }
    observation["source_binary_sha256"] = BINARY_SHA
    return observation


def _must_fail(action):
    try:
        action()
    except (KeyError, ValueError):
        return
    raise AssertionError("invalid Kac universe or replay was accepted")


def main():
    with tempfile.TemporaryDirectory() as root:
        capture = KAC_REFERENCE._build_source_capture(
            capture=_capture, types_ranks={"A": [1]}, levels=[1, 2],
            max_primaries=2)
        capture_path = os.path.join(root, "source", "capture.json")
        _write(capture_path, capture)
        registry = {
            "schema": "sources-manifest@v3",
            "sources": {
                "kac": {
                    "pristine_binary_sha256": BINARY_SHA,
                    "source_capture_snapshot": {
                        "schema": "KacSourceCapture@v1",
                        "sha256": _sha(capture_path),
                    },
                },
            },
        }
        artifact_root = os.path.join(root, "artifacts")
        os.makedirs(artifact_root)
        universe, artifacts = KAC_UNIVERSE.generate(capture_path, registry)
        universe_path = os.path.join(artifact_root, "source_universe.json")
        KAC_UNIVERSE.SOURCE.save_source_universe(
            universe_path, universe, artifacts, artifact_root=artifact_root)
        result = INDEPENDENT.replay(
            universe_path, capture_path=capture_path,
            artifact_root=artifact_root, source_registry=registry,
            query_manifest_path=KAC_REFERENCE.QUERY_MANIFEST_PATH)
        assert result == {
            "query_point_count": 2,
            "parsed_record_count": 2,
            "full_fusion_record_count": 1,
            "metadata_only_record_count": 1,
        }
        records = universe["body"]["records"]
        full = next(record for record in records if record["source_locator"] == "A1_1")
        meta = next(record for record in records if record["source_locator"] == "A1_2")
        assert full["source_diagnostics"] == []
        assert meta["source_diagnostics"][0]["code"] == (
            "FULL_S_AND_FUSION_NOT_REQUESTED_BY_VERSIONED_DATA_DEPTH")

        profile_relative = next(
            mapping["artifact"]["file"]
            for mapping in full["comparison_mappings"]
            if mapping["state"] == "AVAILABLE")
        profile_path = os.path.join(artifact_root, profile_relative)
        profile = json.load(open(profile_path))
        assert profile["body"]["invariants"]["field_provenance"][-1] == {
            "field": "central_charge_mod_8",
            "basis": "EXACT_THEOREM_DERIVATION_FROM_SOURCE_COORDINATES",
        }
        changed = copy.deepcopy(profile)
        changed["body"]["invariants"]["central_charge_mod_8"] = "2/1"
        _write(profile_path, changed)
        _must_fail(lambda: INDEPENDENT.replay(
            universe_path, capture_path=capture_path,
            artifact_root=artifact_root, source_registry=registry,
            query_manifest_path=KAC_REFERENCE.QUERY_MANIFEST_PATH))
        _write(profile_path, profile)

        stale_capture = copy.deepcopy(capture)
        stale_capture["records"][0]["observations"]["full_capture"][
            "source_binary_sha256"] = "b" * 64
        stale_path = os.path.join(root, "source", "stale.json")
        _write(stale_path, stale_capture)
        stale_registry = copy.deepcopy(registry)
        stale_registry["sources"]["kac"]["source_capture_snapshot"][
            "sha256"] = _sha(stale_path)
        _must_fail(lambda: KAC_UNIVERSE.generate(
            stale_path, stale_registry))

        # A missing/call-failed field is not an empty exact value or a source
        # refutation. Keep every query and its source-depth diagnosis.
        for name in ("header", "display", "central_charge"):
            for state in ("SOURCE_FIELD_ABSENT", "SOURCE_PARSE_UNRESOLVED",
                          "SOURCE_NOT_REQUESTED", "SOURCE_CALL_FAILED"):
                unresolved = copy.deepcopy(capture)
                source_record = unresolved["records"][0]
                fields = source_record["observations"][
                    source_record["canonical_observation"]]["fields"]
                fields[name]["state"] = state
                _write(stale_path, unresolved)
                stale_registry["sources"]["kac"]["source_capture_snapshot"][
                    "sha256"] = _sha(stale_path)
                partial, partial_artifacts = KAC_UNIVERSE.generate(stale_path, stale_registry)
                assert len(partial["body"]["records"]) == 2
                assert partial["body"]["enumeration"]["unresolved_source_record_count"] == 1
                assert len(partial_artifacts) == 1
                assert partial_artifacts.items() <= artifacts.items()
                record = next(row for row in partial["body"]["records"]
                              if row["record_id"] == source_record["source_record_id"])
                assert record["parse_state"] == "SOURCE_PARSE_UNRESOLVED"
                assert all(row["state"] == "UNAVAILABLE" for row in record["comparison_mappings"])
                assert record["source_diagnostics"] == [{
                    "code": "VALIDATION_MAPPING_SOURCE_METADATA_UNRESOLVED",
                    "raw_item_ids": record["raw_item_ids"],
                }]

        # No decimal central-charge token is silently promoted to an exact
        # source field. Its exact comparison value follows the WZW coordinates.
        changed = copy.deepcopy(capture["records"][0])
        fields = changed["observations"][changed["canonical_observation"]]["fields"]
        fields["central_charge"]["token"] = "1.1"
        assert KAC_UNIVERSE._record_profile(changed) == KAC_UNIVERSE._record_profile(
            capture["records"][0])
        fields["display"]["rows"].pop()
        _must_fail(lambda: KAC_UNIVERSE._record_profile(changed))
        _must_fail(lambda: KAC_UNIVERSE.generate(stale_path, registry))
        try:
            KAC_UNIVERSE.generate(os.path.join(root, "absent.json"), registry)
        except FileNotFoundError:
            pass
        else:
            raise AssertionError("missing source was not an operational failure")

    print(
        "source_universe_kac_test=PASS exact query records, transcript and "
        "binary provenance, field-level derivation, source-depth retention, "
        "fresh replay, and independent parser rejection controls")


if __name__ == "__main__":
    main()
