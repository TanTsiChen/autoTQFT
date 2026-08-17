"""Versioned exact capture of the current GHY semantic-support pages.

This is a successor observation, not an extension of
``ghy-online-capture@v1``.  It captures only the official homepage, complete
MTC list, known-isomorphism list, MTC glossary, status, correctness notice,
and known-bugs notice named by a committed finite query.  Earlier listing,
record, response, universe, and record identities are never rewritten.

Parallelism, timeout, and retry count control transport only.  Exhausting an
attempt, receiving a nonterminal status, or following a redirect aborts the
whole capture and creates no scientific conclusion.  A completed artifact
binds exact observation times, response status, bytes, and hashes; it grants
no historical-enrichment, source-correctness, category, mapping, equivalence,
external-error, writer, or product authority.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import os
import shutil
import tempfile
import urllib.error
import urllib.parse
import urllib.request

import jsonschema

import theory_candidate as CANDIDATE


SCHEMA = "ghy-current-semantic-support-capture@v1"
AUTHORITY = (
    "exact_current_semantic_support_capture_no_historical_enrichment_"
    "no_source_correctness_no_product_no_verdict_authority")
QUERY_SCHEMA = "ghy-current-semantic-support-query@v1"
CAPTURE_FILENAME = "capture.json"
USER_AGENT = "autoTQFT-GHY-current-semantic-support-capture/1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
QUERY_MANIFEST_PATH = os.path.join(
    _REPO, "sources", "ghy_current_semantic_support_query_v1.json")
QUERY_MANIFEST_REPO_PATH = (
    "sources/ghy_current_semantic_support_query_v1.json")
QUERY_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_current_semantic_support_query_v1.schema.json")
CAPTURE_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_current_semantic_support_capture_v1.schema.json")


class CurrentSemanticSupportTransportError(RuntimeError):
    """The finite online observation did not terminate exactly."""


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _load_json_bytes(raw, label):
    return CANDIDATE._load_json_bytes(raw, label, allow_float=False)


def _schema(path):
    return _load_json_bytes(open(path, "rb").read(), "GHY JSON schema")


def load_query_manifest(path=QUERY_MANIFEST_PATH):
    raw = open(path, "rb").read()
    document = _load_json_bytes(raw, "GHY current semantic-support query")
    jsonschema.Draft202012Validator(_schema(QUERY_SCHEMA_PATH)).validate(
        document)
    return document, raw


def _capture_id(body):
    return "ghy-current-semantic-support-capture-sha256:" + _sha256(
        b"autoTQFT\0ghy-current-semantic-support-capture@v1\0" +
        _canonical_bytes(body))


def _request_id(relative_url):
    return "ghy-current-semantic-support-request-sha256:" + _sha256(
        b"autoTQFT\0ghy-current-semantic-support-request@v1\0" +
        relative_url.encode("utf-8"))


def _response_relative_path(request_id):
    return "responses/%s.body" % request_id.split(":", 1)[1]


def _portable_relative(path, label):
    if (
            not isinstance(path, str) or not path or "\0" in path or
            "\\" in path or path.startswith("/")):
        raise ValueError(label + " is not a portable relative path")
    normalized = os.path.normpath(path).replace(os.sep, "/")
    if normalized != path or path in {".", ".."} or path.startswith("../"):
        raise ValueError(label + " is not normalized")
    return path


def _utc_now():
    return datetime.now(timezone.utc).replace(
        microsecond=0).isoformat().replace("+00:00", "Z")


def _default_fetch(requested_url, *, timeout_seconds):
    request = urllib.request.Request(
        requested_url, headers={"User-Agent": USER_AGENT}, method="GET")
    try:
        with urllib.request.urlopen(
                request, timeout=timeout_seconds) as response:
            return response.status, response.geturl(), response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.geturl(), exc.read()
    except (OSError, urllib.error.URLError) as exc:
        raise CurrentSemanticSupportTransportError(
            "GHY current semantic-support request did not terminate") from exc


def _fetch_resource(
        resource, query, fetcher, timeout_seconds, max_attempts_per_request):
    relative = resource["relative_path"]
    requested_url = urllib.parse.urljoin(query["base_url"], relative)
    last_transport_error = None
    for _attempt in range(max_attempts_per_request):
        try:
            try:
                status, effective_url, raw = fetcher(
                    requested_url, timeout_seconds=timeout_seconds)
            except TypeError:
                status, effective_url, raw = fetcher(requested_url)
        except CurrentSemanticSupportTransportError as exc:
            last_transport_error = exc
            continue
        break
    else:
        raise CurrentSemanticSupportTransportError(
            "GHY current semantic-support request exhausted its operational "
            "attempts") from last_transport_error
    if status not in query["terminal_http_statuses"]:
        raise CurrentSemanticSupportTransportError(
            "GHY current semantic-support request returned a nonterminal "
            "HTTP status")
    if effective_url != requested_url:
        raise CurrentSemanticSupportTransportError(
            "GHY current semantic-support request changed URL identity")
    if not isinstance(raw, bytes):
        raise CurrentSemanticSupportTransportError(
            "GHY current semantic-support body is not exact bytes")
    request_id = _request_id(relative)
    return {
        "request_id": request_id,
        "resource_role": resource["role"],
        "relative_url": relative,
        "requested_url": requested_url,
        "effective_url": effective_url,
        "http_status": status,
        "body": {
            "file": _response_relative_path(request_id),
            "byte_length": len(raw),
            "sha256": _sha256(raw),
        },
        "_raw": raw,
    }


def _write_response(root, response):
    path = os.path.join(root, response["body"]["file"])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(response.pop("_raw"))


def capture(
        output_root, *, query_manifest_path=QUERY_MANIFEST_PATH,
        transport_parallelism=4, request_timeout_seconds=60,
        max_attempts_per_request=3, fetcher=None, clock=None):
    """Capture the exact seven-resource query into a new directory."""
    if transport_parallelism < 1:
        raise ValueError("transport parallelism must be positive")
    if request_timeout_seconds <= 0:
        raise ValueError("request timeout must be positive")
    if max_attempts_per_request < 1:
        raise ValueError("maximum request attempts must be positive")
    output_root = os.path.abspath(output_root)
    if os.path.exists(output_root):
        raise ValueError("GHY current semantic-support output already exists")
    parent = os.path.dirname(output_root)
    os.makedirs(parent, exist_ok=True)
    query, query_raw = load_query_manifest(query_manifest_path)
    fetcher = _default_fetch if fetcher is None else fetcher
    clock = _utc_now if clock is None else clock
    started = clock()
    temporary = tempfile.mkdtemp(
        prefix=".ghy-current-semantic-support.", dir=parent)
    try:
        def run(resource):
            return _fetch_resource(
                resource, query, fetcher, request_timeout_seconds,
                max_attempts_per_request)

        with ThreadPoolExecutor(max_workers=transport_parallelism) as executor:
            responses = list(executor.map(run, query["resources"]))
        responses.sort(key=lambda value: value["relative_url"])
        for response in responses:
            _write_response(temporary, response)
        completed = clock()
        body = {
            "authority": AUTHORITY,
            "artifact_layer": "external_source_semantic_support_capture",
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
            "support_definition_id": query["id"],
            "enumeration": {
                "response_count": len(responses),
                "http_status_counts": {"200": sum(
                    response["http_status"] == 200
                    for response in responses)},
                "every_resource_captured": True,
                "every_response_body_bound": True,
                "deduplicated_before_accounting": False,
            },
            "responses": responses,
            "historical_enrichment_permitted": False,
        }
        document = {
            "schema": SCHEMA,
            "capture_id": _capture_id(body),
            "body": body,
        }
        with open(
                os.path.join(temporary, CAPTURE_FILENAME),
                "w", encoding="utf-8") as handle:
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
    relative = _portable_relative(binding["file"], "support body path")
    root_real = os.path.realpath(root)
    direct = os.path.abspath(os.path.join(root_real, relative))
    resolved = os.path.realpath(direct)
    if (
            os.path.commonpath([root_real, resolved]) != root_real or
            direct != resolved or not os.path.isfile(resolved)):
        raise ValueError(
            "GHY current semantic-support body escapes its capture")
    raw = open(resolved, "rb").read()
    if binding != {
            "file": relative,
            "byte_length": len(raw),
            "sha256": _sha256(raw)}:
        raise ValueError(
            "GHY current semantic-support body binding is stale")
    return raw


def _actual_files(root):
    files = []
    for directory, dirnames, filenames in os.walk(
            root, topdown=True, followlinks=False):
        dirnames.sort()
        for dirname in dirnames:
            if os.path.islink(os.path.join(directory, dirname)):
                raise ValueError(
                    "GHY current semantic-support capture contains a symlink")
        for filename in sorted(filenames):
            path = os.path.join(directory, filename)
            if os.path.islink(path) or not os.path.isfile(path):
                raise ValueError(
                    "GHY current semantic-support capture has a non-file")
            relative = os.path.relpath(path, root).replace(os.sep, "/")
            files.append(_portable_relative(relative, "support capture file"))
    return sorted(files)


def validate_capture(root, *, query_manifest_path=QUERY_MANIFEST_PATH):
    """Replay the exact finite query, every body, and complete file set."""
    root = os.path.realpath(root)
    capture_path = os.path.join(root, CAPTURE_FILENAME)
    document = _load_json_bytes(
        open(capture_path, "rb").read(),
        "GHY current semantic-support capture")
    CANDIDATE._reject_floats(document)
    jsonschema.Draft202012Validator(
        _schema(CAPTURE_SCHEMA_PATH),
        format_checker=jsonschema.FormatChecker()).validate(document)
    body = document["body"]
    if document["capture_id"] != _capture_id(body):
        raise ValueError("GHY current semantic-support identity is stale")
    started = datetime.fromisoformat(
        body["capture_interval"]["started_utc"].replace("Z", "+00:00"))
    completed = datetime.fromisoformat(
        body["capture_interval"]["completed_utc"].replace("Z", "+00:00"))
    if completed < started:
        raise ValueError("GHY current semantic-support interval is reversed")

    query, query_raw = load_query_manifest(query_manifest_path)
    if body["query_manifest"] != {
            "schema": query["schema"],
            "id": query["id"],
            "file": QUERY_MANIFEST_REPO_PATH,
            "byte_length": len(query_raw),
            "sha256": _sha256(query_raw)}:
        raise ValueError(
            "GHY current semantic-support query binding is stale")
    if body["base_url"] != query["base_url"]:
        raise ValueError("GHY current semantic-support base URL changed")

    expected_resources = {
        row["relative_path"]: row["role"] for row in query["resources"]}
    responses = body["responses"]
    relative_urls = [row["relative_url"] for row in responses]
    if (
            relative_urls != sorted(expected_resources) or
            len(relative_urls) != len(set(relative_urls))):
        raise ValueError(
            "GHY current semantic-support response universe changed")
    files = [CAPTURE_FILENAME]
    for response in responses:
        relative = _portable_relative(
            response["relative_url"], "support relative URL")
        request_id = _request_id(relative)
        requested_url = urllib.parse.urljoin(query["base_url"], relative)
        if (
                response["request_id"] != request_id or
                response["resource_role"] != expected_resources[relative] or
                response["requested_url"] != requested_url or
                response["effective_url"] != requested_url or
                response["http_status"] != 200):
            raise ValueError(
                "GHY current semantic-support response metadata changed")
        _read_bound_body(root, response["body"])
        files.append(response["body"]["file"])
    if len(files) != len(set(files)) or _actual_files(root) != sorted(files):
        raise ValueError(
            "GHY current semantic-support file accounting is incomplete")
    if body["enumeration"] != {
            "response_count": len(responses),
            "http_status_counts": {"200": len(responses)},
            "every_resource_captured": True,
            "every_response_body_bound": True,
            "deduplicated_before_accounting": False}:
        raise ValueError(
            "GHY current semantic-support enumeration is stale")
    return document


def response_bytes_by_role(root, *, query_manifest_path=QUERY_MANIFEST_PATH):
    """Return exact captured bytes keyed by the seven unique source roles."""
    document = validate_capture(
        root, query_manifest_path=query_manifest_path)
    result = {
        response["resource_role"]: _read_bound_body(root, response["body"])
        for response in document["body"]["responses"]
    }
    if len(result) != len(document["body"]["responses"]):
        raise ValueError("GHY semantic-support roles are not unique")
    return document, result


def reauthenticate_online(
        root, *, query_manifest_path=QUERY_MANIFEST_PATH,
        transport_parallelism=4, request_timeout_seconds=60,
        max_attempts_per_request=3, fetcher=None):
    """Refetch every URL; a difference means current-state drift only."""
    pinned = validate_capture(
        root, query_manifest_path=query_manifest_path)
    query, _raw = load_query_manifest(query_manifest_path)
    fetcher = _default_fetch if fetcher is None else fetcher

    def run(resource):
        return _fetch_resource(
            resource, query, fetcher, request_timeout_seconds,
            max_attempts_per_request)

    with ThreadPoolExecutor(max_workers=transport_parallelism) as executor:
        fresh = list(executor.map(run, query["resources"]))
    expected = {
        row["request_id"]: row for row in pinned["body"]["responses"]}
    for response in fresh:
        raw = response.pop("_raw")
        prior = expected.get(response["request_id"])
        if prior is None or response != prior or _sha256(raw) != (
                prior["body"]["sha256"]):
            return False
    return True


def _main():
    parser = argparse.ArgumentParser()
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
                "ghy_current_semantic_support_capture=CHANGED")
    print(
        "ghy_current_semantic_support_capture=PASS responses=%d capture=%s" % (
            document["body"]["enumeration"]["response_count"],
            document["capture_id"]))


if __name__ == "__main__":
    _main()
