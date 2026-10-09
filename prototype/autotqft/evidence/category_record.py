"""One exact category check and its original evidence, independent of producers.

This is the successor's bounded proof product, not a research run or a catalogue
identity. An N/F/R proof may include one complete proved N/F parent. There is no
general proof graph. The single digest protects the retained scientific record;
it is not a source-version lock or an identity for a development request.
"""

import base64
import copy
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import tempfile

from autotqft.evidence import exact_json as JSON, files as FILES, reference as REFERENCE

OUTCOMES = frozenset({"PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
                      "UNSUPPORTED", "UNRESOLVED"})
FORMAT = "exact-category-record@1"
FILE = "CATEGORY.json"


def _record_bytes(value):
    # This is an evidence envelope, not a normalized mathematical identity.
    # JSON escapes preserve diagnostic strings (including filesystem surrogate
    # escapes). The exact subject, witnesses and source remain original bytes.
    return json.dumps(value, ensure_ascii=True, allow_nan=False,
                      sort_keys=True, separators=(",", ":")).encode("ascii")


def _validate(body, parent_record=None):
    if (type(body) is not dict or set(body) != {
            "format", "scope", "input", "checks", "runtime", "sources", "fusion_parent", "witnesses"}
            or body["format"] != FORMAT or body["scope"] not in {"NF", "NFR"}):
        raise ValueError("not a complete category-check record")
    if type(body["input"]) is not str:
        raise ValueError("category record is missing its original input bytes")
    base64.b64decode(body["input"], validate=True)
    witnesses = body["witnesses"]
    if (type(witnesses) is not dict or set(witnesses) - {"splitting_basis", "coefficient_coordinates", "near_group_source"}
            or any(type(raw) is not str for raw in witnesses.values())):
        raise ValueError("category witnesses must contain their original encoded bytes")
    for raw in witnesses.values():
        base64.b64decode(raw, validate=True)
    parent = body["fusion_parent"]
    if parent is not None:
        if body["scope"] != "NFR" or type(parent) is not str:
            raise ValueError("only an N/F/R check can use a proved N/F parent")
        original = parent_record if parent_record is not None else CategoryRecord.load(parent.encode("utf-8"))
        if original.scope != "NF" or original.outcome != "PROVED":
            raise ValueError("braiding needs a complete positive N/F parent")
    stages = ["intake", "fusion_binding" if parent is not None else "fusion"]
    if body["scope"] == "NFR":
        stages.append("braiding")
    checks = body["checks"]
    if type(checks) is not list or not checks or len(checks) > len(stages):
        raise ValueError("category check has an incomplete or extra predicate trace")
    for index, check in enumerate(checks):
        if (type(check) is not dict or set(check) != {"stage", "outcome", "detail"}
                or check["stage"] != stages[index] or check["outcome"] not in OUTCOMES
                or type(check["detail"]) is not str
                or (index < len(checks) - 1 and check["outcome"] != "PROVED")):
            raise ValueError("category check has an invalid predicate trace")
    if checks[-1]["outcome"] == "PROVED" and len(checks) != len(stages):
        raise ValueError("partial verification is not a complete positive proof")
    if parent is not None and body["sources"] is None:
        sources = original.sources
    else:
        if type(body["sources"]) is not dict or any(type(raw) is not str for raw in body["sources"].values()):
            raise ValueError("category sources must contain original encoded bytes")
        sources = {name: base64.b64decode(raw, validate=True) for name, raw in body["sources"].items()}
    if type(body["runtime"]) is not dict or type(sources) is not dict:
        raise ValueError("category check lacks recorded implementation information")
    if checks[-1]["outcome"] == "PROVED" and (not sources or not body["runtime"]):
        raise ValueError("positive proof lacks its implementation or runtime")
    for name, source in sources.items():
        path = PurePosixPath(name)
        if (path.is_absolute() or ".." in path.parts
                or "\\" in name or path.as_posix() != name or name == "."):
            raise ValueError("recorded source must have a relative name")
    return (original if parent is not None else None), sources


