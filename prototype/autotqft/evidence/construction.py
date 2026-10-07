"""Optional mathematical construction information beside a complete proof.

The proof remains independently readable. These recorded coordinates and source
references do not prove representation laws, category identity or physical
symmetry. No proposal schema, constructor or research ledger is read here.
"""

import os
from pathlib import Path
import tempfile

from autotqft.evidence import exact_json as CI, files as FILES, reference as REFERENCE

FILE = "CONSTRUCTION.json"
SCHEMA = "category-construction-information@v1"


def retain(root, subject, information, *, source=None):
    """Bind proposed construction information to exact data, not an executor.

    This does not prove the category or any representation law. Category callers
    publish it beside their positive proof; mathematical operations never need it.
    """
    REFERENCE.validate(subject)
    if type(information) is not dict or "spec" in information:
        raise ValueError("construction information must not duplicate the complete presentation")
    if source is not None:
        REFERENCE.validate(source)
    document = {"subject": subject, "information": information}
    if source is not None:
        document["source"] = source
    # These are untrusted construction/research inputs, not a category proof.
    # Mathematical consumers check selected coordinates; annotations stay inert.
    raw = CI.source_bytes(document)
    # Publish a complete optional record without replacing an earlier one.
    # Failure leaves the separately published category proof usable.
    with tempfile.TemporaryDirectory(prefix=".construction-", dir=root) as staging:
        temporary = Path(staging) / FILE
        FILES.write_bytes_new(temporary, raw)
        os.link(temporary, Path(root) / FILE)
    FILES.fsync_directory(root)
    return REFERENCE.build("construction-information", SCHEMA, raw)


def read(root, subject):
    """Read only the supplied information and its original complete subject.

    An absent record means not recorded, not absent mathematical structure.
    A malformed record is a storage/input error, never a category refutation;
    callers can still use the independent complete proof without this record.
    """
    REFERENCE.validate(subject)
    path = Path(root) / FILE
    if not path.exists() and not path.is_symlink():
        return None
    raw = FILES.read_regular(path, "construction information")
    document = CI.loads_source_json(raw, "construction information", allow_float=True)
    if (type(document) is not dict or set(document) - {"subject", "information", "source"} or
            document.get("subject") != subject or
            type(document.get("information")) is not dict or "spec" in document["information"]):
        raise ValueError("construction information does not bind the complete presentation")
    if "source" in document:
        REFERENCE.validate(document["source"])
    return document, REFERENCE.build("construction-information", SCHEMA, raw), raw


def splitting_basis(spec, information):
    """Select supplied exact basis coordinates, not a verification verdict."""
    if information is None or spec["indexing"] != "multiplicity@v2":
        return None
    if information.get("splitting_basis") is not None:
        return information["splitting_basis"]
    data = information.get("representation_data")
    if data is None or data.get("fusion_basis") is None:
        return None
    return {"simple_modules": [
        {"label": row["label"], "vector_space_dimension": row["vector_space_dimension"]}
        for row in data["simple_modules"]], "fusion_basis": data["fusion_basis"]}
