"""Mechanical guard for the theory-boundary and truncation inventory.

This does not prove that an arbitrary new numeric literal is harmless.  It
does make the repository's explicit theory-control surfaces closed-world:
every AUTOTQFT token in the production Julia core, retained campaign runners,
or witness replay must be classified either as an input control or
as a non-input output-protocol marker, and every boundary-like Python
command-line option must acquire one semantic classification before the
focused suites can pass.  In particular, adding progress telemetry must not
silently turn an output prefix into a scientific environment control.
"""
import ast
import collections
import glob
import io
import json
import os
import re
import tokenize


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
REGISTRY_PATH = os.path.join(HERE, "theory_boundary_registry.json")

ID = re.compile(r"^[a-z][a-z0-9_]*$")
CONTROL = re.compile(r"^AUTOTQFT_[A-Z0-9_]+$")
CONTROL_IN_SOURCE = re.compile(r"AUTOTQFT_[A-Z0-9_]+")
SHA_OR_LOCAL_PATH = re.compile(r"/Users/|/home/|[A-Za-z]:\\\\")
AMBIGUOUS_PUBLIC_BOUND = re.compile(
    r"\b(?:mult_bound|finite_rank_window_max|N_max|maxN|max_N)\b")
# TeNPy's documented native Lanczos key means maximum Krylov dimension, not
# categorical rank. Preserve its literal API spelling in its two adapters;
# variables, comments, other tokens and other files retain the ordinary guard.
NATIVE_API_BOUND_STRINGS = {
    "prototype/autotqft/realization/mps.py": {"N_max"},
    "prototype/autotqft/realization/numerical_program.py": {"N_max"},
}
BOUNDARY_CLI_OPTION = re.compile(
    r"(?:^|[-_])(?:rank|multiplicity|max|min|limit|bound|budget|window|"
    r"cap|depth|prefix|threshold|timeout|attempt|retry|batch|chunk|"
    r"conductor|degree|precision|tol|dps|worker|thread|jobs|steps|poll|"
    r"memory|mem|subtrees|time)(?:$|[-_])",
    re.IGNORECASE)

ALLOWED_CLASSES = {
    "scientific_window",
    "capability_boundary",
    "proposer_control",
    "lossless_route_switch",
    "theorem_bound",
    "operational_stop",
    "diagnostic_scope",
    "representation_shape",
    "retired_semantic_truncation",
}
ALLOWED_STATUS = {"active", "open_gap", "retired"}
NONTERMINAL_CLASSES = {
    "capability_boundary",
    "proposer_control",
    "lossless_route_switch",
    "operational_stop",
    "diagnostic_scope",
    "representation_shape",
    "retired_semantic_truncation",
}
REQUIRED_ENTRY_FIELDS = {
    "id",
    "semantic_class",
    "status",
    "summary",
    "current_scope",
    "locations",
    "source_tokens",
    "controls",
    "miss_semantics",
    "terminal_verdict_allowed",
    "autonomous_db_action",
    "required_tests",
}
REQUIRED_NONCONTROL_PROTOCOL_FIELDS = {
    "token",
    "role",
    "locations",
}
CRITICAL_ENTRIES = {
    "categorical_rank_release_window": "scientific_window",
    "fusion_multiplicity_release_window": "scientific_window",
    "symmetry_family_parameter_windows": "scientific_window",
    "a1_levels_1_4_released_family_window": "scientific_window",
    "kac_external_capture_window": "scientific_window",
    "ghy_online_listing_universe_query": "scientific_window",
    "ghy_online_capture_transport_controls": "operational_stop",
    "named_family_and_novelty_catalogue_scope": "diagnostic_scope",
    "multiplicity_free_production_boundary": "capability_boundary",
    "matrix_multiplicity_stack_boundary": "capability_boundary",
    "l0_exhaustion_artifact_boundary": "capability_boundary",
    "l0_operational_subtree_stop": "operational_stop",
    "categorical_refinement_enumeration_boundary": "capability_boundary",
    "numeric_algebraic_root_selector_resolution": "capability_boundary",
    "truncated_digest_identity_boundary": "capability_boundary",
    "nonradical_child_chart_count": "capability_boundary",
    "positive_dimensional_solution_quotient_boundary":
        "capability_boundary",
    "zero_dimensional_exact_point_extraction_boundary":
        "capability_boundary",
    "global_completeness_request_controls": "capability_boundary",
    "a4_ring_specific_theorem_class_bound": "theorem_bound",
    "c4_membership_proposer_controls": "proposer_control",
    "c4_exact_fallback_and_probe_controls": "proposer_control",
    "toric_branch_materialization_limit": "proposer_control",
    "coefficient_field_route_conductor": "lossless_route_switch",
    "external_numeric_minpoly_recognition_windows": "diagnostic_scope",
    "finite_external_convention_variant_sweep": "diagnostic_scope",
    "nocat_content_replay_and_remint_boundary": "capability_boundary",
    "legacy_kb_positive_authority_and_spine_routing_boundary":
        "capability_boundary",
    "scientific_worker_resource_stops": "operational_stop",
    "retired_gannon_hoehn_permutation_cap":
        "retired_semantic_truncation",
    "retired_hexagon_conductor_scope_cap":
        "retired_semantic_truncation",
    "retired_characterization_order_cap":
        "retired_semantic_truncation",
    "retired_external_twist_row_drop":
        "retired_semantic_truncation",
    "retired_first_s_block_validation_clip":
        "retired_semantic_truncation",
    "retired_kac_query_projection_drop":
        "retired_semantic_truncation",
    "retired_t_fingerprint_object_collapse":
        "retired_semantic_truncation",
}


