"""Finite Corollary-5 orbit of a fully checked, canonically encoded source.

Only discrete permutations happen here. The caller must bind the full source
checker, complete Cuntz construction and qualified positive category receipt.
Calling this function alone proves neither source validity nor category identity.
No unrestricted GL, braided, global-census or novelty claim follows.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""

import hashlib
from itertools import product
from math import gcd, prod

from autotqft.evidence import exact_json as CI


RULESET = "evans-gannon-corollary5-cyclic-automorphism-orbit@v1"
ABELIAN_RULESET = "evans-gannon-finite-abelian-source-automorphism-orbit@v1"


def _abelian_permutations(orders):
    """All automorphisms, by images of cyclic generators, not n! labelings.

    An image killed by the factor order extends uniquely to a homomorphism
    from that factor. The resulting product homomorphism is an automorphism
    exactly when the whole finite label map is bijective. No proposal cap.
    """
    coordinates = [tuple(reversed(x)) for x in product(*(range(q) for q in reversed(orders)))]
    indices = {x: i for i, x in enumerate(coordinates)}
    targets = [[g for g in coordinates if all(q * x % r == 0 for x, r in zip(g, orders))]
               for q in orders]
    for images in product(*targets):
        permutation = tuple(indices[tuple(sum(x[i] * images[i][j] for i in range(len(orders))) % q
                                         for j, q in enumerate(orders))] for x in coordinates)
        if len(set(permutation)) == len(coordinates):
            yield permutation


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
    for indices in _abelian_permutations(orders):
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
