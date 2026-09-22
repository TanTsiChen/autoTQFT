"""Proposal-v2 LRAT evidence for exact based-ring canonicalization.

The mathematical identity remains ``unit-duality-layout-lexmin@v1`` and the
two finite UNSAT propositions remain those in :mod:`based_ring_canonical_sat`.
This module changes only the evidence representation: a proof producer reads
the exact DIMACS file and emits standard ASCII LRAT, while the checker below
replays the explicit RUP antecedent chain without calling a SAT solver.

Neither a solver return code, a proof-producer identity, a reference checker,
nor resource exhaustion has scientific authority here.  A proposal-v2 bundle
still has no product authority.  Product integration additionally requires an
independent Julia reconstruction/replay and the separately audited level-3
admission route recorded by the certificate contract.
"""

from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import io
import os
import subprocess

import based_ring_canonical_sat as SAT
from autotqft.evidence import exact_json as CI


CERTIFICATE_SCHEMA = "based-ring-canonicalization-certificate@proposal-v2"
CERTIFICATE_AUTHORITY = "proposal_only_no_identity_or_product_authority"
CERTIFICATE_CANONICALIZER = "autotqft-exact-json@v1"
CERTIFICATE_DIGEST_ALGORITHM = "sha256"
PROOF_EVIDENCE_PROFILE = (
    "standard-lrat-rup-independent-replay@proposal-v1")
PROOF_FORMAT = "lrat-ascii-rup-only@v1"
CNF_FORMAT = "dimacs-cnf-text@v1"
ASSURANCE_PROFILE = "independent-python-julia-lrat-replay@proposal-v1"

# LRAT syntax and ordered RUP-chain semantics.
# scientific-ref: CruzFilipe_Heule_Hunt_Kaufmann_SchneiderKamp_LRAT@arxiv_1612_02353v1
# Native LRAT production and the independent reference checker used during
# development are source-pinned outside this scientific certificate.
# scientific-ref: Pollitt_Fleury_Biere_CaDiCaL_LRAT@doi_10.4230_LIPIcs_SAT_2023_21


class EvidenceUnresolved(RuntimeError):
    """Operational evidence production failed without a scientific verdict."""


class LratEvidenceRejected(ValueError):
    """A completed LRAT evidence check rejected the supplied evidence."""


@dataclass(frozen=True)
class LratReplayResult:
    """Content binding and exact replay counts for one logical LRAT stream."""

    sha256: str
    byte_count: int
    line_count: int
    addition_count: int
    deletion_line_count: int
    deleted_clause_count: int
    final_clause_id: int


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _strict_positive_decimal(token, what):
    if not token or any(character < "0" or character > "9"
                        for character in token):
        raise LratEvidenceRejected("%s is not an unsigned decimal integer" % what)
    if len(token) > 1 and token[0] == "0":
        raise LratEvidenceRejected("%s has a noncanonical leading zero" % what)
    value = int(token)
    if value <= 0:
        raise LratEvidenceRejected("%s must be positive" % what)
    return value


def _strict_signed_literal(token, variable_count):
    negative = token.startswith("-")
    digits = token[1:] if negative else token
    variable = _strict_positive_decimal(digits, "LRAT variable index")
    if variable > variable_count:
        raise LratEvidenceRejected(
            "LRAT literal uses a variable outside the bound challenge")
    return -variable if negative else variable


