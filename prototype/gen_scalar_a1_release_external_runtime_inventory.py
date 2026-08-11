"""Atomically regenerate the path-free current-runtime inventory candidate."""

import os
import tempfile

import scalar_a1_release_external_runtime_inventory as INVENTORY
import scalar_a1_release_runtime_record as RUNTIME_RECORD


def main():
    document = INVENTORY.expected_document()
    INVENTORY.validate_document(document)
    raw = RUNTIME_RECORD.canonical_bytes(document)
    directory = os.path.dirname(INVENTORY.DEFAULT_INVENTORY)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-release-external-runtime-inventory-",
        suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, INVENTORY.DEFAULT_INVENTORY)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(document["inventory_id"])


if __name__ == "__main__":
    main()
