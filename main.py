"""Nonogram Blitz solver: bitmask-automaton line logic to a fixed point.

Reads the single .in file in /input (or $MAKEFUN_INPUT_DIR), writes the
grid to /output/<id>.out (or $MAKEFUN_OUTPUT_DIR). States are (run index,
current run length); filled/empty transitions are a stay or +1 shift of a
state mask. Forward states are stacked, forced cells are detected during
the backward pass, and a dirty-line queue (initially slack-ordered)
revisits only lines touched by newly forced cells.
"""

import os

BITS = tuple(1 << i for i in range(64))
TRANS = str.maketrans("01", ".#")


def _bits(n):
    # Precomputed table covers the common sizes; larger grids (n > 64)
    # build an exact-length table instead of silently truncating slices.
    return BITS if n <= 64 else tuple(1 << i for i in range(n))


def solve(data):
    lines = data.split(b"\n")
    n = int(lines[0])
    # Automaton masks per line, cached by raw clue line. Only adv (run-end)
    # positions need a loop: stay = (adv << 1) | 1; fill is every state bit
    # except adv positions and the final accept-only state.
    cache = {}
    line_data = []
    slacks = []
    for i in range(1, 2 * n + 1):
        raw = lines[i] if i < len(lines) else b""
        d = cache.get(raw)
        if d is None:
            clue = tuple(map(int, raw.split())) if raw.strip() else ()
            adv = 0
            s = 0
            for length in clue:
                s += length
                adv |= 1 << s
                s += 1
            stay = (adv << 1) | 1
            fill = ((1 << (s + 1)) - 1) ^ adv ^ (1 << s)
            accept = (1 << s) | ((1 << (s - 1)) if clue else 0)
            fill_adv = fill | adv
            slack = n - s + 1 if clue else 0
            d = (fill, stay, adv, accept, fill_adv,
                 fill << 1, adv << 1, fill_adv << 1, slack)
            cache[raw] = d
        line_data.append(d)
        slacks.append(d[8])

    full = (1 << n) - 1
    rf = [0] * n  # known-filled / known-empty masks per row ...
    re_ = [0] * n
    cf = [0] * n  # ... and per column
    ce = [0] * n
    bits = _bits(n)
    bits_fwd = bits[:n - 1] if n > 1 else ()
    bits_bwd = bits[n - 1::-1] if n else ()
    last_bit = bits_bwd[-1] if bits_bwd else 0
    queue = sorted(range(2 * n), key=slacks.__getitem__)
    inqueue = bytearray(b"\x01") * (2 * n)
    head = 0
    fwd = []

    while head < len(queue):
        lid = queue[head]
        head += 1
        inqueue[lid] = 0
        fill, stay, adv, accept, fill_adv, fill_nx, adv_nx, fadv_nx, _ = \
            line_data[lid]
        if lid < n:
            known_f, known_e = rf[lid], re_[lid]
        else:
            known_f, known_e = cf[lid - n], ce[lid - n]
        known = known_f | known_e
        if known == full:
            continue

        # Forward reachable states before each cell.
        state = 1
        fwd.append(1)
        for bit in bits_fwd:
            if known & bit:
                if known_f & bit:
                    state = (state << 1) & fill_nx
                else:
                    state = (state & stay) | ((state << 1) & adv_nx)
            else:
                state = ((state << 1) & fadv_nx) | (state & stay)
            fwd.append(state)

        # Backward pass, forced-cell detection merged in.
        new_f = new_e = 0
        dst = accept
        unknown = full & ~known
        for bit in bits_bwd:
            src = fwd.pop()
            if unknown & bit:
                if (src << 1) & dst & fill_nx:
                    if not (((src & stay) | ((src << 1) & adv_nx)) & dst):
                        new_f |= bit
                elif ((src & stay) | ((src << 1) & adv_nx)) & dst:
                    new_e |= bit
            if bit == last_bit:
                break
            if known & bit:
                if known_f & bit:
                    dst = (dst >> 1) & fill
                else:
                    dst = (dst & stay) | ((dst >> 1) & adv)
            else:
                dst = ((dst >> 1) & fill_adv) | (dst & stay)
        if not (new_f | new_e):
            continue

        both = new_f | new_e
        if lid < n:
            rf[lid] = known_f | new_f
            re_[lid] = known_e | new_e
            row_bit = 1 << lid
            m = both
            while m:
                bit = m & -m
                m ^= bit
                c = bit.bit_length() - 1
                if new_f & bit:
                    cf[c] |= row_bit
                else:
                    ce[c] |= row_bit
                if not inqueue[n + c]:
                    inqueue[n + c] = 1
                    queue.append(n + c)
        else:
            c = lid - n
            cf[c] = known_f | new_f
            ce[c] = known_e | new_e
            col_bit = 1 << c
            m = both
            while m:
                bit = m & -m
                m ^= bit
                r = bit.bit_length() - 1
                if new_f & bit:
                    rf[r] |= col_bit
                else:
                    re_[r] |= col_bit
                if not inqueue[r]:
                    inqueue[r] = 1
                    queue.append(r)

    spec = "0%db" % n
    return ("\n".join(format(rf[r], spec)[::-1].translate(TRANS)
                      for r in range(n)) + "\n").encode()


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
