"""Proposal-only SAT acceleration for exact based-ring canonicalization.

The released identity rule remains ``unit-duality-layout-lexmin@v1``.  This
module does not mint identities and has no product authority.  It constructs
the same finite relabeling problem as :func:`kb_identity_v2.canonical_based_ring`
without imposing a rank, time, memory, or search cutoff.

SAT results alone are never authoritative.  A positive result carries an
explicit target-to-source relabeling that is checked directly.  Minimality is
the UNSAT proposition that a strictly smaller admissible relabeling exists;
the proposal helper can emit a DRUP trace, and the small checker below replays
that trace without calling a SAT solver.  A production route still requires an
independent implementation of the problem binding and a released checker.
"""

from dataclasses import dataclass, field
from collections import defaultdict, deque
import hashlib
import io
import itertools
import sys
import time
from types import MappingProxyType

from autotqft.evidence import exact_json as CI


RULESET = "unit-duality-layout-lexmin@v1"
BASED_RING_KEY_SCHEMA = "based-ring-canonical-key@v1"
CHALLENGE_SCHEMA = "based-ring-lex-smaller-cnf@proposal-v1"
CERTIFICATE_SCHEMA = "based-ring-canonicalization-certificate@proposal-v1"
CERTIFICATE_AUTHORITY = "proposal_only_no_identity_or_product_authority"
CERTIFICATE_CANONICALIZER = "autotqft-exact-json@v1"
CERTIFICATE_DIGEST_ALGORITHM = "sha256"
CHALLENGE_ENCODING = "shared-relabeling-bit-circuit@proposal-v1"

_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
_PROGRESS_LANE = "based_ring_canonical_sat"
_PROGRESS_OPERATION_CHUNK = 1 << 18
_PROGRESS_MONOTONIC = time.monotonic