def _parse_lrat_line(raw_line, variable_count):
    """Parse the admitted ASCII LRAT RUP-only subset exactly."""
    try:
        line = raw_line.decode("ascii")
    except UnicodeDecodeError as exc:
        raise LratEvidenceRejected("LRAT proof is not ASCII text") from exc
    if not line or "\r" in line or "\x00" in line:
        raise LratEvidenceRejected("LRAT physical line is empty or noncanonical")
    tokens = line.split()
    if not tokens:
        raise LratEvidenceRejected("LRAT physical line is empty")
    marker = _strict_positive_decimal(tokens[0], "LRAT line identifier")
    if len(tokens) >= 2 and tokens[1] == "d":
        body = tokens[2:]
        if not body or body[-1] != "0" or "0" in body[:-1]:
            raise LratEvidenceRejected("malformed zero-terminated LRAT deletion line")
        deleted = tuple(
            _strict_positive_decimal(token, "deleted clause identifier")
            for token in body[:-1])
        if not deleted or len(set(deleted)) != len(deleted):
            raise LratEvidenceRejected(
                "LRAT deletion line is empty or contains a duplicate")
        return "delete", marker, deleted, ()

    zero_positions = [
        index for index, token in enumerate(tokens[1:], start=1)
        if token == "0"
    ]
    if len(zero_positions) != 2 or zero_positions[-1] != len(tokens) - 1:
        raise LratEvidenceRejected("malformed two-field LRAT addition line")
    clause_end, hint_end = zero_positions
    clause = tuple(
        _strict_signed_literal(token, variable_count)
        for token in tokens[1:clause_end])
    literal_set = set(clause)
    if len(literal_set) != len(clause):
        raise LratEvidenceRejected("LRAT addition contains a duplicate literal")
    if any(-literal in literal_set for literal in clause):
        raise LratEvidenceRejected("LRAT addition is tautological")
    hint_tokens = tokens[clause_end + 1:hint_end]
    if not hint_tokens:
        raise LratEvidenceRejected("LRAT RUP addition has no antecedent chain")
    if any(token.startswith("-") for token in hint_tokens):
        raise LratEvidenceRejected(
            "negative RAT antecedents are outside the RUP-only profile")
    antecedents = tuple(
        _strict_positive_decimal(token, "LRAT antecedent identifier")
        for token in hint_tokens)
    return "add", marker, clause, antecedents


@contextmanager
def _open_binary_source(source):
    if isinstance(source, bytes):
        yield io.BytesIO(source)
        return
    if isinstance(source, (str, os.PathLike)):
        with open(source, "rb") as handle:
            yield handle
        return
    if not hasattr(source, "read"):
        raise TypeError("LRAT source must be bytes, a path, or a binary stream")
    yield source


