"""Lossless scalar retention, physical failure and exact F/R consumer controls."""

import copy
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from autotqft.completion import contract as COMPLETION, scalar as SCALAR
from autotqft.evidence import exact_json as CI, files as FILES, reference as REFERENCE
from autotqft.evidence import scalar_batch as ARCHIVE
from autotqft.backends import category_execution as VERIFY
from autotqft.verification.scalar_coverage import FUSION
from solver_verifier_contract_test import mint_document_body


def reject(action, expected=(ValueError, TypeError, KeyError, RuntimeError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("invalid retained scalar return was accepted")


def category_output(mode, rows, detail="focused direct return"):
    return {
        "schema": SCALAR.CATEGORY_OUTPUT_SCHEMA,
        "mode": mode, "execution_outcome": "COMPLETED", "detail": detail,
        "raw_engine_candidates_seen": len(rows), "complete_presentations": copy.deepcopy(rows),
    }


def build_batch(*, source_json=False):
    # The complete scientific values and duplicate occurrences stay unchanged;
    # one ordered record replaces separate origin and repeated-output artifacts.
    parent = {
        "schema": "spec@v3", "indexing": "scalar@v1",
        "ring": "NORMAL_RETURN_BATCH_ARCHIVE_VEC_Z2", "cat": "normal-return-batch-archive-parent",
        "labels": ["1", "x"], "unit": "1",
        "N": [["1", "1", "1", 1], ["1", "x", "x", 1],
              ["x", "1", "x", 1], ["x", "x", "1", 1]],
        "F": {}, "R": {}, "unrecognised": [], "multiplicity_free": True,
    }
    if source_json:
        parent['cat'] = 'cafe\u0301'
    raw = CI.source_bytes(parent) + b'\n' if source_json else CI.canonical_bytes(parent)
    ref = REFERENCE.build("normal-return-batch-archive-n-parent", "complete-exact-n-presentation@v1", raw)
    prepared = SCALAR.prepare_scalar_fusion(ref, raw, source_mode="synthetic_regression", environment={})
    rows = []
    for index, sign in enumerate((-1, -1, 1), 1):
        child = copy.deepcopy(parent)
        child["F"] = {"x|x|x|x|1|1": {"rat": [sign, 1]}}
        rows.append({"origin_id": "archive/o" + str(index), "spec": child})
    return SCALAR.complete_scalar_return(prepared, category_output(
        "fusion", rows, "focused A(o1,o2 duplicate) plus B(o3) archive return"))


def assignments(batch):
    return [(batch.artifact_reference(key), batch.artifact_bytes(key)) for key in batch.artifact_ids]


def same_batch(first, second):
    assert first.request == second.request and first.bundle == second.bundle
    assert assignments(first) == assignments(second)


def retained(batch):
    reference = COMPLETION.artifact_reference
    def no_proposal_address(raw, schema):
        if schema in (SCALAR.FUSION_PRESENTATION_PROFILE, SCALAR.BRAIDED_PRESENTATION_PROFILE):
            raise AssertionError("read reminted proposal")
        return reference(raw, schema)
    with tempfile.TemporaryDirectory() as directory, patch.object(
            SCALAR, "run_category_driver", side_effect=AssertionError("read launched producer")), \
            patch.object(VERIFY, "verify_record", side_effect=AssertionError("read ran verifier")), \
            patch.object(SCALAR, "complete_scalar_return", side_effect=AssertionError("read rematerialized return")), \
            patch.object(COMPLETION, "build_bundle", side_effect=AssertionError("read reminted bundle")), \
            patch.object(COMPLETION, "artifact_reference", side_effect=no_proposal_address), \
            patch.object(FUSION, "build_candidate", side_effect=AssertionError("read rebuilt coverage")):
        state = ARCHIVE.archive_batch(batch, directory)
        same_batch(batch, state["batch"])
        reopened = ARCHIVE.load_archive_state(directory, state["manifest_id"])
        same_batch(batch, reopened["batch"])
        assert state["root_reference"] == COMPLETION.bundle_reference(batch.bundle, batch.request)
        assert ARCHIVE.select(reopened["batch"]) == tuple(batch.bundle["proposals"])
        # Every original object participates in a fresh read. A prior success
        # never authorizes reuse after physical evidence has changed.
        for target in sorted(Path(directory, "objects").iterdir()):
            raw = target.read_bytes()
            with target.open("r+b") as handle:
                handle.write(b"!" if raw[:1] != b"!" else b"?")
            reject(lambda: ARCHIVE.load_archive_state(directory, state["manifest_id"]))
            with target.open("r+b") as handle:
                handle.write(raw)
        same_batch(batch, ARCHIVE.load_archive_state(directory, state["manifest_id"])["batch"])
        return reopened["batch"]


def physical_controls():
    batch = build_batch()
    original = assignments(batch)
    locator = batch.bundle_reference["artifact_id"]
    root_raw = CI.canonical_bytes([ref for ref, _ in original])

    def contents(directory):
        return {path.relative_to(directory): path.read_bytes()
                for path in directory.rglob("*") if path.is_file()}

    def publish(directory):
        return ARCHIVE.archive_batch(batch, directory, directory.parent / "quarantine")

    def object_path(directory, index=0):
        return ARCHIVE._path(directory / "objects", original[index][0]["artifact_id"], ".bin")

    def root_path(directory):
        return ARCHIVE._path(directory / "roots", locator, ".json")

    def quarantine_bytes(directory):
        manifests = list((directory.parent / "quarantine").glob("*/manifest.json"))
        assert len(manifests) == 1
        manifest = CI.loads_canonical_document(manifests[0].read_bytes(), "collision")
        assert manifest["schema"] == "canonical-identity-collision@v1"
        return [(manifests[0].parent / row["file"]).read_bytes() for row in manifest["inputs"]]

    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary) / "archive"
        events = []
        real_publish = ARCHIVE._publish

        def trace(path, raw, quarantine):
            assert not root_path(directory).exists()
            if path.parent.name == "roots":
                assert len(events) == len(original)
                assert all(object_path(directory, i).read_bytes() == data
                           for i, (_, data) in enumerate(original))
            result = real_publish(path, raw, quarantine)
            events.append(path.parent.name)
            return result

        with patch.object(ARCHIVE, "_publish", side_effect=trace), \
                patch.object(ARCHIVE, "reconstruct", wraps=ARCHIVE.reconstruct) as rebuild:
            state = publish(directory)
            assert rebuild.call_count == 1
        assert state["manifest_id"] == locator and root_path(directory).read_bytes() == root_raw
        assert events == ["objects"] * len(original) + ["roots"]
        before = contents(directory)
        with patch.object(ARCHIVE, "reconstruct", wraps=ARCHIVE.reconstruct) as rebuild:
            for count, action in enumerate((lambda: publish(directory),
                    lambda: ARCHIVE.load_archive_state(directory, locator)), 1):
                same_batch(action()["batch"], batch)
                assert rebuild.call_count == count
        assert contents(directory) == before
        assert not list(directory.rglob(".scalar-stage-*"))
        assert not (directory.parent / "quarantine").exists()

    # Bad handles and failed reconstruction leave no layout. Exhaustion is an
    # operational exception, not a negative scientific result.
    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary) / "archive"
        reject(lambda: ARCHIVE.archive_batch(object(), directory))
        for failure in (ARCHIVE.ScalarBatchRejected, MemoryError):
            with patch.object(ARCHIVE, "reconstruct", side_effect=failure("no return")):
                reject(lambda: publish(directory), expected=failure)
            assert not directory.exists()
        reject(lambda: ARCHIVE.load_archive_state(directory, locator))
        assert not directory.exists()

    # Stop at each coarse transaction boundary. An exact retry uses complete
    # original bytes; there is no partial algebra or verification resume.
    for phase in ("first_object", "before_root", "root_fsync"):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "archive"
            real_publish, real_sync = ARCHIVE._publish, FILES.fsync_directory
            seen = []

            def stop_publish(path, raw, quarantine):
                if phase == "before_root" and path.parent.name == "roots":
                    raise InterruptedError("before root")
                real_publish(path, raw, quarantine)
                seen.append(path)
                if phase == "first_object" and len(seen) == 1:
                    raise InterruptedError("first object")

            def stop_sync(path):
                if phase == "root_fsync" and path == directory / "roots":
                    raise InterruptedError("before root-directory fsync")
                return real_sync(path)

            with patch.object(ARCHIVE, "_publish", side_effect=stop_publish), \
                    patch.object(FILES, "fsync_directory", side_effect=stop_sync):
                reject(lambda: publish(directory), expected=InterruptedError)
            assert root_path(directory).exists() == (phase == "root_fsync")
            assert not list(directory.rglob(".scalar-stage-*"))
            same_batch(publish(directory)["batch"], batch)
            same_batch(ARCHIVE.load_archive_state(directory, locator)["batch"], batch)

    # A write's apparent success is not proof of its bytes. Check before the
    # root and after it. A published but corrupt result is never repaired.
    for phase in ("objects", "roots"):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "archive"
            real_publish = ARCHIVE._publish

            def corrupt(path, raw, quarantine):
                real_publish(path, raw, quarantine)
                if path.parent.name == phase:
                    object_path(directory).write_bytes(b"changed-after-publication")

            with patch.object(ARCHIVE, "_publish", side_effect=corrupt):
                reject(lambda: publish(directory))
            assert root_path(directory).exists() == (phase == "roots")
            before = contents(directory)
            reject(lambda: publish(directory), expected=CI.IdentityCollisionError)
            assert contents(directory) == before
            assert quarantine_bytes(directory) == [b"changed-after-publication", original[0][1]]

    # Inspect all existing addresses before any new payload is linked. Both
    # conflicting inputs survive, including when the conflict is the root.
    for kind in ("object", "root"):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "archive"
            target = object_path(directory, -1) if kind == "object" else root_path(directory)
            target.parent.mkdir(parents=True)
            target.write_bytes(b"unequal-existing-bytes")
            before = contents(directory)
            with patch.object(FILES, "fsync_directory", wraps=FILES.fsync_directory) as sync:
                reject(lambda: publish(directory), expected=CI.IdentityCollisionError)
                assert sync.call_count == 2  # preserved bytes and collision manifest are durable
            assert contents(directory) == before
            assert quarantine_bytes(directory) == [b"unequal-existing-bytes",
                                                    original[-1][1] if kind == "object" else root_raw]

    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary) / "archive"
        publish(directory)
        object_path(directory).unlink()
        before = contents(directory)
        reject(lambda: publish(directory), expected=CI.IdentityCollisionError)
        assert contents(directory) == before and not object_path(directory).exists()
        assert quarantine_bytes(directory) == [root_raw, original[0][1]]
        reject(lambda: ARCHIVE.load_archive_state(directory, locator), expected=FileNotFoundError)

    # Exercise the actual no-overwrite link race, not only the preflight path.
    for kind in ("objects", "roots"):
        for equal in (False, True):
            with tempfile.TemporaryDirectory() as temporary:
                directory = Path(temporary) / "archive"
                real_link, raced = os.link, []

                def race(source, destination):
                    if destination.parent.name == kind and not raced:
                        raw = Path(source).read_bytes()
                        FILES.write_bytes_new(destination, raw if equal else b"concurrent-unequal")
                        raced.append((destination, raw))
                    return real_link(source, destination)

                with patch.object(os, "link", side_effect=race):
                    if equal:
                        same_batch(publish(directory)["batch"], batch)
                    else:
                        reject(lambda: publish(directory), expected=CI.IdentityCollisionError)
                assert len(raced) == 1 and not list(directory.rglob(".scalar-stage-*"))
                if equal:
                    same_batch(ARCHIVE.load_archive_state(directory, locator)["batch"], batch)
                else:
                    assert quarantine_bytes(directory) == [b"concurrent-unequal", raced[0][1]]
                    assert raced[0][0].read_bytes() == b"concurrent-unequal"

    # The index is only a physical locator, not a new trusted manifest. All
    # scientific roles, counts, order and bytes still come from reconstruction.
    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary) / "archive"
        publish(directory)
        refs = [ref for ref, _ in original]
        variants = [None, {}, refs[:-1], refs + refs[:1], list(reversed(refs))]
        for field, value in (("artifact_id", "alias"), ("artifact_schema", "wrong"),
                             ("media_type", "text/plain"), ("byte_count", -1)):
            changed = copy.deepcopy(refs)
            changed[0][field] = value
            variants.append(changed)
        for raw in [CI.canonical_bytes(value) for value in variants] + [root_raw + b" "]:
            root_path(directory).write_bytes(raw)
            reject(lambda: ARCHIVE.load_archive_state(directory, locator),
                   expected=(ValueError, TypeError, KeyError, FileNotFoundError))
        root_path(directory).write_bytes(root_raw)
        same_batch(ARCHIVE.load_archive_state(directory, locator)["batch"], batch)
        # Correct bytes under another locator still cannot change bundle identity.
        alias = ARCHIVE._path(directory / "roots", "another-bundle", ".json")
        alias.write_bytes(root_raw)
        reject(lambda: ARCHIVE.load_archive_state(directory, "another-bundle"))

    for kind in ("archive", "objects", "roots", "object", "root"):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "archive"
            target = Path(temporary) / "target"
            if kind in ("object", "root"):
                publish(directory)
                link = object_path(directory) if kind == "object" else root_path(directory)
                target.write_bytes(link.read_bytes())
                link.unlink()
            else:
                target.mkdir()
                link = directory if kind == "archive" else directory / kind
                link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(target, target_is_directory=target.is_dir())
            before = contents(Path(temporary))
            reject(lambda: publish(directory))
            reject(lambda: ARCHIVE.load_archive_state(directory, locator),
                   expected=(ValueError, FileNotFoundError))
            assert link.is_symlink() and contents(Path(temporary)) == before
    print("scalar_batch_test: PASS root-last bytes, independent reads, crashes, collisions and no repair")


