"""Persistent untrusted scalar F/R proposer for source-blind discovery.

This is a process-local execution optimization.  It snapshots and loads one
Julia proposal implementation, then executes several immutable direct F/R
requests through the existing proposal function.  It does not archive an
attempt and grants no scientific, coverage, equivalence, identity, admission,
release, writer, or product authority.
"""

import hashlib
import os
from pathlib import PurePosixPath
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import time

import canonical_identity as CI
import singular_native_protocol_telemetry as SINGULAR_TELEMETRY
import solver_verifier_proposal_adapters as ADAPTER


COMMAND_SCHEMA = (
    "scientific-scalar-category-proposal-campaign-command@v1-candidate")
SNAPSHOT_SCHEMA = (
    "scientific-causal-proposal-campaign-snapshot@v1-candidate")
SESSION_PROFILE = "persistent-untrusted-direct-scalar-fr-proposer@v1-candidate"
PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DRIVER_RELATIVE = (
    "prototype/jl/scientific_scalar_category_proposal_campaign_driver.jl")
_PROPOSAL_DRIVER_RELATIVE = (
    "prototype/jl/scientific_scalar_category_proposal_driver.jl")
_CONTROLLER_SNAPSHOT_FILES = (
    "prototype/solver_verifier_causal_proposal_campaign.py",
    "prototype/singular_native_protocol_telemetry.py",
    "prototype/solver_verifier_proposal_adapters.py",
    "prototype/autotqft/__init__.py",
    "prototype/autotqft/backends/__init__.py",
    "prototype/autotqft/backends/julia_process.py",
)
_SNAPSHOT_FILES = (
    _DRIVER_RELATIVE,
    _PROPOSAL_DRIVER_RELATIVE,
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
    "prototype/jl/src/SparsePoly.jl",
    "prototype/jl/src/Presolve.jl",
    "prototype/jl/src/MSolveEngine.jl",
    "prototype/jl/src/Toric.jl",
    "prototype/jl/src/Witness.jl",
    "prototype/jl/src/ChildCharts.jl",
    "prototype/jl/src/Solve.jl",
)
_SESSION_COMPONENT_FILES = _CONTROLLER_SNAPSHOT_FILES + _SNAPSHOT_FILES
_MODES = {"fusion", "braiding"}
_OPAQUE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")
_NS_PER_SECOND = 1_000_000_000
_PROGRESS_SILENCE_SHORT_NS = 5 * 60 * _NS_PER_SECOND
_PROGRESS_SILENCE_MEDIUM_NS = 15 * 60 * _NS_PER_SECOND
_PROGRESS_SILENCE_LONG_NS = 30 * 60 * _NS_PER_SECOND
_PROGRESS_SILENCE_MEDIUM_AFTER_NS = 30 * 60 * _NS_PER_SECOND
_PROGRESS_SILENCE_LONG_AFTER_NS = 2 * 60 * 60 * _NS_PER_SECOND
_MAX_WORKER_PROTOCOL_LINE_CHARACTERS = 64 * 1024


class CausalProposalCampaignRejected(ValueError):
    """A persistent proposer request is malformed or unsupported."""


class CausalProposalCampaignUnavailable(RuntimeError):
    """The bound persistent proposer worker is operationally unavailable."""

    def __init__(self, detail, *, worker_exit=None):
        super().__init__(detail)
        self.worker_exit = worker_exit


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _progress_silence_interval_ns(elapsed_nanoseconds):
    """Choose a dynamically paced observation interval for a silent worker.

    This is an operational display cadence, not a timeout, budget, progress
    percentage, or scientific input.  The interval widens after the request
    has demonstrated that it belongs to a long opaque stage.
    """
    if elapsed_nanoseconds < _PROGRESS_SILENCE_MEDIUM_AFTER_NS:
        return _PROGRESS_SILENCE_SHORT_NS
    if elapsed_nanoseconds < _PROGRESS_SILENCE_LONG_AFTER_NS:
        return _PROGRESS_SILENCE_MEDIUM_NS
    return _PROGRESS_SILENCE_LONG_NS


def _singular_native_tail_summary(tail):
    """Summarize only documented, complete Singular protocol tokens.

    A protocol snapshot can start or end halfway through a token, so bare
    degree tokens touching either boundary are deliberately ignored.  The
    summary is operational only: the critical-pair queue can grow as new
    basis elements are found and is not a completion percentage.
    """
    fields = SINGULAR_TELEMETRY.scan_native_tail(tail)
    latest_degree = fields["latest_leading_term_degree"]
    latest_critical_pairs = fields["latest_critical_pair_queue"]
    fields = []
    if latest_degree is not None:
        fields.append("latest leading-term degree=%d" % latest_degree)
    if latest_critical_pairs is not None:
        fields.append(
            "latest critical-pair queue=%d" % latest_critical_pairs)
    return "; ".join(fields)


