import cairocffi as cairo, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_003 import *
# 완성 모습: 3D펜으로 그려 떼어 낸 평면 눈꽃 2개 (코드로 그림, AI 이미지 생성 아님)
W, H = 1200, 1200
OUT = sys.argv[1]
SKY = (0.62, 0.82, 1.0); SKY_L = (0.3, 0.55, 0.88)
WHITE = (0.97, 0.98, 1.0); WHITE_L = (0.7, 0.78, 0.9)
NAVY = (0.22, 0.28, 0.55)

def T(P, ox, oy, s, rot=0):
    ca, sa = math.cos(rot), math.sin(rot)
    return [(ox + (x*ca - y*sa)*s, oy + (x*sa + y*ca)*s) for x, y in P]
def path(c, P, close=True):
    c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]
    if close: c.close_path()

def fil_fill(c, P, col, line, step=13):
    path(c, P); c.set_source_rgb(*col); c.fill_preserve(); c.save(); c.clip()
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    c.set_line_width(step*0.55); c.set_line_cap(cairo.LINE_CAP_ROUND)
    y = min(ys)
    while y < max(ys) + step:
        c.move_to(min(xs) - 10, y); c.line_to(max(xs) + 10, y + step*0.4)
        c.set_source_rgba(1, 1, 1, 0.35); c.stroke()
        c.move_to(min(xs) - 10, y + step*0.5); c.line_to(max(xs) + 10, y + step*0.9)
        c.set_source_rgba(*[v*0.9 for v in col], 0.5); c.stroke()
        y += step
    c.restore()
    path(c, P); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(*line); c.set_line_width(9); c.stroke_preserve()
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(3); c.stroke()

def rope(c, P, col, w):
    path(c, P, False); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*[v*0.75 for v in col]); c.set_line_width(w + 3); c.stroke_preserve()
    c.set_source_rgb(*col); c.set_line_width(w); c.stroke_preserve()
    c.set_source_rgba(1, 1, 1, 0.4); c.set_line_width(w*0.3); c.stroke()

def dot(c, x, y, r, col):
    c.set_source_rgb(*[v*0.8 for v in col]); c.arc(x, y + 2, r, 0, 2*math.pi); c.fill()
    c.set_source_rgb(*col); c.arc(x, y, r, 0, 2*math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.6); c.arc(x - r*0.3, y - r*0.3, r*0.3, 0, 2*math.pi); c.fill()

def flake_3d(c, ox, oy, s, rot, BODY, HEXA, LINES, DOTS):
    c.save(); c.translate(16, 20); path(c, T(BODY, ox, oy, s, rot)); c.set_source_rgba(0.2, 0.3, 0.5, 0.14); c.fill(); c.restore()
    fil_fill(c, T(BODY, ox, oy, s, rot), SKY, SKY_L)
    fil_fill(c, T(HEXA, ox, oy, s, rot), WHITE, WHITE_L, 11)
    for L in LINES: rope(c, T(L, ox, oy, s, rot), NAVY, 9)
    for (x, y) in DOTS:
        (px, py), = T([(x, y)], ox, oy, s, rot); dot(c, px, py, 14, NAVY)

s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0, 0.95, 0.97, 1.0); g.add_color_stop_rgb(1, 0.89, 0.92, 0.97)
c.set_source(g); c.paint()
# 걸어 둔 실(작은 눈꽃)
c.set_source_rgba(0.55, 0.55, 0.6, 0.8); c.set_line_width(3)
c.move_to(1005, 0); c.line_to(1005, 600); c.stroke()
flake_3d(c, 460, 540, 6.6, 0.12, BIG, BIG_HEX, BIG_LINES, BIG_DOTS)
flake_3d(c, 1005, 760, 4.8, 0, SMALL, SMALL_HEX, SMALL_LINES, SMALL_DOTS)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
c.set_font_size(40); c.set_source_rgb(0.2, 0.2, 0.22)
t = "완성 모습 · 큰 눈꽃과 작은 눈꽃"
c.move_to(W/2 - c.text_extents(t)[4]/2, 1110); c.show_text(t)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
c.set_font_size(28); c.set_source_rgb(0.45, 0.45, 0.5)
t = "큰 눈꽃 높이 약 13cm · 오마주 3D펜 무료 도안 No.003 · homagelab.kr"
c.move_to(W/2 - c.text_extents(t)[4]/2, 1158); c.show_text(t)
s.write_to_png(OUT)
