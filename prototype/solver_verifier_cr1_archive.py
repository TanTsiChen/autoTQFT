"""Runtime-bound durable archive for scalar/A1 CR-1 closures.

The generic physical archive accepts a compiled profile capability.  This
wrapper removes caller choice: it resolves the only allowed compiler through
the flat current component contract, requires RuntimeContract agreement, and
admits only the runtime-bound receipt-assembly roots.  It persists an exact
proposal archive but has no scientific admission or product-writer authority.
"""

import atlas_cr1_runtime_contract_current_candidate as RUNTIME
import atlas_validator_component_current_candidate as COMPONENTS
import atlas_validator_component_current_runtime as CALLBACKS
import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_cr1_adapter as CR1


class CR1ArchiveRejected(ValueError):
    """The CR-1 runtime or durable archive scope is inconsistent."""


def _resolved_document(resolved, reference):
    artifact_id = reference["artifact_id"]
    if resolved.artifact_reference(artifact_id) != reference:
        raise CR1ArchiveRejected(
            "CR-1 archive reference differs from its manifest")
    raw = resolved.artifact_bytes(artifact_id)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CR1ArchiveRejected(
            "CR-1 archive root is not canonical exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CR1ArchiveRejected(
            "CR-1 archive root bytes are not canonical")
    return document


def _bound_context():
    runtime_document, _runtime_raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SHA256)
    components = COMPONENTS.open_default_current_validator_component_registry()
    callbacks = CALLBACKS.open_current_validator_callbacks(components)
    compiler = callbacks.resolve_component(
        CR1.CR1_PROFILE_COMPONENT_ROLE,
        scope=CR1.CR1_PROFILE_COMPONENT_SCOPE)
    if compiler is not (
            CR1.compile_scalar_a1_profile_registry_current_candidate):
        raise CR1ArchiveRejected(
            "CR-1 archive resolved a different profile compiler")
    binding = components.component_binding(
        CR1.CR1_PROFILE_COMPONENT_ROLE,
        scope=CR1.CR1_PROFILE_COMPONENT_SCOPE)
    components.validate_component_binding(
        binding, CR1.CR1_PROFILE_COMPONENT_ROLE,
        scope=CR1.CR1_PROFILE_COMPONENT_SCOPE)
    if runtime_document["body"]["profile_component_binding"] != binding:
        raise CR1ArchiveRejected(
            "CR-1 archive RuntimeContract/component binding changed")
    registry = compiler()
    if registry.document["registry_id"] != (
            runtime_document["body"]["profile_registry"]["registry_id"]):
        raise CR1ArchiveRejected(
            "CR-1 archive RuntimeContract/profile registry changed")
    return {
        "runtime_document": runtime_document,
        "runtime_reference": RUNTIME.runtime_reference(runtime_document),
        "registry": registry,
    }


def _validate_runtime_closure(resolved, context):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise CR1ArchiveRejected(
            "CR-1 archive input is not a resolved closure")
    manifest = resolved.manifest
    if (
            manifest["body"]["profile_registry"]["artifact_id"] !=
            CR1.CURRENT_SCALAR_A1_PROFILE_REGISTRY_ID or
            len(resolved.root_ids) != 1):
        raise CR1ArchiveRejected(
            "CR-1 archive input has the wrong registry or root count")
    assembly_reference = resolved.artifact_reference(resolved.root_ids[0])
    if assembly_reference["artifact_schema"] != CR1.RECEIPT_ASSEMBLY_SCHEMA:
        raise CR1ArchiveRejected(
            "CR-1 archive root is not receipt assembly")
    assembly = _resolved_document(resolved, assembly_reference)
    CR1._validate_receipt_assembly(assembly)
    state = _resolved_document(resolved, assembly["body"]["receipt_state"])
    CR1._validate_receipt_state(state)
    runtime_root_reference = assembly["body"]["receipt_root"]
    if state["body"]["receipt_root"] != runtime_root_reference:
        raise CR1ArchiveRejected(
            "CR-1 archive state/assembly root binding changed")
    runtime_root = _resolved_document(resolved, runtime_root_reference)
    runtime_schema = runtime_root_reference["artifact_schema"]
    if runtime_schema == CR1.RUNTIME_BOUND_CHAIN_SCHEMA:
        symmetry = False
    elif runtime_schema == CR1.RUNTIME_BOUND_SYMMETRY_SCHEMA:
        symmetry = True
    else:
        raise CR1ArchiveRejected(
            "CR-1 archive has an unsupported runtime root scope")
    CR1._validate_runtime_bound_root(runtime_root, symmetry=symmetry)
    if runtime_root["body"]["closure_runtime_contract"] != context[
            "runtime_reference"]:
        raise CR1ArchiveRejected(
            "CR-1 archive root names a different RuntimeContract")
    return resolved


class CR1DurableArchiveSession:
    """Process-local candidate archive bound to the effective CR-1 runtime."""

    __slots__ = ("_context", "_archive", "_sealed")

    def __init__(self):
        context = _bound_context()
        object.__setattr__(self, "_context", context)
        object.__setattr__(
            self, "_archive",
            ARCHIVE.open_archive_session(context["registry"]))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("CR-1 archive sessions are immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("CR-1 archive sessions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("CR-1 archive sessions are process-local")

    @property
    def scientific_authority(self):
        return False

    @property
    def product_writer_authority(self):
        return False

    def archive(
            self, resolved, archive_directory, quarantine_directory=None):
        _validate_runtime_closure(resolved, self._context)
        result = self._archive.archive(
            resolved, archive_directory, quarantine_directory)
        if result["category_algebra_recomputed"] is not False:
            raise CR1ArchiveRejected(
                "CR-1 durable archive claimed category recomputation")
        return result

    def load(self, archive_directory, manifest_id):
        resolved = self._archive.load(archive_directory, manifest_id)
        return _validate_runtime_closure(resolved, self._context)


def open_cr1_archive_session():
    return CR1DurableArchiveSession()
