import os

# Byte -> '0'/'1' table for building the bitset open-mask: walls and the
# newline at each row end become 0 (the newline bit stops left/right
# wrap), every open cell becomes 1.
_BITS = bytes(49 if c in b".SE" else 48 for c in range(256))


def _bitset(chunk, width, start, goal, manhattan):
    """Level-by-level BFS over one big int, one bit per byte of chunk.

    Returns the distance, -1 if unreachable, or None to fall back to the
    bidirectional search (level cap hit or frontier gone corridor-thin).
    Bit order is reversed (first byte is the most significant bit), which
    is fine because expansion is symmetric.
    """
    open_mask = int(chunk.translate(_BITS), 2)
    top = len(chunk) - 1
    frontier = 1 << (top - start)
    goal_bit = 1 << (top - goal)
    # Track the still-unreached open cells and xor each new frontier out
    # of it: far cheaper per level than masking with ~visited, whose
    # negation rebuilds a full-size int every step.
    unreached = open_mask ^ frontier
    cap = int(1.9 * manhattan) + 40
    level = 0
    while True:
        frontier = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << width)
            | (frontier >> width)
        ) & unreached
        level += 1
        if frontier & goal_bit:
            return level
        if not frontier:
            return -1
        if level >= cap:
            return None
        # Corridor-thin frontier at an early checkpoint, still far from
        # the goal in Manhattan terms: the path is winding far beyond
        # the cap's promise, so hand over to the bidirectional search.
        # Checking only at checkpoints avoids aborting when the frontier
        # naturally thins as it converges on E.
        if level in (64, 192) and level * 2 < manhattan and frontier.bit_count() <= 10:
            return None
        unreached ^= frontier


def _bidir(chunk, width, start, goal):
    """Bidirectional BFS, expanding the smaller frontier one level at a
    time, over a bytearray padded with a wall row top and bottom (the
    newline bytes block left/right wrap).  Cells visited from S are
    marked 1, from E marked 2; open unvisited bytes are all > 35 ('#'),
    walls are 35 and newlines 10.

    On first contact with the other side's territory the exact distance
    of the contacted cell is recovered from the stored frontier levels,
    giving an exact candidate path; the search then continues until the
    two frontier depths prove no shorter path can still appear.
    """
    grid = bytearray(b"#" * width)
    grid += chunk
    grid += b"#" * width
    s = start + width
    e = goal + width
    grid[s] = 1
    grid[e] = 2
    fa = [s]
    fb = [e]
    hist_a = [fa]
    hist_b = [fb]
    da = 0
    db = 0
    best = 1 << 30
    w = width
    g = grid
    while fa and fb and da + db + 1 < best:
        if len(fa) <= len(fb):
            nf = []
            append = nf.append
            upper = da + 1 + db
            for x in fa:
                n = x - 1
                v = g[n]
                if v > 35:
                    g[n] = 1
                    append(n)
                elif v == 2 and upper < best:
                    for d, lvl in enumerate(hist_b):
                        if n in lvl:
                            cand = da + 1 + d
                            if cand < best:
                                best = cand
                            break
                n = x + 1
                v = g[n]
                if v > 35:
                    g[n] = 1
                    append(n)
                elif v == 2 and upper < best:
                    for d, lvl in enumerate(hist_b):
                        if n in lvl:
                            cand = da + 1 + d
                            if cand < best:
                                best = cand
                            break
                n = x - w
                v = g[n]
                if v > 35:
                    g[n] = 1
                    append(n)
                elif v == 2 and upper < best:
                    for d, lvl in enumerate(hist_b):
                        if n in lvl:
                            cand = da + 1 + d
                            if cand < best:
                                best = cand
                            break
                n = x + w
                v = g[n]
                if v > 35:
                    g[n] = 1
                    append(n)
                elif v == 2 and upper < best:
                    for d, lvl in enumerate(hist_b):
                        if n in lvl:
                            cand = da + 1 + d
                            if cand < best:
                                best = cand
                            break
            fa = nf
            hist_a.append(fa)
            da += 1
        else:
            nf = []
            append = nf.append
            upper = db + 1 + da
            for x in fb:
                n = x - 1
                v = g[n]
                if v > 35:
                    g[n] = 2
                    append(n)
                elif v == 1 and upper < best:
                    for d, lvl in enumerate(hist_a):
                        if n in lvl:
                            cand = db + 1 + d
                            if cand < best:
                                best = cand
                            break
                n = x + 1
                v = g[n]
                if v > 35:
                    g[n] = 2
                    append(n)
                elif v == 1 and upper < best:
                    for d, lvl in enumerate(hist_a):
                        if n in lvl:
                            cand = db + 1 + d
                            if cand < best:
                                best = cand
                            break
                n = x - w
                v = g[n]
                if v > 35:
                    g[n] = 2
                    append(n)
                elif v == 1 and upper < best:
                    for d, lvl in enumerate(hist_a):
                        if n in lvl:
                            cand = db + 1 + d
                            if cand < best:
                                best = cand
                            break
                n = x + w
                v = g[n]
                if v > 35:
                    g[n] = 2
                    append(n)
                elif v == 1 and upper < best:
                    for d, lvl in enumerate(hist_a):
                        if n in lvl:
                            cand = db + 1 + d
                            if cand < best:
                                best = cand
                            break
            fb = nf
            hist_b.append(fb)
            db += 1
    return best if best != 1 << 30 else -1


def solve(chunk):
    """Shortest S->E path length in one maze (rows joined by '\\n')."""
    nl = chunk.find(10)
    cols = len(chunk) if nl < 0 else nl
    width = cols + 1
    rows = (len(chunk) + 1) // width
    start = chunk.find(83)
    goal = chunk.find(69)
    sr, sc = divmod(start, width)
    er, ec = divmod(goal, width)
    manhattan = abs(sr - er) + abs(sc - ec)
    if manhattan == 1:
        return 1
    walls = chunk.count(35)
    if walls == 0:
        return manhattan
    # S or E walled in on every side: no path.
    for pos, r, c in ((start, sr, sc), (goal, er, ec)):
        if (
            (c == 0 or chunk[pos - 1] == 35)
            and (c == cols - 1 or chunk[pos + 1] == 35)
            and (r == 0 or chunk[pos - width] == 35)
            and (r == rows - 1 or chunk[pos + width] == 35)
        ):
            return -1
    cells = rows * cols
    # Bitset BFS wins on large, low-density mazes whose path is not much
    # longer than Manhattan; everything else goes bidirectional.  The
    # density gate stays at 0.44: at 0.49 (the practice maze) a bitset
    # attempt burns tens of ms before its cap forces a fallback.
    if (
        cells >= 1200
        and manhattan < 1500
        and cells < 900 * manhattan
        and walls * 100 < 44 * cells
    ):
        ans = _bitset(chunk, width, start, goal, manhattan)
        if ans is not None:
            return ans
    return _bidir(chunk, width, start, goal)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = next(n for n in os.listdir(in_dir) if n.endswith(".in"))
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    answers = [str(solve(chunk.strip(b"\n"))) for chunk in data.split(b"\n\n")]
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
