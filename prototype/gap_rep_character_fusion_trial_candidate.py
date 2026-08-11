"""Proposal-only GAP character-ring trial for three finite-group controls.

The GAP subprocess exports complete ordinary character data and every tensor
product multiplicity for explicit permutation presentations of S3, D11 (of
order 22), and A4.  Python then independently replays the character theory in
exact cyclotomic quotient arithmetic and compares every fusion coefficient
with existing repository controls.

This candidate proves only the declared fixed-control character identities and
complete based-ring ``N`` isomorphism sets.  It has no category-equivalence,
F/R, identity, admission, release, writer, or product authority and is not
connected to production runtime.
"""

from __future__ import annotations

import copy
from fractions import Fraction
import functools
import hashlib
import itertools
import json
import os
import re
import subprocess


SCHEMA = "gap-rep-character-fusion-trial@candidate-v1"
PROFILE = "finite-group-complete-character-ring-comparison@candidate-v1"
PROTOCOL_MAGIC = "AUTOTQFT_GAP_REP_CHARACTER_TRIAL|1"
AUDITED_GAP_VERSION = "4.16.0"
RECORDED_OFFICIAL_GAP_ARCHIVE_SHA256 = (
    "aaa296b32a5d7bf25fd80f241d23ec1f58b74e991ae730fafe40e54eb3af6e7e"
)
GAP_FLAGS = ("-r", "-A", "-q", "-b")

AUTHORITY = {
    "status": "proposal-trial-only",
    "category": False,
    "f_symbols": False,
    "r_symbols": False,
    "category_equivalence": False,
    "identity": False,
    "admission": False,
    "release": False,
    "writer": False,
    "product": False,
    "executable_source_binding": False,
}

SCOPED_PROOF_OUTCOME = "PROVED_FIXED_CONTROL_CHARACTER_N_DIFFERENTIAL"

INDEPENDENT_PROOF_SCOPE = {
    "profile": (
        "three-fixed-controls-exact-character-identities-and-complete-full-n-"
        "isomorphism@candidate-v1"
    ),
    "proved_predicates": [
        "exact-cyclotomic-arithmetic-on-the-exported-value-vectors",
        "degree-square-census-on-the-exported-character-basis",
        "row-and-column-orthogonality-on-the-exported-weighted-table",
        "all-rank-cubed-tensor-inner-products-and-character-reconstructions",
        "complete-unit-preserving-full-n-isomorphism-set-to-each-fixed-control",
        "ordinary-and-independent-dense-based-ring-validity",
    ],
    "explicit_nonclaims": [
        "backend-observation-authenticity",
        "explicit-group-construction-or-relation-execution",
        "class-representative-order-authenticity",
        "declared-character-conductor-minimality",
        "generator-probe-to-conjugacy-class-identity",
        "generator-anchored-named-simple-identity",
        "loaded-package-or-executable-source-identity",
        "general-finite-group-backend-completeness",
        "fusion-category-or-braided-category-equivalence",
    ],
}

ENVIRONMENT_BOUNDARY = {
    "release_metadata_record": {
        "version": AUDITED_GAP_VERSION,
        "recorded_official_archive_sha256": RECORDED_OFFICIAL_GAP_ARCHIVE_SHA256,
        "status": "recorded-not-executable-bound",
    },
    "runtime_observation": "GAPInfo.Version",
    "executable_source_binding": {
        "outcome": "NOT_PROVED",
        "authority": False,
    },
    "authenticated_production_environment": "OPEN",
}

GROUP_METADATA = {
    "rep_s3": {
        "mathematical_object": "Rep(S3)",
        "construction": {
            "kind": "explicit-permutation-group",
            "generators": {"r": "(1,2,3)", "s": "(1,2)"},
            "presentation": "r^3=s^2=1; s*r*s=r^-1",
        },
        "order": 6,
        "exponent": 6,
        "rank": 3,
        "class_count": 3,
        "relations": ("r^3=1", "s^2=1", "s*r*s=r^-1"),
        "probes": ("r", "s"),
    },
    "rep_d11_order_22": {
        "mathematical_object": "Rep(D11), |D11|=22",
        "construction": {
            "kind": "explicit-permutation-group",
            "generators": {
                "r": "(1,2,3,4,5,6,7,8,9,10,11)",
                "s": "(2,11)(3,10)(4,9)(5,8)(6,7)",
            },
            "presentation": "r^11=s^2=1; s*r*s=r^-1",
        },
        "order": 22,
        "exponent": 22,
        "rank": 7,
        "class_count": 7,
        "relations": ("r^11=1", "s^2=1", "s*r*s=r^-1"),
        "probes": ("r", "s"),
    },
    "rep_a4": {
        "mathematical_object": "Rep(A4)",
        "construction": {
            "kind": "explicit-permutation-group",
            "generators": {"r": "(1,2,3)", "s": "(1,2)(3,4)"},
            "presentation": "r^3=s^2=(r*s)^3=1",
        },
        "order": 12,
        "exponent": 6,
        "rank": 4,
        "class_count": 4,
        "relations": ("r^3=1", "s^2=1", "(r*s)^3=1"),
        "probes": ("r", "s"),
    },
}


