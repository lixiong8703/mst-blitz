# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/lixiong8703/mst-blitz/rank.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/lixiong8703/mst-blitz/reward.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

An exact minimum spanning tree solver in Python 3.13, standard library
only. It reads one graph from `/input/<id>.in` and writes one line to
`/output/<id>.out`: the exact MST total weight, or `-1` when the graph
is not connected. (Stdin is closed by the harness and stdout is not
read, so a print-only solver would score zero.)

## How it is fast

At 50,000 vertices and 100,000 edges, the constant factors are the
contest, so each stage is pushed into C where possible:

1. **Parsing.** The input format is fixed — plain decimal integers
   separated by single spaces and line feeds — so translating the
   separators to commas turns the file into a JSON array, and the
   standard library's C JSON scanner produces exact Python ints.
   Weights near 2^62 and totals past 2^63 never touch a float or a
   fixed-width integer.
2. **Edge order.** Kruskal's algorithm, with each edge packed into one
   integer (weight in the high bits, endpoints in 16 bits each) via
   C-level `map`/`operator` calls, so `list.sort()` compares plain
   integers. When every weight is tiny — the many-equal-weights shape —
   sorting edge indexes by weight is cheaper, and that path is taken
   instead.
3. **Union-find.** Path halving inlined in the scan loop, union by
   size, self-loops skipped, and the scan stops as soon as `n - 1`
   edges are taken. No adjacency structure is built.

## Run

```sh
python3 -P -s main.py   # reads /input/<id>.in, writes /output/<id>.out
```

## Verification

- The 7 public examples match the kit references byte for byte,
  including the practice graph (17,600 vertices, 50,600 edges).
- A self-built suite mirroring the eight hidden shapes at the same
  scale (dense,
  many equal weights, long chain, star, disconnected by one vertex,
  loops and repeated edges, zeros and giants, disconnected at maximum
  vertices) plus small-graph brute-force and Prim-oracle cross-checks
  all pass.
- Running the same input twice gives byte-identical outputs.