class _LratRupDatabase:
    """Clause-ID database and epoch assignment state for ordered LRAT RUP."""

    _UNKNOWN = 0
    _ACTIVE = 1
    _DELETED = 2
    _TAUTOLOGY = object()

    def __init__(self, challenge):
        if not _is_int(challenge.num_vars) or challenge.num_vars < 0:
            raise LratEvidenceRejected("challenge variable count is invalid")
        self.variable_count = challenge.num_vars
        self.clauses = [None]
        self.status = bytearray([self._UNKNOWN])
        for clause_id, raw_clause in enumerate(challenge.clauses(), start=1):
            clause = tuple(raw_clause)
            if any(
                    not _is_int(literal) or literal == 0 or
                    abs(literal) > self.variable_count
                    for literal in clause):
                raise LratEvidenceRejected("bound challenge contains an invalid literal")
            # DIMACS permits duplicate and tautological input clauses.  They
            # retain their original clause IDs, but duplicate literals are
            # semantically collapsed for propagation and a tautology can
            # never be a unit/conflicting LRAT antecedent.
            normalized = SAT._normalize_clause(clause)
            self.clauses.append(
                self._TAUTOLOGY if normalized is None else normalized)
            self.status.append(self._ACTIVE)
        self.original_clause_count = len(self.clauses) - 1
        self.last_line_id = self.original_clause_count
        self.assignment_stamps = [0] * (self.variable_count + 1)
        self.assignment_values = bytearray(self.variable_count + 1)
        self.assignment_epoch = 0
        self.saw_empty = False
        self.final_clause_id = 0

    def _ensure_id(self, clause_id):
        missing = clause_id + 1 - len(self.clauses)
        if missing > 0:
            self.clauses.extend([None] * missing)
            self.status.extend([self._UNKNOWN] * missing)

    def _literal_value(self, literal):
        variable = abs(literal)
        if self.assignment_stamps[variable] != self.assignment_epoch:
            return None
        value = bool(self.assignment_values[variable])
        return value == (literal > 0)

    def _assign(self, literal):
        variable = abs(literal)
        value = literal > 0
        if self.assignment_stamps[variable] == self.assignment_epoch:
            return bool(self.assignment_values[variable]) == value
        self.assignment_stamps[variable] = self.assignment_epoch
        self.assignment_values[variable] = value
        return None

    def delete(self, marker, deleted):
        if self.saw_empty:
            raise LratEvidenceRejected("LRAT contains a record after the empty clause")
        if marker < self.last_line_id:
            raise LratEvidenceRejected("LRAT deletion identifier moved backwards")
        for clause_id in deleted:
            if clause_id > marker:
                raise LratEvidenceRejected(
                    "LRAT deletion names a clause above its line identifier")
            if (
                    clause_id >= len(self.status) or
                    self.status[clause_id] != self._ACTIVE):
                raise LratEvidenceRejected(
                    "LRAT deletion names a missing or already deleted clause")
        for clause_id in deleted:
            self.status[clause_id] = self._DELETED
            self.clauses[clause_id] = None
        self.last_line_id = marker

    def add(self, clause_id, clause, antecedents):
        if clause_id <= self.last_line_id:
            raise LratEvidenceRejected("LRAT addition identifier did not increase")
        if self.saw_empty:
            raise LratEvidenceRejected("LRAT contains a record after the empty clause")
        self._ensure_id(clause_id)
        if self.status[clause_id] != self._UNKNOWN:
            raise LratEvidenceRejected("LRAT addition reuses a clause identifier")

        self.assignment_epoch += 1
        if self.assignment_epoch == 0:
            raise AssertionError("assignment epoch wrapped unexpectedly")
        for literal in clause:
            consistent = self._assign(-literal)
            if consistent is False:
                raise LratEvidenceRejected(
                    "LRAT clause negation is internally contradictory")

        conflict_index = None
        for index, antecedent_id in enumerate(antecedents):
            if antecedent_id >= clause_id:
                raise LratEvidenceRejected(
                    "LRAT antecedent does not precede the derived clause")
            if (
                    antecedent_id >= len(self.status) or
                    self.status[antecedent_id] != self._ACTIVE):
                raise LratEvidenceRejected(
                    "LRAT antecedent is missing or has been deleted")
            antecedent = self.clauses[antecedent_id]
            if antecedent is None:
                raise AssertionError("active LRAT clause lacks content")
            if antecedent is self._TAUTOLOGY:
                raise LratEvidenceRejected("LRAT antecedent names a tautological clause")

            unit = None
            satisfied = False
            for literal in antecedent:
                value = self._literal_value(literal)
                if value is False:
                    continue
                if value is True:
                    satisfied = True
                    break
                if unit is not None:
                    raise LratEvidenceRejected(
                        "LRAT antecedent is not unit under the ordered chain")
                unit = literal
            if satisfied:
                raise LratEvidenceRejected(
                    "LRAT antecedent is already satisfied under the "
                    "ordered chain")
            if unit is None:
                conflict_index = index
                break
            consistent = self._assign(unit)
            if consistent is not None:
                raise AssertionError("fresh LRAT unit was already assigned")

        if conflict_index is None:
            raise LratEvidenceRejected("LRAT RUP antecedents do not derive a conflict")
        if conflict_index != len(antecedents) - 1:
            raise LratEvidenceRejected(
                "LRAT RUP chain contains records after its conflict")

        self.clauses[clause_id] = clause
        self.status[clause_id] = self._ACTIVE
        self.last_line_id = clause_id
        if not clause:
            self.saw_empty = True
            self.final_clause_id = clause_id


