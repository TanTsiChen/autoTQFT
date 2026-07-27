"""Local Kac driver (Schellekens' Kac program) -- a DEVELOPMENT-TIME external-source
capture tool, NOT a runtime dependency, and NOT redistributed with this repo.

Kac is third-party software (Bert Schellekens, NIKHEF; https://www.nikhef.nl/~t58/kac.html); we
do not have the right to bundle it. It is invoked from a LOCAL copy -- set the KAC_BIN
environment variable to your Kac executable -- to query modular data for a versioned finite
manifest. `gen_kac_reference.py` writes two different artifacts: an immutable source capture
containing only what Kac actually printed, and a separately linked validation-derived artifact
containing our exactification and checks. Missing fields are never backfilled into the source
capture. Runtime regression reads committed data, never this binary, so nothing here is a
verification dependency (ADR 0006).

macOS note: a downloaded Kac binary may be SIGKILLed as an unsigned quarantined
file. KAC_BIN is immutable source evidence: this driver copies it to a private
temporary execution directory and clears quarantine/ad-hoc-signs only that
ephemeral copy.

Protocol (from the Kac manual, driven over a pty): interactive '>' prompt;
  Algebra <T> <rank> <level>   create the affine CFT (T in A..G; e.g. `Algebra A 1 1` = SU(2)_1)
  Display                      label / Dynkin / real weight / RATIONAL conformal weight (Wts.)
  S                            print the upper triangle of S
  Fusion                       print commutative fusion-product rows
  Browse Central charge        print c
  Quit

Transport framing waits for Kac's actual prompt/process-exit boundary. The
optional KAC_COMMAND_WATCHDOG_SECONDS value is operational only and defaults to
0 (disabled); expiry rejects the complete observation rather than returning a
truncated transcript.
"""
import atexit
import hashlib
import math
import os
import platform
import re
import shutil
import subprocess
import tempfile
import threading

_BIN = os.environ.get("KAC_BIN")
_RUN_BIN = None
_RUN_ROOT = None
_SOURCE_SHA256 = None
_RUN_LOCK = threading.Lock()


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _cleanup_execution_copy():
    global _RUN_BIN, _RUN_ROOT
    root = _RUN_ROOT
    _RUN_BIN = None
    _RUN_ROOT = None
    if root:
        shutil.rmtree(root, ignore_errors=True)


atexit.register(_cleanup_execution_copy)


def _prepare_execution_copy(
        source, command_runner=subprocess.run, platform_name=None,
        temp_parent=None):
    """Create a runnable private copy while proving the source stayed unchanged.

    The returned tuple is ``(execution_path, temporary_root, source_sha256)``.
    Callers own the temporary root. ``command_runner`` and ``platform_name`` are
    injectable so the source-immutability contract can be tested without
    invoking host signing tools.
    """
    if not source or not os.path.isfile(source):
        raise FileNotFoundError("KAC_BIN is not a file")
    source = os.path.realpath(source)
    before = _sha256(source)
    root = tempfile.mkdtemp(
        prefix="autotqft-kac-exec-", dir=temp_parent)
    target = os.path.join(root, "Kac8")
    try:
        shutil.copyfile(source, target)
        os.chmod(target, 0o700)
        system = platform.system() if platform_name is None else platform_name
        if system == "Darwin":
            command_runner(
                ["xattr", "-c", target],
                capture_output=True, check=True)
            command_runner(
                ["codesign", "--force", "-s", "-", target],
                capture_output=True, check=True)
        if _sha256(source) != before:
            raise RuntimeError(
                "KAC_BIN source bytes changed while preparing execution copy")
        return target, root, before
    except BaseException:
        shutil.rmtree(root, ignore_errors=True)
        raise


def _runnable():
    """True iff immutable KAC_BIN has a prepared private execution copy."""
    global _RUN_BIN, _RUN_ROOT, _SOURCE_SHA256
    if _RUN_BIN and os.path.isfile(_RUN_BIN):
        return True
    if not _BIN or not os.path.isfile(_BIN):
        return False
    with _RUN_LOCK:
        if _RUN_BIN and os.path.isfile(_RUN_BIN):
            return True
        try:
            run_bin, run_root, source_sha = _prepare_execution_copy(_BIN)
        except Exception:                                              # noqa: BLE001
            return False
        _RUN_BIN = run_bin
        _RUN_ROOT = run_root
        _SOURCE_SHA256 = source_sha
        return True


def _watchdog_seconds(value):
    """Normalize the optional transport watchdog; zero disables it."""
    try:
        seconds = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "Kac command watchdog must be a finite nonnegative number") from exc
    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError(
            "Kac command watchdog must be a finite nonnegative number")
    return None if seconds == 0 else seconds


