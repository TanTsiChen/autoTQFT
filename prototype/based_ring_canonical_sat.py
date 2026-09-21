"""Proposal-only SAT acceleration for exact based-ring canonicalization.

The identity rule remains unit-duality-layout-lexmin@v1. This owner
constructs the complete shared-bit relabeling problem, proposes its minimum
and all minimizing maps, and directly checks their exact payload. It imposes
no rank, time, memory or search cutoff and grants no identity authority.

The absence of a smaller map and of an unlisted minimizer are separate finite
UNSAT propositions. Their maintained evidence path is
:mod:`based_ring_canonical_lrat`, with independent Python/Julia reconstruction
and replay. A solver return alone is never a proof.
"""

from dataclasses import dataclass, field
import itertools
from types import MappingProxyType


RULESET = "unit-duality-layout-lexmin@v1"
BASED_RING_KEY_SCHEMA = "based-ring-canonical-key@v1"
CHALLENGE_SCHEMA = "based-ring-lex-smaller-cnf@proposal-v1"
CHALLENGE_ENCODING = "shared-relabeling-bit-circuit@proposal-v1"


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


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