@dataclass(frozen=True, init=False)
class CategoryRecord:
    """Immutable original evidence; reads never execute or import a verifier."""

    raw: bytes
    _body: dict
    _parent: object
    _source_bytes: dict
    _reference: dict

    @classmethod
    def _from_parts(cls, raw, body, parent, sources):
        """Freeze validated evidence and compute its original-byte address once."""
        result = object.__new__(cls)
        object.__setattr__(result, "raw", raw)
        object.__setattr__(result, "_body", body)
        object.__setattr__(result, "_parent", parent)
        object.__setattr__(result, "_source_bytes", sources)
        address = REFERENCE.build("category-record", FORMAT, raw)
        address["artifact_id"] += "-" + address["sha256"]
        object.__setattr__(result, "_reference", address)
        return result

    @classmethod
    def load(cls, raw):
        if not isinstance(raw, bytes):
            raise TypeError("category record requires immutable original bytes")
        doc = JSON.loads_source_json(raw, "category check record", allow_float=True)
        if type(doc) is not dict or set(doc) != {"body", "sha256"}:
            raise ValueError("category record has no original-byte binding")
        if hashlib.sha256(_record_bytes(doc["body"])).hexdigest() != doc["sha256"]:
            raise ValueError("category evidence differs from its original binding")
        parent, sources = _validate(doc["body"])
        return cls._from_parts(raw, doc["body"], parent, sources)

    @classmethod
    def build(cls, *, raw, braided, checks, runtime, sources, fusion_parent=None, witnesses=None):
        if not isinstance(raw, bytes) or type(braided) is not bool:
            raise TypeError("category evidence needs original bytes and an explicit scope")
        if fusion_parent is not None and not isinstance(fusion_parent, cls):
            raise TypeError("parent evidence must be an already checked category record")
        if type(sources) is not dict or any(not isinstance(raw, bytes) for raw in sources.values()):
            raise TypeError("implementation source must be original bytes")
        witnesses = {} if witnesses is None else witnesses
        if type(witnesses) is not dict or any(not isinstance(raw, bytes) for raw in witnesses.values()):
            raise TypeError("mathematical witnesses must be original bytes")
        body = dict(format=FORMAT, scope="NFR" if braided else "NF",
                    input=base64.b64encode(raw).decode("ascii"), checks=checks,
                    witnesses={name: base64.b64encode(value).decode("ascii")
                               for name, value in witnesses.items()},
                    runtime=copy.deepcopy(runtime),
                    sources=None if fusion_parent is not None and sources == fusion_parent.sources else {
                        name: base64.b64encode(source).decode("ascii") for name, source in sources.items()},
                    fusion_parent=None if fusion_parent is None else fusion_parent.raw.decode("utf-8"))
        body["checks"] = copy.deepcopy(checks)
        parent, source_bytes = _validate(body, fusion_parent)
        # The complete input and any NF parent dominate this body. Serialize it
        # once for both its binding and the enclosing record, preserving the
        # exact existing envelope bytes rather than walking the body twice.
        body_raw = _record_bytes(body)
        digest = hashlib.sha256(body_raw).hexdigest().encode("ascii")
        raw_record = b"".join((b'{"body":', body_raw, b',"sha256":"', digest, b'"}'))
        return cls._from_parts(raw_record, body, parent, source_bytes)

    @property
    def body(self):
        return copy.deepcopy(self._body)

    @property
    def sources(self):
        """A child reuses its parent's unchanged source bundle, not a second copy."""
        return dict(self._source_bytes)

    @property
    def scope(self):
        return self._body["scope"]

    @property
    def outcome(self):
        return self._body["checks"][-1]["outcome"]

    @property
    def input_bytes(self):
        return base64.b64decode(self._body["input"], validate=True)

    @property
    def fusion_parent(self):
        """The already checked original NF evidence, when this is an R extension."""
        return self._parent

    @property
    def witnesses(self):
        """Original proposals, not a claim that each selected witness succeeded."""
        return {name: base64.b64decode(raw, validate=True) for name, raw in self._body["witnesses"].items()}


def retain(record, path):
    """Write one complete record, including negative and operational evidence."""
    if not isinstance(record, CategoryRecord):
        raise TypeError("retention requires an already checked record")
    destination = Path(path)
    with tempfile.TemporaryDirectory(prefix=".category-", dir=destination.parent) as staging:
        complete = Path(staging) / "record"
        FILES.write_bytes_new(complete, record.raw)
        # Publish complete bytes without replacing an existing scientific record.
        os.link(complete, destination)
        # Optional lookup hint: reuse the existing product address, not another
        # evidence binding. Cold reads require only the original record. A hint
        # write failure does not invalidate or remove a completed scientific record.
        try:
            hint = Path(staging) / "hint"
            FILES.write_bytes_new(hint, reference(record)["artifact_id"].encode("ascii"))
            hint.replace(destination.with_name(destination.name + ".id"))
        except OSError:
            pass
        FILES.fsync_directory(destination.parent)
    return record


def reference(record):
    """Address the complete original proof, not its category equivalence class."""
    return dict(record._reference)


def input_reference(record):
    """Address the original mathematical input of this proof."""
    result = REFERENCE.build("category-input", "spec@v3", record.input_bytes)
    result["artifact_id"] += "-" + result["sha256"]
    return result


def reopen(path):
    """Check stored evidence without today's code, backend, producer or database."""
    return CategoryRecord.load(FILES.read_regular(Path(path), "category record"))
