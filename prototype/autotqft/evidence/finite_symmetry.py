#!/usr/bin/env python3
"""Read original finite-symmetry compact archives without fresh computation.

Recorded complete NF/NFR, source, receipt/kernel and optional identity joins are
checked under their original contract. This archive need not contain every
runtime/implementation byte required by a standalone complete proof. Reading it
does not manufacture that missing closure or rerun today's constructor.
New callers persist independent CategoryRecords, not this retired archive format.
Needed older formats are read at their producing revision or converted once
with all original evidence available; completed scientific data stays unchanged.
"""

from __future__ import annotations

import functools
import hashlib
from pathlib import Path
import stat
from types import MappingProxyType

import jsonschema

from autotqft.evidence import exact_json as CI, construction as CONSTRUCTION
from autotqft.completion import contract as COMPLETION_CONTRACT
from autotqft.evidence import reference as REFERENCE
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.search import candidate as CANDIDATE
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import scalar_spec as SPEC


SCHEMA = "finite-symmetry-verified-category@v4-candidate"
_BRAIDED_PROFILE = "complete-exact-nfr-presentation@v1"
ID_PREFIX = "finite-symmetry-verified-category-sha256-"
AUTHORITY = (
    "one_finite_symmetry_parameter_completed_verified_and_identified_"
    "no_method_or_lifecycle_authority")
_UNIDENTIFIED_AUTHORITY = "one_finite_symmetry_parameter_completed_verified_no_identity_or_method_or_lifecycle_authority"
_PROTOTYPE = Path(__file__).resolve().parents[2]
_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "finite_symmetry_verified_category_v4_candidate.schema.json")

_SOURCE_CANDIDATE_FILE = "SOURCE_CANDIDATE.json"
_SOURCE_PARAMETER_FILE = "SOURCE_PARAMETER.json"
_SPEC_FILE = "SPEC.json"
_RECEIPT_FILE = "VERIFICATION_RECEIPT.json"
_VERIFIER_KERNEL_FILE = "VERIFICATION_KERNEL.json"
_IDENTITY_KERNEL_FILE = "IDENTITY_KERNEL.json"
RESULT_FILE = "RESULT.json"
_ARTIFACT_FILES = {
    "source_candidate": _SOURCE_CANDIDATE_FILE,
    "source_parameter": _SOURCE_PARAMETER_FILE,
    "construction": "CONSTRUCTION.json",
    "complete_presentation": _SPEC_FILE,
    "verification_receipt": _RECEIPT_FILE,
    "verification_kernel": _VERIFIER_KERNEL_FILE,
    "identity_kernel": _IDENTITY_KERNEL_FILE,
}

_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "category_identity_authority": False,
    "solution_family_exhaustion_authority": False,
    "global_equivalence_quotient_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "permanent_llm_share_authority": False,
    "permanent_proposer_role_authority": False,
})


class FiniteSymmetryVerifiedCategoryRejected(ValueError):
    """The source, retained proof, identity, or exact join is invalid."""


