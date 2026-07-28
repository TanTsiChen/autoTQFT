"""Adversarial controls for the GHY online source-capture contract."""

import copy
import json
import os
import tempfile

import ghy_online_capture as CAPTURE


BASE = "https://www.math.ksu.edu/~gerald/voas/mtc/"


def _listing(*locators):
    links = "".join(
        '<a href="%s.html">%s</a>' % (locator, locator)
        for locator in locators)
    return (
        '<html><a href="https://example.invalid/outside.html">outside</a>'
        '<a href="#section">anchor</a>%s</html>\n' % links).encode("utf-8")


def _responses(changed_alpha=False):
    base = BASE
    result = {}
    listing_members = {
        "index.html": ("alpha", "missing"),
        "mtc-bycc.html": ("alpha",),
        "mtc-bydisc.html": ("missing",),
        "mtc-bylevel.html": ("alpha", "missing"),
        "mtc-byrank.html": ("alpha", "missing"),
    }
    for name, members in listing_members.items():
        result[base + name] = (200, base + name, _listing(*members))
    result[base + "glossary.txt"] = (
        200, base + "glossary.txt", b"synthetic glossary\n")
    for suffix in (".html", ".m", ".std"):
        alpha = base + "alpha" + suffix
        raw = ("alpha%s\n" % suffix).encode("ascii")
        if changed_alpha and suffix == ".std":
            raw = b"changed\n"
        result[alpha] = (200, alpha, raw)
        missing = base + "missing" + suffix
        result[missing] = (404, missing, b"not found\n")
    return result


def _fetcher(table):
    def fetch(url, **_kwargs):
        return table[url]
    return fetch


def _clock():
    values = iter(("2026-07-28T12:00:00Z", "2026-07-28T12:00:01Z"))
    return lambda: next(values)


def _write_capture(root, document):
    with open(os.path.join(root, CAPTURE.CAPTURE_FILENAME), "w") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _must_fail(action, errors=(ValueError, RuntimeError)):
    try:
        action()
    except errors:
        return
    raise AssertionError("invalid GHY source capture was accepted")


def main():
    with tempfile.TemporaryDirectory() as parent:
        root = os.path.join(parent, "capture")
        document = CAPTURE.capture(
            root, fetcher=_fetcher(_responses()), clock=_clock(),
            transport_parallelism=2)
        replayed = CAPTURE.validate_capture(root)
        assert replayed == document
        assert document["body"]["enumeration"] == {
            "listing_count": 5,
            "source_record_count": 2,
            "response_count": 12,
            "auxiliary_response_count": 1,
            "endpoint_response_count": 6,
            "http_status_counts": {"200": 9, "404": 3},
            "every_listing_captured": True,
            "every_listed_record_retained": True,
            "every_configured_endpoint_captured": True,
            "deduplicated_before_accounting": False,
        }
        assert CAPTURE.reauthenticate_online(
            root, fetcher=_fetcher(_responses()), transport_parallelism=2)
        assert not CAPTURE.reauthenticate_online(
            root, fetcher=_fetcher(_responses(changed_alpha=True)),
            transport_parallelism=2)

        attempts = {}
        stable = _responses()

        def flaky(url, **_kwargs):
            attempts[url] = attempts.get(url, 0) + 1
            if url.endswith("alpha.std") and attempts[url] == 1:
                raise CAPTURE.CaptureTransportError("synthetic timeout")
            return stable[url]

        flaky_root = os.path.join(parent, "flaky")
        CAPTURE.capture(
            flaky_root, fetcher=flaky, clock=_clock(),
            transport_parallelism=2, max_attempts_per_request=2)
        assert attempts[BASE + "alpha.std"] == 2

        changed = copy.deepcopy(document)
        changed["body"]["listings"][0]["listed_record_locators"].pop()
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
            root, fetcher=_fetcher(_responses()), clock=_clock()))

        unavailable_listing = _responses()
        base = "https://www.math.ksu.edu/~gerald/voas/mtc/"
        unavailable_listing[base + "index.html"] = (
            404, base + "index.html", b"not found")
        failed_root = os.path.join(parent, "failed-listing")
        _must_fail(lambda: CAPTURE.capture(
            failed_root, fetcher=_fetcher(unavailable_listing),
            clock=_clock(), transport_parallelism=2))
        assert not os.path.exists(failed_root)

        redirected = _responses()
        redirected[base + "alpha.std"] = (
            200, base + "other.std", b"alpha.std\n")
        failed_root = os.path.join(parent, "failed-redirect")
        _must_fail(lambda: CAPTURE.capture(
            failed_root, fetcher=_fetcher(redirected),
            clock=_clock(), transport_parallelism=2))
        assert not os.path.exists(failed_root)

    print(
        "ghy_online_capture_test=PASS listing-universe exhaustion, complete "
        "endpoint accounting, retained 404s, exact body replay, online "
        "reauthentication, and fail-closed transport controls")


if __name__ == "__main__":
    main()
