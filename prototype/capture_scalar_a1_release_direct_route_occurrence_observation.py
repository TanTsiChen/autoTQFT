"""Capture the real direct-route scalar/A1 instance-occurrence graph.

This is an evidence-only execution harness around the complete integrated
scalar/A1 vertical.  The historical test already constructs both the
Runtime-v11 route output and the ADR-0043 direct-Runtime output and proves the
two scientific transformations equal modulo their deliberately different
implementation roots.  The historical test then continues downstream with
the Runtime-v11 branch.  This harness changes only that test-time branch
selection: after the existing differential passes, it closes and returns the
already constructed direct-Runtime route output to the unchanged
qualification and origin-support stages.

At normal completion exactly one canonical closure manifest is written.  It
records the actual 85-profile artifact and typed-occurrence graph, including
the direct route roots and the still-historical Runtime-v12 qualification
root.  It does not persist artifact bytes, reinterpret the conservative
repository-byte envelope as occurrences, claim independent reconstruction,
or grant scientific or release authority.  A later direct qualification
Runtime and downstream adapters must produce an additive successor manifest.
"""

import os
import tempfile

import atlas_fr_receipt_backed_subject_test as VERTICAL
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_scalar_a1_direct_adapter \
    as DIRECT_ROUTE


_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUTPUT = os.path.join(
    _HERE,
    "scalar_a1_release_direct_route_occurrence_observation_v1_candidate.json")


class DirectRouteOccurrenceObservationRejected(ValueError):
    """The direct-route observation did not reach its exact terminal root."""


def _write_once(path, raw):
    directory = os.path.dirname(os.path.abspath(path))
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-direct-occurrence-", suffix=".tmp",
        dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def _assert_direct_route_occurrences(resolved, direct_roots):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise DirectRouteOccurrenceObservationRejected(
            "terminal observation is not a resolved exact-byte closure")
    manifest = resolved.manifest
    CLOSURE.validate_closure_manifest(manifest)
    body = manifest["body"]
    if body["scientific_authority"] is not False:
        raise DirectRouteOccurrenceObservationRejected(
            "observed closure acquired scientific authority")
    if body["profile_registry"]["artifact_id"] != (
            VERTICAL.CATEGORY_RELEASE_ORIGIN_SUPPORT_PROFILES.
            COMBINED_PROFILE_REGISTRY_ID):
        raise DirectRouteOccurrenceObservationRejected(
            "observation did not terminate under the exact 85-profile root")

    schemas = {
        row["artifact_id"]: row["artifact_schema"]
        for row in body["artifact_index"]}
    direct_ids = {
        role: direct_roots[role][0]["artifact_id"]
        for role in (
            "component_registry_root", "identity_registry_root",
            "runtime_contract_root")}
    if any(artifact_id not in schemas for artifact_id in direct_ids.values()):
        raise DirectRouteOccurrenceObservationRejected(
            "a direct route root is absent from the terminal closure")

    route_references = tuple(
        row for row in body["artifact_index"]
        if row["artifact_schema"] == RELEASE.ROUTE_SCHEMA)
    route_documents = []
    for reference in route_references:
        raw = resolved.artifact_bytes(reference["artifact_id"])
        document = RELEASE.loads_route_manifest(raw)
        if RELEASE.route_manifest_reference(document) != reference:
            raise DirectRouteOccurrenceObservationRejected(
                "a route manifest reference differs from its exact bytes")
        route_documents.append(document)
    if (
            len(route_documents) != 4 or
            {(document["canonical_identity"]["payload"]["route"],
              document["canonical_identity"]["payload"]["category_level"])
             for document in route_documents} != {
                (RELEASE.SCALAR_ROUTE, "F"),
                (RELEASE.SCALAR_ROUTE, "R"),
                (RELEASE.A1_ROUTE, "F"),
                (RELEASE.A1_ROUTE, "R"),
            }):
        raise DirectRouteOccurrenceObservationRejected(
            "terminal closure lacks the four exact scalar/A1 F/R routes")
    for document in route_documents:
        bindings = {
            row["role"]: row["artifact"]
            for row in document["canonical_identity"]["payload"][
                "role_bindings"]}
        for role, artifact_id in direct_ids.items():
            if bindings.get(role, {}).get("artifact_id") != artifact_id:
                raise DirectRouteOccurrenceObservationRejected(
                    "route manifest does not bind the direct root: " + role)

    route_edges = {
        (edge["dependent_artifact_id"], edge["occurrence"],
         edge["dependency_artifact_id"])
        for edge in body["dependency_occurrences"]
        if (
            schemas.get(edge["dependent_artifact_id"]) ==
                RELEASE.ROUTE_SCHEMA and
            edge["role"] == "route_role_artifact")}
    for role, artifact_id in direct_ids.items():
        matching = {
            (dependent_id, occurrence)
            for dependent_id, occurrence, dependency_id in route_edges
            if dependency_id == artifact_id and
            occurrence.endswith("-" + role)}
        if len(matching) != 4:
            raise DirectRouteOccurrenceObservationRejected(
                "typed route occurrences do not bind the direct root four "
                "times: " + role)

    qualification_runtime_ids = {
        row["artifact_id"] for row in body["artifact_index"]
        if row["artifact_schema"] ==
        VERTICAL.CATEGORY_RELEASE_QUALIFICATION.QUALIFICATION_RUNTIME_SCHEMA}
    if len(qualification_runtime_ids) != 1:
        raise DirectRouteOccurrenceObservationRejected(
            "observation does not contain exactly one qualification Runtime")