# DRUP grammar and the RUP redundancy condition.  The mathematical binding of
# each generated CNF is independently reconstructed in Julia.
# scientific-ref: Wetzler_Heule_Hunt_DRAT_trim@doi_10.1007_978-3-319-09284-3_31


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _emit_watched_drup_progress(
        *, unit_id, unit_ordinal, unit_count, state, message):
    """Write one best-effort, verdict-inert watched-DRUP observation."""
    try:
        if (
                type(unit_id) is not str or not unit_id or
                type(unit_ordinal) is not int or
                type(unit_count) is not int or
                not 1 <= unit_ordinal <= unit_count or
                state not in {"STARTED", "OBSERVED", "RETURNED"} or
                type(message) is not str or not message):
            return
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": _PROGRESS_LANE,
            "context": "DRUP_REPLAY",
            "phase": "WATCHED_RUP",
            "unit_kind": "DRUP_PROOF_LINE",
            "unit_id": unit_id,
            "unit_ordinal": unit_ordinal,
            "unit_count": unit_count,
            "state": state,
            "message": message,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(
            _PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        # Reporting must never change proof acceptance or rejection.
        return


def _watched_progress_interval(elapsed_seconds):
    """Dynamically thin long traces without claiming an ETA or percentage."""
    if elapsed_seconds < 60 * 60:
        return 10 * 60
    if elapsed_seconds < 6 * 60 * 60:
        return 30 * 60
    return 60 * 60


class _WatchedDRUPProgress:
    """Operational-only reporter for one finite watched-DRUP proof replay."""

    def __init__(self, unit_id, unit_count):
        self.unit_id = unit_id
        self.unit_count = unit_count
        self.started_at = self._now()
        self.last_observed_at = self.started_at

    @staticmethod
    def _now():
        try:
            observed = _PROGRESS_MONOTONIC()
            if type(observed) not in (int, float):
                return None
            return observed
        except Exception:
            return None

    def _message(
            self, *, proof_lines_completed, database_clauses,
            queue_pops, watch_visits, queue_remaining, now):
        elapsed = None
        if now is not None and self.started_at is not None:
            elapsed = max(0, int(now - self.started_at))
        fields = (
            ("proof_lines_completed", proof_lines_completed),
            ("database_clauses", database_clauses),
            ("queue_pops", queue_pops),
            ("watch_visits", watch_visits),
            ("queue_remaining", queue_remaining),
        )
        message = ";".join("%s=%d" % item for item in fields)
        if elapsed is not None:
            message += ";elapsed_seconds=%d" % elapsed
        return message

    def started(self):
        try:
            _emit_watched_drup_progress(
                unit_id=self.unit_id,
                unit_ordinal=1,
                unit_count=self.unit_count,
                state="STARTED",
                message=(
                    "proof_lines_completed=0;database_clauses=0;"
                    "queue_pops=0;watch_visits=0;queue_remaining=0"),
            )
        except Exception:
            return

    def observe(
            self, *, line_number, proof_lines_completed, database_clauses,
            queue_pops=0, watch_visits=0, queue_remaining=0, force=False):
        try:
            now = self._now()
            if not force:
                if now is None or self.last_observed_at is None:
                    return
                elapsed = max(0, now - self.started_at)
                if now - self.last_observed_at < _watched_progress_interval(
                        elapsed):
                    return
            _emit_watched_drup_progress(
                unit_id=self.unit_id,
                unit_ordinal=max(1, min(line_number, self.unit_count)),
                unit_count=self.unit_count,
                state="OBSERVED",
                message=self._message(
                    proof_lines_completed=proof_lines_completed,
                    database_clauses=database_clauses,
                    queue_pops=queue_pops,
                    watch_visits=watch_visits,
                    queue_remaining=queue_remaining,
                    now=now,
                ),
            )
            if now is not None:
                self.last_observed_at = now
        except Exception:
            return

    def returned(self, database_clauses):
        try:
            now = self._now()
            _emit_watched_drup_progress(
                unit_id=self.unit_id,
                unit_ordinal=self.unit_count,
                unit_count=self.unit_count,
                state="RETURNED",
                message=self._message(
                    proof_lines_completed=self.unit_count,
                    database_clauses=database_clauses,
                    queue_pops=0,
                    watch_visits=0,
                    queue_remaining=0,
                    now=now,
                ),
            )
        except Exception:
            return


def _normalize_clause(literals):
    """Return a deterministic clause, or ``None`` for a tautology."""
    seen = set()
    clause = []
    for literal in literals:
        if not _is_int(literal) or literal == 0:
            raise ValueError("CNF literals must be nonzero exact integers")
        if -literal in seen:
            return None
        if literal not in seen:
            seen.add(literal)
            clause.append(literal)
    return tuple(clause)


@dataclass(frozen=True)
class BasedRingRelabelingProblem:
    """Complete finite relabeling domain for one exact sparse fusion tensor."""

    labels: tuple
    unit_index: int
    coefficient_map: object
    dual: tuple
    target_dual: tuple
    source_domains: tuple

    @property
    def rank(self):
        return len(self.labels)

    @property
    def vector_coordinates(self):
        nonunit = range(1, self.rank)
        return itertools.product(nonunit, repeat=3)

    @property
    def vector_length(self):
        return (self.rank - 1) ** 3

    def coefficient(self, left, right, target):
        return self.coefficient_map.get((left, right, target), 0)

    def permutation_variable(self, target, source):
        if not (
                0 <= target < self.rank and
                0 <= source < self.rank):
            raise ValueError("permutation-variable index is out of range")
        return 1 + target * self.rank + source

    def is_admissible(self, target_to_source):
        mapping = tuple(target_to_source)
        return (
            len(mapping) == self.rank and
            all(_is_int(source) for source in mapping) and
            set(mapping) == set(range(self.rank)) and
            mapping[0] == self.unit_index and
            all(
                mapping[self.target_dual[target]] ==
                self.dual[mapping[target]]
                for target in range(self.rank)
            )
        )

    def cell_vector(self, target_to_source):
        mapping = tuple(target_to_source)
        if not self.is_admissible(mapping):
            raise ValueError(
                "target-to-source relabeling is not unit/duality compatible")
        return tuple(
            self.coefficient(
                mapping[left], mapping[right], mapping[target])
            for left, right, target in self.vector_coordinates
        )

    def witness_labels(self, target_to_source):
        mapping = tuple(target_to_source)
        self.cell_vector(mapping)
        return tuple(self.labels[source] for source in mapping)

    def _consistent_source_assignments(self, targets):
        """Enumerate exactly the locally possible image tuples.

        The global one-hot clauses impose the same equality pattern on target
        and source indices.  Filtering impossible local tuples changes only
        CNF size, not the proposition.
        """
        targets = tuple(targets)
        for sources in itertools.product(
                *(self.source_domains[target] for target in targets)):
            target_to_source = {}
            source_to_target = {}
            valid = True
            for target, source in zip(targets, sources):
                prior_source = target_to_source.get(target)
                prior_target = source_to_target.get(source)
                if (
                        prior_source is not None and
                        prior_source != source or
                        prior_target is not None and
                        prior_target != target):
                    valid = False
                    break
                target_to_source[target] = source
                source_to_target[source] = target
            if valid:
                yield sources

    def _negative_assignment_literals(self, targets, sources):
        return tuple(
            -self.permutation_variable(target, source)
            for target, source in zip(targets, sources)
        )

    def permutation_clauses(self):
        """Yield a complete CNF for admissible relabeling bijections."""
        rank = self.rank
        for target in range(rank):
            domain = self.source_domains[target]
            yield tuple(
                self.permutation_variable(target, source)
                for source in domain)
            for left_index, left in enumerate(domain):
                for right in domain[left_index + 1:]:
                    yield (
                        -self.permutation_variable(target, left),
                        -self.permutation_variable(target, right),
                    )
            outside = set(range(rank)) - set(domain)
            for source in sorted(outside):
                yield (-self.permutation_variable(target, source),)

        for source in range(rank):
            domain = tuple(
                target for target in range(rank)
                if source in self.source_domains[target]
            )
            yield tuple(
                self.permutation_variable(target, source)
                for target in domain)
            for left_index, left in enumerate(domain):
                for right in domain[left_index + 1:]:
                    yield (
                        -self.permutation_variable(left, source),
                        -self.permutation_variable(right, source),
                    )

        for target in range(rank):
            for source in self.source_domains[target]:
                yield (
                    -self.permutation_variable(target, source),
                    self.permutation_variable(
                        self.target_dual[target], self.dual[source]),
                )


def prepare_problem(labels, unit, fusion_tensor):
    """Validate identity inputs and derive the complete relabeling domain."""
    if (
            not isinstance(labels, list) or
            not labels or
            any(not isinstance(label, str) or not label for label in labels) or
            len(set(labels)) != len(labels) or
            not isinstance(unit, str) or
            unit not in labels or
            not isinstance(fusion_tensor, list)):
        raise ValueError("invalid based-ring relabeling input")
    label_index = {
        label: index for index, label in enumerate(labels)
    }
    coefficients = {}
    for row in fusion_tensor:
        if (
                not isinstance(row, list) or len(row) != 4 or
                any(not isinstance(label, str) for label in row[:3]) or
                any(label not in label_index for label in row[:3]) or
                not _is_int(row[3]) or row[3] <= 0):
            raise ValueError(
                "based-ring relabeling requires positive sparse N rows")
        key = tuple(label_index[label] for label in row[:3])
        if key in coefficients:
            raise ValueError("duplicate fusion coefficient")
        coefficients[key] = row[3]

    unit_index = label_index[unit]
    rank = len(labels)
    coefficient = lambda left, right, target: coefficients.get(
        (left, right, target), 0)
    for left in range(rank):
        for target in range(rank):
            expected = 1 if left == target else 0
            if coefficient(unit_index, left, target) != expected:
                raise ValueError("left-unit fusion rows are invalid")
            if coefficient(left, unit_index, target) != expected:
                raise ValueError("right-unit fusion rows are invalid")

    dual = []
    for left in range(rank):
        partners = [
            right for right in range(rank)
            if coefficient(left, right, unit_index) == 1
        ]
        if (
                len(partners) != 1 or
                any(
                    coefficient(left, right, unit_index) not in (0, 1)
                    for right in range(rank))):
            raise ValueError(
                "fusion-unit pairing does not define a simple dual")
        dual.append(partners[0])
    if (
            dual[unit_index] != unit_index or
            any(dual[dual[index]] != index for index in range(rank))):
        raise ValueError("fusion-unit pairing is not an involution")

    self_dual = tuple(
        index for index in range(rank)
        if index != unit_index and dual[index] == index
    )
    nonself_dual = tuple(
        index for index in range(rank)
        if index != unit_index and dual[index] != index
    )
    if len(nonself_dual) % 2:
        raise AssertionError("dual-pair source count is odd")
    target_dual = [0]
    target_dual.extend(range(1, 1 + len(self_dual)))
    first_pair = 1 + len(self_dual)
    for offset in range(0, len(nonself_dual), 2):
        left = first_pair + offset
        target_dual.extend((left + 1, left))
    if len(target_dual) != rank:
        raise AssertionError("target dual layout is incomplete")

    source_domains = [(unit_index,)]
    source_domains.extend([self_dual] * len(self_dual))
    source_domains.extend([nonself_dual] * len(nonself_dual))
    return BasedRingRelabelingProblem(
        labels=tuple(labels),
        unit_index=unit_index,
        coefficient_map=MappingProxyType(dict(coefficients)),
        dual=tuple(dual),
        target_dual=tuple(target_dual),
        source_domains=tuple(tuple(domain) for domain in source_domains),
    )


@dataclass(frozen=True)
class StrictlySmallerChallenge:
    """CNF asserting that an admissible relabeling beats one candidate."""

    problem: BasedRingRelabelingProblem
    candidate: tuple

    def __post_init__(self):
        if (
                len(self.candidate) != self.problem.vector_length or
                any(not _is_int(value) or value < 0
                    for value in self.candidate)):
            raise ValueError("invalid canonical-cell-vector candidate")

    @property
    def schema(self):
        return CHALLENGE_SCHEMA

    @property
    def prefix_variable_base(self):
        return self.problem.rank ** 2 + 1

    def prefix_variable(self, index):
        if not 0 <= index <= self.problem.vector_length:
            raise ValueError("prefix-variable index is out of range")
        return self.prefix_variable_base + index

    @property
    def hit_variable_base(self):
        return self.prefix_variable_base + self.problem.vector_length + 1

    def hit_variable(self, index):
        if not 0 <= index < self.problem.vector_length:
            raise ValueError("hit-variable index is out of range")
        return self.hit_variable_base + index

    @property
    def num_vars(self):
        return self.problem.rank ** 2 + 2 * self.problem.vector_length + 1

    def clauses(self):
        """Yield the deterministic complete lexicographic challenge CNF."""
        yield from self.problem.permutation_clauses()
        yield (self.prefix_variable(0),)
        hit_variables = []
        for index, targets in enumerate(
                self.problem.vector_coordinates):
            targets = tuple(targets)
            candidate_value = self.candidate[index]
            prefix = self.prefix_variable(index)
            next_prefix = self.prefix_variable(index + 1)
            hit = self.hit_variable(index)
            hit_variables.append(hit)
            yield (-next_prefix, prefix)
            yield (-hit, prefix)
            for sources in self.problem._consistent_source_assignments(
                    targets):
                value = self.problem.coefficient(*sources)
                negative_assignment = (
                    self.problem._negative_assignment_literals(
                        targets, sources))
                if value == candidate_value:
                    clause = _normalize_clause((
                        -prefix,
                        *negative_assignment,
                        next_prefix,
                    ))
                else:
                    clause = _normalize_clause((
                        -next_prefix,
                        *negative_assignment,
                    ))
                if clause is not None:
                    yield clause
                if value >= candidate_value:
                    clause = _normalize_clause((
                        -hit,
                        *negative_assignment,
                    ))
                    if clause is not None:
                        yield clause
        yield tuple(hit_variables)

    def materialize(self):
        return tuple(self.clauses())


@dataclass(frozen=True)
class MinimizerCompletenessChallenge:
    """CNF asserting that an unlisted minimizer still exists.

    When this challenge is UNSAT, the explicit relabeling list is complete.
    Its cardinality is the based-ring automorphism order: after choosing one
    source-to-canonical isomorphism, composition is a bijection between the
    remaining minimizers and automorphisms of the canonical presentation.
    """

    problem: BasedRingRelabelingProblem
    candidate: tuple
    listed_mappings: tuple

    def __post_init__(self):
        if (
                len(self.candidate) != self.problem.vector_length or
                any(not _is_int(value) or value < 0
                    for value in self.candidate)):
            raise ValueError("invalid minimizer candidate")
        normalized = tuple(
            tuple(mapping) for mapping in self.listed_mappings)
        if normalized != tuple(sorted(set(normalized))):
            raise ValueError(
                "listed minimizer mappings must be unique canonical order")
        for mapping in normalized:
            if self.problem.cell_vector(mapping) != self.candidate:
                raise ValueError(
                    "listed mapping does not realize the candidate")

    @property
    def num_vars(self):
        return self.problem.rank ** 2

    def clauses(self):
        yield from self.problem.permutation_clauses()
        for index, targets in enumerate(
                self.problem.vector_coordinates):
            targets = tuple(targets)
            candidate_value = self.candidate[index]
            for sources in self.problem._consistent_source_assignments(
                    targets):
                if self.problem.coefficient(*sources) == candidate_value:
                    continue
                clause = _normalize_clause(
                    self.problem._negative_assignment_literals(
                        targets, sources))
                if clause is not None:
                    yield clause
        for mapping in self.listed_mappings:
            yield tuple(
                -self.problem.permutation_variable(target, source)
                for target, source in enumerate(mapping)
            )

    def materialize(self):
        return tuple(self.clauses())


def _compact_bit_width(problem, candidate=()):
    values = tuple(problem.coefficient_map.values()) + tuple(candidate)
    if any(not _is_int(value) or value < 0 for value in values):
        raise ValueError("compact tensor circuit requires nonnegative integers")
    return max(1, max(values, default=0).bit_length())


@dataclass(frozen=True)
class CompactRelabeledTensorCircuit:
    """Shared exact bit circuit for the relabeled non-unit fusion tensor.

    The direct challenge compares every target triple with every compatible
    source triple.  This circuit instead applies the same permutation in three
    shared multiplexer stages.  Its size is polynomial in the bit encoding of
    the input coefficients and grows as rank to the fourth power rather than
    constructing a rank-to-the-sixth-power target/source truth table.
    """

    problem: BasedRingRelabelingProblem
    bit_width: int
    source_nonunit: tuple = field(init=False, repr=False)

    def __post_init__(self):
        if not _is_int(self.bit_width) or self.bit_width <= 0:
            raise ValueError("compact tensor-circuit bit width is invalid")
        object.__setattr__(
            self,
            "source_nonunit",
            tuple(
                source for source in range(self.problem.rank)
                if source != self.problem.unit_index),
        )

    @property
    def nonunit_count(self):
        return self.problem.rank - 1

    @property
    def stage_variable_count(self):
        return self.nonunit_count ** 3 * self.bit_width

    @property
    def u_variable_base(self):
        return self.problem.rank ** 2 + 1

    @property
    def v_variable_base(self):
        return self.u_variable_base + self.stage_variable_count

    @property
    def w_variable_base(self):
        return self.v_variable_base + self.stage_variable_count

    @property
    def num_vars(self):
        return self.w_variable_base + self.stage_variable_count - 1

    def _target_slot(self, target):
        if not 1 <= target < self.problem.rank:
            raise ValueError("compact-circuit target must be non-unit")
        return target - 1

    def _source_slot(self, source):
        if not (
                0 <= source < self.problem.rank and
                source != self.problem.unit_index):
            raise ValueError("compact-circuit source must be non-unit")
        return source if source < self.problem.unit_index else source - 1

    def _stage_offset(self, first, second, third, bit):
        if not 0 <= bit < self.bit_width:
            raise ValueError("compact-circuit bit is out of range")
        count = self.nonunit_count
        return (((first * count + second) * count + third) *
                self.bit_width + bit)

    def u_variable(self, target, middle_source, target_source, bit):
        return self.u_variable_base + self._stage_offset(
            self._target_slot(target),
            self._source_slot(middle_source),
            self._source_slot(target_source),
            bit,
        )

    def v_variable(self, left, right, target_source, bit):
        return self.v_variable_base + self._stage_offset(
            self._target_slot(left),
            self._target_slot(right),
            self._source_slot(target_source),
            bit,
        )

    def w_variable(self, left, right, target, bit):
        return self.w_variable_base + self._stage_offset(
            self._target_slot(left),
            self._target_slot(right),
            self._target_slot(target),
            bit,
        )

    def clauses(self):
        """Yield the deterministic complete shared-multiplexer Tseitin CNF."""
        yield from self.problem.permutation_clauses()
        nonunit_targets = range(1, self.problem.rank)

        # U[a,j,k] is the bit vector N[pi(a),j,k].  Because one permutation
        # row selects exactly one source, each bit is the OR of precisely those
        # selected-source literals whose input coefficient carries that bit.
        for left in nonunit_targets:
            domain = self.problem.source_domains[left]
            for middle_source in self.source_nonunit:
                for target_source in self.source_nonunit:
                    for bit in range(self.bit_width):
                        output = self.u_variable(
                            left, middle_source, target_source, bit)
                        ones = tuple(
                            source for source in domain
                            if (self.problem.coefficient(
                                source,
                                middle_source,
                                target_source) >> bit) & 1
                        )
                        for source in ones:
                            yield (
                                -self.problem.permutation_variable(
                                    left, source),
                                output,
                            )
                        yield (
                            -output,
                            *(
                                self.problem.permutation_variable(
                                    left, source)
                                for source in ones),
                        )

        # V[a,b,k] selects the middle source with pi(b).  The selected input
        # and output bits are equivalent under each possible row literal.
        for left in nonunit_targets:
            for right in nonunit_targets:
                for target_source in self.source_nonunit:
                    for bit in range(self.bit_width):
                        output = self.v_variable(
                            left, right, target_source, bit)
                        for middle_source in self.problem.source_domains[right]:
                            selector = self.problem.permutation_variable(
                                right, middle_source)
                            selected = self.u_variable(
                                left, middle_source, target_source, bit)
                            yield (-selector, -selected, output)
                            yield (-selector, selected, -output)

        # W[a,b,c] selects the final source with pi(c), completing exactly
        # N[pi(a),pi(b),pi(c)] for every canonical non-unit cell.
        for left in nonunit_targets:
            for right in nonunit_targets:
                for target in nonunit_targets:
                    for bit in range(self.bit_width):
                        output = self.w_variable(
                            left, right, target, bit)
                        for target_source in self.problem.source_domains[target]:
                            selector = self.problem.permutation_variable(
                                target, target_source)
                            selected = self.v_variable(
                                left, right, target_source, bit)
                            yield (-selector, -selected, output)
                            yield (-selector, selected, -output)


@dataclass(frozen=True)
class CompactStrictlySmallerChallenge:
    """Compact CNF asserting a lexicographically smaller exact relabeling."""

    problem: BasedRingRelabelingProblem
    candidate: tuple
    circuit: CompactRelabeledTensorCircuit = field(init=False, repr=False)

    def __post_init__(self):
        candidate = tuple(self.candidate)
        if (
                len(candidate) != self.problem.vector_length or
                any(not _is_int(value) or value < 0 for value in candidate)):
            raise ValueError("invalid compact canonical-cell-vector candidate")
        object.__setattr__(self, "candidate", candidate)
        object.__setattr__(
            self,
            "circuit",
            CompactRelabeledTensorCircuit(
                self.problem,
                _compact_bit_width(self.problem, candidate)),
        )

    @property
    def bit_vector_length(self):
        return self.problem.vector_length * self.circuit.bit_width

    @property
    def prefix_variable_base(self):
        return self.circuit.num_vars + 1

    def prefix_variable(self, index):
        if not 0 <= index <= self.bit_vector_length:
            raise ValueError("compact prefix-variable index is out of range")
        return self.prefix_variable_base + index

    @property
    def hit_variable_base(self):
        return self.prefix_variable_base + self.bit_vector_length + 1

    def hit_variable(self, index):
        if not 0 <= index < self.bit_vector_length:
            raise ValueError("compact hit-variable index is out of range")
        return self.hit_variable_base + index

    @property
    def num_vars(self):
        return self.circuit.num_vars + 2 * self.bit_vector_length + 1

    def _bit_coordinates(self):
        index = 0
        for cell_index, targets in enumerate(
                self.problem.vector_coordinates):
            value = self.candidate[cell_index]
            for bit in reversed(range(self.circuit.bit_width)):
                yield index, tuple(targets), bit, (value >> bit) & 1
                index += 1

    def clauses(self):
        yield from self.circuit.clauses()
        yield (self.prefix_variable(0),)
        hits = []
        for index, targets, bit, candidate_bit in self._bit_coordinates():
            actual = self.circuit.w_variable(*targets, bit)
            prefix = self.prefix_variable(index)
            next_prefix = self.prefix_variable(index + 1)
            hit = self.hit_variable(index)
            hits.append(hit)
            equal_literal = actual if candidate_bit else -actual
            yield (-next_prefix, prefix)
            yield (-next_prefix, equal_literal)
            yield (-prefix, -equal_literal, next_prefix)
            if candidate_bit:
                yield (-hit, prefix)
                yield (-hit, -actual)
                yield (-prefix, actual, hit)
            else:
                yield (-hit,)
        yield tuple(hits)

    def materialize(self):
        return tuple(self.clauses())


@dataclass(frozen=True)
class CompactMinimizerCompletenessChallenge:
    """Compact CNF asserting that an unlisted exact minimizer exists."""

    problem: BasedRingRelabelingProblem
    candidate: tuple
    listed_mappings: tuple
    circuit: CompactRelabeledTensorCircuit = field(init=False, repr=False)

    def __post_init__(self):
        candidate = tuple(self.candidate)
        mappings = tuple(tuple(mapping) for mapping in self.listed_mappings)
        if (
                len(candidate) != self.problem.vector_length or
                any(not _is_int(value) or value < 0 for value in candidate)):
            raise ValueError("invalid compact minimizer candidate")
        if mappings != tuple(sorted(set(mappings))):
            raise ValueError(
                "compact minimizer mappings must be unique canonical order")
        if any(self.problem.cell_vector(mapping) != candidate
               for mapping in mappings):
            raise ValueError(
                "compact listed mapping does not realize the candidate")
        object.__setattr__(self, "candidate", candidate)
        object.__setattr__(self, "listed_mappings", mappings)
        object.__setattr__(
            self,
            "circuit",
            CompactRelabeledTensorCircuit(
                self.problem,
                _compact_bit_width(self.problem, candidate)),
        )

    @property
    def num_vars(self):
        return self.circuit.num_vars

    def clauses(self):
        yield from self.circuit.clauses()
        for index, targets in enumerate(self.problem.vector_coordinates):
            value = self.candidate[index]
            for bit in range(self.circuit.bit_width):
                variable = self.circuit.w_variable(*targets, bit)
                yield (variable,) if (value >> bit) & 1 else (-variable,)
        for mapping in self.listed_mappings:
            yield tuple(
                -self.problem.permutation_variable(target, source)
                for target, source in enumerate(mapping)
            )

    def materialize(self):
        return tuple(self.clauses())


def solve_lexmin_compact_with_pysat(
        problem, *, solver_name="cadical195"):
    """Construct the exact candidate through the shared bit circuit."""
    try:
        from pysat.solvers import Solver
    except ImportError as exc:
        raise RuntimeError(
            "the proposal SAT dependency is not installed") from exc
    circuit = CompactRelabeledTensorCircuit(
        problem, _compact_bit_width(problem))
    candidate = []
    with Solver(name=solver_name) as solver:
        for clause in circuit.clauses():
            solver.add_clause(clause)
        if not solver.solve():
            raise AssertionError(
                "complete compact relabeling circuit is unexpectedly UNSAT")
        final_model = solver.get_model()
        for targets in problem.vector_coordinates:
            targets = tuple(targets)
            value = 0
            for bit in reversed(range(circuit.bit_width)):
                variable = circuit.w_variable(*targets, bit)
                if solver.solve(assumptions=[-variable]):
                    final_model = solver.get_model()
                    solver.add_clause([-variable])
                else:
                    solver.add_clause([variable])
                    value |= 1 << bit
            candidate.append(value)

    positive = {literal for literal in final_model if literal > 0}
    mapping = tuple(
        next(
            source for source in range(problem.rank)
            if problem.permutation_variable(target, source) in positive
        )
        for target in range(problem.rank)
    )
    candidate = tuple(candidate)
    if problem.cell_vector(mapping) != candidate:
        raise AssertionError(
            "compact SAT relabeling witness does not match candidate")
    return {
        "ruleset": RULESET,
        "candidate": candidate,
        "target_to_source": mapping,
        "target_to_source_labels": problem.witness_labels(mapping),
    }


def enumerate_minimizers_compact_with_pysat(
        problem, candidate, *, solver_name="cadical195"):
    """Enumerate every minimizer through one shared exact tensor circuit."""
    candidate = tuple(candidate)
    challenge = CompactMinimizerCompletenessChallenge(
        problem, candidate, ())
    try:
        from pysat.solvers import Solver
    except ImportError as exc:
        raise RuntimeError(
            "the proposal SAT dependency is not installed") from exc
    mappings = []
    with Solver(name=solver_name) as solver:
        for clause in challenge.clauses():
            solver.add_clause(clause)
        while solver.solve():
            positive = {
                literal for literal in solver.get_model()
                if literal > 0
            }
            mapping = tuple(
                next(
                    source for source in range(problem.rank)
                    if problem.permutation_variable(
                        target, source) in positive
                )
                for target in range(problem.rank)
            )
            if problem.cell_vector(mapping) != candidate:
                raise AssertionError(
                    "compact enumerated minimizer misses the candidate")
            mappings.append(mapping)
            solver.add_clause([
                -problem.permutation_variable(target, source)
                for target, source in enumerate(mapping)
            ])
    return tuple(sorted(mappings))


def solve_lexmin_with_pysat(problem, *, solver_name="cadical195"):
    """Construct an exact candidate; the returned solver result has no authority."""
    try:
        from pysat.solvers import Solver
    except ImportError as exc:
        raise RuntimeError(
            "the proposal SAT dependency is not installed") from exc

    next_variable = problem.rank ** 2 + 1
    candidate = []
    final_model = None
    with Solver(name=solver_name) as solver:
        for clause in problem.permutation_clauses():
            solver.add_clause(clause)
        if problem.vector_length == 0:
            if not solver.solve():
                raise AssertionError(
                    "rank-one relabeling domain is unexpectedly UNSAT")
            final_model = solver.get_model()
        for targets in problem.vector_coordinates:
            targets = tuple(targets)
            assignments = tuple(
                problem._consistent_source_assignments(targets))
            possible_values = sorted({
                problem.coefficient(*sources)
                for sources in assignments
            })
            selected_value = None
            for value in possible_values:
                selector = next_variable
                next_variable += 1
                for sources in assignments:
                    if problem.coefficient(*sources) == value:
                        continue
                    clause = _normalize_clause((
                        -selector,
                        *problem._negative_assignment_literals(
                            targets, sources),
                    ))
                    if clause is not None:
                        solver.add_clause(clause)
                if solver.solve(assumptions=[selector]):
                    selected_value = value
                    final_model = solver.get_model()
                    solver.add_clause([selector])
                    break
                solver.add_clause([-selector])
            if selected_value is None:
                raise AssertionError(
                    "complete finite SAT relabeling domain became UNSAT")
            candidate.append(selected_value)

    if final_model is None:
        raise AssertionError("SAT canonicalization produced no model")
    positive = {literal for literal in final_model if literal > 0}
    target_to_source = []
    for target in range(problem.rank):
        sources = [
            source for source in range(problem.rank)
            if problem.permutation_variable(target, source) in positive
        ]
        if len(sources) != 1:
            raise AssertionError("SAT model does not encode one permutation")
        target_to_source.append(sources[0])
    target_to_source = tuple(target_to_source)
    candidate = tuple(candidate)
    if problem.cell_vector(target_to_source) != candidate:
        raise AssertionError("SAT relabeling witness does not match candidate")
    return {
        "ruleset": RULESET,
        "candidate": candidate,
        "target_to_source": target_to_source,
        "target_to_source_labels":
            problem.witness_labels(target_to_source),
    }


def solve_challenge_with_pysat(
        challenge, *, solver_name="cadical195"):
    """Return one smaller witness, or ``None``; this is proposer evidence only."""
    try:
        from pysat.solvers import Solver
    except ImportError as exc:
        raise RuntimeError(
            "the proposal SAT dependency is not installed") from exc
    with Solver(name=solver_name) as solver:
        for clause in challenge.clauses():
            solver.add_clause(clause)
        if not solver.solve():
            return None
        positive = {
            literal for literal in solver.get_model()
            if literal > 0
        }
    mapping = tuple(
        next(
            source for source in range(challenge.problem.rank)
            if challenge.problem.permutation_variable(
                target, source) in positive
        )
        for target in range(challenge.problem.rank)
    )
    vector = challenge.problem.cell_vector(mapping)
    if not vector < challenge.candidate:
        raise AssertionError(
            "lexicographic challenge returned a non-smaller witness")
    return mapping


def enumerate_minimizers_with_pysat(
        problem, candidate, *, solver_name="cadical195"):
    """Enumerate every minimizer exactly; exhaustion is certified separately."""
    try:
        from pysat.solvers import Solver
    except ImportError as exc:
        raise RuntimeError(
            "the proposal SAT dependency is not installed") from exc
    candidate = tuple(candidate)
    if (
            len(candidate) != problem.vector_length or
            any(not _is_int(value) or value < 0 for value in candidate)):
        raise ValueError("invalid minimizer candidate")
    mappings = []
    with Solver(name=solver_name) as solver:
        for clause in problem.permutation_clauses():
            solver.add_clause(clause)
        for index, targets in enumerate(problem.vector_coordinates):
            targets = tuple(targets)
            for sources in problem._consistent_source_assignments(targets):
                if problem.coefficient(*sources) == candidate[index]:
                    continue
                clause = _normalize_clause(
                    problem._negative_assignment_literals(
                        targets, sources))
                if clause is not None:
                    solver.add_clause(clause)
        while solver.solve():
            positive = {
                literal for literal in solver.get_model()
                if literal > 0
            }
            mapping = tuple(
                next(
                    source for source in range(problem.rank)
                    if problem.permutation_variable(
                        target, source) in positive
                )
                for target in range(problem.rank)
            )
            if problem.cell_vector(mapping) != candidate:
                raise AssertionError(
                    "enumerated minimizer does not realize candidate")
            mappings.append(mapping)
            solver.add_clause([
                -problem.permutation_variable(target, source)
                for target, source in enumerate(mapping)
            ])
    return tuple(sorted(mappings))


def canonical_payload_from_solution(
        problem, candidate, primary_mapping, minimizer_mappings):
    """Build the unchanged identity payload from directly checked witnesses."""
    candidate = tuple(candidate)
    primary_mapping = tuple(primary_mapping)
    minimizer_mappings = tuple(
        tuple(mapping) for mapping in minimizer_mappings)
    if problem.cell_vector(primary_mapping) != candidate:
        raise ValueError("primary relabeling does not realize the candidate")
    if (
            minimizer_mappings !=
                tuple(sorted(set(minimizer_mappings))) or
            primary_mapping not in minimizer_mappings or
            any(problem.cell_vector(mapping) != candidate
                for mapping in minimizer_mappings)):
        raise ValueError("invalid complete-minimizer witness list")

    rank = problem.rank
    source_to_target = {
        source: target
        for target, source in enumerate(primary_mapping)
    }
    canonical_rows = []
    for left in range(rank):
        for right in range(rank):
            for target in range(rank):
                value = problem.coefficient(
                    primary_mapping[left],
                    primary_mapping[right],
                    primary_mapping[target])
                if value:
                    canonical_rows.append([
                        str(left + 1),
                        str(right + 1),
                        str(target + 1),
                        value,
                    ])
    canonical_dual = [
        str(source_to_target[
            problem.dual[primary_mapping[target]]] + 1)
        for target in range(rank)
    ]
    dual_pair_count = sum(
        index != problem.unit_index and
        problem.dual[index] != index
        for index in range(rank)
    ) // 2
    return {
        "schema": BASED_RING_KEY_SCHEMA,
        "canonicalization": RULESET,
        "rank": rank,
        "labels": [str(index) for index in range(1, rank + 1)],
        "unit": "1",
        "dual_pair_count": dual_pair_count,
        "dual": canonical_dual,
        "canonical_cell_vector": list(candidate),
        "automorphism_order": len(minimizer_mappings),
        "N": canonical_rows,
    }


def _dimacs_bytes(challenge):
    # DIMACS puts the clause count before the body.  The challenge generators
    # are deterministic and side-effect free, so one counting pass followed by
    # one byte-stream pass avoids retaining millions of clause tuples and text
    # lines alongside the final artifact.  No clause is omitted or rewritten.
    clause_count = sum(1 for _clause in challenge.clauses())
    stream = io.BytesIO()
    stream.write(
        ("p cnf %d %d\n" %
         (challenge.num_vars, clause_count)).encode("ascii"))
    for clause in challenge.clauses():
        stream.write(" ".join(
            str(literal) for literal in clause).encode("ascii"))
        stream.write(b" 0\n")
    return stream.getvalue(), clause_count


def _drup_bytes(proof_lines):
    lines = tuple(proof_lines)
    if (
            not lines or
            any(not isinstance(line, str) or not line for line in lines)):
        raise ValueError("DRUP proof line list is invalid")
    return ("\n".join(lines) + "\n").encode("ascii")


def _blob_binding(name, blob_format, raw, *, item_count, variable_count=None):
    binding = {
        "name": name,
        "format": blob_format,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "byte_count": len(raw),
        "item_count": item_count,
    }
    if variable_count is not None:
        binding["variable_count"] = variable_count
    return binding


def _source_mapping_labels(problem, mapping):
    return [problem.labels[source] for source in mapping]


def propose_certificate_bundle_untrusted(labels, unit, fusion_tensor):
    """Construct one portable certificate without granting replay authority.

    The SAT searches and proof producer are untrusted.  Callers that consume
    the returned payload must pass the complete certificate and all four blobs
    to :func:`validate_certificate_bundle` before using any scientific field.
    """
    problem = prepare_problem(labels, unit, fusion_tensor)
    result = solve_lexmin_compact_with_pysat(problem)
    candidate = result["candidate"]
    primary_mapping = result["target_to_source"]
    minimizers = enumerate_minimizers_compact_with_pysat(
        problem, candidate)
    payload = canonical_payload_from_solution(
        problem, candidate, primary_mapping, minimizers)

    lex_challenge = CompactStrictlySmallerChallenge(problem, candidate)
    minimizer_challenge = CompactMinimizerCompletenessChallenge(
        problem, candidate, minimizers)
    lex_proof = prove_challenge_with_pysat(lex_challenge)
    minimizer_proof = prove_minimizer_completeness_with_pysat(
        minimizer_challenge)

    lex_cnf, lex_clause_count = _dimacs_bytes(lex_challenge)
    minimizer_cnf, minimizer_clause_count = _dimacs_bytes(
        minimizer_challenge)
    lex_drup = _drup_bytes(lex_proof)
    minimizer_drup = _drup_bytes(minimizer_proof)
    blobs = {
        "lex-minimality.cnf": lex_cnf,
        "lex-minimality.drup": lex_drup,
        "minimizer-completeness.cnf": minimizer_cnf,
        "minimizer-completeness.drup": minimizer_drup,
    }
    source_presentation = {
        "labels": list(labels),
        "unit": unit,
        "N": [list(row) for row in fusion_tensor],
    }
    certificate = {
        "schema": CERTIFICATE_SCHEMA,
        "authority": CERTIFICATE_AUTHORITY,
        "canonicalizer": CERTIFICATE_CANONICALIZER,
        "digest_algorithm": CERTIFICATE_DIGEST_ALGORITHM,
        "canonicalization_ruleset": RULESET,
        "challenge_encoding": CHALLENGE_ENCODING,
        "source_presentation": source_presentation,
        "source_presentation_sha256": hashlib.sha256(
            CI.canonical_bytes(source_presentation)).hexdigest(),
        "canonical_payload": payload,
        "canonical_payload_sha256": hashlib.sha256(
            CI.canonical_bytes(payload)).hexdigest(),
        "primary_target_to_source_labels":
            _source_mapping_labels(problem, primary_mapping),
        "complete_minimizer_target_to_source_labels": [
            _source_mapping_labels(problem, mapping)
            for mapping in minimizers
        ],
        "statements": {
            "strictly_smaller_relabeling_does_not_exist": {
                "cnf": _blob_binding(
                    "lex-minimality.cnf",
                    "dimacs-cnf-text@v1",
                    lex_cnf,
                    item_count=lex_clause_count,
                    variable_count=lex_challenge.num_vars),
                "proof": _blob_binding(
                    "lex-minimality.drup",
                    "drup-text-rup-only@v1",
                    lex_drup,
                    item_count=len(lex_proof)),
            },
            "unlisted_minimizer_does_not_exist": {
                "cnf": _blob_binding(
                    "minimizer-completeness.cnf",
                    "dimacs-cnf-text@v1",
                    minimizer_cnf,
                    item_count=minimizer_clause_count,
                    variable_count=minimizer_challenge.num_vars),
                "proof": _blob_binding(
                    "minimizer-completeness.drup",
                    "drup-text-rup-only@v1",
                    minimizer_drup,
                    item_count=len(minimizer_proof)),
            },
        },
        "claim_boundaries": {
            "identity_semantics_changed": False,
            "sat_solver_return_is_authority": False,
            "product_authority": False,
            "resource_exhaustion_is_refutation": False,
        },
    }
    return certificate, blobs


def build_certificate_bundle(labels, unit, fusion_tensor):
    """Construct and internally replay one portable proposal certificate."""
    certificate, blobs = propose_certificate_bundle_untrusted(
        labels, unit, fusion_tensor)
    certificate = validate_certificate_bundle(certificate, blobs)
    return certificate, blobs


def prove_challenge_with_pysat(
        challenge, *, solver_name="glucose4"):
    """Return a DRUP proposal for an UNSAT challenge, failing on SAT."""
    try:
        from pysat.solvers import Solver
    except ImportError as exc:
        raise RuntimeError(
            "the proposal SAT dependency is not installed") from exc
    with Solver(name=solver_name, with_proof=True) as solver:
        for clause in challenge.clauses():
            solver.add_clause(clause)
        if solver.solve():
            raise ValueError(
                "candidate is not minimal; strictly smaller relabeling exists")
        proof = solver.get_proof()
    proof = list(proof or [])
    # Some wrapped solvers detect a unit-propagation contradiction while the
    # input is loaded and emit no explicit final line.  Appending the empty
    # clause asserts nothing on trust: the separated checker must still prove
    # that this addition is RUP from the complete bound CNF.
    if not proof or proof[-1].strip() != "0":
        proof.append("0")
    return tuple(proof)


def prove_minimizer_completeness_with_pysat(
        challenge, *, solver_name="glucose4"):
    """Return a DRUP proposal that the listed minimizers are exhaustive."""
    try:
        from pysat.solvers import Solver
    except ImportError as exc:
        raise RuntimeError(
            "the proposal SAT dependency is not installed") from exc
    with Solver(name=solver_name, with_proof=True) as solver:
        for clause in challenge.clauses():
            solver.add_clause(clause)
        if solver.solve():
            raise ValueError(
                "listed minimizers are incomplete; another mapping exists")
        proof = list(solver.get_proof() or [])
    if not proof or proof[-1].strip() != "0":
        proof.append("0")
    return tuple(proof)


def _assert_literal(assignment, literal):
    variable = abs(literal)
    value = literal > 0
    if variable in assignment:
        return assignment[variable] == value
    assignment[variable] = value
    return None


def _is_rup(formula, clause):
    """Check one reverse-unit-propagation addition exactly."""
    assignment = {}
    for literal in clause:
        consistent = _assert_literal(assignment, -literal)
        if consistent is False:
            return True
    while True:
        changed = False
        for existing in formula:
            satisfied = False
            unassigned = []
            for literal in existing:
                value = assignment.get(abs(literal))
                if value is None:
                    unassigned.append(literal)
                elif value == (literal > 0):
                    satisfied = True
                    break
            if satisfied:
                continue
            if not unassigned:
                return True
            if len(unassigned) == 1:
                consistent = _assert_literal(
                    assignment, unassigned[0])
                if consistent is False:
                    return True
                if consistent is None:
                    changed = True
        if not changed:
            return False


def _parse_drup_line(raw_line, variable_max):
    if not isinstance(raw_line, str):
        raise ValueError("DRUP proof lines must be text")
    tokens = raw_line.split()
    if not tokens:
        raise ValueError("empty DRUP proof line")
    deleting = tokens[0] == "d"
    if deleting:
        tokens = tokens[1:]
    try:
        integers = [int(token) for token in tokens]
    except ValueError as exc:
        raise ValueError("non-integer DRUP token") from exc
    if not integers or integers[-1] != 0 or 0 in integers[:-1]:
        raise ValueError("malformed zero-terminated DRUP clause")
    clause = tuple(integers[:-1])
    literal_set = set(clause)
    if len(literal_set) != len(clause):
        raise ValueError("DRUP clause contains a duplicate literal")
    if any(-literal in literal_set for literal in clause):
        raise ValueError("DRUP clause is tautological")
    if any(abs(literal) > variable_max for literal in clause):
        raise ValueError(
            "DRUP clause uses a variable outside the bound challenge")
    return deleting, clause


def check_drup_naive(challenge, proof_lines):
    """Replay a DRUP trace without a solver.

    Deletion lines are deliberately ignored.  Every retained clause is either
    an original clause or an already checked RUP consequence, so it remains a
    logical consequence of the original formula even after the producer drops
    it from its active set.  This simple checker is intended for differential
    tests, not as the eventual scalable or released checker.
    """
    proof_lines = tuple(proof_lines)
    if not proof_lines:
        raise ValueError("DRUP trace is empty")
    final_deleting, final_clause = _parse_drup_line(
        proof_lines[-1], challenge.num_vars)
    if final_deleting or final_clause:
        raise ValueError("DRUP trace does not end with the empty clause")
    formula = list(challenge.clauses())
    saw_empty = False
    for line_number, raw_line in enumerate(proof_lines, start=1):
        deleting, clause = _parse_drup_line(
            raw_line, challenge.num_vars)
        if deleting:
            continue
        if not _is_rup(formula, clause):
            raise ValueError(
                "DRUP addition is not RUP at line %d" % line_number)
        formula.append(clause)
        if not clause:
            saw_empty = True
    if not saw_empty:
        raise ValueError("DRUP trace does not derive the empty clause")
    return True


class _WatchedRUPDatabase:
    """Exact two-watched-literal propagation for repeated RUP queries."""

    def __init__(self, clauses, variable_count):
        if not _is_int(variable_count) or variable_count < 0:
            raise ValueError("watched RUP variable count is invalid")
        self.clauses = []
        self.watch_positions = []
        self.watched_by_literal = defaultdict(list)
        self.unit_literals = []
        self.contains_empty_clause = False
        # RUP queries start from a fresh assignment but share one clause
        # database.  Epoch-stamped dense arrays avoid millions of hash-table
        # lookups without changing propagation or retaining assumptions from
        # a prior query.  This uses space proportional only to the declared
        # CNF variable universe.
        self.variable_count = variable_count
        self.assignment_stamps = [0] * (variable_count + 1)
        self.assignment_values = bytearray(variable_count + 1)
        self.assignment_epoch = 0
        for clause in clauses:
            clause = tuple(clause)
            if any(abs(literal) > variable_count for literal in clause):
                raise ValueError(
                    "initial CNF uses a variable outside its declaration")
            self.add_clause(clause)

    def add_clause(self, clause):
        clause = tuple(clause)
        clause_id = len(self.clauses)
        self.clauses.append(clause)
        if not clause:
            self.watch_positions.append(None)
            self.contains_empty_clause = True
        elif len(clause) == 1:
            self.watch_positions.append((0, 0))
            self.unit_literals.append(clause[0])
        else:
            self.watch_positions.append((0, 1))
            self.watched_by_literal[clause[0]].append(clause_id)
            self.watched_by_literal[clause[1]].append(clause_id)

    def is_rup(self, clause, *, _progress=None):
        if self.contains_empty_clause:
            return True
        self.assignment_epoch += 1
        epoch = self.assignment_epoch
        stamps = self.assignment_stamps
        values = self.assignment_values
        queue = deque()
        queue_pops = 0
        watch_visits = 0
        next_progress_watch_visit = _PROGRESS_OPERATION_CHUNK

        def report_progress():
            if _progress is None:
                return
            try:
                _progress(
                    queue_pops=queue_pops,
                    watch_visits=watch_visits,
                    queue_remaining=len(queue),
                )
            except Exception:
                return

        for literal in self.unit_literals:
            variable = abs(literal)
            value = literal > 0
            if stamps[variable] == epoch:
                if values[variable] != value:
                    return True
            else:
                stamps[variable] = epoch
                values[variable] = value
                queue.append(literal)
        for literal in clause:
            literal = -literal
            variable = abs(literal)
            value = literal > 0
            if stamps[variable] == epoch:
                if values[variable] != value:
                    return True
            else:
                stamps[variable] = epoch
                values[variable] = value
                queue.append(literal)

        while queue:
            false_literal = -queue.popleft()
            queue_pops += 1
            watching = self.watched_by_literal[false_literal]
            scheduled_watch_visits = len(watching)
            cursor = 0
            while cursor < len(watching):
                clause_id = watching[cursor]
                existing = self.clauses[clause_id]
                left_position, right_position = (
                    self.watch_positions[clause_id])
                if existing[left_position] == false_literal:
                    false_position = left_position
                    other_position = right_position
                    false_is_left = True
                elif existing[right_position] == false_literal:
                    false_position = right_position
                    other_position = left_position
                    false_is_left = False
                else:
                    raise AssertionError("stale watched-literal index")
                other_literal = existing[other_position]
                other_variable = abs(other_literal)
                if (
                        stamps[other_variable] == epoch and
                        values[other_variable] == (other_literal > 0)):
                    cursor += 1
                    continue

                replacement = None
                for position, literal in enumerate(existing):
                    if position in (false_position, other_position):
                        continue
                    variable = abs(literal)
                    if not (
                            stamps[variable] == epoch and
                            values[variable] != (literal > 0)):
                        replacement = position
                        break
                if replacement is not None:
                    replacement_literal = existing[replacement]
                    if false_is_left:
                        self.watch_positions[clause_id] = (
                            replacement, other_position)
                    else:
                        self.watch_positions[clause_id] = (
                            other_position, replacement)
                    watching[cursor] = watching[-1]
                    watching.pop()
                    self.watched_by_literal[
                        replacement_literal].append(clause_id)
                    continue

                if stamps[other_variable] == epoch:
                    if values[other_variable] != (other_literal > 0):
                        return True
                else:
                    stamps[other_variable] = epoch
                    values[other_variable] = other_literal > 0
                    queue.append(other_literal)
                cursor += 1
            # Each watcher present at entry is processed exactly once: a
            # replacement removes one item, while every retained watcher
            # advances the cursor.  Aggregate once per queue pop so progress
            # accounting does not burden the critical inner clause scan.
            watch_visits += scheduled_watch_visits
            if watch_visits >= next_progress_watch_visit:
                report_progress()
                next_progress_watch_visit = (
                    watch_visits + _PROGRESS_OPERATION_CHUNK)
        return False


def check_drup(challenge, proof_lines):
    """Replay DRUP using exact watched-literal RUP propagation.

    This has identical acceptance semantics to :func:`check_drup_naive`; only
    unit-propagation indexing differs.  The two implementations are exercised
    differentially on every proposal fixture.
    """
    proof_lines = tuple(proof_lines)
    if not proof_lines:
        raise ValueError("DRUP trace is empty")
    final_deleting, final_clause = _parse_drup_line(
        proof_lines[-1], challenge.num_vars)
    if final_deleting or final_clause:
        raise ValueError("DRUP trace does not end with the empty clause")
    progress = _WatchedDRUPProgress(
        type(challenge).__name__, len(proof_lines))
    progress.started()
    database = _WatchedRUPDatabase(
        challenge.clauses(), challenge.num_vars)
    progress.observe(
        line_number=1,
        proof_lines_completed=0,
        database_clauses=len(database.clauses),
        force=True,
    )
    current_line_number = 1

    def observe_query(**counters):
        progress.observe(
            line_number=current_line_number,
            proof_lines_completed=current_line_number - 1,
            database_clauses=len(database.clauses),
            **counters,
        )

    saw_empty = False
    for line_number, raw_line in enumerate(proof_lines, start=1):
        current_line_number = line_number
        deleting, clause = _parse_drup_line(
            raw_line, challenge.num_vars)
        if deleting:
            continue
        if not database.is_rup(clause, _progress=observe_query):
            raise ValueError(
                "DRUP addition is not RUP at line %d" % line_number)
        database.add_clause(clause)
        if not clause:
            saw_empty = True
        if line_number % 256 == 0:
            progress.observe(
                line_number=line_number,
                proof_lines_completed=line_number,
                database_clauses=len(database.clauses),
            )
    if not saw_empty:
        raise ValueError("DRUP trace does not derive the empty clause")
    progress.returned(len(database.clauses))
    return True


def _proof_lines_from_blob(raw):
    if not isinstance(raw, bytes) or not raw or not raw.endswith(b"\n"):
        raise ValueError("DRUP blob must be nonempty newline-terminated bytes")
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError as exc:
        raise ValueError("DRUP blob is not ASCII text") from exc
    lines = tuple(text[:-1].split("\n"))
    if any(not line for line in lines):
        raise ValueError("DRUP blob contains an empty physical line")
    return lines


def _validate_certificate_bundle_kernel(
        certificate, blobs, proof_checker_plan):
    """Rebuild one proposal certificate under an explicit proof-check plan.

    The plan is private execution policy, not certificate input.  Both public
    wrappers below share every envelope, witness, CNF, and blob check in this
    kernel; they differ only in whether the retained development oracle also
    replays each DRUP proposition.
    """
    if (
            not isinstance(proof_checker_plan, tuple) or
            not proof_checker_plan or
            any(
                not isinstance(entry, tuple) or len(entry) != 2 or
                not isinstance(entry[0], str) or not entry[0] or
                not callable(entry[1])
                for entry in proof_checker_plan
            ) or
            len({entry[0] for entry in proof_checker_plan}) !=
                len(proof_checker_plan)):
        raise TypeError("canonicalization proof-check plan is invalid")
    try:
        certificate = CI.loads_exact_json(CI.canonical_json(certificate))
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "canonicalization certificate is not an exact JSON value") from exc
    required = {
        "schema", "authority", "canonicalizer", "digest_algorithm",
        "canonicalization_ruleset", "challenge_encoding",
        "source_presentation", "source_presentation_sha256",
        "canonical_payload", "canonical_payload_sha256",
        "primary_target_to_source_labels",
        "complete_minimizer_target_to_source_labels",
        "statements", "claim_boundaries",
    }
    if (
            not isinstance(certificate, dict) or
            set(certificate) != required or
            certificate.get("schema") != CERTIFICATE_SCHEMA or
            certificate.get("authority") != CERTIFICATE_AUTHORITY or
            certificate.get("canonicalizer") !=
                CERTIFICATE_CANONICALIZER or
            certificate.get("digest_algorithm") !=
                CERTIFICATE_DIGEST_ALGORITHM or
            certificate.get("canonicalization_ruleset") != RULESET or
            certificate.get("challenge_encoding") != CHALLENGE_ENCODING or
            certificate.get("claim_boundaries") != {
                "identity_semantics_changed": False,
                "sat_solver_return_is_authority": False,
                "product_authority": False,
                "resource_exhaustion_is_refutation": False,
            }):
        raise ValueError("invalid canonicalization certificate envelope")
    source = certificate["source_presentation"]
    if (
            not isinstance(source, dict) or
            set(source) != {"labels", "unit", "N"} or
            hashlib.sha256(CI.canonical_bytes(source)).hexdigest() !=
                certificate["source_presentation_sha256"]):
        raise ValueError("canonicalization source presentation is unbound")
    problem = prepare_problem(
        source["labels"], source["unit"], source["N"])
    source_index = {
        label: index for index, label in enumerate(problem.labels)
    }

    def decode_mapping(labels_mapping):
        if (
                not isinstance(labels_mapping, list) or
                len(labels_mapping) != problem.rank or
                any(not isinstance(label, str) or label not in source_index
                    for label in labels_mapping)):
            raise ValueError("invalid target-to-source label witness")
        mapping = tuple(source_index[label] for label in labels_mapping)
        if not problem.is_admissible(mapping):
            raise ValueError("target-to-source label witness is inadmissible")
        return mapping

    primary_mapping = decode_mapping(
        certificate["primary_target_to_source_labels"])
    listed = certificate[
        "complete_minimizer_target_to_source_labels"]
    if not isinstance(listed, list):
        raise ValueError("complete minimizer witness list is not an array")
    minimizers = tuple(decode_mapping(mapping) for mapping in listed)
    if minimizers != tuple(sorted(set(minimizers))):
        raise ValueError("complete minimizer witness list is not canonical")

    payload = certificate["canonical_payload"]
    if (
            not isinstance(payload, dict) or
            hashlib.sha256(CI.canonical_bytes(payload)).hexdigest() !=
                certificate["canonical_payload_sha256"]):
        raise ValueError("canonical payload is unbound")
    candidate = payload.get("canonical_cell_vector")
    expected_payload = canonical_payload_from_solution(
        problem, candidate, primary_mapping, minimizers)
    if CI.canonical_bytes(payload) != CI.canonical_bytes(expected_payload):
        raise ValueError("canonical payload differs from its exact witnesses")

    lex_challenge = CompactStrictlySmallerChallenge(
        problem, tuple(candidate))
    minimizer_challenge = CompactMinimizerCompletenessChallenge(
        problem, tuple(candidate), minimizers)
    expected_blobs = {}
    lex_cnf, lex_clause_count = _dimacs_bytes(lex_challenge)
    minimizer_cnf, minimizer_clause_count = _dimacs_bytes(
        minimizer_challenge)
    expected_blobs["lex-minimality.cnf"] = lex_cnf
    expected_blobs["minimizer-completeness.cnf"] = minimizer_cnf
    if (
            not isinstance(blobs, dict) or
            set(blobs) != {
                "lex-minimality.cnf", "lex-minimality.drup",
                "minimizer-completeness.cnf",
                "minimizer-completeness.drup",
            } or
            any(not isinstance(raw, bytes) for raw in blobs.values())):
        raise ValueError("canonicalization certificate blobs are incomplete")
    if (
            blobs["lex-minimality.cnf"] != lex_cnf or
            blobs["minimizer-completeness.cnf"] != minimizer_cnf):
        raise ValueError("certificate CNF bytes do not match exact reconstruction")

    lex_proof = _proof_lines_from_blob(blobs["lex-minimality.drup"])
    minimizer_proof = _proof_lines_from_blob(
        blobs["minimizer-completeness.drup"])

    statements = certificate["statements"]
    if (
            not isinstance(statements, dict) or
            set(statements) != {
                "strictly_smaller_relabeling_does_not_exist",
                "unlisted_minimizer_does_not_exist",
            }):
        raise ValueError("canonicalization statements are incomplete")
    expected_statements = {
        "strictly_smaller_relabeling_does_not_exist": {
            "cnf": _blob_binding(
                "lex-minimality.cnf", "dimacs-cnf-text@v1", lex_cnf,
                item_count=lex_clause_count,
                variable_count=lex_challenge.num_vars),
            "proof": _blob_binding(
                "lex-minimality.drup", "drup-text-rup-only@v1",
                blobs["lex-minimality.drup"],
                item_count=len(lex_proof)),
        },
        "unlisted_minimizer_does_not_exist": {
            "cnf": _blob_binding(
                "minimizer-completeness.cnf", "dimacs-cnf-text@v1",
                minimizer_cnf,
                item_count=minimizer_clause_count,
                variable_count=minimizer_challenge.num_vars),
            "proof": _blob_binding(
                "minimizer-completeness.drup", "drup-text-rup-only@v1",
                blobs["minimizer-completeness.drup"],
                item_count=len(minimizer_proof)),
        },
    }
    if CI.canonical_bytes(statements) != CI.canonical_bytes(
            expected_statements):
        raise ValueError("canonicalization statement/blob binding is stale")
    replay_trace = []
    for proof_role, challenge, proof_lines in (
            ("lex_minimality", lex_challenge, lex_proof),
            ("minimizer_completeness",
             minimizer_challenge, minimizer_proof)):
        for checker_role, checker in proof_checker_plan:
            checker(challenge, proof_lines)
            replay_trace.append((checker_role, proof_role))
    return certificate, tuple(replay_trace)