def _response_complete(command, payload, child_closed=False):
    """Return whether Kac reached the protocol boundary for ``command``."""
    normalized = payload.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    stripped = normalized.rstrip(b" \t")
    if command == "Quit":
        return child_closed
    ordinary_prompt = stripped == b">" or stripped.endswith(b"\n>")
    if command == "Browse Central charge":
        return (
            ordinary_prompt or
            re.search(
                rb"\(OK/Explain/Auto/Help\):\s*$", normalized) is not None)
    return ordinary_prompt


def _run_session(cmds, per_cmd=0):
    """Drive Kac over a pty and return complete protocol-framed output.

    ``per_cmd`` is an operational transport watchdog.  Zero disables it.
    A watchdog expiry, broken protocol boundary, or failed write rejects the
    whole observation instead of returning a possibly truncated transcript.
    """
    if not _runnable():
        return None
    run_bin = _RUN_BIN
    watchdog = _watchdog_seconds(per_cmd)
    pid = None
    fd = None
    try:
        import pty
        import select
        import time
        import struct
        import fcntl
        import termios
        pid, fd = pty.fork()
        if pid == 0:                                                    # child: run Kac in the pty
            os.environ["TERM"] = "xterm"
            os.execv(run_bin, [run_bin])
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 80, 200, 0, 0))

        def rd(command):
            """Read through Kac's response terminator, not through an idle gap."""
            payload = b""
            started = time.monotonic()
            while True:
                if _response_complete(command, payload):
                    return payload, True
                wait = 0.1
                if watchdog is not None:
                    remaining = watchdog - (time.monotonic() - started)
                    if remaining <= 0:
                        return payload, False
                    wait = min(wait, remaining)
                r, _, _ = select.select([fd], [], [], wait)
                if r:
                    try:
                        d = os.read(fd, 65536)
                    except OSError:
                        return (
                            payload,
                            _response_complete(
                                command, payload, child_closed=True))
                    if not d:
                        return (
                            payload,
                            _response_complete(
                                command, payload, child_closed=True))
                    payload += d

        _, ready = rd(None)                                            # startup banner
        if not ready:
            return None
        out = b""
        for cmd in cmds:
            try:
                os.write(fd, (cmd + "\n").encode())
            except OSError:
                return None
            response, complete = rd(cmd)
            if not complete:
                return None
            out += response
        return out.decode("utf-8", "replace")
    except Exception:                                                  # noqa: BLE001
        return None
    finally:
        if pid:
            try:
                os.kill(pid, 9)
            except OSError:
                pass
            try:
                os.waitpid(pid, 0)
            except OSError:
                pass
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass


SOURCE_PRESENT_PARSED = "SOURCE_PRESENT_PARSED"
SOURCE_FIELD_ABSENT = "SOURCE_FIELD_ABSENT"
SOURCE_PARSE_UNRESOLVED = "SOURCE_PARSE_UNRESOLVED"
SOURCE_NOT_REQUESTED = "SOURCE_NOT_REQUESTED"
SOURCE_CALL_FAILED = "SOURCE_CALL_FAILED"


_DECIMAL = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?"
_DISPLAY_ROW = re.compile(
    r"^\s*(\d+)\s+(\([^)]*\))\s+(%s)\s+(-?\d+(?:/\d+)?)\s*$" %
    _DECIMAL)
_S_ROW = re.compile(
    r"^\s*S\((\d+),(\d+)\)\s*=\s*(%s)"
    r"(?:\s*\+\s*(%s)\s+i(?:\s+\(phase:\s*(%s)\))?)?\s*$" %
    (_DECIMAL, _DECIMAL, _DECIMAL))
_FUSION_ROW = re.compile(
    r"^\s*\((\d+)\)\s+x\s+\((\d+)\)\s*=\s*(.*?)\s*$")
_FUSION_TERM = re.compile(r"(?:(\d+)\s+x\s+)?\((\d+)\)")


def _normalise_source_transcript(out):
    """Remove operational formatting while preserving Kac's source tokens.

    PTY line endings are normalized to LF. The CPU/memory footer is excluded
    because it varies between equivalent queries and is not scientific source
    data. Kac also inserts blank-only pagination lines nondeterministically in
    long displays; those carry no token or field-boundary meaning and are
    removed. Every nonblank character, token, command marker and within-line
    space is retained.
    """
    text = (out or "").replace("\r\n", "\n").replace("\r", "\n")
    lines = [
        line for line in text.splitlines()
        if line.strip() and not re.match(r"^CPU time used\s+", line)
    ]
    return "\n".join(lines).rstrip("\n") + ("\n" if lines else "")


