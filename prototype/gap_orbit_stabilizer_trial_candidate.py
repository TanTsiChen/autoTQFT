"""Proposal-only GAP orbit/stabilizer trial on one exact pointed ``V4`` control.

GAP receives a complete scalar ``(N,F,R)`` presentation and a custom right
action obtained from the repository pullback by inversion.  Before GAP's
``OrbitStabilizer`` routine is called, the GAP program exhaustively checks the
identity law and all 108 right-action equations.  A deliberately wrong direct
pullback is separately required to violate the law.

The GAP output is only an untrusted proposal.  Python reconstructs the finite
group, action, orbit, and stabilizer without invoking GAP and passes all three
orbit points through the existing exact ordinary fusion and braided checkers.
This module has no category, equivalence, identity, admission, release, writer,
or product authority and is not connected to production runtime.
"""

from __future__ import annotations

import copy
import hashlib
import itertools
import json
import os
import re
import subprocess


SCHEMA = "gap-v4-fr-orbit-stabilizer-trial@candidate-v1"
PROFILE = "exact-finite-fr-action-differential@candidate-v1"
PROTOCOL_MAGIC = "AUTOTQFT_GAP_V4_FR_ORBIT_STABILIZER_TRIAL|1"
AUDITED_GAP_VERSION = "4.16.0"
RECORDED_OFFICIAL_GAP_ARCHIVE_SHA256 = (
    "aaa296b32a5d7bf25fd80f241d23ec1f58b74e991ae730fafe40e54eb3af6e7e"
)
GAP_FLAGS = ("-A", "-q", "-b", "-r")

AUTHORITY = {
    "status": "proposal-trial-only",
    "category": False,
    "f_symbols": False,
    "r_symbols": False,
    "equivalence": False,
    "orbit_completeness": False,
    "identity": False,
    "admission": False,
    "release": False,
    "writer": False,
    "product": False,
    "backend_completeness": False,
    "executable_source_binding": False,
}

ENVIRONMENT_BOUNDARY = {
    "release_metadata_record": {
        "gap_version": AUDITED_GAP_VERSION,
        "recorded_official_gap_archive_sha256":
            RECORDED_OFFICIAL_GAP_ARCHIVE_SHA256,
        "status": "recorded-not-executable-bound",
    },
    "runtime_observation": "GAPInfo.Version only",
    "executable_source_binding": {
        "outcome": "NOT_PROVED",
        "authority": False,
    },
    "authenticated_production_environment": "OPEN",
}

LABELS = ("1", "x", "y", "z")
POINTS = (1, 2, 3, 4)
BITS = {
    1: (0, 0),
    2: (1, 0),
    3: (0, 1),
    4: (1, 1),
}
POINT_BY_BITS = {value: point for point, value in BITS.items()}
GENERATOR_ROWS = (
    ("g", (1, 3, 2, 4)),
    ("h", (1, 2, 4, 3)),
)
EXPECTED_ELEMENTS = tuple(
    sorted((1,) + permutation for permutation in itertools.permutations((2, 3, 4)))
)
EXPECTED_STABILIZER = ((1, 2, 3, 4), (1, 4, 3, 2))
EXPECTED_R_BY_KERNEL = {
    "x": (1, 1, 1, 1, -1, -1, 1, -1, -1),
    "y": (-1, 1, -1, 1, 1, 1, -1, 1, -1),
    "z": (-1, -1, 1, -1, -1, 1, 1, 1, 1),
}


class TrialValidationError(ValueError):
    """The GAP proposal or independently replayed document failed closed."""


def canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


def canonical_sha256(value):
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def _add(left, right):
    return POINT_BY_BITS[
        (
            BITS[left][0] ^ BITS[right][0],
            BITS[left][1] ^ BITS[right][1],
        )
    ]


def _fixture():
    f_keys = []
    for left in (2, 3, 4):
        for middle in (2, 3, 4):
            for right in (2, 3, 4):
                left_channel = _add(left, middle)
                right_channel = _add(middle, right)
                output = _add(left_channel, right)
                f_keys.append(
                    [
                        left,
                        middle,
                        right,
                        output,
                        left_channel,
                        right_channel,
                    ]
                )
    r_keys = [
        [left, right, _add(left, right)]
        for left in (2, 3, 4)
        for right in (2, 3, 4)
    ]
    start_r = [
        -1 if BITS[left][0] and BITS[right][0] else 1
        for left, right, _output in r_keys
    ]
    return {
        "mathematical_object": "pointed V4 scalar F/R control",
        "label_order": list(LABELS),
        "point_order": list(POINTS),
        "coordinate_bits": [list(BITS[point]) for point in POINTS],
        "f_key_order": f_keys,
        "r_key_order": r_keys,
        "start": {
            "f_values": [1] * len(f_keys),
            "r_values": start_r,
        },
    }


