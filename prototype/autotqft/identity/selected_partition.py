"""Finite equivalence-component planning from already qualified pair facts.

This is graph mathematics, not a verifier of category or pair evidence. The
caller fixes the entire selected subject set and checks every pair's exact
subjects, common equivalence ruleset and terminal proof before calling here.
No missing edge establishes distinctness; no selected partition proves domain
coverage, a permanent category identity or a census.
"""


def plan(subjects, pairs):
    """Return the next missing pair, or a complete proof-spanned partition.

    Subjects are distinct nonempty string keys. Each pair is
    ``(left, right, EQUIVALENT|DISTINCT)``. Input order and edge orientation do
    not matter. The returned proof edges are actual supplied edges, including
    non-anchor separators; equivalence paths transport their distinctness.
    ``processed_member_count`` counts complete components, not an input prefix.
    """
    if isinstance(subjects, (str, bytes)):
        raise ValueError("selected subjects must be an explicit iterable of keys")
    subjects = tuple(subjects)
    if (not subjects or any(type(key) is not str or not key for key in subjects)
            or len(set(subjects)) != len(subjects)):
        raise ValueError("selected partition needs distinct nonempty subject keys")
    parent = {key: key for key in sorted(subjects)}
    edges = {}
    for row in pairs:
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise ValueError("selected partition pair has the wrong shape")
        left, right, outcome = row
        if (type(left) is not str or type(right) is not str or
                left == right or left not in parent or right not in parent or
                outcome not in ("EQUIVALENT", "DISTINCT")):
            raise ValueError("selected partition requires two scoped subjects and a terminal pair")
        edge = tuple(sorted((left, right)))
        if edge in edges:
            raise ValueError("selected partition repeats a pair")
        edges[edge] = outcome

    def find(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    forest = []
    for edge, outcome in sorted(edges.items()):
        if outcome == "EQUIVALENT":
            roots = tuple(find(key) for key in edge)
            if roots[0] != roots[1]:
                parent[max(roots)] = min(roots)
                forest.append(edge)
    separators = {}
    for edge, outcome in sorted(edges.items()):
        if outcome == "DISTINCT":
            anchors = tuple(sorted(find(key) for key in edge))
            if anchors[0] == anchors[1]:
                raise ValueError("distinctness contradicts the full equivalence closure")
            separators.setdefault(anchors, edge)
    groups = {}
    for key in parent:
        groups.setdefault(find(key), []).append(key)
    spanning = {key: [] for key in groups}
    for edge in forest:
        spanning[find(edge[0])].append(edge)

    classes, required = [], []

    def result(next_pair=None):
        return dict(
            status="COMPLETE" if next_pair is None else "PAIR_REQUIRED",
            selected_members=tuple(parent),
            selected_member_count=len(parent),
            processed_member_count=sum(map(len, classes)),
            terminal_input_pair_count=len(edges),
            classes=tuple(classes),
            required_pairs=tuple(sorted(required, key=lambda edge: (edge[1], edge[0]))),
            next_pair=next_pair)

    for anchor, members in sorted(groups.items()):
        comparisons = [(prior[0], anchor) for prior in classes]
        for edge in comparisons:
            if edge not in separators:
                return result(edge)
        required.extend(separators[edge] for edge in comparisons)
        required.extend(spanning[anchor])
        classes.append(tuple(members))
    return result()


def check(subjects, pairs, classes):
    """Check a claimed full selected partition against all supplied pair facts.

    Classes may be unordered but cannot omit or repeat a subject. All input
    proofs are checked, including contradictions outside a spanning subset.
    """
    planned = plan(subjects, pairs)
    groups = []
    for group in classes:
        if isinstance(group, (str, bytes)):
            raise ValueError("a partition class must be an explicit iterable of keys")
        members = tuple(group)
        if (not members or any(type(key) is not str for key in members) or
                len(set(members)) != len(members)):
            raise ValueError("partition class is empty or repeats a subject")
        groups.append(tuple(sorted(members)))
    flat = [key for group in groups for key in group]
    if (len(flat) != len(set(flat)) or
            sorted(flat) != list(planned["selected_members"]) or
            planned["status"] != "COMPLETE" or
            tuple(sorted(groups)) != planned["classes"]):
        raise ValueError("classes lack the complete selected equivalence and separation proofs")
    return planned
