"""Versioned, lossless capture of the official GHY online listing universe.

The old local mirror is not the universe definition: the five official listing
pages are.  This module captures those pages first, retains every distinct
record link they assert, and then captures the configured ``.html``, ``.m``,
and ``.std`` response for every listed record.  HTTP 404 is retained as an
exact response state rather than being dropped.  Network, TLS, timeout, parse,
redirect, and unexpected-status failures abort the capture and establish no
scientific conclusion.

The resulting directory is an external-source artifact and must not be
vendored without a redistribution review.  Its manifest and response hashes
prove what bytes were captured and that the declared finite web query was
exhausted; they do not prove the external source mathematically correct and
grant no product, equivalence, novelty, or writer authority.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
import hashlib
import json
import os
import re
import shutil
import tempfile
import urllib.error
import urllib.parse
import urllib.request

import jsonschema

import theory_candidate as CANDIDATE


SCHEMA = "ghy-online-capture@v1"
AUTHORITY = (
    "exact_response_capture_no_source_correctness_no_product_no_verdict_"
    "authority")
QUERY_SCHEMA = "ghy-online-query-manifest@v1"
CAPTURE_FILENAME = "capture.json"
USER_AGENT = "autoTQFT-GHY-source-capture/1"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
QUERY_MANIFEST_PATH = os.path.join(
    REPO, "sources", "ghy_online_query_manifest_v1.json")
QUERY_MANIFEST_REPO_PATH = "sources/ghy_online_query_manifest_v1.json"
QUERY_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_online_query_manifest_v1.schema.json")
CAPTURE_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_online_capture_v1.schema.json")

_RECORD_LOCATOR = re.compile(r"^[A-Za-z0-9._^+\-]+$")


class CaptureTransportError(RuntimeError):
    """The online observation did not terminate under the query contract."""


class _Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "a":
            return
        href = dict(attrs).get("href")
        if href is not None:
            self.hrefs.append(href)


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _schema(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _load_json_bytes(raw, label):
    return CANDIDATE._load_json_bytes(raw, label, allow_float=False)


def load_query_manifest(path=QUERY_MANIFEST_PATH):
    raw = open(path, "rb").read()
    document = _load_json_bytes(raw, "GHY online query manifest")
    jsonschema.Draft202012Validator(
        _schema(QUERY_SCHEMA_PATH)).validate(document)
    return document, raw


def _capture_id(body):
    return "ghy-online-capture-sha256:" + _sha256(
        b"autoTQFT\0ghy-online-capture@v1\0" + _canonical_bytes(body))


def _request_id(relative_url):
    return "ghy-request-sha256:" + _sha256(
        b"autoTQFT\0ghy-online-request@v1\0" +
        relative_url.encode("utf-8"))


def _response_relative_path(request_id):
    return "responses/%s.body" % request_id.split(":", 1)[1]


def _portable_relative(path, label):
    if not isinstance(path, str) or not path or "\0" in path:
        raise ValueError("%s is not a nonempty portable path" % label)
    if "\\" in path or path.startswith("/"):
        raise ValueError("%s is not a portable relative path" % label)
    normalized = os.path.normpath(path).replace(os.sep, "/")
    if normalized != path or path in {".", ".."} or path.startswith("../"):
        raise ValueError("%s is not normalized" % label)
    return path


def extract_record_locators(raw, query_manifest):
    """Reconstruct the exact membership links asserted by one listing body."""
    text = raw.decode("utf-8", errors="strict")
    parser = _Links()
    parser.feed(text)
    listings = set(query_manifest["listing_relative_paths"])
    locators = set()
    for href in parser.hrefs:
        split = urllib.parse.urlsplit(href)
        if (
                split.scheme or split.netloc or split.query or split.fragment or
                "/" in split.path or not split.path.endswith(".html") or
                split.path in listings):
            continue
        locator = split.path[:-len(".html")]
        if not _RECORD_LOCATOR.fullmatch(locator):
            raise ValueError(
                "GHY listing contains an unsupported record locator")
        locators.add(locator)
    return sorted(locators)


def _utc_now():
    return datetime.now(timezone.utc).replace(
        microsecond=0).isoformat().replace("+00:00", "Z")


def _default_fetch(requested_url, *, timeout_seconds):
    request = urllib.request.Request(
        requested_url, headers={"User-Agent": USER_AGENT}, method="GET")
    try:
        with urllib.request.urlopen(
                request, timeout=timeout_seconds) as response:
            status = response.status
            effective_url = response.geturl()
            raw = response.read()
    except urllib.error.HTTPError as exc:
        status = exc.code
        effective_url = exc.geturl()
        raw = exc.read()
    except (OSError, urllib.error.URLError) as exc:
        raise CaptureTransportError(
            "GHY online request did not terminate") from exc
    return status, effective_url, raw


def _fetch_response(
        meta, query_manifest, fetcher, timeout_seconds,
        max_attempts_per_request=1):
    requested_url = urllib.parse.urljoin(
        query_manifest["base_url"], meta["relative_url"])
    transport_error = None
    for _attempt in range(max_attempts_per_request):
        try:
            try:
                status, effective_url, raw = fetcher(
                    requested_url, timeout_seconds=timeout_seconds)
            except TypeError:
                # Synthetic fetchers may intentionally expose the smaller
                # one-argument protocol.  The released path always receives
                # the explicit operational timeout.
                status, effective_url, raw = fetcher(requested_url)
        except CaptureTransportError as exc:
            transport_error = exc
            continue
        break
    else:
        raise CaptureTransportError(
            "GHY online request exhausted its operational attempts") from (
                transport_error)
    if status not in query_manifest["terminal_http_statuses"]:
        raise CaptureTransportError(
            "GHY online request returned a nonterminal HTTP status")
    if effective_url != requested_url:
        raise CaptureTransportError(
            "GHY online request redirected outside its exact URL identity")
    if not isinstance(raw, bytes):
        raise CaptureTransportError("GHY response body is not exact bytes")
    request_id = _request_id(meta["relative_url"])
    return {
        "request_id": request_id,
        "request_role": meta["request_role"],
        "relative_url": meta["relative_url"],
        "requested_url": requested_url,
        "effective_url": effective_url,
        "http_status": status,
        "listing_relative_path": meta.get("listing_relative_path"),
        "auxiliary_relative_path": meta.get("auxiliary_relative_path"),
        "source_locator": meta.get("source_locator"),
        "endpoint_suffix": meta.get("endpoint_suffix"),
        "body": {
            "file": _response_relative_path(request_id),
            "byte_length": len(raw),
            "sha256": _sha256(raw),
        },
        "_raw": raw,
    }


def _write_response(root, response):
    relative = response["body"]["file"]
    path = os.path.join(root, relative)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(response.pop("_raw"))


def _capture_requests(
        metas, *, root, query_manifest, fetcher, timeout_seconds,
        transport_parallelism, max_attempts_per_request):
    metas = sorted(metas, key=lambda value: value["relative_url"])

    def run(meta):
        return _fetch_response(
            meta, query_manifest, fetcher, timeout_seconds,
            max_attempts_per_request)

    with ThreadPoolExecutor(max_workers=transport_parallelism) as executor:
        responses = list(executor.map(run, metas))
    for response in responses:
        _write_response(root, response)
    return responses


def capture(
        output_root, *, query_manifest_path=QUERY_MANIFEST_PATH,
        transport_parallelism=4, request_timeout_seconds=60,
        max_attempts_per_request=3, fetcher=None, clock=None):
    """Capture the complete manifest-defined online universe exactly once.

    Parallelism and timeout are operational transport controls only.  Any miss
    aborts the artifact; neither can remove a listing, record, or endpoint from
    the scientific proposition.
    """
    if transport_parallelism < 1:
        raise ValueError("transport parallelism must be positive")
    if request_timeout_seconds <= 0:
        raise ValueError("request timeout must be positive")
    if max_attempts_per_request < 1:
        raise ValueError("maximum request attempts must be positive")
    output_root = os.path.abspath(output_root)
    if os.path.exists(output_root):
        raise ValueError("GHY capture output already exists")
    parent = os.path.dirname(output_root)
    os.makedirs(parent, exist_ok=True)
    query, query_raw = load_query_manifest(query_manifest_path)
    fetcher = _default_fetch if fetcher is None else fetcher
    clock = _utc_now if clock is None else clock
    started = clock()
    temporary = tempfile.mkdtemp(prefix=".ghy-online-capture.", dir=parent)
    try:
        listing_metas = [{
            "request_role": "listing",
            "relative_url": relative,
            "listing_relative_path": relative,
        } for relative in query["listing_relative_paths"]]
        auxiliary_metas = [{
            "request_role": "source_auxiliary",
            "relative_url": relative,
            "auxiliary_relative_path": relative,
        } for relative in query["auxiliary_relative_paths"]]
        initial_responses = _capture_requests(
            listing_metas + auxiliary_metas,
            root=temporary, query_manifest=query,
            fetcher=fetcher, timeout_seconds=request_timeout_seconds,
            transport_parallelism=transport_parallelism,
            max_attempts_per_request=max_attempts_per_request)
        listing_responses = [
            response for response in initial_responses
            if response["request_role"] == "listing"]
        auxiliary_responses = [
            response for response in initial_responses
            if response["request_role"] == "source_auxiliary"]
        listing_by_path = {
            response["listing_relative_path"]: response
            for response in listing_responses
        }
        for response in listing_responses:
            if response["http_status"] != 200:
                raise CaptureTransportError(
                    "GHY listing page was unavailable; universe is unresolved")
        for response in auxiliary_responses:
            if response["http_status"] != 200:
                raise CaptureTransportError(
                    "GHY auxiliary source page was unavailable")

        listings = []
        membership = {}
        for relative in query["listing_relative_paths"]:
            response = listing_by_path[relative]
            raw = open(
                os.path.join(temporary, response["body"]["file"]), "rb").read()
            locators = extract_record_locators(raw, query)
            listings.append({
                "relative_path": relative,
                "request_id": response["request_id"],
                "listed_record_locators": locators,
            })
            for locator in locators:
                membership.setdefault(locator, []).append(relative)

        endpoint_metas = []
        for locator in sorted(membership):
            for suffix in query["endpoint_suffixes"]:
                endpoint_metas.append({
                    "request_role": "record_endpoint",
                    "relative_url": locator + suffix,
                    "source_locator": locator,
                    "endpoint_suffix": suffix,
                })
        endpoint_responses = _capture_requests(
            endpoint_metas, root=temporary, query_manifest=query,
            fetcher=fetcher, timeout_seconds=request_timeout_seconds,
            transport_parallelism=transport_parallelism,
            max_attempts_per_request=max_attempts_per_request)
        endpoint_by_key = {
            (response["source_locator"], response["endpoint_suffix"]): response
            for response in endpoint_responses
        }
        records = [{
            "source_locator": locator,
            "listing_relative_paths": sorted(membership[locator]),
            "endpoint_request_ids": {
                suffix: endpoint_by_key[(locator, suffix)]["request_id"]
                for suffix in query["endpoint_suffixes"]
            },
        } for locator in sorted(membership)]

        responses = sorted(
            listing_responses + auxiliary_responses + endpoint_responses,
            key=lambda value: value["relative_url"])
        status_counts = {
            str(status): sum(
                response["http_status"] == status for response in responses)
            for status in query["terminal_http_statuses"]
        }
        completed = clock()
        body = {
            "authority": AUTHORITY,
            "artifact_layer": "external_source_capture",
            "source_id": "gannon_hoehn",
            "base_url": query["base_url"],
            "query_manifest": {
                "schema": query["schema"],
                "id": query["id"],
                "file": QUERY_MANIFEST_REPO_PATH,
                "byte_length": len(query_raw),
                "sha256": _sha256(query_raw),
            },
            "capture_interval": {
                "started_utc": started,
                "completed_utc": completed,
            },
            "transport": {
                "method": "GET",
                "tls": True,
                "redirect_policy": "effective_url_must_equal_requested_url",
                "user_agent": USER_AGENT,
                "terminal_http_statuses": query["terminal_http_statuses"],
                "transport_parallelism": transport_parallelism,
                "request_timeout_seconds": request_timeout_seconds,
                "max_attempts_per_request": max_attempts_per_request,
                "attempt_exhaustion_state": "CAPTURE_ABORTED_NO_ARTIFACT",
                "operational_failures_are_nonterminal": True,
            },
            "universe_definition_id": query["id"],
            "enumeration": {
                "listing_count": len(listings),
                "source_record_count": len(records),
                "response_count": len(responses),
                "auxiliary_response_count": len(auxiliary_responses),
                "endpoint_response_count": len(endpoint_responses),
                "http_status_counts": status_counts,
                "every_listing_captured": True,
                "every_listed_record_retained": True,
                "every_configured_endpoint_captured": True,
                "deduplicated_before_accounting": False,
            },
            "listings": listings,
            "records": records,
            "responses": responses,
        }
        document = {
            "schema": SCHEMA,
            "capture_id": _capture_id(body),
            "body": body,
        }
        capture_path = os.path.join(temporary, CAPTURE_FILENAME)
        with open(capture_path, "w", encoding="utf-8") as handle:
            json.dump(document, handle, indent=1, sort_keys=True)
            handle.write("\n")
        validate_capture(
            temporary, query_manifest_path=query_manifest_path)
        os.rename(temporary, output_root)
        temporary = None
        return document
    finally:
        if temporary is not None and os.path.isdir(temporary):
            shutil.rmtree(temporary)


def _read_bound_body(root, binding):
    relative = _portable_relative(binding["file"], "response body path")
    root_real = os.path.realpath(root)
    direct = os.path.abspath(os.path.join(root_real, relative))
    resolved = os.path.realpath(direct)
    if (
            os.path.commonpath([root_real, resolved]) != root_real or
            direct != resolved or not os.path.isfile(resolved)):
        raise ValueError("GHY response body is absent or escapes capture root")
    raw = open(resolved, "rb").read()
    if binding != {
            "file": relative,
            "byte_length": len(raw),
            "sha256": _sha256(raw)}:
        raise ValueError("GHY response body binding is stale")
    return raw


def _actual_files(root):
    files = []
    for directory, dirnames, filenames in os.walk(
            root, topdown=True, followlinks=False):
        dirnames.sort()
        for dirname in dirnames:
            if os.path.islink(os.path.join(directory, dirname)):
                raise ValueError("GHY capture contains a symbolic link")
        for filename in sorted(filenames):
            path = os.path.join(directory, filename)
            if os.path.islink(path) or not os.path.isfile(path):
                raise ValueError("GHY capture contains a non-regular file")
            relative = os.path.relpath(path, root).replace(os.sep, "/")
            files.append(_portable_relative(relative, "capture file"))
    return sorted(files)


def validate_capture(root, *, query_manifest_path=QUERY_MANIFEST_PATH):
    """Replay every captured response and the complete listing projection."""
    root = os.path.realpath(root)
    path = os.path.join(root, CAPTURE_FILENAME)
    raw_document = open(path, "rb").read()
    document = _load_json_bytes(raw_document, "GHY online capture")
    CANDIDATE._reject_floats(document)
    jsonschema.Draft202012Validator(
        _schema(CAPTURE_SCHEMA_PATH),
        format_checker=jsonschema.FormatChecker()).validate(document)
    body = document["body"]
    if document["capture_id"] != _capture_id(body):
        raise ValueError("GHY online capture identity is stale")

    started = datetime.fromisoformat(
        body["capture_interval"]["started_utc"].replace("Z", "+00:00"))
    completed = datetime.fromisoformat(
        body["capture_interval"]["completed_utc"].replace("Z", "+00:00"))
    if completed < started:
        raise ValueError("GHY capture interval is reversed")

    query, query_raw = load_query_manifest(query_manifest_path)
    expected_query_binding = {
        "schema": query["schema"],
        "id": query["id"],
        "file": QUERY_MANIFEST_REPO_PATH,
        "byte_length": len(query_raw),
        "sha256": _sha256(query_raw),
    }
    if body["query_manifest"] != expected_query_binding:
        raise ValueError("GHY capture query-manifest binding is stale")
    if body["base_url"] != query["base_url"]:
        raise ValueError("GHY capture base URL differs from its query")

    responses = body["responses"]
    response_keys = [response["relative_url"] for response in responses]
    if response_keys != sorted(response_keys):
        raise ValueError("GHY capture responses are not canonically ordered")
    if len(response_keys) != len(set(response_keys)):
        raise ValueError("GHY capture contains duplicate requests")
    by_id = {}
    body_files = []
    raw_by_id = {}
    for response in responses:
        relative_url = _portable_relative(
            response["relative_url"], "GHY relative URL")
        expected_request_id = _request_id(relative_url)
        if response["request_id"] != expected_request_id:
            raise ValueError("GHY request identity is stale")
        if expected_request_id in by_id:
            raise ValueError("GHY capture contains duplicate request IDs")
        expected_url = urllib.parse.urljoin(query["base_url"], relative_url)
        if (
                response["requested_url"] != expected_url or
                response["effective_url"] != expected_url):
            raise ValueError("GHY response URL identity is stale")
        if response["http_status"] not in query["terminal_http_statuses"]:
            raise ValueError("GHY response status is nonterminal")
        if response["request_role"] == "listing":
            if not (
                    response["listing_relative_path"] == relative_url and
                    response["auxiliary_relative_path"] is None and
                    response["source_locator"] is None and
                    response["endpoint_suffix"] is None and
                    relative_url in query["listing_relative_paths"] and
                    response["http_status"] == 200):
                raise ValueError("GHY listing response metadata is inconsistent")
        elif response["request_role"] == "source_auxiliary":
            if not (
                    response["listing_relative_path"] is None and
                    response["auxiliary_relative_path"] == relative_url and
                    response["source_locator"] is None and
                    response["endpoint_suffix"] is None and
                    relative_url in query["auxiliary_relative_paths"] and
                    response["http_status"] == 200):
                raise ValueError(
                    "GHY auxiliary response metadata is inconsistent")
        else:
            locator = response["source_locator"]
            suffix = response["endpoint_suffix"]
            if not (
                    response["listing_relative_path"] is None and
                    response["auxiliary_relative_path"] is None and
                    isinstance(locator, str) and
                    _RECORD_LOCATOR.fullmatch(locator) and
                    suffix in query["endpoint_suffixes"] and
                    relative_url == locator + suffix):
                raise ValueError("GHY endpoint response metadata is inconsistent")
        raw_by_id[expected_request_id] = _read_bound_body(
            root, response["body"])
        body_files.append(response["body"]["file"])
        by_id[expected_request_id] = response

    expected_files = sorted([CAPTURE_FILENAME] + body_files)
    if len(expected_files) != len(set(expected_files)):
        raise ValueError("GHY capture reuses a response-body path")
    if _actual_files(root) != expected_files:
        raise ValueError("GHY capture file accounting is incomplete")

    listings = body["listings"]
    listing_paths = [listing["relative_path"] for listing in listings]
    if listing_paths != query["listing_relative_paths"]:
        raise ValueError("GHY listing universe differs from the query manifest")
    membership = {}
    for listing in listings:
        request_id = listing["request_id"]
        if request_id not in by_id:
            raise ValueError("GHY listing references an absent response")
        response = by_id[request_id]
        if response["listing_relative_path"] != listing["relative_path"]:
            raise ValueError("GHY listing response binding is stale")
        locators = extract_record_locators(raw_by_id[request_id], query)
        if listing["listed_record_locators"] != locators:
            raise ValueError("GHY listing membership projection is stale")
        for locator in locators:
            membership.setdefault(locator, []).append(listing["relative_path"])

    records = body["records"]
    record_locators = [record["source_locator"] for record in records]
    if record_locators != sorted(membership):
        raise ValueError("GHY source-record universe is incomplete")
    expected_endpoint_ids = set()
    for record in records:
        locator = record["source_locator"]
        if record["listing_relative_paths"] != sorted(membership[locator]):
            raise ValueError("GHY record listing provenance is stale")
        expected_ids = {
            suffix: _request_id(locator + suffix)
            for suffix in query["endpoint_suffixes"]
        }
        if record["endpoint_request_ids"] != expected_ids:
            raise ValueError("GHY record endpoint projection is stale")
        expected_endpoint_ids.update(expected_ids.values())
    actual_endpoint_ids = {
        response["request_id"] for response in responses
        if response["request_role"] == "record_endpoint"
    }
    if actual_endpoint_ids != expected_endpoint_ids:
        raise ValueError("GHY endpoint-response universe is incomplete")
    actual_auxiliary_paths = sorted(
        response["auxiliary_relative_path"] for response in responses
        if response["request_role"] == "source_auxiliary")
    if actual_auxiliary_paths != query["auxiliary_relative_paths"]:
        raise ValueError("GHY auxiliary-response universe is incomplete")

    status_counts = {
        str(status): sum(
            response["http_status"] == status for response in responses)
        for status in query["terminal_http_statuses"]
    }
    expected_enumeration = {
        "listing_count": len(listings),
        "source_record_count": len(records),
        "response_count": len(responses),
        "auxiliary_response_count": len(actual_auxiliary_paths),
        "endpoint_response_count": len(actual_endpoint_ids),
        "http_status_counts": status_counts,
        "every_listing_captured": True,
        "every_listed_record_retained": True,
        "every_configured_endpoint_captured": True,
        "deduplicated_before_accounting": False,
    }
    if body["enumeration"] != expected_enumeration:
        raise ValueError("GHY capture enumeration summary is stale")
    return document


def reauthenticate_online(
        root, *, query_manifest_path=QUERY_MANIFEST_PATH,
        transport_parallelism=4, request_timeout_seconds=60,
        max_attempts_per_request=3, fetcher=None):
    """Freshly refetch every exact URL and compare status and bytes.

    A mismatch means only that the current online state differs from the pinned
    capture (or that transport is unresolved); it is never an external error.
    """
    document = validate_capture(
        root, query_manifest_path=query_manifest_path)
    query, _ = load_query_manifest(query_manifest_path)
    fetcher = _default_fetch if fetcher is None else fetcher
    metas = [{
        "request_role": response["request_role"],
        "relative_url": response["relative_url"],
        "listing_relative_path": response["listing_relative_path"],
        "auxiliary_relative_path": response["auxiliary_relative_path"],
        "source_locator": response["source_locator"],
        "endpoint_suffix": response["endpoint_suffix"],
    } for response in document["body"]["responses"]]

    def refetch(meta):
        return _fetch_response(
            meta, query, fetcher, request_timeout_seconds,
            max_attempts_per_request)

    with ThreadPoolExecutor(max_workers=transport_parallelism) as executor:
        fresh = list(executor.map(refetch, metas))
    expected = {
        response["request_id"]: response
        for response in document["body"]["responses"]
    }
    for response in fresh:
        raw = response.pop("_raw")
        pinned = expected[response["request_id"]]
        if response != pinned or _sha256(raw) != pinned["body"]["sha256"]:
            return False
    return True


def _main():
    parser = argparse.ArgumentParser(
        description="capture or replay the official GHY online source universe")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--capture", action="store_true")
    action.add_argument("--replay", action="store_true")
    action.add_argument("--reauthenticate-online", action="store_true")
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--query-manifest", default=QUERY_MANIFEST_PATH)
    parser.add_argument("--transport-parallelism", type=int, default=4)
    parser.add_argument("--request-timeout-seconds", type=int, default=60)
    parser.add_argument("--max-attempts-per-request", type=int, default=3)
    args = parser.parse_args()
    if args.capture:
        document = capture(
            args.output_root, query_manifest_path=args.query_manifest,
            transport_parallelism=args.transport_parallelism,
            request_timeout_seconds=args.request_timeout_seconds,
            max_attempts_per_request=args.max_attempts_per_request)
    else:
        document = validate_capture(
            args.output_root, query_manifest_path=args.query_manifest)
        if args.reauthenticate_online and not reauthenticate_online(
                args.output_root, query_manifest_path=args.query_manifest,
                transport_parallelism=args.transport_parallelism,
                request_timeout_seconds=args.request_timeout_seconds,
                max_attempts_per_request=args.max_attempts_per_request):
            raise SystemExit(
                "ghy_online_capture=CHANGED current online bytes differ")
    summary = document["body"]["enumeration"]
    print(
        "ghy_online_capture=PASS records=%d responses=%d status=%s" % (
            summary["source_record_count"], summary["response_count"],
            json.dumps(summary["http_status_counts"], sort_keys=True)))


if __name__ == "__main__":
    _main()