def _gap_product(left, right):
    """GAP permutation product: ``i^(left*right)=(i^left)^right``."""
    return tuple(right[left[index] - 1] for index in range(len(left)))


def _inverse(permutation):
    result = [None] * len(permutation)
    for source, target in enumerate(permutation, 1):
        result[target - 1] = source
    return tuple(result)


def _point_tuple(point):
    return (tuple(point["f_values"]), tuple(point["r_values"]))


def _point_document(point):
    f_values, r_values = point
    return {"f_values": list(f_values), "r_values": list(r_values)}


def _pullback(point, sigma, fixture):
    """Repository pullback ``P_sigma(X)=X composed with sigma``."""
    f_values, r_values = point
    f_positions = {
        tuple(key): index for index, key in enumerate(fixture["f_key_order"])
    }
    r_positions = {
        tuple(key): index for index, key in enumerate(fixture["r_key_order"])
    }
    pulled_f = []
    for key in fixture["f_key_order"]:
        source = tuple(sigma[value - 1] for value in key)
        if source not in f_positions:
            raise TrialValidationError("F pullback left the complete key universe")
        pulled_f.append(f_values[f_positions[source]])
    pulled_r = []
    for key in fixture["r_key_order"]:
        source = tuple(sigma[value - 1] for value in key)
        if source not in r_positions:
            raise TrialValidationError("R pullback left the complete key universe")
        pulled_r.append(r_values[r_positions[source]])
    return tuple(pulled_f), tuple(pulled_r)


def _right_action(point, group_element, fixture):
    return _pullback(point, _inverse(group_element), fixture)


def _bad_right_action(point, group_element, fixture):
    return _pullback(point, group_element, fixture)


def _csv(values):
    return ",".join(str(value) for value in values)


