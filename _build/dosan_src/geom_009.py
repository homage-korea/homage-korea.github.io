# No.009 북극곰 — 도안 좌표(mm, 몸통 가운데 = (0,0), 아래로 +)
# 조각: 북극곰 몸(흰색, 옆모습·머리는 왼쪽) · 얼음판(하늘색, 곰 발 아래) · 눈·코(검정, 위에 올림)
# 실제 북극곰 옆모습을 단순하게(옷·모자·표정 없음 — 특정 캐릭터와 닮지 않게)
import math
from shapely.geometry import Polygon, Point, box
from shapely.affinity import scale as _sc, rotate as _rot
from shapely.ops import unary_union

def _ring(g):
    g = g.simplify(0.15)
    return [(round(x, 2), round(y, 2)) for x, y in list(g.exterior.coords)[:-1]]

def _circle(cx, cy, r, n=40):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]

def _ell(cx, cy, rx, ry, ang=0):
    e = _sc(Point(cx, cy).buffer(1, 64), rx, ry)
    return _rot(e, ang, origin=(cx, cy)) if ang else e

def _leg(x, top, bottom, w, tilt=0):
    # 위는 넓고 아래는 둥근 발
    p = Polygon([(x - w/2 - 1.5 + tilt*0.3, top), (x + w/2 + 1.5 + tilt*0.3, top), (x + w/2 + tilt, bottom - w/2), (x - w/2 + tilt, bottom - w/2)])
    return unary_union([p, Point(x + tilt, bottom - w/2).buffer(w/2, 32), _ell(x + tilt - 1.0, bottom - 2.2, w/2 + 1.2, 2.6)])

FLOOR = 36.0                       # 발바닥 높이(얼음판 윗면)
_body = _ell(4, 0, 40, 21)
_hump = _ell(14, -8, 22, 15)       # 어깨 위 둥근 등
_neck = Polygon([(-30, -10), (-24, 13), (-46, 4), (-50, -12)]).buffer(3, join_style=1)
_head = _ell(-49, -14, 13, 10, -8)
_snout = _ell(-62, -10, 9, 6.2, -4)
_ear = Point(-46, -24.5).buffer(4.2, 32)
_tail = Point(44, -6).buffer(4.5, 32)
_legs = [_leg(-26, 6, FLOOR, 13, -2), _leg(-6, 10, FLOOR, 12, 1),
         _leg(18, 8, FLOOR, 13, -1), _leg(37, 4, FLOOR, 12, 1.5)]
_bear = unary_union([_body, _hump, _neck, _head, _snout, _ear, _tail] + _legs)
BEAR = _ring(_bear.buffer(2.0, join_style=1).buffer(-2.0, join_style=1))       # 흰색 바깥선

_ice = Polygon([(-80, FLOOR - 1), (-55, FLOOR - 4), (-30, FLOOR - 2), (-8, FLOOR - 5), (20, FLOOR - 3),
                (48, FLOOR - 5), (72, FLOOR - 2), (78, FLOOR + 6), (70, FLOOR + 14), (30, FLOOR + 16),
                (-20, FLOOR + 15), (-62, FLOOR + 16), (-79, FLOOR + 10)]).buffer(2.5, join_style=1)
ICE = _ring(_ice)                                     # 하늘색 얼음판(곰 발 아래는 곰이 덮음)
ICE_SHOW = _ice.difference(Polygon(BEAR))             # 실제로 하늘색을 채울 곳

EYE = (-52, -16.5); EYE_R = 2.6                       # 검정 눈(지름 5.2mm)
NOSE = _ring(_ell(-66.0, -11.8, 3.5, 2.8))            # 검정 코(주둥이 끝, 위에 올림)
EYE_RING = _circle(EYE[0], EYE[1], EYE_R)
BLACK = [EYE_RING, NOSE]

def scaled(P, s, ox=0, oy=0):
    return [(ox + x * s, oy + y * s) for (x, y) in P]

def show_rings():
    """얼음판에서 실제로 보이는 부분(곰을 뺀 곳)의 바깥 점 목록들"""
    g = ICE_SHOW
    geoms = list(g.geoms) if g.geom_type == "MultiPolygon" else [g]
    return [_ring(x) for x in geoms if x.area > 4]

if __name__ == "__main__":
    for n in ("BEAR", "ICE", "NOSE"):
        P = globals()[n]; xs = [p[0] for p in P]; ys = [p[1] for p in P]
        print(n, len(P), round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1))
    b = Polygon(BEAR)
    print("bear valid", b.is_valid, "white >=5mm:", b.buffer(-2.5).geom_type)
    print("ice show:", ICE_SHOW.geom_type, [round(x.area) for x in (ICE_SHOW.geoms if ICE_SHOW.geom_type=='MultiPolygon' else [ICE_SHOW])])
    print("ice >=5mm:", ICE_SHOW.buffer(-2.5).geom_type)
    print("eye inside:", Point(EYE).buffer(EYE_R).within(b), "nose inside:", Polygon(NOSE).within(b))
    print("eye-nose gap", round(Point(EYE).buffer(EYE_R).distance(Polygon(NOSE)), 1), "eye-edge", round(b.exterior.distance(Point(EYE)) - EYE_R, 1))
    # 다리 사이 틈(5mm 이상)
    for y in (20, 28, 34):
        line = box(-90, y - 0.05, 90, y + 0.05).intersection(b)
        segs = sorted([g.bounds[0] for g in getattr(line, 'geoms', [line])])
        gs = sorted(getattr(line, 'geoms', [line]), key=lambda g: g.bounds[0])
        print("y", y, "gaps", [round(gs[i+1].bounds[0]-gs[i].bounds[2],1) for i in range(len(gs)-1)])
