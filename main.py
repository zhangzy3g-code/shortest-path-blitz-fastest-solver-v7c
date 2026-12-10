# Shortest-path bounty entry (Python 3.13, stdlib only, exact ints).
# Edges/heap entries pack into single ints (value << 15 | node); queries
# group by source, duplicates solved once.  Engine by shape: bidirectional
# for few pairs, hub queue, delta-stepping, Dial, else packed-heap.
import gc
import os
import sys
from heapq import heappop as pop, heappush as push

BIG = 1 << 62


def locate():
    if len(sys.argv) >= 3:
        return sys.argv[1], sys.argv[2]
    src_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    dst_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = os.listdir(src_dir)
    except OSError:
        names = []
    cases = [x for x in names if x.endswith(".in")]
    if cases:
        stem = cases[0][:-3]
        return os.path.join(src_dir, cases[0]), os.path.join(dst_dir, stem + ".out")
    return None, None

def emit(ans, keys, outpath):
    if keys is not None:
        ans = list(map(ans.get, keys))
    text = "\n".join(map(str, ans)) + "\n"
    if outpath is None:
        sys.stdout.write(text)
        return
    folder = os.path.dirname(outpath)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder, exist_ok=True)
    with open(outpath, "w", newline="\n") as fh:
        fh.write(text)

def harvest(dist, targets, ans):
    for t, slots in targets.items():
        d = dist[t]
        if d != BIG:
            for slot in slots:
                ans[slot] = d

def heap_run(adj, n, src):
    dist = [BIG] * n; dist[src] = 0; heap = [src]; graph = adj
    while heap:
        x = pop(heap)
        du = x >> 15
        u = x & 32767
        if du != dist[u]:
            continue
        for e in graph[u]:
            nd = du + (e >> 15)
            v = e & 32767
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd << 15) | v)
    return dist

def delta_run(adj, n, src, shift, cap):
    dist = [BIG] * n; dist[src] = 0
    buckets = {0: [src]}; order = [0]; done = 0
    while order:
        bi = pop(order)
        bucket = buckets.get(bi)
        if not bucket:
            continue
        while bucket:
            u = bucket.pop()
            du = dist[u]
            if du >> shift != bi:
                continue
            done += 1
            if done > cap:
                return None
            for e in adj[u]:
                nd = du + (e >> 15)
                v = e & 32767
                if nd < dist[v]:
                    dist[v] = nd
                    nb_i = nd >> shift
                    nb = buckets.get(nb_i)
                    if nb is None:
                        buckets[nb_i] = [v]
                        push(order, nb_i)
                    else:
                        nb.append(v)
    return dist

def pair_search(adj, radj, df, db, s, t):
    seen_f = [s]; seen_b = [t]; df[s] = 0; db[t] = 0
    hf = [s]; hb = [t]; best = BIG
    while hf and hb:
        if (hf[0] >> 15) <= (hb[0] >> 15):
            dist, other, graph, heap, seen = df, db, adj, hf, seen_f
            rival_top = hb[0] >> 15
        else:
            dist, other, graph, heap, seen = db, df, radj, hb, seen_b
            rival_top = hf[0] >> 15
        x = pop(heap)
        du = x >> 15
        u = x & 32767
        if du != dist[u]:
            continue
        if du + rival_top >= best:
            break
        meet = other[u]
        if meet != BIG and du + meet < best:
            best = du + meet
        for e in graph[u]:
            nd = du + (e >> 15)
            v = e & 32767
            old = dist[v]
            if nd < old:
                dist[v] = nd
                push(heap, (nd << 15) | v)
                if old == BIG:
                    seen.append(v)
                meet = other[v]
                if meet != BIG and nd + meet < best:
                    best = nd + meet
    for v in seen_f:
        df[v] = BIG
    for v in seen_b:
        db[v] = BIG
    return -1 if best == BIG else best

