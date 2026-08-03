"""Adversarial controls for common exact Atlas assembly mechanics."""

import copy

import atlas_record_assembly_engine as ENGINE
import canonical_identity as CI
import kb_identity_v2 as K2


def rejects(action, label):
    try:
        action()
    except (ValueError, CI.IdentityCollisionError, ENGINE.RecordAssemblyConflict):
        return
    raise AssertionError("invalid common record assembly accepted: " + label)


def _identity(namespace, label, **payload):
    return CI.mint_identity(
        "autotqft.test.common-record-assembly.%s@v1" % label,
        namespace, payload or {"label": label})


def main():
    key = _identity("TK", "key")
    first = _identity("TR", "first", key=key, value=True)
    second = _identity("TR", "second", key=key, value=False)

    def projection(record):
        return record["payload"]["key"], record["payload"]["value"]

    rows, count = ENGINE.exclusive_exact_value_groups(
        [first, second], projection=projection,
        reference_factory=K2.canonical_identity_reference,
        copy_exact=copy.deepcopy,
        value_group_schema="test-value-group@v1",
        key_group_schema="test-key-group@v1")
    assert count == 1
    assert rows[0]["outcome"] == "CONFLICT"
    assert rows[0]["distinct_value_count"] == 2
    assert all(row["record_count"] == 1 for row in rows[0]["value_groups"])

    ENGINE.require_exact_identity_cover(
        {first["id"]: first}, {first["id"]: copy.deepcopy(first)},
        "test exact cover", streaming=True)
    rejects(
        lambda: ENGINE.require_exact_identity_cover(
            {first["id"]: first}, {second["id"]: second},
            "test exact cover", streaming=True),
        "unequal record covers")

    print(
        "atlas_record_assembly_engine_test: exact value conflicts, complete "
        "proof retention, canonical grouping, and full-identity cover passed")


if __name__ == "__main__":
    main()
