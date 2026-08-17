"""Cheap boundary control for root-derived current terminal cardinalities.

The independent layer implementations retain their frozen receipt validators,
but their live replay functions must accept the exact counts selected by the
content-addressed terminal root.  This source-bound control complements, and
does not replace, an actual independent replay of that root.
"""

from pathlib import Path


HERE = Path(__file__).resolve().parent
LAYER_LOCAL_COUNTS = {
    49: (24, 735),
    58: (23, 348),
    62: (9, 307),
    66: (13, 340),
    70: (10, 414),
    80: (24, None),
    83: (3, 406),
    85: (5, 60),
}
FROZEN_TOTALS = {
    37: (1015, 6639, 904, 822),
    49: (1015, 6639, 928, 1557),
    58: (1015, 6639, 951, 1905),
    62: (1015, 6639, 960, 2212),
    66: (1015, 6639, 973, 2552),
    70: (1015, 6639, 983, 2966),
    80: (1015, 6639, 1007, 6173),
    83: (1015, 6639, 1010, 6579),
    85: (1015, 6639, 1015, 6639),
}


def _live_function(layer):
    path = HERE / "jl" / "src" / (
        f"ScalarA1ReleaseIndependentLayer{layer}Replay.jl")
    source = path.read_text(encoding="utf-8")
    marker = f"function replay_terminal_layer{layer}"
    assert source.count(marker) == 1
    return " ".join(source.split(marker, 1)[1].split())


def main():
    layer37 = _live_function(37)
    assert "extracted == declared" in layer37
    for value in FROZEN_TOTALS[37]:
        assert str(value) not in layer37

    for layer, (local_artifacts, local_occurrences) in (
            LAYER_LOCAL_COUNTS.items()):
        live = _live_function(layer)
        predecessor = 37 if layer == 49 else {
            58: 49, 62: 58, 66: 62, 70: 66,
            80: 70, 83: 80, 85: 83,
        }[layer]
        for required in (
                f"predecessor.layer_profile_count == {predecessor}",
                "predecessor.manifest_id == manifest_id",
                "predecessor.terminal_profile_registry_id == registry_id",
                "predecessor.physical_artifact_count == length(references)",
                "predecessor.physical_occurrence_count == length(manifest",
                "extracted == declared",
                "expected_layer_artifact_ids = sort(String[",
                "layer_artifact_ids == expected_layer_artifact_ids"):
            assert required in live
        if local_occurrences is None:
            assert f"length(new_artifact_ids) == {local_artifacts}" in live
            assert "length(extracted_new) == 3207" not in live
        else:
            assert (
                f"length(new_artifact_ids) == {local_artifacts} && "
                f"length(extracted_new) == {local_occurrences}") in live
        for value in FROZEN_TOTALS[layer]:
            assert str(value) not in live

    layer80_source = (HERE / "jl" / "src" /
                      "ScalarA1ReleaseIndependentLayer80Replay.jl").read_text(
                          encoding="utf-8")
    compact_source = " ".join(layer80_source.split())
    assert "((524, 2520), (499, 2477))" not in compact_source
    for required in (
            "expected == declared",
            "all(row -> row.dependency_artifact_id in source_ids, declared)",
            'length(body["roots"]) == 2',
            "length(validated_source_manifests) == 2"):
        assert required in compact_source

    layer85_source = (HERE / "jl" / "src" /
                      "ScalarA1ReleaseIndependentLayer85Replay.jl").read_text(
                          encoding="utf-8")
    layer70_projection = layer85_source.split(
        "function _layer70_predecessor", 1)[1].split(
            "function _route_joins", 1)[0]
    compact_projection = " ".join(layer70_projection.split())
    assert "length(ids) == 983" not in compact_projection
    assert "length(occurrences) == 2966" not in compact_projection
    for required in (
            "expected_ids = sort(String[",
            "ids == expected_ids",
            "all(row -> row.dependency_artifact_id in id_set, occurrences)"):
        assert required in compact_projection

    print(
        "scalar_a1_fresh_current_terminal_cardinality_boundary_test: live "
        "37--85 replay functions bind one exact root and its complete "
        "manifest-filtered projections without historical total-count "
        "truncation, while every local artifact universe stays structurally "
        "fixed and every declared occurrence remains exactly replayed; the "
        "layer-80 route/source-closure occurrence count and the layer-85 "
        "helper's layer-70 projection follow their selected root instead of "
        "the historical receipt snapshot")


if __name__ == "__main__":
    main()
