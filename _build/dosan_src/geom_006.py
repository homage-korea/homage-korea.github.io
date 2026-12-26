# No.006 방패연 — 도안 좌표(mm, 연 윗변 가운데 = (0,0), 아래로 +)
# 조각: 몸통(하늘색, 가운데 방구멍은 비움) · 꼭지 동그라미·아래 모서리(빨강, 위에 올림) · 살 선(노랑, 맨 위)
import math

def _rrect(x0, x1, y0, y1, r):
    P = []
    for (cx, cy, a0) in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(7):
            a = math.radians(a0 + 90 * k / 6)
            P.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return P

def _circle(cx, cy, r, n=48):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]

BODY = _rrect(-40, 40, 0, 110, 4)          # 80 x 110 mm
HOLE_C, HOLE_R = (0, 58), 12               # 방구멍(비워 둠)
HOLE = _circle(*HOLE_C, HOLE_R)
TOP_C, TOP_R = (0, 20), 11                 # 꼭지 동그라미
TOP = _circle(*TOP_C, TOP_R)
CORNER_L = [(-40, 82), (-12, 110), (-36, 110), (-38.8, 108.8), (-40, 106)]
CORNER_R = [(-x, y) for (x, y) in CORNER_L]

def _to_hole(p, gap=2.5):
    """p 에서 방구멍 쪽으로 가다가 구멍 테두리 gap mm 앞에서 멈춘 점"""
    dx, dy = HOLE_C[0] - p[0], HOLE_C[1] - p[1]; d = math.hypot(dx, dy)
    k = (d - HOLE_R - gap) / d
    return (p[0] + dx * k, p[1] + dy * k)

# 살(대나무 뼈대) 선 — 노랑으로 맨 위에. 방구멍은 건너지 않는다.
STICKS = [
    [(-35, 5), (35, 5)],                                   # 머릿살(윗줄)
    [(-35, 5), _to_hole((-35, 5))], [(35, 5), _to_hole((35, 5))],          # 대각선 위
    [_to_hole((-35, 105)), (-35, 105)], [_to_hole((35, 105)), (35, 105)],  # 대각선 아래
    [(-35, 58), (-HOLE_R - 2.5, 58)], [(HOLE_R + 2.5, 58), (35, 58)],     # 허릿살(가운데 줄)
]

def scaled(P, s, ox=0, oy=0):
    return [(ox + x * s, oy + y * s) for (x, y) in P]
