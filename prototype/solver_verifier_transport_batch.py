"""Exact transport batches for already frozen complete presentations.

This boundary is intentionally not a solver request or proposal bundle.  It
records a lossless source-to-presentation transport after the source bytes have
already been frozen.  In particular it makes no statement about a solver
invocation, normal return, raw engine candidates, search exhaustion, coverage,
equivalence, category identity, admission, release, or product state.

The same single-presentation verifier implementations used by the proposal
lane consume these exact presentation bytes.  Sharing the mathematical
verifier does not conflate transport lineage with producer provenance.
"""

import hashlib

import canonical_identity as CI
import db_schema
import jsonschema
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT
import solver_verifier_object_executor as OBJECT
import solver_verifier_proposal_adapters as PROPOSAL


BATCH_SCHEMA = "scientific-validated-presentation-transport-batch@v1-candidate"
LINEAGE_SCHEMA = "scientific-presentation-transport-lineage@v1-candidate"
BATCH_AUTHORITY = (
    "exact_validated_source_transport_no_producer_no_verdict_no_identity_"
    "no_admission_no_writer")
LINEAGE_AUTHORITY = (
    "exact_source_to_presentation_lineage_no_producer_no_verdict_no_writer")

FUSION_ROUTE = "validated-campaign-fusion-transport@v1"
BRAIDING_ROUTE = "validated-campaign-braiding-transport@v1"
ROUTES = {
    "fusion": {
        "route": FUSION_ROUTE,
        "profile": PROPOSAL.FUSION_PRESENTATION_PROFILE,
        "parent_profile": "complete-exact-n-presentation@v1",
        "requires_parent_receipt": False,
    },
    "braiding": {
        "route": BRAIDING_ROUTE,
        "profile": PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        "parent_profile": PROPOSAL.FUSION_PRESENTATION_PROFILE,
        "requires_parent_receipt": True,
    },
}

_BATCH_PREFIX = "presentation-transport-batch-sha256-"
_BATCH_TAG = "autotqft-scientific-presentation-transport-batch@v1"
_LINEAGE_PREFIX = "presentation-transport-lineage-sha256-"
_LINEAGE_TAG = "autotqft-scientific-presentation-transport-lineage@v1"


