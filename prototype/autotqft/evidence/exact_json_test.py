"""Exact value/identity bytes and collision-policy regressions."""

import copy
import hashlib
import json
import os
import random
import tempfile
from unittest.mock import patch

import jsonschema

from autotqft.evidence import exact_json as CI, files as FILES


HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIXTURE = os.path.join(HERE, "fixtures", "canonical_identity_v1.json")
SCHEMA = os.path.join(HERE, "schemas", "canonical_identity_v1.schema.json")


def rejects(function, label):
    try:
        function()
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("accepted invalid canonical identity: " + label)


def _quarantine_manifests(directory):
    manifests = []
    if not os.path.isdir(directory):
        return manifests
    for name in sorted(os.listdir(directory)):
        path = os.path.join(directory, name, "manifest.json")
        if os.path.isfile(path):
            manifests.append(CI.loads_exact_json(
                open(path, encoding="utf-8").read()))
    return manifests


def main():
    # Serialization is not needed for exact comparison of decoded source JSON.
    # Keep its type distinctions, Unicode and signed zero behavior.
    atoms = [None, False, True, 0, 1, -1, 2**80, 0.0, -0.0, 1.0, 0.5,
             "e\u0301", "\u00e9", "\udcff", [], {}]
    for left in atoms:
        for right in atoms:
            a, b = {"data": [left]}, {"data": [right]}
            assert CI.same_source_value(a, b) == (CI.source_bytes(a) == CI.source_bytes(b))
    assert CI.same_source_value({"a": 1, "b": [0.5]}, {"b": [0.5], "a": 1})
    for invalid in (float("nan"), float("inf"), (1,), b"bytes", {1: "nonstring key"}):
        assert not CI.same_source_value(invalid, invalid)

    # Source metadata need not already be canonical scientific JSON. Preserve
    # its original Unicode and optional float values without promoting either
    # to exact coordinates or silently normalizing recorded bytes.
    source = b'{"label":"e\\u0301","weight":0.5}'
    assert CI.loads_source_json(source, allow_float=True) == {
        "label": "e\u0301", "weight": 0.5}
    assert CI.loads_source_json(b'{"label":"e\\u0301"}') == {"label": "e\u0301"}
    rejects(lambda: CI.loads_source_json(source), "float in exact source input")
    rejects(lambda: CI.loads_exact_json(source.decode()), "nonexact source as exact input")
    rejects(lambda: CI.reject_floats({"nested": [0, {"weight": 0.5}]}), "nested source float")
    CI.reject_floats({"nested": [0, {"label": "e\u0301"}]})
    diagnostic = {'detail': 'original diagnostic e\u0301 \udcff'}
    assert CI.loads_source_json(CI.source_bytes(diagnostic)) == diagnostic
    for invalid in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":Infinity}',
                    b'{"x":-Infinity}', b'{"x":1e999}', b'{"x":-1e999}',
                    b'{', b'\xff'):
        for allow_float in (False, True):
            rejects(lambda: CI.loads_source_json(invalid, allow_float=allow_float),
                    "malformed/duplicate/nonfinite source JSON")
    controls = json.load(open(FIXTURE, encoding="utf-8"))
    schema = json.load(open(SCHEMA, encoding="utf-8"))
    assert controls["schema"] == "canonical-identity-controls@v1"
    minted = []
    for vector in controls["vectors"]:
        identity = CI.mint_identity(
            vector["domain"], vector["namespace"], vector["payload"])
        jsonschema.validate(identity, schema)
        CI.validate_identity(
            identity,
            expected_domain=vector["domain"],
            expected_namespace=vector["namespace"])
        envelope = CI.canonical_envelope_bytes(
            vector["domain"], vector["namespace"], vector["payload"])
        assert envelope.hex() == vector["canonical_envelope_utf8_hex"]
        assert identity["digest"] == vector["digest"]
        assert identity["id"] == vector["id"]
        assert len(identity["digest"]) == 64
        assert identity["id"].endswith(identity["digest"])
        assert CI.mint_identity(vector["domain"], vector["namespace"],
            vector["payload"], streaming=True) == identity
        CI.validate_identity(identity, expected_domain=vector["domain"],
            expected_namespace=vector["namespace"], streaming=True)
        assert CI.compare_identity_for_write(identity, copy.deepcopy(identity), streaming=True)
        minted.append(identity)

    assert minted[0]["digest"] != minted[1]["digest"]
    same_payload_other_domain = CI.mint_identity(
        "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2",
        "SP",
        controls["vectors"][0]["payload"])
    assert same_payload_other_domain["digest"] != minted[0]["digest"]

    assert CI.compare_identity_for_write(minted[0], copy.deepcopy(minted[0]))
    assert not CI.compare_identity_for_write(minted[0], minted[1])
    assert not CI.compare_identity_for_write(minted[0], minted[1], streaming=True)
    rejects(
        lambda: CI.check_equal_id_content(
            "SP2-sha256-" + "a" * 64, b"first",
            "SP2-sha256-" + "a" * 64, b"second"),
        "equal address with different canonical bytes")

    bad = copy.deepcopy(minted[0])
    bad["payload"]["z"]["a"] = 2
    rejects(lambda: CI.validate_identity(bad), "payload mutation")
    rejects(lambda: CI.validate_identity(bad, streaming=True), "streamed payload mutation")
    bad = copy.deepcopy(minted[0])
    bad["digest"] = "0" * 64
    rejects(lambda: CI.validate_identity(bad), "digest mutation")
    rejects(lambda: CI.validate_identity(bad, streaming=True), "streamed digest mutation")
    bad = copy.deepcopy(minted[0])
    bad["id"] = "SP-" + bad["digest"][:16]
    rejects(lambda: CI.validate_identity(bad), "legacy short identity")
    rejects(lambda: CI.validate_identity(bad, streaming=True), "streamed short identity")
    for expected in ({"expected_domain": "other@v1"}, {"expected_namespace": "OTHER"}):
        rejects(lambda: CI.validate_identity(minted[0], streaming=True, **expected), "streamed profile mismatch")
    rejects(lambda: CI.validate_identity({**minted[0], "extra": 0}, streaming=True), "streamed extra field")

    rejects(
        lambda: CI.canonical_json({"x": 0.5}),
        "floating-point canonical payload")
    # Opaque mathematical labels are not normalized or filtered. Two distinct
    # code-point sequences must survive together, even if visually identical.
    unicode_labels = {"é": 1, "e\u0301": 2}
    assert CI.canonical_json(unicode_labels) == '{"e\u0301":2,"é":1}'
    assert CI.loads_exact_json('{"e\\u0301":2,"é":1}') == unicode_labels
    assert CI.loads_canonical_document(CI.canonical_bytes(unicode_labels)) == unicode_labels
    assert CI.canonical_json({
        "😀": 0,
        "é": 1,
        "a": 2,
    }) == '{"a":2,"é":1,"😀":0}'
    assert CI.canonical_json(
        {"controls": "\b\f\n\r\t\x00\x1f/\u2028\u2029"}
    ) == (
        '{"controls":"\\b\\f\\n\\r\\t\\u0000\\u001f/'
        '\u2028\u2029"}')
    assert CI.canonical_json('"\\\ud7ff\ue000\uffff\U0010ffff') == (
        '"\\"\\\\\ud7ff\ue000\uffff\U0010ffff"')
    for invalid in ("\ud800", "\udfff", "\ud83d\ude00"):
        for value in (invalid, {invalid: 0}, {"nested": [invalid]}):
            rejects(lambda: CI.canonical_bytes(value), "inexact Unicode value/key")
            rejects(lambda: CI.iterative_canonical_bytes(value), "inexact streamed Unicode")
            if invalid != "\ud83d\ude00":  # A JSON surrogate pair decodes to one valid scalar.
                rejects(lambda: CI.loads_exact_json(json.dumps(value)), "inexact decoded Unicode")
    decoded = {"nested": [None, False, True, -7, "é", "😀", list(range(1000))]}
    with patch.object(CI, "canonical_json", side_effect=AssertionError("parser re-encoded input")):
        assert CI.loads_exact_json(json.dumps(decoded)) == decoded
    ascii_value = {"lattice": [list(range(5000))], "other": [None, True, "quote\"\\\n"]}
    with patch.object(CI, "_exact_string", side_effect=AssertionError("ASCII input needs no Unicode traversal")):
        assert CI.loads_exact_json(json.dumps(ascii_value)) == ascii_value
    for value in ("é", "e\u0301", "😀", unicode_labels, r"\u0301", {r"\ud800": ["\x00", "é"]}):
        for ensure_ascii in (False, True):
            assert CI.loads_exact_json(json.dumps(value, ensure_ascii=ensure_ascii)) == value
            for allow_float in (False, True):
                assert CI.loads_source_json(json.dumps(value, ensure_ascii=ensure_ascii).encode(),
                                            allow_float=allow_float) == value
    for invalid in ('{"x":"\\udfff"}', '{"\\ud800":0}'):
        rejects(lambda: CI.loads_exact_json(invalid), "decoded Unicode still checked")
    raw = CI.canonical_bytes(decoded)
    assert CI.loads_canonical_document(raw) == decoded
    for bad in (raw.decode(), bytearray(raw), raw+b"\n", b"[]", b"null",
                b'{"x":1,"x":2}', b'{"x":1.0}', b'{"x":"e\\u0301"}', b'\xff'):
        rejects(lambda: CI.loads_canonical_document(bad), "noncanonical/nonobject document")
    for control in range(32):
        value = chr(control)
        assert CI.loads_exact_json(CI.canonical_json(value)) == value

    iterative_vectors = [
        None,
        False,
        123456789012345678901234567890,
        "a/é/😀/\n",
        [],
        {},
        [1, True, None, {"z": ["last"], "a": "first"}],
        {"😀": 0, "é": 1, "a": [2, 3]},
        unicode_labels,
        {"nested": ("e\u0301",)},
        tuple([1, {"nested": (2, 3)}]),
    ] + [vector["payload"] for vector in controls["vectors"]]
    for value in iterative_vectors:
        expected = CI.canonical_bytes(value)
        assert CI.copy_exact(value) == CI.loads_exact_json(expected.decode())
        assert CI.iterative_canonical_bytes(value) == expected
        assert CI.iterative_canonical_sha256(value) == hashlib.sha256(
            expected).hexdigest()

    # The dense-integer fast path is a byte optimization, not a new value
    # domain. Compare with the independent streaming traversal, including
    # mixed rows which must not coerce booleans or admit floats/surrogates.
    for row in ([], [0] * 5000, list(range(-2500, 2500)),
                [10**100, -10**120], [0, True, False], [0, "é"], [0, "e\u0301"], [0, None]):
        for value in (row, tuple(row), [row, list(reversed(row))]):
            raw = CI.canonical_bytes(value)
            assert CI.canonical_bytes(CI.copy_exact(value)) == raw
            assert raw == CI.iterative_canonical_bytes(value)
            assert CI.canonical_bytes(CI.loads_exact_json(raw.decode())) == raw
    for row in ([0, 0.0], [0, "\ud800"]):
        rejects(lambda: CI.canonical_bytes(row), "inexact dense-row element")
    for invalid in (0.0, float("nan"), float("inf"), {1: 2}, b"bytes",
                    {"\ud800": 0}, object()):
        rejects(lambda: CI.copy_exact(invalid), "inexact copied value")
    shared = [1, {"z": (2, 3)}]
    original = {"z": shared, "a": shared}
    expected = CI.loads_exact_json(CI.canonical_json(original))
    with patch.object(CI, "canonical_json", side_effect=AssertionError("copy encoded input")), \
         patch.object(CI, "loads_exact_json", side_effect=AssertionError("copy parsed input")):
        detached = CI.copy_exact(original)
    assert detached == expected and list(detached) == ["a", "z"]
    detached["a"][1]["z"].append(4)
    assert detached["z"] == [1, {"z": [2, 3]}] and original["a"] == shared
    assert shared == [1, {"z": (2, 3)}]
    for base, value in ((int, 7), (str, "é"), (list, [1, True]),
                        (tuple, (2, 3)), (dict, {"b": 1, "a": 2})):
        subclass = type("ExactCopyControl", (base,), {})
        item = subclass(value)
        assert CI.copy_exact(item) == CI.loads_exact_json(CI.canonical_json(item))
    # The complete built-in path uses one standard encoding, while preserving
    # every repeated occurrence and the original nonbuiltin dispatch semantics.
    exact_tree = {"right": shared, "left": shared,
                  "unicode": ["é", "😀", "\n"], "flags": (True, None)}
    expected = CI.iterative_canonical_bytes(exact_tree)
    with patch.object(CI._STRING_ENCODER, "encode",
                      side_effect=AssertionError("tree encoded one atom at a time")):
        assert CI.canonical_bytes(exact_tree) == expected
    class DisplayInteger(int):
        def __str__(self):
            return "19"
    class ReverseList(list):
        def __iter__(self):
            return reversed(self)
    class SelectedDictionary(dict):
        def __getitem__(self, key):
            return 23
    for item, expected_text in ((DisplayInteger(7), "19"),
                                (ReverseList([1, 2]), "[2,1]"),
                                (SelectedDictionary(a=0), '{"a":23}')):
        assert CI.canonical_json(item) == expected_text
        assert CI.canonical_json({"nested": [item]}) == '{"nested":[' + expected_text + ']}'
    oversized = 10 ** 5000
    try:
        expected = CI.loads_exact_json(CI.canonical_json(oversized))
    except ValueError:
        rejects(lambda: CI.copy_exact(oversized), "existing integer encoding limit")
    else:
        assert CI.copy_exact(oversized) == expected

    generator = random.Random(20260728)
    atoms = [None, False, True, -7, 0, 11, "", "ascii", "é", "e\u0301", "😀", "\n"]

    def exact_value(depth):
        if depth == 0 or generator.randrange(4) == 0:
            return copy.deepcopy(generator.choice(atoms))
        if generator.randrange(2):
            return [
                exact_value(depth - 1)
                for _ in range(generator.randrange(5))
            ]
        keys = generator.sample(
            ["a", "b", "z", "é", "e\u0301", "😀"], generator.randrange(7))
        return {key: exact_value(depth - 1) for key in keys}

    for _case in range(500):
        value = exact_value(5)
        assert CI.copy_exact(value) == CI.loads_exact_json(CI.canonical_json(value))
        assert CI.iterative_canonical_bytes(value) == CI.canonical_bytes(value)
        other = exact_value(5)
        left, right = CI.canonical_bytes(value), CI.canonical_bytes(other)
        assert CI.iterative_canonical_compare(value, other) == (left > right) - (left < right)
        assert CI.iterative_canonical_compare(value, value) == 0
        ordinary = CI.mint_identity("test@v1", "TEST", value)
        streamed = CI.mint_identity("test@v1", "TEST", value, streaming=True)
        assert ordinary == streamed
        assert CI.compare_identity_for_write(ordinary, streamed, streaming=True)

    deep = 0
    for _depth in range(2500):
        deep = [deep]
    assert CI.iterative_canonical_bytes(deep) == (
        b"[" * 2500 + b"0" + b"]" * 2500)
    deep_identity = CI.mint_identity("test@v1", "TEST", deep, streaming=True)
    assert CI.compare_identity_for_write(deep_identity, deep_identity, streaming=True)
    shared = [1, 2]
    assert CI.iterative_canonical_bytes(
        {"left": shared, "right": shared}) == (
            b'{"left":[1,2],"right":[1,2]}')
    cyclic = []
    cyclic.append(cyclic)
    rejects(lambda: CI.canonical_bytes(cyclic), "cyclic complete value")
    rejects(
        lambda: CI.iterative_canonical_bytes(cyclic),
        "cyclic iterative canonical value")
    rejects(lambda: CI.mint_identity("test@v1", "TEST", cyclic, streaming=True), "cyclic streamed identity")
    for invalid in (0.5, {1: "bad key"}, "\ud800"):
        rejects(lambda: CI.mint_identity("test@v1", "TEST", invalid, streaming=True), "inexact streamed value")
    rejects(
        lambda: CI.loads_exact_json('{"x":1,"x":2}'),
        "duplicate JSON key")
    rejects(
        lambda: CI.loads_exact_json('{"outer":{"x":1,"x":2}}'),
        "nested duplicate JSON key")
    rejects(
        lambda: CI.loads_exact_json('{"x":0.5}'),
        "floating-point JSON input")
    rejects(
        lambda: CI.loads_exact_json('{"x":1e2}'),
        "exponent JSON input")
    rejects(
        lambda: CI.loads_exact_json('{"x":NaN}'),
        "non-finite JSON input")
    assert CI.loads_exact_json('{"x":"e\\u0301"}') == {"x": "e\u0301"}
    rejects(
        lambda: CI.loads_exact_json('{"x":"\\ud800"}'),
        "lone JSON surrogate")
    rejects(
        lambda: CI.loads_exact_json('{"x":1} trailing'),
        "trailing JSON input")
    assert CI.loads_exact_json('{"x":[1,true,null]}') == {
        "x": [1, True, None]}
    assert CI.canonical_json(CI.loads_exact_json("-0")) == "0"
    parsed = CI.loads_exact_json(
        '{"emoji":"\\ud83d\\ude00",'
        '"large":123456789012345678901234567890}')
    assert parsed == {
        "emoji": "😀",
        "large": 123456789012345678901234567890,
    }
    for domain in ("", "Uppercase", "domain with space", "valid\n"):
        rejects(
            lambda domain=domain: CI.mint_identity(
                domain, "SP", {"x": 1}),
            "malformed domain %r" % domain)
    for namespace in ("", "sp", "SP-", "SP\n"):
        rejects(
            lambda namespace=namespace: CI.mint_identity(
                "autotqft.test@v1", namespace, {"x": 1}),
            "malformed namespace %r" % namespace)


    # A private digest injection makes the logically possible collision path
    # deterministic without weakening the production SHA-256 default.
    original_digest = CI._identity_digest
    CI._identity_digest = lambda _envelope: "a" * 64
    try:
        collision_a = CI.mint_identity(
            "autotqft.spine.f@equivalence-v1-gauge-2",
            "SP",
            {"ring": "R-test", "orbit": ["F-a"]})
        collision_b = CI.mint_identity(
            "autotqft.spine.f@equivalence-v1-gauge-2",
            "SP",
            {"ring": "R-test", "orbit": ["F-b"]})
        assert collision_a["id"] == collision_b["id"]
        assert (
            CI.canonical_envelope_bytes(
                collision_a["domain"],
                collision_a["namespace"],
                collision_a["payload"]) !=
            CI.canonical_envelope_bytes(
                collision_b["domain"],
                collision_b["namespace"],
                collision_b["payload"]))

        with tempfile.TemporaryDirectory() as root:
            quarantine = os.path.join(root, "quarantine")
            rejects(
                lambda: CI.compare_identity_for_write(collision_a, collision_b),
                "full-envelope forced identity collision")
            rejects(
                lambda: FILES.raise_identity_collision(
                    quarantine, collision_a["id"], "forced exact identity collision",
                    [("incoming-first", CI.canonical_bytes(collision_a)),
                     ("incoming-second", CI.canonical_bytes(collision_b))]),
                "exact conflicting input preservation")
            manifests = _quarantine_manifests(quarantine)
            assert len(manifests) == 1
            assert manifests[0]["address"] == collision_a["id"]
            assert [item["role"] for item in manifests[0]["inputs"]] == [
                "incoming-first", "incoming-second"]
            assert manifests[0]["inputs"][0]["sha256"] == hashlib.sha256(
                CI.canonical_bytes(collision_a)).hexdigest()
            assert manifests[0]["inputs"][1]["sha256"] == hashlib.sha256(
                CI.canonical_bytes(collision_b)).hexdigest()

        event_a = CI.mint_identity(
            "autotqft.evidence-validity-event@v1",
            "EV",
            {"seq": 1, "subject_id": "subject-a"})
        event_b = CI.mint_identity(
            "autotqft.evidence-validity-event@v1",
            "EV",
            {"seq": 2, "subject_id": "subject-b"})
        assert event_a["id"] == event_b["id"]
        rejects(lambda: CI.compare_identity_for_write(event_a, event_b),
                "full-envelope forced event identity collision")
    finally:
        CI._identity_digest = original_digest

    original_stream_digest = CI.iterative_canonical_sha256
    CI.iterative_canonical_sha256 = lambda _envelope: "a" * 64
    try:
        collision_a = CI.mint_identity("test@v1", "TEST", {"a": [1, 2]}, streaming=True)
        collision_b = CI.mint_identity("test@v1", "TEST", {"a": [1, 3]}, streaming=True)
        assert collision_a["id"] == collision_b["id"]
        rejects(lambda: CI.compare_identity_for_write(collision_a, collision_b, streaming=True),
            "complete streamed envelopes under a forced digest collision")
    finally:
        CI.iterative_canonical_sha256 = original_stream_digest

    print(
        "exact_json_test: full domain-separated identities, "
        "strict exact JSON, iterative fixed/random/deep byte-for-byte oracle "
        "parity, and exact collision evidence pass")


if __name__ == "__main__":
    main()
