"""Original property checks on complete categories, with derived cold views.

The checker freezes parent references, actual witnesses and outcomes together.
Retention writes those original bytes; it cannot bless an edited view. Summaries
and tags are derived, never a second stored source of mathematical truth.
The one evidence binding detects changes; it does not authenticate an arbitrary
producer or prove its calculations. No signature or current-source lock is used.
"""

from dataclasses import dataclass
import os
from pathlib import Path
import tempfile

from autotqft.evidence import category as CATEGORY, exact_json as JSON, files as FILES, reference as REFERENCE
from autotqft.evidence.category_contract import category_property_summary, category_property_tags

SCHEMA = "category-properties@v1"


def _validate(document):
    if (type(document) is not dict or set(document) != {
            "schema", "category_reference", "presentation_reference", "scope", "witnesses", "checks"}
            or document["schema"] != SCHEMA or document["scope"] not in {"NF", "NFR"}):
        raise ValueError("invalid category-property evidence (summaries are derived, not retained)")
    for name in ("category_reference", "presentation_reference"):
        REFERENCE.validate(document[name])
    if (type(document["witnesses"]) is not dict or set(document["witnesses"]) - {"gram", "twists"}
            or type(document["checks"]) is not dict):
        raise ValueError("incomplete property evidence")
    return document


@dataclass(frozen=True, init=False)
class PropertyRecord:
    """Immutable check-owned bytes; inspection returns a detached copy."""

    raw: bytes

    def __repr__(self):
        return f"{type(self).__name__}(bytes={len(self.raw)})"

    @classmethod
    def _from_raw(cls, raw):
        result = object.__new__(cls)
        object.__setattr__(result, "raw", raw)
        return result

    @classmethod
    def load(cls, raw):
        if not isinstance(raw, bytes):
            raise TypeError("property records require original bytes")
        envelope = JSON.loads_source_json(raw, allow_float=True)
        if type(envelope) is not dict or set(envelope) != {"document", "reference"}:
            raise ValueError("invalid property record")
        document = envelope["document"]
        if envelope["reference"] != REFERENCE.build("category-properties", SCHEMA, JSON.source_bytes(document)):
            raise ValueError("property checks or witnesses differ from their retained bytes")
        _validate(document)
        return cls._from_raw(raw)

    @property
    def document(self):
        return JSON.loads_source_json(self.raw, allow_float=True)["document"]

    @property
    def reference(self):
        return JSON.loads_source_json(self.raw, allow_float=True)["reference"]


def assess(retained_root, *, gram=None, twists=None, seconds=None, progress=None):
    """Check selected properties and return their immutable original record."""
    inspected = CATEGORY.read(retained_root, include_construction=False)
    braided = inspected["proposition_profile"] == "braided-fusion-category-validity@v1"
    # Snapshot before any callback/native work. Caller mutations cannot change
    # the witnesses on which the check and its retained binding are based.
    witnesses = JSON.loads_source_json(JSON.source_bytes({name: value for name, value in (
        ("gram", gram), ("twists", twists)) if value is not None}), allow_float=True)
    from autotqft.verification import properties
    result = properties.assess(JSON.loads_source_json(inspected["complete_spec_raw"]),
        braided=braided, seconds=seconds, progress=progress, **witnesses)
    document = dict(schema=SCHEMA, category_reference=inspected["result_reference"],
        presentation_reference=inspected["complete_presentation_reference"],
        scope="NFR" if braided else "NF", witnesses=witnesses, checks=result["checks"])
    # The producer, not the writer, binds the exact checked witness/outcomes.
    reference = REFERENCE.build("category-properties", SCHEMA, JSON.source_bytes(document))
    return PropertyRecord._from_raw(JSON.source_bytes({"document": document, "reference": reference}))


def retain(record, path):
    """Write original check-owned bytes, never rebuild evidence from a view."""
    if not isinstance(record, PropertyRecord):
        raise TypeError("retain requires an original PropertyRecord, not an editable assessment")
    direct, _ = FILES.resolve_output_path(path, Path(__file__).resolve().parents[3], "category properties")
    path = Path(direct)
    if path.parent.is_symlink() or not path.parent.is_dir() or os.path.lexists(path):
        raise ValueError("category properties need a fresh file with an existing ordinary parent")
    with tempfile.TemporaryDirectory(prefix=".properties-", dir=path.parent) as staging:
        temporary = Path(staging) / "record"
        FILES.write_bytes_new(temporary, record.raw)
        os.link(temporary, path)
    FILES.fsync_directory(path.parent)
    return record.reference


def read(path, retained_root):
    """Read exact checked inputs and derive their properties without algebra.

    This checks the original evidence association, not producer authenticity.
    Missing/bad supplements affect only this optional read, never the parent.
    """
    record = PropertyRecord.load(FILES.read_regular(Path(path), "category properties"))
    inspected = CATEGORY.read(retained_root, include_construction=False)
    braided = inspected["proposition_profile"] == "braided-fusion-category-validity@v1"
    return inspect_record(record, category_reference=inspected["result_reference"],
        presentation_reference=inspected["complete_presentation_reference"],
        spec=JSON.loads_source_json(inspected["complete_spec_raw"]), braided=braided)


def inspect_record(record, *, category_reference, presentation_reference, spec, braided):
    """Join original checks to a caller's publicly reopened complete category.

    The caller owns that category read. This is the same cold association and
    consequence rule as :func:`read`, without reopening a second archive or
    promoting an editable inspection view into an original property record.
    """
    if not isinstance(record, PropertyRecord):
        raise TypeError("property receiving requires an original PropertyRecord")
    record = PropertyRecord.load(record.raw)
    document = record.document
    if (document["category_reference"] != category_reference
            or document["presentation_reference"] != presentation_reference
            or document["scope"] != ("NFR" if braided else "NF")):
        raise ValueError("properties concern a different original category or proof")
    summary = category_property_summary(spec, braided=braided,
        witnesses=document["witnesses"], checks=document["checks"])
    return {"assessment": dict(document, properties=summary), "reference": record.reference,
            "tags": category_property_tags(summary, braided=braided)}


def main(argv=None):
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Optional properties of a complete NF/NFR proof; no category admission gate")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("assess")
    check.add_argument("category", type=Path)
    check.add_argument("output", type=Path, help="New supplement file; original category is unchanged")
    check.add_argument("--gram", type=Path, help="Exact Gram blocks keyed by a|b|c")
    check.add_argument("--twists", type=Path, help="Exact twists keyed by original simple labels")
    check.add_argument("--seconds", type=float, help="Optional native property-check wall allowance")
    reopen = commands.add_parser("read")
    reopen.add_argument("category", type=Path)
    reopen.add_argument("supplement", type=Path)
    args = parser.parse_args(argv)
    if args.command == "assess":
        witnesses = {name: JSON.loads_source_json(FILES.read_regular(path, name), allow_float=True)
            for name in ("gram", "twists") if (path := getattr(args, name)) is not None}
        def progress(event):
            print(JSON.source_bytes(event).decode(), file=sys.stderr, flush=True)
        record = assess(args.category, seconds=args.seconds, progress=progress, **witnesses)
        retain(record, args.output)
        result = read(args.output, args.category)
    else:
        result = read(args.supplement, args.category)
    print(JSON.source_bytes(result).decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