def _section_lines(transcript, command):
    marker = "> " + command
    lines = transcript.splitlines()
    try:
        start = lines.index(marker) + 1
    except ValueError:
        return None
    end = next(
        (index for index in range(start, len(lines))
         if lines[index].startswith("> ")),
        len(lines))
    return lines[start:end]


def _parse_fusion_terms(text):
    parts = re.split(r"\s+\+\s+", text.strip())
    if not parts or parts == [""]:
        return None
    terms = []
    for part in parts:
        match = _FUSION_TERM.fullmatch(part.strip())
        if match is None:
            return None
        terms.append({
            "multiplicity": int(match.group(1) or "1"),
            "label": int(match.group(2)),
        })
    return terms


def _field_state(requested, section_seen, parsed_count, expected_count,
                 unparsed_count=0):
    if not requested:
        return SOURCE_NOT_REQUESTED
    if not section_seen or parsed_count == 0:
        return SOURCE_FIELD_ABSENT
    if unparsed_count or (
            expected_count is not None and parsed_count != expected_count):
        return SOURCE_PARSE_UNRESOLVED
    return SOURCE_PRESENT_PARSED


def parse_source_output(out, include_full_data):
    """Parse one Kac transcript without exactifying or completing its fields.

    Returned rational and decimal quantities remain source tokens. Integer
    indices and multiplicities are lossless parses backed by the retained raw
    lines and normalized transcript.
    """
    if out is None:
        return {
            "capture_status": SOURCE_CALL_FAILED,
            "normalized_transcript": None,
            "normalized_transcript_sha256": None,
            "requested_fields": (
                ["header", "display", "central_charge", "s_matrix", "fusion"]
                if include_full_data
                else ["header", "display", "central_charge"]),
            "fields": {
                field: {"state": SOURCE_CALL_FAILED}
                for field in (
                    "header", "display", "central_charge",
                    "s_matrix", "fusion")
            },
        }

    transcript = _normalise_source_transcript(out)
    digest = hashlib.sha256(transcript.encode("utf-8")).hexdigest()
    requested = {
        "header": True,
        "display": True,
        "central_charge": True,
        "s_matrix": bool(include_full_data),
        "fusion": bool(include_full_data),
    }

    header_match = re.search(
        r"^CFT\s+(.+?);\s+(\d+)\s+primar(?:y|ies)"
        r"(?:\s+\((\d+)\s+simple currents?\))?\s*$",
        transcript, re.MULTILINE)
    n_primaries = int(header_match.group(2)) if header_match else None
    header = {
        "state": (
            SOURCE_PRESENT_PARSED if header_match
            else SOURCE_FIELD_ABSENT),
    }
    if header_match:
        header.update({
            "cft_token": header_match.group(1),
            "n_primaries": n_primaries,
            "n_simple_currents": (
                int(header_match.group(3))
                if header_match.group(3) is not None else None),
            "raw_line": header_match.group(0),
        })

    display_section = _section_lines(transcript, "Display")
    display_rows = []
    display_unparsed = []
    for line in display_section or []:
        if (
                not line.strip() or
                re.match(r"^\s*(?:L\.|Lbl\.)\s+.*\bWts\.\s*$", line)
        ):
            continue
        match = _DISPLAY_ROW.fullmatch(line)
        if match is None:
            display_unparsed.append(line)
            continue
        display_rows.append({
            "label": int(match.group(1)),
            "dynkin_label_token": match.group(2),
            "weight_decimal_token": match.group(3),
            "conformal_weight_token": match.group(4),
            "raw_line": line,
        })
    display = {
        "state": _field_state(
            True, display_section is not None, len(display_rows),
            n_primaries, len(display_unparsed)),
        "rows": display_rows,
        "unparsed_lines": display_unparsed,
    }
    if (
            display["state"] == SOURCE_PRESENT_PARSED and
            [row["label"] for row in display_rows] !=
            list(range(n_primaries or 0))
    ):
        display["state"] = SOURCE_PARSE_UNRESOLVED

    central_matches = list(re.finditer(
        r"^Central charge\s+(%s)\s*$" % _DECIMAL,
        transcript, re.MULTILINE))
    central = {
        "state": (
            SOURCE_PRESENT_PARSED if len(central_matches) == 1
            else SOURCE_FIELD_ABSENT if not central_matches
            else SOURCE_PARSE_UNRESOLVED),
    }
    if central_matches:
        central.update({
            "token": central_matches[0].group(1),
            "raw_line": central_matches[0].group(0),
            "n_matching_lines": len(central_matches),
        })

    s_section = _section_lines(transcript, "S")
    s_entries = []
    s_unparsed = []
    for line in s_section or []:
        if not line.strip():
            continue
        match = _S_ROW.fullmatch(line)
        if match is None:
            s_unparsed.append(line)
            continue
        s_entries.append({
            "row": int(match.group(1)),
            "column": int(match.group(2)),
            "real_token": match.group(3),
            "imag_token": match.group(4) or "0",
            "phase_token": match.group(5),
            "raw_line": line,
        })
    expected_triangle = (
        n_primaries * (n_primaries + 1) // 2
        if n_primaries is not None else None)
    s_matrix = {
        "state": _field_state(
            requested["s_matrix"], s_section is not None, len(s_entries),
            expected_triangle, len(s_unparsed)),
        "storage": "upper_triangle_as_printed",
        "entries": s_entries,
        "unparsed_lines": s_unparsed,
    }
    if any(
            entry["row"] > entry["column"] or
            (n_primaries is not None and entry["column"] >= n_primaries)
            for entry in s_entries):
        s_matrix["state"] = SOURCE_PARSE_UNRESOLVED

    fusion_section = _section_lines(transcript, "Fusion")
    fusion_rows = []
    fusion_unparsed = []
    fusion_logical_lines = []
    for line in fusion_section or []:
        if not line.strip():
            continue
        if re.match(r"^\s*\(\d+\)\s+x\s+\(\d+\)\s*=", line):
            fusion_logical_lines.append({
                "text": line,
                "raw_lines": [line],
            })
        elif (
                line.lstrip().startswith("+") and
                fusion_logical_lines
        ):
            fusion_logical_lines[-1]["text"] += " " + line.strip()
            fusion_logical_lines[-1]["raw_lines"].append(line)
        else:
            fusion_unparsed.append(line)
    for logical in fusion_logical_lines:
        match = _FUSION_ROW.fullmatch(logical["text"])
        terms = _parse_fusion_terms(match.group(3)) if match else None
        if match is None or terms is None:
            fusion_unparsed.extend(logical["raw_lines"])
            continue
        fusion_rows.append({
            "left": int(match.group(1)),
            "right": int(match.group(2)),
            "terms": terms,
            "raw_lines": logical["raw_lines"],
        })
    fusion = {
        "state": _field_state(
            requested["fusion"], fusion_section is not None,
            len(fusion_rows), expected_triangle, len(fusion_unparsed)),
        "storage": "commutative_pairs_as_printed",
        "rows": fusion_rows,
        "unparsed_lines": fusion_unparsed,
    }
    if any(
            row["left"] > row["right"] or
            (n_primaries is not None and (
                row["right"] >= n_primaries or
                any(term["label"] >= n_primaries for term in row["terms"])))
            for row in fusion_rows):
        fusion["state"] = SOURCE_PARSE_UNRESOLVED

    fields = {
        "header": header,
        "display": display,
        "central_charge": central,
        "s_matrix": s_matrix,
        "fusion": fusion,
    }
    states = [fields[name]["state"] for name, flag in requested.items() if flag]
    capture_status = (
        "SOURCE_CAPTURE_COMPLETE"
        if states and all(state == SOURCE_PRESENT_PARSED for state in states)
        else "SOURCE_CAPTURE_HAS_ABSENT_FIELD"
        if SOURCE_FIELD_ABSENT in states
        else SOURCE_PARSE_UNRESOLVED)
    return {
        "capture_status": capture_status,
        "normalized_transcript": transcript,
        "normalized_transcript_sha256": digest,
        "transcript_normalization": (
            "PTY CRLF/CR converted to LF; blank-only pagination lines and "
            "operational CPU/memory footer removed; final LF canonicalized"),
        "requested_fields": [
            name for name, flag in requested.items() if flag],
        "fields": fields,
    }


