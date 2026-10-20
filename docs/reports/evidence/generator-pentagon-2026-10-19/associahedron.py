"""Experimental noncommutative path certificate; not a category verifier."""

from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
import sys
import time


@lru_cache(None)
def trees(leaves):
    if len(leaves) == 1:
        return leaves
    return tuple((a, b) for k in range(1, len(leaves))
                 for a in trees(leaves[:k]) for b in trees(leaves[k:]))


def rotations(tree):
    if isinstance(tree, int):
        return
    left, right = tree
    if isinstance(left, tuple):
        a, b = left
        yield (a, (b, right))
    for change in rotations(left):
        yield (change, right)
    for change in rotations(right):
        yield (left, change)


def leaf_set(tree):
    if isinstance(tree, int):
        return frozenset([tree])
    return leaf_set(tree[0]) | leaf_set(tree[1])


def clusters(tree):
    if isinstance(tree, int):
        return set()
    return {leaf_set(tree)} | clusters(tree[0]) | clusters(tree[1])


def inverse(word):
    return tuple(-edge for edge in reversed(word))


def reduce_word(word):
    result = []
    for edge in word:
        if result and result[-1] == -edge:
            result.pop()
        else:
            result.append(edge)
    return tuple(result)


def geometry():
    vertices = trees(tuple(range(5)))
    index = {tree: i for i, tree in enumerate(vertices)}
    edges = sorted((i, index[t]) for i, tree in enumerate(vertices)
                   for t in rotations(tree))
    directed = {pair: i + 1 for i, pair in enumerate(edges)}
    directed.update({(b, a): -i - 1 for i, (a, b) in enumerate(edges)})
    faces = {}
    for width in (2, 3, 4):
        for first in range(6 - width):
            interval = frozenset(range(first, first + width))
            nodes = {i for i, tree in enumerate(vertices) if interval in clusters(tree)}
            neighbors = {i: sorted(j for j in nodes if (i, j) in directed) for i in nodes}
            assert len(nodes) in (4, 5) and all(len(js) == 2 for js in neighbors.values())
            cycle = [min(nodes)]
            previous = None
            while True:
                following = next(j for j in neighbors[cycle[-1]] if j != previous)
                if following == cycle[0]:
                    break
                previous = cycle[-1]
                cycle.append(following)
            assert set(cycle) == nodes
            faces[(first, first + width - 1)] = tuple(
                directed[(a, b)] for a, b in zip(cycle, cycle[1:] + cycle[:1]))
    assert len(vertices) == 14 and len(edges) == 21 and len(faces) == 9
    assert Counter(map(len, faces.values())) == {4: 3, 5: 6}
    return vertices, edges, faces


def replacement(face, edge):
    if edge not in face:
        face = inverse(face)
    if edge not in face:
        return None
    pos = face.index(edge)
    rotated = face[pos:] + face[:pos]
    return inverse(rotated[1:])


def find_derivation(target, allowed):
    """Use each other face once; record exact ordered, not abelian, words."""
    seen = set()

    def visit(word, unused):
        if not word:
            return []
        key = word, unused
        if key in seen:
            return None
        seen.add(key)
        options = []
        for name in unused:
            for pos, edge in enumerate(word):
                other = replacement(allowed[name], edge)
                if other is None:
                    continue
                after = reduce_word(word[:pos] + other + word[pos + 1:])
                options.append((len(after), name, pos, after))
        for _, name, pos, after in sorted(options):
            tail = visit(after, tuple(n for n in unused if n != name))
            if tail is not None:
                return [{"face": name, "position": pos,
                         "before": word, "after": after}] + tail
        return None

    return visit(target, tuple(sorted(allowed)))


def replay(target, allowed, steps, edges):
    """Check each replacement and each free cancellation without searching."""
    word = target
    used = set()

    def endpoints(signed):
        pair = edges[abs(signed) - 1]
        return pair if signed > 0 else pair[::-1]

    def path(w):
        if not w:
            return None
        pairs = list(map(endpoints, w))
        if any(a[1] != b[0] for a, b in zip(pairs, pairs[1:])):
            raise ValueError("noncomposable word")
        return pairs[0][0], pairs[-1][1]

    for step in steps:
        name = tuple(step["face"])
        if name not in allowed or name in used or tuple(step["before"]) != word:
            raise ValueError("wrong or repeated premise")
        used.add(name)
        pos = step["position"]
        other = replacement(allowed[name], word[pos])
        if other is None or path(other) != endpoints(word[pos]):
            raise ValueError("wrong replacement endpoints")
        candidate = word[:pos] + other + word[pos + 1:]
        if path(candidate)[0] != path(candidate)[1]:
            raise ValueError("not a loop")
        word = reduce_word(candidate)
        if tuple(step["after"]) != word:
            raise ValueError("altered reduction")
    if word:
        raise ValueError("target not proved")
    return len(used)


def main():
    started = time.monotonic()
    vertices, edges, faces = geometry()
    target_name = (0, 1)  # P(A tensor B, C, D, E), not an available premise.
    target = faces[target_name]
    allowed = {name: face for name, face in faces.items() if name != target_name}
    steps = find_derivation(target, allowed)
    assert steps is not None
    used = replay(target, allowed, steps, edges)
    # Removing any used face invalidates this certificate. Corrupting a word
    # must also fail. Neither control relies on a recorded success Boolean.
    negatives = 0
    for omitted in allowed:
        try:
            replay(target, {k: v for k, v in allowed.items() if k != omitted}, steps, edges)
        except ValueError:
            negatives += 1
        else:
            raise AssertionError("missing premise accepted")
    changed = [dict(step) for step in steps]
    changed[0]["after"] = tuple(reversed(changed[0]["after"]))
    try:
        replay(target, allowed, changed, edges)
    except ValueError:
        negatives += 1
    else:
        raise AssertionError("changed ordered word accepted")
    result = {
        "status": "checked_finite_noncommutative_path_implication",
        "vertices": vertices, "edges": edges,
        "target_face": target_name, "target_word": target,
        "premises": [{"interval": name, "word": word} for name, word in allowed.items()],
        "derivation": steps, "used_premises": used,
        "adverse_controls": negatives, "seconds": time.monotonic() - started,
        "category_verified": False, "categorical_bridge_formalized": False,
        "trusted_verifier_modified": False, "novelty_assessed": False,
    }
    (Path(sys.argv[1]) / "associahedron-result.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("status", "used_premises", "adverse_controls", "seconds")}))


if __name__ == "__main__":
    main()