_COMPATIBILITY_VALIDATION_KERNEL = _validate_certificate_bundle_kernel
_COMPATIBILITY_NAIVE_CHECKER = check_drup_naive
_COMPATIBILITY_WATCHED_CHECKER = check_drup
_COMPATIBILITY_PROOF_CHECKER_PLAN = (
    ("naive", _COMPATIBILITY_NAIVE_CHECKER),
    ("watched", _COMPATIBILITY_WATCHED_CHECKER),
)
_WATCHED_ONLY_VALIDATION_KERNEL = _validate_certificate_bundle_kernel
_WATCHED_ONLY_CHECKER = check_drup
_WATCHED_ONLY_PROOF_CHECKER_PLAN = (("watched", _WATCHED_ONLY_CHECKER),)


def _bind_compatibility_validator(
        frozen_kernel, frozen_naive, frozen_watched, frozen_plan):
    """Close the current four-check route over immutable expected objects."""
    expected_trace = (
        ("naive", "lex_minimality"),
        ("watched", "lex_minimality"),
        ("naive", "minimizer_completeness"),
        ("watched", "minimizer_completeness"),
    )

    def validate_certificate_bundle(certificate, blobs):
        """Replay with the retained naive/watched development differential."""
        live_plan = _COMPATIBILITY_PROOF_CHECKER_PLAN
        if (
                _validate_certificate_bundle_kernel is not frozen_kernel or
                _COMPATIBILITY_VALIDATION_KERNEL is not frozen_kernel or
                check_drup_naive is not frozen_naive or
                _COMPATIBILITY_NAIVE_CHECKER is not frozen_naive or
                check_drup is not frozen_watched or
                _COMPATIBILITY_WATCHED_CHECKER is not frozen_watched or
                live_plan is not frozen_plan or
                len(live_plan) != 2 or
                live_plan[0] != ("naive", frozen_naive) or
                live_plan[1] != ("watched", frozen_watched)):
            raise RuntimeError(
                "compatibility canonicalization validation binding changed")
        validated, replay_trace = frozen_kernel(
            certificate, blobs, frozen_plan)
        if replay_trace != expected_trace:
            raise RuntimeError(
                "compatibility canonicalization replay topology changed")
        return validated

    return validate_certificate_bundle


