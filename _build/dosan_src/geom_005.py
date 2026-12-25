# No.005 복주머니 — 도안 좌표(mm, 주름 맨 위 가운데 = (0,0), 아래로 +)
# 조각: 주름(분홍) · 매듭 띠(노랑) · 몸통(빨강) · 몸통 꽃 점(노랑)
import math

def _catmull(P, n=8, closed=False):
    """점 목록을 부드러운 곡선 점으로"""
    out = []
    m = len(P)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = P[(i - 1) % m] if closed else P[max(i - 1, 0)]
        p1 = P[i]; p2 = P[(i + 1) % m]
        p3 = P[(i + 2) % m] if closed else P[min(i + 2, m - 1)]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2*p0[j] - 5*p1[j] + 4*p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3*p1[j] - 3*p2[j] + p3[j]) * t3) for j in range(2)))
    if not closed: out.append(P[-1])
    return out

# 몸통: 매듭 띠 아래(목) → 둥글게 부풀어 → 둥근 바닥
_BODY_L = [(-17, 36), (-31, 47), (-44, 63), (-49, 82), (-46, 101), (-36, 116), (-19, 125), (0, 128)]
_BODY_KEYS = _BODY_L + [(-x, y) for (x, y) in reversed(_BODY_L[:-1])]
BODY = _catmull(_BODY_KEYS, 8, closed=True)

# 주름(입구 천): 목에서 위로 벌어지고 윗변은 물결 4개
def _frill():
    P = [(-17, 31), (-27, 16), (-33, 6)]
    n = 4; x0, x1 = -33, 33; w = (x1 - x0) / n
    for i in range(n):
        for k in range(1, 13):
            t = k / 12
            x = x0 + w * (i + t)
            y = 6 - 6 * math.sin(math.pi * t)
            P.append((x, y))
    P += [(27, 16), (17, 31)]
    return P
FRILL = _frill()
FRILL_LINES = [[(-9, 27), (-14, 8)], [(9, 27), (14, 8)], [(0, 27), (0, 5)]]   # 주름 결(같은 분홍으로 위에)

# 매듭 띠(노랑): 둥근 모서리 띠
def _band(x0, x1, y0, y1, r=3.5):
    P = []
    for (cx, cy, a0) in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(7):
            a = math.radians(a0 + 90 * k / 6)
            P.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return P
BAND = _band(-23, 23, 28, 39)

# 몸통 위 꽃(노랑 점): 가운데 1 + 꽃잎 5
FLOWER_C = (0, 84)
FLOWER = [FLOWER_C] + [(FLOWER_C[0] + 11 * math.cos(math.radians(-90 + 72 * i)),
                        FLOWER_C[1] + 11 * math.sin(math.radians(-90 + 72 * i))) for i in range(5)]
FLOWER_R = [4.5] + [5.5] * 5
SIDE_DOTS = [(-30, 100), (30, 100), (-34, 70), (34, 70)]   # 작은 점 4개

def scaled(P, s, ox=0, oy=0):
    return [(ox + x * s, oy + y * s) for (x, y) in P]
