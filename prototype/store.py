"""Minimal pre-ledger persistence (prototype), per ADR 0003.

Content-addressed immutable artifacts + an append-only record log. Preserves
identity, provenance, immutability and replayability; defers the full
ledger/genesis machinery of docs/WRITE_PROTOCOL_AND_INTEGRITY.md. Designed so
records migrate into that ledger later without changing digests or meaning.

Timestamps and other ingestion metadata are intentionally NOT hashed into
identity (per the write protocol, ingestion time must not affect artifact
identity); the prototype omits them so runs are reproducible.
"""
import hashlib
import json
from pathlib import Path


def canonical_bytes(obj):
    """Deterministic canonical serialization used for content identity."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def digest(obj):
    return "sha256:" + hashlib.sha256(canonical_bytes(obj)).hexdigest()


class Store:
    def __init__(self, root):
        self.root = Path(root)
        (self.root / "artifacts").mkdir(parents=True, exist_ok=True)
        self.log = self.root / "records.log"

    def _artifact_path(self, d):
        return self.root / "artifacts" / (d.replace(":", "_") + ".json")

    def put_artifact(self, obj):
        """Store an immutable artifact; return its content digest (idempotent)."""
        d = digest(obj)
        p = self._artifact_path(d)
        if not p.exists():
            p.write_bytes(canonical_bytes(obj))
        return d

    def get_artifact(self, d):
        return json.loads(self._artifact_path(d).read_bytes())

    def append_record(self, record):
        """Append an immutable record to the log; return its record id.

        The id is the digest of the record content only, so it does not embed
        itself. Corrections are appended as new superseding records.
        """
        rid = digest(record)
        line = json.dumps(dict(record, record_id=rid), sort_keys=True, ensure_ascii=False)
        with self.log.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
        return rid

    def records(self):
        if not self.log.exists():
            return []
        return [json.loads(l) for l in self.log.read_text(encoding="utf-8").splitlines() if l.strip()]