def _bind_watched_only_validator(
        frozen_kernel, frozen_watched, frozen_plan):
    """Close the watched-only candidate over immutable expected objects."""
    expected_trace = (
        ("watched", "lex_minimality"),
        ("watched", "minimizer_completeness"),
    )

    def validate_certificate_bundle_watched_only_candidate(certificate, blobs):
        """Replay both exact propositions once with the watched RUP checker.

        This hard-bound qualification candidate is not an activated production
        route.  It grants exactly the proposal-only authority already encoded
        by the certificate and no identity, equivalence, reproduction, or
        product authority.
        """
        live_plan = _WATCHED_ONLY_PROOF_CHECKER_PLAN
        if (
                _validate_certificate_bundle_kernel is not frozen_kernel or
                _WATCHED_ONLY_VALIDATION_KERNEL is not frozen_kernel or
                check_drup is not frozen_watched or
                _WATCHED_ONLY_CHECKER is not frozen_watched or
                live_plan is not frozen_plan or
                len(live_plan) != 1 or
                live_plan[0] != ("watched", frozen_watched)):
            raise RuntimeError(
                "watched-only canonicalization validation binding changed")
        validated, replay_trace = frozen_kernel(
            certificate, blobs, frozen_plan)
        if replay_trace != expected_trace:
            raise RuntimeError(
                "watched-only canonicalization replay topology changed")
        return validated

    return validate_certificate_bundle_watched_only_candidate


