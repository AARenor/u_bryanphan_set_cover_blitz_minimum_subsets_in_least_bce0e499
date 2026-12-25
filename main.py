import os
import sys


def solve(U, subsets):
    full = (1 << U) - 1

    union = 0
    seen = set()
    uniq = []
    for s in subsets:
        union |= s
        if s and s not in seen:
            seen.add(s)
            uniq.append(s)

    if union != full:
        return -1

    n = len(uniq)
    if n == 0:
        return 0

    uniq.sort(key=int.bit_count, reverse=True)
    keep = []
    for s in uniq:
        dominated = False
        for k in keep:
            if s | k == k:
                dominated = True
                break
        if not dominated:
            keep.append(s)
    subsets = keep
    n = len(subsets)

    for s in subsets:
        if s == full:
            return 1

    elem_mask = [0] * U
    for idx, s in enumerate(subsets):
        m = s
        while m:
            b = m & -m
            e = b.bit_length() - 1
            elem_mask[e] |= 1 << idx
            m ^= b

    degree = [elem_mask[e].bit_count() for e in range(U)]
    order = sorted(range(U), key=lambda e: degree[e])
    old_to_new = [0] * U
    for new_e, old_e in enumerate(order):
        old_to_new[old_e] = new_e

    new_subsets = []
    for s in subsets:
        ns = 0
        m = s
        while m:
            b = m & -m
            e = b.bit_length() - 1
            ns |= 1 << old_to_new[e]
            m ^= b
        new_subsets.append(ns)
    subsets = new_subsets
    full = (1 << U) - 1

    elem_mask = [0] * U
    for idx, s in enumerate(subsets):
        m = s
        while m:
            b = m & -m
            e = b.bit_length() - 1
            elem_mask[e] |= 1 << idx
            m ^= b

    max_size = 0
    for s in subsets:
        c = s.bit_count()
        if c > max_size:
            max_size = c

    lb = (U + max_size - 1) // max_size

    sizes = sorted((s.bit_count() for s in subsets), reverse=True)
    total_sz = 0
    lb2 = 0
    for sz in sizes:
        total_sz += sz
        lb2 += 1
        if total_sz >= U:
            break
    if total_sz < U:
        lb2 = n + 1
    if lb2 > lb:
        lb = lb2

    conflict = [0] * U
    for s in subsets:
        m = s
        els = []
        while m:
            b = m & -m
            e = b.bit_length() - 1
            els.append(e)
            m ^= b
        for e in els:
            ce = conflict[e]
            for e2 in els:
                if e2 != e:
                    ce |= 1 << e2
            conflict[e] = ce

    remaining = full
    indep = 0
    while remaining:
        best_e = -1
        best_deg = U + 1
        m = remaining
        while m:
            b = m & -m
            e = b.bit_length() - 1
            m ^= b
            deg = (conflict[e] & remaining).bit_count()
            if deg < best_deg:
                best_deg = deg
                best_e = e
        indep += 1
        remaining &= ~(1 << best_e)
        remaining &= ~conflict[best_e]

    if indep > lb:
        lb = indep

    subset_list = subsets
    full_avail = (1 << n) - 1
    elem_masks = elem_mask
    glob_max = max_size

    sys.setrecursionlimit(100000)

    def dfs(uncovered, avail, slots, _sl=subset_list, _em=elem_masks, _gm=glob_max):
        if uncovered == 0:
            return True
        if slots == 0:
            return False

        rc = uncovered.bit_count()
        if (rc + _gm - 1) // _gm > slots:
            return False

        b = uncovered & -uncovered
        e = b.bit_length() - 1
        ae = _em[e] & avail
        if ae == 0:
            return False

        am = ae
        while am:
            bb = am & -am
            idx = bb.bit_length() - 1
            am ^= bb
            if dfs(uncovered & ~_sl[idx], avail ^ bb, slots - 1):
                return True
        return False

    for k in range(lb, n + 1):
        if dfs(full, full_avail, k):
            return k
    return -1


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')

    files = sorted(os.listdir(input_dir))
    in_name = files[0]
    if in_name.endswith('.in'):
        out_name = in_name[:-3] + '.out'
    else:
        out_name = in_name + '.out'

    with open(os.path.join(input_dir, in_name), 'r') as f:
        data = f.read().split()

    pos = 0
    T = int(data[pos])
    pos += 1
    answers = []

    for _ in range(T):
        U = int(data[pos])
        M = int(data[pos + 1])
        pos += 2
        subsets = []
        for _ in range(M):
            k = int(data[pos])
            pos += 1
            mask = 0
            for _ in range(k):
                e = int(data[pos])
                pos += 1
                mask |= 1 << e
            subsets.append(mask)
        answers.append(str(solve(U, subsets)))

    with open(os.path.join(output_dir, out_name), 'w') as f:
        f.write('\n'.join(answers) + '\n')


main()
