"""64-Maze Blitz solver: hybrid bitboard bidirectional BFS + cell BFS.

Entry for the make.fun 64-Maze Blitz bounty (fastest Python solver).
Reads one batch file from /input/<id>.in, writes answers to
/output/<id>.out (falls back to stdin/stdout when /input is absent).

Bitboard path: the whole grid is one Python big int (stride C+1, the
padding column absorbs left/right wrap). BFS layers expand with four
shifts. The grid graph is bipartite, so layer d+1 only has to exclude
layer d-1 -- no cumulative visited mask. Both ends expand in strict
alternation; a meeting is detected against the other side's current or
previous layer, choosing which by colour parity (one AND per layer).
The bit order is flipped when S sits in the first half so frontiers
start at low bit positions.

Cell path: plain level BFS over a padded bytearray, used for large
low-density corridor mazes (perfect/serpentine), where the answer is
thousands of layers and a bitboard layer costs more than a cell step.
"""

import os
import sys

_TRANS = bytes.maketrans(b".#SE", b"1011")


def _cell_bfs(r, c, rows):
    w = c + 2
    grid = bytearray(b"#" * w)
    for row in rows:
        grid += b"#"
        grid += row
        grid += b"#"
    grid += b"#" * w
    s = grid.find(83)  # 'S'
    e = grid.find(69)  # 'E'
    grid[s] = 35
    q = [s]
    d = 0
    while q:
        d += 1
        nq = []
        ap = nq.append
        for u in q:
            v = u - 1
            if grid[v] != 35:
                if v == e:
                    return d
                grid[v] = 35
                ap(v)
            v = u + 1
            if grid[v] != 35:
                if v == e:
                    return d
                grid[v] = 35
                ap(v)
            v = u - w
            if grid[v] != 35:
                if v == e:
                    return d
                grid[v] = 35
                ap(v)
            v = u + w
            if grid[v] != 35:
                if v == e:
                    return d
                grid[v] = 35
                ap(v)
        q = nq
    return -1


def _bitboard_bfs(r, c, joined):
    total = len(joined)
    w = c + 1
    s_idx = joined.find(b"S")
    e_idx = joined.find(b"E")
    s_color = (s_idx // w + s_idx % w) & 1
    e_color = (e_idx // w + e_idx % w) & 1
    if s_idx * 2 < total:
        open_mask = int(joined[::-1].translate(_TRANS), 2)
        fa = 1 << s_idx
        fb = 1 << e_idx
    else:
        open_mask = int(joined.translate(_TRANS), 2)
        fa = 1 << (total - 1 - s_idx)
        fb = 1 << (total - 1 - e_idx)
    pa = pb = 0
    da = db = 0
    best = 1 << 30
    while fa and fb:
        if da + db >= best:
            break
        na = ((fa << 1) | (fa >> 1) | (fa << w) | (fa >> w)) & open_mask & ~pa
        da += 1
        if (s_color + da - e_color - db) & 1 == 0:
            if na & fb and da + db < best:
                best = da + db
        elif na & pb and da + db - 1 < best:
            best = da + db - 1
        pa, fa = fa, na
        if not fa or da + db >= best:
            break
        nb = ((fb << 1) | (fb >> 1) | (fb << w) | (fb >> w)) & open_mask & ~pb
        db += 1
        if (e_color + db - s_color - da) & 1 == 0:
            if nb & fa and da + db < best:
                best = da + db
        elif nb & pa and da + db - 1 < best:
            best = da + db - 1
        pb, fb = fb, nb
    return best if best < 1 << 30 else -1


def solve(data):
    lines = data.split(b"\n")
    t = int(lines[0])
    idx = 1
    out = []
    ap = out.append
    for _ in range(t):
        head = lines[idx].split()
        idx += 1
        r = int(head[0])
        c = int(head[1])
        rows = lines[idx:idx + r]
        idx += r
        joined = b"0".join(rows)
        cells = r * c
        # Large corridor mazes (density ~0.5, answers in the thousands)
        # are faster cell by cell; everything else goes bitboard.
        if cells >= 2500 and joined.count(b"#") * 100 >= cells * 43:
            ap(str(_cell_bfs(r, c, rows)))
        else:
            ap(str(_bitboard_bfs(r, c, joined)))
    return "\n".join(out) + "\n"


def main():
    in_dir = "/input"
    name = None
    if os.path.isdir(in_dir):
        for entry in os.listdir(in_dir):
            if entry.endswith(".in"):
                name = entry
                break
    if name is not None:
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join("/output", out_name), "w") as fh:
            fh.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()

# Hybrid bitboard bidirectional BFS + cell BFS solver (see README).