validate_certificate_bundle_compatibility = _bind_compatibility_validator(
    _COMPATIBILITY_VALIDATION_KERNEL,
    _COMPATIBILITY_NAIVE_CHECKER,
    _COMPATIBILITY_WATCHED_CHECKER,
    _COMPATIBILITY_PROOF_CHECKER_PLAN,
)
validate_certificate_bundle_watched_only_candidate = (
    _bind_watched_only_validator(
        _WATCHED_ONLY_VALIDATION_KERNEL,
        _WATCHED_ONLY_CHECKER,
        _WATCHED_ONLY_PROOF_CHECKER_PLAN,
    ))


# The production switch is rebound to the completed, publicly reopened
# 115-ring G2 observation after verdict-inert progress was added inside the
# watched propagation loop.  These identifiers document the exact reviewed
# evidence for the checker bytes; they grant no category, equivalence,
# reproduction, admission, release, writer, or product authority.
WATCHED_ONLY_PRODUCTION_SWITCH_EVIDENCE = (
    ("campaign_commit",
     "756b8fc31c5dd0782e4d106c786cf7b18a249c82"),
    ("released_ring_count", 115),
    ("compatibility_proof_check_count", 460),
    ("watched_proof_check_count", 230),
    ("independent_julia_replay_count", 115),
    ("result_id",
     "based-ring-watched-julia-g2-result-sha256-"
     "5b61837aa6b2a8e3481cd3685f93450a66c94b6566bcc1a04f1e1673696dcf57"),
    ("complete_id",
     "based-ring-watched-julia-g2-complete-sha256-"
     "151cf5cc94a2666c1595aabeab76025e69b9525e3b4463a08edb83a910edbab1"),
)


def _bind_watched_only_production_validator(
        frozen_validator, frozen_switch_evidence):
    """Activate the qualified watched-only replay at the public route."""

    def validate_certificate_bundle(certificate, blobs):
        """Replay both exact propositions once with the watched RUP checker."""
        if WATCHED_ONLY_PRODUCTION_SWITCH_EVIDENCE is not \
                frozen_switch_evidence:
            raise RuntimeError(
                "watched-only production qualification binding changed")
        return frozen_validator(certificate, blobs)

    return validate_certificate_bundle


validate_certificate_bundle = _bind_watched_only_production_validator(
    validate_certificate_bundle_watched_only_candidate,
    WATCHED_ONLY_PRODUCTION_SWITCH_EVIDENCE,
)
