"""Proposal-only coloured-graph differential for complete ``Aut(N)`` sets.

The candidate encodes a complete based fusion tensor as a vertex-coloured
incidence graph.  GAP/Ferret proposes the full colour-preserving graph
automorphism group.  The proposal is then compared element-for-element with
the repository's existing exhaustive unit-fixing based-ring oracle, and every
permutation is independently checked against the unit, dual, and all entries
of ``N``.

This module is not connected to runtime and has no category, equivalence,
identity, admission, release, writer, or product authority.  A missing or
unsupported GAP backend is nonterminal and can never mean that ``Aut(N)`` is
empty or complete.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import subprocess


SCHEMA = "gap-aut-n-coloured-graph-differential@candidate-v1"
PROFILE = "complete-based-ring-automorphism-differential@candidate-v1"
ENCODING_SCHEMA = "aut-n-faithful-coloured-incidence-graph@candidate-v1"
PROTOCOL_MAGIC = "AUTOTQFT_GAP_AUT_N_GRAPH_TRIAL|1"
AUDITED_GAP_VERSION = "4.16.0"
AUDITED_FERRET_VERSION = "1.0.16"
RECORDED_OFFICIAL_GAP_ARCHIVE_SHA256 = (
    "aaa296b32a5d7bf25fd80f241d23ec1f58b74e991ae730fafe40e54eb3af6e7e"
)
GAP_FLAGS = ("-A", "-q", "-b", "-r")

AUTHORITY = {
    "status": "proposal-trial-only",
    "aut_n": False,
    "category": False,
    "equivalence": False,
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
        "ferret_version": AUDITED_FERRET_VERSION,
        "status": "recorded-not-executable-bound",
    },
    "runtime_observation": "GAPInfo.Version and GAPInfo.PackagesLoaded only",
    "executable_source_binding": {
        "outcome": "NOT_PROVED",
        "authority": False,
    },
    "authenticated_production_environment": "OPEN",
}

REQUIRED_FEATURES = {
    "unit_colour": True,
    "left_input_slot": True,
    "right_input_slot": True,
    "output_slot": True,
    "coefficient_colours": True,
}

SUBJECT_DEFINITIONS = (
    (
        "vec_z4",
        "Vec(Z4)",
        "prototype/jl/matrix_equivalence_persisted_replay_test.jl:Vec(Z4)-control",
    ),
    ("vec_v4", "Vec(V4)", "prototype/fixtures/toric_code.json"),
    ("rep_a4", "Rep(A4)", "prototype/fixtures/mult_control_a4.spec.json"),
    ("vec_s3", "Vec(S3)", "prototype/fixtures/vec_s3.json"),
)

EXPECTED_ORDERS = {"vec_z4": 2, "vec_v4": 6, "rep_a4": 2, "vec_s3": 6}


class TrialValidationError(ValueError):
    """The trial document or graph encoding failed closed."""


class _DifferentialFailure(RuntimeError):
    def __init__(self, subject_id, predicate):
        super().__init__(predicate)
        self.subject_id = subject_id
        self.predicate = predicate


def canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


def canonical_sha256(value):
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def _vec_z4_spec():
    labels = ["1", "a", "b", "c"]
    residue = {"1": 0, "a": 1, "b": 2, "c": 3}
    by_residue = {value: label for label, value in residue.items()}
    rows = []
    for left in labels:
        for right in labels:
            rows.append(
                {
                    "a": left,
                    "b": right,
                    "c": by_residue[(residue[left] + residue[right]) % 4],
                    "n": 1,
                }
            )
    return {
        "schema_version": "BasedRingPresentationSpec@v1",
        "convention_version": "autotqft-basedring-conventions@v0-draft",
        "basis_labels": labels,
        "unit_label": "1",
        "dual": {
            label: by_residue[(-residue[label]) % 4] for label in labels
        },
        "fusion_coefficients": rows,
    }


def _a4_based_ring_spec():
    fixture = os.path.join(
        os.path.dirname(__file__), "fixtures", "mult_control_a4.spec.json"
    )
    with open(fixture, encoding="utf-8") as handle:
        raw = json.load(handle)
    labels = list(raw["labels"])
    unit = raw["unit"]
    coefficients = {(a, b, c): n for a, b, c, n in raw["N"]}
    dual = {}
    for left in labels:
        candidates = [
            right
            for right in labels
            if coefficients.get((left, right, unit), 0) == 1
        ]
        if len(candidates) != 1:
            raise TrialValidationError("Rep(A4) fixture has no unique dual")
        dual[left] = candidates[0]
    return {
        "schema_version": "BasedRingPresentationSpec@v1",
        "convention_version": "autotqft-basedring-conventions@v0-draft",
        "basis_labels": labels,
        "unit_label": unit,
        "dual": dual,
        "fusion_coefficients": [
            {"a": a, "b": b, "c": c, "n": n} for a, b, c, n in raw["N"]
        ],
    }


def _read_based_ring_fixture(name):
    path = os.path.join(os.path.dirname(__file__), "fixtures", name)
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _logical_subject(identifier, mathematical_object, reference, spec):
    labels = list(spec["basis_labels"])
    positions = {label: index for index, label in enumerate(labels)}
    sparse = {
        (row["a"], row["b"], row["c"]): row["n"]
        for row in spec["fusion_coefficients"]
    }
    dense = [
        sparse.get((left, right, output), 0)
        for left in labels
        for right in labels
        for output in labels
    ]
    logical = {
        "identifier": identifier,
        "mathematical_object": mathematical_object,
        "reference": reference,
        "labels": labels,
        "unit_index": positions[spec["unit_label"]],
        "dual_indices": [positions[spec["dual"][label]] for label in labels],
        "coordinate_order": "a-major-b-middle-c-minor",
        "dense_n": dense,
    }
    logical["logical_sha256"] = canonical_sha256(logical)
    return logical


def load_subjects():
    """Load the four exact controls without importing any GAP result."""
    specs = {
        "vec_z4": _vec_z4_spec(),
        "vec_v4": _read_based_ring_fixture("toric_code.json"),
        "rep_a4": _a4_based_ring_spec(),
        "vec_s3": _read_based_ring_fixture("vec_s3.json"),
    }
    subjects = []
    for identifier, mathematical_object, reference in SUBJECT_DEFINITIONS:
        subjects.append(
            _logical_subject(
                identifier, mathematical_object, reference, specs[identifier]
            )
        )
    return subjects


def _subject_spec(subject):
    labels = subject["labels"]
    rank = len(labels)
    rows = []
    for left in range(rank):
        for right in range(rank):
            for output in range(rank):
                value = subject["dense_n"][(left * rank + right) * rank + output]
                if value:
                    rows.append(
                        {
                            "a": labels[left],
                            "b": labels[right],
                            "c": labels[output],
                            "n": value,
                        }
                    )
    return {
        "schema_version": "BasedRingPresentationSpec@v1",
        "convention_version": "autotqft-basedring-conventions@v0-draft",
        "basis_labels": labels,
        "unit_label": labels[subject["unit_index"]],
        "dual": {
            label: labels[subject["dual_indices"][index]]
            for index, label in enumerate(labels)
        },
        "fusion_coefficients": rows,
    }


def _validate_subject(subject):
    required = {
        "identifier",
        "mathematical_object",
        "reference",
        "labels",
        "unit_index",
        "dual_indices",
        "coordinate_order",
        "dense_n",
        "logical_sha256",
    }
    if not isinstance(subject, dict) or set(subject) != required:
        raise TrialValidationError("based-ring subject has the wrong shape")
    if subject["identifier"] not in EXPECTED_ORDERS:
        raise TrialValidationError("unknown Aut(N) differential subject")
    labels = subject["labels"]
    rank = len(labels) if isinstance(labels, list) else 0
    if (
        rank < 1
        or any(not isinstance(label, str) or not label for label in labels)
        or len(set(labels)) != rank
        or isinstance(subject["unit_index"], bool)
        or not isinstance(subject["unit_index"], int)
        or not 0 <= subject["unit_index"] < rank
        or not isinstance(subject["dual_indices"], list)
        or len(subject["dual_indices"]) != rank
        or any(
            isinstance(value, bool)
            or not isinstance(value, int)
            or not 0 <= value < rank
            for value in subject["dual_indices"]
        )
        or subject["coordinate_order"] != "a-major-b-middle-c-minor"
        or not isinstance(subject["dense_n"], list)
        or len(subject["dense_n"]) != rank ** 3
        or any(
            isinstance(value, bool) or not isinstance(value, int) or value < 0
            for value in subject["dense_n"]
        )
    ):
        raise TrialValidationError("invalid complete based-ring coordinates")
    digest_input = {key: value for key, value in subject.items() if key != "logical_sha256"}
    if subject["logical_sha256"] != canonical_sha256(digest_input):
        raise TrialValidationError("based-ring logical digest mismatch")
    import verify_based_ring

    checked = verify_based_ring.check(_subject_spec(subject))
    if checked.get("outcome") != "PROVED":
        raise TrialValidationError("subject is not an exact proved based ring")
    derived_dual = []
    unit = subject["unit_index"]
    for left in range(rank):
        candidates = [
            right
            for right in range(rank)
            if _n(subject, left, right, unit) == 1
            and all(
                _n(subject, left, other, unit) == (1 if other == right else 0)
                for other in range(rank)
            )
        ]
        if len(candidates) != 1:
            raise TrialValidationError("subject has no unique N-derived dual")
        derived_dual.append(candidates[0])
    if derived_dual != subject["dual_indices"]:
        raise TrialValidationError("stored dual differs from the complete N-derived dual")


def _n(subject, left, right, output):
    rank = len(subject["labels"])
    return subject["dense_n"][(left * rank + right) * rank + output]


def build_encoding(subject, omitted=()):
    """Build a complete graph, or an explicitly adversarial omitted-feature graph."""
    _validate_subject(subject)
    omitted = frozenset(omitted)
    allowed = {"unit", "left_input", "right_input", "output", "coefficient_colours"}
    if not omitted <= allowed:
        raise ValueError("unknown graph-encoding omission")
    features = {
        "unit_colour": "unit" not in omitted,
        "left_input_slot": "left_input" not in omitted,
        "right_input_slot": "right_input" not in omitted,
        "output_slot": "output" not in omitted,
        "coefficient_colours": "coefficient_colours" not in omitted,
    }
    rank = len(subject["labels"])
    colours = [
        "object-unit" if index == subject["unit_index"] and features["unit_colour"]
        else "object"
        for index in range(rank)
    ]
    gadgets = []
    edges = set()
    next_vertex = rank + 1
    for left in range(rank):
        for right in range(rank):
            for output in range(rank):
                coefficient = _n(subject, left, right, output)
                relation = next_vertex
                next_vertex += 1
                colours.append(
                    "relation-coefficient-%d" % coefficient
                    if features["coefficient_colours"]
                    else "relation-coefficient-uncoloured"
                )
                gadget = {
                    "indices": [left, right, output],
                    "coefficient": coefficient,
                    "relation_vertex": relation,
                }
                for feature, key, role, object_index in (
                    ("left_input_slot", "left_input_vertex", "left-input-slot", left),
                    ("right_input_slot", "right_input_vertex", "right-input-slot", right),
                    ("output_slot", "output_vertex", "output-slot", output),
                ):
                    if features[feature]:
                        vertex = next_vertex
                        next_vertex += 1
                        colours.append(role)
                        gadget[key] = vertex
                        edges.add(tuple(sorted((relation, vertex))))
                        edges.add(tuple(sorted((vertex, object_index + 1))))
                gadgets.append(gadget)
    colour_names = sorted(set(colours), key=_colour_key)
    colour_classes = [
        {
            "name": colour,
            "vertices": [
                vertex
                for vertex, actual in enumerate(colours, 1)
                if actual == colour
            ],
        }
        for colour in colour_names
    ]
    return {
        "schema": ENCODING_SCHEMA,
        "subject_identifier": subject["identifier"],
        "subject_logical_sha256": subject["logical_sha256"],
        "feature_contract": features,
        "object_vertices": list(range(1, rank + 1)),
        "relation_gadgets": gadgets,
        "vertex_count": len(colours),
        "vertex_colours": colours,
        "edges": [list(edge) for edge in sorted(edges)],
        "colour_classes": colour_classes,
    }


def _colour_key(colour):
    fixed = {
        "object-unit": (0, 0),
        "object": (1, 0),
        "left-input-slot": (2, 0),
        "right-input-slot": (3, 0),
        "output-slot": (4, 0),
        "relation-coefficient-uncoloured": (5, -1),
    }
    if colour in fixed:
        return fixed[colour]
    match = re.fullmatch(r"relation-coefficient-([0-9]+)", colour)
    if match:
        return (5, int(match.group(1)))
    return (99, colour)


def validate_encoding(subject, encoding):
    """Independently replay every vertex, colour, incidence, and coefficient."""
    _validate_subject(subject)
    required = {
        "schema",
        "subject_identifier",
        "subject_logical_sha256",
        "feature_contract",
        "object_vertices",
        "relation_gadgets",
        "vertex_count",
        "vertex_colours",
        "edges",
        "colour_classes",
    }
    if not isinstance(encoding, dict) or set(encoding) != required:
        raise TrialValidationError("coloured graph encoding has the wrong shape")
    if (
        encoding["schema"] != ENCODING_SCHEMA
        or encoding["subject_identifier"] != subject["identifier"]
        or encoding["subject_logical_sha256"] != subject["logical_sha256"]
    ):
        raise TrialValidationError("coloured graph subject binding mismatch")
    if encoding["feature_contract"] != REQUIRED_FEATURES:
        raise TrialValidationError("coloured graph omits a required semantic feature")
    rank = len(subject["labels"])
    expected_vertex_count = rank + 4 * rank ** 3
    if (
        encoding["object_vertices"] != list(range(1, rank + 1))
        or encoding["vertex_count"] != expected_vertex_count
        or not isinstance(encoding["vertex_colours"], list)
        or len(encoding["vertex_colours"]) != expected_vertex_count
    ):
        raise TrialValidationError("coloured graph vertex census mismatch")
    expected_colours = [
        "object-unit" if index == subject["unit_index"] else "object"
        for index in range(rank)
    ] + [None] * (4 * rank ** 3)
    expected_edges = set()
    used = set(range(1, rank + 1))
    if not isinstance(encoding["relation_gadgets"], list) or len(
        encoding["relation_gadgets"]
    ) != rank ** 3:
        raise TrialValidationError("coloured graph triple census mismatch")
    for ordinal, gadget in enumerate(encoding["relation_gadgets"]):
        left = ordinal // (rank * rank)
        right = (ordinal // rank) % rank
        output = ordinal % rank
        base = rank + 4 * ordinal + 1
        expected = {
            "indices": [left, right, output],
            "coefficient": _n(subject, left, right, output),
            "relation_vertex": base,
            "left_input_vertex": base + 1,
            "right_input_vertex": base + 2,
            "output_vertex": base + 3,
        }
        if gadget != expected:
            raise TrialValidationError("coloured graph relation gadget mismatch")
        coefficient = expected["coefficient"]
        expected_colours[base - 1] = "relation-coefficient-%d" % coefficient
        expected_colours[base] = "left-input-slot"
        expected_colours[base + 1] = "right-input-slot"
        expected_colours[base + 2] = "output-slot"
        vertices = {base, base + 1, base + 2, base + 3}
        if used & vertices:
            raise TrialValidationError("coloured graph reuses a gadget vertex")
        used |= vertices
        for slot, object_index in (
            (base + 1, left),
            (base + 2, right),
            (base + 3, output),
        ):
            expected_edges.add(tuple(sorted((base, slot))))
            expected_edges.add(tuple(sorted((slot, object_index + 1))))
    if used != set(range(1, expected_vertex_count + 1)):
        raise TrialValidationError("coloured graph leaves an unbound vertex")
    if encoding["vertex_colours"] != expected_colours:
        raise TrialValidationError("coloured graph vertex role/coefficient colour mismatch")
    edges = encoding["edges"]
    if (
        not isinstance(edges, list)
        or any(
            not isinstance(edge, list)
            or len(edge) != 2
            or any(isinstance(value, bool) or not isinstance(value, int) for value in edge)
            or not 1 <= edge[0] < edge[1] <= expected_vertex_count
            for edge in edges
        )
        or len({tuple(edge) for edge in edges}) != len(edges)
        or {tuple(edge) for edge in edges} != expected_edges
    ):
        raise TrialValidationError("coloured graph incidence relation mismatch")
    colour_names = sorted(set(expected_colours), key=_colour_key)
    expected_classes = [
        {
            "name": colour,
            "vertices": [
                vertex
                for vertex, actual in enumerate(expected_colours, 1)
                if actual == colour
            ],
        }
        for colour in colour_names
    ]
    if encoding["colour_classes"] != expected_classes:
        raise TrialValidationError("coloured graph colour partition mismatch")
    return {
        "outcome": "PROVED",
        "objects": rank,
        "ordered_triples": rank ** 3,
        "vertices": expected_vertex_count,
        "edges": len(expected_edges),
        "semantic_features": copy.deepcopy(REQUIRED_FEATURES),
    }


def _adjacency(encoding):
    adjacency = [[] for _ in range(encoding["vertex_count"])]
    for left, right in encoding["edges"]:
        adjacency[left - 1].append(right)
        adjacency[right - 1].append(left)
    for neighbours in adjacency:
        neighbours.sort()
    return adjacency


GAP_TEMPLATE_PREFIX = r'''
SizeScreen([100000, 100000]);;

Print("AUTOTQFT_GAP_AUT_N_GRAPH_TRIAL|1\n");
Print("CORE|", GAPInfo.Version, "\n");
backendLoaded := LoadPackage("ferret");;
if backendLoaded = true then
  Print("BACKEND|AVAILABLE|ferret|", GAPInfo.PackagesLoaded.ferret[2],
        "|Solve-ConStabilize-OnDirectedGraph\n");

PrintIntList := function(values)
  local index;
  for index in [1..Length(values)] do
    if index > 1 then Print(","); fi;
    Print(values[index]);
  od;
end;;

RunSubject := function(identifier, graph, colours, objects)
  local constraints, automorphisms, order, permutation;
  constraints := [ConStabilize(graph, OnDirectedGraph)];
  Append(constraints, List(colours, class -> ConStabilize(class, OnSets)));
  automorphisms := Solve(constraints, rec(nodeLimit := false));
  order := Size(automorphisms);
  Print("SUBJECT|", identifier, "|", Length(graph), "|",
        Length(colours), "|", Length(objects), "\n");
  Print("GROUP_ORDER|", order, "\n");
  if order <= Factorial(Length(objects)) then
    for permutation in Elements(automorphisms) do
      Print("AUT|");
      PrintIntList(List(objects, vertex -> vertex^permutation));
      Print("\n");
    od;
  else
    Print("PROJECTION_NOT_ENUMERATED|graph-order-exceeds-object-symmetric-group\n");
  fi;
  Print("END_SUBJECT|", identifier, "\n");
end;;
'''.lstrip()

GAP_TEMPLATE_SUFFIX = r'''
else
  Print("BACKEND|UNSUPPORTED|ferret-load-failed\n");
fi;
packageNames := SortedList(RecNames(GAPInfo.PackagesLoaded));;
for packageName in packageNames do
  packageRecord := GAPInfo.PackagesLoaded.(packageName);
  Print("PACKAGE|", packageName, "|", packageRecord[3], "|",
        packageRecord[2], "\n");
od;
Print("END\n");
QUIT;
'''

GAP_TEMPLATE_SHA256 = hashlib.sha256(
    (GAP_TEMPLATE_PREFIX + "<SUBJECT_CALLS>\n" + GAP_TEMPLATE_SUFFIX).encode("utf-8")
).hexdigest()


def make_gap_program(encodings):
    calls = []
    for encoding in encodings:
        identifier = encoding["subject_identifier"]
        if not re.fullmatch(r"[a-z0-9_]+", identifier):
            raise TrialValidationError("unsafe subject identifier for GAP program")
        adjacency = json.dumps(_adjacency(encoding), separators=(",", ":"))
        colours = json.dumps(
            [entry["vertices"] for entry in encoding["colour_classes"]],
            separators=(",", ":"),
        )
        objects = json.dumps(encoding["object_vertices"], separators=(",", ":"))
        calls.append(
            '  RunSubject("%s", %s, %s, %s);'
            % (identifier, adjacency, colours, objects)
        )
    return GAP_TEMPLATE_PREFIX + "\n".join(calls) + "\n" + GAP_TEMPLATE_SUFFIX


def _strict_int(text, minimum=0):
    if not re.fullmatch(r"0|[1-9][0-9]*", text):
        raise TrialValidationError("non-canonical nonnegative integer in GAP protocol")
    value = int(text)
    if value < minimum:
        raise TrialValidationError("GAP protocol integer below required minimum")
    return value


def _safe_atom(text):
    if not re.fullmatch(r"[A-Za-z0-9_.+()-]+", text):
        raise TrialValidationError("unsafe atom in GAP protocol")
    return text


def parse_gap_output(output):
    if not isinstance(output, str) or not output.strip():
        raise TrialValidationError("GAP Aut(N) backend produced empty output")
    lines = output.splitlines()
    if not lines or lines[0] != PROTOCOL_MAGIC or any(not line for line in lines):
        raise TrialValidationError("wrong or malformed GAP Aut(N) protocol")
    core = None
    backend = None
    subjects = []
    packages = []
    current = None
    ended = False
    for line in lines[1:]:
        parts = line.split("|")
        tag = parts[0]
        if ended:
            raise TrialValidationError("trailing data after GAP Aut(N) END")
        if tag == "CORE" and len(parts) == 2 and core is None and not subjects:
            core = {"name": "GAP", "version": _safe_atom(parts[1])}
        elif tag == "BACKEND" and core is not None and backend is None:
            if len(parts) == 5 and parts[1] == "AVAILABLE":
                backend = {
                    "outcome": "AVAILABLE",
                    "package": _safe_atom(parts[2]),
                    "version": _safe_atom(parts[3]),
                    "method": _safe_atom(parts[4]),
                }
            elif len(parts) == 3 and parts[1] == "UNSUPPORTED":
                backend = {
                    "outcome": "NONTERMINAL_UNSUPPORTED",
                    "reason_code": _safe_atom(parts[2]),
                }
            else:
                raise TrialValidationError("malformed GAP backend record")
        elif tag == "SUBJECT" and len(parts) == 5 and current is None:
            if backend is None or backend.get("outcome") != "AVAILABLE":
                raise TrialValidationError("GAP subject without available backend")
            current = {
                "identifier": _safe_atom(parts[1]),
                "vertex_count": _strict_int(parts[2], 1),
                "colour_count": _strict_int(parts[3], 1),
                "object_count": _strict_int(parts[4], 1),
                "group_order": None,
                "object_image_permutations": [],
                "projection_enumerated": True,
            }
        elif tag == "GROUP_ORDER" and len(parts) == 2 and current is not None:
            if current["group_order"] is not None:
                raise TrialValidationError("duplicate GAP graph-automorphism order")
            current["group_order"] = _strict_int(parts[1], 1)
        elif tag == "AUT" and len(parts) == 2 and current is not None:
            permutation = [_strict_int(value, 1) for value in parts[1].split(",")]
            if len(permutation) != current["object_count"]:
                raise TrialValidationError("wrong GAP object-projection length")
            current["object_image_permutations"].append(permutation)
        elif (
            tag == "PROJECTION_NOT_ENUMERATED"
            and len(parts) == 2
            and current is not None
        ):
            current["projection_enumerated"] = False
            current["projection_reason_code"] = _safe_atom(parts[1])
        elif tag == "END_SUBJECT" and len(parts) == 2 and current is not None:
            if parts[1] != current["identifier"] or current["group_order"] is None:
                raise TrialValidationError("incomplete or mismatched GAP subject")
            current["object_image_permutations"] = sorted(
                current["object_image_permutations"]
            )
            subjects.append(current)
            current = None
        elif tag == "PACKAGE" and len(parts) == 4 and current is None:
            package = {
                "record_name": _safe_atom(parts[1]),
                "declared_name": _safe_atom(parts[2]),
                "version": _safe_atom(parts[3]),
            }
            if any(
                item["record_name"] == package["record_name"] for item in packages
            ):
                raise TrialValidationError("duplicate GAP package provenance")
            packages.append(package)
        elif tag == "END" and len(parts) == 1 and current is None:
            ended = True
        else:
            raise TrialValidationError("malformed or out-of-order GAP Aut(N) line")
    if not ended or core is None or backend is None or current is not None:
        raise TrialValidationError("incomplete GAP Aut(N) protocol")
    if packages != sorted(packages, key=lambda item: item["record_name"]):
        raise TrialValidationError("unsorted GAP package provenance")
    if backend["outcome"] == "AVAILABLE" and [
        item["identifier"] for item in subjects
    ] != [definition[0] for definition in SUBJECT_DEFINITIONS]:
        raise TrialValidationError("GAP Aut(N) subject sequence is incomplete")
    if backend["outcome"] != "AVAILABLE" and subjects:
        raise TrialValidationError("unsupported GAP backend emitted subject claims")
    return {
        "core": core,
        "backend": backend,
        "subjects": subjects,
        "loaded_packages": packages,
    }


def _nonterminal(reason_code, **details):
    result = {
        "outcome": "NONTERMINAL",
        "reason_code": reason_code,
        "empty_aut_n_claim": False,
        "completeness_claim": False,
    }
    result.update(details)
    return result


def run_gap_backend(gap_bin, program):
    """Return a proposal or a nonterminal backend status; never infer a miss."""
    if not isinstance(gap_bin, str) or not gap_bin.strip():
        return _nonterminal("GAP_BIN_MISSING")
    try:
        process = subprocess.run(
            [gap_bin, *GAP_FLAGS],
            input=program,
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
    if export["backend"]["outcome"] != "AVAILABLE":
        return _nonterminal(
            "FERRET_UNSUPPORTED",
            gap_export=export,
        )
    return {"outcome": "PROPOSAL", "gap_export": export}


def _oracle_permutations(subject):
    import identity

    labels = subject["labels"]
    positions = {label: index for index, label in enumerate(labels)}
    permutations = []
    for mapping in identity.automorphisms(_subject_spec(subject)):
        permutations.append(tuple(positions[mapping[label]] for label in labels))
    return sorted(set(permutations))


def _check_aut_n_permutation(subject, permutation):
    rank = len(subject["labels"])
    if (
        not isinstance(permutation, tuple)
        or len(permutation) != rank
        or set(permutation) != set(range(rank))
    ):
        raise _DifferentialFailure(subject["identifier"], "not-a-bijection")
    if permutation[subject["unit_index"]] != subject["unit_index"]:
        raise _DifferentialFailure(subject["identifier"], "unit-not-fixed")
    for index in range(rank):
        if permutation[subject["dual_indices"][index]] != subject["dual_indices"][
            permutation[index]
        ]:
            raise _DifferentialFailure(subject["identifier"], "dual-not-preserved")
    for left in range(rank):
        for right in range(rank):
            for output in range(rank):
                if _n(subject, left, right, output) != _n(
                    subject,
                    permutation[left],
                    permutation[right],
                    permutation[output],
                ):
                    raise _DifferentialFailure(subject["identifier"], "N-not-preserved")


def _compose(left, right):
    return tuple(left[right[index]] for index in range(len(left)))


def _inverse(permutation):
    inverse = [None] * len(permutation)
    for source, target in enumerate(permutation):
        inverse[target] = source
    return tuple(inverse)


def _check_group(subject, permutations):
    if len(permutations) != len(set(permutations)):
        raise _DifferentialFailure(subject["identifier"], "duplicate-permutation")
    permutation_set = set(permutations)
    identity_permutation = tuple(range(len(subject["labels"])))
    if identity_permutation not in permutation_set:
        raise _DifferentialFailure(subject["identifier"], "identity-omitted")
    for permutation in permutations:
        _check_aut_n_permutation(subject, permutation)
        if _inverse(permutation) not in permutation_set:
            raise _DifferentialFailure(subject["identifier"], "inverse-omitted")
    for left in permutations:
        for right in permutations:
            if _compose(left, right) not in permutation_set:
                raise _DifferentialFailure(subject["identifier"], "not-closed")


def _check_graph_extension(subject, encoding, permutation):
    rank = len(subject["labels"])
    vertex_map = [None] * (encoding["vertex_count"] + 1)
    for source, target in enumerate(permutation):
        vertex_map[source + 1] = target + 1
    by_indices = {
        tuple(gadget["indices"]): gadget
        for gadget in encoding["relation_gadgets"]
    }
    for gadget in encoding["relation_gadgets"]:
        target = by_indices[
            tuple(permutation[index] for index in gadget["indices"])
        ]
        for key in (
            "relation_vertex",
            "left_input_vertex",
            "right_input_vertex",
            "output_vertex",
        ):
            vertex_map[gadget[key]] = target[key]
    if any(value is None for value in vertex_map[1:]) or set(
        vertex_map[1:]
    ) != set(range(1, encoding["vertex_count"] + 1)):
        raise _DifferentialFailure(subject["identifier"], "graph-extension-not-bijective")
    colours = encoding["vertex_colours"]
    if any(
        colours[source - 1] != colours[vertex_map[source] - 1]
        for source in range(1, encoding["vertex_count"] + 1)
    ):
        raise _DifferentialFailure(subject["identifier"], "graph-colour-not-preserved")
    edges = {tuple(edge) for edge in encoding["edges"]}
    mapped_edges = {
        tuple(sorted((vertex_map[left], vertex_map[right]))) for left, right in edges
    }
    if mapped_edges != edges:
        raise _DifferentialFailure(subject["identifier"], "graph-incidence-not-preserved")
    if rank != len(permutation):
        raise AssertionError("unreachable graph-extension rank mismatch")


def _compare_subject(subject, encoding, backend_subject):
    validation = validate_encoding(subject, encoding)
    if (
        backend_subject["identifier"] != subject["identifier"]
        or backend_subject["vertex_count"] != encoding["vertex_count"]
        or backend_subject["colour_count"] != len(encoding["colour_classes"])
        or backend_subject["object_count"] != len(subject["labels"])
        or not backend_subject["projection_enumerated"]
    ):
        raise _DifferentialFailure(subject["identifier"], "backend-graph-census-mismatch")
    proposed = [
        tuple(value - 1 for value in row)
        for row in backend_subject["object_image_permutations"]
    ]
    oracle = _oracle_permutations(subject)
    _check_group(subject, proposed)
    _check_group(subject, oracle)
    for permutation in proposed:
        _check_graph_extension(subject, encoding, permutation)
    if backend_subject["group_order"] != len(proposed):
        raise _DifferentialFailure(subject["identifier"], "graph-group-has-projection-kernel")
    if proposed != oracle:
        raise _DifferentialFailure(subject["identifier"], "element-set-differs-from-oracle")
    if len(oracle) != EXPECTED_ORDERS[subject["identifier"]]:
        raise _DifferentialFailure(subject["identifier"], "oracle-order-regression")
    return {
        "outcome": "PROVED",
        "encoding_replay": validation,
        "gap_graph_group_order": backend_subject["group_order"],
        "repo_exhaustive_oracle_order": len(oracle),
        "element_for_element_match": True,
        "projection_kernel_trivial": True,
        "unit_all_n_and_dual_replayed": True,
        "complete_permutations": [
            [subject["labels"][target] for target in permutation]
            for permutation in proposed
        ],
    }


def _validate_gap_export(export, available):
    if not isinstance(export, dict) or set(export) != {
        "core",
        "backend",
        "subjects",
        "loaded_packages",
    }:
        raise TrialValidationError("GAP Aut(N) export has the wrong shape")
    core = export["core"]
    if (
        not isinstance(core, dict)
        or set(core) != {"name", "version"}
        or core["name"] != "GAP"
        or not isinstance(core["version"], str)
        or not core["version"]
    ):
        raise TrialValidationError("invalid GAP Aut(N) core provenance")
    backend = export["backend"]
    if available:
        if not isinstance(backend, dict) or set(backend) != {
            "outcome",
            "package",
            "version",
            "method",
        } or backend["outcome"] != "AVAILABLE":
            raise TrialValidationError("invalid available Ferret backend record")
    else:
        if not isinstance(backend, dict) or set(backend) != {
            "outcome",
            "reason_code",
        } or backend["outcome"] != "NONTERMINAL_UNSUPPORTED":
            raise TrialValidationError("unsupported backend carries a scientific claim")
    packages = export["loaded_packages"]
    if not isinstance(packages, list):
        raise TrialValidationError("invalid GAP Aut(N) package provenance")
    names = []
    for package in packages:
        if not isinstance(package, dict) or set(package) != {
            "record_name",
            "declared_name",
            "version",
        }:
            raise TrialValidationError("malformed GAP Aut(N) package provenance")
        if any(
            not isinstance(value, str)
            or not value
            or "/" in value
            or "\\" in value
            for value in package.values()
        ):
            raise TrialValidationError("path-like GAP package provenance")
        names.append(package["record_name"])
    if names != sorted(set(names)):
        raise TrialValidationError("duplicate or unsorted GAP package provenance")
    subjects = export["subjects"]
    if not isinstance(subjects, list) or (not available and subjects):
        raise TrialValidationError("unsupported backend emitted Aut(N) subjects")
    for subject in subjects:
        base = {
            "identifier",
            "vertex_count",
            "colour_count",
            "object_count",
            "group_order",
            "object_image_permutations",
            "projection_enumerated",
        }
        if not isinstance(subject, dict) or set(subject) not in (
            base,
            base | {"projection_reason_code"},
        ):
            raise TrialValidationError("malformed GAP graph-group subject")
        if (
            not isinstance(subject["identifier"], str)
            or any(
                isinstance(subject[field], bool)
                or not isinstance(subject[field], int)
                or subject[field] < 1
                for field in (
                    "vertex_count",
                    "colour_count",
                    "object_count",
                    "group_order",
                )
            )
            or not isinstance(subject["projection_enumerated"], bool)
            or not isinstance(subject["object_image_permutations"], list)
            or any(
                not isinstance(row, list)
                or len(row) != subject["object_count"]
                or any(
                    isinstance(value, bool) or not isinstance(value, int) or value < 1
                    for value in row
                )
                for row in subject["object_image_permutations"]
            )
        ):
            raise TrialValidationError("invalid GAP graph-group coordinates")
        if subject["projection_enumerated"]:
            if "projection_reason_code" in subject:
                raise TrialValidationError("enumerated projection carries a stop reason")
        elif (
            set(subject) != base | {"projection_reason_code"}
            or subject["object_image_permutations"]
            or not isinstance(subject["projection_reason_code"], str)
        ):
            raise TrialValidationError("non-enumerated projection carries element claims")


def _validate_nonterminal_backend(backend_proposal):
    required = {
        "outcome",
        "reason_code",
        "empty_aut_n_claim",
        "completeness_claim",
    }
    allowed = required | {"exit_code", "partial_stdout_consumed", "gap_export"}
    if not isinstance(backend_proposal, dict) or not required <= set(
        backend_proposal
    ) or not set(backend_proposal) <= allowed:
        raise TrialValidationError("nonterminal GAP backend has the wrong shape")
    if (
        backend_proposal["outcome"] != "NONTERMINAL"
        or not isinstance(backend_proposal["reason_code"], str)
        or not backend_proposal["reason_code"]
        or backend_proposal["empty_aut_n_claim"] is not False
        or backend_proposal["completeness_claim"] is not False
    ):
        raise TrialValidationError("nonterminal GAP backend carries a terminal claim")
    if "exit_code" in backend_proposal and (
        isinstance(backend_proposal["exit_code"], bool)
        or not isinstance(backend_proposal["exit_code"], int)
        or backend_proposal["exit_code"] == 0
    ):
        raise TrialValidationError("invalid nonterminal GAP exit code")
    if "partial_stdout_consumed" in backend_proposal and (
        backend_proposal["partial_stdout_consumed"] is not False
    ):
        raise TrialValidationError("partial GAP stdout was treated as evidence")
    if "gap_export" in backend_proposal:
        _validate_gap_export(backend_proposal["gap_export"], available=False)


def _replay_document(subjects, encodings, backend_proposal):
    for subject, expected in zip(subjects, load_subjects()):
        _validate_subject(subject)
        if subject != expected:
            raise TrialValidationError("trial subject differs from repository control")
    for subject, encoding in zip(subjects, encodings):
        validate_encoding(subject, encoding)
    if backend_proposal["outcome"] == "NONTERMINAL":
        _validate_nonterminal_backend(backend_proposal)
        return {
            "outcome": "NONTERMINAL",
            "reason_code": backend_proposal["reason_code"],
            "empty_aut_n_claim": False,
            "completeness_claim": False,
        }
    if (
        not isinstance(backend_proposal, dict)
        or set(backend_proposal) != {"outcome", "gap_export"}
        or backend_proposal.get("outcome") != "PROPOSAL"
    ):
        raise TrialValidationError("unknown GAP backend proposal status")
    export = backend_proposal.get("gap_export")
    _validate_gap_export(export, available=True)
    if export["core"]["version"] != AUDITED_GAP_VERSION:
        return _nonterminal("UNAUDITED_GAP_VERSION")
    if (
        export["backend"].get("package") != "ferret"
        or export["backend"].get("version") != AUDITED_FERRET_VERSION
        or export["backend"].get("method") != "Solve-ConStabilize-OnDirectedGraph"
    ):
        return _nonterminal("UNAUDITED_FERRET_BACKEND")
    ferret_packages = [
        package for package in export["loaded_packages"]
        if package["record_name"] == "ferret"
    ]
    if ferret_packages != [{
            "record_name": "ferret",
            "declared_name": "ferret",
            "version": AUDITED_FERRET_VERSION,
    }]:
        return _nonterminal("FERRET_PACKAGE_PROVENANCE_MISMATCH")
    if [item["identifier"] for item in export["subjects"]] != [
        subject["identifier"] for subject in subjects
    ]:
        raise TrialValidationError("GAP proposal subject order mismatch")
    try:
        results = {
            subject["identifier"]: _compare_subject(
                subject, encoding, backend_subject
            )
            for subject, encoding, backend_subject in zip(
                subjects, encodings, export["subjects"]
            )
        }
    except _DifferentialFailure as failure:
        return {
            "outcome": "DISPROVED_DIFFERENTIAL",
            "subject_identifier": failure.subject_id,
            "predicate": failure.predicate,
            "category_or_equivalence_consequence": "NONE",
        }
    return {
        "outcome": "PROVED_DIFFERENTIAL",
        "gap_export_sha256": canonical_sha256(export),
        "method": "GAP/Ferret coloured-graph proposal versus repo exhaustive oracle",
        "coverage": {
            "subjects": len(subjects),
            "all_unit_constraints": True,
            "all_duals": True,
            "all_n_coordinates": sum(len(subject["dense_n"]) for subject in subjects),
            "all_automorphism_elements": True,
            "truncation": "none",
        },
        "loaded_package_provenance": copy.deepcopy(export["loaded_packages"]),
        "subjects": results,
    }


def _program_record(encodings):
    program = make_gap_program(encodings)
    return {
        "template_sha256": GAP_TEMPLATE_SHA256,
        "instantiated_sha256": hashlib.sha256(program.encode("utf-8")).hexdigest(),
        "launch_flags": list(GAP_FLAGS),
        "input_transport": "stdin",
        "output_protocol": PROTOCOL_MAGIC,
        "backend_method": (
            "Ferret.Solve(nodeLimit=false) with graph and colour-class "
            "stabilizers"),
    }


def validate_trial(document):
    required = {
        "schema",
        "profile",
        "authority",
        "environment_boundary",
        "subjects",
        "encodings",
        "gap_program",
        "backend_proposal",
        "independent_replay",
    }
    if not isinstance(document, dict) or set(document) != required:
        raise TrialValidationError("Aut(N) trial document has the wrong shape")
    if document["schema"] != SCHEMA or document["profile"] != PROFILE:
        raise TrialValidationError("Aut(N) trial schema/profile mismatch")
    if document["authority"] != AUTHORITY:
        raise TrialValidationError("Aut(N) trial authority boundary was changed")
    if document["environment_boundary"] != ENVIRONMENT_BOUNDARY:
        raise TrialValidationError("Aut(N) executable-source boundary was changed")
    subjects = document["subjects"]
    encodings = document["encodings"]
    if (
        not isinstance(subjects, list)
        or not isinstance(encodings, list)
        or len(subjects) != len(SUBJECT_DEFINITIONS)
        or len(encodings) != len(subjects)
    ):
        raise TrialValidationError("Aut(N) trial subject/encoding census mismatch")
    if document["gap_program"] != _program_record(encodings):
        raise TrialValidationError("Aut(N) GAP program provenance mismatch")
    replay = _replay_document(subjects, encodings, document["backend_proposal"])
    if document["independent_replay"] != replay:
        raise TrialValidationError("stored Aut(N) differential replay is stale or tampered")
    return {
        "outcome": replay["outcome"],
        "schema": SCHEMA,
        "document_sha256": canonical_sha256(document),
    }


def build_trial(gap_bin=None):
    subjects = load_subjects()
    encodings = [build_encoding(subject) for subject in subjects]
    program = make_gap_program(encodings)
    executable = os.environ.get("GAP_BIN") if gap_bin is None else gap_bin
    backend = run_gap_backend(executable, program)
    document = {
        "schema": SCHEMA,
        "profile": PROFILE,
        "authority": copy.deepcopy(AUTHORITY),
        "environment_boundary": copy.deepcopy(ENVIRONMENT_BOUNDARY),
        "subjects": subjects,
        "encodings": encodings,
        "gap_program": _program_record(encodings),
        "backend_proposal": backend,
        "independent_replay": _replay_document(subjects, encodings, backend),
    }
    validate_trial(document)
    return document


def main():
    document = build_trial()
    print(canonical_bytes(document).decode("ascii"))
    print(json.dumps(validate_trial(document), sort_keys=True))


if __name__ == "__main__":
    main()
