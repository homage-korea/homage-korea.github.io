# No.003 눈꽃 결정 — 도안 좌표(mm, 각 눈꽃의 가운데 = (0,0))
# 필요: pip install shapely --break-system-packages
import math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity

def _bar(x0, x1, w):
    """x0→x1 방향(오른쪽)으로 뻗은 굵기 w 막대, 끝은 둥글게"""
    from shapely.geometry import LineString
    return LineString([(x0, 0), (x1, 0)]).buffer(w / 2, cap_style=1, quad_segs=6)

def _arm(R, w, branches):
    parts = [_bar(0, R, w)]
    for (at, ln, bw) in branches:
        for sgn in (1, -1):
            b = _bar(0, ln, bw)
            b = affinity.rotate(b, sgn * 50, origin=(0, 0))
            parts.append(affinity.translate(b, at, 0))
    return unary_union(parts)

def _flake(R, w, branches, hex_r):
    arm = _arm(R, w, branches)
    body = unary_union([affinity.rotate(arm, 90 + i * 60, origin=(0, 0)) for i in range(6)])
    hexa = Polygon([(hex_r * math.cos(math.radians(90 + i * 60)), hex_r * math.sin(math.radians(90 + i * 60))) for i in range(6)])
    body = unary_union([body, hexa]).simplify(0.05)
    return body, hexa

def _pts(geom):
    return [(round(x, 2), round(y, 2)) for x, y in geom.exterior.coords]

def _arm_lines(R, start):
    out = []
    for i in range(6):
        a = math.radians(90 + i * 60)
        out.append([(start * math.cos(a), start * math.sin(a)), (R * 0.86 * math.cos(a), R * 0.86 * math.sin(a))])
    return out

def _tip_dots(R):
    return [(R * 0.62 * math.cos(math.radians(90 + i * 60)), R * 0.62 * math.sin(math.radians(90 + i * 60))) for i in range(6)]

# 큰 눈꽃: 지름 약 12cm, 가지 굵기 9mm·7mm (3D펜 칸 5mm 이상)
BIG_R = 60
_big, _bighex = _flake(BIG_R, 9, [(BIG_R * 0.42, 14, 7), (BIG_R * 0.68, 13, 7)], 17)
BIG = _pts(_big)                 # 하늘색 바깥선
BIG_HEX = _pts(_bighex)          # 흰색 가운데 육각형
BIG_LINES = _arm_lines(BIG_R, 19)    # 남색 가지 가운데 선(위에 올림)
BIG_DOTS = _tip_dots(BIG_R)          # 남색 점

# 작은 눈꽃: 지름 약 6cm
SM_R = 30
_sm, _smhex = _flake(SM_R, 8, [(SM_R * 0.55, 7, 6)], 10)
SMALL = _pts(_sm)
SMALL_HEX = _pts(_smhex)
SMALL_LINES = _arm_lines(SM_R, 11)
SMALL_DOTS = []

def body_polys():
    """채우기용: (바깥 몸통, 가운데 육각형) shapely 도형"""
    return _big, _bighex, _sm, _smhex
