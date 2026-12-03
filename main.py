# Checkers: negamax alpha-beta with capture quiescence, a fixed node budget.
import json, os, urllib.request

ENV = os.environ["MAKEFUN_ENV_URL"]
LIMIT = 10000
R = [i // 4 for i in range(32)]
F = [i % 4 * 2 + R[i] % 2 for i in range(32)]
IDX = {(F[i], R[i]): i for i in range(32)}
D = [(1, 1), (-1, 1), (1, -1), (-1, -1)]
ST = [[IDX.get((F[i] + x, R[i] + y), 32) for x, y in D] for i in range(32)]
JP = [[IDX.get((F[i] + 2 * x, R[i] + 2 * y), 32) for x, y in D] for i in range(32)]
JM = {(i, JP[i][d]): ST[i][d] for i in range(32) for d in range(4) if JP[i][d] < 32}
OWN, EN, FW, KR = ((1, 2), (3, 4)), ((3, 4), (1, 2)), ((0, 1), (2, 3)), (7, 0)
VAL = (0, 100, 130, -100, -130)
nodes = 0


class Stop(Exception): pass


def jump(b, s, king, side, path, out):
    ext = 0
    for d in range(4) if king else FW[side]:
        m, l = ST[s][d], JP[s][d]
        if b[m] in EN[side] and not b[l]:
            ext = 1
            c, b[m] = b[m], 0
            p = path + (l,)
            if not king and R[l] == KR[side]:
                out.append(p)
            else:
                jump(b, l, king, side, p, out)
            b[m] = c
    if not ext and len(path) > 1:
        out.append(path)


def gen(b, side):
    caps, steps = [], []
    for s in range(32):
        p = b[s]
        if p in OWN[side]:
            b[s] = 0
            jump(b, s, p % 2 == 0, side, (s,), caps)
            b[s] = p
            steps += [(s, ST[s][d]) for d in range(4) if (p % 2 == 0 or d in FW[side]) and not b[ST[s][d]]]
    return (caps, True) if caps else (steps, False)


def make(b, mv):
    nb = b[:]
    p = nb[mv[0]]
    nb[mv[0]] = 0
    for a, c in zip(mv, mv[1:]):
        if (a, c) in JM:
            nb[JM[a, c]] = 0
    e = mv[-1]
    nb[e] = p + 1 if p == 1 and R[e] == 7 or p == 3 and R[e] == 0 else p
    return nb


def ev(b, side):
    s = sum(VAL[p] + (4 * R[i] if p == 1 else 4 * R[i] - 28 if p == 3 else 0) for i, p in enumerate(b[:32]) if p)
    return s if side == 0 else -s


def neg(b, side, depth, a, bt, nc):
    global nodes
    nodes += 1
    if nodes > LIMIT:
        raise Stop
    if nc >= 40:
        return 0
    moves, cap = gen(b, side)
    if not moves:
        return -9999
    if depth <= 0 and not cap:
        return ev(b, side)
    best = -9999
    for mv in sorted(moves, key=lambda m: -len(m)):
        v = -neg(make(b, mv), 1 - side, depth - 1, -bt, -a, 0 if cap else nc + 1)
        if v > best:
            best = v
            a = max(a, v)
            if a >= bt:
                break
    return best


def pick(b, side, nc):
    global nodes
    moves, cap = gen(b, side)
    best = moves[0]
    if len(moves) < 2:
        return best
    nodes = 0
    for depth in range(1, 40):
        order = sorted(moves, key=lambda m: -len(m)) if depth == 1 else [best] + [m for m in moves if m != best]
        try:
            alpha, cand = -9999, None
            for mv in order:
                v = -neg(make(b, mv), 1 - side, depth - 1, -9999, -alpha, 0 if cap else nc + 1)
                if cand is None or v > alpha:
                    alpha, cand = v, mv
            best = cand
        except Stop:
            break
    return best


def parse(pos):
    b = [0] * 32 + [9]
    for i, ch in enumerate(pos.split()[0]):
        b[i] = ".bBwW".index(ch)
    return b


def post(path, body):
    req = urllib.request.Request(ENV + path, json.dumps(body).encode(), {"content-type": "application/json"})
    with urllib.request.urlopen(req) as res:
        return json.load(res)


g = post("/game", {})
while g["status"] != "done":
    if g["status"] != "your_move":
        g = post("/game", {})
        continue
    pos = g["position"]
    mv = pick(parse(pos), 0 if pos.split()[1] == "b" else 1, int(pos.split()[2]))
    mv = "".join("abcdefgh"[F[i]] + str(R[i] + 1) for i in mv)
    if mv not in g["legal_moves"]:
        mv = g["legal_moves"][0]
    g = post("/move", {"game": g["game"], "move": mv})
