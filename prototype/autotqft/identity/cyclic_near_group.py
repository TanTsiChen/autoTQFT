"""Finite Corollary-5 orbit of a fully checked, canonically encoded source.

Only discrete permutations happen here. The caller must bind the full source
checker, complete Cuntz construction and qualified positive category receipt.
Calling this function alone proves neither source validity nor category identity.
No unrestricted GL, braided, global-census or novelty claim follows.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""

import argparse
import hashlib
from itertools import combinations, product
from math import gcd, prod

from autotqft.evidence import exact_json as CI, reference as REFERENCE
from autotqft.identity import selected_partition as PARTITION
from autotqft.identity.spine import abelian_automorphisms
from autotqft.verification import closed_object as CLOSED, receipt as RECEIPT
from autotqft.verification import cyclic_near_group as SOURCE_PARENT


RULESET = "evans-gannon-corollary5-cyclic-automorphism-orbit@v1"
ABELIAN_RULESET = "evans-gannon-finite-abelian-source-automorphism-orbit@v1"


def _abelian_source_orbit(source):
    body = source["body"]
    n, orders = body["order"], body["group_orders"]
    expected_id = "abelian-near-group-exact-invariants-sha256-" + hashlib.sha256(
        b"autoTQFT\0abelian-near-group-exact-invariants@v1\0" + CI.canonical_bytes(body)).hexdigest()
    if (source["artifact_id"] != expected_id or
            body["family"] != "finite_abelian_near_group_n_equals_order" or
            body["equation_profile"] != "evans_gannon_finite_abelian_n_equals_order@v1" or
            type(n) is not int or n < 1 or type(orders) is not list or len(orders) < 2 or
            any(type(q) is not int or q < 2 for q in orders) or prod(orders) != n or
            any(b % a for a, b in zip(orders, orders[1:])) or
            type(body["multiplicity"]) is not int or body["multiplicity"] != n or
            any(type(body[k]) is not list or len(body[k]) != n for k in ("a", "b", "pairing")) or
            any(type(row) is not list or len(row) != n for row in body["pairing"])):
        raise ValueError("source is outside the explicit finite abelian orbit domain")
    members, denominator = {}, 0
    for indices in abelian_automorphisms(orders):
        denominator += 1
        member = dict(normal_form=ABELIAN_RULESET, family=body["family"],
            equation_profile=body["equation_profile"], order=n, multiplicity=n,
            group_orders=orders, pairing=[[body["pairing"][i][j] for j in indices] for i in indices],
            c=body["c"], a=[body["a"][i] for i in indices], b=[body["b"][i] for i in indices])
        members[CI.canonical_json(member)] = member
    canonical = min(members)
    return dict(canonical_tuple=CI.loads_exact_json(canonical),
        canonical_sha256=hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        automorphism_denominator=denominator, orbit_size=len(members))


def canonical_source_orbit(source):
    """Return the whole canonical tuple, not merely a digest for deduplication."""
    if source["schema"] == "abelian-near-group-exact-invariants@v1-candidate":
        return _abelian_source_orbit(source)
    body = source["body"]
    n, p = body["order"], body["pairing_parameter"]
    expected_id = "cyclic-near-group-exact-invariants-sha256-" + hashlib.sha256(
        b"autoTQFT\0cyclic-near-group-exact-invariants@v1\0" + CI.canonical_bytes(body)).hexdigest()
    if (source["schema"] != "cyclic-near-group-exact-invariants@v1-candidate" or
            source["artifact_id"] != expected_id or
            body["family"] != "cyclic_near_group_n_equals_order" or
            body["equation_profile"] != "evans_gannon_corollary5_n_equals_order@v1" or
            type(n) is not int or n < 1 or body["multiplicity"] != n or
            type(p) is not int or not 0 <= p < n or gcd(p, n) != 1 or
            not isinstance(body["a"], list) or len(body["a"]) != n or
            not isinstance(body["b"], list) or len(body["b"]) != n):
        raise ValueError("source is outside the canonical cyclic orbit domain")
    multipliers = [m for m in range(n) if gcd(m, n) == 1]
    members = {}
    for m in multipliers:
        indices = [m * x % n for x in range(n)]
        member = dict(normal_form=RULESET, family=body["family"],
            equation_profile=body["equation_profile"], order=n, multiplicity=n,
            pairing_parameter=p * m * m % n, c=body["c"],
            a=[body["a"][i] for i in indices], b=[body["b"][i] for i in indices])
        members[CI.canonical_json(member)] = member
    canonical = min(members)
    return dict(canonical_tuple=CI.loads_exact_json(canonical),
        canonical_sha256=hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        automorphism_denominator=len(multipliers), orbit_size=len(members))


def inspect_source_parent(execution):
    """Project the original theorem source, orbit and checked invertible coordinates.

    Complete data and their proof remain in the ordinary execution; this is a
    read-only mathematical view, not a second category archive or global identity.
    No separately supplied construction metadata contributes a premise.
    """
    source = SOURCE_PARENT.source_theorem_parent(execution)
    receipt = execution.receipt
    subject = receipt["body"]["subject"]
    orbit = canonical_source_orbit(source)
    orders = source["body"].get("group_orders", [source["body"]["order"]])
    coordinates = [list(reversed(x)) for x in product(*(range(q) for q in reversed(orders)))]
    data = dict(cyclic_orders=orders, label_coordinates={"g%d" % i: x for i, x in enumerate(coordinates)})
    structure = None
    try:
        check = SOURCE_PARENT.check_cyclic_fusion_structure(
            execution.artifact_bytes(subject["artifact_id"]), subject, data, "rho")
    except ValueError:
        pass  # Optional coordinates do not change the complete category proof.
    else:
        structure = dict(kind="finite_abelian_group", role="invertible_objects",
            data=data, sources=[subject], checks=[check])
    return dict(subject=subject, parent_receipt=RECEIPT.document_reference(receipt),
        source=source, source_orbit=orbit, invertible_objects=structure)


def selected_source_partition(selected_subjects, executions):
    """Partition selected complete source-theorem parents without new algebra.

    Each original proof binds every source premise and its full normal-gauge
    N/F. Corollary 5 then reduces complex-linear equivalence to exact finite
    source orbits on the same finite abelian group. The C*-structure comes
    from that qualified proof, not a family label or an unrelated positive
    pentagon verdict. Reopening uses this same reader; no second premise
    report, constructor, metric replay or saved-state protocol is involved.
    This is not a generic C7 proof, global census, braiding or novelty claim.
    scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1#corollary-5
    """
    members = {}
    for member in selected_subjects:
        if type(member) is not dict or set(member) != {"subject", "parent_receipt"}:
            raise ValueError("source partition selection needs exact subject and parent references")
        for ref in member.values():
            REFERENCE.validate(ref)
        key = member["subject"]["artifact_id"]
        if key in members:
            raise ValueError("source partition repeats a selected presentation")
        members[key] = CI.copy_exact(member)
    inputs = {}
    for execution in executions:
        if not isinstance(execution, CLOSED.ClosedObjectExecution):
            raise ValueError("source partition needs complete resolved parent evidence")
        receipt = execution.receipt
        key = receipt["body"]["subject"]["artifact_id"]
        if key in inputs or members.get(key) != dict(subject=receipt["body"]["subject"],
                parent_receipt=RECEIPT.document_reference(receipt)):
            raise ValueError("source partition changed its selected complete parent")
        inputs[key] = execution
    if len(members) < 2 or set(inputs) != set(members):
        raise ValueError("source partition requires the entire selected multi-parent denominator")
    groups, domains = {}, set()
    for key, execution in sorted(inputs.items()):
        source = SOURCE_PARENT.source_theorem_parent(execution)
        normal = canonical_source_orbit(source)["canonical_tuple"]
        domains.add(tuple(normal.get("group_orders", [normal["order"]])))
        groups.setdefault(CI.canonical_json(normal), []).append(key)
    if len(domains) != 1:
        raise ValueError("source theorem partition requires the same finite abelian group")
    classes = sorted(tuple(group) for group in groups.values())
    edges = [(group[0], key, "EQUIVALENT") for group in classes for key in group[1:]]
    edges.extend((left[0], right[0], "DISTINCT") for left, right in combinations(classes, 2))
    planned = PARTITION.check(members, edges, classes)
    return dict(selected_subjects=[members[key] for key in sorted(members)],
        mathematical_ruleset="complex-linear-fusion-equivalence@v1",
        assurance_profile="evans-gannon-corollary5-complete-unitary-parents@v1",
        plan=planned, pair_facts=sorted(edges), selected_scope_only=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inspect").add_argument("verification")
    commands.add_parser("partition").add_argument("verification", nargs="+")
    args = parser.parse_args()
    if args.command == "inspect":
        result = inspect_source_parent(CLOSED.reopen_closed_execution(args.verification))
    else:
        executions = [CLOSED.reopen_closed_execution(path) for path in args.verification]
        selected = [dict(subject=e.receipt["body"]["subject"],
            parent_receipt=RECEIPT.document_reference(e.receipt)) for e in executions]
        result = selected_source_partition(selected, executions)
    print(CI.canonical_json(result))


if __name__ == "__main__":
    main()
