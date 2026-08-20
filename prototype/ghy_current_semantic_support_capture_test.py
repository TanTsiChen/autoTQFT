"""Focused adversarial controls for the current GHY support capture."""

import copy
import json
import os
import tempfile

import jsonschema

import ghy_current_semantic_support_capture as CAPTURE


BASE = "https://www.math.ksu.edu/~gerald/voas/"


def _resources(changed=False):
    bodies = {
        "bugs.txt": b"known bugs\n",
        "correct.txt": (
            b"Some algebraic number entries are given in decimal "
            b"approximation.\nNot all listed digits may be correct.\n"),
        "index.html": b"<html>home</html>\n",
        "mtc/glossary.txt": b"%id identifiers\n",
        "mtc/isomorphisms.txt": b"a, b\n",
        "mtc/total-mtc.html": b'<a href="a.html">a</a>\n',
        "status.txt": b"status\n",
    }
    if changed:
        bodies["status.txt"] = b"changed status\n"
    return {
        BASE + relative: (200, BASE + relative, raw)
        for relative, raw in bodies.items()
    }


def _fetch(table):
    def fetch(url, **_kwargs):
        return table[url]
    return fetch


def _clock():
    values = iter(("2026-08-17T01:00:00Z", "2026-08-17T01:00:01Z"))
    return lambda: next(values)


def _write_capture(root, document):
    with open(os.path.join(root, CAPTURE.CAPTURE_FILENAME), "w") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _must_fail(
        action, errors=(ValueError, RuntimeError,
                        jsonschema.ValidationError)):
    try:
        action()
    except errors:
        return
    raise AssertionError("invalid current GHY semantic-support state accepted")


def main():
    with tempfile.TemporaryDirectory() as parent:
        root = os.path.join(parent, "support")
        document = CAPTURE.capture(
            root, fetcher=_fetch(_resources()), clock=_clock(),
            transport_parallelism=3)
        assert CAPTURE.validate_capture(root) == document
        replayed, by_role = CAPTURE.response_bytes_by_role(root)
        assert replayed == document
        assert set(by_role) == {
            "known_bugs", "correctness_notice", "database_homepage",
            "mtc_glossary", "known_mtc_isomorphisms", "complete_mtc_list",
            "database_status",
        }
        assert document["body"]["enumeration"] == {
            "response_count": 7,
            "http_status_counts": {"200": 7},
            "every_resource_captured": True,
            "every_response_body_bound": True,
            "deduplicated_before_accounting": False,
        }
        assert document["body"]["historical_enrichment_permitted"] is False
        assert CAPTURE.reauthenticate_online(
            root, fetcher=_fetch(_resources()), transport_parallelism=2)
        assert not CAPTURE.reauthenticate_online(
            root, fetcher=_fetch(_resources(changed=True)),
            transport_parallelism=2)

        attempts = {}
        stable = _resources()

        def flaky(url, **_kwargs):
            attempts[url] = attempts.get(url, 0) + 1
            if url.endswith("status.txt") and attempts[url] == 1:
                raise CAPTURE.CurrentSemanticSupportTransportError(
                    "synthetic timeout")
            return stable[url]

        retry_root = os.path.join(parent, "retry")
        CAPTURE.capture(
            retry_root, fetcher=flaky, clock=_clock(),
            max_attempts_per_request=2)
        assert attempts[BASE + "status.txt"] == 2

        def exhausted(_url, **_kwargs):
            raise CAPTURE.CurrentSemanticSupportTransportError(
                "synthetic permanent timeout")

        exhausted_root = os.path.join(parent, "exhausted")
        _must_fail(lambda: CAPTURE.capture(
            exhausted_root, fetcher=exhausted, clock=_clock(),
            max_attempts_per_request=2))
        assert not os.path.exists(exhausted_root)
        pinned_before_failed_reauthentication = CAPTURE.validate_capture(root)
        _must_fail(lambda: CAPTURE.reauthenticate_online(
            root, fetcher=exhausted, max_attempts_per_request=2))
        assert CAPTURE.validate_capture(root) == (
            pinned_before_failed_reauthentication)

        changed = copy.deepcopy(document)
        changed["body"]["responses"].pop()
        changed["capture_id"] = CAPTURE._capture_id(changed["body"])
        _write_capture(root, changed)
        _must_fail(lambda: CAPTURE.validate_capture(root))
        _write_capture(root, document)

        response_path = os.path.join(
            root, document["body"]["responses"][0]["body"]["file"])
        original = open(response_path, "rb").read()
        with open(response_path, "ab") as handle:
            handle.write(b"changed")
        _must_fail(lambda: CAPTURE.validate_capture(root))
        with open(response_path, "wb") as handle:
            handle.write(original)

        _must_fail(lambda: CAPTURE.capture(
            root, fetcher=_fetch(_resources()), clock=_clock()))

        unavailable = _resources()
        unavailable[BASE + "correct.txt"] = (
            404, BASE + "correct.txt", b"not found\n")
        failed_root = os.path.join(parent, "unavailable")
        _must_fail(lambda: CAPTURE.capture(
            failed_root, fetcher=_fetch(unavailable), clock=_clock()))
        assert not os.path.exists(failed_root)

        redirected = _resources()
        redirected[BASE + "status.txt"] = (
            200, BASE + "other.txt", b"status\n")
        failed_root = os.path.join(parent, "redirected")
        _must_fail(lambda: CAPTURE.capture(
            failed_root, fetcher=_fetch(redirected), clock=_clock()))
        assert not os.path.exists(failed_root)

    print(
        "ghy_current_semantic_support_capture_test=PASS exact seven-page "
        "capture, byte/status/time binding, no-overwrite, online-drift "
        "detection, and operational-only retry/timeout/parallelism with "
        "fail-closed capture and non-mutating failed reauthentication")


if __name__ == "__main__":
    main()