# GAP 4.16.0 Reference Manual section 18.1-10 fixes the coefficient order used
# by PrintCyc below.  scientific-ref:GAP_CoeffsCyc@v4_16_0_sec_18_1_10
GAP_PROGRAM = r'''
SizeScreen([100000, 100000]);;

PrintRat := function(value)
  Print(NumeratorRat(value), "/", DenominatorRat(value));
end;;

PrintCyc := function(value, common)
  local coefficients, index;
  # Official GAP 4.16.0 Reference Manual, section 18.1-10, CoeffsCyc:
  # https://gap-system.github.io/gap/doc/ref/chap18.html#X7AE2933985BE4C3E
  # The length-common vector coefficient at GAP position j multiplies
  # E(common)^(j-1); the Python replay uses the same zero-based power order.
  coefficients := CoeffsCyc(value, common);
  for index in [1..common] do
    if index > 1 then Print(","); fi;
    PrintRat(coefficients[index]);
  od;
end;;

PrintIntList := function(values)
  local index;
  for index in [1..Length(values)] do
    if index > 1 then Print(","); fi;
    Print(values[index]);
  od;
end;;

EmitGroup := function(identifier, group, probes, relationNames)
  local table, classes, classSizes, classOrders, characters, common,
        index, classIndex, probe, position, left, right, output,
        multiplicity;
  table := CharacterTable(group);
  classes := ConjugacyClasses(table);
  classSizes := SizesConjugacyClasses(table);
  classOrders := OrdersClassRepresentatives(table);
  characters := Irr(table);
  common := Exponent(group);
  if classSizes <> List(classes, Size) then
    Error("character-table and group conjugacy-class orders differ");
  fi;
  Print("GROUP|", identifier, "|", Size(group), "|", common, "|",
        Length(characters), "|", Length(classes), "\n");
  for index in [1..Length(relationNames)] do
    Print("REL|", relationNames[index], "\n");
  od;
  Print("CLASSES|"); PrintIntList(classSizes); Print("\n");
  Print("CLASS_ORDERS|"); PrintIntList(classOrders); Print("\n");
  for probe in probes do
    position := PositionProperty(classes, candidate -> probe[2] in candidate);
    if position = fail then Error("probe has no conjugacy class"); fi;
    Print("PROBE|", probe[1], "|", position, "\n");
  od;
  for index in [1..Length(characters)] do
    Print("CHAR|", index, "|", characters[index][1], "|",
          Conductor(characters[index]), "|");
    for classIndex in [1..Length(classes)] do
      if classIndex > 1 then Print(";"); fi;
      PrintCyc(characters[index][classIndex], common);
    od;
    Print("\n");
  od;
  for left in [1..Length(characters)] do
    for right in [1..Length(characters)] do
      for output in [1..Length(characters)] do
        multiplicity := ScalarProduct(
          table, characters[left] * characters[right], characters[output]);
        if not IsInt(multiplicity) or multiplicity < 0 then
          Error("tensor multiplicity is not a nonnegative integer");
        fi;
        Print("FUSION|", left, "|", right, "|", output, "|",
              multiplicity, "\n");
      od;
    od;
  od;
  Print("END_GROUP|", identifier, "\n");
end;;

Print("AUTOTQFT_GAP_REP_CHARACTER_TRIAL|1\n");
Print("CORE|", GAPInfo.Version, "\n");

s3r := (1,2,3);;
s3s := (1,2);;
s3 := Group(s3r, s3s);;
if Size(s3) <> 6 or Exponent(s3) <> 6 or
   s3r^3 <> One(s3) or s3s^2 <> One(s3) or s3s*s3r*s3s <> s3r^-1 then
  Error("explicit S3 presentation check failed");
fi;
EmitGroup("rep_s3", s3, [["r", s3r], ["s", s3s]],
          ["r^3=1", "s^2=1", "s*r*s=r^-1"]);

d11r := (1,2,3,4,5,6,7,8,9,10,11);;
d11s := (2,11)(3,10)(4,9)(5,8)(6,7);;
d11 := Group(d11r, d11s);;
if Size(d11) <> 22 or Exponent(d11) <> 22 or
   d11r^11 <> One(d11) or d11s^2 <> One(d11) or
   d11s*d11r*d11s <> d11r^-1 then
  Error("explicit order-22 D11 presentation check failed");
fi;
EmitGroup("rep_d11_order_22", d11, [["r", d11r], ["s", d11s]],
          ["r^11=1", "s^2=1", "s*r*s=r^-1"]);

a4r := (1,2,3);;
a4s := (1,2)(3,4);;
a4 := Group(a4r, a4s);;
if Size(a4) <> 12 or Exponent(a4) <> 6 or
   a4r^3 <> One(a4) or a4s^2 <> One(a4) or
   (a4r*a4s)^3 <> One(a4) then
  Error("explicit A4 presentation check failed");
fi;
EmitGroup("rep_a4", a4, [["r", a4r], ["s", a4s]],
          ["r^3=1", "s^2=1", "(r*s)^3=1"]);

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


class TrialValidationError(ValueError):
    """The candidate export or exact replay failed closed."""


def canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


def canonical_sha256(value):
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def _strict_int(text, *, minimum=None):
    if not re.fullmatch(r"0|-?[1-9][0-9]*", text):
        raise TrialValidationError("non-canonical integer in GAP protocol")
    value = int(text)
    if minimum is not None and value < minimum:
        raise TrialValidationError("integer below the permitted protocol range")
    return value


def _parse_rational(text):
    match = re.fullmatch(r"(0|-?[1-9][0-9]*)/([1-9][0-9]*)", text)
    if match is None:
        raise TrialValidationError("malformed rational in cyclotomic vector")
    numerator = int(match.group(1))
    denominator = int(match.group(2))
    value = Fraction(numerator, denominator)
    if (value.numerator, value.denominator) != (numerator, denominator):
        raise TrialValidationError("non-reduced rational in cyclotomic vector")
    return [numerator, denominator]


def _parse_cyclotomic_vector(text, exponent):
    components = text.split(",")
    if len(components) != exponent:
        raise TrialValidationError("wrong common-cyclotomic vector length")
    return [_parse_rational(component) for component in components]


def _safe_atom(text):
    if not re.fullmatch(r"[A-Za-z0-9_.+()=*^,| -]+", text) or "|" in text:
        raise TrialValidationError("unsafe atom in GAP protocol")
    return text


def parse_gap_output(output):
    """Parse the strict, path-free line protocol emitted by ``GAP_PROGRAM``."""
    if not isinstance(output, str) or not output.strip():
        raise TrialValidationError("GAP produced empty output")
    if "\x00" in output:
        raise TrialValidationError("GAP output contains a NUL byte")
    lines = output.splitlines()
    if not lines or lines[0] != PROTOCOL_MAGIC:
        raise TrialValidationError("wrong or missing GAP protocol magic")
    if any(not line for line in lines):
        raise TrialValidationError("blank line in GAP protocol")

    core_version = None
    groups = []
    packages = []
    current = None
    ended = False
    for line in lines[1:]:
        parts = line.split("|")
        tag = parts[0]
        if ended:
            raise TrialValidationError("trailing data after GAP protocol END")
        if tag == "CORE" and len(parts) == 2 and current is None and not groups:
            if core_version is not None:
                raise TrialValidationError("duplicate GAP core version")
            core_version = _safe_atom(parts[1])
        elif tag == "GROUP" and len(parts) == 6 and current is None:
            if core_version is None or packages:
                raise TrialValidationError("misordered GAP group record")
            identifier = parts[1]
            if identifier not in GROUP_METADATA:
                raise TrialValidationError("unexpected GAP trial group")
            if any(group["identifier"] == identifier for group in groups):
                raise TrialValidationError("duplicate GAP trial group")
            current = {
                "identifier": identifier,
                "mathematical_object": GROUP_METADATA[identifier][
                    "mathematical_object"
                ],
                "construction": copy.deepcopy(
                    GROUP_METADATA[identifier]["construction"]
                ),
                "order": _strict_int(parts[2], minimum=1),
                "exponent": _strict_int(parts[3], minimum=1),
                "rank": _strict_int(parts[4], minimum=1),
                "class_count": _strict_int(parts[5], minimum=1),
                "verified_relations": [],
                "class_sizes": None,
                "class_representative_orders": None,
                "probe_class_positions": {},
                "characters": {},
                "fusion_coefficients": {},
            }
        elif tag == "REL" and len(parts) == 2 and current is not None:
            relation = _safe_atom(parts[1])
            if relation in current["verified_relations"]:
                raise TrialValidationError("duplicate verified relation")
            current["verified_relations"].append(relation)
        elif tag == "CLASSES" and len(parts) == 2 and current is not None:
            if current["class_sizes"] is not None:
                raise TrialValidationError("duplicate conjugacy-class sizes")
            current["class_sizes"] = [
                _strict_int(item, minimum=1) for item in parts[1].split(",")
            ]
        elif tag == "CLASS_ORDERS" and len(parts) == 2 and current is not None:
            if current["class_representative_orders"] is not None:
                raise TrialValidationError("duplicate class representative orders")
            current["class_representative_orders"] = [
                _strict_int(item, minimum=1) for item in parts[1].split(",")
            ]
        elif tag == "PROBE" and len(parts) == 3 and current is not None:
            name = _safe_atom(parts[1])
            if name in current["probe_class_positions"]:
                raise TrialValidationError("duplicate group-element probe")
            current["probe_class_positions"][name] = _strict_int(
                parts[2], minimum=1
            )
        elif tag == "CHAR" and len(parts) == 5 and current is not None:
            index = _strict_int(parts[1], minimum=1)
            if index in current["characters"]:
                raise TrialValidationError("duplicate irreducible character")
            class_vectors = parts[4].split(";")
            if len(class_vectors) != current["class_count"]:
                raise TrialValidationError("wrong character class-value count")
            current["characters"][index] = {
                "gap_index": index,
                "degree": _strict_int(parts[2], minimum=1),
                "conductor": _strict_int(parts[3], minimum=1),
                "class_value_coefficients": [
                    _parse_cyclotomic_vector(value, current["exponent"])
                    for value in class_vectors
                ],
            }
        elif tag == "FUSION" and len(parts) == 5 and current is not None:
            indices = tuple(_strict_int(item, minimum=1) for item in parts[1:4])
            if indices in current["fusion_coefficients"]:
                raise TrialValidationError("duplicate GAP fusion coefficient")
            current["fusion_coefficients"][indices] = _strict_int(
                parts[4], minimum=0
            )
        elif tag == "END_GROUP" and len(parts) == 2 and current is not None:
            if parts[1] != current["identifier"]:
                raise TrialValidationError("mismatched GAP group terminator")
            groups.append(_normalize_group(current))
            current = None
        elif tag == "PACKAGE" and len(parts) == 4 and current is None:
            if len(groups) != len(GROUP_METADATA):
                raise TrialValidationError("package provenance precedes group data")
            package = {
                "record_name": _safe_atom(parts[1]),
                "declared_name": _safe_atom(parts[2]),
                "version": _safe_atom(parts[3]),
            }
            if any(
                entry["record_name"] == package["record_name"]
                for entry in packages
            ):
                raise TrialValidationError("duplicate GAP package provenance")
            packages.append(package)
        elif tag == "END" and len(parts) == 1 and current is None:
            ended = True
        else:
            raise TrialValidationError("malformed or out-of-order GAP protocol line")

    if not ended or current is not None or core_version is None:
        raise TrialValidationError("incomplete GAP protocol")
    if [group["identifier"] for group in groups] != list(GROUP_METADATA):
        raise TrialValidationError("GAP group sequence is incomplete or reordered")
    if packages != sorted(packages, key=lambda entry: entry["record_name"]):
        raise TrialValidationError("GAP package provenance is not sorted")
    return {
        "core": {"name": "GAP", "version": core_version},
        "loaded_packages": packages,
        "groups": groups,
    }


def _normalize_group(group):
    metadata = GROUP_METADATA[group["identifier"]]
    for field in ("order", "exponent", "rank", "class_count"):
        if group[field] != metadata[field]:
            raise TrialValidationError(
                "GAP group metadata differs from the explicit trial presentation"
            )
    if tuple(group["verified_relations"]) != metadata["relations"]:
        raise TrialValidationError("incomplete explicit presentation checks")
    if group["class_sizes"] is None or group["class_representative_orders"] is None:
        raise TrialValidationError("missing conjugacy-class data")
    if len(group["class_sizes"]) != group["class_count"] or len(
        group["class_representative_orders"]
    ) != group["class_count"]:
        raise TrialValidationError("conjugacy-class data has the wrong length")
    if tuple(group["probe_class_positions"]) != metadata["probes"]:
        raise TrialValidationError("missing or reordered explicit generator probes")
    if any(
        position > group["class_count"]
        for position in group["probe_class_positions"].values()
    ):
        raise TrialValidationError("probe class position is out of range")
    rank = group["rank"]
    if set(group["characters"]) != set(range(1, rank + 1)):
        raise TrialValidationError("irreducible character list is incomplete")
    expected_triples = {
        (left, right, output)
        for left in range(1, rank + 1)
        for right in range(1, rank + 1)
        for output in range(1, rank + 1)
    }
    if set(group["fusion_coefficients"]) != expected_triples:
        raise TrialValidationError("full GAP fusion tensor is incomplete")
    group["characters"] = [
        group["characters"][index] for index in range(1, rank + 1)
    ]
    group["fusion_coefficients"] = [
        [
            [
                group["fusion_coefficients"][(left, right, output)]
                for output in range(1, rank + 1)
            ]
            for right in range(1, rank + 1)
        ]
        for left in range(1, rank + 1)
    ]
    return group


def _invoke_gap(gap_bin):
    process = subprocess.run(
        [gap_bin, *GAP_FLAGS],
        input=GAP_PROGRAM,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if process.returncode != 0:
        detail = process.stderr.strip().splitlines()
        suffix = detail[-1] if detail else "no diagnostic"
        raise TrialValidationError(
            "GAP subprocess failed with exit code %d: %s"
            % (process.returncode, suffix)
        )
    if process.stderr.strip():
        raise TrialValidationError("GAP subprocess emitted unexpected stderr")
    return process.stdout


def _resolve_gap_bin(gap_bin):
    candidate = os.environ.get("GAP_BIN") if gap_bin is None else gap_bin
    if not isinstance(candidate, str) or not candidate.strip():
        raise TrialValidationError("GAP_BIN must name the version-gated GAP executable")
    return candidate


def _trim_polynomial(coefficients):
    values = list(coefficients)
    while len(values) > 1 and values[-1] == 0:
        values.pop()
    return values


def _divide_polynomial_exact(numerator, denominator):
    work = [Fraction(value) for value in numerator]
    divisor = _trim_polynomial([Fraction(value) for value in denominator])
    if not divisor or divisor[-1] == 0:
        raise AssertionError("zero polynomial divisor")
    quotient = [Fraction(0)] * max(1, len(work) - len(divisor) + 1)
    work = _trim_polynomial(work)
    while len(work) >= len(divisor) and any(work):
        shift = len(work) - len(divisor)
        coefficient = work[-1] / divisor[-1]
        quotient[shift] += coefficient
        for index, value in enumerate(divisor):
            work[index + shift] -= coefficient * value
        work = _trim_polynomial(work)
    if any(work):
        raise AssertionError("cyclotomic polynomial division was not exact")
    if any(value.denominator != 1 for value in quotient):
        raise AssertionError("cyclotomic polynomial acquired rational coefficients")
    return tuple(int(value) for value in _trim_polynomial(quotient))


@functools.lru_cache(maxsize=None)
def _cyclotomic_polynomial(order):
    if not isinstance(order, int) or order < 1:
        raise ValueError("cyclotomic order must be positive")
    result = [-1] + [0] * (order - 1) + [1]
    for divisor in range(1, order):
        if order % divisor == 0:
            result = list(
                _divide_polynomial_exact(result, _cyclotomic_polynomial(divisor))
            )
    return tuple(result)


class _CyclotomicField:
    """Exact Q[x]/Phi_m arithmetic, independent of GAP and repository fields."""

    def __init__(self, order):
        self.order = order
        self.modulus = tuple(Fraction(value) for value in _cyclotomic_polynomial(order))
        self.degree = len(self.modulus) - 1

    def reduce(self, coefficients):
        work = _trim_polynomial([Fraction(value) for value in coefficients])
        while len(work) > self.degree:
            shift = len(work) - len(self.modulus)
            coefficient = work[-1] / self.modulus[-1]
            for index, value in enumerate(self.modulus):
                work[index + shift] -= coefficient * value
            work = _trim_polynomial(work)
        return tuple(work + [Fraction(0)] * (self.degree - len(work)))

    def from_export(self, vector):
        if not isinstance(vector, list) or len(vector) != self.order:
            raise TrialValidationError("invalid exported cyclotomic vector")
        coefficients = []
        for pair in vector:
            if (
                not isinstance(pair, list)
                or len(pair) != 2
                or any(isinstance(value, bool) or not isinstance(value, int) for value in pair)
                or pair[1] <= 0
            ):
                raise TrialValidationError("invalid rational coefficient pair")
            value = Fraction(pair[0], pair[1])
            if [value.numerator, value.denominator] != pair:
                raise TrialValidationError("non-canonical rational coefficient pair")
            coefficients.append(value)
        return self.reduce(coefficients)

    def power_sum(self, powers):
        coefficients = [Fraction(0)] * self.order
        for power, coefficient in powers.items():
            coefficients[power % self.order] += Fraction(coefficient)
        return self.reduce(coefficients)

    def constant(self, value):
        return self.reduce([Fraction(value)])

    def add(self, left, right):
        return tuple(a + b for a, b in zip(left, right))

    def scale(self, value, scalar):
        return tuple(Fraction(scalar) * item for item in value)

    def multiply(self, left, right):
        product = [Fraction(0)] * (2 * self.degree - 1)
        for left_index, left_value in enumerate(left):
            for right_index, right_value in enumerate(right):
                product[left_index + right_index] += left_value * right_value
        return self.reduce(product)

    def conjugate(self, value):
        coefficients = [Fraction(0)] * self.order
        for power, coefficient in enumerate(value):
            coefficients[(-power) % self.order] += coefficient
        return self.reduce(coefficients)

    def integer(self, value, context):
        if any(value[index] for index in range(1, self.degree)):
            raise TrialValidationError(context + " is not rational")
        if value[0].denominator != 1:
            raise TrialValidationError(context + " is not integral")
        return int(value[0])


def _sum_elements(field, elements):
    result = field.constant(0)
    for element in elements:
        result = field.add(result, element)
    return result


def _inner_product(field, group, left_values, right_values):
    total = _sum_elements(
        field,
        (
            field.scale(
                field.multiply(left, field.conjugate(right)), class_size
            )
            for class_size, left, right in zip(
                group["class_sizes"], left_values, right_values
            )
        ),
    )
    return field.scale(total, Fraction(1, group["order"]))


def _character_elements(field, group):
    elements = []
    for character in group["characters"]:
        elements.append(
            [
                field.from_export(vector)
                for vector in character["class_value_coefficients"]
            ]
        )
    return elements


def _unique_index(indices, context):
    values = list(indices)
    if len(values) != 1:
        raise TrialValidationError(context + " is not uniquely identified")
    return values[0]


def _trivial_character_index(field, characters):
    one = field.constant(1)
    return _unique_index(
        (
            index
            for index, values in enumerate(characters)
            if all(value == one for value in values)
        ),
        "trivial character",
    )


def _derive_backend_named_label_map(field, group, characters):
    """Return the backend-proposed named anchor, never an identity authority."""
    trivial = _trivial_character_index(field, characters)
    degrees = [character["degree"] for character in group["characters"]]
    identifier = group["identifier"]
    if identifier == "rep_s3":
        sign = _unique_index(
            (index for index, degree in enumerate(degrees) if degree == 1 and index != trivial),
            "S3 sign character",
        )
        standard = _unique_index(
            (index for index, degree in enumerate(degrees) if degree == 2),
            "S3 standard character",
        )
        return (
            {trivial: "A", sign: "B", standard: "C"},
            "exported-character-degrees-no-generator-probe",
        )

    if identifier == "rep_d11_order_22":
        sign = _unique_index(
            (index for index, degree in enumerate(degrees) if degree == 1 and index != trivial),
            "D11 reflection-sign character",
        )
        mapping = {trivial: "A", sign: "B"}
        probe = group["probe_class_positions"]["r"] - 1
        for k in range(1, 6):
            target = field.power_sum({2 * k: 1, -2 * k: 1})
            index = _unique_index(
                (
                    candidate
                    for candidate, degree in enumerate(degrees)
                    if degree == 2 and characters[candidate][probe] == target
                ),
                "D11 V%d character" % k,
            )
            mapping[index] = "V%d" % k
        if len(mapping) != group["rank"]:
            raise TrialValidationError("D11 label map is incomplete")
        return mapping, "backend-observed-probe-class-position:r"

    if identifier == "rep_a4":
        three = _unique_index(
            (index for index, degree in enumerate(degrees) if degree == 3),
            "A4 three-dimensional character",
        )
        probe = group["probe_class_positions"]["r"] - 1
        omega = field.power_sum({2: 1})
        omega_squared = field.power_sum({4: 1})
        one_p = _unique_index(
            (
                index
                for index, degree in enumerate(degrees)
                if degree == 1 and characters[index][probe] == omega
            ),
            "A4 1p character",
        )
        one_pp = _unique_index(
            (
                index
                for index, degree in enumerate(degrees)
                if degree == 1 and characters[index][probe] == omega_squared
            ),
            "A4 1pp character",
        )
        mapping = {trivial: "1", one_p: "1p", one_pp: "1pp", three: "3"}
        return mapping, "backend-observed-probe-class-position:r"
    raise TrialValidationError("no repository label-map rule for GAP group")


def _complete_unit_preserving_n_isomorphisms(
        group, recomputed, labels, unit, reference, trivial_index):
    """Exhaust every unit-preserving bijection for one fixed trial control."""
    rank = group["rank"]
    gap_nonunit = [index for index in range(rank) if index != trivial_index]
    repo_nonunit = [label for label in labels if label != unit]
    if len(gap_nonunit) != len(repo_nonunit):
        raise TrialValidationError("unit-preserving label universes have different sizes")

    tested = 0
    witnesses = []
    for target_order in itertools.permutations(repo_nonunit):
        tested += 1
        mapping = {trivial_index: unit}
        mapping.update(zip(gap_nonunit, target_order))
        if all(
            recomputed[left][right][output] == reference[
                (mapping[left], mapping[right], mapping[output])
            ]
            for left in range(rank)
            for right in range(rank)
            for output in range(rank)
        ):
            witnesses.append(mapping)
    if not witnesses:
        raise TrialValidationError(
            "no unit-preserving full-N isomorphism to the repository control"
        )
    return tested, witnesses


def _reference_fusion(identifier):
    import fusion_realization

    if identifier == "rep_s3":
        labels = ["A", "B", "C"]
        complete = fusion_realization.drinfeld_double_s3_fusion()
        fusion = {
            (left, right, output): complete[(left, right, output)]
            for left in labels
            for right in labels
            for output in labels
        }
        return (
            labels,
            "A",
            fusion,
            "prototype/fusion_realization.py:Rep(S3)-identity-sector",
        )
    if identifier == "rep_d11_order_22":
        labels = ["A", "B", "V1", "V2", "V3", "V4", "V5"]
        complete = fusion_realization.dihedral_11_fusion()
        fusion = {
            (left, right, output): complete[(left, right, output)]
            for left in labels
            for right in labels
            for output in labels
        }
        return labels, "A", fusion, "prototype/fusion_realization.py:Rep(D11)"
    if identifier == "rep_a4":
        fixture = os.path.join(
            os.path.dirname(__file__), "fixtures", "mult_control_a4.spec.json"
        )
        with open(fixture, encoding="utf-8") as handle:
            document = json.load(handle)
        labels = document["labels"]
        fusion = {
            (left, right, output): 0
            for left in labels
            for right in labels
            for output in labels
        }
        for left, right, output, multiplicity in document["N"]:
            fusion[(left, right, output)] = multiplicity
        return labels, document["unit"], fusion, "prototype/fixtures/mult_control_a4.spec.json"
    raise TrialValidationError("unknown repository reference control")


def _derive_dual(labels, unit, fusion):
    dual = {}
    for left in labels:
        candidates = [
            right
            for right in labels
            if fusion[(left, right, unit)] == 1
            and all(
                fusion[(left, other, unit)] == (1 if other == right else 0)
                for other in labels
            )
        ]
        if len(candidates) != 1:
            raise TrialValidationError("fusion tensor has no unique simple dual")
        dual[left] = candidates[0]
    return dual


def _run_based_ring_validators(labels, unit, fusion):
    import atlas_n_based_ring_independent
    import verify_based_ring

    dual = _derive_dual(labels, unit, fusion)
    sparse = [
        {"a": left, "b": right, "c": output, "n": fusion[(left, right, output)]}
        for left in labels
        for right in labels
        for output in labels
        if fusion[(left, right, output)]
    ]
    ordinary = verify_based_ring.check(
        {
            "schema_version": "BasedRingPresentationSpec@v1",
            "convention_version": "autotqft-basedring-conventions@v0-draft",
            "basis_labels": labels,
            "unit_label": unit,
            "dual": dual,
            "fusion_coefficients": sparse,
        }
    )
    dense = [
        fusion[(left, right, output)]
        for left in labels
        for right in labels
        for output in labels
    ]
    independent = atlas_n_based_ring_independent.replay(
        {
            "schema": "atlas-n-logical-coordinate-presentation@v2",
            "artifact_profile": "n_coordinates",
            "basis_labels": labels,
            "unit_label": unit,
            "dual_labels": [dual[label] for label in labels],
            "coordinate_order": "basis-label-order-a-major-b-middle-c-minor@v1",
            "fusion_convention": "N_ab^c=dim_Hom(c,a_tensor_b)@v1",
            "value_language": "nonnegative-arbitrary-precision-integers@v1",
            "coefficients": dense,
        }
    )
    if ordinary.get("outcome") != "PROVED" or independent.get("outcome") != "PROVED":
        raise TrialValidationError("a based-ring validator did not prove the full tensor")
    return {"ordinary": ordinary, "independent_dense": independent}


def _validate_group_shape(group):
    required = {
        "identifier",
        "mathematical_object",
        "construction",
        "order",
        "exponent",
        "rank",
        "class_count",
        "verified_relations",
        "class_sizes",
        "class_representative_orders",
        "probe_class_positions",
        "characters",
        "fusion_coefficients",
    }
    if not isinstance(group, dict) or set(group) != required:
        raise TrialValidationError("GAP group export has the wrong shape")
    identifier = group.get("identifier")
    if identifier not in GROUP_METADATA:
        raise TrialValidationError("unknown GAP group export")
    metadata = GROUP_METADATA[identifier]
    if group["mathematical_object"] != metadata["mathematical_object"]:
        raise TrialValidationError("tampered mathematical-object label")
    if group["construction"] != metadata["construction"]:
        raise TrialValidationError("tampered explicit group construction")
    for field in ("order", "exponent", "rank", "class_count"):
        if group[field] != metadata[field]:
            raise TrialValidationError("tampered group census metadata")
    if group["verified_relations"] != list(metadata["relations"]):
        raise TrialValidationError("tampered explicit presentation result")
    if (
        not isinstance(group["class_sizes"], list)
        or len(group["class_sizes"]) != group["class_count"]
        or any(isinstance(value, bool) or not isinstance(value, int) or value < 1 for value in group["class_sizes"])
        or not isinstance(group["class_representative_orders"], list)
        or len(group["class_representative_orders"]) != group["class_count"]
        or any(isinstance(value, bool) or not isinstance(value, int) or value < 1 for value in group["class_representative_orders"])
    ):
        raise TrialValidationError("invalid conjugacy-class census")
    if tuple(group["probe_class_positions"]) != metadata["probes"] or any(
        isinstance(value, bool)
        or not isinstance(value, int)
        or not 1 <= value <= group["class_count"]
        for value in group["probe_class_positions"].values()
    ):
        raise TrialValidationError("invalid explicit generator probes")
    if not isinstance(group["characters"], list) or len(group["characters"]) != group["rank"]:
        raise TrialValidationError("invalid irreducible character census")
    for index, character in enumerate(group["characters"], 1):
        if not isinstance(character, dict) or set(character) != {
            "gap_index",
            "degree",
            "conductor",
            "class_value_coefficients",
        }:
            raise TrialValidationError("invalid irreducible character record")
        if (
            character["gap_index"] != index
            or isinstance(character["degree"], bool)
            or not isinstance(character["degree"], int)
            or character["degree"] < 1
            or isinstance(character["conductor"], bool)
            or not isinstance(character["conductor"], int)
            or character["conductor"] < 1
            or not isinstance(character["class_value_coefficients"], list)
            or len(character["class_value_coefficients"]) != group["class_count"]
        ):
            raise TrialValidationError("malformed irreducible character record")
    fusion = group["fusion_coefficients"]
    rank = group["rank"]
    if (
        not isinstance(fusion, list)
        or len(fusion) != rank
        or any(not isinstance(row, list) or len(row) != rank for row in fusion)
        or any(
            not isinstance(outputs, list) or len(outputs) != rank
            for row in fusion
            for outputs in row
        )
        or any(
            isinstance(value, bool) or not isinstance(value, int) or value < 0
            for row in fusion
            for outputs in row
            for value in outputs
        )
    ):
        raise TrialValidationError("full GAP fusion tensor has the wrong shape")


def _replay_group(group):
    _validate_group_shape(group)
    if sum(group["class_sizes"]) != group["order"]:
        raise TrialValidationError("conjugacy-class sizes do not sum to group order")
    if any(group["order"] % size for size in group["class_sizes"]):
        raise TrialValidationError("a conjugacy-class size does not divide group order")
    field = _CyclotomicField(group["exponent"])
    characters = _character_elements(field, group)
    identity_classes = [
        position
        for position, size in enumerate(group["class_sizes"])
        if size == 1 and all(
            values[position] == field.constant(character["degree"])
            for character, values in zip(group["characters"], characters)
        )
    ]
    identity_class = _unique_index(
        identity_classes, "identity character-table column"
    )
    if sum(character["degree"] ** 2 for character in group["characters"]) != group["order"]:
        raise TrialValidationError("irreducible degree squares do not sum to group order")
    for character, values in zip(group["characters"], characters):
        if values[identity_class] != field.constant(character["degree"]):
            raise TrialValidationError("character degree disagrees with identity value")

    rank = group["rank"]
    for left in range(rank):
        for right in range(rank):
            inner = _inner_product(field, group, characters[left], characters[right])
            actual = field.integer(inner, "character row inner product")
            if actual != (1 if left == right else 0):
                raise TrialValidationError("irreducible character row orthogonality failed")

    for left_class in range(group["class_count"]):
        for right_class in range(group["class_count"]):
            total = _sum_elements(
                field,
                (
                    field.multiply(
                        values[left_class], field.conjugate(values[right_class])
                    )
                    for values in characters
                ),
            )
            actual = field.integer(total, "character column inner product")
            expected = (
                group["order"] // group["class_sizes"][left_class]
                if left_class == right_class
                else 0
            )
            if actual != expected:
                raise TrialValidationError("irreducible character column orthogonality failed")

    recomputed = [
        [[0 for _ in range(rank)] for _ in range(rank)] for _ in range(rank)
    ]
    for left in range(rank):
        for right in range(rank):
            product_values = [
                field.multiply(characters[left][position], characters[right][position])
                for position in range(group["class_count"])
            ]
            for output in range(rank):
                coefficient = field.integer(
                    _inner_product(field, group, product_values, characters[output]),
                    "tensor-product coefficient",
                )
                if coefficient < 0:
                    raise TrialValidationError("negative tensor-product coefficient")
                recomputed[left][right][output] = coefficient
                if coefficient != group["fusion_coefficients"][left][right][output]:
                    raise TrialValidationError("GAP and Python tensor coefficients differ")
            for position in range(group["class_count"]):
                reconstruction = _sum_elements(
                    field,
                    (
                        field.scale(characters[output][position], recomputed[left][right][output])
                        for output in range(rank)
                    ),
                )
                if reconstruction != product_values[position]:
                    raise TrialValidationError("tensor character reconstruction failed")

    labels, unit, reference, reference_source = _reference_fusion(group["identifier"])
    trivial_index = _trivial_character_index(field, characters)
    bijections_tested, isomorphisms = _complete_unit_preserving_n_isomorphisms(
        group, recomputed, labels, unit, reference, trivial_index
    )
    selected_map = isomorphisms[0]
    mapped = {}
    for left in range(rank):
        for right in range(rank):
            for output in range(rank):
                key = (
                    selected_map[left],
                    selected_map[right],
                    selected_map[output],
                )
                mapped[key] = recomputed[left][right][output]
    validators = _run_based_ring_validators(labels, unit, mapped)

    try:
        named_map, named_dependency = _derive_backend_named_label_map(
            field, group, characters
        )
        named_anchor = {
            "outcome": "BACKEND_OBSERVATION",
            "authority": False,
            "dependency": named_dependency,
            "gap_index_to_repo_label": {
                str(index + 1): named_map[index] for index in range(rank)
            },
            "independently_checked_as_one_full_n_isomorphism": (
                named_map in isomorphisms
            ),
        }
    except TrialValidationError as error:
        named_anchor = {
            "outcome": "UNRESOLVED_BACKEND_OBSERVATION",
            "authority": False,
            "reason": str(error),
        }

    return {
        "outcome": SCOPED_PROOF_OUTCOME,
        "proof_scope": copy.deepcopy(INDEPENDENT_PROOF_SCOPE),
        "proved_predicates": {
            "exact_arithmetic": "Q[x]/Phi_exponent with Fraction coefficients",
            "degree_square_census": "PROVED",
            "row_character_orthogonality": "PROVED",
            "column_character_orthogonality": "PROVED",
            "every_tensor_coefficient_recomputed": rank ** 3,
            "every_tensor_character_reconstructed": (
                rank ** 2 * group["class_count"]
            ),
            "fixed_control_full_n_isomorphism": {
                "outcome": "PROVED_COMPLETE_FINITE_SET",
                "claim": "unit-preserving-based-ring-full-n-isomorphism",
                "category_equivalence": False,
                "coefficient_count_per_bijection": rank ** 3,
                "unit_preserving_bijections_exhausted": bijections_tested,
                "isomorphism_count": len(isomorphisms),
                "reference": reference_source,
                "complete_gap_index_to_repo_label_isomorphisms": [
                    {
                        str(index + 1): mapping[index]
                        for index in range(rank)
                    }
                    for mapping in isomorphisms
                ],
            },
            "based_ring_validators": validators,
        },
        "backend_observations": {
            "authority": False,
            "excluded_from_proved_predicates": True,
            "verified_relations_reported": copy.deepcopy(
                group["verified_relations"]
            ),
            "class_representative_orders": copy.deepcopy(
                group["class_representative_orders"]
            ),
            "declared_character_conductors": [
                character["conductor"] for character in group["characters"]
            ],
            "probe_class_positions": copy.deepcopy(
                group["probe_class_positions"]
            ),
            "named_label_anchor": named_anchor,
        },
    }


def _validate_export_shape(export):
    if not isinstance(export, dict) or set(export) != {
        "core",
        "loaded_packages",
        "groups",
    }:
        raise TrialValidationError("GAP export has the wrong top-level shape")
    if (
        not isinstance(export["core"], dict)
        or set(export["core"]) != {"name", "version"}
        or export["core"]["name"] != "GAP"
        or not isinstance(export["core"]["version"], str)
        or not export["core"]["version"]
    ):
        raise TrialValidationError("invalid GAP core provenance")
    packages = export["loaded_packages"]
    if not isinstance(packages, list):
        raise TrialValidationError("invalid GAP package provenance")
    seen = set()
    for package in packages:
        if not isinstance(package, dict) or set(package) != {
            "record_name",
            "declared_name",
            "version",
        }:
            raise TrialValidationError("malformed GAP package provenance")
        if any(
            not isinstance(package[field], str)
            or not package[field]
            or "/" in package[field]
            or "\\" in package[field]
            for field in package
        ):
            raise TrialValidationError("path-like or empty GAP package provenance")
        if package["record_name"] in seen:
            raise TrialValidationError("duplicate GAP package provenance")
        seen.add(package["record_name"])
    if packages != sorted(packages, key=lambda package: package["record_name"]):
        raise TrialValidationError("unsorted GAP package provenance")
    if not isinstance(export["groups"], list) or [
        group.get("identifier") if isinstance(group, dict) else None
        for group in export["groups"]
    ] != list(GROUP_METADATA):
        raise TrialValidationError("GAP export has the wrong group sequence")


def _replay_export(export):
    _validate_export_shape(export)
    if export["core"]["version"] != AUDITED_GAP_VERSION:
        raise TrialValidationError(
            "unaudited GAP version cannot receive a proved replay"
        )
    group_results = {}
    for group in export["groups"]:
        group_results[group["identifier"]] = _replay_group(group)
    return {
        "outcome": SCOPED_PROOF_OUTCOME,
        "proof_scope": copy.deepcopy(INDEPENDENT_PROOF_SCOPE),
        "gap_export_sha256": canonical_sha256(export),
        "coverage": {
            "scope": "exactly-three-fixed-explicit-controls",
            "control_identifiers": list(GROUP_METADATA),
            "control_count": len(export["groups"]),
            "per_control": {
                group["identifier"]: {
                    "rank": group["rank"],
                    "class_count": group["class_count"],
                    "complete_exported_character_rows_replayed": group["rank"],
                    "complete_exported_class_columns_replayed": group["class_count"],
                    "complete_full_n_coefficients_replayed": group["rank"] ** 3,
                }
                for group in export["groups"]
            },
            "coordinate_truncation_within_each_fixed_control": "none",
            "general_finite_group_backend_completeness": False,
            "general_search_or_family_coverage_claim": False,
        },
        "backend_observations": {
            "authority": False,
            "excluded_from_proved_predicates": True,
            "observed_gap_core_version": export["core"]["version"],
            "loaded_packages": copy.deepcopy(export["loaded_packages"]),
            "executable_source_binding": "NOT_PROVED",
        },
        "groups": group_results,
    }


def validate_trial(document, expected_gap_version=AUDITED_GAP_VERSION):
    """Fail closed unless all exact replays reproduce the candidate document."""
    if not isinstance(document, dict) or set(document) != {
        "schema",
        "profile",
        "authority",
        "environment_boundary",
        "gap_program",
        "gap_export",
        "independent_replay",
    }:
        raise TrialValidationError("trial document has the wrong shape")
    if document["schema"] != SCHEMA or document["profile"] != PROFILE:
        raise TrialValidationError("trial schema/profile mismatch")
    if document["authority"] != AUTHORITY:
        raise TrialValidationError("trial authority boundary was changed")
    if document["environment_boundary"] != ENVIRONMENT_BOUNDARY:
        raise TrialValidationError("trial executable-source boundary was changed")
    if document["gap_program"] != {
        "sha256": GAP_PROGRAM_SHA256,
        "launch_flags": list(GAP_FLAGS),
        "input_transport": "stdin",
        "output_protocol": PROTOCOL_MAGIC,
    }:
        raise TrialValidationError("GAP program provenance mismatch")
    if not isinstance(expected_gap_version, str) or not expected_gap_version:
        raise TrialValidationError("expected GAP version must be explicit")
    if expected_gap_version != AUDITED_GAP_VERSION:
        raise TrialValidationError(
            "caller cannot override the fixed audited GAP version"
        )
    _validate_export_shape(document["gap_export"])
    if document["gap_export"]["core"]["version"] != AUDITED_GAP_VERSION:
        raise TrialValidationError("GAP core version differs from audited version")
    replay = _replay_export(document["gap_export"])
    if document["independent_replay"] != replay:
        raise TrialValidationError("stored independent replay is stale or tampered")
    return {
        "outcome": SCOPED_PROOF_OUTCOME,
        "proof_scope": copy.deepcopy(INDEPENDENT_PROOF_SCOPE),
        "schema": SCHEMA,
        "observed_gap_version": AUDITED_GAP_VERSION,
        "executable_source_binding": False,
        "document_sha256": canonical_sha256(document),
    }


def build_trial(gap_bin=None):
    """Run version-gated GAP and return a deterministic proposal-only document."""
    executable = _resolve_gap_bin(gap_bin)
    export = parse_gap_output(_invoke_gap(executable))
    document = {
        "schema": SCHEMA,
        "profile": PROFILE,
        "authority": copy.deepcopy(AUTHORITY),
        "environment_boundary": copy.deepcopy(ENVIRONMENT_BOUNDARY),
        "gap_program": {
            "sha256": GAP_PROGRAM_SHA256,
            "launch_flags": list(GAP_FLAGS),
            "input_transport": "stdin",
            "output_protocol": PROTOCOL_MAGIC,
        },
        "gap_export": export,
        "independent_replay": _replay_export(export),
    }
    validate_trial(document)
    return document


def main():
    document = build_trial()
    validation = validate_trial(document)
    print(canonical_bytes(document).decode("ascii"))
    print(json.dumps(validation, sort_keys=True))


if __name__ == "__main__":
    main()