def solve():
    gc.disable()
    inpath, outpath = locate()
    if inpath is None:
        raw = sys.stdin.buffer.read()
    else:
        with open(inpath, "rb") as fh:
            raw = fh.read()
    nums = list(map(int, raw.split()))
    if not nums:
        if outpath is not None:
            open(outpath, "w").close()
        return
    n, m, q = nums[0], nums[1], nums[2]
    edge_end = 3 + 3 * m
    tails = nums[3:edge_end:3]
    heads = nums[4:edge_end:3]
    weights = nums[5:edge_end:3]
    max_w = max(weights) if weights else 0
    starts = nums[edge_end:edge_end + 2 * q:2]
    goals = nums[edge_end + 1:edge_end + 2 * q:2]
    del nums, raw

    keys = None
    if q >= 30000:
        keys = [(s << 15) | t for s, t in zip(starts, goals)]
        by_src = {}
        for k in dict.fromkeys(keys):
            s = k >> 15
            grp = by_src.get(s)
            if grp is None:
                by_src[s] = {k & 32767: [k]}
            else:
                grp[k & 32767] = [k]
        ans = {k: -1 for k in keys}
    else:
        by_src = {}
        for qi, (s, t) in enumerate(zip(starts, goals)):
            grp = by_src.get(s)
            if grp is None:
                by_src[s] = {t: [qi]}
            else:
                slots = grp.get(t)
                if slots is None:
                    grp[t] = [qi]
                else:
                    slots.append(qi)
        ans = [-1] * q
    pair_count = sum(len(grp) for grp in by_src.values())
    if m == 0:
        for s, targets in by_src.items():
            slots = targets.get(s)
            if slots is not None:
                for slot in slots:
                    ans[slot] = 0
        emit(ans, keys, outpath)
        return

    if pair_count <= 64 and n >= 3000:
        adj = [[] for _ in range(n)]
        radj = [[] for _ in range(n)]
        for u, v, w in zip(tails, heads, weights):
            adj[u].append((w << 15) | v)
            radj[v].append((w << 15) | u)
        df = [BIG] * n; db = [BIG] * n
        for s, targets in by_src.items():
            for t, slots in targets.items():
                d = 0 if s == t else pair_search(adj, radj, df, db, s, t)
                for slot in slots:
                    ans[slot] = d
        emit(ans, keys, outpath)
        return

    if len(by_src) > 64:
        goal_set = set()
        for grp in by_src.values():
            goal_set.update(grp)
        if len(goal_set) * 2 < len(by_src):
            flipped = {}
            for s, targets in by_src.items():
                for t, slots in targets.items():
                    grp = flipped.get(t)
                    if grp is None:
                        flipped[t] = {s: slots}
                    else:
                        grp[s] = slots
            by_src = flipped
            tails, heads = heads, tails

    mean_w = sum(weights) // m if len(by_src) <= 8 and max_w > 1024 else 0
    adj = [[] for _ in range(n)]
    for u, v, w in zip(tails, heads, weights):
        adj[u].append((w << 15) | v)
    del tails, heads, weights, starts, goals
    fresh = len(by_src) * n <= 2_000_000
    dist = [BIG] * n
    touched = []

    if len(by_src) <= 8 and max_w > 1024:
        max_deg = max(map(len, adj))
        if max_deg * 2 > n:
            cap = 2 * n + 10000
            for s, targets in by_src.items():
                dist = [BIG] * n; dist[s] = 0
                inq = bytearray(n); inq[s] = 1
                queue = [s]; head = 0; done = 0
                while head < len(queue):
                    u = queue[head]
                    head += 1
                    inq[u] = 0
                    done += 1
                    if done > cap:
                        break
                    du = dist[u]
                    for e in adj[u]:
                        nd = du + (e >> 15)
                        v = e & 32767
                        if nd < dist[v]:
                            dist[v] = nd
                            if not inq[v]:
                                inq[v] = 1
                                queue.append(v)
                if done > cap:
                    dist = heap_run(adj, n, s)
                harvest(dist, targets, ans)
            emit(ans, keys, outpath)
            return
        if max_deg <= 64 and (max_w <= 1 << 31 or m * 2 <= n * 3):
            if max_w <= 1 << 31:
                shift = max(8, mean_w.bit_length() - 2)
            else:
                shift = mean_w.bit_length() + 1
            cap = 3 * n + 10000
            for s, targets in by_src.items():
                dist = delta_run(adj, n, s, shift, cap)
                if dist is None:
                    dist = heap_run(adj, n, s)
                harvest(dist, targets, ans)
            emit(ans, keys, outpath)
            return

    if max_w <= 1024:
        size = max_w + 1
        buckets = [[] for _ in range(size)]
        for s, tg in by_src.items():
            full = len(tg) * 8 > n; rem = len(tg); dist[s] = 0
            touched.append(s); buckets[0].append(s); order = [0]
            while order:
                curd = pop(order)
                bucket = buckets[curd % size]
                while bucket:
                    u = bucket.pop()
                    if dist[u] != curd:
                        continue
                    if not full:
                        slots = tg.get(u)
                        if slots is not None:
                            for slot in slots:
                                ans[slot] = curd
                            del tg[u]
                            rem -= 1
                            if rem == 0:
                                break
                    for e in adj[u]:
                        nd = curd + (e >> 15)
                        v = e & 32767
                        old = dist[v]
                        if nd < old:
                            dist[v] = nd
                            if old == BIG:
                                touched.append(v)
                            nb = buckets[nd % size]
                            if not nb:
                                push(order, nd)
                            nb.append(v)
                if not full and rem == 0:
                    for bb in buckets:
                        del bb[:]
                    break
            if full:
                harvest(dist, tg, ans)
            for v in touched:
                dist[v] = BIG
            del touched[:]
        emit(ans, keys, outpath)
        return

    if max_w <= 4_000_000:
        shift = 10 if max_w <= 30000 else 12
        for s, targets in by_src.items():
            if len(targets) * 8 <= n:
                continue
            dist = delta_run(adj, n, s, shift, BIG)
            harvest(dist, targets, ans)
            targets.clear()
        by_src = {s: t for s, t in by_src.items() if t}
        if not by_src:
            emit(ans, keys, outpath)
            return

    for s, targets in by_src.items():
        if fresh:
            dist = [BIG] * n
        dist[s] = 0
        heap = [s]
        full = len(targets) * 8 > n or len(by_src) > 64
        rem = len(targets)
        if not fresh:
            touched.append(s)
        while heap:
            x = pop(heap)
            du = x >> 15
            u = x & 32767
            if du != dist[u]:
                continue
            if not full:
                slots = targets.get(u)
                if slots is not None:
                    for slot in slots:
                        ans[slot] = du
                    del targets[u]
                    rem -= 1
                    if rem == 0:
                        break
            for e in adj[u]:
                nd = du + (e >> 15)
                v = e & 32767
                old = dist[v]
                if nd < old:
                    dist[v] = nd
                    if not fresh and old == BIG:
                        touched.append(v)
                    push(heap, (nd << 15) | v)
        if full:
            harvest(dist, targets, ans)
        if not fresh:
            for v in touched:
                dist[v] = BIG
            del touched[:]
    emit(ans, keys, outpath)


if __name__ == "__main__":
    solve()
