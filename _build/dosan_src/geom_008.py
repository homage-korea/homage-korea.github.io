# No.008 펭귄 — 도안 좌표(mm, 머리 꼭대기 가운데 = (0,0), 아래로 +)
# 조각: 몸통·날개(남색, 배·얼굴 자리는 비움) · 눈(남색 점) · 배·얼굴(흰색) · 부리·발(주황, 위에 올림)
# 일반적인 펭귄 모양(모자·고글·옷 없음 — 특정 캐릭터와 닮지 않게)
import math
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

def _ring(g):
    g = g.simplify(0.15)
    return [(round(x, 2), round(y, 2)) for x, y in list(g.exterior.coords)[:-1]]

def _circle(cx, cy, r, n=40):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]

def _egg(cx, cy, rx, ry, n=72):
    P = []
    for k in range(n):
        a = 2 * math.pi * k / n - math.pi / 2
        s = math.sin(a); f = 0.78 + 0.22 * (1 + s) / 2      # 위는 좁고 아래는 넓게
        P.append((cx + rx * math.cos(a) * f, cy + ry * s))
    return P

_body = Polygon(_egg(0, 50, 34, 50))
_flL = Polygon([(-27, 46), (-36, 52), (-43, 66), (-45, 80), (-42, 84), (-36, 80), (-29, 70)]).buffer(2.2, join_style=1)
_flR = Polygon([(x * -1, y) for x, y in _flL.exterior.coords])
BODY = _ring(unary_union([_body, _flL, _flR]).buffer(2.5, join_style=1).buffer(-2.5, join_style=1))          # 남색 바깥선(몸통+날개)
_belly = unary_union([Polygon(_egg(0, 62.5, 22, 30.5)), Point(-9.5, 29.5).buffer(10.3, 48), Point(9.5, 29.5).buffer(10.3, 48)])
BELLY = _ring(_belly.buffer(0.8).buffer(-0.8))          # 흰색 배·얼굴
EYE_R = 3.6
EYES = [(-9.5, 27.5), (9.5, 27.5)]                       # 남색 눈(지름 7.2mm)
EYE_RINGS = [_circle(x, y, EYE_R) for x, y in EYES]
BEAK = _ring(Polygon([(-7, 35), (7, 35), (1.2, 45.5), (-1.2, 45.5)]).buffer(1.2, join_style=1))   # 주황 부리
FOOT_L = _ring(Polygon(_circle(-12.5, 101.5, 1)).buffer(0).union(Polygon([(x * 1.0, y) for x, y in [
    (-22, 99), (-3, 99), (-4, 104.5), (-8, 106), (-12.5, 104), (-17, 106), (-21, 104.5)]])).buffer(1.0, join_style=1))
FOOT_R = [(-x, y) for x, y in FOOT_L]
ORANGE = [BEAK, FOOT_L, FOOT_R]

def scaled(P, s, ox=0, oy=0):
    return [(ox + x * s, oy + y * s) for (x, y) in P]

if __name__ == "__main__":
    for n in ("BODY", "BELLY", "BEAK", "FOOT_L"):
        P = globals()[n]; xs = [p[0] for p in P]; ys = [p[1] for p in P]
        print(n, len(P), round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1))
    print("belly inside body:", Polygon(BELLY).within(Polygon(BODY)))
    print("eyes inside belly gap:", [Polygon(BELLY).exterior.distance(Point(e)) - EYE_R for e in EYES])
    print("beak-eye gap:", Polygon(BEAK).distance(Point(EYES[0]).buffer(EYE_R)))
    print("white >=5mm:", Polygon(BELLY).buffer(-2.5).geom_type)
    navy = Polygon(BODY).difference(Polygon(BELLY))
    print("navy >=5mm (one piece):", navy.buffer(-2.5).geom_type, "min gap belly-body:", round(Polygon(BODY).exterior.distance(Polygon(BELLY)),2))
