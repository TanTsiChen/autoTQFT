#!/usr/bin/env python3
"""Cheap exhaustive/differential gates for the A1 path scheduler candidate."""

from __future__ import annotations

import ast
from fractions import Fraction
import hashlib
from itertools import permutations
from pathlib import Path
import tempfile

import canonical_identity as CI
import symmetry_a1_fusion_path_scheduler_qualification as Q


def _static_boundary() -> None:
    source = Path(Q.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)
    imports = {
        alias.name.split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    } | {
        (node.module or "").split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
    }
    assert not imports.intersection({
        "subprocess", "julia", "requests", "sqlite3",
        "source_universe_anyonwiki", "source_universe_ghy",
        "source_universe_kac", "external_record_union_selector",
    })
    lowered = source.lower()
    for forbidden in (
            "timeout=", "sample_size", "max_rows", "external db",
            "class capability"):
        assert forbidden not in lowered

    raw = Q.VERIFY_PATH.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == Q.VERIFY_SHA256
    verify = raw.decode("utf-8")
    exact_fragments = (
        "Nc(a, b, f) || continue",
        "for g in labels; Nc(g, d, e) || continue",
        "for k in labels; Nc(a, k, e) || continue",
        "for l in labels; Nc(c, d, l) || continue",
        "for h in labels",
        '"pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l)"',
        "get(Nd, (a, b, c), 0) == get(Nd, (b, a, c), 0)",
        "Nc(e, b, d) || continue",
        "for g in labels; Nc(a, g, d) || continue",
        "for f in labels",
        '"hexR ($a,$b,$c,$d,$e,$g)"',
        '"hexRinv ($a,$b,$c,$d,$e,$g)"',
    )
    assert all(fragment in verify for fragment in exact_fragments)
    commutativity = verify.index(
        "get(Nd, (a, b, c), 0) == get(Nd, (b, a, c), 0)")
    hexagon_loop = verify.index(
        "for a in labels, b in labels, c in labels, d in labels, e in labels",
        commutativity)
    assert commutativity < hexagon_loop


def _explicit_counts(level: int) -> dict[str, int]:
    labels = tuple(range(level + 1))
    dense_pentagon = list(Q.pentagon_dense_rows(level, labels))
    path_pentagon = list(Q.pentagon_path_rows(level, labels))
    dense_hexagon = list(Q.hexagon_dense_rows(level, labels))
    path_hexagon = list(Q.hexagon_path_rows(level, labels))
    return {
        "dense_pentagon_row_count": len(dense_pentagon),
        "dense_pentagon_h_slot_count": len(dense_pentagon) * len(labels),
        "path_pentagon_row_count": len(path_pentagon),
        "path_pentagon_nonzero_h_term_count": sum(
            len(hs) for _row, hs in path_pentagon),
        "dense_hexagon_row_count": len(dense_hexagon),
        "dense_hexagon_f_slot_count": len(dense_hexagon) * len(labels),
        "path_hexagon_row_count": len(path_hexagon),
        "path_hexagon_nonzero_f_term_count": sum(
            len(fs) for _row, fs in path_hexagon),
        "both_hexagon_predicate_count": 2 * len(path_hexagon),
    }


def _prove_support_and_order(level: int, labels: tuple[int, ...]) -> None:
    dense_pentagon = list(Q.pentagon_dense_rows(level, labels))
    filtered_pentagon = []
    for row in dense_pentagon:
        if Q.pentagon_row_is_path(level, row):
            exact_h = tuple(
                h for h in labels
                if Q.pentagon_rhs_term_support(level, row, h))
            assert Q.pentagon_path_h(level, row, labels) == exact_h
            filtered_pentagon.append((row, exact_h))
        else:
            assert not Q.pentagon_lhs_support(level, row)
            assert not any(
                Q.pentagon_rhs_term_support(level, row, h)
                for h in labels)
    assert list(Q.pentagon_path_rows(level, labels)) == filtered_pentagon

    # This prerequisite is checked by the pinned braided verifier before its
    # scalar hexagon loop; it is also exact for the source-derived A1 support.
    assert all(
        Q.fusion(level, a, b, c) == Q.fusion(level, b, a, c)
        for a in labels for b in labels for c in labels)
    dense_hexagon = list(Q.hexagon_dense_rows(level, labels))
    filtered_hexagon = []
    for row in dense_hexagon:
        if Q.hexagon_row_is_path(level, row):
            exact_f = tuple(
                f for f in labels
                if Q.hexagon_rhs_term_support(level, row, f))
            assert Q.hexagon_path_f(level, row, labels) == exact_f
            filtered_hexagon.append((row, exact_f))
        else:
            assert not Q.hexagon_lhs_f_support(level, row)
            assert not any(
                Q.hexagon_rhs_term_support(level, row, f)
                for f in labels)
    assert list(Q.hexagon_path_rows(level, labels)) == filtered_hexagon