def check_lrat_rup(challenge, proof_source):
    """Stream and replay one complete ASCII LRAT RUP-only refutation."""
    database = _LratRupDatabase(challenge)
    digest = hashlib.sha256()
    byte_count = 0
    line_count = 0
    addition_count = 0
    deletion_line_count = 0
    deleted_clause_count = 0
    with _open_binary_source(proof_source) as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            if not isinstance(raw_line, bytes):
                raise TypeError("LRAT binary stream yielded non-byte content")
            digest.update(raw_line)
            byte_count += len(raw_line)
            line_count += 1
            if not raw_line.endswith(b"\n"):
                raise LratEvidenceRejected(
                    "LRAT line %d is not LF-terminated" % line_number)
            physical = raw_line[:-1]
            if not physical:
                raise LratEvidenceRejected(
                    "LRAT line %d is an empty physical line" % line_number)
            record, marker, first, second = _parse_lrat_line(
                physical, challenge.num_vars)
            if record == "delete":
                database.delete(marker, first)
                deletion_line_count += 1
                deleted_clause_count += len(first)
            else:
                database.add(marker, first, second)
                addition_count += 1
    if not line_count:
        raise LratEvidenceRejected("LRAT proof is empty")
    if not database.saw_empty:
        raise LratEvidenceRejected("LRAT proof does not derive the empty clause")
    return LratReplayResult(
        sha256=digest.hexdigest(),
        byte_count=byte_count,
        line_count=line_count,
        addition_count=addition_count,
        deletion_line_count=deletion_line_count,
        deleted_clause_count=deleted_clause_count,
        final_clause_id=database.final_clause_id,
    )


def _dimacs_chunks(challenge):
    clause_count = sum(1 for _clause in challenge.clauses())
    yield (
        "p cnf %d %d\n" % (challenge.num_vars, clause_count)
    ).encode("ascii")
    for clause in challenge.clauses():
        yield (" ".join(str(literal) for literal in clause) + " 0\n").encode(
            "ascii")


def _dimacs_content_binding(name, challenge):
    digest = hashlib.sha256()
    byte_count = 0
    line_count = 0
    for chunk in _dimacs_chunks(challenge):
        digest.update(chunk)
        byte_count += len(chunk)
        line_count += 1
    return {
        "name": name,
        "format": CNF_FORMAT,
        "sha256": digest.hexdigest(),
        "byte_count": byte_count,
        "item_count": line_count - 1,
        "variable_count": challenge.num_vars,
    }


def write_dimacs_file(challenge, path):
    """Write the exact deterministic challenge without materializing it."""
    path = os.fspath(path)
    if os.path.exists(path):
        raise FileExistsError("refusing to overwrite DIMACS artifact")
    digest = hashlib.sha256()
    byte_count = 0
    line_count = 0
    with open(path, "xb") as handle:
        for chunk in _dimacs_chunks(challenge):
            handle.write(chunk)
            digest.update(chunk)
            byte_count += len(chunk)
            line_count += 1
    return {
        "name": os.path.basename(path),
        "format": CNF_FORMAT,
        "sha256": digest.hexdigest(),
        "byte_count": byte_count,
        "item_count": line_count - 1,
        "variable_count": challenge.num_vars,
    }


def _file_content_binding(path):
    digest = hashlib.sha256()
    byte_count = 0
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
            byte_count += len(chunk)
    return digest.hexdigest(), byte_count


def _proof_binding(name, replay):
    return {
        "name": name,
        "format": PROOF_FORMAT,
        "sha256": replay.sha256,
        "byte_count": replay.byte_count,
        "item_count": replay.line_count,
        "addition_count": replay.addition_count,
        "deletion_line_count": replay.deletion_line_count,
        "deleted_clause_count": replay.deleted_clause_count,
        "final_clause_id": replay.final_clause_id,
    }


