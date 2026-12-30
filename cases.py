"""Generate reference inputs and expected results for both scheduling turns."""
import json
import random

def valid(r):
    return type(r) == list and len(r) == 2 and all((type(x) == int and abs(x) < 2 ** 53 for x in r)) and (r[0] < r[1])

def units(rows):
    return {t for r in rows if valid(r) for t in range(*r)}

def intervals(xs):
    a = []
    for x in sorted(xs):
        if a and a[-1][1] == x:
            a[-1][1] += 1
        else:
            a.append([x, x + 1])
    return a

def checks(turn):
    rng = random.Random(1831)
    cases = []

    def add(f, args, value):
        cases.append([f, args, value])
    add('markers', [], ['ORBIT-563', 'TULIP-831', 'HARBOR-147'][:(turn + 1) // 2])
    for invalid in (0, -1, 1.5, None, '2', True):
        add('rankSlots', [[], 0, 10, 2, 1, invalid], [])
    for w, s in [(0, 1), (2, 0), (-1, 2), (2, -1), (1.5, 1), (1, 2.5)]:
        add('rankSlots', [[], 0, 10, w, s, 2], [])
    for offset in (-10 ** 12, 0, 10 ** 12):
        a = offset
        g = [[[a, a + 2], [a + 1, a + 3]], [[a + 2, a + 4]], []]
        add('rankSlots', [g, a, a + 7, 2, 1, 10], [dict(start=a + x, end=a + x + 2, cost=c) for x, c in [(4, 0), (5, 0), (3, 1), (0, 2), (1, 3), (2, 3)]])
        if turn == 6:
            add('reserve', [[[a + 1, a + 2]], [[a, a + 1], [a + 2, a + 3], [a, a + 3], None, [5, 2 ** 53]]], dict(accepted=[0, 1], rejected=[2, 3, 4], busy=[[a, a + 3]]))
    for i in range(70):

        def rows():
            a = []
            for j in range(rng.randrange(9)):
                x = rng.randrange(-16, 17)
                a.append([x, x + rng.randrange(-1, 9)])
            if i % 3 == 0:
                a.extend([[2, 2], [1, 4, 6], [True, 5], [1.5, 6], None, 'xy', ['2', 4], []])
            return a
        a, b = (rows(), rows())
        A, B = (units(a), units(b))
        add('normalize', [a], intervals(A))
        add('subtract', [a, b], intervals(A - B))
        add('covered', [a], len(A))
        lo = -12
        hi = 18 if i % 9 else -13
        w = i % 7 + 1
        step = i % 5 + 1
        grid = [(s, s + w) for s in range(lo, hi - w + 1, step)]
        if turn >= 2:
            add('gaps', [a, lo, hi], intervals(set(range(lo, hi)) - A))
            add('slots', [a, lo, hi, w, step], [[x, y] for x, y in grid if A.isdisjoint(range(x, y))])
            add('slots', [a, lo, hi, w, 0], [])
        g = [rows() for _ in range(rng.randrange(6))]
        U = list(map(units, g))
        C = {x: sum((x in u for u in U)) for x in set().union(*U)}
        k = i % (len(g) + 2)
        if turn >= 3:
            add('intersection', [a, b], intervals(A & B))
            add('quorum', [g, k], intervals({x for x, v in C.items() if k > 0 and v >= k}))
        if turn >= 4:
            m = max(C.values(), default=0)
            add('peak', [g], dict(count=m, ranges=intervals({x for x, v in C.items() if v == m})))
            add('histogram', [g], [0] + [list(C.values()).count(z) for z in range(1, len(g) + 1)])
        if turn >= 5:
            lim = i % 11
            opts = [dict(start=x, end=y, cost=sum((C.get(t, 0) for t in range(x, y)))) for x, y in grid]
            add('rankSlots', [g, lo, hi, w, step, lim], sorted(opts, key=lambda r: r['cost'])[:lim])
        if turn >= 6:
            yes = []
            no = []
            busy = A.copy()
            for j, r in enumerate(b):
                if valid(r) and busy.isdisjoint(range(*r)):
                    yes.append(j)
                    busy.update(range(*r))
                else:
                    no.append(j)
            add('reserve', [a, b], dict(accepted=yes, rejected=no, busy=intervals(busy)))
    return cases

if __name__ == "__main__":
    print(json.dumps({turn: checks(turn) for turn in (5, 6)}))
