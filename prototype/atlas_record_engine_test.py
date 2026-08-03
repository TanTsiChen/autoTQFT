"""Exact generic-graph and order-invariance controls for the record engine."""

import copy

import atlas_record_engine as ENGINE
import canonical_identity as CI


EDGE_SCHEMA = "synthetic-scientific-record-dependency-edge@v1"


def rejects(action, label):
    try:
        action()
    except (ValueError, ENGINE.RecordGraphConflict):
        return
    raise AssertionError("invalid generic record graph accepted: " + label)


def _identity(name):
    return CI.mint_identity(
        "autotqft.test.generic-record@v1", "GR", {"name": name})


def _edges(records, dependencies):
    return ENGINE.build_dependency_edges(
        records,
        lambda record: [
            (role, dependencies[dependency_id])
            for role, dependency_id in record["payload"].get(
                "dependencies", [])],
        edge_schema=EDGE_SCHEMA,
        dependency_field="dependency_record",
        dependent_field="dependent_record")


def main():
    root = CI.mint_identity(
        "autotqft.test.generic-record@v1", "GR", {
            "name": "root", "dependencies": []})
    assert ENGINE.mint_identity_streaming(
        "autotqft.test.generic-record@v1", "GR", {
            "name": "root", "dependencies": []}) == root
    ENGINE.validate_identity_streaming(root)
    assert ENGINE.compare_identity_for_write_streaming(
        root, copy.deepcopy(root))
    assert ENGINE.iterative_canonical_compare([1, 2], [1, 3]) == -1
    assert ENGINE.iterative_canonical_compare([1, 3], [1, 2]) == 1
    assert ENGINE.iterative_canonical_compare([1, 2], [1, 2]) == 0
    child = CI.mint_identity(
        "autotqft.test.generic-record@v1", "GR", {
            "name": "child",
            "dependencies": [["support_dependency", root["id"]]],
        })
    leaf = CI.mint_identity(
        "autotqft.test.generic-record@v1", "GR", {
            "name": "leaf",
            "dependencies": [["scientific_dependency", child["id"]]],
        })
    records = {value["id"]: value for value in (root, child, leaf)}
    dependencies = dict(records)
    edges = _edges(records, dependencies)
    streaming_edges = ENGINE.build_dependency_edges(
        records,
        lambda record: [
            (role, dependencies[dependency_id])
            for role, dependency_id in record["payload"].get(
                "dependencies", [])],
        edge_schema=EDGE_SCHEMA,
        dependency_field="dependency_record",
        dependent_field="dependent_record",
        streaming=True)
    assert streaming_edges == edges
    for edge in streaming_edges:
        assert edge["dependency_record"]["canonical_identity"] is records[
            edge["dependency_record"]["id"]]
        assert edge["dependent_record"]["canonical_identity"] is records[
            edge["dependent_record"]["id"]]
    reversed_records = {
        value["id"]: value for value in (leaf, child, root)}
    assert _edges(reversed_records, dependencies) == edges
    ENGINE.validate_acyclic(
        records, edges, dependency_field="dependency_record",
        dependent_field="dependent_record")
    assert [value["id"] for value in ENGINE.dependency_descendants(
        root["id"], records, edges, dependency_field="dependency_record",
        dependent_field="dependent_record")] == sorted(
            (child["id"], leaf["id"]))
    assert ENGINE.dependency_sets(
        records, edges, dependency_field="dependency_record",
        dependent_field="dependent_record") == {
            root["id"]: set(), child["id"]: {root["id"]},
            leaf["id"]: {child["id"]},
        }

    receipts = []
    for record in (root, child, leaf):
        receipt = CI.mint_identity(
            "autotqft.test.generic-admission-receipt@v1", "RA", {
                "record": ENGINE.identity_reference(record)})
        receipts.append(ENGINE.identity_reference(receipt))
    admission = ENGINE.build_admission_graph(
        receipts,
        lambda receipt: receipt["payload"]["record"]["canonical_identity"],
        lambda record: [
            (role, dependencies[dependency_id])
            for role, dependency_id in record["payload"]["dependencies"]],
        edge_schema=EDGE_SCHEMA,
        dependency_field="dependency_record",
        dependent_field="dependent_record")
    streaming_admission = ENGINE.build_admission_graph(
        receipts,
        lambda receipt: receipt["payload"]["record"]["canonical_identity"],
        lambda record: [
            (role, dependencies[dependency_id])
            for role, dependency_id in record["payload"]["dependencies"]],
        edge_schema=EDGE_SCHEMA,
        dependency_field="dependency_record",
        dependent_field="dependent_record",
        streaming=True)
    assert streaming_admission == admission
    assert admission["records"] == records
    assert admission["dependency_edges"] == edges
    assert admission["receipt_accounting_sha256"] == (
        ENGINE.accounting_sha256(receipts))
    assert admission["dependency_accounting_sha256"] == (
        ENGINE.accounting_sha256(edges))
    rejects(
        lambda: ENGINE.collect_admission_records(
            [receipts[0], receipts[0]],
            lambda receipt: receipt["payload"]["record"][
                "canonical_identity"]),
        "one record received two receipts")

    rejects(
        lambda: _edges(
            {child["id"]: child, leaf["id"]: leaf}, dependencies),
        "dependency closure omitted a root")
    rejects(
        lambda: ENGINE.build_dependency_edges(
            records,
            lambda record: (
                [("duplicate", root), ("duplicate", root)]
                if record["id"] == child["id"] else []),
            edge_schema=EDGE_SCHEMA,
            dependency_field="dependency_record",
            dependent_field="dependent_record"),
        "duplicate edge")

    cycle_root = CI.mint_identity(
        "autotqft.test.generic-record@v1", "GR", {
            "name": "cycle-root", "dependencies": []})
    cycle_child = CI.mint_identity(
        "autotqft.test.generic-record@v1", "GR", {
            "name": "cycle-child", "dependencies": []})
    cycle_records = {
        cycle_root["id"]: cycle_root, cycle_child["id"]: cycle_child}
    cycle_edges = [
        {
            "schema": EDGE_SCHEMA,
            "role": "cycle",
            "dependency_record": ENGINE.identity_reference(cycle_root),
            "dependent_record": ENGINE.identity_reference(cycle_child),
        },
        {
            "schema": EDGE_SCHEMA,
            "role": "cycle",
            "dependency_record": ENGINE.identity_reference(cycle_child),
            "dependent_record": ENGINE.identity_reference(cycle_root),
        },
    ]
    rejects(
        lambda: ENGINE.validate_acyclic(
            cycle_records, cycle_edges,
            dependency_field="dependency_record",
            dependent_field="dependent_record"),
        "dependency cycle")

    changed = copy.deepcopy(root)
    changed["payload"]["name"] = "collision"
    rejects(
        lambda: ENGINE.validate_record_map({root["id"]: changed}),
        "identity body changed without remint")
    rejects(
        lambda: ENGINE.dependency_descendants(
            _identity("outside")["id"], records, edges,
            dependency_field="dependency_record",
            dependent_field="dependent_record"),
        "descendant target outside graph")

    original_stream_digest = ENGINE._stream_identity_digest
    ENGINE._stream_identity_digest = lambda _envelope: "a" * 64
    try:
        collision_a = ENGINE.mint_identity_streaming(
            "autotqft.test.generic-record@v1", "GR", {"name": "a"})
        collision_b = ENGINE.mint_identity_streaming(
            "autotqft.test.generic-record@v1", "GR", {"name": "b"})
        assert collision_a["id"] == collision_b["id"]
        rejects(
            lambda: ENGINE.compare_identity_for_write_streaming(
                collision_a, collision_b),
            "streaming equal address with different complete envelopes")
    finally:
        ENGINE._stream_identity_digest = original_stream_digest

    print(
        "atlas_record_engine_test: legacy/streaming byte-equivalent mint, "
        "validation, full-envelope comparison, canonical order, exact closure, "
        "shared physical endpoints, identity collision, duplicate, cycle, and "
        "descendant controls passed")


if __name__ == "__main__":
    main()
