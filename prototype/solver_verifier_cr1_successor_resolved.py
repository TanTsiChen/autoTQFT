"""Fixed-runtime resolved validation for compact receipt-backed F/R results.

The compact profile module owns exact parsing and recursive XR2
reconstruction.  This boundary first proves that the referenced
RuntimeContract is the repository-bound RuntimeContract-v3 candidate, then
invokes that private reconstruction path.  It performs no category solve,
enumeration, admission, release, or write.
"""

import canonical_identity as CI
import solver_verifier_cr1_successor_compact as COMPACT


ROLE = "resolved_artifact_validator"
SCOPE = "receipt_backed_compact_f_to_r_exact_identity_closure"
COMPONENT_PROFILE = (
    "fixed-runtime-compact-f-to-r-sp2-xr2-resolved-validator@candidate-1")
_FIXED_RUNTIME_FACTORY_TOKEN = object()


class ValidatedRuntimeResolver:
    """Nonserializable capability opened only after Runtime-v3 validation.

    RuntimeContract-v3 is the external trust root and cannot include a source
    file containing its own semantic digest without creating a content-hash
    cycle.  ``atlas_runtime_contract_v3.open_resolved_validator`` therefore
    validates the fixed candidate first and creates this process-local
    capability.  Every use still joins the exact runtime artifact and bytes in
    the resolved closure.
    """

    __slots__ = (
        "_runtime_document", "_runtime_reference", "_closures",
        "_full_validation_count")

    def __init__(self, runtime_document, *, _validated_runtime_factory=None):
        if _validated_runtime_factory is not _FIXED_RUNTIME_FACTORY_TOKEN:
            raise COMPACT.SuccessorCompactRejected(
                "resolved validator lacks the fixed Runtime-v3 loader")
        COMPACT.validate_runtime(runtime_document)
        self._runtime_document = COMPACT._copy_exact(runtime_document)
        self._runtime_reference = COMPACT.CONTRACT.artifact_reference(
            runtime_document["runtime_id"], COMPACT.RUNTIME_SCHEMA,
            CI.canonical_bytes(runtime_document))
        self._closures = {}
        self._full_validation_count = 0

    @property
    def runtime_reference(self):
        return COMPACT._copy_exact(self._runtime_reference)

    @property
    def full_validation_count(self):
        return self._full_validation_count

    def validate_c7_result(self, document, resolved):
        COMPACT.validate_c7_result(document)
        if document["body"]["runtime_contract"] != self._runtime_reference:
            raise COMPACT.SuccessorCompactRejected(
                "compact C7 selected a different Runtime-v3 capability")
        if not isinstance(resolved, COMPACT.CLOSURE.ResolvedArtifactClosure):
            raise COMPACT.SuccessorCompactRejected(
                "compact C7 requires a resolved exact-byte closure")
        closure_key = id(resolved)
        closure_entry = self._closures.get(closure_key)
        if closure_entry is not None and closure_entry["closure"] is not resolved:
            raise COMPACT.SuccessorCompactRejected(
                "resolved closure process identity was reused ambiguously")
        if closure_entry is None:
            closure_entry = {"closure": resolved, "results": {}}
            self._closures[closure_key] = closure_entry
        raw = CI.canonical_bytes(document)
        prior = closure_entry["results"].get(document["result_id"])
        if prior is not None:
            if prior["document"] != raw:
                raise COMPACT.SuccessorCompactRejected(
                    "cached compact C7 address acquired different bytes")
            return COMPACT._copy_exact(prior["result"])
        runtime = COMPACT._load_resolved_reference(
            document["body"]["runtime_contract"], resolved,
            expected_schema=COMPACT.RUNTIME_SCHEMA,
            loader=COMPACT.loads_runtime, id_field="runtime_id",
            label="fixed-runtime compact C7 RuntimeContract")
        if CI.canonical_bytes(runtime) != CI.canonical_bytes(
                self._runtime_document):
            raise COMPACT.SuccessorCompactRejected(
                "compact C7 RuntimeContract differs from the validated root")
        fusion_result = None
        if document["body"]["level"] == "R":
            fusion_document = COMPACT._load_resolved_reference(
                document["body"]["fusion_receipt_backed_result"], resolved,
                expected_schema=COMPACT.C7_RESULT_SCHEMA,
                loader=COMPACT.loads_c7_result, id_field="result_id",
                label="fixed-runtime compact R C7 F result")
            fusion_result = self.validate_c7_result(
                fusion_document, resolved)
        result = COMPACT._validate_resolved_c7_result(
            document, resolved,
            _prevalidated_fusion_result=fusion_result)
        closure_entry["results"][document["result_id"]] = {
            "document": raw,
            "result": COMPACT._copy_exact(result),
        }
        self._full_validation_count += 1
        return COMPACT._copy_exact(result)


def validate_resolved_c7_result(
        document, resolved, *, runtime_validator):
    """Return the exact XR2 under one validated Runtime-v3 capability."""
    if not isinstance(runtime_validator, ValidatedRuntimeResolver):
        raise COMPACT.SuccessorCompactRejected(
            "compact C7 lacks a validated Runtime-v3 capability")
    return runtime_validator.validate_c7_result(document, resolved)
