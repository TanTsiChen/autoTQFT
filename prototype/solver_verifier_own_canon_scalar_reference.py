"""Current exact own-canon reference identity for scalar rational entries.

The historical KB classification and short-spine fields are source metadata,
not validity or identity evidence.  This candidate therefore reopens one
``kb-entry@v2`` F parent and one dependent R child, losslessly promotes only
exact rational scalar coordinates to ``spec@v3``, runs the current canonical
C4/C5 verifier, and then reuses the ordinary survivor SP2 kernel.

Legacy algebraic values selected by finite ``re``/``im`` approximations remain
explicitly unresolved.  One resulting SP2 comparison is a pair disposition;
it is never a catalogue-completeness or novelty result.
"""

import hashlib
import math
import os

import jsonschema

import canonical_identity as CI
import db_schema as DBS
import kb_ingest
import kb_identity_v2 as K2
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_successor_adapter as COORDINATES
import solver_verifier_local_verification_campaign as CAMPAIGN
import solver_verifier_object_executor as OBJECT
import theory_candidate as CANDIDATE


RESULT_SCHEMA = "own-canon-scalar-reference-identity@v1-candidate"
COMPARISON_SCHEMA = "survivor-own-canon-pair-comparison@v1-candidate"
AUTHORITY = (
    "one_repo_own_canon_v2_rational_scalar_pair_current_c4_c5_and_sp2_"
    "no_catalogue_completeness_no_novelty_no_admission_no_writer")
COMPARISON_AUTHORITY = (
    "one_complete_scalar_sp2_pair_disposition_no_reference_scope_closure_"
    "no_novelty_no_admission_no_release_no_writer_no_product")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_OBJECTS = os.path.join(_REPO, "kb", "objects")
_IMPLEMENTATION_FILES = (
    "prototype/solver_verifier_own_canon_scalar_reference.py",
    "prototype/solver_verifier_causal_survivor_identity.py",
    "prototype/solver_verifier_local_verification_campaign.py",
    "prototype/solver_verifier_local_verification_batch.py",
    "prototype/solver_verifier_object_executor.py",
    "prototype/solver_verifier_braided_child_executor.py",
    "prototype/solver_verifier_cr1_successor_adapter.py",
    "prototype/kb_ingest.py",
    "prototype/theory_candidate.py",
    "prototype/schemas/kb_entry_v2.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/jl/causal_survivor_scalar_identity_driver.jl",
    "prototype/jl/src/ScalarOrbitIdentity.jl",
)

# Exact equality/separation below is only at the complete scalar gauge-orbit
# identity governed by the shared survivor implementation.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1


class OwnCanonReferenceRejected(ValueError):
    """The source entries, exact parent join, or result binding is malformed."""


class OwnCanonReferenceUnresolved(RuntimeError):
    """The source pair is soundly retained but outside this exact route."""


class OwnCanonReferenceUnavailable(RuntimeError):
    """The configured source bytes or exact verifier runtime are unavailable."""


class OwnCanonReferenceDisagreement(RuntimeError):
    """The current exact verifier or identity kernel rejected source data."""


