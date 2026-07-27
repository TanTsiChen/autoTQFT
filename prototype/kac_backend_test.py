"""Source-integrity regressions for the local Kac external-database driver."""
import hashlib
import os
import shutil
import tempfile

import kac_backend as KAC


def _sha(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        digest.update(handle.read())
    return digest.hexdigest()


def main():
    assert KAC._watchdog_seconds(0) is None
    assert KAC._watchdog_seconds("0") is None
    assert KAC._watchdog_seconds(7) == 7
    for invalid in (-1, float("inf"), "not-a-number"):
        try:
            KAC._watchdog_seconds(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid Kac watchdog was accepted")
    assert KAC._response_complete(None, b"banner\r\n> ")
    assert not KAC._response_complete("S", b"S(0,0) = 1\r\n")
    assert KAC._response_complete("S", b"S(0,0) = 1\r\n> ")
    assert KAC._response_complete(
        "Browse Central charge",
        b"Central charge 1\r\n(OK/Explain/Auto/Help):")
    assert not KAC._response_complete("Quit", b"CPU time used 1")
    assert KAC._response_complete(
        "Quit", b"CPU time used 1", child_closed=True)

    with tempfile.TemporaryDirectory() as temporary:
        source = os.path.join(temporary, "official-Kac8")
        with open(source, "wb") as handle:
            handle.write(b"immutable-official-kac-bytes")
        os.chmod(source, 0o444)
        before = _sha(source)
        calls = []

        def signing_tool(command, capture_output, check):
            assert capture_output is True and check is True
            assert command[0] in {"xattr", "codesign"}
            assert os.path.realpath(command[-1]) != os.path.realpath(source)
            calls.append(list(command))
            if command[0] == "codesign":
                with open(command[-1], "ab") as handle:
                    handle.write(b"-ad-hoc-signature")

        executable, root, source_sha = KAC._prepare_execution_copy(
            source, command_runner=signing_tool,
            platform_name="Darwin", temp_parent=temporary)
        try:
            assert source_sha == before
            assert _sha(source) == before
            assert open(source, "rb").read() == b"immutable-official-kac-bytes"
            assert os.access(executable, os.X_OK)
            assert os.path.commonpath([root, executable]) == root
            assert [command[0] for command in calls] == ["xattr", "codesign"]
            assert _sha(executable) != before
        finally:
            shutil.rmtree(root)

        calls.clear()
        executable, root, source_sha = KAC._prepare_execution_copy(
            source, command_runner=signing_tool,
            platform_name="Linux", temp_parent=temporary)
        try:
            assert source_sha == before
            assert _sha(source) == before
            assert _sha(executable) == before
            assert calls == []
        finally:
            shutil.rmtree(root)

    transcript = (
        "Algebra A 1 2\r\n"
        "CFT A1 level 2; 3 primaries (2 simple currents)\r\n"
        "> Display\r\n"
        " L.  Grnd.  Weights     Wts. \r\n"
        "  0  (0,2)  0.0000000   0    \r\n"
        "  1  (2,0)  0.5000000   1/2  \r\n"
        "  2  (1,1)  0.1875000   3/16 \r\n"
        "> S\r\n"
        "S(0,0) =      0.50000000 \r\n"
        "S(0,1) =      0.50000000 \r\n"
        "S(0,2) =      0.70710678 \r\n"
        "S(1,1) =     -0.25000000 +      0.43301270 i"
        "    (phase:   0.33333)\r\n"
        "S(1,2) =     -0.70710678 \r\n"
        "S(2,2) =      0.00000000 \r\n"
        "> Fusion\r\n"
        "(0) x (0) =  (0) \r\n"
        "(0) x (1) =  (1) \r\n"
        "(0) x (2) =  (2) \r\n"
        "(1) x (1) =  (0) \r\n"
        "(1) x (2) =  (2) \r\n"
        "(2) x (2) =  (0)  + 2 x (1) \r\n"
        "> Browse Central charge\r\n"
        "Central charge              1.500000000000000\r\n"
        "> Quit\r\n"
        "CPU time used       0.01 seconds, Memory allocation 3 MB\r\n"
    )
    parsed = KAC.parse_source_output(transcript, include_full_data=True)
    assert parsed["capture_status"] == "SOURCE_CAPTURE_COMPLETE"
    assert parsed["fields"]["header"]["n_primaries"] == 3
    assert [
        row["conformal_weight_token"]
        for row in parsed["fields"]["display"]["rows"]
    ] == ["0", "1/2", "3/16"]
    assert len(parsed["fields"]["s_matrix"]["entries"]) == 6
    assert parsed["fields"]["s_matrix"]["entries"][3] == {
        "row": 1,
        "column": 1,
        "real_token": "-0.25000000",
        "imag_token": "0.43301270",
        "phase_token": "0.33333",
        "raw_line": (
            "S(1,1) =     -0.25000000 +      0.43301270 i"
            "    (phase:   0.33333)"),
    }
    assert parsed["fields"]["fusion"]["rows"][-1]["terms"] == [
        {"multiplicity": 1, "label": 0},
        {"multiplicity": 2, "label": 1},
    ]
    assert parsed["fields"]["central_charge"]["token"] == (
        "1.500000000000000")
    assert "CPU time used" not in parsed["normalized_transcript"]
    assert len(parsed["normalized_transcript_sha256"]) == 64
    assert "central_charge_exact" not in parsed
    assert "quantum_dims" not in parsed
    paginated = KAC.parse_source_output(
        transcript.replace(
            "  1  (2,0)  0.5000000   1/2  \r\n",
            "  1  (2,0)  0.5000000   1/2  \r\n\r\n"),
        include_full_data=True)
    assert paginated["normalized_transcript"] == parsed[
        "normalized_transcript"]
    assert paginated["normalized_transcript_sha256"] == parsed[
        "normalized_transcript_sha256"]

    metadata = KAC.parse_source_output(
        transcript.replace(
            "> S\r\n" + "\r\n".join([]), "> S\r\n"),
        include_full_data=False)
    assert metadata["fields"]["s_matrix"]["state"] == KAC.SOURCE_NOT_REQUESTED
    assert metadata["fields"]["fusion"]["state"] == KAC.SOURCE_NOT_REQUESTED

    without_s = transcript.replace(
        "> S\r\n"
        "S(0,0) =      0.50000000 \r\n"
        "S(0,1) =      0.50000000 \r\n"
        "S(0,2) =      0.70710678 \r\n"
        "S(1,1) =     -0.25000000 +      0.43301270 i"
        "    (phase:   0.33333)\r\n"
        "S(1,2) =     -0.70710678 \r\n"
        "S(2,2) =      0.00000000 \r\n",
        "> S\r\n")
    absent = KAC.parse_source_output(without_s, include_full_data=True)
    assert absent["fields"]["s_matrix"]["state"] == KAC.SOURCE_FIELD_ABSENT
    assert absent["capture_status"] == "SOURCE_CAPTURE_HAS_ABSENT_FIELD"

    malformed = KAC.parse_source_output(
        transcript.replace(
            "(2) x (2) =  (0)  + 2 x (1)",
            "(2) x (2) =  not-a-fusion-row"),
        include_full_data=True)
    assert malformed["fields"]["fusion"]["state"] == (
        KAC.SOURCE_PARSE_UNRESOLVED)
    assert malformed["fields"]["fusion"]["unparsed_lines"]

    print(
        "kac_backend_test: immutable source, protocol-framed capture, "
        "lossless source tokens, field absence, and private execution copy pass")


if __name__ == "__main__":
    main()