def _singular_native_progress_payload(
        *, partial_count, partial_tail, native_counts,
        reported_partial_count, reported_native_counts,
        last_worker_message, last_worker_stage, line_completed):
    """Build one bounded raw+typed view of a native protocol interval."""
    partial_delta = max(0, partial_count - reported_partial_count)
    native_deltas = tuple(
        current - previous for current, previous in
        zip(native_counts, reported_native_counts))
    message = (
        "Singular native protocol advanced by %d characters to %d total "
        "since its last complete line" % (partial_delta, partial_count))
    if line_completed:
        message += "; the overlong protocol line is now complete"
    message += (
        "; internal events since last report: "
        "new_standard_basis_elements=%d, reductions_to_zero=%d, "
        "postponed_reductions=%d, hilbert_criteria=%d" % native_deltas)
    native_tail_summary = _singular_native_tail_summary(partial_tail)
    if native_tail_summary:
        message += "; " + native_tail_summary
    # Keep the bounded raw tail last: terminal renderers may truncate long
    # messages, while interpreted counters must remain visible near the front.
    message += "; raw protocol tail: " + partial_tail
    if last_worker_message is not None:
        message += "; enclosing worker stage: " + last_worker_message
    try:
        tail_fields = SINGULAR_TELEMETRY.scan_native_tail(partial_tail)
        stage = (
            SINGULAR_TELEMETRY.stage_payload_from_event(last_worker_stage)
            if last_worker_stage is not None else
            SINGULAR_TELEMETRY.parse_stage_message(last_worker_message))
        observation = SINGULAR_TELEMETRY.build_observation(
            protocol_character_delta=partial_delta,
            protocol_character_total=partial_count,
            new_standard_basis_elements_delta=native_deltas[0],
            reductions_to_zero_delta=native_deltas[1],
            postponed_reductions_delta=native_deltas[2],
            hilbert_criteria_delta=native_deltas[3],
            latest_leading_term_degree=tail_fields[
                "latest_leading_term_degree"],
            latest_critical_pair_queue=tail_fields[
                "latest_critical_pair_queue"],
            stage=stage)
    except Exception:
        # Typed telemetry is an optional view over the already retained raw
        # counters/tail.  It can never poison or alter a solver request.
        observation = None
    return message, observation


def validate_snapshot_manifest(document, *, expected_components=None):
    """Check recorded content, optionally enforcing a new producer's inventory.

    A historical descriptor is not a current-source or execution capability.
    Its immutable names must not be compared with today's repository layout.
    New sessions explicitly supply their complete current component inventory.
    """
    required = {
        "schema", "session_profile", "session_nonce", "session_id",
        "implementation_snapshot_sha256", "components",
        "scientific_authority", "coverage_authority", "identity_authority",
        "writer_authority", "product_authority",
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document.get("schema") != SNAPSHOT_SCHEMA or
            document.get("session_profile") != SESSION_PROFILE or
            not isinstance(document.get("session_nonce"), str) or
            not _OPAQUE.fullmatch(document["session_nonce"]) or
            any(document[field] is not False for field in (
                "scientific_authority", "coverage_authority",
                "identity_authority", "writer_authority",
                "product_authority"))):
        raise CausalProposalCampaignRejected(
            "persistent proposer snapshot manifest changed shape or authority")
    components = document["components"]
    if not isinstance(components, list) or not components:
        raise CausalProposalCampaignRejected(
            "persistent proposer snapshot has no component inventory")
    rows = []
    for row in components:
        if (
                not isinstance(row, dict) or
                set(row) != {"logical_name", "byte_count", "sha256"} or
                not isinstance(row.get("logical_name"), str) or
                not row["logical_name"] or
                "\\" in row["logical_name"] or
                PurePosixPath(row["logical_name"]).is_absolute() or
                PurePosixPath(row["logical_name"]).as_posix() != row["logical_name"] or
                any(part in {".", ".."} for part in row["logical_name"].split("/")) or
                isinstance(row.get("byte_count"), bool) or
                not isinstance(row.get("byte_count"), int) or
                row["byte_count"] < 0 or
                not isinstance(row.get("sha256"), str) or
                not re.fullmatch(r"[0-9a-f]{64}", row["sha256"])):
            raise CausalProposalCampaignRejected(
                "persistent proposer snapshot component is malformed")
        rows.append([
            row["logical_name"], row["byte_count"], row["sha256"]])
    if (
            (expected_components is not None and
             [row[0] for row in rows] != list(expected_components)) or
            len({row[0] for row in rows}) != len(rows)):
        raise CausalProposalCampaignRejected(
            "persistent proposer snapshot component inventory changed")
    snapshot_digest = _sha256(CI.canonical_bytes([
        "autotqft-persistent-proposer-snapshot@v1", rows]))
    expected_session_id = (
        "causal-proposal-campaign-session-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-causal-proposal-campaign-session@v1",
            SESSION_PROFILE, document["session_nonce"], snapshot_digest,
        ])))
    if (
            document["implementation_snapshot_sha256"] != snapshot_digest or
            document["session_id"] != expected_session_id):
        raise CausalProposalCampaignRejected(
            "persistent proposer snapshot content address is stale")
    return document