def controls():
    batch = build_batch()
    # Input formatting is not a completion precondition. The original escaped,
    # newline-terminated N input remains byte-bound through cold archive reads.
    retained(build_batch(source_json=True))
    returned = retained(batch)
    assert sorted(len(row["origin_ids"]) for row in ARCHIVE.select(returned)) == [1, 2]
    assert returned.bundle["materialization_accounting"]["byte_duplicate_materializations"] == 1
    assert [row["origin_id"] for row in returned.materializations] == ["archive/o1", "archive/o2", "archive/o3"]
    assert returned.materializations[0]["proposal_artifact"] == returned.materializations[1]["proposal_artifact"]
    assert len(returned.artifact_ids) == 5  # request, bundle, N parent, two complete NF
    for key in returned.proposal_ids:
        raw = returned.proposal(key)[1]
        assert sum(data == raw for _, data in assignments(returned)) == 1
    for chosen in ([], [batch.proposal_ids[0]], list(reversed(batch.proposal_ids))):
        assert [row["proposal_artifact"]["artifact_id"] for row in ARCHIVE.select(batch, chosen)] == sorted(chosen)
    for chosen in ("not-a-list", ["outside"], [batch.proposal_ids[0]] * 2, [None]):
        reject(lambda: ARCHIVE.select(batch, chosen))
    original = assignments(batch)
    # Missing, noncanonical, reminted aliases and undeclared additions must all
    # fail independently of proposal count and of a superficially valid schema.
    for index, (reference, raw) in enumerate(original):
        reject(lambda: ARCHIVE.reconstruct(original[:index] + original[index + 1:]))
        changed = list(original)
        changed[index] = (REFERENCE.build(reference["artifact_id"], reference["artifact_schema"], raw + b" "), raw + b" ")
        reject(lambda: ARCHIVE.reconstruct(changed))
        alias = REFERENCE.build("alias-" + reference["artifact_id"], reference["artifact_schema"], raw)
        changed[index] = (alias, raw)
        reject(lambda: ARCHIVE.reconstruct(changed))
        reject(lambda: ARCHIVE.reconstruct(original + [(alias, raw)]))
    reject(lambda: ARCHIVE.reconstruct(original + original[:1]))
    for change in ("owners", "raw_count", "disposition", "verdict", "order_owner", "missing_origin", "extra_artifact", "resume"):
        body = copy.deepcopy(batch.bundle)
        if change == "owners":
            first, second = body["proposals"]
            first["origin_ids"][0], second["origin_ids"][0] = second["origin_ids"][0], first["origin_ids"][0]
            first["origin_ids"].sort()
            second["origin_ids"].sort()
        elif change == "raw_count":
            body["materialization_accounting"]["raw_engine_candidates_seen"] += 1
        elif change == "disposition":
            body["materialization_accounting"]["all_raw_candidate_dispositions_accounted"] = False
        elif change == "order_owner":
            body["materializations"][0]["proposal_artifact"] = body["materializations"][-1]["proposal_artifact"]
        elif change == "missing_origin":
            body["materializations"].pop()
        elif change == "extra_artifact":
            body["auxiliary_artifacts"].append(REFERENCE.build("undeclared", "exact-polynomial-witness@v1", b"{}"))
        elif change == "resume":
            body["resume_frontiers"].append(batch.request["input_artifacts"][0])
        else:
            body["scientific_verdict"] = "PROVED"
        document = mint_document_body(COMPLETION.BUNDLE_SCHEMA, body)
        raw = CI.canonical_bytes(document)
        ref = COMPLETION.artifact_reference(raw, COMPLETION.BUNDLE_SCHEMA)
        changed = [(r, b) for r, b in original if r["artifact_schema"] != COMPLETION.BUNDLE_SCHEMA] + [(ref, raw)]
        reject(lambda: ARCHIVE.reconstruct(changed))
    # A completed empty return remains an unverified proposal batch. A failed
    # producer cannot become an empty-domain theorem or a completed archive.
    request = batch.request
    ref = request["input_artifacts"][0]
    prepared = SCALAR.prepare_scalar_fusion(ref, batch.artifact_bytes(ref["artifact_id"]),
                                            source_mode="synthetic_regression", environment={})
    for outcome in ("COMPLETED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE"):
        output = category_output("fusion", [])
        output["execution_outcome"] = outcome
        empty = SCALAR.complete_scalar_return(prepared, output)
        if outcome == "COMPLETED":
            assert retained(empty).proposal_ids == ()
            assert "scientific_verdict" not in empty.bundle
        else:
            reject(lambda: ARCHIVE.reconstruct(assignments(empty)))
    print("scalar_batch_test: PASS complete inventory, duplicates, quantifiers, failures and fresh reads")