GAP_PROGRAM = r'''
SizeScreen([100000, 100000]);;

PrintIntList := function(values)
  local index;
  for index in [1..Length(values)] do
    if index > 1 then Print(","); fi;
    Print(values[index]);
  od;
end;;

PrintKeyList := function(keys)
  local index;
  for index in [1..Length(keys)] do
    if index > 1 then Print(";"); fi;
    PrintIntList(keys[index]);
  od;
end;;

ImageTuple := permutation -> List([1..4], point -> point^permutation);;

addTable := [
  [1,2,3,4],
  [2,1,4,3],
  [3,4,1,2],
  [4,3,2,1]
];;
V4Add := function(left, right)
  return addTable[left][right];
end;;

fKeys := [];;
for left in [2..4] do
  for middle in [2..4] do
    for right in [2..4] do
      leftChannel := V4Add(left, middle);;
      rightChannel := V4Add(middle, right);;
      output := V4Add(leftChannel, right);;
      Add(fKeys,
          [left,middle,right,output,leftChannel,rightChannel]);
    od;
  od;
od;
rKeys := [];;
for left in [2..4] do
  for right in [2..4] do
    Add(rKeys, [left,right,V4Add(left,right)]);
  od;
od;
firstBit := [0,1,0,1];;
startF := List(fKeys, key -> 1);;
startR := List(rKeys,
  key -> (-1)^(firstBit[key[1]] * firstBit[key[2]]));;
start := Immutable([Immutable(startF), Immutable(startR)]);;

PullbackFR := function(point, sigma)
  local fOut, rOut, key, sourceKey, position;
  fOut := [];
  for key in fKeys do
    sourceKey := List(key, label -> label^sigma);
    position := Position(fKeys, sourceKey);
    if position = fail then Error("F pullback left key universe"); fi;
    Add(fOut, point[1][position]);
  od;
  rOut := [];
  for key in rKeys do
    sourceKey := List(key, label -> label^sigma);
    position := Position(rKeys, sourceKey);
    if position = fail then Error("R pullback left key universe"); fi;
    Add(rOut, point[2][position]);
  od;
  return Immutable([Immutable(fOut), Immutable(rOut)]);
end;;

ActFR := function(point, element)
  return PullbackFR(point, Inverse(element));
end;;
BadActFR := function(point, element)
  return PullbackFR(point, element);
end;;

g := (2,3);;
h := (3,4);;
group := Group(g,h);;
elementRows := List(
  AsList(group),
  element -> [ImageTuple(element), ImageTuple(Inverse(element)), element]);;
Sort(elementRows, function(left, right) return left[1] < right[1]; end);;
elements := List(elementRows, row -> row[3]);;

domain := Set(List(elements, element -> ActFR(start, element)));;
identityChecks := 0;;
lawChecks := 0;;
for point in domain do
  if ActFR(point, One(group)) <> point then
    Error("right action identity law failed before OrbitStabilizer");
  fi;
  identityChecks := identityChecks + 1;
  for leftElement in elements do
    for rightElement in elements do
      if ActFR(ActFR(point, leftElement), rightElement) <>
         ActFR(point, leftElement * rightElement) then
        Error("right action composition law failed before OrbitStabilizer");
      fi;
      lawChecks := lawChecks + 1;
    od;
  od;
od;
if Length(domain) <> 3 or identityChecks <> 3 or lawChecks <> 108 then
  Error("right action preflight census failed before OrbitStabilizer");
fi;

badFailureCount := 0;;
for point in domain do
  for leftElement in elements do
    for rightElement in elements do
      if BadActFR(BadActFR(point, leftElement), rightElement) <>
         BadActFR(point, leftElement * rightElement) then
        badFailureCount := badFailureCount + 1;
      fi;
    od;
  od;
od;
badLeft := BadActFR(BadActFR(start,g),h);;
badRight := BadActFR(start,g*h);;
if badFailureCount = 0 or badLeft = badRight then
  Error("deliberately invalid right action was not rejected before OrbitStabilizer");
fi;

orbitStabilizer := OrbitStabilizer(group, start, ActFR);;
orbit := Set(orbitStabilizer.orbit);;
if orbit <> domain then Error("OrbitStabilizer orbit differs from preflight domain"); fi;
stabilizerRows := List(
  AsList(orbitStabilizer.stabilizer),
  element -> ImageTuple(element));;
Sort(stabilizerRows);;

Print("AUTOTQFT_GAP_V4_FR_ORBIT_STABILIZER_TRIAL|1\n");
Print("CORE|", GAPInfo.Version, "\n");
Print("METHOD|OrbitStabilizer-custom-inverse-pullback\n");
Print("GROUP_ORDER|", Size(group), "\n");
Print("GENERATOR|g|"); PrintIntList(ImageTuple(g)); Print("\n");
Print("GENERATOR|h|"); PrintIntList(ImageTuple(h)); Print("\n");
for row in elementRows do
  Print("ELEMENT|"); PrintIntList(row[1]); Print("|");
  PrintIntList(row[2]); Print("\n");
od;
for leftIndex in [1..Length(elements)] do
  multiplicationRow := [];
  for rightIndex in [1..Length(elements)] do
    Add(multiplicationRow,
        Position(elements, elements[leftIndex] * elements[rightIndex]));
  od;
  Print("MULTIPLICATION|", leftIndex, "|");
  PrintIntList(multiplicationRow); Print("\n");
od;
Print("F_KEYS|"); PrintKeyList(fKeys); Print("\n");
Print("F_VALUES|"); PrintIntList(startF); Print("\n");
Print("R_KEYS|"); PrintKeyList(rKeys); Print("\n");
Print("R_VALUES|"); PrintIntList(startR); Print("\n");
Print("PREFLIGHT|PROVED|", identityChecks, "|", lawChecks, "\n");
Print("BAD_ACTION|REJECTED|", badFailureCount, "|");
PrintIntList(ImageTuple(g)); Print("|");
PrintIntList(ImageTuple(h)); Print("|");
PrintIntList(ImageTuple(g*h)); Print("|");
PrintIntList(badLeft[2]); Print("|");
PrintIntList(badRight[2]); Print("\n");
for point in orbit do
  Print("ORBIT|"); PrintIntList(point[1]); Print("|");
  PrintIntList(point[2]); Print("\n");
od;
for stabilizerElement in stabilizerRows do
  Print("STABILIZER|"); PrintIntList(stabilizerElement); Print("\n");
od;
for pointIndex in [1..Length(orbit)] do
  actionRow := [];
  for element in elements do
    Add(actionRow, Position(orbit, ActFR(orbit[pointIndex], element)));
  od;
  Print("ACTION|", pointIndex, "|"); PrintIntList(actionRow); Print("\n");
od;
packageNames := SortedList(RecNames(GAPInfo.PackagesLoaded));;
for packageName in packageNames do
  packageRecord := GAPInfo.PackagesLoaded.(packageName);
  Print("PACKAGE|", packageName, "|", packageRecord[3], "|",
        packageRecord[2], "\n");
od;
Print("END\n");
QUIT;
'''.lstrip()

GAP_PROGRAM_SHA256 = hashlib.sha256(GAP_PROGRAM.encode("utf-8")).hexdigest()


