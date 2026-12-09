"""Fastest Python solver for 64-Maze Blitz.

Reads a batch of grid mazes from /input/<id>.in and writes one shortest-path
length per maze to /output/<id>.out (4-directional moves, -1 if unreachable).

Method: bidirectional breadth-first search over a flat grid padded with
walls. Both searches expand level by level, always expanding the smaller
frontier; a single integer array records, per cell, the distance from S
(positive) or from E (negative), so each neighbour costs one grid check and
one distance check. The first meeting found is not assumed optimal: the
search stops only once depth_S + depth_E >= best, which provably means no
undiscovered path can beat the best meeting (any shorter path would have a
cell within both reached depths, whose meeting would already be recorded).
If either frontier empties, E is unreachable from S.
"""

import os
import sys

WALL = 35  # ord('#')
INF = 1 << 30


def solve_maze(rows, R, C):
    W = C + 2
    n = (R + 2) * W
    g = bytearray(b"#" * n)
    s = -1
    e = -1
    base = W + 1
    for r in range(R):
        row = rows[r]
        off = base + r * W
        g[off:off + C] = row
        j = row.find(b"S")
        if j != -1:
            s = off + j
        j = row.find(b"E")
        if j != -1:
            e = off + j
    # dd[v]: 0 unvisited; >0 visited from S, distance dd[v]-1;
    #        <0 visited from E, distance -dd[v]-1.
    # Manhattan distance is a lower bound on every path; once the best
    # meeting equals it, no undiscovered path can beat it.
    manhattan = abs(s // W - e // W) + abs(s % W - e % W)
    dd = [0] * n
    dd[s] = 1
    dd[e] = -1
    fS = [s]
    fE = [e]
    dS = 0
    dE = 0
    best = INF
    while fS and fE:
        if dS + dE >= best or best == manhattan:
            break
        if len(fS) <= len(fE):
            dS += 1
            nd = dS + 1
            nf = []
            ap = nf.append
            for u in fS:
                v = u - 1
                if g[v] != 35:
                    x = dd[v]
                    if x == 0:
                        dd[v] = nd
                        ap(v)
                    elif x < 0:
                        b = dS - x - 1
                        if b < best:
                            best = b
                v = u + 1
                if g[v] != 35:
                    x = dd[v]
                    if x == 0:
                        dd[v] = nd
                        ap(v)
                    elif x < 0:
                        b = dS - x - 1
                        if b < best:
                            best = b
                v = u - W
                if g[v] != 35:
                    x = dd[v]
                    if x == 0:
                        dd[v] = nd
                        ap(v)
                    elif x < 0:
                        b = dS - x - 1
                        if b < best:
                            best = b
                v = u + W
                if g[v] != 35:
                    x = dd[v]
                    if x == 0:
                        dd[v] = nd
                        ap(v)
                    elif x < 0:
                        b = dS - x - 1
                        if b < best:
                            best = b
            fS = nf
        else:
            dE += 1
            nd = -dE - 1
            nf = []
            ap = nf.append
            for u in fE:
                v = u - 1
                if g[v] != 35:
                    x = dd[v]
                    if x == 0:
                        dd[v] = nd
                        ap(v)
                    elif x > 0:
                        b = dE + x - 1
                        if b < best:
                            best = b
                v = u + 1
                if g[v] != 35:
                    x = dd[v]
                    if x == 0:
                        dd[v] = nd
                        ap(v)
                    elif x > 0:
                        b = dE + x - 1
                        if b < best:
                            best = b
                v = u - W
                if g[v] != 35:
                    x = dd[v]
                    if x == 0:
                        dd[v] = nd
                        ap(v)
                    elif x > 0:
                        b = dE + x - 1
                        if b < best:
                            best = b
                v = u + W
                if g[v] != 35:
                    x = dd[v]
                    if x == 0:
                        dd[v] = nd
                        ap(v)
                    elif x > 0:
                        b = dE + x - 1
                        if b < best:
                            best = b
            fE = nf
    return -1 if best == INF else best


def solve_all(data):
    lines = data.split(b"\n")
    T = int(lines[0])
    i = 1
    out = []
    ap = out.append
    for _ in range(T):
        sp = lines[i].split()
        R = int(sp[0])
        C = int(sp[1])
        i += 1
        ap(str(solve_maze(lines[i:i + R], R, C)))
        i += R
    return ("\n".join(out) + "\n").encode()


def main():
    # On the grader the mounts are /input and /output; on the process
    # driver the same mounts are exposed through these variables (their
    # value is the mount's own path inside a container).
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = os.listdir(input_dir)
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(input_dir, name), "rb") as f:
            data = f.read()
        result = solve_all(data)
        os.makedirs(output_dir, exist_ok=True)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        out_path = os.path.join(output_dir, out_name)
        with open(out_path, "wb") as f:
            f.write(result)
        # The grader reads outputs as another user: make it world-readable.
        os.chmod(out_path, 0o644)
    else:
        # Fallback for the listing's sample check (stdin/stdout).
        sys.stdout.write(solve_all(sys.stdin.buffer.read()).decode())


if __name__ == "__main__":
    main()
