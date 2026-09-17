"""ADR 0039 scoped verification receipts and their historical document reader.

Completion owns solver requests and proposal batches; verification.receipt owns
the typed receipt builders and checks. This historical reader keeps exact
document dispatch and frozen evidence joins, without a second receipt engine
or any scientific, database, release or product authority.
"""

from autotqft.completion import contract as COMPLETION
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
import hashlib

from autotqft.evidence import exact_json as CI


REQUEST_SCHEMA = "scientific-solver-request@v1-candidate"
BUNDLE_SCHEMA = "scientific-solver-proposal-bundle@v1-candidate"
RECEIPT_SCHEMA = "scientific-verification-receipt@v1-candidate"
ARTIFACT_REFERENCE_SCHEMA = "scientific-artifact-reference@v1"

CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"


_ID_FIELDS = {
    REQUEST_SCHEMA: ("request_id", "solver-request-sha256-"),
    BUNDLE_SCHEMA: ("bundle_id", "solver-proposal-bundle-sha256-"),
    RECEIPT_SCHEMA: ("receipt_id", "verification-receipt-sha256-"),
}


class ExecutionContractRejected(ValueError):
    """A completed structural or semantic contract check rejected a document."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def validate_artifact_reference(reference):
    """Validate a path-free reference under the historical exception boundary."""
    try:
        return REFERENCE.validate(reference)
    except REFERENCE.ArtifactReferenceRejected as exc:
        raise ExecutionContractRejected(str(exc)) from exc


def artifact_reference(
        artifact_id, artifact_schema, raw_bytes, media_type="application/json"):
    """Bind exact bytes without a second artifact-reference implementation."""
    try:
        return REFERENCE.build(artifact_id, artifact_schema, raw_bytes, media_type)
    except REFERENCE.ArtifactReferenceRejected as exc:
        raise ExecutionContractRejected(str(exc)) from exc


def source_component_reference(relative, raw, *, profile):
    """Bind a logical source component using the caller's existing ID domain."""
    digest = _sha256(CI.canonical_bytes([
        "autotqft-" + profile + "-component@v1", relative, _sha256(raw)]))
    suffix = relative.rsplit(".", 1)[-1]
    schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-schema-source@v1" if suffix == "json" and (
            "/schemas/" in relative or relative.endswith(".schema.json")) else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1" if suffix == "py" else "implementation-source@v1")
    return artifact_reference(
        profile + "-component-sha256-" + digest, schema, raw,
        media_type="application/json" if suffix == "json" else "text/plain")


def recorded_kernel(receipt, read_artifact, *, schema):
    """Read the one selected kernel and join its outcome to its recorded receipt.

    No execution or current-source lookup occurs. The scientific consumer must
    still validate this kernel's exact profile and mathematical accounting.
    """
    validate_verification_receipt(receipt)
    references = {}
    for row in receipt["body"]["execution_trace"]:
        for ref in row["evidence_artifacts"]:
            if ref["artifact_schema"] != schema:
                continue
            key = ref["artifact_id"]
            if key in references and references[key] != ref:
                raise ExecutionContractRejected("recorded kernel has conflicting references")
            references[key] = ref
    if len(references) != 1:
        raise ExecutionContractRejected("receipt must name exactly one selected kernel")
    ref = next(iter(references.values()))
    raw = read_artifact(ref["artifact_id"])
    if artifact_reference(ref["artifact_id"], schema, raw,
            media_type=ref["media_type"]) != ref:
        raise ExecutionContractRejected("recorded kernel bytes differ from their reference")
    kernel = CI.loads_exact_json(raw.decode("utf-8"))
    if (not isinstance(kernel, dict) or CI.canonical_bytes(kernel) != raw or
            kernel.get("schema") != schema or
            kernel.get("outcome") != receipt["body"]["outcome"]):
        raise ExecutionContractRejected("recorded kernel contradicts its receipt")
    return kernel


def document_reference(document):
    """Return a portable byte binding after validating a contract document."""
    validate_document(document)
    raw = CI.canonical_bytes(document)
    id_field, _prefix = _ID_FIELDS[document["schema"]]
    return artifact_reference(
        document[id_field], document["schema"], raw, "application/json")


def validate_verification_receipt(document):
    """Keep the historical reader's exception boundary, not a second validator."""
    try:
        return RECEIPT.validate_scoped(document)
    except RECEIPT.ReceiptRejected as exc:
        raise ExecutionContractRejected(str(exc)) from exc


def validate_document(document, linked_request=None):
    if not isinstance(document, dict):
        raise ExecutionContractRejected("execution contract must be an object")
    schema_name = document.get("schema")
    if schema_name in {REQUEST_SCHEMA, BUNDLE_SCHEMA}:
        try:
            if schema_name == REQUEST_SCHEMA:
                return COMPLETION.validate_request(document)
            if linked_request is None:
                raise ExecutionContractRejected(
                    "proposal bundle validation requires its exact request")
            return COMPLETION.validate_bundle(document, linked_request)
        except COMPLETION.CompletionContractRejected as exc:
            raise ExecutionContractRejected(str(exc)) from exc
    if schema_name == RECEIPT_SCHEMA:
        return validate_verification_receipt(document)
    raise ExecutionContractRejected("unknown scientific execution contract")


def loads_exact_document(raw_bytes, linked_request=None):
    """Parse canonical UTF-8 bytes with duplicate-key and float rejection."""
    if not isinstance(raw_bytes, bytes):
        raise ExecutionContractRejected("execution contract input must be bytes")
    try:
        text = raw_bytes.decode("utf-8")
        document = CI.loads_exact_json(text)
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExecutionContractRejected(
            "execution contract is not exact UTF-8 JSON") from exc
    if CI.canonical_bytes(document) != raw_bytes:
        raise ExecutionContractRejected(
            "execution contract bytes are not canonical exact JSON")
    validate_document(document, linked_request=linked_request)
    return document
