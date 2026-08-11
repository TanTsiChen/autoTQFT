"""Generate the exact no-authority scalar/A1 callback-definition binding."""

import hashlib
import os
import tempfile

import canonical_identity as CI
import scalar_a1_release_profile_callback_binding as BINDING
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT
import solver_verifier_category_v2_release_origin_support_profile_registry as SOURCE


def _callback_row(schema, role, function, source_rows):
    return BINDING.callback_definition_row(
        schema, role, function, source_rows)


def expected_document():
    profile_document, profile_raw = SNAPSHOT.load_registry()
    compiled = (
        SOURCE.compile_category_v2_release_origin_support_profile_registry_candidate())
    if compiled.document != profile_document:
        raise ValueError("callback compiler differs from the exact snapshot")
    callbacks = []
    source_rows = {}
    for schema, profile in sorted(compiled._profiles.items()):
        callbacks.append(_callback_row(
            schema, "validator", profile.validator, source_rows))
        callbacks.append(_callback_row(
            schema, "dependency_extractor",
            profile.dependency_extractor, source_rows))
    callbacks.sort(key=lambda row: (
        row["artifact_schema"], row["callback_role"]))
    body = {
        "activation": "release-candidate",
        "authority": BINDING.AUTHORITY,
        "profile_registry_snapshot": {
            "registry_id": SNAPSHOT.REGISTRY_ID,
            "semantic_sha256": SNAPSHOT.snapshot_sha256(),
            "exact_file_sha256": hashlib.sha256(profile_raw).hexdigest(),
            "profile_count": SNAPSHOT.PROFILE_COUNT,
        },
        "callbacks": callbacks,
        "callback_definition_sources": [
            source_rows[path] for path in sorted(source_rows)],
        "profile_coverage_complete": True,
        "all_callbacks_repo_local_exact_source_bound": True,
        "callback_execution_independently_replayed": False,
        "execution_influence_closure_complete": False,
        "non_python_dependency_closure_complete": False,
        "instance_occurrence_closure_complete": False,
        "activation_blockers": [
            "independent_callback_execution_replay",
            "complete_execution_influence_and_dynamic_import_resolution",
            "complete_non_python_dependency_closure",
            "complete_instance_artifact_and_typed_occurrence_closure",
            "direct_common_engine_runtime_and_successor_adapters",
            "portable_package_trust_and_fresh_released_replay",
        ],
        **{field: False for field in BINDING._FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": BINDING.SCHEMA,
        "binding_version": BINDING.BINDING_VERSION,
        "binding_id": BINDING._binding_id(body),
        "body": body,
    }
    BINDING.validate_document(document)
    return document


def main():
    raw = CI.canonical_bytes(expected_document())
    directory = os.path.dirname(BINDING.DEFAULT_BINDING)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-release-profile-callback-binding-",
        suffix=".tmp", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.write(b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, BINDING.DEFAULT_BINDING)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
