# No.012 붕어빵 — 도안 좌표(mm, 한 쌍 가운데 = (0,0), 아래로 +)
# 조각: 마주 보는 붕어빵 두 마리(왼쪽은 오른쪽을, 오른쪽은 왼쪽을 봄). 몸(노랑) · 꼬리·지느러미(주황) · 눈·아가미·비늘(갈색, 위에 올림)
# 흔한 길거리 붕어빵 모양을 단순하게(글자·로고·캐릭터 없음)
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

def _sm(g, r):
    return g.buffer(r, join_style=1).buffer(-r, join_style=1)

GAP = 31.0          # 두 붕어빵 가운데 사이 절반(mm)
SHIFT = -5.5        # 한 마리의 가운데를 (0,0)에 맞춤

def _fish():
    """머리가 왼쪽(-x)을 보는 붕어빵 한 마리"""
    body = _sm(unary_union([_ell(0, 0, 20, 12.5), Polygon([(6, -9.6), (19.5, -5.2), (19.5, 5.2), (6, 9.6)])]), 3.0)
    body = body.intersection(box(-40, -40, 18.5, 40))
    tail = _sm(Polygon([(16, -5.5), (31, -12.5), (27.5, 0), (31, 12.5), (16, 5.5)]), 1.6).buffer(1.2, join_style=1)
    tail = tail.difference(body)
    opn = lambda g: g.buffer(-2.6, join_style=1).buffer(2.6, join_style=1)   # 5mm보다 가는 끝을 없앰
    fin_top = opn(_ell(3, -12.6, 12.5, 6.2, -6).difference(body))
    fin_bot = opn(_ell(5, 13.2, 7.6, 5.8, 12).difference(body))
    eye = (-14.0, -3.0)
    gill = [(-20 + 14 * math.cos(math.radians(a)), 14 * math.sin(math.radians(a))) for a in range(-34, 35, 4)]
    scales = []
    for cx, ys in ((1.0, (-5.5, 0, 5.5)), (7.0, (-2.8, 2.8)), (12.8, (-4.2, 0, 4.2))):
        for cy in ys:
            scales.append([(cx + 3.0 * math.cos(math.radians(a)), cy + 3.0 * math.sin(math.radians(a))) for a in range(100, 261, 10)])
    return body, tail, fin_top, fin_bot, eye, gill, scales

_B, _T, _F1, _F2, _E, _G, _S = _fish()

def _place_pt(x, y, side):
    x += SHIFT
    if side == "L":   # 왼쪽 붕어빵: 머리가 오른쪽(가운데 쪽)
        return (round(-x - GAP, 2), round(y, 2))
    return (round(x + GAP, 2), round(y, 2))

def _place(g, side):
    g = _tr(g, SHIFT, 0)
    if side == "L":
        return _tr(_sc(g, -1, 1, origin=(0, 0)), -GAP, 0)
    return _tr(g, GAP, 0)

BODY = {s: _ring(_place(_B, s)) for s in "LR"}        # 노랑 몸(머리 포함)
TAIL = {s: _ring(_place(_T, s)) for s in "LR"}        # 주황 꼬리
FIN_T = {s: _ring(_place(_F1, s)) for s in "LR"}      # 주황 등지느러미
FIN_B = {s: _ring(_place(_F2, s)) for s in "LR"}      # 주황 배지느러미
FISH = {s: _ring(_place(unary_union([_B, _T, _F1, _F2]).buffer(0.3), s)) for s in "LR"}   # 한 마리 전체 바깥선
EYE = {s: _place_pt(*_E, s) for s in "LR"}            # 갈색 눈(꾹 찍기)
EYE_R = 2.6
GILL = {s: [_place_pt(x, y, s) for x, y in _G] for s in "LR"}                  # 갈색 아가미 선(위에 올림)
SCALES = {s: [[_place_pt(x, y, s) for x, y in P] for P in _S] for s in "LR"}   # 갈색 비늘 선(위에 올림)

def scaled(P, s, ox=0, oy=0):
    return [(ox + x * s, oy + y * s) for (x, y) in P]

if __name__ == "__main__":
    from shapely.geometry import LineString
    for n in ("BODY", "TAIL", "FIN_T", "FIN_B", "FISH"):
        for s in "LR":
            P = globals()[n][s]; xs = [p[0] for p in P]; ys = [p[1] for p in P]
            print(n, s, len(P), round(min(xs),1), round(max(xs),1), round(min(ys),1), round(max(ys),1))
    for s in "LR":
        b = Polygon(BODY[s])
        print(s, "valid", all(Polygon(globals()[n][s]).is_valid for n in ("BODY", "TAIL", "FIN_T", "FIN_B")),
              "body>=5mm", b.buffer(-2.5).geom_type,
              "tail>=5mm", Polygon(TAIL[s]).buffer(-2.5).geom_type, round(Polygon(TAIL[s]).buffer(-2.5).area, 1),
              "finT", round(Polygon(FIN_T[s]).buffer(-2.5).area, 1), "finB", round(Polygon(FIN_B[s]).buffer(-2.5).area, 1),
              "eye in", Point(EYE[s]).buffer(EYE_R).within(b.buffer(-1)),
              "gill in", LineString(GILL[s]).within(b.buffer(-0.8)),
              "scales in", all(LineString(P).within(b.buffer(-1)) for P in SCALES[s]),
              "overlap", round(b.intersection(Polygon(TAIL[s])).area, 2))
    print("gap between fish", round(Polygon(FISH["L"]).distance(Polygon(FISH["R"])), 1))
