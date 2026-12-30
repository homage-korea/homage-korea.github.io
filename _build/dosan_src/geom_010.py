# No.010 털모자 — 도안 좌표(mm). 같은 모양 A·B 두 장, 가운데 틈끼리 십자로 끼워 세움(No.001 트리·No.007 팽이와 같은 방식)
# 좌표: 방울 맨 위 가운데 = (0,0), 아래로 +. 전체 높이 90mm, 틈은 A 위에서 45mm · B 아래에서 45mm
# 색: 빨강(모자 몸통) · 하늘색(방울·접은 단) · 흰색(가운데 줄무늬)
# 조각 키는 No.007과 같게 둠: red=몸통(빨강) · band=줄무늬(흰색) · stem=방울(하늘색) · tip=접은 단(하늘색)
# 필요: pip install shapely --break-system-packages
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union

SLOT_W = 3.2          # 틈 너비(mm) — No.001과 같음
TOTAL_H = 90
HALF = TOTAL_H / 2

def _bez(p0, p1, p2, p3, n=18):
    out = []
    for k in range(n + 1):
        t = k / n; u = 1 - t
        out.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
                    u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
    return out

# 방울: 지름 22mm 원(맨 위)
POM = Point(0, 11).buffer(11, 32)
# 몸통: 둥근 지붕 모양(오른쪽 절반 → 거울), 아래 너비 64mm
_R = _bez((0, 17), (16, 17), (31, 32), (32, 66))
DOME = Polygon(_R + [(-x, y) for (x, y) in reversed(_R)][:-1]).buffer(0)
# 접은 단: 너비 70mm · 높이 24mm, 바닥 평평(모서리만 살짝 둥글게)
CUFF = box(-33, 66, 33, 88).buffer(2, join_style=1)
OUTLINE = unary_union([POM, DOME, CUFF]).buffer(0)

# 색 칸
STEM_ZONE = box(-40, -1, 40, 19)       # 방울(하늘색)
BAND_ZONE = box(-40, 43, 40, 51)       # 가운데 줄무늬(흰색)
TIP_ZONE = box(-40, 64, 40, 91)        # 접은 단(하늘색)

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
