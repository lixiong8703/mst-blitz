"""Exact minimum spanning tree solver, built for speed.

Reads one graph from /input/<id>.in (the only file in /input) and writes
one line to /output/<id>.out: the exact total weight of a minimum
spanning tree, or -1 when the graph is not connected. Without an /input
directory (a local run), stdin is read and stdout written instead.
Python 3.13, standard library only.

Three choices carry the speed, because at 50,000 vertices and 100,000
edges the constant factors are the contest:

1. Parsing. The input format is fixed -- plain decimal integers separated
   by single spaces and line feeds, no signs, no leading zeros -- so the
   whole file becomes a JSON array by translating separators to commas,
   and the standard library's C JSON scanner turns it into a list of
   exact Python ints. That parses several times faster than splitting
   and converting token by token, and weights near 2^62 (and totals past
   2^63) stay exact: nothing ever passes through a float or a fixed
   width integer.

2. Edge order. Kruskal needs edges by ascending weight. Each edge is
   packed into one integer, weight in the high bits and the two
   endpoints in 16 bits each (vertices number under 50,000), built with
   C-level map/operator calls, so list.sort() compares plain integers.
   When every weight is tiny (the many-equal-weights shape), sorting
   edge indexes by weight is cheaper than comparing packed integers
   whose high bits all match, so that shape takes the index path.

3. Union-find. Parent and size lists, path halving inlined in the scan
   loop, union by size, loops skipped, and the scan stops the moment
   n - 1 edges are taken. No adjacency structure is built: on sparse
   graphs building one costs more than Kruskal's whole scan, and even
   the dense hidden shape (390 vertices, about 78,000 edges) is one
   sort plus a scan.
"""

import json
import os
import sys
from itertools import repeat
from operator import lshift, or_

# Translating the two separator bytes to commas turns the fixed input
# format into a JSON array literal: "n m\nu v w\n..." -> "[n,m,u,v,w,...]".
_SEPARATORS = bytes.maketrans(b" \n", b",,")


def parse(data):
    """All integers in the input, as a list, via the C JSON scanner."""
    return json.loads(b"[" + data.translate(_SEPARATORS).rstrip(b",") + b"]")


def kruskal_packed(n, us, vs, ws):
    """MST total (or -1) scanning packed edges in ascending order."""
    edges = list(map(or_, map(or_, map(lshift, ws, repeat(32)),
                                  map(lshift, us, repeat(16))), vs))
    edges.sort()
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for edge in edges:
        u = (edge >> 16) & 65535
        v = edge & 65535
        if u == v:  # a loop never joins a tree
            continue
        ru = parent[u]
        if ru != u:
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            parent[u] = ru
        rv = parent[v]
        if rv != v:
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            parent[v] = rv
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += edge >> 32
            taken += 1
            if taken == need:
                return total
    return -1


def kruskal_indexed(n, m, us, vs, ws):
    """Same scan, edges visited by index order of ascending weight.

    Cheaper when all weights are tiny and mostly equal: the sort then
    compares small cached-range integers instead of packed edges whose
    high bits coincide.
    """
    order = sorted(range(m), key=ws.__getitem__)
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for i in order:
        u = us[i]
        v = vs[i]
        if u == v:
            continue
        ru = parent[u]
        if ru != u:
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            parent[u] = ru
        rv = parent[v]
        if rv != v:
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            parent[v] = rv
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += ws[i]
            taken += 1
            if taken == need:
                return total
    return -1


def solve(data):
    """Exact MST total weight for one graph, or -1 if disconnected."""
    if not data.strip():
        return -1
    nums = parse(data)
    n, m = nums[0], nums[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    if max(ws, default=0) < 1024:
        return kruskal_indexed(n, m, us, vs, ws)
    return kruskal_packed(n, us, vs, ws)


def main():
    names = []
    if os.path.isdir("/input"):
        names = [name for name in os.listdir("/input")
                 if name.endswith(".in")]
    if names:
        name = sorted(names)[0]
        with open(os.path.join("/input", name), "rb") as handle:
            data = handle.read()
        answer = solve(data)
        os.makedirs("/output", exist_ok=True)
        out_path = os.path.join("/output", name[:-3] + ".out")
        with open(out_path, "w") as handle:
            handle.write(str(answer) + "\n")
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(str(solve(data)) + "\n")


if __name__ == "__main__":
    main()
