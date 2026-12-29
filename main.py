"""Maximum flow for many small networks, as fast as plain Python allows.

Method: a preflow wave solver.
  * Saturate every edge out of the source, giving its neighbours excess.
  * Label each vertex with its exact distance to the sink in the residual
    graph (breadth-first search over predecessor lists, stopping as soon as
    every vertex holding excess is labelled).
  * One wave walks the labelled vertices from farthest to nearest; each
    vertex pushes all the excess it can to neighbours one level nearer the
    sink, so excess arriving from many sides moves on in a single step.
  * Re-label and repeat.  A vertex left holding excess after a wave has
    saturated every downhill edge, so its next label is strictly larger;
    excess that can no longer reach the sink is dropped, because no later
    push can make it reachable again (pushes only go downhill, creating
    reverse edges between vertices that already reach the sink).
  * The answer is the excess accumulated at the sink.

Residual capacities live in a dense matrix (at most 80x80): parallel edges
add up in one cell, and a push is two cell updates.  Directed adjacency
lists (out-edges for pushing, in-edges for the breadth-first search) keep
every scan proportional to the number of distinct edges, not vertices
squared; a reverse adjacency entry is added the first time a push creates
residual capacity in the opposite direction.

Parsing: the input is digits, spaces and newlines only, so translating the
separators to commas yields a JSON array of integers, which the standard
library's C scanner reads far faster than splitting and converting token by
token in Python.
"""

import os
from _json import make_scanner


class _ScannerContext:
    # The attribute set json's C scanner reads from its context object.
    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = float
    parse_constant = staticmethod(lambda _value: 0)
    strict = True
    memo = {}


_scan = make_scanner(_ScannerContext())
_SEPARATORS = bytes.maketrans(b" \n", b",,")


def solve(data):
    # A trailing separator becomes a trailing comma; the extra 0 closes the
    # array and is never read (the networks consume exactly their numbers).
    it = _scan((b"[" + data.translate(_SEPARATORS) + b"0]").decode(), 0)[0]
    p = 1
    answers = []
    append = answers.append
    for _ in range(it[0]):
        n = it[p]
        m = it[p + 1]
        source = it[p + 2]
        sink = it[p + 3]
        p += 4
        cap = [[0] * n for _ in range(n)]
        out_adj = [[] for _ in range(n)]
        in_adj = [[] for _ in range(n)]
        end = p + 3 * m
        for u, v, c in zip(it[p:end:3], it[p + 1:end:3], it[p + 2:end:3]):
            if u != v and c:
                row = cap[u]
                if row[v] == 0:
                    out_adj[u].append(v)
                    in_adj[v].append(u)
                row[v] += c
        p = end

        excess = [0] * n
        source_row = cap[source]
        active = []
        for v in out_adj[source]:
            c = source_row[v]
            if c:
                excess[v] = c
                source_row[v] = 0
                if cap[v][source] == 0:
                    out_adj[v].append(source)
                    in_adj[source].append(v)
                cap[v][source] += c
                if v != sink:
                    active.append(v)

        mark = [0] * n
        wave = 0
        while active:
            wave += 1
            # Exact distance to the sink over residual edges, stopping once
            # every active vertex is labelled: all levels below the highest
            # active level are complete by then, which is all a wave needs.
            level = [-1] * n
            level[sink] = 0
            order = [sink]
            head = 0
            remaining = len(active)
            for a in active:
                mark[a] = wave
            while head < len(order) and remaining:
                x = order[head]
                head += 1
                next_level = level[x] + 1
                for u in in_adj[x]:
                    if level[u] < 0 and cap[u][x]:
                        level[u] = next_level
                        order.append(u)
                        if mark[u] == wave:
                            remaining -= 1
            # The wave: farthest first, so a vertex forwards everything it
            # received from farther vertices in the same pass.
            for u in reversed(order):
                held = excess[u]
                if held and u != sink:
                    downhill = level[u] - 1
                    row = cap[u]
                    for v in out_adj[u]:
                        if level[v] == downhill:
                            c = row[v]
                            if c:
                                sent = held if held < c else c
                                row[v] = c - sent
                                back = cap[v]
                                if back[u] == 0:
                                    out_adj[v].append(u)
                                    in_adj[u].append(v)
                                back[u] += sent
                                excess[v] += sent
                                held -= sent
                                if not held:
                                    break
                    excess[u] = held
            active = [u for u in order if excess[u] and u != sink]
        append(excess[sink])
    return answers


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(input_dir)[0]
    with open(os.path.join(input_dir, name), "rb") as handle:
        data = handle.read()
    answers = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(output_dir, out_name), "w") as handle:
        handle.write("\n".join(map(str, answers)))
        if answers:
            handle.write("\n")


if __name__ == "__main__":
    main()