def _repo_path(relative):
    assert isinstance(relative, str) and relative
    assert not os.path.isabs(relative)
    assert "\\" not in relative
    candidate = os.path.realpath(os.path.join(REPO, relative))
    assert os.path.commonpath([os.path.realpath(REPO), candidate]) == os.path.realpath(REPO)
    return candidate


def _nonempty_strings(value):
    return (
        isinstance(value, list) and value and
        all(isinstance(item, str) and item.strip() for item in value)
    )


def ambiguous_public_bound(content, relative):
    allowed = NATIVE_API_BOUND_STRINGS.get(relative, set())
    spans = []
    if allowed:
        offsets = [0]
        for line in content.splitlines(keepends=True):
            offsets.append(offsets[-1]+len(line))
        for token in tokenize.generate_tokens(io.StringIO(content).readline):
            if token.type == tokenize.STRING and ast.literal_eval(token.string) in allowed:
                spans.append((offsets[token.start[0]-1]+token.start[1],
                              offsets[token.end[0]-1]+token.end[1]))
    return next((match for match in AMBIGUOUS_PUBLIC_BOUND.finditer(content)
                 if not any(start <= match.start() and match.end() <= end for start, end in spans)), None)


def _exact_strategy_coverage(source, declared):
    """Audit this explicit Julia tuple, not arbitrary numeric/source semantics."""
    block = re.search(r"const C4_EXACT_GB_STRATEGIES = \((.*?)\)", source, re.S)
    assert block is not None, "exact-GB selectable strategy tuple is absent"
    strategies = set()
    for item in block.group(1).split(","):
        item = item.strip()
        if not item:
            continue
        if not item.startswith('"'):
            assert re.fullmatch(r"[A-Z][A-Z0-9_]*", item), "review changed strategy declaration"
            definition = re.search(r"const " + re.escape(item) + r'\s*=\s*("[^"\n]+")', source)
            assert definition is not None, "review nonliteral strategy alias"
            item = definition.group(1)
        strategies.add(json.loads(item))
    assert strategies <= declared, ("unclassified exact-GB strategies", sorted(strategies - declared))
    return strategies


