import cairocffi as cairo, math, sys, os
# 몸통(옆모습) 다리 틈을 받침 2개 틈에 십자로 끼워 세운 양을 비스듬히 본 그림 — 코드로 그림(AI 이미지 생성 아님)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_004 import *

W, H = 1200, 1200
OUT = sys.argv[1]
YAW = math.radians(34); ELEV = math.radians(16)
S = 9.6
CX, BASEY = 590, 960

def proj(X, h, Z):
    x = X * math.cos(YAW) - Z * math.sin(YAW)
    z = X * math.sin(YAW) + Z * math.cos(YAW)
    return CX + x * S, BASEY - h * S * math.cos(ELEV) + z * S * math.sin(ELEV)

def body_pt(p): return proj(p[0], LEG_Y1 - p[1], 0)

def poly(c, R, f):
    q = [f(p) for p in R]; c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path()

def shape(c, geom, f, fill, line, w=5):
    c.new_path()
    for R in rings(geom): poly(c, R, f)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.set_source_rgb(*fill); c.fill_preserve()
    c.set_source_rgb(*line); c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)

def zig(c, geom, f, col, step=2.2, horiz=True):
    """필라멘트 결(지그재그 선)을 칸 안에 옅게"""
    x0, y0, x1, y1 = geom.bounds
    c.save(); c.new_path()
    for R in rings(geom): poly(c, R, f)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.clip()
    c.set_source_rgba(*col, 0.35); c.set_line_width(2.2); c.set_line_cap(cairo.LINE_CAP_ROUND)
    y = y0
    while y < y1:
        c.move_to(*f((x0, y))); c.line_to(*f((x1, y))); c.stroke(); y += step
    c.restore()

WHITE = (0.985, 0.98, 0.96); WLINE = (0.72, 0.72, 0.76)
BEIGE = (0.93, 0.78, 0.6); BLINE = (0.7, 0.5, 0.32)
GREEN = (0.45, 0.8, 0.5); GLINE = (0.2, 0.55, 0.3)
NAVY = (0.24, 0.3, 0.6)

s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
c = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0, 0.97, 0.98, 1.0); g.add_color_stop_rgb(1, 0.93, 0.95, 0.9)
c.set_source(g); c.paint()
c.save(); c.translate(CX + 20, BASEY + 10); c.scale(1, 0.28)
rg = cairo.RadialGradient(0, 0, 10, 0, 0, 460)
rg.add_color_stop_rgba(0, 0, 0, 0, 0.2); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
c.set_source(rg); c.arc(0, 0, 460, 0, 2 * math.pi); c.fill(); c.restore()

def stand_half(cx_leg, side):
    # 받침 판: 몸통과 직각(Z 방향). 받침 좌표 (sx: -22~22, sy: 0=위~18=아래)
    half = STAND.intersection(box(0, -1, ST_W, ST_H + 1) if side > 0 else box(-ST_W, -1, 0, ST_H + 1))
    f = lambda p: proj(cx_leg, ST_H - p[1], p[0])
    shape(c, half, f, GREEN, GLINE, 5); zig(c, half, f, GLINE, 2.4)

legc = [x0 + LEG_W / 2 for x0 in LEGS_X]
for lc in legc: stand_half(lc, -1)          # 먼 쪽 받침 반쪽
fb = body_pt
for lg in LEGS: shape(c, lg, fb, BEIGE, BLINE); zig(c, lg, fb, BLINE)
shape(c, FLEECE, fb, WHITE, WLINE, 6)
# 털 몽글몽글 결
c.set_source_rgba(*WLINE, 0.8); c.set_line_width(3.5); c.set_line_cap(cairo.LINE_CAP_ROUND)
for (x, y) in [(-22, -10), (-6, -16), (10, -6), (-14, 4), (2, 6), (-30, 2), (16, 8), (-8, -2)]:
    q = fb((x, y)); c.new_sub_path(); c.arc(q[0], q[1], 17, math.radians(200), math.radians(340)); c.stroke()
shape(c, HEAD, fb, BEIGE, BLINE); zig(c, HEAD, fb, BLINE)
q = fb(EYE); c.set_source_rgb(*NAVY); c.arc(q[0], q[1], 13, 0, 2 * math.pi); c.fill()
c.set_source_rgba(1, 1, 1, 0.7); c.arc(q[0] - 4, q[1] - 4, 4, 0, 2 * math.pi); c.fill()
c.set_source_rgb(*NAVY); c.set_line_width(6); c.move_to(*fb(MOUTH[0])); [c.line_to(*fb(p)) for p in MOUTH[1:]]; c.stroke()
for lc in legc: stand_half(lc, 1)           # 앞쪽 받침 반쪽(다리 앞을 가림)

c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
c.set_font_size(40); c.set_source_rgb(0.2, 0.2, 0.22)
t = "완성 모습 · 받침에 끼워 세운 2027 양"
c.move_to(W / 2 - c.text_extents(t)[4] / 2, 1110); c.show_text(t)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
c.set_font_size(28); c.set_source_rgb(0.45, 0.45, 0.5)
t = "높이 약 7.5cm · 오마주 3D펜 무료 도안 No.004 · homagelab.kr"
c.move_to(W / 2 - c.text_extents(t)[4] / 2, 1158); c.show_text(t)
s.write_to_png(OUT)