def native_controls():
    """Real ordinary and complete-domain F/R returns through the new archive."""
    from autotqft.search.scalar_attempt_test import rank_one_n
    for full_domain in (False, True):
        parent = rank_one_n("retained-native-parent")
        raw = CI.canonical_bytes(parent)
        ref = REFERENCE.build("native-scalar-parent", "complete-exact-n-presentation@v1", raw)
        fusion = retained(SCALAR.propose_scalar_fusion(
            ref, raw, full_domain=full_domain, source_mode="synthetic_regression"))
        assert len(fusion.proposal_ids) == 1
        assert len(fusion.bundle["certificate_candidates"]) == int(full_domain)
        query = "enumerate_declared_finite_solution_domain" if full_domain else "find_one_presentation"
        assert fusion.request["query_kind"] == query
        if full_domain:
            # A well-formed candidate cannot silently change the original
            # request, scope or identity while retaining valid archive hashes.
            from autotqft.verification.scalar_coverage_test import _remint
            ref = fusion.bundle["certificate_candidates"][0]["artifact"]
            candidate = FUSION.loads_candidate(fusion.artifact_bytes(ref["artifact_id"]))
            for field in ("solver_route_profile", "member_proposition_profile",
                          "exact_coordinate_domain", "solver_request", "artifact_id", "artifact_schema"):
                changed = copy.deepcopy(candidate)
                if field in ("solver_route_profile", "member_proposition_profile"):
                    changed = _remint(FUSION, changed, **{field: "different-scope@v1"})
                elif field in ("exact_coordinate_domain", "solver_request"):
                    value = dict(changed[field], artifact_id="different-parent")
                    changed = _remint(FUSION, changed, **{field: value})
                raw = CI.canonical_bytes(changed)
                replacement = REFERENCE.build(
                    "different-candidate" if field == "artifact_id" else FUSION.candidate_reference(changed)["artifact_id"],
                    "different-schema@v1" if field == "artifact_schema" else ref["artifact_schema"], raw)
                body = fusion.bundle
                body["certificate_candidates"][0]["artifact"] = replacement
                bundle = mint_document_body(COMPLETION.BUNDLE_SCHEMA, body)
                bundle_raw = CI.canonical_bytes(bundle)
                altered = [(r, data) for r, data in assignments(fusion)
                           if r["artifact_id"] not in (ref["artifact_id"], fusion.bundle_reference["artifact_id"])]
                altered.extend([(replacement, raw),
                    (COMPLETION.artifact_reference(bundle_raw, COMPLETION.BUNDLE_SCHEMA), bundle_raw)])
                if field == "artifact_id":
                    renamed = ARCHIVE.reconstruct(altered)
                    assert renamed.proposal_ids == fusion.proposal_ids
                    assert all(renamed.artifact_bytes(key) == fusion.artifact_bytes(key) for key in fusion.proposal_ids)
                else:
                    reject(lambda: ARCHIVE.reconstruct(altered))
        parent_ref, parent_raw = fusion.proposal(fusion.proposal_ids[0])
        verified = VERIFY.verify_record(parent_raw, braided=False)
        assert verified.outcome == "PROVED"
        braiding = retained(SCALAR.propose_scalar_braiding(
            parent_ref, parent_raw, full_domain=full_domain, source_mode="synthetic_regression"))
        assert len(braiding.proposal_ids) == 1
        assert braiding.request["query_kind"] == (
            query if full_domain else "complete_partial_presentation")
        child_raw = braiding.artifact_bytes(braiding.proposal_ids[0])
        child = VERIFY.verify_record(child_raw, braided=True, fusion_parent=verified)
        assert child.outcome == "PROVED"
        assert child.fusion_parent.raw == verified.raw
        assert [row["stage"] for row in child.body["checks"]] == ["intake", "fusion_binding", "braiding"]
        # The same complete N/F/R can also be checked without any search parent.
        assert VERIFY.verify_record(child_raw, braided=True).outcome == "PROVED"

        print("scalar_batch_test: native full_domain=%s F/R PASS" % full_domain, flush=True)


if __name__ == "__main__":
    import sys
    controls()
    physical_controls()
    if "--native" in sys.argv:
        native_controls()
