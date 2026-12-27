# No.007 팽이 — 도안 좌표(mm). 같은 모양 A·B 두 장, 가운데 틈끼리 십자로 끼워 세움(No.001 트리와 같은 방식)
# 좌표: 손잡이 맨 위 가운데 = (0,0), 아래로 +. 전체 높이 90mm, 틈은 A 위에서 45mm · B 아래에서 45mm
# 색: 빨강(몸통 위·아래) · 노랑(가운데 띠) · 파랑(손잡이·받침 끝)
# 필요: pip install shapely --break-system-packages
import math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

SLOT_W = 3.2          # 틈 너비(mm) — No.001과 같음
TOTAL_H = 90
HALF = TOTAL_H / 2

def _bez(p0, p1, p2, p3, n=16):
    out = []
    for k in range(n + 1):
        t = k / n; u = 1 - t
        out.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
                    u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
    return out

# 오른쪽 절반 윤곽(위 → 아래), 왼쪽은 거울
_R = []
_R += [(4, 0), (7, 3)]                                   # 손잡이 위 둥근 모서리
_R += [(7, 20)]                                          # 손잡이(너비 14mm)
_R += _bez((7, 20), (16, 22), (31, 30), (32, 41))[1:]    # 어깨
_R += [(32, 49)]                                         # 가장 넓은 곳(너비 64mm)
_R += _bez((32, 49), (31, 62), (14, 74), (7, 79))[1:]    # 아래로 좁아짐
_R += [(7, 88), (5.5, 90)]                               # 받침 끝(너비 14mm, 바닥 평평)
OUTLINE = Polygon(_R + [(-x, y) for (x, y) in reversed(_R)]).buffer(0)

# 색 칸
STEM_ZONE = box(-40, -1, 40, 21)       # 손잡이(파랑)
BAND_ZONE = box(-40, 40, 40, 50)       # 가운데 띠(노랑)
TIP_ZONE = box(-40, 79, 40, 91)        # 받침 끝(파랑)

def slot(kind):
    """kind 'top' = A(위에서 틈), 'bottom' = B(아래에서 틈)"""
    y0, y1 = (0, HALF) if kind == "top" else (HALF, TOTAL_H)
    return box(-SLOT_W / 2, y0 - 0.01, SLOT_W / 2, y1 + 0.01)

def piece(kind):
    sl = slot(kind)
    body = OUTLINE.difference(sl)
    stem = body.intersection(STEM_ZONE)
    band = body.intersection(BAND_ZONE)
    tip = body.intersection(TIP_ZONE)
    red = body.difference(unary_union([STEM_ZONE, BAND_ZONE, TIP_ZONE]))
    return dict(body=body, slot=OUTLINE.intersection(sl), stem=stem, band=band, tip=tip, red=red)

A = piece("top")
B = piece("bottom")

def rings(geom):
    """도형 → 외곽선·구멍 좌표 목록들"""
    gs = getattr(geom, "geoms", [geom])
    out = []
    for g in gs:
        if g.is_empty: continue
        out.append([(round(x, 2), round(y, 2)) for x, y in g.exterior.coords])
        for h in g.interiors: out.append([(round(x, 2), round(y, 2)) for x, y in h.coords])
    return out

def parts(geom):
    return [g for g in getattr(geom, "geoms", [geom]) if not g.is_empty and g.area > 0.5]