def _strict_int(text, *, minimum=None, maximum=None):
    if not re.fullmatch(r"0|-?[1-9][0-9]*", text):
        raise TrialValidationError("non-canonical integer in GAP protocol")
    value = int(text)
    if minimum is not None and value < minimum:
        raise TrialValidationError("GAP protocol integer is below its range")
    if maximum is not None and value > maximum:
        raise TrialValidationError("GAP protocol integer is above its range")
    return value


def _safe_atom(text):
    if not re.fullmatch(r"[A-Za-z0-9_.+()-]+", text):
        raise TrialValidationError("unsafe atom in GAP protocol")
    return text


def _parse_int_list(text, length, *, minimum=None, maximum=None):
    values = [
        _strict_int(item, minimum=minimum, maximum=maximum)
        for item in text.split(",")
    ]
    if len(values) != length:
        raise TrialValidationError("wrong integer-list length in GAP protocol")
    return values


def _parse_key_list(text, count, arity):
    keys = [
        _parse_int_list(item, arity, minimum=1, maximum=4)
        for item in text.split(";")
    ]
    if len(keys) != count:
        raise TrialValidationError("wrong key-universe length in GAP protocol")
    return keys


def parse_gap_output(output):
    """Parse the fixed path-free protocol and canonicalize all finite sets."""
    if not isinstance(output, str) or not output.strip() or "\x00" in output:
        raise TrialValidationError("GAP orbit/stabilizer output is empty or malformed")
    lines = output.splitlines()
    if not lines or lines[0] != PROTOCOL_MAGIC or any(not line for line in lines):
        raise TrialValidationError("wrong GAP orbit/stabilizer protocol magic")
    cursor = 1

    def take(tag, length):
        nonlocal cursor
        if cursor >= len(lines):
            raise TrialValidationError("incomplete GAP orbit/stabilizer protocol")
        parts = lines[cursor].split("|")
        cursor += 1
        if len(parts) != length or parts[0] != tag:
            raise TrialValidationError("misordered GAP orbit/stabilizer protocol")
        return parts

    core = take("CORE", 2)
    method = take("METHOD", 2)
    order = take("GROUP_ORDER", 2)
    generators = []
    for expected_name in ("g", "h"):
        parts = take("GENERATOR", 3)
        if parts[1] != expected_name:
            raise TrialValidationError("GAP generator sequence differs from fixture")
        generators.append(
            {
                "name": expected_name,
                "image_tuple": _parse_int_list(
                    parts[2], 4, minimum=1, maximum=4
                ),
            }
        )
    elements = []
    for _index in range(6):
        parts = take("ELEMENT", 3)
        elements.append(
            {
                "image_tuple": _parse_int_list(
                    parts[1], 4, minimum=1, maximum=4
                ),
                "inverse_pullback_tuple": _parse_int_list(
                    parts[2], 4, minimum=1, maximum=4
                ),
            }
        )
    multiplication = []
    for expected_index in range(1, 7):
        parts = take("MULTIPLICATION", 3)
        if _strict_int(parts[1], minimum=1, maximum=6) != expected_index:
            raise TrialValidationError("GAP multiplication rows are misindexed")
        multiplication.append(
            _parse_int_list(parts[2], 6, minimum=1, maximum=6)
        )
    fixture = _fixture()
    f_keys = take("F_KEYS", 2)
    f_values = take("F_VALUES", 2)
    r_keys = take("R_KEYS", 2)
    r_values = take("R_VALUES", 2)
    fixture["f_key_order"] = _parse_key_list(f_keys[1], 27, 6)
    fixture["r_key_order"] = _parse_key_list(r_keys[1], 9, 3)
    fixture["start"] = {
        "f_values": _parse_int_list(f_values[1], 27),
        "r_values": _parse_int_list(r_values[1], 9),
    }
    preflight_parts = take("PREFLIGHT", 4)
    preflight = {
        "outcome": _safe_atom(preflight_parts[1]),
        "identity_equations": _strict_int(preflight_parts[2], minimum=0),
        "right_action_equations": _strict_int(preflight_parts[3], minimum=0),
        "executed_before_orbit_stabilizer": True,
    }
    bad_parts = take("BAD_ACTION", 8)
    invalid_action = {
        "outcome": _safe_atom(bad_parts[1]),
        "failed_right_action_equations": _strict_int(
            bad_parts[2], minimum=0
        ),
        "witness": {
            "g": _parse_int_list(bad_parts[3], 4, minimum=1, maximum=4),
            "h": _parse_int_list(bad_parts[4], 4, minimum=1, maximum=4),
            "g_times_h": _parse_int_list(
                bad_parts[5], 4, minimum=1, maximum=4
            ),
            "left_r_values": _parse_int_list(bad_parts[6], 9),
            "right_r_values": _parse_int_list(bad_parts[7], 9),
        },
        "rejected_before_orbit_stabilizer": True,
    }
    orbit = []
    for _index in range(3):
        parts = take("ORBIT", 3)
        orbit.append(
            {
                "f_values": _parse_int_list(parts[1], 27),
                "r_values": _parse_int_list(parts[2], 9),
            }
        )
    stabilizer = []
    for _index in range(2):
        parts = take("STABILIZER", 2)
        stabilizer.append(
            _parse_int_list(parts[1], 4, minimum=1, maximum=4)
        )
    action_table = []
    for expected_index in range(1, 4):
        parts = take("ACTION", 3)
        if _strict_int(parts[1], minimum=1, maximum=3) != expected_index:
            raise TrialValidationError("GAP action rows are misindexed")
        action_table.append(
            _parse_int_list(parts[2], 6, minimum=1, maximum=3)
        )
    packages = []
    while cursor < len(lines) and lines[cursor].startswith("PACKAGE|"):
        parts = take("PACKAGE", 4)
        packages.append(
            {
                "record_name": _safe_atom(parts[1]),
                "declared_name": _safe_atom(parts[2]),
                "version": _safe_atom(parts[3]),
            }
        )
    take("END", 1)
    if cursor != len(lines):
        raise TrialValidationError("trailing GAP orbit/stabilizer protocol data")
    if packages != sorted(packages, key=lambda item: item["record_name"]):
        raise TrialValidationError("GAP package observations are not canonical")
    if elements != sorted(elements, key=lambda item: item["image_tuple"]):
        raise TrialValidationError("GAP elements are not canonically ordered")
    if orbit != sorted(
        orbit, key=lambda point: point["f_values"] + point["r_values"]
    ):
        raise TrialValidationError("GAP orbit is not canonically ordered")
    if stabilizer != sorted(stabilizer):
        raise TrialValidationError("GAP stabilizer is not canonically ordered")
    return {
        "core": {"name": "GAP", "version": _safe_atom(core[1])},
        "method": _safe_atom(method[1]),
        "fixture": fixture,
        "group": {
            "order": _strict_int(order[1], minimum=1),
            "generators": generators,
            "elements": elements,
            "multiplication_table": multiplication,
            "multiplication_convention":
                "i^(left*right)=(i^left)^right",
        },
        "preflight": preflight,
        "invalid_direct_pullback_action": invalid_action,
        "orbit": orbit,
        "stabilizer_elements": stabilizer,
        "action_table": action_table,
        "loaded_packages": packages,
    }