def _parse_c(out):
    parsed = parse_source_output(out, include_full_data=False)
    field = parsed["fields"]["central_charge"]
    return (
        float(field["token"])
        if field["state"] == SOURCE_PRESENT_PARSED else None)


def _parse_weights(out):
    import sympy
    parsed = parse_source_output(out, include_full_data=False)
    field = parsed["fields"]["display"]
    if field["state"] != SOURCE_PRESENT_PARSED:
        return None
    return [
        sympy.Rational(row["conformal_weight_token"])
        for row in field["rows"]]


def _parse_qdims(out):
    """Quantum dimensions d_a = S(0,a)/S(0,0) from Kac's `S` command (row 0 is real positive)."""
    parsed = parse_source_output(out, include_full_data=True)
    field = parsed["fields"]["s_matrix"]
    if field["state"] != SOURCE_PRESENT_PARSED:
        return None
    row0 = {
        entry["column"]: float(entry["real_token"])
        for entry in field["entries"]
        if entry["row"] == 0 and float(entry["imag_token"]) == 0.0
    }
    if 0 not in row0 or abs(row0[0]) < 1e-12:
        return None
    return [row0[a] / row0[0] for a in sorted(row0)] or None


def capture_source_record(algtype, rank, level, include_full_data):
    """Capture exactly the requested Kac source fields for one WZW query."""
    commands = [
        "Algebra %s %d %d" % (algtype, rank, level),
        "Display",
    ]
    if include_full_data:
        commands.extend(["S", "Fusion"])
    commands.extend(["Browse Central charge", "OK", "Quit"])
    out = _run_session(
        commands,
        per_cmd=os.environ.get("KAC_COMMAND_WATCHDOG_SECONDS", "0"))
    record = parse_source_output(out, include_full_data)
    record["query"] = {
        "family": "single_factor_affine_wzw",
        "algebra_type": algtype,
        "lie_rank": rank,
        "level": level,
    }
    record["source_binary_sha256"] = _SOURCE_SHA256
    return record