def run_cadical_lrat(
        cadical_bin, cnf_path, proof_path, *, original_clause_count,
        original_empty_clause_id=None):
    """Invoke the default untrusted producer through its public file CLI.

    There is deliberately no timeout or resource ceiling.  Operational
    failure raises :class:`EvidenceUnresolved`; it never proves or disproves
    the mathematical claim.  The caller must independently replay the output.
    """
    executable = os.fspath(cadical_bin)
    if not os.path.isabs(executable) or not os.access(executable, os.X_OK):
        raise EvidenceUnresolved(
            "configured CaDiCaL LRAT producer is not an executable path")
    if os.path.exists(proof_path):
        raise FileExistsError("refusing to overwrite LRAT artifact")
    try:
        completed = subprocess.run(
            [
                executable,
                "--lrat",
                "--no-binary",
                "--checkproof=3",
                os.fspath(cnf_path),
                os.fspath(proof_path),
            ],
            text=True,
            capture_output=True,
            check=False,
        )
    except OSError as exc:
        raise EvidenceUnresolved(
            "CaDiCaL LRAT producer could not be started") from exc
    if completed.returncode != 20:
        if os.path.exists(proof_path):
            os.unlink(proof_path)
        raise EvidenceUnresolved(
            "CaDiCaL did not complete an UNSAT proof (status %d); no "
            "scientific verdict follows" % completed.returncode)
    if not os.path.isfile(proof_path):
        raise EvidenceUnresolved(
            "CaDiCaL reported UNSAT but emitted no LRAT artifact")
    completed_original_empty_clause = False
    if os.path.getsize(proof_path) == 0:
        if (
                not _is_int(original_clause_count) or
                original_clause_count <= 0 or
                not _is_int(original_empty_clause_id) or
                not 1 <= original_empty_clause_id <= original_clause_count):
            raise EvidenceUnresolved(
                "CaDiCaL emitted an empty LRAT artifact without a bound "
                "original empty clause")
        # CaDiCaL may need no learned clause when the DIMACS input already
        # contains the empty clause. Materialize the one-step logical LRAT
        # completion explicitly instead of treating an empty producer file as
        # a proof. This adapter output remains untrusted and is replayed by
        # every checker against the exact original clause-ID namespace.
        with open(proof_path, "wb") as handle:
            handle.write((
                "%d 0 %d 0\n" % (
                    original_clause_count + 1,
                    original_empty_clause_id,
                )
            ).encode("ascii"))
        completed_original_empty_clause = True
    return {
        "interface": "dimacs-file-to-lrat-file-cli@v1",
        "returncode": completed.returncode,
        "solver_return_is_authority": False,
        "original_empty_clause_completion":
            completed_original_empty_clause,
    }


def _decode_mapping(problem, raw):
    source_index = {
        label: index for index, label in enumerate(problem.labels)
    }
    if (
            not isinstance(raw, list) or len(raw) != problem.rank or
            any(not isinstance(label, str) or label not in source_index
                for label in raw)):
        raise LratEvidenceRejected("invalid target-to-source label witness")
    mapping = tuple(source_index[label] for label in raw)
    if not problem.is_admissible(mapping):
        raise LratEvidenceRejected("target-to-source label witness is inadmissible")
    return mapping


def _source_mapping_labels(problem, mapping):
    return [problem.labels[source] for source in mapping]


def _certificate_claim_boundaries():
    return {
        "identity_semantics_changed": False,
        "sat_solver_return_is_authority": False,
        "proof_producer_is_authority": False,
        "reference_checker_alone_is_authority": False,
        "based_ring_identity_merges_categorical_refinements": False,
        "product_authority": False,
        "resource_exhaustion_is_refutation": False,
    }


def _admission_requirement():
    return {
        "minimum_assurance_level": 3,
        "profile": ASSURANCE_PROFILE,
        "python_full_reconstruction_and_replay_required": True,
        "julia_full_reconstruction_and_replay_required": True,
        "third_party_reference_replay_required": True,
    }


