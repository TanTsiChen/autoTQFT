"""Adversarial controls for the proposal-only declared-graph scaffold."""

import copy
import os
import tempfile

import canonical_identity as CI
import t_ext_qual_dependency_closure_candidate as QUAL


COMMON_ROLES = tuple(sorted(QUAL.COMMON_ROUTE_ROLES))
PRIVATE_ROLES = tuple(
    role for role in QUAL.DEPENDENCY_ROLES if role not in COMMON_ROLES)
ALL_CAPABILITIES = tuple(sorted(QUAL.CAPABILITY_ROLE))


def rejects(action, label, expected=(ValueError, RuntimeError, TypeError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("invalid declared graph accepted: " + label)


def _write(root, locator, raw):
    path = os.path.join(root, *locator.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(raw)


def _dependency(key, role, locator):
    artifact_profile = QUAL.DEPENDENCY_PROFILE_BY_ROLE[role]
    return {
        "dependency_key": key,
        "role": role,
        "artifact_profile": artifact_profile,
        "locator": locator,
        "media_type": QUAL.ARTIFACT_PROFILE_MEDIA_TYPE[artifact_profile],
    }


def _fixture(root, reverse=False):
    locator_base_locator = "anchors/portable-root-identity.dat"
    _write(root, locator_base_locator, b"autotqft-test-root-anchor:v1\n")

    dependencies = []
    common_keys = []
    private_keys = {"route_a": [], "route_b": []}

    for role in COMMON_ROLES:
        key = "shared." + role
        locator = "dependencies/shared/%s.dat" % role
        _write(root, locator, ("shared:%s:v1\n" % role).encode("ascii"))
        dependencies.append(_dependency(key, role, locator))
        common_keys.append(key)

    for route_key in sorted(private_keys):
        for role in PRIVATE_ROLES:
            key = "%s.%s" % (route_key, role)
            locator = "dependencies/%s/%s.dat" % (route_key, role)
            _write(
                root, locator,
                ("%s:%s:v1\n" % (route_key, role)).encode("ascii"))
            dependencies.append(_dependency(key, role, locator))
            private_keys[route_key].append(key)

    routes = []
    for route_key in sorted(private_keys):
        keys = common_keys + private_keys[route_key]
        source_key = "%s.source_manifest" % route_key
        routes.append({
            "route_key": route_key,
            "route_kind": "source_shaped",
            "route_profile": QUAL.ROUTE_PROFILE_BY_KIND["source_shaped"],
            "route_registry_entry": (
                "qualification.routes/%s@candidate-1" % route_key),
            "entrypoint": {
                "component": "qualification.%s" % route_key,
                "operation": "run",
            },
            "declared_capabilities": (
                list(reversed(ALL_CAPABILITIES))
                if reverse else list(ALL_CAPABILITIES)),
            "dependency_keys": list(reversed(keys)) if reverse else keys,
            "source_manifest_keys": [source_key],
        })

    if reverse:
        dependencies.reverse()
        routes.reverse()
    plan = {
        "locator_base": {
            "profile": QUAL.LOCATOR_BASE_PROFILE,
            "identity_locator": locator_base_locator,
            "media_type": QUAL.LOCATOR_BASE_MEDIA_TYPE,
        },
        "dependencies": dependencies,
        "routes": routes,
    }
    return plan, {
        "locator_base": locator_base_locator,
        "route_a_solver": "dependencies/route_a/solver_code.dat",
        "route_b_solver": "dependencies/route_b/solver_code.dat",
        "route_a_source": "dependencies/route_a/source_manifest.dat",
        "shared_ruleset": "dependencies/shared/ruleset_registry.dat",
    }


def _routes(document):
    return {
        row["route_key"]: row for row in document["body"]["routes"]}


def _remint(document):
    document["manifest_id"] = QUAL._manifest_id(document["body"])
    return document


def _dependency_plan_row(plan, key):
    return next(
        row for row in plan["dependencies"]
        if row["dependency_key"] == key)


def main():
    with tempfile.TemporaryDirectory() as root:
        plan, locators = _fixture(root)
        baseline = QUAL.build_candidate(root, plan)
        QUAL.validate_candidate(baseline, root=root)
        body = baseline["body"]

        assert body["activation"] == "proposal-only"
        assert body["status"] == (
            "declared_graph_scaffold_not_compiled_not_attested_not_qualified")
        assert body["declared_occurrence_accounting_self_consistent"] is True
        assert body["pending_registered_closure"] == (
            QUAL.PENDING_REGISTERED_CLOSURE)
        for field in (
                "role_semantics_authority",
                "complete_legitimate_route_inventory_authority",
                "transitive_import_closure_authority",
                "backend_environment_adequacy_authority",
                "registered_dependency_compiler_applied",
                "registered_route_validator_applied",
                "transitive_import_closure_compiler_applied",
                "backend_environment_attestation_applied",
                "source_manifest_adapter_replay_applied",
                "qualification_executed",
                "replay_exemption_authority",
                "released",
                "scientific_verdict_authority",
                "route_qualification_authority",
                "ingest_authority",
                "admission_authority",
                "mapping_authority",
                "blind_product_coverage_authority",
                "external_error_authority",
                "writer_authority",
                "product_authority",
                "release_authority"):
            assert body[field] is False, field

        assert body["accounting"] == {
            "dependency_count": 29,
            "route_count": 2,
            "dependency_edge_count": 40,
            "source_manifest_count": 2,
            "mandatory_role_count": 20,
            "role_counts": QUAL._role_counts(body["dependencies"]),
            "dependency_ids": sorted(
                row["dependency_id"] for row in body["dependencies"]),
            "route_identity_ids": sorted(
                row["route_identity_id"] for row in body["routes"]),
            "route_dependency_closure_ids": sorted(
                row["dependency_closure_id"] for row in body["routes"]),
            "dependency_usage_count": 29,
        }
        assert all(not row["locator"].startswith("/")
                   for row in body["dependencies"])
        assert not body["locator_base"]["identity_locator"].startswith("/")
        assert root not in CI.canonical_json(baseline)
        assert len({row["dependency_id"] for row in body["dependencies"]}) == 29
        assert len(body["dependency_usage"]) == 29
        assert all(row["route_identity_ids"]
                   for row in body["dependency_usage"])

        # Occurrence keys do not participate in semantic identity.
        dependency_occurrence = copy.deepcopy(body["dependencies"][0])
        dependency_id = dependency_occurrence["dependency_id"]
        dependency_occurrence["dependency_key"] = "another.occurrence"
        assert QUAL._dependency_id(dependency_occurrence) == dependency_id
        route_occurrence = copy.deepcopy(body["routes"][0])
        route_id = route_occurrence["route_identity_id"]
        route_occurrence["route_key"] = "another.route.occurrence"
        assert QUAL._route_identity_id(route_occurrence) == route_id

        # Input ordering is not semantic.
        reverse_plan, _ = _fixture(root, reverse=True)
        reverse = QUAL.build_candidate(root, reverse_plan)
        assert CI.canonical_bytes(reverse) == CI.canonical_bytes(baseline)

        # A file outside the caller-declared graph has no manifest effect.
        _write(root, "unbound/notes.dat", b"unbound-v1\n")
        before_unbound = QUAL.build_candidate(root, plan)
        _write(root, "unbound/notes.dat", b"unbound-v2\n")
        after_unbound = QUAL.build_candidate(root, plan)
        assert CI.canonical_bytes(before_unbound) == CI.canonical_bytes(
            after_unbound)

        # Equal per-route IDs mean only equal declared structural closures.
        route_identity_plan = copy.deepcopy(plan)
        next(row for row in route_identity_plan["routes"]
             if row["route_key"] == "route_b")["entrypoint"]["operation"] = (
                 "run-successor")
        identity_mutated = QUAL.build_candidate(root, route_identity_plan)
        delta = QUAL.declared_closure_structural_delta(
            baseline, identity_mutated)
        assert delta["same_declared_route_closure_keys"] == ["route_a"]
        assert delta["changed_declared_route_closure_keys"] == ["route_b"]
        assert delta["replay_exemption_authority"] is False
        assert delta["route_qualification_authority"] is False

        # A different locator-base identity changes every declared route
        # closure.  Splicing it into an old manifest without recomputing those
        # closures is rejected even if the outer manifest is reminted.
        _write(root, "anchors/other-root-identity.dat", b"other-anchor:v1\n")
        alternate_base_plan = copy.deepcopy(plan)
        alternate_base_plan["locator_base"]["identity_locator"] = (
            "anchors/other-root-identity.dat")
        alternate_base = QUAL.build_candidate(root, alternate_base_plan)
        delta = QUAL.declared_closure_structural_delta(
            baseline, alternate_base)
        assert delta["same_declared_route_closure_keys"] == []
        assert delta["changed_declared_route_closure_keys"] == [
            "route_a", "route_b"]
        tampered = copy.deepcopy(baseline)
        tampered["body"]["locator_base"] = copy.deepcopy(
            alternate_base["body"]["locator_base"])
        rejects(
            lambda: QUAL.validate_candidate(_remint(tampered)),
            "arbitrary locator-base substitution escaped route binding")

        # Live validation checks the frozen base before dependency bytes.
        _write(root, locators["locator_base"], b"autotqft-test-root-anchor:v2\n")
        rejects(
            lambda: QUAL.validate_candidate(baseline, root=root),
            "changed locator-base artifact remained live-valid",
            expected=(QUAL.QualificationClosureStale,))
        _write(root, locators["locator_base"], b"autotqft-test-root-anchor:v1\n")

        # Mutating exact bytes bound only to route B changes its declared
        # closure.  The equal route-A ID grants no replay exemption.
        _write(root, locators["route_b_solver"], b"route_b:solver_code:v2\n")
        rejects(
            lambda: QUAL.validate_candidate(baseline, root=root),
            "stale bound bytes remained live-valid",
            expected=(QUAL.QualificationClosureStale,))
        route_b_mutated = QUAL.build_candidate(root, plan)
        assert route_b_mutated["manifest_id"] != baseline["manifest_id"]
        assert (_routes(route_b_mutated)["route_a"]["dependency_closure_id"] ==
                _routes(baseline)["route_a"]["dependency_closure_id"])
        assert (_routes(route_b_mutated)["route_b"]["dependency_closure_id"] !=
                _routes(baseline)["route_b"]["dependency_closure_id"])
        delta = QUAL.declared_closure_structural_delta(
            baseline, route_b_mutated)
        assert delta["same_declared_route_closure_keys"] == ["route_a"]
        assert delta["changed_declared_route_closure_keys"] == ["route_b"]
        assert delta["left_only_declared_route_keys"] == []
        assert delta["right_only_declared_route_keys"] == []
        assert delta["replay_exemption_authority"] is False

        # Exact source-manifest bytes are ordinary declared dependencies.
        source_baseline = route_b_mutated
        _write(root, locators["route_a_source"], b"route_a:source_manifest:v2\n")
        source_mutated = QUAL.build_candidate(root, plan)
        delta = QUAL.declared_closure_structural_delta(
            source_baseline, source_mutated)
        assert delta["changed_declared_route_closure_keys"] == ["route_a"]
        assert delta["same_declared_route_closure_keys"] == ["route_b"]

        # A shared ruleset byte change changes both declared route closures.
        _write(root, locators["shared_ruleset"], b"shared:ruleset_registry:v2\n")
        shared_mutated = QUAL.build_candidate(root, plan)
        delta = QUAL.declared_closure_structural_delta(
            source_mutated, shared_mutated)
        assert delta["same_declared_route_closure_keys"] == []
        assert delta["changed_declared_route_closure_keys"] == [
            "route_a", "route_b"]

        # Exact accounting and no-authority fields fail closed even when the
        # attacker recomputes the outer content identity.
        tampered = copy.deepcopy(shared_mutated)
        tampered["body"]["accounting"]["dependency_edge_count"] += 1
        rejects(
            lambda: QUAL.validate_candidate(_remint(tampered)),
            "reminted manifest concealed false edge accounting")

        tampered = copy.deepcopy(shared_mutated)
        tampered["body"]["dependency_usage"][0]["route_identity_ids"] = []
        rejects(
            lambda: QUAL.validate_candidate(_remint(tampered)),
            "reminted manifest concealed an omitted usage edge")

        tampered = copy.deepcopy(shared_mutated)
        tampered["body"]["qualification_executed"] = True
        rejects(
            lambda: QUAL.validate_candidate(_remint(tampered)),
            "scaffold pretended actual qualification executed")

        tampered = copy.deepcopy(shared_mutated)
        tampered["body"]["replay_exemption_authority"] = True
        rejects(
            lambda: QUAL.validate_candidate(_remint(tampered)),
            "scaffold acquired replay-exemption authority")

        tampered = copy.deepcopy(shared_mutated)
        tampered["body"]["product_authority"] = True
        rejects(
            lambda: QUAL.validate_candidate(_remint(tampered)),
            "scaffold acquired product authority")

        # A second occurrence key cannot alias one semantic dependency.
        dependency_alias_plan = copy.deepcopy(plan)
        alias = copy.deepcopy(dependency_alias_plan["dependencies"][0])
        alias["dependency_key"] = "alias.same.semantic.dependency"
        dependency_alias_plan["dependencies"].append(alias)
        rejects(
            lambda: QUAL.build_candidate(root, dependency_alias_plan),
            "dependency occurrence alias counted one semantic dependency twice")

        # A second route key cannot alias one semantic route.
        route_alias_plan = copy.deepcopy(plan)
        route_alias = copy.deepcopy(route_alias_plan["routes"][0])
        route_alias["route_key"] = "route_alias"
        route_alias_plan["routes"].append(route_alias)
        rejects(
            lambda: QUAL.build_candidate(root, route_alias_plan),
            "route occurrence alias counted one semantic route twice")

        # Candidate role/profile/media contracts are exact, although passing
        # them does not attest the real semantics of the bytes.
        profile_mismatch_plan = copy.deepcopy(plan)
        solver = _dependency_plan_row(
            profile_mismatch_plan, "route_a.solver_code")
        solver["artifact_profile"] = QUAL.SOURCE_ADAPTER_ARTIFACT_PROFILE
        rejects(
            lambda: QUAL.build_candidate(root, profile_mismatch_plan),
            "role/profile mismatch passed the candidate registry")

        media_mismatch_plan = copy.deepcopy(plan)
        solver = _dependency_plan_row(
            media_mismatch_plan, "route_a.solver_code")
        solver["media_type"] = "application/json"
        rejects(
            lambda: QUAL.build_candidate(root, media_mismatch_plan),
            "profile/media mismatch passed the candidate registry")

        # Bound code roles and explicit declared capabilities are
        # bidirectionally coherent; component names are never used to infer it.
        missing_capability_plan = copy.deepcopy(plan)
        route_a = next(row for row in missing_capability_plan["routes"]
                       if row["route_key"] == "route_a")
        route_a["declared_capabilities"].remove("solver")
        rejects(
            lambda: QUAL.build_candidate(root, missing_capability_plan),
            "bound solver role lacked an explicit declared capability")

        # Plans cannot omit mandatory labels, orphan an occurrence, relabel a
        # source manifest occurrence, or escape the supplied root.
        incomplete_plan = copy.deepcopy(plan)
        incomplete_plan["dependencies"] = [
            row for row in incomplete_plan["dependencies"]
            if row["role"] != "comparison_code"]
        for route in incomplete_plan["routes"]:
            route["dependency_keys"] = [
                key for key in route["dependency_keys"]
                if not key.endswith(".comparison_code")]
            route["declared_capabilities"].remove("comparison")
        rejects(
            lambda: QUAL.build_candidate(root, incomplete_plan),
            "mandatory comparison-code label disappeared")

        orphan_plan = copy.deepcopy(plan)
        orphan_locator = "dependencies/orphan.dat"
        _write(root, orphan_locator, b"orphan-solver:v1\n")
        orphan_plan["dependencies"].append(_dependency(
            "orphan.solver", "solver_code", orphan_locator))
        rejects(
            lambda: QUAL.build_candidate(root, orphan_plan),
            "unbound dependency occurrence escaped accounting")

        mislabeled_plan = copy.deepcopy(plan)
        route_a = next(row for row in mislabeled_plan["routes"]
                       if row["route_key"] == "route_a")
        route_a["source_manifest_keys"] = ["route_a.source_adapter"]
        rejects(
            lambda: QUAL.build_candidate(root, mislabeled_plan),
            "source manifest occurrence named an adapter")

        escape_plan = copy.deepcopy(plan)
        escape_plan["dependencies"][0]["locator"] = "../outside.dat"
        rejects(
            lambda: QUAL.build_candidate(root, escape_plan),
            "dependency locator escaped the supplied root")

    print(
        "t_ext_qual_dependency_closure_candidate_test: declared-graph "
        "identity, containment, accounting, and no-authority controls pass")


if __name__ == "__main__":
    main()
