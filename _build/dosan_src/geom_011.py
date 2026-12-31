# No.011 벙어리장갑 — 도안 좌표(mm, 한 켤레 가운데 = (0,0), 아래로 +)
# 조각: 왼손·오른손 장갑 한 켤레(엄지가 서로 마주 봄). 장갑 몸(초록) · 손목 단(흰색) · 하트(빨강, 위에 올림)
# 흔한 겨울 벙어리장갑 모양을 단순하게(글자·로고·캐릭터 없음)
import math
from shapely.geometry import Polygon, Point, box
from shapely.affinity import scale as _sc, rotate as _rot, translate as _tr
from shapely.ops import unary_union

def _ring(g):
    g = g.simplify(0.15)
    return [(round(x, 2), round(y, 2)) for x, y in list(g.exterior.coords)[:-1]]

def _ell(cx, cy, rx, ry, ang=0):
    e = _sc(Point(cx, cy).buffer(1, 64), rx, ry)
    return _rot(e, ang, origin=(cx, cy)) if ang else e

GAP = 31.0                                  # 두 장갑 가운데 사이 절반(mm)
CUFF_TOP = 21.0

def _mitt():
    """엄지가 오른쪽(+x)에 있는 장갑 하나(가운데 0,0)"""
    hand = unary_union([_ell(-2, -12, 16.5, 19), box(-18.5, -12, 14.5, CUFF_TOP + 1)])
    thumb = _ell(16.5, 2, 7.2, 12.5, 28)
    m = unary_union([hand, thumb]).buffer(3.0, join_style=1).buffer(-3.0, join_style=1)
    cuff = box(-20.5, CUFF_TOP, 16.5, CUFF_TOP + 13).buffer(2.2, join_style=1).buffer(-0.01)
    cuff = cuff.intersection(box(-30, CUFF_TOP, 30, 60))
    body = m.difference(box(-40, CUFF_TOP, 40, 80))
    whole = unary_union([body, cuff])
    # 하트(장갑 등 위)
    h = unary_union([Point(-5.2, -10).buffer(4.7, 48), Point(3.2, -10).buffer(4.7, 48),
                     Polygon([(-9.6, -8.2), (7.6, -8.2), (-1, 1.8)])]).buffer(1.8, join_style=1).buffer(-1.8, join_style=1)
    return body, cuff, whole, h

_b, _c, _w, _h = _mitt()
def _place(g, side):
    if side == "L":   # 왼쪽 장갑: 엄지가 오른쪽(가운데 쪽)
        return _tr(g, -GAP, 0)
    return _tr(_sc(g, -1, 1, origin=(0, 0)), GAP, 0)

BODY = {s: _ring(_place(_b, s)) for s in "LR"}      # 초록 장갑 몸
CUFF = {s: _ring(_place(_c, s)) for s in "LR"}      # 흰색 손목 단
MITT = {s: _ring(_place(_w, s)) for s in "LR"}      # 장갑 전체 바깥선
HEART = {s: _ring(_place(_h, s)) for s in "LR"}     # 빨강 하트(위에 올림)
# 손목 단 골 무늬(보조선, 흰색 위 세로줄 — 채우기 방향 안내)
RIBS = {s: [(_place(Point(x, 0), s).x, CUFF_TOP + 2.5, _place(Point(x, 0), s).x, CUFF_TOP + 10.5) for x in (-14, -7, 0, 7)] for s in "LR"}

def scaled(P, s, ox=0, oy=0):
    return [(ox + x * s, oy + y * s) for (x, y) in P]

if __name__ == "__main__":
    for n in ("BODY", "CUFF", "MITT", "HEART"):
        for s in "LR":
            P = globals()[n][s]; xs = [p[0] for p in P]; ys = [p[1] for p in P]
            print(n, s, len(P), round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1))
    for s in "LR":
        b, c, h = Polygon(BODY[s]), Polygon(CUFF[s]), Polygon(HEART[s])
        print(s, "valid", b.is_valid, c.is_valid, h.is_valid,
              "body>=5mm", b.buffer(-2.5).geom_type, "cuff>=5mm", c.buffer(-2.5).geom_type,
              "heart in body", h.within(b.buffer(-1.5)), "heart>=5mm", h.buffer(-2.0).geom_type)
    print("thumb gap", round(Polygon(MITT["L"]).distance(Polygon(MITT["R"])), 1))
