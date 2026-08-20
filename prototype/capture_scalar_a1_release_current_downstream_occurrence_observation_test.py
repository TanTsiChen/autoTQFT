"""Focused controls for the current-terminal durable capture boundary."""

import copy

import capture_scalar_a1_release_current_downstream_occurrence_observation \
    as CAPTURE


class _Resolved:
    manifest_id = "closed-artifact-closure-manifest-sha256-" + "0" * 64
    artifact_ids = ("artifact-a", "artifact-b")
    root_ids = ("terminal-root",)


class _Session:
    def __init__(self, result):
        self.result = result
        self.archive_calls = 0

    def archive(self, resolved, archive_directory):
        assert resolved is _RESOLVED
        assert archive_directory == "archive-exact"
        self.archive_calls += 1
        return copy.deepcopy(self.result)

    def load(self, *_args, **_kwargs):
        raise AssertionError(
            "capture added a redundant fourth complete closure replay")


_RESOLVED = _Resolved()


def _result():
    return {
        "schema": CAPTURE.ARCHIVE.RESULT_SCHEMA,
        "manifest_id": _RESOLVED.manifest_id,
        "artifact_count": len(_RESOLVED.artifact_ids),
        "root_count": len(_RESOLVED.root_ids),
        "objects_published": len(_RESOLVED.artifact_ids),
        "objects_idempotent": 0,
        "root_publication": "PUBLISHED",
        "physical_closure_replayed": True,
        "category_algebra_recomputed": False,
        "archive_persistence_authority": True,
        "scientific_authority": False,
        "admission_authority": False,
        "product_writer_authority": False,
        "product_authority": False,
    }


def _rejects(action, label):
    try:
        action()
    except CAPTURE.ScalarA1ReleaseCurrentDownstreamCaptureRejected:
        return
    raise AssertionError("invalid durable capture accepted: " + label)


def main():
    original_open = CAPTURE._open_archive_session
    sessions = []

    def open_session():
        session = _Session(_result())
        sessions.append(session)
        return session

    CAPTURE._open_archive_session = open_session
    try:
        result = CAPTURE._archive_terminal(_RESOLVED, "archive-exact")
        assert result == _result()
        assert sessions[-1].archive_calls == 1

        for field, value in (
                ("manifest_id", "another-manifest"),
                ("artifact_count", 1),
                ("root_count", 2),
                ("physical_closure_replayed", False),
                ("category_algebra_recomputed", True),
                ("scientific_authority", True)):
            changed = _result()
            changed[field] = value
            CAPTURE._open_archive_session = (
                lambda candidate=changed: _Session(candidate))
            _rejects(
                lambda: CAPTURE._archive_terminal(
                    _RESOLVED, "archive-exact"),
                "changed " + field)
    finally:
        CAPTURE._open_archive_session = original_open

    print(
        "capture_scalar_a1_release_current_downstream_occurrence_"
        "observation_test: the archive's three physical-boundary replays "
        "remain mandatory, exact result binding passes, and a redundant "
        "fourth full closure load is absent")


if __name__ == "__main__":
    main()
