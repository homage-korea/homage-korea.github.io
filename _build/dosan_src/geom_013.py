# No.013 귤 — 도안 좌표(mm). 귤 몸통 두 장을 가운데 틈끼리 십자로 끼워 세움(No.001 트리·No.010 털모자와 같은 방식)
# A = 귤 몸통만(위에서 틈) · B = 귤 몸통 + 꼭지 + 잎(아래에서 틈). 끼우면 B의 꼭지·잎이 맨 위로 올라옴
# 좌표: 맨 위 = 0, 아래로 +. 바닥은 평평(너비 약 30mm)해서 세워 둘 수 있음
# 색: 주황(몸통) · 초록(잎) · 갈색(꼭지)
# 필요: pip install shapely --break-system-packages
import math
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity

SLOT_W = 3.2          # 틈 너비(mm) — No.001과 같음

# 몸통: 살짝 납작한 귤(가로 70 · 세로 62), 바닥을 잘라 평평하게
_BODY = affinity.scale(Point(0, 0).buffer(1, 64), 35, 31)
_BODY = affinity.translate(_BODY, 0, 40).intersection(box(-40, 0, 40, 68)).buffer(1.5).buffer(-1.5)
# 꼭지: 7mm × 9mm(몸통에 3mm 묻힘)
_STEM = box(-3.5, 3, 3.5, 12).buffer(0.8, join_style=1)
# 잎: 꼭지 옆에서 오른쪽 위로, 길이 24 · 가장 넓은 곳 11mm, 끝은 둥글게(가는 꼬리 없음)
def _leaf():
    n = 24; ang = math.radians(28); L = 24
    up, lo = [], []
    for k in range(n + 1):
        s = k / n; w = 5.5 * math.sin(math.pi * s) ** 0.8
        up.append((L * s, -w)); lo.append((L * s, w))
    g = Polygon(up + lo[::-1]).buffer(1.6)
    g = affinity.rotate(g, -math.degrees(ang), origin=(0, 0))
    return affinity.translate(g, 2.5, 8.5)
_LEAF = _leaf()

_miny = min(_LEAF.bounds[1], _STEM.bounds[1])
SH = -_miny
BODY = affinity.translate(_BODY, 0, SH)
STEM = affinity.translate(_STEM, 0, SH)
LEAF = affinity.translate(_LEAF, 0, SH).difference(STEM)
BODY_TOP = BODY.bounds[1]
TOTAL_H = BODY.bounds[3]
HALF = (BODY_TOP + TOTAL_H) / 2          # 두 장이 맞물리는 높이
OUTLINE_B = unary_union([BODY, STEM, LEAF]).buffer(0)

def slot(kind):
    y0, y1 = (BODY_TOP, HALF) if kind == "top" else (HALF, TOTAL_H)
    return box(-SLOT_W / 2, y0 - 0.01, SLOT_W / 2, y1 + 0.01)

def piece(kind):
    sl = slot(kind)
    outline = BODY if kind == "top" else OUTLINE_B
    body = outline.difference(sl)
    if kind == "top":
        leaf = stem = Polygon()
        peel = body
    else:
        stem = STEM.difference(sl); leaf = LEAF.difference(sl)
        peel = BODY.difference(sl).difference(unary_union([STEM, LEAF]))
    return dict(body=body, slot=outline.intersection(sl), peel=peel, leaf=leaf, stem=stem)

A = piece("top")
B = piece("bottom")

def rings(geom):
    gs = getattr(geom, "geoms", [geom])
    out = []
    for g in gs:
        if g.is_empty: continue
        out.append([(round(x, 2), round(y, 2)) for x, y in g.exterior.coords])
        for h in g.interiors: out.append([(round(x, 2), round(y, 2)) for x, y in h.coords])
    return out

def parts(geom):
    return [g for g in getattr(geom, "geoms", [geom]) if not g.is_empty and g.area > 0.5]
