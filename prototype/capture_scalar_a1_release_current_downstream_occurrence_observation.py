"""Run the current direct scalar/A1 vertical and capture its terminal graph.

Unlike the frozen predecessor capture, this entrypoint calls the current
broad-predecessor-free direct vertical without monkey-patching a historical
test.  Its optional durable archive contains every exact artifact payload and
is the handoff boundary for a separate independent replay process.
"""

import argparse
import os
import tempfile

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import scalar_a1_release_current_downstream_occurrence_observation \
    as OBSERVATION


DEFAULT_OUTPUT = OBSERVATION.DEFAULT_OBSERVATION


class ScalarA1ReleaseCurrentDownstreamCaptureRejected(ValueError):
    """The current direct vertical did not produce its selected boundary."""


def _write_current(path, raw):
    directory = os.path.dirname(os.path.abspath(path))
    descriptor, temporary = tempfile.mkstemp(
        prefix=".scalar-a1-current-downstream-", suffix=".tmp",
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


def _selected_terminal(vertical_result):
    try:
        origin = vertical_result["origin_support"]
        built = origin["built"]
        resolved = built["resolved"]
        fresh = built["fresh_resolved"]
        independent_replays = origin["independent_replays"]
    except (KeyError, TypeError) as exc:
        raise ScalarA1ReleaseCurrentDownstreamCaptureRejected(
            "direct vertical omitted its terminal origin-support result") \
            from exc
    if (
            len(independent_replays) != 4 or
            resolved.manifest != fresh.manifest or
            resolved.artifact_ids != fresh.artifact_ids or
            any(vertical_result[field] is not False for field in (
                "scientific_authority", "release_authority",
                "writer_authority", "product_authority")) or
            vertical_result["fresh_release_replay_complete"] is not False):
        raise ScalarA1ReleaseCurrentDownstreamCaptureRejected(
            "direct vertical changed its current candidate boundary")
    OBSERVATION.validate_observation(resolved.manifest)
    return resolved, independent_replays


def _open_archive_session():
    # Registry compilation belongs to an actual archive operation, not module
    # import or a cheap capture-boundary control.
    import scalar_a1_release_direct_profile_subregistries as PROFILES

    registry = PROFILES.compile_direct_origin_support_profile_registry_candidate()
    return ARCHIVE.open_archive_session(registry)


def _archive_terminal(resolved, archive_directory):
    """Persist one closure without adding a fourth full closure replay.

    ``DurableClosureArchiveSession.archive`` already fresh-resolves the input,
    resolves the persisted objects before root publication, and loads the
    published root once more before returning.  Repeating ``session.load`` in
    this caller checked no additional boundary and multiplied the complete
    88-profile validation cost.
    """
    session = _open_archive_session()
    result = session.archive(resolved, archive_directory)
    if (
            result["manifest_id"] != resolved.manifest_id or
            result["artifact_count"] != len(resolved.artifact_ids) or
            result["root_count"] != len(resolved.root_ids) or
            result["physical_closure_replayed"] is not True or
            result["archive_persistence_authority"] is not True or
            result["category_algebra_recomputed"] is not False or
            any(result[field] is not False for field in (
                "scientific_authority", "admission_authority",
                "product_writer_authority", "product_authority"))):
        raise ScalarA1ReleaseCurrentDownstreamCaptureRejected(
            "durable current terminal archive changed its exact closure")
    return result


def main(path=DEFAULT_OUTPUT, *, archive_directory=None):
    # Keep the multi-hour vertical out of import-only/archive-boundary tests.
    # Importing it here changes no scientific dependency of an actual capture.
    import scalar_a1_release_direct_validation_vertical_candidate as VERTICAL

    vertical_result = VERTICAL.main()
    resolved, independent_replays = _selected_terminal(vertical_result)

    archive_result = None
    if archive_directory is not None:
        archive_result = _archive_terminal(resolved, archive_directory)

    canonical = CI.canonical_bytes(resolved.manifest)
    _write_current(path, canonical)
    facts = OBSERVATION.validate_observation(resolved.manifest)
    print(
        "capture_scalar_a1_release_current_downstream_occurrence_"
        "observation: " + facts["manifest_id"] + " artifacts=" +
        str(facts["artifact_count"]) + " occurrences=" +
        str(facts["dependency_occurrence_count"]) +
        " independent_origin_projections=" +
        str(len(independent_replays)),
        flush=True)
    if archive_result is not None:
        print(
            "capture_scalar_a1_release_current_downstream_occurrence_"
            "observation: durable archive " +
            archive_result["root_publication"] + " objects=" +
            str(archive_result["artifact_count"]),
            flush=True)
    return {
        "document": resolved.manifest,
        "resolved": resolved,
        "independent_origin_replays": independent_replays,
        "archive_result": archive_result,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=(
            "run the current direct scalar/A1 vertical and capture its exact "
            "terminal occurrence graph"))
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    parser.add_argument("--archive-directory")
    arguments = parser.parse_args()
    main(arguments.output, archive_directory=arguments.archive_directory)