def loads_snapshot_manifest(raw):
    if not isinstance(raw, bytes):
        raise CausalProposalCampaignRejected(
            "persistent proposer snapshot bytes are not frozen")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalProposalCampaignRejected(
            "persistent proposer snapshot is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalProposalCampaignRejected(
            "persistent proposer snapshot is not canonical")
    return validate_snapshot_manifest(document)


def _snapshot_sources():
    sources = {}
    rows = []
    for relative in _SESSION_COMPONENT_FILES:
        try:
            with open(os.path.join(_REPO, relative), "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise CausalProposalCampaignUnavailable(
                "persistent proposer component is unavailable") from exc
        if relative in _SNAPSHOT_FILES:
            sources[relative] = raw
        rows.append([relative, len(raw), _sha256(raw)])
    return sources, rows, _sha256(CI.canonical_bytes([
        "autotqft-persistent-proposer-snapshot@v1", rows]))


def _write_snapshot(root, sources):
    for relative, raw in sources.items():
        suffix = relative.removeprefix("prototype/jl/")
        target = os.path.join(root, *suffix.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "xb") as handle:
            handle.write(raw)


def _launch_worker(arguments, *, environment):
    """Single instrumentable launch point for the untrusted proposer worker."""
    stderr_path = os.path.join(os.path.realpath(arguments[-1]),
                               "worker.stderr.log")
    with open(stderr_path, "xb") as stderr_handle:
        return subprocess.Popen(
            arguments, cwd=_REPO, env=environment,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=stderr_handle,
            text=True, encoding="utf-8", bufsize=1)


