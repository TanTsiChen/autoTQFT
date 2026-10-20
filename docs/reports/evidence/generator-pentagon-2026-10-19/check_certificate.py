"""Separate endpoint-based replay; imports no certificate producer."""
import json
from pathlib import Path
import sys


def leaves(t):
    if type(t) is int:
        return [t]
    assert isinstance(t, list) and len(t) == 2
    return leaves(t[0]) + leaves(t[1])


def sites(t):
    if isinstance(t, int):
        return []
    return [leaves(t)] + sites(t[0]) + sites(t[1])


def adjacent(a, b):
    if isinstance(a, int) or isinstance(b, int):
        return False
    if a[0] == b[0] and adjacent(a[1], b[1]):
        return True
    if a[1] == b[1] and adjacent(a[0], b[0]):
        return True
    return (isinstance(a[0], list) and isinstance(b[1], list)
            and a[0][0] == b[0] and a[0][1] == b[1][0] and a[1] == b[1][1])


def check(r):
    vertices, edges = r["vertices"], r["edges"]
    assert len(vertices) == 14 and len({str(t) for t in vertices}) == 14
    assert all(leaves(t) == list(range(5)) for t in vertices)
    expected = {(i, j) for i, a in enumerate(vertices) for j, b in enumerate(vertices)
                if adjacent(a, b)}
    assert len(expected) == 21 and expected == set(map(tuple, edges))

    def path(word):
        result = []
        for e in word:
            assert 1 <= abs(e) <= len(edges)
            a, b = edges[abs(e) - 1][::1 if e > 0 else -1]
            if result:
                assert result[-1] == a
            else:
                result.append(a)
            result.append(b)
        return result

    faces = {}
    for item in r["premises"] + [{"interval": r["target_face"], "word": r["target_word"]}]:
        i, j = item["interval"]
        assert 0 <= i < j <= 4 and (i, j) != (0, 4)
        cycle = path(item["word"])
        members = {k for k, t in enumerate(vertices) if list(range(i, j + 1)) in sites(t)}
        assert cycle[0] == cycle[-1] and set(cycle[:-1]) == members
        assert len(cycle) == len(members) + 1
        assert (i, j) not in faces
        faces[(i, j)] = cycle[:-1]
    assert len(faces) == 9
    target_name = tuple(r["target_face"])
    assert target_name == (0, 1)
    boundary = path(r["target_word"])
    used = set()
    for step in r["derivation"]:
        face = tuple(step["face"])
        assert face != target_name and face not in used
        used.add(face)
        assert path(step["before"]) == boundary
        p = step["position"]
        a, b = boundary[p:p + 2]
        cycle = faces[face]
        k = cycle.index(a)
        direction = -1 if cycle[(k + 1) % len(cycle)] == b else 1
        assert cycle[(k - direction) % len(cycle)] == b
        alternate = [cycle[(k + direction * n) % len(cycle)] for n in range(len(cycle))]
        assert alternate[0] == a and alternate[-1] == b
        sequence = boundary[:p] + alternate + boundary[p + 2:]
        reduced = []
        for node in sequence:
            if len(reduced) >= 2 and reduced[-2] == node:
                reduced.pop()
            else:
                reduced.append(node)
        recorded = path(step["after"])
        assert reduced == recorded or (not recorded and len(reduced) == 1)
        boundary = reduced
    assert len(boundary) == 1 and len(used) == 8
    return {"checked": "ordered path implication only", "premises": len(used)}


if __name__ == "__main__":
    print(json.dumps(check(json.loads(Path(sys.argv[1]).read_text()))))