def build_certificate_bundle(
        labels, unit, fusion_tensor, artifact_directory, *, cadical_bin):
    """Build and Python-replay one proposal-v2 logical artifact bundle."""
    artifact_directory = os.path.abspath(os.fspath(artifact_directory))
    os.makedirs(artifact_directory, exist_ok=True)
    problem = SAT.prepare_problem(labels, unit, fusion_tensor)
    # The producer runs outside this process. Retain the validated input now,
    # not a later view of mutable caller-owned lists after tool execution.
    source_presentation = {
        "labels": list(labels),
        "unit": unit,
        "N": [list(row) for row in fusion_tensor],
    }
    result = SAT.solve_lexmin_compact_with_pysat(problem)
    candidate = result["candidate"]
    primary_mapping = result["target_to_source"]
    minimizers = SAT.enumerate_minimizers_compact_with_pysat(
        problem, candidate)
    payload = SAT.canonical_payload_from_solution(
        problem, candidate, primary_mapping, minimizers)

    lex_challenge = SAT.CompactStrictlySmallerChallenge(problem, candidate)
    minimizer_challenge = SAT.CompactMinimizerCompletenessChallenge(
        problem, candidate, minimizers)
    challenges = (
        (
            "strictly_smaller_relabeling_does_not_exist",
            "lex-minimality.cnf",
            "lex-minimality.lrat",
            lex_challenge,
        ),
        (
            "unlisted_minimizer_does_not_exist",
            "minimizer-completeness.cnf",
            "minimizer-completeness.lrat",
            minimizer_challenge,
        ),
    )
    statements = {}
    generation = {}
    for statement, cnf_name, proof_name, challenge in challenges:
        cnf_path = os.path.join(artifact_directory, cnf_name)
        proof_path = os.path.join(artifact_directory, proof_name)
        cnf_binding = write_dimacs_file(challenge, cnf_path)
        original_empty_clause_id = next(
            (
                clause_id for clause_id, clause in enumerate(
                    challenge.clauses(), start=1)
                if not tuple(clause)
            ),
            None,
        )
        generation[statement] = run_cadical_lrat(
            cadical_bin,
            cnf_path,
            proof_path,
            original_clause_count=cnf_binding["item_count"],
            original_empty_clause_id=original_empty_clause_id,
        )
        statements[statement] = {"cnf": cnf_binding}

    # Check after BOTH untrusted producer calls: the second call can modify
    # an earlier artifact. Each complete proof is replayed once against the
    # exact in-memory challenge; written CNFs must still equal those we sent.
    # An external bundle reader continues to reconstruct and replay afresh.
    for statement, cnf_name, proof_name, challenge in challenges:
        cnf_binding = statements[statement]["cnf"]
        if _file_content_binding(os.path.join(artifact_directory, cnf_name)) != (
                cnf_binding["sha256"], cnf_binding["byte_count"]):
            raise LratEvidenceRejected(
                "%s differs from exact CNF reconstruction" % cnf_name)
        replay = check_lrat_rup(challenge, os.path.join(artifact_directory, proof_name))
        statements[statement]["proof"] = _proof_binding(proof_name, replay)
    certificate = {
        "schema": CERTIFICATE_SCHEMA,
        "authority": CERTIFICATE_AUTHORITY,
        "canonicalizer": CERTIFICATE_CANONICALIZER,
        "digest_algorithm": CERTIFICATE_DIGEST_ALGORITHM,
        "canonicalization_ruleset": SAT.RULESET,
        "challenge_encoding": SAT.CHALLENGE_ENCODING,
        "proof_evidence_profile": PROOF_EVIDENCE_PROFILE,
        "admission_requirement": _admission_requirement(),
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
        "statements": statements,
        "claim_boundaries": _certificate_claim_boundaries(),
    }
    return certificate, generation


