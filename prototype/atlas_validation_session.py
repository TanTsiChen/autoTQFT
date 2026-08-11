"""Transaction-local successor Atlas validation reuse candidate.

One session owns one exact admission-v3 replay transaction.  It may reuse the
result only for byte-identical manifest, state, and assembly inputs evaluated
by the same implementation in the same operational execution context.  It is
deliberately nonserializable and has no verdict, independent-replay,
admission-release, equivalence, writer, or product authority.

The standalone admission, state, and assembly entrypoints remain unchanged.
They continue to create fresh transactions and therefore remain useful as
fresh-replay and differential oracles.
"""

import copy
import os

import atlas_record_engine as RECORD_ENGINE
import atlas_successor_admission_v3 as ADMISSION
import atlas_successor_assembly_v1 as ASSEMBLY
import atlas_successor_state_v1 as STATE


class ValidationSession:
    """Reuse one exact proof DAG inside one non-authoritative transaction."""

    __slots__ = (
        "_execution", "_transaction", "_issuing_pid", "_state_by_manifest",
        "_assembly_by_state_manifest")

    def __init__(self, *, execution):
        if not isinstance(execution, ADMISSION.AdmissionExecutionContext):
            raise ValueError(
                "validation session requires one exact execution context")
        execution.validate_tools()
        self._execution = execution
        self._transaction = ADMISSION._ReplayTransaction()
        self._issuing_pid = os.getpid()
        # Freeze the complete operational execution binding at construction,
        # before a caller can mutate a supplied package-root mapping.
        ADMISSION._bind_execution(self._transaction, execution)
        self._state_by_manifest = {}
        self._assembly_by_state_manifest = {}

    def __reduce__(self):
        raise TypeError("validation sessions are transaction-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("validation sessions are transaction-local")

    def __copy__(self):
        raise TypeError("validation sessions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("validation sessions cannot be copied")

    def _require_issuing_process(self):
        if self._issuing_pid != os.getpid():
            raise ValueError(
                "validation session belongs to another process")

    def _validated_manifest(self, document):
        self._require_issuing_process()
        return ADMISSION._validate_admission_manifest(
            document, self._execution, self._transaction)

    def mint_admission_manifest(self, receipts):
        """Mint and validate one candidate v3 manifest in this session."""
        self._require_issuing_process()
        document = ADMISSION._mint_admission_manifest(
            receipts, self._execution, self._transaction)
        self._validated_manifest(document)
        return document

    def validate_admission_manifest(self, document):
        """Validate a manifest without granting released admission."""
        self._require_issuing_process()
        self._validated_manifest(document)
        return document

    def mint_claim_admission(self, claim, dependency_manifest):
        """Mint one claim assurance/receipt under this exact transaction."""
        self._require_issuing_process()
        return ADMISSION._mint_assured_admission(
            claim, dependency_manifest, self._execution,
            self._transaction)

    def _expected_state(self, manifest):
        key = manifest["id"]
        cached = self._state_by_manifest.get(key)
        if cached is not None:
            cached_manifest, document = cached
            RECORD_ENGINE.same_identity(
                cached_manifest, manifest,
                "validation-session state manifest", streaming=True)
            return document
        document = STATE._state_document_from_validated_manifest(manifest)
        self._state_by_manifest[key] = (
            copy.deepcopy(manifest), copy.deepcopy(document))
        return self._state_by_manifest[key][1]

    def mint_state_fold(self, admission_manifest):
        """Mint one deterministic baseline state after exact admission."""
        self._require_issuing_process()
        manifest = self._validated_manifest(admission_manifest)
        return copy.deepcopy(self._expected_state(manifest))

    def validate_state_fold(
            self, document, admission_manifest, *, require_released=False):
        """Validate state without rerunning category algebra."""
        self._require_issuing_process()
        manifest_identity = ADMISSION._manifest_identity(admission_manifest)
        prevalidated = STATE._prevalidate_state_fold_binding(
            document, manifest_identity,
            require_released=require_released)
        manifest = self._validated_manifest(admission_manifest)
        expected = self._expected_state(manifest)
        STATE._validate_state_fold_from_validated_manifest(
            document, manifest, expected=expected,
            require_released=require_released, prevalidated=prevalidated)
        return document

    def _expected_assembly(
            self, state, manifest, admission_manifest):
        key = (state["id"], manifest["id"])
        cached = self._assembly_by_state_manifest.get(key)
        if cached is not None:
            cached_state, cached_manifest, document = cached
            RECORD_ENGINE.same_identity(
                cached_state, state,
                "validation-session assembly state", streaming=True)
            RECORD_ENGINE.same_identity(
                cached_manifest, manifest,
                "validation-session assembly manifest", streaming=True)
            return document
        document = ASSEMBLY._assembly_document_from_validated(
            state, manifest, admission_manifest)
        self._assembly_by_state_manifest[key] = (
            copy.deepcopy(state), copy.deepcopy(manifest),
            copy.deepcopy(document))
        return self._assembly_by_state_manifest[key][2]

    def mint_assembly(self, state_fold, admission_manifest):
        """Mint one deterministic assembly from a session-validated state."""
        self._require_issuing_process()
        manifest_identity = ADMISSION._manifest_identity(admission_manifest)
        prevalidated_state = STATE._prevalidate_state_fold_binding(
            state_fold, manifest_identity)
        manifest = self._validated_manifest(admission_manifest)
        expected_state = self._expected_state(manifest)
        state = STATE._validate_state_fold_from_validated_manifest(
            state_fold, manifest, expected=expected_state,
            prevalidated=prevalidated_state)
        expected = self._expected_assembly(
            state, manifest, admission_manifest)
        return copy.deepcopy(expected)

    def validate_assembly(
            self, document, state_fold, admission_manifest, *,
            require_released=False):
        """Validate assembly without category-solver or verifier callbacks."""
        self._require_issuing_process()
        state_identity = STATE.state_identity(state_fold)
        manifest_identity = ADMISSION._manifest_identity(admission_manifest)
        prevalidated_state = STATE._prevalidate_state_fold_binding(
            state_fold, manifest_identity)
        prevalidated_assembly = ASSEMBLY._prevalidate_assembly_bindings(
            document, state_identity, manifest_identity,
            require_released=require_released)
        manifest = self._validated_manifest(admission_manifest)
        expected_state = self._expected_state(manifest)
        state = STATE._validate_state_fold_from_validated_manifest(
            state_fold, manifest, expected=expected_state,
            prevalidated=prevalidated_state)
        expected = self._expected_assembly(
            state, manifest, admission_manifest)
        ASSEMBLY._validate_assembly_from_validated(
            document, state, manifest, admission_manifest,
            expected=expected, require_released=require_released,
            prevalidated=prevalidated_assembly)
        return document