def main():
    native = "prototype/autotqft/realization/mps.py"
    assert ambiguous_public_bound("options.get('N_max', 20)", native) is None
    for content, path in (("N_max = 20", native), ("# N_max", native),
                          ("{'max_N': 20}", native), ("{'N_max': 20}", "prototype/category.py")):
        assert ambiguous_public_bound(content, path) is not None, (content, path)
    raw = open(REGISTRY_PATH, encoding="utf-8").read()
    assert not SHA_OR_LOCAL_PATH.search(raw), (
        "committed boundary registry contains a machine-local path")
    registry = json.loads(raw)
    assert set(registry) == {
        "schema",
        "scope",
        "semantic_classes",
        "pre_autonomous_db_policy",
        "release_rules",
        "audited_environment_surfaces",
        "audited_noncontrol_protocol_tokens",
        "claim_dependency_edges",
        "entries",
    }
    assert registry["schema"] == "theory-boundary-registry@v1"
    assert set(registry["semantic_classes"]) == ALLOWED_CLASSES
    assert set(registry["pre_autonomous_db_policy"]) == ALLOWED_CLASSES
    assert all(
        isinstance(policy, str) and policy.strip()
        for policy in registry["pre_autonomous_db_policy"].values())
    assert _nonempty_strings(registry["release_rules"])
    assert any(
        "boundary-registry digest" in rule and
        "every non-retired entry" in rule
        for rule in registry["release_rules"])
    assert _nonempty_strings(registry["audited_environment_surfaces"])
    assert isinstance(
        registry["audited_noncontrol_protocol_tokens"], list)
    assert isinstance(registry["entries"], list) and registry["entries"]

    noncontrol_protocol_tokens = []
    for protocol in registry["audited_noncontrol_protocol_tokens"]:
        assert set(protocol) == REQUIRED_NONCONTROL_PROTOCOL_FIELDS
        token = protocol["token"]
        assert isinstance(token, str) and CONTROL.fullmatch(token), token
        assert isinstance(protocol["role"], str) and protocol["role"].strip()
        assert _nonempty_strings(protocol["locations"])
        for relative in protocol["locations"]:
            content = open(_repo_path(relative), encoding="utf-8").read()
            assert token + " " in content, (token, relative)
        noncontrol_protocol_tokens.append(token)
    assert len(noncontrol_protocol_tokens) == len(
        set(noncontrol_protocol_tokens)), "duplicate non-control protocol token"

    ids = []
    all_controls = []
    registered_cli_options = set()
    entries_by_id = {}
    for entry in registry["entries"]:
        assert set(entry) == REQUIRED_ENTRY_FIELDS, (
            entry.get("id"), sorted(set(entry) ^ REQUIRED_ENTRY_FIELDS))
        entry_id = entry["id"]
        assert isinstance(entry_id, str) and ID.fullmatch(entry_id), entry_id
        ids.append(entry_id)
        entries_by_id[entry_id] = entry
        assert entry["semantic_class"] in ALLOWED_CLASSES
        assert entry["status"] in ALLOWED_STATUS
        assert isinstance(entry["summary"], str) and entry["summary"].strip()
        assert isinstance(entry["current_scope"], str) and entry["current_scope"].strip()
        assert isinstance(entry["miss_semantics"], str) and entry["miss_semantics"].strip()
        assert (
            isinstance(entry["autonomous_db_action"], str) and
            entry["autonomous_db_action"].strip())
        assert _nonempty_strings(entry["locations"])
        assert _nonempty_strings(entry["required_tests"])
        assert isinstance(entry["terminal_verdict_allowed"], bool)
        if entry["semantic_class"] in NONTERMINAL_CLASSES:
            assert entry["terminal_verdict_allowed"] is False, entry_id
        if entry["status"] == "retired":
            assert entry["semantic_class"] == "retired_semantic_truncation"
        else:
            assert entry["semantic_class"] != "retired_semantic_truncation"

        location_set = set(entry["locations"])
        for relative in entry["locations"]:
            assert relative == relative.strip()
            assert os.path.exists(_repo_path(relative)), (entry_id, relative)

        assert isinstance(entry["source_tokens"], list)
        for source_token in entry["source_tokens"]:
            assert set(source_token) == {"path", "token"}
            relative = source_token["path"]
            token = source_token["token"]
            assert relative in location_set, (entry_id, relative)
            # Document locations remain reviewed references. Their wording is
            # not an executable control or evidence of scientific semantics.
            assert not relative.endswith(".md"), (entry_id, relative)
            assert isinstance(token, str) and token
            content = open(_repo_path(relative), encoding="utf-8").read()
            assert token in content, (entry_id, relative, token)
            if token.startswith("--"):
                registered_cli_options.add((relative, token))

        assert isinstance(entry["controls"], list)
        for control in entry["controls"]:
            assert isinstance(control, str) and CONTROL.fullmatch(control), (
                entry_id, control)
            # Avoid the quantity/role ambiguity that motivated this audit.
            assert "N_MAX" not in control and "MAXN" not in control
            all_controls.append(control)

    assert len(ids) == len(set(ids)), "duplicate boundary-registry IDs"
    dependency_edges = registry["claim_dependency_edges"]
    assert isinstance(dependency_edges, list)
    edge_keys = []
    adjacency = {entry_id: [] for entry_id in ids}
    for edge in dependency_edges:
        assert set(edge) == {
            "parent_boundary_id", "dependency_boundary_id"}
        parent = edge["parent_boundary_id"]
        dependency = edge["dependency_boundary_id"]
        assert parent in entries_by_id and dependency in entries_by_id
        assert parent != dependency
        assert entries_by_id[parent]["status"] != "retired"
        assert entries_by_id[dependency]["status"] != "retired"
        edge_keys.append((parent, dependency))
        adjacency[parent].append(dependency)
    assert edge_keys == sorted(edge_keys)
    assert len(edge_keys) == len(set(edge_keys))

    visiting = set()
    visited = set()

    def visit(entry_id):
        assert entry_id not in visiting, "cyclic claim dependency graph"
        if entry_id in visited:
            return
        visiting.add(entry_id)
        for dependency in sorted(adjacency[entry_id]):
            visit(dependency)
        visiting.remove(entry_id)
        visited.add(entry_id)

    for entry_id in sorted(ids):
        visit(entry_id)

    solve_path = "prototype/jl/src/Solve.jl"
    solve_source = open(_repo_path(solve_path), encoding="utf-8").read()
    declared_strategies = {row["token"] for name in (
        "c4_exact_fallback_and_probe_controls", "incremental_groebner_batch_size")
        for row in entries_by_id[name]["source_tokens"] if row["path"] == solve_path}
    for strategy in _exact_strategy_coverage(solve_source, declared_strategies):
        try:
            _exact_strategy_coverage(solve_source, declared_strategies - {strategy})
        except AssertionError:
            pass
        else:
            raise AssertionError("missing strategy was not detected: " + strategy)

    assert entries_by_id[
        "a1_levels_1_4_released_family_window"]["status"] == "active"
    assert entries_by_id[
        "l0_exhaustion_artifact_boundary"]["status"] == "active"
    assert entries_by_id[
        "symmetry_family_parameter_windows"]["status"] == "open_gap"
    control_counts = collections.Counter(all_controls)
    assert all(count == 1 for count in control_counts.values()), {
        control: count for control, count in control_counts.items()
        if count != 1
    }
    assert not (set(all_controls) & set(noncontrol_protocol_tokens)), (
        "an AUTOTQFT token cannot be both an input control and an output "
        "protocol marker")
    for entry_id, semantic_class in CRITICAL_ENTRIES.items():
        assert entries_by_id[entry_id]["semantic_class"] == semantic_class

    # Closed-world audit of explicit Julia AUTOTQFT token surfaces.  Input
    # controls and output protocol markers are separate roles: an output
    # marker is observable metadata and must never become scientific input.
    source_paths = []
    for pattern in registry["audited_environment_surfaces"]:
        matches = sorted(glob.glob(_repo_path(pattern)))
        assert matches, pattern
        source_paths.extend(matches)
    source_paths = sorted(set(source_paths))
    discovered_tokens = set()
    for path in source_paths:
        discovered_tokens.update(
            CONTROL_IN_SOURCE.findall(open(path, encoding="utf-8").read()))
    expected_tokens = set(all_controls) | set(noncontrol_protocol_tokens)
    assert discovered_tokens == expected_tokens, {
        "unclassified": sorted(discovered_tokens - expected_tokens),
        "stale_registry": sorted(expected_tokens - discovered_tokens),
    }
    # Register stderr diagnostics without turning visibility into a scientific
    # knob or accidentally disabling it at the source-blind input firewall.
    from autotqft.verification.environment import scrub_source_blind
    visible = scrub_source_blind({"AUTOTQFT_REPLAY_DEBUG": "1", "AUTOTQFT_PENTAGON_PRESOLVE": "1"})
    assert visible == {"AUTOTQFT_REPLAY_DEBUG": "1"}

    # Python command-line bounds are another explicit control surface.  A new
    # rank/window/cap/budget/thread-like option must be classified by one
    # registry entry before this focused suite can pass.  This is intentionally
    # syntax-based rather than a loose text search, so help prose and ordinary
    # mathematical nouns do not create false controls.
    discovered_cli_options = set()
    python_paths = sorted(set(
        glob.glob(_repo_path("prototype/**/*.py"), recursive=True) +
        glob.glob(_repo_path("harness/**/*.py"), recursive=True)))
    for path in python_paths:
        if os.path.basename(path).endswith("_test.py"):
            continue
        relative = os.path.relpath(path, REPO)
        tree = ast.parse(open(path, encoding="utf-8").read(), filename=relative)
        for node in ast.walk(tree):
            if (
                    not isinstance(node, ast.Call) or
                    not isinstance(node.func, ast.Attribute) or
                    node.func.attr != "add_argument"):
                continue
            for argument in node.args:
                if (
                        isinstance(argument, ast.Constant) and
                        isinstance(argument.value, str) and
                        argument.value.startswith("--") and
                        BOUNDARY_CLI_OPTION.search(argument.value)):
                    discovered_cli_options.add((relative, argument.value))
    assert discovered_cli_options <= registered_cli_options, {
        "unclassified_python_cli_boundaries": sorted(
            discovered_cli_options - registered_cli_options),
    }

    # The two scientific coordinates are especially easy to confuse with
    # polynomial, conductor, route, or operational bounds. Keep their public
    # Python surfaces explicit about both quantity and role.
    implementation_paths = sorted(set(
        glob.glob(_repo_path("prototype/**/*.py"), recursive=True) +
        glob.glob(_repo_path("prototype/**/*.jl"), recursive=True)))
    for path in implementation_paths:
        relative = os.path.relpath(path, REPO)
        if (
                os.path.basename(path).endswith("_test.py") or
                os.path.basename(path).endswith("_test.jl") or
                relative == "prototype/theory_boundary_registry_test.py"):
            continue
        content = open(path, encoding="utf-8").read()
        assert ambiguous_public_bound(content, relative) is None, relative

    # Profiling knobs must not leak into the retained production runner/core.
    production_paths = [
        os.path.join(REPO, "prototype", "jl", "scientific_scalar_category_proposal_driver.jl"),
        *glob.glob(os.path.join(REPO, "prototype", "jl", "src", "*.jl")),
    ]
    production_text = "\n".join(
        open(path, encoding="utf-8").read() for path in production_paths)
    assert "AUTOTQFT_C4_PROFILE_" not in production_text

    # Historical semantic truncations have dedicated negative guards.
    for name in ("solver_verifier_exact_modular_datum_comparison.py",
                 "solver_verifier_exact_modular_datum_comparison_independent.py"):
        assert "MAX_MATCHINGS" not in open(os.path.join(HERE, name), encoding="utf-8").read()
    coefficient_text = open(
        os.path.join(HERE, "jl", "src", "CoefficientFields.jl"),
        encoding="utf-8").read()
    assert "function primitive_coefficient_home(values;" in coefficient_text
    assert "routing preference only" in coefficient_text
    recognition_text = open(
        os.path.join(HERE, "db_numeric_categories.py"),
        encoding="utf-8").read()
    assert "any-conductor roots of unity are caught cheaply" not in recognition_text
    characterize_text = open(
        os.path.join(HERE, "characterize.py"),
        encoding="utf-8").read()
    assert "bound=840" not in characterize_text
    assert "within the declared proposer bound" not in characterize_text
    recognition_text = open(
        os.path.join(HERE, "recognition_semantics_test.py"),
        encoding="utf-8").read()
    assert "Recognition failure is row-local." in recognition_text
    assert "every S block, not merely the first block" in recognition_text
    assert "A T fingerprint is not an object-identity key." in recognition_text
    kac_text = open(
        os.path.join(HERE, "gen_kac_reference.py"),
        encoding="utf-8").read()
    assert "Build every query record without exactifying or dropping any point." in kac_text

    # Historical diagnostic bytes are still readable, but their old prose
    # grades do not establish source error. This is a current scientific
    # boundary, not a test of the retired dossier-only admission predicate.
    def recorded(name):
        with open(os.path.join(HERE, "fixtures", name), encoding="utf-8") as handle:
            return json.load(handle)

    legacy = recorded("convention_sweep_FR_7_1_2_12.json")
    outcomes = collections.Counter(verdict for row in legacy["cats"].values()
                                   for verdict in row["variants"].values())
    assert outcomes == {"DISPROVED": 16, "INPUT_INCOMPLETE": 8, "ERROR": 8}
    for ring, size in (("6_1_0_6", 32), ("7_1_2_12", 4)):
        numerical = recorded("corpus_finding_fr_" + ring + ".json")
        assert numerical["ring"] == "FR_" + ring
        assert len(numerical["rows"]) == len({row["cat"] for row in numerical["rows"]}) == size
        assert numerical["precision_dps"] == 30
    gh = recorded("gh_s_level.json")
    assert len(gh["rows"]) == gh["aggregate"]["n_rows"] == len({row["id"] for row in gh["rows"]}) == 85
    grades = recorded("gh_one_by_one_grades.json")
    assert len(grades["rows"]) == sum(grades["aggregate"].values()) == 476
    for name in ("finite_external_convention_variant_sweep", "ghy_residual_adjudication_boundary"):
        assert entries_by_id[name]["terminal_verdict_allowed"] is False
        assert entries_by_id[name]["status"] == "open_gap"

    print(
        "theory boundary registry: OK "
        "(%d entries, %d classified Julia controls, "
        "%d classified non-control output protocols, "
        "%d classified Python CLI controls)" %
        (len(ids), len(all_controls), len(noncontrol_protocol_tokens),
         len(discovered_cli_options)))


if __name__ == "__main__":
    main()