def _reject(message):
    raise FiniteSymmetryVerifiedCategoryRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    try:
        return CI.copy_exact(value)
    except (TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry evidence value is not exact JSON") from exc


def _content_id(body):
    domain = b"autoTQFT\0" + SCHEMA.removesuffix("-candidate").encode("ascii") + b"\0"
    return ID_PREFIX + _sha256(domain + CI.canonical_bytes(body))


@functools.lru_cache(maxsize=1)
def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry result schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _reference(artifact_id, artifact_schema, raw):
    try:
        return REFERENCE.build(artifact_id, artifact_schema, raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry artifact reference is invalid") from exc


def _read_regular(path, label):
    path = Path(path)
    try:
        before = path.lstat()
        if (path.is_symlink() or not stat.S_ISREG(before.st_mode) or
                before.st_nlink != 1):
            _reject(label + " is not one regular leaf")
        raw = path.read_bytes()
        after = path.lstat()
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except OSError as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            label + " could not be read") from exc
    if ((before.st_dev, before.st_ino, before.st_size) !=
            (after.st_dev, after.st_ino, after.st_size) or
            len(raw) != after.st_size):
        _reject(label + " changed while it was read")
    return raw


def _read_exact(path, label):
    raw = _read_regular(path, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document, raw


def _parse_source(candidate_raw, parameter_raw=None, *, root=None):
    try:
        candidate = CI.loads_canonical_document(candidate_raw, "source candidate")
        # The source reader or retained evidence boundary already froze these
        # bytes. Validate this exact input, not a second filesystem reading.
        candidate, parameter, parameter_raw = CANDIDATE.load_parameter_candidate(
            candidate, root=root, parameter_raw=parameter_raw)
        body = candidate["body"]
        payload = body["payload"]
        # This is an untrusted proposal's recorded reference, not permission
        # to rerun today's parameter validator on a completed database.
        # Fresh completion owns family-input validation; the closure below
        # binds these original bytes to the complete, separately proved spec.
        parameter_reference = {
            "schema": REFERENCE.SCHEMA,
            "artifact_id": "source-parameter-sha256-" + payload["sha256"],
            "artifact_schema": payload["payload_schema"], "media_type": payload["media_type"],
            "byte_count": payload["byte_length"], "sha256": payload["sha256"],
        }
        if body["origin"]["coordinate_lane"] != "symmetry_coordinate":
            _reject("finite-symmetry source changed its proposal boundary")
        return {
            "candidate": candidate,
            "candidate_raw": candidate_raw,
            "parameter": parameter,
            "parameter_raw": parameter_raw,
            "parameter_reference": parameter_reference,
        }
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except (KeyError, OSError, TypeError, UnicodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry source candidate is invalid") from exc


def _closed_presentation(source, proposal_reference, producer, spec, spec_raw, read_artifact, source_mode):
    """Bind original supplied or constructed data to the complete proof subject.

    The constructor is untrusted; recorded joins do not substitute for complete
    exact verification. The enclosing reader checks the original positive
    contract/coherence proof against these bytes; it does not revalidate that
    completed presentation against today's schema or execute the constructor.
    """
    try:
        artifacts = {}
        def read(reference):
            artifact_id = reference["artifact_id"]
            if artifact_id not in artifacts:
                artifacts[artifact_id] = read_artifact(artifact_id)
            raw = artifacts[artifact_id]
            COMPLETION_CONTRACT.validate_artifact_bytes(reference, raw, "proposal")
            return raw
        if source_mode not in COMPLETION_CONTRACT.SOURCE_MODES:
            _reject("unsupported finite-symmetry source mode")
        candidate_reference = _reference(
            source["candidate"]["candidate_record_id"], CANDIDATE.SCHEMA,
            source["candidate_raw"])
        # These are recorded mathematical input/output relations, not current
        # constructor dispatch. Other construction metadata is untrusted
        # provenance; category validity comes from the complete proof below.
        parameter_schema = source["parameter"]["schema"]
        supplied = parameter_schema in ("symmetry-presented-scalar-parameter@v1-candidate",
                                        "symmetry-presented-fusion-parameter@v1-candidate",
                                        "symmetry-presented-braided-parameter@v1-candidate")
        if supplied:
            if spec != source["parameter"]["body"]["spec"]:
                _reject("supplied input and complete presentation differ")
        elif parameter_schema in ("symmetry-scalar-subcategory-parameter@v1-candidate",
                                  "symmetry-fusion-subcategory-parameter@v1-candidate",
                                  "symmetry-braided-subcategory-parameter@v1-candidate"):
            selection = source["parameter"]["body"]
            from autotqft.completion.subcategory import check_restriction
            check_restriction(
                selection["parent"]["spec"], selection["simple_labels"], spec)
        presentation_profile = proposal_reference["artifact_schema"]
        COMPLETION_CONTRACT.validate_artifact_bytes(proposal_reference, spec_raw, "complete presentation")
        if (presentation_profile not in ("complete-exact-nf-presentation@v1",
                                             "complete-exact-nfr-presentation@v1") or spec.get("unrecognised", [])):
            _reject("recorded complete presentation profile changed")
        construction_data, construction_references = {}, {}
        if producer is not None:
            construction = CI.loads_canonical_document(read(producer), "retained construction")
            body = construction["body"]
            if (construction["schema"] != producer["artifact_schema"] or
                    body["parameter"] != source["parameter_reference"] or
                    body["complete_presentation"] != proposal_reference):
                _reject("finite-symmetry recorded construction join changed")
            construction_data["construction"] = construction
            construction_references["construction"] = producer
        elif not supplied or source["parameter"]["body"]["requested_output"] != presentation_profile:
            _reject("construction-free result requires the supplied complete input and profile")
        for reference, raw in (
                (candidate_reference, source["candidate_raw"]),
                (source["parameter_reference"], source["parameter_raw"]),
                (proposal_reference, spec_raw)):
            if read(reference) != raw:
                _reject("finite-symmetry recorded proposal bytes changed")
        return {
            "source_mode": source_mode,
            "presentation_profile": presentation_profile,
            "proposal_reference": proposal_reference,
            "spec": spec,
            "spec_raw": spec_raw,
            "construction_artifacts": {
                "availability": "retained" if producer is not None else "not_recorded",
                "references": construction_references,
                "provenance_only": [],
            },
            **({"construction_data": construction_data} if construction_data else {}),
            "artifact_bytes": artifacts,
            "artifact_inventory": [{
                "artifact_id": artifact_id, "byte_count": len(raw),
                "sha256": _sha256(raw),
            } for artifact_id, raw in sorted(artifacts.items())],
        }
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except (AttributeError, KeyError, OSError, TypeError, UnicodeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry recorded proposal closure is invalid") from exc


def _identity_reference(kernel, raw):
    return _reference(
        "finite-symmetry-identity-kernel-sha256-" + _sha256(raw),
        IDENTITY.KERNEL_SCHEMA, raw)


def _artifacts(source, resolved, proof, identity_kernel, identity_raw):
    return {
        "source_candidate": _reference(
            source["candidate"]["candidate_record_id"], CANDIDATE.SCHEMA,
            source["candidate_raw"]),
        "source_parameter": _copy_exact(source["parameter_reference"]),
        **resolved["construction_artifacts"]["references"],
        "complete_presentation": _copy_exact(resolved["proposal_reference"]),
        "verification_receipt": _reference(
            proof["receipt"]["receipt_id"], RECEIPT.SCHEMA,
            proof["receipt_raw"]),
        "verification_kernel": _copy_exact(proof["kernel_reference"]),
        **({"identity_kernel": _identity_reference(identity_kernel, identity_raw)}
           if identity_kernel is not None else {}),
    }


def _document(source, resolved, proof, identity_kernel, identity_raw):
    identified = identity_kernel is not None
    body = {
        "authority": AUTHORITY if identified else _UNIDENTIFIED_AUTHORITY,
        "parameter_schema": source["parameter"]["schema"],
        **({"constructor_route": resolved["construction_data"]["construction"]["body"]["constructor_route"]}
           if "construction_data" in resolved else {}),
        "proposal_method_origin": _copy_exact(
            source["candidate"]["body"]["origin"]),
        "artifacts": _artifacts(
            source, resolved, proof, identity_kernel, identity_raw),
        "source_mode": resolved["source_mode"],
        "proposal_artifact_inventory": _copy_exact(
            resolved["artifact_inventory"]),
        "braided_category_identity": _copy_exact(identity_kernel["semantic_subject"]) if identified else None,
        "proposal_slot_count": 1,
        "complete_exact_nfr_materialized_count": int(resolved["presentation_profile"] == _BRAIDED_PROFILE),
        "verified_category_count": 1,
        "all_submitted_slots_accounted": True,
        "proposal_method_origin_is_accounting_only": True,
        "qualified_exact_verification_proved": True,
        "verifier_selected_unknown_coordinates": False,
        "verifier_invoked_solver": False,
        "identity_domain_lattice_and_envelope_validated_against_complete_spec":
            identified,
        "scalar_sp2_identity_established": identified,
        "complete_result_is_resume_input": False,
        "partial_step_reusable": False,
        "published_last_inside_atomic_result": True,
        "known_family_status_or_novelty_computed": False,
        "claim_selected_assurance_computed": False,
        "external_comparison_computed": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return validate_document({
        "schema": SCHEMA,
        "result_id": _content_id(body),
        "body": body,
    })


def validate_document(document):
    if not isinstance(document, dict) or document.get("schema") != SCHEMA:
        _reject("unsupported finite-symmetry storage; convert needed older data once using its producing Git revision, without replacing original evidence")
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry result fails its strict schema") from exc
    body = document["body"]
    identified = body["braided_category_identity"] is not None
    inventory_ids = [row["artifact_id"] for row in body["proposal_artifact_inventory"]]
    if (document["result_id"] != _content_id(body) or
            body["authority"] != (AUTHORITY if identified else _UNIDENTIFIED_AUTHORITY) or
            ("identity_kernel" in body["artifacts"]) != identified or
            ("construction" in body["artifacts"]) != ("constructor_route" in body) or
            body["identity_domain_lattice_and_envelope_validated_against_complete_spec"] != identified or
            body["scalar_sp2_identity_established"] != identified or
            body["authorities"] != dict(_FALSE_AUTHORITIES) or
            inventory_ids != sorted(set(inventory_ids))):
        _reject("finite-symmetry result identity or accounting changed")
    return document


def _sidecars(document):
    named = {reference["artifact_id"] for reference in
             document["body"]["artifacts"].values()}
    return {row["artifact_id"]: row["sha256"] + ".bin"
            for row in document["body"]["proposal_artifact_inventory"]
            if row["artifact_id"] not in named}


def _topology(output, document):
    try:
        if output.is_symlink() or not output.is_dir():
            _reject("finite-symmetry result root is unavailable")
        files = {_ARTIFACT_FILES[role] for role in document["body"]["artifacts"]} | {RESULT_FILE}
        if {path.name for path in output.iterdir()} != files | set(_sidecars(document).values()):
            _reject("finite-symmetry result topology changed")
        for path in output.iterdir():
            info = path.lstat()
            if (path.is_symlink() or not stat.S_ISREG(info.st_mode) or
                    info.st_nlink != 1):
                _reject("finite-symmetry result leaf changed type")
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except OSError as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "finite-symmetry result topology is unavailable") from exc


def _summary(document):
    identity = document["body"]["braided_category_identity"]
    return {
        "result_id": document["result_id"],
        "source_candidate_record_id": document["body"]["artifacts"][
            "source_candidate"]["artifact_id"],
        "proposal_artifact_id": document["body"]["artifacts"][
            "complete_presentation"]["artifact_id"],
        "verification_receipt_id": document["body"]["artifacts"][
            "verification_receipt"]["artifact_id"],
        "disposition": "TERMINAL_COMPLETE_VERIFIED_IDENTITY" if identity else "COMPLETE_VERIFIED_IDENTITY_UNRESOLVED",
        "braided_category_identity_id": identity["id"] if identity else None,
        "proposal_method_origin": _copy_exact(
            document["body"]["proposal_method_origin"]),
        "complete_exact_nfr_materialized": document["body"]["complete_exact_nfr_materialized_count"] == 1,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def reopen(output_directory):
    """Validate the complete recorded result without rerunning its producer."""
    return _summary(inspect_retained_result(output_directory)["result"])


def inspect_retained_result(output_directory, reopened=None):
    """Validate one complete recorded result and expose its checked data.

    The optional prior summary is a comparison hint, never proof authority.
    Each call freezes the recorded members once and checks all proof/identity
    joins. Construction data comes from that same closure, not a second read
    or a current constructor. Nothing is cached between calls.
    """
    output = Path(output_directory).absolute()
    result, result_raw = _read_exact(
        output / RESULT_FILE, "stored finite-symmetry result")
    validate_document(result)
    _topology(output, result)
    candidate_raw = _read_regular(
        output / _SOURCE_CANDIDATE_FILE, "archived source candidate")
    parameter_raw = _read_regular(
        output / _SOURCE_PARAMETER_FILE, "archived source parameter")
    spec, spec_raw = _read_exact(output / _SPEC_FILE, "stored complete spec")
    source = _parse_source(candidate_raw, parameter_raw)
    references = result["body"]["artifacts"]
    # Read the recorded address, not today's naming rule or a proposal note.
    # Schema, byte count and digest still come from the actual candidate input.
    source["parameter_reference"]["artifact_id"] = references["source_parameter"]["artifact_id"]
    core = {references[name]["artifact_id"]: raw for name, raw in (
        ("source_candidate", candidate_raw),
        ("source_parameter", parameter_raw),
        ("complete_presentation", spec_raw))}
    sidecars = _sidecars(result)

    def read_artifact(artifact_id):
        if artifact_id not in core:
            filename = next((_ARTIFACT_FILES[role] for role, reference in references.items()
                             if artifact_id == reference["artifact_id"]), None)
            core[artifact_id] = _read_regular(
                output / (filename if filename is not None else sidecars[artifact_id]),
                "retained artifact")
        return core[artifact_id]

    resolved = _closed_presentation(source, references["complete_presentation"], references.get("construction"),
                                    spec, spec_raw, read_artifact, result["body"]["source_mode"])
    receipt_raw = _read_regular(
        output / _RECEIPT_FILE, "stored verification receipt")
    verifier_kernel_raw = _read_regular(
        output / _VERIFIER_KERNEL_FILE, "stored verification kernel")
    braided = resolved["presentation_profile"] == _BRAIDED_PROFILE
    scalar_only = braided and spec["indexing"] == "scalar@v1"
    identified = result["body"]["braided_category_identity"] is not None
    if identified and not scalar_only:
        _reject("retained identity is outside its scalar braided domain")
    try:
        proof = _proved_proof(
            resolved["proposal_reference"], receipt_raw,
            verifier_kernel_raw, categorical_profile="braided_fusion_category" if braided else "fusion_category",
            scalar_only=scalar_only, splitting_basis=source["parameter"]["body"].get("splitting_basis"),
            constructed=resolved,
            coefficient_coordinates=source["parameter"]["body"].get("coefficient_coordinates"),
            near_group_source=source["parameter"]["body"].get("near_group_source"))
    except (KeyError, TypeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "stored finite-symmetry verification proof is invalid") from exc
    identity_kernel, identity_raw = None,None
    if identified:
        identity_kernel, identity_raw = _read_exact(output / _IDENTITY_KERNEL_FILE, "stored identity kernel")
        try:
            IDENTITY.validate_complete_scalar_braided_identity_kernel(spec_raw, identity_kernel)
        except (KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
            raise FiniteSymmetryVerifiedCategoryRejected("stored finite-symmetry identity proof is invalid") from exc
    expected = _document(source, resolved, proof, identity_kernel, identity_raw)
    if result != expected:
        _reject("finite-symmetry result join changed")
    if reopened is not None and (not isinstance(reopened, dict) or
            reopened.get("public_durable_reopen_passed") is not True or
            reopened.get("result_id") != result["result_id"] or
            reopened.get("braided_category_identity_id") !=
                _summary(result)["braided_category_identity_id"]):
        _reject("finite-symmetry retained result binding changed")
    references = result["body"]["artifacts"]
    return {
        "source_parameter_raw": parameter_raw,
        "source_candidate_raw": candidate_raw,
        "complete_spec_raw": spec_raw,
        "proof_inputs": proof["proof_inputs"],
        "parameter_reference": _copy_exact(references["source_parameter"]),
        "candidate_reference": _copy_exact(references["source_candidate"]),
        "complete_presentation_reference": _copy_exact(references["complete_presentation"]),
        "result": _copy_exact(result),
        "result_reference": _reference(result["result_id"], result["schema"], result_raw),
        "construction_artifacts": resolved["construction_artifacts"],
        **({"construction_data": resolved["construction_data"]} if "construction_data" in resolved else {}),
        "source_mode": resolved["source_mode"],
        "artifact_bytes": {
            **resolved["artifact_bytes"], **core, result["result_id"]: result_raw,
            references["verification_receipt"]["artifact_id"]: receipt_raw,
            references["verification_kernel"]["artifact_id"]: verifier_kernel_raw,
            **({references["identity_kernel"]["artifact_id"]: identity_raw} if identified else {}),
        },
    }


def _read_retained_artifact(output, result, reference):
    """Resolve only recorded members; a reference never supplies a path."""
    try:
        REFERENCE.validate(reference)
        named = {ref["artifact_id"]: (ref, _ARTIFACT_FILES[role])
                 for role, ref in result["body"]["artifacts"].items()}
        artifact_id = reference["artifact_id"]
        if artifact_id == result["result_id"]:
            named[artifact_id] = (_reference(
                artifact_id, result["schema"], CI.canonical_bytes(result)), RESULT_FILE)
        if artifact_id in named:
            expected, filename = named[artifact_id]
            if reference != expected:
                _reject("retained artifact reference changed")
        else:
            inventory = {row["artifact_id"]: row
                         for row in result["body"]["proposal_artifact_inventory"]}
            row = inventory[artifact_id]
            if any(reference[key] != row[key] for key in ("sha256", "byte_count")):
                _reject("retained artifact inventory binding changed")
            filename = _sidecars(result)[artifact_id]
        document, raw = _read_exact(output / filename, "retained artifact")
        # The complete-presentation reference carries its mathematical profile,
        # while its JSON document uses spec@v3. Preserve both existing types.
        document_schema = (SPEC.SCHEMA if artifact_id == result["body"]["artifacts"][
            "complete_presentation"]["artifact_id"] else reference["artifact_schema"])
        if (document.get("schema") != document_schema or
                _reference(artifact_id, reference["artifact_schema"], raw) != reference):
            _reject("retained artifact bytes or schema changed")
        return document, raw
    except FiniteSymmetryVerifiedCategoryRejected:
        raise
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected(
            "artifact is not an available recorded member") from exc


def read_retained_artifact(output_directory, reference):
    """Read one exact recorded member; see ``read_retained_artifacts``."""
    return read_retained_artifacts(output_directory, [reference])[0]


def read_retained_artifacts(output_directory, references):
    """Read ordered recorded members through one fresh directory check.

    Use reopen/inspect first for category qualification. This operation checks
    membership and byte bindings only, not category validity or a new theorem.
    Every requested occurrence is checked; duplicates and order are preserved.
    The parsed terminal is local to this call, not a cache or proof authority.
    References nested in rulesets are not automatically archived dependencies.
    Needed older storage is converted once with its producing Git revision.
    """
    output = Path(output_directory).absolute()
    result, _raw = _read_exact(output / RESULT_FILE, "stored finite-symmetry result")
    validate_document(result)
    _topology(output, result)
    return [_read_retained_artifact(output, result, reference)[1]
            for reference in references]


def bind_complete_proof(reference, receipt_raw, kernel_raw, *, categorical_profile="braided_fusion_category", scalar_only=True,
                  splitting_basis=None, coefficient_coordinates=None, near_group_source=None, constructed=None):
    """Bind a typed complete verification outcome to its exact inputs/profile."""
    try:
        proof = CLOSED.validate_proof(
            receipt_raw, kernel_raw, categorical_profile, scalar_only=scalar_only)
    except (KeyError, TypeError, UnicodeError, ValueError) as exc:
        raise FiniteSymmetryVerifiedCategoryRejected("complete verification proof is invalid") from exc
    body = proof["receipt"]["body"]
    if body["subject"] != reference:
        _reject("complete verification proof binds a different subject")
    if (splitting_basis is None and constructed is not None and
            any(ref["artifact_schema"] == CLOSED.SPLITTING_BASIS_SCHEMA
                for ref in body["execution_trace"][0]["evidence_artifacts"])):
        # The recorded proof, not today's preferred method, selects its inputs.
        # A previous ordinary proof remains ordinary even when its construction
        # also retained optional bases. No re-execution or source-version lock.
        splitting_basis = CONSTRUCTION.splitting_basis(
            constructed["spec"], constructed.get("construction_data", {}).get("construction", {}).get("body"))
    for proposal, schemas, prefix in (
            (splitting_basis, (CLOSED.SPLITTING_BASIS_SCHEMA,), "splitting-basis"),
            (coefficient_coordinates, (CLOSED.COEFFICIENT_COORDINATES_SCHEMA,), "coefficient-home"),
            (near_group_source, CLOSED.NEAR_GROUP_SOURCE_SCHEMAS, "near-group-source")):
        refs = [ref for ref in body["execution_trace"][0]["evidence_artifacts"] if ref["artifact_schema"] in schemas]
        raw = None if proposal is None else CI.canonical_bytes(proposal)
        schema = schemas[0] if len(schemas) == 1 or proposal is None else proposal.get("schema")
        if schema not in schemas:
            _reject("complete verification proof has an unsupported source contract")
        expected = [] if raw is None else [REFERENCE.build(prefix + "-sha256-" + _sha256(raw), schema, raw)]
        if refs != expected:
            _reject("complete verification proof binds a different %s proposal" % prefix)
    return dict(proof, proof_inputs={key: value for key, value in (
        ("splitting_basis", splitting_basis),
        ("coefficient_coordinates", coefficient_coordinates),
        ("near_group_source", near_group_source)) if value is not None})


def _proved_proof(reference, receipt_raw, kernel_raw, **kwargs):
    """A retained category, unlike a verification attempt, requires PROVED."""
    proof = bind_complete_proof(reference, receipt_raw, kernel_raw, **kwargs)
    body = proof["receipt"]["body"]
    if body["outcome"] != "PROVED":
        raise FiniteSymmetryVerifiedCategoryRejected(
            "complete presentation was not exactly proved (receipt outcome %s)" % body["outcome"])
    return proof