class TransportBatchRejected(ValueError):
    """The exact transport graph or verifier dispatch failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise TransportBatchRejected(label + " bytes are not frozen")
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise TransportBatchRejected(label + " reference is invalid") from exc
    if reference != expected:
        raise TransportBatchRejected(
            label + " bytes differ from their reference")


def transported_presentation_reference(raw, profile):
    """Address transported bytes without claiming a solver materialization."""
    if profile not in {
            PROPOSAL.FUSION_PRESENTATION_PROFILE,
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE}:
        raise TransportBatchRejected(
            "transported presentation has an unsupported profile")
    if not isinstance(raw, bytes):
        raise TransportBatchRejected(
            "transported presentation reference requires exact bytes")
    digest = _sha256(CI.canonical_bytes([
        "autotqft-transported-presentation-artifact@v1",
        profile, len(raw), _sha256(raw)]))
    return CONTRACT.artifact_reference(
        "transported-presentation-sha256-" + digest, profile, raw)


def _validate_source_coordinate(value, mode):
    fields = (
        {"f_k"} if mode == "fusion" else
        {"pair_ordinal", "f_k", "r_k"})
    if (
            not isinstance(value, dict) or set(value) != fields or
            any(not isinstance(value[field], int) or
                isinstance(value[field], bool) or value[field] <= 0
                for field in fields)):
        raise TransportBatchRejected(
            "transport lineage source coordinate changed")
    return value


def _exact_spec(reference, raw, profile, label):
    _artifact_bytes_match(reference, raw, label)
    if reference["artifact_schema"] != profile:
        raise TransportBatchRejected(label + " changed its exact profile")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
        db_schema.validate_spec_v3(document)
    except (
            UnicodeDecodeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise TransportBatchRejected(label + " is not exact spec@v3") from exc
    if CI.canonical_bytes(document) != raw:
        raise TransportBatchRejected(label + " bytes are not canonical")
    return document


def _source_spec(raw, label):
    if not isinstance(raw, bytes):
        raise TransportBatchRejected(label + " bytes are not frozen")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
        db_schema.validate_spec_v3(document)
    except (
            UnicodeDecodeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise TransportBatchRejected(label + " is not exact spec@v3") from exc
    if CI.canonical_bytes(document) != raw:
        raise TransportBatchRejected(label + " bytes are not canonical")
    return document


def _exact_equal(left, right):
    try:
        return CI.canonical_bytes(left) == CI.canonical_bytes(right)
    except (TypeError, ValueError):
        return False


def _validate_parent_relation(mode, parent, presentation):
    if (
            presentation["labels"] != parent["labels"] or
            presentation["unit"] != parent["unit"] or
            presentation["N"] != parent["N"] or
            (mode == "fusion" and presentation["R"] != {}) or
            (mode == "braiding" and presentation["F"] != parent["F"])):
        raise TransportBatchRejected(
            "transported presentation changed its exact parent")


def _validate_source_transport(source, presentation):
    changed = sorted(
        field for field in source
        if not _exact_equal(source[field], presentation.get(field)))
    if (
            set(source) != set(presentation) or changed != ["cat"] or
            source["cat"] == presentation["cat"]):
        raise TransportBatchRejected(
            "source transport did not change exactly route-local cat")


def _validate_parent_receipt(reference, raw, parent_reference):
    _artifact_bytes_match(reference, raw, "transport parent receipt")
    try:
        receipt = CONTRACT.loads_exact_document(raw)
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError) as exc:
        raise TransportBatchRejected(
            "transport parent receipt is invalid") from exc
    if (
            CONTRACT.document_reference(receipt) != reference or
            receipt["body"]["subject"] != parent_reference or
            receipt["body"]["proposition_profile"] !=
                "fusion-category-validity@v1" or
            receipt["body"]["outcome"] != "PROVED"):
        raise TransportBatchRejected(
            "braiding transport parent receipt is not the exact positive "
            "F parent")
    return receipt


def _put(store, reference, raw, label):
    _artifact_bytes_match(reference, raw, label)
    artifact_id = reference["artifact_id"]
    prior = store.get(artifact_id)
    if prior is not None and prior != (reference, raw):
        raise TransportBatchRejected(
            "transport artifact identity collision has unequal bytes")
    store[artifact_id] = (_copy_exact(reference), raw)


def _lineage_document(
        mode, source_reference, presentation_reference, parent_reference,
        parent_receipt_reference, source_coordinate):
    route = ROUTES[mode]
    body = {
        "activation": "transport-only",
        "authority": LINEAGE_AUTHORITY,
        "mode": mode,
        "route": route["route"],
        "source_artifact": _copy_exact(source_reference),
        "transported_presentation": _copy_exact(presentation_reference),
        "parent_presentation": _copy_exact(parent_reference),
        "parent_receipt": _copy_exact(parent_receipt_reference),
        "source_coordinate": _copy_exact(source_coordinate),
        "changed_fields": ["cat"],
        "mathematical_coordinate_fields_unchanged": True,
        "producer_invocation_claimed": False,
        "producer_normal_return_claimed": False,
        "raw_engine_candidate_accounting_claimed": False,
        "scientific_verdict": "NONE",
        "coverage_authority": False,
        "equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    lineage_id = _LINEAGE_PREFIX + _sha256(CI.canonical_bytes([
        _LINEAGE_TAG, body]))
    return {
        "schema": LINEAGE_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "lineage_id": lineage_id,
        "body": body,
    }


def _validate_lineage(document, mode):
    required = {
        "schema", "canonicalizer", "digest_algorithm", "lineage_id", "body"}
    body_fields = {
        "activation", "authority", "mode", "route", "source_artifact",
        "transported_presentation", "parent_presentation", "parent_receipt",
        "source_coordinate", "changed_fields",
        "mathematical_coordinate_fields_unchanged",
        "producer_invocation_claimed", "producer_normal_return_claimed",
        "raw_engine_candidate_accounting_claimed", "scientific_verdict",
        "coverage_authority", "equivalence_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority",
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document.get("schema") != LINEAGE_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != body_fields or mode not in ROUTES):
        raise TransportBatchRejected("transport lineage changed shape")
    body = document["body"]
    route = ROUTES[mode]
    if (
            body["activation"] != "transport-only" or
            body["authority"] != LINEAGE_AUTHORITY or
            body["mode"] != mode or body["route"] != route["route"] or
            body["changed_fields"] != ["cat"] or
            body["mathematical_coordinate_fields_unchanged"] is not True or
            body["producer_invocation_claimed"] is not False or
            body["producer_normal_return_claimed"] is not False or
            body["raw_engine_candidate_accounting_claimed"] is not False or
            body["scientific_verdict"] != "NONE" or
            any(body[field] is not False for field in (
                "coverage_authority", "equivalence_authority",
                "category_identity_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise TransportBatchRejected(
            "transport lineage crossed its no-producer boundary")
    _validate_source_coordinate(body["source_coordinate"], mode)
    for field in (
            "source_artifact", "transported_presentation",
            "parent_presentation"):
        try:
            CONTRACT._validate_artifact_reference(body[field])
        except (KeyError, TypeError, ValueError) as exc:
            raise TransportBatchRejected(
                "transport lineage contains an invalid " + field) from exc
    if body["transported_presentation"]["artifact_schema"] != route["profile"]:
        raise TransportBatchRejected(
            "transport lineage changed its presentation profile")
    if body["parent_presentation"]["artifact_schema"] != route[
            "parent_profile"]:
        raise TransportBatchRejected(
            "transport lineage changed its parent profile")
    if route["requires_parent_receipt"]:
        if body["parent_receipt"] is None:
            raise TransportBatchRejected(
                "braiding transport lineage lacks its positive F receipt")
        try:
            CONTRACT._validate_artifact_reference(body["parent_receipt"])
        except (KeyError, TypeError, ValueError) as exc:
            raise TransportBatchRejected(
                "transport lineage has an invalid F receipt") from exc
        if body["parent_receipt"]["artifact_schema"] != CONTRACT.RECEIPT_SCHEMA:
            raise TransportBatchRejected(
                "transport lineage parent receipt changed profile")
    elif body["parent_receipt"] is not None:
        raise TransportBatchRejected(
            "fusion transport lineage unexpectedly has a parent receipt")
    expected = _LINEAGE_PREFIX + _sha256(CI.canonical_bytes([
        _LINEAGE_TAG, body]))
    if document["lineage_id"] != expected:
        raise TransportBatchRejected(
            "transport lineage identity does not bind its body")
    return document


def loads_transport_lineage(raw):
    """Load one exact source-to-presentation lineage without authority."""
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (AttributeError, UnicodeDecodeError, ValueError) as exc:
        raise TransportBatchRejected(
            "transport lineage is not canonical exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise TransportBatchRejected(
            "transport lineage bytes are not canonical")
    body = document.get("body") if isinstance(document, dict) else None
    mode = body.get("mode") if isinstance(body, dict) else None
    if mode not in ROUTES:
        raise TransportBatchRejected(
            "transport lineage has an unknown mode")
    return _validate_lineage(document, mode)


class ResolvedTransportBatch:
    """Process-local exact transport graph with no producer semantics."""

    __slots__ = ("_batch_raw", "_artifact_rows", "_presentation_rows")

    def __init__(self, batch_raw, artifact_rows):
        self._batch_raw = batch_raw
        self._artifact_rows = {
            artifact_id: (CI.canonical_bytes(reference), raw)
            for artifact_id, (reference, raw) in artifact_rows.items()}
        batch = CI.loads_exact_json(batch_raw.decode("utf-8"))
        self._presentation_rows = {
            row["presentation"]["artifact_id"]: CI.canonical_bytes(row)
            for row in batch["body"]["presentations"]}

    def __reduce__(self):
        raise TypeError("resolved transport batches are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("resolved transport batches are process-local")

    def __copy__(self):
        raise TypeError("resolved transport batches cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("resolved transport batches cannot be copied")

    @property
    def batch(self):
        return loads_transport_batch(self._batch_raw)

    @property
    def presentation_ids(self):
        return tuple(sorted(self._presentation_rows))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_rows))

    @property
    def assignments(self):
        return tuple(
            (self.artifact_reference(artifact_id),
             self.artifact_bytes(artifact_id))
            for artifact_id in self.artifact_ids)

    @property
    def scientific_authority(self):
        return False

    @property
    def producer_causality_authority(self):
        return False

    def artifact_reference(self, artifact_id):
        try:
            raw, _bytes = self._artifact_rows[artifact_id]
            return CI.loads_exact_json(raw.decode("utf-8"))
        except KeyError as exc:
            raise TransportBatchRejected(
                "artifact is outside this transport batch") from exc

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_rows[artifact_id][1]
        except KeyError as exc:
            raise TransportBatchRejected(
                "artifact is outside this transport batch") from exc

    def presentation(self, presentation_id):
        try:
            row = CI.loads_exact_json(
                self._presentation_rows[presentation_id].decode("utf-8"))
        except KeyError as exc:
            raise TransportBatchRejected(
                "presentation is outside this transport batch") from exc
        reference = row["presentation"]
        return reference, self.artifact_bytes(reference["artifact_id"])

    def fresh_resolve(self):
        """Revalidate every retained byte before scientific consumption."""
        return reopen_transport_batch(self._batch_raw, self.assignments)


def build_transport_batch(
        mode, parent_reference, parent_raw, rows, *, parent_receipt=None):
    """Freeze all transported siblings and their exact source lineage."""
    if mode not in ROUTES or not isinstance(rows, list) or not rows:
        raise TransportBatchRejected(
            "transport batch requires one supported nonempty presentation set")
    route = ROUTES[mode]
    parent = _exact_spec(
        parent_reference, parent_raw, route["parent_profile"],
        "transport parent")
    receipt_reference = None
    receipt_raw = None
    if route["requires_parent_receipt"]:
        if (not isinstance(parent_receipt, (tuple, list)) or
                len(parent_receipt) != 2):
            raise TransportBatchRejected(
                "braiding transport lacks one exact positive F receipt")
        receipt_reference, receipt_raw = parent_receipt
        _validate_parent_receipt(
            receipt_reference, receipt_raw, parent_reference)
    elif parent_receipt is not None:
        raise TransportBatchRejected(
            "fusion transport unexpectedly received a parent receipt")

    artifacts = {}
    _put(artifacts, parent_reference, parent_raw, "transport parent")
    if receipt_reference is not None:
        _put(
            artifacts, receipt_reference, receipt_raw,
            "transport parent receipt")
    presentation_rows = []
    seen_sources = set()
    for row in rows:
        required = {
            "source_artifact", "source_raw", "transport_artifact",
            "transport_raw", "source_coordinate"}
        if not isinstance(row, dict) or set(row) != required:
            raise TransportBatchRejected("transport row changed shape")
        source_reference = row["source_artifact"]
        source_raw = row["source_raw"]
        presentation_reference = row["transport_artifact"]
        presentation_raw = row["transport_raw"]
        _artifact_bytes_match(source_reference, source_raw, "transport source")
        source = _source_spec(source_raw, "transport source")
        presentation = _exact_spec(
            presentation_reference, presentation_raw, route["profile"],
            "transported presentation")
        if presentation_reference != transported_presentation_reference(
                presentation_raw, route["profile"]):
            raise TransportBatchRejected(
                "transported presentation uses a producer-shaped address")
        _validate_source_coordinate(row["source_coordinate"], mode)
        _validate_parent_relation(mode, parent, presentation)
        _validate_source_transport(source, presentation)
        source_id = source_reference["artifact_id"]
        if source_id in seen_sources:
            raise TransportBatchRejected(
                "transport batch repeats one source artifact")
        seen_sources.add(source_id)
        lineage = _lineage_document(
            mode, source_reference, presentation_reference, parent_reference,
            receipt_reference, row["source_coordinate"])
        _validate_lineage(lineage, mode)
        lineage_raw = CI.canonical_bytes(lineage)
        lineage_reference = CONTRACT.artifact_reference(
            lineage["lineage_id"], LINEAGE_SCHEMA, lineage_raw)
        _put(artifacts, source_reference, source_raw, "transport source")
        _put(
            artifacts, presentation_reference, presentation_raw,
            "transported presentation")
        _put(artifacts, lineage_reference, lineage_raw, "transport lineage")
        prior = next(
            (candidate for candidate in presentation_rows
             if candidate["presentation"]["artifact_id"] ==
                presentation_reference["artifact_id"]), None)
        if prior is None:
            presentation_rows.append({
                "presentation": _copy_exact(presentation_reference),
                "lineages": [lineage_reference],
            })
        else:
            if prior["presentation"] != presentation_reference:
                raise TransportBatchRejected(
                    "one transported presentation address has unequal refs")
            prior["lineages"].append(lineage_reference)
    for row in presentation_rows:
        row["lineages"].sort(key=lambda reference: reference["artifact_id"])
    presentation_rows.sort(
        key=lambda row: row["presentation"]["artifact_id"])
    body = {
        "activation": "transport-only",
        "authority": BATCH_AUTHORITY,
        "mode": mode,
        "route": route["route"],
        "parent_presentation": _copy_exact(parent_reference),
        "parent_receipt": _copy_exact(receipt_reference),
        "presentations": presentation_rows,
        "source_count": len(rows),
        "distinct_presentation_count": len(presentation_rows),
        "all_declared_source_transports_retained": True,
        "producer_invocation_claimed": False,
        "producer_normal_return_claimed": False,
        "raw_engine_candidate_accounting_claimed": False,
        "scientific_verdict": "NONE",
        "coverage_authority": False,
        "equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": BATCH_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "batch_id": _BATCH_PREFIX + _sha256(CI.canonical_bytes([
            _BATCH_TAG, body])),
        "body": body,
    }
    batch_raw = CI.canonical_bytes(document)
    loads_transport_batch(batch_raw)
    batch_reference = CONTRACT.artifact_reference(
        document["batch_id"], BATCH_SCHEMA, batch_raw)
    _put(artifacts, batch_reference, batch_raw, "transport batch")
    return reopen_transport_batch(
        batch_raw, tuple(artifacts[key] for key in sorted(artifacts)))


def loads_transport_batch(raw):
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (AttributeError, UnicodeDecodeError, ValueError) as exc:
        raise TransportBatchRejected(
            "transport batch is not canonical exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise TransportBatchRejected("transport batch bytes are not canonical")
    required = {
        "schema", "canonicalizer", "digest_algorithm", "batch_id", "body"}
    body_fields = {
        "activation", "authority", "mode", "route", "parent_presentation",
        "parent_receipt", "presentations", "source_count",
        "distinct_presentation_count", "all_declared_source_transports_retained",
        "producer_invocation_claimed", "producer_normal_return_claimed",
        "raw_engine_candidate_accounting_claimed", "scientific_verdict",
        "coverage_authority", "equivalence_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority",
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document.get("schema") != BATCH_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != body_fields):
        raise TransportBatchRejected("transport batch changed shape")
    body = document["body"]
    mode = body.get("mode")
    if mode not in ROUTES:
        raise TransportBatchRejected("transport batch has an unknown mode")
    route = ROUTES[mode]
    rows = body["presentations"]
    if (
            body["activation"] != "transport-only" or
            body["authority"] != BATCH_AUTHORITY or
            body["route"] != route["route"] or
            not isinstance(rows, list) or not rows or
            any(not isinstance(row, dict) or set(row) != {
                "presentation", "lineages"} for row in rows) or
            rows != sorted(
                rows, key=lambda row: row["presentation"]["artifact_id"]) or
            len({row["presentation"]["artifact_id"] for row in rows}) !=
                len(rows) or
            not isinstance(body["source_count"], int) or
            isinstance(body["source_count"], bool) or
            body["source_count"] != sum(
                len(row["lineages"]) for row in rows) or
            not isinstance(body["distinct_presentation_count"], int) or
            isinstance(body["distinct_presentation_count"], bool) or
            body["distinct_presentation_count"] != len(rows) or
            body["all_declared_source_transports_retained"] is not True or
            body["producer_invocation_claimed"] is not False or
            body["producer_normal_return_claimed"] is not False or
            body["raw_engine_candidate_accounting_claimed"] is not False or
            body["scientific_verdict"] != "NONE" or
            any(body[field] is not False for field in (
                "coverage_authority", "equivalence_authority",
                "category_identity_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise TransportBatchRejected(
            "transport batch crossed its no-producer boundary")
    try:
        CONTRACT._validate_artifact_reference(body["parent_presentation"])
        if body["parent_receipt"] is not None:
            CONTRACT._validate_artifact_reference(body["parent_receipt"])
        for row in rows:
            CONTRACT._validate_artifact_reference(row["presentation"])
            if not isinstance(row["lineages"], list) or not row["lineages"]:
                raise TransportBatchRejected(
                    "transported presentation lacks source lineage")
            for reference in row["lineages"]:
                CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise TransportBatchRejected(
            "transport batch contains an invalid reference") from exc
    if (
            body["parent_presentation"]["artifact_schema"] !=
                route["parent_profile"] or
            any(row["presentation"]["artifact_schema"] != route["profile"]
                for row in rows) or
            any(reference["artifact_schema"] != LINEAGE_SCHEMA
                for row in rows for reference in row["lineages"]) or
            (route["requires_parent_receipt"] and
             (body["parent_receipt"] is None or
              body["parent_receipt"]["artifact_schema"] !=
                CONTRACT.RECEIPT_SCHEMA)) or
            (not route["requires_parent_receipt"] and
             body["parent_receipt"] is not None)):
        raise TransportBatchRejected(
            "transport batch reference profiles changed")
    lineage_ids = [
        reference["artifact_id"]
        for row in rows for reference in row["lineages"]]
    if (
            any(row["lineages"] != sorted(
                row["lineages"], key=lambda reference: reference["artifact_id"])
                for row in rows) or
            len(lineage_ids) != len(set(lineage_ids))):
        raise TransportBatchRejected(
            "transport batch lineage ownership is not canonical")
    expected = _BATCH_PREFIX + _sha256(CI.canonical_bytes([
        _BATCH_TAG, body]))
    if document["batch_id"] != expected:
        raise TransportBatchRejected(
            "transport batch identity does not bind its body")
    return document


def reopen_transport_batch(batch_raw, assignment_rows):
    """Resolve and validate every byte in one standalone transport graph."""
    document = loads_transport_batch(batch_raw)
    assignments = {}
    for row in assignment_rows:
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise TransportBatchRejected(
                "transport batch assignment has the wrong shape")
        reference, raw = row
        artifact_id = reference.get("artifact_id") if isinstance(
            reference, dict) else None
        if artifact_id in assignments:
            raise TransportBatchRejected(
                "transport batch repeats an assignment identity")
        _put(assignments, reference, raw, "transport batch assignment")
    batch_reference = CONTRACT.artifact_reference(
        document["batch_id"], BATCH_SCHEMA, batch_raw)
    if assignments.get(document["batch_id"]) != (batch_reference, batch_raw):
        raise TransportBatchRejected(
            "transport batch does not bind its own exact bytes")
    body = document["body"]
    required_ids = {
        document["batch_id"], body["parent_presentation"]["artifact_id"],
        *(row["presentation"]["artifact_id"] for row in body["presentations"]),
        *(reference["artifact_id"]
          for row in body["presentations"] for reference in row["lineages"]),
    }
    if body["parent_receipt"] is not None:
        required_ids.add(body["parent_receipt"]["artifact_id"])
    parent_pair = assignments.get(body["parent_presentation"]["artifact_id"])
    if parent_pair is None or parent_pair[0] != body["parent_presentation"]:
        raise TransportBatchRejected("transport parent bytes are absent")
    parent = _exact_spec(
        body["parent_presentation"], parent_pair[1],
        ROUTES[body["mode"]]["parent_profile"], "transport parent")
    if body["parent_receipt"] is not None:
        receipt_pair = assignments.get(body["parent_receipt"]["artifact_id"])
        if receipt_pair is None or receipt_pair[0] != body["parent_receipt"]:
            raise TransportBatchRejected(
                "transport parent receipt bytes are absent")
        _validate_parent_receipt(
            receipt_pair[0], receipt_pair[1], body["parent_presentation"])
    source_ids = set()
    for row in body["presentations"]:
        for lineage_reference in row["lineages"]:
            pair = assignments.get(lineage_reference["artifact_id"])
            if pair is None or pair[0] != lineage_reference:
                raise TransportBatchRejected("transport lineage is absent")
            try:
                lineage = CI.loads_exact_json(pair[1].decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as exc:
                raise TransportBatchRejected(
                    "transport lineage is not exact JSON") from exc
            if CI.canonical_bytes(lineage) != pair[1]:
                raise TransportBatchRejected(
                    "transport lineage bytes are not canonical")
            _validate_lineage(lineage, body["mode"])
            lineage_body = lineage["body"]
            if (
                    lineage["lineage_id"] !=
                        lineage_reference["artifact_id"] or
                    lineage_body["transported_presentation"] !=
                        row["presentation"] or
                    lineage_body["parent_presentation"] !=
                        body["parent_presentation"] or
                    lineage_body["parent_receipt"] != body["parent_receipt"]):
                raise TransportBatchRejected(
                    "transport lineage differs from its batch owner")
            source = lineage_body["source_artifact"]
            source_pair = assignments.get(source["artifact_id"])
            if source_pair is None or source_pair[0] != source:
                raise TransportBatchRejected("transport source bytes are absent")
            source_document = _source_spec(
                source_pair[1], "transport source")
            presentation_pair = assignments.get(
                row["presentation"]["artifact_id"])
            if presentation_pair is None:
                raise TransportBatchRejected(
                    "transported presentation bytes are absent")
            presentation_document = _source_spec(
                presentation_pair[1], "transported presentation")
            _validate_source_transport(source_document, presentation_document)
            source_ids.add(source["artifact_id"])
            required_ids.add(source["artifact_id"])
        presentation_pair = assignments.get(row["presentation"]["artifact_id"])
        if presentation_pair is None or presentation_pair[0] != row[
                "presentation"]:
            raise TransportBatchRejected(
                "transported presentation bytes are absent")
        presentation_document = _exact_spec(
            row["presentation"], presentation_pair[1],
            ROUTES[body["mode"]]["profile"], "transported presentation")
        if row["presentation"] != transported_presentation_reference(
                presentation_pair[1], ROUTES[body["mode"]]["profile"]):
            raise TransportBatchRejected(
                "transported presentation uses a producer-shaped address")
        _validate_parent_relation(body["mode"], parent, presentation_document)
    if len(source_ids) != body["source_count"] or set(assignments) != required_ids:
        raise TransportBatchRejected(
            "transport batch exact assignment universe changed")
    return ResolvedTransportBatch(batch_raw, assignments)


def verify_one_presentation(
        batch, proposal_id, *, parent_execution=None, environment=None):
    """Dispatch one transported presentation to the unchanged exact verifier."""
    if type(batch) is not ResolvedTransportBatch:
        raise TransportBatchRejected(
            "transport verification requires a resolved transport batch")
    batch = batch.fresh_resolve()
    body = batch.batch["body"]
    reference, raw = batch.presentation(proposal_id)
    if body["mode"] == "fusion":
        if parent_execution is not None:
            raise TransportBatchRejected(
                "fusion transport received a parent execution")
        return OBJECT.execute_closed_presentation(
            reference, raw, "fusion_category", environment=environment)
    if parent_execution is None:
        raise TransportBatchRejected(
            "braiding transport lacks its exact F parent execution")
    parent_receipt = parent_execution.receipt
    if CONTRACT.document_reference(parent_receipt) != body["parent_receipt"]:
        raise TransportBatchRejected(
            "braiding transport received another F parent receipt")
    return CHILD.execute_braided_child_presentation(
        parent_execution, reference, raw, environment=environment)
