import cairocffi as cairo, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom_005 import *
# 완성 모습: 3D펜으로 그려 떼어 낸 평면 복주머니 큰 것·작은 것 (코드로 그림, AI 이미지 생성 아님)
W, H = 1200, 1200
OUT = sys.argv[1]
RED = (0.92, 0.33, 0.38); RED_L = (0.7, 0.18, 0.24)
PINK = (1.0, 0.7, 0.78); PINK_L = (0.88, 0.45, 0.58)
YEL = (1.0, 0.82, 0.3); YEL_L = (0.85, 0.6, 0.1)

def path(c, P, close=True):
    c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]
    if close: c.close_path()

def fil_fill(c, P, col, line, step=13, lw=9):
    path(c, P); c.set_source_rgb(*col); c.fill_preserve(); c.save(); c.clip()
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    c.set_line_width(step*0.55); c.set_line_cap(cairo.LINE_CAP_ROUND)
    y = min(ys)
    while y < max(ys) + step:
        c.move_to(min(xs) - 10, y); c.line_to(max(xs) + 10, y + step*0.4)
        c.set_source_rgba(1, 1, 1, 0.3); c.stroke()
        c.move_to(min(xs) - 10, y + step*0.5); c.line_to(max(xs) + 10, y + step*0.9)
        c.set_source_rgba(*[v*0.9 for v in col], 0.5); c.stroke()
        y += step
    c.restore()
    path(c, P); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(*line); c.set_line_width(lw); c.stroke_preserve()
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(lw/3); c.stroke()

def dot(c, x, y, r, col):
    c.set_source_rgb(*[v*0.8 for v in col]); c.arc(x, y + 2, r, 0, 2*math.pi); c.fill()
    c.set_source_rgb(*col); c.arc(x, y, r, 0, 2*math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.6); c.arc(x - r*0.3, y - r*0.3, r*0.3, 0, 2*math.pi); c.fill()

def pouch(c, ox, oy, s):
    T = lambda P: scaled(P, s, ox, oy)
    for P in (BODY, FRILL):
        c.save(); c.translate(16*s/6, 20*s/6); path(c, T(P)); c.set_source_rgba(0.4, 0.2, 0.25, 0.13); c.fill(); c.restore()
    fil_fill(c, T(BODY), RED, RED_L, 13*s/6.4, 9*s/6.4)
    fil_fill(c, T(FRILL), PINK, PINK_L, 11*s/6.4, 8*s/6.4)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*PINK_L); c.set_line_width(9*s/6.4)
    for L in FRILL_LINES: path(c, T(L), False); c.stroke()
    fil_fill(c, T(BAND), YEL, YEL_L, 10*s/6.4, 8*s/6.4)
    for (x, y), r in zip(FLOWER, FLOWER_R): dot(c, ox + x*s, oy + y*s, r*s*0.95, YEL)
    for (x, y) in SIDE_DOTS: dot(c, ox + x*s, oy + y*s, 3*s, YEL)

s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgb(0, 1.0, 0.96, 0.94); g.add_color_stop_rgb(1, 0.98, 0.9, 0.88)
c.set_source(g); c.paint()
pouch(c, 470, 130, 6.4)
pouch(c, 960, 520, 3.4)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
c.set_font_size(40); c.set_source_rgb(0.2, 0.2, 0.22)
t = "완성 모습 · 한 장으로 그린 큰·작은 복주머니"
c.move_to(W/2 - c.text_extents(t)[4]/2, 1110); c.show_text(t)
c.select_font_face("Noto Sans CJK KR", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
c.set_font_size(28); c.set_source_rgb(0.45, 0.45, 0.5)
t = "높이 약 13cm · 오마주 3D펜 무료 도안 No.005 · homagelab.kr"
c.move_to(W/2 - c.text_extents(t)[4]/2, 1158); c.show_text(t)
s.write_to_png(OUT)