def validate_certificate_bundle(certificate, artifact_directory):
    """Reconstruct and replay a proposal-v2 bundle without a SAT solver."""
    try:
        certificate = CI.loads_exact_json(CI.canonical_json(certificate))
    except (TypeError, ValueError) as exc:
        raise LratEvidenceRejected(
            "canonicalization certificate is not an exact JSON value") from exc
    required = {
        "schema", "authority", "canonicalizer", "digest_algorithm",
        "canonicalization_ruleset", "challenge_encoding",
        "proof_evidence_profile", "admission_requirement",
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
            certificate.get("canonicalizer") != CERTIFICATE_CANONICALIZER or
            certificate.get("digest_algorithm") !=
                CERTIFICATE_DIGEST_ALGORITHM or
            certificate.get("canonicalization_ruleset") != SAT.RULESET or
            certificate.get("challenge_encoding") !=
                SAT.CHALLENGE_ENCODING or
            certificate.get("proof_evidence_profile") !=
                PROOF_EVIDENCE_PROFILE or
            certificate.get("admission_requirement") !=
                _admission_requirement() or
            certificate.get("claim_boundaries") !=
                _certificate_claim_boundaries()):
        raise LratEvidenceRejected("invalid proposal-v2 certificate envelope")

    source = certificate["source_presentation"]
    if (
            not isinstance(source, dict) or
            set(source) != {"labels", "unit", "N"} or
            hashlib.sha256(CI.canonical_bytes(source)).hexdigest() !=
                certificate["source_presentation_sha256"]):
        raise LratEvidenceRejected("canonicalization source presentation is unbound")
    problem = SAT.prepare_problem(source["labels"], source["unit"], source["N"])
    primary = _decode_mapping(
        problem, certificate["primary_target_to_source_labels"])
    raw_minimizers = certificate[
        "complete_minimizer_target_to_source_labels"]
    if not isinstance(raw_minimizers, list):
        raise LratEvidenceRejected("complete minimizer witness list is not an array")
    minimizers = tuple(
        _decode_mapping(problem, mapping) for mapping in raw_minimizers)
    if minimizers != tuple(sorted(set(minimizers))):
        raise LratEvidenceRejected("complete minimizer witness list is not canonical")

    payload = certificate["canonical_payload"]
    if (
            not isinstance(payload, dict) or
            hashlib.sha256(CI.canonical_bytes(payload)).hexdigest() !=
                certificate["canonical_payload_sha256"]):
        raise LratEvidenceRejected("canonical payload is unbound")
    candidate = payload.get("canonical_cell_vector")
    expected_payload = SAT.canonical_payload_from_solution(
        problem, candidate, primary, minimizers)
    if CI.canonical_bytes(payload) != CI.canonical_bytes(expected_payload):
        raise LratEvidenceRejected("canonical payload differs from its exact witnesses")

    lex_challenge = SAT.CompactStrictlySmallerChallenge(
        problem, tuple(candidate))
    minimizer_challenge = SAT.CompactMinimizerCompletenessChallenge(
        problem, tuple(candidate), minimizers)
    definitions = (
        (
            "strictly_smaller_relabeling_does_not_exist",
            "lex-minimality.cnf", "lex-minimality.lrat", lex_challenge),
        (
            "unlisted_minimizer_does_not_exist",
            "minimizer-completeness.cnf",
            "minimizer-completeness.lrat", minimizer_challenge),
    )
    expected_statements = {}
    artifact_directory = os.path.abspath(os.fspath(artifact_directory))
    for statement, cnf_name, proof_name, challenge in definitions:
        cnf_path = os.path.join(artifact_directory, cnf_name)
        proof_path = os.path.join(artifact_directory, proof_name)
        expected_cnf = _dimacs_content_binding(cnf_name, challenge)
        actual_sha, actual_size = _file_content_binding(cnf_path)
        if (
                actual_sha != expected_cnf["sha256"] or
                actual_size != expected_cnf["byte_count"]):
            raise LratEvidenceRejected(
                "%s differs from exact CNF reconstruction" % cnf_name)
        replay = check_lrat_rup(challenge, proof_path)
        expected_statements[statement] = {
            "cnf": expected_cnf,
            "proof": _proof_binding(proof_name, replay),
        }
    statements = certificate["statements"]
    if (
            not isinstance(statements, dict) or
            CI.canonical_bytes(statements) !=
                CI.canonical_bytes(expected_statements)):
        raise LratEvidenceRejected("proposal-v2 statement/blob binding is stale")
    return certificate
