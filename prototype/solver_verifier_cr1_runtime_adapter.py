"""Runtime-bound CR-1 closures for the scalar category and A1 lanes.

This layer resolves the fixed profile compiler through the flat current
component contract, embeds the flat current base Runtime as a dependency of
the CR-1 root, and closes the exact RuntimeContract plus every selected source
byte in the same manifest.  Numbered predecessors are not executed.  It
invokes no solver, category verifier, state fold, writer, or database.
"""

import hashlib

import atlas_cr1_runtime_contract_current_candidate as RUNTIME
import atlas_validator_component_current_candidate as COMPONENTS
import atlas_validator_component_current_runtime as CALLBACKS
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_fresh_replay as FRESH


class CR1RuntimeAdapterRejected(ValueError):
    """The selected runtime/component/closure binding is inconsistent."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _put_all(store, assignments):
    for reference, raw in assignments:
        CR1._put_assignment(store, reference, raw)


def _bound_context():
    runtime_document, _runtime_file_raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SHA256)
    components = COMPONENTS.open_default_current_validator_component_registry()
    callbacks = CALLBACKS.open_current_validator_callbacks(components)
    compiler = callbacks.resolve_component(
        CR1.CR1_PROFILE_COMPONENT_ROLE,
        scope=CR1.CR1_PROFILE_COMPONENT_SCOPE)
    if compiler is not (
            CR1.compile_scalar_a1_profile_registry_current_candidate):
        raise CR1RuntimeAdapterRejected(
            "flat current component contract resolved a different compiler")
    binding = components.component_binding(
        CR1.CR1_PROFILE_COMPONENT_ROLE,
        scope=CR1.CR1_PROFILE_COMPONENT_SCOPE)
    components.validate_component_binding(
        binding, CR1.CR1_PROFILE_COMPONENT_ROLE,
        scope=CR1.CR1_PROFILE_COMPONENT_SCOPE)
    if runtime_document["body"]["profile_component_binding"] != binding:
        raise CR1RuntimeAdapterRejected(
            "RuntimeContract and effective component binding disagree")
    profile_registry = compiler()
    if (
            profile_registry.document["registry_id"] !=
            runtime_document["body"]["profile_registry"]["registry_id"] or
            profile_registry.document["registry_id"] !=
            CR1.CURRENT_SCALAR_A1_PROFILE_REGISTRY_ID):
        raise CR1RuntimeAdapterRejected(
            "RuntimeContract and fixed profile registry disagree")
    return {
        "runtime_document": runtime_document,
        "runtime_reference": RUNTIME.runtime_reference(runtime_document),
        "runtime_assignments": RUNTIME.artifact_assignments(runtime_document),
        "component_binding": binding,
        "profile_registry": profile_registry,
    }


def _legacy_chain_root(fusion_archive, braiding_archive, executions):
    body = {
        "activation": "proposal-only",
        "authority": CR1.CHAIN_AUTHORITY,
        "fusion_bundle": fusion_archive["bundle_reference"],
        "fusion_origins": fusion_archive["origin_references"],
        "fusion_proposal": executions["fusion_receipt"]["body"]["subject"],
        "fusion_receipt": executions["fusion_reference"],
        "braiding_bundle": braiding_archive["bundle_reference"],
        "braiding_origins": braiding_archive["origin_references"],
        "braided_proposal": executions["braided_receipt"]["body"]["subject"],
        "braided_receipt": executions["braided_reference"],
        "category_algebra_recomputed": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": CR1.CHAIN_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "chain_id": CR1._CHAIN_PREFIX + _sha256(CI.canonical_bytes([
            CR1._CHAIN_TAG, body])),
        "body": body,
    }
    CR1._validate_chain_root(document)
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["chain_id"], CR1.CHAIN_SCHEMA, raw)
    return document, reference, raw


def _legacy_symmetry_root(archive, execution):
    body = {
        "activation": "proposal-only",
        "authority": CR1.SYMMETRY_ROOT_AUTHORITY,
        "symmetry_bundle": archive["bundle_reference"],
        "symmetry_origins": archive["origin_references"],
        "symmetry_proposal": execution["receipt"]["body"]["subject"],
        "symmetry_receipt": execution["receipt_reference"],
        "category_algebra_recomputed": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": CR1.SYMMETRY_ROOT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "root_id": CR1._SYMMETRY_PREFIX + _sha256(CI.canonical_bytes([
            CR1._SYMMETRY_TAG, body])),
        "body": body,
    }
    CR1._validate_symmetry_root(document)
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["root_id"], CR1.SYMMETRY_ROOT_SCHEMA, raw)
    return document, reference, raw


def _runtime_bound_root(legacy_reference, runtime_reference, *, symmetry):
    schema_name = (
        CR1.RUNTIME_BOUND_SYMMETRY_SCHEMA if symmetry else
        CR1.RUNTIME_BOUND_CHAIN_SCHEMA)
    prefix = (
        CR1._RUNTIME_BOUND_SYMMETRY_PREFIX if symmetry else
        CR1._RUNTIME_BOUND_CHAIN_PREFIX)
    tag = (
        CR1._RUNTIME_BOUND_SYMMETRY_TAG if symmetry else
        CR1._RUNTIME_BOUND_CHAIN_TAG)
    body = {
        "activation": "proposal-only",
        "authority": CR1.RUNTIME_BOUND_ROOT_AUTHORITY,
        "legacy_root": legacy_reference,
        "closure_runtime_contract": runtime_reference,
        "category_algebra_recomputed": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": schema_name,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "root_id": prefix + _sha256(CI.canonical_bytes([tag, body])),
        "body": body,
    }
    CR1._validate_runtime_bound_root(document, symmetry=symmetry)
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["root_id"], schema_name, raw)
    return document, reference, raw


def _receipt_state(receipt_root, receipt_rows):
    rows = sorted(receipt_rows, key=lambda row: row["receipt"]["artifact_id"])
    receipt_ids = {row["receipt"]["artifact_id"] for row in rows}
    edges = sorted([
        {
            "dependent_receipt_id": row["receipt"]["artifact_id"],
            "role": "proved_parent",
            "dependency_receipt_id": parent_id,
        }
        for row in rows
        for parent_id in row["parent_receipt_ids"]
        if parent_id in receipt_ids
    ], key=lambda row: (
        row["dependent_receipt_id"], row["role"],
        row["dependency_receipt_id"]))
    body = {
        "activation": "proposal-only",
        "authority": "resolved_receipt_projection_no_algebra_no_current_view",
        "receipt_root": receipt_root,
        "receipts": rows,
        "dependency_edges": edges,
        "conflicts": [],
        "category_algebra_recomputed": False,
        "event_semantics_complete": False,
        "current_view_authority": False,
        "scientific_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": CR1.RECEIPT_STATE_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "state_id": CR1._RECEIPT_STATE_PREFIX + _sha256(
            CI.canonical_bytes([CR1._RECEIPT_STATE_TAG, body])),
        "body": body,
    }
    CR1._validate_receipt_state(document)
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["state_id"], CR1.RECEIPT_STATE_SCHEMA, raw)
    return document, reference, raw


def _receipt_assembly(receipt_root, state, state_reference):
    body = {
        "activation": "proposal-only",
        "authority": "resolved_receipt_assembly_no_algebra_no_writer",
        "receipt_root": receipt_root,
        "receipt_state": state_reference,
        "receipt_count": len(state["body"]["receipts"]),
        "dependency_edge_count": len(state["body"]["dependency_edges"]),
        "conflict_count": 0,
        "conflict_status": "CONFLICT_FREE",
        "complete_receipt_projection": True,
        "category_algebra_recomputed": False,
        "event_semantics_complete": False,
        "current_view_authority": False,
        "single_guarded_writer_invoked": False,
        "scientific_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": CR1.RECEIPT_ASSEMBLY_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "assembly_id": CR1._RECEIPT_ASSEMBLY_PREFIX + _sha256(
            CI.canonical_bytes([CR1._RECEIPT_ASSEMBLY_TAG, body])),
        "body": body,
    }
    CR1._validate_receipt_assembly(document)
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["assembly_id"], CR1.RECEIPT_ASSEMBLY_SCHEMA, raw)
    return document, reference, raw


def _validate_runtime_projection(resolved, outer_reference, *, symmetry):
    outer = CR1._resolved_document(resolved, outer_reference)
    CR1._validate_runtime_bound_root(outer, symmetry=symmetry)
    runtime_reference = outer["body"]["closure_runtime_contract"]
    runtime_document = CR1._resolved_document(resolved, runtime_reference)
    RUNTIME.validate_registry(runtime_document)
    if RUNTIME.runtime_reference(runtime_document) != runtime_reference:
        raise CR1RuntimeAdapterRejected(
            "resolved RuntimeContract reference changed")
    return outer, outer["body"]["legacy_root"], runtime_document


def _validate_state_assembly_projection(
        resolved, assembly_reference, state_reference, receipt_root,
        *, symmetry):
    assembly = CR1._resolved_document(resolved, assembly_reference)
    state = CR1._resolved_document(resolved, state_reference)
    CR1._validate_receipt_assembly(assembly)
    CR1._validate_receipt_state(state)
    if (
            assembly["body"]["receipt_state"] != state_reference or
            assembly["body"]["receipt_root"] != receipt_root or
            state["body"]["receipt_root"] != receipt_root):
        raise CR1RuntimeAdapterRejected(
            "compact state/assembly parent binding changed")
    expected_roles = (
        ["symmetry_braided"] if symmetry else
        ["fusion_parent", "braided_child"])
    actual_roles = sorted(row["role"] for row in state["body"]["receipts"])
    if actual_roles != sorted(expected_roles):
        raise CR1RuntimeAdapterRejected(
            "compact state changed its receipt-role universe")
    receipt_ids = set()
    expected_edges = []
    for row in state["body"]["receipts"]:
        receipt = CR1._resolved_document(resolved, row["receipt"])
        CONTRACT.validate_verification_receipt(receipt)
        receipt_id = receipt["receipt_id"]
        receipt_ids.add(receipt_id)
        if (
                row["receipt"]["artifact_id"] != receipt_id or
                row["outcome"] != receipt["body"]["outcome"] or
                row["parent_receipt_ids"] != receipt["body"][
                    "parent_receipt_ids"]):
            raise CR1RuntimeAdapterRejected(
                "compact state differs from its resolved receipt")
    for row in state["body"]["receipts"]:
        for parent_id in row["parent_receipt_ids"]:
            if parent_id in receipt_ids:
                expected_edges.append({
                    "dependent_receipt_id": row["receipt"]["artifact_id"],
                    "role": "proved_parent",
                    "dependency_receipt_id": parent_id,
                })
    expected_edges.sort(key=lambda row: (
        row["dependent_receipt_id"], row["role"],
        row["dependency_receipt_id"]))
    if state["body"]["dependency_edges"] != expected_edges:
        raise CR1RuntimeAdapterRejected(
            "compact state changed its typed receipt dependencies")
    if (
            assembly["body"]["receipt_count"] != len(
                state["body"]["receipts"]) or
            assembly["body"]["dependency_edge_count"] != len(
                expected_edges)):
        raise CR1RuntimeAdapterRejected(
            "compact assembly changed its complete accounting")
    return state, assembly


class RuntimeBoundCategoryReceiptChain:
    """Process-local exact runtime closure over unchanged F and R receipts."""

    __slots__ = (
        "_resolved", "_root_reference", "_legacy_reference",
        "_state_reference", "_assembly_reference",
        "_fusion_receipt_raw", "_braided_receipt_raw",
        "_component_binding")

    def __init__(self, resolved, root_reference, legacy_reference,
                 state_reference, assembly_reference,
                 fusion_receipt_raw, braided_receipt_raw, component_binding):
        self._resolved = resolved
        self._root_reference = root_reference
        self._legacy_reference = legacy_reference
        self._state_reference = state_reference
        self._assembly_reference = assembly_reference
        self._fusion_receipt_raw = fusion_receipt_raw
        self._braided_receipt_raw = braided_receipt_raw
        self._component_binding = CI.canonical_bytes(component_binding)

    def __reduce__(self):
        raise TypeError("runtime-bound CR-1 chains are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("runtime-bound CR-1 chains are process-local")

    @property
    def manifest(self):
        return self._resolved.manifest

    @property
    def root(self):
        return CR1._resolved_document(self._resolved, self._root_reference)

    @property
    def legacy_root(self):
        return CR1._resolved_document(self._resolved, self._legacy_reference)

    @property
    def state(self):
        return CR1._resolved_document(self._resolved, self._state_reference)

    @property
    def assembly(self):
        return CR1._resolved_document(
            self._resolved, self._assembly_reference)

    @property
    def component_binding(self):
        return CI.loads_exact_json(self._component_binding.decode("utf-8"))

    @property
    def fusion_receipt_raw(self):
        return self._fusion_receipt_raw

    @property
    def braided_receipt_raw(self):
        return self._braided_receipt_raw

    @property
    def scientific_authority(self):
        return False

    @property
    def category_algebra_evaluations_during_closure(self):
        return 0

    def fresh_resolve(self):
        context = _bound_context()
        assignments = tuple(
            (self._resolved.artifact_reference(artifact_id),
             self._resolved.artifact_bytes(artifact_id))
            for artifact_id in self._resolved.artifact_ids)
        return CLOSURE.resolve_closure(
            CI.canonical_bytes(self.manifest), assignments,
            context["profile_registry"])

    def fresh_process_replay(self):
        return replay_closures_in_fresh_process(self)


class RuntimeBoundSymmetryReceipt:
    """Process-local exact runtime closure over one unchanged A1 receipt."""

    __slots__ = (
        "_resolved", "_root_reference", "_legacy_reference",
        "_state_reference", "_assembly_reference",
        "_receipt_raw", "_component_binding")

    def __init__(self, resolved, root_reference, legacy_reference,
                 state_reference, assembly_reference,
                 receipt_raw, component_binding):
        self._resolved = resolved
        self._root_reference = root_reference
        self._legacy_reference = legacy_reference
        self._state_reference = state_reference
        self._assembly_reference = assembly_reference
        self._receipt_raw = receipt_raw
        self._component_binding = CI.canonical_bytes(component_binding)

    def __reduce__(self):
        raise TypeError("runtime-bound CR-1 receipts are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("runtime-bound CR-1 receipts are process-local")

    @property
    def manifest(self):
        return self._resolved.manifest

    @property
    def root(self):
        return CR1._resolved_document(self._resolved, self._root_reference)

    @property
    def legacy_root(self):
        return CR1._resolved_document(self._resolved, self._legacy_reference)

    @property
    def state(self):
        return CR1._resolved_document(self._resolved, self._state_reference)

    @property
    def assembly(self):
        return CR1._resolved_document(
            self._resolved, self._assembly_reference)

    @property
    def component_binding(self):
        return CI.loads_exact_json(self._component_binding.decode("utf-8"))

    @property
    def receipt_raw(self):
        return self._receipt_raw

    @property
    def scientific_authority(self):
        return False

    @property
    def category_algebra_evaluations_during_closure(self):
        return 0

    def fresh_resolve(self):
        context = _bound_context()
        assignments = tuple(
            (self._resolved.artifact_reference(artifact_id),
             self._resolved.artifact_bytes(artifact_id))
            for artifact_id in self._resolved.artifact_ids)
        return CLOSURE.resolve_closure(
            CI.canonical_bytes(self.manifest), assignments,
            context["profile_registry"])

    def fresh_process_replay(self):
        return replay_closures_in_fresh_process(self)


def _fresh_process_case(closure):
    if isinstance(closure, RuntimeBoundCategoryReceiptChain):
        route = "scalar_category"
        snapshot_references = {
            "assembly": closure._assembly_reference,
            "legacy_root": closure._legacy_reference,
            "receipt_state": closure._state_reference,
            "runtime_bound_root": closure._root_reference,
        }
        receipt_raw = {
            "braided_child": closure._braided_receipt_raw,
            "fusion_parent": closure._fusion_receipt_raw,
        }
    elif isinstance(closure, RuntimeBoundSymmetryReceipt):
        route = "a1_symmetry"
        snapshot_references = {
            "assembly": closure._assembly_reference,
            "legacy_root": closure._legacy_reference,
            "receipt_state": closure._state_reference,
            "runtime_bound_root": closure._root_reference,
        }
        receipt_raw = {"symmetry_braided": closure._receipt_raw}
    else:
        raise CR1RuntimeAdapterRejected(
            "fresh-process replay received a different closure type")
    snapshots = {
        role: (
            closure._resolved.artifact_reference(reference["artifact_id"]),
            closure._resolved.artifact_bytes(reference["artifact_id"]),
        )
        for role, reference in snapshot_references.items()
    }
    return {
        "route": route,
        "request_case": FRESH.case_from_resolved(route, closure._resolved),
        "snapshots": snapshots,
        "receipts": receipt_raw,
    }


def replay_closures_in_fresh_process(*closures):
    """Replay exact closures in one new interpreter with no prior cache.

    Batching shares only the freshly compiled immutable profile registry.  No
    process-local capability or prior verdict crosses the process boundary.
    The returned artifact explicitly denies independent-implementation and
    scientific-evidence authority.
    """
    if not closures:
        raise CR1RuntimeAdapterRejected(
            "fresh-process replay requires at least one closure")
    expected_rows = [_fresh_process_case(closure) for closure in closures]
    request, request_raw = FRESH.build_request([
        row["request_case"] for row in expected_rows])
    replay = FRESH.run_in_fresh_process(request_raw)
    FRESH.validate_replay_against_request(replay, request)
    expected_by_id = {
        row["request_case"]["case_id"]: row for row in expected_rows}
    for replay_case in replay["body"]["cases"]:
        expected = expected_by_id[replay_case["case_id"]]
        if replay_case["route"] != expected["route"]:
            raise CR1RuntimeAdapterRejected(
                "fresh-process replay changed a closure route")
        for snapshot in replay_case["snapshots"]:
            reference, raw = expected["snapshots"][snapshot["role"]]
            if (
                    snapshot["reference"] != reference or
                    FRESH.snapshot_bytes(snapshot) != raw):
                raise CR1RuntimeAdapterRejected(
                    "fresh-process replay changed a projected artifact")
        for receipt in replay_case["receipts"]:
            if FRESH.snapshot_bytes(receipt) != expected["receipts"][
                    receipt["role"]]:
                raise CR1RuntimeAdapterRejected(
                    "fresh-process replay changed a mathematical receipt")
    return replay


def close_scalar_category_receipt_chain(
        fusion_batch, fusion_execution, braiding_batch, braided_execution):
    """Close one runtime-bound scalar N/F/R chain without recomputation."""
    context = _bound_context()
    fusion_archive = CR1._collect_batch(fusion_batch)
    braiding_archive = CR1._collect_batch(braiding_batch)
    executions = CR1._collect_executions(
        fusion_execution, braided_execution)
    _legacy, legacy_reference, legacy_raw = _legacy_chain_root(
        fusion_archive, braiding_archive, executions)
    _outer, outer_reference, outer_raw = _runtime_bound_root(
        legacy_reference, context["runtime_reference"], symmetry=False)
    state, state_reference, state_raw = _receipt_state(
        outer_reference, [
            {
                "role": "fusion_parent",
                "receipt": executions["fusion_reference"],
                "outcome": executions["fusion_receipt"]["body"]["outcome"],
                "parent_receipt_ids": executions["fusion_receipt"]["body"][
                    "parent_receipt_ids"],
            },
            {
                "role": "braided_child",
                "receipt": executions["braided_reference"],
                "outcome": executions["braided_receipt"]["body"]["outcome"],
                "parent_receipt_ids": executions["braided_receipt"]["body"][
                    "parent_receipt_ids"],
            },
        ])
    _assembly, assembly_reference, assembly_raw = _receipt_assembly(
        outer_reference, state, state_reference)

    merged = {}
    for source in (
            fusion_archive["assignments"],
            braiding_archive["assignments"], executions["assignments"]):
        _put_all(merged, source.values())
    CR1._put_assignment(merged, legacy_reference, legacy_raw)
    _put_all(merged, context["runtime_assignments"])
    CR1._put_assignment(merged, outer_reference, outer_raw)
    CR1._put_assignment(merged, state_reference, state_raw)
    CR1._put_assignment(merged, assembly_reference, assembly_raw)
    assignments = tuple(merged[key] for key in sorted(merged))
    resolved, _canonical_assignments = CLOSURE.build_and_resolve_closure(
        [assembly_reference], assignments, context["profile_registry"])
    _outer_doc, replay_legacy_reference, _runtime_document = (
        _validate_runtime_projection(
            resolved, outer_reference, symmetry=False))
    if replay_legacy_reference != legacy_reference:
        raise CR1RuntimeAdapterRejected("runtime-bound legacy root changed")
    _state, _assembly_doc = _validate_state_assembly_projection(
        resolved, assembly_reference, state_reference, outer_reference,
        symmetry=False)
    _legacy_doc, fusion_receipt, braided_receipt = (
        CR1._validate_resolved_chain(resolved, legacy_reference))
    fusion_raw = CI.canonical_bytes(fusion_receipt)
    braided_raw = CI.canonical_bytes(braided_receipt)
    if (
            fusion_raw != executions["fusion_receipt_raw"] or
            braided_raw != executions["braided_receipt_raw"]):
        raise CR1RuntimeAdapterRejected(
            "runtime-bound CR-1 changed a mathematical receipt")
    return RuntimeBoundCategoryReceiptChain(
        resolved, outer_reference, legacy_reference, state_reference,
        assembly_reference, fusion_raw, braided_raw,
        context["component_binding"])


def close_a1_symmetry_receipt(symmetry_batch, symmetry_execution):
    """Close one runtime-bound A1 receipt without recomputation."""
    context = _bound_context()
    archive = CR1._collect_batch(symmetry_batch)
    execution = CR1._collect_single_execution(symmetry_execution)
    _legacy, legacy_reference, legacy_raw = _legacy_symmetry_root(
        archive, execution)
    _outer, outer_reference, outer_raw = _runtime_bound_root(
        legacy_reference, context["runtime_reference"], symmetry=True)
    state, state_reference, state_raw = _receipt_state(
        outer_reference, [{
            "role": "symmetry_braided",
            "receipt": execution["receipt_reference"],
            "outcome": execution["receipt"]["body"]["outcome"],
            "parent_receipt_ids": execution["receipt"]["body"][
                "parent_receipt_ids"],
        }])
    _assembly, assembly_reference, assembly_raw = _receipt_assembly(
        outer_reference, state, state_reference)

    merged = {}
    _put_all(merged, archive["assignments"].values())
    _put_all(merged, execution["assignments"].values())
    CR1._put_assignment(merged, legacy_reference, legacy_raw)
    _put_all(merged, context["runtime_assignments"])
    CR1._put_assignment(merged, outer_reference, outer_raw)
    CR1._put_assignment(merged, state_reference, state_raw)
    CR1._put_assignment(merged, assembly_reference, assembly_raw)
    assignments = tuple(merged[key] for key in sorted(merged))
    resolved, _canonical_assignments = CLOSURE.build_and_resolve_closure(
        [assembly_reference], assignments, context["profile_registry"])
    _outer_doc, replay_legacy_reference, _runtime_document = (
        _validate_runtime_projection(
            resolved, outer_reference, symmetry=True))
    if replay_legacy_reference != legacy_reference:
        raise CR1RuntimeAdapterRejected("runtime-bound legacy root changed")
    _state, _assembly_doc = _validate_state_assembly_projection(
        resolved, assembly_reference, state_reference, outer_reference,
        symmetry=True)
    _legacy_doc, receipt = CR1._validate_resolved_symmetry(
        resolved, legacy_reference)
    receipt_raw = CI.canonical_bytes(receipt)
    if receipt_raw != execution["receipt_raw"]:
        raise CR1RuntimeAdapterRejected(
            "runtime-bound CR-1 changed the symmetry receipt")
    return RuntimeBoundSymmetryReceipt(
        resolved, outer_reference, legacy_reference, state_reference,
        assembly_reference, receipt_raw,
        context["component_binding"])