def main(path=DEFAULT_OUTPUT):
    VERTICAL._load_historical_category_release_dependencies()
    captured_direct_outputs = []
    direct_roots = {}
    captured_origin_support = []

    original_direct_adapt = DIRECT_ROUTE.adapt_membership_chain
    original_release_adapt = VERTICAL._adapt_category_release_basis
    original_origin_assemble = (
        VERTICAL.CATEGORY_RELEASE_ORIGIN_SUPPORT_ADAPTER.
        assemble_partition_origin_support_candidate)

    def capture_direct_adapt(*args, **kwargs):
        adapted = original_direct_adapt(*args, **kwargs)
        capability = kwargs.get("runtime_capability")
        roots = DIRECT_ROUTE._root_assignments(capability)
        if direct_roots and roots != direct_roots:
            raise DirectRouteOccurrenceObservationRejected(
                "the two real routes received different direct roots")
        direct_roots.update(roots)
        captured_direct_outputs.append(adapted)
        return adapted

    def select_direct_release_branch(
            category_membership, independent_c7, independent_registry,
            release_registry, release_runtime_capability,
            direct_release_runtime_capability, route_label):
        before = len(captured_direct_outputs)
        original_release_adapt(
            category_membership, independent_c7, independent_registry,
            release_registry, release_runtime_capability,
            direct_release_runtime_capability, route_label)
        if len(captured_direct_outputs) != before + 1:
            raise DirectRouteOccurrenceObservationRejected(
                "route differential did not construct exactly one direct output")
        adapted = captured_direct_outputs[-1]
        controls = VERTICAL._category_v2_algebra_controls()
        originals = [
            (owner, name, getattr(owner, name)) for owner, name in controls]

        def forbidden_algebra(*_args, **_kwargs):
            raise AssertionError(
                "direct-route occurrence closure reran category algebra")

        try:
            for owner, name, _original in originals:
                setattr(owner, name, forbidden_algebra)
            resolved, assignments = VERTICAL._resolve_category_release_basis(
                adapted, independent_c7, independent_registry,
                release_registry)
        finally:
            for owner, name, original in originals:
                setattr(owner, name, original)
        adapted = dict(adapted)
        adapted["resolved"] = resolved
        adapted["assignments"] = assignments
        return adapted

    def capture_origin_support(*args, **kwargs):
        built = original_origin_assemble(*args, **kwargs)
        captured_origin_support.append(built)
        return built

    DIRECT_ROUTE.adapt_membership_chain = capture_direct_adapt
    VERTICAL._adapt_category_release_basis = select_direct_release_branch
    (VERTICAL.CATEGORY_RELEASE_ORIGIN_SUPPORT_ADAPTER.
     assemble_partition_origin_support_candidate) = capture_origin_support
    try:
        VERTICAL.main()
    finally:
        DIRECT_ROUTE.adapt_membership_chain = original_direct_adapt
        VERTICAL._adapt_category_release_basis = original_release_adapt
        (VERTICAL.CATEGORY_RELEASE_ORIGIN_SUPPORT_ADAPTER.
         assemble_partition_origin_support_candidate) = original_origin_assemble

    if len(captured_direct_outputs) != 2:
        raise DirectRouteOccurrenceObservationRejected(
            "the complete vertical did not retain both direct route outputs")
    if len(captured_origin_support) != 1:
        raise DirectRouteOccurrenceObservationRejected(
            "the complete vertical did not produce one terminal support root")
    resolved = captured_origin_support[0]["resolved"]
    manifest = resolved.manifest
    _assert_direct_route_occurrences(resolved, direct_roots)
    raw = CI.canonical_bytes(manifest)
    _write_once(path, raw)
    print(
        "capture_scalar_a1_release_direct_route_occurrence_observation: "
        + manifest["manifest_id"] + " artifacts="
        + str(manifest["body"]["artifact_count"]) + " occurrences="
        + str(manifest["body"]["dependency_occurrence_count"]),
        flush=True)
    return resolved


if __name__ == "__main__":
    main()
