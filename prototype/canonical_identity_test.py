"""Proposal-only canonical identity and collision-policy regressions."""

import copy
import hashlib
import json
import os
import random
import tempfile

import jsonschema

import canonical_identity as CI


HERE = os.path.dirname(os.path.abspath(__file__))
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
    # Eviction cannot change Unicode bytes or exact-string validation.
    class UnhashableString(str):
        __hash__ = None
    assert CI.canonical_json(UnhashableString("abc")) == '"abc"'
    value={"é":chr(0x6c49)+chr(0x5b57)}
    expected=CI.canonical_bytes(value)
    for i in range(5000):CI.canonical_json("cache-eviction-%d" % i)
    assert CI.canonical_bytes(value)==expected
    for _ in range(2):
        rejects(lambda: CI.canonical_json("e"+chr(769)), "non-NFC after cache activity")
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
        minted.append(identity)

    assert minted[0]["digest"] != minted[1]["digest"]
    same_payload_other_domain = CI.mint_identity(
        "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2",
        "SP",
        controls["vectors"][0]["payload"])
    assert same_payload_other_domain["digest"] != minted[0]["digest"]

    assert CI.compare_identity_for_write(minted[0], copy.deepcopy(minted[0]))
    assert not CI.compare_identity_for_write(minted[0], minted[1])
    rejects(
        lambda: CI.check_equal_id_content(
            "SP2-sha256-" + "a" * 64, b"first",
            "SP2-sha256-" + "a" * 64, b"second"),
        "equal address with different canonical bytes")

    bad = copy.deepcopy(minted[0])
    bad["payload"]["z"]["a"] = 2
    rejects(lambda: CI.validate_identity(bad), "payload mutation")
    bad = copy.deepcopy(minted[0])
    bad["digest"] = "0" * 64
    rejects(lambda: CI.validate_identity(bad), "digest mutation")
    bad = copy.deepcopy(minted[0])
    bad["id"] = "SP-" + bad["digest"][:16]
    rejects(lambda: CI.validate_identity(bad), "legacy short identity")

    rejects(
        lambda: CI.canonical_json({"x": 0.5}),
        "floating-point canonical payload")
    rejects(
        lambda: CI.canonical_json({"x": "e\u0301"}),
        "non-NFC canonical payload")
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

    iterative_vectors = [
        None,
        False,
        123456789012345678901234567890,
        "a/é/😀/\n",
        [],
        {},
        [1, True, None, {"z": ["last"], "a": "first"}],
        {"😀": 0, "é": 1, "a": [2, 3]},
        tuple([1, {"nested": (2, 3)}]),
    ] + [vector["payload"] for vector in controls["vectors"]]
    for value in iterative_vectors:
        expected = CI.canonical_bytes(value)
        assert CI.iterative_canonical_bytes(value) == expected
        assert CI.iterative_canonical_sha256(value) == hashlib.sha256(
            expected).hexdigest()

    generator = random.Random(20260728)
    atoms = [None, False, True, -7, 0, 11, "", "ascii", "é", "😀", "\n"]

    def exact_value(depth):
        if depth == 0 or generator.randrange(4) == 0:
            return copy.deepcopy(generator.choice(atoms))
        if generator.randrange(2):
            return [
                exact_value(depth - 1)
                for _ in range(generator.randrange(5))
            ]
        keys = generator.sample(
            ["a", "b", "z", "é", "😀"], generator.randrange(6))
        return {key: exact_value(depth - 1) for key in keys}

    for _case in range(500):
        value = exact_value(5)
        assert CI.iterative_canonical_bytes(value) == CI.canonical_bytes(value)

    deep = 0
    for _depth in range(2500):
        deep = [deep]
    assert CI.iterative_canonical_bytes(deep) == (
        b"[" * 2500 + b"0" + b"]" * 2500)
    shared = [1, 2]
    assert CI.iterative_canonical_bytes(
        {"left": shared, "right": shared}) == (
            b'{"left":[1,2],"right":[1,2]}')
    cyclic = []
    cyclic.append(cyclic)
    rejects(
        lambda: CI.iterative_canonical_bytes(cyclic),
        "cyclic iterative canonical value")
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
    rejects(
        lambda: CI.loads_exact_json('{"x":"e\\u0301"}'),
        "escaped non-NFC JSON input")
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

    # Proposal-only no-overwrite writer: ordinary idempotence is decided from
    # the complete canonical envelope, not from the digest alone.
    with tempfile.TemporaryDirectory() as root:
        target = os.path.join(root, "identities")
        quarantine = os.path.join(root, "quarantine")
        first = CI.publish_identity_batch(
            [minted[0]], target, quarantine)
        assert first == {"planned": 1, "published": 1, "idempotent": 0}
        path = os.path.join(target, minted[0]["id"] + ".json")
        persisted = open(path, "rb").read()
        assert persisted == CI.canonical_bytes(minted[0])
        repeat = CI.publish_identity_batch(
            [copy.deepcopy(minted[0])], target, quarantine)
        assert repeat == {
            "planned": 1, "published": 0, "idempotent": 1}
        assert open(path, "rb").read() == persisted
        assert _quarantine_manifests(quarantine) == []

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
            target = os.path.join(root, "temporary-spine-ingest")
            quarantine = os.path.join(root, "quarantine")
            rejects(
                lambda: CI.publish_identity_batch(
                    [collision_a, collision_b], target, quarantine),
                "within-batch forced identity collision")
            assert not os.path.exists(target) or not os.listdir(target)
            manifests = _quarantine_manifests(quarantine)
            assert len(manifests) == 1
            assert manifests[0]["address"] == collision_a["id"]
            assert [item["role"] for item in manifests[0]["inputs"]] == [
                "incoming-first", "incoming-second"]
            assert manifests[0]["inputs"][0]["sha256"] == hashlib.sha256(
                CI.canonical_bytes(collision_a)).hexdigest()
            assert manifests[0]["inputs"][1]["sha256"] == hashlib.sha256(
                CI.canonical_bytes(collision_b)).hexdigest()

        with tempfile.TemporaryDirectory() as root:
            target = os.path.join(root, "temporary-spine-ingest")
            quarantine = os.path.join(root, "quarantine")
            CI.publish_identity_batch([collision_a], target, quarantine)
            path = os.path.join(target, collision_a["id"] + ".json")
            existing = open(path, "rb").read()
            rejects(
                lambda: CI.publish_identity_batch(
                    [collision_b], target, quarantine),
                "existing-file forced identity collision")
            assert open(path, "rb").read() == existing
            manifests = _quarantine_manifests(quarantine)
            assert len(manifests) == 1
            assert [item["role"] for item in manifests[0]["inputs"]] == [
                "existing", "incoming"]

        with tempfile.TemporaryDirectory() as root:
            target = os.path.join(root, "temporary-spine-ingest")
            quarantine = os.path.join(root, "quarantine")
            os.makedirs(target)
            path = os.path.join(target, collision_a["id"] + ".json")
            malformed = (
                b'{"schema":"canonical-identity@v1",'
                b'"schema":"canonical-identity@v1"}')
            with open(path, "wb") as fh:
                fh.write(malformed)
            rejects(
                lambda: CI.publish_identity_batch(
                    [collision_a], target, quarantine),
                "duplicate-key existing identity document")
            assert open(path, "rb").read() == malformed
            manifests = _quarantine_manifests(quarantine)
            assert len(manifests) == 1
            assert manifests[0]["inputs"][0]["sha256"] == hashlib.sha256(
                malformed).hexdigest()

        event_a = CI.mint_identity(
            "autotqft.evidence-validity-event@v1",
            "EV",
            {"seq": 1, "subject_id": "subject-a"})
        event_b = CI.mint_identity(
            "autotqft.evidence-validity-event@v1",
            "EV",
            {"seq": 2, "subject_id": "subject-b"})
        assert event_a["id"] == event_b["id"]
        with tempfile.TemporaryDirectory() as root:
            target = os.path.join(root, "temporary-event-ingest")
            quarantine = os.path.join(root, "quarantine")
            rejects(
                lambda: CI.publish_identity_batch(
                    [event_a, event_b], target, quarantine),
                "within-batch forced event identity collision")
            assert not os.path.exists(target) or not os.listdir(target)
            manifests = _quarantine_manifests(quarantine)
            assert len(manifests) == 1
            assert manifests[0]["address"].startswith("EV2-sha256-")
    finally:
        CI._identity_digest = original_digest

    print(
        "canonical_identity_test: full domain-separated identities, "
        "strict exact JSON, iterative fixed/random/deep byte-for-byte oracle "
        "parity, and collision-safe writer boundary pass")


if __name__ == "__main__":
    main()