def _f_value(level: int, key: tuple[int, ...]) -> Fraction:
    if not Q.f_support(level, *key):
        return Fraction(0)
    seed = sum((index + 3) * (value + 1) for index, value in enumerate(key))
    return Fraction(seed % 11 + 1, seed % 7 + 1)


def _r_value(level: int, a: int, b: int, c: int) -> Fraction:
    if not Q.fusion(level, a, b, c):
        return Fraction(0)
    if a == 0 or b == 0:
        return Fraction(1)
    seed = 5 * (a + 1) + 7 * (b + 1) + 11 * (c + 1)
    return Fraction(seed % 13 + 1, seed % 5 + 1)


def _rinv_value(level: int, a: int, b: int, c: int) -> Fraction:
    value = _r_value(level, a, b, c)
    return Fraction(0) if value == 0 else 1 / value


def _pentagon_dense_value(
        level: int, row: tuple[int, ...], labels: tuple[int, ...],
        f_value=_f_value,
        ) -> tuple[Fraction, Fraction]:
    a, b, c, d, e, f, g, k, l = row
    lhs = (
        f_value(level, (f, c, d, e, g, l)) *
        f_value(level, (a, b, l, e, f, k)))
    rhs = sum((
        f_value(level, (a, b, c, g, f, h)) *
        f_value(level, (a, h, d, e, g, k)) *
        f_value(level, (b, c, d, k, h, l))
        for h in labels), Fraction(0))
    return lhs, rhs


def _pentagon_path_value(
        level: int, row: tuple[int, ...], hs: tuple[int, ...],
        f_value=_f_value,
        ) -> tuple[Fraction, Fraction]:
    a, b, c, d, e, f, g, k, l = row
    lhs = (
        f_value(level, (f, c, d, e, g, l)) *
        f_value(level, (a, b, l, e, f, k)))
    rhs = sum((
        f_value(level, (a, b, c, g, f, h)) *
        f_value(level, (a, h, d, e, g, k)) *
        f_value(level, (b, c, d, k, h, l))
        for h in hs), Fraction(0))
    return lhs, rhs


def _hexagon_dense_value(
        level: int, row: tuple[int, ...], labels: tuple[int, ...],
        f_value=_f_value,
        ) -> tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]]:
    a, b, c, d, e, g = row
    f0 = f_value(level, (a, c, b, d, e, g))
    lhs1 = _r_value(level, c, a, e) * f0 * _r_value(level, c, b, g)
    lhs2 = _rinv_value(level, a, c, e) * f0 * _rinv_value(level, b, c, g)
    rhs1 = Fraction(0)
    rhs2 = Fraction(0)
    for f in labels:
        fac = (
            f_value(level, (c, a, b, d, e, f)) *
            f_value(level, (a, b, c, d, f, g)))
        if fac == 0:
            continue
        rhs1 += fac * _r_value(level, c, f, d)
        rhs2 += fac * _rinv_value(level, f, c, d)
    return (lhs1, rhs1), (lhs2, rhs2)


