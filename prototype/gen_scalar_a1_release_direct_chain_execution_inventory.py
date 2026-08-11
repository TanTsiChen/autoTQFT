"""Atomically regenerate the selected direct-chain execution inventory."""

import os
import tempfile

import canonical_identity as CI
import scalar_a1_release_direct_chain_execution_inventory as INVENTORY


def main():
    document = INVENTORY.expected_document()
    raw = CI.canonical_bytes(document)
    directory = os.path.dirname(INVENTORY.DEFAULT_INVENTORY)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-release-direct-chain-execution-",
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