def modular_data(algtype, rank, level):
    """Compatibility projection from a full source capture.

    This tuple is validation glue, not a source-record schema.
    """
    import sympy
    record = capture_source_record(
        algtype, rank, level, include_full_data=True)
    fields = record["fields"]
    if (
            fields["central_charge"]["state"] != SOURCE_PRESENT_PARSED or
            fields["display"]["state"] != SOURCE_PRESENT_PARSED or
            fields["s_matrix"]["state"] != SOURCE_PRESENT_PARSED):
        return (None, None, None)
    row0 = {
        entry["column"]: float(entry["real_token"])
        for entry in fields["s_matrix"]["entries"]
        if entry["row"] == 0 and float(entry["imag_token"]) == 0.0
    }
    if 0 not in row0 or abs(row0[0]) < 1e-12:
        qdims = None
    else:
        qdims = [row0[index] / row0[0] for index in sorted(row0)]
    return (
        float(fields["central_charge"]["token"]),
        [sympy.Rational(row["conformal_weight_token"])
         for row in fields["display"]["rows"]],
        qdims,
    )


def central_charge(algtype, rank, level):
    """Kac's central charge for the affine CFT (algtype, rank, level) as a float, or None."""
    record = capture_source_record(
        algtype, rank, level, include_full_data=False)
    field = record["fields"]["central_charge"]
    return (
        float(field["token"])
        if field["state"] == SOURCE_PRESENT_PARSED else None)


def conformal_weights(algtype, rank, level):
    """The EXACT (rational) conformal weights h of the primaries, as sympy Rationals, from the
    `Wts.` column of Kac's `Display`. Topological twists are theta = exp(2 pi i h). None on
    failure."""
    import sympy
    record = capture_source_record(
        algtype, rank, level, include_full_data=False)
    field = record["fields"]["display"]
    if field["state"] != SOURCE_PRESENT_PARSED:
        return None
    return [
        sympy.Rational(row["conformal_weight_token"])
        for row in field["rows"]]


def twists(algtype, rank, level):
    """Topological twists theta_a = exp(2 pi i h_a) from Kac's exact conformal weights, or None."""
    import sympy
    hs = conformal_weights(algtype, rank, level)
    if hs is None:
        return None
    return [sympy.exp(2 * sympy.I * sympy.pi * h) for h in hs]


def available():
    """True iff a local Kac (KAC_BIN) runs here (test: SU(2)_1 -> c = 1)."""
    c = central_charge("A", 1, 1)
    return c is not None and abs(c - 1.0) < 1e-9


if __name__ == "__main__":
    if not _BIN:
        print("KAC_BIN is not set. Kac is Schellekens' software, kept LOCAL and not bundled.")
        print("Set KAC_BIN to your local Kac executable to use this dev-time generator driver.")
    else:
        print("Kac (KAC_BIN=%s) available:" % _BIN, available())
        for (t, r, l, name) in [("A", 1, 1, "SU(2)_1"), ("G", 2, 1, "(G2)_1"), ("A", 1, 2, "SU(2)_2")]:
            print("  Algebra %s %d %d (%s): c=%s  h=%s" % (
                t, r, l, name, central_charge(t, r, l), conformal_weights(t, r, l)))
