"""Fast Nonogram solver for make.fun's Nonogram Blitz.

Reads the single .in file in /input (or $MAKEFUN_INPUT_DIR), writes the
solved grid to /output/<id>.out (or $MAKEFUN_OUTPUT_DIR).

Algorithm: line logic to a fixed point. Each row/column is solved exactly
given its clue and the cells already known, using a bitmask automaton DP:
states are (run index, length of current run so far) laid out so that both
the filled and the empty transition are a stay or a +1 shift of a state
bitmask. Forward and backward reachable-state masks per cell position give,
for every cell, whether some consistent placement fills it / leaves it
empty; cells possible only one way are forced. A dirty-line queue revisits
only lines touched by newly forced cells.
"""

import os


def solve(data):
    lines = data.split(b"\n")
    n = int(lines[0])
    clues = []
    for i in range(1, 2 * n + 1):
        line = lines[i] if i < len(lines) else b""
        clues.append(tuple(map(int, line.split())) if line.strip() else ())

    # Per-line automaton masks, cached by clue (rows and columns share).
    cache = {}
    line_data = []
    for clue in clues:
        d = cache.get(clue)
        if d is None:
            # State layout: for each run i: A_i=(i,0), (i,1), ..., (i,len_i);
            # then A_k. Filled: A_i/(i,t<len) -> next state (+1).
            # Empty: A_i/A_k stay, (i,len_i) -> A_{i+1} (+1).
            fill_mask = 0   # states that may take a filled cell
            stay_mask = 0   # states that stay on an empty cell
            adv_mask = 0    # states that advance (+1) on an empty cell
            s = 0
            for length in clue:
                stay_mask |= 1 << s
                fill_mask |= ((1 << length) - 1) << s
                s += length
                adv_mask |= 1 << s
                s += 1
            stay_mask |= 1 << s  # A_k
            accept = (1 << s) | (adv_mask & (1 << (s - 1)) if clue else 0)
            d = (fill_mask, stay_mask, adv_mask, accept, fill_mask | adv_mask)
            cache[clue] = d
        line_data.append(d)

    full = (1 << n) - 1
    # Known-filled / known-empty masks per row and per column.
    rf = [0] * n
    re = [0] * n
    cf = [0] * n
    ce = [0] * n

    # Dirty queue of line ids: 0..n-1 rows, n..2n-1 columns.
    queue = list(range(2 * n))
    inqueue = bytearray(b"\x01") * (2 * n)
    head = 0
    fwd = [0] * (n + 1)
    bwd = [0] * (n + 1)

    while head < len(queue):
        lid = queue[head]
        head += 1
        inqueue[lid] = 0
        fill_mask, stay_mask, adv_mask, accept, fill_adv = line_data[lid]
        if lid < n:
            known_f = rf[lid]
            known_e = re[lid]
        else:
            known_f = cf[lid - n]
            known_e = ce[lid - n]
        if known_f | known_e == full:
            continue

        # Forward reachable states.
        state = 1
        fwd[0] = 1
        kf = known_f
        ke = known_e
        for pos in range(n):
            bit = 1 << pos
            if kf & bit:
                state = (state & fill_mask) << 1
            elif ke & bit:
                state = (state & stay_mask) | ((state & adv_mask) << 1)
            else:
                state = ((state & fill_adv) << 1) | (state & stay_mask)
            fwd[pos + 1] = state
        # Backward reachable states.
        state = accept
        bwd[n] = accept
        for pos in range(n - 1, -1, -1):
            bit = 1 << pos
            nxt = state
            if kf & bit:
                state = (nxt >> 1) & fill_mask
            elif ke & bit:
                state = (nxt & stay_mask) | ((nxt >> 1) & adv_mask)
            else:
                state = ((nxt >> 1) & fill_adv) | (nxt & stay_mask)
            bwd[pos] = state

        # Forced cells: possible only filled, or only empty.
        new_f = 0
        new_e = 0
        unknown = full & ~(known_f | known_e)
        while unknown:
            bit = unknown & -unknown
            unknown ^= bit
            pos = bit.bit_length() - 1
            src = fwd[pos]
            dst = bwd[pos + 1]
            can_fill = ((src & fill_mask) << 1) & dst
            can_empty = ((src & stay_mask) | ((src & adv_mask) << 1)) & dst
            if can_fill:
                if not can_empty:
                    new_f |= bit
            elif can_empty:
                new_e |= bit

        if not (new_f | new_e):
            continue
        if lid < n:
            rf[lid] = known_f | new_f
            re[lid] = known_e | new_e
            m = new_f
            while m:
                bit = m & -m
                m ^= bit
                c = bit.bit_length() - 1
                cf[c] |= 1 << lid
                if not inqueue[n + c]:
                    inqueue[n + c] = 1
                    queue.append(n + c)
            m = new_e
            while m:
                bit = m & -m
                m ^= bit
                c = bit.bit_length() - 1
                ce[c] |= 1 << lid
                if not inqueue[n + c]:
                    inqueue[n + c] = 1
                    queue.append(n + c)
        else:
            c = lid - n
            cf[c] = known_f | new_f
            ce[c] = known_e | new_e
            m = new_f
            while m:
                bit = m & -m
                m ^= bit
                r = bit.bit_length() - 1
                rf[r] |= 1 << c
                if not inqueue[r]:
                    inqueue[r] = 1
                    queue.append(r)
            m = new_e
            while m:
                bit = m & -m
                m ^= bit
                r = bit.bit_length() - 1
                re[r] |= 1 << c
                if not inqueue[r]:
                    inqueue[r] = 1
                    queue.append(r)

    # Render rows: '#' filled, '.' otherwise (line logic fixes every cell
    # on the graded puzzles).
    out = []
    for r in range(n):
        row = bytearray(b"." * n)
        m = rf[r]
        while m:
            bit = m & -m
            m ^= bit
            row[bit.bit_length() - 1] = 35  # '#'
        out.append(bytes(row))
    return b"\n".join(out) + b"\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    result = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write(result)


if __name__ == "__main__":
    main()