def _hexagon_path_value(
        level: int, row: tuple[int, ...], fs: tuple[int, ...],
        f_value=_f_value,
        ) -> tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]]:
    a, b, c, d, e, g = row
    f0 = f_value(level, (a, c, b, d, e, g))
    lhs1 = _r_value(level, c, a, e) * f0 * _r_value(level, c, b, g)
    lhs2 = _rinv_value(level, a, c, e) * f0 * _rinv_value(level, b, c, g)
    rhs1 = sum((
        f_value(level, (c, a, b, d, e, f)) *
        f_value(level, (a, b, c, d, f, g)) *
        _r_value(level, c, f, d)
        for f in fs), Fraction(0))
    rhs2 = sum((
        f_value(level, (c, a, b, d, e, f)) *
        f_value(level, (a, b, c, d, f, g)) *
        _rinv_value(level, f, c, d)
        for f in fs), Fraction(0))
    return (lhs1, rhs1), (lhs2, rhs2)


def _synthetic_exact_differential() -> None:
    for level in range(1, 5):
        labels = tuple(range(level + 1))
        path_pentagon = dict(Q.pentagon_path_rows(level, labels))
        dense_pentagon_failures = []
        for row in Q.pentagon_dense_rows(level, labels):
            dense = _pentagon_dense_value(level, row, labels)
            if row not in path_pentagon:
                assert dense == (Fraction(0), Fraction(0))
                continue
            path = _pentagon_path_value(level, row, path_pentagon[row])
            assert dense == path
            if dense[0] != dense[1]:
                dense_pentagon_failures.append(Q.pentagon_failure_message(row))
        path_pentagon_failures = [
            Q.pentagon_failure_message(row)
            for row, hs in Q.pentagon_path_rows(level, labels)
            if _pentagon_path_value(level, row, hs)[0] !=
                _pentagon_path_value(level, row, hs)[1]
        ]
        assert dense_pentagon_failures == path_pentagon_failures

        path_hexagon = dict(Q.hexagon_path_rows(level, labels))
        dense_hexagon_failures = []
        for row in Q.hexagon_dense_rows(level, labels):
            dense = _hexagon_dense_value(level, row, labels)
            if row not in path_hexagon:
                assert dense == (
                    (Fraction(0), Fraction(0)),
                    (Fraction(0), Fraction(0)))
                continue
            path = _hexagon_path_value(level, row, path_hexagon[row])
            assert dense == path
            messages = Q.hexagon_failure_messages(row)
            if dense[0][0] != dense[0][1]:
                dense_hexagon_failures.append(messages[0])
            elif dense[1][0] != dense[1][1]:
                dense_hexagon_failures.append(messages[1])
        path_hexagon_failures = []
        for row, fs in Q.hexagon_path_rows(level, labels):
            value = _hexagon_path_value(level, row, fs)
            messages = Q.hexagon_failure_messages(row)
            if value[0][0] != value[0][1]:
                path_hexagon_failures.append(messages[0])
            elif value[1][0] != value[1][1]:
                path_hexagon_failures.append(messages[1])
        assert dense_hexagon_failures == path_hexagon_failures
        assert dense_pentagon_failures[:1] == path_pentagon_failures[:1]
        assert dense_hexagon_failures[:1] == path_hexagon_failures[:1]