def _canonical_bytes(value):
    return CI.canonical_bytes(value)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _entry_filename(entry_id):
    if (
            not isinstance(entry_id, str) or
            not entry_id.startswith("SOLVED:") or
            any(character not in (
                "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                "abcdefghijklmnopqrstuvwxyz0123456789_:/")
                for character in entry_id)):
        raise OwnCanonReferenceRejected(
            "own-canon reference requires one safe SOLVED v2 identity")
    return entry_id.replace(":", "__").replace("/", "__") + ".json"


def _read_entry(entry_id):
    filename = _entry_filename(entry_id)
    direct = os.path.abspath(os.path.join(_OBJECTS, filename))
    resolved = os.path.realpath(direct)
    if (
            resolved != direct or
            os.path.commonpath([os.path.realpath(_OBJECTS), resolved]) !=
                os.path.realpath(_OBJECTS)):
        raise OwnCanonReferenceRejected(
            "own-canon reference path is nonportable or escapes its tree")
    try:
        raw = open(resolved, "rb").read()
    except OSError as exc:
        raise OwnCanonReferenceUnavailable(
            "the selected own-canon entry is unavailable") from exc
    try:
        entry = CANDIDATE._load_json_bytes(
            raw, "own-canon v2 source entry", allow_float=True)
        jsonschema.validate(entry, kb_ingest.KB_SCHEMA_V2)
        kb_ingest._validate_v2_payload_digest(entry)
    except (
            TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise OwnCanonReferenceRejected(
            "own-canon v2 entry bytes are malformed") from exc
    if entry.get("schema") != "kb-entry@v2" or entry.get("id") != entry_id:
        raise OwnCanonReferenceRejected(
            "own-canon entry filename and exact identity disagree")
    return filename, raw, entry


def _normalized_rational(value, label):
    if not isinstance(value, dict) or set(value) not in (
            {"rat"}, {"coeffs", "re", "im"}):
        raise OwnCanonReferenceRejected(
            label + " has an unknown exact-coordinate envelope")
    if "rat" not in value:
        # The legacy root selector is useful source evidence, but finite re/im
        # cannot choose an exact spec@v3 root without a separate remint proof.
        raise OwnCanonReferenceUnresolved(
            label + " uses a legacy finite root selector")
    rational = value["rat"]
    if (
            not isinstance(rational, list) or len(rational) != 2 or
            any(isinstance(item, bool) or not isinstance(item, int)
                for item in rational) or rational[1] == 0):
        raise OwnCanonReferenceRejected(label + " has an invalid rational")
    numerator, denominator = rational
    divisor = math.gcd(abs(numerator), abs(denominator))
    numerator //= divisor
    denominator //= divisor
    if denominator < 0:
        numerator = -numerator
        denominator = -denominator
    return {"rat": [numerator, denominator]}


def _normalized_table(values, segments, label):
    if not isinstance(values, dict):
        raise OwnCanonReferenceRejected(label + " is not a coordinate table")
    result = {}
    for key in sorted(values):
        if not isinstance(key, str) or len(key.split("|")) != segments:
            raise OwnCanonReferenceRejected(
                label + " contains an invalid scalar coordinate key")
        result[key] = _normalized_rational(values[key], label + " " + key)
    return result


def _source_binding(filename, raw, entry):
    return {
        "entry_id": entry["id"],
        "repo_file": "kb/objects/" + filename,
        "byte_length": len(raw),
        "sha256": _sha256(raw),
        "payload_sha256": entry["payload_sha256"],
        "schema": entry["schema"],
    }


def _validate_source_binding(binding, label):
    if (
            not isinstance(binding, dict) or set(binding) != {
                "entry_id", "repo_file", "byte_length", "sha256",
                "payload_sha256", "schema"} or
            binding.get("schema") != "kb-entry@v2"):
        raise OwnCanonReferenceRejected(label + " source binding is malformed")
    filename, raw, entry = _read_entry(binding["entry_id"])
    expected = _source_binding(filename, raw, entry)
    if binding != expected:
        raise OwnCanonReferenceRejected(label + " source binding is stale")
    return entry


def _specs_from_entries(parent, child):
    if (
            child.get("parent_id") != parent["id"] or
            child.get("parent_payload_sha256") != parent["payload_sha256"]):
        raise OwnCanonReferenceRejected(
            "own-canon braided entry lost its exact F parent")
    parent_object = parent["payload"]["object"]
    child_object = child["payload"]["object"]
    required = {"labels", "unit", "N", "F", "R", "rank"}
    if not required.issubset(parent_object) or not {
            "labels", "unit", "N", "R", "rank"}.issubset(child_object):
        raise OwnCanonReferenceRejected(
            "own-canon source pair lacks complete scalar N/F/R fields")
    if parent_object["R"] != {}:
        raise OwnCanonReferenceRejected(
            "own-canon F parent unexpectedly contains R coordinates")
    for field in ("labels", "unit", "N", "rank"):
        if child_object[field] != parent_object[field]:
            raise OwnCanonReferenceRejected(
                "own-canon R child changed its exact N parent")
    labels = parent_object["labels"]
    if (
            isinstance(parent_object["rank"], bool) or
            parent_object["rank"] != len(labels) or
            any(row[3] > 1 for row in parent_object["N"])
            ):
        raise OwnCanonReferenceUnresolved(
            "own-canon pair is outside scalar multiplicity-free reference v1")
    fusion = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": parent["id"],
        "cat": parent["payload_sha256"],
        "labels": _copy_exact(labels),
        "unit": parent_object["unit"],
        "N": _copy_exact(parent_object["N"]),
        "F": _normalized_table(parent_object["F"], 6, "own-canon F"),
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    braided = _copy_exact(fusion)
    braided["cat"] = child["payload_sha256"]
    braided["R"] = _normalized_table(child_object["R"], 3, "own-canon R")
    try:
        DBS.validate_spec_v3(fusion)
        DBS.validate_spec_v3(braided)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise OwnCanonReferenceRejected(
            "own-canon rational promotion is not exact spec@v3") from exc
    return fusion, braided


def _reference(name, schema, raw):
    return CONTRACT.artifact_reference(name, schema, raw)


def _receipt_outcome(execution, level):
    try:
        receipt = SURVIVOR._validate_receipt(execution.receipt, level)
    except (KeyError, TypeError, ValueError) as exc:
        raise OwnCanonReferenceRejected(
            "own-canon current verifier receipt is malformed") from exc
    if receipt["body"]["outcome"] != "PROVED":
        raise OwnCanonReferenceDisagreement(
            "own-canon source pair did not pass current exact " + level)
    return receipt


def _implementation_binding():
    rows = []
    for relative in _IMPLEMENTATION_FILES:
        try:
            raw = open(os.path.join(_REPO, relative), "rb").read()
        except OSError as exc:
            raise OwnCanonReferenceUnavailable(
                "own-canon reference implementation is unavailable") from exc
        rows.append({
            "file": relative,
            "byte_length": len(raw),
            "sha256": _sha256(raw),
        })
    return {
        "profile": "own-canon-current-rational-scalar-reference@candidate-v1",
        "files": rows,
        "complete_transitive_component_closure_claimed": False,
    }


def _result_id(body):
    return "own-canon-reference-identity-sha256:" + _sha256(
        b"autoTQFT\0own-canon-scalar-reference-identity@v1\0" +
        _canonical_bytes(body))


_FALSE_FIELDS = (
    "historical_classification_trusted",
    "source_universe_completeness_authority",
    "catalogue_equivalence_quotient_authority",
    "novelty_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority",
)


def _validate_document(document):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "result_id", "body"} or
            document.get("schema") != RESULT_SCHEMA or
            document.get("result_id") != _result_id(document.get("body"))):
        raise OwnCanonReferenceRejected(
            "own-canon reference result envelope changed")
    body = document["body"]
    expected = {
        "authority", "source_f_entry", "source_r_entry", "fusion_spec",
        "braided_spec", "fusion_receipt", "braided_receipt",
        "implementation", "identity_kernel", "fusion_semantic_parent",
        "semantic_subject",
        "current_c4_c5_reverified", "one_reference_identity_established",
        "persistent_artifact_emitted", *_FALSE_FIELDS,
    }
    if (
            not isinstance(body, dict) or set(body) != expected or
            body["authority"] != AUTHORITY or
            body["implementation"] != _implementation_binding() or
            body["current_c4_c5_reverified"] is not True or
            body["one_reference_identity_established"] is not True or
            body["persistent_artifact_emitted"] is not False or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise OwnCanonReferenceRejected(
            "own-canon reference result crossed its authority boundary")
    fusion = body["fusion_spec"]
    braided = body["braided_spec"]
    try:
        source_f = _validate_source_binding(
            body["source_f_entry"], "own-canon F")
        source_r = _validate_source_binding(
            body["source_r_entry"], "own-canon R")
        expected_fusion, expected_braided = _specs_from_entries(
            source_f, source_r)
        if fusion != expected_fusion or braided != expected_braided:
            raise ValueError("stored specifications differ from source entries")
        DBS.validate_spec_v3(fusion)
        DBS.validate_spec_v3(braided)
        if (
                fusion["R"] != {} or fusion["N"] != braided["N"] or
                fusion["F"] != braided["F"]):
            raise ValueError("source specification lineage changed")
        coordinates = COORDINATES._logical_coordinates(
            braided, include_r=True)
        SURVIVOR._validate_kernel(body["identity_kernel"], coordinates["R"])
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise OwnCanonReferenceRejected(
            "own-canon reference stored specifications are invalid") from exc
    try:
        fusion_receipt = SURVIVOR._validate_receipt(
            body["fusion_receipt"], "F")
        braided_receipt = SURVIVOR._validate_receipt(
            body["braided_receipt"], "R")
        fusion_raw = _canonical_bytes(fusion)
        braided_raw = _canonical_bytes(braided)
        expected_fusion_reference = _reference(
            "own-canon-fusion-spec-sha256:" + _sha256(fusion_raw),
            "complete-exact-nf-presentation@v1", fusion_raw)
        expected_braided_reference = _reference(
            "own-canon-braided-spec-sha256:" + _sha256(braided_raw),
            "complete-exact-nfr-presentation@v1", braided_raw)
        if (
                fusion_receipt["body"]["subject"] !=
                    expected_fusion_reference or
                braided_receipt["body"]["subject"] !=
                    expected_braided_reference or
                braided_receipt["body"]["parent_receipt_ids"] != [
                    fusion_receipt["receipt_id"]]):
            raise ValueError("stored current verifier receipt lineage changed")
    except (KeyError, TypeError, ValueError) as exc:
        raise OwnCanonReferenceRejected(
            "own-canon current verifier receipts are invalid") from exc
    try:
        expected_parent = body["fusion_semantic_parent"]
        expected_subject = body["semantic_subject"]
        # These complete canonical identities validate their own based-ring,
        # orbit-signature, and exact R-to-F parent shape.
        K2.validate_spine_identity(expected_parent, expected_level="F")
        K2.validate_spine_identity(expected_subject, expected_level="R")
        if not CI.compare_identity_for_write(
                K2.expected_f_parent_identity(expected_subject),
                expected_parent):
            raise ValueError("reference R identity changed its F projection")
        if (
                body["identity_kernel"]["fusion_semantic_parent"] !=
                    expected_parent or
                body["identity_kernel"]["semantic_subject"] !=
                    expected_subject):
            raise ValueError("stored SP2 fields differ from the exact kernel")
    except (KeyError, TypeError, ValueError) as exc:
        raise OwnCanonReferenceRejected(
            "own-canon reference SP2 identity is invalid") from exc
    return document


class OwnCanonReferenceIdentityResult:
    """Non-persistable current identity for one exact own-canon source pair."""

    __slots__ = ("_raw",)

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise OwnCanonReferenceRejected(
                "own-canon reference result lacks its exact factory")
        object.__setattr__(self, "_raw", _canonical_bytes(document))

    def __setattr__(self, _name, _value):
        raise AttributeError("own-canon reference results are immutable")

    def __reduce__(self):
        raise TypeError("own-canon reference results are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("own-canon reference results are process-local")

    @property
    def document(self):
        return CI.loads_exact_json(self._raw.decode("utf-8"))

    @property
    def semantic_subject(self):
        return self.document["body"]["semantic_subject"]


_FACTORY_TOKEN = object()


def build_reference_identity(
        fusion_entry_id, braided_entry_id, verifier_session, *,
        environment=None):
    """Reverify one rational scalar own-canon F/R pair and compute its SP2."""
    if type(verifier_session) is not CAMPAIGN.LocalVerificationCampaignSession:
        raise OwnCanonReferenceRejected(
            "own-canon reference requires the canonical verifier session")
    fusion_filename, fusion_source_raw, fusion_entry = _read_entry(
        fusion_entry_id)
    braided_filename, braided_source_raw, braided_entry = _read_entry(
        braided_entry_id)
    fusion_spec, braided_spec = _specs_from_entries(
        fusion_entry, braided_entry)
    fusion_raw = _canonical_bytes(fusion_spec)
    braided_raw = _canonical_bytes(braided_spec)
    fusion_reference = _reference(
        "own-canon-fusion-spec-sha256:" + _sha256(fusion_raw),
        "complete-exact-nf-presentation@v1", fusion_raw)
    braided_reference = _reference(
        "own-canon-braided-spec-sha256:" + _sha256(braided_raw),
        "complete-exact-nfr-presentation@v1", braided_raw)
    try:
        fusion_execution, = verifier_session.execute_primary_batch(
            [(fusion_reference, fusion_raw)])
        _receipt_outcome(fusion_execution, "F")
        braided_execution, = verifier_session.execute_braided_child_batch(
            fusion_execution, [(braided_reference, braided_raw)])
        fusion_receipt = _receipt_outcome(fusion_execution, "F")
        braided_receipt = _receipt_outcome(braided_execution, "R")
    except (
            CAMPAIGN.LocalVerificationCampaignUnavailable,
            OBJECT.ClosedObjectUnavailable,
            CHILD.BraidedChildUnavailable, OSError) as exc:
        raise OwnCanonReferenceUnavailable(
            "the current exact verifier is operationally unavailable") from exc
    except (
            CAMPAIGN.LocalVerificationCampaignRejected,
            OBJECT.ClosedObjectRejected,
            CHILD.BraidedChildRejected) as exc:
        raise OwnCanonReferenceRejected(
            "the own-canon verifier request was malformed") from exc

    try:
        coordinates = COORDINATES._logical_coordinates(
            braided_spec, include_r=True)
        kernel = SURVIVOR._run_kernel(braided_raw, environment)
        SURVIVOR._validate_kernel(kernel, coordinates["R"])
    except SURVIVOR.CausalSurvivorIdentityUnavailable as exc:
        raise OwnCanonReferenceUnavailable(
            "the current exact identity kernel is unavailable") from exc
    except SURVIVOR.CausalSurvivorIdentityDisagreement as exc:
        raise OwnCanonReferenceDisagreement(
            "the current exact identity implementations disagree") from exc

    body = {
        "authority": AUTHORITY,
        "source_f_entry": _source_binding(
            fusion_filename, fusion_source_raw, fusion_entry),
        "source_r_entry": _source_binding(
            braided_filename, braided_source_raw, braided_entry),
        "fusion_spec": fusion_spec,
        "braided_spec": braided_spec,
        "fusion_receipt": _copy_exact(fusion_receipt),
        "braided_receipt": _copy_exact(braided_receipt),
        "implementation": _implementation_binding(),
        "identity_kernel": kernel,
        "fusion_semantic_parent": kernel["fusion_semantic_parent"],
        "semantic_subject": kernel["semantic_subject"],
        "current_c4_c5_reverified": True,
        "one_reference_identity_established": True,
        "persistent_artifact_emitted": False,
        **{field: False for field in _FALSE_FIELDS},
    }
    document = {
        "schema": RESULT_SCHEMA,
        "result_id": _result_id(body),
        "body": body,
    }
    _validate_document(document)
    return OwnCanonReferenceIdentityResult(
        document, _factory_token=_FACTORY_TOKEN)


def compare_survivor_to_reference(survivor, reference):
    """Return one exact SP2 pair disposition, never a novelty conclusion."""
    if (
            type(survivor) is not SURVIVOR.CausalSurvivorIdentityResult or
            type(reference) is not OwnCanonReferenceIdentityResult):
        raise OwnCanonReferenceRejected(
            "pair comparison requires one survivor and one own-canon result")
    SURVIVOR.validate_immediate_result(survivor)
    _validate_document(reference.document)
    candidate_identity = survivor.semantic_subject
    reference_identity = reference.semantic_subject
    equivalent = (
        candidate_identity["id"] == reference_identity["id"] and
        CI.compare_identity_for_write(candidate_identity, reference_identity))
    body = {
        "authority": COMPARISON_AUTHORITY,
        "candidate_result_id": survivor.document["result_id"],
        "reference_result_id": reference.document["result_id"],
        "candidate_identity": _copy_exact(candidate_identity),
        "reference_identity": _copy_exact(reference_identity),
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "outcome": "EXACT_EQUIVALENT" if equivalent else "EXACT_DISTINCT",
        "proof_kind": (
            "COMPLETE_SCALAR_SP2_IDENTITY_EQUALITY" if equivalent else
            "COMPLETE_SCALAR_SP2_IDENTITY_SEPARATION"),
        "pairwise_reference_disposition_established": True,
        "reference_scope_completeness_authority": False,
        "novelty_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": COMPARISON_SCHEMA,
        "comparison_id": "survivor-own-canon-comparison-sha256:" + _sha256(
            b"autoTQFT\0survivor-own-canon-pair-comparison@v1\0" +
            _canonical_bytes(body)),
        "body": body,
    }
    _validate_comparison(document, survivor, reference)
    return document


def _validate_comparison(document, survivor, reference):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "comparison_id", "body"} or
            document.get("schema") != COMPARISON_SCHEMA):
        raise OwnCanonReferenceRejected(
            "survivor-reference comparison envelope changed")
    body = document["body"]
    expected_id = "survivor-own-canon-comparison-sha256:" + _sha256(
        b"autoTQFT\0survivor-own-canon-pair-comparison@v1\0" +
        _canonical_bytes(body))
    expected_fields = {
        "authority", "candidate_result_id", "reference_result_id",
        "candidate_identity", "reference_identity", "equivalence_ruleset",
        "outcome", "proof_kind",
        "pairwise_reference_disposition_established",
        "reference_scope_completeness_authority", "novelty_authority",
        "admission_authority", "release_authority", "writer_authority",
        "product_authority",
    }
    false_fields = (
        "reference_scope_completeness_authority", "novelty_authority",
        "admission_authority", "release_authority", "writer_authority",
        "product_authority")
    if (
            document["comparison_id"] != expected_id or
            not isinstance(body, dict) or set(body) != expected_fields or
            body.get("authority") != COMPARISON_AUTHORITY or
            body.get("candidate_result_id") != survivor.document["result_id"] or
            body.get("reference_result_id") != reference.document["result_id"] or
            body.get("candidate_identity") != survivor.semantic_subject or
            body.get("reference_identity") != reference.semantic_subject or
            body.get("equivalence_ruleset") !=
                "equivalence@v1-joint-fr-gauge@2" or
            body.get("pairwise_reference_disposition_established") is not True or
            any(body.get(field) is not False for field in false_fields)):
        raise OwnCanonReferenceRejected(
            "survivor-reference comparison binding changed")
    equivalent = (
        survivor.semantic_subject["id"] == reference.semantic_subject["id"] and
        CI.compare_identity_for_write(
            survivor.semantic_subject, reference.semantic_subject))
    expected = (
        ("EXACT_EQUIVALENT", "COMPLETE_SCALAR_SP2_IDENTITY_EQUALITY")
        if equivalent else
        ("EXACT_DISTINCT", "COMPLETE_SCALAR_SP2_IDENTITY_SEPARATION"))
    if (body.get("outcome"), body.get("proof_kind")) != expected:
        raise OwnCanonReferenceRejected(
            "survivor-reference exact pair disposition changed")
    return document