def _nonterminal(reason_code, **details):
    result = {
        "outcome": "NONTERMINAL",
        "reason_code": reason_code,
        "empty_orbit_claim": False,
        "empty_stabilizer_claim": False,
        "completeness_claim": False,
    }
    result.update(details)
    return result


def run_gap_backend(gap_bin):
    """Return an untrusted proposal or a typed nonterminal backend state."""
    if not isinstance(gap_bin, str) or not gap_bin.strip():
        return _nonterminal("GAP_BIN_MISSING")
    try:
        process = subprocess.run(
            [gap_bin, *GAP_FLAGS],
            input=GAP_PROGRAM,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
    except OSError:
        return _nonterminal("GAP_EXECUTION_UNAVAILABLE")
    if process.returncode != 0:
        return _nonterminal(
            "GAP_PROCESS_FAILED",
            exit_code=process.returncode,
            partial_stdout_consumed=False,
        )
    if process.stderr.strip():
        return _nonterminal("GAP_STDERR_NONEMPTY", partial_stdout_consumed=False)
    try:
        export = parse_gap_output(process.stdout)
    except TrialValidationError:
        return _nonterminal("GAP_OUTPUT_MALFORMED", partial_stdout_consumed=False)
    return {"outcome": "PROPOSAL", "gap_export": export}


def _validate_permutation(permutation):
    return (
        isinstance(permutation, tuple)
        and len(permutation) == 4
        and set(permutation) == set(POINTS)
        and permutation[0] == 1
    )


def _expected_multiplication(elements):
    positions = {element: index + 1 for index, element in enumerate(elements)}
    return [
        [positions[_gap_product(left, right)] for right in elements]
        for left in elements
    ]


def _based_ring_spec(point, fixture):
    labels = fixture["label_order"]
    by_point = {index + 1: label for index, label in enumerate(labels)}
    fusion = []
    for left in POINTS:
        for right in POINTS:
            fusion.append(
                {
                    "a": by_point[left],
                    "b": by_point[right],
                    "c": by_point[_add(left, right)],
                    "n": 1,
                }
            )
    return {
        "schema_version": "BraidedFusionCategoryPresentationSpec@v1-draft",
        "convention_version": "autotqft-braided-conventions@v0-draft",
        "basis_labels": labels,
        "unit_label": "1",
        "dual": {label: label for label in labels},
        "fusion_coefficients": fusion,
        "f_symbols": {
            "|".join(by_point[value] for value in key): value
            for key, value in zip(fixture["f_key_order"], point[0])
        },
        "r_symbols": {
            "|".join(by_point[value] for value in key): value
            for key, value in zip(fixture["r_key_order"], point[1])
        },
    }


def _repo_python_checks(fixture, orbit, elements):
    """Exercise existing exact Python oracles without treating them as independent."""
    import identity
    import verify_braided
    import verify_fusion_category

    start = _point_tuple(fixture["start"])
    start_spec = _based_ring_spec(start, fixture)
    positions = {label: index + 1 for index, label in enumerate(LABELS)}
    oracle = sorted(
        tuple(positions[mapping[label]] for label in LABELS)
        for mapping in identity.automorphisms(start_spec)
    )
    if oracle != list(elements):
        raise TrialValidationError(
            "GAP elements differ from the repository exhaustive Aut(N) oracle"
        )
    verifier_rows = []
    for index, point in enumerate(orbit, 1):
        spec = _based_ring_spec(point, fixture)
        fusion = verify_fusion_category.check(spec)
        braided = verify_braided.check(spec)
        if fusion.get("outcome") != "PROVED" or braided.get("outcome") != "PROVED":
            raise TrialValidationError(
                "an orbit point failed the existing exact ordinary verifier"
            )
        verifier_rows.append(
            {
                "canonical_orbit_index": index,
                "fusion_outcome": fusion["outcome"],
                "braided_outcome": braided["outcome"],
                "fusion_checker": fusion["checker"],
                "braided_checker": braided["checker"],
            }
        )
    return {
        "exhaustive_aut_n_oracle_order": len(oracle),
        "aut_n_element_for_element_match": True,
        "ordinary_exact_verifier_rows": verifier_rows,
    }


def _validate_export_shape(export):
    expected_top = {
        "core",
        "method",
        "fixture",
        "group",
        "preflight",
        "invalid_direct_pullback_action",
        "orbit",
        "stabilizer_elements",
        "action_table",
        "loaded_packages",
    }
    if not isinstance(export, dict) or set(export) != expected_top:
        raise TrialValidationError("GAP orbit/stabilizer export has the wrong shape")
    core = export["core"]
    if (
        not isinstance(core, dict)
        or set(core) != {"name", "version"}
        or core["name"] != "GAP"
        or not isinstance(core["version"], str)
    ):
        raise TrialValidationError("GAP core observation is malformed")
    _safe_atom(core["version"])
    if export["method"] != "OrbitStabilizer-custom-inverse-pullback":
        raise TrialValidationError("unexpected GAP orbit/stabilizer method")
    packages = export["loaded_packages"]
    if not isinstance(packages, list):
        raise TrialValidationError("GAP package observations are malformed")
    normalized_packages = []
    for package in packages:
        if not isinstance(package, dict) or set(package) != {
            "record_name",
            "declared_name",
            "version",
        }:
            raise TrialValidationError("GAP package observation has the wrong shape")
        normalized_packages.append(
            {
                key: _safe_atom(package[key])
                for key in ("record_name", "declared_name", "version")
            }
        )
    if normalized_packages != sorted(
        normalized_packages, key=lambda item: item["record_name"]
    ) or len({item["record_name"] for item in normalized_packages}) != len(
        normalized_packages
    ):
        raise TrialValidationError("GAP package observations are not canonical")


def _replay_export(export):
    """Recompute the complete tiny action without invoking GAP."""
    _validate_export_shape(export)
    fixture = _fixture()
    if export["fixture"] != fixture:
        raise TrialValidationError("GAP F/R fixture differs from the frozen control")
    group = export["group"]
    if not isinstance(group, dict) or set(group) != {
        "order",
        "generators",
        "elements",
        "multiplication_table",
        "multiplication_convention",
    }:
        raise TrialValidationError("GAP finite-group export has the wrong shape")
    if group["order"] != 6 or group["multiplication_convention"] != (
        "i^(left*right)=(i^left)^right"
    ):
        raise TrialValidationError("GAP group order or multiplication convention changed")
    expected_generators = [
        {"name": name, "image_tuple": list(permutation)}
        for name, permutation in GENERATOR_ROWS
    ]
    if group["generators"] != expected_generators:
        raise TrialValidationError("GAP generators differ from the frozen S3 action")
    elements = []
    for row in group["elements"]:
        if not isinstance(row, dict) or set(row) != {
            "image_tuple",
            "inverse_pullback_tuple",
        }:
            raise TrialValidationError("GAP element row has the wrong shape")
        element = tuple(row["image_tuple"])
        inverse_pullback = tuple(row["inverse_pullback_tuple"])
        if not _validate_permutation(element) or inverse_pullback != _inverse(element):
            raise TrialValidationError("invalid element or inverse-pullback bridge")
        elements.append(element)
    if tuple(elements) != EXPECTED_ELEMENTS or len(set(elements)) != 6:
        raise TrialValidationError("GAP did not export the complete canonical S3 set")
    expected_multiplication = _expected_multiplication(elements)
    if group["multiplication_table"] != expected_multiplication:
        raise TrialValidationError("GAP multiplication table failed independent replay")
    generated = {tuple(POINTS)}
    while True:
        expanded = generated | {
            _gap_product(element, generator)
            for element in generated
            for _name, generator in GENERATOR_ROWS
        }
        if expanded == generated:
            break
        generated = expanded
    if generated != set(elements):
        raise TrialValidationError("the declared generators do not generate all elements")

    n_checks = 0
    for element in elements:
        for left in POINTS:
            for right in POINTS:
                for output in POINTS:
                    source_n = 1 if _add(left, right) == output else 0
                    target_n = (
                        1
                        if _add(element[left - 1], element[right - 1])
                        == element[output - 1]
                        else 0
                    )
                    if source_n != target_n:
                        raise TrialValidationError("an exported element does not preserve N")
                    n_checks += 1

    start = _point_tuple(fixture["start"])
    orbit = sorted({_right_action(start, element, fixture) for element in elements})
    if len(orbit) != 3:
        raise TrialValidationError("independent F/R orbit does not have three points")
    expected_r_orbit = sorted(EXPECTED_R_BY_KERNEL.values())
    if [point[1] for point in orbit] != expected_r_orbit:
        raise TrialValidationError("independent F/R orbit differs from the frozen vectors")
    expected_orbit_document = [_point_document(point) for point in orbit]
    if export["orbit"] != expected_orbit_document:
        raise TrialValidationError("GAP orbit differs element-for-element")

    identity_checks = 0
    right_action_checks = 0
    identity = tuple(POINTS)
    for point in orbit:
        if _right_action(point, identity, fixture) != point:
            raise TrialValidationError("independent right-action identity law failed")
        identity_checks += 1
        for left in elements:
            for right in elements:
                if _right_action(
                    _right_action(point, left, fixture), right, fixture
                ) != _right_action(point, _gap_product(left, right), fixture):
                    raise TrialValidationError("independent right-action law failed")
                right_action_checks += 1
    expected_preflight = {
        "outcome": "PROVED",
        "identity_equations": 3,
        "right_action_equations": 108,
        "executed_before_orbit_stabilizer": True,
    }
    if (
        identity_checks != 3
        or right_action_checks != 108
        or export["preflight"] != expected_preflight
    ):
        raise TrialValidationError("GAP action-law preflight is incomplete")

    bad_failures = 0
    for point in orbit:
        for left in elements:
            for right in elements:
                if _bad_right_action(
                    _bad_right_action(point, left, fixture), right, fixture
                ) != _bad_right_action(point, _gap_product(left, right), fixture):
                    bad_failures += 1
    g = GENERATOR_ROWS[0][1]
    h = GENERATOR_ROWS[1][1]
    bad_left = _bad_right_action(_bad_right_action(start, g, fixture), h, fixture)
    bad_right = _bad_right_action(start, _gap_product(g, h), fixture)
    expected_bad = {
        "outcome": "REJECTED",
        "failed_right_action_equations": bad_failures,
        "witness": {
            "g": list(g),
            "h": list(h),
            "g_times_h": list(_gap_product(g, h)),
            "left_r_values": list(bad_left[1]),
            "right_r_values": list(bad_right[1]),
        },
        "rejected_before_orbit_stabilizer": True,
    }
    if bad_failures != 54 or bad_left == bad_right or (
        export["invalid_direct_pullback_action"] != expected_bad
    ):
        raise TrialValidationError("the invalid direct-pullback action did not fail closed")

    stabilizer = tuple(
        element for element in elements if _right_action(start, element, fixture) == start
    )
    if stabilizer != EXPECTED_STABILIZER or export["stabilizer_elements"] != [
        list(element) for element in stabilizer
    ]:
        raise TrialValidationError("GAP stabilizer differs element-for-element")
    if len(elements) != len(orbit) * len(stabilizer):
        raise TrialValidationError("orbit-stabilizer equality failed")

    orbit_positions = {point: index + 1 for index, point in enumerate(orbit)}
    action_table = [
        [
            orbit_positions[_right_action(point, element, fixture)]
            for element in elements
        ]
        for point in orbit
    ]
    if export["action_table"] != action_table:
        raise TrialValidationError("GAP full action table failed independent replay")

    repository = _repo_python_checks(fixture, orbit, elements)
    return {
        "outcome": "PROVED_DIFFERENTIAL",
        "gap_export_sha256": canonical_sha256(export),
        "coverage": {
            "group_elements": 6,
            "group_products": 36,
            "all_n_coordinates": n_checks,
            "all_f_coordinates_per_point": 27,
            "all_r_coordinates_per_point": 9,
            "orbit_points": 3,
            "identity_equations": identity_checks,
            "right_action_equations": right_action_checks,
            "invalid_action_failures": bad_failures,
            "stabilizer_membership_checks": 6,
            "action_table_entries": 18,
            "truncation": "none",
        },
        "group_order": len(elements),
        "orbit_order": len(orbit),
        "stabilizer_order": len(stabilizer),
        "orbit_stabilizer_equality": True,
        "repository_python_crosscheck": repository,
        "authority": copy.deepcopy(AUTHORITY),
    }


def _replay_backend(backend):
    if not isinstance(backend, dict) or backend.get("outcome") not in {
        "PROPOSAL",
        "NONTERMINAL",
    }:
        raise TrialValidationError("invalid GAP backend envelope")
    if backend["outcome"] == "NONTERMINAL":
        required = {
            "outcome",
            "reason_code",
            "empty_orbit_claim",
            "empty_stabilizer_claim",
            "completeness_claim",
        }
        permitted = required | {"exit_code", "partial_stdout_consumed"}
        if not required <= set(backend) <= permitted or any(
            backend[key] is not False
            for key in (
                "empty_orbit_claim",
                "empty_stabilizer_claim",
                "completeness_claim",
            )
        ):
            raise TrialValidationError("invalid nonterminal GAP backend state")
        return _nonterminal(backend["reason_code"])
    if set(backend) != {"outcome", "gap_export"}:
        raise TrialValidationError("GAP proposal envelope has the wrong shape")
    replay = _replay_export(backend["gap_export"])
    version = backend["gap_export"]["core"]["version"]
    if version != AUDITED_GAP_VERSION:
        return _nonterminal(
            "UNAUDITED_GAP_VERSION",
            observed_gap_version=version,
            exact_payload_replayed=True,
        )
    return replay


def build_trial(gap_bin=None):
    """Run the proposal backend and bind a fresh GAP-free Python replay."""
    resolved = os.environ.get("GAP_BIN") if gap_bin is None else gap_bin
    backend = run_gap_backend(resolved)
    replay = _replay_backend(backend)
    return {
        "schema": SCHEMA,
        "profile": PROFILE,
        "authority": copy.deepcopy(AUTHORITY),
        "environment_boundary": copy.deepcopy(ENVIRONMENT_BOUNDARY),
        "gap_program": {
            "protocol_magic": PROTOCOL_MAGIC,
            "sha256": GAP_PROGRAM_SHA256,
            "flags": list(GAP_FLAGS),
        },
        "backend_proposal": backend,
        "independent_python_replay": replay,
    }


def validate_trial(document):
    """Validate every bound byte and recompute the independent replay."""
    if not isinstance(document, dict) or set(document) != {
        "schema",
        "profile",
        "authority",
        "environment_boundary",
        "gap_program",
        "backend_proposal",
        "independent_python_replay",
    }:
        raise TrialValidationError("GAP orbit/stabilizer document has the wrong shape")
    if document["schema"] != SCHEMA or document["profile"] != PROFILE:
        raise TrialValidationError("wrong GAP orbit/stabilizer schema or profile")
    if document["authority"] != AUTHORITY:
        raise TrialValidationError("GAP orbit/stabilizer authority was elevated")
    if document["environment_boundary"] != ENVIRONMENT_BOUNDARY:
        raise TrialValidationError("GAP executable-source boundary changed")
    if document["gap_program"] != {
        "protocol_magic": PROTOCOL_MAGIC,
        "sha256": GAP_PROGRAM_SHA256,
        "flags": list(GAP_FLAGS),
    }:
        raise TrialValidationError("GAP orbit/stabilizer program provenance changed")
    replay = _replay_backend(document["backend_proposal"])
    if document["independent_python_replay"] != replay:
        raise TrialValidationError("stored GAP-independent replay is stale or tampered")
    return {
        "outcome": replay["outcome"],
        "document_sha256": canonical_sha256(document),
        "gap_export_sha256": replay.get("gap_export_sha256"),
    }


if __name__ == "__main__":
    result = build_trial()
    print(canonical_bytes(result).decode("ascii"))
