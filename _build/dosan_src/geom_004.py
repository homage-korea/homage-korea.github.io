# No.004 2027 정미년 양 — 도안 좌표(mm). 몸통 1장(옆모습, 오른쪽을 봄) + 받침 2장, 다리 틈과 받침 틈을 끼워 세움
# 필요: pip install shapely --break-system-packages
import math
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity

SLOT_W = 3.2          # 틈 너비(mm) — No.001과 같음
LEG_Y1 = 46           # 다리 아래 끝
SLOT_D = 9            # 다리 틈(아래에서 위로) 깊이 = 받침 틈(위에서 아래로) 깊이, 합 18 = 받침 높이
ST_W, ST_H = 44, 18   # 받침 크기

def _ell(cx, cy, rx, ry, rot=0):
    e = affinity.scale(Point(0, 0).buffer(1, quad_segs=24), rx, ry)
    return affinity.translate(affinity.rotate(e, rot, origin=(0, 0)), cx, cy)

# 털(흰색): 가운데 타원 + 가장자리 몽글몽글 원 14개 + 꼬리
_core = _ell(0, 0, 34, 23)
_bumps = []
for i in range(14):
    a = 2 * math.pi * i / 14
    _bumps.append(Point(34 * math.cos(a) * 0.93, 23 * math.sin(a) * 0.93).buffer(8.5, quad_segs=16))
_tail = Point(-40, -6).buffer(6.5, quad_segs=16)
FLEECE_ALL = unary_union([_core, _tail] + _bumps).simplify(0.05)

# 얼굴·귀(베이지)
HEAD = unary_union([_ell(37, -13, 12.5, 15.5, -25), _ell(25, -25, 9.5, 4.8, 28)]).simplify(0.05)

# 다리(베이지) 2개: 너비 14mm, 아래에서 9mm 틈
LEGS_X = (-25, 15)    # 왼쪽 끝 x
LEG_W = 14
def _leg(x0): return box(x0, 10, x0 + LEG_W, LEG_Y1)
def leg_slot(x0):
    cx = x0 + LEG_W / 2
    return box(cx - SLOT_W / 2, LEG_Y1 - SLOT_D, cx + SLOT_W / 2, LEG_Y1)

FLEECE = FLEECE_ALL.difference(HEAD).simplify(0.05)           # 흰색 칸
LEGS = [(_leg(x0).difference(FLEECE_ALL)) for x0 in LEGS_X]    # 베이지 다리(털 아래로 보이는 부분)
LEG_SLOTS = [leg_slot(x0) for x0 in LEGS_X]
BODY = unary_union([FLEECE_ALL, HEAD] + [_leg(x0) for x0 in LEGS_X]).difference(unary_union(LEG_SLOTS)).simplify(0.05)

# 남색: 눈(점)·입(짧은 선)·코 — 얼굴 위에 올림
EYE = (40.5, -17.5)
MOUTH = [(40.5, -6.0), (43.0, -4.4), (45.5, -6.0)]

# 받침(초록) — 둥근 모서리 직사각형, 위 가운데에서 9mm 틈
def stand():
    r = box(-ST_W / 2 + 4, 0, ST_W / 2 - 4, ST_H).buffer(4, quad_segs=8, join_style=1)
    r = r.intersection(box(-ST_W / 2, 0, ST_W / 2, ST_H))
    sl = box(-SLOT_W / 2, 0, SLOT_W / 2, SLOT_D)
    return r.difference(sl).simplify(0.05), sl
STAND, STAND_SLOT = stand()

def rings(geom):
    """도형 → 외곽선·구멍 좌표 목록들"""
    gs = getattr(geom, "geoms", [geom])
    out = []
    for g in gs:
        if g.is_empty: continue
        out.append([(round(x, 2), round(y, 2)) for x, y in g.exterior.coords])
        for h in g.interiors: out.append([(round(x, 2), round(y, 2)) for x, y in h.coords])
    return out
