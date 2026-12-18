import os
import sys
from glob import glob

sys.setrecursionlimit(10000)
_STRUCTURE = {}

# bits: value v -> 1 << v ; popcount via int.bit_count (Python 3.8 fallback below)
try:
    (1).bit_count()
    def popcount(x):
        return x.bit_count()
except AttributeError:
    def popcount(x):
        return bin(x).count("1")


def solve_one(n, grid, cons):
    """grid: flat list length n*n (0 empty). cons: list of (a, b) flat idx, grid[a] < grid[b].
    Returns flat solved list."""
    cells = n * n
    full = (1 << (n + 1)) - 2  # bits 1..n
    dom = [full] * cells
    for i, v in enumerate(grid):
        if v:
            dom[i] = 1 << v

    # peers / units depend only on n: cache across the batch
    cached = _STRUCTURE.get(n)
    if cached is None:
        peers = []
        for i in range(cells):
            r, c = divmod(i, n)
            p = [r * n + cc for cc in range(n) if cc != c]
            p += [rr * n + c for rr in range(n) if rr != r]
            peers.append(p)
        units = []
        for r in range(n):
            units.append([r * n + c for c in range(n)])
        for c in range(n):
            units.append([r * n + c for r in range(n)])
        _STRUCTURE[n] = (peers, units)
    else:
        peers, units = cached

    less_than = [[] for _ in range(cells)]   # i < j for j in less_than[i]
    greater_than = [[] for _ in range(cells)]
    for a, b in cons:
        less_than[a].append(b)
        greater_than[b].append(a)

    # Longest inequality chain ending / starting at each cell -> value bounds.
    # Relax repeatedly (graph is a DAG for solvable puzzles; bounded loops anyway).
    lo_chain = [0] * cells
    hi_chain = [0] * cells
    for _ in range(cells):
        changed = False
        for a, b in cons:
            if lo_chain[b] < lo_chain[a] + 1:
                lo_chain[b] = lo_chain[a] + 1
                changed = True
            if hi_chain[a] < hi_chain[b] + 1:
                hi_chain[a] = hi_chain[b] + 1
                changed = True
        if not changed:
            break
    for i in range(cells):
        lo = lo_chain[i] + 1
        hi = n - hi_chain[i]
        mask = 0
        for v in range(lo, hi + 1):
            mask |= 1 << v
        dom[i] &= mask
        if not dom[i]:
            return None

    def propagate(dom):
        """Arc-consistency + singleton peer elimination + hidden singles.
        Mutates dom; returns False on contradiction."""
        from collections import deque
        queue = deque(range(cells))
        in_q = [True] * cells
        while True:
            while queue:
                i = queue.popleft()
                in_q[i] = False
                di = dom[i]
                if not di:
                    return False
                if di & (di - 1) == 0:  # singleton: remove from peers
                    for p in peers[i]:
                        if dom[p] & di:
                            dom[p] &= ~di
                            if not dom[p]:
                                return False
                            if not in_q[p]:
                                queue.append(p)
                                in_q[p] = True
                # i < j  =>  i <= max(j)-1 ; j >= min(i)+1
                if less_than[i]:
                    min_i = (di & -di).bit_length() - 1
                    for j in less_than[i]:
                        dj = dom[j]
                        nd = dj & (~((1 << (min_i + 1)) - 1))
                        if nd != dj:
                            if not nd:
                                return False
                            dom[j] = nd
                            if not in_q[j]:
                                queue.append(j)
                                in_q[j] = True
                if greater_than[i]:
                    max_i = di.bit_length() - 1
                    keep = (1 << max_i) - 1  # values < max_i
                    for j in greater_than[i]:
                        dj = dom[j]
                        nd = dj & keep
                        if nd != dj:
                            if not nd:
                                return False
                            dom[j] = nd
                            if not in_q[j]:
                                queue.append(j)
                                in_q[j] = True
            # hidden singles in each row/column
            progressed = False
            for unit in units:
                placed = 0
                for i in unit:
                    d = dom[i]
                    if d & (d - 1) == 0:
                        placed |= d
                for v in range(1, n + 1):
                    bit = 1 << v
                    if placed & bit:
                        continue
                    spot = -1
                    cnt = 0
                    for i in unit:
                        if dom[i] & bit:
                            cnt += 1
                            spot = i
                            if cnt > 1:
                                break
                    if cnt == 0:
                        return False
                    if cnt == 1 and dom[spot] != bit:
                        dom[spot] = bit
                        progressed = True
                        if not in_q[spot]:
                            queue.append(spot)
                            in_q[spot] = True
                # naked pairs: two cells in a unit sharing the same 2 values
                # lock those values out of the rest of the unit
                pair_counts = {}
                for i in unit:
                    d = dom[i]
                    if popcount(d) == 2:
                        pair_counts[d] = pair_counts.get(d, 0) + 1
                for d, cnt in pair_counts.items():
                    if cnt == 2:
                        for i in unit:
                            if dom[i] != d and dom[i] & d:
                                dom[i] &= ~d
                                if not dom[i]:
                                    return False
                                progressed = True
                                if not in_q[i]:
                                    queue.append(i)
                                    in_q[i] = True
            if not progressed:
                return True

    def search(dom):
        if not propagate(dom):
            return None
        # MRV: smallest domain > 1, tie-break by degree
        best = -1
        best_size = 99
        best_deg = -1
        for i in range(cells):
            s = popcount(dom[i])
            if s > 1 and (s < best_size or (s == best_size and len(peers[i]) + len(less_than[i]) + len(greater_than[i]) > best_deg)):
                best = i
                best_size = s
                best_deg = len(peers[i]) + len(less_than[i]) + len(greater_than[i])
                if s == 2:
                    # can't do better than 2; keep scanning briefly for degree? stop for speed
                    pass
        if best == -1:
            return [dom[i].bit_length() - 1 for i in range(cells)]
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            res = search(nd)
            if res is not None:
                return res
        return None

    return search(dom)


def solve_text(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    it = iter(nums)
    t = next(it)
    out_lines = []
    for _ in range(t):
        n = next(it)
        k = next(it)
        grid = [next(it) for _ in range(n * n)]
        cons = []
        for _ in range(k):
            r1 = next(it); c1 = next(it); r2 = next(it); c2 = next(it)
            cons.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, grid, cons)
        for r in range(n):
            out_lines.append(" ".join(str(sol[r * n + c]) for c in range(n)))
    return "\n".join(out_lines) + "\n"


def main():
    # Harness mode: /input/<id>.in -> /output/<id>.out
    inputs = sorted(glob("/input/*.in"))
    if inputs:
        os.makedirs("/output", exist_ok=True)
        for path in inputs:
            with open(path, "rb") as f:
                data = f.read()
            result = solve_text(data)
            base = os.path.basename(path)[:-3]  # strip .in
            with open(os.path.join("/output", base + ".out"), "w") as f:
                f.write(result)
        return
    if len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as f:
            data = f.read()
        sys.stdout.write(solve_text(data))
        return
    data = sys.stdin.buffer.read()
    if data.strip():
        sys.stdout.write(solve_text(data))


if __name__ == "__main__":
    main()
