import cairocffi as cairo, math, sys, os
# A·B 두 장을 가운데 틈끼리 십자로 끼워 세운 털모자를 비스듬히 본 그림 — 코드로 그림(AI 이미지 생성 아님)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_010 import *

W, H = 1200, 1200
OUT = sys.argv[1]
YAW = math.radians(38); ELEV = math.radians(14)
S = 9.0
CX, BASEY = 600, 1000

def proj(X, h, Z):
    x = X * math.cos(YAW) - Z * math.sin(YAW)
    z = X * math.sin(YAW) + Z * math.cos(YAW)
    return CX + x * S, BASEY - h * S * math.cos(ELEV) + z * S * math.sin(ELEV)

fA = lambda p: proj(p[0], TOTAL_H - p[1], 0)      # A: X 방향 판
fB = lambda p: proj(0, TOTAL_H - p[1], p[0])      # B: Z 방향 판

def poly(c, R, f):
    q = [f(p) for p in R]; c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path()

def shape(c, geom, f, fill, line, w=5):
    c.new_path()
    for R in rings(geom): poly(c, R, f)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.set_source_rgb(*fill); c.fill_preserve()
    c.set_source_rgb(*line); c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)

def zig(c, geom, f, col, step=2.2):
    x0, y0, x1, y1 = geom.bounds
    c.save(); c.new_path()
    for R in rings(geom): poly(c, R, f)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.clip()
    c.set_source_rgba(*col, 0.35); c.set_line_width(2.2); c.set_line_cap(cairo.LINE_CAP_ROUND)
    y = y0
    while y < y1:
        c.move_to(*f((x0, y))); c.line_to(*f((x1, y))); c.stroke(); y += step
    c.restore()

COLS = {
    "red": ((0.95, 0.45, 0.48), (0.72, 0.2, 0.25)),
    "band": ((0.98, 0.98, 0.99), (0.62, 0.64, 0.7)),
    "stem": ((0.62, 0.84, 0.98), (0.25, 0.55, 0.82)),
    "tip": ((0.62, 0.84, 0.98), (0.25, 0.55, 0.82)),
}

from shapely.ops import unary_union
FULL = dict(body=OUTLINE, stem=OUTLINE.intersection(STEM_ZONE), band=OUTLINE.intersection(BAND_ZONE),
            tip=OUTLINE.intersection(TIP_ZONE), red=OUTLINE.difference(unary_union([STEM_ZONE, BAND_ZONE, TIP_ZONE])))

def half(P, side):
    P = FULL   # 끼운 뒤에는 틈이 서로 메워져 보이므로 틈 없는 윤곽으로 그림
    clip = box(0, -1, 40, TOTAL_H + 1) if side > 0 else box(-40, -1, 0, TOTAL_H + 1)
    return {k: P[k].intersection(clip) for k in ("red", "band", "stem", "tip", "body")}

def draw_half(c, P, f):
    for k in ("red", "band", "stem", "tip"):
        if P[k].is_empty: continue
        fill, line = COLS[k]
        shape(c, P[k], f, fill, line, 3); zig(c, P[k], f, line)
    c.new_path()
    for R in rings(P["body"]): poly(c, R, f)
    c.set_source_rgb(0.35, 0.3, 0.35); c.set_line_width(5); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
c = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0, 0.96, 0.97, 1.0); g.add_color_stop_rgb(1, 0.99, 0.95, 0.9)
c.set_source(g); c.paint()
c.save(); c.translate(CX, BASEY + 6); c.scale(1, 0.3)
rg = cairo.RadialGradient(0, 0, 10, 0, 0, 360)
rg.add_color_stop_rgba(0, 0, 0, 0, 0.22); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
c.set_source(rg); c.arc(0, 0, 360, 0, 2 * math.pi); c.fill(); c.restore()

# 먼 쪽 반쪽 → 가까운 쪽 반쪽 (A는 x<0, B는 x<0 쪽이 뒤)
draw_half(c, half(A, -1), fA)
draw_half(c, half(B, -1), fB)
draw_half(c, half(B, 1), fB)
draw_half(c, half(A, 1), fA)

c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
c.set_font_size(40); c.set_source_rgb(0.2, 0.2, 0.22)
t = "완성 모습 · 두 장을 끼워 세운 털모자"
c.move_to(W / 2 - c.text_extents(t)[4] / 2, 1110); c.show_text(t)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
c.set_font_size(28); c.set_source_rgb(0.45, 0.45, 0.5)
t = "높이 약 9cm · 오마주 3D펜 무료 도안 No.010 · homagelab.kr"
c.move_to(W / 2 - c.text_extents(t)[4] / 2, 1158); c.show_text(t)
s.write_to_png(OUT)