class CausalProposalCampaignSession:
    """One process-local persistent direct-F/R proposal worker."""

    def __init__(self, *, session_nonce, environment=None):
        self._process = None
        self._temporary = None
        self._closed = False
        self._poisoned = False
        self._request_ordinal = 0
        self._telemetry = {
            "session_profile": SESSION_PROFILE,
            "implementation_snapshot_sha256": None,
            "implementation_snapshot_count": 0,
            "implementation_snapshot_file_count": 0,
            "implementation_snapshot_byte_count": 0,
            "worker_process_launch_attempt_count": 0,
            "worker_process_started_count": 0,
            "worker_restart_count": 0,
            "request_count": 0,
            "sealed_request_count": 0,
            "last_sealed_request_ordinal": 0,
            "fusion_request_count": 0,
            "braiding_request_count": 0,
            "raw_engine_candidates_seen": 0,
            "temporary_input_file_write_count": 0,
            "temporary_input_byte_count": 0,
            "temporary_output_file_read_count": 0,
            "temporary_output_byte_count": 0,
            "request_directory_cleanup_count": 0,
            "worker_protocol_log_line_count": 0,
            "worker_progress_event_count": 0,
            "worker_progress_observer_failure_count": 0,
            "worker_poison_count": 0,
            "snapshot_elapsed_ns": 0,
            "worker_startup_elapsed_ns": 0,
            "request_transport_write_elapsed_ns": 0,
            "proposal_roundtrip_elapsed_ns": 0,
            "result_transport_read_elapsed_ns": 0,
            "request_cleanup_elapsed_ns": 0,
            "explicit_fsync_count": 0,
        }
        try:
            if (
                    not isinstance(session_nonce, str) or
                    not _OPAQUE.fullmatch(session_nonce)):
                raise CausalProposalCampaignRejected(
                    "persistent proposer session nonce is not portable")
            started = time.perf_counter_ns()
            self._sources, snapshot_rows, snapshot_digest = _snapshot_sources()
            self._telemetry["snapshot_elapsed_ns"] = (
                time.perf_counter_ns() - started)
            self._telemetry["implementation_snapshot_sha256"] = snapshot_digest
            self._telemetry["implementation_snapshot_count"] = 1
            self._telemetry["implementation_snapshot_file_count"] = len(
                snapshot_rows)
            self._telemetry["implementation_snapshot_byte_count"] = sum(
                row[1] for row in snapshot_rows)
            self._session_id = (
                "causal-proposal-campaign-session-sha256-" +
                _sha256(CI.canonical_bytes([
                    "autotqft-causal-proposal-campaign-session@v1",
                    SESSION_PROFILE, session_nonce, snapshot_digest,
                ])))
            self._snapshot_manifest = {
                "schema": SNAPSHOT_SCHEMA,
                "session_profile": SESSION_PROFILE,
                "session_nonce": session_nonce,
                "session_id": self._session_id,
                "implementation_snapshot_sha256": snapshot_digest,
                "components": [
                    {
                        "logical_name": relative,
                        "byte_count": byte_count,
                        "sha256": digest,
                    }
                    for relative, byte_count, digest in snapshot_rows
                ],
                "scientific_authority": False,
                "coverage_authority": False,
                "identity_authority": False,
                "writer_authority": False,
                "product_authority": False,
            }
            validate_snapshot_manifest(
                self._snapshot_manifest, expected_components=_SESSION_COMPONENT_FILES)
            self._snapshot_manifest_raw = CI.canonical_bytes(
                self._snapshot_manifest)
            self._environment = ADAPTER._scrubbed_environment(environment)
            self._temporary = tempfile.TemporaryDirectory(
                prefix="autotqft-causal-proposal-campaign-")
            self._root = os.path.realpath(self._temporary.name)
            self._stderr_path = os.path.join(
                self._root, "worker.stderr.log")
            snapshot_root = os.path.join(self._root, "jl")
            _write_snapshot(snapshot_root, self._sources)
            driver = os.path.join(
                snapshot_root,
                _DRIVER_RELATIVE.removeprefix("prototype/jl/"))
            self._telemetry["worker_process_launch_attempt_count"] = 1
            started = time.perf_counter_ns()
            self._process = _launch_worker(
                ADAPTER._category_driver_command(
                    self._environment, driver, self._root),
                environment=self._environment)
            self._telemetry["worker_process_started_count"] = 1
            self._read_marker("AUTOTQFT_PROPOSAL_CAMPAIGN_READY direct-fr")
            self._telemetry["worker_startup_elapsed_ns"] = (
                time.perf_counter_ns() - started)
        except CausalProposalCampaignRejected:
            self._abort()
            raise
        except CausalProposalCampaignUnavailable:
            self._abort()
            raise
        except (OSError, TypeError, ValueError) as exc:
            self._abort()
            raise CausalProposalCampaignUnavailable(
                "persistent proposer worker could not be initialized") from exc

    def __reduce__(self):
        raise TypeError("persistent proposer sessions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("persistent proposer sessions are process-local")

    @property
    def telemetry(self):
        return _copy_exact(self._telemetry)

    @property
    def session_id(self):
        return self._session_id

    @property
    def snapshot_manifest(self):
        return _copy_exact(self._snapshot_manifest)

    @property
    def snapshot_manifest_raw(self):
        return bytes(self._snapshot_manifest_raw)

    @property
    def next_request_ordinal(self):
        self._require_live()
        return self._request_ordinal + 1

    @property
    def worker_alive(self):
        return (
            not self._closed and not self._poisoned and
            self._process is not None and self._process.poll() is None)

    @property
    def scientific_authority(self):
        return False

    @property
    def coverage_authority(self):
        return False

    @property
    def identity_authority(self):
        return False

    @property
    def writer_authority(self):
        return False

    @property
    def product_authority(self):
        return False

    def _progress_event(
            self, *, event_kind, request_id, mode, event_ordinal,
            elapsed_nanoseconds, message,
            singular_native_observation=None,
            singular_exact_gb_stage=None):
        phase, state = {
            "REQUEST_DISPATCHED": ("producer_request", "STARTED"),
            "WORKER_PROGRESS": ("producer_worker", "OBSERVED"),
            "WORKER_NATIVE_PROTOCOL_PROGRESS":
                ("producer_worker", "PROGRESS"),
            "WORKER_RESPONSE_PENDING": ("producer_worker", "OBSERVED"),
            "REQUEST_RESPONSE_RECEIVED": ("producer_request", "RETURNED"),
        }[event_kind]
        event = {
            "schema": PROGRESS_SCHEMA,
            "lane": "category_persistent_proposer",
            "context": self._session_id,
            "phase": phase,
            "unit_kind": "proposal_request",
            "unit_id": request_id,
            "unit_ordinal": self._request_ordinal,
            "unit_count": None,
            "state": state,
            "event_kind": event_kind,
            "request_ordinal": self._request_ordinal,
            "request_id": request_id,
            "mode": mode,
            "event_ordinal": event_ordinal,
            "elapsed_nanoseconds": elapsed_nanoseconds,
            "message": message,
            "request_identity_influence": False,
            "proposal_result_identity_influence": False,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
            "coverage_authority": False,
            "identity_authority": False,
        }
        if singular_native_observation is not None:
            event["singular_native_observation"] = \
                SINGULAR_TELEMETRY.validate_observation(
                    singular_native_observation)
        if singular_exact_gb_stage is not None:
            event["singular_exact_gb_stage"] = \
                SINGULAR_TELEMETRY.validate_stage_event(
                    singular_exact_gb_stage)
        return event

    def _emit_progress(self, observer, event):
        self._telemetry["worker_progress_event_count"] += 1
        if observer is None:
            return None
        try:
            observer(_copy_exact(event))
        except Exception:
            # Progress is operational and verdict-inert.  A broken observer is
            # disabled for the rest of this request without changing the
            # producer request or its scientific result.
            self._telemetry["worker_progress_observer_failure_count"] += 1
            return None
        return observer

    def _read_marker(
            self, expected, *, progress_observer=None,
            progress_context=None, first_event_ordinal=1,
            started_nanoseconds=None):
        if self._process is None or self._process.stdout is None:
            raise CausalProposalCampaignUnavailable(
                "persistent proposer worker has no response channel")

        # Startup, close, and scientific requests without an observer retain
        # the original blocking protocol path.  A request with an operational
        # sink uses one daemon reader so the controlling thread can report a
        # long silent native call without changing the worker protocol.
        if progress_context is None or progress_observer is None:
            event_ordinal = first_event_ordinal
            while True:
                line = self._process.stdout.readline()
                if line == "":
                    raise CausalProposalCampaignUnavailable(
                        "persistent proposer worker ended before its response")
                value = line.rstrip("\n")
                elapsed = (
                    time.perf_counter_ns() - started_nanoseconds
                    if started_nanoseconds is not None else 0)
                if value == expected:
                    if progress_context is not None:
                        self._emit_progress(
                            None,
                            self._progress_event(
                                event_kind="REQUEST_RESPONSE_RECEIVED",
                                event_ordinal=event_ordinal,
                                elapsed_nanoseconds=elapsed,
                                message=None,
                                **progress_context))
                    return
                self._telemetry["worker_protocol_log_line_count"] += 1
                if progress_context is not None:
                    self._emit_progress(
                        None,
                        self._progress_event(
                            event_kind="WORKER_PROGRESS",
                            event_ordinal=event_ordinal,
                            elapsed_nanoseconds=elapsed,
                            message=value,
                            **progress_context))
                    event_ordinal += 1

        received = queue.Queue(maxsize=128)
        partial_lock = threading.Lock()
        partial_line = {
            "character_count": 0,
            "tail": "",
            "new_basis_element_count": 0,
            "zero_reduction_count": 0,
            "postponed_reduction_count": 0,
            "hilbert_criterion_count": 0,
        }

        def read_until_marker():
            try:
                read_character = getattr(self._process.stdout, "read", None)
                if callable(read_character):
                    buffered = []
                    line_truncated = False
                    while True:
                        character = read_character(1)
                        if character == "":
                            if line_truncated:
                                with partial_lock:
                                    completed = dict(partial_line)
                                received.put((
                                    "truncated_native_line", completed))
                            elif buffered:
                                received.put(("line", "".join(buffered)))
                            received.put(("line", ""))
                            return
                        if character == "\n":
                            line = None if line_truncated else \
                                "".join(buffered) + "\n"
                            buffered.clear()
                            with partial_lock:
                                completed = dict(partial_line)
                                partial_line["character_count"] = 0
                                partial_line["tail"] = ""
                                partial_line["new_basis_element_count"] = 0
                                partial_line["zero_reduction_count"] = 0
                                partial_line["postponed_reduction_count"] = 0
                                partial_line["hilbert_criterion_count"] = 0
                            if line_truncated:
                                received.put((
                                    "truncated_native_line", completed))
                            else:
                                received.put(("line", line))
                            line_truncated = False
                            if line is not None and line.rstrip("\n") == expected:
                                return
                            continue
                        if not line_truncated:
                            if len(buffered) < \
                                    _MAX_WORKER_PROTOCOL_LINE_CHARACTERS:
                                buffered.append(character)
                            else:
                                # A native Singular protocol line can contain
                                # millions of tokens before its newline.  The
                                # rolling tail and counters below retain its
                                # operational content without an unbounded
                                # Python list or a giant terminal event.
                                buffered.clear()
                                line_truncated = True
                        with partial_lock:
                            partial_line["character_count"] += 1
                            partial_line["tail"] = (
                                partial_line["tail"] + character)[-512:]
                            if character == "s":
                                partial_line[
                                    "new_basis_element_count"] += 1
                            elif character == "-":
                                partial_line["zero_reduction_count"] += 1
                            elif character == ".":
                                partial_line[
                                    "postponed_reduction_count"] += 1
                            elif character == "h":
                                partial_line[
                                    "hilbert_criterion_count"] += 1
                while True:
                    line = self._process.stdout.readline()
                    received.put(("line", line))
                    if line == "" or line.rstrip("\n") == expected:
                        return
            except Exception as exc:
                received.put(("error", exc))

        reader = threading.Thread(
            target=read_until_marker,
            name="autotqft-proposer-protocol-reader",
            daemon=True)
        reader.start()
        event_ordinal = first_event_ordinal
        last_worker_message = None
        last_worker_stage = None
        reported_partial_count = 0
        reported_native_counts = (0, 0, 0, 0)
        silent_since = time.perf_counter_ns()
        while True:
            now = time.perf_counter_ns()
            elapsed = (
                now - started_nanoseconds
                if started_nanoseconds is not None else 0)
            silence_interval = _progress_silence_interval_ns(elapsed)
            wait_nanoseconds = max(
                0, silence_interval - (now - silent_since))
            if progress_observer is None:
                kind, payload = received.get()
            else:
                try:
                    kind, payload = received.get(
                        timeout=wait_nanoseconds / _NS_PER_SECOND)
                except queue.Empty:
                    # ``poll() is None`` establishes only that the process has
                    # not exited.  It does not claim mathematical progress, a
                    # live solver queue, or eventual termination.
                    worker_present = self._process.poll() is None
                    if worker_present:
                        now = time.perf_counter_ns()
                        elapsed = (
                            now - started_nanoseconds
                            if started_nanoseconds is not None else 0)
                        silence_seconds = (
                            now - silent_since) // _NS_PER_SECOND
                        message = (
                            "worker process remains present; response pending "
                            "after %d seconds without a protocol line" %
                            silence_seconds)
                        if last_worker_message is not None:
                            message += "; last confirmed worker message: " + \
                                last_worker_message
                        with partial_lock:
                            partial_count = partial_line["character_count"]
                            partial_tail = partial_line["tail"]
                            native_counts = (
                                partial_line["new_basis_element_count"],
                                partial_line["zero_reduction_count"],
                                partial_line["postponed_reduction_count"],
                                partial_line["hilbert_criterion_count"],
                            )
                        partial_delta = max(
                            0, partial_count - reported_partial_count)
                        if partial_delta:
                            event_kind = "WORKER_NATIVE_PROTOCOL_PROGRESS"
                            message, singular_native_observation = \
                                _singular_native_progress_payload(
                                    partial_count=partial_count,
                                    partial_tail=partial_tail,
                                    native_counts=native_counts,
                                    reported_partial_count=
                                        reported_partial_count,
                                    reported_native_counts=
                                        reported_native_counts,
                                    last_worker_message=last_worker_message,
                                    last_worker_stage=last_worker_stage,
                                    line_completed=False)
                            reported_partial_count = partial_count
                            reported_native_counts = native_counts
                        else:
                            event_kind = "WORKER_RESPONSE_PENDING"
                            singular_native_observation = None
                        progress_observer = self._emit_progress(
                            progress_observer,
                            self._progress_event(
                                event_kind=event_kind,
                                event_ordinal=event_ordinal,
                                elapsed_nanoseconds=elapsed,
                                message=message,
                                singular_native_observation=
                                    singular_native_observation,
                                **progress_context))
                        event_ordinal += 1
                        silent_since = now
                    if progress_observer is None or not worker_present:
                        kind, payload = received.get()
                    else:
                        continue
            if kind == "error":
                raise payload
            if kind == "truncated_native_line":
                self._telemetry["worker_protocol_log_line_count"] += 1
                partial_count = payload["character_count"]
                partial_tail = payload["tail"]
                native_counts = (
                    payload["new_basis_element_count"],
                    payload["zero_reduction_count"],
                    payload["postponed_reduction_count"],
                    payload["hilbert_criterion_count"],
                )
                partial_delta = max(
                    0, partial_count - reported_partial_count)
                if progress_context is not None and partial_delta:
                    message, singular_native_observation = \
                        _singular_native_progress_payload(
                            partial_count=partial_count,
                            partial_tail=partial_tail,
                            native_counts=native_counts,
                            reported_partial_count=reported_partial_count,
                            reported_native_counts=reported_native_counts,
                            last_worker_message=last_worker_message,
                            last_worker_stage=last_worker_stage,
                            line_completed=True)
                    elapsed = (
                        time.perf_counter_ns() - started_nanoseconds
                        if started_nanoseconds is not None else 0)
                    progress_observer = self._emit_progress(
                        progress_observer,
                        self._progress_event(
                            event_kind="WORKER_NATIVE_PROTOCOL_PROGRESS",
                            event_ordinal=event_ordinal,
                            elapsed_nanoseconds=elapsed,
                            message=message,
                            singular_native_observation=
                                singular_native_observation,
                            **progress_context))
                    event_ordinal += 1
                reported_partial_count = 0
                reported_native_counts = (0, 0, 0, 0)
                silent_since = time.perf_counter_ns()
                continue
            line = payload
            if line == "":
                raise CausalProposalCampaignUnavailable(
                    "persistent proposer worker ended before its response")
            value = line.rstrip("\n")
            if value == expected:
                if progress_context is not None:
                    elapsed = (
                        time.perf_counter_ns() - started_nanoseconds
                        if started_nanoseconds is not None else 0)
                    self._emit_progress(
                        progress_observer,
                        self._progress_event(
                            event_kind="REQUEST_RESPONSE_RECEIVED",
                            event_ordinal=event_ordinal,
                            elapsed_nanoseconds=elapsed,
                            message=None,
                            **progress_context))
                reader.join()
                return
            self._telemetry["worker_protocol_log_line_count"] += 1
            try:
                observed_stage = \
                    SINGULAR_TELEMETRY.parse_stage_protocol_line(value)
            except Exception:
                # A malformed optional observation stays an ordinary retained
                # worker message and cannot poison the scientific request.
                observed_stage = None
            if observed_stage is not None:
                last_worker_stage = observed_stage
            else:
                last_worker_message = value
            reported_partial_count = 0
            reported_native_counts = (0, 0, 0, 0)
            silent_since = time.perf_counter_ns()
            elapsed = (
                silent_since - started_nanoseconds
                if started_nanoseconds is not None else 0)
            progress_observer = self._emit_progress(
                progress_observer,
                    self._progress_event(
                        event_kind="WORKER_PROGRESS",
                        event_ordinal=event_ordinal,
                        elapsed_nanoseconds=elapsed,
                        message=value,
                        singular_exact_gb_stage=observed_stage,
                        **progress_context))
            event_ordinal += 1

    def _abort(self):
        process = self._process
        self._process = None
        if process is not None and process.poll() is None:
            try:
                process.kill()
                process.wait()
            except OSError:
                pass
        if self._temporary is not None:
            self._temporary.cleanup()
            self._temporary = None

    def _worker_exit_observation(self):
        """Capture one already-available worker wait status and exact stderr.

        This is operational evidence only.  A live worker whose stdout closed
        without an available wait status is killed by ``_abort`` but is not
        relabelled as an observed process exit.
        """
        process = self._process
        if process is None:
            return None
        returncode = process.poll()
        if returncode is None:
            try:
                returncode = process.wait(timeout=0.05)
            except subprocess.TimeoutExpired:
                return None
        try:
            with open(self._stderr_path, "rb") as handle:
                stderr_raw = handle.read()
        except OSError:
            return None
        if returncode < 0:
            wait_status_kind = "SIGNAL"
            exit_code = None
            signal_number = -returncode
        else:
            wait_status_kind = "EXIT_CODE"
            exit_code = returncode
            signal_number = None
        return {
            "producer_session_id": self._session_id,
            "request_ordinal": self._request_ordinal,
            "wait_status_kind": wait_status_kind,
            "process_returncode": returncode,
            "exit_code": exit_code,
            "signal_number": signal_number,
            "stderr_raw": stderr_raw,
        }

    def _poison(self, detail, exc=None):
        if not self._poisoned:
            self._poisoned = True
            self._telemetry["worker_poison_count"] += 1
        worker_exit = self._worker_exit_observation()
        self._abort()
        error = CausalProposalCampaignUnavailable(
            detail, worker_exit=worker_exit)
        if exc is None:
            raise error
        raise error from exc

    def _require_live(self):
        if self._closed:
            raise CausalProposalCampaignRejected(
                "persistent proposer worker is already closed")
        if self._poisoned or self._process is None:
            raise CausalProposalCampaignUnavailable(
                "persistent proposer worker is poisoned or unavailable")

    def execute(
            self, mode, input_raw, *, dispatch_observer=None,
            progress_observer=None):
        """Execute one complete direct F or R proposal request."""
        self._require_live()
        if mode not in _MODES:
            raise CausalProposalCampaignRejected(
                "persistent proposer supports direct scalar F/R only")
        try:
            input_document = ADAPTER._exact_spec(
                input_raw, "persistent proposer input")
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalProposalCampaignRejected(
                "persistent proposer input is not exact spec@v3") from exc
        if dispatch_observer is not None and not callable(dispatch_observer):
            raise CausalProposalCampaignRejected(
                "persistent proposer dispatch observer is not callable")
        if progress_observer is not None and not callable(progress_observer):
            raise CausalProposalCampaignRejected(
                "persistent proposer progress observer is not callable")
        self._request_ordinal += 1
        request_id = "request-%06d" % self._request_ordinal
        request_directory = os.path.join(self._root, request_id)
        input_path = os.path.join(request_directory, "input.spec.json")
        output_path = os.path.join(request_directory, "proposal-result.json")
        transport_started = time.perf_counter_ns()
        try:
            os.mkdir(request_directory)
            with open(input_path, "xb") as handle:
                handle.write(input_raw)
            self._telemetry["temporary_input_file_write_count"] += 1
            self._telemetry["temporary_input_byte_count"] += len(input_raw)
            self._telemetry["request_transport_write_elapsed_ns"] += (
                time.perf_counter_ns() - transport_started)
            if dispatch_observer is not None:
                dispatch_observer()
            progress_context = {
                "request_id": request_id,
                "mode": mode,
            }
            command = {
                "schema": COMMAND_SCHEMA,
                "command": "propose",
                "request_id": request_id,
                "mode": mode,
                "input_path": input_path,
                "output_path": output_path,
            }
            roundtrip_started = time.perf_counter_ns()
            self._process.stdin.write(CI.canonical_json(command) + "\n")
            self._process.stdin.flush()
            progress_observer = self._emit_progress(
                progress_observer,
                self._progress_event(
                    event_kind="REQUEST_DISPATCHED",
                    event_ordinal=1,
                    elapsed_nanoseconds=(
                        time.perf_counter_ns() - roundtrip_started),
                    message=None,
                    **progress_context))
            self._read_marker(
                "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT " + request_id,
                progress_observer=progress_observer,
                progress_context=progress_context,
                first_event_ordinal=2,
                started_nanoseconds=roundtrip_started)
            self._telemetry["proposal_roundtrip_elapsed_ns"] += (
                time.perf_counter_ns() - roundtrip_started)
            read_started = time.perf_counter_ns()
            with open(output_path, "rb") as handle:
                output_raw = handle.read()
            self._telemetry["result_transport_read_elapsed_ns"] += (
                time.perf_counter_ns() - read_started)
            self._telemetry["temporary_output_file_read_count"] += 1
            self._telemetry["temporary_output_byte_count"] += len(output_raw)
        except (
                AttributeError, BrokenPipeError, OSError, ValueError,
                CausalProposalCampaignUnavailable) as exc:
            self._poison(
                "persistent proposer failed during one request", exc)
        finally:
            cleanup_started = time.perf_counter_ns()
            if os.path.isdir(request_directory):
                shutil.rmtree(request_directory)
                self._telemetry["request_directory_cleanup_count"] += 1
            self._telemetry["request_cleanup_elapsed_ns"] += (
                time.perf_counter_ns() - cleanup_started)
        try:
            output = CI.loads_exact_json(output_raw.decode("utf-8"))
            if CI.canonical_bytes(output) != output_raw:
                raise ValueError("persistent proposer output is not canonical")
            ADAPTER._validate_category_output(output, mode, input_document)
        except (KeyError, TypeError, UnicodeDecodeError, ValueError) as exc:
            self._poison(
                "persistent proposer emitted an invalid exact result", exc)
        self._telemetry["request_count"] += 1
        self._telemetry["sealed_request_count"] += 1
        self._telemetry["last_sealed_request_ordinal"] = self._request_ordinal
        self._telemetry[mode + "_request_count"] += 1
        self._telemetry["raw_engine_candidates_seen"] += output[
            "raw_engine_candidates_seen"]
        return output

    def close(self):
        if self._closed:
            return
        self._closed = True
        if self._poisoned or self._process is None:
            self._abort()
            return
        request_id = "close-%06d" % (self._request_ordinal + 1)
        command = {
            "schema": COMMAND_SCHEMA,
            "command": "close",
            "request_id": request_id,
            "mode": None,
            "input_path": None,
            "output_path": None,
        }
        try:
            self._process.stdin.write(CI.canonical_json(command) + "\n")
            self._process.stdin.flush()
            self._read_marker(
                "AUTOTQFT_PROPOSAL_CAMPAIGN_CLOSED " + request_id)
            if self._process.wait() != 0:
                raise CausalProposalCampaignUnavailable(
                    "persistent proposer worker did not close cleanly")
        except (AttributeError, BrokenPipeError, OSError, ValueError) as exc:
            self._poison(
                "persistent proposer worker could not close cleanly", exc)
        finally:
            self._abort()

    def __enter__(self):
        self._require_live()
        return self

    def __exit__(self, exc_type, _exc, _traceback):
        if exc_type is not None:
            self._abort()
            self._closed = True
            return False
        self.close()
        return False