def _failure_coordinate_one_fault_gates() -> None:
    level = 4
    labels = tuple(range(level + 1))
    dense_pentagon_messages = [
        Q.pentagon_failure_message(row)
        for row in Q.pentagon_dense_rows(level, labels)
        if Q.pentagon_row_is_path(level, row) and (
            Q.pentagon_lhs_support(level, row) or
            Q.pentagon_path_h(level, row, labels))
    ]
    path_pentagon_messages = [
        Q.pentagon_failure_message(row)
        for row, hs in Q.pentagon_path_rows(level, labels)
        if Q.pentagon_lhs_support(level, row) or hs
    ]
    assert dense_pentagon_messages == path_pentagon_messages

    dense_hexagon_messages = [
        message
        for row in Q.hexagon_dense_rows(level, labels)
        if Q.hexagon_row_is_path(level, row)
        for message in Q.hexagon_failure_messages(row)
    ]
    path_hexagon_messages = [
        message
        for row, _fs in Q.hexagon_path_rows(level, labels)
        for message in Q.hexagon_failure_messages(row)
    ]
    assert dense_hexagon_messages == path_hexagon_messages

    for messages in (path_pentagon_messages, path_hexagon_messages):
        for position in (0, len(messages) // 2, len(messages) - 1):
            dense_first_fault = next(
                message for index, message in enumerate(messages)
                if index == position)
            path_first_fault = messages[position]
            assert dense_first_fault == path_first_fault

    def one_f_fault(fault_key):
        def value(candidate_level, key):
            exact = _f_value(candidate_level, key)
            return -exact if key == fault_key else exact
        return value

    retained_pentagon = list(Q.pentagon_path_rows(level, labels))
    for position in (0, len(retained_pentagon) // 2,
                     len(retained_pentagon) - 1):
        row, hs = retained_pentagon[position]
        a, b, c, d, e, f, g, k, l = row
        keys = [
            (f, c, d, e, g, l), (a, b, l, e, f, k),
            *((a, b, c, g, f, h) for h in labels),
            *((a, h, d, e, g, k) for h in labels),
            *((b, c, d, k, h, l) for h in labels),
        ]
        fault_key = next(key for key in keys if Q.f_support(level, *key))
        value = one_f_fault(fault_key)
        assert _pentagon_dense_value(level, row, labels, value) == (
            _pentagon_path_value(level, row, hs, value))

    dropped_pentagon = [
        row for row in Q.pentagon_dense_rows(level, labels)
        if not Q.pentagon_row_is_path(level, row)]
    eligible_dropped_pentagon = []
    for row in dropped_pentagon:
        a, b, c, d, e, f, g, k, l = row
        keys = [
            (f, c, d, e, g, l), (a, b, l, e, f, k),
            *((a, b, c, g, f, h) for h in labels),
            *((a, h, d, e, g, k) for h in labels),
            *((b, c, d, k, h, l) for h in labels),
        ]
        supported = [key for key in keys if Q.f_support(level, *key)]
        if supported:
            eligible_dropped_pentagon.append((row, supported[0]))
    for position in (0, len(eligible_dropped_pentagon) // 2,
                     len(eligible_dropped_pentagon) - 1):
        row, fault_key = eligible_dropped_pentagon[position]
        assert _pentagon_dense_value(
            level, row, labels, one_f_fault(fault_key)) == (
                Fraction(0), Fraction(0))

    retained_hexagon = list(Q.hexagon_path_rows(level, labels))
    for position in (0, len(retained_hexagon) // 2,
                     len(retained_hexagon) - 1):
        row, fs = retained_hexagon[position]
        a, b, c, d, e, g = row
        keys = [
            (a, c, b, d, e, g),
            *((c, a, b, d, e, f) for f in labels),
            *((a, b, c, d, f, g) for f in labels),
        ]
        fault_key = next(key for key in keys if Q.f_support(level, *key))
        value = one_f_fault(fault_key)
        assert _hexagon_dense_value(level, row, labels, value) == (
            _hexagon_path_value(level, row, fs, value))

    dropped_hexagon = [
        row for row in Q.hexagon_dense_rows(level, labels)
        if not Q.hexagon_row_is_path(level, row)]
    eligible_dropped_hexagon = []
    for row in dropped_hexagon:
        a, b, c, d, e, g = row
        keys = [
            (a, c, b, d, e, g),
            *((c, a, b, d, e, f) for f in labels),
            *((a, b, c, d, f, g) for f in labels),
        ]
        supported = [key for key in keys if Q.f_support(level, *key)]
        if supported:
            eligible_dropped_hexagon.append((row, supported[0]))
    for position in (0, len(eligible_dropped_hexagon) // 2,
                     len(eligible_dropped_hexagon) - 1):
        row, fault_key = eligible_dropped_hexagon[position]
        assert _hexagon_dense_value(
            level, row, labels, one_f_fault(fault_key)) == (
                (Fraction(0), Fraction(0)),
                (Fraction(0), Fraction(0)))


def _permutation_and_overskip_gates() -> None:
    for level in range(1, 4):
        for labels in permutations(range(level + 1)):
            _prove_support_and_order(level, labels)
    for level in (4, 5):
        labels = tuple(range(level + 1))
        for order in (
                tuple(reversed(labels)), labels[1:] + labels[:1]):
            _prove_support_and_order(level, order)

    witness = None
    for row, hs in Q.pentagon_path_rows(2):
        _a, _b, _c, _d, e, f, _g, _k, l = row
        if not Q.fusion(2, f, l, e) and hs:
            witness = row, hs
            break
    assert witness == ((1, 1, 1, 1, 0, 0, 1, 1, 2), (0, 2))


def _frozen_qualification_and_negatives() -> None:
    document = Q.load_qualification()
    assert document == Q.build_qualification()
    assert document["body"]["levels"] == list(range(5, 15))
    assert not any(document["body"]["authority_boundaries"].values())
    assert document["body"]["scope"][
        "hexagon_requires_prior_braided_commutativity"] is True
    bindings = document["body"]["source_bindings"]
    assert [row["role"] for row in bindings] == [
        "builder_and_exact_a1_fusion_rule",
        "strict_qualification_schema",
        "dense_scalar_verifier",
    ]
    assert all("test" not in row["relative_path"] for row in bindings)
    for row in bindings:
        raw = (Q.REPO / row["relative_path"]).read_bytes()
        assert (len(raw), hashlib.sha256(raw).hexdigest()) == (
            row["byte_count"], row["sha256"])
    for row in document["body"]["counts"]:
        assert row == {"level": row["level"], **Q.scheduler_counts(row["level"])}

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        tampered = CI.loads_exact_json(
            Q.QUALIFICATION_PATH.read_text(encoding="utf-8"))
        tampered["body"]["counts"][0]["path_pentagon_row_count"] += 1
        tampered_path = root / "tampered.json"
        tampered_path.write_bytes(CI.canonical_bytes(tampered) + b"\n")
        try:
            Q.load_qualification(tampered_path)
        except Q.A1FusionPathSchedulerQualificationRejected:
            pass
        else:
            raise AssertionError("tampered scheduler qualification was accepted")

        noncanonical_path = root / "noncanonical.json"
        noncanonical_path.write_text(
            Q.QUALIFICATION_PATH.read_text(encoding="utf-8") + "\n",
            encoding="utf-8")
        try:
            Q.load_qualification(noncanonical_path)
        except Q.A1FusionPathSchedulerQualificationRejected:
            pass
        else:
            raise AssertionError("noncanonical qualification was accepted")


def _public_closure_and_coordinated_remint_negatives() -> None:
    for owner, direct_name, alias_name in (
            (Q, "scheduler_counts", "_PRODUCTION_SCHEDULER_COUNTS"),
            (Q, "_build_qualification_core", "_PRODUCTION_BUILD_CORE"),
            (Q.hashlib, "sha256", "_PRODUCTION_HASHLIB_SHA256"),
            (Q.CI, "canonical_bytes", "_PRODUCTION_CANONICAL_BYTES"),
            (Q.CI, "loads_exact_json", "_PRODUCTION_LOADS_EXACT_JSON"),
            (Q.jsonschema, "Draft202012Validator",
             "_PRODUCTION_JSONSCHEMA_VALIDATOR"),
            (Q.Path, "read_bytes", "_PRODUCTION_PATH_READ_BYTES"),
            (Q.Path, "read_text", "_PRODUCTION_PATH_READ_TEXT")):
        direct = getattr(owner, direct_name)
        alias = getattr(Q, alias_name)
        for replace_direct, replace_alias in (
                (True, False), (False, True), (True, True)):
            entered = []

            def forged(*_arguments, **_keywords):
                entered.append(True)
                raise AssertionError("forged scheduler closure entered")

            try:
                if replace_direct:
                    setattr(owner, direct_name, forged)
                if replace_alias:
                    setattr(Q, alias_name, forged)
                try:
                    Q.load_qualification()
                except Q.A1FusionPathSchedulerQualificationRejected as exc:
                    assert "callpoint changed" in str(exc)
                else:
                    raise AssertionError("forged scheduler closure was accepted")
                assert entered == []
            finally:
                setattr(owner, direct_name, direct)
                setattr(Q, alias_name, alias)

    for direct_name, alias_name, caller_name in (
            ("build_qualification", "_PRODUCTION_BUILD_QUALIFICATION",
             "load_qualification"),
            ("load_qualification", "_PRODUCTION_LOAD_QUALIFICATION",
             "build_qualification")):
        direct = getattr(Q, direct_name)
        alias = getattr(Q, alias_name)
        for replace_direct, replace_alias in (
                (True, False), (False, True), (True, True)):
            entered = []

            def forged(*_arguments, **_keywords):
                entered.append(True)
                raise AssertionError("forged scheduler public route entered")

            try:
                if replace_direct:
                    setattr(Q, direct_name, forged)
                if replace_alias:
                    setattr(Q, alias_name, forged)
                try:
                    getattr(Q, caller_name)()
                except Q.A1FusionPathSchedulerQualificationRejected as exc:
                    assert "public route changed" in str(exc)
                else:
                    raise AssertionError("forged public route was accepted")
                assert entered == []
            finally:
                setattr(Q, direct_name, direct)
                setattr(Q, alias_name, alias)

    for direct_name, alias_name, forged_value in (
            ("LEVELS", "_PRODUCTION_LEVELS", tuple(range(5, 14))),
            ("VERIFY_SHA256", "_PRODUCTION_VERIFY_SHA256", "0" * 64),
            ("SCHEMA_PATH", "_PRODUCTION_SCHEMA_PATH",
             Q.SCHEMA_PATH.with_name("forged.schema.json")),
            ("QUALIFICATION_PATH", "_PRODUCTION_QUALIFICATION_PATH",
             Q.QUALIFICATION_PATH.with_name("forged.json"))):
        direct = getattr(Q, direct_name)
        alias = getattr(Q, alias_name)
        for replace_direct, replace_alias in (
                (True, False), (False, True), (True, True)):
            try:
                if replace_direct:
                    setattr(Q, direct_name, forged_value)
                if replace_alias:
                    setattr(Q, alias_name, forged_value)
                try:
                    Q.load_qualification()
                except Q.A1FusionPathSchedulerQualificationRejected as exc:
                    assert "protocol changed" in str(exc)
                else:
                    raise AssertionError(
                        "forged scheduler protocol value was accepted")
            finally:
                setattr(Q, direct_name, direct)
                setattr(Q, alias_name, alias)

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        reminted = CI.loads_exact_json(
            Q.QUALIFICATION_PATH.read_text(encoding="utf-8"))
        reminted["body"]["counts"][0]["path_pentagon_row_count"] += 1
        reminted["body"]["aggregate"]["path_pentagon_row_count"] += 1
        reminted["qualification_id"] = (
            "symmetry-a1-fusion-path-scheduler-qualification-sha256:" +
            hashlib.sha256(
                b"autoTQFT\0symmetry-a1-fusion-path-scheduler@v1\0" +
                CI.canonical_bytes(reminted["body"])).hexdigest())
        reminted_path = root / "coordinated-remint.json"
        reminted_path.write_bytes(CI.canonical_bytes(reminted) + b"\n")

        original_direct = Q.scheduler_counts
        original_alias = Q._PRODUCTION_SCHEDULER_COUNTS
        entered = []

        def forged_counts(level):
            entered.append(level)
            row = original_direct(level)
            if level == 5:
                row["path_pentagon_row_count"] += 1
            return row

        try:
            Q.scheduler_counts = forged_counts
            Q._PRODUCTION_SCHEDULER_COUNTS = forged_counts
            try:
                Q.load_qualification(reminted_path)
            except Q.A1FusionPathSchedulerQualificationRejected as exc:
                assert "callpoint changed" in str(exc)
            else:
                raise AssertionError("coordinated scheduler remint was accepted")
            assert entered == []
        finally:
            Q.scheduler_counts = original_direct
            Q._PRODUCTION_SCHEDULER_COUNTS = original_alias


def main() -> int:
    _static_boundary()
    for level in range(1, 6):
        assert _explicit_counts(level) == Q.scheduler_counts(level)
        _prove_support_and_order(level, tuple(range(level + 1)))
    _synthetic_exact_differential()
    _failure_coordinate_one_fault_gates()
    _permutation_and_overskip_gates()
    _frozen_qualification_and_negatives()
    _public_closure_and_coordinated_remint_negatives()
    print(
        "symmetry_a1_fusion_path_scheduler_qualification_test=PASS "
        "support_exact=true order_exact=true first_failure_exact=true "
        "pentagon_full=true both_hexagons_full=true julia_real=false "
        "authority=false")
    return 0


if __name__ == "__main__":
    main()
